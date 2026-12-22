# v1.5.0 변경 내역

2026-12-22. 기준: v1.4.1 배포물과 이 Linux 호스트(Ubuntu 26.04.1, Hermes 기본 프로필)에 실제로 설치되어 쓰이던 정본·스킬. 1.4.1 이후 작업 중 Hermes 설치본에만 쌓인 개정을 패키지로 되돌리고, 이 호스트에서 드러난 설치기 결함을 고쳤다.

- **core:** `~/.ai-profile-kit/1.4.1`에서 로컬로 고쳐 쓰던 설명 정책 한 단락(대표 입력을 진입점부터 실패 경로까지 추적, 결정의 대안·반론·재검토 조건, C4·간단한 결정 기록은 필요할 때만, 승인 인터뷰·퀴즈 금지)을 정본에 넣었다. 이 단락은 1.4.1 릴리스에는 없었고 Hermes SOUL.md에만 렌더되어 있었다.
- **modules/learning.md:** 같은 로컬 개정의 "Keep consequential decisions inspectable" 절을 정본에 넣었다.
- **design-concept:** Hermes 설치본 동기화. 정확한 재현의 기준 프레임 확인, 승인된 분위기를 유지하는 de-AI 패스, 실행 중인 앱 안의 컨셉 갤러리, Hallmark 라우팅, iPadOS 네이티브 UI, 앱에 넣는 인증 화면, 손글씨 한글과 수식 조판. 참조 4개와 `scripts/capture-gallery.mjs` 추가.
- **hardware-design-loop:** Hermes 설치본 동기화. PCB 의도 게이트(`pcb_quality.py`, `gate.py`, `make_fixtures.py`, `templates/design-spec.json`)와 KiCad 파이썬 ABI 확인 절차, 리뷰·제조·BOM 체크리스트, KiCad 작업대 소유권, 스캔 맞춤 출력 부품, SolidCraft CLI 조립 편집, 선삭·스플라인 축, 출력 부품 FEA, 배터리 팩 선택. `scripts/solidcraft_interference_diff.py` 추가.
- **hardware-verification-plan:** Hermes 설치본으로 `.skill`을 다시 만들었다. 도메인별 자동화 한계와 증거 게이트(칩·FPGA·PCB·로봇·기구 CAD), AI CAD 세션 E2E 감사 모드, 헤드리스 FreeCAD 참조와 `freecad_env_probe.py`, 형상 커버리지·낡은 증거 함정.
- **webapp-testing(로컬 추가):** 기기 매트릭스와 터치 상태 절, `scripts/audit_viewport.js`. 나머지 업스트림 파일은 그대로다.
- **impeccable Hermes 변형(로컬 추가):** "De-slopping a shipped interface" 절과 `reference/deslop-existing-ui.md`. 다른 변형은 그대로다.
- **profile.py:** engineering-profile 1.1.0 설치기가 남긴 `<!-- BEGIN engineering-profile -->`, `<!-- Managed by engineering-profile/... -->` 표식을 옛 프로필로 인식한다. 1.4.1은 `#` 제목만 찾아서 이 호스트의 `~/.claude/CLAUDE.md`(1.1.0 블록)에 새 core를 겹쳐 넣으려 했다(`--dry-run`에서 `WILL_WRITE_MANAGED_BLOCK`). 이제 `NEEDS_DECISION`으로 멈추고, 같은 하네스의 다른 지침 파일(OMP `APPEND_SYSTEM.md` 등)에 옛 블록이 있으면 `other_files_with_core_blocks`로 알린다.
- 테스트 57개에서 60개로 늘었다: 옛 주석 표식, Hermes 감지 신호(`HERMES_AGENT`, 이 호스트에서 관찰), 프로필 소유 스킬이 SKILL.md에 적은 참조·스크립트·템플릿 파일의 실재.
- 변경하지 않은 것: 어느 하네스의 지침 파일·스킬·MCP·hook·모델 설정. 1.5.0은 설치하지 않았다. 이 호스트에서만 쓰는 다른 Hermes 스킬(hallmark, pcb-quality-gate, hardware-agent-methodology, local-browser-evidence 등)은 번들하지 않았다.

