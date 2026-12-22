# v1.5.0 제작 검증

2026-12-22, Asia/Seoul. 이번 판에서 직접 확인한 것과 확인하지 못한 것을 구분한다. 파일 동작 검사를 모델 행동이나 효과의 통과로 승격하지 않는다. 이전 판의 기록은 각 판 배포물의 VALIDATION.ko.md에 있다.

## 기준 환경 (실행해서 얻은 값)

| 항목 | 값 | 명령 |
| --- | --- | --- |
| OS | Ubuntu 26.04.1 LTS, Linux 7.0.0-44-generic x86_64 | `uname -srm`, `/etc/os-release` |
| 로그인 셸 | `/usr/bin/zsh` (zsh 5.9) | `echo $SHELL`, `zsh --version` |
| 패키지 관리 | apt 3.2.1, uv 0.13.10, npm 11.19.0 (node v26.8.1) | 각 `--version` |
| Python | 시스템 `/usr/bin/python3.12`(3.12.3), `/usr/bin/python3.14`(3.14.4), uv 관리 3.11.16·3.13.12 | `--version` |
| 하네스 | Hermes Agent v1.0.8(기본 프로필 `~/.hermes`), Codex CLI 0.179.0, Claude Code 2.1.346, OMP 19.8.2(`~/.bun/bin/omp`, PATH 밖) | 각 `--version` |
| 하드웨어 도구 | KiCad `kicad-cli`, pcbnew 9.0.9(CPython 3.12 ABI), `solidcraft-cli` | `pcbnew.Version()` |

## 이 호스트의 설치 상태 (읽기 전용 확인, 1.5.0 설치 전)

| 하네스 | 지침 파일 | 상태 |
| --- | --- | --- |
| Hermes | `~/.hermes/SOUL.md` | kotori-ai-profile 1.4.1 블록, 로컬 설명 정책 단락 포함(1.5.0 core와 같은 문장) |
| Codex | `~/.codex/AGENTS.md` | 1.4.1 릴리스 블록(로컬 단락 없음) |
| Claude Code | `~/.claude/CLAUDE.md` | engineering-profile 1.1.0 블록(`<!-- BEGIN engineering-profile -->`) |
| OMP | `~/.omp/agent/AGENTS.md`, `APPEND_SYSTEM.md` | AGENTS.md에는 core 없음, APPEND_SYSTEM.md에 engineering-profile 1.1.0. 이름 있는 프로필 `probe`, `rwb-review-20261017` 존재 |

## 확인 결과

| 대상 | 결과 | 의미와 한계 |
| --- | --- | --- |
| 패키지 무결성 | `verify` 통과 | CONTENTS.sha256 대조. 출처 전자서명은 아님 |
| 테스트 | 60 tests OK, Python 3.11.16, 3.12.3, 3.13.12, 3.14.4 | 1.4.1의 57개에 옛 주석 표식, Hermes 감지, 스킬 참조 파일 실재 3개 추가 |
| 자체 스크립트 | contrast 10/10, pcb_net_diff 12/12, copy_check 18/18 | |
| hardware-verification-plan | `scripts/selftest.py` 118/118 | 새로 만든 `.skill`을 임시 폴더에 풀어 실행 |
| PCB 게이트 | `make_fixtures.py` → `pcb_quality.py` bad: `issues` 6건·exit 1, good: `ok`·exit 0 | `/usr/bin/python3.12` + pcbnew 9.0.9. kicad-cli DRC와 `gate.py` 집계는 이번에 실행하지 않았다 |
| `install.py --dry-run` | 아래 표 | 파일을 쓰지 않는다 |

`install.py --dry-run` (이 호스트, 1.5.0 패키지):

| 하네스 | 결과 | 의미 |
| --- | --- | --- |
| Hermes | `WILL_WRITE_MANAGED_BLOCK` | 기존 1.4.1 블록을 같은 자리에서 1.5.0으로 교체 |
| Codex | `WILL_WRITE_MANAGED_BLOCK` | 같음 |
| Claude Code | `NEEDS_DECISION` | engineering-profile 1.1.0 블록을 옮길지 사용자 결정. 1.4.1은 이 경우 core를 하나 더 넣으려 했다 |
| OMP | `NEEDS_DECISION` | 이름 있는 프로필 때문에 `--config-dir` 선택 필요 |

## 미확인 범위

- 1.5.0은 어느 하네스에도 설치하지 않았다. 새 세션의 실제 로딩, 스킬 발견, 모델 행동(B17–B22)은 실행하지 않았다.
- 동기화한 스킬 개정은 Hermes 설치본에서 작업 중 쌓인 것이다. Codex·OMP·Claude Code에서의 동작은 확인하지 않았다. design-concept의 `hallmark` 라우팅은 번들하지 않은 스킬을 가리키며, 없는 하네스에서는 그 행만 쓸 수 없다.
- 하드웨어 참조의 사례·수치는 작업 기록에서 옮긴 것이며 이번에 재현하지 않았다.
- macOS, Windows, Python 3.9·3.10은 시험하지 않았다. 토큰·시간·비용 차이는 NOT_MEASURED.
