#!/usr/bin/env python3
"""1130 복습팩 전체 문항(p1~p11) 정답 재현 검산 스크립트."""
import math
import subprocess
import tempfile
from pathlib import Path

INF = math.inf


def dijkstra_steps(vertices, edges, start, directed=False, tie_alpha=False):
    adj = {v: {} for v in vertices}
    for u, v, w in edges:
        adj[u][v] = w
        if not directed:
            adj[v][u] = w

    S = [start]
    dist = {v: (0 if v == start else adj[start].get(v, INF)) for v in vertices}
    parent = {v: (start if v != start and v in adj[start] else None) for v in vertices}
    steps = [(list(S), dict(dist))]

    while len(S) < len(vertices):
        rem = [v for v in vertices if v not in S]
        if tie_alpha:
            u = min(rem, key=lambda x: (dist[x], str(x)))
        else:
            u = min(rem, key=lambda x: (dist[x], vertices.index(x)))
        if dist[u] == INF:
            # unreachable vertices remain
            S.append(u)
            steps.append((list(S), dict(dist)))
            continue
        S.append(u)
        for w, wt in adj[u].items():
            if w not in S and dist[u] + wt < dist[w]:
                dist[w] = dist[u] + wt
                parent[w] = u
        steps.append((list(S), dict(dist)))
    return S, dist, parent, steps


def prim_mst(vertices, edges, start):
    adj = {v: {} for v in vertices}
    for u, v, w in edges:
        adj[u][v] = w
        adj[v][u] = w
    selected = [start]
    mst_edges = []
    while len(selected) < len(vertices):
        best = None
        for u in selected:
            for v, w in adj[u].items():
                if v not in selected:
                    cand = (w, u, v)
                    if best is None or cand < best:
                        best = cand
        w, u, v = best
        selected.append(v)
        mst_edges.append((u, v, w))
    return selected, mst_edges


def run_c11(name, code):
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / f"{name}.c"
        exe = Path(td) / f"{name}.exe"
        src.write_text(code, encoding="utf-8")
        res = subprocess.run(
            ["gcc", "-std=c11", "-Wall", "-Wextra", "-o", str(exe), str(src)],
            capture_output=True, text=True, check=True,
        )
        out = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
        return out.stdout.strip(), res.stderr.strip()


def verify_p1():
    verts = ["Prague", "Beijing", "Helsinki", "Tokyo", "Jakarta", "New York", "London"]
    edges = [
        ("Prague", "Helsinki", 1845), ("Prague", "London", 1264),
        ("Beijing", "Tokyo", 1303), ("Helsinki", "Tokyo", 7815),
        ("Beijing", "New York", 11550), ("Beijing", "Jakarta", 4616),
        ("Beijing", "London", 8132), ("Tokyo", "Jakarta", 5782),
        ("Tokyo", "London", 9566), ("Tokyo", "New York", 10838),
        ("London", "New York", 5567),
    ]
    S, dist, _, _ = dijkstra_steps(verts, edges, "Prague", directed=False, tie_alpha=True)
    assert S == ["Prague", "London", "Helsinki", "New York", "Beijing", "Tokyo", "Jakarta"], S
    expected = {"Beijing": 9396, "Helsinki": 1845, "Tokyo": 9660, "Jakarta": 14012, "New York": 6831, "London": 1264}
    for k, v in expected.items():
        assert dist[k] == v, (k, dist[k], v)
    print("p1 OK:", S, {k: dist[k] for k in ["Beijing", "Helsinki", "Tokyo", "Jakarta", "New York", "London"]})


