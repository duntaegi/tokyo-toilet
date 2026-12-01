// 버전을 올리면 새로 받아요
const VERSION = 'toilet-v29';
const TILES = 'toilet-tiles';
const CORE = ['./', 'index.html', 'data.js', 'community.js', 'i18n.js', 'names.en.js', 'names.zh-CN.js', 'names.zh-TW.js', 'terms.en.html', 'privacy.en.html', 'terms.zh-CN.html', 'privacy.zh-CN.html', 'terms.zh-TW.html', 'privacy.zh-TW.html', 'firebase-config.js', 'terms.html', 'privacy.html', 'legal.css', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION && k !== TILES).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

let trimming = false;
async function trimTiles() {
  if (trimming) return; trimming = true;
  const c = await caches.open(TILES), ks = await c.keys();
  for (let i = 0; i < ks.length - 1500; i++) await c.delete(ks[i]);
  trimming = false;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin === location.origin) {
    // 내 파일: 네트워크 먼저, 안 되면 저장본
    // GitHub Pages 는 파일을 10분 동안 폰에 두게 하므로, 매번 새 버전이 있는지 서버에 물어본다(no-cache)
    e.respondWith(fetch(req, {cache: 'no-cache'}).then(r => {
      if (r.ok) { const cp = r.clone(); caches.open(VERSION).then(c => c.put(req, cp)); }
      return r;
    }).catch(() => caches.match(req, {ignoreSearch: true}).then(r => r || caches.match('index.html'))));
  } else if (u.hostname === 'tiles.openfreemap.org' && !/\/styles\//.test(u.pathname)) {
    // 지도 조각: 본 곳은 저장해 두고 오프라인에서도 보이게
    e.respondWith(caches.open(TILES).then(c => c.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok) { c.put(req, r.clone()); trimTiles(); }
      return r;
    }))));
  } else if (/unpkg\.com|cdn\.jsdelivr\.net/.test(u.hostname)) {
    e.respondWith(caches.open(VERSION).then(c => c.match(req).then(hit => hit || fetch(req).then(r => {
      if (r.ok) c.put(req, r.clone());
      return r;
    }))));
  }
});
