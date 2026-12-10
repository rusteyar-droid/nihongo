/* Service worker: يخزّن كل حاجة عشان التطبيق يفتح من غير نت */
const VERSION = 'nihongo-v2';

const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './words.json',
  './media.js',
  './icon.svg'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(VERSION)
      .then((c) => c.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // words.json: هات الجديد من النت لو فيه نت، وارجع للكاش لو مفيش
  if (url.pathname.endsWith('/words.json')) {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put('./words.json', copy));
          return res;
        })
        .catch(() => caches.match('./words.json'))
    );
    return;
  }

  // الباقي: من الكاش الأول (سريع + يشتغل أوفلاين)
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => {
      if (hit) return hit;
      return fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(VERSION).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match('./index.html'));
    })
  );
});