def verify_p2():
    verts = [
        "Library", "City Hall", "Inn", "Dry Cleaner", "Brewery",
        "Mayor's House", "McFane's Farm", "Bakery", "Thomas Farm",
    ]
    edges = [
        ("Mayor's House", "Brewery", 10), ("Mayor's House", "Bakery", 10),
        ("Brewery", "Inn", 7), ("Brewery", "McFane's Farm", 20),
        ("Inn", "Library", 5), ("Inn", "Dry Cleaner", 15),
        ("Library", "City Hall", 18), ("Dry Cleaner", "City Hall", 5),
        ("Bakery", "McFane's Farm", 12), ("McFane's Farm", "Thomas Farm", 15),
    ]
    S, dist, parent, _ = dijkstra_steps(verts, edges, "Library", directed=False)
    expected = {
        "City Hall": 18, "Inn": 5, "Dry Cleaner": 20, "Brewery": 12,
        "Mayor's House": 22, "McFane's Farm": 32, "Bakery": 32, "Thomas Farm": 47,
    }
    for k, v in expected.items():
        assert dist[k] == v, (k, dist[k], v)
    print("p2 OK:", S, expected)


def verify_p3():
    verts = ["A", "B", "C", "D", "E", "F", "G"]
    edges = [
        ("A", "B", 4), ("A", "F", 9), ("B", "F", 9), ("B", "G", 3),
        ("B", "C", 5), ("F", "G", 8), ("F", "D", 6), ("F", "E", 8),
        ("C", "G", 1), ("C", "D", 8), ("G", "D", 5), ("D", "E", 3),
    ]
    _, _, _, steps = dijkstra_steps(verts, edges, "A", directed=False)
    S5, dist5 = steps[4]  # index 0 has 1 vertex, index 4 has 5 vertices
    assert S5 == ["A", "B", "G", "C", "F"], S5
    expected = {"A": 0, "B": 4, "C": 8, "D": 12, "E": 17, "F": 9, "G": 7}
    assert dist5 == expected, dist5
    print("p3 OK: S5=", S5, "dist5=", dist5)


def verify_p4():
    verts = [0, 1, 2, 3, 4, 5]
    edges = [
        (0, 1, 50), (0, 2, 35), (0, 3, 10), (3, 0, 20), (1, 2, 10),
        (1, 3, 15), (3, 4, 15), (4, 1, 20), (4, 2, 35), (2, 4, 30), (4, 5, 3),
    ]
    S, dist, _, steps = dijkstra_steps(verts, edges, 0, directed=True)
    assert S == [0, 3, 4, 5, 2, 1], S
    assert [dist[i] for i in range(6)] == [0, 45, 35, 10, 25, 28], dist
    print("p4 OK:", [(s, [d[i] for i in range(6)]) for s, d in steps])


def verify_p5():
    verts = ["A", "B", "C", "D", "E", "F"]
    edges = [
        ("A", "B", 4), ("A", "F", 9), ("B", "C", 8), ("B", "F", 11),
        ("C", "D", 2), ("D", "E", 6), ("D", "F", 7), ("E", "F", 1),
    ]
    V, E = prim_mst(verts, edges, "C")
    assert V == ["C", "D", "E", "F", "B", "A"], V
    assert [(u, v) for u, v, _ in E] == [("C", "D"), ("D", "E"), ("E", "F"), ("C", "B"), ("B", "A")], E
    S, dist, _, _ = dijkstra_steps(verts, edges, "A", directed=False)
    assert S == ["A", "B", "F", "E", "C", "D"], S
    assert dist == {"A": 0, "B": 4, "C": 12, "D": 14, "E": 10, "F": 9}, dist
    print("p5 OK: Prim V=", V, "Dijkstra S=", S, "dist=", dist)


def verify_p6():
    code = r"""
#include <stdio.h>
#define MAX_SIZE 10
int main(void) {
    int list[MAX_SIZE] = {15, 7, 2, 11, 4, 3, 19, 5, 13, 29};
    int i, j, smaller, temp, sum = 0, prime_flag;
    for (i = 0; i < MAX_SIZE - 1; i++) {
        smaller = i;
        for (j = i + 1; j < MAX_SIZE; j++)
            if (list[j] < list[smaller]) smaller = j;
        temp = list[i]; list[i] = list[smaller]; list[smaller] = temp;
    }
    for (i = 0; i < MAX_SIZE; i++) {
        prime_flag = (list[i] >= 2);
        for (j = 2; j < list[i]; j++)
            if (list[i] % j == 0) { prime_flag = 0; break; }
        if (prime_flag && sum + list[i] < 50) sum += list[i];
    }
    printf("sum:%d\n", sum);
    return 0;
}
"""
    out, _ = run_c11("p6_test", code)
    # Primes sorted: 2, 3, 5, 7, 11, 13, 19, 29 -> 2+3+5+7+11+13 = 41 (+19=60 >= 50)
    assert out == "sum:41", out
    print("p6 OK (C11):", out)


