"""Build the provisional HW6 report manuscript (Notion-flavored Markdown) from HW6.c and live runs.

Code cells are cut from HW6.c by anchored line ranges with comments stripped,
the appendix includes HW6.c verbatim, and execution outputs come from fresh runs of HW6.c.
Run: python3 검토자료/build_report.py   (from 과제/과제6)
"""

from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "HW6.c"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "보고서_노션.md"
LINES = SOURCE.read_text(encoding="utf-8").split("\n")

# Line anchors verified against HW6.c so source edits fail loudly instead of cutting wrong code.
ANCHORS = {
    1: "#define _CRT_SECURE_NO_WARNINGS",
    48: "typedef struct {",
    54: "#define MAX_SORT_EVENTS 2048",
    64: "} SortCounts;",
    85: "/* New in HW6 */",
    104: "int compare_sorts(InterruptEvent events[], int size, SortCounts *counts);",
    271: "static int earlier(int first, int second, ComparisonCount *count) {",
    276: "static void swap_events(InterruptEvent events[], int first, int second) {",
    282: "void bubble_sort(InterruptEvent events[], int size, ComparisonCount *count) {",
    292: "int same_event(InterruptEvent first, InterruptEvent second) {",
    297: "static int read_events(InterruptEvent events[], int size) {",
    316: "static int sort_and_print(InterruptEvent events[], int size) {",
    333: "static int run_simulation(void) {",
    366: "static void shuffle_events(InterruptEvent events[], int size) {",
    379: "static int run_benchmark(void) {",
    428: "int partition_events(InterruptEvent events[], int left, int right,",
    452: "void quick_sort(InterruptEvent events[], int left, int right,",
    462: "void merge_events(InterruptEvent events[], InterruptEvent buffer[], int left,",
    493: "void merge_sort(InterruptEvent events[], InterruptEvent buffer[], int left,",
    504: "int compare_sorts(InterruptEvent events[], int size, SortCounts *counts) {",
    541: "int main(void) {",
    548: "}",
}
for n, text in ANCHORS.items():
    assert LINES[n - 1] == text, (n, LINES[n - 1], text)


def lines(a, b):
    """1-based inclusive line range of HW6.c."""
    return "\n".join(LINES[a - 1 : b])


def esc(text):
    for ch in "\\*<>{}[]|~":
        text = text.replace(ch, "\\" + ch)
    return text


def strip_comments(code):
    """표 소스 칸용: /* */·// 주석을 지우고, 주석 때문에 빈 줄이 된 줄은 뺀다. 원래 빈 줄은 남긴다."""
    marked = re.sub(
        r"/\*.*?\*/",
        lambda m: "\n".join(["\0"] * (m.group(0).count("\n") + 1)),
        code,
        flags=re.S,
    )
    marked = re.sub(r"//[^\n]*", "\0", marked)
    out = []
    for line in marked.split("\n"):
        bare = line.replace("\0", "")
        if "\0" in line and not bare.strip():
            continue
        out.append(bare.rstrip())
    while out and not out[0]:
        out.pop(0)
    while out and not out[-1]:
        out.pop()
    result = "\n".join(out)
    assert "//" not in result and "/*" not in result and "*/" not in result, result
    return result


def cell_code(code):
    return esc(code).replace("\n", "<br>")


def cell_text(text):
    return esc(text.strip()).replace("\n", "<br>")


def code_table(rows):
    rows = [(strip_comments(code), text) for code, text in rows]
    longest = max(len(l) for code, _ in rows for l in code.split("\n"))
    width = min(600, max(300, longest * 8 + 40))
    out = [
        '<table header-row="true">',
        "<colgroup>",
        f'<col width="{width}">',
        "<col>",
        "</colgroup>",
        "<tr>",
        "<td>소스코드</td>",
        "<td>기능 명세와 분석</td>",
        "</tr>",
    ]
    for code, text in rows:
        out += ["<tr>", f"<td>{cell_code(code)}</td>", f"<td>{cell_text(text)}</td>", "</tr>"]
    out.append("</table>")
    return "\n".join(out)


