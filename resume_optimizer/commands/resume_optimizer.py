import logging
from resume_optimizer.config import SETTINGS
from resume_optimizer.utils.llm_json import parse_json_response
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.job import Job
from resume_optimizer.models.resume_evaluation import ResumeEvaluation
from resume_optimizer.models.resume_content import PatternTechnologyContent, ResumeContent
from resume_optimizer.commands.resume_evaluator import ResumeEvaluator
from resume_optimizer.commands.skills_selector import MAX_SKILLS_CHARS

logger = logging.getLogger(__name__)
DEFAULT_ITERATIONS = 6

# The ceilings from the Length Limits table in optimize_resume.md. The model cannot
# count characters, so the over-long lines are measured here and named in the prompt.
#
# The skills ceiling is imported rather than repeated: selection packs each line right
# up to it, so a lower number here would order the optimizer to delete skills that
# stage deliberately chose.
#
# The summary is a target, not a ceiling: a model told only "shorten" bleeds it a little
# more every pass. Within the tolerance it is left alone; outside it, the cut or addition
# asked for is measured back to the target itself.
SUMMARY_TARGET_CHARS = 360
SUMMARY_TOLERANCE = 15
MAX_OVERVIEW_CHARS = 220
MAX_PATTERN_CHARS = 240
MAX_PROJECT_CHARS = 240
MAX_OTHER_EXPERIENCE_CHARS = 110

_EXCESS_MARKER = "REMOVE AT LEAST"
_SHORTFALL_MARKER = "ADD AT LEAST"

class ResumeOptimizer:
  def __init__(self, llm_client: LLMClient):
    self.llm_client = llm_client
    self.resume_evaluator = ResumeEvaluator(llm_client)

  def optimize(
    self, job: Job, resume_content: ResumeContent,
    iterations: int = DEFAULT_ITERATIONS, target_score: int | None = None,
    initial_evaluation: ResumeEvaluation | None = None,
  ) -> tuple[ResumeContent, ResumeEvaluation]:
    if job.parsed_description is None:
      raise ValueError("Job description must be parsed before optimizing resume")

    best_resume = resume_content

    # A caller that already scored resume_content (to gate on it) passes that score in
    if initial_evaluation is not None:
      best_evaluation = initial_evaluation
    else:
      logger.info("Evaluating initial resume content")
      best_evaluation = self._evaluate(job, best_resume)

    best_overflow = _overflow(best_resume)

    logger.info(
      "Initial resume score: %s (%s lines over their limit, effective %s)",
      best_evaluation.score, best_overflow, _effective_score(best_evaluation, best_overflow),
    )

    if _target_met(target_score, best_evaluation, best_overflow):
      logger.info("Target score %s already met: %s", target_score, best_evaluation.score)
      return best_resume, best_evaluation

    for iteration in range(1, iterations + 1):
      logger.info("Resume optimization iteration %s/%s", iteration, iterations)

      optimized_resume = self._optimize_resume(job, best_resume, best_evaluation)
      new_evaluation = self._evaluate(job, optimized_resume)

      new_overflow = _overflow(optimized_resume)

      logger.info(
        "Iteration %s score: %s (%s lines over their limit, effective %s)",
        iteration, new_evaluation.score, new_overflow,
        _effective_score(new_evaluation, new_overflow),
      )

      # Ranked on the effective score, so a point or two of evaluator noise cannot
      # outweigh lines that visibly wrap in the PDF. On a tie the version with fewer
      # overflowing lines wins, and on a full tie the later pass does.
      best_effective = _effective_score(best_evaluation, best_overflow)
      new_effective = _effective_score(new_evaluation, new_overflow)

      better_score = new_effective > best_effective
      same_score_shorter = new_effective == best_effective and new_overflow <= best_overflow

      if better_score or same_score_shorter:
        best_resume = optimized_resume
        best_evaluation = new_evaluation
        best_overflow = new_overflow

        logger.info(
          "New best resume: score %s, %s lines over, effective %s",
          best_evaluation.score, best_overflow, new_effective,
        )
      else:
        logger.info(
          "Keeping previous best: score %s, %s lines over, effective %s",
          best_evaluation.score, best_overflow, best_effective,
        )

      if _target_met(target_score, best_evaluation, best_overflow):
        logger.info("Target score %s reached: %s", target_score, best_evaluation.score)
        break

    # Persistence is handled by the pipeline, against the application database
    logger.info(
      "Best resume selected with score %s, %s lines still over their limit, effective %s",
      best_evaluation.score, best_overflow, _effective_score(best_evaluation, best_overflow),
    )

    return best_resume, best_evaluation

  def _evaluate(self, job: Job, resume: ResumeContent) -> ResumeEvaluation:
    return self.resume_evaluator.evaluate(job, resume)

  def _optimize_resume(self, job: Job, resume: ResumeContent, evaluation: ResumeEvaluation) -> ResumeContent:
    prompt_template = SETTINGS.OPTIMIZE_RESUME_PROMPT_PATH.read_text(encoding="utf-8")

    prompt = prompt_template.replace("{{SELECTED_RESUME_CONTENT}}", resume.model_dump_json(by_alias = True, indent = 2))
    prompt = prompt.replace("{{PARSED_JOB_DESCRIPTION}}", job.parsed_description.model_dump_json(indent = 2))
    prompt = prompt.replace("{{EVALUATION_FEEDBACK}}", _evaluation_feedback(evaluation))
    prompt = prompt.replace("{{LENGTH_VIOLATIONS}}", _length_violations(resume))

    response = self.llm_client.generate(prompt)

    return self._parse_optimization_response(response)

  def _parse_optimization_response(self, response: str) -> ResumeContent:
    data = parse_json_response(response, "optimizing resume content")

    try:
      return ResumeContent.model_validate(data)
    except Exception as e:
      logger.error("LLM response validation failed for resume optimization")
      raise ValueError("LLM response does not match the resume content schema") from e


