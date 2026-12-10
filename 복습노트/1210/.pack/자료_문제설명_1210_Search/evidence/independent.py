#!/usr/bin/env python3
"""Independent verification for 1210 Search problem-explain (P1-P12)."""
import math
import subprocess
import tempfile
from pathlib import Path


# --- Tree / Heap / AVL helpers ---
class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.h = 1


def bst_insert(root, key):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = bst_insert(root.left, key)
    else:
        root.right = bst_insert(root.right, key)
    return root


def bst_search_path(root, key):
    path = []
    cur = root
    while cur is not None:
        path.append(cur.key)
        if key == cur.key:
            return path
        cur = cur.left if key < cur.key else cur.right
    return path


def inorder(root):
    if root is None:
        return []
    return inorder(root.left) + [root.key] + inorder(root.right)


def level_order(root):
    if root is None:
        return []
    q, out = [root], []
    while q:
        n = q.pop(0)
        out.append(n.key)
        if n.left:
            q.append(n.left)
        if n.right:
            q.append(n.right)
    return out


def height(n):
    return n.h if n else 0


def update_h(n):
    n.h = 1 + max(height(n.left), height(n.right))


def bf(n):
    return height(n.left) - height(n.right) if n else 0


def rot_right(y):
    x = y.left
    t2 = x.right
    x.right = y
    y.left = t2
    update_h(y)
    update_h(x)
    return x


def rot_left(x):
    y = x.right
    t2 = y.left
    y.left = x
    x.right = t2
    update_h(x)
    update_h(y)
    return y


def avl_insert(root, key, log):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = avl_insert(root.left, key, log)
    else:
        root.right = avl_insert(root.right, key, log)
    update_h(root)
    b = bf(root)
    if b > 1 and key < root.left.key:
        log.append((key, root.key, "LL"))
        return rot_right(root)
    if b < -1 and key > root.right.key:
        log.append((key, root.key, "RR"))
        return rot_left(root)
    if b > 1 and key > root.left.key:
        log.append((key, root.key, "LR"))
        root.left = rot_left(root.left)
        return rot_right(root)
    if b < -1 and key < root.right.key:
        log.append((key, root.key, "RL"))
        root.right = rot_right(root.right)
        return rot_left(root)
    return root


def max_heap_insert(arr, key):
    arr.append(key)
    i = len(arr) - 1
    while i > 0:
        p = (i - 1) // 2
        if arr[i] > arr[p]:
            arr[i], arr[p] = arr[p], arr[i]
            i = p
        else:
            break


def max_heap_delete(arr):
    top = arr[0]
    last = arr.pop()
    if arr:
        arr[0] = last
        i = 0
        n = len(arr)
        while True:
            l, r = 2 * i + 1, 2 * i + 2
            big = i
            if l < n and arr[l] > arr[big]:
                big = l
            if r < n and arr[r] > arr[big]:
                big = r
            if big != i:
                arr[i], arr[big] = arr[big], arr[i]
                i = big
            else:
                break
    return top


def heap_inorder(arr, i=0):
    if i >= len(arr):
        return []
    return heap_inorder(arr, 2 * i + 1) + [arr[i]] + heap_inorder(arr, 2 * i + 2)


def binary_search_trace(arr, target):
    low, high = 0, len(arr) - 1
    steps = []
    while low <= high:
        mid = (low + high) // 2
        steps.append((low, high, mid, arr[mid]))
        if arr[mid] == target:
            return steps, True
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return steps, False


def interpolation_search_trace(arr, target):
    low, high = 0, len(arr) - 1
    steps = []
    while low <= high and arr[low] <= target <= arr[high]:
        if arr[high] == arr[low]:
            pos = low
        else:
            pos = int((target - arr[low]) * (high - low) / (arr[high] - arr[low]) + low)
        steps.append((low, high, pos, arr[pos]))
        if arr[pos] == target:
            return steps, True
        elif arr[pos] < target:
            low = pos + 1
        else:
            high = pos - 1
    return steps, False


