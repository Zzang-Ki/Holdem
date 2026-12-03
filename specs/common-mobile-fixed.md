# 전 페이지 모바일 폭 고정
상태: 완료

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
- [x] 1280px 뷰포트에서 4개 페이지 본문 폭이 480px 이하이고 가운데 정렬이다 — `/`, `?lobby`, `?room=`, Push/Fold, Hand Ranking, 딜 계산기 모두 body 480px·left 400px. 하단 툴바·히어로도 같은 480px 칸
- [x] 375px·360px 뷰포트에서 4개 페이지 모두 `document.documentElement.scrollWidth`가 뷰포트 폭 이하다 — 6개 화면 × 2개 폭 모두 scrollWidth = 뷰포트 폭
- [x] CSS에 768px 기준 데스크톱 전환 미디어쿼리가 캡처용 예외 외에는 남아 있지 않다 — `max-width:768px`·`600px` 블록을 모두 풀어 기본 규칙으로 올림. 남은 미디어쿼리는 폰 안에서의 구분인 `max-width:400px` 3개뿐
- [x] 정산 이미지 공유가 기존과 같은 결과물로 생성된다 (ledger-share-cards.md 전까지) — 실제 `shareImage`·`shareSession`을 실행해 PNG를 가로채 main과 비교: 375px·1280px 모두 최종 정산(2120×1194)·세션(780×1022) 픽셀 차이 0
- [x] common-mobile-base.md 기준(입력 16px, 최소 글자 12px, 터치 40px)이 그대로 지켜진다 — 375·360px에서 입력칸 16px 미만 0건, 접기 버튼 40×40, 마스터 로그인 74×40. 12px 미만 글자는 핸드 격자 `.cell`과 홈 카드 설명 `.hc-desc`(11px, 아래 메모)뿐

### 검증 메모 (2026-12-03)
- 방식: 4개 페이지 모두 `body`를 `max-width:480px; margin:0 auto`로 두어 히어로·공통 상단바까지 한 칸 안에 넣었다. 배경은 루트로 번지므로 PC 양옆은 각 페이지 배경색. 하단 고정 툴바는 `max-width:480px; margin:0 auto`(left/right 0)로 가운데
- 600px 이하 규칙도 함께 기본으로 올렸다 — 480px 칸에서는 항상 켜져 있어야 폰과 같은 모양이 되기 때문. 폰(480px 이하)에서는 원래도 모두 켜져 있던 규칙이라 폰 화면은 바뀌지 않는다
- 캡처 보정: 최종 정산 캡처는 1060px 폭 복제 문서에서 찍혀 예전엔 모바일 규칙이 꺼져 있었다. 규칙을 기본으로 올리면서 끼어든 값(섹션 여백, 표 글자 13px, 짝/홀 행 셀 배경, 행 둥근 모서리·그림자, 보조 금액 11px)을 `.force-desktop-capture` 보정 블록으로 되돌렸다. 캡처 조건에서 정산 섹션 전 요소의 계산된 스타일이 main과 같음을 확인. ledger-share-cards.md 구현 때 기존 캡처 CSS와 함께 제거한다
- 홈 카드 설명 `.hc-desc`는 400px 이하에서 11px — main에도 있던 기존 규칙(이번 변경과 무관)이라 범위 밖으로 두고 PR에 제안으로 남김

## 제외 범위 (이번에 안 하는 것)
- 정산 화면 구조 변경 (ledger-meeting-session.md)
- 색상·팔레트 통일, 다크 모드

## 참고
- 관련 파일: `index.html`, `pushfold-chart.html`, `hand-ranking.html`, `deal-calculator.html`
- 선행: common-pwa-performance.md
