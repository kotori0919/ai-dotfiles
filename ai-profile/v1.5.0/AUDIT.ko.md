## v1.5.0 대조

2026-12-22. 1.4.1의 미확인 항목 중 이 Linux 호스트에서 확인한 것.

| ID | 상태 | 근거 |
| --- | --- | --- |
| I8 | 확인됨 | Python 3.11.16, 3.12.3, 3.13.12, 3.14.4에서 테스트 60개 통과 |
| I13 | 부분 확인 | pcbnew 9.0.9로 생성한 bad/good 보드에서 `pcb_quality.py`가 issues/ok로 갈렸다. 실제 사용자 보드는 시험하지 않았다 |
| I15 | 부분 | Hermes 세션에서 `HERMES_AGENT`가 설정되어 있음을 관찰했다(이미 신호 목록에 있음). Codex 신호는 관찰하지 못했다 |
| I6 | 확인됨 | 렌더된 core는 15KB 이하로 Codex 한도 32KiB 안 |

## v1.4.1 핸드오프 항목 대조

2026-10-31. 핸드오프(I1–I19)를 이 Mac의 실제 상태와 대조했다. 상태: 해결, 확인됨, 해당 없음, 보류, 미확인.

| ID | 상태 | 근거 |
| --- | --- | --- |
| I1 | 해결 | 설치된 hardware-verification-plan의 `SKILL.md`가 키트 `.skill`과 바이트 동일. 다운그레이드 없음. 사용자 저장소(v9, 2026-10-25)와는 키트 정책 문구 53줄 차이이며 `proposals/`에 기록 |
| I2 | 해당 없음 | 설치된 Impeccable 4.8.0, 키트와 동일해 UNCHANGED |
| I3 | 부분 확인 | 설치된 코드 기준 Qwen Code(`~/.agents/skills` 사용자 경로)와 Command Code(`~/.agents/skills`)가 읽는다. Gemini CLI 0.41.2와 opencode는 설치 코드에서 확인하지 못했다. Kiro, Copilot, OpenClaw, Continuum은 CLI가 PATH에 없어 확인하지 못했다. 이 노출을 허용할지는 사용자 결정 |
| I4 | 미확인 | OMP에서 같은 스킬이 두 번 보이는지 확인하지 못했다 |
| I5 | VALIDATION.ko.md | B19를 OMP에서 한 번 실행 |
| I6 | 해결 | 렌더된 core 13.6KB, 설치된 지침 파일 13.7–14.4KB로 Codex 한도 32KiB 안. Hermes 시작 배너는 provider 미설정으로 확인하지 못했다 |
| I7 | 해결(지침) | `korean-typography.md`. 선호 서체는 사용자 결정 대기. dotfiles에서 폰트 설정을 찾지 못했다 |
| I8 | 해결(문서) | 문구와 INSTALL 단계. 이 Mac의 `python3`는 3.15.1이고 3.11.15, 3.13.1에서도 테스트 57개 통과. 핸드오프의 3.11.14와 3.9는 실행하지 못했다 |
| I9 | 해결 | rgb·hsl·oklch 지원과 알려진 답 테스트 |
| I10 | 보류 | 사용자 프로젝트의 실제 메시지 파일이 필요해 오탐·누락을 세지 못했다 |
| I11 | 부분 | creative 모듈에 한 줄 추가. B18 관찰은 VALIDATION.ko.md |
| I12 | 확인됨 | 업스트림 `.omp` 변형은 frontmatter에 `allowed-tools`가 있고 본문 두 줄이 다르다. OMP는 설치된 `.agents` 변형을 정상 인식하므로 유지 |
| I13 | 미확인 | 이 컴퓨터에서 `.kicad_pcb` 파일을 찾지 못했다 |
| I14 | 해결 | `proposals/hardware-verification-plan-crossref.ko.md`, 적용하지 않음 |
| I15 | 부분 | OMP `OMPCODE`, `PI_SESSION_ID` 반영. Codex·Hermes 신호는 관찰하지 못함 |
| I16 | 해결 | design-concept 5단계 문구 |
| I17 | 해결 | README의 설치 기록 위치 절 |
| I18 | 기록 | Windows 미시험 |
| I19 | 기록 | B17·B20은 1.3.0 시기 Claude Code로, B18·B19는 1.4.0 설치본 OMP로 한 번씩 실행했다. B22는 정의만 |

---

# 요구사항 대조

## v1.3.0 추가 대조

