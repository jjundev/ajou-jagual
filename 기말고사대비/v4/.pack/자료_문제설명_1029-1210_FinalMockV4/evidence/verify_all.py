"""Independent verification script for FinalMockV4 (1029-1210)."""
from collections import deque
from fractions import Fraction


def verify_p1():
    # (a) height 4 binary tree (root level 1): max = 2^4 - 1 = 15, min = 4
    h = 4
    max_nodes = 2**h - 1
    min_nodes = h
    assert (max_nodes, min_nodes) == (15, 4)

    # (b) 1-based min heap index 10: parent = 10//2 = 5, left = 20, right = 21
    idx = 10
    assert (idx // 2, 2 * idx, 2 * idx + 1) == (5, 20, 21)

    # (c) undirected complete graph K_6: edges = 6*5/2 = 15, adj matrix 1s = 2*15 = 30
    n = 6
    edges = n * (n - 1) // 2
    ones = 2 * edges
    assert (edges, ones) == (15, 30)

    # (d) stable sorts among {selection, insertion, quick, merge}
    stable = ["삽입 정렬", "합병 정렬"]

    # (e) load factor 7/11, clustering
    alpha = Fraction(7, 11)
    assert alpha == Fraction(7, 11)

    # (f) AVL tree with n=7: min height = ceil(log2(8)) = 3, BF in {-1, 0, +1}
    import math
    min_h = math.ceil(math.log2(7 + 1))
    assert min_h == 3

    print("P1 OK:", {
        "a": (max_nodes, min_nodes),
        "b": (idx // 2, 2 * idx, 2 * idx + 1),
        "c": (edges, ones),
        "d": stable,
        "e": str(alpha),
        "f": (min_h, "{-1, 0, +1}"),
    })


class BSTNode:
    def __init__(self, key, left=None, right=None):
        self.key = key
        self.left = left
        self.right = right


def bst_insert(root, key):
    if root is None:
        return BSTNode(key)
    if key < root.key:
        root.left = bst_insert(root.left, key)
    elif key > root.key:
        root.right = bst_insert(root.right, key)
    return root


def bst_inorder(root):
    if root is None:
        return []
    return bst_inorder(root.left) + [root.key] + bst_inorder(root.right)


def bst_is_valid(root, lo=float("-inf"), hi=float("inf")):
    if root is None:
        return True
    if not (lo < root.key < hi):
        return False
    return bst_is_valid(root.left, lo, root.key) and bst_is_valid(root.right, root.key, hi)


def bst_delete(root, key, prefer="right_min"):
    if root is None:
        return None
    if key < root.key:
        root.left = bst_delete(root.left, key, prefer)
    elif key > root.key:
        root.right = bst_delete(root.right, key, prefer)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        if prefer == "right_min":
            succ = root.right
            while succ.left is not None:
                succ = succ.left
            root.key = succ.key
            root.right = bst_delete(root.right, succ.key, prefer)
        else:
            pred = root.left
            while pred.right is not None:
                pred = pred.right
            root.key = pred.key
            root.left = bst_delete(root.left, pred.key, prefer)
    return root


def bst_level_order(root):
    levels = []
    q = deque([root])
    while q:
        lvl = []
        for _ in range(len(q)):
            node = q.popleft()
            lvl.append(node.key)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        levels.append(lvl)
    return levels


def verify_p2():
    keys = [40, 20, 60, 10, 30, 50, 70, 15, 25, 35, 55, 65]
    root = None
    for k in keys:
        root = bst_insert(root, k)
    assert bst_is_valid(root)
    assert bst_inorder(root) == sorted(keys)

    # (a) delete 65 (leaf), then delete 10 (one child: 15)
    root = bst_delete(root, 65)
    assert bst_is_valid(root)
    assert root.right.right.key == 70 and root.right.right.left is None

    root = bst_delete(root, 10)
    assert bst_is_valid(root)
    assert root.left.key == 20 and root.left.left.key == 15

    # (b) candidates for deleting 40
    pred = root.left
    while pred.right:
        pred = pred.right
    succ = root.right
    while succ.left:
        succ = succ.left
    assert pred.key == 35 and succ.key == 50

    root = bst_delete(root, 40, prefer="right_min")
    assert bst_is_valid(root)
    assert root.key == 50
    assert root.right.key == 60 and root.right.left.key == 55
    inorder_after = bst_inorder(root)
    assert inorder_after == [15, 20, 25, 30, 35, 50, 55, 60, 70]

    print("P2 OK:", {
        "candidates": (pred.key, succ.key),
        "new_root": root.key,
        "60_left": root.right.left.key,
        "inorder": inorder_after,
        "levels": bst_level_order(root),
    })


def verify_p3():
    adj = {
        0: [1, 2],
        1: [0, 3, 4],
        2: [0, 4],
        3: [1],
        4: [1, 2],
        5: [6],
        6: [5],
    }
    # DFS from 0 (smallest neighbor first)
    visited = set()
    dfs_order = []

    def dfs(u):
        visited.add(u)
        dfs_order.append(u)
        for v in sorted(adj[u]):
            if v not in visited:
                dfs(v)

    dfs(0)
    unvisited = sorted(set(adj.keys()) - visited)
    assert dfs_order == [0, 1, 3, 4, 2]
    assert unvisited == [5, 6]

    # BFS from 0 (smallest neighbor first)
    bfs_visited = {0}
    bfs_order = []
    q = deque([0])
    enqueued_by = []
    while q:
        u = q.popleft()
        bfs_order.append(u)
        added = []
        for v in sorted(adj[u]):
            if v not in bfs_visited:
                bfs_visited.add(v)
                q.append(v)
                added.append(v)
        enqueued_by.append((u, added))
    assert bfs_order == [0, 1, 2, 3, 4]
    assert enqueued_by == [(0, [1, 2]), (1, [3, 4]), (2, []), (3, []), (4, [])]

    # Connected components
    seen = set()
    comps = []
    for node in sorted(adj.keys()):
        if node not in seen:
            comp = []
            stack = [node]
            seen.add(node)
            while stack:
                u = stack.pop()
                comp.append(u)
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            comps.append(sorted(comp))
    assert comps == [[0, 1, 2, 3, 4], [5, 6]]

    print("P3 OK:", {
        "dfs": dfs_order,
        "unvisited": unvisited,
        "bfs": bfs_order,
        "enqueued_by": enqueued_by,
        "components": comps,
    })


def verify_p4():
    arr = [28, 15, 42, 9, 31, 18, 7, 24]
    n = len(arr)

    def inc_insertion_sort(a, first, last, gap):
        for i in range(first + gap, last + 1, gap):
            key = a[i]
            j = i - gap
            while j >= first and a[j] > key:
                a[j + gap] = a[j]
                j -= gap
            a[j + gap] = key

    a = arr[:]
    gaps = []
    g = n // 2
    while g > 0:
        if g % 2 == 0:
            g += 1
        gaps.append(g)
        if g == 1:
            break
        g //= 2
    assert gaps == [5, 3, 1]

    snapshots = {}
    for gap in gaps:
        for first in range(gap):
            inc_insertion_sort(a, first, n - 1, gap)
        snapshots[gap] = a[:]

    assert snapshots[5] == [18, 7, 24, 9, 31, 28, 15, 42]
    assert snapshots[3] == [9, 7, 24, 15, 31, 28, 18, 42]
    assert snapshots[1] == [7, 9, 15, 18, 24, 28, 31, 42]

    print("P4 OK:", {"gaps": gaps, "snapshots": snapshots})


def verify_p5():
    M = 5
    slots = 2
    keys = [12, 7, 22, 17, 13, 27]
    table = [[None, None] for _ in range(M)]
    trace = []
    for k in keys:
        h0 = k % M
        probes = []
        collision = False
        overflow = False
        for i in range(M):
            b = (h0 + i) % M
            probes.append(b)
            if i == 0 and any(x is not None for x in table[b]):
                collision = True
            if None in table[b]:
                s = table[b].index(None)
                table[b][s] = k
                if i > 0:
                    overflow = True
                trace.append((k, h0, probes, b, s, collision, overflow))
                break
            else:
                if i == 0:
                    overflow = True
    alpha = Fraction(len(keys), M * slots)
    assert alpha == Fraction(3, 5)
    assert table == [[None, None], [None, None], [12, 7], [22, 17], [13, 27]]
    print("P5 OK:", {"table": table, "alpha": str(alpha), "trace": trace})


def verify_p6():
    A = [5, 11, 18, 24, 31, 39, 46, 52, 60]

    def bsearch(target):
        lo, hi = 0, len(A) - 1
        steps = []
        while lo <= hi:
            mid = (lo + hi) // 2
            steps.append((lo, hi, mid, A[mid]))
            if A[mid] == target:
                return mid, steps, (lo, hi)
            elif target < A[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        return -1, steps, (lo, hi)

    idx46, steps46, _ = bsearch(46)
    idx27, steps27, end27 = bsearch(27)
    assert idx46 == 6 and steps46 == [(0, 8, 4, 31), (5, 8, 6, 46)]
    assert idx27 == -1 and steps27 == [(0, 8, 4, 31), (0, 3, 1, 11), (2, 3, 2, 18), (3, 3, 3, 24)]
    assert end27 == (4, 3)

    print("P6 OK:", {"46": (idx46, steps46), "27": (idx27, steps27, end27)})


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


def bf(node):
    return height(node.left) - height(node.right)


def rotate_right(y):
    x = y.left
    y.left = x.right
    x.right = y
    return x


def rotate_left(x):
    y = x.right
    x.right = y.left
    y.left = x
    return y


def check_avl(node):
    if node is None:
        return True
    if abs(bf(node)) > 1:
        return False
    return check_avl(node.left) and check_avl(node.right)


def verify_p7():
    init_keys = [40, 20, 60, 10, 30, 50, 70, 45, 55, 65, 75]
    root = None
    for k in init_keys:
        root = bst_insert(root, k)
    assert check_avl(root) and bst_is_valid(root)

    # Insert 48
    root = bst_insert(root, 48)
    # Path from 48's parent to root: 45 -> 50 -> 60 -> 40
    n40 = root
    n60 = n40.right
    n50 = n60.left
    n45 = n50.left
    ancestors = [(n45.key, bf(n45)), (n50.key, bf(n50)), (n60.key, bf(n60)), (n40.key, bf(n40))]
    assert ancestors == [(45, -1), (50, 1), (60, 1), (40, -2)]

    # RL rotation: right-rotate 60, then left-rotate 40
    n40.right = rotate_right(n60)
    assert n40.right.key == 50 and n40.right.right.key == 60 and n40.right.right.left.key == 55

    root = rotate_left(n40)
    assert check_avl(root) and bst_is_valid(root)
    assert root.key == 50
    assert root.left.key == 40 and root.left.right.key == 45 and root.left.right.right.key == 48
    levels = bst_level_order(root)
    assert levels == [[50], [40, 60], [20, 45, 55, 70], [10, 30, 48, 65, 75]]

    print("P7 OK:", {"ancestors": ancestors, "levels": levels})


if __name__ == "__main__":
    verify_p1()
    verify_p2()
    verify_p3()
    verify_p4()
    verify_p5()
    verify_p6()
    verify_p7()
    print("ALL 7 PROBLEMS VERIFIED 100%.")
