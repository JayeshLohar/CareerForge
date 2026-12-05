from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient
from resume_optimizer.llm.ollama_client import OllamaClient
from resume_optimizer.llm.cursor_client import CursorAgentClient

def create_llm_client(provider: str | None = None) -> LLMClient:
  # A CLI-provided provider overrides .env; kept on SETTINGS so downstream
  # consumers (e.g. pipeline._store, which logs the model that produced an
  # artifact) see the same provider this client was built for.
  SETTINGS.LLM_PROVIDER = provider or SETTINGS.LLM_PROVIDER

  if SETTINGS.LLM_PROVIDER == "ollama":
    return OllamaClient()

  if SETTINGS.LLM_PROVIDER == "cursor":
    return CursorAgentClient()

  raise ValueError(f"Unsupported LLM provider: {SETTINGS.LLM_PROVIDER}")