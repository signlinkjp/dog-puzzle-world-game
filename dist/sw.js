importScripts('./portraits.js?v=fix006-neutral-through-normal');
const cacheName = 'dog-world-v050-fix006-neutral-through-normal';
const assets = ['./', './index.html', './style.css?v=fix006-neutral-through-normal', './game.js?v=fix006-neutral-through-normal', './engine.js?v=050', './i18n.js?v=050', './locales.js?v=050', './world.js?v=fix006-neutral-through-normal', './explore.js?v=fix006-neutral-through-normal', './native.js?v=050', './stages.js?v=050-fix001-final', './breeds.js?v=050', './icon.svg', './manifest.webmanifest', './icon-192.png', './icon-512.png', './portraits.js?v=fix006-neutral-through-normal', './portrait-view.js?v=fix006-neutral-through-normal',
  ...new Set(Object.values(globalThis.DOG_PORTRAITS).flatMap(asset=>['./'+asset.thumb,'./'+asset.full]))];
self.addEventListener('install', event => event.waitUntil(caches.open(cacheName).then(cache => cache.addAll(assets)).then(() => self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('dog-world-') && key !== cacheName).map(key => caches.delete(key)))).then(() => self.clients.claim())));
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || !event.request.url.startsWith(self.registration.scope)) return;
  const navigation = event.request.mode === 'navigate';
  event.respondWith(navigation
    ? fetch(event.request).catch(() => caches.match('./'))
    : caches.match(event.request).then(response => response || fetch(event.request)));
});
