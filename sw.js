/* Service worker: يخزّن كل حاجة عشان التطبيق يفتح من غير نت */
const VERSION = 'nihongo-v56';

const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './days.json',
  './words.json',
  './media.js',
  './w.js',
  './s.js',
  './icon.svg',
  './v-daijoubu.js',
  './v-sugoi.js',
  './v-hontou.js',
  './v-nani.js',
  './v-ganbatte.js',
  './v-chottomatte.js',
  './v-yabai.js',
  './d3v_1.js',
  './d3v_2.js',
  './d3v_3.js',
  './d3v_4.js',
  './d3v_5.js',
  './d3v_6.js',
  './d3v_7.js',
  './d3v_8.js',
  './d3v_9.js',
  './d3v_10.js',
  './d3v_11.js',
  './d3v_12.js',
  './d3v_13.js',
  './d3v_14.js',
  './d3v_15.js',
  './d3v_16.js',
  './d2v_1.js',
  './d2v_2.js',
  './d2v_3.js',
  './d2v_4.js',
  './d2v_5.js',
  './d2v_6.js',
  './d2v_7.js',
  './d2v_8.js',
  './d2v_9.js',
  './d2v_10.js',
  './d2v_11.js',
  './d2v_12.js',
  './d2v_13.js',
  './d2v_14.js',
  './d2v_15.js',
  './d2v_16.js',
  './d2v_17.js',
  './d2v_18.js',
  './d2v_19.js',
  './d2v_20.js',
  './d2v_21.js',
  './d2v_22.js',
  './d4v_1.js',
  './d4v_2.js',
  './d4v_3.js',
  './d4v_4.js',
  './d4v_5.js',
  './d4v_6.js',
  './d4v_7.js',
  './d4v_8.js',
  './d5v_1.js',
  './d5v_2.js',
  './d5v_3.js',
  './d5v_4.js',
  './d5v_5.js',
  './d5v_6.js',
  './d5v_7.js',
  './d5v_8.js',
  './d5v_9.js',
  './d5v_10.js',
  './d5v_11.js',
  './d5v_12.js',
  './d5v_13.js',
  './d2_9.js',
  './d2_1_v29.js',
  './d3_1_v29.js',
  './d4_1_v29.js',
  './d5_1_v29.js',
  './d6_1.js',
  './d6v_1.js',
  './d6v_2.js',
  './d6v_3.js',
  './d6v_4.js',
  './d6v_5.js',
  './d6v_6.js',
  './d6v_7.js',
  './d6v_8.js',
  './d6v_9.js',
  './d6v_10.js',
  './d6v_11.js',
  './d6v_12.js',
  './d6v_13.js',
  './d6v_14.js',
  './d6v_15.js',
  './d6v_16.js',
  './d7_1.js',
  './d7v_1.js',
  './d7v_2.js',
  './d7v_3.js',
  './d7v_4.js',
  './d7v_5.js',
  './d7v_6.js',
  './d7v_7.js',
  './d7v_8.js',
  './d7v_9.js',
  './d7v_10.js',
  './d7v_11.js',
  './d7v_12.js',
  './d7v_13.js',
  './d7v_14.js',
  './d7v_15.js',
  './d7v_16.js',
  './d7v_17.js',
  './d7v_18.js',
  './d7v_19.js',
  './d7v_20.js',
  './d7v_21.js',
  './d7v_22.js',
  './d7v_23.js',
  './d8_1.js',
  './d8v_1.js',
  './d8v_2.js',
  './d8v_3.js',
  './d8v_4.js',
  './d8v_5.js',
  './d8v_6.js',
  './d8v_7.js',
  './d8v_8.js',
  './d8v_9.js',
  './d8v_10.js',
  './d9_1.js',
  './d9v_1.js',
  './d9v_2.js',
  './d9v_3.js',
  './d9v_4.js',
  './d9v_5.js',
  './d9v_6.js',
  './d9v_7.js',
  './d9v_8.js',
  './d9v_9.js',
  './d9v_10.js',
  './d9v_11.js',
  './d9v_12.js',
  './d10_1.js',
  './d10v_1.js',
  './d10v_2.js',
  './d10v_3.js',
  './d10v_4.js',
  './d10v_5.js',
  './d10v_6.js',
  './d10v_7.js',
  './d10v_8.js',
  './d10v_9.js',
  './d10v_10.js',
  './d10v_11.js',
  './d11_1.js',
  './d11v_1.js',
  './d11v_2.js',
  './d11v_3.js',
  './d11v_4.js',
  './d11v_5.js',
  './d11v_6.js',
  './d11v_7.js',
  './d11v_8.js',
  './d11v_9.js',
  './d11v_10.js',
  './d11v_11.js',
  './d11v_12.js',
  './d11v_13.js',
  './d11v_14.js',
  './d11v_15.js',
  './d11v_16.js',
  './d11v_17.js',
  './d11v_18.js',
  './d11v_19.js',
  './d12_1.js',
  './d12v_1.js',
  './d12v_2.js',
  './d12v_3.js',
  './d12v_4.js',
  './d12v_5.js',
  './d12v_6.js',
  './d12v_7.js',
  './d12v_8.js',
  './d12v_9.js',
  './d12v_10.js',
  './d12v_11.js',
  './d12v_12.js',
  './d12v_13.js',
  './d12v_14.js',
  './d12v_15.js',
  './d12v_16.js',
  './d12v_17.js',
  './d12v_18.js',
  './d13_1.js',
  './d13v_1.js',
  './d13v_2.js',
  './d13v_3.js',
  './d13v_4.js',
  './d13v_5.js',
  './d13v_6.js',
  './d13v_7.js',
  './d13v_8.js',
  './d13v_9.js',
  './d13v_10.js',
  './d14_1.js',
  './d14v_1.js',
  './d14v_2.js',
  './d14v_3.js',
  './d14v_4.js',
  './d14v_5.js',
  './d14v_6.js',
  './d14v_7.js',
  './d14v_8.js',
  './d14v_9.js',
  './d14v_10.js',
  './d14v_11.js',
  './d14v_12.js',
  './d15_1.js',
  './d15v_1.js',
  './d15v_2.js',
  './d15v_3.js',
  './d15v_4.js',
  './d15v_5.js',
  './d15v_6.js',
  './d15v_7.js',
  './d15v_8.js',
  './d15v_9.js',
  './d15v_10.js',
  './d15v_11.js',
  './d15v_12.js',
  './d15v_13.js',
  './d15v_14.js',
  './d15v_15.js',
  './d15v_16.js',
  './d15v_17.js',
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

  const isDoc = req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('/index.html');
  const isWords = url.pathname.endsWith('/words.json') || url.pathname.endsWith('/days.json');

  // الصفحة والكلمات: هات الجديد من النت لو فيه نت، وارجع للكاش لو مفيش
  if (isDoc || isWords) {
    const key = url.pathname.endsWith('/days.json') ? './days.json' : (url.pathname.endsWith('/words.json') ? './words.json' : './index.html');
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put(key, copy));
          return res;
        })
        .catch(() => caches.match(key))
    );
    return;
  }

  // الأصوات والصور: من الكاش الأول (سريع + يشتغل أوفلاين)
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
