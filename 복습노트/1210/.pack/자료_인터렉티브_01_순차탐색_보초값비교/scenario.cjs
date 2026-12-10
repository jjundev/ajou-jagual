(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });
  function start(functionId, values, parameters) {
    const list = ids('list', values.length + 1);
    const cells = Object.fromEntries(list.map((id, i) => [
      id,
      cell(id, 'list[' + i + ']', 'list', i < values.length ? int(values[i]) : empty),
    ]));
    for (const [name, value] of Object.entries(parameters)) {
      cells['f.' + name] = cell('f.' + name, name, 'f', int(value));
    }
    return {
      cells,
      objects: {list: {id: 'list', type: 'int[6]', storage: 'static', cellIds: list, lifetime: 'live'}},
      frames: {
        main: {id: 'main', functionId: 'main', cellIds: [], lifetime: 'live', caller: null},
        f: {
          id: 'f', functionId,
          cellIds: Object.keys(cells).filter(id => id.startsWith('f.')),
          lifetime: 'live', caller: 'main',
        },
      },
      activeFrame: 'f', stdout: [],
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
      finish: (line, text, result) => emit('return', line, '호출 종료', text, {frameId: 'f', result}),
    };
  }
  const row = (label, name, length) => ({label, cells: ids(name, length)});
  const watch = (name, label, cellId = 'f.' + name) => ({name, label, cellId});
  const value = (step, id) => step.state.cells[id]?.value.value;
  const check = (cellId, val) => ({step: 'last', cellId, value: int(val)});

  const baseData = [9, 5, 8, 3, 7];
  const cases = {
    found_mid: {key: 8, label: '강의 예제 · 성공 (key = 8)'},
    not_found: {key: 2, label: '탐색 실패 · 보초 정지 (key = 2)'},
    found_first: {key: 9, label: '첫 칸 즉시 적중 (key = 9)'},
    found_last: {key: 7, label: '마지막 데이터 적중 (key = 7)'},
  };
  const options = Object.entries(cases).map(([v, c]) => ({value: v, label: c.label}));
  const length = baseData.length + 1;

  const scenario = {
    version: 1,
    id: '1210-seq-search-sentinel',
    kind: 'c-memory',
    title: '개선된 순차 탐색과 보초값',
    intro: '배열 끝 다음 칸 list[high+1]에 찾는 값 key를 미리 넣어 두면 반복문 안의 범위 검사 없이 어떻게 멈출까요?',
    takeaway: '반복문이 멈춘 인덱스 i가 high+1인지 아닌지로 탐색 성공과 실패를 구분하는 과정을 확인하세요.',
    sources: [
      {
        id: 'seq_search2',
        label: 'S12 p4 seq_search2',
        language: 'c',
        text: [
          'int seq_search2(int key, int low, int high)',
          '{',
          '    int i;',
          '    list[high+1] = key;',
          '    // 키값을 찾으면 종료',
          '    for(i=low; list[i] != key; i++)',
          '        ;',
          '    if(i==(high+1)) return -1;  // 탐색실패',
          '    else     return i;          // 탐색성공',
          '}',
        ].join('\n'),
        provenance: {
          path: '자료구조_강의록_2026/Software_12_Search.pdf',
          sha256: '9ec164c3da932eac3690601f0458848422810ec77a4d9bd58abb6d2677bd3829',
          page: 4,
          section: 'S12 p4 개선된 순차 탐색, 1210 정리노트 2절',
          adjustments: 'S12 p4 C 본문을 그대로 보존하고, 전역 배열 list[6]과 호출자 main의 반환값 수신(ans)만 검산용으로 보충한다.',
          supplement: false,
        },
      },
    ],
    inputs: [{key: 'example', label: '탐색 사례', type: 'enum', default: 'found_mid', options}],
    presets: options.slice(1).map(({value: v, label}) => ({id: v, label, input: {example: v}})),
    array: {
      heading: '데이터 구간 list[0..4] | 보초 칸 list[5]',
      rows: [row('list', 'list', length)],
      splits: {0: 5},
      markers: [
        {cellId: 'f.i', label: 'i', row: 0},
        {cellId: 'f.low', label: 'L', row: 0},
        {cellId: 'f.high', label: 'H', row: 0},
      ],
      watch: [
        watch('key', '찾는 값'),
        watch('i', '현재 인덱스'),
        watch('high', '마지막 데이터'),
        watch('ans', '반환값', 'main.ans'),
      ],
      title: '탐색 결과',
      result(step) {
        const ans = value(step, 'main.ans');
        const sentinel = value(step, 'list.5');
        if (ans !== undefined) {
          return ans === -1
            ? '탐색 실패 (-1) · 보초 칸 list[5]에서 정지'
            : '탐색 성공 (인덱스 ' + ans + ') · 데이터 구간에서 적중';
        }
        if (sentinel === undefined) return '보초값 list[5] 저장 전';
        const i = value(step, 'f.i');
        return i === undefined
          ? '보초 칸 list[5] = ' + sentinel + ' 준비 완료'
          : '비교 진행 중 · 현재 i = ' + i + ' (보초 위치 5)';
      },
    },
    initialState({example}) {
      const {key} = cases[example];
      const state = start('seq_search2', baseData, {key, low: 0, high: 4});
      state.cells['main.ans'] = cell('main.ans', 'ans', 'main', empty);
      state.frames.main.cellIds.push('main.ans');
      return state;
    },
    generateEvents({example}) {
      const {key} = cases[example];
      const data = baseData.concat([key]);
      const low = 0, high = 4;
      const r = recorder('seq_search2');
      r.local(3, 'i', empty, '배열을 순회할 인덱스 변수 i를 선언합니다.');
      r.read(4, 'f.high', 'high 읽기', '마지막 데이터 인덱스 high(4)를 읽어 보초 위치 high+1(5)을 정합니다.');
      r.read(4, 'f.key', 'key 읽기', '보초 칸에 넣을 탐색 키 ' + key + '을 읽습니다.');
      r.write(4, 'list.5', key, '보초값 저장', '배열 끝 다음 칸 list[5]에 key = ' + key + '을 저장해 반복문이 반드시 멈추게 합니다.');
      r.read(6, 'f.low', 'low 읽기', '시작 인덱스 low(0)를 읽습니다.');
      r.write(6, 'f.i', low, 'i 초기화', '인덱스 i를 ' + low + '으로 초기화합니다.');
      let i = low;
      while (true) {
        const cur = data[i];
        const match = cur === key;
        if (match) {
          r.read(
            6,
            'list.' + i,
            'list[' + i + '] 일치 · 반복 종료',
            'list[' + i + '] = ' + cur + ' == key(' + key + ')이므로 조건 list[i] != key가 거짓이 되어 반복을 종료합니다.'
          );
          break;
        }
        r.read(
          6,
          'list.' + i,
          'list[' + i + '] 불일치',
          'list[' + i + '] = ' + cur + ' != key(' + key + ')이므로 다음 칸으로 넘어갑니다.'
        );
        i++;
        r.write(6, 'f.i', i, 'i 증가', '증감식 i++로 인덱스를 ' + i + '로 옮깁니다.');
      }
      r.read(8, 'f.i', '정지 위치 i 읽기', '반복이 끝난 시점의 i = ' + i + '를 읽습니다.');
      r.read(8, 'f.high', 'high+1과 비교', 'i(' + i + ')와 high+1(' + (high + 1) + ')이 같은지 확인합니다.');
      if (i === high + 1) {
        r.finish(
          8,
          'i == high+1(5)이므로 보초 칸에서 멈췄습니다. 데이터 구간에 값이 없어 -1을 반환합니다.',
          {cellId: 'main.ans', value: int(-1)}
        );
      } else {
        r.read(9, 'f.i', '반환할 인덱스 읽기', 'i(' + i + ') != 5이므로 데이터 구간에서 찾았습니다. 인덱스 ' + i + '를 읽습니다.');
        r.finish(
          9,
          '호출자에게 찾은 위치 ' + i + '을 반환합니다.',
          {cellId: 'main.ans', value: int(i)}
        );
      }
      return r.events;
    },
    expected: [
      {presetId: 'default', checks: [check('list.5', 8), check('main.ans', 2)]},
      {presetId: 'not_found', checks: [check('list.5', 2), check('main.ans', -1)]},
      {presetId: 'found_first', checks: [check('list.5', 9), check('main.ans', 0)]},
      {presetId: 'found_last', checks: [check('list.5', 7), check('main.ans', 4)]},
    ],
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
