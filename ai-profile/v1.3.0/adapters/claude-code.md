# Claude Code 어댑터

이 문서는 사람이 필요할 때 읽는 통합 안내다. 전체를 상시 지침에 넣지 않는다.
공식 문서는 2026-10-29 확인했으며 사용자 설치 버전·활성 설정은 검증하지 않았다.

## 0. 자동 적용 (v1.2.2 이상)

`python3 install.py`(감지된 하네스 전부) 또는 `INSTALL.md`의 절차와 `python3 install.py --target claude-code`가 아래 1~3절의 선택을 기본값으로 수행한다. 전역 지침은 `$CLAUDE_CONFIG_DIR/CLAUDE.md`, 없으면 `~/.claude/CLAUDE.md`. 스킬은 같은 설정 디렉터리의 `skills/<이름>/`. 패키지는 `~/.ai-profile-kit/<버전>/`에 복사되어 모듈 경로가 고정된다. 결정이 필요한 경우 아무것도 쓰지 않는다. 적용 후 4절의 새 세션 확인은 그대로 필요하다.

## 1. 적용 파일 한 곳 선택

| 범위 | 기본 후보 | 선택 조건 |
| --- | --- | --- |
| 개인 전역 | `~/.claude/CLAUDE.md` | 기본 configuration directory를 쓰는 경우 |
| 별도 configuration directory | `$CLAUDE_CONFIG_DIR/CLAUDE.md` | 실제 활성 config 경로와 `/context`에서 확인 |
| 프로젝트 한정 | 이미 활성인 `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md` 또는 AGENTS | 전역에 같은 core가 없고 해당 프로젝트만 대상으로 할 때 |

개인 전역 적용을 기본으로 권한다. 기존 user/project/local 지침은 보존한다.
cwd와 상위의 CLAUDE 파일은 시작 시, 하위 디렉터리 파일은 접근 시 로드될 수 있다.
현행 AGENTS.md 직접 지원은 v2.1.277 이후이며 설정·built-in reader 상태에 따라 달라진다.
기본적으로 프로젝트 경로에 CLAUDE.md, .claude/CLAUDE.md 또는 CLAUDE.local.md가 있으면 AGENTS.md를 제외한다.
사용자 전역 `~/.claude/CLAUDE.md`, managed 지침, rules는 이 제외 판정에 포함되지 않는다.
직접 AGENTS 읽기는 AGENTS.override.md나 AGENTS.local.md를 Codex처럼 처리하지 않는다.
기존 `@AGENTS.md` import도 확인한다. core 사본을 user와 imported project 양쪽에 넣지 않는다.

## 2. 쓰기 전에 읽기 전용 확인

평소 쓰는 launcher와 cwd에서 다음을 확인한다.

```sh
claude --version
python3 - <<'PY'
import os
from pathlib import Path
root = Path(os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude"))
print("CLAUDE_CONFIG_DIR (launch env):", os.environ.get("CLAUDE_CONFIG_DIR", "<unset>"))
print("launch cwd:", Path.cwd())
print("config directory candidate:", root)
print("user instruction candidate:", root / "CLAUDE.md")
for key in ("CLAUDE_CODE_DISABLE_CLAUDE_MDS", "CLAUDE_CODE_SAFE_MODE", "CLAUDE_CODE_SIMPLE"):
    print(key, os.environ.get(key, "<unset>"))
PY
```

환경변수는 launcher에서 전달된 후보 정보다. user/managed 설정과 실제 세션 결과도 확인한다.
실행 중인 세션에서 아래 항목을 조회한다.

- `/context`: Memory files에서 시작 시 실제 로드된 지침 파일을 확인한다.
- `/memory`: 후보 경로를 확인한다. 존재하지 않는 항목도 나올 수 있으므로 선택해 생성·편집하지 않는다.
- `/config`: Project instructions 값을 조회한다. AGENTS를 읽게 하려고 설정을 자동 변경하지 않는다.
- 필요할 때만 `/context all`: MCP 도구와 다른 context 비용을 확인한다.

v2.1.280 이전에는 직접 로드된 AGENTS가 /memory·/context에 표시되지 않을 수 있다.
그 경우 파일·버전·설정과 source 자기 보고를 대조하고, inspector 미지원 한계를 기록한다.
safe/simple mode나 지침 로드 비활성 상태에서는 패키지 경로 존재만으로 활성화를 보고하지 않는다.

## 3. 렌더와 적용

공통 README의 render → 대상 diff 검토 → 선택한 파일에 관리 블록 적용 순서를 따른다.
renderer가 CORE 본문을 선택한 활성 파일에 직접 넣고 module 경로를 절대 경로로 치환한다.
단순한 “이 경로를 읽으라” 문구를 자동 로딩과 동일하게 취급하지 않는다.
이 패키지를 위해 외부 `@import`를 새로 요구하지 않는다. 기존 import는 로딩·중복 분석에 포함한다.
기존 사용자 지침과 프로젝트 내용을 보존하고 관리 블록만 추가·갱신한다.
새 프로젝트 CLAUDE 파일은 AGENTS 기본 선택을 바꿀 수 있으므로 실제 필요한 경우에만 만든다.

적용 전에 활성 CLAUDE/AGENTS, imports, rules, output styles, 관련 skill/hook의 다음 항목을 확인한다.

- 이전 Engineering Profile 또는 같은 core를 SessionStart 등에서 주입하는 경로.
- Caveman/압축 hook이 중복 적용되거나 학습 설명과 충돌하는지.
- user와 project에 같은 core가 각각 들어오는지.

기존 항목은 자동 삭제하지 않고 변경안으로 검토한다. settings.json 전체나 디렉터리를 덮어쓰지 않는다.

## 4. 적용 후 확인과 context 비용

새 세션에서 `/context`의 선택 파일, core 버전, 중복 없는 로딩을 확인한다.
일반 skill은 설명 먼저, 본문 필요 시 로드되지만 subagent의 `skills:` 목록은 전체 본문을 preload한다.
모든 module을 subagent skill 목록에 등록하지 않는다.
MCP tool search는 full schema를 지연 로드하나 이름·서버 지침·실제 결과 비용까지 사라지는 것은 아니다.
root CLAUDE.md는 compact 후 다시 주입되며 nested 지침은 필요할 때 다시 로드될 수 있다.
현재 작업의 목표·승인·미적 피드백은 압축으로 자동 영구 보존된다고 가정하지 않는다.
이 어댑터는 permission mode, hook, MCP, plugin 또는 output style을 자동 설치·변경하지 않는다.

## 공식 근거

- [Memory — CLAUDE/AGENTS discovery and inspection](https://code.claude.com/docs/en/memory)
- [Environment variables — CLAUDE_CONFIG_DIR](https://code.claude.com/docs/en/env-vars)
- [Feature loading](https://code.claude.com/docs/en/features-overview)

