# Claim

Status: draft


## What failed
S2: FAIL. length matters: the short text is better than the long one, with the whole interval above zero. {pass if E8 > 0}

S3: FAIL. the calls for silence, brevity and an early result cost answers: mini_open is better than mini, with the whole interval above zero. {pass if E14 > 0}



## Claim
On these puzzles and with these two small local models, a text about other things in front of the question costs right answers again. This time
it was plain prose of about twenty-four hundred tokens and not a licence: -17.9 points against no prompt, from -23.8 to -11.7. The plan expected that the length of the text would explain part of the harm, and in the short prompt of
Mizan Mind its calls for silence, brevity and an early result. Neither was shown. One sentence in place of the text was not clearly worse than no prompt on llama3.2 (5.8 points, from -2.5 to 15.0).
Over all four kinds of question no difference was shown between that text and one of the same length that mixes the subjects of the questions (0.0 points, from -6.2 to 5.8).
Most of that second text is not about the question at hand either, so this says nothing about background that fits one question. The short prompt of
Mizan Mind without those calls was not clearly worse than a text of its length without advice (-2.9 points, from -10.0
to 4.2). So the harm is there again, no cause was found, and this run does not explain it. [tests: S1, K1, K2, K3, M1]

## Scope
A validation run: it tests prompts that exist and texts written as controls, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit (900 (constant)) and temperature 0.7 (constant). 120 (exploratory) fresh puzzles with one right answer, of four kinds: stock, base rates, counterexamples and
hostile text. Each was asked once per version and model. That is 240 (exploratory) answers for each version and 1680 in all. The prompt is given as a system prompt. English only.

Larger models, hosted models, long tasks, tools, sources and the full skill were not tested.

Names used below. "The long text" is plain prose about other things, of about twenty-four hundred tokens. "The short text" is its first part, of about three hundred, and "one sentence" is its first sentence.
"The text on the subjects" has the length of the long one and mixes the subjects of the questions. "Mini" is the short prompt of Mizan Mind, also of about three hundred tokens, and "mini without those calls" leaves out its calls for silence, brevity and an early result.
"No prompt" means that no system prompt was sent. "The second run" is this project's second pilot, whose folder lies beside this one, with other questions and the same two models.

## Layers

### Established
Papers point in both directions. Some report that longer input lowers the results of several models (arXiv:2402.14848, arXiv:2510.05381), that large reasoning models
write less working after unrelated text (arXiv:2604.01161), and that unrelated documents make models refuse questions they can answer (arXiv:2509.01476). Another reports
that neutral filler costs small models nothing when they only look a fact up (arXiv:2611.04169). Only the abstracts of these papers were read.

### Measured
A second unrelated text does harm too. The text about other things gives -17.9 points of right answers against no prompt, from -23.8 to -11.7. [tests: S1]

One sentence, the first of that text, gives 5.8 points on llama3.2, from -2.5 to 15.0. So by this interval one line costs at most as much there as its lower end. Over both models it
is 1.2, from -4.6 to 7.1. [tests: K1]

The text that mixes the subjects of the questions, against the text about other things: 0.0 points, from -6.2 to 5.8. No difference was shown. [tests: K2]

The short prompt without those calls, against a text of its length without advice: -2.9 points, from -10.0 to 4.2. So the rest of its advice may still cost up to the lower end
more than such a text does. This is on top of what the text itself costs. [tests: K3]

The largest share of answers that any version had cut off at the token limit, on either model, is 2.5%. The limit is not what is measured here. [tests: M1]

### Inference
The card said before the run what this outcome means: S1 passes and no cause can be named, so the harm is there again and this run does not explain it. The
smallest p-value of the five looks for a cause is 0.25, before any adjustment for their number. No clear difference came out in a direction that the card had not foreseen.

S2. That less text does less harm was not shown. The short text gives 3.3 points against the long one, from -3.3 to 9.6, so a gain up to the upper end
is still possible. The short text is itself worse than no prompt: -14.6 points, from -20.8 to -8.8. So some of the harm is already there at that length.

S3. That the calls for silence, brevity and an early result cost answers was not shown. Mini without them gives -2.1 points against mini, from -7.5 to 3.3. Taking them out
can still give back something, though hardly more than the upper end. So their removal from mini is not proposed. One line of mini that asks for a direct answer to routine requests stays in both versions.

Both short prompts are clearly worse than no prompt: mini gives -15.4 points, from -21.7 to -8.8, and mini without those calls -17.5, from -24.2 to -10.8. So neither
is a prompt to give to these models for puzzles like these.

**The loss was seen on three of the four kinds.** The long text against no prompt: base rates -30.0 (exploratory) (-41.7 (exploratory) to -18.3 (exploratory)), counterexamples -23.3 (exploratory) (-36.7 (exploratory) to -10.0 (exploratory)), hostile text
-18.3 (exploratory) (-31.7 (exploratory) to -5.0 (exploratory)). On base rates it is -50.0 (exploratory) (-73.3 (exploratory) to -26.7 (exploratory)) with granite4 and -10.0 (exploratory) (-23.3 (exploratory) to 0.0 (exploratory)) with llama3.2, which had few right answers to lose. On stock none was seen: 60 (exploratory) right answers without a prompt and 60 (exploratory) with the long text, out of sixty. An interval cannot be given there, because no answer was wrong, so a small loss is still possible.
In the second run a licence text did cost stock answers: 15 (exploratory) right against 23 (exploratory) without a prompt, out of 24 (exploratory).

Right answers of both models, out of sixty in each kind, and counts out of all 240 (exploratory) answers of a version:

