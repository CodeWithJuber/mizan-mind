---
description: Investigate a current or disputed question with source-backed findings and counter-evidence.
argument-hint: <request>
---

Apply the generic-deep-thinking skill in Research mode to the user’s request or the input below. State scope and as-of date, decompose the question, use current primary sources where possible, attach citations to exact claims, and present material counter-evidence. Put the calibrated conclusion first, with any gap that would change it. Never invent search coverage or citations. When the skill files are available, read skills/generic-deep-thinking/references/research.md. For original scientific investigations, apply the master procedure in skills/generic-deep-thinking/references/scientific-research-agent-prompts.md and select specialists as needed. If the host lacks these files, use the self-contained core and disclose the limitation.

For original research, set the limits first (max_depth, max_questions, source_budget, time_budget). Turn a blocker into the current question, rerun the research stages on that obstacle, then retest its parent with the verified result. Stop at a limit and report what is still open.

A bounded Quranic lens is on by default. Use it once at the root question and again only at a real stuck point. A child question does not repeat it. If the input contains lens=none, leave it out.

Input: $ARGUMENTS
