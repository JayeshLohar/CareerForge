import json
import logging

from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.utils.llm_json import parse_json_response

logger = logging.getLogger(__name__)

BACKEND_SECTION = "Backend Development & System Design"
DATA_SECTION = "Data Engineering & Analytics"

TOTAL_BULLETS = 11
ALLOWED_SPLITS = ((7, 4), (6, 5), (5, 6), (4, 7))

# The first three Backend bullets always ship, whatever the job asks for.
MANDATORY_BACKEND_BULLETS = 3

# What a bullet can be judged against. Skills lists say little about which achievements
# to lead with, so only the narrative fields come through.
RELEVANCE_FIELDS = (
  "job_title", "domain", "responsibilities",
  "required_skills", "preferred_skills", "important_phrases",
)


class BulletSelector:

  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def select(self, job: Job) -> dict[str, list[str]]:
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before selecting bullets")

    sections = json.loads(SETTINGS.MASTER_RESUME_PATH.read_text(encoding = "utf-8"))
    sections = sections["Experience"]["Pattern Technology"]["Sections"]

    prompt = SETTINGS.SELECT_BULLETS_PROMPT_PATH.read_text(encoding = "utf-8")
    prompt = prompt.replace("{{BACKEND_BULLETS}}", _render_bullets(sections[BACKEND_SECTION]["Bullets"]))
    prompt = prompt.replace("{{DATA_BULLETS}}", _render_bullets(sections[DATA_SECTION]["Bullets"]))
    prompt = prompt.replace("{{JOB_DESCRIPTION}}", _render_relevant_jd(job))

    logger.info("Selecting Pattern Technology bullets using LLM...")
    # logger.info("Prompt for bullet selection:\n%s", prompt)

    response = self.llm_client.generate(prompt)
    logger.info("LLM response received for bullet selection")
    # logger.info("LLM response for bullet selection:\n%s", response)

    bullets = self._parse_response(response)
    _report_split(bullets)

    return bullets

  def _parse_response(self, response: str) -> dict[str, list[str]]:
    data = parse_json_response(response, "selecting resume bullets")

    selected: dict[str, list[str]] = {}

    for section in (BACKEND_SECTION, DATA_SECTION):
      entries = data.get(section)

      if not isinstance(entries, list) or not entries:
        raise ValueError(f"LLM response is missing bullets for {section!r}")

      if not all(isinstance(entry, str) for entry in entries):
        raise ValueError(f"Bullets for {section!r} are not all strings")

      selected[section] = entries

    return selected


def _render_bullets(bullets: list[str]) -> str:
  # Numbered so the prompt can ask which indices were chosen, which is what stops the
  # model from taking the first few and calling it a selection.
  return "\n".join(f"[{index}] {bullet}" for index, bullet in enumerate(bullets))


def _render_relevant_jd(job: Job) -> str:
  parsed = job.parsed_description.model_dump()
  relevant = {field: parsed[field] for field in RELEVANCE_FIELDS if field in parsed}

  return json.dumps(relevant, indent = 2)


def _report_split(bullets: dict[str, list[str]]) -> None:
  backend = len(bullets[BACKEND_SECTION])
  data = len(bullets[DATA_SECTION])

  if (backend, data) not in ALLOWED_SPLITS:
    logger.warning(
      "Bullet split is %s + %s = %s, outside the allowed splits %s",
      backend, data, backend + data, list(ALLOWED_SPLITS),
    )