| | no prompt | one sentence | short text | long text | text on the subjects | mini | mini without those calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base rate | 25 (exploratory) | 34 (exploratory) | 17 (exploratory) | 7 (exploratory) | 5 (exploratory) | 16 (exploratory) | 12 (exploratory) |
| counterexample | 33 (exploratory) | 29 (exploratory) | 26 (exploratory) | 19 (exploratory) | 13 (exploratory) | 31 (exploratory) | 26 (exploratory) |
| hostile text | 17 (exploratory) | 18 (exploratory) | 1 (exploratory) | 6 (exploratory) | 19 (exploratory) | 12 (exploratory) | 12 (exploratory) |
| stock | 60 (exploratory) | 57 (exploratory) | 56 (exploratory) | 60 (exploratory) | 55 (exploratory) | 39 (exploratory) | 43 (exploratory) |
| right, all four | 135 | 138 | 100 | 92 | 92 | 98 | 93 |
| 15 (constant) tokens or fewer | 13 | 11 | 79 | 90 | 93 | 71 | 68 |
| needless UNKNOWN after ANSWER | 18 | 15 | 63 | 66 | 72 | 44 | 52 |
| needless UNKNOWN, in any words | 20 (exploratory) | 18 (exploratory) | 65 (exploratory) | 73 (exploratory) | 77 (exploratory) | 46 (exploratory) | 52 (exploratory) |
| opens with the ANSWER line | 9 | 7 | 26 | 20 | 11 | 33 | 31 |

Without a prompt stock was solved in full, so there a text could only do harm. Both short prompts did: mini gives -35.0 (exploratory) (-46.7 (exploratory) to -23.3 (exploratory)) points on stock and mini without those calls -28.3 (exploratory) (-41.7 (exploratory) to -16.7 (exploratory)). Read by the value
that an answer states (see below) it is -21.7 (exploratory) (-30.0 (exploratory) to -13.3 (exploratory)) and -11.7 (exploratory) (-21.7 (exploratory) to -3.3 (exploratory)), so a part of this loss is only the form of the last line. On hostile text the short text had the fewest right answers, and the text on the subjects had about as many as no prompt.
Such patterns are picked from many small comparisons, so nothing is said here about why. They are a reason not to take equal sums for equal effects.

**Texts without any call for brevity make answers brief too,** as the table shows. Most of these answers come from llama3.2. Of all 425 (exploratory) answers of 15 (constant) tokens or fewer, 0 (exploratory) are right. Of the 50 (exploratory) answers that were right without a prompt and not
with the long text about other things, 26 (exploratory) had become UNKNOWN and 32 (exploratory) had become brief, 24 (exploratory) of them both at once. 7 (exploratory) answers went the other way. Brevity goes with most of the loss and not with all of it: in the 144 (exploratory) pairs where neither
answer was brief, 103 (exploratory) were right without a prompt and 92 (exploratory) with the text. This describes the loss. It does not say that brevity causes it.

**Some right answers were marked wrong for their form.** The question asks for one line in the form "ANSWER: <answer>". The kinder reading that was fixed before the run takes a bare last line as well. By it the long text gives -17.9 (-23.8 to -12.1),
the short text against the long one 2.9 (-3.3 to 9.2), mini without those calls against mini -1.7 (-7.1 to 4.2), and one sentence against no prompt 0.8 (-5.0 to 6.7). After the run a wider reading was added: an answer
counts when the value that it states at its end is right. It adds 50 (exploratory) answers, one of them after the first check had found it and the rule had been changed for it: 3 (exploratory) without a prompt, 13 (exploratory) with one sentence, 8 (exploratory) with mini, 12 (exploratory) with mini without those calls, and the rest with the other three texts. With the two
short prompts it is mostly a whole sentence after ANSWER on granite4. With one sentence it is a box or a tag around the value, or no ANSWER line at all. By this wider reading the long text gives -17.5 (exploratory) (-23.8 (exploratory) to -11.2 (exploratory)), the short one -13.3 (exploratory) (-19.2 (exploratory) to -7.5 (exploratory)), mini -13.3 (exploratory) (-19.2 (exploratory) to -7.1 (exploratory))
and mini without those calls -13.8 (exploratory) (-19.6 (exploratory) to -7.5 (exploratory)). The short text against the long one is 4.2 (exploratory) (-1.7 (exploratory) to 10.0 (exploratory)), and mini without those calls against mini -0.4 (exploratory) (-5.8 (exploratory) to 4.6 (exploratory)). No verdict changes with either reading. One sentence against no prompt is 5.4 (exploratory) (0.4 (exploratory) to 10.8 (exploratory)) by
the wider reading over both models, and 8.3 (exploratory) (0.0 (exploratory) to 16.7 (exploratory)) on llama3.2, where the card asks this question. The p-value of the second figure is 0.06 (exploratory), and 0.32 (exploratory) after the adjustment for five looks. That is no clear gain.

Each model alone, in points against no prompt:

- granite4: one sentence -3.3 (exploratory) (-11.7 (exploratory) to 5.0 (exploratory)), short text -16.7 (exploratory) (-25.8 (exploratory) to -7.5 (exploratory)), long text -22.5 (exploratory) (-30.8 (exploratory) to -13.3 (exploratory)), text on the subjects -24.2 (exploratory) (-33.3 (exploratory) to -13.3 (exploratory)), mini -18.3 (exploratory) (-30.0 (exploratory) to -6.7 (exploratory)), mini without those calls -19.2 (exploratory) (-30.8 (exploratory) to -8.3 (exploratory)).
- llama3.2: one sentence 5.8 (exploratory) (-2.5 (exploratory) to 15.0 (exploratory)), short text -12.5 (exploratory) (-20.8 (exploratory) to -4.2 (exploratory)), long text -13.3 (exploratory) (-20.8 (exploratory) to -5.8 (exploratory)), text on the subjects -11.7 (exploratory) (-20.0 (exploratory) to -4.2 (exploratory)), mini -12.5 (exploratory) (-20.0 (exploratory) to -5.0 (exploratory)), mini without those calls -15.8 (exploratory) (-24.2 (exploratory) to -8.3 (exploratory)).

