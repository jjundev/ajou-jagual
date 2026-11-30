"""Independent verification script for 1130 Sorting review pack (p1-p11)."""
from __future__ import annotations
import heapq
import json
import math
import pathlib
import random

OUT_LINES: list[str] = []

def log(msg: str = "") -> None:
    print(msg)
    OUT_LINES.append(msg)

def dijkstra_trace(nodes, edges, start, directed=False, tie_key=lambda x: x):
    adj = {u: {} for u in nodes}
    for u, v, w in edges:
        adj[u][v] = w
        if not directed:
            adj[v][u] = w
    INF = float("inf")
    dist = {u: INF for u in nodes}
    parent = {u: None for u in nodes}
    dist[start] = 0
    S = []
    S_set = set()
    steps = []
    # Step 0 / 1: add start
    S.append(start)
    S_set.add(start)
    for v, w in adj[start].items():
        if w < dist[v]:
            dist[v] = w
            parent[v] = start
    steps.append((start, dict(dist), dict(parent), list(S)))
    while len(S) < len(nodes):
        cands = [u for u in nodes if u not in S_set and dist[u] < INF]
        if not cands:
            break
        u = min(cands, key=lambda x: (dist[x], tie_key(x)))
        S.append(u)
        S_set.add(u)
        for v, w in adj[u].items():
            if v not in S_set and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                parent[v] = u
        steps.append((u, dict(dist), dict(parent), list(S)))
    return S, dist, parent, steps

# P1: 2016-final-ljw-q8
log("=== P1: 2016-final-ljw-q8 ===")
p1_nodes = ["Prague", "London", "Helsinki", "New York", "Beijing", "Tokyo", "Jakarta"]
p1_edges = [
    ("Prague", "Helsinki", 1845),
    ("Prague", "London", 1264),
    ("Helsinki", "Tokyo", 7815),
    ("London", "New York", 5567),
    ("London", "Beijing", 8132),
    ("London", "Tokyo", 9566),
    ("Beijing", "Tokyo", 1303),
    ("Beijing", "Jakarta", 4616),
    ("Tokyo", "Jakarta", 5782),
    ("Beijing", "New York", 11550),
    ("Tokyo", "New York", 10838),
]
S1, d1, par1, st1 = dijkstra_trace(p1_nodes, p1_edges, "Prague", directed=False)
assert S1 == ["Prague", "London", "Helsinki", "New York", "Beijing", "Tokyo", "Jakarta"]
assert d1 == {"Prague": 0, "Beijing": 9396, "Helsinki": 1845, "Tokyo": 9660, "Jakarta": 14012, "New York": 6831, "London": 1264}
log(f"S = {S1}")
log(f"dist = {d1}")

# P2: 2015-ljw-q7
log("\n=== P2: 2015-ljw-q7 ===")
p2_nodes = ["Library", "Inn", "City Hall", "Dry Cleaner", "Brewery", "Mayor's House", "Bakery", "McFane's Farm", "Thomas Farm"]
p2_edges = [
    ("Library", "Inn", 5),
    ("Library", "City Hall", 18),
    ("Dry Cleaner", "City Hall", 5),
    ("Inn", "Dry Cleaner", 15),
    ("Inn", "Brewery", 7),
    ("Brewery", "Mayor's House", 10),
    ("Mayor's House", "Bakery", 10),
    ("Brewery", "McFane's Farm", 20),
    ("Bakery", "McFane's Farm", 12),
    ("McFane's Farm", "Thomas Farm", 15),
]
S2, d2, par2, st2 = dijkstra_trace(p2_nodes, p2_edges, "Library", directed=False)
assert d2 == {
    "Library": 0, "City Hall": 18, "Inn": 5, "Dry Cleaner": 20,
    "Brewery": 12, "Mayor's House": 22, "McFane's Farm": 32,
    "Bakery": 32, "Thomas Farm": 47,
}
tree_edges_2 = sorted((par2[u], u) for u in p2_nodes if par2[u] is not None)
log(f"S = {S2}")
log(f"dist = {d2}")
log(f"SPT edges (8) = {tree_edges_2}")
assert len(tree_edges_2) == 8

# P3: 2019-final-q7
log("\n=== P3: 2019-final-q7 ===")
p3_nodes = ["A", "B", "C", "D", "E", "F", "G"]
p3_edges = [
    ("A", "B", 4), ("A", "F", 9), ("B", "F", 9), ("B", "G", 3),
    ("B", "C", 5), ("F", "G", 8), ("C", "G", 1), ("C", "D", 8),
    ("G", "D", 5), ("F", "D", 6), ("D", "E", 3), ("F", "E", 8),
]
S3, d3, par3, st3 = dijkstra_trace(p3_nodes, p3_edges, "A", directed=False)
# 5th vertex added is index 4 in st3
u5, dist5, _, S5 = st3[4]
u6, dist6, _, S6 = st3[5]
assert S5 == ["A", "B", "G", "C", "F"]
assert dist5 == {"A": 0, "B": 4, "C": 8, "D": 12, "E": 17, "F": 9, "G": 7}
assert u6 == "D" and dist6["E"] == 15
log(f"After 5th vertex ({u5}): S = {S5}, dist = {dist5}")
log(f"After 6th vertex ({u6}): dist[E] drops 17 -> {dist6['E']}")

