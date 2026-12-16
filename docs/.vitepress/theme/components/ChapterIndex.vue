<script setup>
// Textual chapter index: one descriptive link per chapter, for readers and
// crawlers alike (the home river is visual only).
import { withBase } from 'vitepress'
import { data as chapters } from '../chapters.data.mjs'
</script>

<template>
  <ol class="chapter-index">
    <li v-for="c in chapters" :key="c.n">
      <a :href="withBase(`/capitulo-${c.n}`)">Capítulo {{ c.n }}: {{ c.title }}</a>
      <span>{{ c.words.toLocaleString('pt-BR') }} palavras</span>
    </li>
  </ol>
</template>

<style scoped>
.chapter-index { columns: 2; column-gap: 40px; padding-left: 20px; }
.chapter-index li { break-inside: avoid; margin: 4px 0; }
.chapter-index span { margin-left: 8px; font-size: 12px; opacity: .65; }
@media (max-width: 720px) { .chapter-index { columns: 1; } }
</style>
