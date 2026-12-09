"""Exact 0/1 knapsack solver -- make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads one batch from /input/<id>.in, writes one answer per case to
/output/<id>.out. (If /input is absent, falls back to stdin/stdout, which
is only useful for local testing: the grader closes stdin and ignores
stdout.)

Per case the method is chosen by the cheapest bound the case meets:
  * every usable item fits       -> sum of values
  * n * W small                  -> DP over capacities (C-speed loops)
  * n * total value small        -> DP over values
  * n <= 34                      -> meet in the middle
  * otherwise                    -> Pareto-frontier DP (safety net; the
                                    rules guarantee one of the above)

Python 3.13, standard library only, no network.
"""

import bisect
import os
import sys

INF_COST = float("inf")

# The task guarantees every case meets a bound with at most ~2,000,000
# cells; keep a small margin above that for the DP feasibility test.
MAX_DP_CELLS = 3_000_000
MAX_DP_SIZE = 2_000_000
MAX_MITM_N = 34
MAX_FRONTIER = 2_000_000


class _TooBig(Exception):
    pass


def solve_capacity(items, W):
    """DP over capacities. dp[w] = best value with capacity exactly w.

    One list comprehension per item: zip pairs each cell with the
    candidate that takes this item, keeping the better of the two.
    """
    dp = [0] * (W + 1)
    for wt, val in items:
        dp[wt:] = [a if a >= b + val else b + val
                   for a, b in zip(dp[wt:], dp[: W + 1 - wt])]
    return dp[W]


def solve_value(items, W):
    """DP over values. dp[v] = minimum weight achieving value v.

    Weights are capped implicitly: any entry above W is useless, and
    total weight stays below 2**62, so plain ints are exact.
    """
    total_v = 0
    for _, v in items:
        total_v += v
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wt, val in items:
        dp[val:] = [a if a <= b + wt else b + wt
                    for a, b in zip(dp[val:], dp[: total_v + 1 - val])]
    best = 0
    for v, w in enumerate(dp):
        if w <= W and v > best:
            best = v
    return best


def _subsets(part, W):
    """All (weight, value) pairs of subsets of part with weight <= W."""
    res = [(0, 0)]
    for wt, val in part:
        res += [(w + wt, v + val) for (w, v) in res if w + wt <= W]
    return res


def solve_mitm(items, W):
    """Meet in the middle: split, enumerate, Pareto-prune one half,
    binary-search the other half for each subset of the first."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect.bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def solve_frontier(items, W):
    """Pareto-frontier DP: keep only (weight, value) pairs no other pair
    beats. Safety net for cases meeting none of the fast bounds."""
    frontier = [(0, 0)]  # weight ascending, value strictly ascending
    for wt, val in items:
        cand = [(w + wt, v + val) for (w, v) in frontier if w + wt <= W]
        if not cand:
            continue
        merged = []
        i = j = 0
        f = frontier
        lf = len(f)
        lc = len(cand)
        while i < lf and j < lc:
            if f[i][0] <= cand[j][0]:
                merged.append(f[i])
                i += 1
            else:
                merged.append(cand[j])
                j += 1
        if i < lf:
            merged.extend(f[i:])
        if j < lc:
            merged.extend(cand[j:])
        pruned = []
        best_v = -1
        for w, v in merged:
            if v > best_v:
                best_v = v
                pruned.append((w, v))
        frontier = pruned
        if len(frontier) > MAX_FRONTIER:
            raise _TooBig()
    return frontier[-1][1]


def solve_case(items, W):
    """items: usable items (weight <= W, value > 0) as (weight, value)."""
    if not items or W <= 0:
        return 0
    sw = 0
    sv = 0
    for w, v in items:
        sw += w
        sv += v
    if sw <= W:
        return sv
    n = len(items)
    c_cap = (
        n * (W + 1)
        if W <= MAX_DP_SIZE and n * (W + 1) <= MAX_DP_CELLS
        else INF_COST
    )
    c_val = (
        n * (sv + 1)
        if sv <= MAX_DP_SIZE and n * (sv + 1) <= MAX_DP_CELLS
        else INF_COST
    )
    c_mitm = (1 << (n // 2 + 1)) * 8 if n <= MAX_MITM_N else INF_COST
    m = c_cap if c_cap <= c_val and c_cap <= c_mitm else (
        c_val if c_val <= c_mitm else c_mitm
    )
    if m is INF_COST:
        try:
            return solve_frontier(items, W)
        except _TooBig:
            # Unreachable under the stated bounds; fall back to the
            # smaller of the two DPs rather than running out of memory.
            if W <= sv:
                return solve_capacity(items, W)
            return solve_value(items, W)
    if m == c_cap:
        return solve_capacity(items, W)
    if m == c_val:
        return solve_value(items, W)
    return solve_mitm(items, W)


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        n = nums[idx]
        w_cap = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= w_cap and v > 0:
                items.append((w, v))
        append(solve_case(items, w_cap))
    return out


def main():
    in_dir = "/input"
    out_dir = "/output"
    data = None
    out_path = None
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, name[:-3] + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    blob = ("\n".join(map(str, solve_all(data))) + "\n").encode()
    if out_path is not None:
        with open(out_path, "wb") as fh:
            fh.write(blob)
    else:
        sys.stdout.buffer.write(blob)


if __name__ == "__main__":
    main()
