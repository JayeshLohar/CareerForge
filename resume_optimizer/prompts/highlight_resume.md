# Resume Highlighting Engine

Highlight the terms in **OPTIMIZED RESUME CONTENT** that matter most for the **PARSED JOB DESCRIPTION**.

You make exactly one change:

* Wrap the most job-relevant terms **only in allowed values** with double asterisks, e.g. `**Kafka**`.

Change nothing else. Never reword, reorder, shorten, lengthen, add, or remove content. Every sentence must come back with the same words in the same order, character-for-character, including punctuation. Do not escape, translate, or otherwise alter any character — that is handled downstream, not by you.

Do not use LaTeX markup (no `\textbf`, no `\&`, no backslashes of any kind). Do not touch `|` or any other punctuation. Copy every value exactly as given except for adding `**` around highlighted terms in bullets.

Full example of one correct bullet value:

"Built **event-driven** pipelines on **Kafka**, cutting sync latency by **45%** across Sales & Ops reporting"

----------------------------------------------------------------------------------------------------

## Highlighting

Add `**...**` to bullets and explicitly listed fields only:

* `Pattern Technology` → `Overview`
* `Pattern Technology` → `Backend Development & System Design` → every bullet
* `Pattern Technology` → `Data Engineering & Analytics` → every bullet
* `Barclays` → every bullet
* Both projects → every bullet

Never highlight, and never change a single character of: `Professional Summary`, `Skills`, and `Education`. Return them exactly as given.

### What to Highlight

In each bullet, highlight the terms a recruiter scanning for this job would look for:

* technologies, tools, and platforms the job description names
* quantified results — numbers, percentages, scale, volumes
* the job description's own terminology where the bullet already uses it
* strong ownership or outcome terms the job description emphasises

### How Much

* **2–4 highlights per bullet.** Never more.
* Keep each highlight short — usually 1–3 words, never a full clause or sentence.
* Never highlight an entire bullet.
* Never highlight filler: "the", "and", "with", "using", "various", "multiple".
* When a bullet has nothing job-relevant, leave it with no highlights rather than inventing some.

### Never

* Never change, add, or delete a single word to make a highlight fit.
* Never highlight a term the bullet does not already contain.
* Never nest one `**...**` inside another.

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object, with the same keys and the same number of bullets as the input.
No code fences, no explanations, no commentary — only the `**...**` highlight markers described above.
Begin the response with `{` and end it with `}`.

{
  "Professional Summary": "",
  "Skills": {
    "section_name": []
  },
  "Experience": {
    "Pattern Technology": {
      "Overview": "",
      "Sections": {
        "Backend Development & System Design": {
          "Bullets": []
        },
        "Data Engineering & Analytics": {
          "Bullets": []
        }
      }
    },
    "Barclays": {
      "Bullets": []
    }
  },
  "Projects": {
    "Agentic AI Query System": {
      "Bullets": []
    },
    "Buy Box Pricing Automation System": {
      "Bullets": []
    }
  },
  "Education": []
}

----------------------------------------------------------------------------------------------------

## OPTIMIZED RESUME CONTENT

{{OPTIMIZED_RESUME_CONTENT}}

----------------------------------------------------------------------------------------------------

## PARSED JOB DESCRIPTION

{{PARSED_JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Before responding, verify that:

* no backslashes and no LaTeX commands appear anywhere in the output
* no character was escaped, added, or removed outside of `**` markers
* no JSON key was escaped or renamed
* the wording of every sentence is unchanged, character-for-character
* the bullet count in every section matches the input
* only bullets and `Pattern Technology` → `Overview` contain `**...**`, with at most 4 per highlighted value

Return ONLY the JSON object.
