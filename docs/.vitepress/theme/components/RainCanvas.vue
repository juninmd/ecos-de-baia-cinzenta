<script setup>
// Chuva em canvas: gotas que desviam do cursor e acendem em sódio perto dele.
// Pausa o loop RAF fora da tela e respeita prefers-reduced-motion em tempo real.
import { onMounted, onUnmounted, ref } from 'vue'

const canvas = ref(null)
let stop = () => {}

onMounted(() => {
  const cv = canvas.value
  if (!cv) return
  const ctx = cv.getContext('2d')
  if (!ctx) return
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  const host = cv.parentElement
  let W = 0, H = 0, drops = [], mx = -1e4, my = -1e4, visible = true, raf = 0, rect = null

  const size = () => {
    rect = cv.getBoundingClientRect()
    W = cv.width = cv.offsetWidth * dpr
    H = cv.height = cv.offsetHeight * dpr
    drops = Array.from({ length: Math.round((W * H) / 9000 / dpr) }, () => ({
      x: Math.random() * W, y: Math.random() * H,
      l: (8 + Math.random() * 18) * dpr, v: (9 + Math.random() * 12) * dpr,
      o: 0.12 + Math.random() * 0.4,
    }))
  }
  const updateRect = () => { rect = cv.getBoundingClientRect() }
  const move = (e) => {
    if (!rect) updateRect()
    mx = (e.clientX - rect.left) * dpr
    my = (e.clientY - rect.top) * dpr
  }
  const leave = () => { mx = my = -1e4 }
  const pause = () => { if (raf) { cancelAnimationFrame(raf); raf = 0 } }
  const start = () => { if (!raf && visible && !motion.matches) raf = requestAnimationFrame(draw) }

  const draw = () => {
    raf = 0
    if (!visible || motion.matches) return
    ctx.clearRect(0, 0, W, H)
    ctx.lineCap = 'round'
    const R = 140 * dpr
    for (const d of drops) {
      const dx = d.x - mx, dist = Math.hypot(dx, d.y - my)
      const push = dist < R ? (1 - dist / R) * 14 * dpr * Math.sign(dx || 1) : 0
      d.x += push * 0.35 - 0.6 * dpr
      d.y += d.v
      if (d.y > H) { d.y = -d.l; d.x = Math.random() * W * 1.1 }
      if (d.x < 0) d.x += W
      const lit = dist < R * 1.6 ? 0.35 * (1 - dist / (R * 1.6)) : 0
      ctx.strokeStyle = lit ? `rgba(255,181,71,${d.o + lit})` : `rgba(170,200,225,${d.o})`
      ctx.lineWidth = (lit ? 1.6 : 1) * dpr
      ctx.beginPath(); ctx.moveTo(d.x, d.y); ctx.lineTo(d.x - 1.2 * dpr, d.y - d.l); ctx.stroke()
    }
    raf = requestAnimationFrame(draw)
  }

  const onMotion = () => { if (motion.matches) { pause(); ctx.clearRect(0, 0, W, H) } else start() }
  const io = new IntersectionObserver(([e]) => {
    visible = e.isIntersecting
    if (visible) { updateRect(); start() } else pause()
  })

  size()
  io.observe(cv)
  window.addEventListener('resize', size, { passive: true })
  window.addEventListener('scroll', updateRect, { passive: true })
  host.addEventListener('pointermove', move, { passive: true })
  host.addEventListener('pointerleave', leave, { passive: true })
  motion.addEventListener?.('change', onMotion)
  start()
  stop = () => {
    pause(); io.disconnect()
    window.removeEventListener('resize', size)
    window.removeEventListener('scroll', updateRect)
    host.removeEventListener('pointermove', move)
    host.removeEventListener('pointerleave', leave)
    motion.removeEventListener?.('change', onMotion)
  }
})
onUnmounted(() => stop())
</script>

<template>
  <canvas ref="canvas" class="rain-canvas" aria-hidden="true" />
</template>
