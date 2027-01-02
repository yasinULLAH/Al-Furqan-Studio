const CACHE_NAME = 'nur-ul-quran-cache-v51';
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

const BYPASS_HOSTS = [
    'broker.emqx.io',
    'test.mosquitto.org',
    'gun-manhattan.herokuapp.com',
    'peerjs.com',
    '0.peerjs.com',
    'everyayah.com',
    'cdn.islamic.network'
];

self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                return Promise.allSettled(
                    APP_SHELL_FILES.map(url =>
                        cache.add(new Request(url, { cache: 'reload' })).catch(() => {})
                    )
                ).then(() => cache.match('./index.html'));
            })
            .then(indexResp => {
                if (!indexResp) {
                    throw new Error('Critical shell index.html not cached');
                }
                return self.skipWaiting();
            })
    );
});

self.addEventListener('activate', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => cache.match('./index.html'))
            .then(hasShell => {
                if (!hasShell) return;
                return caches.keys().then(cacheNames => {
                    return Promise.all(
                        cacheNames.map(cacheName => {
                            if (cacheName.startsWith('nur-ul-quran-cache-') && cacheName !== CACHE_NAME) {
                                return caches.delete(cacheName);
                            }
                        })
                    );
                });
            })
            .then(() => self.clients.claim())
    );
});

self.addEventListener('message', event => {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
});

self.addEventListener('fetch', event => {
    const { request } = event;

    // Only cache safe GET requests
    if (request.method !== 'GET') return;

    let urlObj = null;
    try {
        urlObj = new URL(request.url);
    } catch (e) {
        return;
    }

    if (urlObj.protocol !== 'http:' && urlObj.protocol !== 'https:') return;

    // Maktaba tafsir chunks are cached in IndexedDB by the app itself;
    // keep them out of Cache Storage so we don't store the corpus twice.
    if (urlObj.pathname.indexOf('/data/maktaba/') !== -1 || urlObj.pathname.indexOf('/data/wbw/') !== -1) return;

    // Never intercept or cache live P2P sync brokers or streaming audio servers
    if (BYPASS_HOSTS.some(h => urlObj.hostname === h || urlObj.hostname.endsWith('.' + h))) return;

    // Cache-first (stale-while-revalidate) for HTML navigations so offline reopens work instantly
    if (request.mode === 'navigate') {
        event.respondWith(
            caches.match('./index.html').then(cachedResponse => {
                const refresh = fetch(request)
                    .then(networkResponse => {
                        if (networkResponse && networkResponse.ok && networkResponse.type === 'basic') {
                            const clone = networkResponse.clone();
                            caches.open(CACHE_NAME).then(cache => cache.put('./index.html', clone)).catch(() => {});
                        }
                        return networkResponse;
                    })
                    .catch(() => null);
                if (cachedResponse) {
                    event.waitUntil(refresh);
                    return cachedResponse;
                }
                return refresh.then(networkResponse => {
                    return (networkResponse && networkResponse.ok) ? networkResponse : caches.match('./index.html');
                });
            })
        );
        return;
    }

    // Cache-first with safe OK-response validation for static assets and CDN libraries
    event.respondWith(
        caches.match(request).then(cachedResponse => {
            if (cachedResponse) {
                return cachedResponse;
            }

            return fetch(request).then(networkResponse => {
                if (!networkResponse || !networkResponse.ok || networkResponse.status !== 200) {
                    return networkResponse;
                }
                if (networkResponse.type !== 'basic' && networkResponse.type !== 'cors') {
                    return networkResponse;
                }

                const responseToCache = networkResponse.clone();
                caches.open(CACHE_NAME).then(cache => {
                    cache.put(request, responseToCache).catch(() => {});
                });

                return networkResponse;
            }).catch(() => cachedResponse);
        })
    );
});