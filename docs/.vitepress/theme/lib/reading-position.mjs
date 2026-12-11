// Posição de leitura por capítulo: onde voltar ao reabrir (#568). Lógica pura,
// testável sem navegador (mesmo padrão de reader-prefs.mjs).
export const POSITION_KEY = 'lazaro:reading-position'

const clamp01 = (v) => Math.min(1, Math.max(0, v))

export function normalizePosition(raw) {
  if (!raw || typeof raw !== 'object') return null
  const chapter = Math.floor(Number(raw.chapter))
  const ratio = Number(raw.ratio)
  if (!Number.isFinite(chapter) || chapter < 1 || !Number.isFinite(ratio)) return null
  const updatedAt = Number(raw.updatedAt)
  return { chapter, ratio: clamp01(ratio), updatedAt: Number.isFinite(updatedAt) ? updatedAt : 0 }
}

// Restaura só no mesmo capítulo, sem âncora explícita na URL, e só quando a
// posição é um meio-termo útil (perto do topo/fim tanto faz reabrir do zero).
export function positionToRestore(saved, chapter, hasHash) {
  const p = normalizePosition(saved)
  if (!p || hasHash || p.chapter !== chapter) return null
  if (p.ratio < 0.02 || p.ratio > 0.98) return null
  return p.ratio
}
