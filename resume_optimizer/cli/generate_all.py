import argparse

from resume_optimizer.cli.common import add_job_input_arguments, load_job, invalidate_stages
from resume_optimizer.commands.cover_letter_renderer import CoverLetterRenderer
from resume_optimizer.commands.resume_renderer import ResumeRenderer
from resume_optimizer.llm.factory import create_llm_client
from resume_optimizer.pipeline import (
  run_cover_letter,
  run_cover_letter_open_skills,
  run_highlighted_resume,
  run_highlighted_resume_open_skills,
)
from resume_optimizer.utils.resume_output import get_resume_output_path, get_cover_letter_output_path

def register(subparsers) -> None:
  parser = subparsers.add_parser(
    "generate_all",
    help="Render both the resume and the cover letter to PDF",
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
    resume = run_highlighted_resume_open_skills(job, llm_client)
    if resume is None:
      return

    cover_letter = run_cover_letter_open_skills(job, llm_client)
    if cover_letter is None:
      return

    # Distinct filename so this never overwrites the default path's PDF for the same job.
    pdf_title = f"{job.title} (Open Skills)"
  else:
    resume = run_highlighted_resume(job, llm_client)
    if resume is None:
      return

    cover_letter = run_cover_letter(job, llm_client)
    if cover_letter is None:
      return

    pdf_title = job.title

  resume_pdf_path = get_resume_output_path(job.company_name, pdf_title, job.id, stage = "resume_pdf", extension = "pdf")
  resume_pdf = ResumeRenderer(args.style).build_pdf(resume, resume_pdf_path)

  letter_pdf_path = get_cover_letter_output_path(job.company_name, pdf_title, job.id, stage = "cover_letter_pdf", extension = "pdf")
  letter_pdf = CoverLetterRenderer().build_pdf(cover_letter, job.company_name, job.title, letter_pdf_path)

  print()
  print(f"Resume:       {resume_pdf or resume_pdf_path.with_suffix('.tex')}")
  print(f"Cover letter: {letter_pdf or letter_pdf_path.with_suffix('.tex')}")

  if resume_pdf is None or letter_pdf is None:
    print("pdflatex not found, so LaTeX sources were written instead of PDFs.")