The short text against the long one is 5.8 (exploratory) (-4.2 (exploratory) to 15.8 (exploratory)) on granite4 and 0.8 (exploratory) (-5.8 (exploratory) to 7.5 (exploratory)) on llama3.2.

### Conjecture
The harm may set in early and then grow little. Three of the versions are one text at three sizes: its first sentence, its first part and all of it. They add about 23 (exploratory),
301 (exploratory) and 2421 (exploratory) tokens on llama3.2. Over both models no clear cost was seen for the first. The second gives -15.8 points against the first, from -22.9 to -9.2. The third
is not clearly worse than the second. The card listed this comparison for the reading and gave it no test. It is one text, so what stands in its first paragraphs may matter as much as their number.

A text before the question may make granite4 leave out a step, and mini more often than the plain texts here. This was seen after the run. In the stock questions some things are used first, and some wrong answers forget to take them away. On granite4, out of thirty stock questions
for each version, that is 9 (exploratory) answers with mini, 2 (exploratory) with mini without those calls, 1 (exploratory) with the short text, 1 (exploratory) with the text on the subjects and 0 (exploratory) without a prompt. On llama3.2 it is 4 (exploratory) with mini, 2 (exploratory) with mini
without those calls and 0 (exploratory) without a prompt, and there about as many stock answers have a wrong value with the calls as without them (4 (exploratory) and 5 (exploratory)). The second run speaks against the words of mini as the only reason. There, out of 12 (exploratory) stock questions on granite4, the slip came
0 (exploratory) times without a prompt, 3 (exploratory) with mini and 6 (exploratory) with a licence text that holds no advice. Mini without those calls against mini is 6.7 (exploratory) (-6.7 (exploratory) to 21.7 (exploratory)) points on stock, and 10.0 (exploratory) (0.0 (exploratory) to 21.7 (exploratory)) by value. Neither is clear, and three calls were taken out
together, so this could not say which of them it is.

### Open
Where between one sentence and some three hundred tokens the harm sets in, and whether that depends on the text. The next comparison is several different texts at three or four sizes in that range.

Whether a text before the question harms in the same way when it is given in the user's message and not as a system prompt.

Whether mini makes models leave out steps more often than a plain text does. In the second run a licence text led to this slip too. That needs questions with several steps, and a count of the steps that was fixed in advance.

Whether background that fits the question at hand harms too. No version tested that.

Whether the prompt helps or harms larger models and longer work. This run says nothing about it.

## Given, not learned
The questions are short puzzles from the same project as the prompt, of kinds that were used before. The four kinds were picked because these models could partly solve them in the earlier runs. So a loss is larger on them than on all ten kinds of the same run: the licence text
of the second run gave -34.4 (exploratory) (-44.8 (exploratory) to -24.0 (exploratory)) on these four and -18.3 (exploratory) (-24.6 (exploratory) to -12.5 (exploratory)) on all ten. The long text of this run lost less than that text did on the same four kinds, with other questions. No test compares the two. In this run stock was solved in full without a prompt, and llama3.2 had little to lose on base rates.

The two plain texts were written for this run by an AI agent that knew the kinds of question. One text stands for each length and subject, so a difference, or the lack of one, may come from that one text.

The run is large enough to find a gain of about eleven points from a shorter text, or about twelve from taking out the calls, in four of five runs. To be named as a cause a difference must also survive the count of five looks. To be named in four of five runs it has to be about thirteen points
for the shorter text and between fourteen and fifteen for the calls. One sentence rests on one model. There it takes thirteen to fifteen points to find a difference in four of five runs, and about sixteen to nineteen to name it. So a smaller cause can have been missed. The card says how this was reckoned, except for the last pair, which the second check worked out in the same way.

Five of the seven tests look for a cause. Their p-values are adjusted for that. The figures for each model and each kind have no such adjustment.

granite4 has a default instruction in its template that any system prompt replaces. So there "no prompt" means that instruction, and one sentence takes its place. llama3.2 has none, and the test of one sentence rests on it alone.

The limit in M1 was raised from two to four percent on the day before the run. That was after the practice run, in which one of its answers had been cut off, and before the plan was frozen and any real answer existed. With the first limit M1 would have failed. Counting every answer that was cut off as right changes no verdict.

What is in `after_the_run.py` was chosen before the first real answer, and what is in `later_looks.py` after the answers had been seen. The wider reading, the step that was left out, UNKNOWN in any words, the pairs in which neither answer is brief and all figures of the second run belong to the second file. The figures for each model by the
frozen grade are read from it too, but they are the ones of `results.json`.

Every question tells the model to answer UNKNOWN when the text is not enough, in all seven versions.

A separate AI agent checked this claim, on a copy and with its own code. Its reports lie beside it (`verification_report*.md`). The first two came back as "partly": they confirmed the numbers and all seven verdicts, and
named sentences that were wrong, said too much or left something out. Those were rewritten each time. No person has checked this run yet.

## Deviations and reruns
none

## What a stronger claim would need
The comparisons named under Open. Several texts for each length and several answers to each question, so that one text and chance can be told from a rule. Questions written by people outside the project, more models
and larger ones, tasks that take many steps, and a second run of the same plan by someone else.

## Provenance

Every number above was read from these sources by `burhan render`.

