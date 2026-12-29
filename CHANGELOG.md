# Changelog

All notable changes are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org).

No version has a Git tag or a GitHub release yet. The dates on 0.1.0 and 0.2.0 are changelog dates, not release dates.

## [0.3.0] - Unreleased

### Packaging and release

- Package only the files on a fixed list. An unlisted file, a missing file or any symlink now stops `generate`, `check` and `zip`. Before this, the skill ZIP took every file in the folder and followed symlinks out of it.
- Rebuild the Codex mirror from an empty folder each time. `check` fails if the mirror holds an extra file.
- Give the same ZIP bytes for the same sources: sorted entries, one fixed time, fixed modes and no compression.
- Write `SHA256SUMS` and `provenance.json` beside the ZIPs. The record holds the version, source commit, dirty flag, package hashes and manifest schema.
- Add `kimi.plugin.json` for Kimi Code CLI. It was written from [Kimi's plugin documentation](https://www.kimi.com/code/docs/en/kimi-code-cli/customization/plugins.html) and has not been tested in a running Kimi host.
- Check every version field, the citation date and the changelog heading against each other. Remove links to releases that do not exist, and the release date from `CITATION.cff`.
- Refuse a skill, hook, agent or server in a place where a host would load it from the repository. Refuse a packaged page that links to a file outside the package; six links in the README did.
- Put `mind.py`, `signals.py` and `contract.py` in the plugin ZIP. The routing guide told an installed copy to run `mind.py`, but the package did not hold it. `SKILL.md` now says where the scripts are and what to do without them.
- Add `build.py release-check TAG`, which says whether a commit is ready to release.

### Breaking

- Checklist evidence must be a pointer: `file:`, `cmd:` or `url:`. A full stop or "done" is refused.
- Finished checks exit 0, including `no_checks` and `reported_refuted`. Exit 1 means pending, blocked, unfinished or a budget that is too small. Exit 2 means invalid input.
- `scripts/evaluate.py` binds every label to its rubric, prompt and response. Old label files no longer score. The arm `full_context` is now `full`.
- Replay logs use `mizan.replay/v2`. `mind.py migrate` converts older ones.

### Router, signals and replay

- Add `mind.py signals`, which suggests signals from a request and shows the exact words behind each one. A host may add signals. Dropping a risk signal needs a reason. It asks a yes-or-no question for each risk signal it did not find; answer with `--add` or `--no`. On 160 blind requests the words alone find 0.58 of the risks in English and 0.56 in Hinglish. With the questions answered by a model it is 0.98 and 0.96, at the price of about as many false alarms as hits.
- Read a request as if its greeting were not there. "Hi, my dad fell and is not waking up" was taken for small talk and got the lightest route.
- Say in every prompt that carries the rules what to do when waiting could cost a life. Before, that page loaded only when the router had recognised the case, and R23 alone says to wait.
- Leave the Quranic lens out of the whole prompt with `--lens none`. The core and one reference page still said that it is on.
- Allow a read-only retry with an attempt cap. Send an exact text lookup to a light route. Separate a missing input, capability, source and image.
- Fit a prompt to a size with `--budget`: the core and the required checks stay, and what was left out is listed. If the minimum does not fit, it stops.
- Let a replay switch branches, pause and resume, number its attempts and keep its limits on depth, questions and attempts.

### Working with BurhanKit

- Add `scripts/contract.py`. It writes a question record or a replay log as an evidence statement that `burhan import` reads. The standing is always `reported`.
- Add `contracts/`: one schema with valid and invalid examples, the same files in both repositories. A pinned hash fails the tests of either one if the copies drift apart.

### Checks

- Run the official Agent Plugins schema check and both `skills-ref` checks in CI, with every tool pinned. CI also builds the packages twice, the second time from a clean clone, and compares them.
- Add a manual dry run to the release workflow. It runs every check and build and publishes nothing. A real release also attaches the checksums and provenance and creates a GitHub build attestation. That part has not run yet.
- Make a label stale when its scenario moves to another split, category or mode. Compare reviewer names without spaces or letter case, and refuse a review dated before the response.
- Refuse to resume a collection with another seed at temperature 0.
- Run the experiment harness in CI against a mock model, with its packages pinned by hash.
- Keep the token limit of an experiment with the Claude command line. It asked for the rest of a cut-off reply by itself, so an answer of 1,421 tokens counted under a limit of 900. No published result used it.
- Publish the first pilot: 3,120 answers to unseen questions, with the plan pushed before the first answer. The lite prompt did not help. Five of eight tests failed, both kill tests among them: 11.1 points fewer right answers than no prompt on a small hosted model under a tight limit, and 17.5 fewer on two small local models. With room to finish there was no clear difference. The README says so. No prompt or rule was changed, and `behavioral_status` stays `not_run`, because that field is about `evals/scenarios.json`.
- Add two versions to the experiments that help to find out why the lite prompt lost: `neutral`, a licence text of the same length, and `open`, lite with a request to write out the working in place of its calls for silence, brevity and an early answer.
- Publish the second pilot: 1,200 answers of two small local models to unseen questions, with the plan pushed before the first answer. Five of seven tests passed. The loss with the lite prompt showed again (18.8 points), and a licence text of the same length cost about as much (18.3). So the words of lite are not needed to explain at least half of its loss. Why such a text costs answers is open. Two tests failed: the mini prompt lost 10.4 points where at most 5 were allowed, and a request for written working was not shown to help. No prompt or rule was changed.
- Publish the third pilot: 1,680 answers of two small local models to unseen questions, with the plan pushed before the first answer. It asked what it is about a text that costs them right answers. Five of seven tests passed. A second unrelated text cost 17.9 points, so the harm is there again, but no cause was found. Two tests failed: a short text was not shown to do less harm than a long one, and `mini` was not shown to get better without its calls for silence, brevity and an early result. `mini` lost 15.4 points against no prompt. Only four kinds of question were asked, so the losses must not be set beside those of the earlier pilots. A separate check confirmed the numbers and verdicts, and the fourth version of the claim. No prompt or rule was changed, and `behavioral_status` stays `not_run`. For this run five versions were added (`one_line`, `unrelated_short`, `unrelated`, `related`, `mini_open`), and `corpus.py --kinds` makes only some kinds of question.
- Export the answers of a run that was killed and then finished. The log it left open blocked the export for good, with the advice to run the same command again. A rehearsal of the third pilot found it. No published run was affected.
- The harness keeps every vote and draft of an arm with several calls (`replies`), names the model that answered (`answered_by`), and records no temperature that was never sent. `analyse.py` counts p-values exactly instead of drawing some at random. A separate check of the pilot found these gaps.
- Read quoted and block values in the skill frontmatter, and refuse YAML that the checker cannot read.
- Count table columns the way GitHub does: skip fenced code and escaped pipes, and split at a bare pipe even inside a code span.
- Count a rule as sourced only when a Basis row that links a source names it in its Rules column.

### Explorer

- Show each angle's own prompt, a question about the chosen scenario, the evidence to expect and the next action.
- Make the slider 44 pixels high and show a clear outline on the control that has keyboard focus.

### Method, sources and tools

- Credit QuranEnc.com and HadeethEnc.com beside each verse and hadith in the Basis. Add NOTICE.md, which keeps their texts outside the MIT licence, and rules for showing those texts word for word.
- Verify five hadith references in the Basis, identify parallel and related narrations, and attribute the differing assessments of Tirmidhi 2517.
- Add an optional offline router, prompt builder, evidence checklists and research replay. Preserve workflow checks when a case also needs research.
- Illustrate the README and guide with three WebP illustrations and eleven accessible SVG diagrams. Bundle the images with the offline explorer in the plugin archive.
- Separate annotated route checks from a six-condition export, optional local model collection and paired scoring of reviewed responses.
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

First public version.

### Added

- The generic deep thinking method: 7 steps and 40 numbered rules, with a fixed answer format (essence, real question, known/unknown/assumed, principles, steps, checks, limits) and three depths.
- Basis section: 46 Qur'an passages with tafsir, 29 hadith with grades, and 8 sets of classical reasoning rules, each linked to the page that was read.
- Three sizes: the full skill, a lite prompt (about 3,000 tokens) and a mini prompt (under 1,500 characters).
- Ready files for other tools: `integrations/AGENTS.md` (Copilot, Codex and other agents), a Cursor rule and an Ollama Modelfile, generated from the skill.
- Setup guide for ChatGPT, Claude, Gemini, Copilot, Cursor, Codex, Ollama, local apps and APIs, and a social preview image.
- Claude Code plugin and marketplace files.
- Checks, generated-file builds and a ZIP build in `scripts/build.py`, run on every push.
