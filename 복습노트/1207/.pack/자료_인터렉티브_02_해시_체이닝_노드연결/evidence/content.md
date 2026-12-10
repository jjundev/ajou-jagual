# 내용 검토 (1207 해시 체이닝과 노드 연결)

1. **강의 예제 (`default`, 입력 `8, 1, 9, 6, 13`)**: `Software_11_Hash.pdf` p19 및 `정리노트_1207_Hash.md` 7절(`s2-chaining`)과 대조.
   - `ht[0..6]`은 모두 `NULL`에서 시작한다.
   - `8`: `8 % 7 = 1`, 빈 버킷 `ht[1] = &n1.key` (`[1]: 8`).
   - `1`: `1 % 7 = 1`, 충돌 → `cur = ht[1]`, `n1.link == NULL` 확인 후 `n1.link = &n2.key` (`[1]: 8 → 1`).
   - `9`: `9 % 7 = 2`, 빈 버킷 `ht[2] = &n3.key` (`[2]: 9`).
   - `6`: `6 % 7 = 6`, 빈 버킷 `ht[6] = &n4.key` (`[6]: 6`).
   - `13`: `13 % 7 = 6`, 충돌 → `cur = ht[6]`, `n4.link == NULL` 확인 후 `n4.link = &n5.key` (`[6]: 6 → 13`).
2. **한 버킷 3연속 충돌 (`same-bucket`, 입력 `8, 1, 15`)**:
   - 세 키 모두 `k % 7 = 1`이므로 `15` 삽입 시 `while (cur->link != NULL) cur = cur->link;`가 실제로 `n1(8) → n2(1)`로 이동한 뒤 `n2.link = &n3.key`를 연결한다 (`[1]: 8 → 1 → 15`).
3. **C 의미 및 수명**:
   - `insert_chain` 호출마다 새 호출 프레임(`ins1..ins5`)을 생성하고 `key`를 값으로 복사한다.
   - `malloc`으로 생성된 `Node` 객체는 `storage: 'allocated'`이므로 `insert_chain` 반환 후 지역 변수(`key`, `idx`, `node`, `cur`)의 수명이 끝나도 힙 노드와 `ht[idx]` 연결 리스트는 그대로 유지된다.
   - `cur->link` 읽기는 `memberOf: '<fid>.cur'`로 포인터 대상 객체 멤버 접근을 검증했다.
