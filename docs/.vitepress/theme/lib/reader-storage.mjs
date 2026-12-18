// Chaves persistidas do leitor e limpeza única de "Esquecer meus dados".
import { POSITION_KEY } from './reading-position.mjs'
export { POSITION_KEY }

export const FURTHEST_KEY = 'lazaro:furthest-chapter'
export const CONTINUOUS_KEY = 'tts_continuous'
// Chaves de leitura dos outros composables, apagadas por "Esquecer meus dados" (#568).
export const READER_DATA_KEYS = [FURTHEST_KEY, POSITION_KEY, 'sodio:reader', 'sodio:narration']

export function forgetReaderStorage(local = globalThis.localStorage, session = globalThis.sessionStorage) {
  for (const key of READER_DATA_KEYS) {
    try { local.removeItem(key) } catch { /* sem storage */ }
  }
  try { session.removeItem(CONTINUOUS_KEY) } catch { /* sem storage */ }
}
