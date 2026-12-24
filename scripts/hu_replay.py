"""Rules replay of heads-up NLHE hands in human.jsonl(.gz) (standard library only).

Shared by scripts/check_replay.py (CI report) and scripts/export_phh.py (PHH export).
The log is never modified: every hand gets a status and, when complete, a replayed hand.

Conventions (taken from the data):
- one row per decision; `position` is "BTN/SB" or "BB";
- chips: 1 bb = 2 chips, so SB posts 1 and BB posts 2; `amount` on a raise is the total
  bet on the current street ("raise to"), in chips;
- `stack_bb` is the starting stack, `payoff_bb` the net result of the hand for that seat.

Statuses:
- ok                     the hand replays and payoffs match the pot;
- missing_seat_row       a seat never acted (e.g. SB folds first): its hole cards and stack
                         are not in the log, so the hand can't be rebuilt;
- incomplete_board       showdown hand whose recorded board has fewer than 5 cards
                         (run-out after an all-in is not logged);
- payoffs_not_zero_sum   payoff_bb of both seats doesn't add up to 0;
- payoff_mismatch        replayed pot/uncalled bet doesn't match payoff_bb;
- over_stack             a seat puts in more chips than its starting stack;
- unknown_action         action other than fold / cc / raise.
"""
import gzip
import json
from collections import OrderedDict

BTN, BB = 1, 0  # seat index used here: 0 = BB, 1 = BTN/SB


def _open_jsonl(path):
    return gzip.open(path, "rt", encoding="utf-8") if str(path).endswith(".gz") else open(path, encoding="utf-8")


def load_hu_hands(path):
    """hand id -> list of rows, for format == hu_nlhe, in file order."""
    hands = OrderedDict()
    with _open_jsonl(path) as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("format") == "hu_nlhe":
                hands.setdefault(row["hand"], []).append(row)
    return hands


def _seat(row):
    return BTN if row["position"].startswith("BTN") else BB


def replay(rows):
    """Return (status, hand). `hand` is a dict only when status == "ok"."""
    first = {}
    for r in rows:
        first.setdefault(_seat(r), r)
    for r in reversed(rows):
        if r.get("seats"):
            for srec in r["seats"]:
                if srec.get("position"):
                    first.setdefault(_seat(srec), srec)
            break
    if len(first) < 2:
        return "missing_seat_row", None
    if any(r.get("stack_bb") is None or r.get("hole_cards") is None or r.get("payoff_bb") is None for r in first.values()):
        return "missing_seat_row", None
    stack = {s: int(round(r["stack_bb"] * 2)) for s, r in first.items()}
    cards = {s: list(r["hole_cards"]) for s, r in first.items()}
    net = {s: int(round(r["payoff_bb"] * 2)) for s, r in first.items()}
    if sum(net.values()) != 0:
        return "payoffs_not_zero_sum", None
    showdown = bool(rows[0].get("showdown"))
    boards = [r["board"] for r in rows] + [r["final_board"] for r in rows if r.get("final_board")]
    board = max(boards, key=len)
    if showdown and len(board) < 5:
        return "incomplete_board", None

    actions = []          # (street, seat, kind, to) with kind in fold/check/call/bet/raise
    total = {BB: 2, BTN: 1}
    street_in = {BB: 2, BTN: 1}
    top, street = 2, "preflop"
    for r in rows:
        s = _seat(r)
        if r["street"] != street:
            street = r["street"]
            street_in = {BB: 0, BTN: 0}
            top = 0
        a = r["action"]
        if a == "fold":
            actions.append((street, s, "fold", None))
        elif a == "cc":
            if top > street_in[s]:
                to = min(top, street_in[s] + stack[s] - total[s])
                total[s] += to - street_in[s]
                street_in[s] = to
                actions.append((street, s, "call", to))
            else:
                actions.append((street, s, "check", None))
        elif a == "raise":
            to = int(r["amount"])
            if to <= street_in[s]:
                return "unknown_action", None
            total[s] += to - street_in[s]
            street_in[s] = to
            actions.append((street, s, "bet" if top == 0 else "raise", to))
            top = to
        else:
            return "unknown_action", None
        if total[s] > stack[s]:
            return "over_stack", None

    uncalled = None
    if total[BB] != total[BTN]:
        hi = BB if total[BB] > total[BTN] else BTN
        uncalled = (hi, abs(total[BB] - total[BTN]))
        total[hi] -= uncalled[1]
    pot = total[BB] + total[BTN]
    collected = {s: net[s] + total[s] for s in (BB, BTN)}
    if any(c < 0 for c in collected.values()) or sum(collected.values()) != pot:
        return "payoff_mismatch", None
    return "ok", dict(stack=stack, cards=cards, board=board, actions=actions, showdown=showdown,
                      collected=collected, uncalled=uncalled, net=net)
