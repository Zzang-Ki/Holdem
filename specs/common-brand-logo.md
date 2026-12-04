# 새 브랜드 로고 적용 (앱 아이콘·파비콘·히어로·상단바·공유 미리보기)
상태: 완료

## 목적 (한 줄)
새 HM 로고 4종을 용도별로 나눠 앱 아이콘·파비콘·홈 히어로·공통 상단바·링크 공유 미리보기에 적용하고, 기존 스페이드 SVG 로고를 걷어낸다.

## 사용자 시나리오
1. 사용자가 홈 화면에 홀덤메이트를 설치하면 → 둥근 사각 HM 아이콘이 보인다 (iOS·Android 모두 모서리가 어색하게 비지 않는다)
2. 사용자가 브라우저 탭을 보면 → 탭 아이콘(파비콘)이 HM 아이콘으로 보인다
3. 사용자가 홈에 들어오면 → 히어로에 2줄 로고(Holdem / Mates)가 보인다
4. 사용자가 홈 외 화면(모임 기록·정산·Push/Fold·Hand Ranking·딜 계산기)에 들어가면 → 공통 상단바 가운데에 1줄 로고가 보인다
5. 좁은 화면에서 마스터 로그인 상태라 상단바 공간이 부족하면 → 1줄 로고 대신 원형 HM 마크만 보인다
6. 사용자가 카카오톡에 holdemmates.com 링크를 보내면 → 로고가 들어간 미리보기 이미지·제목·설명이 붙는다

## 요구사항

### R1. 원본 파일 (저장소에 보관만, 페이지에서 직접 쓰지 않음)
| 원본 | 모양 | 용도 |
|---|---|---|
| `brand/source/hm-icon-rounded.png` | 네이비 둥근 사각 + HM | 앱 아이콘, 파비콘 |
| `brand/source/hm-icon-circle.png` | 네이비 원형 + HM | 상단바 좁은 화면용 마크 |
| `brand/source/hm-logo-stacked.png` | 2줄 워드마크 (Holdem / Mates) | 홈 히어로, 공유 미리보기 이미지 |
| `brand/source/hm-logo-horizontal.png` | 1줄 워드마크 (Holdem Mates) | 공통 상단바 |

- 원본은 1254px 안팎·1MB 안팎의 투명 PNG라 페이지에서 그대로 쓰지 않는다. 아래 R2의 파생 파일만 페이지에서 쓴다.

### R2. 파생 파일 생성 (스크립트로 원본에서 만든다)
공통 전처리:
- 원본 투명 영역에 알파 1~32짜리 노이즈 픽셀이 있다(AI 생성 이미지). **알파 32 이하는 0으로 지운 뒤** 실제 그림 영역으로 trim 한다.
- **공식 브랜드 컬러로 다시 칠하기(recolor)**: 원본은 AI 생성이라 색이 공식 팔레트와 조금씩 다르다. 알파 32 초과 픽셀을 아래 '원본 색' 중 가장 가까운 색으로 분류해 RGB만 '공식 색'으로 바꾸고 알파는 그대로 둔다. 리사이즈 전에 원본 해상도에서 한다.
  | 원본 | 원본 색(대략) | 공식 색 |
  |---|---|---|
  | rounded·circle 배경 | `#0F2136` | `#152538` Brand Dark (Midnight Blue) |
  | rounded·circle의 H | `#CFE5FB` | `#DCEEFF` Brand Light (Light Blue) |
  | rounded·circle의 M | `#6AA6E5` | `#76AFE8` Brand Primary (Soft Sky Blue) |
  | stacked·horizontal의 Holdem | `#192B3F` | `#24364B` Brand Secondary (Deep Navy) |
  | stacked·horizontal의 Mates | `#5396E2` | `#76AFE8` Brand Primary (Soft Sky Blue) |
  - '원본 색'은 대략값이므로 스크립트가 원본에서 실제 대표색(최빈색 군집)을 뽑아 매핑한다
  - 꽉 찬 캔버스(maskable·apple-touch)의 바탕색도 `#152538`

