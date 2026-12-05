import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_select, run_select_open_skills

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "select_resume_content",
    help="Select relevant resume content for a job",
  )

  add_job_input_arguments(parser)

  parser.add_argument(
    "-us", "--unrestricted-skills",
    action = "store_true",
    help = "Skip the screening gate and let skills come straight from the job description, "
           "not just master + conditional skills",
  )

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  selected_content = (
    run_select_open_skills(job, llm_client)
    if args.unrestricted_skills
    else run_select(job, llm_client)
  )

  # print("Selected resume content:\n", selected_content.model_dump_json(by_alias = True, indent = 2))
