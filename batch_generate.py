import argparse
import traceback

from sqlalchemy import text

from resume_optimizer.cli import generate_all
from resume_optimizer.db.connection import get_session

QUERY = """
  select id
  from open_jobs
    where 
      lower(title) not like '%%sre%%'
      and lower(title) not like '%%test%%'
      and lower(title) not like '%%devops%%'
  order by id
;
"""

def fetch_scraper_job_ids() -> list[int]:
  with get_session() as session:
    return [row[0] for row in session.execute(text(QUERY)).all()]

def build_args(scraper_job_id: int) -> argparse.Namespace:
  return argparse.Namespace(
    job_id = None,
    file_path = None,
    scraper_job_id = scraper_job_id,
    reparse = False,
    reevaluate = False,
    reselect = False,
    reoptimize = False,
    rehighlight = False,
    rewrite_cover_letter = False,
    style = "a",
  )

def main() -> None:
  scraper_job_ids = fetch_scraper_job_ids()
  print(f"Found {len(scraper_job_ids)} jobs")

  for index, scraper_job_id in enumerate(scraper_job_ids, start = 1):
    print(f"\n===== [{index}/{len(scraper_job_ids)}] scraper job id {scraper_job_id} =====")

    try:
      generate_all.execute(build_args(scraper_job_id))
    except Exception:
      print(f"Failed for scraper job id {scraper_job_id}")
      traceback.print_exc()

if __name__ == "__main__":
  main()
