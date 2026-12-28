# Verification request

**The run's own kill test K1 failed: we are wrong if lite is worse than no prompt on the hosted model at 900 tokens, with the whole interval below zero. {pass if E3 >= 0}** By its own plan the idea is wrong. Read the claim with that in mind.

**The run's own kill test K2 failed: we are wrong if lite is worse than no prompt on the two local models together, with the whole interval below zero. {pass if E7 >= 0}** By its own plan the idea is wrong. Read the claim with that in mind.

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

- K1: FAIL. we are wrong if lite is worse than no prompt on the hosted model at 900 tokens, with the whole interval below zero. {pass if E3 >= 0} Judged on: E3
- K2: FAIL. we are wrong if lite is worse than no prompt on the two local models together, with the whole interval below zero. {pass if E7 >= 0} Judged on: E7
- S1: FAIL. on the hosted model at 900 tokens, lite is better than no prompt: the lower end of the interval is above zero. {pass if E2 > 0} Judged on: E2
- S2: FAIL. on the two local models together, lite is better than no prompt: the lower end of the interval is above zero. {pass if E6 > 0} Judged on: E6
- S3: FAIL. on the two local models together, lite is better than `consistency`: the lower end of the interval is above zero. {pass if E8 > 0} Judged on: E8
- M1: PASS. on the hosted model at 2,700 tokens, lite loses no more than 5 points. {pass if E4 >= -5} Judged on: E4
- P1: PASS. on the hosted model at 900 tokens, `consistency` is worse than no prompt, because each of its calls gets a third of the limit. {pass if E9 < 0} Judged on: E9
- P2: PASS. no single rule has a detectable effect in the rule-by-rule run after correction for 40 rules. That run allows 1,100 tokens, because about half the answers are finished then. So it shows which rules make answers longer or shorter, not which make them wiser. {pass if E10 >= 0.05} Judged on: E10

## Decided without a rule: compare the words with the numbers

- none

## Deviations logged

- none

## Changes to the card and the frozen files since the freeze

- none

## Open assumptions

- A1: the hosted model that answers is the same model for the whole run

## Assumptions marked as measured, and what the measurement covered

- A2: each part of the local runs fits the 6,144-token context, so that nothing is cut without notice Covered: all 360 answers of the two local models; for the three-call arm the sum of its calls was checked by the overflow mark only. Evidence: after_the_run.json, local_context: a single call used at most 3,057 tokens in and out, and no answer is marked as an overflow

## Assumptions marked as sourced or dropped, and the evidence that was given

- none

## Earlier verifications of this run

- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report.md
- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report_2.md
- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report_3.md
- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report_4.md
- partly by separate verifier agent on 2026-12-28, for an earlier text of the claim: verification_report_5.md

## Timeline

- card frozen: 2026-12-28T03:04:38Z
- data/hosted.jsonl existed for 0 s before it was sealed
- data/local.jsonl existed for 0 s before it was sealed
- data/rules.jsonl existed for 0 s before it was sealed
- 105 files existed at the freeze; they are listed with their times in .burhan/manifest_freeze.json. Check which models and results were made before the tests were fixed.

## Claimed numbers

