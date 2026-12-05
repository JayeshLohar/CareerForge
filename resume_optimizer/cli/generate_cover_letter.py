import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.commands.cover_letter_renderer import CoverLetterRenderer
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import run_cover_letter
from resume_optimizer.utils.resume_output import get_cover_letter_output_path

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "generate_cover_letter",
    help="Render a cover letter into a PDF",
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

  pdf_path = get_cover_letter_output_path(job.company_name, job.title, job.id, stage = "cover_letter_pdf", extension = "pdf")
  built_pdf = CoverLetterRenderer().build_pdf(cover_letter, job.company_name, job.title, pdf_path)

  if built_pdf is None:
    print(f"pdflatex not found. LaTeX source written to: {pdf_path.with_suffix('.tex')}")
    return

  print(f"Cover letter PDF saved to: {built_pdf}")
