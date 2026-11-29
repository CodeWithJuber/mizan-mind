# Contributing to mizan-mind

Thank you for helping. This project stands or falls on the accuracy of its sources, so the rules for sources are stricter than the rules for anything else.

## Ways to help

| Help | How |
| --- | --- |
| A source is wrong, weak, or overstated | Open a [source correction](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=source-correction.yml) |
| The method gave a poor answer | Open an [output problem](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=output-problem.yml) with the input and the answer |
| A rule is missing, unclear, or should be merged | Open a [rule proposal](https://github.com/CodeWithJuber/mizan-mind/issues/new?template=rule-proposal.yml) |
| A setup guide for another AI tool | Send a pull request that adds a row to the README table, with a link to that tool's docs |
| A typo, a broken link, clearer wording | Send a pull request directly |

For anything larger than a small fix, open an issue first so we can agree on the change before you spend time on it.

## Rules for sources

These come from the method's own Source discipline section.

1. **Open it before you cite it.** Every Qur'an passage, tafsir point and hadith needs a link to the exact page you read. Nothing from memory.
2. **Paraphrase, do not quote.** Write the meaning in your own words. Do not paste translations or commentary text; they belong to their publishers.
3. **Give the context.** Say what the text was originally about, so readers can judge the fit.
4. **Give the grade as the page shows it.** For hadith, write the grade and who graded it, for example "Hasan (al-Albani)". If graders disagree, say so.
5. **Label analogy.** If the text is about something else and the rule borrows its logic, say so. If the fit is weak, write "weak fit".
6. **No rulings.** The method never tells anyone what is lawful or unlawful. Contributions that do will be declined.
7. **Prefer well-known commentaries and collections.** Ibn Kathir, Ma'ariful Qur'an, al-Jalalayn, Tafhim al-Qur'an, al-Tabari and al-Qurtubi for tafsir; the six major collections and their standard gradings for hadith.

## Rules for the method

- Keep the generic text religion-neutral. Sources belong in the Basis section only.
- Keep rules short: one bold title and one to three plain sentences.
- Every rule needs at least one row in the Basis section.
- Write in simple English with short sentences. Many readers use English as a second language.
- Rules are numbered R1 to R40. If you add, remove or reorder rules, update every reference and explain why in the pull request.

## Making a change

1. Fork the repository and create a branch.
2. Edit `skills/generic-deep-thinking/SKILL.md`. Do not edit the generated files by hand: `prompts/mizan-mind-lite.md`, `integrations/AGENTS.md`, `integrations/cursor/mizan-mind.mdc` and `integrations/ollama/Modelfile`. If a rule changes, update `prompts/mizan-mind-mini.md` by hand and keep it under 1,500 characters.
3. Rebuild the lite copy and run the checks. They need only Python 3:

   ```bash
   python3 scripts/build.py lite
   python3 scripts/build.py check
   ```

4. If you have Claude Code, also run `claude plugin validate .`
5. Open a pull request and fill in the checklist.

## Versioning

The project uses [semantic versioning](https://semver.org). A changed rule meaning or a rule renumbering is a minor version while the project is below 1.0. A wording or source fix is a patch. Record every change in [CHANGELOG.md](CHANGELOG.md) and keep the version in `.claude-plugin/plugin.json` and `CITATION.cff` the same.

## Conduct

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md). Disagree about sources freely; be gentle with people.
