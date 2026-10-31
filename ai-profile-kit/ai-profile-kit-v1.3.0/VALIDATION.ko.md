# v1.3.0 제작 검증

2026-10-31, Asia/Seoul. 이번 판에서 직접 확인한 것과 확인하지 못한 것을 구분한다. 파일 동작 검사를 하네스의 실제 로딩이나 모델 행동의 통과로 승격하지 않는다. 이전 판의 검증 기록은 각 판 배포물의 VALIDATION.ko.md에 있다.

## 확인 결과

| 대상 | 결과 | 의미와 한계 |
| --- | --- | --- |
| 패키지 무결성 | `verify` 통과, 229개 파일 | CONTENTS.sha256 대조. 출처 전자서명은 아님 |
| 적용 도구 테스트 | 37 tests, OK | v1.2.2의 32개에 5개 추가: 하네스별 Impeccable 변형, shebang 실행 비트 복원, `--target all`에서 한 하네스의 결정 필요가 다른 하네스를 막지 않음, PATH의 CLI로 하네스 감지, `install.py` 실행 |
| 1.2.2 → 1.3.0 업그레이드 시뮬레이션 | 통과 | 1.2.2 zip으로 네 하네스에 설치한 가짜 홈에서 1.3.0 zip을 풀어 `install.py` 실행. 네 하네스 모두 블록 1개·버전 1.3.0·사용자 문구 보존, 참조 경로 7개 존재, design-concept 이전 판은 로딩 경로 밖에 백업, 변경 없는 스킬은 UNCHANGED. Claude Code와 Hermes에 맞는 Impeccable 변형 설치, zip 추출 후에도 실행 비트 유지. 재실행 시 전부 NO_CHANGE. Hermes에서 1.3.0 uninstall 후 1.2.2 블록과 이전 design-concept로 복귀 |
| 자체 스크립트 | pcb_net_diff 12/12, copy_check 18/18, contrast 3/3 | 알려진 답 사례. pcb_net_diff 사례는 출처 글의 수치(26.8→9.8 mm, 비아 2→0, 위반 143→64와 미연결 6→13)를 재현한 합성 보드다. 실제 KiCad 9 이상의 보드 파일로는 시험하지 않았다 |
| DRC JSON 필드 | `violations`, `unconnected_items`, `schematic_parity` | KiCad 소스의 `rc_json_schema.h`에서 확인 |
| 외부 스킬 | 수정 없이 번들, 정적 검토만 | 업스트림 커밋과 라이선스는 THIRD_PARTY_NOTICES.md. 제작 환경에서 외부 스크립트는 실행하지 않았다. Impeccable 런처의 엔진 다운로드와 체크섬 검증은 코드 주석과 스크립트 본문으로 확인 |
| hardware-verification-plan | v1.2.1 배포물과 바이트 동일 | 이번 판에서 selftest를 다시 실행하지 않았다 |

## 재현 명령

```sh
python3 scripts/profile.py verify
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 skills/hardware-design-loop/scripts/pcb_net_diff.py --selftest
python3 skills/design-concept/scripts/copy_check.py --selftest
python3 skills/design-concept/scripts/contrast.py --selftest
python3 install.py --home /tmp/fake-home --dry-run
```

마지막 명령의 `--home`은 실제 홈을 건드리지 않고 동작을 보는 용도다.

## 미확인 범위

- 네 하네스의 실제 설치본에서 `install.py`를 실행하지 않았다. 새 세션의 실제 로딩과 스킬 인식은 출력의 `next_session_check`로 확인해야 한다.
- OMP의 agents provider가 기본으로 켜져 있는지, Hermes의 프로필별 스킬 위치는 문서로 확정하지 못했다.
- Impeccable 엔진, webapp-testing의 Playwright, 외부 스킬의 실제 동작은 시험하지 않았다.
- B01–B21은 합성 사례의 정의다. 모델로 실행하지 않았다.
- Ponytail 범위 문장이 별도로 설치된 Ponytail 플러그인의 상시 규칙보다 실제로 우선하는지는 하네스와 플러그인 로딩 순서에 달려 있으며 확인하지 않았다.
- 하드웨어 루프가 실제 보드나 부품 설계의 품질을 높이는지는 측정하지 않았다. 생성 설계는 전문가 검토, 시제품, 측정 없이 제작 준비 완료로 보지 않는다.
- 토큰·시간·비용 차이는 NOT_MEASURED. 적용 방식 비교 표는 구조적 차이를 정리한 것이다.
- Windows 경로와 권한은 시험하지 않았다.
