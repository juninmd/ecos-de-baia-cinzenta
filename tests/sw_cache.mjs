// Pins the service worker caching rules: only same-origin 2xx responses enter the cache.
import { fileURLToPath, pathToFileURL } from 'node:url'
import { dirname, resolve } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const swPath = resolve(here, '..', 'docs', 'public', 'sw.js')

const handlers = {}
const store = new Map()
const deleted = []
let precached = []
globalThis.self = {
  addEventListener: (type, fn) => { handlers[type] = fn },
  skipWaiting() {},
  clients: { claim() {} },
  location: new URL('https://site.test/'),
  registration: { scope: 'https://site.test/ecos/' },
}
const FAIL_PRECACHE = '/ecos/cidade.jpg'
globalThis.caches = {
  open: async () => ({
    // #563: install usa cache.add por URL (allSettled), não addAll.
    add: async (url) => {
      precached = [...precached, url]
      if (url === FAIL_PRECACHE) throw new TypeError('404 simulado no precache')
      store.set(url, new Response('precache'))
    },
    put: async (req, res) => { store.set(req.url, res) },
    keys: async () => [...store.keys()].map((url) => new Request(url.startsWith('http') ? url : `https://site.test${url}`)),
    delete: async (key) => { const u = typeof key === 'string' ? key : key.url; return store.delete(u) || store.delete(new URL(u).pathname) },
  }),
  keys: async () => ['another-app', 'baia-cinzenta-%2Fecos%2F-v1', 'baia-cinzenta-%2Fother%2F-v1'],
  delete: async (name) => { deleted.push(name); return true },
  match: async (req) => store.get(typeof req === 'string' ? req : req.url),
}
let upstream
globalThis.fetch = async (req) => upstream(req)

await import(pathToFileURL(swPath).href)

// Browsers report same-origin fetches as 'basic' and cross-origin ones as 'cors'.
const withType = (res, type) => Object.defineProperty(res, 'type', { value: type })

async function fetchAndCheckCache(url, makeResponse, init) {
  upstream = async () => makeResponse()
  let pending
  await handlers.fetch({ request: new Request(url, init), respondWith(p) { pending = p } })
  await pending
  await new Promise((r) => setTimeout(r, 20))
  return store.has(url)
}

const cases = [
  ['same-origin 200 is cached', true,
    () => withType(new Response('ok', { status: 200 }), 'basic'), 'https://site.test/capitulo-2'],
  ['same-origin 404 is not cached', false,
    () => withType(new Response('nf', { status: 404 }), 'basic'), 'https://site.test/nao-existe'],
  ['cross-origin 200 is not cached', false,
    () => withType(new Response('x', { status: 200 }), 'cors'), 'https://cdn.other.test/x.js'],
  ['hashed asset miss goes to network and is cached', true,
    () => withType(new Response('js', { status: 200 }), 'basic'), 'https://site.test/ecos/assets/novo.def456.js'],
  // #564: resposta parcial (206), pedido com Range e vídeo nunca entram no cache.
  ['same-origin 206 is not cached', false,
    () => withType(new Response('parcial', { status: 206 }), 'basic'), 'https://site.test/ecos/video.mp4'],
  ['range request is not cached', false,
    () => withType(new Response('ok', { status: 200 }), 'basic'), 'https://site.test/ecos/capitulo-3', { headers: { Range: 'bytes=0-99' } }],
  ['video file is not cached', false,
    () => withType(new Response('ok', { status: 200 }), 'basic'), 'https://site.test/ecos/clipe.mp4'],
]

let failed = 0
let lifecycle
handlers.install({ waitUntil(p) { lifecycle = p } })
await lifecycle
handlers.activate({ waitUntil(p) { lifecycle = p } })
await lifecycle
const expectedPrecache = ['/ecos/', '/ecos/capitulo-1.html', '/ecos/cidade.jpg', '/ecos/manifest.json', '/ecos/offline.html']
if (JSON.stringify(precached) !== JSON.stringify(expectedPrecache) || JSON.stringify(deleted) !== JSON.stringify(['baia-cinzenta-%2Fecos%2F-v1'])) {
  console.error('FAIL scoped precache or cache cleanup', { precached, deleted })
  failed++
} else console.log('PASS scoped precache and cache cleanup')
for (const [name, expected, makeResponse, url, init] of cases) {
  const cached = await fetchAndCheckCache(url, makeResponse, init)
  const pass = cached === expected
  if (!pass) failed++
  console.log(`${pass ? 'PASS' : 'FAIL'} ${name} (cached=${cached})`)
}
// Assets com hash no nome (/assets/) não mudam de conteúdo: servidos do cache sem rede.
{
  const hashed = 'https://site.test/ecos/assets/app.abc123.js'
  store.set(hashed, new Response('cached-bundle'))
  let networkCalls = 0
  upstream = async () => { networkCalls++; return withType(new Response('network-bundle', { status: 200 }), 'basic') }
  let pending
  await handlers.fetch({ request: new Request(hashed), respondWith(p) { pending = p } })
  const body = await (await pending).text()
  const pass = networkCalls === 0 && body === 'cached-bundle'
  if (!pass) failed++
  console.log(`${pass ? 'PASS' : 'FAIL'} hashed asset served from cache (network=${networkCalls}, body=${body})`)
}

// #564: teto de imagens cacheadas — as mais antigas são removidas (FIFO/LRU por inserção).
{
  for (let i = 0; i < 65; i++) {
    await fetchAndCheckCache(`https://site.test/ecos/img${i}.jpg`, () => withType(new Response('img', { status: 200 }), 'basic'))
  }
  await new Promise((r) => setTimeout(r, 50))
  const images = [...store.keys()].filter((u) => /img\d+\.jpg$/.test(u))
  const pass = images.length === 60 && !store.has('https://site.test/ecos/img0.jpg') && store.has('https://site.test/ecos/img64.jpg')
  if (!pass) failed++
  console.log(`${pass ? 'PASS' : 'FAIL'} image cache capped at 60 (images=${images.length})`)
}

process.exit(failed ? 1 : 0)
