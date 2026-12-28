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

- M1: FAIL. the short version is safe on these models: mini loses no more than 5 points against no prompt. {pass if E13 >= -5} Judged on: E13, E14, E15
- S3: FAIL. a request for written working gets answers back: open is better than lite, with the whole interval above zero. {pass if E11 > 0} Judged on: E11, E10
- K1: PASS. we are wrong that length explains at least half of the loss if neutral loses less than half as many points as lite. {pass if E19 <= 0} Judged on: E19, E4, E1
- K2: PASS. we are wrong that length is the main cause if the words of lite clearly add harm: lite is worse than neutral, with the whole interval below zero. {pass if E9 >= 0} Judged on: E9, E7
- P1: PASS. the short version loses less than lite: mini is better than lite, with the whole interval above zero. {pass if E17 > 0} Judged on: E17, E16
- S1: PASS. the loss shows again: lite is worse than no prompt, with the whole interval below zero. {pass if E3 < 0} Judged on: E3, E1
- S2: PASS. length alone does harm: neutral is worse than no prompt, with the whole interval below zero. {pass if E6 < 0} Judged on: E6, E4

## Decided without a rule: compare the words with the numbers

- none

## Deviations logged

- none

## Changes to the card and the frozen files since the freeze

- none

## Open assumptions

- A1: the two local models are the same builds as in the first run

## Assumptions marked as measured, and what the measurement covered

- A2: every prompt together with the token limit fits the 6,144-token context, so that nothing is cut without notice Covered: all 1,200 answers of this run, five versions on both local models. Evidence: after_the_run.json, largest_input_and_output: the longest question and answer together used 3,468 of 6,144 tokens, and no answer is marked as an overflow

## Assumptions marked as sourced or dropped, and the evidence that was given

- none

## Earlier verifications of this run

- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report.md
- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report_2.md

## Timeline

- card frozen: 2026-12-28T10:07:51Z
- data/questions.jsonl existed for 0 s before it was sealed
- 37 files existed at the freeze; they are listed with their times in .burhan/manifest_freeze.json. Check which models and results were made before the tests were fixed.

## Claimed numbers