---

# v1.4.1 변경 내역

기준: v1.4.0과 클라우드 세션이 남긴 핸드오프(I1–I19). 핸드오프는 v1.3.0 기준이라 이미 해결됐거나 이 Mac에서 확인한 항목은 그대로 표시하고, 코드·문서로 고칠 수 있는 항목을 반영했다.

- 한글 타이포그래피 지침 `skills/design-concept/references/korean-typography.md` 추가(I7). 한글 글리프가 있는 서체 스택, 후보 서체 4종(Pretendard, SUIT, Noto Sans KR, IBM Plex Sans KR)의 출처·라이선스·굵기, 로딩 비용, `word-break: keep-all`, 행간, 강조, `tabular-nums`. 각 문장에 출처 태그(klreq, MDN, 서체 저장소, 작업 기본값)를 붙였다. 기본 선호 서체는 정하지 않았다.
- 체크리스트, DESIGN.md 템플릿, creative 모듈에 한글 서체 항목을 연결하고 평가 사례 B22를 추가했다.
- `contrast.py`가 `rgb()`, `hsl()`, `oklch()`를 읽는다(I9). 알파는 합성하지 않는다. selftest 10개, 단위 테스트 추가.
- `--target auto`의 OMP 신호에 이 Mac의 OMP에서 관찰한 `OMPCODE`, `PI_SESSION_ID`를 추가했다(I15). Codex와 Hermes는 관찰하지 못해 그대로다.
- 최소 Python 문구를 3.9 이상으로 고치고 INSTALL.md에 사용할 Python 확인 단계를 넣었다(I8).
- design-concept 5단계에 Playwright가 없을 때의 확인 경로를 명시했다(I16). creative 모듈에 프론트엔드 작업은 design-concept를 먼저 읽는다는 문장을 넣었다(I11).
- README에 설치 기록 위치를 안내했다(I17). `proposals/`에 hardware-verification-plan 상호 참조 제안을 두었다(I14, 적용하지 않음).
- 테스트 47개에서 57개로 늘었다.
- 변경하지 않은 것: hook, 모델·권한 설정, 프로젝트 파일, 사용자 저장소(`~/programming/hardware-verification-plan`), 관리 블록 밖의 지침.

---

# v1.4.0 변경 내역

- `scripts/externals.py` 추가: manifest `externals`의 MCP 서버와 CLI를 한 하네스(현재 OMP만 구현·검증)에 설치한다. 정확한 버전 고정이 없는 항목은 거부하고, 이미 있는 항목은 덮어쓰지 않으며, 영수증과 `uninstall`을 제공한다.
- 번들 스킬 5종 추가(OMP 전용, `only_targets`): `caveman`, `caveman-commit`, `caveman-review`, `caveman-help`(JuliusBrussee/caveman `9b68f7e`, Apache-2.0), `styleseed`(bitjaru/styleseed `ce66f1d`, MIT). 수정 없음, LICENSE만 추가.
- `profile.py`: `bundled_auto_skills`가 대상 하네스를 받아 `only_targets`를 적용한다. `verify`가 `scripts/externals.py`를 필수 파일로 본다. 버전 1.4.0.
- core: 경로마다 담당 하나(Caveman, context-mode, headroom CLI, 게이트웨이는 승인 후)를 한 문장으로 추가했다.
- `design-concept`: `styleseed`와 `design-taste-frontend` 선택지를 라우팅 표에 추가했다.
- manifest: `externals` 추가, `tools`에 playwright-mcp(OMP에서는 미설치로 기록), headroom, omniroute, taste-skill, styleseed, graphify 기록. OmniRoute는 설치하지 않는 것으로 기록했다.
- 테스트: 임시 경로를 `resolve()`해 macOS 기본 `TMPDIR`에서도 통과한다(1.3.0은 기본 `TMPDIR`에서 35개 실패). 47개.
- 변경하지 않은 것: hook, 모델·권한 설정, 프로젝트 파일, 관리 블록 밖의 지침.

