import logging
import re
import shutil
import subprocess
from pathlib import Path

from pypdf import PdfReader

from resume_optimizer.config import SETTINGS
from resume_optimizer.models.resume_content import BulletContent, PatternTechnologyContent, ResumeContent

logger = logging.getLogger(__name__)

# Text values arrive unescaped from the highlighting stage (the LLM only adds
# **term** markers); everything else is escaped here. JSON keys are never escaped,
# because the pipeline looks sections up by their unescaped names.
LATEX_ESCAPES = {
  "\\": r"\textbackslash{}",
  "&": r"\&",
  "%": r"\%",
  "$": r"\$",
  "#": r"\#",
  "_": r"\_",
  "{": r"\{",
  "}": r"\}",
  "~": r"\textasciitilde{}",
  "^": r"\textasciicircum{}",
}

def escape_latex(value: str) -> str:
  # Full escaping, for JSON keys. Keys never carry LaTeX markup.
  return "".join(LATEX_ESCAPES.get(character, character) for character in value)

# Characters that must be escaped in body text. Body text never carries LaTeX markup
# of its own (no backslashes, no braces) because the highlighting stage is forbidden
# from emitting either, so a plain substitution is safe here.
UNESCAPED_IN_TEXT = re.compile(r"([&%$#_])")

def escape_latex_text(value: str) -> str:
  value = UNESCAPED_IN_TEXT.sub(r"\\\1", value)
  value = value.replace("~", r"\textasciitilde{}")
  value = value.replace("^", r"\textasciicircum{}")

  return value

# The highlighting stage marks terms with **term** instead of \textbf{term} so that a
# raw LLM response can be parsed as JSON without backslash-escaping headaches (a lone
# \t in JSON silently decodes to a tab character). Escaping must run first so that any
# special characters inside a highlighted term are handled before the braces appear.
BOLD_MARKER = re.compile(r"\*\*(.+?)\*\*")

def apply_highlight_markup(value: str) -> str:
  return BOLD_MARKER.sub(r"\\textbf{\1}", value)

# Tighter spacing for a resume that runs onto a second page. Applied to the rendered
# source, never the template; a line a style does not have is simply left alone.
COMPACT_SPACING = {
  # Both styles
  "top=0.6cm, bottom=0.6cm": "top=0.5cm, bottom=0.5cm",
  r"\vspace{4pt}": r"\vspace{3pt}",
  # Style A: section heading spacing
  r"\titlespacing{\section}{0pt}{7pt}{3pt}": r"\titlespacing{\section}{0pt}{6pt}{3pt}",
  # Style B: \sectiondivider's space above and below (the trailing % sets them apart
  # from body \vspace lines), and the gap before Barclays. The divider runs once per
  # section, so each point here is worth about five on the page; 1pt cuts left the
  # COEP line on page two, and 6pt/3pt is the smallest that brings it back.
  r"\par\vspace{8pt}%": r"\par\vspace{6pt}%",
  r"\vspace{5pt}%": r"\vspace{3pt}%",
  "\\vspace{5pt}\n": "\\vspace{4pt}\n",
}

# One pass, so a value one rule produces is never picked up by another (5pt -> 4pt
# must not then become 3pt). Longest first, so `\vspace{5pt}%` wins over a shorter key.
COMPACT_PATTERN = re.compile(
  "|".join(re.escape(original) for original in sorted(COMPACT_SPACING, key = len, reverse = True))
)

# The XII and X entries, between marker comments in each template. Dropping them
# comments the lines out rather than deleting them, so the .tex still shows them.
SCHOOL_EDUCATION = re.compile(r"(% BEGIN SCHOOL EDUCATION[^\n]*\n)(.*?)(% END SCHOOL EDUCATION)", re.S)

# Tried in order until the resume fits on one page: (description, compact, coep_only).
# If none fits, the last one is what stays on disk.
LAYOUTS = (
  ("original layout", False, False),
  ("tighter spacing", True, False),
  ("COEP education only", False, True),
  ("tighter spacing and COEP education only", True, True),
)


def compile_pdf(tex_path: Path, pdf_path: Path) -> Path | None:
  # Returns None when no LaTeX toolchain is installed, leaving the .tex in place.
  if shutil.which("pdflatex") is None:
    logger.warning("pdflatex is not installed; wrote the .tex source only")
    return None

  result = subprocess.run(
    [
      "pdflatex",
      "-interaction=nonstopmode",
      "-halt-on-error",
      f"-output-directory={pdf_path.parent}",
      str(tex_path),
    ],
    capture_output = True,
    text = True,
  )

  if result.returncode != 0:
    logger.error("pdflatex failed:\n%s", _last_lines(result.stdout))
    raise RuntimeError(f"pdflatex failed for {tex_path}. See the log next to the .tex file.")

  # pdflatex leaves these next to the PDF on every run
  for suffix in (".aux", ".log", ".out"):
    tex_path.with_suffix(suffix).unlink(missing_ok = True)

  return pdf_path