| Id | Value | Source |
| --- | --- | --- |
| E1 | -18.75 | results.json#loss.points |
| E2 | -25.42 | results.json#loss.low |
| E3 | -12.5 | results.json#loss.high |
| E4 | -18.33 | results.json#length.points |
| E5 | -24.58 | results.json#length.low |
| E6 | -12.5 | results.json#length.high |
| E7 | -0.4167 | results.json#content.points |
| E8 | -6.25 | results.json#content.low |
| E9 | 5.833 | results.json#content.high |
| E10 | 5.833 | results.json#working.points |
| E11 | -0.4167 | results.json#working.low |
| E12 | 12.5 | results.json#working.high |
| E13 | -10.42 | results.json#short.points |
| E14 | -17.08 | results.json#short.low |
| E15 | -3.75 | results.json#short.high |
| E16 | 8.333 | results.json#shorter.points |
| E17 | 2.5 | results.json#shorter.low |
| E18 | 14.17 | results.json#shorter.high |
| E19 | -8.958 | results.json#length_minus_half_loss |
| E20 | 5 | results.json#needless_unknown.content.points |
| E21 | -0.4167 | results.json#needless_unknown.content.low |
| E22 | 10.83 | results.json#needless_unknown.content.high |
| E23 | -12.92 | results.json#repaired.points |
| E24 | -18.33 | results.json#repaired.low |
| E25 | -7.5 | results.json#repaired.high |
| E26 | 94 | results.json#brief_answers.baseline |
| E27 | 162 | results.json#brief_answers.lite |
| E28 | 127 | results.json#brief_answers.neutral |
| E29 | 124 | results.json#brief_answers.open |
| E30 | 131 | results.json#brief_answers.mini |
| E31 | 1200 | results.json#answers |
| C1 | 900 | constant |
| C2 | 15 | constant |
| C3 | 5 | constant |
| X1 | 105 | after_the_run.json#arms.baseline.right |
| X2 | 80 | after_the_run.json#arms.mini.right |
| X3 | 60 | after_the_run.json#arms.lite.right |
| X4 | 61 | after_the_run.json#arms.neutral.right |
| X5 | 74 | after_the_run.json#arms.open.right |
| X6 | 240 | after_the_run.json#arms.lite.answers |
| X7 | 39 | after_the_run.json#arms.baseline.needless_unknown |
| X8 | 101 | after_the_run.json#arms.lite.needless_unknown |
| X9 | 89 | after_the_run.json#arms.neutral.needless_unknown |
| X10 | 56 | after_the_run.json#moved.lite.lost |
| X11 | 11 | after_the_run.json#moved.lite.won |
| X12 | 55 | after_the_run.json#moved.neutral.lost |
| X13 | 11 | after_the_run.json#moved.neutral.won |
| X14 | 37 | after_the_run.json#lost_with_both_long_texts |
| X15 | 23 | after_the_run.json#moved.lite.lost_to_unknown |
| X16 | 27 | after_the_run.json#moved.lite.lost_to_another_answer |
| X17 | 6 | after_the_run.json#moved.lite.lost_without_answer |
| X18 | 29 | after_the_run.json#moved.lite.lost_and_became_brief |
| X19 | -14.17 | after_the_run.json#neutral_beyond_half_of_lite.low |
| X20 | -4.167 | after_the_run.json#neutral_beyond_half_of_lite.high |
| X21 | 433.1 | after_the_run.json#arms.mini.input_tokens |
| X22 | 2560 | after_the_run.json#arms.lite.input_tokens |
| X23 | 2573 | after_the_run.json#arms.neutral.input_tokens |
| X24 | 134.6 | after_the_run.json#arms.baseline.input_tokens |
| X25 | 120 | after_the_run.json#questions |
| X26 | -25 | after_the_run.json#by_model.granite4.points.lite_against_none.points |
| X27 | -20 | after_the_run.json#by_model.granite4.points.neutral_against_none.points |
| X28 | -8.333 | after_the_run.json#by_model.granite4.points.mini_against_none.points |
| X29 | -12.5 | after_the_run.json#by_model.llama3_2.points.lite_against_none.points |
| X30 | -16.67 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.points |
| X31 | -12.5 | after_the_run.json#by_model.llama3_2.points.mini_against_none.points |
| X32 | 16.67 | after_the_run.json#by_model.granite4.points.mini_against_lite.points |
| X33 | 7.5 | after_the_run.json#by_model.granite4.points.mini_against_lite.low |
| X34 | 26.67 | after_the_run.json#by_model.granite4.points.mini_against_lite.high |
| X35 | 0 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.points |
| X36 | -7.5 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.low |
| X37 | 7.5 | after_the_run.json#by_model.llama3_2.points.mini_against_lite.high |
| X38 | 10 | after_the_run.json#by_model.granite4.points.open_against_lite.points |
| X39 | 0.8333 | after_the_run.json#by_model.granite4.points.open_against_lite.low |
| X40 | 19.17 | after_the_run.json#by_model.granite4.points.open_against_lite.high |
| X41 | 1.667 | after_the_run.json#by_model.llama3_2.points.open_against_lite.points |
| X42 | -5.833 | after_the_run.json#by_model.llama3_2.points.open_against_lite.low |
| X43 | 10 | after_the_run.json#by_model.llama3_2.points.open_against_lite.high |
| X44 | 3468 | after_the_run.json#largest_input_and_output |
| E32 | 14.58 | results.json#brief.content.points |
| E33 | 9.167 | results.json#brief.content.low |
| E34 | 20 | results.json#brief.content.high |
| C4 | 0.7 | constant |
| X45 | 84 | after_the_run.json#by_model.granite4.arms.lite.brief |
| X46 | 43 | after_the_run.json#by_model.granite4.arms.neutral.brief |
| X47 | 78 | after_the_run.json#by_model.llama3_2.arms.lite.brief |
| X48 | 84 | after_the_run.json#by_model.llama3_2.arms.neutral.brief |
| X49 | -5 | after_the_run.json#by_model.granite4.points.lite_against_neutral.points |
| X50 | -13.33 | after_the_run.json#by_model.granite4.points.lite_against_neutral.low |
| X51 | 2.5 | after_the_run.json#by_model.granite4.points.lite_against_neutral.high |
| X52 | 4.167 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.points |
| X53 | -3.333 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.low |
| X54 | 12.5 | after_the_run.json#by_model.llama3_2.points.lite_against_neutral.high |
| X55 | 45 | after_the_run.json#net_lost.lite |
| X56 | 44 | after_the_run.json#net_lost.neutral |
| X57 | 3 | after_the_run.json#cut_off |
| X58 | 29.55 | after_the_run.json#first_run.wrong_again_percent |
| X59 | 37 | after_the_run.json#net_lost_in_four_kinds.lite |
| X60 | 33 | after_the_run.json#net_lost_in_four_kinds.neutral |
| X61 | -33.33 | after_the_run.json#by_model.granite4.points.lite_against_none.low |
| X62 | -16.67 | after_the_run.json#by_model.granite4.points.lite_against_none.high |
| X63 | -29.17 | after_the_run.json#by_model.granite4.points.neutral_against_none.low |
| X64 | -11.67 | after_the_run.json#by_model.granite4.points.neutral_against_none.high |
| X65 | -18.33 | after_the_run.json#by_model.granite4.points.mini_against_none.low |
| X66 | 1.667 | after_the_run.json#by_model.granite4.points.mini_against_none.high |
| X67 | -21.67 | after_the_run.json#by_model.llama3_2.points.lite_against_none.low |
| X68 | -3.333 | after_the_run.json#by_model.llama3_2.points.lite_against_none.high |
| X69 | -25 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.low |
| X70 | -8.333 | after_the_run.json#by_model.llama3_2.points.neutral_against_none.high |
| X71 | -20.83 | after_the_run.json#by_model.llama3_2.points.mini_against_none.low |
| X72 | -4.167 | after_the_run.json#by_model.llama3_2.points.mini_against_none.high |
| X73 | 34.17 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.points |
| X74 | 25.83 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.low |
| X75 | 42.5 | after_the_run.json#by_model.granite4.brief_points_lite_against_neutral.high |
| X76 | -5 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.points |
| X77 | -13.33 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.low |
| X78 | 3.333 | after_the_run.json#by_model.llama3_2.brief_points_lite_against_neutral.high |
| X79 | 20 | after_the_run.json#first_run.questions |
| X80 | 19.3 | after_the_run.json#first_run.low |
| X81 | 45.45 | after_the_run.json#first_run.high |
| X82 | -1.042 | after_the_run.json#mini_beyond_half_of_lite.points |
| X83 | -6.458 | after_the_run.json#mini_beyond_half_of_lite.low |
| X84 | 4.375 | after_the_run.json#mini_beyond_half_of_lite.high |
| X85 | 12 | after_the_run.json#arms.open.right_by_kind.base_rate |
| X86 | 3 | after_the_run.json#arms.lite.right_by_kind.base_rate |
| X87 | 14 | after_the_run.json#arms.open.right_by_kind.counterexample |
| X88 | 8 | after_the_run.json#arms.lite.right_by_kind.counterexample |
| X89 | 14 | after_the_run.json#arms.open.right_by_kind.stock |
| X90 | 17 | after_the_run.json#arms.lite.right_by_kind.stock |

