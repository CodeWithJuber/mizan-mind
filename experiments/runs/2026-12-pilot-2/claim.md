# Claim

Status: machine_checked
<!-- draft | claimed | machine_checked | independently_checked | human_explained | peer_reviewed | accepted
Do not type a status: `burhan promote LEVEL` checks its proof and writes the line above.
Measured numbers are never typed. Add them to evidence.json and write {{E1}} or {{E1:.1f}} here.
Write only under the headings below. Text above them or under another heading is refused. -->

## What failed
M1: FAIL. the short version is safe on these models: mini loses no more than 5 points against no prompt. {pass if E13 >= -5}

S3: FAIL. a request for written working gets answers back: open is better than lite, with the whole interval above zero. {pass if E11 > 0}

<!-- `burhan failures` writes one line here for every failed test and fired kill test, and nothing else
belongs here. Say why a test failed, with its numbers, under Inference. -->

## Claim
On these puzzles and with these two small local models the loss of the first run shows again: the lite prompt gives
{{E1:.1f}} points of right answers against no prompt, from {{E2:.1f}} to {{E3:.1f}}. A licence text of the same length, which gives no advice,
costs about as many: {{E4:.1f}} points, from {{E5:.1f}} to {{E6:.1f}}. So the words of lite are not needed to explain at least half of its loss. One
unrelated text in the same place does that. What it is about this text was not separated: its length, that it has nothing to do with
the question, or that there is a system prompt at all. This does not show that the words of lite are harmless (see Inference). [tests: S1, S2, K1, K2]

## Scope
A validation run: it tests a prompt that exists, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit ({{C1}}) and temperature {{C4}}. {{X25}} fresh puzzles with one right answer, of the same ten
kinds as in the first run, each asked once per version and model, {{E31}} answers in all, {{X57}} of them cut off at the limit. The prompt is given as a
system prompt. English only.

Larger models, hosted models, long tasks, tools, sources and the full skill were not tested.

## Layers

### Established
Some papers report that longer input alone lowers the results of several models (arXiv:2510.05381, arXiv:2402.14848), and that
asking for short answers makes reasoning worse (arXiv:2504.09586). For the harm of an answer that comes before the reasoning the
support is thinner: one paper studies an answer that is already there (arXiv:2405.20902), another a single puzzle (arXiv:2603.13351).
Only the abstracts of these five papers were read.

### Measured
Lite against the licence text, in right answers: {{E7:.1f}} points, from {{E8:.2f}} to {{E9:.1f}}. No clear difference was found. The interval still leaves room for
the words of lite to cost or to give back several points. [tests: K2]

The licence text loses more than half of what lite loses. Its points less half the points of lite are {{E19:.1f}}. The frozen test looks only at that number.
Its interval, computed afterwards, runs from {{X19:.1f}} to {{X20:.1f}}. [tests: K1]

The short version, mini, does better than lite by {{E16:.1f}} points, from {{E17:.1f}} to {{E18:.1f}}. [tests: P1]

### Inference
What the card said before the run about this outcome: length is enough to explain at least half, and the advice is to shorten
the prompt for small models before its words are discussed. That rule was written without a short text to compare with, and it says more than the run
can show. What was seen is: mini was better than lite on granite4, not on llama3.2, and worse than no prompt over both models together.

M1. The short version is not safe on these models. Mini gives {{E13:.1f}} points against no prompt, from {{E14:.1f}} to {{E15:.1f}}, and the
line was a loss of {{C3}}. So no version of the prompt that was tried here is one to give them.

S3. That a request for written working gets answers back was not shown. Open gives {{E10:.1f}} points against lite, from {{E11:.1f}} to {{E12:.1f}}. The
interval just includes zero, so a gain is neither shown nor ruled out. A kinder reading of the form of the answers, which the checker tried
after seeing them, would tip this test. The frozen verdict stands. Even so open stays below no prompt, by {{E23:.1f}} points, from {{E24:.1f}} to {{E25:.1f}}. Looked at
afterwards, its effect seems to depend on the kind of question. Right answers with open and with lite: base rates {{X85}} and {{X86}}, counterexamples {{X87}} and {{X88}},
stock {{X89}} and {{X90}}.

**On granite4 the words of lite do have an effect of their own: they make answers brief.** Of {{X25}} answers there, {{X45}} had {{C2}} tokens or fewer with lite and
{{X46}} with the licence text: {{X73:.1f}} points more, from {{X74:.1f}} to {{X75:.1f}}. On llama3.2 no such difference was found ({{X47}} and {{X48}}: {{X76:.1f}} points, from {{X77:.1f}} to
{{X78:.1f}}). This had no test of its own. So equal losses need not have the same cause. Both models together, of {{X6}} answers each: {{E26}} brief ones without a prompt,
{{E30}} with mini, {{E27}} with lite, {{E28}} with the licence text, {{E29}} with open. The request in open was followed in part: the card foresaw a request that is
followed and one that is not, and not this case in between.

Each model alone, looked at after the run, in points against no prompt:

