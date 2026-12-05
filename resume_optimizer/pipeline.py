import json
import logging

from resume_optimizer.commands.cover_letter_writer import CoverLetterWriter
from resume_optimizer.commands.job_description_parser import JobDescriptionParser
from resume_optimizer.commands.resume_evaluator import ResumeEvaluator
from resume_optimizer.commands.resume_highlighter import ResumeHighlighter
from resume_optimizer.commands.resume_optimizer import DEFAULT_ITERATIONS, ResumeOptimizer
from resume_optimizer.commands.resume_selector import ResumeSelector
from resume_optimizer.config import SETTINGS
from resume_optimizer.db.job_store import JobStore
from resume_optimizer.utils.resume_output import load_resume
from resume_optimizer.db.stages import Stage
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.models.cover_letter import CoverLetter
from resume_optimizer.models.job import Job
from resume_optimizer.models.parsed_job_description import ParsedJobDescription
from resume_optimizer.models.resume_content import ResumeContent
from resume_optimizer.models.resume_evaluation import ResumeEvaluation
from resume_optimizer.utils.resume_output import load_resume
from pathlib import Path

logger = logging.getLogger(__name__)

MINIMUM_SCORE = 60

# The open-skills path gates on its own selection rather than the master resume, and aims higher: more
# rounds, and it stops early once it clears OPEN_SKILLS_TARGET_SCORE with every line
# within its limit, rather than always spending all of them. It may still land below the target - the optimizer's honesty rule
# won't write a bullet claiming experience with a skill that has none, so a JD-only skill
# with no genuine supporting bullet stays capped at "claimed, not demonstrated" (0.8).
OPEN_SKILLS_ITERATIONS = 8
OPEN_SKILLS_TARGET_SCORE = 95

store = JobStore()

def _cached(job: Job, stage: Stage, model):
  payload = store.get_artifact(job.id, stage)
  if payload is None:
    return None

  logger.info("Using stored %s for job %s", stage.name.lower(), job.id)
  return model.model_validate_json(payload)


def _store(job: Job, stage: Stage, result) -> None:
  model = SETTINGS.CURSOR_MODEL if SETTINGS.LLM_PROVIDER == "cursor" else SETTINGS.OLLAMA_MODEL
  store.save_artifact(job.id, stage, result.model_dump_json(by_alias = True), model)
  logger.info("Saved %s for job %s", stage.name.lower(), job.id)
  return None


def run_parsed_job(job: Job, llm_client: LLMClient) -> ParsedJobDescription:
  parsed = _cached(job, Stage.PARSED_DESCRIPTION, ParsedJobDescription)

  if parsed is None:
    parsed = JobDescriptionParser(llm_client).parse(job)
    _store(job, Stage.PARSED_DESCRIPTION, parsed)

  job.parsed_description = parsed
  return parsed


def run_master_evaluate(job: Job, llm_client: LLMClient) -> ResumeEvaluation:
  run_parsed_job(job, llm_client)
  evaluation = _cached(job, Stage.MASTER_EVALUATION, ResumeEvaluation)

  if evaluation is not None:
    return evaluation

  master_resume_content = load_resume(SETTINGS.MASTER_RESUME_PATH)
  evaluation = ResumeEvaluator(llm_client).evaluate(job, master_resume_content)

  _store(job, Stage.MASTER_EVALUATION, evaluation)
  store.update_score(job.id, "screening_score", evaluation.score)
  job.screening_score = evaluation.score

  return evaluation

def _reference_resume_content() -> ResumeContent:
  """Master resume with conditional skills folded into Skills, for evaluation only.

  Conditional skills are real skills the candidate keeps off the actual resume unless a
  job calls for them, so scoring against master alone understates fit. This content is
  never rendered or saved as a resume - only fed to the evaluator.
  """
  master = load_resume(SETTINGS.MASTER_RESUME_PATH).model_dump(by_alias = True)
  conditional = json.loads(SETTINGS.CONDITIONAL_SKILLS_PATH.read_text(encoding = "utf-8"))

  merged_skills = {name: list(skills) for name, skills in master["Skills"].items()}

  for name, skills in conditional.items():
    existing = merged_skills.setdefault(name, [])
    for skill in skills:
      if skill not in existing:
        existing.append(skill)

  master["Skills"] = merged_skills

  return ResumeContent.model_validate(master)


def run_master_evaluate_with_conditional(job: Job, llm_client: LLMClient) -> ResumeEvaluation:
  """Alternate gate: scores against master resume + conditional skills, not master alone.

  Cached under its own stage and independent of the screening gate - it does not touch
  job.screening_score or Stage.MASTER_EVALUATION, which remain what run_optimize enforces.
  """
  run_parsed_job(job, llm_client)
  evaluation = _cached(job, Stage.MASTER_EVALUATION_WITH_CONDITIONAL, ResumeEvaluation)

  if evaluation is not None:
    return evaluation

  evaluation = ResumeEvaluator(llm_client).evaluate(job, _reference_resume_content())
  _store(job, Stage.MASTER_EVALUATION_WITH_CONDITIONAL, evaluation)

  return evaluation


def run_select(job: Job, llm_client: LLMClient) -> ResumeContent:
  selected = _cached(job, Stage.SELECTED, ResumeContent)

  if selected is not None:
    return selected

  # Selection does not read the evaluation, but this call is what scores the master
  # resume and populates the screening gate, so it stays ahead of the selector.
  run_master_evaluate(job, llm_client)
  selected = ResumeSelector(llm_client).select(job)
  _store(job, Stage.SELECTED, selected)

  return selected


