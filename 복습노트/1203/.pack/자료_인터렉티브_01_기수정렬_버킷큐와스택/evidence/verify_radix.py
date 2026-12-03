"""Compare every scenario snapshot to arrays and FIFO/LIFO indices from C."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
LECTURE = [28, 93, 39, 81, 62, 72, 38, 26]
BOUNDARIES = [99, 9, 0, 90, 11, 10, 11, 1]
CASES = {
    "default": (LECTURE, False),
    "lecture-lifo": (LECTURE, True),
    "boundary-fifo": (BOUNDARIES, False),
    "boundary-lifo": (BOUNDARIES, True),
}


def parse(line):
    line, place, out, digit, value, *data = map(int, line.split())
    array = data[:8]
    cursor = 8
    groups = []
    for _ in range(10):
        size = data[cursor]
        cursor += 1
        groups.append(data[cursor:cursor + size])
        cursor += size
    assert cursor == len(data)
    return line, place, out, digit, value, array, groups


def compare(key, steps, rows, lifo):
    stages = []
    last_read = None
    counts = {"insertions": 0, "removals": 0, "list_writes": 0}
    for index, (step, row) in enumerate(zip(steps, rows, strict=True)):
        line, place, out, digit, value, array, groups = row
        assert not step["diagnostic"], (key, index)
        assert not index or step["at"]["line"] == line, (key, index, line)
        cells = step["state"]["cells"]
        cell_value = lambda cell_id: cells[cell_id]["value"]["value"]
        assert (cell_value("run.d"), cell_value("run.out")) == (place, out), (key, index)
        assert [cell_value(f"list.{i}") for i in range(8)] == array, (key, index)
        actual_groups = [[] for _ in range(10)]
        for i in range(8):
            entry = cell_value(f"pending.{i}")
            if entry != -1:
                actual_groups[entry // place % 10].append(entry)
        assert actual_groups == groups, (key, index)
        reads, writes = step["reads"], step["writes"]
        write_ids = [event["cellId"] for event in writes]
        if line == 3:
            assert len(reads) == 1 and reads[0].startswith("list.") and cell_value(reads[0]) == value
            last_read = int(reads[0].split(".")[1])
        elif line == 5:
            assert write_ids == [f"pending.{last_read}"] and cell_value(write_ids[0]) == value
            assert writes[0]["before"]["value"] == -1
            counts["insertions"] += 1
        elif line == 9 and reads:
            prior = rows[index - 1][-1][digit]
            assert len(reads) == 1 and reads[0].startswith("pending.")
            assert cell_value(reads[0]) == value == prior[-1 if lifo else 0]
        elif line == 9:
            assert write_ids == steps[index - 1]["reads"]
            assert writes[0]["before"]["value"] == value and cell_value(write_ids[0]) == -1
            counts["removals"] += 1
        elif line == 10:
            assert write_ids == [f"list.{out}"] and cell_value(write_ids[0]) == value
            counts["list_writes"] += 1
        elif line == 12:
            assert all(not bucket for bucket in groups)
            stages.append({"place": place, "list": array})
    assert list(counts.values()) == [16, 16, 16]
    assert len(stages) == 2
    return {"snapshots": len(steps), "passes": stages, **counts}


def main(path):
    traces = json.loads(path.read_text())
    assert set(traces) == set(CASES)
    with tempfile.TemporaryDirectory() as temp:
        binary = Path(temp) / "radix-oracle"
        subprocess.run(["clang", "-std=c17", "-Wall", "-Wextra", "-Werror",
                        "-fsanitize=undefined", str(ROOT / "radix_oracle.c"), "-o", str(binary)], check=True)
        compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
        results = {}
        for key, (array, lifo) in CASES.items():
            output = subprocess.check_output([str(binary), str(int(lifo)), *map(str, array)],
                                             text=True, stderr=subprocess.PIPE)
            rows = [parse(line) for line in output.splitlines()]
            results[key] = compare(key, traces[key]["snapshots"], rows, lifo)
    print(json.dumps({"status": "pass", "compiler": compiler, "cases": results}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
