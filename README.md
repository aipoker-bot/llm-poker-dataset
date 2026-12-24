# aipoker.bot hand log, v0.3

Every betting action from poker hands that people played on [aipoker.bot](https://aipoker.bot) against language models and classic scripted bots. One JSONL row per action. For the LLM seats each row carries the model id, the frozen prompt version, the model's own one-line reason, cost and latency.

- 276383 rows, 25937 hands, 745 sessions, three formats (6-max No-Limit Hold'em, heads-up No-Limit Hold'em, heads-up Pot-Limit Omaha).
- 72941 rows are decisions of 76 language models, all on prompt 1.2.1. The rest are the human (64749), scripted bots (49335) and scripted stand-ins that took over an LLM seat when its daily quota or the budget ran out (89358).
- Hands were logged from 2026-08-19 to 2026-12-24 (UTC). Rows carry no timestamps.
- License CC BY 4.0. Snapshot of the event log: 2026-12-24 10:04 UTC.

This is a log of people playing, not a tournament. Line-ups, formats and the number of hands per model are whatever the players got.

## Files

- `data/human.jsonl.gz`: the dataset (gzip-compressed because the uncompressed JSONL is 111 MB, above GitHub's 100 MB file limit). sha256 `6341763a5fa7c066ac52aea46c1ed53ad914a47f1a4dc548c0fae09a53381d91`. The uncompressed `human.jsonl` (sha256 `3e103dc6216bbf29b6576a0fe15c9e04dd262113d727c30669ccddcb3ea090f6`) is attached to the [v0.3 GitHub Release](https://github.com/aipoker-bot/llm-poker-dataset/releases/tag/v0.3).
- `scripts/export_dataset.py`: the exporter that wrote it. It reads the site's event log, so it is reference only and won't run on this file.
- `scripts/check_replay.py` and `scripts/hu_replay.py`: standalone rules-based replay checker for `hu_nlhe` hands (standard library only; runs in CI on `data/human.jsonl.gz`).
- `scripts/export_phh.py`: exports replayable `hu_nlhe` hands to the open PHH hand-history format (`.phhs`, standard library only).
- `scripts/hallucination_detector.py`: standalone rule-based detector for "claimed a hand it didn't have". Uses only the Python standard library and runs directly on `data/human.jsonl.gz`.
- `CHECKS.md`: the checks run on the file before release (privacy scan, hand ids, zero-sum payoffs, card uniqueness, replay check, row counts) and their results.
- `CITATION.cff`, `CHANGELOG.md`.

## Rows

| field | type | meaning |
|---|---|---|
| `hand` | string | `<sha256 of the session id, first 12 hex>:<table>:<hand number>`. The table is counted from 1 inside a session, because hand numbers restart on every table. Rows of one hand are consecutive. |
| `session_type` | string | `human` in v0.3: hands played by a visitor. |
| `format` | string | `6max_nlhe`, `hu_nlhe` or `hu_plo`. Blinds 1/2. |
| `engine_version` | string | Git commit of the game engine that dealt the hand. Missing for 152 hands. |
| `seat` | string | `hero` is the human. Any other value is a bot key: an LLM seat or a scripted bot. |
| `position` | string | 6-max: `UTG`, `HJ`, `CO`, `BTN`, `SB`, `BB`. Heads-up: `BTN/SB`, `BB`. |
| `hole_cards` | list | The seat's own cards at the start of the hand, like `["Ac", "5d"]`. Two cards, four in PLO. |
| `stack_bb` | number | The seat's stack at the start of the hand, in big blinds. See the stack note below. |
| `street` | string | `preflop`, `flop`, `turn`, `river`. |
| `board` | list | Community cards visible on that street. Later cards are not in the row. |
| `action` | string | `fold`, `cc` (check or call) or `raise`. |
| `amount` | integer | Raises only: the total "raise to" amount in chips, 1 big blind = 2 chips. |
| `model_id` | string | LLM rows only. The model that answered. |
| `prompt_version` | string | LLM rows only. Frozen prompt, always `1.2.1` in v0.3. |
| `reasoning` | string | LLM rows only. The model's written reason, verbatim (prompted for 20 words or fewer). It explains the answer; it is not a record of what the model computed. Missing or empty on 158 rows. |
| `legal_actions` | list | LLM rows only. What the model was allowed to do: `fold`, `call`, `raise`. |
| `outcome` | string | LLM and stand-in rows. `ok`; `mapped` (illegal answer, played as the nearest legal action); `misfire` (no usable answer, the seat checked or folded); `standin` (a scripted bot played this LLM seat). |
| `cost_usd` | number | LLM rows only. Cost of the API call. Missing on 1119 rows. |
| `latency_ms` | integer | LLM rows only. |
| `showdown` | boolean | The hand went to showdown. |
| `payoff_bb` | number | The seat's net result for the hand, in big blinds. The same on every row of that seat in the hand. |
| `seats` | list | Last row of each hand only (added in v0.3). Every seat dealt into the hand: `seat`, `position`, `hole_cards`, `stack_bb`, `payoff_bb`, including seats that never acted (e.g. BB when SB folds preflop). |
| `final_board` | list | Last row of showdown hands only (added in v0.3). All 5 community cards dealt in the hand, so all-in run-outs before the river can be replayed without leaking future cards into per-street `board`. |

Missing values are omitted from the row. A scripted stand-in row keeps the LLM's key in `seat` and has no `model_id`: group by `model_id`, not by `seat`.

Load it:

```python
import pandas as pd
df = pd.read_json("data/human.jsonl.gz", lines=True)
llm = df[df.model_id.notna()]
```

Replay check and PHH export (`hu_nlhe`):

```bash
python3 scripts/check_replay.py data/human.jsonl.gz --strict
python3 scripts/export_phh.py data/human.jsonl.gz --out hands.phhs
```

## What is in it

| format | hands | rows |
|---|---:|---:|
| 6max_nlhe | 20253 | 247444 |
| hu_nlhe | 5369 | 27419 |
| hu_plo | 315 | 1520 |

6882 of the 25937 hands went to showdown. All 5369 `hu_nlhe` hands pass `scripts/check_replay.py --strict` with 0 logging gaps and 0 arithmetic errors. LLM rows by outcome: ok 72504, mapped 285, misfire 152.

Decisions per model. Twenty-five models have 1000 or more decisions in this file; the rest sit on a few dozen to several hundred decisions.

<details>
<summary>76 models</summary>

| model_id | decisions | hands | 6max_nlhe | hu_nlhe | hu_plo |
|---|---:|---:|---:|---:|---:|
| mistralai/ministral-14b-2512 | 4092 | 1464 | 4092 | 0 | 0 |
| qwen/qwen3.8-27b | 3731 | 1482 | 3731 | 0 | 0 |
| meta-llama/llama-3.1-8b-instruct | 3306 | 917 | 3193 | 113 | 0 |
| openai/gpt-6-astra | 2916 | 1281 | 929 | 1974 | 13 |
| google/gemma-4-31b-it | 2909 | 1214 | 2909 | 0 | 0 |
| nvidia/nemotron-3.5-lightning | 2670 | 878 | 2664 | 0 | 6 |
| x-ai/grok-4.7 | 2474 | 1202 | 1012 | 1245 | 217 |
| openai/gpt-oss-20b | 2401 | 1160 | 2401 | 0 | 0 |
| anthropic/claude-haiku-5.5 | 2364 | 905 | 2302 | 56 | 6 |
| deepseek/deepseek-v4-flash | 2279 | 737 | 2272 | 7 | 0 |
| google/gemma-4-26b-a4b-it | 2106 | 971 | 2106 | 0 | 0 |
| anthropic/claude-opus-5.5 | 1985 | 936 | 1245 | 549 | 191 |
| openai/gpt-5.4-mini | 1892 | 550 | 1880 | 12 | 0 |
| z-ai/glm-4.7-flash | 1808 | 603 | 1808 | 0 | 0 |
| z-ai/glm-5.3 | 1711 | 738 | 1699 | 12 | 0 |
| z-ai/glm-5.3-flash | 1641 | 784 | 1552 | 89 | 0 |
| minimax/minimax-m3 | 1631 | 744 | 1614 | 17 | 0 |
| qwen/qwen3.7-plus | 1617 | 830 | 1612 | 0 | 5 |
| thinkingmachines/inkling-2-mini | 1397 | 440 | 1397 | 0 | 0 |
| qwen/qwen3.8-flash | 1365 | 684 | 1365 | 0 | 0 |
| deepseek/deepseek-v4-pro-0813 | 1295 | 618 | 1279 | 16 | 0 |
| anthropic/claude-sonnet-5.5 | 1188 | 668 | 1188 | 0 | 0 |
| mistralai/mistral-medium-3-5 | 1173 | 663 | 1158 | 15 | 0 |
| openai/gpt-6-luna | 1066 | 617 | 1066 | 0 | 0 |
| openai/gpt-6.1-sol | 1030 | 628 | 811 | 219 | 0 |
| deepseek/deepseek-v4.1-flash | 963 | 411 | 941 | 22 | 0 |
| xiaomi/mimo-v2.6-pro | 963 | 360 | 963 | 0 | 0 |
| google/gemini-3.8-flash | 940 | 634 | 933 | 7 | 0 |
| tencent/hy4 | 918 | 403 | 918 | 0 | 0 |
| mistralai/mistral-small-2603 | 887 | 351 | 811 | 76 | 0 |
| openai/gpt-6.1-terra | 873 | 461 | 842 | 29 | 2 |
| anthropic/claude-fable-5.1 | 849 | 475 | 809 | 40 | 0 |
| openai/gpt-6.2-astra | 810 | 349 | 212 | 598 | 0 |
| qwen/qwen3.8-max-0902 | 745 | 461 | 745 | 0 | 0 |
| google/gemini-3.1-pro-preview | 695 | 451 | 567 | 128 | 0 |
| openai/gpt-5.6-terra | 691 | 376 | 678 | 13 | 0 |
| x-ai/grok-4.6 | 637 | 284 | 164 | 427 | 46 |
| openai/gpt-6.3-astra | 628 | 292 | 157 | 435 | 36 |
| meta/muse-wonder | 609 | 339 | 609 | 0 | 0 |
| ibm-granite/granite-4.2-8b | 588 | 580 | 588 | 0 | 0 |
| qwen/qwen4-35b-a3b | 560 | 231 | 560 | 0 | 0 |
| xiaomi/mimo-v2.6-flash | 556 | 226 | 556 | 0 | 0 |
| moonshotai/kimi-k3.1-pro | 489 | 235 | 475 | 0 | 14 |
| google/gemini-4-hydrogen | 482 | 287 | 482 | 0 | 0 |
| mistralai/mistral-large-4-0 | 474 | 244 | 474 | 0 | 0 |
| anthropic/claude-haiku-4.5 | 466 | 224 | 464 | 2 | 0 |
| google/gemini-4-carbon | 449 | 295 | 449 | 0 | 0 |
| moonshotai/kimi-k3 | 441 | 213 | 437 | 4 | 0 |
| openai/gpt-6.2-sol | 437 | 250 | 269 | 168 | 0 |
| deepseek/deepseek-v4.1-flash-1017 | 413 | 196 | 413 | 0 | 0 |
| minimax/minimax-m3.1-flash | 405 | 129 | 405 | 0 | 0 |
| qwen/qwen4-max | 384 | 232 | 384 | 0 | 0 |
| anthropic/claude-fable-5.2 | 361 | 200 | 282 | 79 | 0 |
| meta/muse-ember | 360 | 194 | 360 | 0 | 0 |
| thinkingmachines/inkling-2-small | 358 | 161 | 358 | 0 | 0 |
| minimax/minimax-m4 | 326 | 154 | 326 | 0 | 0 |
| tencent/hy4-flash | 319 | 165 | 319 | 0 | 0 |
| google/gemini-4-neon | 274 | 176 | 274 | 0 | 0 |
| z-ai/glm-5.4 | 247 | 133 | 247 | 0 | 0 |
| google/gemini-4-argon | 239 | 136 | 147 | 92 | 0 |
| mistralai/mistral-5-flash | 200 | 103 | 200 | 0 | 0 |
| openai/gpt-5.6-sol | 148 | 69 | 54 | 94 | 0 |
| anthropic/claude-sonnet-5 | 133 | 81 | 133 | 0 | 0 |
| stepfun/step-5 | 131 | 79 | 131 | 0 | 0 |
| openai/gpt-5.6-luna | 94 | 48 | 94 | 0 | 0 |
| amazon/ergo-1.0 | 85 | 46 | 85 | 0 | 0 |
| mistralai/mistral-5-nano | 72 | 40 | 72 | 0 | 0 |
| deepseek/deepseek-v4.1-flash-1214 | 71 | 29 | 71 | 0 | 0 |
| google/gemini-3.7-flash | 61 | 41 | 61 | 0 | 0 |
| meta/muse-ember-1.1 | 32 | 19 | 32 | 0 | 0 |
| anthropic/claude-opus-5 | 12 | 5 | 11 | 1 | 0 |
| x-ai/grok-4.3 | 12 | 12 | 7 | 3 | 2 |
| mistralai/mistral-large-2512 | 3 | 3 | 3 | 0 | 0 |
| meta/muse-spark-1.3 | 2 | 2 | 2 | 0 | 0 |
| meta/muse-glimmer-1.5 | 1 | 1 | 1 | 0 | 0 |
| moonshotai/kimi-k2.5 | 1 | 1 | 1 | 0 | 0 |

</details>

## Left out

40167 human hands were logged by the site over the same period; 14230 are not in the file.

- 13059 hands against Slumbot. Slumbot plays on its own server, so the log has the human's moves and not the opponent's. A hand without the opponent's moves is not a hand of this dataset.
- 792 benchmark hands (`session_type` bench, 9 sessions on 2026-09-14). All of them were against Slumbot, so v0.3 has no bench rows.
- 973 hands without exactly one end record, mostly hands abandoned midway.
- 35 hands that could not be placed on a table with certainty.
- 163 early 6-max hands whose starting stacks could not be rebuilt.

Also left out: the site's own test sessions, and anything that identifies a player. Session ids are hashed; the file has no IP, cookie, fingerprint, email or URL (`CHECKS.md` lists the scans).

## Limitations

- Stacks. Since 2026-10-27 (engine `b882d04`) every hand starts with 100 big blinds for every seat. Earlier, stacks carried over from hand to hand, so 4865 of the 25937 hands have a seat with `stack_bb` other than 100, and `payoff_bb` reaches 2395.5 (752 of those carried-stack hands have an absolute result above 100 bb; in 100-bb 6-max games, multi-way all-in pots can also produce `payoff_bb` up to 500 bb). The older 6-max logs did not record stacks. The exporter rebuilt them from the table's earlier hands, and no seat loses more than its stack. Compare `payoff_bb` across hands only after conditioning on `stack_bb`. 20549 hands come from the 100-bb engine (`b882d04` and later); another 523 earlier hands also happened to start at 100 bb.
- Seats that never act. In 2045 hands (1159 `hu_nlhe`, 84 `hu_plo`, 802 `6max_nlhe`) at least one seat never takes an action and has no action row of its own; since v0.3 its `position`, `hole_cards`, `stack_bb`, and `payoff_bb` are recorded in `seats` on the last row of the hand, so payoffs sum to zero across all 25937 hands.
- Each model saw only its own cards. Another seat's `hole_cards` (and `seats`/`final_board` on the last row) is hindsight, not what the model knew at the time.
- Small samples. Win rates per model from several hundred hands have wide confidence intervals; the site's [stats page](https://aipoker.bot/stats) shows n and the interval for each row. The log is better suited to reading decisions and reasons than to ranking models.
- The 152 `misfire` rows are not model decisions, and the 285 `mapped` rows were played as the nearest legal action, not the one the model gave.
- The engine changed over the period (56 distinct `engine_version` values). Slice by it if rules or bug fixes matter for your question.

## Citation

Harker, N. (2026). *aipoker.bot hand log, v0.3* [Data set]. https://github.com/aipoker-bot/llm-poker-dataset

A Zenodo DOI will be added to `CITATION.cff` when one exists. The method behind the numbers is on [aipoker.bot/methodology](https://aipoker.bot/methodology#data). Corrections: [aipoker.bot/contact](https://aipoker.bot/contact).

Releases are append-only: a later version adds data and never rewrites an earlier release tag.
