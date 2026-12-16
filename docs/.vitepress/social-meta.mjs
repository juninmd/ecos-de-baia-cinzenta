// Public origin of the site. Canonical, og:url and og:image need absolute URLs.
export const SITE_ORIGIN = 'https://juninmd.github.io/ecos-de-baia-cinzenta'
const SITE_NAME = 'Ecos de Baía Cinzenta'

// Editorial backstage pages: published for the author, kept out of search
// indexes (noindex meta + excluded from the sitemap in config.ts). Reader
// pages link to some of them, so they stay reachable by URL.
export const NOINDEX_PAGES = new Set([
  'PROJECT_HEALTH.md',
  'analise_coerencia.md',
  'aria.md',
  'auditoria_ganchos.md',
  'cargos_personagens.md',
  'cenarios.md',
  'faccoes_e_politica.md',
  'pipeline_imagens.md',
  'plano_de_revisao.md',
  'qualidade_capas.md',
  'qualidade_capitulos.md',
  'qualidade_imagens.md',
  'variacoes_personagens.md',
  'personagens/mapa-de-papeis-narrativos.md',
])

// Sitemap items from VitePress carry root-relative .html URLs and one entry
// per raw .md mirror; normalize to canonical URLs under the site base path,
// drop backstage pages and duplicates.
export function sitemapItems(items) {
  const prefix = new URL(SITE_ORIGIN).pathname.replace(/^\//, '')
  const seen = new Set()
  return items
    .filter((item) => !NOINDEX_PAGES.has(item.url.replace(/\.html$/, '.md')))
    .map((item) => ({ url: `${prefix}/${item.url.replace(/\.html$/, '')}` }))
    .filter((item) => !seen.has(item.url) && seen.add(item.url))
}

const cleanInline = (text) => text
  .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
  .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
  .replace(/<[^>]+>/g, '')
  .replace(/(\*\*|__|~~|`)/g, '')
  .replace(/(^|\s)[*_](?=\S)|(?<=\S)[*_](?=\s|$|[.,;:!?])/g, '$1')
  .replace(/\s+/g, ' ')
  .trim()

// Unique meta description from the first prose paragraphs, for pages whose
// frontmatter has no description of their own.
export function deriveDescription(markdown) {
  const body = String(markdown).replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n?/, '')
  const parts = []
  for (const block of body.split(/\n\s*\n/)) {
    const text = block.trim()
    if (!text || /^(#|!\[|<|\||>|```|---|:::|[-*+] |\d+\. )/.test(text)) continue
    const cleaned = cleanInline(text.replace(/^#{1,6}\s+.*$/gm, ''))
    if (cleaned.length < 30) continue
    parts.push(cleaned)
    if (parts.join(' ').length >= 140) break
  }
  const description = parts.join(' ')
  if (description.length <= 160) return description
  return `${description.slice(0, 157).replace(/\s+\S*$/, '')}…`
}

function structuredData({ page, title, description, canonical }) {
  const chapter = /^capitulo-(\d+)\.md$/.exec(page)
  if (page === 'index.md') {
    return {
      '@context': 'https://schema.org',
      '@type': 'Book',
      name: SITE_NAME,
      url: canonical,
      inLanguage: 'pt-BR',
      author: { '@type': 'Person', name: 'Antonio Carlos' },
      description,
    }
  }
  if (!chapter) return null
  return {
    '@context': 'https://schema.org',
    '@type': 'Chapter',
    name: title || SITE_NAME,
    url: canonical,
    position: Number(chapter[1]),
    inLanguage: 'pt-BR',
    isPartOf: { '@type': 'Book', name: SITE_NAME, url: `${SITE_ORIGIN}/` },
    description,
  }
}

export function socialMeta({ page, title, description, pageData }) {
  const image = pageData.frontmatter?.image
  const path = page.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '')
  const canonical = `${SITE_ORIGIN}/${path}`
  const site = new URL(`${SITE_ORIGIN}/`)
  const absoluteImage = image ? new URL(image.startsWith(site.pathname) || image.startsWith('//') ? image : image.replace(/^\//, ''), site).href : null
  const ogType = page === 'index.md' ? 'book' : /^capitulo-\d+\.md$/.test(page) ? 'article' : 'website'

  const tags = [
    ['link', { rel: 'canonical', href: canonical }],
    ['meta', { property: 'og:site_name', content: SITE_NAME }],
    ['meta', { property: 'og:type', content: ogType }],
    ['meta', { property: 'og:title', content: title || SITE_NAME }],
    ['meta', { property: 'og:description', content: description || '' }],
    ['meta', { property: 'og:url', content: canonical }],
    ['meta', { name: 'twitter:card', content: absoluteImage ? 'summary_large_image' : 'summary' }],
    ['meta', { name: 'twitter:title', content: title || SITE_NAME }],
    ['meta', { name: 'twitter:description', content: description || '' }],
  ]
  if (NOINDEX_PAGES.has(page)) tags.push(['meta', { name: 'robots', content: 'noindex, nofollow' }])
  if (absoluteImage) {
    tags.push(['meta', { property: 'og:image', content: absoluteImage }])
    tags.push(['meta', { name: 'twitter:image', content: absoluteImage }])
  }
  const jsonLd = structuredData({ page, title, description: description || '', canonical })
  if (jsonLd) tags.push(['script', { type: 'application/ld+json' }, JSON.stringify(jsonLd).replace(/</g, '\\u003c')])
  return tags
}
