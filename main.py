import os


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

    it = map(int, data.split())
    n = next(it)
    m = next(it)

    if n == 1:
        ans = 0
    elif n <= 1500 and m * 4 >= n * n:
        # Dense graph: Prim's algorithm on a min-edge matrix, O(n^2).
        # The gate keeps n small (m <= 100000 forces n <= 632 here),
        # so the matrix stays tiny while Kruskal's sort is avoided.
        INF = 1 << 62
        mat = [[INF] * n for _ in range(n)]
        for u, v, w in zip(it, it, it):
            if u != v:
                row = mat[u]
                if w < row[v]:
                    row[v] = w
                    mat[v][u] = w
        dist = [INF] * n
        used = bytearray(n)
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
            used[u] = 1
            row = mat[u]
            for v, w in enumerate(row):
                if not used[v] and w < dist[v]:
                    dist[v] = w
        else:
            ans = total
    else:
        # Kruskal: pack each edge into one int (w, u, v) so a single
        # C-speed sort orders by weight; loops are dropped while packing.
        edges = [
            (w << 32) | (u << 16) | v
            for u, v, w in zip(it, it, it)
            if u != v
        ]
        if len(edges) < n - 1:
            ans = -1
        else:
            edges.sort()
            par = list(range(n))
            sz = [1] * n
            total = 0
            need = n - 1
            got = 0
            for e in edges:
                u = (e >> 16) & 65535
                v = e & 65535
                pu = par[u]
                pv = par[v]
                if pu == pv:
                    continue
                if pu == u:
                    ru = u
                else:
                    x = u
                    while par[x] != x:
                        par[x] = par[par[x]]
                        x = par[x]
                    ru = x
                if pv == v:
                    rv = v
                else:
                    x = v
                    while par[x] != x:
                        par[x] = par[par[x]]
                        x = par[x]
                    rv = x
                if ru != rv:
                    if sz[ru] < sz[rv]:
                        ru, rv = rv, ru
                    par[rv] = ru
                    sz[ru] += sz[rv]
                    total += e >> 32
                    got += 1
                    if got == need:
                        break
            ans = total if got == need else -1

    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
