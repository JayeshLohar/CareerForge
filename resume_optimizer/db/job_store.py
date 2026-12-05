import logging

from sqlalchemy import text

from resume_optimizer.db.connection import get_app_session
from resume_optimizer.db.stages import Stage
from resume_optimizer.models.job import Job
from resume_optimizer.models.parsed_job_description import ParsedJobDescription

logger = logging.getLogger(__name__)


class JobStore:
  JOB_COLUMNS = """
    j.id, j.external_job_id, j.source, j.source_job_id, j.source_ref,
    j.title, j.company_name, j.description, j.status, j.screening_score, j.final_score,
    a.payload as parsed_payload
  """

  def get_by_id(self, job_id: int) -> Job | None:
    query = text(
      f"""
      select {self.JOB_COLUMNS}
        from jobs j
        left join job_artifacts a
          on a.job_id = j.id and a.stage_id = :stage_id
       where j.id = :job_id
      """
    )

    with get_app_session() as session:
      row = session.execute(
        query,
        {"job_id": job_id, "stage_id": int(Stage.PARSED_DESCRIPTION)},
      ).mappings().first()

    return self._job_from_row(row) if row else None

  def get_by_external_id(self, external_job_id: str, company_name: str) -> Job | None:
    query = text(
      f"""
      select {self.JOB_COLUMNS}
        from jobs j
        left join job_artifacts a
          on a.job_id = j.id and a.stage_id = :stage_id
       where j.external_job_id = :external_job_id and j.company_name = :company_name
      """
    )

    with get_app_session() as session:
      row = session.execute(
        query,
        {
          "external_job_id": external_job_id,
          "company_name": company_name,
          "stage_id": int(Stage.PARSED_DESCRIPTION),
        },
      ).mappings().first()

    return self._job_from_row(row) if row else None

  def get_by_source_job_id(self, source_job_id: int) -> Job | None:
    query = text(
      f"""
      select {self.JOB_COLUMNS}
        from jobs j
        left join job_artifacts a
          on a.job_id = j.id and a.stage_id = :stage_id
       where j.source_job_id = :source_job_id
      """
    )

    with get_app_session() as session:
      row = session.execute(
        query,
        {"source_job_id": source_job_id, "stage_id": int(Stage.PARSED_DESCRIPTION)},
      ).mappings().first()

    return self._job_from_row(row) if row else None

  def _job_from_row(self, row) -> Job:
    data = dict(row)
    payload = data.pop("parsed_payload", None)
    job = Job(**data)

    if payload:
      job.parsed_description = ParsedJobDescription.model_validate_json(payload)

    return job

  def upsert(self, job: Job) -> Job:
    # Identity is (external_job_id, company_name), so re-ingesting the same posting
    # reuses its row and keeps every artifact already built for it.
    existing = self.get_by_external_id(job.external_job_id, job.company_name)

    if existing is not None:
      job.id = existing.id
      job.status = existing.status
      job.screening_score = existing.screening_score
      job.final_score = existing.final_score
      job.parsed_description = existing.parsed_description

      logger.info("Job already stored as job id %s", job.id)

      return job

    query = text(
      """
      insert into jobs (
        external_job_id, source, source_job_id, source_ref,
        company_name, title, description
      )
      values (
        :external_job_id, :source, :source_job_id, :source_ref,
        :company_name, :title, :description
      )
      """
    )

    with get_app_session() as session:
      result = session.execute(
        query,
        {
          "external_job_id": job.external_job_id,
          "source": job.source,
          "source_job_id": job.source_job_id,
          "source_ref": job.source_ref,
          "company_name": job.company_name,
          "title": job.title,
          "description": job.description,
        },
      )
      session.commit()
      job.id = result.lastrowid

    logger.info("Stored job as job id %s", job.id)

    return job

  def update_status(self, job_id: int, status: str) -> None:
    with get_app_session() as session:
      session.execute(
        text("update jobs set status = :status where id = :job_id"),
        {"status": status, "job_id": job_id},
      )
      session.commit()

  def update_score(self, job_id: int, column: str, score: int) -> None:
    if column not in ("screening_score", "final_score"):
      raise ValueError(f"Unknown score column: {column}")

    with get_app_session() as session:
      session.execute(
        text(f"update jobs set {column} = :score where id = :job_id"),
        {"score": score, "job_id": job_id},
      )
      session.commit()

  def get_artifact(self, job_id: int, stage: Stage) -> str | None:
    query = text(
      "select payload from job_artifacts where job_id = :job_id and stage_id = :stage_id"
    ).bindparams(job_id = job_id, stage_id = int(stage))

    print("Query:", query.compile(compile_kwargs={"literal_binds": True}))

    with get_app_session() as session:
      row = session.execute(query).mappings().first()

    return row["payload"] if row else None

  def save_artifact(self, job_id: int, stage: Stage, payload: str, model: str | None = None) -> None:
    # Re-running a stage replaces its row rather than accumulating versions
    query = text(
      """
      insert into job_artifacts (job_id, stage_id, payload, model)
      values (:job_id, :stage_id, :payload, :model)
      on duplicate key update payload = values(payload), model = values(model)
      """
    )

    with get_app_session() as session:
      session.execute(
        query,
        {"job_id": job_id, "stage_id": int(stage), "payload": payload, "model": model},
      )
      session.commit()

  def clear_artifacts(self, job_id: int, stages: list[Stage]) -> None:
    if not stages:
      return

    ids = [int(stage) for stage in stages]
    placeholders = ", ".join(f":s{index}" for index in range(len(ids)))
    params = {f"s{index}": value for index, value in enumerate(ids)}
    params["job_id"] = job_id

    with get_app_session() as session:
      session.execute(
        text(f"delete from job_artifacts where job_id = :job_id and stage_id in ({placeholders})"),
        params,
      )
      session.commit()
