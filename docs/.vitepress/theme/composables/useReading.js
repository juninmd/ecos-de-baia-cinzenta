// Estado da leitura da página aberta: progresso de rolagem, dock visível, parágrafo em foco,
// tempo de leitura e o capítulo mais avançado já aberto (trava de spoiler do site inteiro).
import { ref } from 'vue'
import { POSITION_KEY, normalizePosition, positionToRestore } from '../lib/reading-position.mjs'

export const FURTHEST_KEY = 'lazaro:furthest-chapter'
// Chaves de leitura dos outros composables, apagadas por "Esquecer meus dados" (#568).
const READER_DATA_KEYS = [FURTHEST_KEY, POSITION_KEY, 'sodio:reader', 'sodio:narration']
export { POSITION_KEY }
const WORDS_PER_MINUTE = 200

const progress = ref(0)
const dockVisible = ref(true)
const minutes = ref(0)
const furthest = ref(1)
let lastY = 0
let ticking = false
let currentChapter = null
let lastSave = 0

function loadPosition() {
  try { return normalizePosition(JSON.parse(localStorage.getItem(POSITION_KEY))) } catch { return null }
}

// Salva com throttle de 1s (force no visibilitychange): a rolagem dispara o
// tempo todo e localStorage é síncrono.
function savePosition(force = false) {
  if (!currentChapter || progress.value <= 0) return
  const now = Date.now()
  if (!force && now - lastSave < 1000) return
  lastSave = now
  try {
    localStorage.setItem(POSITION_KEY, JSON.stringify({ chapter: currentChapter, ratio: progress.value, updatedAt: now }))
  } catch { /* modo privado: só vale na sessão */ }
}

export function forgetReadingData() {
  for (const key of READER_DATA_KEYS) {
    try { localStorage.removeItem(key) } catch { /* sem storage */ }
  }
  furthest.value = 1
  progress.value = 0
  currentChapter = null
}

export function loadFurthest() {
  try { furthest.value = Number(localStorage.getItem(FURTHEST_KEY)) || 1 } catch { /* sem storage */ }
  return furthest.value
}

export function track(chapter) {
  if (!chapter || chapter <= furthest.value) return
  furthest.value = chapter
  try { localStorage.setItem(FURTHEST_KEY, String(chapter)) } catch { /* modo privado: só vale na sessão */ }
}

export function measure(chapter = null) {
  currentChapter = chapter
  const text = document.querySelector('.vp-doc')?.innerText ?? ''
  const words = text.trim() ? text.trim().split(/\s+/).length : 0
  minutes.value = Math.max(1, Math.ceil(words / WORDS_PER_MINUTE))
  progress.value = 0
  dockVisible.value = true
  // Volta à posição anterior do mesmo capítulo (salvo âncora explícita na URL).
  let hasHash = false
  try { hasHash = Boolean(window.location.hash) } catch { /* sem window */ }
  const ratio = positionToRestore(loadPosition(), chapter, hasHash)
  if (ratio !== null) {
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const max = document.documentElement.scrollHeight - window.innerHeight
      if (max > 0) window.scrollTo(0, ratio * max)
    }))
  }
}

function markFocus() {
  if (!document.body.classList.contains('reader-mode-active')) return
  const line = window.innerHeight * 0.45
  let best = null
  document.querySelectorAll('.vp-doc p').forEach((p) => { if (p.getBoundingClientRect().top < line) best = p })
  document.querySelectorAll('.vp-doc p.in-focus').forEach((p) => p !== best && p.classList.remove('in-focus'))
  best?.classList.add('in-focus')
}

function onScroll() {
  if (ticking) return
  ticking = true
  requestAnimationFrame(() => {
    const y = window.scrollY
    const max = document.documentElement.scrollHeight - window.innerHeight
    progress.value = max > 0 ? Math.min(1, y / max) : 0
    // O dock some ao descer lendo e volta ao subir ou perto do fim.
    if (Math.abs(y - lastY) > 6) dockVisible.value = y < lastY || y < 120 || progress.value > 0.96
    lastY = y
    markFocus()
    savePosition()
    ticking = false
  })
}

function onVisibility() {
  if (document.visibilityState === 'hidden') savePosition(true)
}

export function startReading() {
  window.addEventListener('scroll', onScroll, { passive: true })
  document.addEventListener('visibilitychange', onVisibility)
  return () => {
    window.removeEventListener('scroll', onScroll)
    document.removeEventListener('visibilitychange', onVisibility)
  }
}

export const showDock = () => { dockVisible.value = true }

export function useReading() {
  return { progress, dockVisible, minutes, furthest }
}
