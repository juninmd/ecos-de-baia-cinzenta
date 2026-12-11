/// <reference lib="webworker" />

const sw = self as unknown as ServiceWorkerGlobalScope;

// Service Worker for Ecos de Baía Cinzenta PWA
// v3: precache tolerante a 404 isolado e fim do cache de respostas 206/Range/vídeo (#563, #564)
const CACHE_VERSION = 'v3';
const scope = new URL(sw.registration.scope);
const scopedPath = (path: string): string => new URL(path, scope).pathname;
const CACHE_PREFIX = `baia-cinzenta-${encodeURIComponent(scope.pathname)}-`;
const CACHE_NAME = `${CACHE_PREFIX}${CACHE_VERSION}`;
const OFFLINE_URL = scopedPath('offline.html');

const PRECACHE_ASSETS = [
  scopedPath(''),
  scopedPath('capitulo-1.html'),
  scopedPath('cidade.jpg'),
  scopedPath('manifest.json'),
  OFFLINE_URL
];

async function installWorker(): Promise<void> {
  const cache = await caches.open(CACHE_NAME);
  // Um 404 isolado no precache não pode abortar a instalação inteira do SW:
  // cada URL entra sozinha e as falhas só são registradas.
  const results = await Promise.allSettled(PRECACHE_ASSETS.map((url) => cache.add(url)));
  for (const [index, result] of results.entries()) {
    if (result.status === 'rejected') {
      console.error(`Falha ao pré-cachear ${PRECACHE_ASSETS[index]}:`, result.reason);
    }
  }
  sw.skipWaiting();
}

const IMAGE_PATH = /\.(jpe?g|png|webp|gif|avif|svg)$/i;
// Sem teto, cada imagem visitada ficava no cache para sempre e podia estourar
// a cota da origem no celular (#564). As mais antigas saem primeiro.
const MAX_CACHED_IMAGES = 60;

async function trimImageCache(cache: Cache): Promise<void> {
  const keys = await cache.keys();
  const images = keys.filter((key) => IMAGE_PATH.test(new URL(key.url).pathname));
  const excess = images.length - MAX_CACHED_IMAGES;
  for (const stale of images.slice(0, Math.max(0, excess))) {
    await cache.delete(stale);
  }
}

async function updateCache(request: Request, response: Response): Promise<void> {
  try {
    const cache = await caches.open(CACHE_NAME);
    await cache.put(request, response);
    if (IMAGE_PATH.test(new URL(request.url).pathname)) {
      await trimImageCache(cache);
    }
  } catch (error) {
    console.error('Falha ao atualizar o cache:', error);
  }
}

sw.addEventListener('install', (event: ExtendableEvent) => {
  event.waitUntil(installWorker());
});

async function activateWorker(): Promise<void> {
  const cacheNames = await caches.keys();
  await Promise.all(
    cacheNames.filter(name => name.startsWith(CACHE_PREFIX) && name !== CACHE_NAME).map(name => caches.delete(name))
  );
  sw.clients.claim();
}

sw.addEventListener('activate', (event: ExtendableEvent) => {
  event.waitUntil(activateWorker());
});

async function getOfflineResponse(): Promise<Response> {
  const offlineResponse = await caches.match(OFFLINE_URL);
  if (offlineResponse) {
    return offlineResponse;
  }
  return new Response('Offline', { status: 503 });
}

async function handleNavigationFallback(request: Request): Promise<Response> {
  const isNavigation = request.mode === 'navigate';
  if (!isNavigation) {
    return new Response('Offline', { status: 503 });
  }
  return getOfflineResponse();
}

async function handleFetchFallback(request: Request): Promise<Response> {
  const cachedResponse = await caches.match(request);
  if (cachedResponse) {
    return cachedResponse;
  }
  return handleNavigationFallback(request);
}

// Only same-origin 2xx responses: caching 404/500 or cross-origin bodies poisons the offline fallback.
// 206/`Range` (resposta parcial, ex.: vídeo) e arquivos de vídeo nunca entram:
// `cache.put` rejeita 206 e guardar vídeo estoura a cota sem benefício offline.
function isCacheable(request: Request, response: Response): boolean {
  if (!response.ok || response.status === 206 || response.type !== 'basic') return false;
  if (request.headers.has('range')) return false;
  const url = new URL(request.url);
  if (url.origin !== sw.location.origin) return false;
  if (/\.(mp4|webm|mov|m4v)$/i.test(url.pathname)) return false;
  return true;
}

// O Vite põe hash no nome de /assets/: a mesma URL nunca muda de conteúdo, então o cache serve sem rede
function isImmutableAsset(request: Request): boolean {
  const url = new URL(request.url);
  return url.origin === sw.location.origin && url.pathname.startsWith(scopedPath('assets/'));
}

async function handleFetchEvent(request: Request): Promise<Response> {
  try {
    if (isImmutableAsset(request)) {
      const cached = await caches.match(request);
      if (cached) return cached;
    }

    const response = await fetch(request);

    if (isCacheable(request, response)) {
      // Do not await updateCache, let it run in background to parallelize
      updateCache(request, response.clone());
    }

    return response;
  } catch {
    return handleFetchFallback(request);
  }
}

sw.addEventListener('fetch', (event: FetchEvent) => {
  const isGet = event.request.method === 'GET';
  const isExtension = event.request.url.startsWith('chrome-extension://');
  if (!isGet || isExtension) return;

  event.respondWith(handleFetchEvent(event.request));
});
