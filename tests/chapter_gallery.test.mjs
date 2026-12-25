import assert from 'node:assert/strict'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { chapterImages, REJECTED_SCENES_FILE } from '../docs/.vitepress/chapter-gallery.mjs'

function fixture(files) {
  const root = mkdtempSync(join(tmpdir(), 'gallery-'))
  for (const f of files) {
    mkdirSync(join(root, 'cenas', ...f.split('/').slice(0, -1)), { recursive: true })
    writeFileSync(join(root, 'cenas', f), 'x')
  }
  return root
}

test('capa vem primeiro e as cenas seguem em ordem numérica (cena_10 depois de cena_2)', () => {
  const publicDir = fixture(['capitulo_7/cena_10.jpg', 'capitulo_7/cena_2.jpg', 'capitulo_7/cena_1.jpg'])
  const got = chapterImages({ publicDir, relativePath: 'capitulo-7.md', cover: '/capitulo_7.jpg' })
  assert.deepEqual(got, ['/capitulo_7.jpg', '/cenas/capitulo_7/cena_1.jpg', '/cenas/capitulo_7/cena_2.jpg', '/cenas/capitulo_7/cena_10.jpg'])
})

test('subpastas comparativas, arquivos alheios e cenas reprovadas ficam de fora', () => {
  const publicDir = fixture(
    ['capitulo_13/cena_1.jpg', 'capitulo_13/cena_5.jpg', 'capitulo_13/local/cena_2.jpg', 'capitulo_13/qwen_edit/cena_3.jpg', 'capitulo_13/notas.txt'],
  )
  const rejectedFile = join(publicDir, 'regerar.txt')
  writeFileSync(rejectedFile, '# reprovadas\ndocs/public/cenas/capitulo_13/cena_5.jpg\n')
  const got = chapterImages({ publicDir, relativePath: 'capitulo-13.md', cover: '/capitulo_13.jpg', rejectedFile })
  assert.deepEqual(got, ['/capitulo_13.jpg', '/cenas/capitulo_13/cena_1.jpg'])
})

test('a galeria do site respeita a lista de reprovadas que a homologação escreve', () => {
  assert.ok(existsSync(REJECTED_SCENES_FILE), REJECTED_SCENES_FILE)
  const publicDir = fileURLToPath(new URL('../docs/public', import.meta.url))
  const rejected = readFileSync(REJECTED_SCENES_FILE, 'utf-8').split(/\r?\n/).filter((l) => l.startsWith('docs/public/cenas/'))
  for (const line of rejected) {
    const url = line.replace('docs/public', '')
    const chapter = /capitulo_(\d+)/.exec(url)[1]
    assert.ok(!chapterImages({ publicDir, relativePath: `capitulo-${chapter}.md` }).includes(url), `${url} foi reprovada e está no site`)
  }
})

test('capítulo sem pasta de cenas devolve só a capa; sem nada devolve vazio', () => {
  const publicDir = fixture(['capitulo_1/cena_1.jpg'])
  assert.deepEqual(chapterImages({ publicDir, relativePath: 'capitulo-2.md', cover: '/capitulo_2.jpg' }), ['/capitulo_2.jpg'])
  assert.deepEqual(chapterImages({ publicDir, relativePath: 'capitulo-2.md' }), [])
})

test('páginas que não são capítulo não ganham galeria, nem com pasta de cenas parecida', () => {
  const publicDir = fixture(['capitulo_1/cena_1.jpg'])
  for (const relativePath of ['arcos.md', 'personagens/aria.md', 'capitulo-1-rascunho.md', undefined]) {
    assert.deepEqual(chapterImages({ publicDir, relativePath, cover: '/x.jpg' }), [], String(relativePath))
  }
})

test('respeita o base do deploy sem duplicar o prefixo', () => {
  const publicDir = fixture(['capitulo_1/cena_1.jpg'])
  const base = '/ecos-de-baia-cinzenta/'
  const got = chapterImages({ publicDir, relativePath: 'capitulo-1.md', cover: `${base}capitulo_1.jpg`, base })
  assert.deepEqual(got, [`${base}capitulo_1.jpg`, `${base}cenas/capitulo_1/cena_1.jpg`])
})
