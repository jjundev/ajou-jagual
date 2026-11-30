import json, pathlib, subprocess, sys

N = 7
INF = 999
WEIGHT = [
    [0, 7, INF, INF, 3, 10, INF],
    [7, 0, 4, 10, 2, 6, INF],
    [INF, 4, 0, 2, INF, INF, INF],
    [INF, 10, 2, 0, 11, 9, 4],
    [3, 2, INF, 11, 0, INF, 5],
    [10, 6, INF, 9, INF, 0, INF],
    [INF, INF, INF, 4, 5, INF, 0],
]

def run_dijkstra(v):
    dist = list(WEIGHT[v])
    found = [0] * N
    events = []
    for w in range(N):
        events.append(f'W distance.{w} {dist[w]}')
        events.append(f'W found.{w} 0')
    found[v] = 1
    events.append(f'W found.{v} 1')
    count = 1
    events.append(f'W f.count {count}')
    while count < N:
        u = min((i for i in range(N) if not found[i]), key=lambda i: (dist[i], i))
        events.append(f'R distance.{u} {dist[u]}')
        events.append(f'W f.u {u}')
        found[u] = 1
        events.append(f'W found.{u} 1')
        count += 1
        events.append(f'W f.count {count}')
        for z in range(N):
            if not found[z] and WEIGHT[u][z] < INF:
                events.append(f'W f.z {z}')
                events.append(f'R distance.{u} {dist[u]}')
                cand = dist[u] + WEIGHT[u][z]
                events.append(f'W f.cand {cand}')
                events.append(f'R distance.{z} {dist[z]}')
                if cand < dist[z]:
                    dist[z] = cand
                    events.append(f'W distance.{z} {dist[z]}')
    return events, dist

run = pathlib.Path(sys.argv[1])
traces = json.loads((run / 'trace.json').read_text(encoding='utf-8-sig'))
gcc_check = subprocess.run(
    ['gcc', '-std=c11', '-Wall', '-Wextra', '-Werror', '-fsyntax-only', str(run / 'evidence' / 'observe.c')],
    capture_output=True, text=True,
)
assert gcc_check.returncode == 0, gcc_check.stderr
print('compiler_unavailable: WinLibs ld.exe fails with ".rsrc merge failure: multiple non-default manifests" on Windows; verified C11 syntax via gcc -fsyntax-only and ran independent Python oracle.')

starts = {'default': 0, 'start4': 4, 'start2': 2}
assert set(starts.keys()) == set(traces.keys())

for case_id, v in starts.items():
    ref_events, ref_dist = run_dijkstra(v)
    t_events = []
    for snap in traces[case_id]['snapshots'][1:]:
        for r_id in snap.get('reads', []):
            val = snap['state']['cells'][r_id]['value']['value']
            t_events.append(f'R {r_id} {val}')
        for w in snap.get('writes', []):
            if w['cellId'].startswith(('distance.', 'found.', 'f.u', 'f.z', 'f.cand', 'f.count')):
                if w['after']['kind'] == 'int':
                    t_events.append(f"W {w['cellId']} {w['after']['value']}")
    assert t_events == ref_events, f'{case_id} mismatch'
    last_cells = traces[case_id]['snapshots'][-1]['state']['cells']
    t_final = [last_cells[f'distance.{i}']['value']['value'] for i in range(N)]
    assert t_final == ref_dist, (case_id, t_final, ref_dist)
    print(f'PASS {case_id}: {len(t_events)} read/write events matched independent oracle; final distance = {t_final}')
