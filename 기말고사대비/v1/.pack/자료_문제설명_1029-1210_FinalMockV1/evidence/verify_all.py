#!/usr/bin/env python3
"""Independent verification script for FinalMockV1 (P1..P7)."""
import math
from collections import deque

print("=== P1 ===")
n = 15
print(f"(a) max_height={n}, min_height={int(math.floor(math.log2(n))) + 1}")
print(f"(b) parent={6 // 2}, right_child={2 * 6 + 1}")
print("(c) adj_matrix=O(n), adj_list=O(deg(v))")
print("(d) Merge Sort (stable, worst O(n log n))")
print(f"(e) alpha=8/11 ({8/11:.4f}), Primary Clustering")
print("(f) Sorted array; Uniform distribution for interpolation search")

print("\n=== P2: BST & Max Heap ===")
vals = [18, 25, 12, 30, 15, 22, 28]
class Node:
    def __init__(self, k): self.k, self.l, self.r, self.h = k, None, None, 1
def bst_ins(r, k):
    if not r: return Node(k)
    if k < r.k: r.l = bst_ins(r.l, k)
    else: r.r = bst_ins(r.r, k)
    return r
root = None
for v in vals: root = bst_ins(root, v)
def inorder(r): return [] if not r else inorder(r.l) + [r.k] + inorder(r.r)
def postorder(r): return [] if not r else postorder(r.l) + postorder(r.r) + [r.k]
def dump_tree(r):
    if not r: return []
    parts = ([f"L:{r.l.k}"] if r.l else []) + ([f"R:{r.r.k}"] if r.r else [])
    s = f"{r.k}({','.join(parts)})" if parts else f"{r.k}"
    return [s] + dump_tree(r.l) + dump_tree(r.r)
print("(a) BST:", dump_tree(root))
print("    inorder:", inorder(root))
print("    postorder:", postorder(root))

