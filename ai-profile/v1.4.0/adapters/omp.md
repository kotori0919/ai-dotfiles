# OMP 어댑터

이 문서는 사람이 필요할 때 읽는 통합 안내다. 전체를 상시 지침에 넣지 않는다.
대상은 **can1357/oh-my-pi**다. 공식 문서는 2026-10-29 확인했으며 사용자 설치본은 검증하지 않았다.

## 0. 자동 적용 (v1.2.2 이상)

`python3 install.py`(감지된 하네스 전부) 또는 `INSTALL.md`의 절차와 `python3 install.py --target omp`가 아래 1~3절의 선택을 기본값으로 수행한다. 전역 지침은 `~/.omp/agent/AGENTS.md`. 이름 있는 프로필이 있으면 `NEEDS_DECISION`으로 멈추며, 사용하는 launcher로 `omp config path`를 실행해 그 agent 디렉터리를 `--config-dir`로 넘긴다. 스킬은 agents provider가 읽는 `~/.agents/skills/<이름>/`이며 Codex와 공유한다(2026-10-31 문서 확인, 설치본 미확인). 패키지는 `~/.ai-profile-kit/<버전>/`에 복사되어 모듈 경로가 고정된다. 결정이 필요한 경우 아무것도 쓰지 않는다. 적용 후 4절의 새 세션 확인은 그대로 필요하다.

## 0-1. 추가 스킬과 MCP·도구 (v1.4.0)

- `install --target omp`는 공통 스킬 6개에 더해 `caveman`, `caveman-commit`, `caveman-review`, `caveman-help`, `styleseed`를 `~/.agents/skills`에 설치한다(`only_targets`).
- `python3 scripts/externals.py install --target omp`는 `~/.omp/agent/mcp.json`에 context7 MCP 서버를 추가하고 headroom CLI를 설치한다. Playwright MCP는 OMP가 내장 `browser` 도구를 쓰고 이 MCP를 올리지 않아 설치하지 않는다. 실행 전 `plan`으로 확인한다. context-mode와 ponytail은 OMP 플러그인으로 이미 있으면 존재만 확인한다.
- 확인은 새 OMP 세션에서 한다. `omp -p`로 스킬 목록과 MCP 도구를 물을 수 있다.

## 1. 적용 파일 한 곳 선택

| 사용 범위 | 기본 후보 | 선택 조건 |
| --- | --- | --- |
| 개인 전역, 기본 프로필 | `~/.omp/agent/AGENTS.md` | 실제 active agent directory가 이 경로일 때 |
| 개인 전역, 이름 있는 프로필 | `~/.omp/profiles/<profile>/agent/AGENTS.md` | 현재 실행에 사용한 프로필의 경로일 때 |
| 프로젝트 한정 | 이미 활성인 프로젝트 context 파일 | 전역에 같은 core가 없고 해당 프로젝트에만 적용할 때 |
| custom root / XDG | `omp config path`가 보고한 agent directory의 `AGENTS.md` | 기본 홈 경로를 추정하지 않고 보고된 경로를 확인할 때 |

개인 전역 적용을 기본으로 권한다. 프로젝트 지침은 저장소의 작업 정책을 유지한다.
동일 scope의 provider 우선순위는 native → claude → agents → codex → gemini → opencode → github → agents-md다.
따라서 `.omp/AGENTS.md`는 같은 깊이의 일반 `AGENTS.md`를 shadow하며 두 파일이 합쳐지지 않는다.
일반 `AGENTS.md`가 서로 다른 상위 디렉터리에 있으면 각 범위의 지침이 함께 로드될 수 있다.
사용자 전역도 하나의 general context provider만 선택된다. `RULES.md`는 별도로 로드된다.

## 2. 쓰기 전에 읽기 전용 확인

평소 사용한 launcher, cwd, profile 옵션을 그대로 두고 다음을 확인한다.

```sh
omp --version
omp --help
omp config path
```

이름 있는 프로필을 명시해 쓰고 있었다면 같은 프로필로 경로를 확인한다.

```sh
omp --profile NAME config path
```

`NAME`은 기존 프로필명으로 바꾼다. profile 생성·alias 생성·XDG 초기화는 이 절차에 포함하지 않는다.
custom root 환경변수의 이름과 해석은 설치본마다 추정하지 않는다. launcher 설정과 `config path` 결과를 대조한다.
실행 중인 세션에서는 아래 화면을 **열어 보기만** 한다.

- `/extensions`: Context Files의 source path, active/shadowed, provider를 확인한다. enable/disable을 누르지 않는다.
- `/session info`: 현재 세션 파일 경로로 사용 중 프로필을 교차 확인한다.
- `/model`의 Roles: 현재 모델 역할 맵이 필요한 경우만 확인하고 변경하지 않는다.

`/extensions`가 공식 로딩 확인 표면이다. 에이전트가 말한 경로만으로 적용 완료를 판정하지 않는다.

## 3. 렌더와 적용

공통 README의 render → 대상 diff 검토 → 선택한 파일에 관리 블록 적용 순서를 따른다.
렌더러가 공통 CORE 본문과 모듈의 절대 경로를 만들어 넣는다. 파일 경로만 적으면 자동 로드된다고 가정하지 않는다.
선택한 활성 파일 **한 곳에만** core 관리 블록을 둔다. 전역과 프로젝트에 같은 core를 동시에 넣지 않는다.
기존 사용자 내용과 프로젝트 지침은 보존하고, 관리 블록 바깥의 내용은 교체하지 않는다.
대상 파일이 없으면 새 파일이 기존 하위 우선순위 provider를 가리는지 먼저 확인한다.

적용 전에 활성 context, `RULES.md`, `APPEND_SYSTEM.md`, `SYSTEM.md`, 연결된 skill/hook에서 다음을 확인한다.

- 이전 Engineering Profile, v1/v1.1 core 또는 같은 core를 불러오는 import.
- Caveman 또는 출력 압축 hook이 의도 설명·학습 설명을 중복 축약하는지.
- 같은 프로파일을 여러 provider 경로에서 읽도록 설정했는지.

기존 항목의 이동·삭제는 검토된 변경안에 포함된 경우에만 수행한다.
프로파일 적용을 위해 `SYSTEM.md`를 만들거나 내장 system body를 대체하지 않는다.
이미 존재하는 `SYSTEM.md`의 영향은 기록하고 사용자 내용을 보존한다.

## 4. 적용 후 확인과 경계

적용 이후 새 세션에서 `/extensions`를 다시 열어 선택한 source가 활성인지 확인한다.
core 버전과 관리 블록이 한 번만 들어오는지, 프로젝트 고유 지침이 유지되는지 확인한다.
module은 해당 작업에서 필요할 때만 읽는다. 이 어댑터나 모든 skill을 매번 preload하지 않는다.
모델 역할과 하위 에이전트 수는 작업별로 정하며 역할 이름이 다른 모델을 보장하지는 않는다.
canonical checkout, branch/worktree, commit/push 대상 정책은 프로젝트 소유다. 이 어댑터가 이를 덮어쓰지 않는다.
MCP·hook 설치나 승인 정책 변경은 이 문서의 적용 범위에 포함되지 않는다.

## 공식 근거

- [Context files — scope, shadowing, verification](https://omp.sh/docs/context-files)
- [CLI — profiles, config path](https://omp.sh/docs/cli)
- [Skills](https://omp.sh/docs/skills), [Roles](https://omp.sh/docs/roles)

