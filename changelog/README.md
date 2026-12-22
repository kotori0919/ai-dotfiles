# Changelog

`ai-profile`의 버전별 변경 기록. 최신이 위.

| 버전 | 날짜 | 파일 | 요약 | 기록 |
|---|---|---|---|---|
| `v1.5.0` | 2026-12-22 | 338 | Hermes 설치본 개정 회수(스킬 3종·설명 정책·로컬 추가), 옛 engineering-profile 주석 표식 감지, 테스트 60개 | [v1.5.0.md](v1.5.0.md) |
| `v1.4.1` | 2026-10-31 | 317 | 한글 타이포그래피 지침, contrast.py의 rgb·hsl·oklch, OMP 감지 신호, 핸드오프 I1–I19 대조, 테스트 57개 | [v1.4.1.md](v1.4.1.md) |
| `v1.4.0` | 2026-10-31 | 314 | OMP용 스킬 5종(caveman 4, styleseed), `scripts/externals.py`(context7 MCP, headroom CLI), 경로별 담당 한 문장, 테스트 47개 | [v1.4.0.md](v1.4.0.md) |
| `v1.3.0` | 2026-10-31 | 230 | hardware-design-loop, 외부 번들 스킬 5종, `install.py --target all`, 테스트 37개 | [v1.3.0.md](v1.3.0.md) |
| `v1.2.2` | 2026-10-31 | 30 | design-concept 스킬, install/uninstall 도구, evals B17·B18 | [v1.2.2.md](v1.2.2.md) |
| `v1.2.1` | 2026-10-31 | 21 | CORE·modules·adapters 재구성, `.skill` 선택 배포물과 체크섬 | [v1.2.1.md](v1.2.1.md) |
| `v1.1.0` | 2026-09-30 | 4 | 핵심 4문서 축약, Caveman 기본 compression owner, Ponytail 상시 적용 | [v1.1.0.md](v1.1.0.md) |
| `v1.0.0` | 2026-09-27 | 25 | 최초 engineering-profile 패키지, 도구 카탈로그 60개 | [v1.0.0.md](v1.0.0.md) |

## 기록 규칙

- 버전 디렉터리 [`ai-profile/vX.Y.Z/`](../ai-profile/)가 소스이고, 각 항목은 그 버전 안의 원본 기록을 가리킨다.
- `v1.2.1` 이후 항목 본문은 해당 패키지 `CHANGES.ko.md`의 첫 절(그 버전 델타)을 그대로 옮긴 것이다. 패키지 원본이 우선한다.
- `v1.0.0`·`v1.1.0` 항목은 패키지의 `PROVENANCE.json`, `CORE_SYSTEM_PROMPT.md` 헤더, 두 버전의 README·파일 구성 차이에서 확인한 사실만 적었다.
- ZIP은 릴리스 자산이다. 저장소에는 소스만 두고, 빌드 방법은 [`ai-profile/README.md`](../ai-profile/README.md)에 있다.
