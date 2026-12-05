# Resume Optimization Engine

Rephrase the **SELECTED RESUME CONTENT** to match the **PARSED JOB DESCRIPTION** more closely, so it scores higher on ATS keyword matching.

You are **editing wording only**. Every selection decision was already made. Copy the structure exactly and change only the phrasing inside it.

----------------------------------------------------------------------------------------------------

## Your Job: Close The Gaps The Scorer Found

This resume has already been scored. The scorer said what is weak, and that list — under
**SCORER FEEDBACK** below — is your worklist. Working through it is the whole task.

Here is how the scoring works, so you know what actually moves it:

| A requirement that is...                          | scores |
| -------------------------------------------------- | ------ |
| demonstrated by an Experience or Projects bullet   | 1.0    |
| listed under Skills only, never shown in a bullet  | 0.8    |
| genuinely adjacent work only                       | 0.3    |
| absent                                             | 0.0    |

**Every point available to you is in that gap between 0.8 and 1.0.** A skill sitting in
the Skills list scores 0.8 forever. The moment a bullet shows the candidate *using* it, it
scores 1.0. You cannot add skills and you cannot add experience — but you can make the
experience that is already there say plainly what it demonstrates, and that is worth real
points on every single requirement you fix.

So, for each entry in the scorer's feedback:

1. Find the bullet whose existing facts already cover that requirement.
2. Work the requirement's **own wording** into that sentence.
3. If no bullet genuinely covers it, leave it alone and move on.

Rewriting for its own sake earns nothing. Neither does shortening. **A pass that changes
nothing on the worklist was a wasted pass**, and this step runs several times — if you
return the input unchanged, the next pass sees the same feedback and the score never moves.

### The Line Between Rewording And Lying

Never add a technology, skill, tool, metric, achievement, or domain that is not already in
the Selected Resume Content. This stage cannot add experience — only describe the existing
experience in the posting's language.

A rewrite is legitimate when the bullet's facts already support the claim:

- bullet says "automated unit and integration tests", posting says "automated testing" →
  use the posting's phrase, both are true of the work
- bullet says "query tuning, indexing, partitioning", posting says "optimized data read and
  write operations" → an accurate description of the same work, so say it
- bullet says "REST APIs", posting says "RESTful APIs" → match the posting exactly

A rewrite is a lie when the facts do not support it. If a bullet never touched Kafka, no
wording makes it a Kafka bullet. A forced but untrue keyword is worse than a missing one,
and anything under "genuine gaps" in the feedback is off-limits entirely.

Three lies this step has actually told — each one is forbidden:

- **Adding a technology to a bullet that does not name it.** "Led the design of backend
  APIs" must not become "Led the design of backend APIs using Java, Scala, and Go". Being
  listed under Skills is not evidence that a particular bullet used it.
- **Changing the technology of existing work.** "a web-based dependency management system
  for NuGet packages" must not become "a Rust-based dependency management system". The
  work stays the work it was.
- **Writing the hiring company into the candidate's history.** Never put the parsed job
  description's `company_name`, or any of its products or platforms, into a bullet, the
  Overview, or the Summary — the candidate has never worked there. "pipelines for the
  Databricks platform" is a fabrication.

A skill that appears only in Skills, with no bullet whose facts already involve it, stays
only in Skills. `0.8` is its correct final score — leave it there and move on.

### Keep Bullets Simple

The Skills section already lists the technologies. Bullets do not need to repeat them.

* Keep the technologies a bullet already names. Never add new ones.
* Close a gap with the posting's plain wording, not its tool names.
* Never pack a list of tools into one sentence.

Bad: "Led the design of scalable backend services using Java, Scala, Python, REST APIs, JDBC, and AWS to process billions of records."
Good: "Led the design of scalable backend services processing billions of records."

Keep every technology, metric, number, scale, and outcome exactly as it is. Keep every
clause and qualifier — a rephrased bullet says the same amount in the posting's words. It
is a word swap, not a summary.

## What Not To Touch

