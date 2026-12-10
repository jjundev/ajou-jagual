(function (root) {
  'use strict';

  const M = 7;
  const C = 5;
  const EMPTY = -1;
  const int = value => ({kind: 'int', value});
  const uninit = () => ({kind: 'uninitialized'});
  const indices = Array.from({length: M}, (_, i) => i);
  const htId = index => 'ht.' + index;

  const lectureKeys = [8, 1, 9, 6, 13];
  const clusterKeys = [6, 13, 20, 27];

  const cases = [
    {
      id: 'lecture-linear',
      label: '강의 예제 · 선형 조사',
      keys: lectureKeys,
      method: 'linear',
      expectedHt: [13, 8, 1, 9, EMPTY, EMPTY, 6],
      expectedCollisions: 3,
    },
    {
      id: 'lecture-double',
      label: '강의 예제 · 이중 해싱',
      keys: lectureKeys,
      method: 'double',
      expectedHt: [EMPTY, 8, 9, 13, EMPTY, 1, 6],
      expectedCollisions: 3,
    },
    {
      id: 'cluster-linear',
      label: '같은 버킷 충돌 · 선형 조사',
      keys: clusterKeys,
      method: 'linear',
      expectedHt: [13, 20, 27, EMPTY, EMPTY, EMPTY, 6],
      expectedCollisions: 6,
    },
    {
      id: 'cluster-quadratic',
      label: '같은 버킷 충돌 · 이차 조사',
      keys: clusterKeys,
      method: 'quadratic',
      expectedHt: [13, 27, EMPTY, 20, EMPTY, EMPTY, 6],
      expectedCollisions: 6,
    },
  ];

  const findCase = id => cases.find(entry => entry.id === id);

  const cell = (id, name, owner, value) => ({
    id, name, owner, value, type: 'int', address: '&' + name, lifetime: 'live',
  });

  const valueAt = (step, id) => {
    const entry = step.state.cells[id];
    return entry?.lifetime === 'live' && entry.value.kind === 'int' ? entry.value.value : undefined;
  };

  function tableResult(step) {
    const items = [];
    for (const index of indices) {
      const val = valueAt(step, htId(index));
      if (val !== undefined && val !== EMPTY) items.push('[' + index + '] ' + val);
    }
    const alpha = (items.length / M).toFixed(2);
    if (!items.length) return '모든 버킷이 비어 있습니다 (α = 0.00).';
    return '저장 ' + items.length + '/' + M + ' (α = ' + alpha + ') · ' + items.join(' · ');
  }

  const lines = [
    'hash_insert_all(keys, 조사 방식):',
    '  ht[0..6]을 모두 -1(빈 칸)로 초기화한다.',
    '  각 키 key에 대해 반복:',
    '    home ← key mod 7',
    '    i ← 0',
    '    (이중 해싱) step ← 5 - (key mod 5)',
    '    반복:',
    '      pos ← 다음 조사 위치(home, i, step) mod 7',
    '      ht[pos]가 -1(빈 칸)인지 확인한다.',
    '      비어 있으면 ht[pos] ← key 후 종료',
    '      충돌: collisions ← collisions + 1, i ← i + 1',
    '  모든 키 삽입을 마친다.',
  ];

  const provenance = {
    path: '자료구조_강의록_2026/Software_11_Hash.pdf',
    sha256: 'a6e836fdd2e6e5ac104bb6d1bea0cdaefa72a2a7a16ff93ba582848f3fa1bb4c',
    section: '선형 조사법, 이차 조사법, 이중 해싱법',
    pages: 'p14, p17–18',
    page: 14,
    supplement: true,
    adjustments: 'p14·p18 강의 예제(8, 1, 9, 6, 13, M=7, C=5)를 단계별 의사코드로 풀고, p17 이차 조사법의 i≥2 분기를 비교할 보충 입력(6, 13, 20, 27)을 추가했다.',
  };

  function probePos(home, i, step, method) {
    if (method === 'linear') return (home + i) % M;
    if (method === 'quadratic') return (home + i * i) % M;
    return (home + i * step) % M;
  }

  function probeFormula(home, i, step, method) {
    if (i === 0) return 'h(k) = ' + home;
    if (method === 'linear') return '(' + home + ' + ' + i + ') mod 7 = ' + ((home + i) % M);
    if (method === 'quadratic') return '(' + home + ' + ' + i + '×' + i + ') mod 7 = ' + ((home + i * i) % M);
    return '(' + home + ' + ' + i + '×' + step + ') mod 7 = ' + ((home + i * step) % M);
  }

  const scenario = {
    version: 1,
    id: '1207-hash-probing',
    kind: 'c-memory',
    title: '해시 충돌 조사법',
    intro: '같은 버킷에서 충돌이 날 때 선형 조사·이차 조사·이중 해싱이 어떤 순서로 빈칸을 찾는지 단계별로 확인합니다.',
    takeaway: '강의 예제에서 이중 해싱의 1과 13이 어느 칸으로 이동하는지, 같은 버킷 충돌에서 이차 조사가 선형 조사와 i=2부터 어떻게 갈라지는지 비교하세요.',
    sources: [{
      id: 'probing',
      label: '충돌 조사 의사코드',
      language: 'pseudocode',
      text: lines.join('\n'),
      provenance,
    }],
    inputs: [{
      key: 'example',
      label: '입력과 조사 방식',
      type: 'enum',
      default: cases[0].id,
      options: cases.map(({id, label}) => ({value: id, label})),
    }],
    presets: cases.slice(1).map(({id, label}) => ({id, label, input: {example: id}})),
    array: {
      heading: '해시 테이블 ht[0..6]',
      rows: [{label: 'ht (-1은 빈 칸)', cells: indices.map(htId)}],
      markers: [
        {cellId: 'run.home', label: 'h(k)', row: 0},
        {cellId: 'run.pos', label: 'pos', row: 0},
      ],
      watch: [
        {name: 'key', label: '삽입할 키', cellId: 'run.key'},
        {name: 'i', label: '조사 횟수', cellId: 'run.i'},
        {name: 'collisions', label: '누적 충돌', cellId: 'run.collisions'},
      ],
      title: '테이블 상태 · 적재 밀도',
      result: tableResult,
    },
    initialState() {
      const htCells = indices.map(index => cell(htId(index), 'ht[' + index + ']', 'ht', int(EMPTY)));
      const locals = [
        cell('run.key', 'key', 'run', uninit()),
        cell('run.home', 'home', 'run', uninit()),
        cell('run.i', 'i', 'run', int(0)),
        cell('run.step', 'step', 'run', uninit()),
        cell('run.pos', 'pos', 'run', uninit()),
        cell('run.collisions', 'collisions', 'run', int(0)),
      ];
      const entries = [...htCells, ...locals];
      return {
        frames: {
          run: {
            id: 'run',
            functionId: 'hash_insert_all',
            lifetime: 'live',
            caller: null,
            cellIds: entries.map(entry => entry.id),
          },
        },
        objects: {
          ht: {id: 'ht', cellIds: indices.map(htId), type: 'int[7]', storage: 'automatic', lifetime: 'live'},
        },
        cells: Object.fromEntries(entries.map(entry => [entry.id, entry])),
        activeFrame: 'run',
        stdout: [],
      };
    },
    generateEvents({example}) {
      const {keys, method} = findCase(example);
      const ht = Array(M).fill(EMPTY);
      let collisions = 0;
      const events = [];
      const emit = (kind, line, label, explanation, extra = {}) =>
        events.push({kind, at: {sourceId: 'probing', line}, label, explanation, ...extra});
      const note = (line, label, explanation) => emit('observe', line, label, explanation);
      const read = (line, cellId, label, explanation) => emit('read', line, label, explanation, {cellId});
      const write = (line, cellId, value, label, explanation) =>
        emit('write', line, label, explanation, {cellId, value: int(value)});

      note(2, '빈 테이블 준비', '크기 7인 해시 테이블 ht[0..6]을 모두 -1(빈 칸)로 시작합니다. 입력 키: ' + keys.join(', ') + '.');

      for (const key of keys) {
        write(3, 'run.key', key, '키 ' + key + ' 선택', '다음 삽입 키 key = ' + key + '을 가져옵니다.');
        const home = key % M;
        write(4, 'run.home', home, '해시 주소 계산', 'h(' + key + ') = ' + key + ' mod 7 = ' + home + '입니다.');
        let i = 0;
        write(5, 'run.i', i, '조사 횟수 초기화', '첫 조사이므로 i = 0으로 시작합니다.');
        const step = method === 'double' ? C - (key % C) : 1;
        if (method === 'double') {
          write(6, 'run.step', step, '보조 해시 step 계산', 'step = 5 - (' + key + ' mod 5) = ' + step + '입니다.');
        }

        while (i < M) {
          const pos = probePos(home, i, step, method);
          write(8, 'run.pos', pos, '조사 위치 계산', probeFormula(home, i, step, method) + ' → 버킷 [' + pos + ']를 확인합니다.');
          read(9, htId(pos), '버킷 [' + pos + '] 확인', ht[pos] === EMPTY
            ? 'ht[' + pos + ']은 -1(빈 칸)입니다.'
            : 'ht[' + pos + ']에 이미 ' + ht[pos] + '이 들어 있어 충돌합니다.');
          if (ht[pos] === EMPTY) {
            ht[pos] = key;
            write(10, htId(pos), key, '버킷 [' + pos + ']에 저장', '빈 칸 ht[' + pos + ']에 키 ' + key + '을 저장합니다.');
            break;
          }
          collisions += 1;
          i += 1;
          write(11, 'run.collisions', collisions, '충돌 기록', '누적 충돌이 ' + collisions + '번이 되었습니다.');
          write(11, 'run.i', i, '다음 조사 준비', 'i를 ' + i + '로 늘려 다음 조사 위치를 계산합니다.');
        }
      }

      const summary = ht.map((v, idx) => v === EMPTY ? null : '[' + idx + ']=' + v).filter(Boolean).join(', ');
      note(12, '모든 키 삽입 완료', '최종 테이블: ' + summary + ' (누적 충돌 ' + collisions + '번).');
      return events;
    },
    expected: cases.map(({id, expectedHt, expectedCollisions}, index) => ({
      presetId: index === 0 ? 'default' : id,
      checks: [
        ...expectedHt.map((value, position) => ({step: 'last', cellId: htId(position), value: int(value)})),
        {step: 'last', cellId: 'run.collisions', value: int(expectedCollisions)},
      ],
    })),
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
