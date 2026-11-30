importScripts('./portraits.js?v=fix021');
const cacheName = 'pento-dogs-fix021';
const assets = ['./', './index.html', './style.css?v=fix021', './game.js?v=fix021', './engine.js?v=fix021', './i18n.js?v=fix021', './locales.js?v=fix021', './world.js?v=fix021', './explore.js?v=fix021', './native.js?v=fix021', './stages.js?v=fix021', './breeds.js?v=fix021', './icon.svg', './manifest.webmanifest', './icon-192.png', './icon-512.png', './portraits.js?v=fix021', './portrait-view.js?v=fix021',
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
