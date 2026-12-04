// 홀덤메이트 서비스 워커 (specs/common-pwa-performance.md R1)
// - HTML(페이지)·브랜드 색 토큰(/brand/tokens.css): network-first → 실패 시 캐시 (배포가 바로 반영되도록)
// - CDN 라이브러리(Firebase SDK, html2canvas)·아이콘: cache-first
// - Firestore·Firebase Auth 요청은 절대 가로채거나 캐시하지 않는다
//   (아래 isCdnLib / 같은 출처 조건에 걸리지 않는 요청은 브라우저가 직접 처리)
//
// ⚠️ 캐시 구조를 바꾸면 CACHE_VERSION을 올린다 (이전 캐시는 activate 때 삭제됨)
const CACHE_VERSION = 'v4';
const PAGE_CACHE = 'hm-pages-' + CACHE_VERSION;
const STATIC_CACHE = 'hm-static-' + CACHE_VERSION;

// 오프라인에서도 앱 셸이 뜨도록 설치 시 미리 받아 두는 페이지
const PRECACHE_PAGES = [
  '/',
  '/pushfold-chart.html',
  '/hand-ranking.html',
  '/deal-calculator.html',
  '/manifest.webmanifest',
  '/brand/tokens.css'
];
const PRECACHE_STATIC = [
  '/icons/icon-192.png',
  '/icons/icon-512.png',
  '/icons/apple-touch-icon.png',
  '/icons/icon-maskable-512.png',
  '/icons/favicon-32.png',
  '/icons/logo-stacked.png',
  '/icons/logo-horizontal.png',
  '/icons/mark-circle.png'
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const pages = await caches.open(PAGE_CACHE);
    // 하나가 실패해도 나머지는 캐시되도록 개별 처리
    await Promise.all(PRECACHE_PAGES.map(u => pages.add(new Request(u, { cache: 'reload' })).catch(() => {})));
    const stat = await caches.open(STATIC_CACHE);
    await Promise.all(PRECACHE_STATIC.map(u => stat.add(u).catch(() => {})));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keep = [PAGE_CACHE, STATIC_CACHE];
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k.startsWith('hm-') && !keep.includes(k)).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

// CDN 라이브러리: Firebase SDK(gstatic firebasejs), html2canvas(cdnjs)만 허용 목록으로 둔다
function isCdnLib(url) {
  return (url.hostname === 'www.gstatic.com' && url.pathname.startsWith('/firebasejs/')) ||
         (url.hostname === 'cdnjs.cloudflare.com' && url.pathname.startsWith('/ajax/libs/html2canvas/'));
}

function isPageRequest(req, url) {
  return req.mode === 'navigate' ||
         url.pathname === '/' ||
         url.pathname.endsWith('.html') ||
         url.pathname.endsWith('.webmanifest') ||
         url.pathname === '/brand/tokens.css'; // 색을 바꾸면 바로 반영되도록 (specs/common-brand-colors.md R6)
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  if (url.origin === self.location.origin) {
    if (url.pathname === '/sw.js') return;
    if (url.pathname.startsWith('/__/')) return; // Firebase Auth 핸들러 경로는 건드리지 않음
    if (isPageRequest(req, url)) {
      event.respondWith(networkFirst(req));
    } else if (url.pathname.startsWith('/icons/')) {
      event.respondWith(cacheFirst(req));
    }
    return; // 그 외 같은 출처 요청은 브라우저 기본 처리
  }

  if (isCdnLib(url)) {
    event.respondWith(cacheFirst(req));
  }
  // firestore.googleapis.com, identitytoolkit, securetoken, *.firebaseapp.com 등은 가로채지 않음
});

async function networkFirst(req) {
  const cache = await caches.open(PAGE_CACHE);
  try {
    const res = await fetch(req);
    if (res && res.ok) {
      // ?room=… 같은 쿼리는 같은 HTML이므로 쿼리 없는 키로 저장
      cache.put(stripSearch(req.url), res.clone());
    }
    return res;
  } catch (err) {
    const hit = await cache.match(stripSearch(req.url));
    if (hit) return hit;
    throw err;
  }
}

async function cacheFirst(req) {
  const cache = await caches.open(STATIC_CACHE);
  const hit = await cache.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  // <script src>는 no-cors 요청이라 opaque(status 0) 응답도 캐시한다
  if (res && (res.ok || res.type === 'opaque')) cache.put(req, res.clone());
  return res;
}

function stripSearch(href) {
  const u = new URL(href);
  u.search = '';
  u.hash = '';
  return u.href;
}
