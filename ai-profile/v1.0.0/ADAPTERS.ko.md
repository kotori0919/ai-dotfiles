# 하네스 어댑터 설계

기준일: 2026-09-27. 문서로 확인한 지원과 실제 설치본에서 검증한 지원은 다르다. 여기의 경로는 기본값 예시이지 지금 사용자 머신에서 관찰한 값이 아니다.

## 공통 원칙

권위 있는 원본은 CORE_SYSTEM_PROMPT.md와 프로젝트의 기존 결정/작업 문서이다. 배포된 AGENTS 및 하네스 전용 설정은 원본 해시와 생성기를 추적하는 산출물이다. 한 파일은 하나의 배포 도구만 소유한다. 사용자 소유 블록은 보존한다. 단순히 AGENTS에 적었다고 host system prompt 또는 OS 보안정책과 동등해지지 않는다.

표준 SKILL.md는 지침의 이식성을 높이지만, MCP는 도구 인터페이스만 공통화한다. hook, 승인, 세션 압축, 서브에이전트, 모델 라우팅, 브라우저 상태, 인증은 별도 어댑터가 필요하다. 지원하지 않는 기능은 구체적으로 UNSUPPORTED로 남긴다.

## OMP

공식 근거: https://omp.sh/docs/context-files , https://omp.sh/docs/skills , https://omp.sh/docs/roles , https://omp.sh/docs/plugins , https://omp.sh/docs/mcp

OMP는 can1357/oh-my-pi이며 upstream Pi용 확장을 무조건 호환으로 취급하지 않는다. 기본 사용자 지침은 ~/.omp/agent/AGENTS.md이고 named profile/custom config root 사용 시 달라진다. 같은 프로젝트 레벨의 .omp/AGENTS.md가 일반 AGENTS.md를 가리므로, 내용 없는 어댑터를 만들지 않는다. /extensions에서 실제 활성·shadowed 소스를 확인한다.

SYSTEM.md는 내장 지침 본문을 대체한다. 기본 설계에서는 쓰지 않고 일반 AGENTS를 사용한다. 추가 시스템 문맥이 꼭 필요할 때만 APPEND_SYSTEM.md를 검토하며, core가 두 번 로드되지 않도록 한다.

OMP는 .agents/skills 등 호환 디렉터리를 읽는다. Codex와 공용 사용자 skill 경로를 사용할 수 있지만 기존 .omp/.claude/.codex 경로의 중복과 이름 충돌은 제거 또는 명시적으로 비활성화한다. /extensions로 실제 discovery를 확인한다.

역할은 실제 model catalog와 인증을 확인해 default/main, smol/scout, task/implementation, slow 또는 plan/strong reasoning, advisor/independent review에 대응시킨다. 이는 권장 매핑이지 설치된 모델 ID가 아니다. 자동 fallback이 강한 검토를 약한 모델로 대체하지 않도록 허용된 역할별 대안을 확인한다. /model의 Roles에서 실효값을 확인한다.

## Codex

공식 근거: https://developers.openai.com/codex/guides/agents-md , https://developers.openai.com/codex/skills , https://developers.openai.com/codex/mcp , https://developers.openai.com/codex/hooks , https://developers.openai.com/codex/plugins

기본 CODEX_HOME은 ~/.codex이다. 실제 값과 AGENTS.override.md 존재를 먼저 확인한다. 프로젝트 지침은 현재 작업 디렉터리까지의 경로를 따라 수집되며 기본 project_doc_max_bytes는 32 KiB이다. 원본 약 45.8 KiB를 프로젝트 AGENTS로 그대로 넣으면 기본 한도를 넘을 수 있지만, 사용자 설치본에서 잘렸다고 단정할 수는 없다. 지침을 분리하고 실제 포함 상태를 검증한다.

공통 스킬의 대표 경로는 ~/.agents/skills와 프로젝트 .agents/skills이다. 같은 이름의 복수 스킬을 자동 병합된 것으로 보지 않는다. core 전체를 AGENTS와 skill 양쪽에서 매 턴 주입하지 않는다.

Codex의 최신 공식 문서는 native plugins와 hooks를 다룬다. PreToolUse updatedInput 지원도 문서화되어 있어 이를 미지원으로 쓰는 일부 플러그인 문서와 차이가 있다. 설치본의 이벤트·tool coverage·feature gates·trust 상태를 안전한 fixture로 확인한다. MCP handshake, hook 실행, input rewrite, 거부 동작은 각각 다른 시험이다.

ChatGPT/Codex의 공통 plugin catalog가 있어도 웹에서 설치한 hook 스크립트가 모든 실행 머신에 자동 배포되었다는 뜻은 아니다. OMP도 별도 구성 대상이다. GUI/CLI/원격 실행 프로세스의 비대화형 PATH가 서로 다른 문제를 시험한다.

## 다른 하네스

Claude Code, OpenCode, Command Code, Hermes, Kiro 및 기타 대상은 설치본의 help와 공식 문서에서 instruction/skill/MCP/native plugin/permission 경로를 확인한다. 이 키트는 모든 하네스의 native 설정을 미리 검증했다고 주장하지 않는다.

우선 표준 AGENTS 또는 지원하는 지침 파일, SKILL.md, 승인된 CLI/MCP를 배포한다. 특별한 hook이 없으면 기능을 축소하고 수동 절차로 표시한다. 명령을 만들어내거나 Pi용 plugin을 OMP에 강제로 넣거나 Codex의 TOML을 다른 하네스에 그대로 복사하지 않는다.

## Context Mode의 특별 점검

공식 프로젝트: https://github.com/mksglu/context-mode

OMP와 Codex 설치 경로가 모두 문서화되어 있으므로 후보로 적절하다. 다만 README의 AGENTS.md 복사 예시는 기존 개인 규칙을 덮어쓸 수 있다. 원문을 확인하고 필요한 안내만 managed block으로 병합한다. 플러그인으로 MCP가 이미 등록되었다면 두 번째 수동 MCP 항목을 추가하지 않는다.

최적화는 기본적으로 선택 검색과 원문 회수를 제공하는 한 경로만 담당하게 한다. 승인 거부와 sandbox가 MCP 실행기에서도 유지되는지 확인한다. 보안/원문 회수 시험이 통과하지 않으면 native bounded tools로 돌아가고 Context Mode는 INSTALLED_DISABLED 또는 FAILED 상태로 남긴다.

## 권장 점검 명세

1. instruction source path, source hash, effective bytes, override/shadow 상태를 기록한다.
2. 중복 skill 이름, 중복 MCP server ID, 동일 기능을 가로채는 hook을 기록한다.
3. raw/native 호출과 proxy/MCP 호출의 실제 실행 cwd, env, 경로/네트워크/승인 경계를 비교한다.
4. 승인된 fixture에서 정상 호출 1개와 금지 호출 1개를 관찰한다. 타인의 실제 파일을 읽는 방식으로 보안 테스트하지 않는다.
5. 새 세션에서만 반영되는 설정은 restart_required로 표시하고 현재 세션을 검증 완료로 오인하지 않는다.
6. 설치 전후 설정 diff와 재실행 시 diff 0 여부를 확인한다.
