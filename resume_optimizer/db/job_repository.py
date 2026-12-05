from sqlalchemy import text

from resume_optimizer.db.connection import get_session
from resume_optimizer.models.job import Job

class JobRepository:
  # Read-only access to the JobScraper database. This repo never writes to it.

  def get_by_id(self, job_id: int) -> Job | None:
    query = text(
      """
      select oj.id, oj.title, oj.company as company_name, oj.external_id, jd.description
        from open_jobs oj
        join job_descriptions jd on jd.job_id = oj.id
       where oj.id = :job_id
      """
    )

    with get_session() as session:
      row = session.execute(query, {"job_id": job_id}).mappings().first()

    if row is None:
      return None

    if not (row["external_id"] or "").strip():
      raise ValueError(f"JobScraper job_id={job_id} has no external_id")

    return Job(
      source = "jobscraper",
      source_job_id = row["id"],
      external_job_id = row["external_id"].strip(),
      title = row["title"],
      company_name = row["company_name"],
      description = row["description"],
    )
