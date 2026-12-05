from typing import Any

from pydantic import BaseModel, Field, model_validator

class BulletContent(BaseModel):
  bullets: list[str] = Field(alias = "Bullets")

class PatternTechnologyContent(BaseModel):
  overview: str = Field(alias = "Overview")
  sections: dict[str, BulletContent] = Field(alias = "Sections")

  @model_validator(mode = "before")
  @classmethod
  def wrap_section_bullets(cls, value: Any) -> Any:
    if not isinstance(value, dict):
      return value

    sections = value.get("Sections")
    if isinstance(sections, dict):
      value = value.copy()
      value["Sections"] = {
        name: {"Bullets": bullets} if isinstance(bullets, list) else bullets
        for name, bullets in sections.items()
      }

    return value

class ResumeContent(BaseModel):
  professional_summary: str = Field(alias = "Professional Summary")
  skills: dict[str, list[str]] = Field(alias = "Skills")
  experience: dict[str, BulletContent | PatternTechnologyContent] = Field(alias = "Experience")
  projects: dict[str, BulletContent] = Field(alias = "Projects")
  education: list[dict[str, str]] = Field(alias = "Education")