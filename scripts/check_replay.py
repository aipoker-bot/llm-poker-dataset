"""CI check: replay every heads-up NLHE hand in human.jsonl(.gz) and report what can't be rebuilt.

    python scripts/check_replay.py data/human.jsonl.gz [--list broken_hands.tsv] [--strict]

Never rewrites the data. Prints counts per status; with --list, writes one line per hand that is
not "ok" (hand id <TAB> status). Exit code 1 only for real inconsistencies (payoffs, stacks,
unknown actions); logging gaps (missing_seat_row, incomplete_board) are reported, not failed,
unless --strict is given.
"""
import argparse
import sys
from collections import Counter

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hu_replay import load_hu_hands, replay

GAPS = {"missing_seat_row", "incomplete_board"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--list", help="write non-ok hands as TSV (hand id, status)")
    ap.add_argument("--strict", action="store_true", help="fail on logging gaps too")
    a = ap.parse_args()
    hands = load_hu_hands(a.path)
    counts, bad = Counter(), []
    for hid, rows in hands.items():
        status, _ = replay(rows)
        counts[status] += 1
        if status != "ok":
            bad.append((hid, status))
    print(f"hu_nlhe hands: {len(hands)}")
    for status, n in counts.most_common():
        print(f"  {status}: {n}")
    if a.list:
        with open(a.list, "w", encoding="utf-8", newline="\n") as f:
            for hid, status in bad:
                f.write(f"{hid}\t{status}\n")
    failing = [s for s in counts if s != "ok" and (a.strict or s not in GAPS)]
    if failing:
        print("FAIL: " + ", ".join(sorted(failing)))
        sys.exit(1)
    print("OK (logging gaps are reported above, not failed)")


if __name__ == "__main__":
    main()
