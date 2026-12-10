#!/usr/bin/env python3
"""Independent verification script for 1210 (Software_12 Search) review pack answers."""
from __future__ import annotations

import math
import subprocess
import tempfile
from collections import deque
from pathlib import Path


# ---------- BST & AVL helpers ----------
class Node:
    def __init__(self, key: int):
        self.key = key
        self.left: Node | None = None
        self.right: Node | None = None
        self.height = 1


def h(n: Node | None) -> int:
    return n.height if n else 0


def bf(n: Node | None) -> int:
    return h(n.left) - h(n.right) if n else 0


def update_h(n: Node) -> None:
    n.height = 1 + max(h(n.left), h(n.right))


def rotate_right(y: Node) -> Node:
    x = y.left
    assert x is not None
    t2 = x.right
    x.right = y
    y.left = t2
    update_h(y)
    update_h(x)
    return x


def rotate_left(x: Node) -> Node:
    y = x.right
    assert y is not None
    t2 = y.left
    y.left = x
    x.right = t2
    update_h(x)
    update_h(y)
    return y


def bst_insert(root: Node | None, key: int) -> Node:
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = bst_insert(root.left, key)
    else:
        root.right = bst_insert(root.right, key)
    update_h(root)
    return root


def avl_insert(root: Node | None, key: int, log: list[str]) -> Node:
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = avl_insert(root.left, key, log)
    else:
        root.right = avl_insert(root.right, key, log)
    update_h(root)
    b = bf(root)
    if b > 1 and root.left and key < root.left.key:
        log.append(f"insert {key}: LL at {root.key}")
        return rotate_right(root)
    if b < -1 and root.right and key > root.right.key:
        log.append(f"insert {key}: RR at {root.key}")
        return rotate_left(root)
    if b > 1 and root.left and key > root.left.key:
        log.append(f"insert {key}: LR at {root.key}")
        root.left = rotate_left(root.left)
        return rotate_right(root)
    if b < -1 and root.right and key < root.right.key:
        log.append(f"insert {key}: RL at {root.key}")
        root.right = rotate_right(root.right)
        return rotate_left(root)
    return root


def inorder(root: Node | None) -> list[int]:
    if not root:
        return []
    return inorder(root.left) + [root.key] + inorder(root.right)


def level_order(root: Node | None) -> list[int]:
    if not root:
        return []
    res, q = [], deque([root])
    while q:
        cur = q.popleft()
        res.append(cur.key)
        if cur.left:
            q.append(cur.left)
        if cur.right:
            q.append(cur.right)
    return res


def search_path(root: Node | None, key: int) -> list[int]:
    path = []
    cur = root
    while cur:
        path.append(cur.key)
        if key == cur.key:
            break
        cur = cur.left if key < cur.key else cur.right
    return path


def describe_tree(root: Node | None) -> str:
    if not root:
        return "empty"
    parts = []
    q = deque([root])
    while q:
        cur = q.popleft()
        if cur.left or cur.right:
            l = cur.left.key if cur.left else "-"
            r = cur.right.key if cur.right else "-"
            parts.append(f"{cur.key}(L:{l}, R:{r})")
        if cur.left:
            q.append(cur.left)
        if cur.right:
            q.append(cur.right)
    return "; ".join(parts)


# ---------- Max Heap helpers ----------
def max_heap_insert(heap: list[int], val: int) -> None:
    heap.append(val)
    i = len(heap) - 1
    while i > 0:
        p = (i - 1) // 2
        if heap[p] < heap[i]:
            heap[p], heap[i] = heap[i], heap[p]
            i = p
        else:
            break


def max_heap_delete(heap: list[int]) -> int:
    top = heap[0]
    last = heap.pop()
    if heap:
        heap[0] = last
        i, n = 0, len(heap)
        while True:
            l, r = 2 * i + 1, 2 * i + 2
            best = i
            if l < n and heap[l] > heap[best]:
                best = l
            if r < n and heap[r] > heap[best]:
                best = r
            if best == i:
                break
            heap[i], heap[best] = heap[best], heap[i]
            i = best
    return top


def heap_inorder(heap: list[int], i: int = 0) -> list[int]:
    if i >= len(heap):
        return []
    return heap_inorder(heap, 2 * i + 1) + [heap[i]] + heap_inorder(heap, 2 * i + 2)