# P4: 2017-final2-q5
log("\n=== P4: 2017-final2-q5 ===")
p4_nodes = [0, 1, 2, 3, 4, 5]
p4_edges = [
    (0, 1, 50), (0, 2, 35), (0, 3, 10), (3, 0, 20),
    (1, 2, 10), (1, 3, 15), (3, 4, 15), (4, 1, 20),
    (4, 2, 35), (2, 4, 30), (4, 5, 3),
]
S4, d4, par4, st4 = dijkstra_trace(p4_nodes, p4_edges, 0, directed=True)
assert S4 == [0, 3, 4, 5, 2, 1]
assert [d4[i] for i in range(6)] == [0, 45, 35, 10, 25, 28]
for idx, (u, dist, _, Scur) in enumerate(st4, 1):
    log(f"Step {idx}: S={Scur}, dist={[dist[i] for i in range(6)]}")

# P5: 2017-final-kdh-q4
log("\n=== P5: 2017-final-kdh-q4 ===")
INF = float("inf")
p5_nodes = ["A", "B", "C", "D", "E", "F"]
mat5 = [
    [0,   4, INF, INF, INF,   9],
    [4,   0,   8, INF, INF,  11],
    [INF, 8,   0,   2, INF, INF],
    [INF, INF, 2,   0,   6,   7],
    [INF, INF, INF, 6,   0,   1],
    [9,  11, INF,   7,   1,   0],
]
for i in range(6):
    for j in range(6):
        assert mat5[i][j] == mat5[j][i], "Asymmetric matrix!"
p5_edges = []
for i in range(6):
    for j in range(i + 1, 6):
        if mat5[i][j] < INF:
            p5_edges.append((p5_nodes[i], p5_nodes[j], mat5[i][j]))
assert len(p5_edges) == 8
log(f"(a) 8 undirected edges: {p5_edges}")

# (b) Prim from C
V_prim = ["C"]
E_prim = []
while len(V_prim) < 6:
    cands = []
    for u, v, w in p5_edges:
        if (u in V_prim) ^ (v in V_prim):
            nxt = v if u in V_prim else u
            src = u if u in V_prim else v
            cands.append((w, src, nxt))
    w, src, nxt = min(cands)
    V_prim.append(nxt)
    E_prim.append((src, nxt, w))
assert V_prim == ["C", "D", "E", "F", "B", "A"]
assert [(u, v) for u, v, _ in E_prim] == [("C", "D"), ("D", "E"), ("E", "F"), ("C", "B"), ("B", "A")]
log(f"(b) Prim V={V_prim}, E={E_prim}, total_w={sum(w for _, _, w in E_prim)}")

# (c) Dijkstra from A
S5, d5, par5, st5 = dijkstra_trace(p5_nodes, p5_edges, "A", directed=False)
assert S5 == ["A", "B", "F", "E", "C", "D"]
assert d5 == {"A": 0, "B": 4, "C": 12, "D": 14, "E": 10, "F": 9}
log(f"(c) Dijkstra S={S5}, dist={d5}")

# P6: 2017-final2-q9
log("\n=== P6: 2017-final2-q9 ===")
def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for j in range(2, int(math.isqrt(n)) + 1):
        if n % j == 0:
            return False
    return True

def solve_p6(arr):
    a = sorted(arr)
    s = 0
    for x in a:
        if is_prime(x) and s + x < 50:
            s += x
    return s

# Test edge cases for P6
assert solve_p6([4, 6, 8, 9, 10]) == 0  # no primes
assert solve_p6([2, 3, 5, 7, 11, 13, 17, 19]) == 41  # 2+3+5+7+11+13=41, +17=58>=50
assert solve_p6([2, 2, 3, 5, 7, 7, 11, 13]) == 37  # 2+2+3+5+7+7+11=37, +13=50 (not < 50)
log(f"P6 edge [2,2,3,5,7,7,11,13] -> {solve_p6([2,2,3,5,7,7,11,13])} (37, since 37+13=50 is not < 50)")
assert solve_p6([47, 2]) == 49
log("P6 boundary tests passed.")

# P7: 2017-final-kdh-q8
log("\n=== P7: 2017-final-kdh-q8 ===")
def solve_p7(arr):
    a = sorted(arr, reverse=True)
    cnt = 0
    for x in a:
        if is_prime(x):
            cnt += 1
            if cnt == 5:
                return x
    return None

