<script setup lang="ts">
/** Closing slide ("Thank you"). Put contact details or a QR code in the slot under the heading. */
defineProps<{ label?: string }>()
</script>

<template>
  <div class="slidev-layout kn-dark kn-thanks">
    <KnDark />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-thanks-body kn-content">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.kn-thanks-body {
  position: absolute; left: 15%; width: 70%; top: 53%; transform: translateY(-50%);
  display: flex; flex-direction: column; align-items: center; text-align: center;
}
.kn-thanks-body :deep(h1) { font-size: 58px; }
.kn-thanks-body :deep(h1)::after {
  content: ''; display: block; width: 84px; height: 4px; border-radius: 2px; background: #fff; margin: 20px auto 0;
}
.kn-thanks-body :deep(p) { margin-top: 20px; font-size: 16px; opacity: 0.9; }
</style>
