# 도구 카탈로그: 기존 10개와 추가 50개

검토 기준일: 2026-09-27. 공식 저장소/문서의 기능·설치 구조를 검토한 후보 목록이다. 사용자 머신 설치 및 통합 성능은 검증하지 않았다. 아래 정책은 저자의 맞춤 설계 제안이며 프로젝트 자체의 요구사항이 아니다.

설치 가능성과 항상 활성화할 필요는 다르다. 같은 역할의 대안은 한 개를 선택한다. 각 도구는 실행 시점에 원본, 버전, 라이선스, OS/arch, 권한 및 실제 하네스 지원을 다시 확인하고 고정한다. 이 파일은 실행 가능한 설치 목록이나 lockfile이 아니다.

## 기존 10개

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Skill / native plugin / **상시 적용** | 과잉 구현과 불필요한 코드를 줄이는 지침. | 공식 plugin/skill/hook을 가능한 하네스에서 활성화하고 core에도 anti-overengineering invariant를 둔다. 중복 문구 주입은 피한다. 최소 LOC가 목적은 아니며 필수 구조 개선은 수행한다. |
| [Caveman](https://github.com/juliusbrussee/caveman) | Skill / proxy / CLI / **상시 적용** | filler/repetition 및 tool/context 비용을 줄이는 기본 compression layer. | user-facing은 기본 `lite`; 구현 이해에 필요한 아키텍처·실행 경로·파일/심볼·state/data flow·트레이드오프·failure mode·오류·수치·증거·권한·불확실성은 보존한다. proxy의 lossy transform은 원본 복구를 검증한다. Skill/CLI와 engine runtime 라이선스를 구분한다. |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Proxy / library / MCP / 실험 선택 | 큰 tool output 및 문맥을 최적화하고 원본 검색 경로를 제공. | 다른 압축기와 같은 경로에 중첩하지 않는다. learn/memory가 AGENTS 등 정책 파일을 자동 수정하지 못하게 한다. |
| [Context Mode](https://github.com/mksglu/context-mode) | MCP / native plugin / hooks / 단일 최적화 후보 | 도구 결과 인덱싱·선택 검색·세션 연속성. | OMP/Codex 플러그인 경로가 문서화되어 있다. MCP 호출 성공과 hook 적용은 별도로 시험한다. 예시 AGENTS 덮어쓰기 명령은 사용하지 않는다. |
| [Taste Skill](https://github.com/leonxlnx/taste-skill) | Skill / UI 선택 | UI 설계 및 구현 품질을 돕는 작업별 지침. | 프로젝트의 확정 디자인 규칙을 대체하지 않는다. 모든 스킬을 동시에 주입하지 않는다. |
| [StyleSeed](https://github.com/bitjaru/styleseed) | Project skills / rules / UI 우선 후보 | 프로젝트별 디자인 결정과 효과적인 규칙 묶음으로 UI 방향을 유지. | 새 스타일을 매 세션 다시 생성하지 않는다. 기존 디자인 시스템을 우선하며 taste-skill과 우선순위를 명확히 한다. |
| [Graphify](https://github.com/Graphify-Labs/graphify) | CLI / Skill / optional MCP / 큰 코드베이스 선택 | 코드·문서 등의 관계를 질의 가능한 그래프로 만든다. | 패키지는 graphifyy, 실행 명령은 graphify. 그래프의 HEAD/mtime/hash를 기록하고 중요한 관계는 원본 실행 경로로 검증한다. |
| [Cua](https://github.com/trycua/cua) | Driver CLI / MCP / SDK / Desktop 명시 선택 | 브라우저 및 데스크톱 컴퓨터 조작. | 실사용 데스크톱 권한과 별개로 취급한다. 격리 VM/테스트 계정 우선, 화면·계정·업로드·외부 전송 승인 필요. |
| [LLM Wiki](https://github.com/nashsu/llm_wiki) | Desktop application / Markdown knowledge / 개인 연구 선택 | 출처 자료를 지속적인 상호연결 위키로 정리. | 범용 하네스 플러그인과 동일시하지 않는다. 코드 저장소의 결정/실행 상태와 개인 위키를 이중 원장으로 운영하지 않는다. |
| [Superpowers](https://github.com/obra/superpowers) | Workflow skills / plugin / 선별 로컬 적응 | 디버깅, 계획, 리뷰, 검증 등 개발 절차 스킬. | 기본 worktree와 강제 TDD/서브에이전트 절차가 원문과 충돌. bootstrap 전체가 아니라 필요한 절차를 독립 namespace로 적응하며 출처/라이선스 보존. |

## 문맥·지식·규칙

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [Context7](https://github.com/upstash/context7) | MCP / CLI / 기본 후보 | 의존 라이브러리의 최신 문서·예제 검색. | 최신 버전이 아니라 실제 설치 버전에 맞춘다. 공개 질의에 비공개 코드·토큰을 넣지 않는다. 인증 필요 여부는 실제 계정에서 확인. |
| [Serena](https://github.com/oraios/serena) | MCP / LSP / 기능 공백 보완 | 심볼 단위 코드 검색과 편집. | OMP의 native LSP와 중복되면 비활성. 현재 공식 패키지/초기화 방식은 설치 시 재확인하며 오래된 marketplace 명령을 복사하지 않는다. |
| [Vercel Skills CLI](https://github.com/vercel-labs/skills) | Skill installer CLI / 배포 후보 | 여러 에이전트용 스킬을 검색·배포하는 공통 인터페이스. | 설치기가 지원하는 대상과 OMP의 실제 discovery를 별개로 검증. 이름 중복·원격 스크립트·권한을 심사한다. |
| [Ruler](https://github.com/intellectronica/ruler) | Rule/config generator / 대안 선택 | 하나의 규칙 원본을 여러 하네스의 규칙/설정으로 배포. | OMP 전용 지원을 가정하지 않는다. 기존 generator와 중복 소유 금지. CODEX_HOME 변경은 인증/상태 위치를 바꿀 수 있어 자동 적용하지 않는다. |
| [RTK](https://github.com/rtk-ai/rtk) | CLI output proxy / 압축 대안 | 자주 쓰는 개발 명령의 출력을 축소. | Context Mode/Headroom/Caveman과 동일 결과 경로를 겹쳐 압축하지 않는다. 원래 exit status와 raw stderr를 보존한다. |
| [QMD](https://github.com/tobi/qmd) | Local CLI / MCP / 문서량 많을 때 | 로컬 문서 컬렉션을 키워드/벡터 기반으로 검색. | Vault 원문을 기준으로 읽기 전용 인덱싱. 모델 다운로드·메모리 비용 확인. 로컬 HTTP 서버를 외부에 노출하지 않는다. |
| [Repomix](https://github.com/yamadashy/repomix) | CLI / 범위 제한 선택 | 검토용 코드 묶음 생성. | 전체 레포를 매번 프롬프트에 주입하지 않는다. 비밀·바이너리·모델·생성물을 제외하고 외부 전송 전 검토한다. |
| [CASS](https://github.com/dicklesworthstone/coding_agent_session_search) | Local session search CLI / 선택 | 여러 코딩 에이전트의 과거 세션 검색. | 현재 OMP 포맷 지원을 별도 확인. 로그는 민감 데이터일 수 있으며 과거 세션을 최신 프로젝트 권위로 쓰지 않는다. |
| [Beads](https://github.com/gastownhall/beads) | Dolt-backed task CLI / 기본 OFF | 작업 의존성을 지속적인 그래프로 관리. | 기존 PLAN/Vault Todo를 대체하기로 결정할 때만 도입. bd init은 지침/hook을 바꿀 수 있음. 현재 Dolt 기반이므로 단순 JSONL 파일로 오해하지 않는다. |

## 브라우저·디자인·앱

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [Playwright CLI](https://github.com/microsoft/playwright-cli) | CLI / Skill / Web 검증 우선 | 코딩 에이전트가 브라우저를 조작하고 실제 UI를 확인. | 기존 native 브라우저와 하나를 주 도구로 선정. 테스트 프로필/계정을 사용한다. |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | MCP / 브라우저 대안 | MCP 기반 브라우저 상호작용. | CLI와 같은 기능을 동시에 노출할 필요는 없다. origin allowlist와 browser profile isolation은 OS sandbox를 보장하지 않는다. |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | MCP / 진단 선택 | 브라우저 런타임·네트워크·성능 진단. | 민감한 탭·쿠키·네트워크 요청을 노출하지 않도록 테스트 전용 브라우저 사용. |
| [agent-browser](https://github.com/vercel-labs/agent-browser) | CLI / 브라우저 대안 | 에이전트 지향 브라우저 자동화. | Playwright CLI의 대안이지 반드시 추가할 보조 도구는 아니다. |
| [browser-use](https://github.com/browser-use/browser-use) | Browser agent framework / 실험 선택 | 독립적인 브라우저 에이전트 워크플로. | 메인 하네스와 중복되는 에이전트 loop 및 모델 비용이 생길 수 있으므로 기본 설치 제외. |
| [Figma MCP](https://developers.figma.com/docs/figma-mcp-server/) | MCP / account integration / 디자인 소스 있을 때 | 실제 Figma 디자인을 구현 문맥으로 사용. | 계정/문서 권한과 제품 기능 범위 확인. 디자인 편집·게시 권한은 읽기와 구분. |
| [Anthropic Skills](https://github.com/anthropics/skills) | Skill collection / 개별 심사 | 공식 스킬 예제와 작업별 지침. | 전체 저장소를 기본 활성화하지 않는다. 각 스킬의 라이선스와 도구 전제를 확인. |
| [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills) | Skill collection / Web 선택 | 프런트엔드 개발·검토에 활용할 전문 지침. | 실제 프레임워크 버전·브랜드·프로젝트 규칙을 우선한다. |
| [Unity MCP (CoplayDev)](https://github.com/CoplayDev/unity-mcp) | Community Unity MCP / Unity 프로젝트 선택 | Unity 에디터·씬·에셋 작업을 연결. | Unity 공식 제공으로 표기하지 않는다. 에디터 버전/패키지 호환과 에셋 수정 diff 확인. |
| [Dart / Flutter MCP](https://dart.dev/tools/mcp-server) | SDK / editor integration / Flutter 선택 | Dart/Flutter 개발 도구의 AI 연계. | 설치 SDK에서 서버 명령과 지원 기능을 확인한다. 기존 analyze/test/runtime 도구를 중복하지 않는다. |

## 환경·작업·검증 기반

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [GitHub CLI](https://github.com/cli/cli) | CLI / GitHub 사용 시 | 저장소·이슈·PR·CI 상태 접근. | 이미 로그인된 인증을 보존. 조회와 push/PR/release 등 원격 변경 권한을 분리한다. |
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | MCP / native/gh 대안 | GitHub를 구조화된 도구로 연결. | 기본 read-only 및 필요한 toolset만. 이미 있는 connector/gh와 중복 노출을 줄인다. |
| [Sentry MCP](https://github.com/getsentry/sentry-mcp) | MCP / 운영 중 프로젝트 | 실제 운영 오류를 디버깅 근거로 연결. | PII·비밀정보가 포함된 이벤트를 최소 범위로 조회. 운영 설정 변경은 별도 승인. |
| [ast-grep](https://github.com/ast-grep/ast-grep) | CLI / structural rules / 구조 변경 선택 | AST 패턴으로 코드 검색·치환·검사. | 프로젝트 parser와 언어 지원을 확인하고 대규모 치환 전 diff/fixture 검증. |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | Evaluation CLI / 모델 교체 검증 | 프롬프트·모델 비교 및 회귀 평가. | 문자열 평가만으로 하네스 도구/권한/행동까지 검증했다고 주장하지 않는다. 외부 모델 비용은 별도 예산. |
| [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | Diagnostic tool / 설정 진단 선택 | MCP 연결·스키마·호출 확인. | 보안 인증서가 아니라 진단 도구이다. 실제 실패/권한 경로는 추가 시험한다. |
| [chezmoi](https://www.chezmoi.io/) | Dotfile manager / 설정 배포 대안 | 여러 머신의 사용자 설정 템플릿을 관리. | 기존 dotfiles/Nix 관리와 소유권을 겹치지 않는다. 인증 파일을 일반 Git에 넣지 않는다. |
| [mise](https://github.com/jdx/mise) | Runtime/task manager / Nix 없는 환경 대안 | 프로젝트 도구 버전·환경·작업 명령 관리. | 기존 Nix 환경 위에 또 하나의 권위로 얹지 않는다. |
| [Nix / flakes](https://nixos.org/manual/nix/stable/command-ref/new-cli/nix3-flake.html) | Environment manager / 기존 Nix 우선 | 개발 도구·환경 입력을 선언적으로 고정. | 기존 flake 및 lock 보존. OS/arch별 빌드와 런타임 접근을 검증한다. 업데이트와 설치는 구분. |
| [uv](https://github.com/astral-sh/uv) | Python tooling / Python 선택 | Python 프로젝트 및 CLI 도구 격리. | 기존 가상환경과 lock을 존중하고 global pip 혼합을 피한다. |
| [Dev Containers CLI](https://github.com/devcontainers/cli) | Container environment / 격리 환경 선택 | 저장소별 재현 가능한 개발 환경 실행. | host mount·Docker socket·credentials에 따라 격리가 약해질 수 있다. 시스템 보안경계와 동일시하지 않는다. |
| [just](https://github.com/casey/just) | Task runner / 기존 runner 없을 때 | build/check/test/bench 등의 공통 작업 진입점. | Makefile·기존 scripts가 있으면 그대로 사용한다. 명령을 두 군데 관리하지 않는다. |
| [Lefthook](https://github.com/evilmartians/lefthook) | Git hooks manager / hook 대안 | 커밋 전 검사 등 Git hook 관리. | 기존 pre-commit/Husky 등과 충돌하지 않게 하나만 소유. hook은 원격 권한 통제가 아니다. |

## 보안·언어·테스트

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [Semgrep](https://github.com/semgrep/semgrep) | Static analysis CLI / 보안 선택 | 코드 패턴 및 보안 규칙 검사. | 기존 baseline과 실제 위험을 기준으로 triage. 경고 수만으로 보안 상태를 결론 내리지 않는다. |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Secret scan CLI / 기본 검사 후보 | 변경사항 및 저장소의 비밀정보 노출 검사. | 출력에서 비밀을 재노출하지 않는다. 누출 대응은 단순 삭제/검사 통과와 구분. |
| [Trivy](https://github.com/aquasecurity/trivy) | Security scan CLI / 배포/컨테이너 선택 | 의존성·컨테이너·설정 등 보안 검사. | OSV 등과 검사 범위를 조정. 스캔 성공이 실행경로 보안을 증명하지 않는다. |
| [OSV-Scanner](https://github.com/google/osv-scanner) | Dependency scan CLI / 의존성 선택 | 의존 패키지의 알려진 취약점 확인. | 현재 advisory/lockfile 기준을 기록. 자동 대규모 의존성 갱신은 하지 않는다. |
| [Ruff](https://github.com/astral-sh/ruff) | Python lint / format / Python 선택 | Python lint/format을 일관되게 실행. | 기존 설정과 formatter 우선. 프로젝트 전체의 불필요한 포맷 변경 금지. |
| [Pyright](https://github.com/microsoft/pyright) | Python type checker / Python 선택 | Python 타입 계약 점검. | repo의 기존 타입 검사기를 임의로 대체하지 않는다. 타입 검사는 numerical semantics를 보장하지 않는다. |
| [cargo-nextest](https://github.com/nextest-rs/nextest) | Rust test runner / Rust 선택 | Rust 테스트 실행·격리·운영 개선. | 프로젝트의 cargo test/doctest 요구를 빠뜨리지 않는다. |
| [cargo-deny](https://github.com/EmbarkStudios/cargo-deny) | Rust dependency checker / Rust 선택 | Rust 의존성 advisory·라이선스·출처 정책 검사. | 허용/예외 정책을 근거 없이 넓히지 않는다. |
| [ShellCheck](https://github.com/koalaman/shellcheck) | Shell static checker / Shell 선택 | 셸 스크립트의 오류 후보 점검. | 실제 대상 셸과 POSIX/플랫폼 가정을 맞춘다. |
| [actionlint](https://github.com/rhysd/actionlint) | GitHub Actions linter / CI 선택 | GitHub Actions 워크플로 정적 점검. | 실제 CI 실행과 secret/permission 검토를 대체하지 않는다. |
| [Hyperfine](https://github.com/sharkdp/hyperfine) | Benchmark CLI / 성능 선택 | 명령 단위 성능 baseline과 비교 측정. | GPU 비동기·캐시·워밍업·데이터 차이를 통제. 수치와 실제 제품 목표를 연결한다. |
| [Hypothesis](https://github.com/HypothesisWorks/hypothesis) | Python property tests / Python 의미 검증 | 속성 기반 입력 생성으로 실제 불변식 검증. | shape/existence가 아니라 수치·직렬화·경계 등 의미 있는 속성을 지정. |
| [proptest](https://github.com/proptest-rs/proptest) | Rust property tests / Rust 의미 검증 | Rust 코드의 불변식과 경계 사례 검증. | 고비용 랜덤 반복 수가 아닌 실제 실패와 재현 seed를 관리. |
| [fast-check](https://github.com/dubzzz/fast-check) | JS/TS property tests / JS/TS 의미 검증 | JavaScript/TypeScript 속성 기반 테스트. | 일반 example-based/E2E 테스트를 무조건 대체하지 않는다. |

## 기본 CLI

| 도구 | 형태 / 권장 정책 | 역할 | 주의점 |
|---|---|---|---|
| [ripgrep](https://github.com/BurntSushi/ripgrep) | CLI / 이미 있으면 재사용 | 파일 내용 검색. | ignore 규칙은 보안경계가 아니다. 범위를 제한해 탐색하며 무조건 전체 홈을 검색하지 않는다. |
| [fd](https://github.com/sharkdp/fd) | CLI / 이미 있으면 재사용 | 파일 경로 탐색. | 플랫폼별 명령 이름과 경로를 확인. native 파일 탐색과 불필요하게 중복하지 않는다. |
| [jq](https://github.com/jqlang/jq) | CLI / 이미 있으면 재사용 | 구조화된 JSON 처리. | JSONC/TOML/YAML을 jq로 손상시키지 않는다. 형식에 맞는 파서를 사용. |
| [pre-commit](https://github.com/pre-commit/pre-commit) | Git hooks manager / Lefthook 대안 | 여러 언어의 커밋 전 검사 환경 관리. | 기존 hook manager를 보존. 도구 버전과 실행범위 고정. |

## 구매·인증·네트워크

공개 저장소가 있다는 사실은 모든 기능이 무료이거나 완전 로컬이라는 의미가 아니다. LLM backend, hosted MCP, 디자인 계정, 운영 계정, 클라우드 컴퓨터 서비스의 비용과 데이터 처리는 별도 확인한다. 인증이 없으면 NEEDS_AUTH로 남기고 새로운 유료 계정이나 API 키를 임의로 만들지 않는다.

## 의도적으로 기본 설치하지 않는 항목

Caveman은 기본 활성 compression owner다. Headroom과 RTK의 같은 경로 lossy compression은 기본 설치하지 않는다. Context Mode는 Caveman과 역할이 겹치지 않는 검색/index/recovery 범위에서만 결합한다. Beads는 기존 작업 원장을 교체할 때만 고려한다. browser-use는 별도 에이전트 loop가 필요할 때만 고려한다. Cua와 Unity MCP는 관련 앱 작업에만 사용한다. 코드 스타일은 새 전역 formatter가 아니라 각 프로젝트의 formatter/linter/type-checker 설정을 기준으로 유지한다.
