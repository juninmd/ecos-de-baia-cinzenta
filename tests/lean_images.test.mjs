import assert from 'node:assert/strict'
import { randomBytes } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import sharp from 'sharp'
import { leanImages, MAX_WIDTH } from '../docs/.vitepress/lean-images.mjs'

async function site(files) {
  const dir = mkdtempSync(join(tmpdir(), 'lean-'))
  for (const [name, width, format] of files) {
    const height = 40
    const raw = randomBytes(width * height * 3)
    mkdirSync(dirname(join(dir, name)), { recursive: true })
    writeFileSync(join(dir, name), await sharp(raw, { raw: { width, height, channels: 3 } })[format]({ quality: 100 }).toBuffer())
  }
  return dir
}

test('encolhe no lugar, sem trocar endereço nem formato da extensão', async () => {
  // capitulo_1.jpg de verdade é um PNG renomeado: tem que sair JPEG.
  const dir = await site([['capitulo_1.jpg', 2000, 'png'], ['personagens/a.png', 2000, 'png']])
  const before = statSync(join(dir, 'capitulo_1.jpg')).size + statSync(join(dir, 'personagens/a.png')).size
  const { images, saved } = await leanImages(dir)
  const after = statSync(join(dir, 'capitulo_1.jpg')).size + statSync(join(dir, 'personagens/a.png')).size
  assert.equal(images, 2)
  assert.equal(saved, before - after)
  for (const [name, format] of [['capitulo_1.jpg', 'jpeg'], ['personagens/a.png', 'png']]) {
    const meta = await sharp(join(dir, name)).metadata()
    assert.deepEqual([meta.width, meta.format], [MAX_WIDTH, format], name)
  }
})

test('nunca aumenta: imagem que já é leve e ícone ficam byte a byte iguais', async () => {
  const dir = await site([['icons/icon-512x512.png', 512, 'png']])
  const tiny = await sharp({ create: { width: 8, height: 8, channels: 3, background: '#000' } }).jpeg({ quality: 1, mozjpeg: true }).toBuffer()
  writeFileSync(join(dir, 'leve.jpg'), tiny)
  const icon = readFileSync(join(dir, 'icons/icon-512x512.png'))
  await leanImages(dir)
  assert.deepEqual(readFileSync(join(dir, 'leve.jpg')), tiny)
  assert.deepEqual(readFileSync(join(dir, 'icons/icon-512x512.png')), icon)
})

test('rascunhos de comparação saem do site; as cenas do capítulo ficam', async () => {
  const dir = await site([['cenas/capitulo_1/cena_1.jpg', 100, 'jpeg'], ['cenas/capitulo_1/piloto/cena_1.jpg', 100, 'jpeg']])
  assert.equal((await leanImages(dir)).drafts, 1)
  assert.ok(existsSync(join(dir, 'cenas/capitulo_1/cena_1.jpg')))
  assert.ok(!existsSync(join(dir, 'cenas/capitulo_1/piloto/cena_1.jpg')))
})