---

# v1.3.0 변경 내역

2026-10-31. 기준: v1.2.2와 이번 대화의 요청(바이브코딩 디자인 글 반영, 여러 디자인 스킬 포함, Ponytail 상시 적용 문제, 적용 방식 비교, 하드웨어 설계 방법론).

- CORE: Ponytail을 코드·의존성·구조·절차에 한정하고, 승인된 시각 방향·상태·모션·접근성·요청한 컨셉 시안·하드웨어 여유값·넷 역할·검증 근거는 결과의 일부로 명시했다. 디자인 안의 재사용 순서(기존 컴포넌트·토큰 → 방향에 맞게 스타일한 네이티브 요소 → 새 코드)를 넣었다. hardware-design-loop 참조 행을 추가했다.
- creative: 수정 요청을 무엇·어디·건드리지 말 것으로 읽기, 분위기 형용사와 형태어 브리프, 칸 단위 구축과 승인 상태 커밋, 빈·로딩·오류·로그인 전후 상태를 추가했다.
- engineering: 하드웨어 설계 루프와 검증 계획 스킬의 역할 구분을 추가했다.
- design-concept: 번들 디자인 스킬 라우팅 표, Impeccable 엔진 다운로드 승인 규칙, 바이브코딩 절차, Ponytail 범위, DESIGN.md 공식 형식 템플릿과 별도 decisions.md를 반영했다.
- 새 스킬 hardware-design-loop: 코드·엔진 기반 표현, 부품 카드, 단계별 결정론적 검사와 위치 정보가 있는 되먹임, 결합 지표, 자동화 실행 확인, 기계 설계의 청사진·해석 되먹임, 사람의 수정에서 기법 목록 만들기, 확신 미달 시 이관. pcb_net_diff.py(넷별 길이·비아·층, 전후 비교, 넷 역할 폭, DRC·미연결 결합 경고)와 부품 카드·기법 목록 템플릿.
- 번들 외부 스킬: Anthropic frontend-design, Anthropic webapp-testing, Impeccable 4.8.0(Codex·OMP, Claude Code, Hermes 변형). 모두 Apache-2.0, 수정 없음, THIRD_PARTY_NOTICES.md에 커밋 기록. ui-ux-pro-max, taste-skill, Vercel 가이드라인 스킬, theme-factory, Ponytail 스킬은 이유를 적고 제외했다.
- 적용: install.py(감지된 하네스 전부), `--target all`, 하네스별 스킬 변형 선택, shebang 파일 실행 비트 복원. 에이전트 경로는 같은 스크립트를 실행하는 절차로 줄였다. 테스트 32개에서 37개로 늘었다.
- evals: B19(Ponytail과 승인된 디자인), B20(무엇·어디·건드리지 말 것), B21(PCB 결합 지표) 추가. 정의일 뿐 실행 결과가 아니다.

범위: 네 하네스의 실제 설치본에서는 실행하지 않았다. 외부 스킬의 스크립트는 정적으로만 검토했다.

# v1.2.2 변경 내역

2026-10-31. 기준: v1.2.1과 이번 대화의 요청.

