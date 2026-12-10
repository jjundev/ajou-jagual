(function (root) {
  'use strict';
  const int = value => ({kind: 'int', value});
  const empty = {kind: 'uninitialized'};
  const ids = (name, length) => Array.from({length}, (_, i) => name + '.' + i);
  const cell = (id, name, owner, value) => ({
    id, name, type: 'int', owner, address: '&' + name, value, lifetime: 'live',
  });

  const examples = {
    etnis: [4, 6, 8, 12, 15],
    skewed: [1, 2, 4, 8, 16],
    equal: [5, 5, 5, 5, 5],
    heavy: [1, 2, 3, 4, 30],
  };
  const options = [
    {value: 'etnis', label: '강의 예제 (etnis)'},
    {value: 'skewed', label: '한쪽으로 깊어지는 예'},
    {value: 'equal', label: '모든 빈도가 같음'},
    {value: 'heavy', label: '한 글자 집중'},
  ];
  const n = examples.etnis.length;

  const sourceText = [
    'huffman_min_heap(heap[1..n], n):',
    '    heap_size ← n',
    '    m ← 0',
    '    while heap_size > 1:',
    '        first  ← delete_min_heap(heap)   // 가장 작은 빈도 꺼내기',
    '        second ← delete_min_heap(heap)   // 두 번째로 작은 빈도 꺼내기',
    '        sum ← first + second             // 두 자식 빈도의 합',
    '        merged[m] ← sum; m ← m + 1       // 새 내부 노드 기록',
    '        insert_min_heap(heap, sum)       // 합 노드를 최소 힙에 다시 삽입',
    '    return heap[1]                       // 최종 루트 = 전체 빈도 합',
  ].join('\n');

  const value = (step, id) => step.state.cells[id]?.lifetime === 'live' &&
    step.state.cells[id].value.kind === 'int' ? step.state.cells[id].value.value : undefined;

  function start(values) {
    const hIds = ids('heap', values.length + 1);
    const mIds = ids('merged', values.length - 1);
    const cells = {};
    cells[hIds[0]] = cell(hIds[0], 'heap[0]', 'heap', empty);
    values.forEach((v, i) => {
      cells[hIds[i + 1]] = cell(hIds[i + 1], 'heap[' + (i + 1) + ']', 'heap', int(v));
    });
    mIds.forEach((id, i) => {
      cells[id] = cell(id, 'merged[' + i + ']', 'merged', empty);
    });
    cells['f.n'] = cell('f.n', 'n', 'f', int(values.length));
    return {
      cells,
      objects: {
        heap: {id: 'heap', type: 'int[]', storage: 'automatic', cellIds: hIds, lifetime: 'live'},
        merged: {id: 'merged', type: 'int[]', storage: 'automatic', cellIds: mIds, lifetime: 'live'},
      },
      frames: {
        main: {id: 'main', functionId: 'main', cellIds: [...hIds, ...mIds], lifetime: 'live', caller: null},
        f: {id: 'f', functionId: 'huffman_min_heap', cellIds: ['f.n'], lifetime: 'live', caller: 'main'},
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
      finish: (line, text) => emit('return', line, '트리 완성', text, {frameId: 'f'}),
    };
  }

  const check = (cellId, val) => ({step: 'last', cellId, value: int(val)});

  function simulateExpected(vals) {
    const h = [null, ...vals];
    let sz = vals.length;
    const merged = [];
    const popMin = () => {
      const top = h[1];
      h[1] = h[sz--];
      let p = 1;
      while (p * 2 <= sz) {
        let c = p * 2;
        if (c < sz && h[c + 1] < h[c]) c++;
        if (h[p] <= h[c]) break;
        [h[p], h[c]] = [h[c], h[p]];
        p = c;
      }
      return top;
    };
    const pushMin = v => {
      h[++sz] = v;
      let p = sz;
      while (p > 1 && h[p] < h[Math.floor(p / 2)]) {
        const par = Math.floor(p / 2);
        [h[p], h[par]] = [h[par], h[p]];
        p = par;
      }
    };
    while (sz > 1) {
      const a = popMin();
      const b = popMin();
      const s = a + b;
      merged.push(s);
      pushMin(s);
    }
    return {root: h[1], merged};
  }

  const scenario = {
    version: 1,
    id: '1112-huffman-minheap',
    kind: 'c-memory',
    title: '허프만 코드의 최소 힙 합치기',
    intro: '가장 작은 두 빈도를 꺼내 합친 뒤 다시 최소 힙에 넣으면, 다음에는 어떤 두 노드가 묶일까요?',
    takeaway: '방금 만든 노드와 무조건 묶지 않고, 최소 힙에 다시 넣어 남은 노드 전체에서 가장 작은 둘을 고릅니다.',
    sources: [
      {
        id: 'huffman',
        label: 'S8 p18 허프만 최소 힙 절차 (의사코드)',
        language: 'pseudocode',
        text: sourceText,
        provenance: {
          path: '자료구조_강의록_2026/Software_8_Heap.pdf',
          sha256: '5ff0a712c9f93120ba297e6a6f4a81b3fe30bfb694b67062e4f4c7176f982492',
          page: 18,
          section: 'p18 허프만 코딩 트리 생성 절차, 정리노트 s2-huffman-build',
          adjustments: 'p18의 4단계 절차를 최소 힙 연산(delete_min_heap 2회, insert_min_heap 1회)이 드러나는 의사코드로 정리했다.',
          supplement: true,
        },
      },
    ],
    inputs: [{key: 'example', label: '빈도 입력', type: 'enum', default: 'etnis', options}],
    presets: options.slice(1).map(({value: val, label}) => ({id: val, label, input: {example: val}})),
    array: {
      heading: '최소 힙과 합친 내부 노드',
      rows: [
        {label: '최소 힙 heap (1번부터 사용)', cells: ids('heap', n + 1)},
        {label: '합친 내부 노드 merged', cells: ids('merged', n - 1)},
      ],
      markers: [
        {cellId: 'f.heap_size', label: 'sz', row: 0, min: 1, max: n},
        {cellId: 'f.m', label: 'm', row: 1, min: 0, max: n - 2},
      ],
      watch: [
        {name: 'heap_size', label: '남은 노드 수', cellId: 'f.heap_size'},
        {name: 'first', label: '꺼낸 최솟값 1', cellId: 'f.first'},
        {name: 'second', label: '꺼낸 최솟값 2', cellId: 'f.second'},
        {name: 'sum', label: '합친 빈도', cellId: 'f.sum'},
      ],
      title: '합치기 진행',
      result(step) {
        const sz = value(step, 'f.heap_size');
        if (sz === undefined) return '초기 최소 힙 준비 전';
        const active = Array.from({length: sz}, (_, k) => value(step, 'heap.' + (k + 1)) ?? '—').join(' · ');
        if (step.state.frames.f.lifetime === 'ended') {
          const mergedVals = ids('merged', n - 1).map(id => value(step, id)).join(', ');
          return '완성 · 최종 루트 = ' + value(step, 'heap.1') + ' (합친 순서: ' + mergedVals + ')';
        }
        return '유효 힙[1..' + sz + '] = ' + active;
      },
    },
    initialState({example}) {
      return start(examples[example]);
    },
    generateEvents({example}) {
      const h = [null, ...examples[example]];
      let sz = n;
      let m = 0;
      const r = recorder('huffman');

      r.local(2, 'heap_size', int(sz), '초기 빈도 ' + sz + '개가 모두 최소 힙에 들어 있어 heap_size = ' + sz + '입니다.');
      r.local(3, 'm', int(0), '새로 만든 내부 노드를 기록할 인덱스 m = 0을 초기화합니다.');
      r.local(5, 'first', empty, '첫 번째로 꺼낸 최소 빈도를 담을 변수를 준비합니다.');
      r.local(6, 'second', empty, '두 번째로 꺼낸 최소 빈도를 담을 변수를 준비합니다.');
      r.local(7, 'sum', empty, '두 빈도의 합을 담을 변수를 준비합니다.');

      function popMin(line, varName, orderText) {
        const top = h[1];
        r.read(line, 'heap.1', '루트 heap[1] 읽기', orderText + ' 최솟값인 루트 heap[1] = ' + top + '을 꺼냅니다.');
        r.write(line, 'f.' + varName, top, varName + ' = ' + top, varName + '에 ' + top + '을 저장합니다.');

        const lastIdx = sz;
        const lastVal = h[lastIdx];
        sz--;
        r.read(line, 'heap.' + lastIdx, '말단 heap[' + lastIdx + '] 읽기', '마지막 노드 heap[' + lastIdx + '] = ' + lastVal + '을 루트 자리로 올립니다.');
        h[1] = lastVal;
        r.write(line, 'heap.1', lastVal, 'heap[1] = ' + lastVal, '말단 노드 ' + lastVal + '을 heap[1]에 옮깁니다.');
        r.write(line, 'f.heap_size', sz, 'heap_size = ' + sz, '노드를 하나 꺼냈으므로 heap_size가 ' + sz + '가 됩니다.');

        let p = 1;
        while (p * 2 <= sz) {
          let c = p * 2;
          if (c < sz) {
            r.read(line, 'heap.' + c, '왼쪽 자식 읽기', '왼쪽 자식 heap[' + c + '] = ' + h[c] + '을 확인합니다.');
            r.read(line, 'heap.' + (c + 1), '오른쪽 자식 읽기', '오른쪽 자식 heap[' + (c + 1) + '] = ' + h[c + 1] + '과 비교합니다.');
            if (h[c + 1] < h[c]) c++;
          } else {
            r.read(line, 'heap.' + c, '왼쪽 자식 확인', '유일한 자식 heap[' + c + '] = ' + h[c] + '을 확인합니다.');
          }
          r.read(line, 'heap.' + p, '부모 heap[' + p + '] 읽기', '현재 노드 heap[' + p + '] = ' + h[p] + '과 작은 자식 ' + h[c] + '을 비교합니다.');
          if (h[p] <= h[c]) {
            r.note(line, 'downheap 종료', h[p] + ' <= ' + h[c] + '이므로 최소 힙 조건이 회복되었습니다.');
            break;
          }
          const pv = h[p], cv = h[c];
          h[p] = cv;
          h[c] = pv;
          r.write(line, 'heap.' + p, cv, '작은 자식을 위로', cv + '을 heap[' + p + ']으로 올립니다.');
          r.write(line, 'heap.' + c, pv, '부모를 아래로', pv + '을 heap[' + c + ']으로 내립니다.');
          p = c;
        }
        return top;
      }

      function pushMin(line, val) {
        sz++;
        h[sz] = val;
        r.write(line, 'f.heap_size', sz, 'heap_size = ' + sz, '합 노드 ' + val + '을 넣기 위해 heap_size를 ' + sz + '로 늘립니다.');
        r.write(line, 'heap.' + sz, val, 'heap[' + sz + '] = ' + val, '새 합 노드 ' + val + '을 말단 칸 heap[' + sz + ']에 놓습니다.');

        let p = sz;
        while (p > 1) {
          const par = Math.floor(p / 2);
          r.read(line, 'heap.' + p, '자식 heap[' + p + '] 읽기', '현재 노드 heap[' + p + '] = ' + h[p] + '을 읽습니다.');
          r.read(line, 'heap.' + par, '부모 heap[' + par + '] 읽기', '부모 노드 heap[' + par + '] = ' + h[par] + '과 비교합니다.');
          if (h[p] < h[par]) {
            const cv = h[p], pv = h[par];
            h[p] = pv;
            h[par] = cv;
            r.write(line, 'heap.' + p, pv, '부모를 아래로', cv + ' < ' + pv + '이므로 부모 ' + pv + '을 heap[' + p + ']으로 내립니다.');
            r.write(line, 'heap.' + par, cv, '자식을 위로', cv + '을 부모 칸 heap[' + par + ']으로 올립니다.');
            p = par;
          } else {
            r.note(line, 'upheap 종료', h[p] + ' >= ' + h[par] + '이므로 최소 힙 조건을 만족해 멈춥니다.');
            break;
          }
        }
      }

      while (sz > 1) {
        r.note(4, '반복 조건 확인', '남은 노드 수 heap_size = ' + sz + ' > 1이므로 가장 작은 두 노드를 꺼냅니다.');
        const first = popMin(5, 'first', '첫 번째');
        const second = popMin(6, 'second', '두 번째');
        const sum = first + second;
        r.write(7, 'f.sum', sum, 'sum = ' + first + ' + ' + second, first + '과 ' + second + '을 더해 새 내부 노드 빈도 ' + sum + '을 만듭니다.');
        r.write(8, 'merged.' + m, sum, 'merged[' + m + '] = ' + sum, (m + 1) + '번째 합친 노드 ' + sum + '을 기록합니다.');
        m++;
        r.write(8, 'f.m', m, 'm = ' + m, '다음 내부 노드 기록 위치를 ' + m + '으로 옮깁니다.');
        pushMin(9, sum);
      }

      r.read(10, 'heap.1', '최종 루트 확인', '남은 노드 1개(heap[1] = ' + h[1] + ')가 전체 빈도의 합입니다.');
      r.finish(10, '최소 힙에 루트 ' + h[1] + ' 하나만 남아 허프만 트리가 완성되었습니다.');
      return r.events;
    },
    expected: Object.entries(examples).map(([id, vals]) => {
      const exp = simulateExpected(vals);
      return {
        presetId: id === 'etnis' ? 'default' : id,
        checks: [
          check('heap.1', exp.root),
          ...exp.merged.map((v, i) => check('merged.' + i, v)),
        ],
      };
    }),
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else (root.DSInteractive = root.DSInteractive || {}).scenario = scenario;
})(globalThis);
