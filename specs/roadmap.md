# 홀덤메이트 로드맵
기능 백로그 + 스펙 인덱스. 세부 내용은 각 `specs/*.md` 파일에서 관리하고, 여긴 전체 상태만 한눈에 본다.

## 스펙 목록
| 파일 | 상태 | 한 줄 요약 |
|---|---|---|
| home.md | 완료 | 홈 카드 그리드 전환 + 유저영역(마스터/로그인) 우측 상단 이동 (2026-07-25 배포) |
| hand-ranking.md | 완료 | 169개 스타팅 핸드 세기 순서를 6등급 색 격자로 보여주는 독립 페이지 (2026-07-25 배포) |
| deal-prize-split.md | 완료 | 보유 칩 기준 상금 분배(간편/ICM) 계산기, 독립 페이지 (2026-08-06 배포) |
| room-lock.md | 완료 | 정산 방 잠금/열림 — 익명 인증 도입 + Firestore 보안 규칙으로 마스터 부재 시 참가자 편집 개방 (2026-08-07). ledger-record-keeper.md로 대체됨 (잠금 UI·코드 삭제) |
| common-mobile-base.md | 완료 | 전 페이지 입력칸 16px(iOS 자동 확대 방지)·최소 글자 12px·터치 영역 40px·핀치 줌 허용 (핀치 줌 허용은 common-zoom-disable.md로 대체) |
| ledger-mobile-layout.md | 완료 | 정산 방 상단바 2줄 배치(날짜 깨짐 수정) + 최종 정산 상단 요약 + 하단 툴바 safe-area |
| pushfold-mobile-layout.md | 완료 | 폰에서 설정 변경 시 차트가 바로 보이도록 설정 영역 압축(가로 스크롤) 또는 결과 고정 |
| deal-mobile-input.md | 완료 | 딜 계산기 칩 입력칸 폭 수정(선택자 충돌 추정) + placeholder |
| common-nav-header.md | 완료 | 홈 외 전 화면 공통 얇은 상단바로 뒤로가기/헤더 통일, 큰 로고 반복 제거 |
| common-pwa-performance.md | 완료 | 홈 화면 설치(PWA)·렌더 블로킹 제거·Firestore 캐시·목록 20개씩·새로고침 없는 화면 전환 |
| common-mobile-fixed.md | 완료 | 전 페이지 폰 폭(480px) 한 칸 고정, 데스크톱 레이아웃 제거 |
| ledger-meeting-session.md | 완료 | 모임(로비)/세션 구조 분리, 세션별 핸디·딜러, 남은 칩 즉시 검증, 딜러 수익 비용 분담 제외 |
| ledger-share-cards.md | 완료 | 세션 결과 공유·최종 정산 공유 전용 세로 카드로 이미지 공유 교체 |
| common-brand-logo.md | 완료 | 새 HM 로고 4종 적용, 공식 브랜드 색으로 recolor |
| common-brand-colors.md | 완료 | 공식 브랜드 컬러 5색 + 역할 토큰, brand/tokens.css 단일 원본 |
| common-color-hierarchy.md | 완료 | 스틸 바탕·흰 상단바·버튼 4단계 색 위계, 잠김 배지 비활성, 새 모임 버튼 위치, 더보기 삭제, 결제자 겹침 버그 |
| common-zoom-disable.md | 완료 | 전 페이지 더블탭·핀치 확대 차단(viewport·touch-action·iOS 제스처 차단), 버튼 연타·스크롤 유지 |
| auth-member-login.md | 완료 | 닉네임+비번 회원제, 핸디 관리(승인·연결·비번 초기화 코드·지난 기록 정리), 내가 참가한 모임만 보기 |
| ledger-record-keeper.md | 완료 | 모임별 기록 담당(다중) 지정으로 잠금/열림 대체 — auth-member-login 선행 |
| common-topbar-tidy.md | 완료 | 홈 타이틀 배경 제거, 마스터 라벨 아래 로그아웃(홈), 홈 외 화면 유저영역 숨김, 웹앱 상단 흐림 제거 |
| auth-master-app-login.md | 완료 | 웹앱에서 마스터 로그인 — 구글 계정에 앱용 비번 연결, standalone은 비번 모달 |
| auth-handi-delete.md | 완료 | 핸디 관리에서 핸디 삭제 — 지난 기록엔 이름만 남고 연결 계정은 해제 |
| auth-master-password-only.md | 완료 | 마스터 로그인을 비번 전용으로 통일(구글 제거), 마스터 판정을 uid로(클라이언트·보안 규칙), 비번 재설정 메일 — auth-master-app-login 결정 일부 대체 |
| ledger-personal-stats.md | 완료 | 내 통계(타일)·마스터 전체 핸디 통계 표 — 비용 전·딜러 수익 제외 게임 결과 기준, 기간 전체/연 단위 |
| ledger-stats-drilldown.md | 완료 | "통계"→"전적" 이름 변경 + 마스터가 전체 전적 표에서 이름을 눌러 그 핸디의 전적 화면 보기 |