| 파생 파일 | 원본 | 크기 | 만드는 법 |
|---|---|---|---|
| `icons/icon-192.png` (덮어쓰기) | rounded | 192×192 | trim 후 정사각 캔버스 중앙 배치, 모서리 투명 유지 |
| `icons/icon-512.png` (덮어쓰기) | rounded | 512×512 | 위와 같음 |
| `icons/icon-maskable-512.png` (신규) | rounded | 512×512 | 네이비로 꽉 찬 캔버스에 rounded를 88% 크기로 중앙 배치 → HM 글자가 중심 반지름 40% 원(안전 영역) 안에 들어와야 함 |
| `icons/apple-touch-icon.png` (덮어쓰기) | rounded | 180×180 | 네이비로 꽉 찬 캔버스에 rounded를 100% 크기로 배치 — **투명 픽셀 0개** (iOS가 모서리를 직접 깎으므로 투명 모서리가 있으면 검은/흰 테두리가 생김) |
| `icons/favicon-32.png` (신규) | rounded | 32×32 | icon-192와 같은 방식 |
| `favicon.ico` (신규, 저장소 루트) | rounded | 16·32·48 다중 크기 | icon-192와 같은 방식 |
| `icons/mark-circle.png` (신규) | circle | 96×96 | trim 후 정사각 캔버스 중앙 배치 (화면 표시 28px의 3배 이상) |
| `icons/logo-stacked.png` (신규) | stacked | 가로 480px, 세로 비율대로 | trim 후 리사이즈 (화면 표시 160px의 3배) |
| `icons/logo-horizontal.png` (신규) | horizontal | 가로 400px, 세로 비율대로 | trim 후 리사이즈 (화면 표시 132px의 3배) |
| `icons/og-image.png` (신규) | stacked | 1200×630 | 배경 `#FFFFFF`, stacked 로고를 가로 520px로 정중앙 배치 (카카오톡이 가운데를 정사각으로 잘라도 로고가 안 잘리도록) |

- 생성 스크립트는 `brand/build-icons.py` (Python + Pillow)로 저장해 두고, 원본이 바뀌면 다시 돌려 재생성할 수 있게 한다.
- 파생 PNG는 `optimize=True`로 저장. 파일 하나가 50KB를 넘으면(og-image는 150KB) 256색 양자화(`quantize`, 알파 유지)로 줄인다.
- 파생 파일을 전부 `icons/`에 두는 이유: 서비스 워커가 이미 `/icons/`를 cache-first로 처리하므로 라우팅 변경이 필요 없다.

### R3. 앱 아이콘·파비콘·manifest
- `manifest.webmanifest`의 `icons`를 다음으로 교체:
  - `icon-192.png` 192 any / `icon-512.png` 512 any / `icon-maskable-512.png` 512 maskable
- 4개 페이지(`index.html`, `pushfold-chart.html`, `hand-ranking.html`, `deal-calculator.html`) `<head>`에 추가:
  - `<link rel="icon" href="/favicon.ico" sizes="any">`
  - `<link rel="icon" type="image/png" sizes="32x32" href="/icons/favicon-32.png">`
  - 기존 `apple-touch-icon` 링크는 그대로 (파일만 교체됨)
- `theme_color`, `background_color`, `<meta name="theme-color">` 값은 이 스펙에서 바꾸지 않는다 — 다음 스펙 `common-brand-colors.md`에서 한꺼번에 바꾼다

### R4. 홈 히어로 (`index.html`, 홈 화면)
- `.hero-logo` 안의 스페이드 SVG(`.hm-spade`)·워드마크 SVG(`.hm-wordmark`)를 지우고 `<img src="/icons/logo-stacked.png">`로 교체
  - 표시 가로 160px, `width`/`height` 속성 명시(레이아웃 밀림 방지), `alt="Holdem Mates"`, `fetchpriority="high"`
