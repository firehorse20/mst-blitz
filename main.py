import os


class _ScanCtx:
    """Minimal context for the C JSON scanner in _json (the same context
    json.decoder.JSONDecoder builds, without importing the json package)."""

    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    strict = True

    def __init__(self):
        self.memo = {}

    def parse_constant(self, value):
        raise ValueError(value)


try:
    from _json import make_scanner

    _SCAN = make_scanner(_ScanCtx())
except Exception:
    _SCAN = None

_TRANS = {32: 44, 10: 44}  # space and LF both become commas


def _parse(data):
    """Return the input's integers as a list [n, m, u0, v0, w0, ...].

    Fast path: the format is plain decimal numbers separated by one space
    with LF line ends, so rewriting the separators to commas and wrapping
    in brackets turns the file into a JSON array of integers that the C
    scanner parses directly from the buffer, with no per-token bytes
    objects. Anything unexpected (no trailing LF, a scanner error, a
    wrong element count) falls back to split + map(int, ...).
    """
    if _SCAN is not None and data.endswith(b"\n"):
        try:
            nums, _end = _SCAN(
                "[" + data.decode().translate(_TRANS)[:-1] + "]", 0
            )
            if len(nums) == 2 + 3 * nums[1]:
                return nums
        except Exception:
            pass
    return list(map(int, data.split()))


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = ""
    for entry in os.listdir(indir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(indir, name), "rb") as f:
        data = f.read()

    nums = _parse(data)
    n = nums[0]
    m = nums[1]

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        if n <= 1500 and m * 4 >= n * n:
            # Dense graph: Prim's algorithm on a min-edge matrix, O(n^2).
            # The gate keeps n small (m <= 100000 forces n <= 632 here),
            # so the matrix stays tiny while Kruskal's sort is avoided.
            # Relaxation is one list comprehension per row; a used
            # vertex's column is poisoned to INF so its dist entry can
            # never drop again, which keeps min()/index() selection exact.
            INF = 1 << 62
            mat = [[INF] * n for _ in range(n)]
            for u, v, w in zip(us, vs, ws):
                if u != v:
                    row = mat[u]
                    if w < row[v]:
                        row[v] = w
                        mat[v][u] = w
            dist = [INF] * n
            dist[0] = 0
            total = 0
            ans = -1
            for _ in range(n):
                d = min(dist)
                if d == INF:
                    break
                u = dist.index(d)
                total += d
                dist[u] = INF
                row = mat[u]
                dist = [w if w < dv else dv for dv, w in zip(dist, row)]
                dist[u] = INF
                for r in mat:
                    r[u] = INF
            else:
                ans = total
        else:
            # Kruskal: sort edge indices by weight (the key calls are
            # C-level list getitems and the compares are on the 62-bit
            # weights alone), then scan with union-find. Loops need no
            # pre-filtering: u == v gives par[u] == par[v] and is skipped.
            order = sorted(range(m), key=ws.__getitem__)
            par = list(range(n))
            sz = [1] * n
            total = 0
            need = n - 1
            got = 0
            for i in order:
                u = us[i]
                v = vs[i]
                pu = par[u]
                pv = par[v]
                if pu == pv:
                    continue
                if pu == u:
                    ru = u
                elif par[pu] == pu:
                    ru = pu
                else:
                    x = u
                    while True:
                        px = par[x]
                        if px == x:
                            break
                        ppx = par[px]
                        par[x] = ppx
                        x = ppx
                    ru = x
                if pv == v:
                    rv = v
                elif par[pv] == pv:
                    rv = pv
                else:
                    x = v
                    while True:
                        px = par[x]
                        if px == x:
                            break
                        ppx = par[px]
                        par[x] = ppx
                        x = ppx
                    rv = x
                if ru != rv:
                    su = sz[ru]
                    sv = sz[rv]
                    if su < sv:
                        ru, rv = rv, ru
                        su, sv = sv, su
                    par[rv] = ru
                    sz[ru] = su + sv
                    total += ws[i]
                    got += 1
                    if got == need:
                        break
            ans = total if got == need else -1

    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
