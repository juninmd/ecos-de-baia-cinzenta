// Retratos declarados no dossiê e uma cena existente conferida com a fonte.
import { poseGalleries } from './pose-galleries.mjs'

const basePortraits = {
  '/personagens/gabo.jpg': [{ src: '/cenas/capitulo_1/cena_5.jpg', label: 'Capítulo 1 · Sob a chuva' }],
  '/personagens/aria_3.png': [{ src: '/personagens/aria_2.png', label: 'Retrato anterior' }],
  '/personagens/livia.png': [{ src: '/personagens/livia_2.png', label: 'A partir do capítulo 104' }],
  '/personagens/silas.png': [{ src: '/personagens/silas_2.png', label: 'Após o capítulo 103' }],
  '/personagens/elara.png': [{ src: '/personagens/elara_b.png', label: 'Fase de chefia corporativa' }],
  '/personagens/roberto_humano.png': [
    { src: '/personagens/miranda.jpg', label: 'Fase de decadência' },
    { src: '/personagens/roberto.png', label: 'Fase ciborgue' },
  ],
  '/personagens/enzo_sofia.png': [
    { src: '/personagens/enzo.png', label: 'Enzo' },
    { src: '/personagens/sofia.png', label: 'Sofia' },
  ],
}

export const portraitGalleries = { ...basePortraits }
for (const [portrait, poses] of Object.entries(poseGalleries)) {
  portraitGalleries[portrait] = [...(basePortraits[portrait] || []), ...poses]
}
