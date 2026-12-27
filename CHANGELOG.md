# Changelog

All notable changes are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org).

## [Unreleased]

- Credit QuranEnc.com and HadeethEnc.com beside each verse and hadith in the Basis. Add NOTICE.md, which keeps their texts outside the MIT licence, and rules for showing those texts word for word.
- Verify five hadith references in the Basis, identify parallel and related narrations, and attribute the differing assessments of Tirmidhi 2517.

- Add an optional offline router, prompt builder, evidence checklists and research replay. Preserve workflow checks when a case also needs research.
- Illustrate the README and guide with three WebP illustrations and eleven accessible SVG diagrams. Bundle the images with the offline explorer in the plugin archive.
- Separate annotated route checks from a four-condition export, optional local model collection and paired scoring of reviewed responses.
- Exercise unit tests, routing and ZIP construction in CI. Include the guide and explorer in the plugin archive. Keep the skill archive text-only.

- Investigate scientific blockers as child questions, consult deep tafsir about the specific obstacle, select historical or modern methods and retest the original claim with the returned evidence.
- Add a research workflow for challenging an incumbent and a proposed alternative, revisiting stalled investigations and transferring documented discoveries across fields.
- Add a small-case check that preserves the user's deciding constraint, a rule for when clarification changes an answer, and guidance for reusing verified workflow steps.
- Add evaluation cases for ambiguous results, incomplete evidence and proof claims.

## [0.2.0] - 2026-12-01

### Added

- Progressive reference modules for the original 40 rules and Basis, dynamic routing, situation adapters, complex workflows, hard research, and worked examples.
- Quick, Guided, Workflow, and Research routing based on stakes, uncertainty, dependencies, reversibility, evidence needs, and host capabilities.
- Guided fallback for unlisted situations, high-risk verification gates under brief requests, prompt-injection boundaries, idempotency, rollback, and outcome verification for tool-using agents.
- Agent Plugins 1.0 root manifest, native Cursor and Gemini metadata, Copilot marketplace metadata, Gemini context and commands, portable Markdown commands, and a generated Codex `.agents/skills` mirror.
- Standard-library unit tests, evaluation scenarios explicitly marked `not_run`, official online Agent Plugins schema command, and a second release ZIP for Agent Plugins.

### Changed

- Reduced the main `SKILL.md` to a self-contained operating core with progressive disclosure instead of one monolithic document.
- Regenerated lite and mini prompts, generic agent instructions, Cursor rules, and Ollama Modelfile from canonical markers.
- Replaced the Ollama default model with an explicit local-model placeholder; the repository does not select or download a model.
- Updated contribution, security, source-preservation, version-consistency, and validation documentation.

### Preserved

- The stable skill identifier `generic-deep-thinking` and Claude marketplace installation name `mizan-mind`.
- Original R1–R40 wording and the sourced Basis, now in references and protected by preservation hashes.

## [0.1.0] - 2026-11-29

First public release.

### Added

- The generic deep thinking method: 7 steps and 40 numbered rules, with a fixed answer format (essence, real question, known/unknown/assumed, principles, steps, checks, limits) and three depths.
- Basis section: 46 Qur'an passages with tafsir, 29 hadith with grades, and 8 sets of classical reasoning rules, each linked to the page that was read.
- Three sizes: the full skill, a lite prompt (about 3,000 tokens) and a mini prompt (under 1,500 characters).
- Ready files for other tools: `integrations/AGENTS.md` (Copilot, Codex and other agents), a Cursor rule and an Ollama Modelfile, generated from the skill.
- Setup guide for ChatGPT, Claude, Gemini, Copilot, Cursor, Codex, Ollama, local apps and APIs, and a social preview image.
- Claude Code plugin and marketplace files.
- Checks, generated-file builds and a ZIP build in `scripts/build.py`, run on every push.

[0.2.0]: https://github.com/CodeWithJuber/mizan-mind/releases/tag/v0.2.0
[0.1.0]: https://github.com/CodeWithJuber/mizan-mind/releases/tag/v0.1.0
