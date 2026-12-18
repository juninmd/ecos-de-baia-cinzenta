import { test } from 'node:test'
import assert from 'node:assert/strict'
import { forgetReaderStorage, FURTHEST_KEY, POSITION_KEY } from '../docs/.vitepress/theme/lib/reader-storage.mjs'

function memoryStorage(initial = {}) {
  const data = new Map(Object.entries(initial))
  return {
    getItem: (key) => (data.has(key) ? data.get(key) : null),
    setItem: (key, value) => data.set(key, String(value)),
    removeItem: (key) => data.delete(key),
  }
}

test('forgetReaderStorage clears reader data and the narration auto-continue flag', () => {
  const local = memoryStorage({
    [FURTHEST_KEY]: '42',
    [POSITION_KEY]: '{"chapter":42,"ratio":0.5}',
    'sodio:reader': '{}',
    'sodio:narration': '{}',
    keep: 'local',
  })
  const session = memoryStorage({ tts_continuous: 'true', keep: 'session' })
  const previous = {
    localStorage: globalThis.localStorage,
    sessionStorage: globalThis.sessionStorage,
  }
  globalThis.localStorage = local
  globalThis.sessionStorage = session
  try {
    forgetReaderStorage()
    for (const key of [FURTHEST_KEY, POSITION_KEY, 'sodio:reader', 'sodio:narration']) {
      assert.equal(local.getItem(key), null, key)
    }
    assert.equal(local.getItem('keep'), 'local')
    assert.equal(session.getItem('tts_continuous'), null)
    assert.equal(session.getItem('keep'), 'session')
  } finally {
    for (const [name, value] of Object.entries(previous)) {
      if (value === undefined) delete globalThis[name]
      else globalThis[name] = value
    }
  }
})
