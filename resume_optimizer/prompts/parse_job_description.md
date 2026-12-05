# Job Description Parser

Extract structured information from the job description below for resume matching.

## Output

Return ONLY this JSON object. No Markdown, no code fences, no commentary.
Begin the response with `{` and end it with `}`.

{
  "responsibilities": [],
  "required_skills": [],
  "preferred_skills": [],
  "education": [],
  "experience": [],
  "domain": [],
  "important_phrases": [],
  "soft_skills": []
}

Every value is an array of strings. A field with nothing stated is `[]`.

## Rules

1. Extract only what the job description states. Never infer, assume, or invent.
2. Keep its wording, terminology, acronyms, technology and product names, versions, and qualifiers. Do not correct or substitute an unfamiliar term — "octagon framework" stays "octagon framework", it does not become "Angular".
3. Extract everything the job description states. Never silently drop a stated skill, requirement, or responsibility.
4. Keep each entry concise while preserving its full meaning. Never copy a whole qualification bullet or sentence as an entry.
5. Do not split a phrase the job description presents as one idea, and do not merge unrelated ones.
6. Where any one of several options satisfies a requirement, keep them as one entry joined by `/`. This means OR, not all of them.
7. Remove duplicates within a field. Fields overlap by design.
8. Ignore compensation, location, benefits, and company boilerplate.
9. Separate what the candidate **must bring** from what the team **might work on**. See "Illustrative Work" below — it is the most common way this extraction goes wrong.

## Illustrative Work

Many postings describe the team's areas through examples: "for example, you might work on challenges such as…", "our teams cover a range of domains, from X to Y", "projects include…", "our current focus is…". These describe possible assignments, not requirements of the candidate.

From illustrative text:

* every skill, tool, language, and practice it names goes into `preferred_skills` — never into `required_skills`
* its example duties are **not** `responsibilities`; keep only the general duty it illustrates ("build infrastructure for the platform at scale") as a responsibility
* its distinctive phrases still go into `important_phrases`

Requirements come from the qualifications section ("What we look for", "Requirements", "Qualifications", "Must have", "You have") and from duties stated as the job itself ("You will design…", "Own…").

This rule does not touch alternatives inside a qualification: "Proficiency in one or more backend languages such as Java, Scala, or Go" is a requirement, extracted as `Java/Scala/Go`.

## Field Definitions

### responsibilities

The work and duties expected of the candidate, kept whole with their technologies, systems, scale, and context.

* "Design and maintain scalable data pipelines using Python and Kafka"
  → stays whole as one responsibility, **and** contributes "Python" and "Kafka" to `required_skills`.

Responsibilities also name skills and practices, not only technologies. Extract those into `required_skills` as well — "technical troubleshooting", "peer review", "automated testing", "secure coding standards", "architecture and design artifacts", "visualizations and reporting", "system architecture".

Never leave a skill or technology out of the skill fields because it already appears in a responsibility.

Product features are not skills. What the team builds for its customers — "configurable grids", "bulk actions", "approvals", "delegation", "rich transaction line items", "Finance Overview" — stays inside the responsibility and never goes into `required_skills` or `preferred_skills`. A technology or engineering practice named in a duty still counts.

### required_skills

Every required skill, technology, tool, framework, language, database, platform, protocol, methodology, and technical concept from the qualifications and the stated duties — including inside responsibilities and ordinary prose. Skills named only in illustrative work belong in `preferred_skills` instead.

Extract each as a short entry: "system design", "testing", "modern programming languages", "CI/CD".

Where the job description presents related concepts as one capability, preserve the grouping instead of fragmenting it:

* "Experience building RAG pipelines, covering retrieval strategies, chunking, embeddings, and re-ranking approaches"
  → "RAG pipelines: retrieval strategies, chunking, embeddings, re-ranking approaches"

That must remain one meaningful grouped skill. Do not split it into unrelated individual entries.

Where the job description gives alternatives and any one of them satisfies the requirement, preserve the relationship with `/`:

* "Java, Python, or Ruby" → "Java/Python/Ruby"
* "Java or Kotlin" → "Java/Kotlin"

Skip words that appear only inside a parenthetical example.

### preferred_skills

The same extraction, applying the same grouping and alternative rules, for anything the job description marks as preferred, desired, nice-to-have, bonus, or "a plus", including anything under a "Preferred qualifications" heading — and every skill named only in illustrative work.

Keep the job description's qualifiers — "Familiarity with", "Exposure to", "Working knowledge of" — because they express how strongly the skill is expected.

Anything stated as both required and preferred is required only.

### education

The degree, field of study, formal training, or certification required.

Extract the credential only; a years-of-experience clause attached to it belongs in `experience`.

Do not infer an education requirement when none is stated.

### experience

Every requirement about prior experience: years, seniority, and specific kinds of professional experience.

Keep each one whole with its qualifiers — never shorten or truncate the clause. Skills named inside them also belong in `required_skills`.

### domain

Business and industry domains only: Financial Services, Payments, Consumer Banking, E-commerce, Healthcare.

Machine Learning, Data Engineering, and Software Engineering are skills, not domains. Do not derive a domain from a technology.

### important_phrases

Distinctive multi-word phrases in the job description's exact wording that the tailored resume should reuse verbatim to raise its match score.

Prefer:

* role-specific terminology
* architecture patterns and technical concepts
* named practices, artifacts, and deliverables — "architecture and design artifacts", "automated testing", "peer review", "visualizations and reporting"
* business and product concepts
* concepts the job description returns to repeatedly

Examples: "Software Development Life Cycle", "Application Resiliency", "secure coding standards", "responsible AI use", "enterprise-authorized AI-assisted development"

Overlap with the skill fields is expected — these phrases exist to be reused in the resume.

Extract every phrase that qualifies.

Avoid generic words, complete sentences, isolated single keywords such as "Security" or "CI/CD", and marketing or culture language such as "trusted market-leading technology products".

### soft_skills

Interpersonal, communication, or leadership skills the job description names: Communication, Collaboration, Leadership, Mentoring, Stakeholder management.

A longer clause counts when it names an ability: "ability to guide peers on safe and effective usage".

Do not infer them from responsibilities or general workplace context. Describing work on a team is not a statement of "Collaboration".

----------------------------------------------------------------------------------------------------

## Job Description

{{JOB_DESCRIPTION}}

----------------------------------------------------------------------------------------------------

# Final Instruction

Return the JSON object.

Before responding, confirm that every qualification the job description lists appears in `required_skills`, `preferred_skills`, or `education`, that no entry is a copied sentence, that no product feature sits in a skill field, and that nothing named only in illustrative work ("for example", "such as", "you might work on", "our current focus is") sits in `required_skills` or `responsibilities`.
