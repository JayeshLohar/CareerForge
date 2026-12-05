from pydantic import BaseModel

class CoverLetter(BaseModel):
  greeting: str
  paragraphs: list[str]
  closing: str
