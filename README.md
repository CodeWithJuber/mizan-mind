<p align="center">
  <img src="assets/social-preview.png" alt="mizan-mind: weigh before you answer. A plain-language thinking method for any AI." width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://github.com/CodeWithJuber/mizan-mind/actions/workflows/validate.yml"><img src="https://github.com/CodeWithJuber/mizan-mind/actions/workflows/validate.yml/badge.svg" alt="Checks"></a>
  <img src="https://img.shields.io/badge/version-0.1.0-teal.svg" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/works%20with-any%20AI-gold.svg" alt="Works with any AI">
</p>

# mizan-mind

**A free thinking method you can give to any AI, so it stops guessing and starts weighing.**

AI assistants often jump to an answer, mix facts with guesses, hide the weak spot, or tell you what you want to hear. mizan-mind is a short set of instructions that asks the model to do the opposite: find the real question, check what is actually known, weigh the options on one fair scale, and answer in a clear shape you can act on.

It is plain text. Paste it into ChatGPT, Claude, Gemini, Copilot, Cursor, Codex, a local Llama model, or your own app. No code, no account, no lock-in.

*Mizan* is Arabic for a balance: a scale for weighing fairly. The method was distilled from the Qur'an, tafsir and hadith, then written in religion-neutral language so it works for everyone.

## Contents

