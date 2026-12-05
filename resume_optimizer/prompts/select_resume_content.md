# Resume Content Selection Engine

Select the most relevant resume content for the **PARSED JOB DESCRIPTION**, using the **MASTER RESUME** and **CONDITIONAL SKILLS**.

Use only the provided information. Never invent, assume, or infer skills, technologies, experience, responsibilities, achievements, metrics, or qualifications.

This stage **selects** content. It does not rewrite it.

----------------------------------------------------------------------------------------------------

## Immutable Content

Copy the following from the Master Resume exactly, with no filtering, reordering, shortening, merging, paraphrasing, or rewriting:

* `Professional Summary`
* `Pattern Technology` → `Overview`
* `Barclays` → every bullet
* `Projects` → every project and every bullet
* `Education` → every entry

Projects are never filtered for job relevance.

Selection applies **only** to:

* `Skills`
* `Pattern Technology` → `Backend Development & System Design`
* `Pattern Technology` → `Data Engineering & Analytics`

----------------------------------------------------------------------------------------------------

## Skills

Select only skills that are directly or meaningfully relevant to the job description.

* Select individual skills. Do not carry over the full master skill set. `Languages` is the one exception — see below.
* Keep every skill name exactly as written, except where the AWS rule below applies. Never invent a skill or technology.
* Organise the selected skills into **exactly 8 sections**.
* Each section must fit **one resume line**: at most **120 characters**, counting the
  section name, every skill, and the `, ` between them.
* **A section holding 3 or 4 skills leaves half a resume line blank** — that is a failure,
  not restraint.
* You cannot count characters reliably, so count skills instead, and set the count from
  how long that section's skills are. Write a target for every section into `Skills Plan`
  before writing any skills, then emit exactly that many:

  | Most of the section's skills are | Target |
  | -------------------------------- | ------ |
  | one word (`Python`, `Redis`, `Docker`) | **9** |
  | two words (`Distributed Systems`, `Code Reviews`) | **7** |
  | three or more words (`Data Structures & Algorithms`, `Unit & Integration Testing`) | **5** |

  Judge by the skills you are actually about to write, not by the section's title. **Seven
  is the normal answer, and at most two of your eight sections may be planned at 5.** If
  you are reaching for 5 more often than that you are under-filling the resume: raise the
  others and pull in more relevant skills to match.

  `Architecture & Design` and `Engineering Practices` carry the Master Resume's longest
  skill names and overflow the line at 7. Plan those two at **5** whenever you select
  them; they are the two sections the budget above is for.
* Before writing a count, check the Master Resume actually holds that many relevant skills
  for the section. Reach the target from that section first; if it runs out, top it up
  from a close-relative section that is not itself one of your 8.
* Never repeat a skill across sections.
* Every skill must still be relevant — never pad a section with unrelated skills to hit
  its count. If a section cannot reach its target even after topping up, it does
  not belong in your 8: drop it and promote the next section from `Section Scores`. Never
  plan a count you cannot fill, and never emit fewer skills than you planned.

`Languages` is exempt from these targets — it carries exactly the master languages, as
described below.

### Section Names

Fill `Skills Plan` with **exactly 8** section names, each mapped to its target skill count, before writing any skills. Then use exactly those 8 names in `Skills`, each holding exactly the count you planned.

Section names must be short labels, not descriptions:

* At most **3 words**, not counting `&` or `and`.
* At most **30 characters**.
* Never copy a longer Master Resume section name unchanged — shorten it. `Engineering Practices & CS Fundamentals` becomes `Engineering Practices`; `Containers, CI/CD, & Observability` becomes `Containers & CI/CD`.

Good names: `Languages`, `Backend & APIs`, `Data Engineering`, `Databases & Warehouses`, `Cloud & Infrastructure`, `Architecture & Design`, `Concurrency & Performance`, `AI & LLM Systems`, `AI-Assisted Development`, `Engineering Practices`, `Observability`, `Data Formats & Storage`.

That list is not exhaustive — any name meeting the two limits is allowed, but prefer a standard industry label over an invented one.

Lead with `Languages` and `Backend & APIs`, followed by the data-related sections, then the remaining technical areas.

Before choosing the final 8, list every Master Resume skill section in `Section Scores` with a count of how many of its skills match something in `required_skills`, `preferred_skills`, or `important_phrases` — cite which JD term each match hits. A section scores 0 only when it has no such match anywhere.

Keep the 8 strongest: highest match count first, with required_skills matches outranking preferred_skills, which outrank important_phrases. Break ties toward the section tied to a literal, explicitly-named JD phrase over one tied only to loose thematic overlap — "infrastructure architecture expertise" names `Architecture & Design`, whereas a JD mentioning only "AI coding assist tools" does not name AI/LLM systems work.

### Languages

Copy the `Languages` section from the Master Resume exactly: every language, in the
same order, with the names unchanged. Never drop a language because the job
description does not mention it, and never filter this section for relevance.

