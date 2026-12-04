# 공식 브랜드 컬러 적용 (색 토큰 단일화)
상태: 완료

## 목적 (한 줄)
공식 브랜드 컬러 5색을 `brand/tokens.css` 한 파일에서만 정의하고, 4개 페이지의 옛 색·옛 토큰 이름을 전부 역할 토큰으로 바꾼다.

## 사용자 시나리오
1. 사용자가 어느 페이지에 들어가도 → 같은 브랜드 색(하늘색 주요 버튼, 딥 네이비 글자, 흰 배경)으로 보인다
2. 주요 버튼(정산·공유·저장 등)은 → 하늘색 바탕에 미드나잇 블루 글자로 보이고, 보조 버튼은 → 라이트 블루 바탕으로 보인다
3. 선택된 항목(토글·탭·모드 버튼)은 → 하늘색으로 채워져 한눈에 구분된다
4. 수익/손실 숫자는 → 지금처럼 초록/빨강으로 구분된다
5. 짱기가 나중에 브랜드 색 하나를 바꾸면 → `brand/tokens.css` 한 줄만 고쳐도 전 페이지에 반영된다

## 요구사항

### R1. 색 관리 구조 (3단 레이어)
- **1층 브랜드 색 (공식 5색)**: 브랜드 결정 사항. 값은 이 파일에서만 정의하고, 페이지에서 직접 쓰지 않는다
- **2층 보조 색**: 공식 5색만으로 부족한 회색·상태색·시각화색. 이것도 페이지에서 직접 쓰지 않는다
- **3층 역할 토큰 (`--color-*`)**: 페이지 CSS·JS는 **이 층만** 쓴다. "어떤 색"이 아니라 "어디에 쓰는 색"으로 이름 짓는다
- 예외: 시각화 전용 색(`--viz-*`)은 해당 차트·격자에서만 직접 쓴다

### R2. `brand/tokens.css` 신규 (앱 전체 색의 유일한 원본)
아래 내용으로 만든다. 역할 토큰이 더 필요하면 3층에만 추가하고 PR 설명에 적는다 (1·2층 값은 바꾸지 않는다).