assert solve_p7([1, 2, 3, 5, 7, 11, 13]) == 3  # 13,11,7,5,3 -> 5th is 3
assert solve_p7([1, 2, 3, 5, 7]) is None  # 1 is NOT prime, only 4 primes
assert solve_p7([1, 2, 3, 5, 7, 11]) == 2  # 5th is 2, 1 excluded
log("P7 boundary tests passed (1 excluded, 2 included).")

# P8: textbook-ch11-q05
log("\n=== P8: textbook-ch11-q05 ===")
p8_nodes = [0, 1, 2, 3, 4, 5]
p8_edges = [
    (0, 1, 50), (0, 2, 45), (0, 3, 10), (3, 0, 20),
    (1, 2, 10), (1, 3, 15), (3, 4, 15), (4, 1, 20),
    (4, 2, 35), (2, 4, 30), (5, 4, 3),
]
S8, d8, par8, st8 = dijkstra_trace(p8_nodes, p8_edges, 0, directed=True)
assert S8 == [0, 3, 4, 1, 2]
assert [d8[i] for i in range(6)] == [0, 45, 45, 10, 25, INF]
for idx, (u, dist, _, Scur) in enumerate(st8, 1):
    found_arr = ["T" if i in Scur else "F" for i in range(6)]
    log(f"Step {idx}: u={u}, found={found_arr}, dist={[dist[i] for i in range(6)]}")

# P9: textbook-ch12-q11
log("\n=== P9: textbook-ch12-q11 ===")
def partition_s9p26(arr, left, right):
    a = list(arr)
    pivot = a[left]
    low = left
    high = right + 1
    comps = 0
    trace = []
    while True:
        while True:
            low += 1
            if low <= right:
                comps += 1
                cond = a[low] < pivot
            else:
                cond = False
            if not cond:
                break
        while True:
            high -= 1
            if high >= left:
                comps += 1
                cond = a[high] > pivot
            else:
                cond = False
            if not cond:
                break
        if low < high:
            a[low], a[high] = a[high], a[low]
            trace.append((low, high, "swap(low,high)", list(a), comps))
        else:
            trace.append((low, high, "cross", list(a), comps))
            break
    a[left], a[high] = a[high], a[left]
    trace.append((left, high, "swap(left,high)", list(a), comps))
    return high, a, comps, trace

q9, arr9, comps9, tr9 = partition_s9p26([5, 7, 4, 9, 8, 5, 6, 3], 0, 7)
assert arr9 == [5, 3, 4, 5, 8, 9, 6, 7]
assert q9 == 3
assert comps9 == 9
log(f"(a) arr={arr9}, pivot index q={q9}")
log(f"(b) key comparisons = {comps9}")
for t in tr9:
    log(f"    {t}")
log(f"(d) next calls: quick_sort(list, 0, {q9-1}), quick_sort(list, {q9+1}, 7)")

# P10: textbook-ch12-q17
log("\n=== P10: textbook-ch12-q17 ===")
def quick_sort_trace(arr, log_inside_if=False):
    a = list(arr)
    calls = []
    def qs(l, r):
        if not log_inside_if:
            calls.append((l, r))
        if l < r:
            if log_inside_if:
                calls.append((l, r))
            q, sub, _, _ = partition_s9p26(a, l, r)
            a[:] = sub
            qs(l, q - 1)
            qs(q + 1, r)
    qs(0, len(a) - 1)
    return a, calls

sorted10, calls10_all = quick_sort_trace([5, 3, 8, 4, 9, 1, 6, 2, 7], False)
_, calls10_valid = quick_sort_trace([5, 3, 8, 4, 9, 1, 6, 2, 7], True)
assert sorted10 == [1, 2, 3, 4, 5, 6, 7, 8, 9]
log(f"All calls (entry printf, {len(calls10_all)}): {calls10_all}")
log(f"Valid calls (inside if, {len(calls10_valid)}): {calls10_valid}")

# P11: textbook-ch12-q19
log("\n=== P11: textbook-ch12-q19 ===")
def merge_sort_trace(n):
    calls = []
    def ms(l, r):
        calls.append((l, r))
        if l < r:
            mid = (l + r) // 2
            ms(l, mid)
            ms(mid + 1, r)
    ms(0, n - 1)
    return calls

calls11 = merge_sort_trace(8)
assert len(calls11) == 15  # 2*8 - 1
assert calls11[:6] == [(0, 7), (0, 3), (0, 1), (0, 0), (1, 1), (2, 3)]
log(f"merge_sort(0,7) calls ({len(calls11)} = 2n-1): {calls11}")

out_path = pathlib.Path(__file__).with_name("verify_all_result.txt")
out_path.write_text("\n".join(OUT_LINES) + "\n", encoding="utf-8")
log(f"\nALL 11 PROBLEMS VERIFIED OK -> {out_path}")
