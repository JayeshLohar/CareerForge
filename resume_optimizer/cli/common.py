import logging
import re
from pathlib import Path

from resume_optimizer.db.job_repository import JobRepository
from resume_optimizer.db.job_store import JobStore
from resume_optimizer.db.stages import Stage
from resume_optimizer.models.job import Job

logger = logging.getLogger(__name__)

FILE_SECTIONS = ("JOB_TITLE", "COMPANY_NAME", "EXTERNAL_JOB_ID", "JOB_DESCRIPTION")
# Section headers look like: ---------- JOB_TITLE ----------
SECTION_HEADER_PATTERN = re.compile(r"^-{3,}\s*([A-Z_]+)\s*-{3,}$")

# A refresh flag drops its own artifact and everything downstream of it, so the
# pipeline simply rebuilds whatever is no longer cached.
STAGE_INVALIDATION = {
  "reparse": (
    Stage.PARSED_DESCRIPTION, Stage.MASTER_EVALUATION, Stage.MASTER_EVALUATION_WITH_CONDITIONAL,
    Stage.SELECTED, Stage.OPTIMIZED, Stage.FINAL_EVALUATION, Stage.HIGHLIGHTED, Stage.COVER_LETTER,
    Stage.SELECTED_OPEN_SKILLS, Stage.OPTIMIZED_OPEN_SKILLS, Stage.FINAL_EVALUATION_OPEN_SKILLS,
    Stage.HIGHLIGHTED_OPEN_SKILLS, Stage.COVER_LETTER_OPEN_SKILLS,
  ),
  "reevaluate": (
    Stage.MASTER_EVALUATION, Stage.MASTER_EVALUATION_WITH_CONDITIONAL, Stage.SELECTED,
    Stage.OPTIMIZED, Stage.FINAL_EVALUATION, Stage.HIGHLIGHTED, Stage.COVER_LETTER,
  ),
  "reselect": (
    Stage.SELECTED,
    Stage.OPTIMIZED, Stage.FINAL_EVALUATION, Stage.HIGHLIGHTED, Stage.COVER_LETTER,
    Stage.SELECTED_OPEN_SKILLS, Stage.OPTIMIZED_OPEN_SKILLS, Stage.FINAL_EVALUATION_OPEN_SKILLS,
    Stage.HIGHLIGHTED_OPEN_SKILLS, Stage.COVER_LETTER_OPEN_SKILLS,
  ),
  "reoptimize": (
    Stage.OPTIMIZED, Stage.FINAL_EVALUATION, Stage.HIGHLIGHTED, Stage.COVER_LETTER,
    Stage.OPTIMIZED_OPEN_SKILLS, Stage.FINAL_EVALUATION_OPEN_SKILLS,
    Stage.HIGHLIGHTED_OPEN_SKILLS, Stage.COVER_LETTER_OPEN_SKILLS,
  ),
  "rehighlight": (Stage.HIGHLIGHTED, Stage.HIGHLIGHTED_OPEN_SKILLS),
  "rewrite_cover_letter": (Stage.COVER_LETTER, Stage.COVER_LETTER_OPEN_SKILLS),
}

def invalidate_stages(job: Job, args) -> None:
  arg_map = vars(args)

  stages = {
    stage
    for flag, group in STAGE_INVALIDATION.items()
    if arg_map.get(flag)
    for stage in group
  }

  if not stages:
    return

  ordered = sorted(stages)
  JobStore().clear_artifacts(job.id, ordered)
  job.parsed_description = None if Stage.PARSED_DESCRIPTION in stages else job.parsed_description

  logger.info(
    "Dropped stored artifacts for job %s: %s",
    job.id, ", ".join(stage.name.lower() for stage in ordered),
  )

