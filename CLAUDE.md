# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
source .venv/bin/activate          # Python 3.14 venv, deps in requirements.txt

# The four pipeline stages (each runs every prior stage internally)
python3 -m resume_optimizer parse_job_description --job-id 1
python3 -m resume_optimizer evaluate_resume       --job-id 1
python3 -m resume_optimizer select_resume_content --job-id 1
python3 -m resume_optimizer optimize_resume       --job-id 1 --iterations 5

# Every subcommand accepts the same flags (resume_optimizer/cli/common.py):
#   --job-id N | --file-path PATH   (mutually exclusive, exactly one required)
#   --reload        re-parse the JD, ignoring the DB cache
#   --reoptimize    ignore a previously saved optimized resume
#   --iterations N  optimization rounds (default 5)
```

`add_job_input_arguments` attaches all of these to every subparser, so `--iterations`
and `--reoptimize` are accepted (and silently ignored) by the three stages that don't
use them.

`--file-path` reads a plain-text file with the literal section headers `JOB_TITLE`,
`COMPANY_NAME`, `JOB_DESCRIPTION` on their own lines; that path produces a `Job`
with `id=None`, which disables all DB caching.

### Tests

`tests/` are **manual verification scripts**, not pytest tests — each has a `main()`
and is run directly (`pytest` is in requirements but collects nothing useful):

```bash
python3 -m tests.llm.test_factory
python3 -m tests.db.test_job_repository
```

They hit the real MySQL database and a real Ollama server. `tests/job_description/test_parser.py`
is stale — it imports `resume_optimizer.job_description.parser`, which was moved to
`resume_optimizer/commands/job_description_parser.py`.

### Repo state

Not a git repository — there is no history to consult and no way to revert an edit, so
be conservative with destructive changes. There are also no `__init__.py` files anywhere;
the package resolves as an implicit namespace package, which means `python3 -m ...` only
works from the repo root.

## Architecture

A four-stage LLM pipeline that tailors a master resume to a specific job posting.
Each stage feeds the next, and `optimize_resume` runs the whole chain:

```
load_job → JobDescriptionParser → ResumeEvaluator → ResumeSelector → ResumeOptimizer
           (ParsedJobDescription)  (ResumeEvaluation)  (ResumeContent)   (loop: optimize → re-evaluate, keep best)
```

Layer responsibilities:

- `cli/*.py` — one module per subcommand, each exposing `register(subparsers)` and
  `execute(args)`. `__main__.py` wires them into argparse. Adding a subcommand means
  writing the module and adding a `register_*` call in `__main__.py`.
- `commands/*.py` — the pipeline stages. Every one follows the same shape: read a
  prompt template from `prompts/`, `str.replace` the `{{PLACEHOLDER}}` tokens,
  `llm_client.generate(prompt)`, `json.loads`, then `Model.model_validate`.
- `llm/` — `LLMClient` ABC with a single `generate(prompt) -> str`; `factory.create_llm_client()`
  dispatches on `LLM_PROVIDER`. Only `ollama` exists today.
- `db/` — raw SQL via SQLAlchemy `text()` against an **external** JobScraper MySQL
  database (`open_jobs`, `job_descriptions`). No ORM models, no migrations; this repo
  does not own that schema.

### Prompts are the product

The `.md` files in `resume_optimizer/prompts/` carry the actual selection/optimization
logic (bullet counts, mandatory bullets, skill-section naming, scoring rubric). Behavior
changes usually belong there, not in Python. Placeholder tokens are substituted by plain
string replacement, so a token must match exactly (`{{MASTER_RESUME}}`, `{{PARSED_JOB_DESCRIPTION}}`,
`{{EVALUATION_RESULT}}`, `{{SELECTED_RESUME_CONTENT}}`, `{{CONDITIONAL_SKILLS}}`, `{{JOB_DESCRIPTION}}`).

Responses are passed straight to `json.loads` with **no markdown-fence stripping**, so every
prompt must end by demanding bare JSON. Malformed output raises `ValueError` and aborts the run.

### Caching

Two independent caches, both keyed on a DB job id and both bypassed when loading from a file:

- Parsed job descriptions → `job_descriptions.parsed_description` column (`--reload` to refresh).
- Optimized resumes → `data/output/<sanitized_company>/<job_id>_<sanitized_title>.json`
  (`--reoptimize` to refresh). When a saved resume exists, `optimize_resume` skips
  evaluation *and* selection and re-optimizes the saved content directly.

### Score gate

`optimize_resume` evaluates the master resume first and aborts if `score < 70`. The
optimizer then loops `--iterations` times, each pass rewriting the current best. Variants
are ranked on an effective score (evaluator score minus one point per line over its
length limit); ties go to fewer overflowing lines, then to the later pass. Only the
winner is saved.

### Logging and output

Two competing `logging.basicConfig` calls exist: one in `__main__.main()` and one in
`logging_config.get_logger`. `get_logger` runs first (it fires at import time via
`commands/job_description_parser.py`), so the root logger is already configured by the
time `main()` runs and its `basicConfig` is a silent no-op — the effective format is
always `"%(levelname)s | %(message)s"`. Only that one module uses `get_logger`; every
other module calls `logging.getLogger` directly.

Most stages keep their verbose prompt/response dumps commented out, but
`ResumeSelector.select` still logs the entire assembled prompt (master resume +
conditional skills + parsed JD) at INFO, and `ResumeOptimizer.optimize` `print`s the full
resume JSON on every iteration. Expect very noisy runs; comment these out rather than
lowering the global level if you need quiet output.

## Conventions

- **Two-space indentation** throughout the Python code — match it.
- `ResumeContent` uses PascalCase pydantic aliases (`"Professional Summary"`, `"Skills"`,
  `"Experience"`, …) and does **not** set `populate_by_name`. Always serialize with
  `model_dump_json(by_alias=True)`, and construct/validate using the aliased keys.
  The same schema is shared by `data/resume/master_resume.json`, the selector output,
  the optimizer output, and everything under `data/output/`.
- `Job.parsed_description` is annotated `dict | None` but is assigned a
  `ParsedJobDescription` instance at runtime (pydantic does not validate on assignment).
  Downstream code calls `.model_dump_json()` on it — don't "fix" the annotation without
  updating the callers.
- `config.SETTINGS` is a module-level singleton built at import time. It calls
  `float()`/`int()` on `LLM_TEMPERATURE`, `LLM_NUM_CTX`, `LLM_TIMEOUT` unguarded, so a
  missing `.env` entry raises on *any* import of the package, not at first use.
- `typer` and `Jinja2` are listed in `requirements.txt` but unused; the CLI is plain
  `argparse` and prompt templating is `str.replace`. `pypdf` is used only to count the
  pages of a compiled resume.
- `ResumeRenderer.build_pdf` recompiles through `LAYOUTS` until the resume fits on one
  page: original, tighter spacing (`COMPACT_SPACING`), COEP education only, then both.
  The XII/X entries sit between `% BEGIN/END SCHOOL EDUCATION` markers in each template,
  which the COEP-only layouts comment out.
- `data/resume/*.txt` are human-readable scratch copies. Only the `.json` files are read
  by code.
- Dead weight to ignore (nothing references it): `prompts/evaluate_resume_old.md` and the
  root-level `tp.json`, a loose `ResumeContent`-shaped scratch file.
