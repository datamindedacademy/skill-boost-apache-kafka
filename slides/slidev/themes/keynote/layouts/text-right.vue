<script setup lang="ts">
import { resolveAssetUrl } from '../layoutHelper'
/** "Right Title + Text": a visual on the left (::visual:: slot or `image`), title and short text on the right. */
defineProps<{ label?: string; image?: string }>()
</script>

<template>
  <div class="slidev-layout kn-split kn-text-right">
    <KnWaves show="top-right bottom-left" />
    <KnLogo />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-split-visual kn-content">
      <img v-if="image" :src="resolveAssetUrl(image)" alt="" />
      <slot name="visual" />
    </div>
    <div class="kn-split-text kn-content"><slot /></div>
  </div>
</template>

<style scoped>
.kn-split { background: #fff; }
.kn-split-visual { position: absolute; left: 6%; top: 20%; width: 38%; bottom: 8%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.kn-split-visual img { max-width: 100%; max-height: 100%; object-fit: contain; }
.kn-split-text { position: absolute; left: 50.7%; width: 42%; top: 24.2%; bottom: 8%; }
.kn-split-text :deep(h1) { font-size: 38px; position: relative; padding-bottom: 32px; margin-bottom: 8px; }
.kn-split-text :deep(h1)::after {
  content: ''; position: absolute; left: 0; bottom: 6px; width: 44px; height: 3px;
  border-radius: 2px; background: var(--kn-violet);
}
.kn-split-text :deep(p), .kn-split-text :deep(li) { font-size: 14px; }
</style>