# ---------- Search helpers ----------
def seq_search(arr: list[int], key: int) -> tuple[int, list[int]]:
    visited = []
    for i, v in enumerate(arr):
        visited.append(i)
        if v == key:
            return i, visited
    return -1, visited


def binary_search(arr: list[int], key: int) -> tuple[int, list[tuple[int, int, int, int]]]:
    low, high = 0, len(arr) - 1
    steps = []
    while low <= high:
        mid = (low + high) // 2
        steps.append((low, high, mid, arr[mid]))
        if arr[mid] == key:
            return mid, steps
        elif key < arr[mid]:
            high = mid - 1
        else:
            low = mid + 1
    return -1, steps


def interpolation_search(arr: list[int], key: int) -> tuple[int, list[tuple[int, int, int, int]]]:
    low, high = 0, len(arr) - 1
    steps = []
    while low <= high and arr[low] <= key <= arr[high]:
        if arr[high] == arr[low]:
            pos = low
        else:
            pos = int(((key - arr[low]) / (arr[high] - arr[low])) * (high - low) + low)
        steps.append((low, high, pos, arr[pos]))
        if arr[pos] == key:
            return pos, steps
        elif key < arr[pos]:
            high = pos - 1
        else:
            low = pos + 1
    return -1, steps


def main() -> None:
    print("=== P1: 2016-final-ljw-q3 ===")
    vals1 = [10, 20, 30, 40, 15, 35, 45]
    bst1 = None
    for v in vals1:
        bst1 = bst_insert(bst1, v)
    heap1: list[int] = []
    for v in vals1:
        max_heap_insert(heap1, v)
    print("1) BST:", describe_tree(bst1), "| level:", level_order(bst1))
    print("2) MaxHeap:", heap1)
    print("3) Inorder BST:", inorder(bst1), "| Heap:", heap_inorder(heap1))
    hcopy = list(heap1)
    del_steps = []
    while hcopy:
        d = max_heap_delete(hcopy)
        del_steps.append((d, list(hcopy)))
    print("4) Heap deletes:", del_steps)
    avl1, log1 = None, []
    for v in vals1:
        avl1 = avl_insert(avl1, v, log1)
    print("5) AVL rotations:", log1)
    print("   AVL tree:", describe_tree(avl1), "| level:", level_order(avl1))
    assert level_order(avl1) == [20, 10, 35, 15, 30, 40, 45]

    print("\n=== P2: 2016-final-ljw-q7 ===")
    arr2 = list(range(1, 21))
    idx_b, steps_b = binary_search(arr2, 19)
    idx_i, steps_i = interpolation_search(arr2, 19)
    print(f"Binary search: idx={idx_b}, count={len(steps_b)}, steps={steps_b}")
    print(f"Interpolation search: idx={idx_i}, count={len(steps_i)}, steps={steps_i}")
    assert len(steps_b) == 4 and len(steps_i) == 1

    print("\n=== P3: 2015-ljw-q1 ===")
    y, z = 3, 3
    expr_val = (-y - 6 * 3) / z + 2
    print(f"1-2) (-y - 6*3)/z + 2 with y=3, z=3 -> {expr_val}")
    assert expr_val == -5

    print("\n=== P4: 2017-final2-q7 ===")
    vals4 = [60, 50, 20, 80, 90, 70, 55, 10, 40, 35]
    bst4 = None
    for v in vals4:
        bst4 = bst_insert(bst4, v)
    avl4, log4 = None, []
    for v in vals4:
        avl4 = avl_insert(avl4, v, log4)
    print("(a) BST:", describe_tree(bst4), "| path(35):", search_path(bst4, 35))
    print("(b) AVL rotations:", log4)
    print("    AVL:", describe_tree(avl4), "| level:", level_order(avl4), "| path(35):", search_path(avl4, 35))
    assert search_path(bst4, 35) == [60, 50, 20, 40, 35]
    assert search_path(avl4, 35) == [60, 40, 20, 35]

    print("\n=== P5: 2017-final-kdh-q6 ===")
    vals5 = [55, 3, 7, 72, 9, 16]
    bst5 = None
    for v in vals5:
        bst5 = bst_insert(bst5, v)
    avl5, log5 = None, []
    for v in vals5:
        avl5 = avl_insert(avl5, v, log5)
    print("(a) BST:", describe_tree(bst5), "| level:", level_order(bst5), "| path(16):", search_path(bst5, 16))
    print("(b) AVL rotations:", log5)
    print("    AVL:", describe_tree(avl5), "| level:", level_order(avl5), "| path(16):", search_path(avl5, 16))
    assert search_path(bst5, 16) == [55, 3, 7, 9, 16]
    assert search_path(avl5, 16) == [9, 55, 16]
    assert level_order(avl5) == [9, 7, 55, 3, 16, 72]

    print("\n=== P7: lecture-s12-p4-seq-search2 (C11 compile & run) ===")
    c_src = r"""
#include <stdio.h>
int list[6] = {9, 5, 8, 3, 7, 0};
int seq_search2(int key, int low, int high) {
    int i;
    list[high+1] = key;
    for(i=low; list[i] != key; i++)
        ;
    if(i==(high+1)) return -1;
    else return i;
}
int main(void) {
    printf("key=8 -> %d\n", seq_search2(8, 0, 4));
    printf("key=2 -> %d\n", seq_search2(2, 0, 4));
    printf("key=7 -> %d\n", seq_search2(7, 0, 4));
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as td:
        c_file = Path(td) / "seq_search2.c"
        exe = Path(td) / "seq_search2"
        c_file.write_text(c_src, encoding="utf-8")
        subprocess.run(["cc", "-std=c11", "-Wall", "-o", str(exe), str(c_file)], check=True)
        out = subprocess.check_output([str(exe)], text=True)
        print(out.strip())
        assert "key=8 -> 2" in out and "key=2 -> -1" in out and "key=7 -> 4" in out

    print("\n=== P8: lecture-s12-p7-indexed-search ===")
    main_list = [3, 9, 15, 22, 31, 55, 67, 88, 89, 91]
    index_table = [(0, 3), (3, 22), (6, 67)]
    key = 55
    idx_cmp = 0
    low, high = 0, len(main_list) - 1
    for i in range(len(index_table)):
        idx_cmp += 1
        if i + 1 < len(index_table) and index_table[i][1] <= key < index_table[i + 1][1]:
            low = index_table[i][0]
            high = index_table[i + 1][0] - 1
            break
    # Also trace scanning index table entries 3, 22, 67 (3 comparisons) then main_list[3..5] (22, 31, 55) or [4..5] (31, 55)
    sub_found = None
    sub_steps = []
    for pos in range(low, high + 1):
        sub_steps.append((pos, main_list[pos]))
        if main_list[pos] == key:
            sub_found = pos
            break
    print(f"Index interval for key={key}: low={low}, high={high}, sub_steps={sub_steps}, found={sub_found}")
    assert low == 3 and high == 5 and sub_found == 5

    print("\n=== P9: textbook-ch13-q02 ===")
    arr9 = [8, 11, 12, 15, 16, 19, 20, 23, 25, 28, 29, 31, 33, 35, 38, 40]
    s_idx, s_vis = seq_search(arr9, 28)
    b_idx, b_steps = binary_search(arr9, 28)
    i_idx, i_steps = interpolation_search(arr9, 28)
    print(f"(1) Sequential: idx={s_idx}, count={len(s_vis)}, visited={s_vis}")
    print(f"(2) Binary: idx={b_idx}, count={len(b_steps)}, steps={b_steps}")
    print(f"(3) Interpolation: idx={i_idx}, count={len(i_steps)}, steps={i_steps}")
    assert s_idx == 9 and len(s_vis) == 10
    assert b_idx == 9 and len(b_steps) == 3
    assert i_idx == 9 and len(i_steps) == 1

    print("\n=== P10: textbook-ch13-q04 ===")
    n10 = 100_000_000
    worst_cmp = math.floor(math.log2(n10)) + 1
    # Verify exact worst-case step count on size 100,000,000 by simulating binary search for a missing key > max
    lo, hi, cnt = 0, n10 - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        cnt += 1
        lo = mid + 1
    print(f"n={n10:,}, floor(log2(n))+1 = {worst_cmp}, simulated worst-case comparisons = {cnt}")
    assert worst_cmp == cnt == 27

    print("\n=== S12 p15 lecture AVL example verification ===")
    vals_lec = [7, 8, 9, 2, 1, 5, 3, 6, 4]
    avl_lec, log_lec = None, []
    for v in vals_lec:
        avl_lec = avl_insert(avl_lec, v, log_lec)
    print("S12 p15 rotations:", log_lec)
    print("S12 p15 final AVL:", describe_tree(avl_lec), "| level:", level_order(avl_lec))

    print("\nALL VERIFICATIONS PASSED!")


if __name__ == "__main__":
    main()