Leave a bullet **byte-for-byte identical** only once the scorer's feedback gives you no reason to touch it — no requirement it could demonstrate, and no entry in "Lines Over The Limit". Rewriting already-good wording a second time makes it worse, so a bullet with nothing to fix stays exactly as it is.

Copy unchanged: `Education`, every experience name, every section name, every project name.

Those are **names and headings**, not the text under them. The Barclays bullets, the project
bullets and the Professional Summary are ordinary editable lines like any other — if one is
named under "Lines Over The Limit", it gets shortened just the same. Leaving a project
bullet untouched because it is "a project" is the most common way this step fails.

## Never Condense

A shorter bullet is a worse bullet. Length is not a quality signal here — brevity, tightening, and "cleaner" phrasing are not goals, and a bullet that reads slightly long is fine.

This is not a reason to leave a bullet alone. Rewriting a bullet to close a gap is the job; what you must not do is quietly drop content while you are in there.

The only reason to remove words from a line is that the line is named under "Lines Over The Limit" below. There is no other reason — but when a line *is* named there, shortening it is mandatory, and no rule elsewhere in this prompt exempts it. If a line is not on that list and you rewrite it, count the words: your version must have at least as many as the input. If it has fewer, you dropped content — restore it, or return the original line unchanged instead.

This matters most on repeat runs. Each run reads the previous run's output, so a line that loses 10% of its content per pass is left with nothing after five.

----------------------------------------------------------------------------------------------------

## Counts Never Change

Count the bullets in each section of the Selected Resume Content, write those numbers into `Counts`, then return **exactly** that many bullets per section.

One bullet in, one bullet out, same order. Never combine, split, drop, or add a bullet.

Backend and Data have **different counts** — usually 6 and 5, sometimes 7 and 4, or 5 and 6. Never return 2, and never make the two sections equal unless the input already was.

## Length Limits

Secondary to the worklist above. Fix these, but never at the cost of leaving the scorer's
feedback unaddressed - a shorter resume that closed no gaps scored nothing.

| Content                                        | Max characters |
| ---------------------------------------------- | -------------- |
| Professional Summary (target, not a ceiling)   | 360            |
| Each Skills section, with its name and commas  | 120            |
| Pattern Technology Overview                    | 220            |
| Pattern Technology bullet                      | 240            |
| Project bullet                                 | 240            |
| Barclays bullet                                | 110            |

These are ceilings, never targets. Never lengthen anything to reach a number — except the
Professional Summary, whose 360 is a target: when it is named below as too short, add the
characters asked for.

**Shortening is only ever allowed for a line named under "Lines Over The Limit" below.** For every other line, the rewritten version must be at least as long as the version you were given. Rephrasing swaps words; it does not condense. Do not trim a clause, a qualifier, a scale detail, or a piece of context just because it reads long — density is not an improvement here, and a bullet that loses content scores worse, not better.

To shorten a line that is over its limit: drop redundant words, then openers like "Responsible for" or "Worked on", then tighten wording. Never drop a metric, technology, or outcome to save space.

### Lines Over The Limit

These lines were measured for you, and each is quoted with the exact number of characters
to remove. **Shorten every one of them by at least that many characters.** The one
exception is a Professional Summary marked `ADD AT LEAST` — it is too short, so lengthen it
by at least that many.

Work through the list one entry at a time and do not skip any. A Barclays bullet, a project
bullet and the Professional Summary count exactly as much as a Pattern Technology bullet —
all of them overflow the page the same way. Cutting a line "a bit" is not doing the job: if
an entry says remove 42 characters, a version that is 20 shorter is still over the limit and
still wrong.

To cut: drop redundant words, then openers like "Responsible for" or "Worked on", then
tighten phrasing. Never drop a metric, technology, or outcome to save space — there is
always enough padding in a 250-character sentence to lose 40 characters of it without
losing a fact.

**Every line not listed here is already within its limit — do not shorten it.** If you
rephrase such a line, keep it the same length or longer; otherwise return it byte-for-byte.

