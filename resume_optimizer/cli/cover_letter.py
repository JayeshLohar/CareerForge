import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_cover_letter

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "cover_letter",
    help="Write a cover letter for a job",
  )

  add_job_input_arguments(parser)
  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  cover_letter = run_cover_letter(job, llm_client)

  if cover_letter is None:
    return

  print()
  print(cover_letter.greeting)
  print()

  for paragraph in cover_letter.paragraphs:
    print(paragraph)
    print()

  print(cover_letter.closing)
