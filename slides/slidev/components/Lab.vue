<script setup lang="ts">
defineProps<{
  folder: string
  minutes: number
  task: string
  done: string
  extra?: string
}>()
</script>

<template>
  <div class="figure lab">
    <div class="lab-line">
      <a class="k-key" :href="`https://github.com/datamindedacademy/skill-boost-apache-kafka/tree/main/exercises/${folder}`">exercises/{{ folder }}/</a>
      <strong>{{ minutes }} min hands-on</strong>
    </div>
    <div class="visual">
      <slot />
    </div>
    <div class="matrix instructions">
      <strong>Task</strong><span>{{ task }}</span>
      <strong>Done when</strong><span>{{ done }}</span>
      <template v-if="extra"><strong>Extra</strong><span>{{ extra }}</span></template>
    </div>
  </div>
</template>

<style scoped>
.lab { margin: 0; flex: 1; min-height: 0; gap: 12px; }
.lab-line { justify-content: space-between; }
.lab-line strong { color: var(--green); }
.visual { display: flex; flex-direction: column; justify-content: center; gap: 14px; flex: 1; }
.instructions { text-align: left; grid-template-columns: 124px 1fr; font-size: 18px; margin-bottom: 12px; }
.instructions strong { color: var(--purple); }
</style>
