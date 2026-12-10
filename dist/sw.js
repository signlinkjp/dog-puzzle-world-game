importScripts('./portraits.js?v=fix024');
const cacheName = 'pento-dogs-fix024';
const assets = ['./', './index.html', './style.css?v=fix024', './game.js?v=fix024', './engine.js?v=fix024', './i18n.js?v=fix024', './locales.js?v=fix024', './world.js?v=fix024', './explore.js?v=fix024', './native.js?v=fix024', './stages.js?v=fix024', './art.js?v=fix024', './breeds.js?v=fix024', './icon.svg', './manifest.webmanifest', './icon-192.png', './icon-512.png', './portraits.js?v=fix024', './portrait-view.js?v=fix024', './three.min.js?v=fix024', './park3d.js?v=fix024',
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
