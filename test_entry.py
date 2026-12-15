"""Self-tests: known cover sizes and the complement identity.

These tests pin the expected values the solver is benchmarked
against, without importing the solver itself. Run with:
python3 test_entry.py
"""

import itertools
import random


def brute_cover(n, edges):
    edges = [(u, v) for u, v in edges if u != v]
    for k in range(n + 1):
        for chosen in itertools.combinations(range(n), k):
            picked = set(chosen)
            if all(u in picked or v in picked for u, v in edges):
                return k
    return n


def brute_alpha(n, edges):
    adjacent = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adjacent[u].add(v)
            adjacent[v].add(u)
    best = 0
    for mask in range(1 << n):
        verts = [i for i in range(n) if mask >> i & 1]
        if len(verts) <= best:
            continue
        if all(not (adjacent[v] & set(verts)) for v in verts):
            best = len(verts)
    return best


def path(n):
    return n, [(i, i + 1) for i in range(n - 1)]


def cycle(n):
    return n, [(i, (i + 1) % n) for i in range(n)]


def star(leaves):
    return leaves + 1, [(0, i) for i in range(1, leaves + 1)]


def complete(n):
    return n, list(itertools.combinations(range(n), 2))


def complete_bipartite(a, b):
    return a + b, [(i, a + j) for i in range(a) for j in range(b)]


def petersen():
    outer = [(i, (i + 1) % 5) for i in range(5)]
    inner = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    spokes = [(i, 5 + i) for i in range(5)]
    return 10, outer + inner + spokes


KNOWN = [
    ("empty", 5, [], 0),
    ("single edge", 2, [(0, 1)], 1),
    ("path P6", *path(6), 3),
    ("path P7", *path(7), 3),
    ("cycle C5", *cycle(5), 3),
    ("cycle C7", *cycle(7), 4),
    ("star K1,6", *star(6), 1),
    ("complete K5", *complete(5), 4),
    ("complete K7", *complete(7), 6),
    ("bipartite K3,4", *complete_bipartite(3, 4), 3),
    ("bipartite K2,7", *complete_bipartite(2, 7), 2),
    ("Petersen", *petersen(), 6),
    ("two disjoint edges", 4, [(0, 1), (2, 3)], 2),
    ("parallel edges", 3, [(0, 1), (1, 0), (0, 1)], 1),
    ("isolated vertices", 6, [(2, 3)], 1),
]


def check_known():
    for name, n, edges, expected in KNOWN:
        got = brute_cover(n, edges)
        assert got == expected, (name, got, expected)
    return len(KNOWN)


def check_identity(trials=300, seed=20261216):
    rng = random.Random(seed)
    for _ in range(trials):
        n = rng.randint(1, 11)
        pairs = list(itertools.combinations(range(n), 2))
        edges = [p for p in pairs
                 if rng.random() < rng.choice((0.15, 0.35, 0.6, 0.9))]
        assert brute_cover(n, edges) + brute_alpha(n, edges) == n
    return trials


if __name__ == "__main__":
    total = check_known() + check_identity()
    print(f"ALL PASS ({total} checks)")
