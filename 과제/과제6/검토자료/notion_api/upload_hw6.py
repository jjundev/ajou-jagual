"""Upload 과제6/보고서_노션.md as a new native Notion page and verify readback.

Follows .agents/skills/notion-report-sync/references/native-report-upload.md.
Run: python3 과제/과제6/검토자료/notion_api/upload_hw6.py
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".agents/skills/notion-report-sync/scripts"))
from notion_report import NotionAPI  # noqa: E402
from notion_images import compare_images, download_file, file_url, send_upload  # noqa: E402

EVID = Path(__file__).resolve().parent
HW6_DIR = ROOT / "과제/과제6"
REPORT = HW6_DIR / "보고서_노션.md"
SOURCE = HW6_DIR / "HW6.c"
PARENT = "3e2b06d2-63bc-803a-bbc0-fb62531e78e0"
TITLE = "HW6: 인터럽트 이벤트 정렬 보고서"

SHOT_MAP = [
    ("검토자료/실행화면/모드0_시뮬레이션.png", HW6_DIR / "검토자료/실행화면/모드0_시뮬레이션.png", "hw6-mode0-simulation.png"),
    ("검토자료/실행화면/모드1_벤치마크.png", HW6_DIR / "검토자료/실행화면/모드1_벤치마크.png", "hw6-mode1-benchmark.png"),
]

PLAN_PATH = EVID / "plan.json"
MANIFEST_PATH = EVID / "manifest.json"
REMOTE_PATH = EVID / "remote-blocks.json"
VERIFY_PATH = EVID / "verify-report.json"
NBSP = "\u00a0"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unesc(s: str) -> str:
    return re.sub(r"\\(.)", r"\1", s)


def rt(text: str, bold: bool = False) -> list[dict]:
    out = []
    for i in range(0, len(text), 2000):
        item = {"type": "text", "text": {"content": text[i : i + 2000]}}
        if bold:
            item["annotations"] = {"bold": True}
        out.append(item)
    return out


def inline(md: str) -> list[dict]:
    items = []
    for k, part in enumerate(re.split(r"(?<!\\)\*\*", md)):
        if part:
            items += rt(unesc(part), bold=(k % 2 == 1))
    return items


def para(md: str = "") -> dict:
    return {"type": "paragraph", "paragraph": {"rich_text": inline(md) if md else []}}


def cell_text(raw: str, is_source: bool) -> list[dict]:
    text = unesc(raw.replace("<br>", "\n"))
    if is_source:
        text = re.sub(r"^ +", lambda m: NBSP * len(m.group(0)), text, flags=re.M)
    return rt(text)


def build_table(lines: list[str], is_source_table: bool) -> dict:
    body = "\n".join(lines)
    rows = re.findall(r"<tr>\n(.*?)\n</tr>", body, re.S)
    parsed = [re.findall(r"<td>(.*?)</td>", r, re.S) for r in rows]
    width = len(parsed[0])
    children = []
    for ri, cells in enumerate(parsed):
        assert len(cells) == width, (ri, len(cells), width)
        children.append(
            {
                "type": "table_row",
                "table_row": {
                    "cells": [
                        cell_text(c, is_source_table and ri > 0 and ci == 0)
                        for ci, c in enumerate(cells)
                    ]
                },
            }
        )
    return {
        "type": "table",
        "table": {
            "table_width": width,
            "has_column_header": True,
            "has_row_header": False,
            "children": children,
        },
    }


def build_plan() -> list[dict]:
    lines = REPORT.read_text(encoding="utf-8").split("\n")
    shot_lookup = {rel: (path, fname) for rel, path, fname in SHOT_MAP}
    blocks, i, seen_shots = [], 0, []
    while i < len(lines):
        ln = lines[i]
        if ln == "":
            i += 1
            continue
        if ln.startswith("<table_of_contents"):
            blocks.append({"type": "table_of_contents", "table_of_contents": {"color": "gray"}})
        elif ln == "<empty-block/>":
            blocks.append(para())
        elif ln.startswith("## "):
            blocks.append({"type": "heading_2", "heading_2": {"rich_text": inline(ln[3:])}})
        elif ln.startswith("# "):
            blocks.append({"type": "heading_1", "heading_1": {"rich_text": inline(ln[2:])}})
        elif ln.startswith("```"):
            lang = ln[3:].strip() or "plain text"
            j = i + 1
            while lines[j] != "```":
                j += 1
            code = "\n".join(lines[i + 1 : j])
            blocks.append({"type": "code", "code": {"language": lang, "rich_text": rt(code)}})
            i = j
        elif ln.startswith("<table"):
            j = i
            while lines[j] != "</table>":
                j += 1
            is_src = "<td>소스코드</td>" in "\n".join(lines[i : j + 1])
            blocks.append(build_table(lines[i : j + 1], is_src))
            i = j
        elif ln.startswith("!["):
            m = re.match(r"^!\[(.*?)\]\((.*?)\)$", ln)
            assert m, ln
            alt, rel = m.group(1), m.group(2)
            assert alt == "", f"Unexpected caption: {alt!r}"
            assert rel in shot_lookup, rel
            path, fname = shot_lookup[rel]
            assert path.exists(), path
            blocks.append({"type": "image", "_shot": str(path), "_upload_name": fname, "_rel": rel})
            seen_shots.append(rel)
        else:
            blocks.append(para(ln))
        i += 1
    assert seen_shots == [rel for rel, _, _ in SHOT_MAP], seen_shots
    return blocks


def upload_image(api: NotionAPI, path: Path, upload_name: str) -> tuple[dict, str]:
    data = path.read_bytes()
    up = api.request(
        "POST",
        "file_uploads",
        {"mode": "single_part", "filename": upload_name, "content_type": "image/png"},
    )
    uid = up["id"]
    send_upload(api, uid, upload_name, data, "image/png")
    block = {
        "type": "image",
        "image": {"type": "file_upload", "file_upload": {"id": uid}, "caption": []},
    }
    return block, uid


def plain_text_of(rich_text: list[dict]) -> str:
    return "".join(
        item.get("plain_text") if "plain_text" in item else item.get("text", {}).get("content", "")
        for item in rich_text
    )


def verify_remote(api: NotionAPI, pid: str, planned: list[dict]) -> dict:
    remote_blocks = api.children(pid)
    for b in remote_blocks:
        if b["type"] == "table":
            b["_rows"] = api.children(b["id"])
    REMOTE_PATH.write_text(json.dumps(remote_blocks, ensure_ascii=False, indent=2), encoding="utf-8")

    assert len(remote_blocks) == len(planned), (len(remote_blocks), len(planned))

    type_counts: dict[str, int] = {}
    empty_para_count = 0
    toc_colors = []
    source_cells_checked = 0
    code_annotation_hits = 0
    image_results = []
    appendix_ok = False

    source_raw = SOURCE.read_text(encoding="utf-8").rstrip("\n")
    # Strip comments same as build_report.py for source cell membership verification
    marked = re.sub(
        r"/\*.*?\*/",
        lambda m: "\n".join(["\0"] * (m.group(0).count("\n") + 1)),
        source_raw,
        flags=re.S,
    )
    marked = re.sub(r"//[^\n]*", "\0", marked)
    stripped_lines = set()
    for line in marked.split("\n"):
        bare = line.replace("\0", "")
        if "\0" in line and not bare.strip():
            continue
        stripped_lines.add(bare.rstrip())

    for idx, (exp, got) in enumerate(zip(planned, remote_blocks)):
        t = exp["type"]
        assert got["type"] == t, (idx, t, got["type"])
        type_counts[t] = type_counts.get(t, 0) + 1

        if t == "table_of_contents":
            toc_colors.append(got["table_of_contents"].get("color"))
        elif t in ("paragraph", "heading_1", "heading_2"):
            exp_txt = plain_text_of(exp[t]["rich_text"])
            got_txt = plain_text_of(got[t]["rich_text"])
            assert exp_txt == got_txt, (idx, t, exp_txt, got_txt)
            if t == "paragraph" and exp_txt == "":
                empty_para_count += 1
        elif t == "code":
            exp_txt = plain_text_of(exp["code"]["rich_text"])
            got_txt = plain_text_of(got["code"]["rich_text"])
            assert exp_txt == got_txt, (idx, "code mismatch")
            assert got["code"]["language"] == exp["code"]["language"]
            if exp["code"]["language"] == "c":
                appendix_ok = got_txt == source_raw
        elif t == "table":
            exp_rows = exp["table"]["children"]
            got_rows = got["_rows"]
            assert len(exp_rows) == len(got_rows), (idx, len(exp_rows), len(got_rows))
            is_src_table = plain_text_of(exp_rows[0]["table_row"]["cells"][0]) == "소스코드"
            for ri, (er, gr) in enumerate(zip(exp_rows, got_rows)):
                ecells = er["table_row"]["cells"]
                gcells = gr["table_row"]["cells"]
                assert len(ecells) == len(gcells)
                for ci, (ec, gc) in enumerate(zip(ecells, gcells)):
                    et = plain_text_of(ec)
                    gt = plain_text_of(gc)
                    assert et == gt, (idx, ri, ci, et[:80], gt[:80])
                    if is_src_table and ri > 0 and ci == 0:
                        source_cells_checked += 1
                        for item in gc:
                            if item.get("annotations", {}).get("code"):
                                code_annotation_hits += 1
                        restored = gt.replace(NBSP, " ")
                        for line in restored.split("\n"):
                            if line.rstrip():
                                assert line.rstrip() in stripped_lines, (idx, ri, line)
        elif t == "image":
            local_path = Path(exp["_shot"])
            url = file_url(got)
            downloaded = download_file(url)
            bytes_eq, pixels_eq = compare_images(local_path.read_bytes(), downloaded)
            cap = plain_text_of(got["image"].get("caption", []))
            image_results.append(
                {
                    "block_id": got["id"],
                    "rel": exp["_rel"],
                    "bytes_equal": bytes_eq,
                    "pixels_equal": pixels_eq,
                    "caption": cap,
                }
            )
            assert pixels_eq, (exp["_rel"], bytes_eq, pixels_eq)
            assert cap == "", cap

    assert toc_colors == ["gray"], toc_colors
    assert code_annotation_hits == 0, code_annotation_hits
    assert appendix_ok, "Appendix source mismatch"

    summary = {
        "page_id": pid,
        "total_blocks": len(remote_blocks),
        "type_counts": type_counts,
        "toc_colors": toc_colors,
        "empty_paragraph_count": empty_para_count,
        "source_cells_checked": source_cells_checked,
        "code_annotation_hits": code_annotation_hits,
        "appendix_matches_source": appendix_ok,
        "images": image_results,
    }
    VERIFY_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    EVID.mkdir(parents=True, exist_ok=True)
    api = NotionAPI()
    blocks = build_plan()

    plan_doc = {
        "parent_id": PARENT,
        "title": TITLE,
        "report_path": str(REPORT),
        "report_sha256": sha256_file(REPORT),
        "source_path": str(SOURCE),
        "source_sha256": sha256_file(SOURCE),
        "shots": [
            {"rel": rel, "path": str(p), "sha256": sha256_file(p), "upload_name": fname}
            for rel, p, fname in SHOT_MAP
        ],
        "planned_block_count": len(blocks),
        "blocks": blocks,
    }
    PLAN_PATH.write_text(json.dumps(plan_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    man = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}
    if not man.get("page_id"):
        # Safety check: verify no existing HW6 page under parent
        existing = [
            c["child_page"]["title"]
            for c in api.children(PARENT)
            if c.get("type") == "child_page" and not c.get("archived")
        ]
        if any("HW6" in t for t in existing):
            raise SystemExit(f"Existing HW6 page found under parent: {existing}")

        page = api.request(
            "POST",
            "pages",
            {"parent": {"page_id": PARENT}, "properties": {"title": {"title": rt(TITLE)}}},
        )
        man = {
            "parent_id": PARENT,
            "title": TITLE,
            "page_id": page["id"],
            "url": page["url"],
            "report_sha256": plan_doc["report_sha256"],
            "source_sha256": plan_doc["source_sha256"],
            "done": 0,
            "planned": len(blocks),
            "uploads": {},
        }
        MANIFEST_PATH.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    pid = man["page_id"]
    print(f"Page: {pid} | {man['url']} | planned blocks: {len(blocks)}")

    while man["done"] < len(blocks):
        start = man["done"]
        batch = blocks[start : start + 8]
        payload = []
        for b in batch:
            if b["type"] == "image":
                img_block, uid = upload_image(api, Path(b["_shot"]), b["_upload_name"])
                man["uploads"][b["_rel"]] = uid
                payload.append(img_block)
            else:
                payload.append(b)
        man["pending"] = [start, start + len(batch)]
        MANIFEST_PATH.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

        before = len(api.children(pid))
        if before != start:
            raise SystemExit(f"Remote has {before} children, manifest says {start}; inspect")
        try:
            api.request("PATCH", f"blocks/{pid}/children", {"children": payload})
        except Exception as e:
            print("Write uncertain:", e)
        after = len(api.children(pid))
        if after != start + len(batch):
            raise SystemExit(f"After write: {after}, expected {start + len(batch)}; inspect")
        man["done"] = after
        man.pop("pending", None)
        MANIFEST_PATH.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Uploaded {after} / {len(blocks)}")

    summary = verify_remote(api, pid, blocks)
    print("Verification summary:")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
