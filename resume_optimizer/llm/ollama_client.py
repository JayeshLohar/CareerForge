import logging

from ollama import Client, ResponseError
from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient

logger = logging.getLogger(__name__)

class OllamaClient(LLMClient):
  def __init__(self) -> None:
    self.client = Client(
      host=SETTINGS.OLLAMA_HOST,
      timeout=SETTINGS.OLLAMA_TIMEOUT,
    )

  def generate(self, prompt: str, model=SETTINGS.OLLAMA_MODEL) -> str:
    try:
      response = self.client.generate(
        model = model,
        prompt = prompt,
        # qwen3 reasons by default, and prompts that end in a verification
        # checklist can spend 7k+ tokens in <think> before emitting any JSON.
        think = SETTINGS.OLLAMA_THINK,
        options = {
            "temperature": SETTINGS.OLLAMA_TEMPERATURE,
            "num_ctx": SETTINGS.OLLAMA_NUM_CTX,
            # Without a cap a runaway generation fills num_ctx and only
            # surfaces as a client-side timeout minutes later.
            "num_predict": SETTINGS.OLLAMA_NUM_PREDICT,
        },
      )
      # Hitting the cap almost always means a repetition loop, and the truncated reply
      # otherwise surfaces only as an "invalid JSON" error from whichever stage parses it.
      if response.get("done_reason") == "length":
        logger.warning("Generation stopped at num_predict=%s - the reply is truncated", SETTINGS.OLLAMA_NUM_PREDICT)

      return response["response"]

    except ResponseError as e:
      raise RuntimeError(f"Ollama generation failed: {e}")
