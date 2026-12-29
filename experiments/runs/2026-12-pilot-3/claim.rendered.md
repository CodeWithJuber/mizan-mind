# Claim

Status: draft


## What failed
S2: FAIL. length matters: the short text is better than the long one, with the whole interval above zero. {pass if E8 > 0}

S3: FAIL. the calls for silence, brevity and an early result cost answers: mini_open is better than mini, with the whole interval above zero. {pass if E14 > 0}



## Claim
On these puzzles and with these two small local models, a text about other things in front of the question costs right answers again. This time
it was plain prose and not a licence: -17.9 points against no prompt, from -23.8 to -11.7. What it is about such a text was looked for, and no
cause was found. One sentence in its place was not clearly worse than no prompt on llama3.2 (5.8 points, from -2.5 to 15.0). Over all four kinds of question
no difference was shown between that text and one of the same length that mixes the subjects of the questions (0.0 points, from -6.2 to 5.8). The short prompt of
Mizan Mind without its calls for silence, brevity and an early result was not clearly worse than a text of its length without advice (-2.9 points, from -10.0
to 4.2). So the harm is there again, and this run does not explain it. [tests: S1, K1, K2, K3, M1]

## Scope
A validation run: it tests prompts that exist and texts written as controls, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit (900 (constant)) and temperature 0.7 (constant). 120 (exploratory) fresh puzzles with one right answer, of four kinds that these
models can partly solve: stock, base rates, counterexamples and hostile text. Each was asked once per version and model, 1680 answers in all. The prompt is
given as a system prompt. English only.

Larger models, hosted models, long tasks, tools, sources and the full skill were not tested.

## Layers

### Established
Papers point in both directions. Some report that longer input lowers the results of several models (arXiv:2402.14848, arXiv:2510.05381), that large reasoning models
write less working after unrelated text (arXiv:2604.01161), and that unrelated documents make models refuse questions they can answer (arXiv:2509.01476). Another reports
that neutral filler costs small models nothing when they only look a fact up (arXiv:2611.04169). Only the abstracts of these papers were read.

### Measured
A second unrelated text does harm too. The text about other things gives -17.9 points of right answers against no prompt, from -23.8 to -11.7. [tests: S1]

One sentence, the first of that text, gives 5.8 points on llama3.2, from -2.5 to 15.0. So one line costs at most as much there as the lower end allows. Over both models it
is 1.2, from -4.6 to 7.1. [tests: K1]

The text that mixes the subjects of the questions, against the text about other things: 0.0 points, from -6.2 to 5.8. No difference was shown. [tests: K2]

The short prompt without those calls, against a text of its length without advice: -2.9 points, from -10.0 to 4.2. So the rest of its advice costs at most as much
as the lower end allows. [tests: K3]

The largest share of answers that any version had cut off at the token limit, on either model, is 2.5%. The limit is not what is measured here. [tests: M1]

### Inference
The card said before the run what this outcome means: S1 passes and no cause can be named, so the harm is there again and this run does not explain it. The
smallest p-value of the five looks for a cause is 0.25, before any adjustment for their number. No clear difference came out in a direction that the card had not foreseen.

S2. That less text does less harm was not shown. The short text gives 3.3 points against the long one, from -3.3 to 9.6, so a gain up to the upper end
is still possible. The short text is itself worse than no prompt: -14.6 points, from -20.8 to -8.8. So some of the harm is already there at that length.

S3. That the calls for silence, brevity and an early result cost answers was not shown. Mini without them gives -2.1 points against mini, from -7.5 to 3.3. Taking them out
can still give back something, though hardly more than the upper end. So their removal from mini is not proposed.

Both short prompts are clearly worse than no prompt: mini gives -15.4 points, from -21.7 to -8.8, and mini without those calls -17.5, from -24.2 to -10.8. So neither
is a prompt to give to these models.

Right answers of the two models together, out of the same number of questions each: 135 without a prompt, 138 with one sentence, 100 with the short text,
92 with the long one, 92 with the one on the subjects of the questions, 98 with mini, 93 with mini without those calls.

**Equal sums are not equal effects.** This was looked at kind by kind, in many small comparisons without a test, so each figure is weak. The two long texts lose the same in all, but not on the
same questions. On hostile text the one on the subjects of the questions is better by 21.7 (exploratory) points (8.3 (exploratory) to 35.0 (exploratory)). On the other three
kinds together it is worse: -7.2 (exploratory) (-12.8 (exploratory) to -1.7 (exploratory)). Mini against the short text of the same length is -28.3 (exploratory) points on stock
(-40.0 (exploratory) to -16.7 (exploratory)) and 18.3 (exploratory) on hostile text (10.0 (exploratory) to 26.7 (exploratory)). So the words of a prompt
seem to matter for single kinds of question. What was not shown is a difference over all four.

