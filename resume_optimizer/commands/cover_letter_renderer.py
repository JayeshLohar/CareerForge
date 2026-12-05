import logging
from pathlib import Path

from resume_optimizer.commands.resume_renderer import compile_pdf, escape_latex_text
from resume_optimizer.config import SETTINGS
from resume_optimizer.models.cover_letter import CoverLetter

logger = logging.getLogger(__name__)

class CoverLetterRenderer:
  def __init__(self):
    self.template_path = SETTINGS.COVER_LETTER_TEMPLATE

  def render(self, letter: CoverLetter, company_name: str, job_title: str) -> str:
    template = self.template_path.read_text(encoding="utf-8")

    slots = {
      "{{COMPANY_NAME}}": escape_latex_text(company_name),
      "{{JOB_TITLE}}": escape_latex_text(job_title),
      "{{GREETING}}": escape_latex_text(letter.greeting),
      "{{PARAGRAPHS}}": "\n\n".join(escape_latex_text(paragraph) for paragraph in letter.paragraphs),
      "{{CLOSING}}": escape_latex_text(letter.closing),
    }

    for placeholder, value in slots.items():
      template = template.replace(placeholder, value)

    return template

  def build_pdf(self, letter: CoverLetter, company_name: str, job_title: str, pdf_path: Path) -> Path | None:
    pdf_path.parent.mkdir(parents = True, exist_ok = True)

    tex_path = pdf_path.with_suffix(".tex")
    tex_path.write_text(self.render(letter, company_name, job_title), encoding="utf-8")

    logger.info("LaTeX source written to %s", tex_path)

    return compile_pdf(tex_path, pdf_path)
