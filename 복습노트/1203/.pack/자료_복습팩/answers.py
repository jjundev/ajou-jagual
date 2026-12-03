"""1203 복습팩 정답 재계산 (저장소를 변경하지 않는다).

실행: python answers.py  → 문항별 결과를 출력하고 기대값과 다르면 AssertionError.
퀵 정렬은 S9 p24·p26 의 quick_sort/partition 을 그대로 옮겼다(do-while 은 while True + break).
C11 대조는 work/quick.c (gcc -std=c11 -Wall) 결과와 같다.
"""
import heapq


# ---------- 강의 코드(S9 p24, p26) 그대로 ----------
def partition(lst, left, right, log=None, stats=None):
    low, high = left, right + 1
    pivot = lst[left]
    first = True
    while True:  # do { ... } while(low<high);
        while True:  # do low++; while(low<=right && list[low]<pivot);
            low += 1
            if not low <= right:
                break
            if stats is not None:
                stats["cmp"] += 1
            if not lst[low] < pivot:
                break
        while True:  # do high--; while(high>=left && list[high]>pivot);
            high -= 1
            if not high >= left:
                break
            if stats is not None:
                stats["cmp"] += 1
            if not lst[high] > pivot:
                break
        if first and log is not None:
            log.append(("first-stop", low, high))
            first = False
        if low < high:
            lst[low], lst[high] = lst[high], lst[low]
            if log is not None:
                log.append(("swap", low, high, lst[:]))
        if not low < high:
            break
    lst[left], lst[high] = lst[high], lst[left]
    return high


def quick_sort(lst, left, right, calls=None, stats=None):
    if left < right:
        q = partition(lst, left, right, stats=stats)
        if calls is not None:
            calls.append((left, right, q, lst[:]))
        quick_sort(lst, left, q - 1, calls, stats)
        quick_sort(lst, q + 1, right, calls, stats)


# ---------- p1 2016-final-ljw-q1 ----------
def verify_p1():
    # 1) 코드: key 를 왼쪽 정렬 구간에 끼워 넣는다 → 삽입 정렬. 정렬된 입력이면 안쪽 루프 비교 1번씩.
    def ins(a):
        a = a[:]; cmp = 0; mv = 0
        for i in range(1, len(a)):
            key = a[i]; j = i - 1
            while j >= 0:
                cmp += 1
                if a[j] > key:
                    a[j + 1] = a[j]; mv += 1; j -= 1
                else:
                    break
            a[j + 1] = key
        return a, cmp, mv
    n = 8
    assert ins(list(range(n)))[1] == n - 1          # 최선 O(n)
    assert ins(list(range(n, 0, -1)))[1] == n * (n - 1) // 2  # 최악 O(n^2)
    # 2) 선택·버블(S9 p12, flag 없음)은 입력과 관계없이 비교 n(n-1)/2 로 일정
    import itertools, random
    def sel_cmp(a):
        a = a[:]; c = 0
        for i in range(len(a) - 1):
            m = i
            for j in range(i + 1, len(a)):
                c += 1
                if a[j] < a[m]: m = j
            a[i], a[m] = a[m], a[i]
        return c
    def bub_cmp(a):
        a = a[:]; c = 0
        for i in range(len(a) - 1, 0, -1):
            for j in range(i):
                c += 1
                if a[j] > a[j + 1]: a[j], a[j + 1] = a[j + 1], a[j]
        return c
    for p in itertools.permutations(range(6)):
        assert sel_cmp(list(p)) == bub_cmp(list(p)) == 15
    return ("1) 삽입 정렬(insertion sort). 장점: 이미 정렬된(거의 정렬된) 입력이면 비교가 n-1번으로 O(n), 안정 정렬. "
            "단점: 평균·최악 O(n^2)이고 레코드가 크면 이동이 많아 불리하다. "
            "2) ① 선택 정렬과 버블 정렬, O(n^2) ② 힙(히프) 정렬과 합병 정렬, O(n log n)")


# ---------- p2 lecture-s09-p26-partition-init ----------
P2 = [6, 2, 9, 4, 1, 8, 3, 7]


def verify_p2():
    a = P2[:]; log = []
    q = partition(a, 0, len(a) - 1, log=log)
    first = log[0]
    swaps = [e for e in log if e[0] == "swap"]
    assert first == ("first-stop", 2, 6), first
    assert [s[1:3] for s in swaps] == [(2, 6)]
    assert q == 4 and a == [1, 2, 3, 4, 6, 8, 9, 7]
    # high = right 로 시작했다면 첫 do 에서 바로 high-- 되어 list[right]=7 을 한 번도 검사하지 않는다
    b = P2[:]
    lo, hi = 0, len(b) - 1  # 잘못된 초기값을 흉내: 마지막 원소를 구간 밖으로 둔 것과 같다
    qq = partition(b, 0, len(b) - 2)
    assert b[-1] == 7 and b[:-1] == [1, 2, 3, 4, 6, 8, 9]  # 7 이 피벗 6 의 오른쪽에 그대로 남아 비교되지 않음
    return first, swaps, q, a


# ---------- p3 lecture-s09-p29-quick-worst ----------
def verify_p3():
    a = list(range(1, 10)); calls = []; st = {"cmp": 0}
    quick_sort(a, 0, 8, calls, st)
    first = calls[0]
    assert first[2] == 0  # 피벗 1 은 제자리, q = 0
    parts = len(calls)
    assert parts == 8
    # 균등 분할(최선) 비교: 7 개짜리 균형 입력
    b = [4, 1, 3, 2, 6, 5, 7]; c2 = []; st2 = {"cmp": 0}
    quick_sort(b, 0, 6, c2, st2)
    return first, parts, st["cmp"], [(l, r, q) for l, r, q, _ in calls], st2["cmp"], len(c2)


