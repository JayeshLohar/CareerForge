from resume_optimizer.config import SETTINGS
from resume_optimizer.utils.llm_json import parse_json_response
from resume_optimizer.models.parsed_job_description import ParsedJobDescription
from resume_optimizer.models.job import Job
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.logging_config import get_logger

logger = get_logger(__name__)

class JobDescriptionParser:
  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def parse(self, job: Job) -> ParsedJobDescription:
    # Caching lives in the pipeline, against the application database.
    logger.info("Generating parsed job description using LLM")

    prompt_template = SETTINGS.PARSE_JOB_DESCRIPTION_PROMPT_PATH.read_text(encoding="utf-8")
    prompt = prompt_template.replace("{{JOB_DESCRIPTION}}", job.description)

    response = self.llm_client.generate(prompt)
    parsed_job_description = self._parse_response(job, response)

    logger.info("Parsed job description generated successfully")

    return parsed_job_description

  def _parse_response(self, job: Job, response: str) -> ParsedJobDescription:
    data = parse_json_response(response, "parsing the job description")

    # Title and company come from the job record, not the LLM
    data["job_title"] = job.title
    data["company_name"] = job.company_name

    try:
      return ParsedJobDescription.model_validate(data)
    except Exception as e:
      logger.error("LLM response validation failed for job description")
      raise ValueError("LLM response does not match the parsed job description schema") from e