- CORE: 제품 UI 문구 규칙에 수사적 부정·대조, 기술 스택 설명, 설계 의도 문장, 프롬프트 금지 지시의 문구화를 추가했다. 새 프론트엔드 시각 방향은 임시 토큰 위의 컨셉 컴포넌트로 승인받고 토큰과 DESIGN.md를 고정한 뒤 화면을 만든다는 한 문장과 design-concept 스킬 참조 행을 추가했다.
- creative: 방향이 없을 때 습관적 기본값을 쓰지 않고 구체 방향을 제안하는 항목, "Frontend concept before screens" 절, 렌더된 문구 점검 항목을 추가했다.
- engineering: 새 UI 전 기존 컴포넌트 조회와 토큰 사용, 프로젝트 기계 검사 존중과 추가 시 제안 절차를 추가했다.
- 새 스킬 design-concept(디렉터리 형태): 절차, 컨셉 체크리스트, 프로젝트 가드레일 제안 양식, DESIGN.md·토큰 템플릿, copy_check.py와 contrast.py(표준 라이브러리, 자체 테스트 포함).
- 적용 도구: install(하네스별 전역 지침·스킬 위치 결정, 고정 위치 복사, 관리 블록 적용, 스킬 설치·백업, 설치 receipt)과 uninstall을 추가했다. 테스트 18개에 설치 테스트 14개를 더해 32개다.
- INSTALL.md: 하네스 에이전트가 패키지를 받았을 때 따르는 절차와 허용 범위.
- manifest: 1.2.2, 새 결정 항목(frontend_concept, frontend_reuse, installation), Storybook MCP 후보, 두 스킬 auto_install, 스킬 위치 확인 출처.
- evals: B17(문구 누출), B18(컨셉 먼저) 추가. 정의일 뿐 실행 결과가 아니다.

범위: 네 하네스의 실제 설치본에서는 실행하지 않았다. 임시 홈에서 파일 동작만 확인했다. 실제 로딩 확인은 각 하네스의 새 세션에서 한다.

# v1.2.1 변경 내역

2026-10-31. 기준: 사용자가 첨부한 AI Profile Kit v1.2.0과 이번 대화에서 확인한 선호.

- CORE: 제품 UI에 기능 사양·보안 저장·공용기기 경고·중복 도움말을 상투적으로 넣지 않도록 하고, 실제 행동/선택/오류/구체 위험에 필요한 문구는 보존한다. 의미 있는 관련 작업 전 모듈의 해당 절 읽기를 명확히 한다. 실행 경로·보안 경계·입력 분량·인계를 구체화한다.
- modules: engineering에 실제 repo 상태와 의존성 기본 한도 확인, creative에 제품 카피 검토를 보완한다. 연구·학습·계획 본문은 유지한다.
- bundled skill: core와 충돌하던 pull·push 재승인·무조건 worktree·파라미터 권한·과거 증거 배제·과잉 절차를 조정한다. 기본 3회 할당량을 없애고 실제 지정 상한은 보존한다. selftest 정리는 자기 프로세스 그룹에 한정한다. 물리 오라클 계산식은 바꾸지 않는다.
- package: .skill을 선택 배포물로 manifest와 체크섬에 등록하고 누락·변조 거부 및 이전 core 업그레이드/복구 회귀를 추가한다. macOS·Python 캐시를 배제한다. 정책 보완을 core에 통합하여 로컬 UI 보완 사본이 필요 없어진다.
- docs/evals: AUDIT의 요구별 대조와 새 검증 범위를 제공한다. Codex 입력 렌더링 확인을 추가하고 합성 사례를 10개에서 16개로 보완한다. 사례 정의를 실행 통과로 취급하지 않는다.

유지한 핵심 계약: 승인 범위 안에서 자율 실행, 변경된 요구/책임/외부효과의 범위별 승인, 사용자 의도와 수용, 명료한 설명·학습 깊이, 선택 로딩, Ponytail 단순화, 검증된 Caveman lite 정책, 근거와 비용 측정의 정직성. 새 플러그인·압축기·모델 경로·물리 실행을 자동 활성화하지 않는다.

범위: 이 배포물과 요청한 로컬 Codex 적용. 다른 하네스의 현재 명령·문서·설치본은 재검증하거나 변경하지 않았다. 과거 v1.2.0 실험을 v1.2.1의 행동 결과로 옮기지 않는다.
