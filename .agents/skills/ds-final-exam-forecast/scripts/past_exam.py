"""Read-only bank selection, typesetting and provenance checks for --past-only."""
import json
import re
import sys
from html import escape
from pathlib import Path

BANK = Path("from_the_past/기출/문제은행.json")
INCOMPLETE = re.compile(r"\[\?\]|기억 안 남|정확치는 않음|첨부된 파일을 오픈")
HASH = re.compile(r"해[시쉬싱]|hash", re.I)
SCORE = re.compile(r"[\[(]\s*(?:총\s*)?\d+\s*(?:점|points?)\s*[\])]", re.I)
PART = re.compile(r"^(?:\([a-zA-Z]\.?\)|\([1-9]\d*\)|\d+\))\s*")


def final_profiles(repo):
    """Keep each paper intact for statistics, even if another paper repeats an item."""
    bank = json.loads((repo / BANK).read_text(encoding="utf-8"))
    profiles = []
    for source in bank["sources"]:
        if not source["reviewed"] or source["exam"] != "기말":
            continue
        paper = [p for p in bank["problems"] if p["source"] == source["id"]]
        scoped = [p for p in paper if p["type"] != "code-write"
                  and set(p["chapters"]).intersection(range(7, 13))]
        short = sum(p["type"] in {"blank", "ox", "choice"} for p in scoped)
        profiles.append({
            "source": source["id"], "professor": source["professor"],
            "raw_count": len(paper), "short_count": short,
            "grouped_count": len(scoped) - max(0, short - 1),
            "items": [{k: p[k] for k in ("id", "chapters", "type", "points")} for p in scoped],
        })
    return profiles


def candidates(repo):
    bank = json.loads((repo / BANK).read_text(encoding="utf-8"))
    sources = {s["id"] for s in bank["sources"]
               if s["reviewed"] and s["exam"] in {"기말", "중간", "미상"}}
    pool = {}
    for p in bank["problems"]:
        if (p["source"] not in sources or p["type"] == "code-write"
                or not set(p["chapters"]).intersection(range(7, 13))
                or not p["text"].strip() or INCOMPLETE.search(p["text"])):
            continue
        # A real exam may be indexed as a duplicate of an excluded mock.
        pool.setdefault(p["duplicate_of"] or p["id"], p)
    return {p["id"]: p for p in pool.values()}


def references(selection):
    for pid, value in selection.items():
        if pid == "p1":
            yield from value
        else:
            yield value


def inventory(repo, previous):
    used = {}
    for version in previous:
        for ref in references(version.get("past_sources", {})):
            used.setdefault(ref.partition("#")[0], []).append(ref)
    rows = []
    for p in candidates(repo).values():
        rows.append({"id": p["id"], "chapters": p["chapters"], "type": p["type"],
                     "used": used.get(p["id"], []), "preview": p["text"][:90]})
    return sorted(rows, key=lambda row: len(row["used"]))


def excerpt(pool, ref):
    if not isinstance(ref, str):
        raise ValueError(f"기출 참조 형식 오류: {ref}")
    key, sep, spec = ref.partition("#")
    if key not in pool:
        raise ValueError(f"사용 불가능한 기출 ID: {key}")
    lines = pool[key]["text"].splitlines()
    if not sep:
        return lines
    selected = []
    last = 0
    for span in spec.split(","):
        m = re.fullmatch(r"([1-9]\d*)(?:-([1-9]\d*))?", span)
        if not m or not last < int(m[1]) <= int(m[2] or m[1]) <= len(lines):
            raise ValueError(f"원문 행 범위 오류: {ref}")
        last = int(m[2] or m[1])
        selected.extend(lines[int(m[1]) - 1:last])
    if not any(line.strip() for line in selected):
        raise ValueError(f"빈 발췌: {ref}")
    return selected


def typeset(lines, short=False):
    """Only renumber questions, remove original scores and lay out source blocks."""
    blocks, parts = [], []
    table = False
    code = False
    for index, raw in enumerate(lines):
        line = raw.strip()
        if line.startswith(("~~~", "```")):
            blocks.append("</code></pre>" if code else "<pre><code>")
            code = not code
            continue
        if code:
            blocks.append(escape(raw) + "\n")
            continue
        if not line:
            continue
        if line.startswith("|") and line.endswith("|"):
            cells = [c.strip() for c in line[1:-1].split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            # Wide single-row arrays otherwise split two-digit keys across lines in print.
            if len(cells) > 13 and all(c.isdecimal() for c in cells):
                blocks.append("<p>[" + ", ".join(cells) + "]</p>")
                continue
            if not table:
                blocks.append("<table><tbody>")
                table = True
            blocks.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in cells) + "</tr>")
            continue
        if table:
            blocks.append("</tbody></table>")
            table = False
        if index == 0:
            line = re.sub(r"^\d+\.\s+", "", line)
        line = SCORE.sub("", line).strip()
        if not line:
            continue
        # The search question places both labelled answers on the same line.
        chunks = re.split(r"(?=[①-⑳])", line) if line.startswith("①") and "②" in line else [line]
        for chunk in filter(None, chunks):
            label = re.match(r"[①-⑳]", chunk) if len(chunks) > 1 else PART.match(chunk)
            if label:
                chunk = chunk[label.end():].strip()
            text = escape(re.sub(r"[①-⑳]", lambda m: f"[{ord(m[0])-ord('①')+1}]", chunk.strip()))
            if short:
                blocks.append(text)
            elif label:
                parts.append(len(blocks))
                blocks.append(f"({chr(96 + len(parts))}) {text}")
            else:
                blocks.append(f"<p>{text}</p>")
    if code:
        raise ValueError("닫히지 않은 코드 블록")
    if table:
        blocks.append("</tbody></table>")
    if not blocks:
        raise ValueError("빈 기출 본문")
    if short:
        return "<br>".join(blocks)
    if not parts:
        return "".join(blocks)
    ends = parts[1:] + [len(blocks)]
    items = "".join("<li>" + "".join(blocks[a:b]) + "</li>" for a, b in zip(parts, ends))
    return "".join(blocks[:parts[0]]) + "<ul>" + items + "</ul>"


