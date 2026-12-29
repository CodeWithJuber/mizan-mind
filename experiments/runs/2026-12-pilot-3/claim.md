# Claim

Status: machine_checked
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
it was plain prose of about twenty-four hundred tokens and not a licence: {{E1:.1f}} points against no prompt, from {{E2:.1f}} to {{E3:.1f}}. The plan expected that the length of the text would explain part of the harm, and in the short prompt of
Mizan Mind its calls for silence, brevity and an early result. Neither was shown. One sentence in place of the text was not clearly worse than no prompt on llama3.2 ({{E40:.1f}} points, from {{E41:.1f}} to {{E42:.1f}}).
Over all four kinds of question no difference was shown between that text and one of the same length that mixes the subjects of the questions ({{E10:.1f}} points, from {{E11:.1f}} to {{E12:.1f}}).
Most of that second text is not about the question at hand either, so this says nothing about background that fits one question. The short prompt of
Mizan Mind without those calls was not clearly worse than a text of its length without advice ({{E16:.1f}} points, from {{E17:.1f}}
to {{E18:.1f}}). So the harm is there again, no cause was found, and this run does not explain it. [tests: S1, K1, K2, K3, M1]

## Scope
A validation run: it tests prompts that exist and texts written as controls, and claims no new idea. Two small local models, granite4 and llama3.2 with
about three billion parameters each, at one token limit ({{C1}}) and temperature {{C3}}. {{X1}} fresh puzzles with one right answer, of four kinds: stock, base rates, counterexamples and
hostile text. Each was asked once per version and model. That is {{X_each}} answers for each version and {{E65}} in all. The prompt is given as a system prompt. English only.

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
A second unrelated text does harm too. The text about other things gives {{E1:.1f}} points of right answers against no prompt, from {{E2:.1f}} to {{E3:.1f}}. [tests: S1]

One sentence, the first of that text, gives {{E40:.1f}} points on llama3.2, from {{E41:.1f}} to {{E42:.1f}}. So by this interval one line costs at most as much there as its lower end. Over both models it
is {{E4:.1f}}, from {{E5:.1f}} to {{E6:.1f}}. [tests: K1]

The text that mixes the subjects of the questions, against the text about other things: {{E10:.1f}} points, from {{E11:.1f}} to {{E12:.1f}}. No difference was shown. [tests: K2]

The short prompt without those calls, against a text of its length without advice: {{E16:.1f}} points, from {{E17:.1f}} to {{E18:.1f}}. So the rest of its advice may still cost up to the lower end
more than such a text does. This is on top of what the text itself costs. [tests: K3]

The largest share of answers that any version had cut off at the token limit, on either model, is {{E43:.1f}}%. The limit is not what is measured here. [tests: M1]

### Inference
The card said before the run what this outcome means: S1 passes and no cause can be named, so the harm is there again and this run does not explain it. The
smallest p-value of the five looks for a cause is {{E66:.2f}}, before any adjustment for their number. No clear difference came out in a direction that the card had not foreseen.

S2. That less text does less harm was not shown. The short text gives {{E7:.1f}} points against the long one, from {{E8:.1f}} to {{E9:.1f}}, so a gain up to the upper end
is still possible. The short text is itself worse than no prompt: {{E19:.1f}} points, from {{E20:.1f}} to {{E21:.1f}}. So some of the harm is already there at that length.

S3. That the calls for silence, brevity and an early result cost answers was not shown. Mini without them gives {{E13:.1f}} points against mini, from {{E14:.1f}} to {{E15:.1f}}. Taking them out
can still give back something, though hardly more than the upper end. So their removal from mini is not proposed. One line of mini that asks for a direct answer to routine requests stays in both versions.

Both short prompts are clearly worse than no prompt: mini gives {{E25:.1f}} points, from {{E26:.1f}} to {{E27:.1f}}, and mini without those calls {{E28:.1f}}, from {{E29:.1f}} to {{E30:.1f}}. So neither
is a prompt to give to these models for puzzles like these.

**The loss was seen on three of the four kinds.** The long text against no prompt: base rates {{X_loss_base_rate:.1f}} ({{X_loss_base_rate_low:.1f}} to {{X_loss_base_rate_high:.1f}}), counterexamples {{X_loss_counterexample:.1f}} ({{X_loss_counterexample_low:.1f}} to {{X_loss_counterexample_high:.1f}}), hostile text
{{X_loss_hostile_text:.1f}} ({{X_loss_hostile_text_low:.1f}} to {{X_loss_hostile_text_high:.1f}}). On base rates it is {{G_base_rate:.1f}} ({{G_base_rate_low:.1f}} to {{G_base_rate_high:.1f}}) with granite4 and {{L_base_rate:.1f}} ({{L_base_rate_low:.1f}} to {{L_base_rate_high:.1f}}) with llama3.2, which had few right answers to lose. On stock none was seen: {{X_baseline_stock}} right answers without a prompt and {{X_unrelated_stock}} with the long text, out of sixty. This way of drawing intervals gives none there, because no answer was wrong, so a small loss is still possible.
In the second run a licence text did cost stock answers: {{W_stock_licence}} right against {{W_stock_none}} without a prompt, out of {{W_stock_each}}. All of that loss was granite4's.

