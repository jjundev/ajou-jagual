(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });
  function start(functionId, idxKeys, values, parameters) {
    const idx = ids('idx', idxKeys.length);
    const list = ids('list', values.length);
    const cells = {};
    idxKeys.forEach((v, i) => {
      cells[idx[i]] = cell(idx[i], 'index_list[' + i + '].key', 'index_list', int(v));
    });
    values.forEach((v, i) => {
      cells[list[i]] = cell(list[i], 'list[' + i + ']', 'list', int(v));
    });
    for (const [name, value] of Object.entries(parameters)) {
      cells['f.' + name] = cell('f.' + name, name, 'f', int(value));
    }
    return {
      cells,
      objects: {
        index_list: {id: 'index_list', type: 'itable[3]', storage: 'static', cellIds: idx, lifetime: 'live'},
        list: {id: 'list', type: 'int[10]', storage: 'static', cellIds: list, lifetime: 'live'},
      },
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

  const idxEntries = [
    {index: 0, key: 3},
    {index: 3, key: 22},
    {index: 6, key: 67},
  ];
  const idxKeys = idxEntries.map(e => e.key);
  const mainList = [3, 9, 15, 22, 31, 55, 67, 88, 89, 91];
  const cases = {
    mid_block: {key: 55, label: '강의 예제 · 중간 구간 (key = 55)'},
    last_block: {key: 88, label: '마지막 구간 (key = 88)'},
    out_of_range: {key: 1, label: '범위 밖 즉시 실패 (key = 1)'},
    in_block_miss: {key: 40, label: '구간 내 없음 · 실패 (key = 40)'},
  };
  const options = Object.entries(cases).map(([v, c]) => ({value: v, label: c.label}));

  const scenario = {
    version: 1,
    id: '1210-indexed-search',
    kind: 'c-memory',
    title: '색인 순차 탐색의 구간 결정',
    intro: '인덱스 테이블로 주 자료 테이블의 구간 [low, high]를 먼저 좁힌 뒤 그 구간만 순차 탐색하면 몇 칸만 비교할까요?',
    takeaway: '인덱스 테이블에서 구간 [low, high]가 정해진 뒤에야 주 자료 테이블의 해당 구간만 순차 탐색하는 흐름을 확인하세요.',
    sources: [
      {
        id: 'search_index',
        label: 'S12 p8 search_index (경계 보정 C)',
        language: 'c',
        text: [
          'int search_index(int key)',
          '{',
          '    int i, low, high;',
          '    if (key < list[0] || key > list[n-1]) return -1;',
          '    for (i = 0; i < INDEX_SIZE - 1; i++)',
          '        if (index_list[i].key <= key && index_list[i+1].key > key) break;',
          '    if (i == INDEX_SIZE - 1) {',
          '        low = index_list[i].index;',
          '        high = n - 1;',
          '    } else {',
          '        low = index_list[i].index;',
          '        high = index_list[i+1].index - 1;',
          '    }',
          '    for (int k = low; k <= high; k++)',
          '        if (list[k] == key) return k;',
          '    return -1;',
          '}',
        ].join('\n'),
        provenance: {
          path: '자료구조_강의록_2026/Software_12_Search.pdf',
          sha256: '9ec164c3da932eac3690601f0458848422810ec77a4d9bd58abb6d2677bd3829',
          page: 8,
          section: 'S12 p7–8 색인 순차 탐색, 1210 정리노트 4절',
          adjustments: 'S12 p8의 i < INDEX_SIZE는 마지막 구간에서 index_list[INDEX_SIZE] 범위 밖 접근을 일으키므로, 1210 정리노트 4절 보충 안내에 따라 i < INDEX_SIZE - 1과 i == INDEX_SIZE - 1로 안전하게 보정하고 seq_search(key, low, high) 루프를 함께 표시한다. S12 p7 주 자료 인덱스 3의 값은 수업 정정에 따라 22를 사용한다.',
          supplement: true,
        },
      },
    ],
    inputs: [{key: 'example', label: '탐색 사례', type: 'enum', default: 'mid_block', options}],
    presets: options.slice(1).map(({value: v, label}) => ({id: v, label, input: {example: v}})),
    array: {
      heading: '인덱스 테이블과 주 자료 테이블',
      rows: [
        row('index_list.key (idx: 0, 3, 6)', 'idx', idxKeys.length),
        row('list[0..9]', 'list', mainList.length),
      ],
      markers: [
        {cellId: 'f.i', label: 'i', row: 0},
        {cellId: 'f.low', label: 'L', row: 1},
        {cellId: 'f.high', label: 'H', row: 1},
        {cellId: 'f.k', label: 'k', row: 1},
      ],
      watch: [
        watch('key', '찾는 값'),
        watch('low', '구간 시작'),
        watch('high', '구간 끝'),
        watch('ans', '반환값', 'main.ans'),
      ],
      title: '색인 탐색 결과',
      result(step) {
        const ans = value(step, 'main.ans');
        const low = value(step, 'f.low');
        const high = value(step, 'f.high');
        if (ans !== undefined) {
          return ans === -1
            ? (low === undefined
                ? '범위 밖 즉시 실패 (-1)'
                : '구간 [' + low + ', ' + high + '] 탐색 실패 (-1)')
            : '탐색 성공 (인덱스 ' + ans + ') · 구간 [' + low + ', ' + high + ']에서 적중';
        }
        if (low !== undefined && high !== undefined) {
          return '좁혀진 구간 [' + low + ', ' + high + '] 순차 탐색 중';
        }
        return '인덱스 테이블로 구간 [low, high] 결정 중';
      },
    },
    initialState({example}) {
      const {key} = cases[example];
      const state = start('search_index', idxKeys, mainList, {key, n: mainList.length});
      state.cells['main.ans'] = cell('main.ans', 'ans', 'main', empty);
      state.frames.main.cellIds.push('main.ans');
      return state;
    },
    generateEvents({example}) {
      const {key} = cases[example];
      const n = mainList.length;
      const INDEX_SIZE = idxEntries.length;
      const r = recorder('search_index');

      r.local(3, 'i', empty, '인덱스 테이블 순회 변수 i를 선언합니다.');
      r.local(3, 'low', empty, '주 자료 탐색 시작 위치 low를 선언합니다.');
      r.local(3, 'high', empty, '주 자료 탐색 끝 위치 high를 선언합니다.');

      r.read(4, 'list.0', '최솟값 확인', 'key(' + key + ') < list[0](' + mainList[0] + ')인지 확인합니다.');
      if (key < mainList[0]) {
        r.finish(4, 'key = ' + key + '이 최솟값 ' + mainList[0] + '보다 작아 인덱스 테이블을 보지 않고 -1을 반환합니다.', {cellId: 'main.ans', value: int(-1)});
        return r.events;
      }
      r.read(4, 'list.' + (n - 1), '최댓값 확인', 'key(' + key + ') > list[' + (n - 1) + '](' + mainList[n - 1] + ')인지 확인합니다.');
      if (key > mainList[n - 1]) {
        r.finish(4, 'key = ' + key + '이 최댓값 ' + mainList[n - 1] + '보다 커서 -1을 반환합니다.', {cellId: 'main.ans', value: int(-1)});
        return r.events;
      }

      let i = 0;
      r.write(5, 'f.i', 0, 'i 초기화', '인덱스 테이블 첫 항목 i = 0부터 구간을 찾습니다.');
      for (; i < INDEX_SIZE - 1; i++) {
        if (i > 0) {
          r.write(5, 'f.i', i, 'i 증가', '다음 인덱스 항목 i = ' + i + '로 이동합니다.');
        }
        r.read(6, 'idx.' + i, 'index_list[' + i + '] 읽기', 'index_list[' + i + '].key = ' + idxEntries[i].key + ' ≤ key(' + key + ')인지 확인합니다.');
        r.read(6, 'idx.' + (i + 1), 'index_list[' + (i + 1) + '] 읽기', 'index_list[' + (i + 1) + '].key = ' + idxEntries[i + 1].key + ' > key(' + key + ')인지 확인합니다.');
        if (idxEntries[i].key <= key && idxEntries[i + 1].key > key) {
          r.note(6, '해당 구간 발견 · break', idxEntries[i].key + ' ≤ ' + key + ' < ' + idxEntries[i + 1].key + '이므로 i = ' + i + '에서 반복을 빠져나옵니다.');
          break;
        }
      }
      if (i === INDEX_SIZE - 1) {
        r.write(5, 'f.i', i, '마지막 인덱스 도달', '앞선 구간에 해당하지 않아 i = ' + i + ' (INDEX_SIZE - 1)로 반복을 마칩니다.');
      }

      let low, high;
      if (i === INDEX_SIZE - 1) {
        low = idxEntries[i].index;
        high = n - 1;
        r.write(8, 'f.low', low, '마지막 구간 시작 설정', 'low = index_list[' + i + '].index = ' + low + '로 설정합니다.');
        r.write(9, 'f.high', high, '마지막 구간 끝 설정', 'high = n - 1 = ' + high + '로 설정합니다.');
      } else {
        low = idxEntries[i].index;
        high = idxEntries[i + 1].index - 1;
        r.write(11, 'f.low', low, '구간 시작 설정', 'low = index_list[' + i + '].index = ' + low + '로 설정합니다.');
        r.write(12, 'f.high', high, '구간 끝 설정', 'high = index_list[' + (i + 1) + '].index - 1 = ' + high + '로 설정합니다.');
      }

      r.local(14, 'k', int(low), '주 자료 구간 [' + low + ', ' + high + ']을 순차 탐색할 인덱스 k를 ' + low + '로 초기화합니다.');
      for (let k = low; k <= high; k++) {
        if (k > low) {
          r.write(14, 'f.k', k, 'k 증가', '다음 칸 k = ' + k + '로 이동합니다.');
        }
        r.read(15, 'list.' + k, 'list[' + k + '] 비교', 'list[' + k + '] = ' + mainList[k] + '와 key = ' + key + '을 비교합니다.');
        if (mainList[k] === key) {
          r.finish(15, 'list[' + k + '] == ' + key + '이므로 인덱스 ' + k + '을 반환합니다.', {cellId: 'main.ans', value: int(k)});
          return r.events;
        }
      }
      r.finish(16, '구간 [' + low + ', ' + high + ']을 모두 확인했으나 ' + key + '이 없어 -1을 반환합니다.', {cellId: 'main.ans', value: int(-1)});
      return r.events;
    },
    expected: [
      {presetId: 'default', checks: [check('main.ans', 5)]},
      {presetId: 'last_block', checks: [check('main.ans', 7)]},
      {presetId: 'out_of_range', checks: [check('main.ans', -1)]},
      {presetId: 'in_block_miss', checks: [check('main.ans', -1)]},
    ],
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