class ResumeRenderer:
  def __init__(self, style: str = "a"):
    if style not in SETTINGS.RESUME_TEMPLATES:
      raise ValueError(f"Unknown resume style: {style}. Available: {', '.join(SETTINGS.RESUME_TEMPLATES)}")

    self.template_path = SETTINGS.RESUME_TEMPLATES[style]

  def render(self, resume: ResumeContent, compact: bool = False, coep_only: bool = False) -> str:
    template = self.template_path.read_text(encoding="utf-8")

    # Layout changes go first, while the template is still only template text: a bullet
    # that happened to contain one of these strings must never be rewritten.
    if compact:
      template = COMPACT_PATTERN.sub(lambda match: COMPACT_SPACING[match.group(0)], template)

    if coep_only:
      template = _comment_out_school_education(template)

    for placeholder, value in self._build_slots(resume).items():
      template = template.replace(placeholder, value)

    return template

  def build_pdf(self, resume: ResumeContent, pdf_path: Path) -> Path | None:
    pdf_path.parent.mkdir(parents = True, exist_ok = True)

    tex_path = pdf_path.with_suffix(".tex")

    for description, compact, coep_only in LAYOUTS:
      tex_path.write_text(self.render(resume, compact, coep_only), encoding="utf-8")

      logger.info("LaTeX source written to %s (%s)", tex_path, description)

      built_pdf = compile_pdf(tex_path, pdf_path)
      if built_pdf is None:
        return None

      pages = _page_count(built_pdf)
      if pages == 1:
        logger.info("Resume fits on one page with the %s", description)
        return built_pdf

      logger.info("Resume runs to %s pages with the %s", pages, description)

    logger.warning("Resume still runs past one page after every layout fallback")

    return built_pdf

  def _build_slots(self, resume: ResumeContent) -> dict[str, str]:
    pattern, barclays = self._split_experience(resume)
    backend, data = self._pattern_sections(pattern)
    ai_project, pricing_project = self._projects(resume)

    return {
      "{{SUMMARY}}": escape_latex_text(resume.professional_summary),
      "{{SKILLS}}": self._render_skills(resume.skills),
      "{{PATTERN_INTRO}}": apply_highlight_markup(escape_latex_text(pattern.overview)),
      "{{BACKEND_HEADING}}": escape_latex(backend[0]),
      "{{BACKEND_BULLETS}}": self._render_bullets(backend[1]),
      "{{DATA_HEADING}}": escape_latex(data[0]),
      "{{DATA_BULLETS}}": self._render_bullets(data[1]),
      "{{BARCLAYS_BULLETS}}": self._render_bullets(barclays.bullets),
      "{{AI_PROJECT_HEADING}}": escape_latex(ai_project[0]),
      "{{AI_BULLETS}}": self._render_bullets(ai_project[1].bullets),
      "{{PRICING_PROJECT_HEADING}}": escape_latex(pricing_project[0]),
      "{{PRICING_BULLETS}}": self._render_bullets(pricing_project[1].bullets),
    }

  def _split_experience(self, resume: ResumeContent) -> tuple[PatternTechnologyContent, BulletContent]:
    pattern = None
    barclays = None

    for entry in resume.experience.values():
      if isinstance(entry, PatternTechnologyContent):
        pattern = entry
      else:
        barclays = entry

    if pattern is None:
      raise ValueError("Resume is missing the Pattern Technology experience")

    if barclays is None:
      raise ValueError("Resume is missing the Barclays experience")

    return pattern, barclays

  def _pattern_sections(self, pattern: PatternTechnologyContent) -> tuple[tuple[str, list[str]], tuple[str, list[str]]]:
    # The templates expect backend first and data second, which is the order the
    # selection and optimization stages preserve.
    sections = [(name, content.bullets) for name, content in pattern.sections.items()]

    if len(sections) != 2:
      raise ValueError(f"Expected 2 Pattern Technology sections, found {len(sections)}")

    return sections[0], sections[1]

  def _projects(self, resume: ResumeContent) -> tuple[tuple[str, BulletContent], tuple[str, BulletContent]]:
    projects = list(resume.projects.items())

    if len(projects) != 2:
      raise ValueError(f"Expected 2 projects, found {len(projects)}")

    return projects[0], projects[1]

  def _render_skills(self, skills: dict[str, list[str]]) -> str:
    # Each section is one line. A trailing \\ before the next section would raise
    # "There's no line here to end", so the lines are joined rather than terminated.
    lines = [
      f"\\textbf{{{escape_latex(name)}:}} {', '.join(escape_latex_text(entry) for entry in entries)}"
      for name, entries in skills.items()
      if entries
    ]

    return " \\\\\n".join(lines)

  def _render_bullets(self, bullets: list[str]) -> str:
    return "\n".join(f"  \\item {apply_highlight_markup(escape_latex_text(bullet))}" for bullet in bullets)

def _page_count(pdf_path: Path) -> int:
  return len(PdfReader(pdf_path).pages)

def _comment_out_school_education(template: str) -> str:
  def comment_out(match: re.Match) -> str:
    lines = [f"% {line}" if line.strip() else line for line in match.group(2).split("\n")]
    return match.group(1) + "\n".join(lines) + match.group(3)

  updated, count = SCHOOL_EDUCATION.subn(comment_out, template)

  if count == 0:
    logger.warning("Template has no SCHOOL EDUCATION markers; education left as is")

  return updated

def _last_lines(output: str, count: int = 25) -> str:
  return "\n".join(output.strip().splitlines()[-count:])
