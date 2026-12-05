import json
import logging
import re

logger = logging.getLogger(__name__)

# Some models wrap JSON in a markdown fence no matter how firmly the prompt asks for
# bare JSON (gemma is consistent about it, qwen3 usually is not). Rather than fight
# every prompt, strip the fence here so all stages parse the same way.
_FENCE = re.compile(r"^\s*```(?:json|JSON)?\s*\n(.*?)\n?\s*```\s*$", re.DOTALL)


def parse_json_response(response: str, context: str) -> dict:
  # context names the stage, so a parse failure says which prompt produced it
  cleaned = strip_code_fence(response)

  try:
    return json.loads(cleaned)
  except json.JSONDecodeError:
    pass

  # Trailing commas before a closing bracket are invalid JSON but a common model
  # mistake (qwen3 does this reliably enough to be worth a second attempt).
  try:
    return json.loads(_strip_trailing_commas(cleaned))
  except json.JSONDecodeError as e:
    # A parse failure aborts the run, so show enough of the reply to diagnose it
    # without dumping the whole thing into the log.
    logger.error(
      "LLM returned invalid JSON while %s: %s\nResponse began: %.400s\nResponse ended: %.200s",
      context, e, response.strip(), response.strip()[-200:],
    )
    raise ValueError(f"LLM returned invalid JSON while {context}") from e


_TRAILING_COMMA = re.compile(r",\s*([}\]])")


def _strip_trailing_commas(text: str) -> str:
  return _TRAILING_COMMA.sub(r"\1", text)


def strip_code_fence(response: str) -> str:
  match = _FENCE.match(response)
  text = match.group(1).strip() if match else response.strip()

  # Take the first complete object rather than assuming the whole reply is one. A model
  # that answers and then keeps talking - a second object, a repeat of the first, a
  # closing remark - still starts with `{` and ends with `}`, so trusting the outer
  # characters hands json.loads two objects and it fails with "Extra data".
  first = _first_json_object(text)

  if first is None:
    return text

  if len(first) != len(text):
    logger.warning("Discarded %s characters after the JSON object", len(text) - len(first))

  return first


def _first_json_object(text: str) -> str | None:
  """Slice out the first balanced `{...}`, ignoring braces inside strings."""
  start = text.find("{")

  if start == -1:
    return None

  depth = 0
  in_string = False
  escaped = False

  for index in range(start, len(text)):
    char = text[index]

    if in_string:
      if escaped:
        escaped = False
      elif char == "\\":
        escaped = True
      elif char == '"':
        in_string = False
      continue

    if char == '"':
      in_string = True
    elif char == "{":
      depth += 1
    elif char == "}":
      depth -= 1

      if depth == 0:
        return text[start:index + 1]

  # Unbalanced, so the reply was cut off. Hand back everything from the first brace and
  # let the trailing-comma repair have its go at it.
  return text[start:]