## 작업 큐 (Claude Code는 위에서부터 하나씩 진행)
"작업 큐 다음 거 진행해줘"라는 요청을 받으면, 아래 표에서 상태가 "대기"인 첫 줄 하나만 진행한다.

| 순서 | 스펙 | 브랜치 | 상태 | 비고 |
|---|---|---|---|---|
| 1 | common-pwa-performance.md | feature/pwa-performance | 완료 | PR #7 머지 (2026-12-03) |
| 2 | common-mobile-fixed.md | feature/mobile-fixed | 완료 | PR #8 머지 (2026-12-03) |
| 3 | ledger-meeting-session.md | feature/meeting-session | 완료 | PR #9 머지 (2026-12-04) |
| 4 | ledger-share-cards.md | feature/share-cards | 완료 | PR #10 머지 (2026-12-04) |
| 5 | common-brand-logo.md | feature/brand-logo | 완료 | PR #11 머지 (2026-12-04) |
| 6 | common-brand-colors.md | feature/brand-colors | 완료 | PR #12 머지 (2026-12-04). 백로그 "Push/Fold 차트 팔레트를 홈 화면과 통일"은 이 스펙으로 해결 |
| 7 | common-color-hierarchy.md | feature/color-hierarchy | 완료 | PR #13 머지 (2026-12-04) |
| 8 | common-zoom-disable.md | feature/zoom-disable | 완료 | PR #14 머지 (2026-12-04) |
| 9 | auth-member-login.md | feature/member-login | 완료 | PR #15 머지 (2026-12-04). 콘솔 작업(이메일 로그인·색인·규칙 배포)은 사용자 수동 |
| 10 | ledger-record-keeper.md | feature/record-keeper | 완료 | PR #16 머지 (2026-12-04). 콘솔 규칙 게시 완료 (사용자) |
| 11 | common-topbar-tidy.md | feature/topbar-tidy | 완료 | PR #17 머지 (2026-12-04). 웹앱 상단 흐림은 사용자 실기기 확인 대기 |
| 12 | auth-master-app-login.md | feature/master-app-login | 완료 | PR #18 머지 (2026-12-04). 콘솔 작업 없음. 마스터 실제 로그인 확인은 사용자 |
| 13 | auth-handi-delete.md | feature/handi-delete | 완료 | PR #19 머지 (2026-12-04). 가짜 데이터로 검증, 실제 삭제 확인은 사용자 |
| 14 | auth-master-password-only.md | feature/master-password-only | 완료 | PR #20 머지 (2026-12-04). 콘솔 규칙 게시 완료 (사용자). 처음 비번 설정·실기기 로그인 확인은 사용자 |
| 15 | ledger-personal-stats.md | feature/personal-stats | 완료 | PR #21 머지 (2026-12-08). 가짜 데이터(에뮬레이터)로 검증, 실기기·실제 데이터 확인은 사용자 |
| 16 | ledger-stats-drilldown.md | feature/stats-drilldown | 완료 | PR #22 머지 (2026-12-09). 가짜 데이터(에뮬레이터)로 검증, 실기기·실제 데이터 확인은 사용자 |

