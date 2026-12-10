(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });

  const examples = {
    note: [1, 23, 7, 8, 20],
    ascending: [5, 10, 15, 20, 25],
    descending: [25, 20, 15, 10, 5],
    equal: [10, 10, 5, 10, 5],
  };
  const options = [
    {value: 'note', label: '노트 예제'},
    {value: 'ascending', label: '오름차순 입력'},
    {value: 'descending', label: '내림차순 입력'},
    {value: 'equal', label: '같은 키 포함'},
  ];
  const n = examples.note.length;

  const sourceText = [
    'void heap_sort(element a[], int n)',
    '{',
    '    int i;',
    '    HeapType h;',
    '    init(&h);',
    '    for (i = 0; i < n; i++) {',
    '        insert_max_heap(&h, a[i]);',
    '    }',
    '    for (i = n - 1; i >= 0; i--) {',
    '        a[i] = delete_max_heap(&h);',
    '    }',
    '}',
    'void insert_max_heap(HeapType *h, element item)',
    '{',
    '    int pos = ++(h->heap_size);',
    '    h->heap[pos] = item;',
    '    while (pos > 1 && h->heap[pos].key > h->heap[pos / 2].key) {',
    '        element tmp = h->heap[pos];',
    '        h->heap[pos] = h->heap[pos / 2];',
    '        h->heap[pos / 2] = tmp;',
    '        pos /= 2;',
    '    }',
    '}',
    'element delete_max_heap(HeapType *h)',
    '{',
    '    element item = h->heap[1];',
    '    h->heap[1] = h->heap[(h->heap_size)--];',
    '    int pos = 1;',
    '    while (pos * 2 <= h->heap_size) {',
    '        int child = pos * 2;',
    '        if (child < h->heap_size && h->heap[child + 1].key > h->heap[child].key)',
    '            child++;',
    '        if (h->heap[pos].key >= h->heap[child].key)',
    '            break;',
    '        element tmp = h->heap[pos];',
    '        h->heap[pos] = h->heap[child];',
    '        h->heap[child] = tmp;',
    '        pos = child;',
    '    }',
    '    return item;',
    '}',
  ].join('\n');

  const value = (step, id) => step.state.cells[id]?.lifetime === 'live' &&
    step.state.cells[id].value.kind === 'int' ? step.state.cells[id].value.value : undefined;

  function start(values) {
    const aIds = ids('a', values.length);
    const hIds = ids('h', values.length + 1);
    const cells = {};
    values.forEach((v, i) => {
      cells[aIds[i]] = cell(aIds[i], 'a[' + i + '].key', 'a', int(v));
    });
    hIds.forEach((id, i) => {
      cells[id] = cell(id, 'h.heap[' + i + '].key', 'h', empty);
    });
    cells['h.size'] = cell('h.size', 'h.heap_size', 'h', empty);
    cells['f.n'] = cell('f.n', 'n', 'f', int(values.length));
    return {
      cells,
      objects: {
        a: {id: 'a', type: 'element[]', storage: 'automatic', cellIds: aIds, lifetime: 'live'},
        h: {id: 'h', type: 'HeapType', storage: 'automatic', cellIds: [...hIds, 'h.size'], lifetime: 'live'},
      },
      frames: {
        main: {id: 'main', functionId: 'main', cellIds: aIds.slice(), lifetime: 'live', caller: null},
        f: {id: 'f', functionId: 'heap_sort', cellIds: ['f.n', ...hIds, 'h.size'], lifetime: 'live', caller: 'main'},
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
      local: (line, name, val, text) =>
        emit('declare', line, name + ' 선언', text, {cell: cell('f.' + name, name, 'f', val)}),
      read: (line, id, label, text) => emit('read', line, label, text, {cellId: id}),
      write: (line, id, val, label, text) =>
        emit('write', line, label, text, {cellId: id, value: int(val)}),
      finish: (line, text) => emit('return', line, '정렬 종료', text, {frameId: 'f'}),
    };
  }

  const check = (cellId, val) => ({step: 'last', cellId, value: int(val)});

  const scenario = {
    version: 1,
    id: '1112-heap-sort',
    kind: 'c-memory',
    title: '힙 정렬의 최대 힙 삽입과 뒤채움',
    intro: '모든 원소를 최대 힙에 넣은 뒤, 루트를 꺼내 배열 뒤에서부터 채우면 어떻게 정렬될까요?',
    takeaway: '최대 힙이 큰 값부터 돌려주므로 두 번째 루프에서 a[n-1]부터 거꾸로 채워 오름차순을 만듭니다.',
    sources: [
      {
        id: 'heapsort',
        label: 'S8 p15 heap_sort + p10/p13 힙 연산',
        language: 'c',
        text: sourceText,
        provenance: {
          path: '자료구조_강의록_2026/Software_8_Heap.pdf',
          sha256: '5ff0a712c9f93120ba297e6a6f4a81b3fe30bfb694b67062e4f4c7176f982492',
          page: 15,
          section: 'p15 heap_sort 프로그램, p10 upheap, p13 downheap, STT Part 01',
          adjustments: 'p15 heap_sort/init C 코드에 p10 insert_max_heap과 p13 delete_max_heap 의사코드를 C 함수로 보충했다. p13의 단일 왼쪽 자식 경계(child < heap_size)를 보정했다.',
          supplement: true,
        },
      },
    ],
    inputs: [{key: 'example', label: '입력 배열', type: 'enum', default: 'note', options}],
    presets: options.slice(1).map(({value: val, label}) => ({id: val, label, input: {example: val}})),
    array: {
      heading: '배열 a와 최대 힙 h.heap',
      rows: [
        {label: '배열 a (0번부터)', cells: ids('a', n)},
        {label: '최대 힙 h.heap (1번부터 사용)', cells: ids('h', n + 1)},
      ],
      markers: [
        {cellId: 'f.i', label: 'i', row: 0, min: 0, max: n - 1},
        {cellId: 'h.size', label: 'sz', row: 1, min: 1, max: n},
        {cellId: 'f.pos', label: 'p', row: 1, min: 1, max: n},
      ],
      watch: [
        {name: 'i', label: '배열 인덱스', cellId: 'f.i'},
        {name: 'heap_size', label: '힙 크기', cellId: 'h.size'},
        {name: 'item', label: '삽입·꺼낸 값', cellId: 'f.item'},
        {name: 'pos', label: '현재 힙 위치', cellId: 'f.pos'},
      ],
      title: '정렬 진행',
      result(step) {
        const aVals = ids('a', n).map(id => value(step, id)).join(' · ');
        if (step.state.frames.f.lifetime === 'ended') {
          return '오름차순 완료 · a = ' + aVals;
        }
        const sz = value(step, 'h.size');
        if (sz === undefined) return 'init(&h) 실행 전';
        const line = step.at.line;
        const heapVals = sz > 0
          ? Array.from({length: sz}, (_, k) => value(step, 'h.' + (k + 1)) ?? '—').join(' · ')
          : '비어 있음';
        if (line <= 8 || (line >= 13 && line <= 23)) {
          return '1단계 삽입 · 힙[1..' + sz + '] = ' + heapVals;
        }
        return '2단계 뒤채움 · a = ' + aVals;
      },
    },
    initialState({example}) {
      return start(examples[example]);
    },
    generateEvents({example}) {
      const a = examples[example].slice();
      const heap = new Array(n + 1).fill(null);
      let size = 0;
      const r = recorder('heapsort');

      r.local(3, 'i', empty, '반복 인덱스 i를 선언합니다.');
      r.local(4, 'item', empty, '삽입하거나 꺼낸 원소 값을 추적할 변수를 준비합니다.');
      r.local(4, 'pos', empty, '힙 안에서 이동하는 현재 노드 위치를 추적할 변수를 준비합니다.');
      r.write(5, 'h.size', 0, 'init(&h)', 'init(&h)로 h.heap_size를 0으로 초기화해 빈 최대 힙을 만듭니다.');

      // Phase 1: insert_max_heap for i = 0 .. n-1
      for (let i = 0; i < n; i++) {
        r.write(6, 'f.i', i, 'i = ' + i, '첫 번째 루프에서 a[' + i + ']를 최대 힙에 넣을 차례입니다.');
        const val = a[i];
        r.read(7, 'a.' + i, 'a[' + i + '] 읽기', 'a[' + i + '] 값 ' + val + '을 읽어 insert_max_heap에 전달합니다.');
        r.write(7, 'f.item', val, 'item = ' + val, '삽입할 값 ' + val + '을 받았습니다.');

        size++;
        let pos = size;
        r.write(15, 'h.size', size, 'heap_size = ' + size, '힙 크기를 ' + size + '로 늘립니다.');
        r.write(15, 'f.pos', pos, 'pos = ' + pos, '새 말단 위치 pos = ' + pos + '에서 upheap을 시작합니다.');
        heap[pos] = val;
        r.write(16, 'h.' + pos, val, 'h.heap[' + pos + '] = ' + val, '새 값 ' + val + '을 말단 칸 h.heap[' + pos + ']에 놓습니다.');

        while (pos > 1) {
          const parent = Math.floor(pos / 2);
          r.read(17, 'h.' + pos, '자식 h.heap[' + pos + '] 읽기', '현재 노드 h.heap[' + pos + '] = ' + heap[pos] + '을 읽습니다.');
          r.read(17, 'h.' + parent, '부모 h.heap[' + parent + '] 읽기', '부모 노드 h.heap[' + parent + '] = ' + heap[parent] + '과 비교합니다.');
          if (heap[pos] > heap[parent]) {
            const childVal = heap[pos];
            const parentVal = heap[parent];
            heap[pos] = parentVal;
            heap[parent] = childVal;
            r.write(19, 'h.' + pos, parentVal, '부모를 아래로 이동', childVal + ' > ' + parentVal + '이므로 부모 ' + parentVal + '을 h.heap[' + pos + ']으로 내립니다.');
            r.write(20, 'h.' + parent, childVal, '자식을 위로 이동', childVal + '을 부모 칸 h.heap[' + parent + ']으로 올립니다.');
            pos = parent;
            r.write(21, 'f.pos', pos, 'pos = ' + pos, '비교 위치를 부모 인덱스 ' + pos + '로 옮깁니다.');
          } else {
            r.note(17, 'upheap 종료', heap[pos] + ' <= ' + heap[parent] + '이므로 최대 힙 조건을 만족해 멈춥니다.');
            break;
          }
        }
      }

      // Phase 2: delete_max_heap for i = n-1 .. 0
      for (let i = n - 1; i >= 0; i--) {
        r.write(9, 'f.i', i, 'i = ' + i, '두 번째 루프에서 최댓값을 꺼내 a[' + i + ']에 채울 차례입니다.');
        const rootVal = heap[1];
        r.read(26, 'h.1', '루트 h.heap[1] 읽기', '최대 힙의 루트(가장 큰 값) ' + rootVal + '을 꺼낼 값으로 저장합니다.');
        r.write(26, 'f.item', rootVal, 'item = ' + rootVal, '반환할 최댓값 item = ' + rootVal + '입니다.');

        const lastIdx = size;
        const lastVal = heap[lastIdx];
        r.read(27, 'h.' + lastIdx, '말단 h.heap[' + lastIdx + '] 읽기', '마지막 노드 h.heap[' + lastIdx + '] = ' + lastVal + '을 루트로 올립니다.');
        heap[1] = lastVal;
        size--;
        r.write(27, 'h.1', lastVal, 'h.heap[1] = ' + lastVal, '말단 노드 ' + lastVal + '을 루트 자리 h.heap[1]에 옮깁니다.');
        r.write(27, 'h.size', size, 'heap_size = ' + size, '힙 크기를 ' + size + '로 줄입니다.');

        let pos = 1;
        r.write(28, 'f.pos', pos, 'pos = 1', '루트(pos = 1)에서 downheap을 시작합니다.');

        while (pos * 2 <= size) {
          let child = pos * 2;
          if (child < size) {
            r.read(31, 'h.' + child, '왼쪽 자식 읽기', '왼쪽 자식 h.heap[' + child + '] = ' + heap[child] + '을 읽습니다.');
            r.read(31, 'h.' + (child + 1), '오른쪽 자식 읽기', '오른쪽 자식 h.heap[' + (child + 1) + '] = ' + heap[child + 1] + '과 비교합니다.');
            if (heap[child + 1] > heap[child]) {
              child++;
              r.note(32, '오른쪽 자식 선택', '오른쪽 자식 h.heap[' + child + '] = ' + heap[child] + '이 더 커서 교환 후보로 고릅니다.');
            }
          } else {
            r.read(31, 'h.' + child, '왼쪽 자식 확인', '오른쪽 자식이 없어 왼쪽 자식 h.heap[' + child + '] = ' + heap[child] + '을 교환 후보로 고릅니다.');
          }

          r.read(33, 'h.' + pos, '부모 h.heap[' + pos + '] 읽기', '현재 노드 h.heap[' + pos + '] = ' + heap[pos] + '과 큰 자식 ' + heap[child] + '을 비교합니다.');
          if (heap[pos] >= heap[child]) {
            r.note(34, 'downheap 종료', heap[pos] + ' >= ' + heap[child] + '이므로 최대 힙 조건이 회복되어 멈춥니다.');
            break;
          }

          const parentVal = heap[pos];
          const childVal = heap[child];
          heap[pos] = childVal;
          heap[child] = parentVal;
          r.write(36, 'h.' + pos, childVal, '큰 자식을 위로 이동', childVal + '을 h.heap[' + pos + ']으로 올립니다.');
          r.write(37, 'h.' + child, parentVal, '부모를 아래로 이동', parentVal + '을 h.heap[' + child + ']으로 내립니다.');
          pos = child;
          r.write(38, 'f.pos', pos, 'pos = ' + pos, '내려간 위치 pos = ' + pos + '에서 자식과 다시 비교합니다.');
        }

        a[i] = rootVal;
        r.write(10, 'a.' + i, rootVal, 'a[' + i + '] = ' + rootVal, '꺼낸 최댓값 ' + rootVal + '을 a[' + i + ']에 저장합니다.');
      }

      r.finish(12, '모든 최댓값을 뒤에서부터 채워 a가 오름차순으로 정렬되었습니다.');
      return r.events;
    },
    expected: Object.entries(examples).map(([id, vals]) => {
      const sorted = vals.slice().sort((x, y) => x - y);
      return {
        presetId: id === 'note' ? 'default' : id,
        checks: [
          ...sorted.map((v, i) => check('a.' + i, v)),
        ],
      };
    }),
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else (root.DSInteractive = root.DSInteractive || {}).scenario = scenario;
})(globalThis);
