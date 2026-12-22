// App da consultoria: guarda a página para abrir sem internet. Versão muda a cada publicação.
const CACHE = 'consultoria-9357a489ea';
const ARQUIVOS = ['./', './index.html', './manifest.webmanifest', './icone-192.png', './icone-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ARQUIVOS)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('consultoria-') && k !== CACHE && k !== 'consultoria-sdk').map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method === 'GET' && u.origin === 'https://www.gstatic.com' && u.pathname.indexOf('/firebasejs/') === 0) {
    e.respondWith(caches.open('consultoria-sdk').then(k => k.match(e.request).then(r => r || fetch(e.request).then(n => { if (n.ok) k.put(e.request, n.clone()); return n; }))));
    return;
  }
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.indexOf('/consultoria/portal') === 0 || u.pathname.indexOf('/consultoria/anim/') === 0) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(k => k.put(e.request, c)); return r; }).catch(() => caches.match(e.request).then(r => r || caches.match('./index.html'))));
});