| Id | Value | Source |
| --- | --- | --- |
| E1 | -11.11 | results.json#tight.points |
| E2 | -17.22 | results.json#tight.low |
| E3 | -5 | results.json#tight.high |
| E4 | -1.111 | results.json#roomy.points |
| E5 | -17.5 | results.json#local.points |
| E6 | -29.17 | results.json#local.low |
| E7 | -5 | results.json#local.high |
| E8 | -28.33 | results.json#local_strong.low |
| E9 | -38.89 | results.json#tight_consistency.points |
| E10 | 0.204 | results.json#smallest_rule_p_holm |
| E11 | -5.556 | results.json#roomy.low |
| E12 | 2.222 | results.json#roomy.high |
| E13 | -50 | results.json#tight_consistency.low |
| E14 | -28.89 | results.json#tight_consistency.high |
| E15 | -17.5 | results.json#local_strong.points |
| E16 | -5.833 | results.json#local_strong.high |
| E17 | 95 | results.json#reports.hosted_tight.arms.baseline.cut_off |
| E18 | 115 | results.json#reports.hosted_tight.arms.lite.cut_off |
| E19 | 180 | results.json#reports.hosted_tight.arms.lite.answers |
| E20 | 1320 | results.json#reports.rules.answers |
| E21 | 60 | results.json#reports.hosted_tight.questions |
| E22 | 30 | results.json#reports.hosted_roomy.questions |
| E23 | 744.1 | results.json#reports.hosted_tight.arms.baseline.mean_output_tokens |
| E24 | 799.6 | results.json#reports.hosted_tight.arms.lite.mean_output_tokens |
| X1 | 306 | after_the_run.json#tight_all_arms.finished |
| X2 | 306 | after_the_run.json#tight_all_arms.right_among_finished |
| X3 | 19 | after_the_run.json#local.baseline.needless_unknown |
| X4 | 45 | after_the_run.json#local.lite.needless_unknown |
| X5 | 120 | after_the_run.json#local.lite.answers |
| X6 | 44 | after_the_run.json#local.baseline.right |
| X7 | 23 | after_the_run.json#local.lite.right |
| X8 | 44 | after_the_run.json#local.consistency.right |
| X9 | 110 | after_the_run.json#local.baseline.mean_output_tokens |
| X10 | 69.7 | after_the_run.json#local.lite.mean_output_tokens |
| X11 | 3057 | after_the_run.json#local_context.most_tokens_in_and_out |
| X12 | 6144 | after_the_run.json#local_context.size |
| C1 | 900 | constant |
| C2 | 2700 | constant |
| C3 | 1100 | constant |
| C4 | 5 | constant |
| C5 | 3 | constant |
| C6 | 40 | constant |
| X13 | 48 | after_the_run.json#local.baseline.short |
| X14 | 78 | after_the_run.json#local.lite.short |
| X15 | 9 | after_the_run.json#local.baseline.short_right |
| X16 | 4 | after_the_run.json#local.lite.short_right |
| X17 | 72 | after_the_run.json#local.baseline.longer |
| X18 | 42 | after_the_run.json#local.lite.longer |
| X19 | 35 | after_the_run.json#local.baseline.longer_right |
| X20 | 19 | after_the_run.json#local.lite.longer_right |
| C7 | 15 | constant |
| X21 | 26 | after_the_run.json#local_pairs.lost |
| X22 | 5 | after_the_run.json#local_pairs.won |
| X23 | 8 | after_the_run.json#local_pairs.lost_and_became_short |
| X24 | 10 | after_the_run.json#local_pairs.lost_to_unknown |
| X25 | 12 | after_the_run.json#local_pairs.lost_to_another_answer |
| X26 | 4 | after_the_run.json#local_pairs.lost_without_answer |
| X27 | 76 | after_the_run.json#local_pairs.vote_has_the_text_of_the_single_answer |
| X28 | 22 | after_the_run.json#without_rules.right_without |
| X29 | 30 | after_the_run.json#without_rules.answers_without |
| X30 | 73.33 | after_the_run.json#without_rules.percent_without |
| X31 | 52.71 | after_the_run.json#without_rules.percent_with |
| X32 | 88 | after_the_run.json#hosted_roomy.baseline.right |
| X33 | 90 | after_the_run.json#hosted_roomy.baseline.answers |
| X34 | 921.3 | after_the_run.json#hosted_roomy.baseline.mean_output_tokens |
| X35 | 1072 | after_the_run.json#hosted_roomy.lite.mean_output_tokens |
| X36 | 0.5556 | after_the_run.json#points.tight.mini |
| X37 | -17.22 | after_the_run.json#points.tight.verify |
| X38 | -46.67 | after_the_run.json#points.tight.refine |
| X39 | -36.67 | after_the_run.json#points.roomy.consistency |
| X40 | -53.33 | after_the_run.json#points.roomy.refine |
| X41 | 0.2621 | after_the_run.json#exact_smallest_rule_p_holm |
| E25 | 30 | results.json#reports.rules.questions |