h = [None]
for v in vals:
    h.append(v)
    i = len(h) - 1
    while i > 1 and h[i] > h[i//2]:
        h[i], h[i//2] = h[i//2], h[i]
        i //= 2
print("(b) MaxHeap 1..7:", h[1:])
def heap_pop(h):
    ret = h[1]
    last = h.pop()
    if len(h) > 1:
        h[1] = last
        i = 1
        while True:
            l, r = 2*i, 2*i+1
            largest = i
            if l < len(h) and h[l] > h[largest]: largest = l
            if r < len(h) and h[r] > h[largest]: largest = r
            if largest == i: break
            h[i], h[largest] = h[largest], h[i]
            i = largest
    return ret
d1 = heap_pop(h); s1 = h[1:].copy()
d2 = heap_pop(h); s2 = h[1:].copy()
print(f"(c) del1={d1} -> {s1}; del2={d2} -> {s2}")

print("\n=== P3: Graph DFS/BFS & Dijkstra ===")
edges = [(0,1,4),(0,2,2),(1,3,5),(1,4,7),(2,3,1),(2,4,8),(3,5,6),(4,5,2)]
adj = {i: [] for i in range(6)}
for u,v,w in edges:
    adj[u].append((v,w)); adj[v].append((u,w))
for u in adj: adj[u].sort()
vis = set(); dfs_ord = []
def dfs(u):
    vis.add(u); dfs_ord.append(u)
    for v,_ in adj[u]:
        if v not in vis: dfs(v)
dfs(0)
q = deque([0]); vis2 = {0}; bfs_ord = []
while q:
    u = q.popleft(); bfs_ord.append(u)
    for v,_ in adj[u]:
        if v not in vis2: vis2.add(v); q.append(v)
print("(a) DFS(0):", dfs_ord, "| BFS(0):", bfs_ord)
INF = 10**9
dist = [INF]*6; dist[0] = 0; found = [False]*6; pick_order = []
for step in range(6):
    u = min((i for i in range(6) if not found[i]), key=lambda i: (dist[i], i))
    found[u] = True; pick_order.append(u)
    for v,w in adj[u]:
        if not found[v] and dist[u] + w < dist[v]:
            dist[v] = dist[u] + w
    print(f"    step {step+1}: pick {u}, dist={dist}")
print("(b) order:", pick_order, "final dist:", dist)

print("\n=== P4: Quick Sort ===")
def partition(arr, left, right):
    pivot = arr[left]; low = left; high = right + 1; swaps = []
    while True:
        low += 1
        while low <= right and arr[low] < pivot: low += 1
        high -= 1
        while high >= left and arr[high] > pivot: high -= 1
        if low < high:
            arr[low], arr[high] = arr[high], arr[low]
            swaps.append((low, high, arr.copy()))
        else: break
    arr[left], arr[high] = arr[high], arr[left]
    return high, swaps
a = [32, 15, 48, 22, 9, 41, 27, 18]
p1_idx, sw1 = partition(a, 0, len(a)-1)
print("(a) swaps:", sw1, "after:", a, "pivot_idx:", p1_idx)
p2_idx, sw2 = partition(a, 0, p1_idx - 1)
print("(b) swaps:", sw2, "after:", a, "pivot_idx:", p2_idx)

print("\n=== P5: Hashing (M=11) ===")
keys = [25, 14, 36, 47, 19, 30]
t1 = [None]*11; col1 = 0
for k in keys:
    h0 = k % 11; i = h0; c = 0
    while t1[i] is not None: c += 1; i = (i + 1) % 11
    t1[i] = k; col1 += c
print("(a) LP:", {i:v for i,v in enumerate(t1) if v is not None}, "col:", col1)
t2 = [None]*11; col2 = 0
for k in keys:
    h0 = k % 11; step = 7 - (k % 7); i = h0; c = 0
    while t2[i] is not None: c += 1; i = (h0 + c * step) % 11
    t2[i] = k; col2 += c
print("(b) DH:", {i:v for i,v in enumerate(t2) if v is not None}, "col:", col2)

print("\n=== P6: Binary vs Interpolation Search ===")
arr6 = [4, 12, 19, 27, 35, 44, 52, 61, 70, 84]; key6 = 52
lo, hi = 0, len(arr6)-1; bs_steps = []
while lo <= hi:
    mid = (lo + hi) // 2; bs_steps.append((lo, hi, mid, arr6[mid]))
    if arr6[mid] == key6: break
    elif arr6[mid] < key6: lo = mid + 1
    else: hi = mid - 1
print("(a) BS:", bs_steps, "count:", len(bs_steps))
lo, hi = 0, len(arr6)-1; is_steps = []
while lo <= hi and arr6[lo] <= key6 <= arr6[hi]:
    pos = lo + int((key6 - arr6[lo]) * (hi - lo) / (arr6[hi] - arr6[lo]))
    is_steps.append((lo, hi, pos, arr6[pos]))
    if arr6[pos] == key6: break
    elif arr6[pos] < key6: lo = pos + 1
    else: hi = pos - 1
print("(b) IS:", is_steps, "count:", len(is_steps))
pos_skew = 0 + int((52 - 4) * 9 / (10000 - 4))
print("(c) IS skewed pos:", pos_skew, "val:", arr6[pos_skew])

print("\n=== P7: AVL Tree ===")
def height(n): return 0 if not n else n.h
def upd(n): n.h = 1 + max(height(n.l), height(n.r)); return n
def bf(n): return 0 if not n else height(n.l) - height(n.r)
def rotR(y):
    x = y.l; T2 = x.r; x.r = y; y.l = T2; upd(y); upd(x); return x
def rotL(x):
    y = x.r; T2 = y.l; y.l = x; x.r = T2; upd(x); upd(y); return y
def avl_ins(n, k, log):
    if not n: return Node(k)
    if k < n.k: n.l = avl_ins(n.l, k, log)
    else: n.r = avl_ins(n.r, k, log)
    upd(n); b = bf(n)
    if b > 1 and k < n.l.k: log.append((k, n.k, b, "LL")); return rotR(n)
    if b < -1 and k > n.r.k: log.append((k, n.k, b, "RR")); return rotL(n)
    if b > 1 and k > n.l.k: log.append((k, n.k, b, "LR")); n.l = rotL(n.l); return rotR(n)
    if b < -1 and k < n.r.k: log.append((k, n.k, b, "RL")); n.r = rotR(n.r); return rotL(n)
    return n
r = None; all_logs = []
for k in [30, 40, 50, 20, 10, 25, 45]:
    log = []
    r = avl_ins(r, k, log)
    all_logs.extend(log)
print("(a) rotations:", all_logs)
print("(b) final AVL:", dump_tree(r), "all_bf_zero:", all(bf(nd) == 0 for nd in [r, r.l, r.r, r.l.l, r.l.r, r.r.l, r.r.r]))