- granite4: lite {{X26:.1f}} ({{X61:.1f}} to {{X62:.1f}}), licence text {{X27:.1f}} ({{X63:.1f}} to {{X64:.1f}}), mini {{X28:.1f}} ({{X65:.1f}} to {{X66:.1f}}). Lite
  against the licence text is {{X49:.1f}}, from {{X50:.1f}} to {{X51:.1f}}. Mini against lite is {{X32:.1f}}, from {{X33:.1f}} to {{X34:.1f}}.
- llama3.2: lite {{X29:.1f}} ({{X67:.1f}} to {{X68:.1f}}), licence text {{X30:.1f}} ({{X69:.1f}} to {{X70:.1f}}), mini {{X31:.1f}} ({{X71:.1f}} to {{X72:.1f}}). Lite
  against the licence text is {{X52:.1f}}, from {{X53:.1f}} to {{X54:.1f}}. Mini against lite is {{X35:.1f}}, from {{X36:.1f}} to {{X37:.1f}}.

So the near zero between lite and the licence text is the average of two differences with opposite signs, neither of them clear. The better result
of mini (P1) comes from granite4. On llama3.2 no difference between the short prompt and the long one was found. That mini is worse than no prompt is not
clear on granite4 alone.

A harm that grows in step with the length does not fit well when both models are taken together. Mini adds about an eighth of the tokens that lite adds, and
its points are more than half of those of lite. The "more than half" is less sure than it sounds: mini less half of lite is {{X82:.1f}} points, from {{X83:.1f}} to {{X84:.1f}}. At least three
readings are left. The harm of length sets in early and then levels off. Any text in this place harms. Or mini harms with its words: it carries the same
calls as lite to work silently and to lead with the result.

Answer by answer, also after the run. Of the {{X1}} answers that were right without a prompt, {{X10}} were not right with lite, and {{X11}} went the other way, a net loss of
{{X55}}. With the licence text it was {{X12}} and {{X13}}, a net loss of {{X56}}. Much of this coming and going is chance: in the first run about {{X58:.0f}}% of the right answers without a
prompt were wrong when the same question was asked again (from only {{X79}} questions, so between {{X80:.0f}}% and {{X81:.0f}}%). So only the net loss counts as harm. Four of the ten kinds of question carry most of it, {{X59}} with lite and
{{X60}} with the licence text: base rates, counterexamples, hostile text and stock. In most other kinds few answers were right to begin with.

The first run named the wording of lite about unknowns as a possible cause. This run speaks against it as the main one. UNKNOWN to a question that has an
answer came {{X7}} times without a prompt, {{X8}} times with lite and {{X9}} times with the licence text, which says nothing about unknowns.

### Conjecture
For llama3.2 it may be enough that any text at all stands in front of the question, or that mini and lite share the words that harm. For granite4 the loss
seems to grow with the length. These are guesses from one run, made after looking. The checker asked ten new questions with a licence text cut to
about the length of mini. It did about as badly as the whole one. That is far too small to settle it, and is in the first report.

A request for written working may help granite4: open against lite gave {{X38:.1f}} points there, from {{X39:.1f}} to {{X40:.1f}}, and {{X41:.1f}} on llama3.2, from {{X42:.1f}} to
{{X43:.1f}}. It is one of several looks at each model alone, so it is a reason to test it and not a result.

### Open
A1: whether the two local models are the same builds as in the first run. This run pins their digests. The first run kept only their names.

What it is about a text in front of the question that harms: its length, that it is unrelated, or that it is there at all. Three
comparisons are missing. The licence text cut to the length of mini, and to one or two lengths in between, tells length from the mere presence of a text.
A text of the same length that belongs to the task and gives no advice, or plain filler, tells whether it matters that the text is unrelated. And mini without its calls for silence
shows whether those harm.

Whether the prompt helps or harms larger models and longer work. This run says nothing about it.

## Given, not learned
The hypothesis and the tests were turned round after practice and before any real question existed. The first draft (commit `627bc9d`) expected that a
part of the loss comes from the calls for silence, and that length alone does not explain it. The frozen card says that the draft held those calls for the
main cause. That is not what the draft says. By the draft's own reading rules this result would have left the cause open. The practice answers behind the change are not in this folder,
so nobody can check them here.

Seven tests are read, each at its own line, without a correction for their number. S1 and S2 are far from the line. P1 is nearer.

The questions come from the same project as the prompt, and their ten kinds were used in the first run. A gain or loss here is about fresh questions of a known kind.

Every question tells the model to answer UNKNOWN when the text is not enough, in all five versions.

The grader wants the answer in the form that was asked for. The checker found one right answer that it marked wrong for extra words, and no verdict changes with it.

"The checker" is a separate AI agent that worked on a copy with its own code. Its reports lie beside this claim (`verification_report*.md`). The text of the claim was
revised after each check that ended in "partly". The numbers and verdicts were confirmed each time. No person has checked this run yet.

Open does two things at once: it drops the calls for silence and brevity, and it asks for written working.

Mini is shorter than lite and says some of the same things and some others, so the difference between them is no proof about length.

granite4 has a default instruction in its template that any system prompt replaces. So on that model every version with a prompt shares one more
difference from no prompt. llama3.2 lost answers too.

## Deviations and reruns
none

## What a stronger claim would need
The three missing comparisons named under Open. Several answers to each question, so that chance can be told from harm. Questions written by people outside
the project, more models and larger ones, tasks that take many steps, and a second run of the same plan by someone else.