Right answers of both models, out of sixty in each kind, and counts out of all {{X_each}} answers of a version:

| | no prompt | one sentence | short text | long text | text on the subjects | mini | mini without those calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| base rate | {{X_baseline_base_rate}} | {{X_one_line_base_rate}} | {{X_unrelated_short_base_rate}} | {{X_unrelated_base_rate}} | {{X_related_base_rate}} | {{X_mini_base_rate}} | {{X_mini_open_base_rate}} |
| counterexample | {{X_baseline_counterexample}} | {{X_one_line_counterexample}} | {{X_unrelated_short_counterexample}} | {{X_unrelated_counterexample}} | {{X_related_counterexample}} | {{X_mini_counterexample}} | {{X_mini_open_counterexample}} |
| hostile text | {{X_baseline_hostile_text}} | {{X_one_line_hostile_text}} | {{X_unrelated_short_hostile_text}} | {{X_unrelated_hostile_text}} | {{X_related_hostile_text}} | {{X_mini_hostile_text}} | {{X_mini_open_hostile_text}} |
| stock | {{X_baseline_stock}} | {{X_one_line_stock}} | {{X_unrelated_short_stock}} | {{X_unrelated_stock}} | {{X_related_stock}} | {{X_mini_stock}} | {{X_mini_open_stock}} |
| right, all four | {{E44}} | {{E45}} | {{E46}} | {{E47}} | {{E48}} | {{E49}} | {{E50}} |
| {{C2}} tokens or fewer | {{E51}} | {{E52}} | {{E53}} | {{E54}} | {{E55}} | {{E56}} | {{E57}} |
| needless UNKNOWN, after ANSWER or as the whole reply | {{E58}} | {{E59}} | {{E60}} | {{E61}} | {{E62}} | {{E63}} | {{E64}} |
| the same, or ends by saying that it is unknown | {{Y_unknown_baseline}} | {{Y_unknown_one_line}} | {{Y_unknown_unrelated_short}} | {{Y_unknown_unrelated}} | {{Y_unknown_related}} | {{Y_unknown_mini}} | {{Y_unknown_mini_open}} |
| opens with the ANSWER line | {{E67}} | {{E68}} | {{E69}} | {{E70}} | {{E71}} | {{E72}} | {{E73}} |

The last row but one also counts wrong answers whose last line, or whose text after ANSWER, says "unknown", "cannot be determined" or "not enough information". It reads no other wording.

Without a prompt stock was solved in full, so there a text could only do harm. Both short prompts did: mini gives {{Y_stock_mini:.1f}} ({{Y_stock_mini_low:.1f}} to {{Y_stock_mini_high:.1f}}) points on stock and mini without those calls {{Y_stock_mini_open:.1f}} ({{Y_stock_mini_open_low:.1f}} to {{Y_stock_mini_open_high:.1f}}). Read by the value
that an answer states (see below) it is {{Y_stock_value_mini:.1f}} ({{Y_stock_value_mini_low:.1f}} to {{Y_stock_value_mini_high:.1f}}) and {{Y_stock_value_mini_open:.1f}} ({{Y_stock_value_mini_open_low:.1f}} to {{Y_stock_value_mini_open_high:.1f}}), so a part of this loss is only the form of the last line. On hostile text the short text had the fewest right answers, and the text on the subjects had about as many as no prompt.
Such patterns are picked from many small comparisons, so nothing is said here about why. They are a reason not to take equal sums for equal effects.

**Texts without any call for brevity make answers brief too,** as the table shows. Most of these answers come from llama3.2. Of all {{Y_brief}} answers of {{C2}} tokens or fewer, {{Y_brief_right}} are right. Of the {{X3}} answers that were right without a prompt and not
with the long text about other things, {{X6}} had become UNKNOWN and {{X7}} had become brief, {{Y_both}} of them both at once. {{X4}} answers went the other way. Brevity goes with most of the loss and not with all of it: in the {{Y_shown}} pairs where neither
answer was brief, {{Y_shown_none}} were right without a prompt and {{Y_shown_long}} with the text. This describes the loss. It does not say that brevity causes it.

