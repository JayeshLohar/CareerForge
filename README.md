# CareerForge

Tailors a master resume to a specific job posting through a chain of local LLM stages,
then renders a PDF resume and cover letter.

```
add_job ── parse ── evaluate ── select ── optimize ─┬─ highlight ── generate_resume        (PDF)
                                                     └─ cover_letter ── generate_cover_letter (PDF)
```

Every stage stores its output in the application database, so a stage only runs when
nothing is stored for it. Any command can be run from a cold start and it will walk
back down the chain, producing whatever is missing.

Two extra paths branch off that same chain, both purely additive - the default chain
above is unaffected by either:

* **Alternate gate.** `evaluate_resume --with-conditional` scores the master resume +
  `conditional_skills.json` together, instead of the master resume alone. It's a
  standalone check, cached separately, and never used by `optimize_resume` or
  `generate_all` unless you call it directly.
* **Open-skills path.** `--unrestricted-skills` on `select_resume_content`,
  `optimize_resume`, or `generate_all` skips the screening gate entirely and lets the
  skills section pull a required/preferred skill straight from the job description, even
  when it exists in neither the master resume nor `conditional_skills.json`. It produces
  its own selected/optimized/highlighted/cover-letter artifacts, cached separately from
  the default path, and its PDFs are written under `<job title> (Open Skills)` so they
  never overwrite the default path's PDFs for the same job.

---

## Setup

### 1. Requirements

