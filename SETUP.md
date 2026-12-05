# Setup

Start-to-finish setup for a fresh machine. Every step is copy-pasteable and safe to
re-run. See [README.md](README.md) for what the commands do once this is done.

Two databases are involved:

| Database | Owner | Access |
| --- | --- | --- |
| `jobscraper` | The JobScraper project | this repo reads it, never writes |
| `resume_optimizer` | This repo | full read and write |

---

## 1. Prerequisites

* Python 3.14
* MySQL 8+ running locally
* [Ollama](https://ollama.com) with a model pulled
* `pdflatex`, only for the PDF stages

```bash
brew services start mysql          # if not already running
ollama pull qwen3:14b

brew install --cask basictex       # LaTeX, for generate_resume / generate_cover_letter
sudo tlmgr update --self
sudo tlmgr install titlesec enumitem ragged2e hyphenat xcolor
```

Confirm MySQL answers:

```bash
mysql -h 127.0.0.1 -u root -e "SELECT VERSION();"
```

Homebrew's MySQL usually has a passwordless root. If yours has one, add `-p` to every
`-u root` command below.

---

## 2. Create the database and user

Run as root. This is the only step needing admin rights.

```bash
mysql -h 127.0.0.1 -u root
```

```sql
CREATE DATABASE IF NOT EXISTS resume_optimizer CHARACTER SET utf8mb4;

-- Both hosts are needed: MySQL reverse-resolves 127.0.0.1 to localhost, so an
-- account scoped to only one of them may not match the app's connections.
CREATE USER IF NOT EXISTS 'resume_app'@'localhost' IDENTIFIED BY 'Pass1234';
CREATE USER IF NOT EXISTS 'resume_app'@'127.0.0.1' IDENTIFIED BY 'Pass1234';

-- Full rights on our own schema
GRANT ALL PRIVILEGES ON resume_optimizer.* TO 'resume_app'@'localhost';
GRANT ALL PRIVILEGES ON resume_optimizer.* TO 'resume_app'@'127.0.0.1';

-- Read-only on JobScraper, so this repo cannot write there even by mistake
GRANT SELECT ON jobscraper.* TO 'resume_app'@'localhost';
GRANT SELECT ON jobscraper.* TO 'resume_app'@'127.0.0.1';

FLUSH PRIVILEGES;
```

Verify, then quit:

```sql
SHOW GRANTS FOR 'resume_app'@'127.0.0.1';
EXIT;
```

You should see `ALL PRIVILEGES ON resume_optimizer.*` and `SELECT ON jobscraper.*`.

`Pass1234` is a local development password. Use something stronger anywhere else, and
if it contains `@`, `:`, `/`, `?` or `#`, percent-encode it in the URLs in step 4
(`@` becomes `%40`) — those characters are URL separators and will otherwise be parsed
as part of the host.

---

## 3. Python environment

```bash
cd /path/to/CareerForge
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 4. Configuration

Create `.env` in the repo root:

```ini
JOBSCRAPER_DB_URL=mysql+pymysql://resume_app:Pass1234@127.0.0.1:3306/jobscraper?charset=utf8mb4
APP_DB_URL=mysql+pymysql://resume_app:Pass1234@127.0.0.1:3306/resume_optimizer?charset=utf8mb4

LLM_PROVIDER=ollama
LLM_MODEL=qwen3:14b
LLM_HOST=http://localhost:11434
LLM_TEMPERATURE=0
LLM_NUM_CTX=32768
LLM_TIMEOUT=600
```

Both URLs use the same account: it has full rights on `resume_optimizer` and `SELECT`
only on `jobscraper`.

`APP_DB_URL` may be omitted — it is then derived from `JOBSCRAPER_DB_URL` by swapping
the schema name. Keep `LLM_TEMPERATURE=0`, since the optimizer compares scores across
separate calls.

---

## 5. Create the tables

```bash
python3 -m resume_optimizer init_db
```

Expected:

```
Schema applied. Tables: job_artifacts, jobs, stages
Stages seeded: 7
```

This applies `resume_optimizer/db/schema.sql`, which is written with
`CREATE TABLE IF NOT EXISTS` and `INSERT IGNORE`, so re-running it never destroys data.
It is the migration step — after changing the schema file, run it again.

---

## 6. Verify

```bash
python3 -c "
from sqlalchemy import text
from resume_optimizer.db.connection import app_engine, jobscraper_engine
with app_engine.connect() as c:
    print('app        :', c.execute(text('select database()')).scalar(),
          c.execute(text('select current_user()')).scalar())
    print('tables     :', c.execute(text('show tables')).scalars().all())
    print('stages     :', c.execute(text('select count(*) from stages')).scalar())
with jobscraper_engine.connect() as c:
    print('jobscraper :', c.execute(text('select count(*) from open_jobs')).scalar(), 'jobs')
"
```

Expected: database `resume_optimizer`, three tables, 7 stages, and a job count.

Optional — prove JobScraper really is read-only. This **should fail**:

```bash
mysql -h 127.0.0.1 -u resume_app -pPass1234 \
  -e "UPDATE jobscraper.job_descriptions SET description=description LIMIT 1;"
```

---

## 7. Master resume

`data/resume/master_resume.json` holds every bullet and skill you might use.
`data/resume/conditional_skills.json` holds skills to include only when a job asks for
them. The `.txt` files beside them are scratch copies and are not read by the code.

---

## 8. First run

```bash
python3 -m resume_optimizer parse_job_description -s 8
```

`-s` is a JobScraper job id. The job is copied into `resume_optimizer.jobs` and given
its own id, which every later command uses via `-j`.

```bash
mysql -h 127.0.0.1 -u resume_app -pPass1234 resume_optimizer \
  -e "SELECT id, company_name, title, status FROM jobs;"
```

Then the full chain, which produces everything missing along the way:

```bash
python3 -m resume_optimizer generate_resume -j 1 -t b
python3 -m resume_optimizer generate_cover_letter -j 1
```

---

## Changing the password later

```sql
ALTER USER 'resume_app'@'localhost' IDENTIFIED BY '<new>';
ALTER USER 'resume_app'@'127.0.0.1' IDENTIFIED BY '<new>';
FLUSH PRIVILEGES;
```

Then update both URLs in `.env`. Nothing else refers to it.

## Starting over

```sql
DROP DATABASE resume_optimizer;
DROP USER 'resume_app'@'localhost', 'resume_app'@'127.0.0.1';
```

Then repeat from step 2. This deletes every stored artifact; PDFs under `data/output/`
are untouched.

---

## Troubleshooting

**`Access denied for user 'resume_app'@...` on a query that touches `open_jobs`**

`open_jobs`, `job_details`, `expired_jobs` and `rejected_jobs` are **views**. A view
created with `SQL SECURITY DEFINER` stops working if its definer account is dropped,
and MySQL reports it as an access-denied error rather than a missing-user error.

Check the definers:

```sql
SELECT TABLE_NAME, DEFINER, SECURITY_TYPE
FROM information_schema.views WHERE TABLE_SCHEMA='jobscraper';
```

If a definer no longer exists in `mysql.user`, recreate each view with an account that
does and `SQL SECURITY INVOKER`, so it runs with the caller's own privileges:

```sql
CREATE OR REPLACE DEFINER=`scraper_app`@`127.0.0.1` SQL SECURITY INVOKER
VIEW `jobscraper`.`open_jobs` AS <original definition>;
```

**`Access denied` immediately after changing grants** — MySQL caches authentication.
Re-run the command; if it persists, `FLUSH PRIVILEGES` and try again.

**`Unknown database 'resume_optimizer'`** — step 2 was skipped, or `.env` points at the
wrong schema.

**`Job not found in JobScraper for job_id=N`** — that id does not exist in `open_jobs`.
List them with `SELECT id, company, title FROM jobscraper.open_jobs;`.
