-- CareerForge application database: resume_optimizer (MySQL).
--
-- This database is owned by this repo. The JobScraper database is read-only:
-- a job is copied in here on first use, and every stage keys on jobs.id afterwards.
--
-- Stored here: the artifacts that cost an LLM call.
-- Not stored here: .tex and .pdf, which are deterministic renders of the
-- highlighted resume plus a template, and are regenerated on demand.

-- Prerequisite, run once as a privileged user:
--   CREATE DATABASE resume_optimizer CHARACTER SET utf8mb4;
--   CREATE USER 'resume_app'@'localhost' IDENTIFIED BY '<password>';
--   GRANT ALL PRIVILEGES ON resume_optimizer.* TO 'resume_app'@'localhost';
--   GRANT SELECT           ON jobscraper.*     TO 'resume_app'@'localhost';
--
-- Then `python3 -m resume_optimizer init_db` applies everything below.


-- ---------------------------------------------------------------------------
-- stages: the pipeline steps that produce an artifact
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stages (
  id    TINYINT UNSIGNED NOT NULL,
  name  VARCHAR(32)      NOT NULL,

  PRIMARY KEY (id),
  UNIQUE KEY uq_stages_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT IGNORE INTO stages (id, name) VALUES
  (1, 'parsed_description'),
  (2, 'master_evaluation'),         -- master resume scored against the job (the gate)
  (3, 'selected'),
  (4, 'optimized'),
  (5, 'final_evaluation'),   -- optimized resume scored (the result)
  (6, 'highlighted'),
  (7, 'cover_letter'),
  (8, 'master_eval_with_conditional'),  -- master resume + conditional skills scored against the job (alternate gate)
  (9, 'selected_open_skills'),         -- third path: skills selected without the master/conditional gate
  (10, 'optimized_open_skills'),
  (11, 'final_evaluation_open_skills'),
  (12, 'highlighted_open_skills'),
  (13, 'cover_letter_open_skills');


-- ---------------------------------------------------------------------------
-- jobs: one row per distinct job posting, whatever its source
--
-- A posting is identified by (external_job_id, company_name): the id shown on
-- the careers page is required for every source.
--
-- screening_score and final_score are job-level facts about the job's journey,
-- so they live here rather than on the artifact rows.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS jobs (
  id               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,

  source           ENUM('jobscraper', 'file') NOT NULL,
  external_job_id  VARCHAR(190)    NOT NULL,               -- careers-page id
  source_job_id    BIGINT          NULL,                   -- open_jobs.id, traceability only
  source_ref       VARCHAR(512)    NULL,                   -- file path for file jobs

  company_name     VARCHAR(190)    NOT NULL,
  title            VARCHAR(300)    NOT NULL,
  description      MEDIUMTEXT      NOT NULL,

  status           ENUM('new', 'rejected', 'optimized') NOT NULL DEFAULT 'new',
  screening_score  TINYINT UNSIGNED NULL,   -- master resume score, the gate
  final_score      TINYINT UNSIGNED NULL,   -- best optimized score

  created_at       TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP       NOT NULL DEFAULT CURRENT_TIMESTAMP
                                   ON UPDATE CURRENT_TIMESTAMP,

  PRIMARY KEY (id),
  UNIQUE KEY uq_jobs_external_company (external_job_id, company_name),
  KEY idx_jobs_status (status),
  KEY idx_jobs_status_final_score (status, final_score),
  KEY idx_jobs_source_job_id (source_job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ---------------------------------------------------------------------------
-- job_artifacts: one row per (job, stage). Re-running a stage replaces its row.
--
-- payload is LONGTEXT, not JSON, on purpose. MySQL's JSON type reorders object
-- keys, which would scramble the Skills section order and swap the Pattern
-- Technology sections, both of which the renderer reads positionally.
-- LONGTEXT stores the model's output byte for byte.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS job_artifacts (
  job_id      BIGINT UNSIGNED  NOT NULL,
  stage_id    TINYINT UNSIGNED NOT NULL,

  payload     LONGTEXT         NOT NULL,   -- the stage model's JSON, key order preserved
  model       VARCHAR(64)      NULL,       -- LLM that produced it

  created_at  TIMESTAMP        NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  TIMESTAMP        NOT NULL DEFAULT CURRENT_TIMESTAMP
                               ON UPDATE CURRENT_TIMESTAMP,

  PRIMARY KEY (job_id, stage_id),
  CONSTRAINT fk_artifacts_job   FOREIGN KEY (job_id)   REFERENCES jobs (id)   ON DELETE CASCADE,
  CONSTRAINT fk_artifacts_stage FOREIGN KEY (stage_id) REFERENCES stages (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
