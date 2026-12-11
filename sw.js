/* Service worker: يخزّن كل حاجة عشان التطبيق يفتح من غير نت */
const VERSION = 'nihongo-v23';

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
  './a-daijoubu.js',
  './a-sugoi.js',
  './a-hontou.js',
  './a-nani.js',
  './a-chottomatte.js',
  './a-ganbatte.js',
  './a-yabai.js',
  './d2_1.js',
  './d2_2.js',
  './d2_3.js',
  './d2_4.js',
  './d2_5.js',
  './d2_6.js',
  './d2_7.js',
  './d3_1.js',
  './d3_2.js',
  './d3_3.js',
  './d3_4.js',
  './d3_5.js',
  './a-iku.js',
  './a-taberu.js',
  './a-suki.js',
  './a-gomen.js',
  './a-arigatou.js',
  './a-dare.js',
  './a-hayaku.js',
  './a-yamete.js',
  './a-tasukete.js',
  './a-ohayou.js',
  './a-namae.js',
  './a-onegai.js',
  './a-tomodachi.js',
  './a-yatta.js',
  './a-sensei.js',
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
  './d4_1.js',
  './a-sumimasen.js',
  './a-kirei.js',
  './a-itadakimasu.js',
  './a-oyasumi.js',
  './a-uso.js',
  './a-dame.js',
  './a-tadaima.js',
  './a-genki.js',
  './d4v_1.js',
  './d4v_2.js',
  './d4v_3.js',
  './d4v_4.js',
  './d4v_5.js',
  './d4v_6.js',
  './d4v_7.js',
  './d4v_8.js',
  './d5_1.js',
  './d5_2.js',
  './a-ittekimasu.js',
  './a-gochisousama.js',
  './a-hajimemashite.js',
  './a-yoroshiku.js',
  './a-kiwotsukete.js',
  './a-kawaii.js',
  './a-ureshii.js',
  './a-kowai.js',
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
  const isWords = url.pathname.endsWith('/words.json');

  // الصفحة والكلمات: هات الجديد من النت لو فيه نت، وارجع للكاش لو مفيش
  if (isDoc || isWords) {
    const key = isWords ? './words.json' : './index.html';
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