### 작업 큐 진행 규칙
- 시작 전: git pull → 앞 순서 항목이 main에 머지됐는지 확인. 머지됐으면 그 항목의 큐 상태를 "완료"로 바꾸고, 안 됐으면 멈추고 사용자에게 알린다
- 진행: 큐 상태 "진행중", 스펙 상태 "개발중"으로 바꾸고 해당 브랜치에서 작업한다
- 스펙의 "결정 사항"은 확정된 내용이다. 스펙에 없는 범위는 넓히지 않고 PR 설명에 제안으로만 남긴다
- 끝: 완료 조건을 하나씩 검증해 스펙 체크박스·검증 메모에 기록한다. 실기기 확인이 필요한 항목은 [~]로 두고 PR 설명 맨 위에 "사용자 확인 필요" 목록으로 적는다
- 스펙 상태 "완료", 이 표의 스펙 목록·큐 상태 "PR 대기"를 같은 PR에서 갱신하고 PR을 올린다
- - PR을 올리면 사용자에게 미리보기(375px 스크린샷)·검증 요약·실기기 확인 항목을 이 대화에서 보여준다 (작업자 = Claude Code, CLAUDE.md 역할 분담 참고)
- 사용자 승인("OK", "머지해줘") 후 작업자가 머지한다 → 큐 상태 "완료"(main 직접 커밋) → holdemmates.com 반영을 확인하고 사용자에게 알린다

## 백로그 (아직 스펙 파일 없음)
- 스트럭쳐 자동 설계 도우미 — 초안
- 홈 화면 최근 게임 카드 노출 — 미정, 논의 중
- 핸드 순서 배열(`ORDER`) 공용 파일(`hand-order.js`) 분리 — 미정, 이 배열을 쓰는 3번째 페이지가 생기면 착수 (현재는 `pushfold-chart.html`이 원본, `hand-ranking.html`이 복제본)
- Hand Ranking 1대1 승률(equity) 표시 — 미정, v1 실사용 후 "고급 정보 접기" 형태로 재검토 (hand-ranking.md 제외 범위)

## 현재 페이지 구성
| 파일 | 역할 |
|---|---|
| `index.html` | 홈(진입점 카드 그리드) + 모임 기록 리스트 + 모임(로비)/세션 정산 화면 |
| `pushfold-chart.html` | Push/Fold 차트 — 핸드 순서 배열 `ORDER`의 SOURCE OF TRUTH |
| `hand-ranking.html` | Hand Ranking — `ORDER` 최종 169개 배열을 복제해 사용 |
| `deal-calculator.html` | 딜 계산기 — 보유 칩 기준 상금 분배(간편/ICM), `index.html`과 코드/데이터 공유 없음 |
| `manifest.webmanifest`, `sw.js`, `icons/` | PWA 설치 정보·서비스 워커(HTML network-first, CDN·아이콘 cache-first)·앱 아이콘 |

## 관리 규칙
- 스펙 파일은 기능 단위로 하나씩 만든다. "확정 → 구현 → 완료" 사이클이 끝난 스펙에 큰 요구사항이 새로 붙으면, 같은 파일을 계속 늘리지 말고 새 파일로 분리한다.
- 아직 "초안" 상태에서 협의 중인 스펙은 새 파일을 만들지 않고 기존 파일을 계속 수정한다.
- 스펙이 "완료"되어도 파일은 삭제하지 않고 보존한다 (추적 기록 목적). 이 표의 상태만 갱신한다.
- 새 스펙 파일이 생기거나 상태가 바뀌면 이 표를 함께 갱신한다.
