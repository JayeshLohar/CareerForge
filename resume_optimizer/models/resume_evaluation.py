from pydantic import BaseModel

class ResumeEvaluation(BaseModel):
  score: int
  matched: list[str]
  gaps: list[str]
  partial_matches: list[str]
  unmatched_responsibilities: list[str]
