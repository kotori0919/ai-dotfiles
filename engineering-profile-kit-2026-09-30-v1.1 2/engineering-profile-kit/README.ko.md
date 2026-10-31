# Engineering Profile Kit

기준일: 2026-09-27

모델과 하네스를 고정하는 대신, 엔지니어링 계약·프로젝트 상태·검증·권한을 고정하는 OMP/Codex 중심 구성안이다. 기존 10개 도구를 검토하고 추가 50개를 후보로 정리했다. 도구의 수를 늘리는 설치 묶음이 아니라, 필요한 능력을 한 원본에서 선택·배포·검증하는 설계이다.

## 바로 사용할 파일

| 파일 | 용도 |
|---|---|
| BOOTSTRAP_PROMPT.ko.md | 대상 머신의 OMP/Codex에 전달할 전체 설치 작업 프롬프트. core가 내장되어 있음 |
| CORE_SYSTEM_PROMPT.md | 모델/하네스 이름에 독립적인 짧은 상시 엔지니어링 계약 |
| CATALOG.ko.md | 기존 10개 + 추가 50개, 역할·형태·권장 활성 범위·주의점·공식 출처 |
| ADAPTERS.ko.md | OMP/Codex의 실제 지침·스킬·플러그인·훅 차이와 확인 절차 |
| skills/ | 원문 핵심 절차를 보존한 10개 선택 로드 스킬 |
| EVALS.ko.md | 설정/런타임 시험과 실제 모델 행동 회귀 시험 명세 |
| MIGRATION_MAP.ko.md | 원문 각 섹션의 새 위치와 명시적 변경점 |
| manifest.template.json | 제안 프로필·상호 배타성·상태 모델. native 하네스 설정이나 lockfile이 아님 |
| tool-catalog.json | 조사 후보의 기계 판독 목록. 모든 버전은 의도적으로 미해상 |
| templates/ | 기존 문서가 없을 때만 쓰는 프로젝트 계약 및 HANDOFF 틀 |
| reference/agents.original.md | 원문을 바이트 동일하게 보존한 참고 파일. 상시 로드하지 않음 |
| SOURCES.md | 공식 문서·저장소 출처 |
| PROVENANCE.json / CONTENTS.sha256 | 파일 구성 및 무결성 기록. 제3자 서명이나 보안 인증은 아님 |

파일을 대상 머신에 풀고 BOOTSTRAP_PROMPT.ko.md 전체를 새 설치 작업으로 전달한다. 다른 파일도 읽을 수 있게 같은 폴더를 제공하는 편이 원문 이관과 검증에 유리하다. 이 프롬프트를 영구 system prompt에 통째로 넣지 않는다. 상시는 CORE_SYSTEM_PROMPT.md이며 설치 프롬프트는 한 번의 구성 작업이다.

## 현재 문제 진단

첨부 원문은 46,861 bytes, 약 45.8 KiB, 약 1,650행이다. 기본 Codex 프로젝트 지침 수집 한도 32 KiB보다 크므로 배치 방식과 실효 설정에 따라 잘릴 가능성을 점검해야 한다. 실제로 잘렸는지 또는 현재 어디에 주입되는지는 이 조사에서 확인하지 않았다. 파일 이름 agents.md와 AGENTS.md의 대소문자도 설치 시 구분한다. 출처: https://developers.openai.com/codex/guides/agents-md

원문 내용 자체는 중요한 엔지니어링 계약을 포함한다. main agent 직접 책임, canonical path, 실측/인과 검증, 의미 있는 테스트, 과도한 Git 분기 금지, 사용자 지식 전달이 중심이다. 단순히 길이를 줄이려고 이 원칙을 버리는 대신 core와 선택 playbook으로 분리한다. 원문은 별도 보존하며 이관표를 제공한다.

외부 도구와의 충돌도 있다. Superpowers의 기본 worktree/TDD 중심 workflow를 그대로 활성화하면 사용자의 branch/worktree 및 테스트 정책과 충돌할 수 있다. Caveman은 상시 사용하되 `lite` 중심의 user-facing 압축과 proxy 기반 context 압축을 분리하고, 구현 이해에 필요한 아키텍처·인과관계·실행 경로·증거는 압축 면제로 둔다. 여러 compression proxy를 동시에 켜면 오류·출처·권한 처리의 소유자가 모호해지므로 Caveman을 기본 compression owner로 두고 나머지는 명시적으로 역할을 분리한 경우에만 함께 사용한다.

## 목표 구조

```text
User intent and accepted project decisions
                    |
Shared core + existing project AGENTS/PLAN/ADR/HANDOFF
                    |
Task-relevant skills + capability-based model roles
                    |
Native tools -> selected CLI/MCP -> necessary native plugins/hooks
                    |
Harness adapters + actual permissions + version/provenance record
                    |
Real execution evidence + handoff + behavioral regression checks
```

이 구조는 새로운 멀티에이전트 실행 서버를 요구하지 않는다. 실행/세션 관리가 이미 RWB 또는 다른 supervisor에 있다면 그대로 둔다. 이 프로필은 정책·도구 선택·검증을 제공하고 실행 원장을 복제하지 않는다.

## 방향성 벡터를 실제 정보로 표현

여기서 방향성은 추상적인 성격 프롬프트가 아니라 변경의 허용 범위를 정의하는 계약이다.

