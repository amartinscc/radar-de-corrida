// Service worker mínimo do quadro de aprovações: permite instalar como app.
// Não guarda nada em cache: o quadro sempre mostra o que está na planilha.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
