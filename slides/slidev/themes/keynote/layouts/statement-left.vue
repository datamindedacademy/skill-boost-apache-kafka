<script setup lang="ts">
import { resolveAssetUrl } from '../layoutHelper'
/** "Key message - Left": left-aligned statement on the gradient, optional visual on the right. */
defineProps<{ label?: string; image?: string }>()
</script>

<template>
  <div class="slidev-layout kn-dark kn-statement-left">
    <KnDark />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-sl-body kn-content">
      <slot />
      <span class="kn-bar" />
    </div>
    <div v-if="image || $slots.visual" class="kn-sl-visual kn-content">
      <img v-if="image" :src="resolveAssetUrl(image)" alt="" />
      <slot name="visual" />
    </div>
  </div>
</template>

<style scoped>
.kn-sl-body { position: absolute; left: 7.5%; width: 50%; top: 56%; transform: translateY(-50%); }
.kn-sl-body :deep(h1) { font-size: 42px; }
.kn-sl-body :deep(p) { margin-top: 16px; font-size: 17px; opacity: 0.9; }
.kn-sl-visual { position: absolute; left: 62.7%; top: 23.8%; width: 23.4%; height: 62.5%; display: flex; align-items: center; justify-content: center; }
.kn-sl-visual img { max-width: 100%; max-height: 100%; object-fit: contain; }
</style>
