(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });
  function start(functionId, values, parameters) {
    const list = ids('list', values.length);
    const cells = Object.fromEntries(values.map((value, i) => [
      list[i], cell(list[i], 'list[' + i + ']', 'list', int(value)),
    ]));
    for (const [name, value] of Object.entries(parameters)) {
      cells['f.' + name] = cell('f.' + name, name, 'f', int(value));
    }
    return {
      cells,
      objects: {list: {id: 'list', type: 'int[10]', storage: 'automatic', cellIds: list, lifetime: 'live'}},
      frames: {
        main: {id: 'main', functionId: 'main', cellIds: list.slice(), lifetime: 'live', caller: null},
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

  const uniform = [3, 9, 15, 22, 31, 55, 67, 88, 89, 91];
  const skewed = [1, 2, 3, 4, 5, 6, 7, 8, 9, 1000];
  const cases = {
    interp_uniform: {mode: 'interp', data: uniform, key: 55, label: '보간 · 균등 분포 (key = 55)'},
    binary_uniform: {mode: 'binary', data: uniform, key: 55, label: '이진 · 같은 배열 (key = 55)'},
    binary_miss: {mode: 'binary', data: uniform, key: 40, label: '이진 · 탐색 실패 (key = 40)'},
    interp_skewed: {mode: 'interp', data: skewed, key: 8, label: '보간 · 편향 분포 (key = 8)'},
  };
  const options = Object.entries(cases).map(([v, c]) => ({value: v, label: c.label}));
  const length = uniform.length;

  const scenario = {
    version: 1,
    id: '1210-binary-vs-interpolation',
    kind: 'c-memory',
    title: '이진 탐색과 보간 탐색의 분할 위치',
    intro: '항상 가운데를 자르는 이진 탐색과 값의 비율로 자리를 예측하는 보간 탐색은 비교 위치 pos가 어떻게 달라질까요?',
    takeaway: '균등 분포에서는 보간 탐색이 1회 만에 적중하지만, 끝값이 극단적으로 큰 편향 분포에서는 예측이 빗나가 비교 횟수가 늘어나는 과정을 확인하세요.',
    sources: [
      {
        id: 'interp',
        label: '보간 탐색 · S12 p10 보충 C',
        language: 'c',
        text: [
          'int interp_search(int list[], int n, int key)',
          '{',
          '    int low = 0, high = n - 1, pos;',
          '    while (low <= high && key >= list[low] && key <= list[high]) {',
          '        if (list[high] == list[low])',
          '            return list[low] == key ? low : -1;',
          '        pos = low + (key - list[low]) * (high - low) / (list[high] - list[low]);',
          '        if (list[pos] == key) return pos;',
          '        else if (list[pos] < key) low = pos + 1;',
          '        else high = pos - 1;',
          '    }',
          '    return -1;',
          '}',
        ].join('\n'),
        provenance: {
          path: '자료구조_강의록_2026/Software_12_Search.pdf',
          sha256: '9ec164c3da932eac3690601f0458848422810ec77a4d9bd58abb6d2677bd3829',
          page: 10,
          section: 'S12 p9–10 보간 탐색 공식과 예제, 1210 정리노트 5절',
          adjustments: 'S12 p10의 비례 공식을 정수 나눗셈 기반 C 반복 함수로 보충 구현하고, 0 나누기와 구간 이탈을 방지하는 조건을 추가한다.',
          supplement: true,
        },
      },
      {
        id: 'binary',
        label: '이진 탐색 · S12 p6 보충 C',
        language: 'c',
        text: [
          'int binary_search(int list[], int n, int key)',
          '{',
          '    int low = 0, high = n - 1, pos;',
          '    while (low <= high) {',
          '        pos = (low + high) / 2;',
          '        if (list[pos] == key) return pos;',
          '        else if (list[pos] < key) low = pos + 1;',
          '        else high = pos - 1;',
          '    }',
          '    return -1;',
          '}',
        ].join('\n'),
        provenance: {
          path: '자료구조_강의록_2026/Software_12_Search.pdf',
          sha256: '9ec164c3da932eac3690601f0458848422810ec77a4d9bd58abb6d2677bd3829',
          page: 6,
          section: 'S12 p5–6 이진 탐색 원리와 의사코드, 1210 정리노트 3절',
          adjustments: 'S12 p6 의사코드의 중앙 위치(middle) 분할을 보간 탐색과 같은 변수명 pos로 맞춘 반복형 C 함수로 보충 구현한다.',
          supplement: true,
        },
      },
    ],
    inputs: [{key: 'example', label: '탐색 사례', type: 'enum', default: 'interp_uniform', options}],
    presets: options.slice(1).map(({value: v, label}) => ({id: v, label, input: {example: v}})),
    array: {
      heading: '정렬된 배열 list[0..9]',
      rows: [row('list', 'list', length)],
      markers: [
        {cellId: 'f.low', label: 'L', row: 0},
        {cellId: 'f.pos', label: 'P', row: 0},
        {cellId: 'f.high', label: 'H', row: 0},
      ],
      watch: [
        watch('low', '구간 시작'),
        watch('pos', '비교 위치'),
        watch('high', '구간 끝'),
        watch('ans', '반환값', 'main.ans'),
      ],
      title: '분할 탐색 결과',
      result(step) {
        const ans = value(step, 'main.ans');
        const cmp = value(step, 'main.cmp') ?? 0;
        const low = value(step, 'f.low');
        const high = value(step, 'f.high');
        if (ans !== undefined) {
          return ans === -1
            ? '탐색 실패 (-1) · 총 ' + cmp + '회 비교 후 구간 소진'
            : '탐색 성공 (인덱스 ' + ans + ') · 총 ' + cmp + '회 비교';
        }
        if (low === undefined || high === undefined) return '탐색 구간 초기화 전';
        return '현재 구간 [' + low + ', ' + high + '] · 누적 비교 ' + cmp + '회';
      },
    },
    initialState({example}) {
      const {mode, data, key} = cases[example];
      const fn = mode === 'interp' ? 'interp_search' : 'binary_search';
      const state = start(fn, data, {n: data.length, key});
      state.cells['main.ans'] = cell('main.ans', 'ans', 'main', empty);
      state.cells['main.cmp'] = cell('main.cmp', 'cmp', 'main', int(0));
      state.frames.main.cellIds.push('main.ans', 'main.cmp');
      return state;
    },
    generateEvents({example}) {
      const {mode, data, key} = cases[example];
      const r = recorder(mode);
      let low = 0, high = data.length - 1, cmp = 0;
      r.local(3, 'low', int(0), '탐색 구간의 왼쪽 끝 low를 0으로 초기화합니다.');
      r.read(3, 'f.n', '배열 길이 읽기', '배열 길이 n = ' + data.length + '을 읽습니다.');
      r.local(3, 'high', int(high), '탐색 구간의 오른쪽 끝 high를 n - 1 = ' + high + '로 초기화합니다.');
      r.local(3, 'pos', empty, '비교할 인덱스 pos를 선언합니다.');

      if (mode === 'interp') {
        while (low <= high && key >= data[low] && key <= data[high]) {
          r.read(4, 'list.' + low, '하한 값 확인', 'list[' + low + '] = ' + data[low] + ' ≤ key(' + key + ')인지 확인합니다.');
          r.read(4, 'list.' + high, '상한 값 확인', 'key(' + key + ') ≤ list[' + high + '] = ' + data[high] + '이므로 반복에 진입합니다.');
          if (data[high] === data[low]) {
            const ret = data[low] === key ? low : -1;
            r.finish(6, '양 끝 값이 같아 list[' + low + ']와 바로 비교해 ' + ret + '을 반환합니다.', {cellId: 'main.ans', value: int(ret)});
            return r.events;
          }
          const num = (key - data[low]) * (high - low);
          const den = data[high] - data[low];
          const pos = low + Math.trunc(num / den);
          r.write(
            7,
            'f.pos',
            pos,
            '보간 위치 계산',
            'pos = ' + low + ' + (' + key + ' - ' + data[low] + ') * (' + high + ' - ' + low + ') / (' + data[high] + ' - ' + data[low] + ') = ' + pos + ' (정수 버림)'
          );
          cmp++;
          r.write(8, 'main.cmp', cmp, '비교 횟수 기록', 'list[' + pos + ']과 key(' + key + ')를 비교합니다 (누적 ' + cmp + '회).');
          r.read(8, 'list.' + pos, 'list[' + pos + '] 비교', 'list[' + pos + '] = ' + data[pos] + '와 key = ' + key + '을 비교합니다.');
          if (data[pos] === key) {
            r.finish(8, 'list[' + pos + '] == ' + key + '이므로 인덱스 ' + pos + '을 반환합니다.', {cellId: 'main.ans', value: int(pos)});
            return r.events;
          } else if (data[pos] < key) {
            low = pos + 1;
            r.write(9, 'f.low', low, '오른쪽 구간으로 축소', data[pos] + ' < ' + key + '이므로 low를 ' + low + '로 옮깁니다.');
          } else {
            high = pos - 1;
            r.write(10, 'f.high', high, '왼쪽 구간으로 축소', data[pos] + ' > ' + key + '이므로 high를 ' + high + '로 옮깁니다.');
          }
        }
        r.note(4, '반복 종료', '탐색 구간이 비었거나 key가 양 끝값 범위를 벗어났습니다.');
        r.finish(12, '배열에 key = ' + key + '이 없어 -1을 반환합니다.', {cellId: 'main.ans', value: int(-1)});
      } else {
        while (low <= high) {
          r.note(4, '구간 확인', 'low(' + low + ') ≤ high(' + high + ')이므로 구간 [' + low + ', ' + high + ']을 탐색합니다.');
          const pos = Math.trunc((low + high) / 2);
          r.write(5, 'f.pos', pos, '중앙 위치 계산', 'pos = (' + low + ' + ' + high + ') / 2 = ' + pos + ' (정수 버림)');
          cmp++;
          r.write(6, 'main.cmp', cmp, '비교 횟수 기록', 'list[' + pos + ']과 key(' + key + ')를 비교합니다 (누적 ' + cmp + '회).');
          r.read(6, 'list.' + pos, 'list[' + pos + '] 비교', 'list[' + pos + '] = ' + data[pos] + '와 key = ' + key + '을 비교합니다.');
          if (data[pos] === key) {
            r.finish(6, 'list[' + pos + '] == ' + key + '이므로 인덱스 ' + pos + '을 반환합니다.', {cellId: 'main.ans', value: int(pos)});
            return r.events;
          } else if (data[pos] < key) {
            low = pos + 1;
            r.write(7, 'f.low', low, '오른쪽 절반 선택', data[pos] + ' < ' + key + '이므로 왼쪽 절반을 버리고 low = ' + low + '로 이동합니다.');
          } else {
            high = pos - 1;
            r.write(8, 'f.high', high, '왼쪽 절반 선택', data[pos] + ' > ' + key + '이므로 오른쪽 절반을 버리고 high = ' + high + '로 이동합니다.');
          }
        }
        r.note(4, '구간 교차 · 반복 종료', 'low(' + low + ') > high(' + high + ')가 되어 남은 후보가 없습니다.');
        r.finish(10, '배열에 key = ' + key + '이 없어 -1을 반환합니다.', {cellId: 'main.ans', value: int(-1)});
      }
      return r.events;
    },
    expected: [
      {presetId: 'default', checks: [check('main.ans', 5), check('main.cmp', 1)]},
      {presetId: 'binary_uniform', checks: [check('main.ans', 5), check('main.cmp', 3)]},
      {presetId: 'binary_miss', checks: [check('main.ans', -1), check('main.cmp', 3)]},
      {presetId: 'interp_skewed', checks: [check('main.ans', 7), check('main.cmp', 8)]},
    ],
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
