# hardware-verification-plan 쪽 상호 참조 제안 (적용하지 않음)

`~/programming/hardware-verification-plan`은 사용자 저장소(GPL v3)라서 이 패키지는 수정하지 않는다. 아래는 사용자가 원하면 저장소 쪽에 넣을 수 있는 문구 제안이다. 키트 쪽 `hardware-design-loop`는 이미 "검증 계획은 hardware-verification-plan이 맡는다"고 적고 있다.

## 넣을 위치

`SKILL.md` 앞부분의 범위 설명 바로 뒤, 한 문단.

## 제안 문구

> 설계물을 AI가 생성하거나 고치는 단계(회로도, PCB 배치와 배선, 파라메트릭 CAD)는 `hardware-design-loop` 스킬이 설치되어 있으면 그 스킬을 따른다. 이 스킬은 생성된 설계가 물리적으로 타당한지 검증 계획을 세우고 실행하며, 검증 실패를 근거로 고치는 단계를 맡는다. 두 스킬이 모두 있으면 생성은 hardware-design-loop, 검증 계획과 수정 판정은 이 스킬이 먼저다. 생성 설계는 전문가 검토, 시제품, 측정 없이 제작 준비 완료로 보지 않는다.

## 참고

- 키트에 번들된 `hardware-verification-plan.skill`은 사용자 저장소 v9(2026-10-25)와 53줄 차이가 있다. 차이는 키트 정책(승인 범위, 격리 방식, 최신 상태 확인 절차)에 맞춘 문구이며, 2026-10-31에 비교했다. 저장소 쪽을 정본으로 삼는다면 키트 쪽 `PROFILE-REVISION.ko.md`의 변경점과 대조해 합쳐야 한다.