def card_fields(repo, selection, no_hash=False):
    pool = candidates(repo)
    if not isinstance(selection, dict) or "p1" not in selection:
        raise ValueError("p1부터 기출 출처를 지정하세요.")
    ids = [f"p{i}" for i in range(1, len(selection) + 1)]
    if set(selection) != set(ids):
        raise ValueError("기출 문항 번호는 p1부터 연속이어야 합니다.")
    possible_search = set()
    required_search = set()
    avl = set()
    if not isinstance(selection["p1"], list) or len(selection["p1"]) != 6:
        raise ValueError("p1: 기출 출처 6개 필요")
    seen = set()
    fields = {}
    for slot, pid in enumerate(ids):
        refs = selection[pid] if pid == "p1" else [selection[pid]]
        statements, originals = [], []
        for i, ref in enumerate(refs):
            if not isinstance(ref, str):
                raise ValueError(f"{pid}: 기출 ID 필요")
            lines = excerpt(pool, ref)
            text = "\n".join(lines)
            problem = pool[ref.partition("#")[0]]
            if slot and 12 in problem["chapters"]:
                possible_search.add(pid)
                if "AVL" in text.upper():
                    avl.add(pid)
                if pid in avl or problem["chapters"] == [12]:
                    required_search.add(pid)
            if not slot and "#" not in ref and problem["type"] not in {"blank", "ox", "choice"}:
                raise ValueError(f"p1: 독립 단답·선택 소문항을 지정하세요: {ref}")
            if slot and problem["type"] in {"blank", "ox"}:
                raise ValueError(f"{pid}: 단답형 기출은 P1에서만 사용: {ref}")
            if text in seen:
                raise ValueError(f"{pid}: 회차 내 중복 기출 {ref}")
            seen.add(text)
            if no_hash and HASH.search(text):
                raise ValueError(f"{pid}: --no-hash에서 해싱 기출 사용: {ref}")
            label = chr(97 + i) if pid == "p1" else ""
            body = typeset(lines, short=bool(label))
            statements.append(f"<li>({label}) {body}</li>" if label else body)
            citation = f"{label.upper()} {ref}" if label else ref
            original = "<br>".join(map(escape, lines))
            originals.append(f"<p><b>{escape(citation)}</b><br>{original}</p>")
        source = "기출 단답 모음" if pid == "p1" else refs[0].partition("#")[0]
        statement = "<ul>" + "".join(statements) + "</ul>" if pid == "p1" else statements[0]
        fields[pid] = {
            "source": source,
            "problem": f'<div class="problem">{statement}</div>',
            "original": '<details class="original"><summary>기출 원문 보기</summary>'
                        + "".join(originals) + "</details>",
        }
    if not avl:
        raise ValueError("12장 AVL 기출 필요")
    if len(possible_search) < 2 or len(required_search) > 2:
        raise ValueError("12장 탐색 대문항 2개 필요")
    return fields


def check_archive(repo, archive, no_hash=False):
    # Use the same parser as the PDF reader, including HTML entity decoding.
    scripts = str(Path(__file__).resolve().parents[2] / "ds-review-pack/scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    from html2md import Builder, serialize

    data = json.loads(archive.read_text(encoding="utf-8"))
    expected = card_fields(repo, data.get("past_sources"), no_hash)
    parser = Builder()
    parser.feed("\n".join(data["sections"]))
    cards = list(parser.root.find_all(lambda n: n.tag == "article" and "card" in n.classes))
    if data["scripts"] or [c.attrs.get("id") for c in cards] != list(expected):
        raise ValueError("기출 카드 순서·개수 또는 scripts 오류")
    for card in cards:
        pid = card.attrs["id"]
        fields = expected[pid]
        if card.attrs.get("data-source-kind") != "past-exam" or card.attrs.get("data-source") != fields["source"]:
            raise ValueError(f"{pid}: 기출 출처 불일치")
        for name in ("problem", "original"):
            nodes = list(card.find_all(lambda n: name in n.classes))
            source = Builder()
            source.feed(fields[name])
            # A supplemental diagram may accompany, never replace, a bank transcription.
            if name == "problem" and len(nodes) == 1 and "[그림" in fields[name]:
                for child in list(nodes[0].children):
                    if (getattr(child, "tag", "") == "figure" and len(child.children) == 1
                            and getattr(child.children[0], "tag", "") == "svg"):
                        nodes[0].children.remove(child)
            if len(nodes) != 1 or serialize(nodes[0]) != serialize(source.root.children[0]):
                raise ValueError(f"{pid}: {name} 원문 불일치")
    return len(cards)
