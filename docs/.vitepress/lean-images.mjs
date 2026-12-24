// Versões leves das imagens, só no site gerado: os originais em docs/public não mudam (#565).
import { readdir, readFile, rm, writeFile } from 'node:fs/promises'
import { availableParallelism } from 'node:os'
import { extname, join, relative, sep } from 'node:path'
import sharp from 'sharp'

// O dobro da largura da coluna de leitura (688 px): nítido em tela retina.
export const MAX_WIDTH = 1376
// Rascunhos de comparação da geração de arte; nenhuma página aponta para eles.
const DRAFT_SCENES = /^cenas\/capitulo_\d+\/[^/]+\//
const encoders = {
  '.jpg': (image) => image.jpeg({ quality: 80, mozjpeg: true }),
  '.jpeg': (image) => image.jpeg({ quality: 80, mozjpeg: true }),
  '.png': (image) => image.png({ quality: 90, effort: 4, compressionLevel: 9 }),
}

// Mesmo endereço e mesmo formato da extensão; se não ficar menor, o original permanece.
export async function leanImage(file) {
  const source = await readFile(file)
  const image = sharp(source).rotate().resize({ width: MAX_WIDTH, withoutEnlargement: true })
  const lean = await encoders[extname(file).toLowerCase()](image).toBuffer()
  if (lean.length >= source.length) return 0
  await writeFile(file, lean)
  return source.length - lean.length
}

export async function leanImages(outDir) {
  const entries = await readdir(outDir, { recursive: true, withFileTypes: true })
  const files = entries.filter((e) => e.isFile()).map((e) => join(e.parentPath, e.name))
  const url = (file) => relative(outDir, file).split(sep).join('/')
  const drafts = files.filter((file) => DRAFT_SCENES.test(url(file)))
  await Promise.all(drafts.map((file) => rm(file)))

  const pending = files.filter((file) => !drafts.includes(file) && !url(file).startsWith('icons/') && encoders[extname(file).toLowerCase()])
  const result = { images: pending.length, drafts: drafts.length, saved: 0 }
  await Promise.all(Array.from({ length: availableParallelism() }, async () => {
    for (let file = pending.pop(); file; file = pending.pop()) {
      const saved = await leanImage(file)
      result.saved += saved
    }
  }))
  console.log(`imagens leves: ${result.images} arquivos, ${Math.round(result.saved / 1e6)} MB a menos; ${result.drafts} rascunhos fora do site`)
  return result
}
