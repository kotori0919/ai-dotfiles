# v1.2.2 제작 검증

2026-10-31, Asia/Seoul. 이번 판에서 직접 확인한 것과 확인하지 못한 것을 구분한다. 파일 동작 검사를 하네스의 실제 로딩이나 모델 행동의 통과로 승격하지 않는다. v1.2.1의 검증 기록은 v1.2.1 배포물의 VALIDATION.ko.md에 있다.

## 확인 결과

| 대상 | 결과 | 의미와 한계 |
| --- | --- | --- |
| 패키지 무결성 | `verify` 통과, 29개 파일 | CONTENTS.sha256 대조. 출처 전자서명은 아님 |
| 적용 도구 테스트 | 32 tests, OK | 기존 18개와 설치 14개. 임시 홈에서 네 하네스 경로, 재설치 NO_CHANGE, 1.2.1 블록 교체와 사용자 문구 보존, 변경된 스킬의 로딩 경로 밖 백업, uninstall 복구, 설치 후 편집한 스킬 보존, Codex override·이름 있는 프로필·옛 프로파일에서 쓰기 없이 중단, 환경 변수 경로, zip 경로 이탈 거부 |
| 배포 zip 종단 시뮬레이션 | 통과 | zip을 새 디렉터리에 풀고, 1.2.1 도구로 Codex 전역 파일에 1.2.1 블록과 1.2.1 스킬을 만든 가짜 홈에서 codex → omp → hermes → claude-code 순서로 `install` 실행. Codex 파일의 사용자 문구 보존, 블록 1개, 버전 1.2.2, 모듈 경로 5개가 고정 위치에 존재. OMP는 Codex와 같은 `~/.agents/skills`라 스킬 UNCHANGED. 재설치 NO_CHANGE, claude-code uninstall 후 새로 만든 CLAUDE.md와 스킬 제거, override가 있는 홈에서 종료 코드 4와 쓰기 없음 |
| design-concept 스크립트 | copy_check 18/18, contrast 3/3 | 알려진 답 사례와 정상 문구(실제 상태를 알리는 부정문 포함)의 오탐 없음. 설치된 스킬 위치에서도 실행됨. 패턴은 출발점이며 실제 제품 문구 전체의 판정 정확도는 측정하지 않음 |
| hardware-verification-plan | v1.2.1 배포물과 바이트 동일 | 이번 판에서 selftest를 다시 실행하지 않았다. v1.2.1 기록은 118/118 |
| 하네스 감지 신호 | `CLAUDECODE`만 이 제작 환경에서 관찰 | Codex·OMP·Hermes의 환경 변수 신호는 추정이다. INSTALL.md는 에이전트가 자기 하네스를 `--target`으로 명시하게 하고, `auto`는 신호가 정확히 하나일 때만 동작한다 |

## 재현 명령

패키지 루트에서 실행한다.

```sh
python3 scripts/profile.py verify
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 skills/design-concept/scripts/copy_check.py --selftest
python3 skills/design-concept/scripts/contrast.py --selftest
python3 scripts/profile.py install --target codex --home /tmp/fake-home --dry-run
```

마지막 명령의 `--home`은 실제 홈을 건드리지 않고 동작을 보는 용도다.

## 스킬 위치의 근거

2026-10-31 문서 확인. 설치본에서 실제 스캔 여부는 확인하지 않았다.

- Codex: 사용자 스킬 `$HOME/.agents/skills` ([Codex skills](https://learn.chatgpt.com/docs/build-skills))
- OMP: agents provider가 `~/.agents/skills/<이름>/SKILL.md`를 읽음 ([Aegis OMP 안내](https://cdn.jsdelivr.net/npm/aegis-method-pack@2.9.2/docs/README.omp.md), [pi skills](https://pi.dev/docs/latest/skills)). provider가 기본 활성인지는 문서에서 확인하지 못함
- Hermes: `~/.hermes/skills/`가 기본 위치 ([Hermes skills](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)). 프로필별 `HERMES_HOME/skills`는 문서 문맥에서 추론
- Claude Code: 설정 디렉터리의 `skills/`

## 미확인 범위

- 네 하네스의 실제 설치본에서 `install`을 실행하지 않았다. 새 세션의 실제 로딩은 각 어댑터 4절과 출력의 `next_session_check`로 확인해야 한다.
- 하네스 sandbox가 홈 디렉터리 쓰기를 막거나 승인을 요구하는 경우의 흐름은 시험하지 않았다.
- Windows 경로와 권한은 시험하지 않았다. 코드상 표준 라이브러리만 쓰지만 실제 실행은 NOT_RUN.
- B01–B18은 합성 사례의 정의다. 이번에 모델로 실행하지 않았다. B17·B18은 새 규칙이 실제 출력에서 지켜지는지 볼 때 쓴다.
- 컨셉 절차가 실제 프로젝트에서 사용자의 미적 수용을 높이는지는 측정하지 않았다. 토큰·비용 절감과 생산성은 NOT_MEASURED.
