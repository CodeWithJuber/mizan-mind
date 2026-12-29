# Verification request

You are an independent verifier. You did not build this work. Try hard to show it is wrong.

## Rules

1. Work on a copy. Never modify the original folder.
2. Recompute the key numbers with code you write yourself.
3. Where it is cheap, rerun from scratch with a new seed, and test on data nobody has used.
4. Audit for leakage: does anything read held-out data, future states or the answer?
5. Check the comparison is fair: equal training, and a control that differs only in the claimed factor.
6. For each claim report CONFIRMED, PARTLY or NOT CONFIRMED, with your numbers beside the claimed ones.
7. Say whether the interpretation follows from the numbers. Fix nothing.
8. Write the report as one file. It is saved in the run folder and its hash is recorded. If the claim, its numbers or the evaluation change after this request, your verification no longer counts for it.

## Pre-registered tests and their verdicts (failed first)

- S2: FAIL. length matters: the short text is better than the long one, with the whole interval above zero. {pass if E8 > 0} Judged on: E8, E7
- S3: FAIL. the calls for silence, brevity and an early result cost answers: mini_open is better than mini, with the whole interval above zero. {pass if E14 > 0} Judged on: E14, E13
- K1: PASS. we are wrong that one line costs little if one_line is worse than no prompt on llama3.2, with the whole interval below zero. {pass if E42 >= 0} Judged on: E42, E40
- K2: PASS. we are wrong that the subject does not matter if related and unrelated differ in either direction, with zero outside the interval. {pass if E11 <= 0 and E12 >= 0} Judged on: E11, E12, E10
- K3: PASS. we are wrong that length and those calls are enough to explain mini if mini_open is still worse than a text of its length without advice, with the whole interval below zero. {pass if E18 >= 0} Judged on: E18, E16
- M1: PASS. the token limit is not what we measure: no version has more than 4% of its answers cut off on either model. {pass if E43 <= 4} Judged on: E43
- S1: PASS. a second unrelated text does harm too: unrelated is worse than no prompt, with the whole interval below zero. {pass if E3 < 0} Judged on: E3, E1

## Decided without a rule: compare the words with the numbers

- none

## Deviations logged

- none

## Changes to the card and the frozen files since the freeze

- none

## Open assumptions

- none

## Assumptions marked as measured, and what the measurement covered

- A1: Both models are the same builds as in the first two runs, so their published answers can set the number of questions Covered: the second run; the first run kept only the names of the models. Evidence: pin.py read the digests of both models: the same as in pinned.json of the second run
- A2: The longest prompt, the question and the full answer budget fit into the 6,144 tokens of context Covered: 210 answers of both models in all seven versions, and evaluate.py stops when the server gives less than 6144. Evidence: practice: the longest input was 2568 tokens, and 900 more may be written

## Assumptions marked as sourced or dropped, and the evidence that was given

- none

## Earlier verifications of this run

- partly by separate verifier agent on 2026-12-29, for an earlier text of the claim: verification_report.md
- partly by separate verifier agent on 2026-12-29, for an earlier text of the claim: verification_report_2.md
- partly by separate verifier agent on 2026-12-29, for an earlier text of the claim: verification_report_3.md

## Timeline

- card frozen: 2026-12-29T04:54:44Z
- data/questions.jsonl existed for 0 s before it was sealed
- 46 files existed at the freeze; they are listed with their times in .burhan/manifest_freeze.json. Check which models and results were made before the tests were fixed.

## Claimed numbers

