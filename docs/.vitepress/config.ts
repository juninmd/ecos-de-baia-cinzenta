import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import sidebar from './navigation/sidebar'
import { deriveDescription, sitemapItems, socialMeta } from './social-meta.mjs'
import { prefixCoverPath } from './cover-path.mjs'
import { chapterImages } from './chapter-gallery.mjs'
import { stripDiagramHints } from './preload-hints.mjs'
import { leanImages } from './lean-images.mjs'
﻿import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

// withMermaid envolve o config para que os blocos ```mermaid de docs/arcos.md
// virem diagramas. Sem ele, o VitePress renderiza tudo como bloco de código.
// O destino informa o prefixo para servir também em /<nome-do-repo>/.
const base = process.env.VITEPRESS_BASE || '/'

const publicDir = fileURLToPath(new URL('../public', import.meta.url))

export default withMermaid(defineConfig({
  // Dossiês editoriais contêm o desfecho do livro e notas de revisão. Sem esta
  // lista, o VitePress publica todo .md de docs/ e eles viram páginas
  // alcançáveis por URL, mesmo sem link no menu.
  srcExclude: [
    'comparativo_literario.md',
    'parecer_revisao.md',
    'plano_personagens.md',
    'auditoria_repeticao.md',
    'auditoria_tiques.md',
  ],
  buildEnd: async ({ outDir }) => {
    await stripDiagramHints(outDir)
    await leanImages(outDir)
  },
  // Sitemap for search engines: canonical URLs (no .html), backstage pages out.
  sitemap: {
    hostname: 'https://juninmd.github.io',
    transformItems: sitemapItems,
  },
  transformPageData: (pageData, { siteConfig }) => {
    // Pages without a frontmatter description get a unique one from their
    // first prose paragraphs instead of the shared site description.
    if (!pageData.frontmatter.description) {
      const source = readFileSync(join(siteConfig.srcDir, pageData.relativePath), 'utf8')
      const description = deriveDescription(source)
      if (description) {
        pageData.description = description
        pageData.frontmatter.description = description
      }
    }
    const image = pageData.frontmatter.image
    if (typeof image === 'string') pageData.frontmatter.image = prefixCoverPath(image, base)
    // Carrossel do cabeçalho: capa + cenas aprovadas (só quando há mais de uma imagem).
    const gallery = chapterImages({ publicDir, relativePath: pageData.relativePath, cover: image, base })
    if (gallery.length > 1) pageData.frontmatter.gallery = gallery
  },
  base,
  vite: {
    resolve: {
      alias: [
        { find: /^vitepress-plugin-mermaid\/Mermaid\.vue$/, replacement: fileURLToPath(new URL('./theme/MermaidLazy.ts', import.meta.url)) },
      ],
    },
  },
  lang: 'pt-BR',
  // A cidade é noturna: escuro por padrão, com o claro ainda a um clique.
  appearance: 'dark',
  title: "Ecos de Baía Cinzenta",
  description: "Um thriller noir cyberpunk em uma cidade onde a chuva nunca para.",
  transformHead: socialMeta,
  head: [
    /* Fontes hospedadas localmente via Fontsource (#574): nenhum pedido aos
       domínios de fontes do Google; os woff2 vão para /assets/ com hash e
       são cache-first no service worker. */
    ['meta', { name: 'theme-color', content: '#06080c' }],
    ['meta', { name: 'apple-mobile-web-app-capable', content: 'yes' }],
    ['meta', { name: 'apple-mobile-web-app-status-bar-style', content: 'black-translucent' }],
    ['link', { rel: 'manifest', href: `${base}manifest.json` }],
    ['link', { rel: 'icon', type: 'image/png', sizes: '192x192', href: `${base}icons/icon-192x192.png` }],
    ['link', { rel: 'apple-touch-icon', sizes: '180x180', href: `${base}icons/icon-192x192.png` }],
    ['script', { id: 'register-sw' }, `
      if ('serviceWorker' in navigator) {
        window.addEventListener('load', async () => {
          try {
            await navigator.serviceWorker.register(${JSON.stringify(`${base}sw.js`)});
            console.log('✓ Service Worker registered');
          } catch (err) {
            console.error('✗ SW registration failed:', err);
          }
        });
      }
    `]
  ],
  rewrites: {
    "public/:page.md": ":page.md"
  },
  // 416 ilustrações de capítulo pesam centenas de KB: carregar só o que entra na tela
  markdown: {
    image: { lazyLoading: true }
  },
  themeConfig: {
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Ler Agora', link: '/capitulo-1' },
      { text: 'Capítulos', link: '/capitulos' },
      { text: 'Cronologia', link: '/cronologia' },
      { text: 'Personagens', link: '/personagens' },
      { text: 'Sobre o Autor', link: '/sobre-o-autor' }
    ],
    sidebar: sidebar,
    docFooter: { prev: 'Capítulo anterior', next: 'Próximo capítulo' },
    outline: { label: 'Nesta página' },
    returnToTopLabel: 'Voltar ao topo',
    sidebarMenuLabel: 'Menu',
    darkModeSwitchLabel: 'Tema',
    lightModeSwitchTitle: 'Mudar para o tema claro',
    darkModeSwitchTitle: 'Mudar para o tema escuro',
    socialLinks: [
    ]
  },
  mermaid: {
    theme: 'dark',
    themeVariables: {
      primaryColor: '#151b24',
      primaryTextColor: '#e8e6e3',
      lineColor: '#ffb547',
      fontFamily: '"Big Shoulders Display", sans-serif',
    },
  }
}))
