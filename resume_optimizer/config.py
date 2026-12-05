import os
from dotenv import load_dotenv
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings:
  def __init__(self):
    self.JOBSCRAPER_DB_URL = os.getenv("JOBSCRAPER_DB_URL")
    self.APP_DB_URL = os.getenv("APP_DB_URL")

    self.SCHEMA_PATH = Path(BASE_DIR / "resume_optimizer/db/schema.sql")

    self.LLM_PROVIDER = os.getenv("LLM_PROVIDER")

    # Only required when LLM_PROVIDER=ollama.
    self.OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
    self.OLLAMA_HOST = os.getenv("OLLAMA_HOST")
    self.OLLAMA_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE"))
    self.OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX"))
    self.OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT"))

    # Defaulted so a missing .env entry cannot break every import of the package
    self.OLLAMA_THINK = os.getenv("OLLAMA_THINK", "false").strip().lower() == "true"
    self.OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "8192"))

    # Only required when LLM_PROVIDER=cursor.
    self.CURSOR_API_KEY = os.getenv("CURSOR_API_KEY")
    self.CURSOR_MODEL = os.getenv("CURSOR_MODEL")
    # Cloud agent runs are asynchronous and can run far longer than a single
    # Ollama call, so this needs its own (generous) budget.
    self.CURSOR_TIMEOUT = int(os.getenv("CURSOR_TIMEOUT", "600"))

    self.MASTER_RESUME_PATH = Path(BASE_DIR / "data/master_resume/master_resume.json")
    self.CONDITIONAL_SKILLS_PATH = Path(BASE_DIR / "data/master_resume/conditional_skills.json")

    self.PARSE_JOB_DESCRIPTION_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/parse_job_description.md")

    self.EVALUATE_RESUME_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/evaluate_resume.md")

    # Selection is two calls: skills and Pattern Technology bullets. Everything else in
    # the resume is copied from the master, so no prompt covers it.
    self.SELECT_SKILLS_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/select_skills.md")
    # Third path: skills come straight from the job description, not gated to master/conditional.
    self.SELECT_SKILLS_OPEN_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/select_skills_open.md")
    self.SELECT_BULLETS_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/select_bullets.md")

    self.OPTIMIZE_RESUME_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/optimize_resume.md")
    
    self.HIGHLIGHT_RESUME_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/highlight_resume.md")
    self.COVER_LETTER_PROMPT_PATH = Path(BASE_DIR / "resume_optimizer/prompts/cover_letter.md")

    self.TEMPLATES_DIR = Path(BASE_DIR / "resume_optimizer/templates")
    self.RESUME_TEMPLATES = {
      "a": self.TEMPLATES_DIR / "style_a.tex",
      "b": self.TEMPLATES_DIR / "style_b.tex",
    }
    self.COVER_LETTER_TEMPLATE = self.TEMPLATES_DIR / "cover_letter.tex"

    self.OUTPUT_DIR = Path(BASE_DIR / "data/output")
    self.RESUME_PDF_DIR = self.OUTPUT_DIR / "resume_pdf"
    self.COVER_LETTER_PDF_DIR = self.OUTPUT_DIR / "cover_letter_pdf"

SETTINGS = Settings()
