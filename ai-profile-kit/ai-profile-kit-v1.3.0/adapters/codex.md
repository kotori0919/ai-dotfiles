# Codex 어댑터

이 문서는 사람이 필요할 때 읽는 통합 안내다. 전체를 상시 지침에 넣지 않는다.
공식 문서는 2026-10-29 확인했으며 사용자 설치본·앱별 실행 환경은 검증하지 않았다.

## 0. 자동 적용 (v1.2.2 이상)

`python3 install.py`(감지된 하네스 전부) 또는 `INSTALL.md`의 절차와 `python3 install.py --target codex`가 아래 1~3절의 선택을 기본값으로 수행한다. 전역 지침은 `$CODEX_HOME/AGENTS.md`, 없으면 `~/.codex/AGENTS.md`. 비어 있지 않은 `AGENTS.override.md`가 있으면 `NEEDS_DECISION`으로 멈춘다. 사용자가 override에 넣기로 하면 `--config-dir <Codex home> --file-name AGENTS.override.md`. 스킬은 `~/.agents/skills/<이름>/`이며 OMP와 공유한다([Codex skills 문서](https://learn.chatgpt.com/docs/build-skills), 2026-10-31 확인). 패키지는 `~/.ai-profile-kit/<버전>/`에 복사되어 모듈 경로가 고정된다. 결정이 필요한 경우 아무것도 쓰지 않는다. 적용 후 4절의 새 세션 확인은 그대로 필요하다.

## 1. 적용 파일 한 곳 선택

| 범위 | 후보 | 실제 선택 규칙 |
| --- | --- | --- |
| 개인 전역 | `$CODEX_HOME/AGENTS.md` | CODEX_HOME 기본값은 `~/.codex` |
| 기존 전역 override | `$CODEX_HOME/AGENTS.override.md` | 비어 있지 않은 override가 있으면 일반 AGENTS 대신 읽힘 |
| 프로젝트 한정 | root→cwd 경로에서 이미 선택되는 지침 파일 | 전역에 같은 core가 없을 때만 이 범위 선택 |
| 별도 실행 환경 | 그 환경이 보고하는 Codex home과 workspace | 로컬 홈에 적용했다고 cloud/다른 컴퓨터까지 적용된 것은 아님 |

전역 override가 있다면 새 AGENTS를 만들어도 활성화되지 않을 수 있다.
override가 일시적이라면 그 수명과 core의 지속 범위를 함께 정하고 적용 대상을 하나로 선택한다.
프로젝트는 각 디렉터리에서 `AGENTS.override.md` → `AGENTS.md` → 설정된 fallback filename 순으로 한 파일만 선택한다.
root부터 cwd까지 합치며 더 가까운 지침이 뒤에 온다. 기본 합산 한도는 32KiB다.
기존 fallback 설정이나 한도는 이 패키지가 임의로 변경하지 않는다.

## 2. 쓰기 전에 읽기 전용 확인

평소 쓰는 launcher와 작업 디렉터리에서 다음을 확인한다.

```sh
codex --version
codex --help
python3 - <<'PY'
import os
from pathlib import Path
root = Path(os.environ.get("CODEX_HOME") or str(Path.home() / ".codex"))
print("CODEX_HOME (launch env):", os.environ.get("CODEX_HOME", "<unset>"))
print("launch cwd:", Path.cwd())
print("Codex home candidate:", root)
for name in ("AGENTS.override.md", "AGENTS.md"):
    path = root / name
    print(name, "exists:", path.is_file(), "bytes:", path.stat().st_size if path.is_file() else 0)
PY
```

실행 중인 세션에서는 `/status`로 workspace와 실행 설정을 확인한다.
`/status`를 instruction 전체 목록으로 간주하지 않는다. 전역 후보와 root→cwd 파일 체인을 직접 대조한다.
`config.toml`의 project root/fallback 관련 항목은 필요한 키만 읽고 인증값 전체를 출력하지 않는다.
새 세션에서 파일 변경 없이 로드한 instruction source 경로와 core 버전을 설명하도록 요청할 수 있다.
이 응답은 파일·설정 확인을 보완하는 자기 보고다. v1.2.0 제작 시 별도의 authoritative loaded-file dump 명령은 확인하지 못했다.

v1.2.1 추가 확인: 로컬 `codex-cli 0.165.0`은 `codex debug prompt-input`을 제공했다.
먼저 설치본의 `codex debug --help`와 `codex debug prompt-input --help`로 지원 여부를 확인한다.
지원되면 평소의 CODEX_HOME과 cwd에서 실행하여 네이티브 로더가 구성한 입력 JSON 중 AGENTS 지침만 필터링한다.
core 버전·관리 블록 수·필수 정책·모듈 경로와 프로젝트 고유 규칙을 대조하고 전체 도구 카탈로그를 출력하지 않는다.
이 검사는 모델을 실행하지 않는 입력 렌더링 근거다. 다른 설치 버전의 명령 지원이나 실제 지침 준수를 보장하지 않는다.
예시 응답 또는 파일 존재만으로 로딩을 추정하는 것과 구분한다.

## 3. 렌더와 적용

공통 README의 render → 대상 diff 검토 → 선택한 파일에 관리 블록 적용 순서를 따른다.
렌더러가 CORE 본문을 실제 지침 파일에 넣고 module 경로를 절대 경로로 치환한다.
일반 Markdown 경로나 `@path` 문구만 남겨 두고 자동 import를 기대하지 않는다.
활성 파일 한 곳에 core를 두며 전역과 프로젝트 체인에 같은 core를 복제하지 않는다.
기존 지침·주석·사용자 소유 내용은 보존하고 관리 블록만 추가하거나 갱신한다.

적용 전에는 아래 중복 여부를 확인한다.

- 전역 override, 프로젝트 지침, fallback 문서의 이전 Engineering Profile 또는 core 사본.
- 시작 hook, skill, plugin이 같은 프로파일을 주입하는 경로.
- Caveman/압축 지침이 핵심 설명·학습 설명과 충돌하거나 이중 적용되는 경로.

발견한 기존 내용은 자동 삭제하지 않고 검토할 diff에 포함한다.
현재 활성 파일을 선택했다고 다른 경로의 오래된 정책을 자동으로 supersede한다고 가정하지 않는다.

## 4. 적용 후 확인과 권한 경계

Codex는 실행 시작 때 지침 체인을 구성하므로 새 세션에서 다시 확인한다.
적용한 버전, 경로, 실제 작업 cwd를 기록하고 좁은 예시 작업으로 기대 동작을 확인한다.
설정 파일 전체, 인증, sandbox, 네트워크 또는 approval 정책은 이 어댑터가 변경하지 않는다.
사용자가 승인한 구현·commit·push 범위는 core가 유지하지만 native 권한 제한을 제거하지는 않는다.
구체 승인 범위와 runtime gate가 다르면 차이를 설명하고 이미 가능한 작업을 계속한다.
하위 에이전트는 부모의 현재 sandbox·approval을 상속한다.
custom agent에 “읽기 전용”이라고 쓰는 것만으로 별도 OS sandbox가 생기지 않는다.
module과 전문 workflow는 필요한 작업에서만 읽고 모든 subagent에 전체 패키지를 전달하지 않는다.

## 공식 근거

- [AGENTS.md — discovery and overrides](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Customization — skills and progressive disclosure](https://learn.chatgpt.com/docs/customization/overview)
- [Subagents — inheritance](https://learn.chatgpt.com/docs/agent-configuration/subagents?surface=app)
- [Sandbox and approvals](https://learn.chatgpt.com/docs/agent-approvals-security)