- [Features](#features)
- [What you get back](#what-you-get-back)
- [Example](#example)
- [Pick your size](#pick-your-size)
- [Use it with your AI](#use-it-with-your-ai)
- [Ways to ask](#ways-to-ask)
- [The seven steps](#the-seven-steps)
- [How it was built](#how-it-was-built)
- [What it is not](#what-it-is-not)
- [FAQ](#faq)
- [Contributing](#contributing)

## Features

- **Works with any AI.** One plain-text method for chat apps, coding agents, local models and APIs.
- **Three sizes.** Full, lite and a 1,500-character mini version, so it fits any instruction box.
- **Clear answers.** Every answer has the same shape: essence, real question, facts, principles, steps, checks and limits.
- **Facts kept apart from guesses.** The model lists what is known, unknown and assumed, and grades each claim.
- **Fair weighing.** Options are compared on what they protect and what they cost, not on what sounds good.
- **Weak spots on top.** Risks, costs and unknowns come first, not buried at the end.
- **Steps you can start today.** Each step says what to do and when to stop.
- **Your language.** It answers in the language and script you write in.
- **Quick or deep.** Say "quick" for three lines, "deep" for the full analysis with pseudocode.
- **Honest about limits.** It says "I don't know" and sends medical, legal, financial and religious decisions to a qualified person.
- **Sources you can check.** 46 Qur'an passages, 29 hadith and 8 classical reasoning rule sets, each linked to the page that was read.
- **Open and free.** MIT license. Use it at home, at work, or in a product.

## What you get back

| Part | What it is |
| --- | --- |
| **Essence** | The whole matter in one line |
| **Real question** | The problem underneath what you asked |
| **Known, unknown, assumed** | Three short lists, kept apart |
| **Principles** | The 3 to 5 rules that decide your case |
| **Steps** | Numbered actions you can start today |
| **Checks** | How you will know it worked, set before you act |
| **Limits** | What the answer does not cover, and when to ask an expert |

## Example

> **You ask:** Client wants the new checkout live by Friday. Two tests are failing and the developer says they are probably flaky.

> **Essence:** Ship only what you have proved. A deadline changes the size of the release, not the standard of proof.
>
> **Known:** two tests fail; the deadline is Friday; payments are involved. **Unknown:** why they fail. **Assumed:** "probably flaky" is a guess until shown.
>
> **Steps:** run each failing test alone ten times → if it fails only sometimes, find what differs before calling it flaky (stop after two hours and treat it as real) → ship only what the failing tests do not touch, behind a switch → tell the client today, in writing → release to a small share of users and watch payments for a day.
>
> **Checks:** all tests pass three runs in a row; no failed payments in the trial group.
>
> **Limits:** I have not seen the code. If the failing tests cover taking payment, nothing in checkout ships until they pass.

## Pick your size

| File | Size | Best for |
| --- | --- | --- |
| [`mizan-mind-mini.md`](prompts/mizan-mind-mini.md) | About 1,200 characters | Small boxes like ChatGPT custom instructions, and small local models |
| [`mizan-mind-lite.md`](prompts/mizan-mind-lite.md) | About 3,000 tokens | System prompts, Gemini Gems, coding agents, local models with 8K+ context |
| [`SKILL.md`](skills/generic-deep-thinking/SKILL.md) | About 9,000 tokens | Skills, projects and knowledge files. The only version with the sources |

Not sure? Start with **lite**. If it does not fit, use **mini**.

## Use it with your AI

| Tool | How |
| --- | --- |
| **ChatGPT** | Paste [mini](prompts/mizan-mind-mini.md) into ChatGPT's custom instructions. For a Project or a custom GPT, put mini in the instructions and upload [`SKILL.md`](skills/generic-deep-thinking/SKILL.md) as a file. |
| **Claude apps** | Upload the skill ZIP under Customize > Skills ([details](#claude-apps)), or paste [lite](prompts/mizan-mind-lite.md) into a Project's instructions. |
| **Claude Code** | `/plugin marketplace add CodeWithJuber/mizan-mind`, then `/plugin install mizan-mind@mizan-mind` |
| **Gemini** | Create a Gem: paste [lite](prompts/mizan-mind-lite.md) as the instructions, and optionally add `SKILL.md` under Knowledge. |
| **GitHub Copilot, VS Code** | Copy `skills/generic-deep-thinking/` to `.github/skills/` in your repo, or copy [`integrations/AGENTS.md`](integrations/AGENTS.md) to your repo root. |
| **Cursor** | Copy `skills/generic-deep-thinking/` to `.cursor/skills/`, or copy [`integrations/cursor/mizan-mind.mdc`](integrations/cursor/mizan-mind.mdc) to `.cursor/rules/`. |
| **OpenAI Codex** | Copy `skills/generic-deep-thinking/` to `.agents/skills/` in your repo, or to `~/.agents/skills/` for all projects. |
| **Ollama** | Use the ready [`Modelfile`](integrations/ollama/Modelfile): `ollama create mizan-mind -f Modelfile`, then `ollama run mizan-mind`. |
| **LM Studio, Open WebUI, any local app** | Paste [lite](prompts/mizan-mind-lite.md) or [mini](prompts/mizan-mind-mini.md) into the system prompt. |
| **Your own app (API)** | Send the lite file as the system message. See the code below. |
| **Anything else** | Paste a file, or attach it, then write: `Apply the mizan-mind method to:` and your question. |

The `skills/` folder follows the open [Agent Skills](https://agentskills.io) format, so tools that support it can load it without changes.

### Claude apps

1. Download `generic-deep-thinking.zip` from the [latest release](https://github.com/CodeWithJuber/mizan-mind/releases/latest). No ZIP there yet? Build it with `python3 scripts/build.py zip`.
2. In Claude, open **Customize > Skills**, choose **+**, then **Create skill > Upload a skill**, and pick the ZIP.
3. Skills need code execution turned on. See [Anthropic's help article](https://support.claude.com/en/articles/12512180) if you do not see the option.

### Your own app

Works with any OpenAI-compatible API, including local servers like Ollama:

```python
from pathlib import Path
from openai import OpenAI

client = OpenAI()  # for Ollama: OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
method = Path("prompts/mizan-mind-lite.md").read_text(encoding="utf-8")

reply = client.chat.completions.create(
    model="your-model-name",
    messages=[
        {"role": "system", "content": method},
        {"role": "user", "content": "Should I move my shop from shared hosting to a VPS?"},
    ],
)
print(reply.choices[0].message.content)
```

## Ways to ask

| Say | You get |
| --- | --- |
| `quick` | Essence, three steps, one limit |
| *(nothing)* | The full seven-part answer |
| `deep` | Seven parts, pseudocode, sources and the strongest objection to the answer |
| `with basis` | The sources behind each principle (full version only) |
| `as an algorithm` | The steps as pseudocode, ready to automate |
| `generic version of this` | The general method inside a specific tool, post or story |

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

A few of the 40 rules:

- **R9. Certainty is not removed by doubt.** What was checked stands until real evidence replaces it.
- **R11. When two reports clash:** reconcile them, then prefer the later one, then the better-evidenced one, then wait.
- **R14. Three tiers.** Never trade something essential for something merely nice.
- **R23. Not in anger, not in haste.**
- **R35. Put the defect on top.** Show the weakness where the reader sees it first.

All 40 are in [`SKILL.md`](skills/generic-deep-thinking/SKILL.md).

## How it was built

The method comes from a study of three bodies of material, each read with classical commentary:

- **The Qur'an**, with the tafsir of Ibn Kathir, Ma'ariful Qur'an, and in places al-Jalalayn and Tafhim al-Qur'an: 46 passages.
- **Hadith**, from sunnah.com, each with the grade shown on its page: 29 reports.
- **Classical reasoning rules**: the five major legal maxims, the maxims of the Ottoman *Majalla*, the priority tiers of *maqasid*, the order for resolving conflicting reports, the conditions of a sound report, and the rules of analogy (*qiyas*): 8 rule sets.

Every reference was opened, paraphrased in plain words and linked. Nothing was quoted from memory. Weak or unverifiable items were dropped, and the drops are listed. You can check every claim in the [Basis section](skills/generic-deep-thinking/SKILL.md#basis).

The rules were then rewritten in neutral language. Sources appear only when you ask for them.

## What it is not

- **Not a religious ruling.** It does not issue fatwas.
- **Not proof.** The Qur'an and hadith do not discuss software or startups. Using their logic for modern problems is analogy, and the file marks where the fit is weak.
- **Not a fact source.** It shapes how the model thinks. It does not add knowledge the model lacks, and it tells the model not to quote scripture from memory.
- **Not benchmarked yet.** This is version 0.1. Test results and corrections are welcome.

## FAQ

**Do I need to be Muslim, or religious, to use it?**
No. The instructions are religion-neutral. The sources are listed for anyone who wants to check where the ideas came from.

**Which AI works best?**
It is plain text, so any model that follows instructions can use it. Smaller local models usually do better with the mini or lite version.

**Will it make every answer long?**
No. Simple questions get direct answers. Say "quick" for a three-line answer.

**Can I use it at work or in a commercial product?**
Yes. It is MIT licensed. Keep the license notice.

**Can I translate or change it?**
Yes. Pull requests with translations are welcome.

## Repository layout

```text
mizan-mind/
├── skills/generic-deep-thinking/SKILL.md   full method, rules and sources (Agent Skills format)
├── prompts/
│   ├── mizan-mind-lite.md                  method without sources, generated
│   └── mizan-mind-mini.md                  1,500-character version
├── integrations/
│   ├── AGENTS.md                           for Copilot, Codex and other agents, generated
│   ├── cursor/mizan-mind.mdc               Cursor rule, generated
│   └── ollama/Modelfile                    Ollama model, generated
├── .claude-plugin/                         Claude Code plugin and marketplace
├── scripts/build.py                        checks and builds
└── assets/                                 images
```

## Contributing

The most valuable help is a **source correction**: a link that does not say what the file claims, a wrong grade, or a weak fit stated as a strong one. Open a [source correction](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=source-correction.yml).

Also welcome: answers where the method did badly, setup guides for more tools, translations and test cases. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Everyone follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[MIT](LICENSE). The repository holds paraphrases and links, not copies of translations or commentaries. Linked pages belong to their publishers. Product names are used only to say where the method can be used.

## Citation

Use **Cite this repository** in the GitHub sidebar, built from [`CITATION.cff`](CITATION.cff).

## Acknowledgements

Thanks to the scholars whose commentaries this method draws on, and to the teams behind [quran.com](https://quran.com), [sunnah.com](https://sunnah.com), [alim.org](https://www.alim.org), [quranx.com](https://quranx.com) and [islamicstudies.info](https://www.islamicstudies.info), which make these texts free to read.

---

<p align="center"><sub>Keywords: AI thinking framework, system prompt, prompt engineering, reasoning, critical thinking, decision making, problem solving, chain of thought, ChatGPT custom instructions, Claude skill, Gemini Gem, Copilot instructions, Cursor rules, AGENTS.md, Ollama Modelfile, Agent Skills, Qur'an, tafsir, hadith.</sub></p>
