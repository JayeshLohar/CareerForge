import logging

from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.cover_letter import CoverLetter
from resume_optimizer.utils.llm_json import parse_json_response
from resume_optimizer.models.job import Job
from resume_optimizer.models.resume_evaluation import ResumeEvaluation
from resume_optimizer.models.resume_content import ResumeContent

logger = logging.getLogger(__name__)

class CoverLetterWriter:
  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def write(self, job: Job, resume: ResumeContent, evaluation: ResumeEvaluation) -> CoverLetter:
    # Validate that the job description has been parsed
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before writing the cover letter")

    prompt_template = SETTINGS.COVER_LETTER_PROMPT_PATH.read_text(encoding="utf-8")

    prompt = prompt_template.replace("{{OPTIMIZED_RESUME_CONTENT}}", resume.model_dump_json(by_alias = True, indent = 2))
    prompt = prompt.replace("{{PARSED_JOB_DESCRIPTION}}", job.parsed_description.model_dump_json(indent = 2))
    prompt = prompt.replace("{{EVALUATION_RESULT}}", evaluation.model_dump_json(indent = 2))

    logger.info("Writing cover letter using LLM")

    response = self.llm_client.generate(prompt)
    cover_letter = self._parse_response(response)

    logger.info("Cover letter written successfully")

    return cover_letter

  def _parse_response(self, response: str) -> CoverLetter:
    data = parse_json_response(response, "writing the cover letter")

    try:
      return CoverLetter.model_validate(data)
    except Exception as e:
      logger.error("LLM response validation failed for the cover letter")
      raise ValueError("LLM response does not match the cover letter schema") from e
