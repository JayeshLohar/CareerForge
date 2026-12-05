import time
import httpx
from resume_optimizer.config import SETTINGS
from resume_optimizer.llm.client import LLMClient

BASE_URL = "https://api.cursor.com"
# Cloud agent runs are asynchronous with no push notification, so the only way
# to get the result back is to poll the run until it reaches a terminal status.
POLL_INTERVAL_SECONDS = 3
TERMINAL_ERROR_STATUSES = ("ERROR", "CANCELLED", "EXPIRED")

class CursorAgentClient(LLMClient):
  def __init__(self) -> None:
    self.client = httpx.Client(
      base_url=BASE_URL,
      auth=(SETTINGS.CURSOR_API_KEY, ""),
      # Creating an agent can take longer than a plain API round-trip while
      # Cursor spins up the run, so the read timeout needs its own slack
      # separate from the tight connect/write budget.
      timeout=httpx.Timeout(connect=10.0, write=10.0, pool=10.0, read=90.0),
    )

  def generate(self, prompt: str) -> str:
    body = {"prompt": {"text": prompt}}
    if SETTINGS.CURSOR_MODEL:
      body["model"] = {"id": SETTINGS.CURSOR_MODEL}

    try:
      created = self.client.post("/v1/agents", json=body)
      created.raise_for_status()
      data = created.json()
      agent_id = data["agent"]["id"]
      run_id = data["run"]["id"]

      deadline = time.monotonic() + SETTINGS.CURSOR_TIMEOUT
      while True:
        run = self.client.get(f"/v1/agents/{agent_id}/runs/{run_id}")
        run.raise_for_status()
        run_data = run.json()
        status = run_data["status"]

        if status == "FINISHED":
          return run_data["result"]
        if status in TERMINAL_ERROR_STATUSES:
          raise RuntimeError(f"Cursor agent run ended with status {status}: {run_data}")
        if time.monotonic() > deadline:
          raise RuntimeError(f"Cursor agent run {run_id} did not finish within {SETTINGS.CURSOR_TIMEOUT}s")

        time.sleep(POLL_INTERVAL_SECONDS)

    except httpx.HTTPError as e:
      raise RuntimeError(f"Cursor agent generation failed: {e}")
