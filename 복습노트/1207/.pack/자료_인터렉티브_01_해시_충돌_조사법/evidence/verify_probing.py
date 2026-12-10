import json
import subprocess
import sys
from pathlib import Path

run_dir = Path(sys.argv[1])
ev_dir = run_dir / "evidence"
oracle_c = ev_dir / "probing_oracle.c"
oracle_bin = ev_dir / "probing_oracle_bin"

subprocess.run(
    ["clang", "-std=c17", "-Wall", "-Wextra", "-fsanitize=undefined", str(oracle_c), "-o", str(oracle_bin)],
    check=True,
)
out = subprocess.run([str(oracle_bin)], check=True, capture_output=True, text=True).stdout
oracle_bin.unlink()

oracle_cases = {}
cur = None
for line in out.strip().splitlines():
    parts = line.split()
    if parts[0] == "CASE":
        cur = parts[1]
        oracle_cases[cur] = {"probes": [], "stores": [], "final": None}
    elif parts[0] == "PROBE":
        kv = dict(p.split("=") for p in parts[1:])
        oracle_cases[cur]["probes"].append({k: int(v) for k, v in kv.items()})
    elif parts[0] == "STORE":
        kv = dict(p.split("=") for p in parts[1:])
        oracle_cases[cur]["stores"].append({
            "key": int(kv["key"]),
            "pos": int(kv["pos"]),
            "ht": [int(x) for x in kv["ht"].split(",")],
            "col": int(kv["col"]),
        })
    elif parts[0] == "FINAL":
        kv = dict(p.split("=") for p in parts[2:])
        oracle_cases[cur]["final"] = {
            "ht": [int(x) for x in kv["ht"].split(",")],
            "col": int(kv["col"]),
        }

traces = json.loads((run_dir / "trace.json").read_text(encoding="utf-8"))
summary = {"compiler": "clang -std=c17 -Wall -Wextra -fsanitize=undefined", "cases": {}, "status": "pass"}

for case_id, trace in traces.items():
    probes = []
    stores = []
    for snap in trace["snapshots"]:
        cells = snap["state"]["cells"]
        if snap["at"]["line"] == 9 and snap["reads"]:
            cid = snap["reads"][0]
            pos = int(cid.split(".")[1])
            probes.append({
                "key": cells["run.key"]["value"]["value"],
                "i": cells["run.i"]["value"]["value"],
                "pos": pos,
                "val": cells[cid]["value"]["value"],
            })
        if snap["at"]["line"] == 10 and snap["writes"]:
            cid = snap["writes"][0]["cellId"]
            pos = int(cid.split(".")[1])
            stores.append({
                "key": cells["run.key"]["value"]["value"],
                "pos": pos,
                "ht": [cells[f"ht.{j}"]["value"]["value"] for j in range(7)],
                "col": cells["run.collisions"]["value"]["value"],
            })
    last_cells = trace["snapshots"][-1]["state"]["cells"]
    final = {
        "ht": [last_cells[f"ht.{j}"]["value"]["value"] for j in range(7)],
        "col": last_cells["run.collisions"]["value"]["value"],
    }
    expected = oracle_cases[case_id]
    assert probes == expected["probes"], f"{case_id} probe mismatch: {probes} != {expected['probes']}"
    assert stores == expected["stores"], f"{case_id} store mismatch: {stores} != {expected['stores']}"
    assert final == expected["final"], f"{case_id} final mismatch: {final} != {expected['final']}"
    summary["cases"][case_id] = {
        "snapshots": len(trace["snapshots"]),
        "probes_checked": len(probes),
        "stores_checked": len(stores),
        "final_ht": final["ht"],
        "final_collisions": final["col"],
    }

(ev_dir / "independent.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
