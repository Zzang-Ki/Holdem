# 전 페이지 모바일 폭 고정
상태: 확정

## 목적 (한 줄)
반응형을 버리고 모든 페이지를 폰 폭 한 칸 레이아웃으로 고정해서, 폰 사용 경험 하나에만 집중한다.

## 사용자 시나리오
1. 사용자가 폰으로 어느 페이지를 열어도 → 한 칸 레이아웃이 가로 스크롤 없이 보인다
2. 사용자가 PC로 열면 → 가운데에 폰 폭 칸만 보이고, 양옆은 배경색이다

## 요구사항
- 4개 페이지의 본문 컨테이너 최대 폭을 480px로 하고 가운데 정렬한다 (D1)
- 데스크톱 전용 레이아웃(`min-width: 769px` 이상에서 바뀌는 규칙)을 제거한다. 768px 이하에서 쓰던 모바일 규칙을 기본 규칙으로 올린다
- 하단 고정 툴바도 같은 480px 칸 안에 맞춘다
- ⚠️ 예외: 정산 공유 이미지 캡처(`shareImage`, `shareSession`)가 쓰는 데스크톱 폭 캡처 CSS(`force-desktop-capture`, `session-capturing`)는 ledger-share-cards.md 구현 전까지 유지한다

## 결정 사항 (2026-12-03 확정 — 사용자가 기본값 일괄 위임)
- D1. 최대 폭은 480px

## 완료 조건 (무인 실행 시 스스로 검증할 기준)
- [ ] 1280px 뷰포트에서 4개 페이지 본문 폭이 480px 이하이고 가운데 정렬이다
- [ ] 375px·360px 뷰포트에서 4개 페이지 모두 `document.documentElement.scrollWidth`가 뷰포트 폭 이하다
- [ ] CSS에 768px 기준 데스크톱 전환 미디어쿼리가 캡처용 예외 외에는 남아 있지 않다
- [ ] 정산 이미지 공유가 기존과 같은 결과물로 생성된다 (ledger-share-cards.md 전까지)
- [ ] common-mobile-base.md 기준(입력 16px, 최소 글자 12px, 터치 40px)이 그대로 지켜진다

## 제외 범위 (이번에 안 하는 것)
- 정산 화면 구조 변경 (ledger-meeting-session.md)
- 색상·팔레트 통일, 다크 모드

## 참고
- 관련 파일: `index.html`, `pushfold-chart.html`, `hand-ranking.html`, `deal-calculator.html`
- 선행: common-pwa-performance.md