def run_optimize(job: Job, llm_client: LLMClient) -> ResumeContent | None:
  evaluation = run_master_evaluate(job, llm_client)
  if evaluation.score < MINIMUM_SCORE:
    logger.warning("Job rejected. Resume score: %s", evaluation.score)
    store.update_status(job.id, "rejected")
    return None

  best_resume = _cached(job, Stage.OPTIMIZED, ResumeContent)
  if best_resume is not None:
    return best_resume

  starting_resume = run_select(job, llm_client)
  best_resume, best_evaluation = ResumeOptimizer(llm_client).optimize(job, starting_resume)

  _store(job, Stage.OPTIMIZED, best_resume)
  _store(job, Stage.FINAL_EVALUATION, best_evaluation)

  store.update_score(job.id, "final_score", best_evaluation.score)
  store.update_status(job.id, "optimized")

  job.final_score = best_evaluation.score

  return best_resume


def run_select_open_skills(job: Job, llm_client: LLMClient) -> ResumeContent:
  """Third path: select resume content with skills ungated to master + conditional.

  No master-resume gate runs before this - the parsed JD goes straight to selection, and the
  skills selector may pull a required/preferred skill from the job description itself
  even when it exists in neither master nor conditional_skills.json.
  """
  run_parsed_job(job, llm_client)
  selected = _cached(job, Stage.SELECTED_OPEN_SKILLS, ResumeContent)

  if selected is not None:
    return selected

  selected = ResumeSelector(llm_client).select(job, grounded = False)
  _store(job, Stage.SELECTED_OPEN_SKILLS, selected)

  return selected


def run_optimize_open_skills(job: Job, llm_client: LLMClient) -> ResumeContent | None:
  """Third path's optimization step - the same iterate-and-keep-best loop as run_optimize,
  just starting from run_select_open_skills instead of the gated selection.

  Its gate scores the open-skills selection itself rather than the master resume: below
  MINIMUM_SCORE the job is rejected before any optimization round is spent. That score
  is not cached, so a rejected job re-scores its stored selection on every rerun.
  """
  best_resume = _cached(job, Stage.OPTIMIZED_OPEN_SKILLS, ResumeContent)
  if best_resume is not None:
    return best_resume

  starting_resume = run_select_open_skills(job, llm_client)

  logger.info("Evaluating open-skills selection against the screening gate")
  initial_evaluation = ResumeEvaluator(llm_client).evaluate(job, starting_resume)
  if initial_evaluation.score < MINIMUM_SCORE:
    logger.warning("Job rejected. Open-skills resume score: %s", initial_evaluation.score)
    store.update_status(job.id, "rejected")
    return None

  best_resume, best_evaluation = ResumeOptimizer(llm_client).optimize(
    job, starting_resume, iterations = OPEN_SKILLS_ITERATIONS, target_score = OPEN_SKILLS_TARGET_SCORE,
    initial_evaluation = initial_evaluation,
  )

  _store(job, Stage.OPTIMIZED_OPEN_SKILLS, best_resume)
  _store(job, Stage.FINAL_EVALUATION_OPEN_SKILLS, best_evaluation)

  return best_resume


def run_highlighted_resume_open_skills(job: Job, llm_client: LLMClient) -> ResumeContent | None:
  """Third path's highlight step, mirroring run_highlighted_resume off run_optimize_open_skills."""
  highlighted = _cached(job, Stage.HIGHLIGHTED_OPEN_SKILLS, ResumeContent)
  if highlighted is not None:
    return highlighted

  optimized_resume = run_optimize_open_skills(job, llm_client)
  if optimized_resume is None:
    return None

  highlighted = ResumeHighlighter(llm_client).highlight(job, optimized_resume)
  _store(job, Stage.HIGHLIGHTED_OPEN_SKILLS, highlighted)

  return highlighted


def run_cover_letter_open_skills(job: Job, llm_client: LLMClient) -> CoverLetter | None:
  """Third path's cover letter step, mirroring run_cover_letter off run_optimize_open_skills."""
  cover_letter = _cached(job, Stage.COVER_LETTER_OPEN_SKILLS, CoverLetter)
  if cover_letter is not None:
    return cover_letter

  optimized_resume = run_optimize_open_skills(job, llm_client)
  if optimized_resume is None:
    return None

  evaluation = _cached(job, Stage.FINAL_EVALUATION_OPEN_SKILLS, ResumeEvaluation)
  cover_letter = CoverLetterWriter(llm_client).write(job, optimized_resume, evaluation)
  _store(job, Stage.COVER_LETTER_OPEN_SKILLS, cover_letter)

  return cover_letter


def run_highlighted_resume(job: Job, llm_client: LLMClient) -> ResumeContent | None:
  highlighted = _cached(job, Stage.HIGHLIGHTED, ResumeContent)
  if highlighted is not None:
    return highlighted

  logger.info("Running the highlighting stage first.")
  optimized_resume = run_optimize(job, llm_client)
  if optimized_resume is None:
    return None

  highlighted = ResumeHighlighter(llm_client).highlight(job, optimized_resume)
  _store(job, Stage.HIGHLIGHTED, highlighted)

  return highlighted


def run_cover_letter(job: Job, llm_client: LLMClient) -> CoverLetter | None:
  cover_letter = _cached(job, Stage.COVER_LETTER, CoverLetter)
  if cover_letter is not None:
    return cover_letter

  logger.info("No cover letter stored. Writing one first.")
  optimized_resume = run_optimize(job, llm_client)
  if optimized_resume is None:
    return None

  evaluation = _cached(job, Stage.FINAL_EVALUATION, ResumeEvaluation)
  cover_letter = CoverLetterWriter(llm_client).write(job, optimized_resume, evaluation)
  _store(job, Stage.COVER_LETTER, cover_letter)

  return cover_letter