| 요청 | 반영 위치 | 판단 |
| --- | --- | --- |
| 바이브코딩 디자인 글 반영 | creative, design-concept, concept-checklist, B20 | 분위기 형용사, 이름으로 지정한 색·글꼴, 실제 문구, 칸 단위 수정, 무엇·어디·건드리지 말 것, 빈 화면과 로그인 전후 상태, 버전 책갈피(커밋)를 반영했다. Lovable 전용 기능(질문 카드, 프로젝트 지식)은 DESIGN.md와 decisions.md로 대응했다 |
| 여러 디자인 스킬 포함 | skills/, THIRD_PARTY_NOTICES.md, manifest | 재배포가 허용되고 역할이 겹치지 않는 셋을 골랐다. 자기 스타일을 강제하거나 라이선스가 확인되지 않는 스킬은 제외했다. design-concept가 단계별로 어떤 스킬을 쓸지 정한다 |
| Ponytail 상시 적용 | CORE, design-concept, B19 | 상시 적용은 유지하되 범위를 정했다. 업스트림 Ponytail의 날짜 선택기 예(네이티브 입력으로 대체)가 승인된 디자인을 깨는 경우를 막는다. 별도로 설치된 Ponytail 스킬에도 이 범위가 적용된다고 명시했다 |
| 에이전트 전달과 스크립트 비교 | README 비교 표, install.py, INSTALL.md | 기계적 적용은 스크립트, 판단과 새 세션 확인은 에이전트로 나눴다. 스크립트를 기본 경로로 정했다 |
| 하드웨어 설계 방법론 | hardware-design-loop, engineering, CORE 표, B21 | 두 출처와 PCBWorld, FEA 되먹임 CAD 논문, KiCad DRC JSON 스키마를 근거로 했다. 검증 계획은 기존 hardware-verification-plan의 몫으로 두고 수정하지 않았다 |


## v1.2.2 추가 대조

2026-10-31, Asia/Seoul. 대상은 v1.2.1 전체와 이번 대화의 세 요청이다: 프론트엔드 방법론 반영, 개발 전 컨셉 컴포넌트 승인 후 팔레트·DESIGN.md 구성, 하네스에 전달하면 전역 적용.

| 요청 | 반영 위치 | 판단 |
| --- | --- | --- |
| 지시문·주석 말투가 UI 문구로 새는 문제 | CORE Product UI 문단 한 문장, creative 렌더 검토, design-concept의 copy_check.py, B17 | 상시 core에는 한 문장만 추가했다. 패턴 목록은 스킬 스크립트에 두었다 |
| 시각 슬롭 기본값 | creative Establish 절 한 항목 | v1.2의 "스타일 금지 목록으로 다루지 않는다" 원칙을 유지했다. 흔한 기본값 조합은 금지가 아닌 미결정 신호로 표현했다 |
| 컨셉 컴포넌트 → 승인 → 토큰·DESIGN.md | CORE Intent 한 문장, creative 새 절, design-concept 스킬, B18 | 승인 후 추출 대신 임시 토큰 위에서 컨셉을 만들게 하여 원본이 둘로 갈라지지 않게 했다. 시안 수는 상황에 따라 1~3개로 두어 고정 시안 수 금지 원칙과 맞췄다 |
| 기존 컴포넌트·토큰 재사용, 기계 검사 | engineering Design 절 두 항목, 스킬 references/project-guardrails.md | 프로젝트 린트·훅·CI는 프로젝트 승인 사항으로 남기고 자동 설치하지 않는다 |
| 하네스에 전달하면 전역 적용 | INSTALL.md, profile.py install/uninstall, README 첫 줄 | 전달 행위가 승인하는 범위를 패키지 복사, 전역 지침 관리 블록 하나, 번들 스킬 설치로 한정했다. 결정이 갈리는 경우(override, 이름 있는 프로필, 옛 프로파일)는 아무것도 쓰지 않고 멈춘다 |
| hardware-verification-plan 설치 | manifest auto_install | v1.2.1에서는 요청 시에만 설치했다. 이번 전역 적용 요청을 반영해 기본 설치로 바꾸고 --skip-skill로 뺄 수 있게 했다 |

# v1.2.1 요구사항 대조