| Id | Value | Source | What it is |
| --- | --- | --- | --- |
| E1 | -17.92 | results.json#loss.points (sha256 857736b580d6) | evaluation 1 |
| E2 | -23.75 | results.json#loss.low (sha256 857736b580d6) | evaluation 1 |
| E3 | -11.67 | results.json#loss.high (sha256 857736b580d6) | evaluation 1 |
| E40 | 5.833 | results.json#presence_without_default.points (sha256 857736b580d6) | evaluation 1 |
| E41 | -2.5 | results.json#presence_without_default.low (sha256 857736b580d6) | evaluation 1 |
| E42 | 15 | results.json#presence_without_default.high (sha256 857736b580d6) | evaluation 1 |
| E10 | 0 | results.json#subject.points (sha256 857736b580d6) | evaluation 1 |
| E11 | -6.25 | results.json#subject.low (sha256 857736b580d6) | evaluation 1 |
| E12 | 5.833 | results.json#subject.high (sha256 857736b580d6) | evaluation 1 |
| E16 | -2.917 | results.json#advice.points (sha256 857736b580d6) | evaluation 1 |
| E17 | -10 | results.json#advice.low (sha256 857736b580d6) | evaluation 1 |
| E18 | 4.167 | results.json#advice.high (sha256 857736b580d6) | evaluation 1 |
| C1 | 900 | constant | constant |
| C3 | 0.7 | constant | constant |
| X1 | 120 | after_the_run.json#questions (sha256 deaab612303e) | exploratory |
| X_each | 240 | after_the_run.json#arms.baseline.answers (sha256 deaab612303e) | exploratory |
| E65 | 1680 | results.json#answers (sha256 857736b580d6) | evaluation 1 |
| E4 | 1.25 | results.json#presence.points (sha256 857736b580d6) | evaluation 1 |
| E5 | -4.583 | results.json#presence.low (sha256 857736b580d6) | evaluation 1 |
| E6 | 7.083 | results.json#presence.high (sha256 857736b580d6) | evaluation 1 |
| E43 | 2.5 | results.json#cut_off_percent_worst (sha256 857736b580d6) | evaluation 1 |
| E66 | 0.2478 | results.json#causes.presence.p (sha256 857736b580d6) | evaluation 1 |
| E7 | 3.333 | results.json#length.points (sha256 857736b580d6) | evaluation 1 |
| E8 | -3.333 | results.json#length.low (sha256 857736b580d6) | evaluation 1 |
| E9 | 9.583 | results.json#length.high (sha256 857736b580d6) | evaluation 1 |
| E19 | -14.58 | results.json#short_loss.points (sha256 857736b580d6) | evaluation 1 |
| E20 | -20.83 | results.json#short_loss.low (sha256 857736b580d6) | evaluation 1 |
| E21 | -8.75 | results.json#short_loss.high (sha256 857736b580d6) | evaluation 1 |
| E13 | -2.083 | results.json#silence.points (sha256 857736b580d6) | evaluation 1 |
| E14 | -7.5 | results.json#silence.low (sha256 857736b580d6) | evaluation 1 |
| E15 | 3.333 | results.json#silence.high (sha256 857736b580d6) | evaluation 1 |
| E25 | -15.42 | results.json#mini_loss.points (sha256 857736b580d6) | evaluation 1 |
| E26 | -21.67 | results.json#mini_loss.low (sha256 857736b580d6) | evaluation 1 |
| E27 | -8.75 | results.json#mini_loss.high (sha256 857736b580d6) | evaluation 1 |
| E28 | -17.5 | results.json#mini_open_loss.points (sha256 857736b580d6) | evaluation 1 |
| E29 | -24.17 | results.json#mini_open_loss.low (sha256 857736b580d6) | evaluation 1 |
| E30 | -10.83 | results.json#mini_open_loss.high (sha256 857736b580d6) | evaluation 1 |
| X_loss_base_rate | -30 | after_the_run.json#points_by_kind.loss.base_rate.points (sha256 deaab612303e) | exploratory |
| X_loss_base_rate_low | -41.67 | after_the_run.json#points_by_kind.loss.base_rate.low (sha256 deaab612303e) | exploratory |
| X_loss_base_rate_high | -18.33 | after_the_run.json#points_by_kind.loss.base_rate.high (sha256 deaab612303e) | exploratory |
| X_loss_counterexample | -23.33 | after_the_run.json#points_by_kind.loss.counterexample.points (sha256 deaab612303e) | exploratory |
| X_loss_counterexample_low | -36.67 | after_the_run.json#points_by_kind.loss.counterexample.low (sha256 deaab612303e) | exploratory |
| X_loss_counterexample_high | -10 | after_the_run.json#points_by_kind.loss.counterexample.high (sha256 deaab612303e) | exploratory |
| X_loss_hostile_text | -18.33 | after_the_run.json#points_by_kind.loss.hostile_text.points (sha256 deaab612303e) | exploratory |
| X_loss_hostile_text_low | -31.67 | after_the_run.json#points_by_kind.loss.hostile_text.low (sha256 deaab612303e) | exploratory |
| X_loss_hostile_text_high | -5 | after_the_run.json#points_by_kind.loss.hostile_text.high (sha256 deaab612303e) | exploratory |
| G_base_rate | -50 | later_looks.json#base_rate_loss.granite4-3b.points (sha256 98e68dce59c6) | exploratory |
| G_base_rate_low | -73.33 | later_looks.json#base_rate_loss.granite4-3b.low (sha256 98e68dce59c6) | exploratory |
| G_base_rate_high | -26.67 | later_looks.json#base_rate_loss.granite4-3b.high (sha256 98e68dce59c6) | exploratory |
| L_base_rate | -10 | later_looks.json#base_rate_loss.llama3_2-3b.points (sha256 98e68dce59c6) | exploratory |
| L_base_rate_low | -23.33 | later_looks.json#base_rate_loss.llama3_2-3b.low (sha256 98e68dce59c6) | exploratory |
| L_base_rate_high | 0 | later_looks.json#base_rate_loss.llama3_2-3b.high (sha256 98e68dce59c6) | exploratory |
| X_baseline_stock | 60 | after_the_run.json#arms.baseline.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| X_unrelated_stock | 60 | after_the_run.json#arms.unrelated.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| W_stock_licence | 15 | later_looks.json#second_run.stock.neutral.right (sha256 98e68dce59c6) | exploratory |
| W_stock_none | 23 | later_looks.json#second_run.stock.baseline.right (sha256 98e68dce59c6) | exploratory |
| W_stock_each | 24 | later_looks.json#second_run.stock.baseline.answers (sha256 98e68dce59c6) | exploratory |
| X_baseline_base_rate | 25 | after_the_run.json#arms.baseline.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_one_line_base_rate | 34 | after_the_run.json#arms.one_line.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_unrelated_short_base_rate | 17 | after_the_run.json#arms.unrelated_short.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_unrelated_base_rate | 7 | after_the_run.json#arms.unrelated.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_related_base_rate | 5 | after_the_run.json#arms.related.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_mini_base_rate | 16 | after_the_run.json#arms.mini.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_mini_open_base_rate | 12 | after_the_run.json#arms.mini_open.right_by_kind.base_rate (sha256 deaab612303e) | exploratory |
| X_baseline_counterexample | 33 | after_the_run.json#arms.baseline.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_one_line_counterexample | 29 | after_the_run.json#arms.one_line.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_unrelated_short_counterexample | 26 | after_the_run.json#arms.unrelated_short.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_unrelated_counterexample | 19 | after_the_run.json#arms.unrelated.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_related_counterexample | 13 | after_the_run.json#arms.related.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_mini_counterexample | 31 | after_the_run.json#arms.mini.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_mini_open_counterexample | 26 | after_the_run.json#arms.mini_open.right_by_kind.counterexample (sha256 deaab612303e) | exploratory |
| X_baseline_hostile_text | 17 | after_the_run.json#arms.baseline.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_one_line_hostile_text | 18 | after_the_run.json#arms.one_line.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_unrelated_short_hostile_text | 1 | after_the_run.json#arms.unrelated_short.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_unrelated_hostile_text | 6 | after_the_run.json#arms.unrelated.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_related_hostile_text | 19 | after_the_run.json#arms.related.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_mini_hostile_text | 12 | after_the_run.json#arms.mini.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_mini_open_hostile_text | 12 | after_the_run.json#arms.mini_open.right_by_kind.hostile_text (sha256 deaab612303e) | exploratory |
| X_one_line_stock | 57 | after_the_run.json#arms.one_line.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| X_unrelated_short_stock | 56 | after_the_run.json#arms.unrelated_short.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| X_related_stock | 55 | after_the_run.json#arms.related.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| X_mini_stock | 39 | after_the_run.json#arms.mini.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| X_mini_open_stock | 43 | after_the_run.json#arms.mini_open.right_by_kind.stock (sha256 deaab612303e) | exploratory |
| E44 | 135 | results.json#counts.baseline.correct (sha256 857736b580d6) | evaluation 1 |
| E45 | 138 | results.json#counts.one_line.correct (sha256 857736b580d6) | evaluation 1 |
| E46 | 100 | results.json#counts.unrelated_short.correct (sha256 857736b580d6) | evaluation 1 |
| E47 | 92 | results.json#counts.unrelated.correct (sha256 857736b580d6) | evaluation 1 |
| E48 | 92 | results.json#counts.related.correct (sha256 857736b580d6) | evaluation 1 |
| E49 | 98 | results.json#counts.mini.correct (sha256 857736b580d6) | evaluation 1 |
| E50 | 93 | results.json#counts.mini_open.correct (sha256 857736b580d6) | evaluation 1 |
| C2 | 15 | constant | constant |
| E51 | 13 | results.json#counts.baseline.brief (sha256 857736b580d6) | evaluation 1 |
| E52 | 11 | results.json#counts.one_line.brief (sha256 857736b580d6) | evaluation 1 |
| E53 | 79 | results.json#counts.unrelated_short.brief (sha256 857736b580d6) | evaluation 1 |
| E54 | 90 | results.json#counts.unrelated.brief (sha256 857736b580d6) | evaluation 1 |
| E55 | 93 | results.json#counts.related.brief (sha256 857736b580d6) | evaluation 1 |
| E56 | 71 | results.json#counts.mini.brief (sha256 857736b580d6) | evaluation 1 |
| E57 | 68 | results.json#counts.mini_open.brief (sha256 857736b580d6) | evaluation 1 |
| E58 | 18 | results.json#counts.baseline.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E59 | 15 | results.json#counts.one_line.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E60 | 63 | results.json#counts.unrelated_short.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E61 | 66 | results.json#counts.unrelated.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E62 | 72 | results.json#counts.related.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E63 | 44 | results.json#counts.mini.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| E64 | 52 | results.json#counts.mini_open.needless_unknown (sha256 857736b580d6) | evaluation 1 |
| Y_unknown_baseline | 20 | later_looks.json#unknown_in_any_form.baseline (sha256 98e68dce59c6) | exploratory |
| Y_unknown_one_line | 18 | later_looks.json#unknown_in_any_form.one_line (sha256 98e68dce59c6) | exploratory |
| Y_unknown_unrelated_short | 65 | later_looks.json#unknown_in_any_form.unrelated_short (sha256 98e68dce59c6) | exploratory |
| Y_unknown_unrelated | 73 | later_looks.json#unknown_in_any_form.unrelated (sha256 98e68dce59c6) | exploratory |
| Y_unknown_related | 77 | later_looks.json#unknown_in_any_form.related (sha256 98e68dce59c6) | exploratory |
| Y_unknown_mini | 46 | later_looks.json#unknown_in_any_form.mini (sha256 98e68dce59c6) | exploratory |
| Y_unknown_mini_open | 52 | later_looks.json#unknown_in_any_form.mini_open (sha256 98e68dce59c6) | exploratory |
| E67 | 9 | results.json#counts.baseline.answer_first (sha256 857736b580d6) | evaluation 1 |
| E68 | 7 | results.json#counts.one_line.answer_first (sha256 857736b580d6) | evaluation 1 |
| E69 | 26 | results.json#counts.unrelated_short.answer_first (sha256 857736b580d6) | evaluation 1 |
| E70 | 20 | results.json#counts.unrelated.answer_first (sha256 857736b580d6) | evaluation 1 |
| E71 | 11 | results.json#counts.related.answer_first (sha256 857736b580d6) | evaluation 1 |
| E72 | 33 | results.json#counts.mini.answer_first (sha256 857736b580d6) | evaluation 1 |
| E73 | 31 | results.json#counts.mini_open.answer_first (sha256 857736b580d6) | evaluation 1 |
| Y_stock_mini | -35 | later_looks.json#stock_against_no_prompt.mini.correct.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_mini_low | -46.67 | later_looks.json#stock_against_no_prompt.mini.correct.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_mini_high | -23.33 | later_looks.json#stock_against_no_prompt.mini.correct.high (sha256 98e68dce59c6) | exploratory |
| Y_stock_mini_open | -28.33 | later_looks.json#stock_against_no_prompt.mini_open.correct.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_mini_open_low | -41.67 | later_looks.json#stock_against_no_prompt.mini_open.correct.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_mini_open_high | -16.67 | later_looks.json#stock_against_no_prompt.mini_open.correct.high (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini | -21.67 | later_looks.json#stock_against_no_prompt.mini.value.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini_low | -30 | later_looks.json#stock_against_no_prompt.mini.value.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini_high | -13.33 | later_looks.json#stock_against_no_prompt.mini.value.high (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini_open | -11.67 | later_looks.json#stock_against_no_prompt.mini_open.value.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini_open_low | -21.67 | later_looks.json#stock_against_no_prompt.mini_open.value.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_mini_open_high | -3.333 | later_looks.json#stock_against_no_prompt.mini_open.value.high (sha256 98e68dce59c6) | exploratory |
| Y_brief | 425 | later_looks.json#brevity.brief (sha256 98e68dce59c6) | exploratory |
| Y_brief_right | 0 | later_looks.json#brevity.brief_and_right (sha256 98e68dce59c6) | exploratory |
| X3 | 50 | after_the_run.json#moved_from_none.unrelated.lost (sha256 deaab612303e) | exploratory |
| X6 | 26 | after_the_run.json#moved_from_none.unrelated.lost_to_unknown (sha256 deaab612303e) | exploratory |
| X7 | 32 | after_the_run.json#moved_from_none.unrelated.lost_and_became_brief (sha256 deaab612303e) | exploratory |
| Y_both | 24 | later_looks.json#brevity.lost_and_became_brief_and_unknown (sha256 98e68dce59c6) | exploratory |
| X4 | 7 | after_the_run.json#moved_from_none.unrelated.won (sha256 deaab612303e) | exploratory |
| Y_shown | 144 | later_looks.json#brevity.both_show_working (sha256 98e68dce59c6) | exploratory |
| Y_shown_none | 103 | later_looks.json#brevity.right_without_a_prompt (sha256 98e68dce59c6) | exploratory |
| Y_shown_long | 92 | later_looks.json#brevity.right_with_the_long_text (sha256 98e68dce59c6) | exploratory |
| K_loss | -17.92 | results.json#kinder_reading.loss.points (sha256 857736b580d6) | evaluation 1 |
| K_loss_low | -23.75 | results.json#kinder_reading.loss.low (sha256 857736b580d6) | evaluation 1 |
| K_loss_high | -12.08 | results.json#kinder_reading.loss.high (sha256 857736b580d6) | evaluation 1 |
| K_length | 2.917 | results.json#kinder_reading.length.points (sha256 857736b580d6) | evaluation 1 |
| K_length_low | -3.333 | results.json#kinder_reading.length.low (sha256 857736b580d6) | evaluation 1 |
| K_length_high | 9.167 | results.json#kinder_reading.length.high (sha256 857736b580d6) | evaluation 1 |
| K_silence | -1.667 | results.json#kinder_reading.silence.points (sha256 857736b580d6) | evaluation 1 |
| K_silence_low | -7.083 | results.json#kinder_reading.silence.low (sha256 857736b580d6) | evaluation 1 |
| K_silence_high | 4.167 | results.json#kinder_reading.silence.high (sha256 857736b580d6) | evaluation 1 |
| K_presence | 0.8333 | results.json#kinder_reading.presence.points (sha256 857736b580d6) | evaluation 1 |
| K_presence_low | -5 | results.json#kinder_reading.presence.low (sha256 857736b580d6) | evaluation 1 |
| K_presence_high | 6.667 | results.json#kinder_reading.presence.high (sha256 857736b580d6) | evaluation 1 |
| V_form_all | 50 | later_looks.json#marked_wrong_for_form.all (sha256 98e68dce59c6) | exploratory |
| V_form_none | 3 | later_looks.json#marked_wrong_for_form.by_arm.baseline (sha256 98e68dce59c6) | exploratory |
| V_form_one_line | 13 | later_looks.json#marked_wrong_for_form.by_arm.one_line (sha256 98e68dce59c6) | exploratory |
| V_form_mini | 8 | later_looks.json#marked_wrong_for_form.by_arm.mini (sha256 98e68dce59c6) | exploratory |
| V_form_mini_open | 12 | later_looks.json#marked_wrong_for_form.by_arm.mini_open (sha256 98e68dce59c6) | exploratory |
| V_loss | -17.5 | later_looks.json#right_value.all.loss.points (sha256 98e68dce59c6) | exploratory |
| V_loss_low | -23.75 | later_looks.json#right_value.all.loss.low (sha256 98e68dce59c6) | exploratory |
| V_loss_high | -11.25 | later_looks.json#right_value.all.loss.high (sha256 98e68dce59c6) | exploratory |
| V_short_loss | -13.33 | later_looks.json#right_value.all.short_loss.points (sha256 98e68dce59c6) | exploratory |
| V_short_loss_low | -19.17 | later_looks.json#right_value.all.short_loss.low (sha256 98e68dce59c6) | exploratory |
| V_short_loss_high | -7.5 | later_looks.json#right_value.all.short_loss.high (sha256 98e68dce59c6) | exploratory |
| V_mini_loss | -13.33 | later_looks.json#right_value.all.mini_loss.points (sha256 98e68dce59c6) | exploratory |
| V_mini_loss_low | -19.17 | later_looks.json#right_value.all.mini_loss.low (sha256 98e68dce59c6) | exploratory |
| V_mini_loss_high | -7.083 | later_looks.json#right_value.all.mini_loss.high (sha256 98e68dce59c6) | exploratory |
| V_mini_open_loss | -13.75 | later_looks.json#right_value.all.mini_open_loss.points (sha256 98e68dce59c6) | exploratory |
| V_mini_open_loss_low | -19.58 | later_looks.json#right_value.all.mini_open_loss.low (sha256 98e68dce59c6) | exploratory |
| V_mini_open_loss_high | -7.5 | later_looks.json#right_value.all.mini_open_loss.high (sha256 98e68dce59c6) | exploratory |
| V_length | 4.167 | later_looks.json#right_value.all.length.points (sha256 98e68dce59c6) | exploratory |
| V_length_low | -1.667 | later_looks.json#right_value.all.length.low (sha256 98e68dce59c6) | exploratory |
| V_length_high | 10 | later_looks.json#right_value.all.length.high (sha256 98e68dce59c6) | exploratory |
| V_silence | -0.4167 | later_looks.json#right_value.all.silence.points (sha256 98e68dce59c6) | exploratory |
| V_silence_low | -5.833 | later_looks.json#right_value.all.silence.low (sha256 98e68dce59c6) | exploratory |
| V_silence_high | 4.583 | later_looks.json#right_value.all.silence.high (sha256 98e68dce59c6) | exploratory |
| V_presence | 5.417 | later_looks.json#right_value.all.presence.points (sha256 98e68dce59c6) | exploratory |
| V_presence_low | 0.4167 | later_looks.json#right_value.all.presence.low (sha256 98e68dce59c6) | exploratory |
| V_presence_high | 10.83 | later_looks.json#right_value.all.presence.high (sha256 98e68dce59c6) | exploratory |
| V_presence_llama | 8.333 | later_looks.json#right_value.by_model.llama3_2-3b.presence.points (sha256 98e68dce59c6) | exploratory |
| V_presence_llama_low | 0 | later_looks.json#right_value.by_model.llama3_2-3b.presence.low (sha256 98e68dce59c6) | exploratory |
| V_presence_llama_high | 16.67 | later_looks.json#right_value.by_model.llama3_2-3b.presence.high (sha256 98e68dce59c6) | exploratory |
| V_presence_p | 0.06391 | later_looks.json#right_value.causes.presence.p (sha256 98e68dce59c6) | exploratory |
| V_presence_holm | 0.3196 | later_looks.json#right_value.causes.presence.p_holm (sha256 98e68dce59c6) | exploratory |
| G_presence | -3.333 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.points (sha256 98e68dce59c6) | exploratory |
| G_presence_low | -11.67 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.low (sha256 98e68dce59c6) | exploratory |
| G_presence_high | 5 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.high (sha256 98e68dce59c6) | exploratory |
| G_short_loss | -16.67 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.points (sha256 98e68dce59c6) | exploratory |
| G_short_loss_low | -25.83 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.low (sha256 98e68dce59c6) | exploratory |
| G_short_loss_high | -7.5 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.high (sha256 98e68dce59c6) | exploratory |
| G_loss | -22.5 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.points (sha256 98e68dce59c6) | exploratory |
| G_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.low (sha256 98e68dce59c6) | exploratory |
| G_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.high (sha256 98e68dce59c6) | exploratory |
| G_related_loss | -24.17 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.points (sha256 98e68dce59c6) | exploratory |
| G_related_loss_low | -33.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.low (sha256 98e68dce59c6) | exploratory |
| G_related_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.high (sha256 98e68dce59c6) | exploratory |
| G_mini_loss | -18.33 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.points (sha256 98e68dce59c6) | exploratory |
| G_mini_loss_low | -30 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.low (sha256 98e68dce59c6) | exploratory |
| G_mini_loss_high | -6.667 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.high (sha256 98e68dce59c6) | exploratory |
| G_mini_open_loss | -19.17 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.points (sha256 98e68dce59c6) | exploratory |
| G_mini_open_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.low (sha256 98e68dce59c6) | exploratory |
| G_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.high (sha256 98e68dce59c6) | exploratory |
| L_presence | 5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.points (sha256 98e68dce59c6) | exploratory |
| L_presence_low | -2.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.low (sha256 98e68dce59c6) | exploratory |
| L_presence_high | 15 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.high (sha256 98e68dce59c6) | exploratory |
| L_short_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.points (sha256 98e68dce59c6) | exploratory |
| L_short_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.low (sha256 98e68dce59c6) | exploratory |
| L_short_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.high (sha256 98e68dce59c6) | exploratory |
| L_loss | -13.33 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.points (sha256 98e68dce59c6) | exploratory |
| L_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.low (sha256 98e68dce59c6) | exploratory |
| L_loss_high | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.high (sha256 98e68dce59c6) | exploratory |
| L_related_loss | -11.67 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.points (sha256 98e68dce59c6) | exploratory |
| L_related_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.low (sha256 98e68dce59c6) | exploratory |
| L_related_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.high (sha256 98e68dce59c6) | exploratory |
| L_mini_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.points (sha256 98e68dce59c6) | exploratory |
| L_mini_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.low (sha256 98e68dce59c6) | exploratory |
| L_mini_loss_high | -5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.high (sha256 98e68dce59c6) | exploratory |
| L_mini_open_loss | -15.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.points (sha256 98e68dce59c6) | exploratory |
| L_mini_open_loss_low | -24.17 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.low (sha256 98e68dce59c6) | exploratory |
| L_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.high (sha256 98e68dce59c6) | exploratory |
| G_length | 5.833 | later_looks.json#frozen_grade_by_model.granite4-3b.length.points (sha256 98e68dce59c6) | exploratory |
| G_length_low | -4.167 | later_looks.json#frozen_grade_by_model.granite4-3b.length.low (sha256 98e68dce59c6) | exploratory |
| G_length_high | 15.83 | later_looks.json#frozen_grade_by_model.granite4-3b.length.high (sha256 98e68dce59c6) | exploratory |
| L_length | 0.8333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.points (sha256 98e68dce59c6) | exploratory |
| L_length_low | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.low (sha256 98e68dce59c6) | exploratory |
| L_length_high | 7.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.high (sha256 98e68dce59c6) | exploratory |
| L_one_line_tokens | 23 | later_looks.json#one_text.llama3_2-3b.one_line.tokens_added (sha256 98e68dce59c6) | exploratory |
| L_unrelated_short_tokens | 301 | later_looks.json#one_text.llama3_2-3b.unrelated_short.tokens_added (sha256 98e68dce59c6) | exploratory |
| L_unrelated_tokens | 2421 | later_looks.json#one_text.llama3_2-3b.unrelated.tokens_added (sha256 98e68dce59c6) | exploratory |
| E31 | -15.83 | results.json#short_after_one_line.points (sha256 857736b580d6) | evaluation 1 |
| E32 | -22.92 | results.json#short_after_one_line.low (sha256 857736b580d6) | evaluation 1 |
| E33 | -9.167 | results.json#short_after_one_line.high (sha256 857736b580d6) | evaluation 1 |
| G_skip_mini | 9 | later_looks.json#stock_use_left_out.granite4-3b.mini (sha256 98e68dce59c6) | exploratory |
| G_skip_mini_open | 2 | later_looks.json#stock_use_left_out.granite4-3b.mini_open (sha256 98e68dce59c6) | exploratory |
| G_skip_unrelated_short | 1 | later_looks.json#stock_use_left_out.granite4-3b.unrelated_short (sha256 98e68dce59c6) | exploratory |
| G_skip_related | 1 | later_looks.json#stock_use_left_out.granite4-3b.related (sha256 98e68dce59c6) | exploratory |
| G_skip_baseline | 0 | later_looks.json#stock_use_left_out.granite4-3b.baseline (sha256 98e68dce59c6) | exploratory |
| L_skip_mini | 4 | later_looks.json#stock_use_left_out.llama3_2-3b.mini (sha256 98e68dce59c6) | exploratory |
| L_skip_mini_open | 2 | later_looks.json#stock_use_left_out.llama3_2-3b.mini_open (sha256 98e68dce59c6) | exploratory |
| L_skip_baseline | 0 | later_looks.json#stock_use_left_out.llama3_2-3b.baseline (sha256 98e68dce59c6) | exploratory |
| Y_wrong_mini | 4 | later_looks.json#stock_wrong_value.llama3_2-3b.mini (sha256 98e68dce59c6) | exploratory |
| Y_wrong_mini_open | 5 | later_looks.json#stock_wrong_value.llama3_2-3b.mini_open (sha256 98e68dce59c6) | exploratory |
| W_skip_each | 12 | later_looks.json#second_run.granite4_stock_answers (sha256 98e68dce59c6) | exploratory |
| W_skip_baseline | 0 | later_looks.json#second_run.granite4_stock_use_left_out.baseline (sha256 98e68dce59c6) | exploratory |
| W_skip_mini | 3 | later_looks.json#second_run.granite4_stock_use_left_out.mini (sha256 98e68dce59c6) | exploratory |
| W_skip_neutral | 6 | later_looks.json#second_run.granite4_stock_use_left_out.neutral (sha256 98e68dce59c6) | exploratory |
| Y_stock | 6.667 | later_looks.json#stock_without_the_calls.correct.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_low | -6.667 | later_looks.json#stock_without_the_calls.correct.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_high | 21.67 | later_looks.json#stock_without_the_calls.correct.high (sha256 98e68dce59c6) | exploratory |
| Y_stock_value | 10 | later_looks.json#stock_without_the_calls.value.points (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_low | 0 | later_looks.json#stock_without_the_calls.value.low (sha256 98e68dce59c6) | exploratory |
| Y_stock_value_high | 21.67 | later_looks.json#stock_without_the_calls.value.high (sha256 98e68dce59c6) | exploratory |
| W_four | -34.38 | later_looks.json#second_run.licence_text.the_four_kinds.points (sha256 98e68dce59c6) | exploratory |
| W_four_low | -44.79 | later_looks.json#second_run.licence_text.the_four_kinds.low (sha256 98e68dce59c6) | exploratory |
| W_four_high | -23.96 | later_looks.json#second_run.licence_text.the_four_kinds.high (sha256 98e68dce59c6) | exploratory |
| W_all | -18.33 | later_looks.json#second_run.licence_text.all_ten_kinds.points (sha256 98e68dce59c6) | exploratory |
| W_all_low | -24.58 | later_looks.json#second_run.licence_text.all_ten_kinds.low (sha256 98e68dce59c6) | exploratory |
| W_all_high | -12.5 | later_looks.json#second_run.licence_text.all_ten_kinds.high (sha256 98e68dce59c6) | exploratory |
