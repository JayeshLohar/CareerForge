from pydantic import BaseModel

from resume_optimizer.models.parsed_job_description import ParsedJobDescription

class Job(BaseModel):
  id: int | None = None                # our jobs.id
  external_job_id: str                 # id shown on the careers page, required
  source: str = "file"                 # 'jobscraper' | 'file'
  source_job_id: int | None = None     # open_jobs.id, traceability only
  source_ref: str | None = None        # file path for file jobs

  title: str = ""
  company_name: str = ""
  description: str = ""

  status: str = "new"
  screening_score: int | None = None
  final_score: int | None = None

  parsed_description: ParsedJobDescription | None = None
