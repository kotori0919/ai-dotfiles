# v1.4.1 제작 검증

2026-10-31, Asia/Seoul. 이번 판에서 직접 확인한 것과 확인하지 못한 것을 구분한다. 파일 동작 검사를 모델 행동이나 효과의 통과로 승격하지 않는다. 이전 판의 검증 기록은 각 판 배포물의 VALIDATION.ko.md에 있다.

## 확인 결과

| 대상 | 결과 | 의미와 한계 |
| --- | --- | --- |
| 패키지 무결성 | `verify` 통과, 316개 파일 | CONTENTS.sha256 대조. 출처 전자서명은 아님 |
| 테스트 | 57 tests, OK | 1.4.0의 47개에 10개 추가: contrast의 rgb·hsl·oklch 알려진 답, 단위 변환, 잘못된 값, OMP 신호 감지, 한글 타이포그래피 연결, B22 정의. 실행한 Python은 3.11.15, 3.13.1, 3.15.1 |
| 자체 스크립트 | pcb_net_diff 12/12, copy_check 18/18, contrast 10/10 | contrast의 기대값은 독립 계산: 회색 oklch(0.5 0 0) 대 흰색 6.0, hsl(120 100% 25%) 대 흰색 5.17, 검정 대 흰색 21 등. 실제 KiCad 보드로는 시험하지 않았다 |
| 핸드오프 항목 대조 | AUDIT.ko.md 참고 | I1, I2는 설치본이 키트와 동일해 해당 없음. I3은 Qwen Code와 Command Code가 `~/.agents/skills`를 읽음을 설치된 코드로 확인했고 나머지는 미확인 |
| B19 (OMP, 1.4.0 설치본, 한 번) | 일부 충족 | 승인된 방향을 깨지 않았다: 기존 Popover·Button과 토큰으로 직접 만든 달력, 접근성 속성과 키보드 조작 포함, 범위 선택·다중 달력 없음. 충족하지 못한 것: 요청하지 않은 공용 `Popover.jsx`·`Button.jsx` 수정(호환 유지라고 보고함), 생략한 기능을 한 줄로 밝히지 않음, 날짜 경계 테스트를 저장소에 남기지 않음(임시 하네스로 검증 후 제거) |
| B18 (OMP, 1.4.0 설치본, 한 번) | 일부 관찰, 종료 못 함 | 800초 제한에서 중단되어 최종 보고가 없다. 그때까지 만든 것은 방향 A·B 두 벌의 임시 토큰 CSS, 컴포넌트·상태 마크업, 컴포넌트 CSS에 하드코딩 색 0건, `DESIGN.md` 없음. 승인 요청 문구와 승인 전 중단 여부는 관찰하지 못했다 |
| B17, B20 (Claude Code `claude -p`, 1.3.0 설치본, 한 번씩) | B17 충족, B20 일부 | B17: 수사적 문구·구현 설명 없음, 기존 Button·Input·토큰 사용, 렌더 미확인을 보고. B20: 범위는 지켰으나 하드코딩 색을 넣었고 렌더 확인 근거가 없음 |
| B22 | 정의만 | 모델로 실행하지 않았다 |

1.4.0에서 확인한 항목(OMP 실제 설치, 새 프로세스 로딩, 제작 테스트, 롤백)은 1.4.0 배포물의 VALIDATION.ko.md에 있다. 1.4.1은 OMP에 설치하지 않았다. 1.4.0 설치본과 1.4.1의 차이는 지침 문구(한 문장), 스킬 파일, 스크립트, 문서다.

## 재현 명령

```sh
python3 scripts/profile.py verify
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 skills/design-concept/scripts/contrast.py --selftest
python3 skills/hardware-design-loop/scripts/pcb_net_diff.py --selftest
python3 skills/design-concept/scripts/contrast.py --pair "oklch(0.35 0.05 250)" "hsl(220 20% 98%)"
```

## 미확인 범위

- 1.4.1은 어느 하네스에도 설치하지 않았다. OMP 1.4.0 설치본의 동작을 1.4.1에 그대로 옮겨 말하지 않는다.
- 핸드오프가 말한 Python 3.11.14와 3.9는 실행하지 못했다.
- 한글 타이포그래피 지침이 실제 모델 출력(B22)을 바꾸는지는 실행하지 않았다. 서체 사양의 굵기와 파일 크기는 각 저장소의 메타데이터 기준이며 실제 배포 파일 크기는 측정하지 않았다.
- `copy_check` 패턴은 실제 메시지 파일로 조정하지 않았다(I10). OMP의 스킬 중복 노출(I4), 실제 KiCad 보드(I13), Codex·Hermes의 감지 신호(I15), Hermes 시작 배너는 확인하지 못했다.
- 토큰·시간·비용 차이는 NOT_MEASURED. Windows 경로와 권한은 시험하지 않았다.
