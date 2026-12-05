import json
import logging
import re

from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.utils.llm_json import parse_json_response

logger = logging.getLogger(__name__)

# One rendered resume line. A section renders as `Name: a, b, c`, so its width is
# len(name) + sum(len(skill) + 2) exactly - the ": " after the name and the ", "
# separators come to two characters per skill.
#
# That identity is the whole trick: the model cannot count characters, but it can add
# the price printed beside each skill. So the prompt is handed a price per skill and a
# budget per section, and it does the fitting. Nothing here rewrites its answer.
MAX_SKILLS_CHARS = 120
SEPARATOR_COST = 2
MAX_SECTION_SLACK = 20

# Section names come from a fixed list so they cannot drift between jobs, and so each
# one can be handed an exact budget.
SECTION_CATALOG = (
  "Languages",
  "Backend & APIs",
  "Frontend",
  "Databases & Warehouses",
  "Data Engineering",
  "Data Formats & Storage",
  "Cloud & Infrastructure",
  "Containers & CI/CD",
  "Architecture & Design",
  "Concurrency & Performance",
  "AI & LLM Systems",
  "AI-Assisted Development",
  "Engineering Practices",
  "Observability",
  "Security & Compliance",
)

LANGUAGES_SECTION = "Languages"
AWS_PATTERN = re.compile(r"^AWS\s*\((.*)\)$", re.IGNORECASE)

RELEVANCE_FIELDS = (
  "job_title", "domain", "responsibilities",
  "required_skills", "preferred_skills", "important_phrases",
)


def skill_cost(skill: str) -> int:
  return len(skill) + SEPARATOR_COST


def section_budget(name: str) -> int:
  return MAX_SKILLS_CHARS - len(name)


def render_line(name: str, skills: list[str]) -> str:
  return f"{name}: {', '.join(skills)}"


class SkillsSelector:

  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def select(
    self, job: Job, bullets: dict[str, list[str]] | None = None, grounded: bool = True,
  ) -> dict[str, list[str]]:
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before selecting skills")

    master = json.loads(SETTINGS.MASTER_RESUME_PATH.read_text(encoding = "utf-8"))["Skills"]
    conditional = json.loads(SETTINGS.CONDITIONAL_SKILLS_PATH.read_text(encoding = "utf-8"))
    job_text = _render_relevant_jd(job)

    prompt_path = SETTINGS.SELECT_SKILLS_PROMPT_PATH if grounded else SETTINGS.SELECT_SKILLS_OPEN_PROMPT_PATH
    prompt = prompt_path.read_text(encoding = "utf-8")
    prompt = prompt.replace("{{MASTER_SKILLS}}", _render_priced(master))
    prompt = prompt.replace("{{CONDITIONAL_SKILLS}}", _render_priced(conditional))
    prompt = prompt.replace("{{SECTION_BUDGETS}}", _render_budgets())
    prompt = prompt.replace("{{SELECTED_BULLETS}}", _render_bullets(bullets))
    prompt = prompt.replace("{{JOB_DESCRIPTION}}", job_text)

    # logger.info("Final prompt for skills selection:\n%s", prompt)

    logger.info("Selecting skills using LLM (grounded=%s)...", grounded)
    response = self.llm_client.generate(prompt)
    logger.info("LLM response received for skills selection")

    skills = _parse_response(response, _known_skills(master, conditional), job_text, grounded = grounded)
    _report_fit(skills)

    return skills


def _render_priced(sections: dict[str, list[str]]) -> str:
  return "\n".join(
    f"{name}\n" + "\n".join(f"  {skill}  ({skill_cost(skill)})" for skill in skills)
    for name, skills in sections.items()
  )


def _render_bullets(bullets: dict[str, list[str]] | None) -> str:
  if not bullets:
    return "(none selected yet)"

  return "\n".join(
    f"{section}\n" + "\n".join(f"  - {bullet}" for bullet in entries)
    for section, entries in bullets.items()
  )

def _render_budgets() -> str:
  rows = ["| Section                    | Budget |", "| -------------------------- | ------ |"]
  rows += [
    f"| {name:<26} | {section_budget(name):>6} |" for name in SECTION_CATALOG
  ]

  return "\n".join(rows)


def _render_relevant_jd(job: Job) -> str:
  parsed = job.parsed_description.model_dump()

  return json.dumps({f: parsed[f] for f in RELEVANCE_FIELDS if f in parsed}, indent = 2)


def _normalise(text: str) -> str:
  return re.sub(r"[^a-z0-9]", "", text.lower())


