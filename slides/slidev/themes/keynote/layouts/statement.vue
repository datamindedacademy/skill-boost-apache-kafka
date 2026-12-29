<script setup lang="ts">
/** "Key message - Center": one sentence on the black-to-violet gradient. Also used as section divider. */
defineProps<{ label?: string }>()
</script>

<template>
  <div class="slidev-layout kn-dark kn-statement">
    <KnDark />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-statement-body kn-content">
      <slot />
      <span class="kn-bar" />
    </div>
  </div>
</template>

<style scoped>
.kn-statement-body {
  position: absolute; left: 15%; width: 70%; top: 56%; transform: translateY(-50%);
  display: flex; flex-direction: column; align-items: center; text-align: center;
}
.kn-statement-body :deep(h1) { font-size: 46px; }
.kn-statement-body :deep(p) { margin-top: 16px; font-size: 18px; opacity: 0.9; }
</style>
