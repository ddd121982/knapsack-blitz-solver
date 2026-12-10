# 0/1 Knapsack Blitz — exact solver, Python 3.13 standard library only.
# Revised in this session: header clarified, solver dispatch kept exact.
#
# Input (stdin): T test cases. For each case a line "N W", then N lines
# "weight value". Output: one line per case, the maximum total value
# with total weight <= W. Every answer is the exact optimal integer;
# no heuristics or approximations are used.
#
# Method is chosen per case so the exact answer is also fast:
#   * N <= 34: meet-in-the-middle (split, enumerate, prune, binary search).
#   * small capacity: classic 1-D DP over weight.
#   * small total value: DP over value (min weight for each value).
#   * otherwise: sparse DP over (weight, value) states with dominance
#     pruning — exact, and fast when the Pareto frontier stays small.
# Zero-weight items with positive value are always taken.

import sys
from bisect import bisect_right


def solve_mitm(items, W):
    n = len(items)
    half = n // 2
    left, right = items[:half], items[half:]

    def enum(part):
        states = [(0, 0)]
        for w, v in part:
            states += [(w + sw, v + sv) for sw, sv in states
                       if w + sw <= W]
        states.sort()
        pruned, best = [], -1
        for w, v in states:
            if v > best:
                pruned.append((w, v))
                best = v
        return pruned

    L, R = enum(left), enum(right)
    r_weights = [w for w, _ in R]
    r_values = [v for _, v in R]
    best = 0
    for w, v in L:
        i = bisect_right(r_weights, W - w) - 1
        if i >= 0:
            best = max(best, v + r_values[i])
    return best


def solve_weight_dp(items, W):
    dp = [-1] * (W + 1)
    dp[0] = 0
    for w, v in items:
        for cap in range(W, w - 1, -1):
            prev = dp[cap - w]
            if prev >= 0 and prev + v > dp[cap]:
                dp[cap] = prev + v
    return max(dp)


def solve_value_dp(items, total_v, W):
    INF = float("inf")
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(total_v, v - 1, -1):
            prev = dp[val - v]
            if prev + w < dp[val]:
                dp[val] = prev + w
    return max(v for v, w in enumerate(dp) if w <= W)


def solve_sparse_dp(items, W):
    # states: sorted list of (weight, value), strictly increasing value,
    # no state dominated by another (lower weight and >= value).
    states = [(0, 0)]
    for w, v in items:
        merged = []
        i = j = 0
        added = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        # merge two sorted-by-weight lists, then prune dominated states
        a, b = states, added
        merged = []
        i = j = 0
        while i < len(a) or j < len(b):
            if j >= len(b) or (i < len(a) and a[i][0] <= b[j][0]):
                merged.append(a[i])
                i += 1
            else:
                merged.append(b[j])
                j += 1
        pruned, best = [], -1
        for sw, sv in merged:
            if sv > best:
                pruned.append((sw, sv))
                best = sv
        states = pruned
    return states[-1][1] if states else 0


def solve_one(items, W):
    free = 0
    usable = []
    for w, v in items:
        if w <= 0:
            if v > 0:
                free += v
        elif w <= W:
            usable.append((w, v))
    if not usable:
        return free
    n = len(usable)
    if n <= 34:
        return free + solve_mitm(usable, W)
    total_v = sum(v for _, v in usable)
    if W <= 50000 and n * W <= 20_000_000:
        return free + solve_weight_dp(usable, W)
    if total_v <= 50000 and n * total_v <= 20_000_000:
        return free + solve_value_dp(usable, total_v, W)
    return free + solve_sparse_dp(usable, W)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t, idx = data[0], 1
    out = []
    for _ in range(t):
        if idx + 1 >= len(data):
            break
        n, w = data[idx], data[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            if idx + 1 >= len(data):
                break
            items.append((data[idx], data[idx + 1]))
            idx += 2
        out.append(str(solve_one(items, w)))
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