def _known_skills(master: dict[str, list[str]], conditional: dict[str, list[str]]) -> set[str]:
  """Every skill the candidate has, plus each AWS service on its own."""
  known: set[str] = set()

  for sections in (master, conditional):
    for skills in sections.values():
      for skill in skills:
        known.add(_normalise(skill))

        components = AWS_PATTERN.match(skill)
        if components:
          known.add(_normalise("AWS"))
          known.update(_normalise(part) for part in components.group(1).split(","))

  return known


def _parse_response(
  response: str, known: set[str], job_text: str, grounded: bool = True,
) -> dict[str, list[str]]:
  data = parse_json_response(response, "selecting skills")
  skills = data.get("Skills")

  if not isinstance(skills, dict) or not skills:
    raise ValueError("LLM response is missing a populated Skills object")

  allowed = _allowed_renames(data.get("Renamed"), known, job_text)
  selected: dict[str, list[str]] = {}
  seen: set[str] = set()

  for name, entries in skills.items():
    if name not in SECTION_CATALOG:
      logger.warning("Dropping section %r - not in the catalogue", name)
      continue

    kept = []

    for entry in entries or []:
      if not isinstance(entry, str) or not entry.strip():
        continue

      if grounded and not _is_supported(entry, known, allowed):
        # The candidate does not have this, whatever the job asked for.
        logger.warning("Dropping %r from %r - not a skill the candidate lists", entry, name)
        continue

      # The prompt forbids repeats, but a repeat that slips through is visible on the
      # page - `GitHub Copilot, ..., GitHub Copilot` on one line - so it stops here.
      if _normalise(entry) in seen:
        logger.warning("Dropping repeated skill %r from %r", entry, name)
        continue

      seen.add(_normalise(entry))
      kept.append(entry.strip())

    if kept:
      selected[name] = _trim_to_width(name, kept)

  if not selected:
    raise ValueError("LLM response selected no usable skills")

  return selected


def _allowed_renames(renamed, known: set[str], job_text: str) -> set[str]:
  """Wordings the resume may use because the job description itself uses them.

  A swap is only honest if the posting really contains that phrasing, so each one is
  checked against the job text instead of being taken on trust.
  """
  if not isinstance(renamed, dict):
    return set()

  haystack = _normalise(job_text)
  allowed: set[str] = set()

  for source, replacement in renamed.items():
    if not isinstance(replacement, str) or not replacement.strip():
      continue

    if _normalise(source) not in known:
      logger.warning("Ignoring rename of %r - not a skill the candidate lists", source)
      continue

    if _normalise(replacement) not in haystack:
      logger.warning(
        "Ignoring rename %r -> %r: the job description does not use that wording",
        source, replacement,
      )
      continue

    allowed.add(_normalise(replacement))

  return allowed


def _is_supported(entry: str, known: set[str], allowed: set[str]) -> bool:
  key = _normalise(entry)

  if key in known or key in allowed:
    return True

  # `AWS (S3, Lambda)` passes as long as every service named is one the candidate has.
  components = AWS_PATTERN.match(entry.strip())

  return bool(components) and all(
    _normalise(part) in known for part in components.group(1).split(",")
  )


def _trim_to_width(name: str, entries: list[str]) -> list[str]:
  """Drop trailing skills until the line fits.

  The model reliably works out that a section is over budget - it writes `119 of 116` -
  and then reports `remaining 0` and keeps every skill anyway, because revising an
  answer it has already written is not something one-shot generation does. Selection
  stays entirely the prompt's; this only stops an overflowing line from reaching the
  page, and it takes from the end because the prompt orders each section by relevance.
  """
  trimmed = list(entries)

  while len(trimmed) > 1 and len(render_line(name, trimmed)) > MAX_SKILLS_CHARS:
    dropped = trimmed.pop()
    logger.warning("Section %r was over the line: dropped %r", name, dropped)

  return trimmed


def _report_fit(skills: dict[str, list[str]]) -> None:
  for name, entries in skills.items():
    spare = MAX_SKILLS_CHARS - len(render_line(name, entries))

    if name != LANGUAGES_SECTION and spare > MAX_SECTION_SLACK:
      logger.warning("Section %r leaves %s chars unused - the line is underfilled", name, spare)

  logger.info(
    "Selected %s skills sections: %s",
    len(skills),
    ", ".join(f"{name} {len(render_line(name, entries))}/{MAX_SKILLS_CHARS}"
              for name, entries in skills.items()),
  )