def _evaluation_feedback(evaluation: ResumeEvaluation) -> str:
  """The scorer's own verdict, as a worklist for the rewrite.

  Only two of its lists are actionable. A `partial_match` is a requirement the resume
  claims under Skills but never demonstrates in a bullet, worth 0.8 where a bullet would
  make it 1.0 - that gap is what a rewrite can actually close. An `unmatched
  responsibility` is work the posting asks for that no bullet visibly covers. `gaps` are
  excluded on purpose: they are things the candidate does not have, and inventing them is
  the one failure worse than a low score.
  """
  blocks: list[str] = []

  if evaluation.partial_matches:
    blocks.append(
      "**Claimed but not demonstrated.** Each of these scores partial because it appears "
      "only in Skills, with no bullet showing it in use. Find the bullet whose existing "
      "facts already cover it and work the requirement's own wording into that sentence. "
      "If it is a technology or tool, leave it in Skills - Skills already covers it, and "
      "adding it to a bullet makes the bullet worse:\n"
      + "\n".join(f"  - {item}" for item in evaluation.partial_matches)
    )

  if evaluation.unmatched_responsibilities:
    blocks.append(
      "**Responsibilities no bullet visibly covers.** Where a bullet already describes "
      "this work in different words, say it in the posting's words instead:\n"
      + "\n".join(f"  - {item}" for item in evaluation.unmatched_responsibilities)
    )

  if evaluation.gaps:
    blocks.append(
      "**Genuine gaps - do not touch.** The candidate does not have these. Never write "
      "them into a bullet:\n"
      + "\n".join(f"  - {item}" for item in evaluation.gaps)
    )

  if not blocks:
    return "The scorer found nothing partial or unmatched. Leave the wording alone."

  return "\n\n".join(blocks)


def _effective_score(evaluation: ResumeEvaluation, overflow: int) -> int:
  """The evaluator's score, less one point per line still out of range."""
  return evaluation.score - overflow


def _target_met(target_score: int | None, evaluation: ResumeEvaluation, overflow: int) -> bool:
  """Whether the loop can stop early.

  The raw score must clear the target and every line must fit. The effective score is
  not enough on its own: a 100 with two lines over is still 98, past any sensible
  target, and stopping there ships the wrapped lines.
  """
  return target_score is not None and evaluation.score >= target_score and overflow == 0


def _overflow(resume: ResumeContent) -> int:
  """How many lines are still out of range. Each one costs a point of effective score."""
  violations = _length_violations(resume)
  return violations.count(_EXCESS_MARKER) + violations.count(_SHORTFALL_MARKER)


def _length_violations(resume: ResumeContent) -> str:
  violations: list[str] = []

  def check(label: str, text: str, limit: int) -> None:
    if len(text) <= limit:
      return

    # State the cut, not the two numbers it comes from. Told "262 chars, max 220" the
    # model trims a token or two and stops; told to remove 42 it has a target it can
    # aim at. It cannot count characters, so it must be handed the arithmetic.
    excess = len(text) - limit
    violations.append(
      f'* {label} - {_EXCESS_MARKER} {excess} CHARACTERS (now {len(text)}, limit {limit})\n'
      f'    "{text}"'
    )

  summary = resume.professional_summary
  summary_gap = len(summary) - SUMMARY_TARGET_CHARS

  if abs(summary_gap) > SUMMARY_TOLERANCE:
    marker = _EXCESS_MARKER if summary_gap > 0 else _SHORTFALL_MARKER
    violations.append(
      f'* Professional Summary - {marker} {abs(summary_gap)} CHARACTERS '
      f'(now {len(summary)}, target {SUMMARY_TARGET_CHARS})\n'
      f'    "{summary}"'
    )

  for name, skills in resume.skills.items():
    # Measured as the line is rendered: `Name: a, b, c`
    check(f"Skills > {name}", f"{name}: {', '.join(skills)}", MAX_SKILLS_CHARS)

  for name, entry in resume.experience.items():
    if isinstance(entry, PatternTechnologyContent):
      check(f"{name} > Overview", entry.overview, MAX_OVERVIEW_CHARS)

      for section, content in entry.sections.items():
        for index, bullet in enumerate(content.bullets, start = 1):
          check(f"{section} > bullet {index}", bullet, MAX_PATTERN_CHARS)
    else:
      for index, bullet in enumerate(entry.bullets, start = 1):
        check(f"{name} > bullet {index}", bullet, MAX_OTHER_EXPERIENCE_CHARS)

  for name, content in resume.projects.items():
    for index, bullet in enumerate(content.bullets, start = 1):
      check(f"{name} > bullet {index}", bullet, MAX_PROJECT_CHARS)

  return "\n".join(violations) if violations else "None. Every line is within its limit."