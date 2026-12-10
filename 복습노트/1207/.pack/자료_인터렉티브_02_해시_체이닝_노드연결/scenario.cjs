(function (root) {
  'use strict';

  const M = 7;
  const int = value => ({kind: 'int', value});
  const ptr = target => ({kind: 'pointer', target});
  const uninit = () => ({kind: 'uninitialized'});
  const indices = Array.from({length: M}, (_, i) => i);
  const htId = index => 'ht.' + index;

  const cases = [
    {
      id: 'lecture',
      label: '강의 예제 (8, 1, 9, 6, 13)',
      keys: [8, 1, 9, 6, 13],
      expectedChecks: [
        {step: 'last', cellId: 'ht.1', value: ptr('n1.key')},
        {step: 'last', cellId: 'n1.link', value: ptr('n2.key')},
        {step: 'last', cellId: 'n2.link', value: ptr(null)},
        {step: 'last', cellId: 'ht.2', value: ptr('n3.key')},
        {step: 'last', cellId: 'n3.link', value: ptr(null)},
        {step: 'last', cellId: 'ht.6', value: ptr('n4.key')},
        {step: 'last', cellId: 'n4.link', value: ptr('n5.key')},
        {step: 'last', cellId: 'n5.link', value: ptr(null)},
      ],
    },
    {
      id: 'same-bucket',
      label: '한 버킷 3연속 충돌 (8, 1, 15)',
      keys: [8, 1, 15],
      expectedChecks: [
        {step: 'last', cellId: 'ht.1', value: ptr('n1.key')},
        {step: 'last', cellId: 'n1.link', value: ptr('n2.key')},
        {step: 'last', cellId: 'n2.link', value: ptr('n3.key')},
        {step: 'last', cellId: 'n3.link', value: ptr(null)},
      ],
    },
  ];

  const findCase = id => cases.find(entry => entry.id === id);

  const lines = [
    'typedef struct Node { int key; struct Node *link; } Node;',
    'static Node *ht[7] = { NULL };',
    '',
    'void insert_chain(int key) {',
    '    int idx = key % 7;',
    '    Node *node = malloc(sizeof(Node));',
    '    node->key = key;',
    '    node->link = NULL;',
    '    if (ht[idx] == NULL) {',
    '        ht[idx] = node;',
    '    } else {',
    '        Node *cur = ht[idx];',
    '        while (cur->link != NULL)',
    '            cur = cur->link;',
    '        cur->link = node;',
    '    }',
    '}',
  ];

  const provenance = {
    path: '자료구조_강의록_2026/Software_11_Hash.pdf',
    sha256: 'a6e836fdd2e6e5ac104bb6d1bea0cdaefa72a2a7a16ff93ba582848f3fa1bb4c',
    section: '체이닝',
    pages: 'p19',
    page: 19,
    supplement: true,
    adjustments: '강의록 p19의 체이닝 그림(8, 1, 9, 6, 13, M=7)을 보충 C 함수 insert_chain으로 구성하고, 꼬리 이동 루프를 보여 주는 3연속 충돌 사례(8, 1, 15)를 추가했다.',
  };

  const scenario = {
    version: 1,
    id: '1207-hash-chaining',
    kind: 'c-memory',
    title: '해시 체이닝과 노드 연결',
    intro: '각 버킷이 NULL에서 시작해 충돌 시 malloc으로 새 노드를 만들고 연결 리스트 꼬리에 이어 붙이는 과정을 확인합니다.',
    takeaway: '빈 버킷에는 ht[idx]가 직접 새 노드를 가리키고, 충돌한 버킷에서는 cur->link가 새 노드를 가리키며 함수 반환 후에도 힙 노드가 유지되는지 확인하세요.',
    sources: [{
      id: 'chaining',
      label: 'insert_chain (보충 C)',
      language: 'c',
      text: lines.join('\n'),
      provenance,
    }],
    inputs: [{
      key: 'example',
      label: '입력 키 순서',
      type: 'enum',
      default: cases[0].id,
      options: cases.map(({id, label}) => ({value: id, label})),
    }],
    presets: cases.slice(1).map(({id, label}) => ({id, label, input: {example: id}})),
    watch: [
      {name: 'key', label: '삽입할 키'},
      {name: 'idx', label: '버킷 번호'},
    ],
    initialState() {
      const htCells = indices.map(index => ({
        id: htId(index),
        name: 'ht[' + index + ']',
        type: 'Node *',
        owner: 'ht',
        address: '&ht[' + index + ']',
        value: ptr(null),
        lifetime: 'live',
      }));
      return {
        frames: {
          main: {
            id: 'main',
            functionId: 'main',
            callSite: null,
            cellIds: [],
            lifetime: 'live',
            caller: null,
          },
        },
        objects: {
          ht: {
            id: 'ht',
            type: 'Node *[7]',
            storage: 'static',
            cellIds: indices.map(htId),
            lifetime: 'live',
          },
        },
        cells: Object.fromEntries(htCells.map(c => [c.id, c])),
        activeFrame: 'main',
        stdout: [],
      };
    },
    generateEvents({example}) {
      const {keys} = findCase(example);
      const buckets = Array.from({length: M}, () => []);
      const events = [];
      const emit = (kind, line, label, explanation, extra = {}) =>
        events.push({kind, at: {sourceId: 'chaining', line}, label, explanation, ...extra});

      emit('observe', 2, '빈 버킷 포인터 준비',
        '정적 포인터 배열 ht[0..6]은 모두 NULL(빈 리스트)로 시작합니다. 입력 키: ' + keys.join(', ') + '.');

      keys.forEach((key, order) => {
        const stepNo = order + 1;
        const fid = 'ins' + stepNo;
        const nid = 'n' + stepNo;
        const idx = key % M;

        emit('call', 4, 'insert_chain(' + key + ') 호출',
          '키 ' + key + '을 삽입하기 위해 insert_chain 호출 프레임을 생성합니다.',
          {frame: {id: fid, functionId: 'insert_chain', callSite: 'main'}});
        emit('bind', 4, '매개변수 key 전달',
          '매개변수 key에 값 ' + key + '이 복사됩니다.',
          {cell: {id: fid + '.key', name: 'key', type: 'int', owner: fid, address: '&' + fid + '.key'}, value: int(key)});
        emit('enter', 4, 'insert_chain 진입',
          'insert_chain(' + key + ') 실행을 시작합니다.',
          {frameId: fid});

        emit('declare', 5, '버킷 번호 idx 계산',
          'idx = ' + key + ' % 7 = ' + idx + '입니다.',
          {cell: {id: fid + '.idx', name: 'idx', type: 'int', owner: fid, address: '&' + fid + '.idx', value: int(idx)}});

        emit('declare', 6, '포인터 변수 node 선언',
          '새 노드의 주소를 담을 지역 포인터 node를 선언합니다.',
          {cell: {id: fid + '.node', name: 'node', type: 'Node *', owner: fid, address: '&' + fid + '.node', value: uninit()}});

        emit('allocate', 6, 'malloc으로 ' + nid + ' 할당',
          '힙에 새 Node(' + nid + ')를 동적 할당하고 시작 주소를 node에 저장합니다.',
          {
            object: {id: nid, type: 'Node', storage: 'allocated', cellIds: [nid + '.key', nid + '.link']},
            cells: [
              {id: nid + '.key', name: nid + '.key', type: 'int', owner: nid, address: '&' + nid + '.key', value: uninit()},
              {id: nid + '.link', name: nid + '.link', type: 'Node *', owner: nid, address: '&' + nid + '.link', value: uninit()},
            ],
            resultCellId: fid + '.node',
          });

        emit('write', 7, nid + '.key에 ' + key + ' 저장',
          'node->key에 키 값 ' + key + '을 저장합니다.',
          {cellId: nid + '.key', value: int(key), through: [fid + '.node']});

        emit('write', 8, nid + '.link를 NULL로 초기화',
          '새 노드가 리스트의 끝이 되도록 node->link에 NULL을 저장합니다.',
          {cellId: nid + '.link', value: ptr(null)});

        const chain = buckets[idx];
        emit('read', 9, 'ht[' + idx + '] 확인',
          chain.length === 0
            ? 'ht[' + idx + ']가 NULL이므로 빈 버킷입니다.'
            : 'ht[' + idx + ']에 이미 ' + chain[0].nid + '(' + chain[0].key + ')가 연결되어 충돌합니다.',
          {cellId: htId(idx)});

        if (chain.length === 0) {
          emit('write', 10, 'ht[' + idx + ']에 ' + nid + ' 연결',
            '빈 버킷 ht[' + idx + ']가 새 노드 ' + nid + '(' + key + ')를 가리키도록 저장합니다.',
            {cellId: htId(idx), value: ptr(nid + '.key')});
        } else {
          emit('declare', 12, '순회 포인터 cur 초기화',
            '충돌이 발생해 cur를 버킷 ' + idx + '의 첫 노드 ' + chain[0].nid + '(' + chain[0].key + ')로 초기화합니다.',
            {cell: {id: fid + '.cur', name: 'cur', type: 'Node *', owner: fid, address: '&' + fid + '.cur', value: ptr(chain[0].nid + '.key')}});

          for (let j = 0; j < chain.length - 1; j++) {
            const curNode = chain[j];
            const nextNode = chain[j + 1];
            emit('read', 13, curNode.nid + '.link 확인 (NULL 아님)',
              curNode.nid + '.link가 ' + nextNode.nid + '(' + nextNode.key + ')를 가리키므로 꼬리가 아닙니다.',
              {cellId: curNode.nid + '.link', memberOf: fid + '.cur'});
            emit('write', 14, 'cur를 ' + nextNode.nid + '로 이동',
              'cur = cur->link로 다음 노드 ' + nextNode.nid + '(' + nextNode.key + ')로 이동합니다.',
              {cellId: fid + '.cur', value: ptr(nextNode.nid + '.key')});
          }

          const tail = chain[chain.length - 1];
          emit('read', 13, tail.nid + '.link 확인 (NULL)',
            tail.nid + '.link가 NULL이므로 ' + tail.nid + '(' + tail.key + ')가 꼬리 노드입니다.',
            {cellId: tail.nid + '.link', memberOf: fid + '.cur'});
          emit('write', 15, tail.nid + '.link에 ' + nid + ' 연결',
            '꼬리 노드 ' + tail.nid + '의 link가 새 노드 ' + nid + '(' + key + ')를 가리키도록 연결합니다.',
            {cellId: tail.nid + '.link', value: ptr(nid + '.key')});
        }

        chain.push({nid, key});

        emit('return', 17, 'insert_chain(' + key + ') 반환',
          '지역 변수(key, idx, node' + (chain.length > 1 ? ', cur' : '') + ')의 수명은 끝나고, 힙 노드 ' + nid + '와 ht[' + idx + '] 체인은 그대로 유지됩니다.',
          {frameId: fid});
      });

      const chainSummary = buckets
        .map((chain, idx) => chain.length ? '[' + idx + ']: ' + chain.map(n => n.key).join(' → ') : null)
        .filter(Boolean)
        .join(' · ');
      emit('observe', 2, '모든 키 체이닝 삽입 완료', '최종 체인: ' + chainSummary + '.');

      return events;
    },
    expected: cases.map(({id, expectedChecks}, index) => ({
      presetId: index === 0 ? 'default' : id,
      checks: expectedChecks,
    })),
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