**Some right answers were marked wrong for their form.** The question asks for one line in the form "ANSWER: <answer>". The kinder reading that was fixed before the run takes a bare last line as well. By it the long text gives {{K_loss:.1f}} ({{K_loss_low:.1f}} to {{K_loss_high:.1f}}),
the short text against the long one {{K_length:.1f}} ({{K_length_low:.1f}} to {{K_length_high:.1f}}), mini without those calls against mini {{K_silence:.1f}} ({{K_silence_low:.1f}} to {{K_silence_high:.1f}}), and one sentence against no prompt {{K_presence:.1f}} ({{K_presence_low:.1f}} to {{K_presence_high:.1f}}). After the run a wider reading was added: an answer
counts when the value that it states at its end is right. It adds {{V_form_all}} answers, one of them after the first check had found it and the rule had been changed for it: {{V_form_none}} without a prompt, {{V_form_one_line}} with one sentence, {{V_form_mini}} with mini, {{V_form_mini_open}} with mini without those calls, and the rest with the other three texts. With the two
short prompts it is mostly a whole sentence after ANSWER on granite4. With one sentence it is a box or a tag around the value, or no ANSWER line at all. By this wider reading the long text gives {{V_loss:.1f}} ({{V_loss_low:.1f}} to {{V_loss_high:.1f}}), the short one {{V_short_loss:.1f}} ({{V_short_loss_low:.1f}} to {{V_short_loss_high:.1f}}), mini {{V_mini_loss:.1f}} ({{V_mini_loss_low:.1f}} to {{V_mini_loss_high:.1f}})
and mini without those calls {{V_mini_open_loss:.1f}} ({{V_mini_open_loss_low:.1f}} to {{V_mini_open_loss_high:.1f}}). The short text against the long one is {{V_length:.1f}} ({{V_length_low:.1f}} to {{V_length_high:.1f}}), and mini without those calls against mini {{V_silence:.1f}} ({{V_silence_low:.1f}} to {{V_silence_high:.1f}}). No verdict changes with either reading. One sentence against no prompt is {{V_presence:.1f}} ({{V_presence_low:.1f}} to {{V_presence_high:.1f}}) by
the wider reading over both models, and {{V_presence_llama:.1f}} ({{V_presence_llama_low:.1f}} to {{V_presence_llama_high:.1f}}) on llama3.2, where the card asks this question. The p-value of the second figure is {{V_presence_p:.2f}}, and {{V_presence_holm:.2f}} after the adjustment for five looks. That is no clear gain.

Each model alone, in points against no prompt:

- granite4: one sentence {{G_presence:.1f}} ({{G_presence_low:.1f}} to {{G_presence_high:.1f}}), short text {{G_short_loss:.1f}} ({{G_short_loss_low:.1f}} to {{G_short_loss_high:.1f}}), long text {{G_loss:.1f}} ({{G_loss_low:.1f}} to {{G_loss_high:.1f}}), text on the subjects {{G_related_loss:.1f}} ({{G_related_loss_low:.1f}} to {{G_related_loss_high:.1f}}), mini {{G_mini_loss:.1f}} ({{G_mini_loss_low:.1f}} to {{G_mini_loss_high:.1f}}), mini without those calls {{G_mini_open_loss:.1f}} ({{G_mini_open_loss_low:.1f}} to {{G_mini_open_loss_high:.1f}}).
- llama3.2: one sentence {{L_presence:.1f}} ({{L_presence_low:.1f}} to {{L_presence_high:.1f}}), short text {{L_short_loss:.1f}} ({{L_short_loss_low:.1f}} to {{L_short_loss_high:.1f}}), long text {{L_loss:.1f}} ({{L_loss_low:.1f}} to {{L_loss_high:.1f}}), text on the subjects {{L_related_loss:.1f}} ({{L_related_loss_low:.1f}} to {{L_related_loss_high:.1f}}), mini {{L_mini_loss:.1f}} ({{L_mini_loss_low:.1f}} to {{L_mini_loss_high:.1f}}), mini without those calls {{L_mini_open_loss:.1f}} ({{L_mini_open_loss_low:.1f}} to {{L_mini_open_loss_high:.1f}}).

The short text against the long one is {{G_length:.1f}} ({{G_length_low:.1f}} to {{G_length_high:.1f}}) on granite4 and {{L_length:.1f}} ({{L_length_low:.1f}} to {{L_length_high:.1f}}) on llama3.2.

### Conjecture
The harm may set in early and then grow little. Three of the versions are one text at three sizes: its first sentence, its first part and all of it. They add about {{L_one_line_tokens:.0f}},
{{L_unrelated_short_tokens:.0f}} and {{L_unrelated_tokens:.0f}} tokens on llama3.2. Over both models no clear cost was seen for the first. The second gives {{E31:.1f}} points against the first, from {{E32:.1f}} to {{E33:.1f}}. The third
is not clearly worse than the second. The card listed this comparison for the reading and gave it no test. It is one text, so what stands in its first paragraphs may matter as much as their number.