```css
/* 홀덤메이트 브랜드 토큰 — 앱 전체 색의 유일한 원본 (specs/common-brand-colors.md)
   페이지에서는 3층 --color-* 와 시각화 전용 --viz-* 만 쓴다. 색 값(hex/rgb)을 페이지에 직접 쓰지 않는다. */
:root{
  /* ── 1층: 공식 브랜드 컬러 (값 변경 = 브랜드 결정) ── */
  --brand-primary:   #76AFE8; /* Soft Sky Blue  — 대표 색, 주요 버튼, 선택 상태, 강조 요소 */
  --brand-dark:      #152538; /* Midnight Blue  — 앱 아이콘, 다크 배경, 주요 버튼의 글자 */
  --brand-secondary: #24364B; /* Deep Navy      — Holdem 로고, 주요 텍스트, 타이틀 */
  --brand-light:     #DCEEFF; /* Light Blue     — 보조 버튼, 선택 영역, 강조 배경 */
  --neutral-white:   #FFFFFF; /* Pure White     — 기본 배경, 카드, 콘텐츠 영역 */

  /* ── 2층: 보조 색 ── */
  --neutral-muted:   #5B6B7F; /* 보조 글자 (흰 배경 대비 5.4:1) */
  --neutral-line:    #D3DEEA; /* 구분선·카드 테두리 */
  --neutral-subtle:  #F3F7FB; /* 입력칸·비활성·옅은 면 */
  --status-positive: #0F7A50;  --status-positive-soft: #EAF5EE; /* 수익·완료 */
  --status-negative: #B92F3E;  --status-negative-soft: #FDEAEC; /* 손실·오류·삭제 */
  --status-warning:  #7A5200;  --status-warning-soft:  #FFF3D6; /* 누락·주의 안내 */

  /* ── 3층: 역할 토큰 (페이지는 이것만 쓴다) ── */
  --color-bg:             var(--neutral-white);   /* 페이지 바탕 */
  --color-surface:        var(--neutral-white);   /* 카드·콘텐츠 영역 */
  --color-surface-subtle: var(--neutral-subtle);  /* 입력칸·비활성·접힌 영역 */
  --color-surface-accent: var(--brand-light);     /* 강조 배경·선택 영역 */
  --color-dark:           var(--brand-dark);      /* 다크 배경 */
  --color-text:           var(--brand-secondary); /* 본문·타이틀·강조 글자 */
  --color-text-muted:     var(--neutral-muted);   /* 보조 설명 */
  --color-text-inverse:   var(--neutral-white);   /* 다크 배경 위 글자 */
  --color-line:           var(--neutral-line);    /* 테두리·구분선 */
  --color-primary:        var(--brand-primary);   /* 주요 버튼 바탕·선택 상태 채움·강조 요소 */
  --color-on-primary:     var(--brand-dark);      /* 주요 버튼·선택 상태 위 글자 */
  --color-secondary:      var(--brand-light);     /* 보조 버튼 바탕 */
  --color-on-secondary:   var(--brand-secondary); /* 보조 버튼 글자 */
  --color-focus:          var(--brand-primary);   /* 포커스 링 */
  --color-positive:       var(--status-positive);
  --color-positive-soft:  var(--status-positive-soft);
  --color-negative:       var(--status-negative);
  --color-negative-soft:  var(--status-negative-soft);
  --color-warning:        var(--status-warning);
  --color-warning-soft:   var(--status-warning-soft);
  --shadow-card:          0 1px 3px rgba(21, 37, 56, .08); /* Midnight Blue 기반 그림자 */
  --overlay:              rgba(21, 37, 56, .45);           /* 모달 뒤 어둡게 */

  /* ── 시각화 전용 (해당 차트에서만) ── */
  --viz-push:      var(--brand-primary);   /* Push/Fold: 올인·콜 칸 */
  --viz-on-push:   var(--brand-dark);
  --viz-fold:      var(--neutral-subtle);  /* Push/Fold: 폴드 칸 */
  --viz-on-fold:   var(--neutral-muted);
  --viz-rarity-0:  #E53E3E; /* 신화 — Hand Ranking 6등급 색은 게임식 레어리티 관례라 그대로 유지 */
  --viz-rarity-1:  #F97316; /* 전설 */
  --viz-rarity-2:  #A855F7; /* 영웅 */
  --viz-rarity-3:  #3B82F6; /* 희귀 */
  --viz-rarity-4:  #10B981; /* 고급 */
  --viz-rarity-5:  #9CA3AF; /* 일반 */
}
```

### R3. 페이지 적용 (4개 페이지 전부)
- 각 페이지 `<head>`에서 자체 `<style>`보다 **앞에** `<link rel="stylesheet" href="/brand/tokens.css">`
- 각 페이지 `:root`의 옛 색 변수(`--bg`, `--bg-card`, `--bg-elev`, `--felt`, `--gold`, `--gold-soft`, `--red`, `--green`, `--share`, `--share-dark`, `--text`, `--text-dim`, `--border`, `--deal`, `--navy`, `--navy-deep`, `--teal*`, `--green*`, `--cream`, `--card`, `--ink*`, `--fold*`, `--line`, `--t0`~`--t5`)를 **전부 삭제**하고 사용처를 역할 토큰으로 바꾼다. 색이 아닌 변수(`--pad-x`, `--radius`, `--logo-gap` 등)는 페이지에 그대로 둔다
- CSS·인라인 style·JS에 남은 색 값(hex, `rgb()`, `rgba()`)을 전부 역할 토큰으로 바꾼다
  - JS에서 색이 필요하면(`html2canvas`의 `backgroundColor`, 동적 스타일 등) `getComputedStyle(document.documentElement).getPropertyValue('--color-…')`로 읽는다
- 이름에 옛 색 이름이 들어간 클래스는 역할 이름으로 바꾼다: 예) `.btn-gold` → `.btn-primary`, `hand-ranking.html`의 `.ink` → 용도에 맞는 이름. HTML·JS의 사용처도 함께 바꾼다