def plain_table(header, rows):
    out = ['<table header-row="true">', "<tr>"] + [f"<td>{esc(h)}</td>" for h in header] + ["</tr>"]
    for r in rows:
        out += ["<tr>"] + [f"<td>{esc(c)}</td>" for c in r] + ["</tr>"]
    out.append("</table>")
    return "\n".join(out)


# ---------------------------------------------------------------- source analysis

DECLS = [
    (
        lines(1, 5),
        """
#기능 명세
• stdio.h는 입출력, stdlib.h는 난수 생성과 종료(srand·rand·exit), string.h는 문자열 관련 표준 선언을 포함한다.
• _CRT_SECURE_NO_WARNINGS는 입력 함수의 보안 경고를 끄기 위해 제공 코드에 선언되어 있다.
""",
    ),
    (
        lines(48, 64),
        """
#기능 명세
• InterruptEvent는 인터럽트 하나의 발생 시각(arrival_time), 번호(id), 처리 시간(duration)을 묶은 구조체다.
• MAX_SORT_EVENTS(2048)는 벤치마크 최대 크기와 정렬 배열 길이, RANDOM_TRIALS(10)는 무작위 입력 반복 수, BENCHMARK_SEED(6u)는 난수 시드다.
• ComparisonCount는 unsigned long long 별칭이며, SortCounts는 퀵·버블·합병 정렬의 비교 횟수를 함께 보관한다.

#분석
• 정렬 기준은 arrival_time 오름차순이지만, 이동과 교환은 InterruptEvent 구조체 전체로 수행해 id와 duration이 함께 유지된다.
• 크기 2048에서 비교 횟수가 200만 회를 넘기 때문에 64비트 부호 없는 정수형을 사용한다.
""",
    ),
    (
        lines(85, 104),
        """
#기능 명세
• 과제 6에서 추가된 제공 함수 9개와 직접 작성한 정렬·비교 함수 5개의 원형이다.

#분석
• 정렬 함수들은 ComparisonCount 포인터를 받아 비교가 일어날 때마다 호출부 변수의 횟수를 누적한다.
• merge_sort와 merge_events는 임시 배열 buffer를 인자로 받아 재귀 호출마다 새로 할당하지 않고 재사용한다.
""",
    ),
]

