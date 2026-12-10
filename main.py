# 0/1 Knapsack Blitz — exact solver, Python 3.13, standard library only.
#
# IMPORTANT: this bounty grades on files, not stdin/stdout. Each run
# mounts one input file /input/<id>.in and expects the answers in
# /output/<id>.out; stdin is closed and stdout is not read. So the
# program reads /input/<id>.in when /input exists, and only falls
# back to stdin/stdout for local testing.
#
# Input: T test cases. Each case starts with "N W", then N lines
# "weight value". Output: one line per case, the maximum total value
# with total weight at most W. Every answer is the exact optimum.
#
# Which exact method runs depends on the case, so it stays fast:
#   * every usable item fits (total usable weight <= W): answer is
#     the sum of their values — no DP needed.
#   * N <= 34: meet in the middle — split, enumerate, prune, binary search.
#   * small capacity (n * W <= 2,000,000): classic 1-D DP over weight.
#   * small total value (n * total value <= 2,000,000): DP over value,
#     tracking minimum weight per value.
#   * otherwise: sparse DP over (weight, value) states, pruning dominated
#     states — exact, and fast while the Pareto frontier stays small.
# Weights are >= 1, values >= 0, so zero-weight items do not occur;
# items heavier than W are never usable.

import os
import sys
from bisect import bisect_right

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def solve_mitm(items, cap):
    """Exact meet-in-the-middle for up to 34 items."""
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def enumerate_half(part):
        states = [(0, 0)]
        for w, v in part:
            states += [(w + sw, v + sv) for sw, sv in states
                       if w + sw <= cap]
        states.sort()
        kept, best_value = [], -1
        for w, v in states:
            if v > best_value:
                kept.append((w, v))
                best_value = v
        return kept

    left_states = enumerate_half(left)
    right_states = enumerate_half(right)
    right_weights = [w for w, _ in right_states]
    right_values = [v for _, v in right_states]
    best = 0
    for w, v in left_states:
        j = bisect_right(right_weights, cap - w) - 1
        if j >= 0:
            best = max(best, v + right_values[j])
    return best


def solve_weight_dp(items, cap):
    """Classic DP: dp[c] = best value with capacity exactly c."""
    dp = [-1] * (cap + 1)
    dp[0] = 0
    for w, v in items:
        for c in range(cap, w - 1, -1):
            prev = dp[c - w]
            if prev >= 0 and prev + v > dp[c]:
                dp[c] = prev + v
    return max(dp)


def solve_value_dp(items, total_value, cap):
    """DP over value: dp[v] = minimum weight to reach value v."""
    big = float("inf")
    dp = [big] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(total_value, v - 1, -1):
            prev = dp[val - v]
            if prev + w < dp[val]:
                dp[val] = prev + w
    return max(v for v, w in enumerate(dp) if w <= cap)


def solve_sparse_dp(items, cap):
    """Sparse DP over Pareto-optimal (weight, value) states."""
    states = [(0, 0)]
    for w, v in items:
        added = [(sw + w, sv + v) for sw, sv in states if sw + w <= cap]
        merged = []
        i = j = 0
        while i < len(states) or j < len(added):
            if j >= len(added) or (i < len(states) and states[i][0] <= added[j][0]):
                merged.append(states[i])
                i += 1
            else:
                merged.append(added[j])
                j += 1
        pruned, best_value = [], -1
        for sw, sv in merged:
            if sv > best_value:
                pruned.append((sw, sv))
                best_value = sv
        states = pruned
    return states[-1][1] if states else 0


def solve_one(items, cap):
    """Pick the exact method for this case and solve it."""
    usable = [(w, v) for w, v in items if w <= cap]
    if not usable:
        return 0
    total_weight = sum(w for w, _ in usable)
    total_value = sum(v for _, v in usable)
    if total_weight <= cap:
        return total_value
    n = len(usable)
    if n <= 34:
        return solve_mitm(usable, cap)
    if n * cap <= 2_000_000:
        return solve_weight_dp(usable, cap)
    if n * total_value <= 2_000_000:
        return solve_value_dp(usable, total_value, cap)
    return solve_sparse_dp(usable, cap)


def solve_numbers(numbers):
    if not numbers:
        return []
    t, idx = numbers[0], 1
    out = []
    for _ in range(t):
        if idx + 1 >= len(numbers):
            break
        n, cap = numbers[idx], numbers[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            if idx + 1 >= len(numbers):
                break
            items.append((numbers[idx], numbers[idx + 1]))
            idx += 2
        out.append(str(solve_one(items, cap)))
    return out


def main():
    if os.path.isdir(INPUT_DIR):
        names = [f for f in os.listdir(INPUT_DIR) if f.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join(INPUT_DIR, name), "rb") as fh:
                numbers = list(map(int, fh.read().split()))
            out = solve_numbers(numbers)
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join(OUTPUT_DIR, out_name), "w") as fh:
                if out:
                    fh.write("\n".join(out) + "\n")
            return
    numbers = list(map(int, sys.stdin.buffer.read().split()))
    out = solve_numbers(numbers)
    if out:
        sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
