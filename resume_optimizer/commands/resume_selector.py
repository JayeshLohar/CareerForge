import json
import logging

from resume_optimizer.commands.bullet_selector import BACKEND_SECTION, DATA_SECTION, BulletSelector
from resume_optimizer.commands.skills_selector import SkillsSelector
from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.models.resume_content import ResumeContent

logger = logging.getLogger(__name__)


class ResumeSelector:
  """Selection runs as two focused LLM calls plus a copy.

  Skills and bullets are independent decisions with no shared input, so each gets its
  own prompt and sees only the master content it can actually choose from. Everything
  else - the summary, the Pattern Technology overview, Barclays, the projects, the
  education - is copied verbatim from the master resume here rather than being sent
  through a model and asked to come back unchanged.
  """

  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client
    self.skills_selector = SkillsSelector(llm_client)
    self.bullet_selector = BulletSelector(llm_client)

  def select(self, job: Job, grounded: bool = True) -> ResumeContent:
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before selecting resume content")

    master = json.loads(SETTINGS.MASTER_RESUME_PATH.read_text(encoding = "utf-8"))

    # Bullets first, then skills, because the skills line has to agree with what the
    # experience already claims. A bullet naming AWS SNS and SQS above a skills line
    # reading a bare `AWS` is the resume contradicting itself.
    bullets = self.bullet_selector.select(job)
    skills = self.skills_selector.select(job, bullets, grounded = grounded)

    return self._assemble(master, skills, bullets)

  def _assemble(self, master: dict, skills: dict[str, list[str]], bullets: dict[str, list[str]]) -> ResumeContent:
    pattern = master["Experience"]["Pattern Technology"]

    selected = {
      "Professional Summary": master["Professional Summary"],
      "Skills": skills,
      "Experience": {
        "Pattern Technology": {
          "Overview": pattern["Overview"],
          "Sections": {
            BACKEND_SECTION: {"Bullets": bullets[BACKEND_SECTION]},
            DATA_SECTION: {"Bullets": bullets[DATA_SECTION]},
          },
        },
        "Barclays": master["Experience"]["Barclays"],
      },
      "Projects": master["Projects"],
      "Education": master["Education"],
    }

    try:
      return ResumeContent.model_validate(selected)
    except Exception as e:
      raise ValueError("Assembled resume content does not match the expected schema") from e
