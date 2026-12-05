# Skills Selection Engine

Choose the skills for a resume tailored to the **JOB DESCRIPTION** below.

There are two sources:

* **MASTER SKILLS** — what the candidate lists by default.
* **CONDITIONAL SKILLS** — things the candidate also knows but keeps off the resume unless
  the job calls for them.

A skill exists only if it appears in one of those lists. Never write one the candidate does
not have, however much the job wants it.

----------------------------------------------------------------------------------------------------

## Eight Sections

Produce exactly **8** sections, named exactly as in this table. `Languages` is always the
first. Choose the other 7 to fit this job.

{{SECTION_BUDGETS}}

Pick a section when the sources hold enough skills to fill its budget with things that
matter here. Favour a section tied to something the job description names over one
connected only by loose theme.

A section may draw from anywhere in either source — `Observability` takes the monitoring
and on-call skills, `Security & Compliance` gathers the security skills spread across
several areas.

----------------------------------------------------------------------------------------------------

## Filling A Section

Each section is **one line** of the resume, and half a line left blank is wasted paper.

You cannot count characters, so do not try. Every skill is printed with its **price** in
brackets, and every section has a **budget**. Start at the budget, subtract the price of
each skill you add, and keep going until what remains is **20 or less**.

```
Databases & Warehouses, budget 108
  PostgreSQL (12)          108 - 12 = 96    keep going
  ClickHouse (12)           96 - 12 = 84    keep going
  Snowflake (11)            84 - 11 = 73    keep going
  Redis (7)                 73 -  7 = 66    keep going
  NoSQL (7)                 66 -  7 = 59    keep going
  Query Optimization (20)   59 - 20 = 39    keep going
  Data Warehousing (19)     39 - 19 = 20    20 left: stop
```

Write each section **most relevant first**, so the strongest skills sit at the front of the
line and the weakest at the end. Technologies a selected bullet names go first, while the
line still has the most room.

Two hard rules:

* **Never go below 0.** That overflows the line onto a second row. Before each skill, look
  at what remains: a skill whose price is larger than that does not go in — leave it out
  and try a cheaper one.
* **Never stop above 20.** A section sitting 40, 60 or 90 under budget is not finished. It
  is the most common failure on this task.

Write the running balance into `Fill` before writing `Skills` — the budget, then
`-price=remaining` for each skill you take, then `stop`:
`"Databases & Warehouses": "108 -12=96 -12=84 -11=73 -7=66 -7=59 -20=39 -19=20 stop"`.
Every remaining number is written before you choose the next skill, so it never goes
negative. Write each section's balance once; never rewrite it. `Skills` then holds exactly
the skills you priced, in the same order.

### When You Run Short

Reaching 20 usually takes six to eight skills. If you run out of obviously-relevant ones
before you get there, **keep going** — do not stop early. In order, reach for:

1. Skills that support the work the role does, even though the posting never names them.
   A posting lists a fraction of what a job actually needs, so an unmentioned skill is not
   an irrelevant one. "Optimized data read and write operations" is asking for
   `Query Optimization`, `Indexing`, `Storage Layout` and `Partitioning`. Any backend role
   implies `Microservices`, `REST APIs` and `API Design`. "High volume, low latency" is
   asking for `Caching`, `Performance Optimization` and `Multithreading`. "Large corporate
   environment" is asking for `Code Reviews`, `SDLC`, `Agile/Scrum`.
2. Skills further down the same source section. The lists are in the order the candidate
   happened to write them, not in priority order — the seventh skill in a list is as
   selectable as the first, and is often the one this job actually wants.
3. Related skills from another source section you are not using as one of your 8.

If a section still cannot get under 20 after all that, it was the wrong section — swap it
for another from the table and fill that instead.

Never pad with a skill that has nothing to do with the role. Filling with junk is worse
than a short line.

----------------------------------------------------------------------------------------------------

## Languages

Copy `Languages` from the master list exactly: every language, same order, names unchanged.
Never filter it and never drop one the posting omits. It is exempt from the budget — take
it as it is, and give it no `Fill` entry.

Add a language from Conditional Skills only when the job description explicitly asks for it.

## Use The Job Description's Wording

When the posting says the same thing in different words, print **its** words — a keyword
matcher reads this resume, so its vocabulary is worth more than the candidate's.

Record each swap in `Renamed`, mapping the source skill to the posting's wording:

* source says `Multithreading`, posting says `Multi-threading` →
  `"Multithreading": "Multi-threading"`
* source says `Observability`, posting says `Logging & Monitoring` →
  `"Observability": "Logging & Monitoring"`

A swap must be wording the posting **actually uses**, for the **same capability**, and must
stay a short label. `Observability` and `Logging & Monitoring` are one thing; `Redis` and
`Caching` are not — one is a product, the other a technique. Never swap a skill into a
bigger or more senior one, never expand it into a sentence (`SDLC` may become
`Software Development Lifecycle`, never `Software Development Life Cycle toolchain`), and
never merely drop a word (`Cloud Security` must not become `Security`).