- 히어로 배경·여백·유저영역(`#host-bar`) 위치는 그대로

### R5. 공통 상단바 (홈 외 전 화면)
- `index.html`의 `.hero-banner.hm-topbar` 상태와 나머지 3개 페이지의 `header.hm-topbar`에서 스페이드+워드마크 SVG를 지우고 `<img src="/icons/logo-horizontal.png">`로 교체
  - 표시 가로 132px, `width`/`height` 속성 명시, `alt="Holdem Mates"`
  - 3개 독립 페이지는 기존처럼 `a.hm-brand`(홈 링크) 안에 넣는다
- `index.html`은 같은 `.hero-logo` 안에 stacked·horizontal·circle 이미지 3개를 두고 CSS로 화면 상태별 하나만 보이게 한다
  - 홈: stacked만 / 상단바 상태: horizontal만 / 상단바 상태 + 400px 이하 + 마스터 로그인(`body:not(.not-host)`): circle만 (28×28)
  - 기존 "400px 이하 마스터 로그인 시 워드마크 숨기고 스페이드만" 규칙을 이 규칙으로 대체
- 3개 독립 페이지는 유저영역이 없으므로 circle 전환 규칙 불필요 (horizontal만)
- 상단바 높이(52px)·뒤로가기 버튼·배경은 그대로

### R6. 링크 공유 미리보기 (Open Graph)
4개 페이지 `<head>`에 추가:
- `<meta name="description" content="친구들과 쓰는 홀덤 정산·딜 계산·푸시폴드 차트">`
- `og:type` = `website`, `og:site_name` = `홀덤메이트`
- `og:title` = 각 페이지 `<title>` 값
- `og:description` = 위 description과 같음
- `og:url` = 각 페이지 절대 주소 (`https://holdemmates.com/`, `https://holdemmates.com/pushfold-chart.html` …)
- `og:image` = `https://holdemmates.com/icons/og-image.png` (반드시 절대 주소), `og:image:width` 1200, `og:image:height` 630

### R7. 서비스 워커·정리
- `sw.js`: `CACHE_VERSION`을 지금 값에서 한 단계 올린다 (아이콘이 cache-first라 안 올리면 설치된 앱에 옛 아이콘이 남음)
- `PRECACHE_STATIC`에 추가: `icon-maskable-512.png`, `favicon-32.png`, `logo-stacked.png`, `logo-horizontal.png`, `mark-circle.png` (og-image·favicon.ico는 앱에서 안 쓰므로 제외)
- 옛 아이콘 원본 `icons/icon-source.svg`는 삭제 (git 기록에 남음)
- 페이지에 남은 `.hm-spade`, `.hm-wordmark` 관련 CSS도 함께 정리

## 결정 사항 (2026-12-04 확정)
- D1. 로고 4종 배치: 둥근 사각 = 앱 아이콘·파비콘 / 원형 = 상단바 좁은 화면 마크 / 2줄 = 홈 히어로·공유 이미지 / 1줄 = 공통 상단바
- D2. 로고 이미지 색은 공식 브랜드 컬러 5색에 정확히 맞춘다(R2 recolor). 페이지 CSS 색 교체는 이 스펙이 아니라 `common-brand-colors.md`(작업 큐 다음 순서)에서 한다
- D6. 옛 로고·아이콘 리소스(스페이드 SVG, `icon-source.svg`, 옛 아이콘 PNG)는 보존하지 않고 모두 지운다/덮어쓴다 (git 기록에 남음)
- D3. 로고는 PNG 이미지로 쓴다. SVG 벡터화는 이번 범위가 아니다
- D4. 원본은 `brand/source/`에 보관, 페이지에서 쓰는 파생 파일은 전부 `icons/`에 둔다
- D5. 공유 카드(세션 결과 공유·최종 정산 공유 이미지)에는 이번에 로고를 넣지 않는다

