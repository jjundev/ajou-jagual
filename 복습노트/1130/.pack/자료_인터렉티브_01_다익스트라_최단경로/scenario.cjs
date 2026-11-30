(function (root) {
  'use strict';
  const N = 7;
  const INF = 999;
  const WEIGHT = [
    [0, 7, INF, INF, 3, 10, INF],
    [7, 0, 4, 10, 2, 6, INF],
    [INF, 4, 0, 2, INF, INF, INF],
    [INF, 10, 2, 0, 11, 9, 4],
    [3, 2, INF, 11, 0, INF, 5],
    [10, 6, INF, 9, INF, 0, INF],
    [INF, INF, INF, 4, 5, INF, 0],
  ];
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });
  const fmtDist = d => (d === undefined ? '—' : d >= INF ? '∞' : String(d));

  function start(startVertex) {
    const distIds = ids('distance', N);
    const foundIds = ids('found', N);
    const cells = {};
    for (let i = 0; i < N; i++) {
      cells[distIds[i]] = cell(distIds[i], 'distance[' + i + ']', 'distance', empty);
      cells[foundIds[i]] = cell(foundIds[i], 'found[' + i + ']', 'found', empty);
    }
    cells['f.v'] = cell('f.v', 'v', 'f', int(startVertex));
    return {
      cells,
      objects: {
        distance: {id: 'distance', type: 'int[]', storage: 'automatic', cellIds: distIds, lifetime: 'live'},
        found: {id: 'found', type: 'int[]', storage: 'automatic', cellIds: foundIds, lifetime: 'live'},
      },
      frames: {
        main: {id: 'main', functionId: 'main', cellIds: [...distIds, ...foundIds], lifetime: 'live', caller: null},
        f: {id: 'f', functionId: 'shortest_path', cellIds: ['f.v'], lifetime: 'live', caller: 'main'},
      },
      activeFrame: 'f',
      stdout: [],
    };
  }

  function recorder(sourceId) {
    const events = [];
    const emit = (kind, line, label, explanation, data) =>
      events.push({kind, at: {sourceId, line}, label, explanation, ...data});
    return {
      events,
      note: (line, label, text) => emit('observe', line, label, text),
      local: (line, name, value, text) =>
        emit('declare', line, name + ' 선언', text, {cell: cell('f.' + name, name, 'f', value)}),
      read: (line, id, label, text) => emit('read', line, label, text, {cellId: id}),
      write: (line, id, value, label, text) =>
        emit('write', line, label, text, {cellId: id, value: int(value)}),
      finish: (line, text) => emit('return', line, '호출 종료', text, {frameId: 'f'}),
    };
  }

  const row = (label, name, length) => ({label, cells: ids(name, length)});
  const watch = (name, label, cellId = 'f.' + name) => ({name, label, cellId});
  const value = (step, id) => step.state.cells[id]?.value.value;
  const check = (cellId, val) => ({step: 'last', cellId, value: int(val)});

  const starts = {lecture: 0, start4: 4, start2: 2};
  const options = [
    {value: 'lecture', label: '시작 정점 0 (강의 예제)'},
    {value: 'start4', label: '시작 정점 4'},
    {value: 'start2', label: '시작 정점 2'},
  ];

  const sourceText = [
    '#define N 7',
    '#define INF 999',
    '',
    'void shortest_path(int weight[N][N], int v, int distance[N], int found[N])',
    '{',
    '    int u, z, cand, count;',
    '    for (int w = 0; w < N; w++) {',
    '        distance[w] = weight[v][w];',
    '        found[w] = 0;',
    '    }',
    '    found[v] = 1;',
    '    count = 1;',
    '    while (count < N) {',
    '        u = choose_min(distance, found);',
    '        found[u] = 1;',
    '        count++;',
    '        for (z = 0; z < N; z++) {',
    '            if (!found[z] && weight[u][z] < INF) {',
    '                cand = distance[u] + weight[u][z];',
    '                if (cand < distance[z])',
    '                    distance[z] = cand;',
    '            }',
    '        }',
    '    }',
    '}',
  ].join('\n');

  const scenario = {
    version: 1,
    id: '1130-dijkstra-distance',
    kind: 'c-memory',
    title: 'Dijkstra 최단 경로와 거리 갱신',
    intro: '미확정 정점 중 distance가 가장 작은 정점 u를 확정할 때, 이웃 z의 거리가 언제 줄어드는지 확인하세요.',
    takeaway: '시작 정점에서의 누적 거리 distance[u] + weight[u][z]가 기존 distance[z]보다 작을 때만 갱신됩니다.',
    sources: [
      {
        id: 'dijkstra',
        label: 'S10 p32 shortest_path',
        language: 'c',
        text: sourceText,
        provenance: {
          path: '자료구조_강의록_2026/Software_10_Graph.pdf',
          sha256: 'd14a1223c5c792c7f0439a3cbdf89b0764bf3271278ce61fbb552ac793e24f10',
          page: 32,
          section: 'p29 인접 행렬, p31–32 Dijkstra 의사코드, p33–34 단계별 추적',
          adjustments: 'p32 의사코드를 실행용 C11 함수로 보충(INF=999, found[7] 사용). 슬라이드의 "S에 있는 각 정점 z" 오타를 미확정 정점(!found[z])으로 정정했다.',
          supplement: true,
        },
      },
    ],
    inputs: [{key: 'example', label: '시작 정점', type: 'enum', default: 'lecture', options}],
    presets: options.slice(1).map(({value: v, label}) => ({id: v, label, input: {example: v}})),
    array: {
      heading: 'distance 배열과 확정 집합 S (found)',
      rows: [row('distance (999=∞)', 'distance', N), row('found (1=S 확정)', 'found', N)],
      markers: [
        {cellId: 'f.z', label: 'z', row: 0},
        {cellId: 'f.u', label: 'u', row: 1},
      ],
      watch: [
        watch('u', '확정 정점'),
        watch('z', '검사 이웃'),
        watch('cand', '경유 거리'),
        watch('count', '확정 수 |S|'),
      ],
      title: '현재 확정 집합과 거리',
      result(step) {
        const sList = [];
        const dList = [];
        for (let i = 0; i < N; i++) {
          if (value(step, 'found.' + i) === 1) sList.push(i);
          dList.push(fmtDist(value(step, 'distance.' + i)));
        }
        if (!sList.length) return '초기화 진행 중';
        return 'S = {' + sList.join(', ') + '} · [' + dList.join(', ') + ']';
      },
    },
    initialState({example}) {
      return start(starts[example]);
    },
    generateEvents({example}) {
      const v = starts[example];
      const dist = WEIGHT[v].slice();
      const found = Array(N).fill(0);
      const r = recorder('dijkstra');

      r.local(6, 'u', empty, '현재 단계에서 확정할 최소 거리 정점 u를 선언합니다.');
      r.local(6, 'z', empty, 'u의 인접 정점을 검사할 인덱스 z를 선언합니다.');
      r.local(6, 'cand', empty, 'u를 거쳐 가는 후보 누적 거리 cand를 선언합니다.');
      r.local(6, 'count', empty, '집합 S에 확정된 정점 개수 count를 선언합니다.');

      for (let w = 0; w < N; w++) {
        r.write(8, 'distance.' + w, dist[w], 'distance[' + w + '] 초기화',
          '시작 정점 ' + v + '에서 정점 ' + w + '까지의 직접 간선 가중치 ' + fmtDist(dist[w]) + '을 저장합니다.');
        r.write(9, 'found.' + w, 0, 'found[' + w + '] = 0',
          '정점 ' + w + '을 아직 미확정 상태(0)로 초기화합니다.');
      }

      found[v] = 1;
      r.write(11, 'found.' + v, 1, '시작 정점 ' + v + ' 확정',
        '시작 정점 ' + v + '을 집합 S에 포함시켜 found[' + v + '] = 1로 표시합니다.');
      let count = 1;
      r.write(12, 'f.count', count, 'count = 1', '확정된 정점 수를 1로 초기화합니다.');

      while (count < N) {
        let u = -1;
        let best = INF + 1;
        for (let i = 0; i < N; i++) {
          if (!found[i] && dist[i] < best) {
            best = dist[i];
            u = i;
          }
        }
        r.read(14, 'distance.' + u, '최소 거리 정점 ' + u + ' 선택',
          '미확정 정점 중 distance가 가장 작은 정점 ' + u + '(거리 ' + dist[u] + ')을 찾습니다.');
        r.write(14, 'f.u', u, 'u = ' + u,
          '이번 단계에서 확정할 정점 u에 ' + u + '을 저장합니다.');
        found[u] = 1;
        r.write(15, 'found.' + u, 1, 'found[' + u + '] = 1',
          '정점 ' + u + '의 최단 거리(' + dist[u] + ')가 확정되어 집합 S에 추가합니다.');
        count++;
        r.write(16, 'f.count', count, 'count = ' + count,
          '집합 S에 포함된 정점 수가 ' + count + '개가 됩니다.');

        let relaxedAny = false;
        for (let z = 0; z < N; z++) {
          if (!found[z] && WEIGHT[u][z] < INF) {
            relaxedAny = true;
            r.write(17, 'f.z', z, '이웃 z = ' + z + ' 검사',
              '정점 ' + u + '에 인접한 미확정 정점 ' + z + '(간선 가중치 ' + WEIGHT[u][z] + ')을 확인합니다.');
            const cand = dist[u] + WEIGHT[u][z];
            r.read(19, 'distance.' + u, 'distance[' + u + '] 읽기',
              '확정된 누적 거리 distance[' + u + '] = ' + dist[u] + '을 읽습니다.');
            r.write(19, 'f.cand', cand, 'cand = ' + cand,
              '정점 ' + u + '을 경유한 누적 거리 ' + dist[u] + ' + ' + WEIGHT[u][z] + ' = ' + cand + '을 계산합니다.');
            r.read(20, 'distance.' + z, 'distance[' + z + '] 비교',
              '경유 거리 ' + cand + '와 기존 distance[' + z + '] = ' + fmtDist(dist[z]) + '을 비교합니다.');
            if (cand < dist[z]) {
              const prev = dist[z];
              dist[z] = cand;
              r.write(21, 'distance.' + z, cand, 'distance[' + z + '] 갱신',
                cand + ' < ' + fmtDist(prev) + '이므로 distance[' + z + ']을 ' + cand + '으로 줄입니다.');
            } else {
              r.note(20, 'distance[' + z + '] 유지',
                cand + ' >= ' + dist[z] + '이므로 기존 distance[' + z + '] = ' + dist[z] + '을 유지합니다.');
            }
          }
        }
        if (!relaxedAny) {
          r.note(17, '남은 미확정 이웃 없음',
            '정점 ' + u + '에 인접한 미확정 정점이 없어 거리 갱신 없이 다음 단계로 넘어갑니다.');
        }
      }

      r.finish(25, '모든 7개 정점이 집합 S에 확정되어 최단 거리 계산을 마칩니다.');
      return r.events;
    },
    expected: [
      {
        presetId: 'default',
        checks: [0, 5, 9, 11, 3, 10, 8].map((val, i) => check('distance.' + i, val))
          .concat(Array.from({length: N}, (_, i) => check('found.' + i, 1))),
      },
      {
        presetId: 'start4',
        checks: [3, 2, 6, 8, 0, 8, 5].map((val, i) => check('distance.' + i, val))
          .concat(Array.from({length: N}, (_, i) => check('found.' + i, 1))),
      },
      {
        presetId: 'start2',
        checks: [9, 4, 0, 2, 6, 10, 6].map((val, i) => check('distance.' + i, val))
          .concat(Array.from({length: N}, (_, i) => check('found.' + i, 1))),
      },
    ],
  };

  if (typeof module === 'object' && module.exports) module.exports = scenario;
  if (root.DSInteractive) root.DSInteractive.scenario = scenario;
})(globalThis);