## Frozen files (sha256)

- card.md  4f5120b4b444555b
- evaluate.py  16ffaad8cc71fe77
- pinned.json  70e3e48a172c2859

## Evaluation runs

- #1: `python3 evaluate.py data/hosted.jsonl data/local.jsonl data/rules.jsonl results` exit 0. Changed while it ran: results.json, results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/hosted_roomy.jsonl, results/hosted_roomy.jsonl.gz, results/hosted_roomy.log, results/hosted_tight.jsonl, results/hosted_tight.jsonl.gz, results/hosted_tight.log, results/llama3.2-3b.jsonl, results/llama3.2-3b.jsonl.gz, results/llama3.2-3b.log, results/logs_granite4-3b/.eval-set-id, results/logs_granite4-3b/2026-12-28T03-06-09-00-00_baseline-e3b0c44298fc-89a72c41a689_LgW64LP7uGR8jRTxpVpM7w.eval, results/logs_granite4-3b/2026-12-28T03-06-09-00-00_consistency-e3b0c44298fc-89a72c41a689_QE2W2xRMbJt3ZguZ5TjC6K.eval, results/logs_granite4-3b/2026-12-28T03-06-09-00-00_lite-bc34a31aad29-89a72c41a689_oAfvjVUoAPBVNguDprVAS8.eval, results/logs_granite4-3b/eval-set.json, results/logs_granite4-3b/logs.json, results/logs_hosted_roomy/.eval-set-id, results/logs_hosted_roomy/2026-12-28T04-05-19-00-00_baseline-e3b0c44298fc-d12caa9e809f_HT23g23DhXWFouk3eNiELd.eval, results/logs_hosted_roomy/2026-12-28T04-05-19-00-00_consistency-e3b0c44298fc-d12caa9e809f_FfY39p2EonQiiDTq6Pmvui.eval, results/logs_hosted_roomy/2026-12-28T04-05-19-00-00_lite-bc34a31aad29-d12caa9e809f_QXrRsMxaWUf4vhhBKUUy3Z.eval, results/logs_hosted_roomy/2026-12-28T04-05-19-00-00_refine-e3b0c44298fc-d12caa9e809f_ApUhVRo5ctshkpsTounLdx.eval, results/logs_hosted_roomy/eval-set.json, results/logs_hosted_roomy/logs.json, results/logs_hosted_tight/.eval-set-id, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_baseline-e3b0c44298fc-d12caa9e809f_8MDzknSoL7oUR4tH5fYZ9s.eval, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_consistency-e3b0c44298fc-d12caa9e809f_BxQUz9jcdbHVCJUmwBpxoQ.eval, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_lite-bc34a31aad29-d12caa9e809f_QaWHZrw8CdF43MUnjd4gm7.eval, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_mini-9a0281db361f-d12caa9e809f_WAVjo5iGmLT4S2ro5eFTmE.eval, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_refine-e3b0c44298fc-d12caa9e809f_nubwwbmq2Nhc5GhvcXD6cz.eval, results/logs_hosted_tight/2026-12-28T03-06-08-00-00_verify-71b65f48d987-d12caa9e809f_TScJUNAeDUPTN6cE5qE4Hg.eval, results/logs_hosted_tight/eval-set.json, results/logs_hosted_tight/logs.json, results/logs_llama3.2-3b/.eval-set-id, results/logs_llama3.2-3b/2026-12-28T04-07-50-00-00_baseline-e3b0c44298fc-89a72c41a689_HTkpVG7LTtR9V2RMsXFXS5.eval, results/logs_llama3.2-3b/2026-12-28T04-07-50-00-00_consistency-e3b0c44298fc-89a72c41a689_DEWuCEUV5PoZxY2537QjRs.eval, results/logs_llama3.2-3b/2026-12-28T04-07-50-00-00_lite-bc34a31aad29-89a72c41a689_AJFgqhRFak656zGpWZWqBS.eval, results/logs_llama3.2-3b/eval-set.json, results/logs_llama3.2-3b/logs.json, results/logs_rules/.eval-set-id, results/logs_rules/2026-12-28T04-28-37-00-00_rules-0010100111011111000101110000010001101011-dd34b922cf93-8c25eb68441a_AfgPXmAEcjZCPJ8wwPdaWB.eval, results/logs_rules/2026-12-28T04-28-37-00-00_rules-0101001110111110001011100000100011010110-e5958ed33403-8c25eb68441a_f88sCfZTCW4bEqpKun9tNL.eval, results/logs_rules/2026-12-28T04-28-37-00-00_rules-1001010011101111100010111000001000110101-e6a741707ae3-8c25eb68441a_PonMK5i6kun2N2Pzg2LiAR.eval, results/logs_rules/2026-12-28T04-28-37-00-00_rules-1010011101111100010111000001000110101101-e1bbc2a88ab4-8c25eb68441a_hoxAddyUuqnAEaHSqpeJnp.eval, results/logs_rules/2026-12-28T04-28-37-00-00_rules-1100101001110111110001011100000100011010-1959edf28eb6-8c25eb68441a_Tnu2PwwM9ppJQK5G2MUzwD.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0000000000000000000000000000000000000000-e3b0c44298fc-8c25eb68441a_WUhBChPSYTeCiKy23h4uh2.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0000010001101011011001010011101111100010-2d68ffaa1050-8c25eb68441a_idrPsYnXkBAx595bAqGRyr.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0000100011010110110010100111011111000101-92223817bd23-8c25eb68441a_LtdgC2UpKQF9bbUTgqawwj.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0001000110101101100101001110111110001011-5b33c8828b4f-8c25eb68441a_KmebZh87fn7w39tfCoYrof.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0001011100000100011010110110010100111011-4d2d92622e89-8c25eb68441a_F4qC8r8R25XKCwGhW3XNuz.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0001101011011001010011101111100010111000-8bcf29ee52e4-8c25eb68441a_4WVyTAMeraVKJdp9MQfJoX.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0010001101011011001010011101111100010111-2c8a75a67227-8c25eb68441a_6NpRZwJRW78ou4oHBXXmyZ.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0010111000001000110101101100101001110111-fba119589373-8c25eb68441a_5Zv8ZsPNuffPAkawSSU7GE.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0011010110110010100111011111000101110000-ec232189f0a0-8c25eb68441a_4pCcmNacZ32dddRqZ8VCsu.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0011101111100010111000001000110101101100-805bbf698023-8c25eb68441a_VE5i24oSw8ADFHhAiteNPS.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0100011010110110010100111011111000101110-390558861fea-8c25eb68441a_D37PRbWKYEXYFpiEpoknDt.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0100111011111000101110000010001101011011-a84afb5abf8c-8c25eb68441a_QRvB7e46S4EcZgonJ9KjgL.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0101101100101001110111110001011100000100-f22e4e209a93-8c25eb68441a_nVdPkJ93UUrPTvEVytCqVn.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0101110000010001101011011001010011101111-47a557839634-8c25eb68441a_mWb7hadwqkeZZqjVhR33MZ.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0110010100111011111000101110000010001101-8d3aa3f0aad5-8c25eb68441a_XyMS2oRrzX7nPnLStjd8vu.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0110101101100101001110111110001011100000-18c9d063f25e-8c25eb68441a_SsMeikAmBeq2KpLgv7d33Q.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0110110010100111011111000101110000010001-0cd82f141c1a-8c25eb68441a_MRnnEcgesxdsowdNJdpftd.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0111000001000110101101100101001110111110-b94202a6b0ad-8c25eb68441a_YKxXKtr3X6Nocuej9FvBeE.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0111011111000101110000010001101011011001-77a56d44f025-8c25eb68441a_B2pqa4CGSTms4QTgKTChpJ.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-0111110001011100000100011010110110010100-210a4230ba4a-8c25eb68441a_274zn5TbPfxWBWmqrE764n.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1000001000110101101100101001110111110001-9ec5111ad4b9-8c25eb68441a_ZXjsN67b9iMseGUHwdbiau.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1000101110000010001101011011001010011101-d77dd9456224-8c25eb68441a_PMtdfrAGAks78LfRH2Zq8m.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1000110101101100101001110111110001011100-a5c310206117-8c25eb68441a_3ytor84XeEWMjVdYCi6962.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1001110111110001011100000100011010110110-2d26318d326a-8c25eb68441a_3xaC6BiE6EREEsfzB5HNmu.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1010110110010100111011111000101110000010-7ee0b0250b86-8c25eb68441a_eyFmqPftkHmvuxyafzcu7g.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1011001010011101111100010111000001000110-48a8621a10f6-8c25eb68441a_XZFG8VmTAzCBZKobBJLvYd.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1011011001010011101111100010111000001000-6fb79ba3f387-8c25eb68441a_PSW2DKUhk97xQgMbYwaU4L.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1011100000100011010110110010100111011111-6f17a8b87f64-8c25eb68441a_6NFoGFiErdeK4JTYS6B7af.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1011111000101110000010001101011011001010-2ac8f1f7b7e3-8c25eb68441a_GnjW2QpQqgUPw7UHtKjoxy.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1100000100011010110110010100111011111000-33a368ccd4f6-8c25eb68441a_8U7sxSQgSPF62zqSczxykD.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1100010111000001000110101101100101001110-40b54ccbdc63-8c25eb68441a_fAfq3rmvmyP7EJ7euriNnp.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1101011011001010011101111100010111000001-544df1f164a7-8c25eb68441a_Nt3GuGHZKvdRZL6uWo2NPu.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1101100101001110111110001011100000100011-32782bf37349-8c25eb68441a_fdAXmp486efv4zwXWzH9zm.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1101111100010111000001000110101101100101-97ceeb43864d-8c25eb68441a_ZUZtpMEXM8PwcVW3vUrvV8.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1110000010001101011011001010011101111100-e8196cd87cdd-8c25eb68441a_NvgU5SwJ8MwSTCK86dbFLy.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1110001011100000100011010110110010100111-c05141d4d3c2-8c25eb68441a_668CxJ9KhCfcAkkKiLjjpL.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1110111110001011100000100011010110110010-f4cb431c6aca-8c25eb68441a_QiLHg6CcK8ddiN9ogLGnxj.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1111000101110000010001101011011001010011-39daa45a99b3-8c25eb68441a_g5TMKwyrbp2dSJhaEydGGg.eval, results/logs_rules/2026-12-28T04-28-38-00-00_rules-1111100010111000001000110101101100101001-ad0a8a030ea6-8c25eb68441a_NEmK5Nc6Nrzw9VE3DWjuFs.eval, results/logs_rules/eval-set.json, results/logs_rules/logs.json, results/rules.jsonl, results/rules.jsonl.gz, results/rules.log. Manifest: .burhan/eval_1.json
  - named by no frozen file, nor by the command: results/granite4-3b.jsonl, results/granite4-3b.jsonl.gz, results/granite4-3b.log, results/hosted_roomy.jsonl, results/hosted_roomy.jsonl.gz, results/hosted_roomy.log, results/hosted_tight.jsonl, results/hosted_tight.jsonl.gz, results/hosted_tight.log, results/llama3.2-3b.jsonl, and 79 more. Find out what wrote it.

The claim itself is in claim.md. Read it after you have formed your own view of the numbers.
