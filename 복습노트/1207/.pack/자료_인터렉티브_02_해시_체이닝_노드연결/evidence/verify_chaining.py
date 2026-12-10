import json
import subprocess
import sys
from pathlib import Path

run_dir = Path(sys.argv[1])
ev_dir = run_dir / "evidence"
oracle_c = ev_dir / "chaining_oracle.c"
oracle_bin = ev_dir / "chaining_oracle_bin"

subprocess.run(
    ["clang", "-std=c17", "-Wall", "-Wextra", "-fsanitize=undefined", str(oracle_c), "-o", str(oracle_bin)],
    check=True,
)
out = subprocess.run([str(oracle_bin)], check=True, capture_output=True, text=True).stdout
oracle_bin.unlink()

oracle = {}
cur = None
for line in out.strip().splitlines():
    parts = line.split()
    if parts[0] == "CASE":
        cur = parts[1]
        oracle[cur] = {"attaches": [], "walks": [], "buckets": {}}
    elif parts[0] == "ATTACH":
        oracle[cur]["attaches"].append(" ".join(parts[1:]))
    elif parts[0] == "WALK":
        oracle[cur]["walks"].append(" ".join(parts[1:]))
    elif parts[0] == "BUCKET":
        b = int(parts[1])
        oracle[cur]["buckets"][b] = parts[2:]

traces = json.loads((run_dir / "trace.json").read_text(encoding="utf-8"))
summary = {"compiler": "clang -std=c17 -Wall -Wextra -fsanitize=undefined", "cases": {}, "status": "pass"}

for case_id, trace in traces.items():
    attaches = []
    walks = []
    for snap in trace["snapshots"]:
        cells = snap["state"]["cells"]
        line = snap["at"]["line"]
        if line == 10 and snap["writes"]:
            w = snap["writes"][0]
            b = int(w["cellId"].split(".")[1])
            nid = w["after"]["target"].split(".")[0]
            key = cells[f"{nid}.key"]["value"]["value"]
            attaches.append(f"head bucket={b} node={nid} key={key}")
        elif line == 14 and snap["writes"]:
            w = snap["writes"][0]
            fid = w["cellId"].split(".")[0]
            b = cells[f"{fid}.idx"]["value"]["value"]
            frm = w["before"]["target"].split(".")[0]
            to = w["after"]["target"].split(".")[0]
            walks.append(f"bucket={b} from={frm} to={to}")
        elif line == 15 and snap["writes"]:
            w = snap["writes"][0]
            tail = w["cellId"].split(".")[0]
            nid = w["after"]["target"].split(".")[0]
            key = cells[f"{nid}.key"]["value"]["value"]
            fid = snap["state"]["activeFrame"]
            b = cells[f"{fid}.idx"]["value"]["value"]
            attaches.append(f"tail bucket={b} tail={tail} node={nid} key={key}")

    last_cells = trace["snapshots"][-1]["state"]["cells"]
    buckets = {}
    for b in range(7):
        chain = []
        target = last_cells[f"ht.{b}"]["value"]["target"]
        while target is not None:
            nid = target.split(".")[0]
            key = last_cells[f"{nid}.key"]["value"]["value"]
            chain.append(f"{nid}:{key}")
            target = last_cells[f"{nid}.link"]["value"]["target"]
        buckets[b] = chain

    exp = oracle[case_id]
    assert attaches == exp["attaches"], f"{case_id} attach mismatch: {attaches} != {exp['attaches']}"
    assert walks == exp["walks"], f"{case_id} walk mismatch: {walks} != {exp['walks']}"
    assert buckets == exp["buckets"], f"{case_id} bucket mismatch: {buckets} != {exp['buckets']}"
    summary["cases"][case_id] = {
        "snapshots": len(trace["snapshots"]),
        "attaches_checked": len(attaches),
        "walks_checked": len(walks),
        "non_empty_buckets": {str(k): v for k, v in buckets.items() if v},
    }

(ev_dir / "independent.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
