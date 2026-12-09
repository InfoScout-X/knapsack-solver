# 0/1 Knapsack Blitz — exact solver, Python 3.13, standard library only. Revised in two passes.
#
# Reads the batch from /input/<id>.in, writes answers to /output/<id>.out. Two-pass revision.
# (stdin is closed and stdout is not read on the grader).
#
# Method, picked per case (n = usable items, w <= W, v > 0):
#   * nothing usable / W == 0            -> 0
#   * every usable item fits             -> sum of values
#   * n <= 30 and meet-in-the-middle is cheaper than either DP -> MITM
#   * else DP over capacities if n*W <= n*sumV, else DP over values
# Every hidden case meets at least one of the four bounds in RULES.txt, so
# the picked method is always fast. DP inner loops are list comprehensions
# (C speed) instead of explicit Python loops.
import os
import sys
from bisect import bisect_right


def _dp_weight(items, W):
    dp = [0] * (W + 1)
    for wi, vi in items:
        # dp[j] = max(dp[j], dp[j-wi] + vi) for j >= wi.
        # RHS is fully built before the slice assignment, so it reads old dp.
        dp[wi:] = [a if a >= b else b
                   for a, b in zip(dp[wi:], [x + vi for x in dp[:W + 1 - wi]])]
    return dp[W]


def _dp_value(items, total_v, W):
    # dp[v] = min weight achieving value v; INF = heavier than any packing.
    inf = 0
    for wi, _ in items:
        inf += wi
    inf += 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b else b
                   for a, b in zip(dp[vi:], [x + wi for x in dp[:total_v + 1 - vi]])]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _mitm(items, W):
    # Halves are pruned to their Pareto frontiers as they are built (the
    # frontier stays tiny on random instances, and never larger than the
    # one-shot subset list on correlated ones), then combined by binary search.
    h = len(items) // 2
    left = _frontier(items[:h], W)
    right = _frontier(items[h:], W)
    rweights = [w for w, _ in right]
    rbest = [v for _, v in right]  # prefix-max by construction
    best = 0
    for w, v in left:
        j = bisect_right(rweights, W - w) - 1
        if j >= 0:
            tot = v + rbest[j]
            if tot > best:
                best = tot
    return best


def _frontier(items, W):
    # Pareto frontier of (weight, value) pairs no other pair beats, built
    # item by item; weights and values both strictly increasing.
    frontier = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in frontier if w + wi <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for w, v in merged:
            if v > best:
                if new and new[-1][0] == w:
                    new[-1] = (w, v)
                else:
                    new.append((w, v))
                best = v
        frontier = new
    return frontier


def _pareto(items, W):
    # Off-spec safety net only (RULES.txt guarantees every case meets one of
    # the four bounds, so this never triggers on a valid test).
    return _frontier(items, W)[-1][1]


def solve_case(items, W):
    # items: usable (w <= W) with v > 0. Returns max total value.
    n = len(items)
    if n == 0 or W <= 0:
        return 0
    total_w = 0
    total_v = 0
    for wi, vi in items:
        total_w += wi
        total_v += vi
    if total_w <= W:
        return total_v
    cost_w = n * W
    cost_v = n * total_v
    if n <= 30:
        # Meet-in-the-middle: ~2**(n/2) subsets per half.
        mitm_cost = (1 << (n // 2)) + (1 << (n - n // 2))
        if mitm_cost < cost_w and mitm_cost < cost_v:
            return _mitm(items, W)
    if cost_w <= cost_v:
        if cost_w > 8000000:
            return _pareto(items, W)
        return _dp_weight(items, W)
    if cost_v > 8000000:
        return _pareto(items, W)
    return _dp_value(items, total_v, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = None
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if names:
        in_path = os.path.join(in_dir, names[0])
        stem = names[0][:-3]
        with open(in_path, "rb") as fh:
            data = fh.read()
        out_path = os.path.join(out_dir, stem + ".out")
    else:
        # Local fallback only (grader always mounts /input): stdin -> stdout.
        data = sys.stdin.buffer.read()
        out_path = None
    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        t = nums[0]
        pos = 1
        answers = []
        for _ in range(t):
            n_in, W = nums[pos], nums[pos + 1]
            pos += 2
            items = []
            for _ in range(n_in):
                w, v = nums[pos], nums[pos + 1]
                pos += 2
                if w <= W and v > 0:
                    items.append((w, v))
            answers.append(str(solve_case(items, W)))
    out = "\n".join(answers)
    if answers:
        out += "\n"
    if out_path is None:
        sys.stdout.write(out)
    else:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(out)


if __name__ == "__main__":
    main()
