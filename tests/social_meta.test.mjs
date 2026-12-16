// Pina as meta tags de compartilhamento: og:image precisa ser URL absoluta.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { deriveDescription, socialMeta, SITE_ORIGIN } from '../docs/.vitepress/social-meta.mjs'

const tagsFor = (ctx) => Object.fromEntries(
  socialMeta(ctx).map(([, attrs]) => [attrs.property ?? attrs.name, attrs.content]),
)

test('capítulo com capa: og:image absoluta e card grande', () => {
  const tags = tagsFor({
    page: 'capitulo-1.md',
    title: 'Capítulo 1: Chuva',
    description: 'Primeiro capítulo',
    pageData: { frontmatter: { image: '/capitulo_1.jpg' } },
  })
  assert.equal(tags['og:image'], `${SITE_ORIGIN}/capitulo_1.jpg`)
  assert.equal(tags['og:url'], `${SITE_ORIGIN}/capitulo-1`)
  assert.equal(tags['og:title'], 'Capítulo 1: Chuva')
  assert.equal(tags['twitter:card'], 'summary_large_image')
})

test('página sem capa: sem og:image e card pequeno', () => {
  const tags = tagsFor({ page: 'arcos.md', title: 'Arcos', description: '', pageData: { frontmatter: {} } })
  assert.equal('og:image' in tags, false)
  assert.equal(tags['twitter:card'], 'summary')
  assert.equal(tags['og:title'], 'Arcos')
})

test('index.md vira a raiz do site', () => {
  const tags = tagsFor({ page: 'index.md', title: 'Início', description: '', pageData: { frontmatter: {} } })
  assert.equal(tags['og:url'], `${SITE_ORIGIN}/`)
})

 test('capa com prefixo do Pages mantém URL social correta', () => {
  const tags = tagsFor({ page: 'capitulo-1.md', title: '', description: '', pageData: { frontmatter: { image: '/ecos-de-baia-cinzenta/capitulo_1.jpg' } } })
  assert.equal(tags['og:image'], `${SITE_ORIGIN}/capitulo_1.jpg`)
})

test('capítulo: canonical sem .html, og:type article e twitter completo', () => {
  const raw = socialMeta({
    page: 'capitulo-1.md',
    title: 'Capítulo 1: Chuva',
    description: 'Primeiro capítulo',
    pageData: { frontmatter: { image: '/capitulo_1.jpg' } },
  })
  const canonical = raw.find(([tag, attrs]) => tag === 'link' && attrs.rel === 'canonical')
  assert.equal(canonical[1].href, `${SITE_ORIGIN}/capitulo-1`)
  const tags = tagsFor({
    page: 'capitulo-1.md',
    title: 'Capítulo 1: Chuva',
    description: 'Primeiro capítulo',
    pageData: { frontmatter: { image: '/capitulo_1.jpg' } },
  })
  assert.equal(tags['og:type'], 'article')
  assert.equal(tags['twitter:title'], 'Capítulo 1: Chuva')
  assert.equal(tags['twitter:description'], 'Primeiro capítulo')
  assert.equal(tags['twitter:image'], `${SITE_ORIGIN}/capitulo_1.jpg`)
  assert.equal('robots' in tags, false)
})

test('home: og:type book e JSON-LD Book; capítulo: JSON-LD Chapter', () => {
  const home = socialMeta({ page: 'index.md', title: 'Início', description: 'A obra', pageData: { frontmatter: {} } })
  assert.equal(tagsFor({ page: 'index.md', title: 'Início', description: 'A obra', pageData: { frontmatter: {} } })['og:type'], 'book')
  const book = JSON.parse(home.find(([tag]) => tag === 'script')[2])
  assert.equal(book['@type'], 'Book')
  assert.equal(book.url, `${SITE_ORIGIN}/`)
  const chapter = socialMeta({ page: 'capitulo-256.md', title: 'Capítulo 256: Oito Portas', description: 'Fim', pageData: { frontmatter: {} } })
  const data = JSON.parse(chapter.find(([tag]) => tag === 'script')[2])
  assert.equal(data['@type'], 'Chapter')
  assert.equal(data.position, 256)
  assert.equal(data.isPartOf['@type'], 'Book')
})

test('página de bastidores: noindex', () => {
  const tags = tagsFor({ page: 'plano_de_revisao.md', title: 'Plano', description: '', pageData: { frontmatter: {} } })
  assert.equal(tags.robots, 'noindex, nofollow')
})

test('deriveDescription: pula frontmatter, título e imagem; trunca em 160', () => {
  const source = `---\nimage: /capitulo_1.jpg\n---\n# Capítulo 1: Chuva\n\n![capa](/capitulo_1.jpg)\n\n${'A chuva caía sobre Baía Cinzenta sem lavar nada da cidade. '.repeat(6)}`
  const description = deriveDescription(source)
  assert.match(description, /^A chuva caía/)
  assert.ok(description.length <= 160)
})

test('sitemapItems: base path, sem .html, sem duplicatas nem bastidores', async () => {
  const { sitemapItems } = await import('../docs/.vitepress/social-meta.mjs')
  const items = sitemapItems([
    { url: '' },
    { url: 'capitulo-1.html', links: [{ url: 'capitulo-1.html', lang: 'pt-BR' }] },
    { url: 'capitulo-1.html', links: [{ url: 'capitulo-1.html', lang: 'pt-BR' }] },
    { url: 'plano_de_revisao.html' },
    { url: 'personagens/aria.html' },
  ])
  assert.deepEqual(items, [
    { url: 'ecos-de-baia-cinzenta/' },
    { url: 'ecos-de-baia-cinzenta/capitulo-1' },
    { url: 'ecos-de-baia-cinzenta/personagens/aria' },
  ])
})