## 완료 조건 (Claude Code가 스스로 검증할 기준)
- [x] R2 표의 파생 파일 10개가 모두 있고, 픽셀 크기가 표와 일치하는지 (Pillow로 출력)
- [x] 파생 PNG 용량: og-image ≤ 150KB, 나머지 각 ≤ 50KB
- [x] `apple-touch-icon.png`의 투명 픽셀이 0개인지 (알파 최솟값 255)
- [x] recolor 결과: 각 파생 로고의 불투명 픽셀 대표색(최빈색)이 위 공식 색과 일치하는지 (스크립트로 출력)
- [x] `icon-maskable-512.png`에서 네이비가 아닌 픽셀(HM 글자)이 전부 중심 반지름 205px(40%) 원 안에 있는지
- [x] `og-image.png`의 가운데 630×630 영역 안에 로고 전체가 들어가는지
- [x] 4개 페이지에 `hm-spade`, `hm-wordmark`, 옛 스페이드 `clipPath` 문자열이 남아 있지 않은지 (grep 0건)
- [x] `manifest.webmanifest`가 JSON으로 파싱되고, icons 3개 경로가 모두 실제 파일인지
- [x] 375px 홈: 2줄 로고가 보이고 히어로 높이가 105~130px 안인지 (변경 전 약 117px)
- [x] 375px 정산 방·Push/Fold·Hand Ranking·딜 계산기: 상단바 높이 52px 유지, 1줄 로고가 가운데 보이고 뒤로가기와 겹치지 않는지
- [x] 360px·375px 정산 방 마스터 로그인 상태: 원형 마크만 보이고 뒤로가기·유저영역과 겹치지 않는지 / 뷰어 상태: 1줄 로고가 보이는지
- [x] 4개 페이지 `<head>`에 favicon 링크 2개, description, og 태그 8개가 있고 `og:image`가 `https://`로 시작하는지
- [x] `sw.js` `CACHE_VERSION`이 한 단계 올라갔고, 로컬 서버로 4개 페이지를 열었을 때 콘솔에 이미지 404가 없는지
- [~] (사용자 확인) iPhone·Android에서 홈 화면 앱을 지웠다가 다시 설치했을 때 새 아이콘이 보이는지
- [~] (사용자 확인) 카카오톡에 링크를 보냈을 때 미리보기 이미지가 뜨는지 — 예전 미리보기가 캐시돼 있으면 카카오 공유 디버거에서 캐시 초기화

