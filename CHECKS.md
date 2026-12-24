# Checks on v0.3

Result: all checks passed, no failures.

The checks ran on `data/human.jsonl.gz` (sha256 `6341763a5fa7c066ac52aea46c1ed53ad914a47f1a4dc548c0fae09a53381d91`; uncompressed `human.jsonl` sha256 `3e103dc6216bbf29b6576a0fe15c9e04dd262113d727c30669ccddcb3ea090f6`) before release. The file is the output of `scripts/export_dataset.py` on engine commit `35a67fa`: Slumbot hands left out, `position`, `hole_cards` and `stack_bb` on every row, 100 bb stacks at the start of every hand since `b882d04`, plus `seats` (all dealt seats) and `final_board` (full 5-card showdown board) on the last row of each hand. The site logged 40167 non-internal human hands over the period; 25937 are in the file and 14230 were dropped by the exporter (see "Left out" in the README).

| check | result | detail |
|---|---|---|
| row keys | OK | key set: action, amount, board, cost_usd, engine_version, final_board, format, hand, hole_cards, latency_ms, legal_actions, model_id, outcome, payoff_bb, position, prompt_version, reasoning, seat, seats, session_type, showdown, stack_bb, street |
| every line is valid JSON | OK | 276383 rows, 0 broken |
| `session_type` is `human` | OK | other values: 0 |
| value scan: ipv4 | OK | matches: 0 |
| value scan: ipv6 | OK | matches: 0 |
| value scan: email | OK | matches: 0 |
| value scan: url | OK | matches: 0 |
| value scan: uuid | OK | matches: 0 |
| value scan: long hex string | OK | matches: 0 |
| value scan: cookie word | OK | matches: 0 |
| value scan: forbidden host | OK | matches: 0 |
| `hand` = `<sha256 of session[:12]>:<table>:<number>` | OK | violations: 0 |
| hand id is unique, rows of one hand are consecutive | OK | 25937 hands, 25937 blocks |
| one known `format` per hand | OK | violations: 0; 6max_nlhe 20253, hu_nlhe 5369, hu_plo 315 |
| one `engine_version` per hand | OK | violations: 0; hands without a value: 152 |
| seats in a hand do not exceed the table size | OK | violations: 0 |
| heads-up hand that reaches the flop has rows for both seats | OK | hands with only the human's rows: 0 |
| streets of a hand are in order | OK | violations: 0 |
| `board` is not longer than the street (no future cards leak) | OK | violations: 0; shorter than the street: 0 |
| `action` is one of fold, cc, raise | OK | fold 89352, raise 72218, cc 114813 |
| every raise has `amount` | OK | missing: 0 of 72218 |
| every row has `payoff_bb` | OK | missing: 0 of 276383; hero rows 64749, all with payoff |
| `payoff_bb` is the same on every row of a seat in a hand | OK | violations: 0 |
| payoffs sum to zero across all hands (using `seats` on last row) | OK | 25937 of 25937 hands sum to zero (23892 from acting rows alone) |
| every row has `position`, `hole_cards`, `stack_bb` | OK | rows without a value: 0 of 276383 |
| `seats` present on last row of every hand (absent on earlier rows) | OK | 25937 of 25937 hands; wrong seat count: 0; non-last rows: 0 |
| `final_board` present on last row of every showdown hand (5 valid cards, matches `board` prefix) | OK | 6882 of 6882 showdown hands; non-showdown or non-last rows: 0; mismatches: 0 |
| `position` is valid for the format, one per seat, not repeated between seats | OK | violations: 0 |
| `hole_cards`: 2 cards (4 in PLO), valid card format, same on every row of a seat | OK | wrong format or length: 0; changing within a hand: 0 |
| cards in a hand are unique (all seats' `hole_cards` plus `final_board`/`board`) | OK | hands with a repeated card: 0 |
| `stack_bb` is the same on every row of a seat in a hand | OK | violations: 0 |
| `stack_bb` > 0 and no seat loses more than its stack | OK | violations: 0 |
| hands on or after engine `b882d04` (stack reset): `stack_bb` = 100 for every seat | OK | 20549 hands, violations: 0 |
| exported + dropped = non-internal human hands logged | OK | 25937 + 14230 = 40167 against 40167; hands in the file without recorded actions: 0 |
| `prompt_version` is set on LLM rows | OK | missing: 0 of 72941 |
| `prompt_version` >= 1.1.0 | OK | older: 0; versions: 1.2.1 = 72941 |
| no benchmark rows in the file | OK | benchmark rows: 0; all 792 benchmark hands are Slumbot (opponent moves not logged) |
| `scripts/check_replay.py data/human.jsonl.gz --strict` | OK | 5369 of 5369 `hu_nlhe` hands ok; 0 `missing_seat_row`, 0 `incomplete_board`, 0 arithmetic errors |
| `scripts/export_phh.py data/human.jsonl.gz` + `pokerkit.HandHistory.loads_all` | OK | 5369 exported, 0 skipped; 5369 of 5369 parse and replay cleanly in PokerKit with 0 `finishing_stacks` mismatches |
| `scripts/hallucination_detector.py data/human.jsonl.gz` | OK | 72789 answered LLM decisions scanned, 644 flagged (0.88%) |

Info, not a pass/fail check: in 4865 of 25937 hands some seat has `stack_bb` other than 100 (before `b882d04` stacks carried over between hands; the 6-max stacks were rebuilt from the table's earlier hands). The largest absolute `payoff_bb` is 2395.5 (752 carried-stack hands exceed 100 bb; 5702 multi-way 100-bb 6-max pots also exceed 100 bb, up to 500.0 bb).

Rows without `model_id`: 203442 = hero 64749 (the human), script 49335 (built-in bots), standin 89358 (a scripted bot played an LLM seat).
