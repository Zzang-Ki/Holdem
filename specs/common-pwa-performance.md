# PWA 설치 + 로딩 속도 개선
상태: 완료

## 목적 (한 줄)
홈 화면에 설치해 앱처럼 쓰고, 재실행·화면 이동이 체감상 즉시 되도록 로딩 구조를 정리한다.

## 사용자 시나리오
1. 사용자가 아이폰 사파리/안드로이드 크롬에서 "홈 화면에 추가"하면 → 홀덤메이트 아이콘이 생기고, 누르면 주소창 없이 앱처럼 열린다
2. 사용자가 두 번째로 앱을 열면 → 네트워크를 기다리지 않고 첫 화면이 바로 그려진다
3. 사용자가 홈 → 모임 기록 → 모임으로 이동하면 → 페이지 새로고침(흰 화면) 없이 화면이 바뀐다
4. 사용자가 모임 기록을 열면 → 최근 모임 20개가 먼저 보이고, "더 보기"로 이전 기록을 불러온다
5. 사용자가 잠깐 오프라인이어도 → 마지막으로 본 모임 데이터가 화면에 보인다

## 요구사항
### R1. PWA 설치
- 루트에 `manifest.webmanifest` 추가: name "홀덤메이트", short_name "홀덤메이트", display `standalone`, start_url `/`, background_color `#f4f6fa`, theme_color `#13294B`
- 아이콘: 기존 스페이드 로고 SVG로 192px·512px PNG와 `apple-touch-icon` 180px PNG를 만든다
- 4개 페이지 모두 manifest 링크, `theme-color`, `apple-mobile-web-app-capable` 메타를 넣는다
- 루트에 서비스 워커 `sw.js`를 등록한다
  - HTML: network-first, 실패 시 캐시 (배포가 바로 반영되도록)
  - CDN 라이브러리(Firebase SDK, html2canvas)와 아이콘: cache-first
  - Firestore·Firebase Auth 요청은 절대 캐시하지 않는다

### R2. 렌더 블로킹 제거
- html2canvas는 `<head>`에서 빼고, 공유 버튼을 누를 때 처음 불러온다
- Google Fonts(Noto Sans KR, Montserrat, Poppins)를 제거하고 시스템 폰트 스택을 쓴다: `-apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif`
- Firebase SDK `<script>`를 `<body>` 끝으로 옮겨서, 첫 화면 HTML·CSS가 SDK 로딩을 기다리지 않게 한다

### R3. Firestore 로컬 캐시
- `db.enablePersistence({ synchronizeTabs: true })`를 켠다. 실패하면 경고만 남기고 그대로 진행한다
- 모임 화면은 캐시 데이터로 먼저 그리고, 서버 스냅샷이 오면 갱신한다

### R4. 모임 기록 목록 페이지네이션
- 지금은 열 때마다 `rooms` 전체를 조회한다 → 문서 ID(날짜) 내림차순으로 20개씩 조회한다
- 목록 맨 아래 "더 보기" 버튼으로 다음 20개를 불러온다
- 상단 "총 N회" 표시는 제거한다 (D1)

### R5. 새로고침 없는 화면 전환
- `index.html` 안의 홈 / 모임 기록 / 모임 / 세션 화면은 `history.pushState` + `popstate`로 전환한다
- URL은 지금처럼 공유 가능하게 유지한다: `/`, `?lobby`, `?room=YYYY-MM-DD`, `?room=YYYY-MM-DD&session={id}` (세션 화면은 ledger-meeting-session.md에서 추가)
- 모임을 벗어나면 Firestore `onSnapshot` 구독을 해제한다
- 다른 HTML 페이지(Push/Fold, Hand Ranking, 딜 계산기)로 가는 이동은 기존 링크 그대로 둔다

### R6. 설치된 앱에서 마스터 로그인
- iOS 홈 화면 앱은 사파리와 로그인 저장소가 분리되고, `signInWithPopup`이 실패할 수 있다
- standalone 모드에서는 `signInWithRedirect`를 먼저 시도하고, 실패하면 "마스터 로그인은 사파리에서 해 주세요" 안내를 띄운다 (D2)

## 결정 사항 (2026-12-03 확정 — 사용자가 기본값 일괄 위임)
- D1. 모임 기록 상단 "총 N회"는 제거한다 (전체 개수를 세려면 전체 조회가 필요해서)
- D2. 설치된 앱의 마스터 로그인은 redirect 우선 → 실패 시 사파리 안내