## 검증 메모 (2026-12-04)
`python3 brand/build-icons.py` 끝의 검증 리포트(OK 33건, FAIL 0건) + 로컬 정적 서버(127.0.0.1:8765)
- 파생 파일 10개 크기: icon-192 192×192, icon-512 512×512, icon-maskable-512 512×512, apple-touch-icon 180×180, favicon-32 32×32, favicon.ico 16·32·48, mark-circle 96×96, logo-stacked 480×208, logo-horizontal 400×50, og-image 1200×630
- 용량: icon-192 6.0KB, icon-512 16.8KB, maskable 5.6KB, apple-touch 2.7KB, favicon-32 0.9KB, mark-circle 3.2KB, logo-stacked 22.1KB, logo-horizontal 8.8KB, og-image 28.7KB — 전부 한도 안이라 양자화 안 함
- apple-touch-icon 알파 최솟값 255 (투명 픽셀 0개)
- recolor: 원본에서 뽑은 실제 대표색 → 공식 색 — rounded `#0F2136→#152538` `#D0E8FC→#DCEEFF` `#6DA8E9→#76AFE8` / circle `#0E2239` `#D0E8FC` `#65A5E9` / stacked `#192B3F→#24364B` `#5296E2→#76AFE8` / horizontal `#192C3F` `#498FD9`. 파생 PNG 9개와 favicon.ico 32·48px은 공식 색 군집마다 최빈색이 공식 색과 정확히 일치. ico 16px은 H 획이 1px 미만이라 순수한 H 픽셀이 없음(가장 많은 색 `#D9EBFC`) — 판정 제외, 참고로만 출력
- maskable: 네이비 아닌 픽셀 38,576개, 중심에서 가장 먼 픽셀 187.2px ≤ 205px
- og-image: 로고 영역 x 340~860, y 202~428 ⊂ 가운데 630×630(x 285~915)
- 4개 페이지 `hm-spade`·`hm-wordmark`·`clipPath`·`hsp` grep 0건
- manifest JSON 파싱 OK, icons 3개(`icon-192` any / `icon-512` any / `icon-maskable-512` maskable) 모두 200
- 375px 홈: 2줄 로고만 보임(160×69), 히어로 높이 110px
- 375px Push/Fold·Hand Ranking·딜 계산기: 상단바 52px, 1줄 로고(132×17) 가운데(중심 x 188), `a.hm-brand` 안, 뒤로가기(x 12~67)와 안 겹침
- 정산 화면(`index.html` 상단바 상태): 375·360px 모두 높이 52px. 마스터 로그인 상태는 원형 마크만(28×28, 360px에서 x 166~194) — 뒤로가기(x 12~76)·유저영역(x 225~348)과 안 겹침. 뷰어 상태는 1줄 로고(x 114~246), 유저영역(x 274~348)과 안 겹침. 세션 화면(`session-mode`)도 같음
  - 미리보기 환경에서 Firebase CDN이 막혀 화면 전환 JS가 돌지 않아, 화면 상태 클래스(`hm-topbar`·`detail-mode`·`not-host`)와 `#host-bar` 내용을 `renderHostBar`와 같은 마크업으로 직접 넣어 CSS를 확인함
- `sw.js` `CACHE_VERSION` v1 → v2. 4개 페이지·manifest·sw 사전 캐시 목록의 이미지·favicon·og-image 전부 200, 콘솔에 이미지 404 없음 (콘솔의 `ERR_FAILED`는 Firebase CDN 차단 — 변경 전과 같음)

구현 메모
- 리사이즈는 Pillow 기본 RGBA 리사이즈 대신 float로 직접 계산(알파 가중 + 면적 평균 BOX). 원본 그림 속 알파가 254라 기본 리사이즈는 8비트 반올림으로 색이 ±1씩 틀어지고, LANCZOS는 16·32px에서 획 가운데가 공식 색보다 밝아지는(오버슈트) 문제가 있었음
- 꽉 찬 바탕(maskable·apple-touch·og-image)에 합성할 때만 알파 250 이상을 255로 본다. 안 그러면 바탕색이 0.4% 비쳐 공식 색이 1씩 어긋남. 투명 바탕 파일은 원본 알파 그대로
- recolor 대표색은 알파 240 이상 픽셀로만 뽑는다(반투명 가장자리 제외)

## 제외 범위 (이번에 안 하는 것)
- 페이지 CSS 색 교체·색 토큰 정리 (→ `common-brand-colors.md`)
- 로고 SVG 벡터화
- 공유 카드(html2canvas 이미지)에 로고·워터마크 넣기
- 다크 모드용 로고
- 스플래시 화면 커스텀

## 참고
- 관련 파일: `index.html` (`.hero-banner`, `.hero-logo`, `.hm-topbar` 규칙, 400px 이하 마스터 규칙), `pushfold-chart.html`·`hand-ranking.html`·`deal-calculator.html` (`header.hm-topbar`, `a.hm-brand`), `manifest.webmanifest`, `sw.js`, `icons/`
- 관련 스펙: [common-brand-colors.md](common-brand-colors.md) (공식 브랜드 컬러, 다음 순서), [common-nav-header.md](common-nav-header.md) (상단바 구조), [common-pwa-performance.md](common-pwa-performance.md) (서비스 워커 캐시 정책)
- 원본 이미지 투명 영역 노이즈: 알파 1짜리 픽셀이 흩어져 있어 trim 전에 반드시 지워야 실제 크기로 잘린다
