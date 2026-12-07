"""independent.txt(독립 계산)와 source.json 참고 답을 소문항별로 대조한다. 실행: python3 -B compare.py"""
import json, re, html, pathlib
here = pathlib.Path(__file__).resolve().parent
src = json.loads((here.parent / "source.json").read_text())
ref = {p["id"]: html.unescape(re.sub(r"<[^>]+>", "", p["reference_answer"])).replace("\xa0", " ") for p in src["problems"]}
ind = (here / "independent.txt").read_text()
checks = [
    ("p1:main", "44, 12, 13, 88, 39, 20, 23, 5, 16, 11, 94", ["p1"]),
    ("p2:1", "44, 12, 13, 88, 23, 11, 94, 39, 16, 20, 5", ["p2"]),
    ("p2:2", "44, 12, 13, 16, 88, 23, 94, 39, 5, 11, 20", ["p2"]),
    ("p2:3", "44, 12, 13, 88, 39, 20, 23, 5, 16, 11, 94", ["p2"]),
    ("p2:4", "44→88→11", ["p2"]),
    ("p3:main", "충돌 횟수 : 4, 오버플로우 횟수 : 1", ["p3"]),
    ("p5:main", "충돌횟수: 2", ["p5"]),
    ("p6:main", "충돌 횟수: 4, 오버플로우 횟수: 1", ["p6"]),
    ("p7:a", "[0] function, [2] for, [3] do, [9] case, [10] else, [11] return, [12] if", ["p7"]),
    ("p7:b", "function은 12, 0 순서로 2번", ["p7"]),
    ("p7:c", "function은 12→0→3→8", ["p7"]),
    ("p8:a", "36/40 = 0.9", ["p8"]),
    ("p8:b", "약 16배", ["p8"]),
    ("p8:c", "M = 73", ["p8"]),
    ("p8:d", "최악 O(n)", ["p8"]),
    ("p10:main", "C", ["p10"]),
    ("p9:main", "2", ["p9"]),
]
ind_need = {
    "p1:main": "[p1 / p2(3)] 이중 해싱 h'=7-(k mod 7): 44, 12, 13, 88, 39, 20, 23, 5, 16, 11, 94",
    "p2:1": "[p2(1)] 선형 조사: 44, 12, 13, 88, 23, 11, 94, 39, 16, 20, 5",
    "p2:2": "[p2(2)] 이차 조사 (h+i*i): 44, 12, 13, 16, 88, 23, 94, 39, 5, 11, 20",
    "p2:3": "[p1 / p2(3)] 이중 해싱 h'=7-(k mod 7): 44, 12, 13, 88, 39, 20, 23, 5, 16, 11, 94",
    "p2:4": "[0] 44→88→11 / [1] 12→23 / [2] 13 / [3] 빈 / [4] 빈 / [5] 16→5 / [6] 94→39 / [7] 빈 / [8] 빈 / [9] 20 / [10] 빈",
    "p3:main": "[p3] 충돌 4, 오버플로우 1; 테이블 [1] cafe / [2] find, hill / [3] team / [7] wave, have / [8] keep, vine",
    "p5:main": "[p5] 선형 조사: 66, 22, 24, 35, 158, _, 72, _, 8, 130, _; 충돌 2",
    "p6:main": "[p6] 충돌 4, 오버플로우 1; 테이블 [2] fine, hill / [7] wave, have / [8] keep, vine",
    "p7:a": "[p7 선형] [0] function, [2] for, [3] do, [9] case, [10] else, [11] return, [12] if",
    "p7:b": "return=[9, 10, 11] (3번), function=[12, 0] (2번)",
    "p7:c": "[p7 이차] [0] return, [2] for, [3] do, [8] function",
    "p8:a": "α=36/40=9/10=0.9",
    "p8:b": "비 16.246",
    "p8:c": "최소 소수 M=73",
    "p8:d": "n번째 키 n번 → O(n)",
    "p9:main": "보기 (2)",
    "p10:main": "보기 C",
}
ok = True
for item, refsub, pids in checks:
    r = all(refsub in ref[p] for p in pids)
    i = ind_need[item] in ind
    print(f"{item}\t참고답 포함={r}\t독립계산 일치={i}")
    ok &= r and i
assert "α = 7/13 ≈ 0.54" in ref["p7"] and "0.54" in ind
assert "해시 함수" in ref["p4"]
print("p4:main\t참고답 '해시 함수'\t강의록 S11 p4 정의문(해시 함수란 탐색키를 입력으로 받아 해시 주소를 생성)과 대조")
print("ALL_MATCH" if ok else "MISMATCH")
