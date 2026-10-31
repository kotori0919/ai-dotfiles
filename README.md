# AI Agent Environment

개인 AI 에이전트 환경 구성 자료. 각 킷은 **`<이름>/<이름>/` 내용 + `<이름>.zip`** 형태로 짝을 이루며, zip을 풀면 정확히 같은 이름의 디렉터리가 나온다.

```
.
├── ai-profile-kit/
│   ├── ai-profile-kit-v1.2.1/      ai-profile-kit-v1.2.1.zip
│   ├── ai-profile-kit-v1.2.2/      ai-profile-kit-v1.2.2.zip
│   └── ai-profile-kit-v1.3.0/      ai-profile-kit-v1.3.0.zip
├── engineering-profile-kit/
│   ├── engineering-profile-kit-2026-09-27/         engineering-profile-kit-2026-09-27.zip
│   └── engineering-profile-kit-2026-09-30-v1.1/    engineering-profile-kit-2026-09-30-v1.1.zip
└── claude-migration/
    ├── 01_profile_preferences.md
    └── 02_memory_import.md
```

## ai-profile-kit

`manifest.json`의 `version` / `date` 기준.

| 버전 | manifest version | manifest date | 디렉터리 | 아카이브 |
|---|---|---|---|---|
| 1.2.1 | 1.2.1 | 2026-10-31 | `ai-profile-kit-v1.2.1/` | `ai-profile-kit-v1.2.1.zip` |
| 1.2.2 | 1.2.2 | 2026-10-31 | `ai-profile-kit-v1.2.2/` | `ai-profile-kit-v1.2.2.zip` |
| 1.3.0 | 1.3.0 | 2026-10-31 | `ai-profile-kit-v1.3.0/` | `ai-profile-kit-v1.3.0.zip` |

구성: `CORE.md`, `modules/`(engineering, research, creative, learning, planning), `adapters/`(claude-code, codex, hermes, omp), `skills/`, `evals/`, `scripts/profile.py`, `CONTENTS.sha256`, `manifest.json`.

## engineering-profile-kit

내부에 버전 필드가 없어 디렉터리·아카이브 이름의 태그를 버전으로 쓴다.

| 태그 | 날짜 | 디렉터리 | 아카이브 | 비고 |
|---|---|---|---|---|
| `2026-09-27` | 2026-09-27 | `engineering-profile-kit-2026-09-27/` | `engineering-profile-kit-2026-09-27.zip` | 25개 파일, `reference/`·`skills/`·`templates/`·`EVALS.ko.md`·`PROVENANCE.json` 포함 |
| `2026-09-30-v1.1` | 2026-09-30 | `engineering-profile-kit-2026-09-30-v1.1/` | `engineering-profile-kit-2026-09-30-v1.1.zip` | 4개 파일 (`CORE_SYSTEM_PROMPT.md`, `BOOTSTRAP_PROMPT.ko.md`, `README.ko.md`, `CATALOG.ko.md`) |

## 아카이브 정리 이력

2026-10-31 정리에서 다음을 수행했다.

- 중복 추출본(`engineering-profile-kit-2026-09-27 2/`, `engineering-profile-kit-2026-09-30-v1.1 2/`) 삭제 — 원본과 바이트 단위 동일 확인 후 제거.
- 이중 중첩(`ai-profile-kit-v1.3.0/ai-profile-kit-v1.3.0/`) 해제 — zip 루트 이름과 동일한 디렉터리 하나만 유지.
- `.DS_Store` 제거.
- engineering 아카이브 2종 재포장: 기존 루트 `engineering-profile-kit/`가 파일명의 버전 태그와 맞지 않아 루트를 `<디렉터리 이름>/`으로 변경. **파일 내용은 변경 없음**(압축 해제 후 디렉터리와 `diff -r` 일치 확인). 재포장 전 원본 SHA-256은 아래에 보존한다.

| 아카이브 | 정리 전 SHA-256 | 정리 후 SHA-256 |
|---|---|---|
| `engineering-profile-kit-2026-09-27.zip` | `a42b92c977a31a7bad7714d7b12ee2faab7ef7f99357e849532a4123151680d3` | `ecfb4ecae6613fd330bf39b0e856c290b6bd32f14d70bfb39d4c0a20bcf624a7` |
| `engineering-profile-kit-2026-09-30-v1.1.zip` | `3091c28d0641a500bcb6c323c10d4b7f4fa7c2ecf544f4e28024fc47d1917625` | `ae608b0dc2cdedb5d835e36fdffb5c59bed0558603e0f5115f984ba3dad333c8` |

ai-profile-kit 아카이브 3종은 원본 바이트 그대로이며, zip 루트가 파일명과 이미 일치한다.

## 저장소 제외 항목

`b7c7cfa7…-2026-09-26-….zip` (1.2GB)은 `End-of-central-directory signature not found`로 잘린 다운로드이며 GitHub 파일당 100MB 한도를 넘는다. `.gitignore`로 제외했고 로컬에만 남아 있다.