def main():
    # P1
    nums1 = [10, 20, 30, 40, 15, 35, 45]
    bst1 = None
    for x in nums1:
        bst1 = bst_insert(bst1, x)
    heap1 = []
    heap_steps = []
    for x in nums1:
        max_heap_insert(heap1, x)
        heap_steps.append((x, list(heap1)))
    p1_in_bst = inorder(bst1)
    p1_in_heap = heap_inorder(heap1)
    assert p1_in_bst == [10, 15, 20, 30, 35, 40, 45]
    assert heap1 == [45, 30, 40, 10, 15, 20, 35]
    assert p1_in_heap == [10, 30, 15, 45, 20, 40, 35]

    del_steps = []
    h_copy = list(heap1)
    while h_copy:
        v = max_heap_delete(h_copy)
        del_steps.append((v, list(h_copy)))
    assert del_steps == [
        (45, [40, 30, 35, 10, 15, 20]),
        (40, [35, 30, 20, 10, 15]),
        (35, [30, 15, 20, 10]),
        (30, [20, 15, 10]),
        (20, [15, 10]),
        (15, [10]),
        (10, []),
    ]

    avl1 = None
    avl1_log = []
    for x in nums1:
        avl1 = avl_insert(avl1, x, avl1_log)
    assert avl1_log == [(30, 10, "RR"), (35, 30, "RL")]
    assert level_order(avl1) == [20, 10, 35, 15, 30, 40, 45]
    print("P1 PASS:", {"heap": heap1, "in_bst": p1_in_bst, "in_heap": p1_in_heap, "avl_rot": avl1_log, "avl_lvl": level_order(avl1)})

    # P2
    arr2 = list(range(1, 21))
    b2, ok_b2 = binary_search_trace(arr2, 19)
    i2, ok_i2 = interpolation_search_trace(arr2, 19)
    assert ok_b2 and len(b2) == 4 and [s[2] for s in b2] == [9, 14, 17, 18]
    assert ok_i2 and len(i2) == 1 and i2[0][2] == 18
    print("P2 PASS:", {"binary": b2, "interp": i2})

    # P3
    y, z = 3, 3
    expr_val = ((-y) - (6 * 3)) / z + 2
    assert expr_val == -5.0
    print("P3 PASS:", {"expr_val": expr_val})

    # P4
    nums4 = [60, 50, 20, 80, 90, 70, 55, 10, 40, 35]
    bst4 = None
    avl4 = None
    avl4_log = []
    for x in nums4:
        bst4 = bst_insert(bst4, x)
        avl4 = avl_insert(avl4, x, avl4_log)
    assert bst_search_path(bst4, 35) == [60, 50, 20, 40, 35]
    assert avl4_log == [(20, 60, "LL"), (90, 60, "RR"), (70, 50, "RL"), (35, 50, "LR")]
    assert level_order(avl4) == [60, 40, 80, 20, 50, 70, 90, 10, 35, 55]
    assert bst_search_path(avl4, 35) == [60, 40, 20, 35]
    print("P4 PASS:", {"bst_path": bst_search_path(bst4, 35), "avl_rot": avl4_log, "avl_lvl": level_order(avl4), "avl_path": bst_search_path(avl4, 35)})

    # P5
    nums5 = [55, 3, 7, 72, 9, 16]
    bst5 = None
    avl5 = None
    avl5_log = []
    for x in nums5:
        bst5 = bst_insert(bst5, x)
        avl5 = avl_insert(avl5, x, avl5_log)
    assert bst_search_path(bst5, 16) == [55, 3, 7, 9, 16]
    assert avl5_log == [(7, 55, "LR"), (16, 7, "RL")]
    assert level_order(avl5) == [9, 7, 55, 3, 16, 72]
    assert bst_search_path(avl5, 16) == [9, 55, 16]
    print("P5 PASS:", {"bst_path": bst_search_path(bst5, 16), "avl_rot": avl5_log, "avl_lvl": level_order(avl5), "avl_path": bst_search_path(avl5, 16)})

    # P7: compile and execute C seq_search2
    c_src = r'''
#include <stdio.h>
int list[6] = {9, 5, 8, 3, 7, 0};
int seq_search2(int key, int low, int high)
{
    int i;
    list[high+1] = key;
    for(i=low; list[i] != key; i++)
        ;
    if(i==(high+1)) return -1;
    else     return i;
}
int main(void) {
    printf("k8=%d k2=%d\n", seq_search2(8, 0, 4), seq_search2(2, 0, 4));
    return 0;
}
'''
    with tempfile.TemporaryDirectory() as td:
        cfile = Path(td) / "p7.c"
        exe = Path(td) / "p7"
        cfile.write_text(c_src, encoding="utf-8")
        subprocess.run(["clang", "-Wall", "-Wextra", "-std=c11", str(cfile), "-o", str(exe)], check=True)
        out = subprocess.check_output([str(exe)], text=True).strip()
    assert out == "k8=2 k2=-1"
    print("P7 PASS (C compiled & run):", out)

    # P8
    main_list = [3, 9, 15, 22, 31, 55, 67, 88, 89, 91]
    index_table = [(0, 3), (3, 22), (6, 67)]
    key8 = 55
    low8, high8 = None, None
    for idx in range(len(index_table) - 1):
        if index_table[idx][1] <= key8 < index_table[idx + 1][1]:
            low8 = index_table[idx][0]
            high8 = index_table[idx + 1][0] - 1
            break
    assert (low8, high8) == (3, 5)
    found8 = [i for i in range(low8, high8 + 1) if main_list[i] == key8]
    assert found8 == [5]
    print("P8 PASS:", {"range": (low8, high8), "found": found8[0]})

    # P9
    arr9 = [8, 11, 12, 15, 16, 19, 20, 23, 25, 28, 29, 31, 33, 35, 38, 40]
    seq9_cnt = arr9.index(28) + 1
    b9, ok_b9 = binary_search_trace(arr9, 28)
    i9, ok_i9 = interpolation_search_trace(arr9, 28)
    assert seq9_cnt == 10
    assert ok_b9 and len(b9) == 3 and [s[2] for s in b9] == [7, 11, 9]
    assert ok_i9 and len(i9) == 1 and i9[0][2] == 9
    print("P9 PASS:", {"seq": seq9_cnt, "binary": b9, "interp": i9})

    # P10
    n10 = 100_000_000
    assert 2**26 < n10 < 2**27
    worst10 = math.floor(math.log2(n10)) + 1
    # Simulate worst-case binary search (target > max)
    lo, hi, cnt = 0, n10 - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        cnt += 1
        lo = mid + 1
    assert worst10 == 27 and cnt == 27
    print("P10 PASS:", {"2^26": 2**26, "2^27": 2**27, "worst_formula": worst10, "worst_sim": cnt})


if __name__ == "__main__":
    main()