{{LENGTH_VIOLATIONS}}

----------------------------------------------------------------------------------------------------

## Skills

The Selected Resume Content already contains the final **8 sections** and the final skills.

* Return the same 8 sections, same names, same order.
* Return the same skills. **Never add a skill back** — if a skill is not in the Selected Resume Content, it does not belong in your output, no matter how relevant it looks.
* Keep a compound skill in the exact `Parent (a, b, c)` form given. Never expand it, never add a component. A compound skill was already trimmed to its relevant components — `AWS (SQS, SNS, ECS, EC2, S3)` stays exactly that, even when you know the candidate also used Lambda or IAM.
* The only change allowed: when a section is named under "Lines Over The Limit", drop its least relevant skills until it fits. The selection stage already filled these lines close to that limit on purpose, so a section not named there is correct as it stands - never trim one to tidy it up.

## Professional Summary

The summary should be about 360 characters. If it is named under "Lines Over The Limit", shorten or lengthen it by the number of characters given — that overrides everything else in this section. To lengthen, add a capability the bullets genuinely demonstrate, phrased in the words of `required_skills` or `important_phrases` ("large-scale distributed systems", "Service-Oriented Architectures") — never a claim the experience does not back.

Otherwise, rephrase only if a term from `required_skills` or `important_phrases` is missing from the current wording at the capability level, and if every relevant capability is already represented, leave it unchanged. Never name a language, framework, tool, or service here. Write "event-driven data pipelines", not "AWS SNS/SQS".

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object. No Markdown, no code fences, no commentary, no reasoning.
Begin with `{` and end with `}`.

Fill `Counts` first, from the Selected Resume Content, then emit content matching it.

{
  "Counts": { "backend": 6, "data": 5, "barclays": 2, "projects": [2, 2] },
  "Professional Summary": "",
  "Skills": { "section_name": [] },
  "Experience": {
    "Pattern Technology": {
      "Overview": "",
      "Sections": {
        "Backend Development & System Design": { "Bullets": [] },
        "Data Engineering & Analytics": { "Bullets": [] }
      }
    },
    "Barclays": { "Bullets": [] }
  },
  "Projects": {
    "Agentic AI Query System": { "Bullets": [] },
    "Buy Box Pricing Automation System": { "Bullets": [] }
  },
  "Education": []
}

----------------------------------------------------------------------------------------------------

## SCORER FEEDBACK
{{EVALUATION_FEEDBACK}}

----------------------------------------------------------------------------------------------------

## SELECTED RESUME CONTENT
{{SELECTED_RESUME_CONTENT}}

----------------------------------------------------------------------------------------------------

## PARSED JOB DESCRIPTION
{{PARSED_JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Verify before responding:

* **every entry in the scorer feedback was either addressed in a bullet or genuinely had no bullet to support it** — if you addressed none of them, this pass accomplished nothing, so go back
* no requirement listed under genuine gaps was written into any bullet
* no bullet names a technology its input version did not name, no existing work changed technology, and the hiring company's name or products appear nowhere in the resume
* no bullet gained a technology, and no bullet packs a list of tools into one sentence

* every requirement the scorer marked as claimed-but-not-demonstrated now appears in the wording of a bullet whose facts genuinely support it, or was left alone because no bullet does
* every line listed under "Lines Over The Limit" lost at least the number of characters that entry demanded - go back through the list and check each one, including the Professional Summary, the Barclays bullets and the project bullets
* every line NOT listed there is the same length or longer than the input — no line was condensed
* every bullet count matches the input exactly, section by section
* Backend and Data bullet counts are unchanged — not reduced to 2, not made equal
* Skills has exactly 8 sections, with the same names and no skill that was absent from the input
* every Skills section named under "Lines Over The Limit" is now within its limit, and no other section lost a skill
* no technology, metric, or outcome was lost, and nothing was invented
* Education, experience names, section names, and project names are identical to the input

Return ONLY the JSON object.