### R4. 옛 색 → 새 역할 매핑 기준
| 옛 용도 | 새 토큰 |
|---|---|
| 페이지 바탕(`--bg` `#f4f6fa`, `--cream`) | `--color-bg` (흰색) |
| 카드(`--bg-card`, `--card`) | `--color-surface` + 테두리 `--color-line` (바탕·카드가 둘 다 흰색이라 테두리로 구분) |
| `--bg-elev`, `--fold` 등 옅은 면 | `--color-surface-subtle` |
| 옛 파랑(`--gold`, `--gold-soft`)·청록(`--teal*`)·갈색(`--deal`)·공유 초록(`--share*`)을 **바탕/채움**으로 쓴 곳 (주요 버튼, 활성 모드 버튼, 공유 버튼) | `--color-primary` + 글자 `--color-on-primary` |
| 같은 색들을 **글자색**으로 쓴 곳 (뒤로가기 글자, 링크, 강조 숫자, 합계) | `--color-text` (+ 굵게) — **하늘색을 글자색으로 쓰지 않는다** (D2) |
| 같은 색들을 **테두리**로 쓴 곳 | 선택·포커스 상태면 `--color-primary`, 일반이면 `--color-line` |
| 보조 버튼·선택 영역 배경 | `--color-secondary` / `--color-surface-accent` + 글자 `--color-on-secondary` |
| 본문 글자(`--text`, `--ink`, `--navy`) | `--color-text` |
| 흐린 글자(`--text-dim`, `--ink-soft`, `#5d6680`) | `--color-text-muted` |
| 테두리(`--border`, `--line`, `#dfe5f0`) | `--color-line` |
| 수익·완료(초록 계열) / 손실·오류(빨강 계열) / 누락·주의(`#fff3d6`·`#7a5200`) | `--color-positive(-soft)` / `--color-negative(-soft)` / `--color-warning(-soft)` |
| Push/Fold 차트 올인·콜 칸 / 폴드 칸 | `--viz-push` + `--viz-on-push` / `--viz-fold` + `--viz-on-fold` |
| Hand Ranking 6등급 색(`--t0`~`--t5`) | `--viz-rarity-0` ~ `--viz-rarity-5` |
| 홈 히어로·공통 상단바 배경(파랑 그라데이션) | `--color-bg` 흰색 + 아래 테두리 `--color-line` (그라데이션 삭제) |
| hover 색 | 새 색을 만들지 않고 `filter: brightness(.95)` 또는 테두리 강조로 처리 |

### R5. 색 변수를 못 쓰는 곳 (예외 — 공식 값을 직접 적는다)
- 4개 페이지 `<meta name="theme-color">` → `#FFFFFF`
- `manifest.webmanifest`의 `theme_color`, `background_color` → `#FFFFFF`
- `brand/build-icons.py` 안의 색 상수 (로고 스펙에서 만든 스크립트)
- 위 3곳 외에는 색 값을 직접 쓰지 않는다

### R6. 서비스 워커
- `sw.js` `PRECACHE_PAGES`(network-first 목록)에 `/brand/tokens.css` 추가, fetch 처리에서 `/brand/tokens.css`도 network-first로 처리 (색을 바꾸면 바로 반영되도록)
- `CACHE_VERSION`을 한 단계 올린다

### R7. 검사 스크립트
- `brand/check-colors.py` 신규: 아래 두 가지를 출력하고, 문제가 있으면 0이 아닌 종료 코드로 끝난다
  1. 4개 HTML 파일에서 R5 예외 외의 색 값(hex·`rgb(`·`rgba(`) 위치 목록
  2. 페이지에서 쓰는 `var(--…)` 중 `tokens.css`나 그 페이지에 정의되지 않은 변수 목록
- 앞으로 색 관련 작업 후 이 스크립트를 돌려 통과시키는 것을 작업 규칙으로 삼는다