def verify_p7():
    code = r"""
#include <stdio.h>
#define MAX_SIZE 10
int main(void) {
    int list[MAX_SIZE] = {1, 2, 17, 4, 29, 13, 23, 19, 11, 31};
    int i, j, most, temp, prime_flag, prime_count = 0;
    for (i = 0; i < MAX_SIZE - 1; i++) {
        most = i;
        for (j = i + 1; j < MAX_SIZE; j++)
            if (list[j] > list[most]) most = j;
        temp = list[i]; list[i] = list[most]; list[most] = temp;
    }
    for (i = 0; i < MAX_SIZE; i++) {
        prime_flag = (list[i] >= 2);
        for (j = 2; j * j <= list[i]; j++)
            if (list[i] % j == 0) { prime_flag = 0; break; }
        if (prime_flag) prime_count++;
        if (prime_count == 5) { printf("5th:%d\n", list[i]); break; }
    }
    return 0;
}
"""
    out, _ = run_c11("p7_test", code)
    # Primes desc: 31, 29, 23, 19, 17, 13, 11, 2 -> 5th is 17
    assert out == "5th:17", out
    print("p7 OK (C11):", out)


def verify_p8():
    # textbook ch11-q05: directed 0..5, 0->2 is 45, 5->4 is 3 (5 unreachable from 0)
    verts = [0, 1, 2, 3, 4, 5]
    edges = [
        (0, 1, 50), (0, 2, 45), (0, 3, 10), (3, 0, 20), (1, 2, 10),
        (1, 3, 15), (3, 4, 15), (4, 1, 20), (4, 2, 35), (2, 4, 30), (5, 4, 3),
    ]
    S, dist, _, steps = dijkstra_steps(verts, edges, 0, directed=True)
    # Reachable order: 0, 3, 4, 1, 2 (then 5 has dist INF)
    assert S[:5] == [0, 3, 4, 1, 2], S
    assert [dist[i] for i in range(6)] == [0, 45, 45, 10, 25, INF], dist
    print("p8 (ch11-q05) OK:")
    for idx, (s, d) in enumerate(steps, 1):
        print(f"  step {idx}: S={s}, dist={[('INF' if d[i]==INF else d[i]) for i in range(6)]}")


