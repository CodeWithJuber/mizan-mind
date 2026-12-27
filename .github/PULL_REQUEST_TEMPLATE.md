## What changed and why

<!-- Link the issue and identify the canonical files changed. -->

## Evidence

<!-- List exact commands and observed results. Distinguish structural checks from native host or model-behavior tests. -->

- [ ] `python3 scripts/build.py generate` was run and generated files are in sync.
- [ ] `python3 scripts/build.py check` passes.
- [ ] `python3 -m unittest discover -s tests -v` passes.
- [ ] `python3 scripts/build.py zip` builds both packages and their contents were checked.
- [ ] `python3 scripts/build.py schema` and both pinned `skills-ref validate` commands passed, or are explicitly listed as not run with the reason.
- [ ] Native host and model-behavior results are reported only if actually executed; otherwise they are marked not run.
- [ ] `evals/scenarios.json` is not presented as a behavioral test result.

## Method and source integrity

- [ ] Canonical files were edited; generated prompts, adapters, and Codex mirrors were not edited by hand.
- [ ] The mini source block is still within 1,400 characters after generation.
- [ ] R1–R40 remain ordered and every rule has Basis coverage.
- [ ] Any change to preserved rules or Basis wording is intentional, source-reviewed, and explains the preservation-hash update.
- [ ] Every new or changed source links to the exact page opened; meanings and context are paraphrased accurately.
- [ ] Hadith grades and graders match the opened page, and analogy or weak fit is labelled.
- [ ] Each verse and hadith row has its QuranEnc or HadeethEnc credit, and none of their full texts were added as files.
- [ ] Operating text uses everyday words, states the lens default openly and issues no religious ruling.

## Scope and safety

- [ ] No credential, secret, MCP connector, hook, silent download, model pin, global permission, or unrelated runtime process was added.
- [ ] Host support claims match current official documentation and the validation actually performed.
- [ ] Unlisted situations use a principled fallback; no impossible universal-coverage guarantee was added.
- [ ] CHANGELOG.md, versions, and documentation are updated where needed.
