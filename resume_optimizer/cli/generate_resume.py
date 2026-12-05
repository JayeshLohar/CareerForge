import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.commands.resume_renderer import ResumeRenderer
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_highlighted_resume
from resume_optimizer.utils.resume_output import get_resume_output_path

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "generate_resume",
    help="Render a highlighted resume into a PDF",
  )

  add_job_input_arguments(parser)

  parser.set_defaults(handler=execute)

def execute(args: argparse.Namespace) -> None:
  job = load_job(args.job_id, args.file_path, args.scraper_job_id)
  invalidate_stages(job, args)
  llm_client = create_llm_client(args.provider)

  resume = run_highlighted_resume(job, llm_client)
  if resume is None:
    return

  pdf_path = get_resume_output_path(job.company_name, job.title, job.id, stage = "resume_pdf", extension = "pdf")
  built_pdf = ResumeRenderer(args.style).build_pdf(resume, pdf_path)

  if built_pdf is None:
    print(f"pdflatex not found. LaTeX source written to: {pdf_path.with_suffix('.tex')}")
    return

  print(f"Resume PDF saved to: {built_pdf}")
