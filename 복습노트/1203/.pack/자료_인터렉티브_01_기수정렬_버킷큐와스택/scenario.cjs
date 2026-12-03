(function (root) {
  'use strict';

  const int = value => ({kind: 'int', value});
  const empty = -1;
  const digits = Array.from({length: 10}, (_, digit) => digit);
  const lecture = [28, 93, 39, 81, 62, 72, 38, 26];
  const boundaries = [99, 9, 0, 90, 11, 10, 11, 1];
  const cases = [
    {id: 'lecture-fifo', label: '강의 예제 · 큐', data: lecture, lifo: false, sorted: [26, 28, 38, 39, 62, 72, 81, 93]},
    {id: 'lecture-lifo', label: '강의 예제 · 스택', data: lecture, lifo: true, sorted: [28, 26, 39, 38, 62, 72, 81, 93]},
    {id: 'boundary-fifo', label: '0과 99 · 큐', data: boundaries, lifo: false, sorted: [0, 1, 9, 10, 11, 11, 90, 99]},
    {id: 'boundary-lifo', label: '0과 99 · 스택', data: boundaries, lifo: true, sorted: [9, 1, 0, 11, 11, 10, 99, 90]},
  ];
  const indices = lecture.map((_, index) => index);
  const listId = index => 'list.' + index;
  const pendingId = index => 'pending.' + index;
  const digitOf = (value, place) => Math.floor(value / place) % 10;
  const atPlace = place => place === 1 ? '1의 자리' : '10의 자리';
  const cell = (id, name, owner, value) => ({
    id, name, owner, value: int(value), type: 'int', address: '&' + name, lifetime: 'live',
  });
  const object = (id, cellIds) => ({
    id, cellIds, type: 'int[]', storage: 'automatic', lifetime: 'live',
  });
  const valueAt = (step, id) => step.state.cells[id].value.value;
  const findCase = id => cases.find(entry => entry.id === id);

  function bucketText(step) {
    const place = valueAt(step, 'run.d');
    const pending = indices.map(index => valueAt(step, pendingId(index))).filter(value => value !== empty);
    const groups = digits.map(digit => pending.filter(value => digitOf(value, place) === digit)
      .map(String).join(', '));
    return groups.map((group, digit) => group && digit + '번 [' + group + ']')
      .filter(Boolean).join(' · ') || '모든 버킷이 비어 있습니다.';
  }

  const lines = [
    'radix_sort(list, 꺼내는 방식):',
    '  d를 1, 10으로 바꾸며 반복:',
    '    list의 왼쪽부터 값 x를 읽는다.',
    '    b ← (x를 d로 나눈 몫) mod 10',
    '    버킷[b]의 뒤에 x를 넣는다.',
    '    out ← 0',
    '    버킷을 0번부터 9번까지 방문한다.',
    '      비어 있지 않으면 반복:',
    '        x ← 버킷에서 꺼낸 값 (큐: 앞 / 스택: 뒤)',
    '        list[out] ← x',
    '        out ← out + 1',
    '    현재 패스를 마친다.',
    '  두 패스를 마친다.',
  ];
  const provenance = {"path": "자료구조_강의록_2026/Software_9_Sorting.pdf", "sha256": "f24fa0f39ec39b47dd942eac1a1ab81fdeb592fb608c0d6248a4299266827cac", "section": "기수 정렬, 두 자리 예제, 버킷 큐 의사코드", "pages": "p30–32", "page": 32, "supplement": true, "adjustments": "p32 의사코드를 읽기·쓰기 단계로 풀고, 스택 비교 사례와 0~99 보충 입력을 추가했다."};

  const scenario = {
    version: 1,
    id: '1203-radix-buckets',
    kind: 'c-memory',
    title: '기수 정렬의 버킷',
    intro: '1의 자리부터 버킷에 분류합니다. 같은 버킷에서 어떤 값이 먼저 나오는지 확인하세요.',
    takeaway: '10의 자리 2번 버킷에서 큐와 스택이 26과 28을 어떤 순서로 꺼내는지 비교하세요.',
    sources: [{id: 'radix', label: '기수 정렬 의사코드', language: 'pseudocode',
      text: lines.join('\n'), provenance}],
    inputs: [{key: 'example', label: '입력과 꺼내는 방식', type: 'enum', default: cases[0].id,
      options: cases.map(({id, label}) => ({value: id, label}))}],
    presets: cases.slice(1).map(({id, label}) => ({id, label, input: {example: id}})),
    array: {
      heading: '리스트와 버킷',
      rows: [{label: 'list', cells: indices.map(listId)}],
      markers: [{cellId: 'run.out', label: 'out', row: 0}],
      watch: [
        {name: 'd', label: '자리의 단위', cellId: 'run.d'},
        {name: 'out', label: '합치기에서 쓴 값의 수', cellId: 'run.out'},
      ],
      title: '버킷에 남은 값 · 들어온 순서',
      result: bucketText,
    },
    initialState({example}) {
      const {data} = findCase(example);
      const list = indices.map(index => cell(listId(index), 'list[' + index + ']', 'list', data[index]));
      const pending = indices.map(index => cell(pendingId(index), '대기 칸[' + index + ']', 'pending', empty));
      const locals = [cell('run.d', 'd', 'run', 1), cell('run.out', 'out', 'run', 0)];
      const entries = [...list, ...pending, ...locals];
      return {
        frames: {run: {id: 'run', functionId: 'radix_sort', lifetime: 'live',
          caller: null, cellIds: entries.map(entry => entry.id)}},
        objects: {list: object('list', indices.map(listId)), pending: object('pending', indices.map(pendingId))},
        cells: Object.fromEntries(entries.map(entry => [entry.id, entry])),
        activeFrame: 'run',
        stdout: [],
      };
    },
    generateEvents({example}) {
      const {data, lifo} = findCase(example);
      const list = data.slice();
      const events = [];
      const emit = (kind, line, label, explanation, access = {}) =>
        events.push({kind, at: {sourceId: 'radix', line}, label, explanation, ...access});
      const note = (line, label, explanation) => emit('observe', line, label, explanation);
      const read = (line, cellId, label, explanation) => emit('read', line, label, explanation, {cellId});
      const write = (line, cellId, value, label, explanation) =>
        emit('write', line, label, explanation, {cellId, value: int(value)});

      for (const place of [1, 10]) {
        const buckets = digits.map(() => []);
        const placeName = atPlace(place);
        write(2, 'run.d', place, placeName + ' 패스 시작', placeName + '를 기준으로 분류합니다.');
        for (const [index, value] of list.entries()) {
          const digit = digitOf(value, place);
          read(3, listId(index), '리스트에서 읽기', 'list[' + index + ']의 값은 ' + value + '입니다.');
          note(4, '버킷 번호 구하기', value + '에서 ' + placeName + '의 값은 ' + digit + '입니다.');
          buckets[digit].push({index, value});
          write(5, pendingId(index), value, digit + '번 버킷에 넣기',
            digit + '번 버킷의 맨 뒤에 값 ' + value + ' 저장.');
        }
        let out = 0;
        write(6, 'run.out', out, '합치기 시작', '0번 버킷부터 확인하며 list[0]부터 채웁니다.');
        for (const [digit, bucket] of buckets.entries()) {
          note(7, digit + '번 버킷 확인', bucket.length
            ? digit + '번 버킷에 ' + bucket.length + '개가 남아 있습니다.'
            : digit + '번 버킷은 비어 있어 건너뜁니다.');
          while (bucket.length) {
            const {index, value} = lifo ? bucket.pop() : bucket.shift();
            const order = lifo ? '맨 뒤' : '맨 앞';
            read(9, pendingId(index), order + ' 값 읽기', digit + '번 버킷의 ' + order + '에 있는 값은 ' + value + '입니다.');
            write(9, pendingId(index), empty, digit + '번 버킷에서 꺼내기',
              digit + '번 버킷의 ' + order + '에서 값 ' + value + ' 꺼내기.');
            list[out] = value;
            write(10, listId(out), value, '리스트에 쓰기', 'list[' + out + ']에 꺼낸 값 ' + value + ' 저장.');
            write(11, 'run.out', ++out, '쓰기 위치 이동', out === list.length ? '리스트의 여덟 칸을 모두 채웠습니다.'
              : '다음 쓰기 위치는 인덱스 ' + out + '입니다.');
          }
        }
        note(12, placeName + ' 패스 완료', placeName + ' 패스 결과는 ' + list.join(', ') + '입니다.');
      }
      const inversion = list.findIndex((value, index) => index > 0 && value < list[index - 1]);
      note(13, inversion < 0 ? '오름차순 정렬 완료' : '오름차순이 깨짐',
        inversion < 0 ? '큐가 같은 버킷의 입력 순서를 보존해 두 패스 뒤 오름차순입니다.'
          : '스택이 버킷 안의 순서를 뒤집어 ' + '큰 값(' + list[inversion - 1] + ')이 작은 값(' + list[inversion] + ')보다 앞에 놓였습니다.');
      return events;
    },
    expected: cases.map(({id, sorted}, index) => ({
      presetId: index === 0 ? 'default' : id,
      checks: sorted.map((value, position) => ({step: 'last', cellId: listId(position), value: int(value)})),
    })),
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = scenario;
  else root.DSInteractive.scenario = scenario;
})(globalThis);
