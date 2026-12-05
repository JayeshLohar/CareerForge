import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_optimize, run_optimize_open_skills

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "optimize_resume",
    help="Optimize resume for a job",
  )

  add_job_input_arguments(parser)

  parser.add_argument(
    "-us", "--unrestricted-skills",
    action = "store_true",
    help = "Gate on the open-skills selection instead of the master resume, and let skills come straight from the job description, "
           "not just master + conditional skills",
  )

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  if args.unrestricted_skills:
    best_resume = run_optimize_open_skills(job, llm_client)

    if best_resume is None:
      return

    print("Best resume content:", best_resume.model_dump_json(indent=2))
    print(f"Optimized resume (open skills) stored for job {job.id}")
    return

  best_resume = run_optimize(job, llm_client)

  if best_resume is None:
    return

  print("Best resume content:", best_resume.model_dump_json(indent=2))
  print(f"Optimized resume stored for job {job.id} (score {job.final_score})")