# ---------- p4 lecture-s09-p31-radix-queue ----------
RADIX_LECT = [28, 93, 39, 81, 62, 72, 38, 26]


def radix(data, digits, stack=False, base=10):
    passes = []
    cur = data[:]
    for d in range(digits):
        buckets = [[] for _ in range(base)]
        for x in cur:
            buckets[(x // base ** d) % base].append(x)
        if stack:
            cur = [x for b in buckets for x in reversed(b)]
        else:
            cur = [x for b in buckets for x in b]
        passes.append(([b[:] for b in buckets], cur[:]))
    return passes


def verify_p4():
    q = radix(RADIX_LECT, 2)
    assert q[0][1] == [81, 62, 72, 93, 26, 28, 38, 39]
    assert q[1][1] == sorted(RADIX_LECT)
    s = radix(RADIX_LECT, 2, stack=True)
    assert s[0][1] == [81, 72, 62, 93, 26, 38, 28, 39]
    assert s[1][1] == [28, 26, 39, 38, 62, 72, 81, 93]
    return q, s


# ---------- p5 lecture-s09-p33-sort-choice (강의 근거 대조) ----------
def verify_p5():
    # (a) 거의 정렬된 입력: 삽입 정렬 비교 수가 n-1 에 가깝다
    grades = list(range(55))
    grades[10], grades[11] = grades[11], grades[10]
    grades[40], grades[41] = grades[41], grades[40]
    cmp = 0; a = grades[:]
    for i in range(1, len(a)):
        key = a[i]; j = i - 1
        while j >= 0:
            cmp += 1
            if a[j] > key: a[j + 1] = a[j]; j -= 1
            else: break
        a[j + 1] = key
    assert cmp == 56  # n-1 = 54 + 교환된 두 쌍에서 1번씩 추가
    return cmp


# ---------- p6 textbook-ch12-q06 ----------
Q6 = [71, 49, 92, 55, 38, 82, 72, 53]


def merge_passes(a):
    """S9 p19–21 순환 합병 정렬의 merge 호출 결과를 순서대로 기록."""
    a = a[:]; out = []
    def ms(l, r):
        if l < r:
            m = (l + r) // 2
            ms(l, m); ms(m + 1, r)
            a[l:r + 1] = sorted(a[l:m + 1] + a[m + 1:r + 1])
            out.append((l, r, a[:]))
    ms(0, len(a) - 1)
    return out


def heap_sort_trace(a):
    """교과서/S8 방식: 최대 히프에 하나씩 insert 후, delete 로 큰 값부터 뒤에서 채움."""
    heap = [None]
    def insert(x):
        heap.append(x); i = len(heap) - 1
        while i != 1 and x > heap[i // 2]:
            heap[i] = heap[i // 2]; i //= 2
        heap[i] = x
    def delete():
        item = heap[1]; temp = heap.pop()
        n = len(heap) - 1
        if n == 0:
            return item
        parent, child = 1, 2
        while child <= n:
            if child < n and heap[child] < heap[child + 1]: child += 1
            if temp >= heap[child]: break
            heap[parent] = heap[child]; parent = child; child *= 2
        heap[parent] = temp
        return item
    for x in a: insert(x)
    built = heap[1:]
    res = a[:]; steps = []
    for i in range(len(a) - 1, -1, -1):
        res[i] = delete()
        steps.append((heap[1:], res[i:]))
    return built, steps, res


def verify_p6():
    a = Q6[:]; calls = []
    quick_sort(a, 0, len(a) - 1, calls)
    assert a == sorted(Q6)
    m = merge_passes(Q6)
    assert m[-1][2] == sorted(Q6)
    built, steps, res = heap_sort_trace(Q6)
    assert res == sorted(Q6)
    return calls, m, built, steps


# ---------- p7 textbook-ch12-q12 ----------
Q12 = [123, 398, 210, 409, 528, 3, 513, 129, 220, 294]


def verify_p7():
    p = radix(Q12, 3)
    assert p[-1][1] == sorted(Q12)
    return p


def fmt3(xs):
    return ", ".join(f"{x:03d}" for x in xs)


if __name__ == "__main__":
    print("p1:", verify_p1())
    first, swaps, q, a = verify_p2()
    print("p2 first stop (low, high):", first[1:], "swaps:", [(s[1], s[2], s[3]) for s in swaps], "q =", q, "after:", a)
    f, parts, cmp, calls, cmp2, parts2 = verify_p3()
    print("p3 first partition q =", f[2], "| partition calls:", parts, "| key comparisons:", cmp, "| calls:", calls)
    print("   balanced 7:", cmp2, "comparisons,", parts2, "partition calls")
    q, s = verify_p4()
    print("p4 queue pass1:", q[0][1], "pass2:", q[1][1])
    print("   queue buckets pass1:", {i: b for i, b in enumerate(q[0][0]) if b}, "pass2:", {i: b for i, b in enumerate(q[1][0]) if b})
    print("   stack pass1:", s[0][1], "pass2:", s[1][1])
    print("p5 insertion comparisons on nearly-sorted 55:", verify_p5())
    calls, m, built, steps = verify_p6()
    print("p6 quick:")
    for l, r, qq, st in calls: print(f"   quick_sort({l},{r}) pivot→{qq}: {st}")
    print("p6 merge:")
    for l, r, st in m: print(f"   merge [{l}..{r}]: {st}")
    print("p6 heap built:", built)
    for h, done in steps: print("   heap", h, "| sorted tail", done)
    print("p7 radix:")
    for i, (b, cur) in enumerate(verify_p7()):
        print(f"   pass{i+1}:", {k: [f'{x:03d}' for x in v] for k, v in enumerate(b) if v}, "→", fmt3(cur))
