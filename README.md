<p align="center">
  <img src=".claude-plugin/icon.png" alt="mizan-mind logo: a balance scale" width="120">
</p>

<h1 align="center">mizan-mind</h1>

<p align="center"><strong>Weigh before you answer.</strong></p>

<p align="center">
  A 7-step, 40-rule thinking method for any AI.<br>
  Distilled from the Qur'an, tafsir and hadith. Written in plain, religion-neutral language.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://github.com/CodeWithJuber/mizan-mind/actions/workflows/validate.yml"><img src="https://github.com/CodeWithJuber/mizan-mind/actions/workflows/validate.yml/badge.svg" alt="Checks"></a>
  <img src="https://img.shields.io/badge/version-0.1.0-teal.svg" alt="Version 0.1.0">
</p>

---

*Mizan* is Arabic for a balance: a scale for weighing fairly. mizan-mind puts every question on that scale. Hand it anything: a problem, a decision, a plan, a post, a dispute, a repository, an idea. It slows the model down, separates what is known from what is only said, weighs the options fairly, and answers in a fixed, useful shape.

## What you get back

| Part | What it is |
| --- | --- |
| **Essence** | The whole matter in one line |
| **Real question** | The problem underneath what was asked |
| **Known, unknown, assumed** | Three short lists, kept apart |
| **Principles** | The 3 to 5 rules that decide this case |
| **Steps** | Numbered actions you can start today |
| **Checks** | How you will know it worked, fixed before acting |
| **Limits** | What the answer does not cover, and when to ask an expert |

Ask for **"deep"** and you also get pseudocode, the sources behind each rule, and the strongest objection to the answer itself.

## Example

> **Input:** Client wants the new checkout live by Friday. Two tests are failing and the developer says they are probably flaky.

> **Essence:** Ship only what you have proved. A deadline changes the size of the release, not the standard of proof.
>
> **Principles:** a guess does not displace a failing check (R9) · payments sit in the essential tier (R14) · prevent harm before chasing gain (R16) · try it small first (R30) · tell the client the defect up front (R35)
>
> **Steps:** run each failing test alone ten times → if it fails only sometimes, find what differs before calling it flaky (stop after two hours and treat it as real) → ship only what the failing tests do not touch, behind a switch → tell the client today, in writing → release to a small share of users and watch payments for a day.
>
> **Limits:** I have not seen the code. If the failing tests cover taking payment, nothing in checkout ships until they pass.

