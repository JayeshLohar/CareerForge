import argparse
from pathlib import Path

from resume_optimizer.cli.common import load_job

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "add_job",
    help="Store a job in the application database, without parsing or evaluating it",
  )

  parser.add_argument(
    "-sj", "--scraper-job-id",
    type = int,
    help = "Job ID from the JobScraper database, copied into ours",
  )

  parser.add_argument(
    "-fp", "--file-path",
    type = Path,
    help = "Path to the job description file",
  )

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(None, args.file_path, args.scraper_job_id)

  print(f"Job stored as job id {job.id}: {job.title} at {job.company_name}")
