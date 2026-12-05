import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_highlighted_resume

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "highlight_resume",
    help="Add LaTeX escaping and highlighting to an optimized resume",
  )

  add_job_input_arguments(parser)
  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  highlighted_resume = run_highlighted_resume(job, llm_client)

  if highlighted_resume is None:
    return

  print(f"Highlighted resume stored for job {job.id}")