## 결정 사항 (2026-12-04 확정)
- D1. 공식 브랜드 컬러는 위 5색. 이름·용도도 위 표 그대로 쓴다
- D2. **Soft Sky Blue는 글자색으로 쓰지 않는다** — 흰 배경 위 대비 2.3:1로 읽기 어렵다. 하늘색은 바탕·채움·테두리·아이콘에만 쓰고, 그 위 글자는 Midnight Blue (대비 6.7:1)
- D3. 페이지 바탕도 흰색(Pure White). 카드는 흰색 + 테두리로 구분한다
- D4. 공유 버튼 전용 초록, 딜 계산기 갈색 등 페이지별 강조색은 없앤다 — 주요 버튼은 전부 Brand Primary
- D5. 수익(초록)·손실(빨강) 색 관례는 유지한다 (공식 5색에 없지만 정산 앱에 꼭 필요한 기능색)
- D6. Hand Ranking 6등급 색은 유지한다 (게임식 레어리티 관례 — 의미를 전달하는 시각화 색)
- D7. 색 원본은 공유 파일 `brand/tokens.css` 하나로 관리한다. `common-nav-header.md` D3("각 파일에 복제")의 예외 — 색 값이 4곳에 복제되면 값이 어긋나는 문제가 다시 생기기 때문

## 완료 조건 (Claude Code가 스스로 검증할 기준)
- [x] `brand/tokens.css`의 1층 5색이 위 값과 정확히 같은지
- [x] 4개 페이지 모두 `<style>`보다 앞에 `tokens.css` 링크가 있는지
- [x] `python3 brand/check-colors.py`가 통과하는지 (R5 예외 외 색 값 0건, 정의 안 된 변수 0건)
- [x] 옛 변수·클래스 이름(`--gold`, `--felt`, `--teal`, `--cream`, `--navy`, `--ink`, `--share`, `--deal`, `--t0`, `btn-gold` 등) grep 0건
- [x] 역할 토큰 대비 검사(스크립트로 출력): `--color-text`/`--color-text-muted`/`--color-positive`/`--color-negative` on `--color-bg`, `--color-on-primary` on `--color-primary`, `--color-on-secondary` on `--color-secondary`, `--color-warning` on `--color-warning-soft` — 모두 4.5:1 이상
- [x] 페이지 CSS에서 `--color-primary`가 `color:` 속성(글자색)에 쓰인 곳이 0건인지 (D2)
- [x] 375px 스크린샷 확인: 홈, 모임 기록, 모임(로비), 세션, 최종 정산, Push/Fold(Push·Call 모드), Hand Ranking, 딜 계산기(간편·ICM) — 안 보이거나 흐린 글자, 배경과 구분 안 되는 카드·버튼이 없는지
- [x] 세션 결과 공유·최종 정산 공유 카드 캡처 이미지도 새 색으로 나오는지 (html2canvas가 CSS 변수를 제대로 읽는지)
- [x] `manifest.webmanifest`·`theme-color` 값이 `#FFFFFF`, `sw.js` CACHE_VERSION이 올라갔고 `tokens.css`가 network-first인지
- [~] (사용자 확인) 실기기에서 전체 색감·주요 버튼 가독성

## 검증 메모 (2026-12-04)
`python3 brand/check-colors.py` 통과 + 로컬 정적 서버 375px (실제 모임 2026-09-27을 뷰어로 열람, Firestore 쓰기 함수를 막아 두고 확인 — 쓰기 0회)
- `brand/tokens.css` 1층 5색: `#76AFE8` `#152538` `#24364B` `#DCEEFF` `#FFFFFF` — 표와 같음
- 4개 페이지 모두 `<link rel="stylesheet" href="/brand/tokens.css">`가 첫 `<style>`보다 앞
- check-colors: R5 예외 외 색 값 0건(작업 전 263건), 정의 안 된 변수 0건, `color: var(--color-primary)` 0건
- 옛 변수·클래스 이름(`--gold` `--felt` `--teal` `--cream` `--navy` `--ink` `--share` `--deal` `--t0`~`--t5` `--bg*` `--text-dim` `--border` `--red` `--green` `--fold*` `--line` `--card` `btn-gold` `.ink`) grep 0건
- 대비: text 12.32, text-muted 5.45, positive 5.36, negative 5.93 (흰 바탕), on-primary/primary 6.70, on-secondary/secondary 10.40, warning/warning-soft 6.28 — 모두 4.5:1 이상
- 375px 스크린샷: 홈, 모임 기록, 모임(로비), 세션, 최종 정산, Push/Fold(Push·Call), Hand Ranking(등급 6색·백분위 농도·하이라이트·선택 정보), 딜 계산기(간편·정밀). 흐린 글자·바탕과 안 구분되는 카드·버튼 없음
  - 처음 확인 때 모임 기록의 교대 카드(하늘색)와 요일 배지(하늘색)가 같은 색이라 배지가 묻힘 → 교대 카드를 흰색/옅은 회색으로, 잠김 배지는 테두리형으로 바꿔 해결