2026-10-31, Asia/Seoul. 대상은 사용자가 첨부한 v1.2.0의 CORE, README, manifest, 다섯 모듈, BOOTSTRAP, 네 어댑터, 적용 도구·테스트·사례 및 포함 .skill이다. 현재 Codex 적용본과 이번 대화의 명시적 교정도 대조했다. 원래 12개 답변·이전 활동 원문·과거 실험 전체를 다시 읽었다는 뜻은 아니다. 문서에 요구가 존재하는 것, 네이티브 입력으로 로드되는 것, 실제 행동 준수, 사용자 수용은 구분한다.

## 발견과 수정

| 항목 | v1.2.0의 상태·근거 | v1.2.1 조치 |
| --- | --- | --- |
| 제품 UI 문구 | CORE의 의도 보존과 creative의 자연스러운 카피만으로는 인증 사양을 상시 설명문·공용기기 경고로 만드는 행동을 막기에 모호했음. 실제 인증 화면 사례는 v1.2를 읽은 채팅에서 발생 | core에 상투적 안내·저장 방식 설명·중복 도움말 생략과 필요한 라벨·선택·오류·실제 위험 문구 유지 명시. creative의 실제 렌더 검토와 연결 |
| 모듈 읽기 | CORE의 “read when needed”, README의 AI 선택 안내는 의미 있는 관련 작업에서도 읽기를 건너뛸 여지 | 관련 도메인에서는 초안·구현 전에 필요한 절을 실제로 읽음. 겹치는 모듈 조합, 좁은 작업의 제한적 읽기, 접근 불가의 정직한 보고 유지 |
| 실행 경로·인계 | engineering과 planning에는 이미 있었으므로 전면 누락은 아님. 상시 core의 보존 정보는 더 추상적 | core에 비목표·불변식·실제 실행 경로와 기존 인계 기록의 revision/dirty 상태·승인·근거·다음 행동을 구체화 |
| 도구 입력·압축 | 원문 회수와 선택 읽기는 있었으나 도구 타입 확인·범위 필터링까지 명시하지 않음 | core에 타입/스키마 확인 후 필요한 필드·파일·범위만 조회하고 원문 회수 경로 및 배치 실패를 보존하도록 구체화 |
| 네이티브·개인 자료 경계 | 권한과 조회 범위는 있었으며 어댑터에는 native 경계가 있었음 | core에 실제 파일·프로세스·네트워크·자격증명 경계와 새 목적지 전송, 타 호스트 경로의 비상속을 명확히 함. 새 일반 승인 절차나 UI 경고를 만들지 않음 |
| 의존성 재사용 | 기존 VALIDATION은 CSV 파서의 131,072자 기본 제한으로 동작 보존이 깨진 사례를 기록했지만 선택 지침에는 구체 경계가 약했음 | engineering에 canonical dependency의 기본값·지원 입력 한도 확인 추가. B01의 경계 관찰 조건 보완 |
| manifest 승인 범위 | CORE의 external effects에 해당하는 포괄 항목이 결정 목록에 없음 | 승인 목록에 external_effects를 맞춤. 권한을 새로 확대하지 않음 |
| 스킬의 원격 동기화 | SKILL 1단계는 clean이면 pull, dirty면 fetch 강제 | 로컬 root/HEAD/dirty/worktree를 먼저 읽고 현재 권한·저장소 정책 안에서만 원격 동기화 |
| 스킬의 Git 격리 | SKILL 1단계·운영 규칙·runbook은 동시 세션에 worktree/branch를 무조건 생성하고 금지 시 일괄 중단 | 실제 입력·쓰기 충돌을 막는 허용된 방법 선택. snapshot·읽기 전용·파일 소유권 등으로 가능한 독립 작업 계속. 저장소 topology를 우회하지 않음 |
| 스킬의 일반 push | SKILL 8단계와 runbook은 이미 허용된 일반 push에도 명시 승인을 다시 요구 | core의 범위별 권한을 따름. PR·merge·배포·원격 삭제와 배포 유발 push는 별도 효과로 유지 |
| 스킬의 수정 권한 | SKILL 7.3은 파라미터를 포괄적 에이전트 권한으로, 구조 승인을 인터페이스/BOM/외관 중심으로 표현 | 이미 승인된 설계 범위로 한정. 고정 선택·기준 및 책임·경계·의존성 변경 권한 명시 |
| 스킬의 고정 시도 할당량 | SKILL 7.1/7.10, runbook, template과 hvp_fixloop.py의 기본 3회가 core/B04의 비고정 원칙과 충돌 | 문서와 도구의 기본 상한 제거. 명시한 양의 --budget N과 기존 숫자 원장의 제약은 유지. 실제 반복·진동·원인 이력 신호는 유지하고 전체 과제 종료와 구분 |
| 스킬의 근거 재사용 | SKILL의 “이전 실행은 증거 아님”과 같은 파일 6단계의 동일 입력·검사기 기록 재사용이 충돌 | 현재 후보·입력·검사기에 대한 적용 가능성이 확인된 이전 증거는 재사용. 확인 안 된 과거 PASS·요약을 현재 근거로 승격하지 않음 |
| 스킬의 과도한 절차·상태 | 모든 모드의 scope/잠금·전체 selftest·HTML, 고정 역할 및 특정 상태 스키마가 좁은 작업에도 강제될 수 있음 | 실제 질문에 필요한 절·검사·전달물만 선택하고 기존 기록/상태 스키마 재사용. 논리적 역할과 고정 인원 구분. 필요한 known-answer 검증은 유지 |
| selftest 프로세스 경계 | 포함 스킬 selftest가 전역 `pkill -f`로 이름이 같은 다른 프로세스를 종료할 수 있음 | 새 세션으로 만든 자기 process group만 종료. 별도 이름 일치 sentinel이 살아남는 실행으로 확인 |
| 배포 스킬 추적 | 원본 ZIP의 .skill은 CONTENTS.sha256 17파일에 없었고 helper는 unlisted로 거부 | 선택 skill을 skills/ 아래 배포하고 manifest·체크섬에 포함. 누락·변조 거부 테스트 추가. 메타데이터·바이트코드 캐시 제외 |
| 로딩 확인 범위 | 기존 문서는 파일 적용/행동 구분을 이미 명시. Codex adapter에는 당시 입력 dump 미확인 기록 | 현 로컬 CLI에서 확인한 debug prompt-input을 조건부 방법으로 추가. 다른 버전 지원과 행동 준수를 추정하지 않음 |
| 검증 문서의 시점 | v1.2.0 문서는 이전 실험과 환경 미변경을 기록 | 새 VALIDATION은 이번 직접 검증만 보고하고 이전 실험은 역사적 출처로 구분. 체크섬·파일 테스트·로딩을 행동 통과로 합산하지 않음 |

