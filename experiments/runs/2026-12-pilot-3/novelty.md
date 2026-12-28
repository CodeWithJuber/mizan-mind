# Novelty log

Gate G1 asks: is this unknown, or only unknown to me? Log every search here, the empty ones too.
A search that finds nothing is not proof of novelty. Search again before the claim (gate G3).

Verdict per row: known, variant, open, new, or nothing found.

G1 counts different queries. The same query written twice, or in other capitals or punctuation,
counts once. A row counts only when its date and the place searched are filled in. Write `\|` for
a pipe inside a cell.

| # | Date | Where searched | Query | Closest work found, with link | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-28 | arXiv | abstract search: input length and reasoning, filler text | [Same Task, More Tokens](https://arxiv.org/abs/2402.14848): larger models lose accuracy as text is added, and more with unrelated text. The facts they need are hidden inside that text | variant |
| 2 | 2026-12-28 | arXiv | abstract search: context length alone | [Context Length Alone Hurts](https://arxiv.org/abs/2510.05381): accuracy falls with length even when nothing has to be found. Its shortest filler is longer than our longest text | variant |
| 3 | 2026-12-28 | web (Exa) | irrelevant system prompt length and small models | [Length Is Cheap, Competition Is Not](https://arxiv.org/abs/2611.04169): neutral filler costs models of up to 3 billion parameters nothing when they look a fact up. Points the other way | variant |
| 4 | 2026-12-28 | web (Exa) | shorter reasoning after irrelevant context | [Reasoning Shift](https://arxiv.org/abs/2604.01161): large reasoning models write less working when unrelated text comes first | variant |
| 5 | 2026-12-28 | web (Exa) | effect of the presence of a system prompt | [Personas in System Prompts](https://arxiv.org/abs/2311.10054): 162 roles gave no gain over none. [Dating the Model](https://arxiv.org/abs/2609.36931): even the date in a system prompt moves results | variant |
| 6 | 2026-12-28 | web (Exa) | silent reasoning or answer first instructions | [Prompt Complexity Dilutes Structured Reasoning](https://arxiv.org/abs/2603.13351): a line that asks for the specifics first undid the gain of written working. Other wording was changed with it | variant |
| 7 | 2026-12-28 | web (Exa) | asked not to show working | [Spontaneous reasoning](https://arxiv.org/abs/2611.37660): models told to show no working often do so anyway | variant |
| 8 | 2026-12-28 | web (Exa) | unrelated documents and refusal to answer | [Do RALMs Know](https://arxiv.org/abs/2509.01476): unrelated documents make models refuse questions they can answer. Retrieval, not a system prompt | variant |
| 9 | 2026-12-28 | web (Exa) | length-matched placebo prompts for skills | [skill-placebo](https://github.com/simonether/skill-placebo): a tool with placebo texts of equal length. No result for this question | variant |
| 10 | 2026-12-28 | PubMed | placebo, specific effect and untreated change in back pain trials | [Pedersen and others, 2024](https://doi.org/10.1097/j.pain.0000000000003151): splits an improvement into parts by control groups, as this run splits a loss | variant |
| 11 | 2026-12-28 | web (Exa) | only the calls for silence removed from a prompt | nothing found | nothing found |
| 12 | 2026-12-28 | arXiv | system prompt of plain text, small model, unrelated against related | nothing found | nothing found |

The searches were made by a separate search agent. The abstracts of the arXiv papers above were then read at the source. For what stands in the abstract the
table relies on that reading, for the rest (the length of the shortest filler, the wording that was changed) on the agent's report. Works in other languages were
not searched, and the lists of citing papers could only partly be read. So this shows what is close, and is no proof that nobody has done it.
