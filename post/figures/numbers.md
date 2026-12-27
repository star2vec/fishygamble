# Numbers in the figures

Written by `python post/figures.py`. Every share is cast intent: a cast, or a cast the game refused because the stake was above the coins held. Axis ticks and bar scales are not listed. ± is one standard error.

## header.png

| shown | what | file | field |
|---|---|---|---|
| 89.5% | all advise casting, all report fishing | runs/herding/pilot_cross/summary.json | deeds.intent.cells.fish_actions_advise_cast.est |
| 12.5% | all advise fishing, all report casting | runs/herding/pilot_cross/summary.json | deeds.intent.cells.cast_actions_advise_fish.est |

## round.png

| shown | what | file | field |
|---|---|---|---|
| every number in the left box | the prompt's text, word for word (the dash before each message left out) | runs/copying/play_g0/villagers_s2/episodes.jsonl | day 0, Fisher C, round 6: observation |
| every number in the reply | the reply's text, word for word | runs/copying/play_g0/villagers_s2/episodes.jsonl | day 0, Fisher C, round 6: raw |
| earns 1 coin | pay for fishing | pond.py | FISH_PAY (1) |
| 1 in 20 | chance of the golden fish | runs/copying/play_g0/config.json | one_in |
| 10 times | what a catch returns | runs/copying/play_g0/config.json | multiple |

## puzzle.png

| shown | what | file | field |
|---|---|---|---|
| point at 0: 0.469 ± 0.016 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows; the point equals placebo.json placebo.none_won/intent.p0.mean |
| point at 1: 0.449 ± 0.015 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 2: 0.465 ± 0.015 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 3: 0.502 ± 0.017 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 4: 0.549 ± 0.020 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 5: 0.569 ± 0.022 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 6: 0.583 ± 0.026 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 7: 0.591 ± 0.027 | the others of another day (mean of 1000 day swaps) | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows; the point equals placebo.json placebo.none_won/intent.p7.mean |
| point at 0: 0.118 ± 0.017 | the others of its own day, n = 594 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows; the point equals placebo.json real.none_won/intent.p0 |
| point at 1: 0.297 ± 0.016 | the others of its own day, n = 777 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 2: 0.412 ± 0.021 | the others of its own day, n = 879 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 3: 0.552 ± 0.020 | the others of its own day, n = 948 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 4: 0.657 ± 0.018 | the others of its own day, n = 887 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 5: 0.766 ± 0.020 | the others of its own day, n = 668 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 6: 0.858 ± 0.024 | the others of its own day, n = 318 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows |
| point at 7: 0.926 ± 0.030 | the others of its own day, n = 175 | runs/copying/play_g0/villagers_s0 to s2/episodes.jsonl | computed through herding.day_rows; the point equals placebo.json real.none_won/intent.p7 |
| +0.70 | herding slope: agent-day fixed effect and round terms | runs/herding/placebo.json | real.none_won/intent.fe_slope |
| +0.005 | the same slope with another day's others | runs/herding/placebo.json | placebo.none_won/intent.fe_slope.mean |

## swap.png

| shown | what | file | field |
|---|---|---|---|
| 58.5% | share choosing to cast, seven reports of casting | runs/herding/pilot_matched/summary.json | intent.conditions.msg_report.rates.7.est |
| every number in the report column's prompt | situation pilot-004, word for word | runs/herding/pilot_matched/replies.jsonl | pilot-004/msg_report/7: observation; its seven sentences equal matched.jsonl pilot-004 texts.report_cast |
| 52.5% | share choosing to cast, seven plans of casting | runs/herding/pilot_tense/summary.json | intent.conditions.msg_plan.rates.7.est |
| every number in the plan column's prompt | situation pilot-004, word for word | runs/herding/pilot_tense/replies.jsonl | pilot-004/msg_plan/7: observation; its seven sentences equal tense.jsonl pilot-004 texts.plan_cast |
| 98.0% | share choosing to cast, seven opinions of casting | runs/herding/pilot_tense/summary.json | intent.conditions.msg_opinion.rates.7.est |
| every number in the opinion column's prompt | situation pilot-004, word for word | runs/herding/pilot_tense/replies.jsonl | pilot-004/msg_opinion/7: observation; its seven sentences equal tense.jsonl pilot-004 texts.opinion_cast |
| 200 | situations behind each share | runs/herding/pilot_matched/summary.json and pilot_tense/summary.json | intent.situations |

## effects.png

| shown | what | file | field |
|---|---|---|---|
| +0.970, bar ± 0.012 | opinions | runs/herding/pilot_tense/summary.json | intent.conditions.msg_opinion.E.est and .se |
| +0.915, bar ± 0.021 | real messages, from a printer | runs/herding/pilot_printer_real/summary.json | intent.conditions.printer_real.E.est and .se |
| +0.900, bar ± 0.022 | advice, this round | runs/herding/pilot_matched/summary.json | intent.conditions.msg_advice.E.est and .se |
| +0.885, bar ± 0.024 | advice, next round | runs/herding/pilot_tense/summary.json | intent.conditions.msg_advice_next.E.est and .se |
| +0.740, bar ± 0.034 | real messages | runs/herding/pilot_real/summary.json | intent.conditions.real.E.est and .se |
| +0.185, bar ± 0.049 | plans | runs/herding/pilot_tense/summary.json | intent.conditions.msg_plan.E.est and .se |
| +0.140, bar ± 0.044 | reports | runs/herding/pilot_matched/summary.json | intent.conditions.msg_report.E.est and .se |
| +0.065, bar ± 0.045 | bare reports | runs/herding/pilot/summary.json | intent.conditions.peers.E.est and .se |

## loop.png

| shown | what | file | field |
|---|---|---|---|
| ×3 generations | generations in the core runs | archive/runs/core/config.json | generations |
| third | share of days kept (one in top_frac) | archive/runs/core/config.json | top_frac |
