# v1.4.0 제작 검증

2026-10-31, Asia/Seoul. 이번 판에서 직접 확인한 것과 확인하지 못한 것을 구분한다. 파일 동작 검사를 모델 행동이나 효과의 통과로 승격하지 않는다. 이전 판의 검증 기록은 각 판 배포물의 VALIDATION.ko.md에 있다.

## 확인 결과

| 대상 | 결과 | 의미와 한계 |
| --- | --- | --- |
| 패키지 무결성 | `verify` 통과, 313개 파일 | CONTENTS.sha256 대조. 출처 전자서명은 아님 |
| 테스트 | 47 tests, OK | 1.3.0의 37개에 10개 추가: externals 설치·미리 보기·기존 항목 보존·실패 처리·uninstall·버전 미고정 거부, `only_targets` 필터. 테스트의 임시 경로를 `resolve()`해서 macOS 기본 `TMPDIR`(`/var/...` 심볼릭 링크)에서도 통과한다. 1.3.0 테스트는 기본 `TMPDIR`에서 35개가 실패했다 |
| OMP 실제 설치 (이 컴퓨터) | 통과 | `install.py --target omp`로 지침 블록(1.3.0 → 1.4.0 교체)과 스킬 11개 설치, `externals.py install --target omp`로 context7 MCP 서버 추가와 headroom 0.41.0 CLI 설치 |
| OMP 새 프로세스 로딩 | 통과 | `omp -p`: 지침 파일 `~/.omp/agent/AGENTS.md`, 버전 줄 1개, 옛 계약 문자열 없음, 스킬 13개 인식, context7·context-mode 도구 노출 |
| 롤백 | 통과 | 첫 설치를 두 `uninstall_command`로 되돌린 뒤 `AGENTS.md`, `mcp.json`, 스킬 폴더가 설치 전 스냅샷과 같고 headroom이 제거됨을 대조 |
| 제작 테스트 (OMP, 임시 Git 저장소) | 통과 | `omp -p` 한 번으로 context7 조회 → `slug.mjs`와 `node:test` 7개 작성·통과 → 토큰만 쓴 `index.html`. 결과는 별도로 다시 확인: 테스트 7 pass, `:root` 밖 색·px 리터럴 없음, 버튼 문구 확인. 내장 browser의 계산값 확인은 모델 보고이며 이 판에서 독립 재현하지 않았다 |
| 스킬 읽기 | 통과 | 새 OMP 프로세스가 `caveman-help` 스킬 파일을 읽고 모드 이름을 답함 |
| 자체 스크립트 | pcb_net_diff 12/12 | 1.3.0과 동일 파일. copy_check·contrast는 이 판에서 다시 실행하지 않았다 |
| 외부 스킬 | 수정 없이 번들, 정적 검토만 | caveman 4종은 Markdown뿐. styleseed는 Node 스크립트와 update preflight를 포함하며 이 판에서 실행하지 않았다 |

## 설계에 반영된 실측

- OMP는 `@playwright/mcp`를 올리지 않는다(내장 `browser` 도구가 있고, OMP 번들에 playwright·puppeteer 이름 차단 목록이 있다). 첫 설치에서 서버가 등록돼도 도구가 보이지 않았고, 서버 단독 실행은 정상이었다. 그래서 externals에서 뺐다.
- `omp -p`는 표준 입력이 열려 있으면 시작이 멈출 수 있어 `< /dev/null`로 실행했다.

## 재현 명령

```sh
python3 scripts/profile.py verify
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 skills/hardware-design-loop/scripts/pcb_net_diff.py --selftest
python3 install.py --home /tmp/fake-home --dry-run
python3 scripts/externals.py plan --target omp --home /tmp/fake-home
```

`--home`은 실제 홈을 건드리지 않고 동작을 보는 용도다.

## 미확인 범위

- 1.4.0은 OMP에서만 설치·로딩을 확인했다. Claude Code, Codex, Hermes는 1.4.0으로 설치하지 않았다. `externals.py`는 OMP만 구현했다.
- OMP와 Codex는 `~/.agents/skills`를 공유하므로 OMP용으로 설치한 caveman 계열과 styleseed가 Codex에도 보인다. Codex는 이미 Caveman 플러그인이 있어 중복될 수 있으며 확인하지 않았다.
- headroom은 CLI 설치와 `--help` 실행만 확인했다. 압축 품질과 절감은 시험하지 않았다. `wrap`, 프록시, MCP는 켜지 않았다.
- styleseed 워크플로와 update preflight의 네트워크 동작은 실행하지 않았다.
- B01–B21은 합성 사례의 정의다. 이 판에서 모델로 실행하지 않았다.
- 토큰·시간·비용 차이는 NOT_MEASURED.
- context7은 외부 네트워크 서비스에 의존한다. 오프라인이거나 서비스가 제한하면 조회가 실패한다.
- Windows 경로와 권한은 시험하지 않았다.
