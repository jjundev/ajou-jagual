"""1207 Hash 문제설명 독립 검산.
문제 조건(source.json의 문제 문장)만으로 다시 계산한다. 참고 답은 읽지 않는다.
실행: python3 -B independent.py > independent.txt
"""
from fractions import Fraction

KEYS11 = [12, 44, 13, 88, 23, 94, 11, 39, 20, 16, 5]


def open_addr(keys, M, nxt):
    """nxt(k, h, i) -> i번째 조사 주소. 반환: 테이블, 키별 조사 경로."""
    t = [None] * M
    paths = {}
    for k in keys:
        h = k % M
        path = []
        for i in range(M * M + 1):
            a = nxt(k, h, i) % M
            path.append(a)
            if t[a] is None:
                t[a] = k
                break
        else:
            raise RuntimeError(f"{k}: 빈칸을 찾지 못함")
        paths[k] = path
    return t, paths


def show(t):
    return ", ".join("_" if v is None else str(v) for v in t)


def p1_p2():
    out = []
    lin, lp = open_addr(KEYS11, 11, lambda k, h, i: h + i)
    quad, qp = open_addr(KEYS11, 11, lambda k, h, i: h + i * i)
    dbl, dp = open_addr(KEYS11, 11, lambda k, h, i: h + i * (7 - k % 7))
    chain = [[] for _ in range(11)]
    for k in KEYS11:
        chain[k % 11].append(k)
    out.append("[p1 / p2(3)] 이중 해싱 h'=7-(k mod 7): " + show(dbl))
    for k in KEYS11:
        out.append(f"   {k}: h={k % 11} step={7 - k % 7} path={dp[k]}")
    out.append("[p2(1)] 선형 조사: " + show(lin))
    for k in KEYS11:
        out.append(f"   {k}: path={lp[k]}")
    out.append("[p2(2)] 이차 조사 (h+i*i): " + show(quad))
    for k in KEYS11:
        out.append(f"   {k}: path={qp[k]}")
    out.append("[p2(4)] 체인(뒤에 연결): " + " / ".join(f"[{i}] " + ("→".join(map(str, c)) if c else "빈") for i, c in enumerate(chain)))
    # 보존 검사: 원소 수
    for name, t in (("lin", lin), ("quad", quad), ("dbl", dbl)):
        assert sorted(x for x in t if x is not None) == sorted(KEYS11), name
    assert sum(len(c) for c in chain) == 11
    return out


VAL = {c: 101 + i for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}


def rev3(v):
    return int(str(v)[::-1])


def boundary(s):
    return sum(rev3(VAL[c]) if i % 2 == 1 else VAL[c] for i, c in enumerate(s))


def shift(s):
    return sum(VAL[c] for c in s)


def bucket_rehash(keys, M=10, S=2):
    """충돌: 들어가려는(조사하는) 버킷에 이미 키가 있으면 1번.
    오버플로우: 홈 버킷이 가득 차서 못 넣을 때 1번. 재해싱 위치: (h + j*h') mod M."""
    t = [[] for _ in range(M)]
    coll = over = 0
    log = []
    for k in keys:
        b = boundary(k)
        a = b % M
        note = f"{k}: 경계={b} h={a}"
        if t[a]:
            coll += 1
        if len(t[a]) == S:
            over += 1
            sh = shift(k)
            step = 7 - sh % 7
            note += f" 오버플로우 이동={sh} h'={step}"
            j = 0
            while len(t[a]) == S:
                j += 1
                a = (b % M + j * step) % M
                if t[a]:
                    coll += 1
                note += f" → {a}"
        t[a].append(k)
        log.append(note)
    return t, coll, over, log


def p3_p6():
    out = []
    for pid, keys in (("p3", ["find", "cafe", "hill", "keep", "team", "wave", "vine", "have"]),
                      ("p6", ["fine", "hill", "keep", "wave", "vine", "have"])):
        t, c, o, log = bucket_rehash(keys)
        out.append(f"[{pid}] 충돌 {c}, 오버플로우 {o}; 테이블 " + " / ".join(f"[{i}] {', '.join(b)}" for i, b in enumerate(t) if b))
        out += ["   " + x for x in log]
        # 다른 셈법(홈 주소에서만 충돌을 센다) 참고값
        home = sum(1 for i, k in enumerate(keys) if any(boundary(x) % 10 == boundary(k) % 10 for x in keys[:i]))
        out.append(f"   참고: 홈 주소가 같은 앞선 키가 있을 때만 세면 {home}")
    return out


