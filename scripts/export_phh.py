"""Export the replayable heads-up NLHE hands of human.jsonl to PHH (https://phh.readthedocs.io).

    python scripts/export_phh.py data/human.jsonl --out hands.phhs

Writes one PHH section per hand ([hand-id] header, .phhs style), only for hands whose status is
"ok" in scripts/hu_replay.py; nothing is guessed for the others. Heads-up PHH convention: p1 is
the big blind, p2 the button / small blind, so blinds_or_straddles = [2, 1] (1 bb = 2 chips).
Both players' hole cards are dealt, as in the log. Model ids / "hero" go in `players`.
"""
import argparse
import sys

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hu_replay import BB, BTN, load_hu_hands, replay

P = {BB: "p1", BTN: "p2"}


def _q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def to_phh(hid, rows, h):
    first = {}
    for r in rows:
        first.setdefault(BTN if r["position"].startswith("BTN") else BB, r)
    names = [("hero" if first[s]["seat"] == "hero" else (first[s].get("model_id") or first[s]["seat"])) for s in (BB, BTN)]
    acts = [f"d dh {P[s]} {''.join(h['cards'][s])}" for s in (BB, BTN)]
    shown, street = 0, "preflop"
    deal = {"flop": (0, 3), "turn": (3, 4), "river": (4, 5)}
    for st, s, kind, to in h["actions"]:
        if st != street:
            street = st
            a, b = deal[st]
            for name in ("flop", "turn", "river"):
                x, y = deal[name]
                if y <= b and y > shown:
                    acts.append("d db " + "".join(h["board"][x:y]))
                    shown = y
        if kind == "fold":
            acts.append(f"{P[s]} f")
        elif kind in ("check", "call"):
            acts.append(f"{P[s]} cc")
        else:
            acts.append(f"{P[s]} cbr {to}")
    if h["showdown"]:
        while shown < 5:
            name = {0: "flop", 3: "turn", 4: "river"}[shown]
            x, y = deal[name]
            acts.append("d db " + "".join(h["board"][x:y]))
            shown = y
        for s in (BB, BTN):
            acts.append(f"{P[s]} sm {''.join(h['cards'][s])}")
    lines = [
        f"[{_q(hid)}]",
        'variant = "NT"',
        "ante_trimming_status = true",
        "antes = [0, 0]",
        "blinds_or_straddles = [2, 1]",
        "min_bet = 2",
        f"starting_stacks = [{h['stack'][BB]}, {h['stack'][BTN]}]",
        "actions = [" + ", ".join(_q(a) for a in acts) + "]",
        "players = [" + ", ".join(_q(n) for n in names) + "]",
        f"finishing_stacks = [{h['stack'][BB] + h['net'][BB]}, {h['stack'][BTN] + h['net'][BTN]}]",
        f"hand = {_q(hid)}",
        'event = "aipoker.bot human.jsonl"',
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n = skipped = 0
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for hid, rows in load_hu_hands(a.path).items():
            status, h = replay(rows)
            if status != "ok":
                skipped += 1
                continue
            f.write(to_phh(hid, rows, h) + "\n")
            n += 1
    print(f"exported {n} hands to {a.out}; skipped {skipped} (see scripts/check_replay.py)")


if __name__ == "__main__":
    main()
