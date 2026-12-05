import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_master_evaluate, run_master_evaluate_with_conditional

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "evaluate_resume",
    help="Evaluate resume against a job description",
  )

  add_job_input_arguments(parser)

  parser.add_argument(
    "-wc", "--with-conditional",
    action = "store_true",
    help = "Score against master resume + conditional skills instead of master alone",
  )

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  evaluation = (
    run_master_evaluate_with_conditional(job, llm_client)
    if args.with_conditional
    else run_master_evaluate(job, llm_client)
  )

  print("Resume evaluation result:\n", evaluation.model_dump_json(indent = 2))