## 원문 요구별 보존 대조

아래는 문서의 요구 군별 대조다. “유지”는 해당 요구가 v1.2.1 본문에 남아 있다는 뜻이며 실제 모든 작업에서 준수된다는 판정이 아니다.

| 요구 군·원문 출처 | 반영 위치 | 판정 |
| --- | --- | --- |
| 상위 권한·최신 사용자 선택·검색 자료의 비권한성 / CORE 첫 문단 | CORE 첫 문단, Context and evidence | 유지 |
| 목표·현재 결정·상태 복원, 불필요한 재질문 금지 / CORE Deliver | CORE Deliver | 유지·실행 경로 구체화 |
| 유용한 slice·산출물 중심 진척·작업량 비등가 / CORE Deliver, README 완료·진척 | CORE Deliver, research/planning | 유지 |
| Ponytail 상시 원칙·작은 diff보다 실제 불변식 / CORE Deliver, engineering Design | CORE Deliver, engineering | 유지·명료화 |
| 승인 범위 구현·검증·commit·일반 push / CORE Authorization, manifest decisions | CORE Authorization, manifest, 스킬 정합화 | 유지·충돌 수정 |
| 요구·책임·인터페이스·BOM·시각 방향·외부효과 변경 권한 / CORE Authorization | CORE Authorization, manifest, SKILL 7.3 | 유지·충돌 수정 |
| 구체안 먼저 준비·이미 승인된 단계 재질문 금지·의존 작업만 대기 / CORE Authorization | CORE Authorization, planning | 유지 |
| 참고 목적·고정 특성·좁은 수정·사용자 수용 / CORE Intent, creative | CORE Intent, creative | 유지 |
| 의미 있는 초기 실물/화면/상호작용·고정 시안 수 금지 / CORE Intent | CORE Intent, creative Early result | 유지 |
| AI SLOP의 내용·장식·문구·코드·형식주의 교정 / README 행동, creative | CORE Intent, creative | 상시 구체화 |
| 프로젝트·관련 Vault 기본, 타 개인 자료는 허용 범위 / CORE Context, research/planning | CORE Context, research/planning | 유지 |
| 사실·가설·보고·측정·시뮬레이션·반증 구분 / CORE Context, research | 동일 섹션 | 유지 |
| 한국어·정확한 식별자·불필요한 댓글/장식 금지 / CORE Explanation | 동일 섹션 | 유지 |
| 파일/심볼·입출력·상태·흐름·이유·실패 조건 지식 전달 / CORE Explanation, learning | 동일 섹션, learning | 유지 |
| 정의·가정·양화·단계별 전개·실제 계산/반례·선택적 이해 확인 / learning 전체 | learning 전체 | 유지 |
| Caveman 사용 가능·검증 조건, lite 정책명, 정확한 원문 회수 / CORE Context cost, manifest tools | 동일 섹션, manifest | 유지 |
| 중복 압축 금지·학습 깊이 보존·도구 자동 설치 금지 / CORE, README tools | CORE, README, manifest | 유지 |
| 역할·인원·승인 모델 경로 선택·주체의 통합 책임 / CORE Context cost | 동일 섹션, 스킬 운영 규칙 | 유지·충돌 수정 |
| 새 구별 증거 없는 반복 변경·영향 범위 재검증·비용 실측 / CORE Context cost | 동일 섹션, 스킬 루프 | 유지·충돌 수정 |
| repo 정본·dirty·topology·분기/격리 남발 금지 / engineering Integrate | engineering, 스킬 | 유지·충돌 수정 |
| 진단 가설·정확한 오류·검사기 자체 확인·경로 원인 수정 / engineering Diagnose | engineering 동일 섹션 | 유지 |
| canonical 실행·경계·실제 통합·관련 테스트와 미검증 범위 / engineering Evidence | engineering 동일 섹션 | 유지 |
| 수치/ML forward/backward·gradient·optimizer·ablation / engineering Numerical | 동일 섹션 | 유지 |
| 성능 baseline·리소스·통제 비교·품질·변동/환경 / engineering Numerical | 동일 섹션 | 유지 |
| 물리 타당성·조립·의도 동작·가상/실측 구분·필요한 방법 / engineering Physical, .skill | engineering, SKILL | 유지·과잉 절차 축소 |
| 질문/모집단/분모/기간·1차 출처·현재 버전·중복 증거 / research 전반 | research 전체 | 유지 |
| 누락/편향/불확실성·인과와 상관·정확한 출처·범위 한계 / research 전반 | research 전체 | 유지 |
| Task/Calendar/Journal/지식 기록의 역할·단일 정본 / planning Canonical | planning 동일 섹션 | 유지 |
| 시간대·현실 용량·일정 승인/서비스 영수증·작업 재조정 / planning 전반 | planning 전체 | 유지 |
| 사용자 직접 확인·취소/지연 구분·중복 성과/추정 성격 금지 / research/planning | research/planning | 유지 |
| 목표·승인·실패 이력·근거·다음 행동의 인계 / engineering/planning | CORE 끝문단, engineering/planning | 유지·상시 구체화 |
| 단일 core·모듈 절대 경로·네 환경별 활성 파일 조사 / README, adapters, BOOTSTRAP | 동일 파일 | 유지; Codex 방법 보완 |
| plan 해시·stale-state 거부·사용자 내용/모드·receipt 복구 / profile.py, tests | profile.py, tests | 유지·번들/업그레이드 회귀 확장 |
| 새 설치·권한·hook·MCP 자동 변경 금지 / README, manifest, adapters | 동일 파일 | 유지; 승인된 스킬만 별도 |
| 생성/적용/로딩/행동/수용/비용 구분 / CORE, README, VALIDATION | CORE, README, VALIDATION | 유지·이번 결과로 갱신 |

## 범위와 남은 한계

- 주 검토자와 별도 읽기 전용 검토자가 원본 요구와 스킬 충돌을 직접 읽었다. 의견 일치는 증거로 간주하지 않았으며, 주 검토자가 관련 문단·코드·실행 결과를 재확인했다.
- 단순히 단어가 들어 있다는 정적 검사로 행동 준수를 통과 처리하지 않는다. B01–B16은 후속 작업에서 필요한 사례만 선택할 합성 수용 조건이며 전부 실행한 벤치마크가 아니다.
- 기존 연구·학습·계획 모듈은 원문의 요구를 보존했고 불필요하게 재작성하지 않았다. 오래된 출처를 최신 설치본에서 재검증했다고 주장하지 않는다.
- 이 감사는 모든 미래 모델의 준수, 원래 12답변과의 완전 일치, 다른 컴퓨터·하네스·실물에서의 성공을 보장하지 않는다. 이번 수정의 실제 검증은 VALIDATION.ko.md에 한정한다.
