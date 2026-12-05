from pydantic import BaseModel

class ParsedJobDescription(BaseModel):
  job_title: str
  company_name: str
  responsibilities: list[str]
  required_skills: list[str]
  preferred_skills: list[str]
  education: list[str]
  experience: list[str]
  domain: list[str]
  important_phrases: list[str]
  soft_skills: list[str]