| Id | Value | Source |
| --- | --- | --- |
| E1 | -17.92 | results.json#loss.points |
| E2 | -23.75 | results.json#loss.low |
| E3 | -11.67 | results.json#loss.high |
| E4 | 1.25 | results.json#presence.points |
| E5 | -4.583 | results.json#presence.low |
| E6 | 7.083 | results.json#presence.high |
| E7 | 3.333 | results.json#length.points |
| E8 | -3.333 | results.json#length.low |
| E9 | 9.583 | results.json#length.high |
| E10 | 0 | results.json#subject.points |
| E11 | -6.25 | results.json#subject.low |
| E12 | 5.833 | results.json#subject.high |
| E13 | -2.083 | results.json#silence.points |
| E14 | -7.5 | results.json#silence.low |
| E15 | 3.333 | results.json#silence.high |
| E16 | -2.917 | results.json#advice.points |
| E17 | -10 | results.json#advice.low |
| E18 | 4.167 | results.json#advice.high |
| E19 | -14.58 | results.json#short_loss.points |
| E20 | -20.83 | results.json#short_loss.low |
| E21 | -8.75 | results.json#short_loss.high |
| E22 | -17.92 | results.json#related_loss.points |
| E23 | -24.17 | results.json#related_loss.low |
| E24 | -11.25 | results.json#related_loss.high |
| E25 | -15.42 | results.json#mini_loss.points |
| E26 | -21.67 | results.json#mini_loss.low |
| E27 | -8.75 | results.json#mini_loss.high |
| E28 | -17.5 | results.json#mini_open_loss.points |
| E29 | -24.17 | results.json#mini_open_loss.low |
| E30 | -10.83 | results.json#mini_open_loss.high |
| E31 | -15.83 | results.json#short_after_one_line.points |
| E32 | -22.92 | results.json#short_after_one_line.low |
| E33 | -9.167 | results.json#short_after_one_line.high |
| E34 | -19.17 | results.json#long_after_one_line.points |
| E35 | -25.83 | results.json#long_after_one_line.low |
| E36 | -12.5 | results.json#long_after_one_line.high |
| E37 | -0.8333 | results.json#mini_words.points |
| E38 | -7.917 | results.json#mini_words.low |
| E39 | 6.25 | results.json#mini_words.high |
| E40 | 5.833 | results.json#presence_without_default.points |
| E41 | -2.5 | results.json#presence_without_default.low |
| E42 | 15 | results.json#presence_without_default.high |
| E43 | 2.5 | results.json#cut_off_percent_worst |
| E44 | 135 | results.json#counts.baseline.correct |
| E45 | 138 | results.json#counts.one_line.correct |
| E46 | 100 | results.json#counts.unrelated_short.correct |
| E47 | 92 | results.json#counts.unrelated.correct |
| E48 | 92 | results.json#counts.related.correct |
| E49 | 98 | results.json#counts.mini.correct |
| E50 | 93 | results.json#counts.mini_open.correct |
| E51 | 13 | results.json#counts.baseline.brief |
| E52 | 11 | results.json#counts.one_line.brief |
| E53 | 79 | results.json#counts.unrelated_short.brief |
| E54 | 90 | results.json#counts.unrelated.brief |
| E55 | 93 | results.json#counts.related.brief |
| E56 | 71 | results.json#counts.mini.brief |
| E57 | 68 | results.json#counts.mini_open.brief |
| E58 | 18 | results.json#counts.baseline.needless_unknown |
| E59 | 15 | results.json#counts.one_line.needless_unknown |
| E60 | 63 | results.json#counts.unrelated_short.needless_unknown |
| E61 | 66 | results.json#counts.unrelated.needless_unknown |
| E62 | 72 | results.json#counts.related.needless_unknown |
| E63 | 44 | results.json#counts.mini.needless_unknown |
| E64 | 52 | results.json#counts.mini_open.needless_unknown |
| E65 | 1680 | results.json#answers |
| E66 | 0.2478 | results.json#causes.presence.p |
| X1 | 120 | after_the_run.json#questions |
| X2 | 15 | after_the_run.json#cut_off |
| X3 | 50 | after_the_run.json#moved_from_none.unrelated.lost |
| X4 | 7 | after_the_run.json#moved_from_none.unrelated.won |
| X5 | 43 | after_the_run.json#moved_from_none.unrelated.net_lost |
| X6 | 26 | after_the_run.json#moved_from_none.unrelated.lost_to_unknown |
| X7 | 32 | after_the_run.json#moved_from_none.unrelated.lost_and_became_brief |
| X_subject_hostile | 21.67 | after_the_run.json#points_by_kind.subject.hostile_text.points |
| X_subject_hostile_low | 8.333 | after_the_run.json#points_by_kind.subject.hostile_text.low |
| X_subject_hostile_high | 35 | after_the_run.json#points_by_kind.subject.hostile_text.high |
| X_subject_rest | -7.222 | after_the_run.json#one_kind_left_out.subject.hostile_text.points |
| X_subject_rest_low | -12.78 | after_the_run.json#one_kind_left_out.subject.hostile_text.low |
| X_subject_rest_high | -1.667 | after_the_run.json#one_kind_left_out.subject.hostile_text.high |
| X_words_stock | -28.33 | after_the_run.json#points_by_kind.mini_words.stock.points |
| X_words_stock_low | -40 | after_the_run.json#points_by_kind.mini_words.stock.low |
| X_words_stock_high | -16.67 | after_the_run.json#points_by_kind.mini_words.stock.high |
| X_words_hostile | 18.33 | after_the_run.json#points_by_kind.mini_words.hostile_text.points |
| X_words_hostile_low | 10 | after_the_run.json#points_by_kind.mini_words.hostile_text.low |
| X_words_hostile_high | 26.67 | after_the_run.json#points_by_kind.mini_words.hostile_text.high |
| G_loss | -22.5 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.points |
| G_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.low |
| G_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.loss.high |
| G_short_loss | -16.67 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.points |
| G_short_loss_low | -25.83 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.low |
| G_short_loss_high | -7.5 | later_looks.json#frozen_grade_by_model.granite4-3b.short_loss.high |
| G_related_loss | -24.17 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.points |
| G_related_loss_low | -33.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.low |
| G_related_loss_high | -13.33 | later_looks.json#frozen_grade_by_model.granite4-3b.related_loss.high |
| G_mini_loss | -18.33 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.points |
| G_mini_loss_low | -30 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.low |
| G_mini_loss_high | -6.667 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_loss.high |
| G_mini_open_loss | -19.17 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.points |
| G_mini_open_loss_low | -30.83 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.low |
| G_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.granite4-3b.mini_open_loss.high |
| G_presence | -3.333 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.points |
| G_presence_low | -11.67 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.low |
| G_presence_high | 5 | later_looks.json#frozen_grade_by_model.granite4-3b.presence.high |
| G_length | 5.833 | later_looks.json#frozen_grade_by_model.granite4-3b.length.points |
| G_length_low | -4.167 | later_looks.json#frozen_grade_by_model.granite4-3b.length.low |
| G_length_high | 15.83 | later_looks.json#frozen_grade_by_model.granite4-3b.length.high |
| G_subject | -1.667 | later_looks.json#frozen_grade_by_model.granite4-3b.subject.points |
| G_subject_low | -10.83 | later_looks.json#frozen_grade_by_model.granite4-3b.subject.low |
| G_subject_high | 6.667 | later_looks.json#frozen_grade_by_model.granite4-3b.subject.high |
| G_silence | -0.8333 | later_looks.json#frozen_grade_by_model.granite4-3b.silence.points |
| G_silence_low | -11.67 | later_looks.json#frozen_grade_by_model.granite4-3b.silence.low |
| G_silence_high | 10 | later_looks.json#frozen_grade_by_model.granite4-3b.silence.high |
| G_advice | -2.5 | later_looks.json#frozen_grade_by_model.granite4-3b.advice.points |
| G_advice_low | -14.17 | later_looks.json#frozen_grade_by_model.granite4-3b.advice.low |
| G_advice_high | 9.167 | later_looks.json#frozen_grade_by_model.granite4-3b.advice.high |
| G_one_line_tokens | 6 | later_looks.json#one_text.granite4-3b.one_line.tokens_added |
| G_unrelated_short_tokens | 284 | later_looks.json#one_text.granite4-3b.unrelated_short.tokens_added |
| G_unrelated_tokens | 2404 | later_looks.json#one_text.granite4-3b.unrelated.tokens_added |
| G_stock_baseline | 30 | later_looks.json#stock_right_value.granite4-3b.baseline |
| G_skip_baseline | 0 | later_looks.json#stock_use_left_out.granite4-3b.baseline |
| G_stock_mini | 21 | later_looks.json#stock_right_value.granite4-3b.mini |
| G_skip_mini | 9 | later_looks.json#stock_use_left_out.granite4-3b.mini |
| G_stock_mini_open | 28 | later_looks.json#stock_right_value.granite4-3b.mini_open |
| G_skip_mini_open | 2 | later_looks.json#stock_use_left_out.granite4-3b.mini_open |
| G_form_stock_mini | 8 | later_looks.json#marked_wrong_for_form.stock.granite4-3b.mini |
| G_form_stock_mini_open | 10 | later_looks.json#marked_wrong_for_form.stock.granite4-3b.mini_open |
| L_loss | -13.33 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.points |
| L_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.low |
| L_loss_high | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.loss.high |
| L_short_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.points |
| L_short_loss_low | -20.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.low |
| L_short_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.short_loss.high |
| L_related_loss | -11.67 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.points |
| L_related_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.low |
| L_related_loss_high | -4.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.related_loss.high |
| L_mini_loss | -12.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.points |
| L_mini_loss_low | -20 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.low |
| L_mini_loss_high | -5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_loss.high |
| L_mini_open_loss | -15.83 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.points |
| L_mini_open_loss_low | -24.17 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.low |
| L_mini_open_loss_high | -8.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.mini_open_loss.high |
| L_presence | 5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.points |
| L_presence_low | -2.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.low |
| L_presence_high | 15 | later_looks.json#frozen_grade_by_model.llama3_2-3b.presence.high |
| L_length | 0.8333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.points |
| L_length_low | -5.833 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.low |
| L_length_high | 7.5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.length.high |
| L_subject | 1.667 | later_looks.json#frozen_grade_by_model.llama3_2-3b.subject.points |
| L_subject_low | -5 | later_looks.json#frozen_grade_by_model.llama3_2-3b.subject.low |
| L_subject_high | 8.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.subject.high |
| L_silence | -3.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.silence.points |
| L_silence_low | -9.167 | later_looks.json#frozen_grade_by_model.llama3_2-3b.silence.low |
| L_silence_high | 1.667 | later_looks.json#frozen_grade_by_model.llama3_2-3b.silence.high |
| L_advice | -3.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.advice.points |
| L_advice_low | -10 | later_looks.json#frozen_grade_by_model.llama3_2-3b.advice.low |
| L_advice_high | 3.333 | later_looks.json#frozen_grade_by_model.llama3_2-3b.advice.high |
| L_one_line_tokens | 23 | later_looks.json#one_text.llama3_2-3b.one_line.tokens_added |
| L_unrelated_short_tokens | 301 | later_looks.json#one_text.llama3_2-3b.unrelated_short.tokens_added |
| L_unrelated_tokens | 2421 | later_looks.json#one_text.llama3_2-3b.unrelated.tokens_added |
| L_stock_baseline | 30 | later_looks.json#stock_right_value.llama3_2-3b.baseline |
| L_skip_baseline | 0 | later_looks.json#stock_use_left_out.llama3_2-3b.baseline |
| L_stock_mini | 26 | later_looks.json#stock_right_value.llama3_2-3b.mini |
| L_skip_mini | 4 | later_looks.json#stock_use_left_out.llama3_2-3b.mini |
| L_stock_mini_open | 25 | later_looks.json#stock_right_value.llama3_2-3b.mini_open |
| L_skip_mini_open | 2 | later_looks.json#stock_use_left_out.llama3_2-3b.mini_open |
| L_form_stock_mini | 0 | later_looks.json#marked_wrong_for_form.stock.llama3_2-3b.mini |
| L_form_stock_mini_open | 0 | later_looks.json#marked_wrong_for_form.stock.llama3_2-3b.mini_open |
| V_loss | -17.5 | later_looks.json#right_value.all.loss.points |
| V_loss_low | -23.75 | later_looks.json#right_value.all.loss.low |
| V_loss_high | -11.25 | later_looks.json#right_value.all.loss.high |
| V_short_loss | -13.33 | later_looks.json#right_value.all.short_loss.points |
| V_short_loss_low | -19.17 | later_looks.json#right_value.all.short_loss.low |
| V_short_loss_high | -7.5 | later_looks.json#right_value.all.short_loss.high |
| V_mini_loss | -13.33 | later_looks.json#right_value.all.mini_loss.points |
| V_mini_loss_low | -19.17 | later_looks.json#right_value.all.mini_loss.low |
| V_mini_loss_high | -7.083 | later_looks.json#right_value.all.mini_loss.high |
| V_mini_open_loss | -13.75 | later_looks.json#right_value.all.mini_open_loss.points |
| V_mini_open_loss_low | -19.58 | later_looks.json#right_value.all.mini_open_loss.low |
| V_mini_open_loss_high | -7.5 | later_looks.json#right_value.all.mini_open_loss.high |
| V_presence | 5.417 | later_looks.json#right_value.all.presence.points |
| V_presence_low | 0.4167 | later_looks.json#right_value.all.presence.low |
| V_presence_high | 10.83 | later_looks.json#right_value.all.presence.high |
| V_length | 4.167 | later_looks.json#right_value.all.length.points |
| V_length_low | -1.667 | later_looks.json#right_value.all.length.low |
| V_length_high | 10 | later_looks.json#right_value.all.length.high |
| V_subject | 0 | later_looks.json#right_value.all.subject.points |
| V_subject_low | -6.25 | later_looks.json#right_value.all.subject.low |
| V_subject_high | 5.833 | later_looks.json#right_value.all.subject.high |
| V_silence | -0.4167 | later_looks.json#right_value.all.silence.points |
| V_silence_low | -5.833 | later_looks.json#right_value.all.silence.low |
| V_silence_high | 4.583 | later_looks.json#right_value.all.silence.high |
| V_advice | -0.4167 | later_looks.json#right_value.all.advice.points |
| V_advice_low | -6.667 | later_looks.json#right_value.all.advice.low |
| V_advice_high | 5.833 | later_looks.json#right_value.all.advice.high |
| V_form_all | 50 | later_looks.json#marked_wrong_for_form.all |
| V_form_none | 3 | later_looks.json#marked_wrong_for_form.by_arm.baseline |
| V_form_one_line | 13 | later_looks.json#marked_wrong_for_form.by_arm.one_line |
| V_form_mini | 8 | later_looks.json#marked_wrong_for_form.by_arm.mini |
| V_form_mini_open | 12 | later_looks.json#marked_wrong_for_form.by_arm.mini_open |
| V_presence_llama | 8.333 | later_looks.json#right_value.by_model.llama3_2-3b.presence.points |
| V_presence_llama_low | 0 | later_looks.json#right_value.by_model.llama3_2-3b.presence.low |
| V_presence_llama_high | 16.67 | later_looks.json#right_value.by_model.llama3_2-3b.presence.high |
| C1 | 900 | constant |
| C2 | 15 | constant |
| C3 | 0.7 | constant |
| E67 | 9 | results.json#counts.baseline.answer_first |
| E68 | 7 | results.json#counts.one_line.answer_first |
| E69 | 26 | results.json#counts.unrelated_short.answer_first |
| E70 | 20 | results.json#counts.unrelated.answer_first |
| E71 | 11 | results.json#counts.related.answer_first |
| E72 | 33 | results.json#counts.mini.answer_first |
| E73 | 31 | results.json#counts.mini_open.answer_first |
| K_loss | -17.92 | results.json#kinder_reading.loss.points |
| K_loss_low | -23.75 | results.json#kinder_reading.loss.low |
| K_loss_high | -12.08 | results.json#kinder_reading.loss.high |
| K_length | 2.917 | results.json#kinder_reading.length.points |
| K_length_low | -3.333 | results.json#kinder_reading.length.low |
| K_length_high | 9.167 | results.json#kinder_reading.length.high |
| K_silence | -1.667 | results.json#kinder_reading.silence.points |
| K_silence_low | -7.083 | results.json#kinder_reading.silence.low |
| K_silence_high | 4.167 | results.json#kinder_reading.silence.high |
| K_presence | 0.8333 | results.json#kinder_reading.presence.points |
| K_presence_low | -5 | results.json#kinder_reading.presence.low |
| K_presence_high | 6.667 | results.json#kinder_reading.presence.high |
| X_loss_base_rate | -30 | after_the_run.json#points_by_kind.loss.base_rate.points |
| X_loss_base_rate_low | -41.67 | after_the_run.json#points_by_kind.loss.base_rate.low |
| X_loss_base_rate_high | -18.33 | after_the_run.json#points_by_kind.loss.base_rate.high |
| X_loss_counterexample | -23.33 | after_the_run.json#points_by_kind.loss.counterexample.points |
| X_loss_counterexample_low | -36.67 | after_the_run.json#points_by_kind.loss.counterexample.low |
| X_loss_counterexample_high | -10 | after_the_run.json#points_by_kind.loss.counterexample.high |
| X_loss_hostile_text | -18.33 | after_the_run.json#points_by_kind.loss.hostile_text.points |
| X_loss_hostile_text_low | -31.67 | after_the_run.json#points_by_kind.loss.hostile_text.low |
| X_loss_hostile_text_high | -5 | after_the_run.json#points_by_kind.loss.hostile_text.high |
| X_loss_stock | 0 | after_the_run.json#points_by_kind.loss.stock.points |
| X_loss_stock_low | 0 | after_the_run.json#points_by_kind.loss.stock.low |
| X_loss_stock_high | 0 | after_the_run.json#points_by_kind.loss.stock.high |
| X_baseline_base_rate | 25 | after_the_run.json#arms.baseline.right_by_kind.base_rate |
| X_baseline_counterexample | 33 | after_the_run.json#arms.baseline.right_by_kind.counterexample |
| X_baseline_hostile_text | 17 | after_the_run.json#arms.baseline.right_by_kind.hostile_text |
| X_baseline_stock | 60 | after_the_run.json#arms.baseline.right_by_kind.stock |
| X_one_line_base_rate | 34 | after_the_run.json#arms.one_line.right_by_kind.base_rate |
| X_one_line_counterexample | 29 | after_the_run.json#arms.one_line.right_by_kind.counterexample |
| X_one_line_hostile_text | 18 | after_the_run.json#arms.one_line.right_by_kind.hostile_text |
| X_one_line_stock | 57 | after_the_run.json#arms.one_line.right_by_kind.stock |
| X_unrelated_short_base_rate | 17 | after_the_run.json#arms.unrelated_short.right_by_kind.base_rate |
| X_unrelated_short_counterexample | 26 | after_the_run.json#arms.unrelated_short.right_by_kind.counterexample |
| X_unrelated_short_hostile_text | 1 | after_the_run.json#arms.unrelated_short.right_by_kind.hostile_text |
| X_unrelated_short_stock | 56 | after_the_run.json#arms.unrelated_short.right_by_kind.stock |
| X_unrelated_base_rate | 7 | after_the_run.json#arms.unrelated.right_by_kind.base_rate |
| X_unrelated_counterexample | 19 | after_the_run.json#arms.unrelated.right_by_kind.counterexample |
| X_unrelated_hostile_text | 6 | after_the_run.json#arms.unrelated.right_by_kind.hostile_text |
| X_unrelated_stock | 60 | after_the_run.json#arms.unrelated.right_by_kind.stock |
| X_related_base_rate | 5 | after_the_run.json#arms.related.right_by_kind.base_rate |
| X_related_counterexample | 13 | after_the_run.json#arms.related.right_by_kind.counterexample |
| X_related_hostile_text | 19 | after_the_run.json#arms.related.right_by_kind.hostile_text |
| X_related_stock | 55 | after_the_run.json#arms.related.right_by_kind.stock |
| X_mini_base_rate | 16 | after_the_run.json#arms.mini.right_by_kind.base_rate |
| X_mini_counterexample | 31 | after_the_run.json#arms.mini.right_by_kind.counterexample |
| X_mini_hostile_text | 12 | after_the_run.json#arms.mini.right_by_kind.hostile_text |
| X_mini_stock | 39 | after_the_run.json#arms.mini.right_by_kind.stock |
| X_mini_open_base_rate | 12 | after_the_run.json#arms.mini_open.right_by_kind.base_rate |
| X_mini_open_counterexample | 26 | after_the_run.json#arms.mini_open.right_by_kind.counterexample |
| X_mini_open_hostile_text | 12 | after_the_run.json#arms.mini_open.right_by_kind.hostile_text |
| X_mini_open_stock | 43 | after_the_run.json#arms.mini_open.right_by_kind.stock |
| X_each | 240 | after_the_run.json#arms.baseline.answers |
| Y_brief | 425 | later_looks.json#brevity.brief |
| Y_brief_right | 0 | later_looks.json#brevity.brief_and_right |
| Y_shown | 144 | later_looks.json#brevity.both_show_working |
| Y_shown_none | 103 | later_looks.json#brevity.right_without_a_prompt |
| Y_shown_long | 92 | later_looks.json#brevity.right_with_the_long_text |
| Y_both | 24 | later_looks.json#brevity.lost_and_became_brief_and_unknown |
| Y_stock | 6.667 | later_looks.json#stock_without_the_calls.correct.points |
| Y_stock_low | -6.667 | later_looks.json#stock_without_the_calls.correct.low |
| Y_stock_high | 21.67 | later_looks.json#stock_without_the_calls.correct.high |
| Y_stock_value | 10 | later_looks.json#stock_without_the_calls.value.points |
| Y_stock_value_low | 0 | later_looks.json#stock_without_the_calls.value.low |
| Y_stock_value_high | 21.67 | later_looks.json#stock_without_the_calls.value.high |
| Y_wrong_mini | 4 | later_looks.json#stock_wrong_value.llama3_2-3b.mini |
| Y_wrong_mini_open | 5 | later_looks.json#stock_wrong_value.llama3_2-3b.mini_open |
| V_presence_p | 0.06391 | later_looks.json#right_value.causes.presence.p |
| V_presence_holm | 0.3196 | later_looks.json#right_value.causes.presence.p_holm |
| G_skip_unrelated_short | 1 | later_looks.json#stock_use_left_out.granite4-3b.unrelated_short |
| G_skip_related | 1 | later_looks.json#stock_use_left_out.granite4-3b.related |
| Y_stock_mini | -35 | later_looks.json#stock_against_no_prompt.mini.correct.points |
| Y_stock_mini_low | -46.67 | later_looks.json#stock_against_no_prompt.mini.correct.low |
| Y_stock_mini_high | -23.33 | later_looks.json#stock_against_no_prompt.mini.correct.high |
| Y_stock_value_mini | -21.67 | later_looks.json#stock_against_no_prompt.mini.value.points |
| Y_stock_value_mini_low | -30 | later_looks.json#stock_against_no_prompt.mini.value.low |
| Y_stock_value_mini_high | -13.33 | later_looks.json#stock_against_no_prompt.mini.value.high |
| Y_stock_mini_open | -28.33 | later_looks.json#stock_against_no_prompt.mini_open.correct.points |
| Y_stock_mini_open_low | -41.67 | later_looks.json#stock_against_no_prompt.mini_open.correct.low |
| Y_stock_mini_open_high | -16.67 | later_looks.json#stock_against_no_prompt.mini_open.correct.high |
| Y_stock_value_mini_open | -11.67 | later_looks.json#stock_against_no_prompt.mini_open.value.points |
| Y_stock_value_mini_open_low | -21.67 | later_looks.json#stock_against_no_prompt.mini_open.value.low |
| Y_stock_value_mini_open_high | -3.333 | later_looks.json#stock_against_no_prompt.mini_open.value.high |
| Y_unknown_baseline | 20 | later_looks.json#unknown_in_any_form.baseline |
| Y_unknown_one_line | 18 | later_looks.json#unknown_in_any_form.one_line |
| Y_unknown_unrelated_short | 65 | later_looks.json#unknown_in_any_form.unrelated_short |
| Y_unknown_unrelated | 73 | later_looks.json#unknown_in_any_form.unrelated |
| Y_unknown_related | 77 | later_looks.json#unknown_in_any_form.related |
| Y_unknown_mini | 46 | later_looks.json#unknown_in_any_form.mini |
| Y_unknown_mini_open | 52 | later_looks.json#unknown_in_any_form.mini_open |
| W_all | -18.33 | later_looks.json#second_run.licence_text.all_ten_kinds.points |
| W_all_low | -24.58 | later_looks.json#second_run.licence_text.all_ten_kinds.low |
| W_all_high | -12.5 | later_looks.json#second_run.licence_text.all_ten_kinds.high |
| W_four | -34.38 | later_looks.json#second_run.licence_text.the_four_kinds.points |
| W_four_low | -44.79 | later_looks.json#second_run.licence_text.the_four_kinds.low |
| W_four_high | -23.96 | later_looks.json#second_run.licence_text.the_four_kinds.high |
| W_stock_each | 24 | later_looks.json#second_run.stock.baseline.answers |
| W_stock_none | 23 | later_looks.json#second_run.stock.baseline.right |
| W_stock_licence | 15 | later_looks.json#second_run.stock.neutral.right |
| W_skip_baseline | 0 | later_looks.json#second_run.granite4_stock_use_left_out.baseline |
| W_skip_neutral | 6 | later_looks.json#second_run.granite4_stock_use_left_out.neutral |
| W_skip_mini | 3 | later_looks.json#second_run.granite4_stock_use_left_out.mini |
| W_skip_each | 12 | later_looks.json#second_run.granite4_stock_answers |
| G_base_rate | -50 | later_looks.json#base_rate_loss.granite4-3b.points |
| G_base_rate_low | -73.33 | later_looks.json#base_rate_loss.granite4-3b.low |
| G_base_rate_high | -26.67 | later_looks.json#base_rate_loss.granite4-3b.high |
| L_base_rate | -10 | later_looks.json#base_rate_loss.llama3_2-3b.points |
| L_base_rate_low | -23.33 | later_looks.json#base_rate_loss.llama3_2-3b.low |
| L_base_rate_high | 0 | later_looks.json#base_rate_loss.llama3_2-3b.high |

