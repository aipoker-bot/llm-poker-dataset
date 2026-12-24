# Changelog

Append-only. Newest release on top.

## v0.3

- Updated dataset to `data/human.jsonl.gz` (compressed in git because the uncompressed JSONL is 111 MB, above GitHub's 100 MB limit; uncompressed `human.jsonl` is attached to the GitHub Release): 276383 rows, 25937 hands played by visitors across 76 language models, 2026-08-19 to 2026-12-24 (event-log snapshot 2026-12-24 10:04 UTC; adds 14032 hands and 158177 rows on the 100-bb engine since v0.2).
- Added `seats` (all dealt seats' position, hole cards, starting stack, and payoff) and `final_board` (full 5-card board on showdown hands) to the last row of each hand, closing both replay gaps reported in #1 retroactively across all hands.
- Merged #2 (`scripts/hu_replay.py`, `scripts/check_replay.py`, `scripts/export_phh.py`, CI workflow) and updated all scripts to read `.jsonl.gz` and use `seats`/`final_board`: 5369 of 5369 `hu_nlhe` hands pass `--strict` replay and export cleanly to PHH.

## v0.2

- Updated `data/human.jsonl`: 118206 rows, 11905 hands played by visitors across 53 language models, 2026-08-19 to 2026-11-25 (event-log snapshot 2026-11-25 17:21 UTC; adds 6507 hands and 61141 rows on the 100-bb engine since v0.1).
- Added `scripts/hallucination_detector.py` so made-hand claim checks can be reproduced directly on `data/human.jsonl`.

## v0.1

- Added `data/human.jsonl`: 57065 rows, 5398 hands played by visitors, 2026-08-19 to 2026-10-27 (event-log snapshot 2026-10-27 15:51 UTC).
- Left out hands against Slumbot and all benchmark hands (opponent moves are not logged).