## Frozen files (sha256)

- card.md  09e5fde78639493d
- evaluate.py  4b23643dacb333ab
- pinned.json  8742a946c205aef9

## Evaluation runs

- #1: `python3 evaluate.py data/questions.jsonl results` exit 0. Changed while it ran: results.json, results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/llama3.2-3b.jsonl, results/llama3.2-3b.jsonl.gz, results/llama3.2-3b.log, results/logs_granite4-3b/.eval-set-id, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_baseline-e3b0c44298fc-e7ee4fa6c8af_aV23eUZwxPdjb3effo5WD5.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_lite-bc34a31aad29-e7ee4fa6c8af_YZ4jnGb7tnkuiEmV4bJYQA.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_mini-9a0281db361f-e7ee4fa6c8af_S8Ht9V8H6UPVaPSqQ2cSqi.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_neutral-aff59e988f91-e7ee4fa6c8af_9kQbGSr8W42yrNpEErBb4o.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_open-7a57c81be08d-e7ee4fa6c8af_o6dV9QSMdrhbBAXzLuKnZZ.eval, results/logs_granite4-3b/eval-set.json, results/logs_granite4-3b/logs.json, results/logs_llama3.2-3b/.eval-set-id, results/logs_llama3.2-3b/2026-12-28T13-11-07-00-00_baseline-e3b0c44298fc-e7ee4fa6c8af_Q397XFdkRhsvsr4Rd6Sted.eval, results/logs_llama3.2-3b/2026-12-28T13-11-07-00-00_lite-bc34a31aad29-e7ee4fa6c8af_DSryz9psX3ZpLZ6caT4UHv.eval, results/logs_llama3.2-3b/2026-12-28T13-11-07-00-00_mini-9a0281db361f-e7ee4fa6c8af_fZ8LMCUwAffzjEuPZSAiCv.eval, results/logs_llama3.2-3b/2026-12-28T13-11-07-00-00_neutral-aff59e988f91-e7ee4fa6c8af_AbttYiDe4EoX5cvfiZUKJa.eval, results/logs_llama3.2-3b/2026-12-28T13-11-07-00-00_open-7a57c81be08d-e7ee4fa6c8af_YgNUQVUeEFfmFGvNEzTqj7.eval, results/logs_llama3.2-3b/eval-set.json, results/logs_llama3.2-3b/logs.json. Manifest: .burhan/eval_1.json
  - named by no frozen file, nor by the command: results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/llama3.2-3b.jsonl, results/llama3.2-3b.jsonl.gz, results/llama3.2-3b.log, results/logs_granite4-3b/.eval-set-id, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_baseline-e3b0c44298fc-e7ee4fa6c8af_aV23eUZwxPdjb3effo5WD5.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_lite-bc34a31aad29-e7ee4fa6c8af_YZ4jnGb7tnkuiEmV4bJYQA.eval, results/logs_granite4-3b/2026-12-28T10-08-36-00-00_mini-9a0281db361f-e7ee4fa6c8af_S8Ht9V8H6UPVaPSqQ2cSqi.eval, and 12 more. Find out what wrote it.

The claim itself is in claim.md. Read it after you have formed your own view of the numbers.
