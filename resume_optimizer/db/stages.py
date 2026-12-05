from enum import IntEnum

class Stage(IntEnum):
  # Mirrors the seeded rows in the stages table
  PARSED_DESCRIPTION = 1
  MASTER_EVALUATION  = 2   # master resume scored against the job (the gate)
  SELECTED           = 3
  OPTIMIZED          = 4
  FINAL_EVALUATION   = 5   # optimized resume scored (the result)
  HIGHLIGHTED        = 6
  COVER_LETTER       = 7
  MASTER_EVALUATION_WITH_CONDITIONAL = 8   # master resume + conditional skills scored against the job (alternate gate)

  # Third path: gated on its own selection rather than the master resume, and skill selection can pull straight from the
  # job description rather than being limited to master + conditional skills.
  SELECTED_OPEN_SKILLS          = 9
  OPTIMIZED_OPEN_SKILLS         = 10
  FINAL_EVALUATION_OPEN_SKILLS  = 11
  HIGHLIGHTED_OPEN_SKILLS       = 12
  COVER_LETTER_OPEN_SKILLS      = 13
