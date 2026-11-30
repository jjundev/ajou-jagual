import json, pathlib, subprocess, sys

def partition(a, left, right, log):
    low, high, pivot = left, right + 1, a[left]
    while True:
        low += 1
        while low <= right and a[low] < pivot:
            low += 1
        high -= 1
        while high >= left and a[high] > pivot:
            high -= 1
        if low < high:
            a[low], a[high] = a[high], a[low]
            log.append(f'W list.{low} {a[low]}')
            log.append(f'W list.{high} {a[high]}')
        else:
            break
    if left != high:
        a[left], a[high] = a[high], a[left]
        log.append(f'W list.{left} {a[left]}')
        log.append(f'W list.{high} {a[high]}')
    log.append(f'Q {left} {right} {high}')
    return high

def quick_sort(a, left, right, log):
    if left < right:
        q = partition(a, left, right, log)
        quick_sort(a, left, q - 1, log)
        quick_sort(a, q + 1, right, log)

run = pathlib.Path(sys.argv[1])
traces = json.loads((run / 'trace.json').read_text(encoding='utf-8-sig'))
gcc_check = subprocess.run(
    ['gcc', '-std=c11', '-Wall', '-Wextra', '-Werror', '-fsyntax-only', str(run / 'evidence' / 'observe.c')],
    capture_output=True, text=True,
)
assert gcc_check.returncode == 0, gcc_check.stderr
print('compiler_unavailable: WinLibs ld.exe fails with ".rsrc merge failure: multiple non-default manifests" on Windows; verified C11 syntax via gcc -fsyntax-only and ran independent Python oracle.')

cases = {
    'default': [5, 3, 8, 4, 9, 1, 6, 2, 7],
    'sorted': [1, 2, 3, 4, 5, 6, 7, 8, 9],
    'balanced': [5, 2, 1, 3, 4, 8, 6, 7, 9],
}
assert set(cases.keys()) == set(traces.keys())

for cid, arr in cases.items():
    a = list(arr)
    ref_log = []
    quick_sort(a, 0, len(a) - 1, ref_log)
    t_log = []
    for snap in traces[cid]['snapshots'][1:]:
        for w in snap.get('writes', []):
            if w['cellId'].startswith('list.'):
                t_log.append(f"W {w['cellId']} {w['after']['value']}")
            elif w['cellId'] == 'cur.q' and snap['at']['line'] == 4:
                cells = snap['state']['cells']
                t_log.append(f"Q {cells['cur.left']['value']['value']} {cells['cur.right']['value']['value']} {w['after']['value']}")
    assert t_log == ref_log, f'{cid} mismatch:\n  trace: {t_log}\n  ref: {ref_log}'
    last_cells = traces[cid]['snapshots'][-1]['state']['cells']
    t_final = [last_cells[f'list.{i}']['value']['value'] for i in range(9)]
    assert t_final == a, (cid, t_final, a)
    print(f'PASS {cid}: {len(t_log)} swap/pivot events matched independent oracle; final list = {t_final}')
