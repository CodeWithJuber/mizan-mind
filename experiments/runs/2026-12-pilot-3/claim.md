# Claim

Status: draft
<!-- draft | claimed | machine_checked | independently_checked | human_explained | peer_reviewed | accepted
Do not type a status: `burhan promote LEVEL` checks its proof and writes the line above.
Measured numbers are never typed. Add them to evidence.json and write {{E1}} or {{E1:.1f}} here.
Write only under the headings below. Text above them or under another heading is refused. -->

## What failed
S2: FAIL. length matters: the short text is better than the long one, with the whole interval above zero. {pass if E8 > 0}

S3: FAIL. the calls for silence, brevity and an early result cost answers: mini_open is better than mini, with the whole interval above zero. {pass if E14 > 0}

<!-- `burhan failures` writes one line here for every failed test and fired kill test, and nothing else
belongs here. Say why a test failed, with its numbers, under Inference. -->

## Claim
On these puzzles and with these two small local models, a text about other things in front of the question costs right answers again. This time
it was plain prose and not a licence: {{E1:.1f}} points against no prompt, from {{E2:.1f}} to {{E3:.1f}}. What it is about such a text was looked for, and no
cause was found. One sentence in its place was not clearly worse than no prompt on llama3.2 ({{E40:.1f}} points, from {{E41:.1f}} to {{E42:.1f}}). Over all four kinds of question
no difference was shown between that text and one of the same length that mixes the subjects of the questions ({{E10:.1f}} points, from {{E11:.1f}} to {{E12:.1f}}). The short prompt of
Mizan Mind without its calls for silence, brevity and an early result was not clearly worse than a text of its length without advice ({{E16:.1f}} points, from {{E17:.1f}}
to {{E18:.1f}}). So the harm is there again, and this run does not explain it. [tests: S1, K1, K2, K3, M1]

## Scope
A validation run: it tests prompts that exist and texts written as controls, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit ({{C1}}) and temperature {{C3}}. {{X1}} fresh puzzles with one right answer, of four kinds that these
models can partly solve: stock, base rates, counterexamples and hostile text. Each was asked once per version and model, {{E65}} answers in all. The prompt is
given as a system prompt. English only.

Larger models, hosted models, long tasks, tools, sources and the full skill were not tested.

## Layers

### Established
Papers point in both directions. Some report that longer input lowers the results of several models (arXiv:2402.14848, arXiv:2510.05381), that large reasoning models
write less working after unrelated text (arXiv:2604.01161), and that unrelated documents make models refuse questions they can answer (arXiv:2509.01476). Another reports
that neutral filler costs small models nothing when they only look a fact up (arXiv:2611.04169). Only the abstracts of these papers were read.

### Measured
A second unrelated text does harm too. The text about other things gives {{E1:.1f}} points of right answers against no prompt, from {{E2:.1f}} to {{E3:.1f}}. [tests: S1]

One sentence, the first of that text, gives {{E40:.1f}} points on llama3.2, from {{E41:.1f}} to {{E42:.1f}}. So one line costs at most as much there as the lower end allows. Over both models it
is {{E4:.1f}}, from {{E5:.1f}} to {{E6:.1f}}. [tests: K1]

The text that mixes the subjects of the questions, against the text about other things: {{E10:.1f}} points, from {{E11:.1f}} to {{E12:.1f}}. No difference was shown. [tests: K2]

The short prompt without those calls, against a text of its length without advice: {{E16:.1f}} points, from {{E17:.1f}} to {{E18:.1f}}. So the rest of its advice costs at most as much
as the lower end allows. [tests: K3]

The largest share of answers that any version had cut off at the token limit, on either model, is {{E43:.1f}}%. The limit is not what is measured here. [tests: M1]

### Inference
The card said before the run what this outcome means: S1 passes and no cause can be named, so the harm is there again and this run does not explain it. The
smallest p-value of the five looks for a cause is {{E66:.2f}}, before any adjustment for their number. No clear difference came out in a direction that the card had not foreseen.

S2. That less text does less harm was not shown. The short text gives {{E7:.1f}} points against the long one, from {{E8:.1f}} to {{E9:.1f}}, so a gain up to the upper end
is still possible. The short text is itself worse than no prompt: {{E19:.1f}} points, from {{E20:.1f}} to {{E21:.1f}}. So some of the harm is already there at that length.

S3. That the calls for silence, brevity and an early result cost answers was not shown. Mini without them gives {{E13:.1f}} points against mini, from {{E14:.1f}} to {{E15:.1f}}. Taking them out
can still give back something, though hardly more than the upper end. So their removal from mini is not proposed.

Both short prompts are clearly worse than no prompt: mini gives {{E25:.1f}} points, from {{E26:.1f}} to {{E27:.1f}}, and mini without those calls {{E28:.1f}}, from {{E29:.1f}} to {{E30:.1f}}. So neither
is a prompt to give to these models.

Right answers of the two models together, out of the same number of questions each: {{E44}} without a prompt, {{E45}} with one sentence, {{E46}} with the short text,
{{E47}} with the long one, {{E48}} with the one on the subjects of the questions, {{E49}} with mini, {{E50}} with mini without those calls.