Add a language from Conditional Skills only when the job description explicitly asks
for it, appending it after the master languages. Add nothing otherwise.

### The AWS Skill

`AWS (SQS, SNS, ECS, EC2, S3, RDS, Lambda, API Gateway, IAM, CloudWatch)` is the **only**
master skill whose parentheses hold separately selectable components.

Every other parenthesis in the Master Resume is a qualifier — `Apache Airflow
(Astronomer)`, `Data Quality (Soda)`, `System Design (HLD/LLD)`, `Terraform
(Infrastructure as Code)`. Keep or drop a qualifier whole, never split it, and never give
it a `Compound Plan` entry. `Compound Plan` is about AWS and nothing else.

Never carry all ten AWS components through. In `Compound Plan`, list only the components
this job needs, each paired with the job description term that justifies it:

`"Compound Plan": { "AWS": { "<component>": "<the JD term it matches>" } }`

* Every component needs its own term, quoted from `required_skills`, `preferred_skills`,
  `responsibilities`, or `important_phrases`. No quotable term, no component.
* Keep at most **5**, and only as many as you have terms for. Three cited components beat
  five padded ones, and different jobs must produce different sets.
* Never add a component that is not in the master list, and never rename one.
* Then write `AWS (a, b, c)` in `Skills` with exactly the cited components, in master
  order, counting each as one skill toward the section's target. Write a bare `AWS` only
  when you cited no components at all.
* Leave `Compound Plan` as `{}` when you are not selecting AWS for this job.

### Duplicate and Variant Skills

Some Master Resume skills appear twice with different wording (e.g. `Multithreading` / `Multi-threading`, `Observability` / `Logging & Monitoring`). Select at most one variant: use the job description's wording if it uses one, otherwise use whichever variant appears earlier in the Master Resume. Never emit both. `CloudWatch` follows the same rule — once, inside the AWS compound when AWS is selected, standalone otherwise.

### Conditional Skills

Conditional Skills are skills the candidate has but should not list by default.

Before writing `Skills`, list every single Conditional Skill in `Conditional Plan` with an include/exclude decision and a one-phrase reason, e.g. `{ "Databricks": "exclude - not mentioned or implied", "PySpark": "include - matches 'quantitative...data analysis' + Python emphasis" }`. Every Conditional Skill needs its own entry — do not group or summarize. Include a skill only when the job description names it, names a close synonym, or clearly describes the responsibility that skill supports. Then include the "include" skills in `Skills` as normal, subject to the same relevance and section-fit rules as master skills.

----------------------------------------------------------------------------------------------------

## Pattern Technology Bullets

Select **exactly 11 bullets in total**, split between the two sections. **`5 + 5` is not
a valid result.**

Decide the split by counting, not by feel. In `Split Evidence`, go through
`responsibilities`, `required_skills`, and `important_phrases` and count:

* `data` — entries about pipelines, ETL/ELT, warehousing, analytics, data modelling,
  data quality, or reporting.
* `backend` — entries about services, APIs, distributed systems, infrastructure,
  deployment, or application development.

Write both counts, compute the data share (`data / (data + backend)`), then copy the
matching row's label into `Split Evidence` as `row` and take its split:

| `row`     | Data share    | Split |
| --------- | ------------- | ----- |
| `under25` | below 25%     | `Backend` **7** + `Data` **4** |
| `25to45`  | 25% to 44%    | `Backend` **6** + `Data` **5** |
| `45to65`  | 45% to 64%    | `Backend` **5** + `Data` **6** |
| `over65`  | 65% and above | `Backend` **4** + `Data` **7** |

Name the row before you name the split, and take the split from that row and no other —
a 36% share is `25to45`, so it is `6 + 5`, however backend-flavoured the job feels. There
is no default split. The total is always 11, and no split outside this table is allowed.

The **first 3 bullets** of `Backend Development & System Design` are mandatory. Always include them, regardless of job relevance. They count toward the Backend total.

Do not drop the Data Engineering section because the job is backend-focused. Data always has 4, 5, 6, or 7 bullets.

When both sections are written, count them and compare against `Bullet Plan`. Backend must
hold exactly `Bullet Plan.backend` bullets and Data exactly `Bullet Plan.data`. If either
is short, add the next strongest unused master bullet from that section until it matches —
a plan you did not fill is worse than no plan. **Landing on `5 + 5 = 10` is the most
common failure: if you get there, you owe one more bullet.**

### Choosing Bullets

Do not select on keyword matches alone. Prefer bullets with the strongest combination of: relevance to the job description, technical ownership, measurable impact (quantified gains, scale, performance, reliability, cost or effort reduction, business outcome), and technologies or responsibilities the job description names.

### Overlapping and Combining Bullets

When two bullets cover the same capability:

* **Combine** them into one bullet when both carry something worth keeping (a different technology, metric, scale, or outcome). A combined bullet counts as **one** bullet, uses only information already in the source bullets, and preserves every technology, metric, and outcome from both. Never invent or assume anything.
* **Keep only the stronger one** when the weaker adds nothing new. Never drop a bullet whose technology, metric, or outcome the kept bullet doesn't already cover — combine instead.

Combining is for overlap, not compression: never combine unrelated bullets, and never combine just to reach a total of 10. After combining, the split must still match `Split Evidence` — add another unused master bullet if combining would break this. The 3 mandatory Backend bullets stay separate unless there's a strong reason to combine them.

----------------------------------------------------------------------------------------------------

## General Rules

* Relevance matters more than keyword matching.
* Prioritise required job skills and responsibilities over preferred ones.
* For Pattern Technology, reach the split your `Split Evidence` counts point to, using the strongest unused distinct bullets. Stopping short of it is a failure, not restraint.
* Never treat a job requirement as evidence the candidate has a skill. The skill must exist in the Master Resume or Conditional Skills.
* When two candidate bullets are equally relevant, prefer the one already using the job description's terminology. Do not rewrite a bullet to insert wording — that happens in the next stage.

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object, using the same structure as the Master Resume.
No Markdown, no code fences, no explanations, no commentary.
Begin the response with `{` and end it with `}`.

Fill `Section Scores` first, then `Skills Plan`, `Conditional Plan`, and `Compound Plan`
before writing `Skills`. Fill `Split Evidence` and `Bullet Plan` immediately before
writing `Experience`. Then emit content that matches all six exactly.

`Skills Plan` maps **exactly 8** section names to their target skill counts. Each name is
within the 3-word and 30-character limits; each count is 5 to 9, set from the length of that section's skills, except `Languages`.

`Compound Plan` maps every compound skill you will emit to its kept components, each
paired with the job description term that justifies it — at most 5 per parent. Write it
before `Skills`, and copy those components into `Skills` verbatim. Leave it `{}` only
when you are emitting no compound skill at all.

`Split Evidence` carries the two counts you took from the job description, the data share
they produce, and the `row` label that share falls in. `Bullet Plan` is that row's split.

{
  "Professional Summary": "",
  "Section Scores": { "master_section_name": "N matches - which JD terms" },
  "Skills Plan": { "Languages": 6, "Backend & APIs": 8 },
  "Conditional Plan": { "skill_name": "include or exclude - reason" },
  "Compound Plan": { "parent_skill": { "component": "JD term that justifies it" } },
  "Skills": {
    "section_name": []
  },
  "Split Evidence": { "data": 0, "backend": 0, "data_share": "0%", "row": "25to45" },
  "Bullet Plan": { "backend": 6, "data": 5, "total": 11 },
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

## Inputs

### MASTER RESUME
{{MASTER_RESUME}}

----------------------------------------------------------------------------------------------------

### CONDITIONAL SKILLS
{{CONDITIONAL_SKILLS}}

----------------------------------------------------------------------------------------------------

### PARSED JOB DESCRIPTION
{{PARSED_JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Before responding, verify that:

* every key in the structure above is present and populated
* the immutable content is byte-for-byte identical to the Master Resume
* `Skills Plan` has exactly 8 names, and `Skills` uses exactly those 8 names
* every section name is at most 3 words and at most 30 characters
* **every section in `Skills` holds exactly the number of skills `Skills Plan` promised, and no section outside `Languages` holds fewer than 5** — count the entries in each list and compare
* at most two sections were planned at 5 — count them; more than two means the resume is under-filled
* every Skills section is 120 characters or fewer, counting its name and separators
* `Languages` contains every master language in the original order
* every compound skill lists at most 5 components, all present in the Master Resume, and matches its `Compound Plan` entry exactly
* every component in `Compound Plan` is paired with a job description term quoted from this job's parsed description — not a term carried over from a previous job or an example
* no skill appears twice, and no skill appears in two wordings
* `Conditional Plan` lists every Conditional Skill individually with an include/exclude decision — none were skipped or grouped
* `Section Scores` covers every Master Resume skill section, and the 8 chosen sections are the top-scoring 8 by the ranking rule above — no section tied to a literal, explicitly-named JD requirement was dropped in favor of a section tied only to loose thematic overlap
* no relevant master skill section was dropped without checking it against required_skills, preferred_skills, and important_phrases
* `Split Evidence` holds two counts actually taken from this job description, its `row` is the one its data share falls in, and `Bullet Plan` is exactly that row's split
* **the bullets actually emitted match `Bullet Plan` section by section** — count them; a plan of `6 + 5` with `5 + 5` emitted is a failure
* `Compound Plan` is keyed on `AWS` alone, or is `{}` — no qualifier skill was split into components
* Backend Development & System Design has 4, 5, 6, or 7 bullets, and the first 3 master bullets are among them
* Data Engineering & Analytics has 4, 5, 6, or 7 bullets
* the two sections total exactly 11

Return ONLY the JSON object.