FUNCS = [
    (
        "earlier",
        False,
        [
            (
                lines(271, 274),
                """
#기능 명세
• count가 가리키는 비교 횟수를 1 늘린 뒤 first < second 결과를 반환한다. 모든 정렬의 키 비교를 이 함수로 통일해 비교 횟수를 집계한다.
""",
            )
        ],
    ),
    (
        "swap_events",
        False,
        [
            (
                lines(276, 280),
                """
#기능 명세
• 임시 변수 saved를 이용해 events[first]와 events[second]의 InterruptEvent 구조체 전체를 맞바꾼다.
""",
            )
        ],
    ),
    (
        "bubble_sort",
        False,
        [
            (
                lines(282, 290),
                """
#기능 명세
• 인접한 두 이벤트의 arrival_time을 earlier로 비교해 뒤쪽이 더 빠르면 교환하며, 큰 값을 배열 끝으로 보내 오름차순 정렬한다.

#분석
• 바깥 반복이 end를 줄여 갈 때마다 가장 큰 발생 시각이 end 위치에 고정된다.
• 정렬이 이미 끝났는지 검사하지 않고 모든 쌍을 비교해, 퀵 정렬과 합병 정렬의 결과를 검증하는 기준 정렬로 쓰인다.
""",
            )
        ],
    ),
    (
        "same_event",
        False,
        [
            (
                lines(292, 295),
                """
#기능 명세
• 두 InterruptEvent의 arrival_time, duration, id가 모두 같으면 1, 하나라도 다르면 0을 반환한다.
""",
            )
        ],
    ),
    (
        "read_events",
        False,
        [
            (
                lines(297, 314),
                """
#기능 명세
• size개의 발생 시각과 처리 시간을 읽어 1부터 시작하는 id를 붙이고, 모두 유효하면 1, 범위 오류나 중복 발생 시각이 있으면 0을 반환한다.

#분석
• 안쪽 반복에서 앞서 읽은 이벤트들과 arrival_time을 대조해 같은 발생 시각을 입력 오류로 거른다.
• 덕분에 정렬 단계에서는 arrival_time이 모두 고유해 동점 시 2차 정렬 기준을 따로 두지 않아도 된다.
""",
            )
        ],
    ),
    (
        "sort_and_print",
        False,
        [
            (
                lines(316, 331),
                """
#기능 명세
• compare_sorts로 이벤트를 정렬·검증한 뒤, 실패하면 SORT_ERROR를 출력하고 0을 반환한다. 성공하면 정렬된 이벤트 목록과 세 정렬의 비교 횟수를 출력하고 1을 반환한다.

#분석
• 이벤트 출력은 id, arrival_time, duration 순서로 한 줄씩 찍어 정렬 결과가 발생 시각 오름차순인지 바로 확인할 수 있다.
""",
            )
        ],
    ),
    (
        "run_simulation",
        False,
        [
            (
                lines(333, 364),
                """
#기능 명세
• 모드 0의 전체 흐름을 실행한다. 프로세스 수·인터럽트 수·실행 시간·이벤트를 읽고, 정렬 후 과제 3의 run_scheduler를 호출해 종료 코드를 반환한다.

#분석
• 입력 검증에 걸리면 INPUT_ERROR를 출력하고 1을, 정렬 대조에 실패하면 sort_and_print에서 SORT_ERROR를 출력한 뒤 2를 반환한다.
• 정렬이 끝난 events 배열을 그대로 run_scheduler에 넘겨 임의 순서 입력을 기존 스케줄러와 연결한다.
""",
            )
        ],
    ),
    (
        "shuffle_events",
        False,
        [
            (
                lines(366, 377),
                """
#기능 명세
• 뒤쪽 인덱스부터 앞쪽 구간에서 무작위 위치를 뽑아 swap_events로 섞는다.

#분석
• range % choices로 생기는 나머지 구간(draw >= limit)을 다시 뽑아 버리는 방식으로 각 인덱스가 뽑힐 확률의 편향을 줄인다.
""",
            )
        ],
    ),
    (
        "run_benchmark",
        False,
        [
            (
                lines(379, 398),
                """
#기능 명세
• 크기 128부터 2048까지 오름차순·내림차순 각 1회, 무작위 순서 10회를 실행해 세 정렬의 평균 비교 횟수 표를 출력한다.

#분석
• 시작 시 BENCHMARK_SEED(6u)로 난수 시드를 고정해 실행할 때마다 같은 무작위 입력이 만들어진다.
""",
            ),
            (
                lines(399, 426),
                """
#분석
• 오름차순은 0부터 size - 1, 내림차순은 size - 1부터 0까지 고유한 arrival_time을 채우고, 무작위 순서만 shuffle_events로 섞는다.
• 매 시행마다 compare_sorts로 세 정렬 결과를 검증하며, 불일치가 나오면 표준 오류에 SORT_ERROR를 출력하고 2를 반환한다.
""",
            ),
        ],
    ),
    (
        "partition_events",
        True,
        [
            (
                lines(428, 443),
                """
#기능 명세
• 인자: events 배열, 구간 양 끝 left·right, 비교 횟수 포인터 count / 반환값: 피벗의 최종 인덱스 high
• 상태 변경: events[left..right]를 피벗 기준으로 재배치하고 count에 비교 횟수를 누적한다.

#분석
• 두 안쪽 do-while 루프가 선증감 후검사 구조여서 첫 탐색 위치가 left + 1과 right가 되도록 low = left, high = right + 1로 초기화했다.
• 처음에는 안쪽 경계를 low <= high로 두었다가 [30, 10, 20]의 배열 범위 밖 접근과 [10, 20, 30]의 피벗 위치 오류를 반례로 확인한 뒤, 안쪽 루프는 각자 배열 끝(low <= right, left <= high)만 지키도록 고쳤다.
""",
            ),
            (
                lines(444, 450),
                """
#분석
• low와 high가 한 칸 엇갈린 상태(low >= high)는 이미 피벗보다 작은 값과 큰 값의 분할이 끝난 시점이므로 if (low < high)일 때만 두 이벤트를 교환한다.
• 바깥 반복이 끝나면 피벗을 high 위치와 맞바꾸어 최종 자리를 확정하고 그 인덱스 high를 반환한다.
""",
            ),
        ],
    ),
    (
        "quick_sort",
        True,
        [
            (
                lines(452, 460),
                """
#기능 명세
• 인자: events 배열, 구간 left·right, 비교 횟수 포인터 count / 반환값: 없음
• 상태 변경: events[left..right]를 arrival_time 오름차순으로 정렬하고 count를 누적한다.

#분석
• left >= right를 기저 조건으로 두어 원소가 0개이거나 1개인 구간에서 재귀를 끝낸다.
• partition_events가 확정한 pivot 위치는 제외하고, 좌측 [left..pivot - 1]과 우측 [pivot + 1..right]만 재귀 호출한다.
""",
            )
        ],
    ),
    (
        "merge_events",
        True,
        [
            (
                lines(462, 476),
                """
#기능 명세
• 인자: events 배열, 임시 배열 buffer, 구간 경계 left·mid·right, 비교 횟수 포인터 count / 반환값: 없음
• 상태 변경: 정렬된 두 구간 [left..mid]와 [mid + 1..right]를 buffer에 병합한 뒤 events[left..right]에 복사한다.

#분석
• index_first와 index_second로 두 구간의 읽기 위치를, index_buffer로 임시 배열의 쓰기 위치를 관리한다.
• 두 구간 중 하나가 끝날 때까지 earlier로 발생 시각을 비교해 더 빠른 이벤트를 buffer에 담고, 선택된 쪽 인덱스와 index_buffer만 증가시킨다.
""",
            ),
            (
                lines(478, 491),
                """
#분석
• [3, 7, 4]처럼 두 구간 길이가 다르거나 한쪽이 먼저 바닥날 수 있어 index_first <= mid와 index_second <= right를 따로 검사해 남은 원소를 buffer 끝에 이어 붙인다.
• 초기 구현에서 빠뜨렸던 복사 단계를 마지막 for 루프로 마무리해 buffer[0..index_buffer - 1]을 원본 events[left + i]에 되돌려 반영한다.
""",
            ),
        ],
    ),
    (
        "merge_sort",
        True,
        [
            (
                lines(493, 502),
                """
#기능 명세
• 인자: events 배열, 임시 배열 buffer, 구간 left·right, 비교 횟수 포인터 count / 반환값: 없음
• 상태 변경: events[left..right]를 오름차순 정렬하고 buffer를 작업 공간으로 사용하며 count를 누적한다.

#분석
• 기저 조건을 left >= right로 두어 인터럽트가 0개(right = -1)이거나 1개인 경계 입력도 안전하게 종료한다.
• mid = (left + right) / 2로 구간을 반씩 나누어 좌우를 재귀 정렬한 뒤 merge_events로 합친다.
""",
            )
        ],
    ),
    (
        "compare_sorts",
        True,
        [
            (
                lines(504, 525),
                """
#기능 명세
• 인자: events 배열, 원소 수 size, 비교 횟수 구조체 포인터 counts / 반환값: 세 정렬 결과가 모두 일치하면 1, 아니면 0
• 상태 변경: counts의 세 필드를 기록하고, 검증을 통과했을 때만 정렬 결과를 events에 반영한다.

#분석
• 처음에는 배열 두 개만 두고 원본을 직접 정렬하려 했으나 대조 실패 시 원본이 훼손되고 합병 정렬용 buffer도 필요해 복사본 세 개와 buffer까지 네 배열을 선언했다.
• 원본을 세 배열에 복사하고 counts를 0으로 초기화한 뒤 버블·합병·퀵 정렬을 각 복사본에 실행한다.
""",
            ),
            (
                lines(527, 539),
                """
#분석
• same_event로 퀵·합병 정렬 결과가 버블 정렬 결과와 모든 인덱스에서 일치하는지 대조해 하나라도 다르면 원본을 건드리지 않고 0을 반환한다.
• 호출부가 if (!compare_sorts(...))로 오류를 판정하는 규약을 확인해, 검증을 통과하면 정렬된 events_bubble을 원본 events에 되돌려 복사하고 1을 반환한다.
""",
            ),
        ],
    ),
    (
        "main",
        False,
        [
            (
                lines(541, 548),
                """
#기능 명세
• 실행 모드(0 또는 1)를 읽어 0이면 run_simulation, 1이면 run_benchmark를 호출한다. 잘못된 모드 입력이면 INPUT_ERROR를 출력하고 1을 반환한다.
""",
            )
        ],
    ),
]


