const CACHE_NAME = 'nur-ul-quran-cache-v24';
const APP_SHELL_FILES = [
    './',
    './index.html',
    './favicon.png',
    './icon-192.png',
    './icon-512.png',
    './manifest.json',
    './info.csv',
    './pwa-register.js'
];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                return cache.addAll(APP_SHELL_FILES.map(url => new Request(url, { cache: 'reload' })));
            })
            .then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName.startsWith('nur-ul-quran-cache-') && cacheName !== CACHE_NAME) {
                        console.log('[SW] Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        }).then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', event => {
    const { request } = event;

    // Maktaba tafsir chunks are cached in IndexedDB by the app itself;
    // keep them out of Cache Storage so we don't store the corpus twice.
    try {
        if (new URL(request.url).pathname.indexOf('/data/maktaba/') !== -1) return;
    } catch (e) { /* non-URL request (e.g. extension scheme) */ }

    if (request.mode === 'navigate') {
        event.respondWith(
            fetch(request)
            .catch(() => caches.match('./index.html'))
        );
        return;
    }

    event.respondWith(
        caches.match(request).then(cachedResponse => {
            if (cachedResponse) {
                return cachedResponse;
            }

            return fetch(request).then(networkResponse => {
                if (!networkResponse || !networkResponse.url.startsWith('http')) {
                    return networkResponse;
                }

                const responseToCache = networkResponse.clone();
                caches.open(CACHE_NAME).then(cache => {
                    cache.put(request, responseToCache);
                });

                return networkResponse;
            });
        })
    );
});