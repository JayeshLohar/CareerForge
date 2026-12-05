import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_parsed_job

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "parse_job_description",
    help = "Parse a job description",
  )

  add_job_input_arguments(parser)
  parser.set_defaults(handler = execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  parsed_description = run_parsed_job(job, llm_client)
  print("Parsed job description:\n", parsed_description.model_dump_json(indent = 2))