The full worked example is in the [skill file](skills/generic-deep-thinking/SKILL.md#example).

## The seven steps

| Step | The question it asks | Rules |
| --- | --- | --- |
| 1. Aim | What is this for, and for whom? | R1 to R3 |
| 2. Understand | What is really being asked? | R4 to R6 |
| 3. Verify | What is known, and what is only said? | R7 to R13 |
| 4. Weigh | What does each option protect, and what does it cost? | R14 to R22 |
| 5. Decide | Is the choice calm, consulted and within capacity? | R23 to R28 |
| 6. Act | How do we prove it works, small first? | R29 to R32 |
| 7. Tell and review | Is it true and clear, and what did we learn? | R33 to R38 |
| Generalise | When does a lesson carry over to a new case? | R39, R40 |

A few of the rules, in their own words:

- **R9. Certainty is not removed by doubt.** What was verified stands until real evidence displaces it.
- **R11. When two reports clash:** reconcile, then take the later one, then the better-evidenced one, then suspend judgement.
- **R14. Three tiers, five protections.** Never trade the essential for a refinement.
- **R23. Not in anger, not in haste.**
- **R35. Put the defect on top.** Show the weakness where the reader sees it first.

All 40 are in [`SKILL.md`](skills/generic-deep-thinking/SKILL.md).

## Install

### Claude Code

```text
/plugin marketplace add CodeWithJuber/mizan-mind
/plugin install mizan-mind@mizan-mind
```

Then ask as usual and Claude uses it when your request fits, or call it directly:

```text
/mizan-mind:generic-deep-thinking Should we move our app from shared hosting to a VPS?
```

Prefer no plugin? Copy `skills/generic-deep-thinking/` into `~/.claude/skills/`.

### Claude apps (web, desktop, mobile)

1. Download `generic-deep-thinking.zip` from the [latest release](https://github.com/CodeWithJuber/mizan-mind/releases/latest). No ZIP there yet? Build it yourself with `python3 scripts/build.py zip`, which writes `dist/generic-deep-thinking.zip`.
2. In Claude, open **Customize > Skills**, choose **+**, then **Create skill > Upload a skill**, and pick the ZIP.
3. Skills need code execution turned on. If you do not see the option, see [Anthropic's help article](https://support.claude.com/en/articles/12512180).

### Any other AI tool

The method is plain text, so it works anywhere you can give a model instructions.

| You have | Use |
| --- | --- |
| A large instruction box, a project, or file upload | [`SKILL.md`](skills/generic-deep-thinking/SKILL.md), the full version with sources (about 9,000 tokens) |
| A small instruction box, or a local model with a short context window | [`prompts/mizan-mind-lite.md`](prompts/mizan-mind-lite.md), the method without the sources (about 3,000 tokens) |

Then write: `Apply the generic deep thinking method to:` followed by your question.

## Ways to ask

| Say | You get |
| --- | --- |
| `quick` | Essence, three steps, one limit |
| *(nothing)* | The seven-part answer |
| `deep` | Seven parts, pseudocode, sources and the strongest objection |
| `with basis` | The sources behind each principle |
| `as an algorithm` | Steps as pseudocode, ready to automate |
| `generic version of this` | The general method inside a specific tool, post or story |

It answers in your language and script, so Hinglish in means Hinglish out.

## How it was built

The method comes from a study of three bodies of material, each read with its classical commentary:

- **The Qur'an**, with the tafsir of Ibn Kathir, Ma'ariful Qur'an, and in places al-Jalalayn and Tafhim al-Qur'an: 46 passages.
- **Hadith**, from sunnah.com, each with the grade shown on its page: 29 reports.
- **The reasoning rules scholars built on them**: the five major legal maxims, the maxims of the Ottoman *Majalla*, the priority tiers of *maqasid*, the order for resolving conflicting reports, the conditions of a sound report, and the rules of analogy (*qiyas*): 8 rule sets.

Each reference was opened, paraphrased in plain words and linked, never quoted from memory. Weak or unverifiable material was dropped and the drops are listed. You can check every claim in the [Basis section](skills/generic-deep-thinking/SKILL.md#basis).

The rules are then restated in religion-neutral language, so the method serves anyone. The sources appear only when you ask for them.

## What it is not

- **Not a religious ruling.** It does not issue fatwas. For religious, medical, legal or financial decisions it says what is known and sends you to a qualified person.
- **Analogy, not proof.** The Qur'an and hadith do not discuss software or startups. Applying them to modern problems is analogy, and the file says where the fit is weak.
- **Not a fact source.** It structures thinking. It tells the model not to quote scripture from memory and to say "I cannot verify that here" instead.
- **Not benchmarked yet.** This is version 0.1. Test results and corrections are welcome.

## Repository layout

```text
mizan-mind/
├── skills/generic-deep-thinking/SKILL.md   the method, rules and sources
├── prompts/mizan-mind-lite.md              short version, generated from SKILL.md
├── .claude-plugin/                         Claude Code plugin and marketplace files
├── scripts/build.py                        checks, lite build and ZIP build
└── .github/                                issue forms, PR template and workflows
```

## Contributing

The most valuable help is a **source correction**: a link that does not say what the file claims, a wrong grade, or a weak fit stated as a strong one. Open a [source correction](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=source-correction.yml).

Also welcome: examples where the method gave a poor answer, translations, and test cases. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE). The repository contains paraphrases and links, not copies of translations or commentaries. Linked pages belong to their publishers.

## Citation

If you use mizan-mind in research or a product, please cite it. GitHub builds the reference from [`CITATION.cff`](CITATION.cff): use **Cite this repository** in the sidebar.

## Acknowledgements

Thanks to the scholars whose commentaries this method draws on, and to the teams behind [quran.com](https://quran.com), [sunnah.com](https://sunnah.com), [alim.org](https://www.alim.org), [quranx.com](https://quranx.com) and [islamicstudies.info](https://www.islamicstudies.info), which make these texts free to read.