## 완료 조건 (무인 실행 시 스스로 검증할 기준)
- [~] 크롬 DevTools Application 탭에서 manifest 오류가 없고, 설치 가능(installable)으로 표시된다 — 설치 조건(name·short_name·start_url·display standalone·192/512 아이콘·fetch 핸들러 있는 SW·보안 출처)은 스크립트로 모두 확인. 작업 환경 브라우저가 DevTools·설치 프롬프트를 지원하지 않아 Application 탭 표시는 사용자 확인 필요
- [x] 서비스 워커가 등록되고, 오프라인으로 바꿔 새로고침해도 4개 페이지의 앱 셸이 뜬다 — 로컬 서버를 끈 상태에서 `/`, `?lobby`, `?room=…`, Push/Fold, Hand Ranking, 딜 계산기 모두 캐시로 표시
- [x] 두 번째 로드에서 Firebase SDK의 `performance.getEntriesByType('resource')` `transferSize`가 0(캐시)이다 — 0 확인. 단 gstatic이 Timing-Allow-Origin을 안 보내 첫 로드도 0으로 찍히므로, SW 캐시 적중(`workerStart` > 0, 11~17ms, `hm-static-v1`에 3종 저장)을 함께 확인
- [x] 공유 버튼을 누르기 전에는 html2canvas 요청이 없다 — 로드 후 리소스 0건, `loadHtml2canvas()` 호출 시에만 요청·SW 캐시
- [x] 4개 페이지 어디에도 `fonts.googleapis.com` 요청이 없다 — 링크 제거, 웹폰트 이름(Montserrat·Noto Sans KR·Poppins)이 든 font-family 전부 시스템 스택으로 교체
- [x] 서비스 워커 캐시에 `firestore.googleapis.com` 응답이 없다 — 캐시 전체 목록에 googleapis·firebaseapp 항목 0건 (SW가 허용 목록 외 다른 출처 요청은 가로채지 않음)
- [x] 모임 기록 첫 조회가 20개 이하이고, "더 보기"가 다음 20개를 중복 없이 붙인다 — 실데이터 8개라 페이지 크기를 3으로 바꿔 검증: 3 → 6 → 8, 중복 0, 마지막에 버튼 숨김
- [x] 홈 → 모임 기록 → 모임 → 뒤로가기를 할 때 `window`에 심어 둔 테스트 변수가 유지된다 (= 새로고침 없음) — 상단바 ← 목록/← 홈, 브라우저 뒤로/앞으로 모두 유지
- [x] 모임에서 나가면 활성 `onSnapshot` 구독이 0개다 — 방 안 1개, 방→방 이동 시에도 1개, 목록·홈으로 나가면 0개
- [x] Firebase 권한 구조(마스터 쓰기 / 잠김 시 읽기 전용 / 열림 시 편집)와 `firestore.rules`가 그대로다 — rules 무변경, isHost·canEdit·save 로직 무변경. 방을 벗어나면 roomId를 비워 다른 화면에서 저장이 나가지 않음
- [~] 아이폰 실기기에서 설치·실행·마스터 로그인 확인 (사용자에게 요청)

### 검증 메모 (2026-12-03)
- R4 정렬: 문서 ID(`__name__`) 내림차순은 Firestore 복합 색인이 따로 필요해서(콘솔에서 만들어야 함) 문서 ID와 항상 같은 `state.date` 내림차순으로 조회한다. 실데이터 8개 모두 `state.date` = 문서 ID 확인. 생성·저장·날짜 변경·불러오기 경로가 모두 이 값을 맞춰 쓰므로 결과는 같고, 이후 스키마를 바꿀 때(ledger-meeting-session.md) 이 불변식을 유지해야 한다
- R3: `enablePersistence`는 v12 compat에서 "곧 deprecated" 경고만 내고 정상 동작(IndexedDB `firestore/[DEFAULT]/holdem-mates/main` 생성 확인). 방 화면은 localStorage 캐시 → Firestore 캐시 스냅샷 → 서버 스냅샷 순으로 그려진다
- R6: standalone 판별은 `display-mode: standalone` 또는 `navigator.standalone`. redirect 후 돌아왔는데 오류이거나 마스터가 아니면 "마스터 로그인은 사파리에서 해 주세요" 안내 (redirect 전에 sessionStorage 표시를 남겨 판단). 실기기 확인 필요
- 아이콘: 스페이드 로고를 연한 배경(#f4f6fa) 위 60% 크기로 그려 192·512·180px PNG 생성(`icons/icon-source.svg` 원본 보관). 512는 maskable 겸용
- 4개 페이지 `theme-color` 메타를 manifest와 같은 #13294B로 통일 (기존 index·딜 계산기는 #EAF1FC) — 사파리 상단 색이 남색으로 바뀜
- 첫 공유 때는 html2canvas를 내려받는 시간만큼 공유 시트가 늦게 뜬다. iOS에서 공유 시트 대신 다운로드로 넘어가는지 실기기 확인 필요

## 제외 범위 (이번에 안 하는 것)
- 레이아웃 변경 (common-mobile-fixed.md)
- 오프라인 상태의 입력·저장 동기화 보장
- 푸시 알림, 앱스토어 배포
- Firebase modular SDK 전환

## 참고
- 관련 파일: `index.html`(head 스크립트, `renderLobby`, `boot`, `goLobby`/`goHome`/`enterRoom`, `hostLogin`), `pushfold-chart.html`, `hand-ranking.html`, `deal-calculator.html`
- 현재 상태(2026-12-03 확인): `index.html` head에서 html2canvas, Firebase compat 3종, Google Fonts를 렌더 전에 받는다. 화면 이동은 전부 페이지 새로고침이고, 목록은 `db.collection('rooms').get()`으로 전체를 조회한다
