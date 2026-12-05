import logging
from resume_optimizer.models.resume_content import ResumeContent
from resume_optimizer.utils.llm_json import parse_json_response
from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.models.resume_evaluation import ResumeEvaluation

logger = logging.getLogger(__name__)

class ResumeEvaluator:
  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client

  def evaluate(self, job: Job, resume_content: ResumeContent) -> ResumeEvaluation:
    # Check if the job description has been parsed
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before evaluating the resume")

    logger.info("Evaluating resume against parsed job description")
    prompt_template = SETTINGS.EVALUATE_RESUME_PROMPT_PATH.read_text(encoding="utf-8")

    prompt = prompt_template.replace("{{MASTER_RESUME}}", resume_content.model_dump_json(by_alias = True, indent = 2))
    prompt = prompt.replace("{{PARSED_JOB_DESCRIPTION}}", job.parsed_description.model_dump_json(indent=2))
    # logger.info("Prompt sent to LLM for resume evaluation:\n%s\n%s", prompt, '-' * 100)

    response = self.llm_client.generate(prompt)
    evaluation_response = self._parse_response(response)

    logger.info("Resume evaluation completed successfully")
    # logger.info("Evaluation results:\n%s\n%s", evaluation_response.model_dump_json(indent=2), '-' * 100)

    return evaluation_response

  def _parse_response(self, response: str,) -> ResumeEvaluation:
    data = parse_json_response(response, "evaluating the resume")

    try:
      return ResumeEvaluation.model_validate(data)
    except Exception as e:
      logger.error("LLM response validation failed for resume evaluation")
      raise ValueError("LLM response does not match the resume evaluation schema") from e