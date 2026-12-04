# 화면 확대 방지
상태: 완료 (2026-12-04 구현, feature/zoom-disable)

## 목적 (한 줄)
폰에서 더블탭·핀치로 화면이 확대돼 좌우로 밀리는 현상을 전 페이지에서 없앤다.

## 사용자 시나리오
1. 사용자가 바인 + / − 버튼을 빠르게 연달아 누르면 → 화면은 그대로이고 바인 값만 누른 횟수만큼 바뀐다
2. 사용자가 두 손가락으로 화면을 벌려도(핀치) → 배율이 바뀌지 않는다
3. 사용자가 위아래로 스크롤하면 → 지금처럼 스크롤되고, 좌우로는 밀리지 않는다
4. Push/Fold 차트의 가로 스크롤 설정 영역은 → 지금처럼 가로로 넘길 수 있다

## 요구사항
- R1 대상: index.html, pushfold-chart.html, hand-ranking.html, deal-calculator.html 4개 페이지 전부
- R2 viewport 메타: `width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no` (index.html은 기존 `viewport-fit=cover` 유지)
- R3 CSS: 더블탭·핀치 확대를 막고 스크롤만 허용하는 `touch-action` 설정 (html 기준, 예: `pan-x pan-y`. 버튼 등 탭 요소는 `manipulation`)
- R4 iOS 사파리 대응 스크립트: iOS는 R2를 무시하므로 `gesturestart`/`gesturechange`/`gestureend` 기본 동작 차단, 두 손가락 `touchmove` 차단(`passive:false`). 4개 페이지에 같은 코드 조각을 인라인으로 넣는다 (단일 HTML 원칙)
- R5 연타 보존: 탭 이벤트(`touchend`)의 기본 동작을 막아 더블탭을 막는 방식은 쓰지 않는다. 버튼 연타가 클릭으로 빠짐없이 들어가야 한다
- R6 입력칸 16px 규칙(common-mobile-base)은 그대로 유지한다

## 결정 사항 (채팅에서 정한 것 — 근거 포함)
- D1 더블탭·핀치 확대를 모두 막는다. 실사용 중 화면이 밀리는 불편이 접근성 이점보다 크다는 사용자 결정 (2026-12-04). common-mobile-base.md의 "핀치 줌 허용" 결정을 이 스펙이 대체한다
- D2 원인 진단: 라이브 사이트를 360/375px로 실측한 결과(홈·모임 기록·모임·세션·공유 카드) 가로로 넘치는 요소가 없었다 → 480px 고정이 아니라 확대가 원인이다
- D3 페이지 예외 없음 (Push/Fold 차트·핸드 랭킹 포함)
- D4 안드로이드 크롬 접근성의 "강제 확대" 설정을 켠 사용자는 확대될 수 있다. 이건 허용한다

## 완료 조건 (Claude Code가 스스로 검증할 기준)
- [x] 4개 페이지의 viewport 메타가 R2와 같다 — 4개 모두 `maximum-scale=1.0, user-scalable=no`, index.html만 `viewport-fit=cover` 유지
- [x] 4개 페이지에서 html의 computed `touch-action`이 R3 값이다 — 4개 모두 `pan-x pan-y`, 버튼·링크·입력칸은 `manipulation`
- [x] 4개 페이지에 R4 스크립트가 있고 콘솔 에러가 없다 — 합성 이벤트로 확인: 두 손가락 touchmove·gesturestart는 차단, 한 손가락 touchmove·touchend는 통과. 4개 페이지 콘솔 에러 0건
- [x] 375px 에뮬레이션에서 4개 페이지 모두 `scrollWidth == clientWidth` — 4개 모두 375 = 375
- [x] 375px 에뮬레이션에서 바인 + 버튼을 빠르게 3번 누르면 3단계 오른다 — 0 → 30만, 화면 배율 1 유지 (서버에 없는 날짜의 테스트 모임에서 저장을 막고 확인, 실제 데이터 쓰기 없음)
- [x] Push/Fold 설정 영역 가로 스크롤이 그대로 동작한다 — 보유 칩 줄 scrollLeft 447 → 668 이동 확인
- [~] 실기기: 아이폰 사파리 + 홈 화면 앱(PWA)에서 핀치·더블탭 확대가 안 되고 스크롤은 정상
- [~] 실기기: 안드로이드 크롬에서 동일
- [~] 실기기: + 버튼 빠른 연타가 확대 없이 전부 반영

### 검증 메모 (2026-12-04)
- sw.js는 HTML network-first라 캐시 버전을 올리지 않았다 (바뀐 파일이 HTML 4개뿐)
- 입력칸 16px 규칙(R6) 유지 확인 — 딜 계산기 입력칸 16px
- 브라우저 에뮬레이션은 실제 손가락 핀치·더블탭을 재현하지 못한다 → [~] 3개 항목은 실기기 확인 필요

## 제외 범위 (이번에 안 하는 것)
- 글자 크기 키우기 같은 대체 접근성 기능
- 레이아웃 변경 (가로 넘침 없음을 확인함)

## 참고 (관련 파일, 기존 코드, 디자인 톤)
- specs/common-mobile-base.md (핀치 줌 허용 → 이 스펙으로 대체), specs/common-mobile-fixed.md
- index.html의 `input, select, textarea { font-size:16px !important; }` 유지
- sw.js는 HTML network-first라 별도 캐시 버전 변경이 필요한지만 확인