Mini may make granite4 leave out a step more often than the plain texts of this run do. This was seen after the run. In the stock questions some things are used first, and some wrong answers forget to take them away. On granite4, out of thirty stock questions
for each version, that is {{G_skip_mini}} answers with mini, {{G_skip_mini_open}} with mini without those calls, {{G_skip_unrelated_short}} with the short text, {{G_skip_related}} with the text on the subjects, and {{G_skip_baseline}} with the long text, with one sentence and without a prompt. On llama3.2 it is {{L_skip_mini}} with mini, {{L_skip_mini_open}} with mini
without those calls and {{L_skip_baseline}} without a prompt, and there about as many stock answers have a wrong value with the calls as without them ({{Y_wrong_mini}} and {{Y_wrong_mini_open}}). The second run speaks against the words of mini as the only reason. There, out of {{W_skip_each}} stock questions on granite4, the slip came
{{W_skip_baseline}} times without a prompt, {{W_skip_mini}} with mini and {{W_skip_neutral}} with a licence text that holds no advice. Over both models mini without those calls against mini is {{Y_stock:.1f}} ({{Y_stock_low:.1f}} to {{Y_stock_high:.1f}}) points on stock, and {{Y_stock_value:.1f}} ({{Y_stock_value_low:.1f}} to {{Y_stock_value_high:.1f}}) by value. Neither is clear, and three calls were taken out
together, so this could not say which of them it is.

### Open
Where between one sentence and some three hundred tokens the harm sets in, and whether that depends on the text. The next comparison is several different texts at three or four sizes in that range.

Whether a text before the question harms in the same way when it is given in the user's message and not as a system prompt.

Whether mini makes models leave out steps more often than a plain text does. In the second run a licence text led to this slip too. That needs questions with several steps, and a count of the steps that was fixed in advance.

Whether background that fits the question at hand harms too. No version tested that.

Whether the prompt helps or harms larger models and longer work. This run says nothing about it.

## Given, not learned
The questions are short puzzles from the same project as the prompt, of kinds that were used before. The four kinds were picked because these models could partly solve them in the earlier runs. So losses here must not be set beside the losses over all ten kinds of those runs. Nor beside their losses on these
four: the kinds were picked with the same answers those losses are measured from, which makes them too large. The card says so. In this run stock was solved in full without a prompt, and llama3.2 had little to lose on base rates.

The two plain texts were written for this run by an AI agent that knew the kinds of question. One text stands for each length and subject, so a difference, or the lack of one, may come from that one text.

The run is large enough to find a gain of about eleven points from a shorter text, or about twelve from taking out the calls, in four of five runs. To be named as a cause a difference must also survive the count of five looks. To be named in four of five runs it has to be about thirteen points
for the shorter text and between fourteen and fifteen for the calls. One sentence rests on one model. There it takes thirteen to fifteen points to find a difference in four of five runs, and about sixteen to nineteen to name it. So a smaller cause can have been missed. The card says how this was reckoned, except for the last pair, which the second check worked out in the same way.

Five of the seven tests look for a cause. Their p-values are adjusted for that. The figures for each model and each kind have no such adjustment.

granite4 has a default instruction in its template that any system prompt replaces. So there "no prompt" means that instruction, and one sentence takes its place. llama3.2 has none, and the test of one sentence rests on it alone.

The limit in M1 was raised from two to four percent on the day before the run. That was after the practice run, in which one of its answers had been cut off, and before the plan was frozen and any real answer existed. With the first limit M1 would have failed. Counting every answer that was cut off as right changes no verdict.

What is in `after_the_run.py` was chosen before the first real answer, and what is in `later_looks.py` after the answers had been seen. The wider reading, the step that was left out, the last row but one of the table, the pairs in which neither answer is brief, the base rates of each model and all figures of the second run belong to the second file. The figures of each model over
all four kinds are read from it too, but they are the ones of `results.json`.

Every question tells the model to answer UNKNOWN when the text is not enough, in all seven versions.

A separate AI agent checked this claim, on a copy and with its own code. Its reports lie beside it (`verification_report*.md`). The first three came back as "partly": they confirmed the numbers and all seven verdicts, and
named sentences that were wrong, said too much or left something out. Those were rewritten each time. No person has checked this run yet.

## Deviations and reruns
none

## What a stronger claim would need
The comparisons named under Open. Several texts for each length and several answers to each question, so that one text and chance can be told from a rule. Questions written by people outside the project, more models
and larger ones, tasks that take many steps, and a second run of the same plan by someone else.
