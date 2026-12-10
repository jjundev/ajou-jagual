import json
import pathlib
import sys

run_dir = pathlib.Path(sys.argv[1])
trace = json.loads((run_dir / "trace.json").read_text(encoding="utf-8"))
c_lines = (run_dir / "evidence" / "c-accesses.txt").read_text(encoding="utf-8").splitlines()

c_cases = {}
cur = None
for line in c_lines:
    parts = line.split()
    if parts[0] == "CASE":
        cur = parts[1]
        c_cases[cur] = {"writes": [], "final": None}
    elif parts[0] == "WRITE":
        c_cases[cur]["writes"].append((parts[1], int(parts[2])))
    elif parts[0] == "FINAL":
        c_cases[cur]["final"] = [int(x) for x in parts[1:]]

report = []
for name, expected in c_cases.items():
    snaps = trace[name]["snapshots"]
    js_writes = []
    for snap in snaps:
        for w in snap["writes"]:
            cid = w["cellId"]
            if cid.startswith("a.") or cid.startswith("h."):
                js_writes.append((cid, w["after"]["value"]))
    assert js_writes == expected["writes"], f"{name} writes mismatch:\nJS: {js_writes}\nC : {expected['writes']}"
    last_cells = snaps[-1]["state"]["cells"]
    js_final = [last_cells[f"a.{i}"]["value"]["value"] for i in range(5)]
    assert js_final == expected["final"], f"{name} final mismatch: {js_final} != {expected['final']}"
    report.append(f"{name}: OK (snapshots={len(snaps)}, array/heap writes={len(js_writes)}, final={js_final})")

out = "\n".join(report) + "\n"
(run_dir / "evidence" / "independent.txt").write_text(out, encoding="utf-8")
print(out, end="")