* Python 3.14
* MySQL 8+ (the JobScraper database is the read-only source of job postings)
* [Ollama](https://ollama.com) running locally with a model pulled
* A LaTeX toolchain providing `pdflatex`, only needed for the PDF stages

On macOS, `pdflatex` comes from BasicTeX or MacTeX:

```bash
brew install --cask basictex
sudo tlmgr update --self
sudo tlmgr install titlesec enumitem ragged2e hyphenat xcolor
```

### 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Database and configuration

See **[SETUP.md](SETUP.md)** for the full start-to-finish runbook: creating the MySQL
user and database, the `.env` file, and applying the schema.

In short:

```bash
mysql -h 127.0.0.1 -u root < /dev/stdin <<'SQL'
CREATE DATABASE IF NOT EXISTS resume_optimizer CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'resume_app'@'localhost' IDENTIFIED BY '<password>';
CREATE USER IF NOT EXISTS 'resume_app'@'127.0.0.1' IDENTIFIED BY '<password>';
GRANT ALL PRIVILEGES ON resume_optimizer.* TO 'resume_app'@'localhost';
GRANT ALL PRIVILEGES ON resume_optimizer.* TO 'resume_app'@'127.0.0.1';
GRANT SELECT ON jobscraper.* TO 'resume_app'@'localhost';
GRANT SELECT ON jobscraper.* TO 'resume_app'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL

python3 -m resume_optimizer init_db
```

The `SELECT`-only grant on `jobscraper` makes the read-only guarantee structural rather
than a convention in the code.

`init_db` is safe to re-run any time the schema gains a new stage - table creation and
stage seeding both use `IF NOT EXISTS` / `INSERT IGNORE`, so re-applying it never touches
existing rows.

### 4. Master resume

`data/master_resume/master_resume.json` holds every bullet and skill you might use;
`data/master_resume/conditional_skills.json` holds skills to include only when a job asks
for them. Both directories may also contain `.txt` scratch copies for readability - only
the `.json` files are read by the code.

---

## Commands

Each command runs its own stage and produces anything missing before it.

| Command | What it does |
| --- | --- |
| `init_db` | Create the application tables and seed the stages table |
| `add_job` | Store a job in the application database, without parsing or evaluating it |
| `parse_job_description` | Extract structured requirements from the job description |
| `evaluate_resume` | Score the **master** resume against the job (the default gate) |
| `select_resume_content` | Pick the relevant bullets and skills |
| `optimize_resume` | Rewrite the selection for the job, keeping the best of several rounds |
| `highlight_resume` | Escape for LaTeX and bold the job-relevant terms |
| `generate_resume` | Render the highlighted resume to PDF |
| `cover_letter` | Write a cover letter from the optimized resume |
| `generate_cover_letter` | Render the cover letter to PDF |
| `generate_all` | Run the whole chain and render both PDFs in one call |

### Choosing the job

Every command except `init_db` and `add_job` needs exactly one of:

| Flag | Source |
| --- | --- |
| `-ji`, `--job-id` | Our application database. The everyday path once a job is stored |
| `-sj`, `--scraper-job-id` | JobScraper. Copied into our database on first use |
| `-fp`, `--file-path` | A job description file. Also copied in on first use |

`add_job` only accepts `-sj`/`--scraper-job-id` or `-fp`/`--file-path` (no `-ji`, since its
whole purpose is creating a row you don't have an id for yet):

```bash
python3 -m resume_optimizer add_job -sj 8
python3 -m resume_optimizer add_job -fp data/external_jobs/company_name_jod_id.txt
```

A job is identified by `(external_job_id, company_name)`, so the same posting
reaching us from the scraper and from a file lands on one row and shares its artifacts.
Every other command accepts `-ji`/`-sj`/`-fp` the same way `add_job` does, and copies the
job in on first use exactly like `add_job` would - `add_job` just does that step on its
own, with no LLM call.

### Refresh flags

Each one drops the stored artifact for that stage and everything downstream of it, so the
next run rebuilds only what's now missing.

| Flag | Effect |
| --- | --- |
| `-rp`, `--reparse` | Re-parse the job description |
| `-re`, `--reevaluate` | Re-evaluate the master resume (both the default and `--with-conditional` gate) |
| `-rs`, `--reselect` | Re-select (both the default and `--unrestricted-skills` selection) |
| `-ro`, `--reoptimize` | Re-select and re-optimize |
| `-rh`, `--rehighlight` | Re-highlight |
| `-rc`, `--rewrite-cover-letter` | Rewrite the cover letter |

Every refresh flag is accepted by every job-input command and ignored where it does not
apply. Invoking a stage **directly** always reruns that stage; reaching it through the
chain uses whatever is stored.

### Other flags

| Flag | Effect | Applies to |
| --- | --- | --- |
| `-st {a,b}`, `--style {a,b}` | Resume template (default `a`) | `generate_resume`, `generate_all` |
| `-p {ollama,cursor}`, `--provider {ollama,cursor}` | LLM provider for this run (default `ollama`) | every command that calls an LLM |
| `-wc`, `--with-conditional` | Score against master resume + conditional skills instead of master alone | `evaluate_resume` only |
| `-us`, `--unrestricted-skills` | Skip the screening gate; let skills come straight from the job description, not just master + conditional | `select_resume_content`, `optimize_resume`, `generate_all` |

Optimization rounds are fixed in code, not a CLI flag. The default path runs
`DEFAULT_ITERATIONS` rounds (currently 3, in `resume_optimizer/commands/resume_optimizer.py`)
and always keeps the best of them. The open-skills path runs up to
`OPEN_SKILLS_ITERATIONS` rounds (currently 8, in `pipeline.py`) and stops early once the
score clears `OPEN_SKILLS_TARGET_SCORE` (90) - though it may still finish below that if a
JD-only skill has no genuine bullet to back it, since the optimizer won't write a bullet
claiming experience the resume doesn't actually have.

### Job description files

```
---------- JOB_TITLE ----------
Software Engineer III

---------- COMPANY_NAME ----------
JPMorgan Chase

---------- EXTERNAL_JOB_ID ----------
210662319

---------- JOB_DESCRIPTION ----------
Full text of the posting...
```

All four sections are required, in that order. `EXTERNAL_JOB_ID` is required: together
with `COMPANY_NAME` it identifies the posting. A ready-to-fill copy of this layout lives
at `data/external_jobs/template.txt`.

---

## Typical use

```bash
# Pull a job from the scraper and store it, nothing else.
python3 -m resume_optimizer add_job -sj 8

# Everything after that goes by our id
python3 -m resume_optimizer parse_job_description -ji 1
python3 -m resume_optimizer evaluate_resume -ji 1
python3 -m resume_optimizer generate_resume -ji 1 -st b
python3 -m resume_optimizer generate_cover_letter -ji 1
```

From a cold start, one command does the lot:

```bash
python3 -m resume_optimizer generate_all -sj 8
```

After editing a prompt, force the affected stage:

```bash
python3 -m resume_optimizer optimize_resume -ji 1 -ro       # re-select and re-optimize
python3 -m resume_optimizer generate_resume  -ji 1 -rh      # re-highlight only
```

Check the alternate gate without touching the default one:

```bash
python3 -m resume_optimizer evaluate_resume -ji 1 -wc
```

Run the open-skills path (no gate, skills can come straight from the job description):

```bash
python3 -m resume_optimizer optimize_resume -ji 1 -us
```

---

## Where things go

| Output | Location |
| --- | --- |
| Every LLM artifact | `resume_optimizer.job_artifacts`, one row per (job, stage) |
| Scores and status | `resume_optimizer.jobs` — `screening_score`, `final_score`, `status` (default path only; the open-skills path doesn't write these) |
| Resume PDF | `data/output/resume_pdf/<company>/<job_id>_<title>.pdf` (`<title> (Open Skills)` for `--unrestricted-skills`) |
| Cover letter PDF | `data/output/cover_letter_pdf/<company>/<job_id>_<title>.pdf` (same open-skills suffix) |

The `.tex` source is written next to each PDF. When `pdflatex` is missing, the `.tex`
is still produced and the command reports where it landed.

LaTeX and PDFs are deliberately not stored in the database — both are deterministic
renders of the highlighted resume plus a template.

### Stages

| id | name | written by |
| --- | --- | --- |
| 1 | `parsed_description` | `parse_job_description` |
| 2 | `master_evaluation` | `evaluate_resume` (default gate) |
| 3 | `selected` | `select_resume_content` |
| 4 | `optimized` | `optimize_resume` |
| 5 | `final_evaluation` | `optimize_resume` (score of the optimized resume) |
| 6 | `highlighted` | `highlight_resume` |
| 7 | `cover_letter` | `cover_letter` |
| 8 | `master_eval_with_conditional` | `evaluate_resume --with-conditional` |
| 9 | `selected_open_skills` | `select_resume_content --unrestricted-skills` |
| 10 | `optimized_open_skills` | `optimize_resume --unrestricted-skills` |
| 11 | `final_evaluation_open_skills` | `optimize_resume --unrestricted-skills` (score of the open-skills resume) |
| 12 | `highlighted_open_skills` | `generate_all --unrestricted-skills` |
| 13 | `cover_letter_open_skills` | `generate_all --unrestricted-skills` |

### Useful queries

```sql
-- how each job scored, before and after optimization
SELECT id, company_name, title, status, screening_score, final_score
FROM jobs ORDER BY final_score DESC;

-- jobs rejected by the score gate
SELECT id, company_name, title, screening_score
FROM jobs WHERE status = 'rejected' ORDER BY screening_score DESC;

-- which stages have run for a job
SELECT s.name, LENGTH(a.payload) AS bytes, a.model, a.created_at
FROM job_artifacts a JOIN stages s ON s.id = a.stage_id
WHERE a.job_id = 1 ORDER BY s.id;
```

Raising the score gate does not invalidate stored scores, so jobs can be re-screened
without any LLM calls:

```sql
UPDATE jobs SET status = 'new'
WHERE status = 'rejected' AND screening_score >= 75;
```

---

## Prompts

The `.md` files in `resume_optimizer/prompts/` carry the actual behaviour — extraction
rules, the scoring rubric, bullet counts, length targets. Behaviour changes usually
belong there rather than in Python.

Placeholders are substituted by plain string replacement, so a token must match exactly:
`{{JOB_DESCRIPTION}}`, `{{MASTER_RESUME}}`, `{{PARSED_JOB_DESCRIPTION}}`,
`{{MASTER_SKILLS}}`, `{{CONDITIONAL_SKILLS}}`, `{{SECTION_BUDGETS}}`, `{{SELECTED_BULLETS}}`,
`{{SELECTED_RESUME_CONTENT}}`, `{{EVALUATION_FEEDBACK}}`, `{{LENGTH_VIOLATIONS}}`.

Responses go straight to `json.loads` with no fence stripping, so every prompt must
demand bare JSON.

Editing a prompt does not invalidate stored artifacts. Use the matching `re*` flag to
pick up the change.

`select_skills.md` drives the default, grounded skill selection - every skill must exist
in `master_resume.json` or `conditional_skills.json`. `select_skills_open.md` drives
`--unrestricted-skills` - same section/budget/AWS mechanics, but a required or preferred
skill named by the job description may be added even when neither source lists it.

## Score gate

`optimize_resume` scores the master resume first and stops when it falls below
`MINIMUM_SCORE` in `pipeline.py` (70), recording `status = 'rejected'`. A rejected job
costs one evaluation ever, not one per run.

`--with-conditional` (stage 8) and `--unrestricted-skills` (stages 9–13) do not
participate in this gate: the former is a standalone score check, and the latter skips
the gate entirely and never rejects a job.
