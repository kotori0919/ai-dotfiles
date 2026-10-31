# Hermes 어댑터

이 문서는 사람이 필요할 때 읽는 통합 안내다. 전체를 상시 지침에 넣지 않는다.
대상은 NousResearch/hermes-agent다. 공식 문서는 2026-10-29 확인했으며 사용자 설치본은 검증하지 않았다.

## 0. 자동 적용 (v1.2.2 이상)

`python3 install.py`(감지된 하네스 전부) 또는 `INSTALL.md`의 절차와 `python3 install.py --target hermes`가 아래 1~3절의 선택을 기본값으로 수행한다. 전역 지침은 `$HERMES_HOME/SOUL.md`, 없으면 `~/.hermes/SOUL.md`. `HERMES_HOME` 없이 이름 있는 프로필이 있으면 `NEEDS_DECISION`으로 멈추며, `hermes profile`이 보고한 경로를 `--config-dir`로 넘긴다. 스킬은 같은 home의 `skills/<이름>/`이다. 기본 `~/.hermes/skills`는 공식 문서에 있고 프로필별 위치는 추론이므로 새 세션에서 스킬 목록을 확인한다. 패키지는 `~/.ai-profile-kit/<버전>/`에 복사되어 모듈 경로가 고정된다. 결정이 필요한 경우 아무것도 쓰지 않는다. 적용 후 4절의 새 세션 확인은 그대로 필요하다.

## 1. 전역 또는 프로젝트 중 한 범위 선택

| 목적 | 적용 후보 | 조건 |
| --- | --- | --- |
| 개인 전역 행동·대화 방식 | 활성 `HERMES_HOME/SOUL.md` | 기본 후보. 기존 identity/tone 내용을 보존하고 core 블록 하나만 넣음 |
| 기본 프로필 | `~/.hermes/SOUL.md` | 실제 활성 home이 `~/.hermes`일 때만 |
| 이름 있는 프로필 | `~/.hermes/profiles/<name>/SOUL.md` | `hermes profile`이 해당 경로를 보고할 때 |
| 프로젝트 한정 | 이미 활성인 프로젝트 context 파일 | SOUL에 같은 core가 없고 이 프로젝트에만 적용할 때 |

`SOUL.md`는 활성 HERMES_HOME에서만 로드된다. 프로젝트 폴더의 SOUL.md는 전역 파일을 대신하지 않는다.
전역 AGENTS.md를 `~/.hermes/`에 두면 모든 프로젝트에 로드된다고 가정하지 않는다.
프로젝트 context 우선순위는 `.hermes.md`/문서에 명시된 `HERMES.md`, `AGENTS.override.md`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules` 순이다.
선택된 context type과 실제 파일을 확인한다. 일반 AGENTS가 언제나 이긴다고 가정하지 않는다.
Git 저장소의 AGENTS는 root→cwd 체인을 합치며 하위 디렉터리는 작업 중 발견된다.
Git 밖에서는 cwd만 확인하므로 부모 디렉터리 파일의 자동 적용을 기대하지 않는다.

## 2. 쓰기 전에 읽기 전용 확인

평소 쓰던 launcher, profile 옵션, gateway/CLI 표면을 구분해 확인한다.

```sh
hermes profile
hermes profile list
```

이름 있는 프로필을 쓰는 경우 다음 명령은 해당 프로필 정보를 읽는다.

```sh
hermes profile show NAME
```

`NAME`은 기존 프로필명으로 바꾼다. `profile use/create/import`는 이 점검에 포함하지 않는다.
`-p NAME` 또는 `--profile=NAME`, wrapper alias, sticky default가 선택에 영향을 준다.
프로필 wrapper는 HERMES_HOME을 해당 프로필 경로로 설정할 수 있다.
따라서 현재 shell의 환경변수가 비어 있어도 기본 프로필이라고 단정하지 않는다.
시작 배너의 profile과 `hermes profile`의 name/path를 대조하고 설치 버전도 기록한다.
HERMES_HOME은 agent state 경계이며 terminal cwd와 같지 않다.

별도의 authoritative loaded-context-file inspector 명령은 이번 공식 조사에서 확인하지 못했다.
실제 프로필 경로, 선택될 파일 체인, 시작 시 blocked/truncated 경고를 확인한다.
파일 변경 없이 현재 지침 source와 core 버전을 설명하도록 요청하는 것은 보조 확인이며 단독 증거가 아니다.

## 3. 렌더와 적용

공통 README의 render → 대상 diff 검토 → 선택한 파일에 관리 블록 적용 순서를 따른다.
개인 전역 선택이면 기존 SOUL 본문을 보존하고 렌더된 CORE 관리 블록을 한 번만 넣는다.
프로젝트 한정 선택이면 실제 활성 context 파일을 선택한다. 우선순위를 바꾸는 새 override를 자동 생성하지 않는다.
렌더러가 module 경로를 절대 경로로 치환하며, 평문 경로의 자동 include를 기대하지 않는다.
SOUL과 프로젝트 지침에 같은 core를 복제하지 않는다. `USER.md`/ `MEMORY.md`에도 복제하지 않는다.

적용 전에 SOUL, 활성 프로젝트 지침, 관련 skills/plugins와 startup 경로를 확인한다.

- 이전 Engineering Profile/core, 같은 core를 다시 주입하는 절차.
- Caveman 또는 반복 요약 지침이 학습·중간 결과 설명을 축약하는지.
- 같은 프로필 home을 여러 독립 agent process가 동시에 수정하도록 구성했는지.

기존 사용자 내용과 프로젝트 정책은 보존하고 변경·제거할 부분만 검토한 diff로 제시한다.
사용자 선호가 이미 USER.md에 있으면 동일한 장문 정책을 추가하지 않고 충돌 여부만 확인한다.

## 4. 기억·재시작·도구의 경계

기본 USER.md 한도는 1,375자, MEMORY.md는 2,200자이며 세션 시작 고정 스냅샷으로 로드된다.
이 두 파일은 전체 프로파일/현재 작업 원문을 넣는 장소가 아니다.
gateway 재시작이 항상 새 대화를 뜻하지 않으므로 적용 후 새 세션에서 경로·버전을 확인한다.
기존 작업을 이어가야 하면 현재 목표·승인·다음 작업을 먼저 보존하고 세션 경계를 정한다.
한 프로필의 활성화가 다른 프로필이나 gateway에도 적용됐다고 보고하지 않는다.
MCP의 `lazy: true`는 캐시된 도구를 등록한 뒤 서버 연결을 미루는 기능이며 schema 비용 제거와 같지 않다.
이 어댑터는 MCP, memory provider, skill 설치나 native approval 설정을 변경하지 않는다.

## 공식 근거

- [Context files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)
- [Profiles — active path and HERMES_HOME](https://hermes-agent.nousresearch.com/docs/user-guide/profiles)
- [Memory](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory)
- [MCP — lazy start](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)

