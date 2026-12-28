# Contributing

Thank you for improving mizan-mind. Disagree about ideas and sources freely; be gentle with people. The [Code of Conduct](CODE_OF_CONDUCT.md) applies.

## Start with the right change

| Change | Where to start |
| --- | --- |
| Unsafe, manipulative, or secret-seeking instruction | [Report privately](SECURITY.md) |
| Wrong source, grade, context, or weak analogy | [Source correction issue](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=source-correction.yml) |
| Wrong or unhelpful model output | [Output problem issue](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=output-problem.yml), with input, expected behavior, actual output, model, and host |
| Missing or unclear rule | [Rule proposal issue](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=rule-proposal.yml) |
| Another host adapter | Pull request with current official host documentation and a scoped compatibility statement |
| Typo, link, generated-file flow, or clearer wording | Pull request |

For a large change, open an issue first. Never claim that a finite situation list guarantees every future case.

## Canonical sources

Edit only these hand-authored method files:

- `skills/generic-deep-thinking/SKILL.md` — frontmatter, portable core, reference triggers, and the compact `MINI` block;
- `skills/generic-deep-thinking/references/*.md` — detailed modules;
- `commands/*.md` and `commands/*.toml` — optional host command adapters;
- package manifests and documentation when their own content changes.

The opt-in CLI and evaluation tools live in `scripts/`. Keep their offline checks network-free. Update `evals/signals.json` with the observed signals for every new scenario. The router must never receive the expected mode or scenario ID. Edit the explorer template in `scripts/explorer.html.in` and rebuild. See the [tool guide](docs/offline-tools.md) for the evaluation protocol.

The sections beginning `## How to think: seven steps` in `rules-40.md` and `## Basis` in `basis.md` have preservation hashes in `scripts/build.py`. A mismatch fails the build. If a source-reviewed correction intentionally changes either section, explain the wording change and update the hash deliberately in the same pull request. Do not update a hash merely to silence a failed check.

Keep `SKILL.md` below 500 lines. Put task-specific detail in one existing reference, or propose a new one only when none fits. References should link directly from the main skill and remain one directory below it.

## Generated files

Do not edit generated files directly. They include:

- `docs/explorer.html` from the template, research references and case data;
- `prompts/mizan-mind-lite.md` and `prompts/mizan-mind-mini.md`;
- `integrations/AGENTS.md`, `GEMINI.md`, and both Cursor rules;
- `integrations/ollama/Modelfile`;
- `.agents/skills/generic-deep-thinking/`, including its reference copies.

Change the canonical skill or references, then run:

```bash
python3 scripts/build.py generate
python3 scripts/build.py check
```

`lite` remains an alias for `generate`. The mini prompt must stay within 1,400 characters, which leaves 100 free for hosts with a 1,500 limit; edit its `MINI` block in the canonical `SKILL.md`, not the generated prompt.

## Tests and packages

Run before opening a pull request:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build.py check
python3 scripts/evaluate.py routes
python3 scripts/build.py zip
```

The offline commands use only the Python standard library. When network access and the validation runners are available, also run:

```bash
python3 scripts/build.py schema
uvx --from "git+https://github.com/agentskills/agentskills@83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref" skills-ref validate skills/generic-deep-thinking
uvx --from "git+https://github.com/agentskills/agentskills@83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref" skills-ref validate .agents/skills/generic-deep-thinking
```

The schema command requires `jsonschema`; the reference-library commands require `uv`. The commands above pin the reference-library commit. The reference library is for format demonstration and does not test model behavior.

If you have a relevant official host validator or CLI, run it and record the exact command and observed result. If it is unavailable, write “not run” rather than implying compatibility was exercised.

`evals/scenarios.json` is a set of behavioral evaluation inputs. Keep `behavioral_status` as `not_run` until a real model evaluation is executed and reported with model, host, date, prompts, and results. Structural validation of scenarios is not behavioral evidence.

## Rules for sources

1. **Open before citing.** Link the exact page read; never rely on memory for an exact source claim.
2. **Paraphrase.** Do not paste translations or commentary owned by publishers.
3. **Give context.** State what the source originally addressed.
4. **Preserve grading attribution.** Show the hadith grade and grader as the page presents them, including disagreement.
5. **Label analogy.** Say “weak fit” when the shared cause is weak or absent.
6. **No rulings.** The generic method does not declare things lawful or unlawful.
7. **Keep sources separate.** The method comes from religious sources and says so. Source detail belongs in Basis.
8. **Credit QuranEnc and HadeethEnc in the row.** Use "Exact text" for QuranEnc verse links and "HadeethEnc" for hadith entries. Label any parallel or related report and identify its collection and number when verified. Write "No exact HadeethEnc match found." when a catalog search finds no exact match. Use the cited collection for grading and exact wording.
9. **Keep their texts out of the repository.** Link to them. Do not commit their translations, explanations or downloads as data files. See [NOTICE.md](NOTICE.md).
10. **Keep the version current.** Before a release, compare the translation version in the Basis with the one QuranEnc.com shows. If it changed, update every row, NOTICE.md and the preservation hash together.

## Method and adapter changes

- Preserve R1–R40 order and Basis coverage unless a deliberate, reviewed rule change is proposed.
- Keep rules concise and in plain English.
- Route by stakes, uncertainty, dependencies, reversibility, and evidence needs—not keywords alone.
- Brevity may reduce presentation, never evidence, authorization, or safety gates.
- Do not add credentials, MCP servers, hooks, external processes, global permissions, durable memory, model pins, or silent downloads as a side effect of an adapter change.
- New host metadata must follow the host's current official schema. Do not copy a nonstandard field from an example merely because another host accepts it.
- State whether a change was structurally validated, exercised in a real host, or only proposed.

## Versioning

The project uses [semantic versioning](https://semver.org). Below 1.0, changed rule meaning or renumbering is a minor change; wording and source fixes may be patch changes. Record changes in [CHANGELOG.md](CHANGELOG.md) and keep versions synchronized across `plugin.json`, native manifests, marketplace metadata where version fields are present, `CITATION.cff`, and the README badge.

### Releasing

Only a maintainer releases. In one commit on `main`:

1. Put the date into the changelog heading, `## [0.3.0] - 2027-01-15`, and remove the sentence that no version has a tag yet.
2. Add the same date to `CITATION.cff` as `date-released: 2027-01-15`.
3. In `SECURITY.md`, replace the two paragraphs under "Supported versions" with what is supported now.
4. Run `python3 scripts/build.py generate` and then `python3 scripts/build.py release-check v0.3.0`. It names anything that still disagrees.

Then start the Release workflow by hand with the tag. That is a dry run: it checks and builds, and publishes nothing. When it passes, publish a GitHub release with that tag. The workflow attaches the ZIPs, the checksums and the provenance, and creates the attestation.