| 축 | 기록할 내용 |
|---|---|
| 목적 | 어떤 사용자의 어떤 행동/문제를 바꾸는가 |
| 비목표 | 이번 작업에서 하지 않을 일 |
| 불변식 | 데이터, 권한, 수치, 호환성, 구조상 절대로 깨지면 안 되는 것 |
| canonical path | 실제 실행 경로와 state owner |
| 완료 증거 | 성공/실패가 갈리는 실제 관찰/측정 |
| 스타일 | 기존 formatter/type/lint, 대표 구현, naming/error/async 규칙 |
| 권한 | 로컬 수정, local commit, remote mutation, hardware의 구분 |
| 이어가기 | 현재 HEAD/dirty state, 확정 결정, raw evidence, 다음 한 작업 |

기존 PLAN/ADR/HANDOFF에 이 항목이 있으면 새 문서를 만들지 않는다. 단 하나의 작업 원장과 원문 증거를 유지한다. 모델이 바뀌면 이 정보를 재검증하게 한다. 동일한 추론 능력을 보장할 수는 없지만, 방향 이탈을 발견하고 수정할 기준을 만들 수 있다.

## 기본 권장 구성

**공통 base**: core, Ponytail 상시 적용, Caveman 상시 적용, 10개 선택 로드 스킬, 기존 Git/셸/검색/언어 도구, 필요 시 Context7와 Gitleaks. Ponytail은 anti-overengineering invariant로 작동하고, Caveman은 low-information token을 줄이되 프로젝트 구현 설명과 검증 증거를 보존한다. 검사/테스트/포맷 명령은 각 프로젝트의 기존 runner에 연결한다.

**context / compression**: Caveman을 기본 compression owner로 사용한다. user-facing 응답은 기술적 완전성을 보존하는 `lite`를 기본으로 하고, proxy는 원본 회수·권한·라이선스·품질 fixture를 통과한 경우 tool/context 압축에 사용한다. Context Mode는 필요한 검색/index/recovery 기능이 Caveman과 겹치지 않는 방식으로만 결합하며, Headroom/RTK의 같은 경로 lossy compression은 기본 비활성이다.

**frontend**: StyleSeed는 확정 디자인 결정, Taste Skill은 보조 설계, browser는 실제 UI 검증 역할이다. Playwright CLI/native/agent-browser 가운데 주 도구 하나를 고른다. Chrome DevTools MCP는 성능·네트워크 진단이 필요할 때만 추가한다.

**large-repo / knowledge**: Graphify는 관계 탐색, native LSP/Serena는 심볼 탐색, QMD는 문서 검색이다. 이들은 서로 다른 질문에 답하지만 매 세션 모두 활성화할 필요는 없다. derived index에는 revision을 연결한다. Beads나 별도 위키는 기존 task layer와 중복되면 도입하지 않는다.

**security / numerical-ml / desktop**: 관련 작업에만 적용한다. 보안 scan은 실제 trust-boundary 검증을 대체하지 않는다. property-based test는 구체적 수치·직렬화·경계 속성에 사용한다. 데스크톱/Unity/하드웨어 접근은 명시적 작업 범위와 별도 권한을 요구한다.

## 역할 배정

main은 직접 구현하고 판단하는 책임자다. scout는 저위험 검색/변환, implementation worker는 확정 계약의 구현, strong reviewer는 보안/아키텍처/어려운 원인 분석/수치 해석을 맡는다. vision은 필요할 때만 둔다. OMP의 native role map을 사용할 수 있고, 다른 하네스는 지원 능력에 맞춰 연결한다. 실제 model selector와 fallback은 설치본에서 확인하며, 특정 브랜드의 상표를 능력 보증으로 취급하지 않는다.

## 재현성과 권한

파일 해시가 동일해도 remote SaaS와 모델의 행동까지 동일하지는 않다. 로컬 버전/commit/checksum, 실제 model selector/effort, 적용 config, provider 및 실행 환경을 기록하고, 고정할 수 없는 서비스는 remote-rolling으로 표시한다. 재현 가능한 것과 관찰만 가능한 것을 구분한다.

보안 규칙은 텍스트만으로 집행되지 않는다. host approval, OS/subprocess 격리, MCP server 권한, filesystem/network 경계가 실제로 작동해야 한다. plugin이 'sandbox'를 제공한다고 해서 다른 실행기의 권한을 그대로 상속한다고 가정하지 않는다. backup/증거의 원문은 제한적으로 보존하고 보고서는 비밀을 제거한다.

## 설치 성공의 기준

설정 문법과 파일 존재만으로 성공이 아니다. 실제 로드되는 source, 중복 없는 discovery, 실제 도구 call, 사용하는 hook의 동작, 금지 요청의 거부, 압축된 오류의 원문 회수, 재실행 diff 0, 변경 소유권을 지키는 rollback을 확인한다. 실제 모델/하네스 fixture 결과는 별도로 기록한다. 수행하지 못한 시험은 NOT_RUN이다.

## 이 키트에서 실제로 한 것과 하지 않은 것

한 것: 사용자 원문과 공식 문서 검토, 도구 60개 분류, core/skills/이관표/설치 프롬프트/검증 명세 작성, 원본 hash 보존과 파일 구조/JSON/ZIP 검증.

하지 않은 것: 사용자 로컬/원격 머신 접속, OMP/Codex 설정 확인 또는 변경, 도구 설치, 사용자 모델로 행동 fixture 실행, token 절감률/품질 향상률/권한 enforcement의 실측. PROVENANCE.json을 실제 머신 설치 보고서로 사용하지 않는다.