def p5():
    keys = [66, 158, 8, 72, 22, 24, 130, 35]
    t = [None] * 11
    coll = 0
    paths = []
    for k in keys:
        a = k % 11
        p = [a]
        while t[a] is not None:
            coll += 1
            a = (a + 1) % 11
            p.append(a)
        t[a] = k
        paths.append(f"{k}:{p}")
    return [f"[p5] 선형 조사: {show(t)}; 충돌 {coll}", "   " + " ".join(paths)]


ASCII = {c: ord(c) for c in "abcdefghijklmnopqrstuvwxyz"}


def p7():
    words = ["do", "for", "if", "case", "else", "return", "function"]
    out = []
    sums = {w: sum(ord(c) for c in w) for w in words}
    out.append("[p7(a)] " + ", ".join(f"{w} {sums[w]}→{sums[w] % 13}" for w in words))
    for name, f in (("선형", lambda h, i: h + i), ("이차", lambda h, i: h + i * i)):
        t = [None] * 13
        probes = {}
        for w in words:
            h = sums[w] % 13
            path = []
            for i in range(200):
                a = f(h, i) % 13
                path.append(a)
                if t[a] is None:
                    t[a] = w
                    break
            probes[w] = path
        out.append(f"[p7 {name}] " + ", ".join(f"[{i}] {v}" for i, v in enumerate(t) if v))
        out.append(f"   조사 경로 return={probes['return']} ({len(probes['return'])}번), function={probes['function']} ({len(probes['function'])}번)")
    a = Fraction(7, 13)
    out.append(f"[p7(c)] α=7/13={float(a):.4f} → 소수 둘째 자리 {float(a):.2f}; 0.5 초과={a > Fraction(1, 2)}")
    return out


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def p8():
    out = []
    a = Fraction(36, 40)
    out.append(f"[p8(a)] α=36/40={a}={float(a)}; 선형 조사 최대 α=1(한 칸 한 키), 체인 n>M 가능")
    out.append(f"[p8(b)] α=0.90 제산: 체인 1.38, 선형 22.42 → 비 {22.42 / 1.38:.3f}; α=0.50 비 {4.52 / 1.19:.3f}")
    Mmin = next(M for M in range(1, 1000) if Fraction(36, M) <= Fraction(1, 2))
    Mp = next(M for M in range(Mmin, 1000) if is_prime(M))
    out.append(f"[p8(c)] 36/M≤0.5 최소 M={Mmin}, 그 이상 최소 소수 M={Mp}, α={36 / Mp:.4f}; 71 소수? {is_prime(71)} (36/71={36 / 71:.4f})")
    # (d) 최악: 모든 키가 같은 주소 → n번째 키는 n번 조사
    M = 11
    keys = [11 * i for i in range(8)]
    t = [None] * M
    probes = []
    for k in keys:
        a, c = k % M, 1
        while t[a] is not None:
            a, c = (a + 1) % M, c + 1
        t[a] = k
        probes.append(c)
    out.append(f"[p8(d)] 모든 키 h=0일 때 선형 조사 삽입 조사 횟수 {probes} (n번째 키 n번 → O(n)); 충돌 없으면 1번 → O(1)")
    return out


def p9_p10():
    out = []
    # p9: 충돌 = 서로 다른 키, 같은 해시 값. 예: M=31, 23과 54
    out.append(f"[p9] 23 mod 31={23 % 31}, 54 mod 31={54 % 31} → 다른 키·같은 주소 = 충돌; 보기 (2)")
    out.append(f"[p10] 27%13={27 % 13}, 130%13={130 % 13} → (1, 0) = 보기 C; 범위 0~12에 13 없음")
    return out


if __name__ == "__main__":
    for f in (p1_p2, p3_p6, p5, p7, p8, p9_p10):
        for line in f():
            print(line)