**Equal sums are not equal effects.** This was looked at kind by kind, in many small comparisons without a test, so each figure is weak. The two long texts lose the same in all, but not on the
same questions. On hostile text the one on the subjects of the questions is better by {{X_subject_hostile:.1f}} points ({{X_subject_hostile_low:.1f}} to {{X_subject_hostile_high:.1f}}). On the other three
kinds together it is worse: {{X_subject_rest:.1f}} ({{X_subject_rest_low:.1f}} to {{X_subject_rest_high:.1f}}). Mini against the short text of the same length is {{X_words_stock:.1f}} points on stock
({{X_words_stock_low:.1f}} to {{X_words_stock_high:.1f}}) and {{X_words_hostile:.1f}} on hostile text ({{X_words_hostile_low:.1f}} to {{X_words_hostile_high:.1f}}). So the words of a prompt
seem to matter for single kinds of question. What was not shown is a difference over all four.

**Texts without any call for brevity make answers brief too.** Answers of {{C2}} tokens or fewer: {{E51}} without a prompt, {{E52}} with one sentence, {{E53}} with the short text, {{E54}} with the
long one, {{E55}} with the one on the subjects, {{E56}} with mini, {{E57}} with mini without those calls. A needless UNKNOWN came {{E58}}, {{E59}}, {{E60}}, {{E61}}, {{E62}}, {{E63}} and
{{E64}} times, in the same order. Of the {{X3}} answers that were right without a prompt and not with the long unrelated text, {{X6}} had become UNKNOWN, and {{X7}} had become brief.
{{X4}} went the other way. This describes the loss. It does not say that brevity causes it.

**Some right answers were marked wrong for their form.** This was seen after the run. The question asks for a last line with nothing but the answer, and on granite4 the two short prompts often led to a last line that is
a whole sentence with the right number in it. Read by the value that an answer states at its end, {{V_form_all}} more answers are right: {{V_form_none}} without a prompt, {{V_form_one_line}} with one sentence,
{{V_form_mini}} with mini and {{V_form_mini_open}} with mini without those calls, among others. No verdict changes with this reading. The long unrelated text gives {{V_loss:.1f}} points ({{V_loss_low:.1f}} to {{V_loss_high:.1f}}), the short one {{V_short_loss:.1f}}
({{V_short_loss_low:.1f}} to {{V_short_loss_high:.1f}}), mini {{V_mini_loss:.1f}} ({{V_mini_loss_low:.1f}} to {{V_mini_loss_high:.1f}}) and mini without those calls {{V_mini_open_loss:.1f}} ({{V_mini_open_loss_low:.1f}} to
{{V_mini_open_loss_high:.1f}}). The short text against the long one is {{V_length:.1f}} ({{V_length_low:.1f}} to {{V_length_high:.1f}}), and mini without those calls against mini {{V_silence:.1f}} ({{V_silence_low:.1f}} to {{V_silence_high:.1f}}).
One sentence comes out better than no prompt: {{V_presence:.1f}} points ({{V_presence_low:.1f}} to {{V_presence_high:.1f}}). That is one of many looks, and nothing is built on it.

Each model alone, in points against no prompt:

- granite4: one sentence {{G_presence:.1f}} ({{G_presence_low:.1f}} to {{G_presence_high:.1f}}), short text {{G_short_loss:.1f}} ({{G_short_loss_low:.1f}} to {{G_short_loss_high:.1f}}), long text {{G_loss:.1f}}
  ({{G_loss_low:.1f}} to {{G_loss_high:.1f}}), text on the subjects {{G_related_loss:.1f}} ({{G_related_loss_low:.1f}} to {{G_related_loss_high:.1f}}), mini {{G_mini_loss:.1f}} ({{G_mini_loss_low:.1f}} to
  {{G_mini_loss_high:.1f}}), mini without those calls {{G_mini_open_loss:.1f}} ({{G_mini_open_loss_low:.1f}} to {{G_mini_open_loss_high:.1f}}).
- llama3.2: one sentence {{L_presence:.1f}} ({{L_presence_low:.1f}} to {{L_presence_high:.1f}}), short text {{L_short_loss:.1f}} ({{L_short_loss_low:.1f}} to {{L_short_loss_high:.1f}}), long text {{L_loss:.1f}}
  ({{L_loss_low:.1f}} to {{L_loss_high:.1f}}), text on the subjects {{L_related_loss:.1f}} ({{L_related_loss_low:.1f}} to {{L_related_loss_high:.1f}}), mini {{L_mini_loss:.1f}} ({{L_mini_loss_low:.1f}} to
  {{L_mini_loss_high:.1f}}), mini without those calls {{L_mini_open_loss:.1f}} ({{L_mini_open_loss_low:.1f}} to {{L_mini_open_loss_high:.1f}}).

The short text against the long one is {{G_length:.1f}} on granite4 ({{G_length_low:.1f}} to {{G_length_high:.1f}}) and {{L_length:.1f}} on llama3.2 ({{L_length_low:.1f}} to {{L_length_high:.1f}}).

### Conjecture
The harm may set in early and then grow little. Three of the versions are one text at three sizes: its first sentence, its first part and all of it. On llama3.2 they add about {{L_one_line_tokens:.0f}},
{{L_unrelated_short_tokens:.0f}} and {{L_unrelated_tokens:.0f}} tokens. The first costs nothing that can be seen. The second gives {{E31:.1f}} points against the first, from {{E32:.1f}} to {{E33:.1f}}. The third
is not clearly worse than the second. The card listed this comparison for the reading and gave it no test. It is one text, so what stands in its first paragraphs may matter as much as their number.

Mini may make these models leave out a step. This was seen after the run. In the stock questions some things are used first. Wrong answers that are what one gets without taking them away: {{G_skip_mini}} with mini on
granite4 and {{L_skip_mini}} on llama3.2, {{G_skip_mini_open}} and {{L_skip_mini_open}} with mini without those calls, {{G_skip_baseline}} and {{L_skip_baseline}} without a prompt. So the calls for silence and brevity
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
