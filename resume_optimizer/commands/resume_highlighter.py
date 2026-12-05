import logging

from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.models.resume_content import ResumeContent
from resume_optimizer.utils.llm_json import parse_json_response

logger = logging.getLogger(__name__)

class ResumeHighlighter:
  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def highlight(self, job: Job, resume: ResumeContent) -> ResumeContent:
    # Validate that the job description has been parsed
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before highlighting the resume")

    prompt_template = SETTINGS.HIGHLIGHT_RESUME_PROMPT_PATH.read_text(encoding="utf-8")

    prompt = prompt_template.replace("{{OPTIMIZED_RESUME_CONTENT}}", resume.model_dump_json(by_alias = True, indent = 2))
    prompt = prompt.replace("{{PARSED_JOB_DESCRIPTION}}", job.parsed_description.model_dump_json(indent = 2))

    logger.info("Highlighting resume content using LLM")
    response = self.llm_client.generate(prompt)
    # print("\n\nLLM response for highlighting:", response, "\n\n")

    highlighted_resume = self._parse_response(response)
    logger.info("Resume highlighting completed successfully")

    return highlighted_resume

  def _parse_response(self, response: str) -> ResumeContent:
    # A single backslash in the highlight markup is a common cause of failure here
    data = parse_json_response(response, "highlighting the resume")

    try:
      return ResumeContent.model_validate(data)
    except Exception as e:
      logger.error("LLM response validation failed for resume highlighting")
      raise ValueError("LLM response does not match the resume content schema") from e