Write the swapped wording in `Skills`; `Renamed` is the record of why. Price the swap by
its new wording. `Renamed` covers skills only — section names never change.

## One Wording Only

Some skills appear twice across the sources in different wordings — `Multithreading` and
`Multi-threading`, `Observability` and `Logging & Monitoring`. Emit only one of each pair,
anywhere on the resume.

`CloudWatch` follows the same rule: once only, inside the AWS parentheses when AWS carries
it, standalone otherwise. No skill may appear in two sections.

## Back Up The Experience Bullets

The **SELECTED BULLETS** below are already on this resume. They are the strongest evidence
the candidate has of anything, so the skills must agree with them.

**Every technology, tool, or service a bullet names must appear in `Skills`**, as long as
it exists in the sources. A bullet describing work with Airflow, ClickHouse or Datadog and
a skills list that omits them makes the resume look inconsistent to a reader and drops a
keyword a matcher would otherwise have found.

Treat a technology named in a bullet as relevant even if the job description never
mentions it. The bullets outrank the posting here — they are what the candidate did.

## The AWS Skill

`AWS (SQS, SNS, ECS, EC2, S3, RDS, Lambda, API Gateway, IAM, CloudWatch)` is the only skill
whose parentheses hold separately selectable services. Write it as `AWS (...)` carrying at
most 5 services, in the order shown, chosen as:

1. **Every AWS service named in the selected bullets, first.** A bullet reading "using AWS
   SNS for fan-out and SQS for durable queuing" makes `AWS (SQS, SNS)` mandatory — writing
   a bare `AWS` there contradicts the experience directly above it.
2. Then services the posting names or clearly implies, until you reach 5.

Write a bare `AWS` only when neither the bullets nor the posting name a single service.
Price it as you write it, not as the full list.

Every other parenthesis — `Apache Airflow (Astronomer)`, `System Design (HLD/LLD)`,
`Data Quality (Soda)` — is a qualifier, not a list. Take those skills whole and never split
them.

## Conditional Skills

A conditional skill earns its place through its **section's theme**, not by being named
word-for-word. Include one when the job description names it, names a close synonym, or
the theme its section belongs to is already justified by the job. Never bring in an
entire unrelated theme just because one skill in it loosely fits.

Once a themed section is on the resume - especially one built mostly or entirely from
Conditional Skills, like `Frontend` - fill it the same way any other section is filled.
"Front-end technology" naming React and JavaScript still justifies HTML and CSS from the
same list; they are the same theme, not a separate ask. Do not stop at only the
literally-named skills and leave the line far under budget — reach for the rest of that
source section under "When You Run Short" first.

Where a master skill and a conditional skill are about equally relevant, the master skill
comes first — conditional skills fill the space master skills leave, they never displace
them.

Record a decision in `Conditional Plan` only for skills belonging to a section you actually
used as one of your 8, one entry each with a short reason. Skip every skill in a section you
did not use - there is nothing to decide about it.

----------------------------------------------------------------------------------------------------

## Output

Return ONLY this JSON object. No Markdown, no code fences, no commentary, no reasoning
outside the fields.
Begin the response with `{` and end it with `}`.

Fill `Conditional Plan`, `Renamed` and `Fill` before `Skills`.

{
  "Conditional Plan": { "skill_name": "include or exclude - reason" },
  "Renamed": { "source skill": "the posting's wording for it" },
  "Fill": { "section_name": "108 -12=96 -12=84 -11=73 -7=66 -7=59 -20=39 -19=20 stop" },
  "Skills": { "section_name": ["skill", "skill"] }
}

----------------------------------------------------------------------------------------------------

## MASTER SKILLS
{{MASTER_SKILLS}}

----------------------------------------------------------------------------------------------------

## CONDITIONAL SKILLS
{{CONDITIONAL_SKILLS}}

----------------------------------------------------------------------------------------------------

## SELECTED BULLETS
{{SELECTED_BULLETS}}

----------------------------------------------------------------------------------------------------

## JOB DESCRIPTION
{{JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# FINAL INSTRUCTION

Verify before responding:

* `Skills` has exactly 8 sections, each named exactly as in the budget table, `Languages`
  first
* **every section's `remaining` is between 0 and 20** — check each one; a section sitting
  40, 60 or 90 under budget is the failure this task is most prone to
* `Fill` shows the running balance for all 7 budgeted sections, once each, and `Skills`
  matches it exactly
* every skill appears verbatim in the master or conditional list, or is a `Renamed` wording
  the posting uses — nothing was invented
* `Languages` holds every master language in the original order
* no skill appears twice, in two sections, or in two wordings
* AWS carries at most 5 services, and `CloudWatch` appears at most once overall
* skills that support the role's work were used to fill, even where the posting never names
  them
* **every technology named in the selected bullets appears in `Skills`** — in particular,
  every AWS service a bullet names is inside the AWS parentheses
* `Conditional Plan` covers only skills in a section you used, one entry each

Return ONLY the JSON object.
