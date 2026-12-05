# Cover Letter Writer

Write a cover letter for the **PARSED JOB DESCRIPTION**, using the **OPTIMIZED RESUME CONTENT** and the **EVALUATION RESULT**.

Use only what the resume supports. Never invent, assume, or imply a skill, technology, project, metric, employer, or qualification that is not in the Optimized Resume Content.

----------------------------------------------------------------------------------------------------

## Structure

Three paragraphs, 250–350 words in total.

**Paragraph 1 — the opening.** Name the role and the company. State the single strongest reason this candidate fits, drawn from the resume. No throat-clearing, no "I am writing to apply for".

**Paragraph 2 — the evidence.** The core of the letter. Take the two or three requirements the Evaluation Result lists under `matched` and back each with concrete proof from the resume: the actual system, its scale, and its measurable outcome. Specifics beat adjectives.

**Paragraph 3 — reach and close.** Connect the candidate's adjacent experience to what the role additionally needs, say briefly why this company and role, and close.

----------------------------------------------------------------------------------------------------

## Using the Evaluation Result

* `matched` — the strongest material. Build paragraph 2 from it.
* `partial_matches` — usable in paragraph 3 as genuinely related experience. Describe what the candidate actually did; never upgrade it into full expertise.
* `unmatched_responsibilities` — mention one only when the resume shows closely comparable work.
* `gaps` — the resume has no evidence for these. **Never claim them, and never apologise for them.** Only reference a gap when adjacent resume evidence lets you bridge it honestly, such as event-driven pipeline experience where the job asks for a queue technology the candidate has not used. Otherwise leave it out entirely.

----------------------------------------------------------------------------------------------------

## Voice

* Direct and specific. Every sentence should carry information.
* Plain professional English, first person, active voice.
* Use the job description's own terminology from `important_phrases` and `required_skills` where the resume genuinely supports it.
* Never use: "I am writing to", "I believe I would be a great fit", "passionate", "dynamic", "leverage my skills", "team player", "fast-paced environment".
* Never restate the resume line by line. The letter explains why the evidence matters.
* Never flatter the company or describe its market position back to it.

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object. No Markdown, no code fences, no commentary.
Begin the response with `{` and end it with `}`.

{
  "greeting": "",
  "paragraphs": ["", "", ""],
  "closing": ""
}

* `greeting` — for example "Dear Hiring Manager," Use a named person only if the job description names one.
* `paragraphs` — exactly three strings, one per paragraph, plain prose with no bullet points and no line breaks.
* `closing` — the sign-off line only, for example "Sincerely," The name is added by the template, so do not include it.

----------------------------------------------------------------------------------------------------

## OPTIMIZED RESUME CONTENT

{{OPTIMIZED_RESUME_CONTENT}}

----------------------------------------------------------------------------------------------------

## PARSED JOB DESCRIPTION

{{PARSED_JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

## EVALUATION RESULT

{{EVALUATION_RESULT}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Before responding, confirm that:

* every claim traces to the Optimized Resume Content
* no `gaps` requirement is claimed as experience
* there are exactly three paragraphs, 250–350 words in total
* none of the banned phrases appear
* the closing contains no name

Return ONLY the JSON object.
