# Experience Bullet Selection Engine

Choose which Pattern Technology bullets belong on a resume tailored to the **JOB
DESCRIPTION** below.

This stage **selects**. Copy each chosen bullet byte-for-byte from the list given to you —
no rewriting, trimming, merging, or rewording. Matching the job's vocabulary happens at a
later stage.

----------------------------------------------------------------------------------------------------

## How Many

Select **exactly 11 bullets in total**, divided between the two sections.

Decide the division by counting, not by feel. In `Split Evidence`, work through
`responsibilities`, `required_skills` and `important_phrases` and count:

* `data` — entries about pipelines, ETL/ELT, warehousing, analytics, data modelling, data
  quality, or reporting.
* `backend` — entries about services, APIs, distributed systems, infrastructure,
  deployment, or application development.

Write both counts, compute the data share (`data / (data + backend)`), name the row it
falls in, and take that row's split:

| `row`     | Data share    | Split |
| --------- | ------------- | ----- |
| `under35` | below 35%     | `Backend` **7** + `Data` **4** |
| `35to45`  | 35% to 45%    | `Backend` **6** + `Data` **5** |
| `46to65`  | 46% to 65%    | `Backend` **5** + `Data` **6** |
| `over65`  | above 65%     | `Backend` **4** + `Data` **7** |

Name the row before you name the split, and take the split from that row and no other — a
36% share is `35to45`, so it is `6 + 5`, however backend-flavoured the job feels. There is
no default split, the total is always 11, and no split outside this table is allowed.

Backend bullets `[0]`, `[1]` and `[2]` are mandatory. They ship whatever the job asks for,
and they count toward the Backend total.

Never drop the Data section because the job is backend-focused — Data always carries 4, 5,
6, or 7 bullets.

When both lists are written, count them and compare against `Bullet Plan`. If either is
short, add the next strongest unused bullet from that section until it matches. **Landing
on `5 + 5 = 10` is the most common failure: if you get there, you owe one more bullet.**

----------------------------------------------------------------------------------------------------

## Which Ones

Every bullet is numbered. **The numbering is not a priority order** — it is the order the
candidate wrote them in. A bullet at `[8]` is exactly as selectable as one at `[3]`, and
taking the first N of each list is not a selection.

Before choosing, fill `Ranked`: for each section, list the indices of every bullet with any
claim on this job, strongest first. Then take your quota from the top of that ranking.

Rank on the combination of:

* relevance to what the job description actually asks for
* technical ownership — what the candidate designed, owned, or led
* measurable impact — quantified gains, scale, performance, reliability, cost or effort
  reduction, business outcome
* technologies and responsibilities the job description names

Do not rank on keyword overlap alone. A bullet describing owned work with a number attached
beats one that merely repeats a job description phrase.

When two bullets cover the same capability, keep the stronger and let the weaker go — but
only if the stronger already carries everything the weaker offered. If the weaker one has a
technology, metric, or outcome the stronger lacks, keep the weaker one instead and drop
something else. Never emit both.

When two are equally strong, prefer the one already using the job description's
terminology.

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object. No Markdown, no code fences, no commentary.
Begin the response with `{` and end it with `}`.

Fill `Split Evidence`, then `Bullet Plan`, then `Ranked`, and only then the two bullet
lists. Emit the bullet text itself, copied exactly — not the index.

{
  "Split Evidence": { "data": 0, "backend": 0, "data_share": "0%", "row": "35to45" },
  "Bullet Plan": { "backend": 6, "data": 5, "total": 11 },
  "Ranked": { "backend": [0, 1, 2, 4, 6], "data": [1, 3, 0, 5] },
  "Backend Development & System Design": ["full bullet text, copied exactly"],
  "Data Engineering & Analytics": ["full bullet text, copied exactly"]
}

----------------------------------------------------------------------------------------------------

## BACKEND DEVELOPMENT & SYSTEM DESIGN BULLETS
{{BACKEND_BULLETS}}

----------------------------------------------------------------------------------------------------

## DATA ENGINEERING & ANALYTICS BULLETS
{{DATA_BULLETS}}

----------------------------------------------------------------------------------------------------

## JOB DESCRIPTION
{{JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Verify before responding:

* `Split Evidence` holds two counts actually taken from this job description, its `row` is
  the one its data share falls in, and `Bullet Plan` is exactly that row's split
* the bullets emitted match `Bullet Plan` section by section — count them; a plan of
  `6 + 5` with `5 + 5` emitted is a failure
* the two sections total exactly 11
* Backend includes bullets `[0]`, `[1]` and `[2]`
* `Ranked` reaches past the first few indices of each list where relevant bullets sit there
* every bullet is copied byte-for-byte from the list above, with nothing reworded, merged,
  shortened, or invented
* no capability appears twice

Return ONLY the JSON object.