def add_job_input_arguments(parser) -> None:
  # -h is reserved by argparse for --help, so --rehighlight takes -l
  parser.add_argument(
    "-ji", "--job-id",
    type = int,
    help = "Job ID from our application database",
  )

  parser.add_argument(
    "-sj", "--scraper-job-id",
    type = int,
    help = "Job ID from the JobScraper database, copied into ours on first use",
  )

  parser.add_argument(
    "-fp", "--file-path",
    type = Path,
    help = "Path to the job description file",
  )

  parser.add_argument(
    "-rp", "--reparse",
    action = "store_true",
    help = "Ignore cached parsed description and parse again",
  )

  parser.add_argument(
    "-re", "--reevaluate",
    action = "store_true",
    help = "Ignore cached evaluation and evaluate again",
  )

  parser.add_argument(
    "-rs", "--reselect",
    action = "store_true",
    help = "Ignore cached selected resume content and select again",
  )

  parser.add_argument(
    "-ro", "--reoptimize",
    action = "store_true",
    help = "Ignore cached selection and optimized resume and run them again",
  )

  parser.add_argument(
    "-rh", "--rehighlight",
    action = "store_true",
    help = "Ignore cached highlighted resume and highlight again",
  )

  parser.add_argument(
    "-rc", "--rewrite-cover-letter",
    action = "store_true",
    help = "Ignore cached cover letter and write it again",
  )

  parser.add_argument(
    "-st", "--style",
    default = "a",
    help = "Resume template to render (default: a)",
  )

  parser.add_argument(
    "-p", "--provider",
    choices = ("ollama", "cursor"),
    default = "ollama",
    help = "LLM provider to use for this run (default: ollama)",
  )


def load_job(job_id: int | None, file_path: Path | None, scraper_job_id: int | None = None) -> Job:
  provided = [value for value in (job_id, file_path, scraper_job_id) if value is not None]

  if not provided:
    raise ValueError("One of --job-id, --scraper-job-id or --file-path must be provided")

  if len(provided) > 1:
    raise ValueError("--job-id, --scraper-job-id and --file-path cannot be used together")

  if job_id is not None:
    return _load_from_store(job_id)

  store = JobStore()

  if scraper_job_id is not None:
    existing = store.get_by_source_job_id(scraper_job_id)
    job = existing if existing is not None else _load_from_database(scraper_job_id)
  else:
    job = _load_from_file(file_path)
    existing = store.get_by_external_id(job.external_job_id, job.company_name)

  if existing is not None:
    logger.info("Job already stored as job id %s", existing.id)
    return existing

  # Copy the posting into our database on first use; every stage keys on our id
  return store.upsert(job)


def _load_from_store(job_id: int) -> Job:
  logger.info("Loading job from the application database with id=%s", job_id)

  job = JobStore().get_by_id(job_id)

  if job is None:
    raise ValueError(f"Job not found in the application database for id={job_id}")

  logger.info("Job found: %s at %s", job.title, job.company_name)

  return job


def _load_from_database(scraper_job_id: int) -> Job:
  logger.info("Fetching job data from JobScraper with job_id=%s", scraper_job_id)

  job = JobRepository().get_by_id(scraper_job_id)

  if job is None:
    raise ValueError(f"Job not found in JobScraper for job_id={scraper_job_id}")

  logger.info("Job found: %s at %s", job.title, job.company_name)

  return job


def _load_from_file(file_path: Path) -> Job:
  logger.info("Loading job description from file: %s", file_path)

  if not file_path.exists():
    raise ValueError(f"Job description file not found: {file_path}")

  if not file_path.is_file():
    raise ValueError(f"Path is not a file: {file_path}")

  sections = {name: "" for name in FILE_SECTIONS}
  seen_sections: list[str] = []
  current_section = None

  with open(file_path, "r", encoding="utf-8") as file:
    for line in file:
      stripped = line.strip()

      header = SECTION_HEADER_PATTERN.match(stripped)
      if header:
        name = header.group(1)

        if name not in sections:
          raise ValueError(f"Unknown section '{name}' in {file_path}")

        if name in seen_sections:
          raise ValueError(f"Duplicate section '{name}' in {file_path}")

        seen_sections.append(name)
        current_section = name
        continue

      if current_section:
        if sections[current_section]:
          sections[current_section] += "\n"
        sections[current_section] += line.rstrip("\n")

  if seen_sections != list(FILE_SECTIONS):
    expected = ", ".join(FILE_SECTIONS)
    raise ValueError(f"Sections in {file_path} must appear exactly once in this order: {expected}")

  for required in FILE_SECTIONS:
    if not sections[required].strip():
      raise ValueError(f"{required} is missing or empty in {file_path}")

  external_job_id = sections["EXTERNAL_JOB_ID"].strip()

  logger.info(
    "Job description loaded from file: %s at %s (external id %s)",
    sections["JOB_TITLE"].strip(), sections["COMPANY_NAME"].strip(), external_job_id,
  )

  return Job(
    source = "file",
    source_ref = str(file_path),
    external_job_id = external_job_id,
    title = sections["JOB_TITLE"].strip(),
    company_name = sections["COMPANY_NAME"].strip(),
    description = sections["JOB_DESCRIPTION"].strip(),
  )