**Texts without any call for brevity make answers brief too.** Answers of 15 (constant) tokens or fewer: 13 without a prompt, 11 with one sentence, 79 with the short text, 90 with the
long one, 93 with the one on the subjects, 71 with mini, 68 with mini without those calls. A needless UNKNOWN came 18, 15, 63, 66, 72, 44 and
52 times, in the same order. Of the 50 (exploratory) answers that were right without a prompt and not with the long unrelated text, 26 (exploratory) had become UNKNOWN, and 32 (exploratory) had become brief.
7 (exploratory) went the other way. This describes the loss. It does not say that brevity causes it.

**Some right answers were marked wrong for their form.** This was seen after the run. The question asks for a last line with nothing but the answer, and on granite4 the two short prompts often led to a last line that is
a whole sentence with the right number in it. Read by the value that an answer states at its end, 49 (exploratory) more answers are right: 3 (exploratory) without a prompt, 13 (exploratory) with one sentence,
8 (exploratory) with mini and 11 (exploratory) with mini without those calls, among others. No verdict changes with this reading. The long unrelated text gives -17.5 (exploratory) points (-23.8 (exploratory) to -11.2 (exploratory)), the short one -13.3 (exploratory)
(-19.2 (exploratory) to -7.5 (exploratory)), mini -13.3 (exploratory) (-19.2 (exploratory) to -7.1 (exploratory)) and mini without those calls -14.2 (exploratory) (-20.0 (exploratory) to
-7.9 (exploratory)). The short text against the long one is 4.2 (exploratory) (-1.7 (exploratory) to 10.0 (exploratory)), and mini without those calls against mini -0.8 (exploratory) (-5.8 (exploratory) to 4.2 (exploratory)).
One sentence comes out better than no prompt: 5.4 (exploratory) points (0.4 (exploratory) to 10.8 (exploratory)). That is one of many looks, and nothing is built on it.

Each model alone, in points against no prompt:

- granite4: one sentence -3.3 (exploratory) (-11.7 (exploratory) to 5.0 (exploratory)), short text -16.7 (exploratory) (-25.8 (exploratory) to -7.5 (exploratory)), long text -22.5 (exploratory)
  (-30.8 (exploratory) to -13.3 (exploratory)), text on the subjects -24.2 (exploratory) (-33.3 (exploratory) to -13.3 (exploratory)), mini -18.3 (exploratory) (-30.0 (exploratory) to
  -6.7 (exploratory)), mini without those calls -19.2 (exploratory) (-30.8 (exploratory) to -8.3 (exploratory)).
- llama3.2: one sentence 5.8 (exploratory) (-2.5 (exploratory) to 15.0 (exploratory)), short text -12.5 (exploratory) (-20.8 (exploratory) to -4.2 (exploratory)), long text -13.3 (exploratory)
  (-20.8 (exploratory) to -5.8 (exploratory)), text on the subjects -11.7 (exploratory) (-20.0 (exploratory) to -4.2 (exploratory)), mini -12.5 (exploratory) (-20.0 (exploratory) to
  -5.0 (exploratory)), mini without those calls -15.8 (exploratory) (-24.2 (exploratory) to -8.3 (exploratory)).

The short text against the long one is 5.8 (exploratory) on granite4 (-4.2 (exploratory) to 15.8 (exploratory)) and 0.8 (exploratory) on llama3.2 (-5.8 (exploratory) to 7.5 (exploratory)).

### Conjecture
The harm may set in early and then grow little. Three of the versions are one text at three sizes: its first sentence, its first part and all of it. On llama3.2 they add about 23 (exploratory),
301 (exploratory) and 2421 (exploratory) tokens. The first costs nothing that can be seen. The second gives -15.8 points against the first, from -22.9 to -9.2. The third
is not clearly worse than the second. The card listed this comparison for the reading and gave it no test. It is one text, so what stands in its first paragraphs may matter as much as their number.

Mini may make these models leave out a step. This was seen after the run. In the stock questions some things are used first. Wrong answers that are what one gets without taking them away: 9 (exploratory) with mini on
granite4 and 4 (exploratory) on llama3.2, 2 (exploratory) and 2 (exploratory) with mini without those calls, 0 (exploratory) and 0 (exploratory) without a prompt. So the calls for silence and brevity
may do harm of this one kind, although no harm was shown over all four.

### Open
Where between one sentence and some three hundred tokens the harm sets in, and whether that depends on the text. The next comparison is several different texts at three or four sizes in that range.

