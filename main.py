import sys


def solve_case(u, masks):
    full = (1 << u) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # dedupe, drop empty, sort by size desc
    masks = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    if masks[0] == full:
        return 1
    # greedy upper bound
    rem = full
    ub = 0
    while rem:
        best = 0
        best_gain = -1
        for m in masks:
            g = (m & rem).bit_count()
            if g > best_gain:
                best_gain = g
                best = m
        rem &= ~best
        ub += 1
    lb = -(-u // masks[0].bit_count())
    if lb == ub:
        return ub
    # drop dominated subsets (a subset of b is never better than b)
    keep = []
    for i, a in enumerate(masks):
        dominated = False
        for j, b in enumerate(masks):
            if i != j and not (a & ~b):
                dominated = True
                break
        if not dominated:
            keep.append(a)
    masks = keep
    # essential sets: element covered by exactly one set forces that set
    taken = 0
    rem = full
    changed = True
    while changed:
        changed = False
        cnt = [0] * u
        last = [0] * u
        for m in masks:
            mm = m & rem
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                cnt[e] += 1
                last[e] = m
                mm ^= lsb
        forced = {last[e] for e in range(u) if rem >> e & 1 and cnt[e] == 1}
        if forced:
            for m in forced:
                if m & rem:
                    rem &= ~m
                    taken += 1
            masks = [m for m in masks if m not in forced]
            changed = True
            if not rem:
                return taken
    masks = [m & rem for m in masks]
    masks = sorted({m for m in masks if m}, key=int.bit_count, reverse=True)
    if not masks:
        return taken if not rem else -1
    if masks[0] == rem:
        return taken + 1
    # greedy again on reduced instance for a tighter ub
    r = rem
    g = 0
    while r:
        best = max(masks, key=lambda m: (m & r).bit_count())
        r &= ~best
        g += 1
    ub = min(ub, taken + g)
    # redundant elements: if every set covering e1 also covers e2, covering
    # e1 covers e2, so e2 needs no separate attention
    coverers = [0] * u
    for idx, m in enumerate(masks):
        mm = m
        while mm:
            lsb = mm & -mm
            coverers[lsb.bit_length() - 1] |= 1 << idx
            mm ^= lsb
    keep_rem = rem
    mm = rem
    while mm:
        lsb = mm & -mm
        e2 = lsb.bit_length() - 1
        mm ^= lsb
        c2 = coverers[e2]
        mm2 = rem
        while mm2:
            lsb2 = mm2 & -mm2
            e1 = lsb2.bit_length() - 1
            mm2 ^= lsb2
            if e1 != e2 and not (coverers[e1] & ~c2) and (
                    coverers[e1] != c2 or e1 < e2):
                keep_rem &= ~lsb
                break
    if keep_rem != rem:
        rem = keep_rem
        if not rem:
            return taken
        masks = sorted({m & rem for m in masks if m & rem},
                       key=int.bit_count, reverse=True)
        if masks[0] == rem:
            return taken + 1
    # element -> covering masks; co-occurrence for packing bound
    elem_sets = [[] for _ in range(u)]
    co = [0] * u
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_sets[e].append(m)
            co[e] |= m
            mm ^= lsb
    max_size = masks[0].bit_count()
    elems = [e for e in range(u) if rem >> e & 1]
    pack_order = sorted(elems, key=lambda e: co[e].bit_count())
    lb = taken + max(-(-rem.bit_count() // max_size), 1)
    if lb >= ub:
        return ub

    sys.setrecursionlimit(10000)
    fail = {}

    def dfs(rem, left):
        # can rem be covered with <= left sets?
        if not rem:
            return True
        if left == 0:
            return False
        seen = fail.get(rem)
        if seen is not None and seen >= left:
            return False
        pc = rem.bit_count()
        if pc > left * max_size:
            fail[rem] = left
            return False
        if left == 1:
            ok = any(not (rem & ~m) for m in masks)
            if not ok:
                fail[rem] = left
            return ok
        # packing lower bound: elements no two in one set need distinct sets
        forbidden = 0
        pack = 0
        for e in pack_order:
            if rem >> e & 1 and not (forbidden >> e) & 1:
                pack += 1
                if pack > left:
                    fail[rem] = left
                    return False
                forbidden |= co[e]
        # branch on uncovered element with fewest covering sets
        best_opts = None
        best_len = 1000
        for e in elems:
            if rem >> e & 1:
                opts = elem_sets[e]
                if len(opts) < best_len:
                    best_opts = opts
                    best_len = len(opts)
                    if best_len <= 2:
                        break
        # gains, drop dominated options, try largest gain first
        gains = []
        for m in best_opts:
            gains.append(m & rem)
        gains.sort(key=int.bit_count, reverse=True)
        pruned = []
        for i, a in enumerate(gains):
            if not any(i != j and not (a & ~b) for j, b in enumerate(gains)):
                pruned.append(a)
        for a in pruned:
            if dfs(rem & ~a, left - 1):
                return True
        if fail.get(rem, -1) < left:
            fail[rem] = left
        return False

    for k in range(lb - taken, ub - taken):
        if dfs(rem, k):
            return taken + k
    return ub


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    i = 1
    out = []
    for _ in range(t):
        if i >= len(data):
            break
        u = data[i]
        m = data[i + 1]
        i += 2
        masks = []
        for _ in range(m):
            k = data[i]
            i += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << data[i]
                i += 1
            masks.append(mask)
        out.append(str(solve_case(u, masks)))
    sys.stdout.write("\n".join(out) + "\n")


main()
