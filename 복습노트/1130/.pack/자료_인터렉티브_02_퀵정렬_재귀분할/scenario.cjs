(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });
  const row = (label, name, length) => ({label, cells: ids(name, length)});
  const watch = (name, label, cellId) => ({name, label, cellId});
  const value = (step, id) => step.state.cells[id]?.value.value;
  const check = (cellId, val) => ({step: 'last', cellId, value: int(val)});

  const examples = {
    lecture: [5, 3, 8, 4, 9, 1, 6, 2, 7],
    sorted: [1, 2, 3, 4, 5, 6, 7, 8, 9],
    balanced: [5, 2, 1, 3, 4, 8, 6, 7, 9],
  };
  const options = [
    {value: 'lecture', label: '강의 예제 (S9 p27)'},
    {value: 'sorted', label: '이미 정렬됨 (최악)'},
    {value: 'balanced', label: '균등 분할 (최선)'},
  ];
  const length = examples.lecture.length;

  const sourceText = [
    'void quick_sort(int list[], int left, int right)',
    '{',
    '    if (left < right) {',
    '        int q = partition(list, left, right);',
    '        quick_sort(list, left, q - 1);',
    '        quick_sort(list, q + 1, right);',
    '    }',
    '}',
  ].join('\n');

  function runPartition(data, left, right) {
    let low = left, high = right + 1;
    const pivot = data[left];
    const swaps = [];
    do {
      do low++; while (low <= right && data[low] < pivot);
      do high--; while (high >= left && data[high] > pivot);
      if (low < high) {
        const tmp = data[low];
        data[low] = data[high];
        data[high] = tmp;
        swaps.push({a: low, b: high, va: data[low], vb: data[high], kind: 'inner'});
      }
    } while (low < high);
    const tmp = data[left];
    data[left] = data[high];
    data[high] = tmp;
    swaps.push({a: left, b: high, va: data[left], vb: data[high], kind: left === high ? 'self' : 'pivot'});
    return {q: high, pivot, swaps};
  }

  const scenario = {
    version: 1,
    id: '1130-quick-sort-recursion',
    kind: 'c-memory',
    title: '퀵 정렬의 재귀 분할 과정',
    intro: 'partition으로 피벗 위치 q를 확정한 뒤 양쪽 부분 배열이 어떤 순서로 나뉘고 바닥에 닿는지 확인하세요.',
    takeaway: '내려가는 분할 단계마다 피벗 하나가 최종 자리에 고정되므로 원소가 1개 이하가 되면 합병 없이 정렬이 끝납니다.',
    sources: [
      {
        id: 'quicksort',
        label: 'S9 p24 quick_sort',
        language: 'c',
        text: sourceText,
        provenance: {
          path: '자료구조_강의록_2026/Software_9_Sorting.pdf',
          sha256: 'f24fa0f39ec39b47dd942eac1a1ab81fdeb592fb608c0d6248a4299266827cac',
          page: 24,
          section: 'p24 quick_sort 구현, p26 partition 구현, p27 전체 과정, p29 최악 사례',
          adjustments: 'p24 quick_sort 원문의 공백을 정리했다. partition(p26)의 교환 결과와 반환 위치 q를 반영해 재귀 분할 흐름을 추적한다.',
          supplement: false,
        },
      },
    ],
    inputs: [{key: 'example', label: '입력 배열', type: 'enum', default: 'lecture', options}],
    presets: options.slice(1).map(({value: v, label}) => ({id: v, label, input: {example: v}})),
    array: {
      heading: '재귀 분할 중인 배열 list[0..8]',
      rows: [row('list', 'list', length)],
      markers: [
        {cellId: 'cur.left', label: 'L', row: 0},
        {cellId: 'cur.right', label: 'R', row: 0},
        {cellId: 'cur.q', label: 'q', row: 0},
      ],
      watch: [
        watch('left', '구간 시작', 'cur.left'),
        watch('right', '구간 끝', 'cur.right'),
        watch('q', '최근 피벗 위치', 'cur.q'),
        watch('depth', '재귀 깊이', 'cur.depth'),
      ],
      title: '현재 구간과 배열 상태',
      result(step) {
        const vals = ids('list', length).map(id => value(step, id)).join(' · ');
        const l = value(step, 'cur.left');
        const r = value(step, 'cur.right');
        const d = value(step, 'cur.depth');
        if (d === undefined) return '호출 대기 · [' + vals + ']';
        if (d === 0) return '정렬 완료 · [' + vals + ']';
        return '구간 [' + l + ', ' + r + '] · [' + vals + ']';
      },
    },
    initialState({example}) {
      const listIds = ids('list', length);
      const curIds = ['cur.left', 'cur.right', 'cur.q', 'cur.depth'];
      const cells = {};
      examples[example].forEach((val, i) => {
        cells[listIds[i]] = cell(listIds[i], 'list[' + i + ']', 'list', int(val));
      });
      cells['cur.left'] = cell('cur.left', 'left', 'cur', empty);
      cells['cur.right'] = cell('cur.right', 'right', 'cur', empty);
      cells['cur.q'] = cell('cur.q', 'q', 'cur', empty);
      cells['cur.depth'] = cell('cur.depth', 'depth', 'cur', empty);
      return {
        cells,
        objects: {
          list: {id: 'list', type: 'int[]', storage: 'automatic', cellIds: listIds, lifetime: 'live'},
          cur: {id: 'cur', type: '현재 호출 상태', storage: 'static', cellIds: curIds, lifetime: 'live'},
        },
        frames: {
          main: {id: 'main', functionId: 'main', cellIds: listIds.slice(), lifetime: 'live', caller: null},
        },
        activeFrame: 'main',
        stdout: [],
      };
    },
    generateEvents({example}) {
      const data = examples[example].slice();
      const events = [];
      const emit = (kind, line, label, explanation, extra) =>
        events.push({kind, at: {sourceId: 'quicksort', line}, label, explanation, ...extra});
      let seq = 0;

      function qs(left, right, depth, callLine) {
        const fid = 'qs' + (++seq);
        emit('call', callLine, 'quick_sort(' + left + ', ' + right + ') 호출',
          '구간 [' + left + ', ' + right + ']을 정렬하는 재귀 호출(깊이 ' + depth + ')을 시작합니다.',
          {frame: {id: fid, functionId: 'quick_sort', callSite: {sourceId: 'quicksort', line: callLine}}});
        emit('bind', 1, 'left = ' + left, '매개변수 left에 ' + left + '을 전달합니다.',
          {cell: cell(fid + '.left', 'left', fid, int(left)), value: int(left)});
        emit('bind', 1, 'right = ' + right, '매개변수 right에 ' + right + '을 전달합니다.',
          {cell: cell(fid + '.right', 'right', fid, int(right)), value: int(right)});
        emit('enter', 1, '호출 진입', 'quick_sort(' + left + ', ' + right + ') 프레임으로 진입합니다.', {frameId: fid});
        emit('write', 1, '구간 시작 표시', '현재 구간 시작 left = ' + left + '을 표시합니다.',
          {cellId: 'cur.left', value: int(left)});
        emit('write', 1, '구간 끝 표시', '현재 구간 끝 right = ' + right + '을 표시합니다.',
          {cellId: 'cur.right', value: int(right)});
        emit('write', 1, '깊이 = ' + depth, '현재 재귀 깊이는 ' + depth + '입니다.',
          {cellId: 'cur.depth', value: int(depth)});

        if (left >= right) {
          const reason = left === right
            ? '원소가 1개(' + data[left] + ')뿐인 바닥이므로 분할 없이 바로 반환합니다.'
            : 'left(' + left + ') > right(' + right + ')인 빈 구간이므로 분할 없이 바로 반환합니다.';
          emit('observe', 3, '바닥 도달 (left >= right)', reason);
          emit('return', 8, 'quick_sort(' + left + ', ' + right + ') 반환',
            'quick_sort(' + left + ', ' + right + ') 호출을 마치고 호출자로 돌아갑니다.', {frameId: fid});
          return;
        }

        emit('observe', 3, 'left < right 참',
          '구간 [' + left + ', ' + right + ']에 원소가 ' + (right - left + 1) + '개 있으므로 partition을 호출합니다.');
        emit('read', 4, '피벗 list[' + left + '] 확인',
          '구간 맨 앞 원소 list[' + left + '] = ' + data[left] + '을 피벗으로 삼아 분할을 시작합니다.',
          {cellId: 'list.' + left});

        const {q, pivot, swaps} = runPartition(data, left, right);
        for (const s of swaps) {
          if (s.kind === 'self') {
            emit('observe', 4, '자기 자신과 교환 (피벗 ' + pivot + ')',
              '피벗 ' + pivot + '이 구간의 최솟값이라 high = ' + s.b + '에서 자기 자신과 교환되며 왼쪽 구간이 비게 됩니다.');
          } else if (s.kind === 'inner') {
            emit('write', 4, 'list[' + s.a + '] ← ' + s.va,
              '교차 전 교환: list[' + s.a + ']과 list[' + s.b + ']을 맞바꿉니다.',
              {cellId: 'list.' + s.a, value: int(s.va)});
            emit('write', 4, 'list[' + s.b + '] ← ' + s.vb,
              '교차 전 교환 완료: list[' + s.a + '] = ' + s.va + ', list[' + s.b + '] = ' + s.vb + '.',
              {cellId: 'list.' + s.b, value: int(s.vb)});
          } else {
            emit('write', 4, '피벗 교환 list[' + s.a + '] ← ' + s.va,
              '교차 종료 후 피벗 list[' + s.a + '](' + pivot + ')과 list[' + s.b + '](' + s.va + ')을 교환합니다.',
              {cellId: 'list.' + s.a, value: int(s.va)});
            emit('write', 4, '피벗 확정 list[' + s.b + '] ← ' + s.vb,
              '피벗 ' + pivot + '이 최종 위치 인덱스 ' + s.b + '에 고정됩니다.',
              {cellId: 'list.' + s.b, value: int(s.vb)});
          }
        }

        emit('declare', 4, 'q = ' + q + ' 저장',
          'partition이 반환한 피벗 최종 위치 q = ' + q + '을 저장합니다.',
          {cell: cell(fid + '.q', 'q', fid, int(q))});
        emit('write', 4, '피벗 위치 q = ' + q,
          '피벗 ' + pivot + '은 인덱스 ' + q + '에 확정되어 이후 재귀 호출에서 제외됩니다.',
          {cellId: 'cur.q', value: int(q)});

        qs(left, q - 1, depth + 1, 5);
        emit('write', 5, '호출 복귀 [' + left + ', ' + right + ']',
          '왼쪽 부분 배열 정렬을 마치고 구간 [' + left + ', ' + right + ']로 돌아옵니다.',
          {cellId: 'cur.left', value: int(left)});
        emit('write', 5, '구간 끝 복원', '구간 끝 right = ' + right + '을 복원합니다.',
          {cellId: 'cur.right', value: int(right)});
        emit('write', 5, '깊이 복원', '재귀 깊이 ' + depth + '으로 복원합니다.',
          {cellId: 'cur.depth', value: int(depth)});

        qs(q + 1, right, depth + 1, 6);
        emit('write', 6, '호출 복귀 [' + left + ', ' + right + ']',
          '오른쪽 부분 배열 정렬을 마치고 구간 [' + left + ', ' + right + ']로 돌아옵니다.',
          {cellId: 'cur.left', value: int(left)});
        emit('write', 6, '구간 끝 복원', '구간 끝 right = ' + right + '을 복원합니다.',
          {cellId: 'cur.right', value: int(right)});
        emit('write', 6, '깊이 복원', '재귀 깊이 ' + depth + '으로 복원합니다.',
          {cellId: 'cur.depth', value: int(depth)});

        emit('return', 8, 'quick_sort(' + left + ', ' + right + ') 반환',
          '구간 [' + left + ', ' + right + ']의 정렬을 마치고 호출자로 반환합니다.', {frameId: fid});
      }

      qs(0, length - 1, 1, 1);
      emit('write', 8, '전체 정렬 완료',
        '모든 재귀 호출이 끝나 배열이 오름차순으로 정렬되었습니다.',
        {cellId: 'cur.depth', value: int(0)});
      return events;
    },
    expected: [
      {presetId: 'default', checks: [1, 2, 3, 4, 5, 6, 7, 8, 9].map((v, i) => check('list.' + i, v))},
      {presetId: 'sorted', checks: [1, 2, 3, 4, 5, 6, 7, 8, 9].map((v, i) => check('list.' + i, v))},
      {presetId: 'balanced', checks: [1, 2, 3, 4, 5, 6, 7, 8, 9].map((v, i) => check('list.' + i, v))},
    ],
  };

  if (typeof module === 'object' && module.exports) module.exports = scenario;
  if (root.DSInteractive) root.DSInteractive.scenario = scenario;
})(globalThis);