Whether a text before the question harms in the same way when it is given in the user's message and not as a system prompt.

Whether the calls for silence make models leave out steps. That needs questions with several steps, and a count of the steps that was fixed in advance.

Whether the prompt helps or harms larger models and longer work. This run says nothing about it.

## Given, not learned
The questions are short puzzles from the same project as the prompt, of kinds that were used before. The four kinds were picked because these models can partly solve them, so losses
are larger here than over all ten kinds of the earlier runs.

The two plain texts were written for this run by an AI agent that knew the kinds of question. One text stands for each length and subject, so a difference, or the lack of one, may come from that one text.

The size of the run was set so that a gain of about eleven points from a shorter text, or about twelve from taking out the calls, would be found in four of five runs. Smaller effects can be missed. The card says how this was reckoned.

Five of the seven tests look for a cause. Their p-values are adjusted for that. The figures for each model and each kind have no such adjustment.

granite4 has a default instruction in its template that any system prompt replaces. So there one sentence is not added but takes the place of another. llama3.2 has none, and the test of one sentence rests on it alone.

What is in `after_the_run.py` was chosen before the first real answer, and what is in `later_looks.py` after the answers had been seen. The reading by value and the step that was left out belong to the second file.

"Without a prompt" means that the question alone was sent. Every question tells the model to answer UNKNOWN when the text is not enough, in all seven versions.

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
| E44 | 135 | results.json#counts.baseline.correct (sha256 857736b580d6) | evaluation 1 |
| E45 | 138 | results.json#counts.one_line.correct (sha256 857736b580d6) | evaluation 1 |
| E46 | 100 | results.json#counts.unrelated_short.correct (sha256 857736b580d6) | evaluation 1 |
| E47 | 92 | results.json#counts.unrelated.correct (sha256 857736b580d6) | evaluation 1 |
| E48 | 92 | results.json#counts.related.correct (sha256 857736b580d6) | evaluation 1 |
| E49 | 98 | results.json#counts.mini.correct (sha256 857736b580d6) | evaluation 1 |
| E50 | 93 | results.json#counts.mini_open.correct (sha256 857736b580d6) | evaluation 1 |
| X_subject_hostile | 21.67 | after_the_run.json#points_by_kind.subject.hostile_text.points (sha256 deaab612303e) | exploratory |
| X_subject_hostile_low | 8.333 | after_the_run.json#points_by_kind.subject.hostile_text.low (sha256 deaab612303e) | exploratory |
| X_subject_hostile_high | 35 | after_the_run.json#points_by_kind.subject.hostile_text.high (sha256 deaab612303e) | exploratory |
| X_subject_rest | -7.222 | after_the_run.json#one_kind_left_out.subject.hostile_text.points (sha256 deaab612303e) | exploratory |
| X_subject_rest_low | -12.78 | after_the_run.json#one_kind_left_out.subject.hostile_text.low (sha256 deaab612303e) | exploratory |
| X_subject_rest_high | -1.667 | after_the_run.json#one_kind_left_out.subject.hostile_text.high (sha256 deaab612303e) | exploratory |
| X_words_stock | -28.33 | after_the_run.json#points_by_kind.mini_words.stock.points (sha256 deaab612303e) | exploratory |
| X_words_stock_low | -40 | after_the_run.json#points_by_kind.mini_words.stock.low (sha256 deaab612303e) | exploratory |
| X_words_stock_high | -16.67 | after_the_run.json#points_by_kind.mini_words.stock.high (sha256 deaab612303e) | exploratory |
| X_words_hostile | 18.33 | after_the_run.json#points_by_kind.mini_words.hostile_text.points (sha256 deaab612303e) | exploratory |
| X_words_hostile_low | 10 | after_the_run.json#points_by_kind.mini_words.hostile_text.low (sha256 deaab612303e) | exploratory |
| X_words_hostile_high | 26.67 | after_the_run.json#points_by_kind.mini_words.hostile_text.high (sha256 deaab612303e) | exploratory |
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
| X3 | 50 | after_the_run.json#moved_from_none.unrelated.lost (sha256 deaab612303e) | exploratory |
| X6 | 26 | after_the_run.json#moved_from_none.unrelated.lost_to_unknown (sha256 deaab612303e) | exploratory |
| X7 | 32 | after_the_run.json#moved_from_none.unrelated.lost_and_became_brief (sha256 deaab612303e) | exploratory |
| X4 | 7 | after_the_run.json#moved_from_none.unrelated.won (sha256 deaab612303e) | exploratory |
| V_form_all | 49 | later_looks.json#marked_wrong_for_form.all (sha256 0ebe43418fc5) | exploratory |
| V_form_none | 3 | later_looks.json#marked_wrong_for_form.by_arm.baseline (sha256 0ebe43418fc5) | exploratory |
| V_form_one_line | 13 | later_looks.json#marked_wrong_for_form.by_arm.one_line (sha256 0ebe43418fc5) | exploratory |
| V_form_mini | 8 | later_looks.json#marked_wrong_for_form.by_arm.mini (sha256 0ebe43418fc5) | exploratory |
| V_form_mini_open | 11 | later_looks.json#marked_wrong_for_form.by_arm.mini_open (sha256 0ebe43418fc5) | exploratory |
| V_loss | -17.5 | later_looks.json#right_value.all.loss.points (sha256 0ebe43418fc5) | exploratory |
| V_loss_low | -23.75 | later_looks.json#right_value.all.loss.low (sha256 0ebe43418fc5) | exploratory |
| V_loss_high | -11.25 | later_looks.json#right_value.all.loss.high (sha256 0ebe43418fc5) | exploratory |
| V_short_loss | -13.33 | later_looks.json#right_value.all.short_loss.points (sha256 0ebe43418fc5) | exploratory |
| V_short_loss_low | -19.17 | later_looks.json#right_value.all.short_loss.low (sha256 0ebe43418fc5) | exploratory |
| V_short_loss_high | -7.5 | later_looks.json#right_value.all.short_loss.high (sha256 0ebe43418fc5) | exploratory |
| V_mini_loss | -13.33 | later_looks.json#right_value.all.mini_loss.points (sha256 0ebe43418fc5) | exploratory |
| V_mini_loss_low | -19.17 | later_looks.json#right_value.all.mini_loss.low (sha256 0ebe43418fc5) | exploratory |
| V_mini_loss_high | -7.083 | later_looks.json#right_value.all.mini_loss.high (sha256 0ebe43418fc5) | exploratory |
| V_mini_open_loss | -14.17 | later_looks.json#right_value.all.mini_open_loss.points (sha256 0ebe43418fc5) | exploratory |
| V_mini_open_loss_low | -20 | later_looks.json#right_value.all.mini_open_loss.low (sha256 0ebe43418fc5) | exploratory |
| V_mini_open_loss_high | -7.917 | later_looks.json#right_value.all.mini_open_loss.high (sha256 0ebe43418fc5) | exploratory |
| V_length | 4.167 | later_looks.json#right_value.all.length.points (sha256 0ebe43418fc5) | exploratory |
| V_length_low | -1.667 | later_looks.json#right_value.all.length.low (sha256 0ebe43418fc5) | exploratory |
| V_length_high | 10 | later_looks.json#right_value.all.length.high (sha256 0ebe43418fc5) | exploratory |
| V_silence | -0.8333 | later_looks.json#right_value.all.silence.points (sha256 0ebe43418fc5) | exploratory |
| V_silence_low | -5.833 | later_looks.json#right_value.all.silence.low (sha256 0ebe43418fc5) | exploratory |
| V_silence_high | 4.167 | later_looks.json#right_value.all.silence.high (sha256 0ebe43418fc5) | exploratory |
| V_presence | 5.417 | later_looks.json#right_value.all.presence.points (sha256 0ebe43418fc5) | exploratory |
| V_presence_low | 0.4167 | later_looks.json#right_value.all.presence.low (sha256 0ebe43418fc5) | exploratory |
| V_presence_high | 10.83 | later_looks.json#right_value.all.presence.high (sha256 0ebe43418fc5) | exploratory |
| G_presence | -3.333 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.points (sha256 0ebe43418fc5) | exploratory |
| G_presence_low | -11.67 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.low (sha256 0ebe43418fc5) | exploratory |
| G_presence_high | 5 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.high (sha256 0ebe43418fc5) | exploratory |
| G_short_loss | -16.67 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.points (sha256 0ebe43418fc5) | exploratory |
| G_short_loss_low | -25.83 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.low (sha256 0ebe43418fc5) | exploratory |
| G_short_loss_high | -7.5 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.high (sha256 0ebe43418fc5) | exploratory |
| G_loss | -22.5 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.points (sha256 0ebe43418fc5) | exploratory |
| G_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.low (sha256 0ebe43418fc5) | exploratory |
| G_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.high (sha256 0ebe43418fc5) | exploratory |
| G_related_loss | -24.17 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.points (sha256 0ebe43418fc5) | exploratory |
| G_related_loss_low | -33.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.low (sha256 0ebe43418fc5) | exploratory |
| G_related_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.high (sha256 0ebe43418fc5) | exploratory |
| G_mini_loss | -18.33 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.points (sha256 0ebe43418fc5) | exploratory |
| G_mini_loss_low | -30 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.low (sha256 0ebe43418fc5) | exploratory |
| G_mini_loss_high | -6.667 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.high (sha256 0ebe43418fc5) | exploratory |
| G_mini_open_loss | -19.17 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.points (sha256 0ebe43418fc5) | exploratory |
| G_mini_open_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.low (sha256 0ebe43418fc5) | exploratory |
| G_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.high (sha256 0ebe43418fc5) | exploratory |
| L_presence | 5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.points (sha256 0ebe43418fc5) | exploratory |
| L_presence_low | -2.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.low (sha256 0ebe43418fc5) | exploratory |
| L_presence_high | 15 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.high (sha256 0ebe43418fc5) | exploratory |
| L_short_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.points (sha256 0ebe43418fc5) | exploratory |
| L_short_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.low (sha256 0ebe43418fc5) | exploratory |
| L_short_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.high (sha256 0ebe43418fc5) | exploratory |
| L_loss | -13.33 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.points (sha256 0ebe43418fc5) | exploratory |
| L_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.low (sha256 0ebe43418fc5) | exploratory |
| L_loss_high | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.high (sha256 0ebe43418fc5) | exploratory |
| L_related_loss | -11.67 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.points (sha256 0ebe43418fc5) | exploratory |
| L_related_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.low (sha256 0ebe43418fc5) | exploratory |
| L_related_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.high (sha256 0ebe43418fc5) | exploratory |
| L_mini_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.points (sha256 0ebe43418fc5) | exploratory |
| L_mini_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.low (sha256 0ebe43418fc5) | exploratory |
| L_mini_loss_high | -5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.high (sha256 0ebe43418fc5) | exploratory |
| L_mini_open_loss | -15.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.points (sha256 0ebe43418fc5) | exploratory |
| L_mini_open_loss_low | -24.17 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.low (sha256 0ebe43418fc5) | exploratory |
| L_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.high (sha256 0ebe43418fc5) | exploratory |
| G_length | 5.833 | later_looks.json#frozen_grade_by_model.granite4-3b.length.points (sha256 0ebe43418fc5) | exploratory |
| G_length_low | -4.167 | later_looks.json#frozen_grade_by_model.granite4-3b.length.low (sha256 0ebe43418fc5) | exploratory |
| G_length_high | 15.83 | later_looks.json#frozen_grade_by_model.granite4-3b.length.high (sha256 0ebe43418fc5) | exploratory |
| L_length | 0.8333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.points (sha256 0ebe43418fc5) | exploratory |
| L_length_low | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.low (sha256 0ebe43418fc5) | exploratory |
| L_length_high | 7.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.high (sha256 0ebe43418fc5) | exploratory |
| L_one_line_tokens | 23 | later_looks.json#one_text.llama3_2-3b.one_line.tokens_added (sha256 0ebe43418fc5) | exploratory |
| L_unrelated_short_tokens | 301 | later_looks.json#one_text.llama3_2-3b.unrelated_short.tokens_added (sha256 0ebe43418fc5) | exploratory |
| L_unrelated_tokens | 2421 | later_looks.json#one_text.llama3_2-3b.unrelated.tokens_added (sha256 0ebe43418fc5) | exploratory |
| E31 | -15.83 | results.json#short_after_one_line.points (sha256 857736b580d6) | evaluation 1 |
| E32 | -22.92 | results.json#short_after_one_line.low (sha256 857736b580d6) | evaluation 1 |
| E33 | -9.167 | results.json#short_after_one_line.high (sha256 857736b580d6) | evaluation 1 |
| G_skip_mini | 9 | later_looks.json#stock_use_left_out.granite4-3b.mini (sha256 0ebe43418fc5) | exploratory |
| L_skip_mini | 4 | later_looks.json#stock_use_left_out.llama3_2-3b.mini (sha256 0ebe43418fc5) | exploratory |
| G_skip_mini_open | 2 | later_looks.json#stock_use_left_out.granite4-3b.mini_open (sha256 0ebe43418fc5) | exploratory |
| L_skip_mini_open | 2 | later_looks.json#stock_use_left_out.llama3_2-3b.mini_open (sha256 0ebe43418fc5) | exploratory |
| G_skip_baseline | 0 | later_looks.json#stock_use_left_out.granite4-3b.baseline (sha256 0ebe43418fc5) | exploratory |
| L_skip_baseline | 0 | later_looks.json#stock_use_left_out.llama3_2-3b.baseline (sha256 0ebe43418fc5) | exploratory |
