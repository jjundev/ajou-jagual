import json
import pathlib
import sys

run_dir = pathlib.Path(sys.argv[1])
trace = json.loads((run_dir / "trace.json").read_text(encoding="utf-8"))

CASES = {
    "default": [4, 6, 8, 12, 15],
    "skewed": [1, 2, 4, 8, 16],
    "equal": [5, 5, 5, 5, 5],
    "heavy": [1, 2, 3, 4, 30],
}

def oracle(vals):
    h = [None] + list(vals)
    sz = len(vals)
    writes = []

    def pop_min():
        nonlocal sz
        top = h[1]
        last = h[sz]
        sz -= 1
        h[1] = last
        writes.append(("heap.1", last))
        p = 1
        while p * 2 <= sz:
            c = p * 2
            if c < sz and h[c + 1] < h[c]:
                c += 1
            if h[p] <= h[c]:
                break
            pv, cv = h[p], h[c]
            h[p], h[c] = cv, pv
            writes.append((f"heap.{p}", cv))
            writes.append((f"heap.{c}", pv))
            p = c
        return top

    def push_min(val):
        nonlocal sz
        sz += 1
        h[sz] = val
        writes.append((f"heap.{sz}", val))
        p = sz
        while p > 1:
            par = p // 2
            if h[p] < h[par]:
                cv, pv = h[p], h[par]
                h[p], h[par] = pv, cv
                writes.append((f"heap.{p}", pv))
                writes.append((f"heap.{par}", cv))
                p = par
            else:
                break

    merged = []
    m = 0
    while sz > 1:
        a = pop_min()
        b = pop_min()
        s = a + b
        merged.append(s)
        writes.append((f"merged.{m}", s))
        m += 1
        push_min(s)

    return writes, h[1], merged

report = []
for name, vals in CASES.items():
    exp_writes, exp_root, exp_merged = oracle(vals)
    snaps = trace[name]["snapshots"]
    js_writes = []
    for snap in snaps:
        for w in snap["writes"]:
            cid = w["cellId"]
            if cid.startswith("heap.") or cid.startswith("merged."):
                js_writes.append((cid, w["after"]["value"]))
    assert js_writes == exp_writes, f"{name} writes mismatch:\nJS: {js_writes}\nPY: {exp_writes}"
    last_cells = snaps[-1]["state"]["cells"]
    js_root = last_cells["heap.1"]["value"]["value"]
    js_merged = [last_cells[f"merged.{i}"]["value"]["value"] for i in range(4)]
    assert js_root == exp_root and js_merged == exp_merged, f"{name} final mismatch"
    report.append(f"{name}: OK (snapshots={len(snaps)}, array writes={len(js_writes)}, root={js_root}, merged={js_merged})")

out = "\n".join(report) + "\n"
(run_dir / "evidence" / "independent.txt").write_text(out, encoding="utf-8")
print(out, end="")
