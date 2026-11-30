importScripts('./portraits.js?v=fix022');
const cacheName = 'pento-dogs-fix022';
const assets = ['./', './index.html', './style.css?v=fix022', './game.js?v=fix022', './engine.js?v=fix022', './i18n.js?v=fix022', './locales.js?v=fix022', './world.js?v=fix022', './explore.js?v=fix022', './native.js?v=fix022', './stages.js?v=fix022', './breeds.js?v=fix022', './icon.svg', './manifest.webmanifest', './icon-192.png', './icon-512.png', './portraits.js?v=fix022', './portrait-view.js?v=fix022',
  ...new Set(Object.values(globalThis.DOG_PORTRAITS).flatMap(asset=>['./'+asset.thumb,'./'+asset.full]))];
self.addEventListener('install', event => event.waitUntil(caches.open(cacheName).then(cache => cache.addAll(assets)).then(() => self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => (key.startsWith('pento-dogs-') || key.startsWith('dog-world-')) && key !== cacheName).map(key => caches.delete(key)))).then(() => self.clients.claim())));
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || !event.request.url.startsWith(self.registration.scope)) return;
  const navigation = event.request.mode === 'navigate';
  event.respondWith(navigation
    ? fetch(event.request).catch(() => caches.match('./'))
    : caches.match(event.request).then(response => response || fetch(event.request)));
});