def run_hw6(stdin_text):
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "hw6"
        comp = subprocess.run(
            ["cc", "-std=c11", "-Wall", "-Wextra", "-Wpedantic", str(SOURCE), "-o", str(exe)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert comp.stderr == "", comp.stderr
        res = subprocess.run([str(exe)], input=stdin_text, capture_output=True, text=True)
        return res.returncode, res.stdout, res.stderr


def build():
    mode0_in = "0\n2 2\n3\n1\n2 1\n1 2\n"
    rc0, out0, err0 = run_hw6(mode0_in)
    assert rc0 == 0 and err0 == "", (rc0, err0)

    mode1_in = "1\n"
    rc1, out1, err1 = run_hw6(mode1_in)
    assert rc1 == 0 and err1 == "", (rc1, err1)

    parts = []
    parts.append('<table_of_contents color="gray"/>')
    parts.append("<empty-block/>")
    parts.append("# 구현 목적")
    parts.append(
        "임의 순서로 입력된 인터럽트 이벤트를 발생 시각(arrival_time) 오름차순으로 정렬한 뒤 과제 3 스케줄러에 넘기는 프로그램이다. 버블 정렬, 합병 정렬, 퀵 정렬의 결과를 대조해 정확성을 확인하고, 입력 크기와 정렬 상태에 따른 키 비교 횟수를 비교한다."
    )
    parts.append("<empty-block/>")
    parts.append("<empty-block/>")
    parts.append("# 소스코드 분석")
    parts.append(
        "HW6_skeleton.c의 제공 선언·함수와 main은 그대로 두고 partition_events, quick_sort, merge_events, merge_sort, compare_sorts를 직접 작성했다. 과제 3에서 재사용한 스케줄러·큐·스택 코드는 분석 대상에서 제외하고(13쪽) 전체 소스코드에만 싣는다."
    )
    parts.append("## 헤더·매크로·구조체·함수 원형")
    parts.append(code_table(DECLS))
    parts.append("<empty-block/>")

    for name, is_impl, rows in FUNCS:
        title = f"{name} (구현)" if is_impl else name
        parts.append(f"## {title}")
        parts.append(code_table(rows))
        parts.append("<empty-block/>")

    # Between # 소스코드 분석 and # 실행결과 분석: 2 empty blocks total (last loop added 1).
    parts.append("<empty-block/>")
    parts.append("# 실행결과 분석")

    # Case 1: Mode 0
    shot0 = ROOT / "검토자료" / "실행화면" / "모드0_시뮬레이션.png"
    shot1 = ROOT / "검토자료" / "실행화면" / "모드1_벤치마크.png"
    assert shot0.exists() and shot1.exists(), (shot0, shot1)

    parts.append("## 모드 0: 시뮬레이션")
    parts.append("**입력**")
    parts.append("```plain text\n" + mode0_in.rstrip("\n") + "\n```")
    parts.append("<empty-block/>")
    parts.append("**실제 출력**")
    parts.append("```plain text\n" + out0.rstrip("\n") + "\n```")
    parts.append("<empty-block/>")
    parts.append("**실제 터미널 실행 화면**")
    parts.append("![](검토자료/실행화면/모드0_시뮬레이션.png)")
    parts.append(
        plain_table(
            ["단계", "동작 및 관찰값"],
            [
                ["입력 이벤트", "I1(발생 2, 처리 1), I2(발생 1, 처리 2) — 발생 시각 역순 입력"],
                ["버블·합병 비교 (각 1회)", "두 원소를 earlier로 1회 비교해 I2를 앞으로 배치"],
                [
                    "퀵 분할 비교 (2회)",
                    "pivot=0(시각 2) 기준 low=1에서 earlier(1, 2) 참(1회), low=2 종료 후 high=1에서 earlier(2, 1) 거짓(2회) → swap(0, 1)",
                ],
                [
                    "스케줄러 실행 (T1~T7)",
                    "정렬된 I2(1틱 도착)가 P1을 선점하고, 2틱에 I1이 I2를 중첩 선점한 뒤 스택 복원 순(I1 → I2 → P1 → P2 → P1)으로 7틱에 완료",
                ],
            ],
        )
    )
    parts.append(
        "**결과 분석:** 역순으로 입력된 두 인터럽트가 발생 시각 순(I2 → I1)으로 정렬된 뒤 스케줄러에 전달되어, 1틱 종료 시점에 I2가 P1을 선점하고 2틱 종료 시점에 I1이 I2를 중첩 선점했다. 버블 정렬과 합병 정렬은 두 이벤트를 한 번만 비교해 순서를 바꾸었지만, 퀵 정렬은 low와 high가 양쪽에서 피벗과 각각 비교하는 구조여서 QUICK_COMPARISONS가 2로 집계되었다."
    )
    parts.append("<empty-block/>")

    # Case 2: Mode 1
    parts.append("## 모드 1: 벤치마크")
    parts.append("**입력**")
    parts.append("```plain text\n" + mode1_in.rstrip("\n") + "\n```")
    parts.append("<empty-block/>")
    parts.append("**실제 출력**")
    parts.append("```plain text\n" + out1.rstrip("\n") + "\n```")
    parts.append("<empty-block/>")
    parts.append("**실제 터미널 실행 화면**")
    parts.append("![](검토자료/실행화면/모드1_벤치마크.png)")
    parts.append(
        "**결과 분석:** 버블 정렬은 입력 순서와 관계없이 모든 쌍을 비교해 크기 128에서 8128회, 2048에서 2096128회로 항상 일정했다. 첫 원소를 피벗으로 쓰는 퀵 정렬은 오름차순과 내림차순에서 분할이 한쪽으로 치우친 데다 양쪽 탐색의 경계 확인 비교가 더해져 크기 128 기준 각각 8382회·8318회로 버블 정렬보다 많았지만, 무작위 입력에서는 구간이 대체로 고르게 나뉘어 평균 1045.20회로 크게 줄었다. 합병 정렬은 항상 구간을 반으로 나누며, 오름차순·내림차순에서는 병합마다 한쪽 구간이 먼저 끝나 남은 원소를 비교 없이 옮겨 크기 128에서 448회(무작위 735.50회)로 가장 적은 비교 횟수를 보였다."
    )
    parts.append("<empty-block/>")
    parts.append("<empty-block/>")

    # Appendix: verbatim HW6.c
    parts.append("# 전체 소스코드")
    parts.append("```c\n" + SOURCE.read_text(encoding="utf-8").rstrip("\n") + "\n```")

    OUT.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
