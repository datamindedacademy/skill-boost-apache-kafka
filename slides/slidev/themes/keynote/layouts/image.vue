<script setup lang="ts">
import { resolveAssetUrl } from '../layoutHelper'
/** "Blank Black": full-bleed photo or meme with the white logo. Content slot overlays the image. */
defineProps<{ image?: string; label?: string; fit?: 'cover' | 'contain' }>()
</script>

<template>
  <div class="slidev-layout kn-dark kn-image">
    <div class="kn-image-bg" :style="{ backgroundImage: image ? `url('${resolveAssetUrl(image)}')` : undefined, backgroundSize: fit ?? 'cover' }" />
    <KnLogo dark />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-content kn-image-body"><slot /></div>
  </div>
</template>

<style scoped>
.kn-image { background: #000; }
.kn-image-bg { position: absolute; inset: 0; background-position: center; background-repeat: no-repeat; }
.kn-image-body { position: absolute; left: 7.5%; right: 7.5%; bottom: 10%; }
</style>
