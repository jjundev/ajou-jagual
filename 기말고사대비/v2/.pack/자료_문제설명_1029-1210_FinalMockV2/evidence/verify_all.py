"""기말 예상 모의고사 v2 독립 검산 (P1~P7)."""
import heapq, math

print("== P1")
h = 5
print("(a) 높이 5 이진 트리 노드 수 최소/최대:", h, 2**h - 1)
print("(b) 우선순위 큐 삭제: 순서 없는 배열 O(n), 힙 O(log n) (정리노트 1109 표)")
n = 6
print("(c) K6 간선 수:", n*(n-1)//2, "신장 트리 간선 수:", n-1)
print("(d) 비교 없는 정렬: 기수 정렬, 버킷=큐")
print("(e) 체이닝 alpha = 10/7 =", 10/7)
print("(f) n=1000 이진 탐색 최악 비교:", math.floor(math.log2(1000)) + 1, "순차 최악:", 1000)
# 이진 탐색 최악 직접 시뮬레이션
def bs_cnt(n, key):
    lo, hi, c = 0, n-1, 0
    while lo <= hi:
        mid = (lo+hi)//2; c += 1
        if key == mid: return c
        if key < mid: hi = mid-1
        else: lo = mid+1
    return c
print("    시뮬레이션 최악(성공):", max(bs_cnt(1000, k) for k in range(1000)))

print("== P2 Huffman")
freq = {'A': 2, 'B': 7, 'C': 10, 'D': 13, 'E': 18, 'F': 25}
pq = [(f, c, 0) for c, f in freq.items()]
heapq.heapify(pq)
depth = {c: 0 for c in freq}
members = {c: [c] for c in freq}
internal = []
step = 0
while len(pq) > 1:
    a = heapq.heappop(pq); b = heapq.heappop(pq)
    step += 1
    name = a[1] + b[1]
    members[name] = members[a[1]] + members[b[1]]
    for c in members[name]: depth[c] += 1
    s = a[0] + b[0]; internal.append(s)
    heapq.heappush(pq, (s, name, 0))
    print(f"  단계{step}: {a[0]}({a[1]}) + {b[0]}({b[1]}) = {s}  남은: {sorted(x[0] for x in pq)}")
    assert len(set(x[0] for x in pq)) == len(pq), "동률 발생"
total = sum(freq[c]*depth[c] for c in freq)
print("  코드 길이:", depth)
print("  총 비트:", total, "내부 노드 합:", sum(internal), "고정 3비트:", 3*sum(freq.values()), "절약:", 3*sum(freq.values()) - total)
assert total == sum(internal)

print("== P3 MST")
E = [('a','b',7),('a','c',3),('b','c',5),('b','d',9),('c','e',4),('d','e',6),('b','e',8),('d','f',2),('e','g',10),('f','g',11),('d','g',12)]
def kruskal(E):
    par = {v: v for e in E for v in e[:2]}
    def find(x):
        while par[x] != x: x = par[x]
        return x
    acc, rej = [], []
    for u, v, w in sorted(E, key=lambda e: e[2]):
        if len(acc) == len(par) - 1: break
        ru, rv = find(u), find(v)
        if ru == rv: rej.append((u, v, w))
        else: par[ru] = rv; acc.append((u, v, w))
    return acc, rej
acc, rej = kruskal(E)
print("  Kruskal 채택:", acc, "합:", sum(w for *_, w in acc)); print("  기각:", rej)
def prim(E, s):
    T = {s}; order = []; nV = len({v for e in E for v in e[:2]})
    while len(T) < nV:
        cand = [(w, u, v) for u, v, w in E if (u in T) != (v in T)]
        w, u, v = min(cand)
        new = v if u in T else u
        frm = u if u in T else v
        T.add(new); order.append((frm, new, w))
    return order
po = prim(E, 'a')
print("  Prim(a):", po, "합:", sum(w for *_, w in po))
assert sorted(w for *_, w in po) == sorted(w for *_, w in acc)
E2 = [(u, v, 13 if (u, v) == ('e', 'g') else w) for u, v, w in E]
acc2, _ = kruskal(E2)
print("  (e,g)=13 변경 후:", acc2, "합:", sum(w for *_, w in acc2))

print("== P4 Merge sort")
arr = [38, 14, 51, 7, 29, 62, 3, 45]
def merge(a, l, m, r):
    i, j, out, c = l, m+1, [], 0
    while i <= m and j <= r:
        c += 1
        if a[i] <= a[j]: out.append(a[i]); i += 1
        else: out.append(a[j]); j += 1
    out += a[i:m+1] + a[j:r+1]
    a[l:r+1] = out
    return c
def msort(a, l, r, log):
    if l < r:
        m = (l+r)//2
        msort(a, l, m, log); msort(a, m+1, r, log)
        c = merge(a, l, m, r)
        log.append((l, m, r, c, a[:]))
log = []; a = arr[:]; msort(a, 0, 7, log)
for l, m, r, c, st in log: print(f"  merge({l},{m},{r}) 비교 {c}회 -> {st}")
assert a == sorted(arr)
# 크기별 패스 상태
b = arr[:]
for size in (1, 2, 4):
    tot = 0
    for l in range(0, 8, 2*size):
        tot += merge(b, l, l+size-1, l+2*size-1)
    print(f"  부분 배열 크기 {2*size} 합병 후: {b} (비교 {tot}회)")

print("== P5 Hash")
M = 11; keys = [23, 34, 45, 16, 12, 27]
T = [None]*M; coll = 0; probes = {}
for k in keys:
    i = 0; seq = []
    while True:
        p = (k % M + i*i) % M; seq.append(p)
        if T[p] is None: T[p] = k; break
        coll += 1; i += 1
    probes[k] = seq
    print(f"  {k}: h={k%M}, 조사 {seq}")
print("  이차 조사 테이블:", {i: v for i, v in enumerate(T) if v is not None}, "충돌:", coll)
chain = {}
for k in keys: chain.setdefault(k % M, []).append(k)
print("  체이닝:", chain)
print("  27 탐색: 이차 조사 버킷", probes[27], len(probes[27]), "회 / 체이닝 비교", chain[27 % M].index(27) + 1, "회")
print("  12 탐색: 이차 조사", len(probes[12]), "회 / 체이닝", chain[12 % M].index(12) + 1, "회")
print("  alpha =", len(keys), "/", M)

print("== P6 Indexed sequential")
L = [3, 8, 14, 19, 25, 31, 38, 44, 52, 60, 67, 75]; n = len(L); gap = 4
idx = [(L[i], i) for i in range(0, n, gap)]
print("  인덱스 테이블 (key, index):", idx)
def search_index(key):
    if key < L[0] or key > L[-1]: return -1, None, []
    for i in range(len(idx)):
        if i + 1 < len(idx) and idx[i][0] <= key < idx[i+1][0]: break
    else: i = len(idx)
    if i == len(idx): low, high = idx[-1][1], n-1
    else: low, high = idx[i][1], idx[i+1][1] - 1
    seen = []
    for j in range(low, high+1):
        seen.append(L[j])
        if L[j] == key: return j, (low, high), seen
    return -1, (low, high), seen
for key in (44, 58):
    r, rng, seen = search_index(key)
    full = (L.index(key) + 1) if key in L else n
    print(f"  key={key}: 구간 {rng}, 비교 {seen} ({len(seen)}회), 반환 {r}, 전체 순차 탐색 {full}회")

print("== P7 AVL")
class N:
    def __init__(s, k): s.k, s.l, s.r = k, None, None
def ht(t): return 0 if t is None else 1 + max(ht(t.l), ht(t.r))
def bf(t): return ht(t.l) - ht(t.r)
def show(t):
    if t is None: return ""
    if not t.l and not t.r: return str(t.k)
    parts = []
    if t.l: parts.append("L:" + show(t.l))
    if t.r: parts.append("R:" + show(t.r))
    return f"{t.k}(" + ", ".join(parts) + ")"
def rotR(a): b = a.l; a.l = b.r; b.r = a; return b
def rotL(a): b = a.r; a.r = b.l; b.l = a; return b
def bfs_all(t, out):
    if t: bfs_all(t.l, out); out[t.k] = bf(t); bfs_all(t.r, out)
    return out
events = []
def ins(t, k):
    if t is None: return N(k)
    if k < t.k: t.l = ins(t.l, k)
    else: t.r = ins(t.r, k)
    b = bf(t)
    if b == 2:
        if k < t.l.k: events.append((k, t.k, b, "LL")); return rotR(t)
        events.append((k, t.k, b, "LR")); t.l = rotL(t.l); return rotR(t)
    if b == -2:
        if k > t.r.k: events.append((k, t.k, b, "RR")); return rotL(t)
        events.append((k, t.k, b, "RL")); t.r = rotR(t.r); return rotL(t)
    return t
def plain(t, k):
    if t is None: return N(k)
    if k < t.k: t.l = plain(t.l, k)
    else: t.r = plain(t.r, k)
    return t
root = None
for k in (50, 30, 70, 20, 40): root = plain(root, k)
print("  초기:", show(root), "BF:", bfs_all(root, {}))
for k in (45, 80, 75, 90):
    # 회전 전 BF (삽입만 한 상태) 를 따로 계산
    import copy
    tmp = plain(copy.deepcopy(root), k)
    pre = bfs_all(tmp, {})
    n0 = len(events)
    root = ins(root, k)
    ev = events[n0:] or "회전 없음"
    print(f"  {k} 삽입 직후 BF {pre} -> {ev} -> {show(root)}")
    assert all(abs(v) <= 1 for v in bfs_all(root, {}).values())
print("  최종:", show(root), "BF:", bfs_all(root, {}), "높이:", ht(root))