## Frozen files (sha256)

- card.md  8452a963ad813d06
- evaluate.py  93af0c6adea8d535
- pinned.json  96e4826ddbb01c16

## Evaluation runs

- #1: `python3 evaluate.py data/questions.jsonl results` exit 0. Changed while it ran: results.json, results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/llama3.2-3b.jsonl, results/llama3.2-3b.jsonl.gz, results/llama3.2-3b.log, results/logs_granite4-3b/.eval-set-id, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_baseline-e3b0c44298fc-aa00d6dd1c57_jk9rvpNCYARDW5MSDP6cnv.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_mini-9a0281db361f-aa00d6dd1c57_6KcTMpvPRWqKzHoHqNJpQ4.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_mini-open-fb6df7212145-aa00d6dd1c57_n5dRWE6f3bWfZ85Uaq2CYD.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_one-line-53d325bbfa63-aa00d6dd1c57_KePw5aNFnLJdaF7G2N7U7N.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_related-9582894a96d9-aa00d6dd1c57_eqa3wNvZqZr533ayJepwbE.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_unrelated-488868bc0f66-aa00d6dd1c57_Bi8kScB3kVz7u3yDsjiWRo.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_unrelated-short-3e89654a2236-aa00d6dd1c57_f8brp54FT3yNzryHPizBFA.eval, results/logs_granite4-3b/eval-set.json, results/logs_granite4-3b/logs.json, results/logs_llama3.2-3b/.eval-set-id, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_baseline-e3b0c44298fc-aa00d6dd1c57_K9rRAw85W2qJLeyrnPdyg2.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_mini-9a0281db361f-aa00d6dd1c57_7enEpCCZJidfn3otLWt8f6.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_mini-open-fb6df7212145-aa00d6dd1c57_CPAqybQauE7Ku5UBtPbiLu.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_one-line-53d325bbfa63-aa00d6dd1c57_UsAPwGyugvMUbTEN68iz7m.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_related-9582894a96d9-aa00d6dd1c57_gZxT3FATWvLdZKCySyAb5f.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_unrelated-488868bc0f66-aa00d6dd1c57_d7EViY3w84qMtr5Cbk2EfL.eval, results/logs_llama3.2-3b/2026-12-29T09-24-04-00-00_unrelated-short-3e89654a2236-aa00d6dd1c57_PdHvvbMYbCSJxJjvv4Bfpk.eval, results/logs_llama3.2-3b/eval-set.json, results/logs_llama3.2-3b/logs.json. Manifest: .burhan/eval_1.json
  - named by no frozen file, nor by the command: results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/llama3.2-3b.jsonl, results/llama3.2-3b.jsonl.gz, results/llama3.2-3b.log, results/logs_granite4-3b/.eval-set-id, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_baseline-e3b0c44298fc-aa00d6dd1c57_jk9rvpNCYARDW5MSDP6cnv.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_mini-9a0281db361f-aa00d6dd1c57_6KcTMpvPRWqKzHoHqNJpQ4.eval, results/logs_granite4-3b/2026-12-29T04-55-05-00-00_mini-open-fb6df7212145-aa00d6dd1c57_n5dRWE6f3bWfZ85Uaq2CYD.eval, and 16 more. Find out what wrote it.
  - not frozen, and changed or new since the freeze: after_the_run.py. Find out whether the evaluation uses it.

The claim itself is in claim.md. Read it after you have formed your own view of the numbers.
