from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from resume_optimizer.config import SETTINGS

# JobScraper: read-only source of job postings. This repo never writes to it.
jobscraper_engine = create_engine(
  SETTINGS.JOBSCRAPER_DB_URL,
  pool_pre_ping=True,
  pool_recycle=3600,
)

# Application database: owned by this repo. Holds jobs and every pipeline artifact.
app_engine = create_engine(
  SETTINGS.APP_DB_URL,
  pool_pre_ping=True,
  pool_recycle=3600,
)

JobScraperSession = sessionmaker(bind=jobscraper_engine, class_=Session, expire_on_commit=False)
AppSession = sessionmaker(bind=app_engine, class_=Session, expire_on_commit=False)

def get_session() -> Session:
  # JobScraper session, kept for the read-only job lookup
  return JobScraperSession()

def get_app_session() -> Session:
  return AppSession()