def verify_p9():
    # textbook ch12-q11: [5, 7, 4, 9, 8, 5, 6, 3] with S9 p26 partition
    code = r"""
#include <stdio.h>
#define SWAP(x, y, t) ((t)=(x), (x)=(y), (y)=(t))
int cmp_count = 0;
int partition(int list[], int left, int right) {
    int pivot, temp, low, high;
    low = left;
    high = right + 1;
    pivot = list[left];
    do {
        do {
            low++;
            if (low <= right) cmp_count++;
        } while (low <= right && list[low] < pivot);
        do {
            high--;
            if (high >= left) cmp_count++;
        } while (high >= left && list[high] > pivot);
        if (low < high) SWAP(list[low], list[high], temp);
    } while (low < high);
    SWAP(list[left], list[high], temp);
    return high;
}
int main(void) {
    int a[8] = {5, 7, 4, 9, 8, 5, 6, 3};
    int q = partition(a, 0, 7);
    printf("q=%d cmp=%d arr=", q, cmp_count);
    for (int i = 0; i < 8; i++) printf("%d%s", a[i], i==7 ? "\n" : " ");
    return 0;
}
"""
    out, _ = run_c11("p9_test", code)
    print("p9 (ch12-q11) OK (C11):", out)
    # Verify manually:
    # Initial: [5, 7, 4, 9, 8, 5, 6, 3], pivot=5, low=0, high=8
    # Iter 1: low->1 (7<5 F, cmp1); high->7 (3>5 F, cmp2); low<high swap(7,3) -> [5, 3, 4, 9, 8, 5, 6, 7]
    # Iter 2: low->2 (4<5 T, cmp3), low->3 (9<5 F, cmp4); high->6 (6>5 T, cmp5), high->5 (5>5 F, cmp6); low<high swap(9,5) -> [5, 3, 4, 5, 8, 9, 6, 7]
    # Iter 3: low->4 (8<5 F, cmp7); high->4 (8>5 T, cmp8), high->3 (5>5 F, cmp9); low(4)<high(3) F -> stop
    # Final swap(list[0], list[3]): [5, 3, 4, 5, 8, 9, 6, 7], q=3, cmp=9!
    assert out == "q=3 cmp=9 arr=5 3 4 5 8 9 6 7", out


def verify_p10():
    code = r"""
#include <stdio.h>
#define SWAP(x, y, t) ((t)=(x), (x)=(y), (y)=(t))
int partition(int list[], int left, int right) {
    int pivot = list[left], temp, low = left, high = right + 1;
    do {
        do low++; while (low <= right && list[low] < pivot);
        do high--; while (high >= left && list[high] > pivot);
        if (low < high) SWAP(list[low], list[high], temp);
    } while (low < high);
    SWAP(list[left], list[high], temp);
    return high;
}
void quick_sort(int list[], int left, int right) {
    printf("quick_sort(%d,%d)\n", left, right);
    if (left < right) {
        int q = partition(list, left, right);
        quick_sort(list, left, q - 1);
        quick_sort(list, q + 1, right);
    }
}
int main(void) {
    int a[9] = {5, 3, 8, 4, 9, 1, 6, 2, 7};
    quick_sort(a, 0, 8);
    return 0;
}
"""
    out, _ = run_c11("p10_test", code)
    lines = out.splitlines()
    assert lines[0] == "quick_sort(0,8)" and lines[1] == "quick_sort(0,3)", lines
    print("p10 (ch12-q17) OK (C11), first 5 calls:", lines[:5])


def verify_p11():
    code = r"""
#include <stdio.h>
int sorted[16];
void merge(int list[], int left, int mid, int right) {
    int i = left, j = mid + 1, k = left;
    while (i <= mid && j <= right)
        sorted[k++] = (list[i] <= list[j]) ? list[i++] : list[j++];
    while (i <= mid) sorted[k++] = list[i++];
    while (j <= right) sorted[k++] = list[j++];
    for (int l = left; l <= right; l++) list[l] = sorted[l];
}
void merge_sort(int list[], int left, int right) {
    printf("merge_sort(%d,%d)\n", left, right);
    if (left < right) {
        int mid = (left + right) / 2;
        merge_sort(list, left, mid);
        merge_sort(list, mid + 1, right);
        merge(list, left, mid, right);
    }
}
int main(void) {
    int a[8] = {27, 10, 12, 20, 25, 13, 15, 22};
    merge_sort(a, 0, 7);
    return 0;
}
"""
    out, _ = run_c11("p11_test", code)
    lines = out.splitlines()
    assert lines[:4] == ["merge_sort(0,7)", "merge_sort(0,3)", "merge_sort(0,1)", "merge_sort(0,0)"], lines
    print("p11 (ch12-q19) OK (C11), first 6 calls:", lines[:6])


if __name__ == "__main__":
    verify_p1()
    verify_p2()
    verify_p3()
    verify_p4()
    verify_p5()
    verify_p6()
    verify_p7()
    verify_p8()
    verify_p9()
    verify_p10()
    verify_p11()
    print("ALL 11 VERIFIED OK")
