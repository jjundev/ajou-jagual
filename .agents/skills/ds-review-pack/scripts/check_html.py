#!/usr/bin/env python3
"""
정리노트/복습문제 HTML 검사기 (표준 라이브러리만 사용).

- 공통 검사: lang, 중복 id, 외부 리소스 허용 목록, 수식 구분자, 링크, 남은 슬롯, 위젯 정적 대체물
- manifest 검사: 섹션·토픽 id, 필수 용어, 레이어, 보충 배지, 예고 밖 금지어, 링크, 문제 카드
CLI:
  check_html.py FILE [FILE ...]
  check_html.py --manifest run/manifest.json --note NOTE.html --review REVIEW.html
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest as manifest_mod  # noqa: E402
import trace_figs  # noqa: E402
from review_links import is_pdf_link  # noqa: E402

VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
CONTAINER_CLASSES = {"topic", "card"}
# 블록 경계에서 텍스트를 끊어 인접 수식이 "$$"로 붙지 않게 한다.
BLOCK_TAGS = {"p", "div", "li", "ol", "ul", "td", "th", "tr", "table", "h1", "h2", "h3", "h4", "section", "article",
              "details", "summary", "figure", "figcaption", "blockquote", "header", "footer", "label", "br"}
ALLOWED_EXTERNAL_PREFIXES = (
    "https://cdn.jsdelivr.net/npm/katex@0.16.11/",
    "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/",
)
SUPP_LABEL = "보충 · 수업에서 유도하진 않았어요"
# 스킬 템플릿을 바꾸기 전에 만든 팩의 라벨도 받아 준다.
LEGACY_SUPP_LABELS = ("📎 보충 · 수업 미유도",)
CARD_PARTS = {"problem", "original", "hint", "solution", "answer"}
SUM_PANEL_ID = "sum-for"
SLOT_RE = re.compile(r"\{\{[A-Z_]+\}\}")
REMOTE_PREFIXES = ("http://", "https://", "//")
# CSS 안의 url(...) 과 @import "..." 대상
CSS_URL_RE = re.compile(r"""url\(\s*['"]?([^'")\s]+)|@import\s+['"]([^'"]+)['"]""", re.IGNORECASE)
# 녹음 위치는 내부 STT 근거에만 둔다. 시각은 괄호/수업 날짜 문맥으로 제한해 C 코드를 오인하지 않는다.
RECORDING_LOCATOR_RE = re.compile(
    r"\bPart\s+\d+|(?:시각|시간)\s*(?:미제공|정보\s*없음)"
    r"|[（(]\s*(?:\d{4}\s+)?\d{1,2}:\d{2}(?::\d{2})?"
    r"|(?<!\d)\d{4}\s+\d{1,2}:\d{2}(?::\d{2})?",
    re.IGNORECASE,
)
# 인용 끝 수업 날짜 꼬리표: "…" (1112), "…" (1112 수업). 날짜는 토픽 머리의 tag date 가 맡는다.
QUOTE_DATE_RE = re.compile(r"[（(]\s*\d{4}(?:\s*수업)?\s*[)）]\s*$")


def is_remote(url: str) -> bool:
    return url.strip().lower().startswith(REMOTE_PREFIXES)


@dataclass
class Container:
    id: str
    classes: set[str]
    attrs: dict[str, str]
    section: str | None
    text: str = ""
    hrefs: list[str] = field(default_factory=list)
    child_classes: set[str] = field(default_factory=set)
    part_text: dict[str, str] = field(default_factory=lambda: defaultdict(str))
    problem_ol_items: list[tuple[int, str]] = field(default_factory=list)


@dataclass
class Doc:
    lang: str | None = None
    ids: set[str] = field(default_factory=set)
    duplicate_ids: set[str] = field(default_factory=set)
    id_section: dict[str, str | None] = field(default_factory=dict)
    hrefs: list[str] = field(default_factory=list)
    external_resources: list[str] = field(default_factory=list)
    section_text: dict[str, str] = field(default_factory=lambda: defaultdict(str))
    containers: dict[str, Container] = field(default_factory=dict)
    widgets: dict[str, set[str]] = field(default_factory=dict)
    scripts_by_id: dict[str, str] = field(default_factory=dict)
    body_text: str = ""
    quotes: list[str] = field(default_factory=list)


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.doc = Doc()
        # (tag, section_id, container_id, widget_id, card_part, ol_state)
        # ol_state: (ol_depth, in_steps_ol, active_li_idx)
        self.stack: list[tuple[str, str | None, str | None, str | None, str | None, tuple[int, bool, int | None]]] = []
        self.raw_tag: str | None = None
        self.script_id: str | None = None
        self.quote_depth = 0

    def _context(self) -> tuple[str | None, str | None, str | None]:
        if not self.stack:
            return None, None, None
        _, sec, con, wid, _, _ = self.stack[-1]
        return sec, con, wid

    def _part(self) -> str | None:
        return self.stack[-1][4] if self.stack else None

    def _ol_state(self) -> tuple[int, bool, int | None]:
        return self.stack[-1][5] if self.stack else (0, False, None)

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        sec, con, wid = self._context()
        part = self._part()
        ol_depth, in_steps_ol, active_li_idx = self._ol_state()
        classes = set(a.get("class", "").split())
        if tag == "html":
            self.doc.lang = a.get("lang")
        el_id = a.get("id")
        if el_id:
            if el_id in self.doc.ids:
                self.doc.duplicate_ids.add(el_id)
            self.doc.ids.add(el_id)
        if tag == "section" and el_id:
            sec = el_id
        if el_id:
            self.doc.id_section[el_id] = sec
        if con is not None:
            self.doc.containers[con].child_classes |= classes
        if wid is not None:
            self.doc.widgets[wid] |= classes
        if el_id and classes & CONTAINER_CLASSES:
            self.doc.containers[el_id] = Container(el_id, classes, a, sec)
            con = el_id
            part = None
            ol_depth, in_steps_ol, active_li_idx = 0, False, None
        if con is not None and classes & CARD_PARTS:
            part = sorted(classes & CARD_PARTS)[0]
            ol_depth, in_steps_ol, active_li_idx = 0, False, None
        if con is not None and part == "problem":
            if tag == "ol":
                if "steps" in classes or in_steps_ol:
                    in_steps_ol = True
                    active_li_idx = None
                else:
                    ol_depth += 1
                    active_li_idx = None
            elif tag == "li" and ol_depth > 0 and not in_steps_ol:
                items = self.doc.containers[con].problem_ol_items
                items.append((ol_depth, ""))
                active_li_idx = len(items) - 1
        if el_id and "widget" in classes:
            self.doc.widgets[el_id] = set()
            wid = el_id
        if tag == "a" and "href" in a:
            self.doc.hrefs.append(a["href"])
            if con is not None:
                self.doc.containers[con].hrefs.append(a["href"])
        # 원격 리소스: 모든 태그의 src, 모든 <link>의 href (<a href>는 broken_links 담당)
        if is_remote(a.get("src", "")):
            self.doc.external_resources.append(a["src"])
        if tag == "link" and is_remote(a.get("href", "")):
            self.doc.external_resources.append(a["href"])
        if tag in ("script", "style"):
            self.raw_tag = tag
            self.script_id = el_id if tag == "script" else None
            if self.script_id:
                self.doc.scripts_by_id[self.script_id] = ""
        if tag in BLOCK_TAGS:
            self._emit("\n")
        if tag == "blockquote":
            if self.quote_depth == 0:
                self.doc.quotes.append("")
            self.quote_depth += 1
        if tag not in VOID_TAGS:
            self.stack.append((tag, sec, con, wid, part, (ol_depth, in_steps_ol, active_li_idx)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.raw_tag = None
            self.script_id = None
        if tag in BLOCK_TAGS:
            self._emit("\n")
        if tag == "blockquote" and self.quote_depth:
            self.quote_depth -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.raw_tag == "script":
            if self.script_id:
                self.doc.scripts_by_id[self.script_id] += data
            return
        if self.raw_tag == "style":
            for m in CSS_URL_RE.finditer(data):
                url = m.group(1) or m.group(2)
                if is_remote(url):
                    self.doc.external_resources.append(url)
            return
        self._emit(data)

    def _emit(self, data):
        if self.raw_tag:
            return
        sec, con, _ = self._context()
        self.doc.body_text += data
        if self.quote_depth:
            self.doc.quotes[-1] += data
        if sec:
            self.doc.section_text[sec] += data
        if con:
            self.doc.containers[con].text += data
            part = self._part()
            if part:
                self.doc.containers[con].part_text[part] += data
            if part == "problem":
                _, _, active_li_idx = self._ol_state()
                if active_li_idx is not None:
                    depth, prev = self.doc.containers[con].problem_ol_items[active_li_idx]
                    self.doc.containers[con].problem_ol_items[active_li_idx] = (depth, prev + data)


def parse_html(source: str) -> Doc:
    parser = _Parser()
    parser.feed(source)
    parser.close()
    return parser.doc


def parse_file(path: Path | str) -> Doc:
    return parse_html(Path(path).read_text(encoding="utf-8"))


def math_delimiter_errors(text: str) -> list[str]:
    errors: list[str] = []
    t = text.replace("\\$", "")
    if t.count("$$") % 2:
        errors.append("unbalanced $$ (display math)")
    t = re.sub(r"\$\$.*?\$\$", "", t, flags=re.S)
    if t.count("$") % 2:
        errors.append("unbalanced $ (inline math)")
    return errors


def broken_links(doc: Doc, base_dir: Path) -> list[str]:
    broken: list[str] = []
    cache: dict[Path, Doc] = {}
    for href in doc.hrefs:
        if href.startswith(("http://", "https://", "mailto:")):
            continue
        path_part, _, frag = href.partition("#")
        if not path_part:
            if frag not in doc.ids:
                broken.append(href)
            continue
        target = (Path(base_dir) / unquote(path_part)).resolve()
        if not target.exists():
            broken.append(href)
            continue
        if frag and target.suffix == ".html":
            if target not in cache:
                cache[target] = parse_file(target)
            if frag not in cache[target].ids:
                broken.append(href)
    return broken


@dataclass(frozen=True)
class Problem:
    code: str
    where: str
    detail: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.where}: {self.detail}"


TRACE_REQUIRED_MIN_STEPS = 5


class _LongStepsFinder(HTMLParser):
    """formal 레이어 안의, 생성된 trace-block 밖의 ol.steps 중 <li> 가 많은 것을 토픽 id 로 모은다."""

    def __init__(self) -> None:
        super().__init__()
        self.found: list[str] = []
        self._stack: list[tuple[str, str]] = []  # (tag, kind): topic:<id> | formal | steps | ""
        self._topic = ""
        self._li = 0

    def _has(self, kind: str) -> bool:
        return any(k.startswith(kind) for _, k in self._stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        kind = ""
        if tag == "li" and self._has("steps"):
            self._li += 1
        elif tag in VOID_TAGS:
            return
        if "topic" in classes and a.get("id"):
            kind = f"topic:{a['id']}"
        elif tag == "div" and {"layer", "formal"} <= classes:
            kind = "formal"
        elif tag == "div" and "trace-block" in classes:
            kind = "trace-block"
        elif (tag == "ol" and "steps" in classes and self._has("formal")
              and not (self._has("trace-block") and "data-trace" in a)):
            kind = "steps"
            self._li = 0
        self._stack.append((tag, kind))

    def handle_endtag(self, tag):
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                for _, kind in self._stack[i:]:
                    if kind == "steps" and self._li >= TRACE_REQUIRED_MIN_STEPS:
                        topic = next((k[6:] for _, k in reversed(self._stack) if k.startswith("topic:")), "")
                        self.found.append(topic)
                del self._stack[i:]
                break


def long_hand_traces(source: str) -> list[str]:
    finder = _LongStepsFinder()
    finder.feed(source)
    finder.close()
    return finder.found


@dataclass
class TopicLayout:
    gist: list[tuple[str, str]] = field(default_factory=list)  # (dt, dd) 순서대로
    sum_lead: str | None = None
    open_text: str = ""  # <details> 와 .sum 밖 본문


class _LayoutParser(HTMLParser):
    """layout-v2 검사용: 토픽마다 결론 상자, sum-lead, 접힌 곳·요약 밖 본문을 모은다."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.topics: dict[str, TopicLayout] = {}
        self._stack: list[tuple[str, str]] = []  # (tag, kind): topic:<id> | gist | dt | dd | sum-lead | fold | ""

    def _topic(self) -> TopicLayout | None:
        tid = next((k[6:] for _, k in reversed(self._stack) if k.startswith("topic:")), None)
        return self.topics.get(tid) if tid else None

    def _has(self, kind: str) -> bool:
        return any(k == kind for _, k in self._stack)

    def handle_starttag(self, tag, attrs):
        if tag in VOID_TAGS:
            self.handle_data("\n" if tag == "br" else "")
            return
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        kind = ""
        if tag == "article" and "topic" in classes and a.get("id"):
            kind = f"topic:{a['id']}"
            self.topics[a["id"]] = TopicLayout()
        elif tag == "dl" and "gist" in classes:
            kind = "gist"
        elif tag in ("dt", "dd") and self._has("gist"):
            kind = tag
            topic = self._topic()
            if topic is not None:
                if tag == "dt":
                    topic.gist.append(("", ""))
                elif not topic.gist:
                    topic.gist.append(("", ""))
        elif tag == "p" and "sum-lead" in classes:
            kind = "sum-lead"
            topic = self._topic()
            if topic is not None:
                topic.sum_lead = ""
        elif tag == "details" or (tag == "div" and "sum" in classes):
            kind = "fold"
        self._stack.append((tag, kind))
        if tag in BLOCK_TAGS:
            self.handle_data("\n")

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.handle_data("\n")
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                break

    def handle_data(self, data):
        topic = self._topic()
        if topic is None:
            return
        if self._has("sum-lead"):
            topic.sum_lead = (topic.sum_lead or "") + data
        if self._has("dt") and topic.gist:
            topic.gist[-1] = (topic.gist[-1][0] + data, topic.gist[-1][1])
        elif self._has("dd") and topic.gist:
            topic.gist[-1] = (topic.gist[-1][0], topic.gist[-1][1] + data)
        if not self._has("fold"):
            topic.open_text += data


def topic_layouts(source: str) -> dict[str, TopicLayout]:
    parser = _LayoutParser()
    parser.feed(source)
    parser.close()
    return parser.topics


def _squash(text: str) -> str:
    return " ".join(text.split())


def check_layout_v2(source: str, m: dict) -> list[Problem]:
    """manifest rules 에 layout-v2 가 있는 팩: 결론 상자와 접힌 곳 밖 필수 용어를 본다."""
    out: list[Problem] = []
    layouts = topic_layouts(source)
    for sec in m["sections"]:
        for t in sec["topics"]:
            lay = layouts.get(t["id"])
            if lay is None or not t["layers"]:
                continue
            if not lay.gist or _squash(lay.gist[0][0]) != "결론":
                out.append(Problem("missing-gist", t["id"], '<dl class="gist"> 의 첫 줄이 <dt>결론</dt> 이어야 함'))
            elif lay.sum_lead is not None and _squash(lay.gist[0][1]) != _squash(lay.sum_lead):
                out.append(Problem("gist-sum-mismatch", t["id"], f"결론 {_squash(lay.gist[0][1])!r} ≠ sum-lead {_squash(lay.sum_lead)!r}"))
            out += [Problem("term-only-folded", t["id"], term)
                    for term in t["required_terms"] if term not in lay.open_text]
    return out


SVG_STROKE_CLASSES = frozenset({"fig-accent", "fig-danger", "fig-ink"})
SVG_TEXT_CLASSES = frozenset({"fig-text", "fig-muted", "fig-text-accent", "fig-text-danger"})


class _SvgTextStrokeScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.errors: list[str] = []
        self._stack: list[tuple[str, frozenset[str], str]] = []
        self._in_svg = 0
        self._in_raw = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._in_raw += 1
            return
        if self._in_raw:
            return
        amap = {k.lower(): (v or "") for k, v in attrs}
        cls = frozenset(amap.get("class", "").split())
        stroke = amap.get("stroke", "").strip().lower()
        if t == "svg":
            self._in_svg += 1
        if self._in_svg and t in ("text", "tspan"):
            bad_cls = sorted(cls & SVG_STROKE_CLASSES)
            if bad_cls:
                self.errors.append(f"SVG <{t}>에 선용 클래스 금지: {', '.join(bad_cls)}")
            if stroke and stroke != "none":
                self.errors.append(f"SVG <{t}>에 stroke 속성 금지: {stroke}")
            elif not stroke and not (cls & SVG_TEXT_CLASSES):
                for atag, acls, astroke in reversed(self._stack):
                    if atag == "svg":
                        break
                    if (astroke and astroke != "none") or (acls & SVG_STROKE_CLASSES):
                        self.errors.append(f"SVG <{t}>가 상위 <{atag}>의 stroke를 상속함")
                        break
        self._stack.append((t, cls, stroke))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style"):
            self._in_raw = max(0, self._in_raw - 1)
            return
        if self._in_raw:
            return
        if t == "svg":
            self._in_svg = max(0, self._in_svg - 1)
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == t:
                del self._stack[i:]
                break


def svg_text_stroke_errors(source: str) -> list[str]:
    scanner = _SvgTextStrokeScanner()
    scanner.feed(source)
    return scanner.errors


def check_common(doc: Doc, source: str, path: Path, *, rules: frozenset[str] = frozenset(),
                 traces_dir: Path | None = None) -> list[Problem]:
    name = Path(path).name
    out: list[Problem] = []
    if traces_dir is None:
        traces_dir = Path(path).parent / ".pack" / "자료_복습팩" / "traces"
    out += [Problem(code, tid, "trace 조각이 JSON 과 맞지 않음" if code == "trace-stale" else "trace JSON 없음")
            for code, tid in trace_figs.verify(source, traces_dir)]
    if "trace-v1" in rules:
        out += [Problem("trace-required", topic or name, f"formal ol.steps <li> {TRACE_REQUIRED_MIN_STEPS}개 이상인데 생성된 trace 조각이 없음")
                for topic in long_hand_traces(source)]
    is_note = name.startswith("정리노트_") or any("topic" in c.classes for c in doc.containers.values())
    if is_note:
        out += [Problem("note-pdf-link", name, href) for href in doc.hrefs if is_pdf_link(href)]
        out += [Problem("recording-locator", name, match.group(0))
                for match in RECORDING_LOCATOR_RE.finditer(doc.body_text)]
        out += [Problem("quote-date", name, q.strip()[-40:])
                for q in doc.quotes if QUOTE_DATE_RE.search(q)]
    if doc.lang != "ko":
        out.append(Problem("lang", name, f"<html lang> = {doc.lang!r}"))
    out += [Problem("duplicate-id", name, i) for i in sorted(doc.duplicate_ids)]
    out += [Problem("external", name, u) for u in doc.external_resources if not u.startswith(ALLOWED_EXTERNAL_PREFIXES)]
    out += [Problem("math", name, e) for e in math_delimiter_errors(doc.body_text)]
    out += [Problem("broken-link", name, h) for h in broken_links(doc, Path(path).parent)]
    out += [Problem("leftover-slot", name, s) for s in sorted(set(SLOT_RE.findall(source)))]
    out += [Problem("widget-static-missing", wid, "위젯에 .widget-static 정적 대체물이 없음")
            for wid, classes in sorted(doc.widgets.items()) if "widget-static" not in classes]
    out += [Problem("svg-text-stroke", name, e) for e in svg_text_stroke_errors(source)]
    return out


def check_note(doc: Doc, m: dict) -> list[Problem]:
    out: list[Problem] = []
    preview_section = None
    for sec in m["sections"]:
        if sec["id"] not in doc.ids:
            out.append(Problem("missing-section", sec["id"], "섹션 id 없음"))
        for t in sec["topics"]:
            if t["id"] == m["preview_topic"]:
                preview_section = sec["id"]
            con = doc.containers.get(t["id"])
            if con is None:
                out.append(Problem("missing-topic", t["id"], "토픽 없음"))
                continue
            if con.section != sec["id"]:
                out.append(Problem("wrong-section", t["id"], f"{con.section} 안에 있음 (기대: {sec['id']})"))
            out += [Problem("missing-term", t["id"], term) for term in t["required_terms"] if term not in con.text]
            out += [Problem("missing-layer", t["id"], layer) for layer in t["layers"] if layer not in con.child_classes]
            if t["supp"] and ("supp" not in con.child_classes
                              or not any(label in con.text for label in (SUPP_LABEL, *LEGACY_SUPP_LABELS))):
                out.append(Problem("missing-supp", t["id"], f"layer supp + '{SUPP_LABEL}' 필요"))
            # 페이지 요약 패널(#sum-for)이 있는 템플릿으로 만든 팩만 검사한다.
            if SUM_PANEL_ID in doc.ids and t["layers"] and "sum" not in con.child_classes:
                out.append(Problem("missing-sum", t["id"], '<div class="sum" hidden> 페이지 요약 없음'))
    texts: dict[str, str] = {}
    for sec in m["sections"]:
        if sec["id"] != preview_section:
            texts[sec["id"]] = doc.section_text.get(sec["id"], "")
            continue
        for t in sec["topics"]:
            if t["id"] != m["preview_topic"] and t["id"] in doc.containers:
                texts[t["id"]] = doc.containers[t["id"]].text
    for where, text in texts.items():
        out += [Problem("forbidden-term", where, term) for term in m["forbidden_outside_preview"] if term in text]
    for link in m["links"]:
        con = doc.containers.get(link["topic"])
        if con is None or link["href"] not in con.hrefs:
            out.append(Problem("missing-link", link["topic"], link["href"]))
    return out


# lecture-code 카드 본문은 standalone이어야 한다: 출처는 배지 인용과 '강의 예제 보기'에만 둔다.
BADGE_LEAD_RE = re.compile(r'강의 예제 기반 자체 출제\s*(?:S\d+ p\d+(?: · 추가 근거 p\d+(?:,\d+)*)?)?')
LECTURE_REF_RE = re.compile(
    r'강의|정리노트|슬라이드|S\d+ p\d+'
    # 페이지 참조(p28의)는 두 자리 이상만 본다. p1·p2 같은 포인터 변수 이름과 구별한다.
    r'|(?<![A-Za-z0-9_>*&])p\d{2,}(?=의|에서)'
    # 다른 문항 참조(P3의, P3번, P3 문제)만 본다. '노드 P1을' 같은 이름은 허용한다.
    r'|(?<![A-Za-z0-9_])P\d+(?=의|에서|번|\s*문제)'
    r'|(?:앞|위|이전|다른) 문제')


def lecture_ref_hits(card: Container) -> list[str]:
    texts = [BADGE_LEAD_RE.sub("", card.part_text.get("problem", ""), count=1)]
    texts += [card.part_text.get(part, "") for part in ("hint", "solution", "answer")]
    return [m.group(0) for text in texts for m in LECTURE_REF_RE.finditer(text)]


CIRCLED_INDEX_RE = re.compile(r"[\u2460-\u2473]")
SUBQUESTION_LABEL_RE = re.compile(r"^\([A-Z]\)")
NESTED_SUBQUESTION_LABEL_RE = re.compile(r"^\((?:[A-Z]|[ivx]+)\)")


def check_card_indexing(card_id: str, card: Container) -> list[Problem]:
    out: list[Problem] = []
    for part in ("problem", "hint", "solution", "answer"):
        hits = list(dict.fromkeys(CIRCLED_INDEX_RE.findall(card.part_text.get(part, ""))))
        if hits:
            out.append(Problem("circled-index", card_id, f".{part}에 원문자 {''.join(hits)} 사용 금지"))
    for depth, item_text in card.problem_ol_items:
        lead = item_text.strip()
        pattern = SUBQUESTION_LABEL_RE if depth == 1 else NESTED_SUBQUESTION_LABEL_RE
        if not pattern.match(lead):
            snippet = _squash(lead)[:30]
            out.append(Problem("subquestion-index", card_id, f".problem <ol><li> 라벨은 (A), (B) 형식이어야 함: {snippet!r}"))
    return out


def check_review(doc: Doc, m: dict) -> list[Problem]:
    out: list[Problem] = []
    expected={q['id'] for q in m['problems']}
    for ident,container in doc.containers.items():
        if 'card' in container.attrs.get('class','').split() and ident not in expected:
            out.append(Problem('extra-card',ident,'manifest에 없는 카드'))
    out += [Problem("forbidden-term", "review", term) for term in m["forbidden_outside_preview"] if term in doc.body_text]
    for q in m["problems"]:
        card = doc.containers.get(q["id"])
        if card is None:
            out.append(Problem("missing-card", q["id"], "카드 없음"))
            continue
        kind = q.get("source_kind", "past-exam")
        if card.attrs.get("data-source-kind", "past-exam") != kind:
            out.append(Problem("card-source-kind", q["id"], "출처 종류 불일치"))
        if kind=='lecture-code' and ('강의 예제 보기' not in card.text or '강의 예제 기반 자체 출제' not in card.text):
            out.append(Problem('lecture-label',q['id'],'강의 예제·자체 출제 표기 필요'))
        if kind=='lecture-code' and (hits:=lecture_ref_hits(card)):
            out.append(Problem('lecture-standalone',q['id'],', '.join(hits)))
        if card.attrs.get("data-source") != q["source"]:
            out.append(Problem("card-source", q["id"], f"data-source={card.attrs.get('data-source')!r}"))
        missing = CARD_PARTS - card.child_classes
        if missing:
            out.append(Problem("card-parts", q["id"], ", ".join(sorted(missing))))
        out += [Problem("card-term", q["id"], term) for term in q["terms"] if term not in card.text]
        out += check_card_indexing(q["id"], card)
    return out


def check_file(path: Path | str, *, traces_dir: Path | None = None) -> list[Problem]:
    source = Path(path).read_text(encoding="utf-8")
    return check_common(parse_html(source), source, Path(path), traces_dir=traces_dir)


def check_pack(m: dict, note_path: Path | str, review_path: Path | str, *,
               traces_dir: Path | None = None) -> list[Problem]:
    out: list[Problem] = []
    rules = frozenset(m.get("rules", []))
    for path, extra in ((note_path, check_note), (review_path, check_review)):
        source = Path(path).read_text(encoding="utf-8")
        doc = parse_html(source)
        out += check_common(doc, source, Path(path), rules=rules if extra is check_note else frozenset(),
                            traces_dir=traces_dir) + extra(doc, m)
        if extra is check_note and "layout-v2" in rules:
            out += check_layout_v2(source, m)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--manifest")
    ap.add_argument("--note")
    ap.add_argument("--review")
    ap.add_argument("--traces", help="trace JSON 폴더 (기본: 노트 옆 .pack/자료_복습팩/traces)")
    args = ap.parse_args(argv)
    problems: list[Problem] = []
    if args.manifest:
        if not (args.note and args.review):
            ap.error("--manifest에는 --note와 --review가 필요")
        problems += check_pack(manifest_mod.load(args.manifest), args.note, args.review,
                              traces_dir=Path(args.traces) if args.traces else None)
    for name in args.files:
        problems += check_file(name, traces_dir=Path(args.traces) if args.traces else None)
    for p in problems:
        print(p)
    print("OK" if not problems else f"FAIL ({len(problems)})")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