- 공유 카드: 세션 결과·최종 정산 PNG(780px 폭)의 색 빈도 상위가 `#FFFFFF` `#F3F7FB` `#EAF5EE` `#D3DEEA` `#24364B` `#5B6B7F` `#0F7A50` `#B92F3E` — 전부 새 토큰 값. 캡처 바탕은 `getComputedStyle`로 `--color-surface-subtle`을 읽음
- `manifest.webmanifest` theme/background `#FFFFFF`, 4개 페이지 `theme-color` `#FFFFFF`, `sw.js` CACHE_VERSION v2 → v3, `/brand/tokens.css`를 PRECACHE_PAGES에 넣고 network-first로 처리
  - 미리보기 창에서는 서비스 워커 등록 자체가 안 됨(main의 sw.js도 같음) — 실기기에서 확인 필요

구현 메모
- 3층에 새 역할 토큰은 추가하지 않음
- Hand Ranking 백분위 농도: 옛 청록 `rgba()` 대신 `color-mix(in srgb, var(--color-primary) N%, var(--color-surface))`. 어느 농도에서도 진한 글자(`--color-on-primary`)를 씀
- Hand Ranking `.ink`(밝은 칸의 진한 글자) → `.dark-text`, TIERS의 `ink` → `darkText`, 쓰지 않던 `hex` 필드 삭제
- Push/Fold: 호출하는 곳이 없던 `buildChips`의 `tealStyle` 인자(`.teal` 클래스, CSS 없음) 삭제
- 홈 카드 아이콘의 카드별 색(`color` 필드·인라인 style) 삭제 → CSS에서 전부 `--color-primary` (D4)
- 하늘색 위 흰 글자가 되던 곳(`.btn-action-share`는 빨강 `.btn-action`의 흰 글자를 물려받음)에 `--color-on-primary`를 따로 지정
- 제목의 강조 단어(Push·Fold·Ranking)는 글자색 규칙(R4)대로 `--color-text` — 색으로 구분하지 않음
- 어두운 변형 색으로 바꾸던 hover는 `filter: brightness(.95)` (R4)

## 제외 범위 (이번에 안 하는 것)
- 다크 모드
- 폰트·간격·모서리 등 색 외 디자인 토큰
- 레이아웃·컴포넌트 구조 변경 (색만 바꾼다)
- 로고 이미지 (→ `common-brand-logo.md`, 앞 순서)

## 참고
- 관련 파일: `index.html`, `pushfold-chart.html`, `hand-ranking.html`, `deal-calculator.html`, `manifest.webmanifest`, `sw.js`
- 관련 스펙: [common-brand-logo.md](common-brand-logo.md) (앞 순서 — 옛 로고 SVG가 먼저 지워져 있어야 색 값 검사가 깔끔하다), [common-nav-header.md](common-nav-header.md)
- 백로그의 "Push/Fold 차트 팔레트를 홈 화면과 통일" 항목은 이 스펙으로 해결된다 → 완료 시 roadmap 백로그에서 지운다
- 대비 계산 공식: WCAG 2.1 상대 휘도 기준 (본문 4.5:1 이상)
