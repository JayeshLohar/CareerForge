import argparse

from resume_optimizer.cli.init_db import register as register_init_db
from resume_optimizer.cli.add_job import register as register_add_job
from resume_optimizer.cli.parse_job_description import register as register_parse_job_description
from resume_optimizer.cli.evaluate_resume import register as register_evaluate_resume
from resume_optimizer.cli.select_resume_content import register as register_select_resume_content
from resume_optimizer.cli.optimize_resume import register as register_optimize_resume
from resume_optimizer.cli.highlight_resume import register as register_highlight_resume
from resume_optimizer.cli.generate_resume import register as register_generate_resume
from resume_optimizer.cli.cover_letter import register as register_cover_letter
from resume_optimizer.cli.generate_cover_letter import register as register_generate_cover_letter
from resume_optimizer.cli.generate_all import register as register_generate_all

def main() -> None:
  # Logging is configured by logging_config.get_logger, which runs at import time
  parser = argparse.ArgumentParser(
    prog="resume_optimizer",
    description="Resume optimizer CLI",
  )

  subparsers = parser.add_subparsers(
    dest="command",
    required=True,
  )

  register_init_db(subparsers)
  register_add_job(subparsers)
  register_parse_job_description(subparsers)
  register_evaluate_resume(subparsers)
  register_select_resume_content(subparsers)
  register_optimize_resume(subparsers)
  register_highlight_resume(subparsers)
  register_generate_resume(subparsers)
  register_cover_letter(subparsers)
  register_generate_cover_letter(subparsers)
  register_generate_all(subparsers)

  args = parser.parse_args()
  args.handler(args)

if __name__ == "__main__":
  main()