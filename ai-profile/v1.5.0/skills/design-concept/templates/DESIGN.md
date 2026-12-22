---
name: FILL product name
description: FILL one line about the product
colors:
  primary: "#FILL"
  accent: "#FILL"
  neutral-bg: "#FILL"
  neutral-surface: "#FILL"
  neutral-border: "#FILL"
  text: "#FILL"
  text-muted: "#FILL"
  danger: "#FILL"
  success: "#FILL"
typography:
  display:
    fontFamily: "FILL, serif"
    fontSize: "FILL"
    fontWeight: 600
    lineHeight: 1.1
  heading:
    fontFamily: "FILL"
    fontSize: "FILL"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "FILL, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  caption:
    fontFamily: "FILL"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  control: "FILL"
  panel: "FILL"
spacing:
  unit: "FILL"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.neutral-bg}"
    rounded: "{rounded.control}"
  button-primary-hover:
    backgroundColor: "{colors.primary}"
---

<!--
DESIGN.md spec format (google-labs-code/design.md, alpha): YAML tokens above are normative; prose explains how to apply them.
Keep the eight section headings below in this order; omit a section that does not apply.
Token values mirror the project's token file (for example src/shared/tokens.css). Change both together.
Approval records, copy rules, and open items live in design/decisions.md so a regenerated DESIGN.md does not erase them.
-->

## Overview

FILL: 제품, 사용자, 이 UI가 돕는 핵심 작업. 분위기 형용사 2~3개와 구체적인 형태어(재질, 색 온도, 모서리, 밀도). 화면 유형별로 다른 분위기가 있으면 적는다(예: 첫 화면은 대담하게, 요금표는 차분하게).

## Colors

FILL: 각 색 역할의 용도. 주된 색과 강조색 하나의 관계. 강조색을 쓰는 곳(화면당 주 행동 하나 등)과 쓰지 않는 곳. 대비 확인 결과(본문 4.5:1 이상).

## Typography

FILL: 서체 선택 이유, 크기 단계, 줄 길이, 숫자 표기. 한국어가 있으면 한글 서체와 영문 서체, 대체 스택, 로딩 방식(셀프 호스팅 또는 서브셋 CDN, 쓰는 굵기), `word-break`와 행간 값을 적는다. 근거는 `references/korean-typography.md`.

## Layout

FILL: 간격 단위, 그리드, 정렬, 화면 폭별 동작, 화면 유형별 밀도.

## Elevation & Depth

FILL: 그림자나 층위를 쓰는 조건. 쓰지 않는다면 그 대신 무엇으로 구분하는지.

## Shapes

FILL: 모서리, 테두리, 아이콘 형태 언어.

## Components

FILL: 원시 컴포넌트 위치(예: `src/shared/ui/`), 새 컴포넌트를 만드는 조건(기존 목록에 없을 때만, 상태별 스토리 함께), 주요 컴포넌트의 상태(기본, hover, focus, 비활성, 로딩, 오류).

## Do's and Don'ts

- Do: 토큰과 기존 컴포넌트만 쓴다.
- Do: 버튼은 동사로, 오류는 일어난 일과 다음 행동으로, 빈 화면은 다음 행동으로 쓴다.
- Don't: 토큰 밖의 색과 간격을 쓰지 않는다.
- Don't: 화면 문구에 사용자가 하지 않은 오해를 반박하는 부정·대조, 기술 스택 소개, 설계 의도, 빈 형용사, 임시 텍스트를 쓰지 않는다.
- FILL: 프로젝트 고유 항목
