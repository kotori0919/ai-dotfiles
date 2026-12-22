# ai-profile

개인 AI 에이전트 프로필의 정본. 하네스(OMP, Codex, Claude Code, Hermes)에 넣는 상시 계약과 선택 모듈, 스킬, 설치 도구를 버전 단위로 보관한다.

## 계보

```
engineering-profile 1.0.0   (2026-09-27)  엔지니어링 계약 + 10 skills + 60개 도구 카탈로그
        ↓
engineering-profile 1.1.0   (2026-09-30)  핵심 4문서로 축약, compression owner 지정
        ↓
kotori-ai-profile   1.2.1   (2026-10-31)  CORE + modules + adapters + evals + tests
        ↓
kotori-ai-profile   1.2.2   (2026-10-31)  design-concept 스킬, install/uninstall
        ↓
kotori-ai-profile   1.3.0   (2026-10-31)  hardware-design-loop, 번들 디자인 스킬, 전체 하네스 설치
        ↓
kotori-ai-profile   1.4.0   (2026-10-31)  OMP용 caveman·styleseed 스킬, MCP·도구 설치 스크립트(externals)
        ↓
kotori-ai-profile   1.4.1   (2026-10-31)  한글 타이포그래피 지침, contrast 색 형식, 핸드오프 대조
        ↓
kotori-ai-profile   1.5.0   (2026-12-22)  설치본 개정 회수(스킬·설명 정책), 옛 프로필 주석 표식 감지
```

엔지니어링 프로필은 AI 프로필의 상위 계보이며, 1.2.x부터 파일 구성(모듈·어댑터·스킬)이 AI 활용 전반으로 넓어졌다. 버전 안의 `manifest.json`이 선언하는 `profile_id`는 계보 그대로이며(`engineering-profile`, `kotori-ai-profile`), 이 저장소는 디렉터리와 이름만 `ai-profile`로 통일한다.

## 버전

| 버전 | 기준일 | 파일 | 패키지 | 적용 진입점 |
|---|---|---|---|---|
| `v1.0.0` | 2026-09-27 | 25 | engineering-profile 1.0.0 — core, 부트스트랩, 카탈로그 60개, `skills/` 10개, `templates/`, `reference/agents.original.md`, `PROVENANCE.json` | `BOOTSTRAP_PROMPT.ko.md` |
| `v1.1.0` | 2026-09-30 | 4 | engineering-profile 1.1.0 — core·부트스트랩·README·카탈로그만 남긴 축약본 | `BOOTSTRAP_PROMPT.ko.md` |
| `v1.2.1` | 2026-10-31 | 21 | kotori-ai-profile 1.2.1 — `CORE.md`, `modules/` 5, `adapters/` 4, `skills/`, `evals/`, `scripts/`, `tests/` | `BOOTSTRAP.ko.md` |
| `v1.2.2` | 2026-10-31 | 30 | 위 + design-concept 스킬, install/uninstall 도구, `INSTALL.md` | `INSTALL.md` |
| `v1.3.0` | 2026-10-31 | 230 | 위 + hardware-design-loop, 번들 외부 스킬(Anthropic frontend-design·webapp-testing, Impeccable 4.8.0 변형 3종), `install.py`, `THIRD_PARTY_NOTICES.md` | `INSTALL.md`, `install.py` |
| `v1.4.0` | 2026-10-31 | 314 | 위 + caveman 계열 4개·styleseed(OMP 전용, 업스트림 고정), `scripts/externals.py`(context7 MCP 서버, headroom CLI, 존재 확인), 테스트 47개 | `INSTALL.md`, `install.py`, `scripts/externals.py` |
| `v1.4.1` | 2026-10-31 | 317 | 위 + `korean-typography.md`, contrast.py의 rgb·hsl·oklch, OMP 감지 신호, `proposals/`, 테스트 57개 | `INSTALL.md`, `install.py`, `scripts/externals.py` |
| `v1.5.0` | 2026-12-22 | 338 | 위 + Hermes 설치본에서 회수한 design-concept·hardware-design-loop·hardware-verification-plan 개정과 참조·스크립트, core·learning 설명 정책, webapp-testing·Impeccable(Hermes) 로컬 추가, 옛 engineering-profile 주석 표식 감지, 테스트 60개 | `INSTALL.md`, `install.py`, `scripts/externals.py` |

변경 내역은 버전별 [`../changelog/`](../changelog/)에 있다.

## 디렉터리 규칙

- `vX.Y.Z/` — 그 버전의 배포물 내용 그대로. 수정하지 않는다. 새 변경은 다음 버전 디렉터리로 만든다.
- `dist/` — 릴리스 자산 ZIP 빌드 출력. 저장소에 추적하지 않는다.
- 아카이브 이름은 `ai-profile-vX.Y.Z.zip`, 압축 해제 루트는 `ai-profile-vX.Y.Z/` 하나다. 파일명과 루트가 일치한다.

```bash
v=v1.5.0
out="$(pwd)/ai-profile/dist/ai-profile-$v.zip"
tmp=$(mktemp -d)
cp -R "ai-profile/$v" "$tmp/ai-profile-$v"
(cd "$tmp" && zip -X -r "$out" "ai-profile-$v")
```

## 무결성

- `v1.0.0`: `PROVENANCE.json` + `CONTENTS.sha256`
- `v1.1.0`: 자체 체크섬 없음 (4개 문서)
- `v1.2.1` 이후: `manifest.json` + `CONTENTS.sha256` (+ `v1.3.0`의 `THIRD_PARTY_NOTICES.md`)

체크섬은 파일 구성과 변조 확인용이며 제3자 서명이나 보안 인증이 아니다.

## 설치 상태

이 저장소의 버전 디렉터리는 배포물 사본이다. 각 버전의 설치 여부와 실제 하네스 로딩은 버전 문서에 적힌 범위를 넘지 않는다. `v1.2.1`~`v1.3.0` 문서는 네 하네스 실제 설치본에서의 실행을 검증 결과로 주장하지 않는다. `v1.4.0`은 OMP 실제 설치본에서의 설치, 새 세션 로딩, 제작 테스트와 롤백을 확인했고 나머지 세 하네스는 확인하지 않았다. `v1.4.1`은 어느 하네스에도 설치하지 않았고 파일 검사와 OMP에서의 B18·B19 한 번씩만 실행했다. 이후 Linux 호스트의 Hermes·Codex에는 1.4.1이 설치되어 쓰였다. `v1.5.0`은 그 Hermes 설치본을 기준으로 만들었고 어느 하네스에도 설치하지 않았다. 확인 범위는 `v1.5.0/VALIDATION.ko.md`.
