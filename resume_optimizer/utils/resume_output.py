import json
import logging
import re
from pathlib import Path

from resume_optimizer.config import SETTINGS
from resume_optimizer.models.resume_content import ResumeContent

logger = logging.getLogger(__name__)

# Resume and cover letter JSON live in the application database. Only the rendered
# PDFs are written to disk, so these are the remaining output stages.
STAGE_DIRS = {
  "resume_pdf": SETTINGS.RESUME_PDF_DIR,
  "cover_letter_pdf": SETTINGS.COVER_LETTER_PDF_DIR,
}

def get_resume_output_path(company_name: str, job_title: str, job_id: int, stage: str = "resume_pdf", extension: str = "pdf") -> Path:
  if stage not in STAGE_DIRS:
    raise ValueError(f"Unknown output stage: {stage}")

  company = _sanitize_name(company_name)
  title = _sanitize_name(job_title)

  return STAGE_DIRS[stage] / company / f"{job_id}_{title}_resume.{extension}"

def get_cover_letter_output_path(company_name: str, job_title: str, job_id: int, stage: str = "resume_pdf", extension: str = "pdf") -> Path:
  if stage not in STAGE_DIRS:
    raise ValueError(f"Unknown output stage: {stage}")

  company = _sanitize_name(company_name)
  title = _sanitize_name(job_title)

  return STAGE_DIRS[stage] / company / f"{job_id}_{title}_letter.{extension}"


def load_resume(resume_path: Path) -> ResumeContent | None:
  # Used for the master resume on disk
  if not resume_path.exists():
    return None

  try:
    data = json.loads(resume_path.read_text(encoding="utf-8"))
  except json.JSONDecodeError as e:
    logger.error("Invalid JSON in %s", resume_path)
    raise ValueError(f"Invalid JSON while reading {resume_path}") from e

  try:
    return ResumeContent.model_validate(data)
  except Exception as e:
    logger.error("Resume content in %s does not match the expected schema", resume_path)
    raise ValueError(f"Resume content in {resume_path} does not match the expected schema") from e


def _sanitize_name(value: str) -> str:
  value = value.strip().lower()
  value = re.sub(r"[^a-z0-9]+", "_", value)

  return value.strip("_")
