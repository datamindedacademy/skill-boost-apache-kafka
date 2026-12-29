<script setup lang="ts">
/** Gradient background, white logo and wave shared by every dark layout. */
defineProps<{ from?: string; noWave?: boolean }>()
</script>

<template>
  <div class="kn-dark-bg" :style="{ background: `linear-gradient(90deg, ${from ?? '#000000'} 0%, #543edc 100%)` }" />
  <KnWaves v-if="!noWave" show="dark" />
  <KnLogo dark />
</template>

<style scoped>
.kn-dark-bg { position: absolute; inset: 0; z-index: 0; }
</style>
