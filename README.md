# dotfiles

AI 활용, 엔지니어링, 개발 등 내가 하는 활동 전반을 아우르는 개인 환경(dotfiles) 소스. 현재 중심은 AI 에이전트 프로필(`ai-profile/`)이며, 하네스 설정·셸·에디터 설정과 그 밖의 도구 설정이 이 저장소로 모인다. 새 영역은 `ai-profile/`과 같은 최상위 디렉터리로 추가한다.

## 구성

| 경로 | 내용 |
|---|---|
| [`ai-profile/`](ai-profile/) | AI 프로필 정본. 계보 `engineering-profile 1.0.0 → 1.1.0 → kotori-ai-profile 1.2.1 → 1.2.2 → 1.3.0 → 1.4.0 → 1.4.1 → 1.5.0`, 버전별 소스 디렉터리 |
| [`changelog/`](changelog/) | 버전별 변경 기록과 기록 규칙 |

## 사용

```bash
git clone https://github.com/kotori0919/ai-dotfiles.git
cd ai-dotfiles/ai-profile/v1.5.0   # 최신
```

각 버전의 적용 진입점과 설치 범위는 [`ai-profile/README.md`](ai-profile/README.md), 변경 내역은 [`changelog/`](changelog/)에 있다.

## 릴리스

버전은 태그와 릴리스 자산으로 배포한다. ZIP(`ai-profile-vX.Y.Z.zip`)은 릴리스 자산이며 저장소에 추적하지 않는다.

```bash
gh release list
gh release download v1.5.0 --pattern 'ai-profile-v1.5.0.zip'
```

## 저장소 규칙

- `ai-profile/vX.Y.Z/`는 배포물 사본이다. 수정하지 않고 다음 버전 디렉터리를 만든다.
- `ai-profile/dist/`는 ZIP 빌드 출력이며 추적하지 않는다.
- `.DS_Store`, 100MB를 넘는 로컬 파일, 로컬 스크래치 폴더는 추적하지 않는다.
- 버전 디렉터리의 체크섬은 구성 확인용이며 서명이나 보안 인증이 아니다.
