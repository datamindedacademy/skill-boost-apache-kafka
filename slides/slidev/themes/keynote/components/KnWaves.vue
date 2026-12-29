<script setup lang="ts">
import waveA from '../assets/wave-a.png'
import waveB from '../assets/wave-b.png'
import waveC from '../assets/wave-c.png'
import waveD from '../assets/wave-d.png'

/**
 * The lilac line-art waves from the Keynote template, placed exactly as in its layouts.
 * Each name is one wave; layouts combine them.
 *   dark        bottom-right wave on gradient slides
 *   bottom-left bottom-left wave on white slides
 *   bottom      bottom-centre wave ("Title + Text")
 *   top-right   top-right wave ("Left/Right Title + Text")
 */
const props = defineProps<{ show?: string | string[] }>()

const all: Record<string, { src: string; style: Record<string, string> }> = {
  dark: { src: waveA, style: { left: '87%', top: '77.6%', width: '19%', height: '40%', transform: 'rotate(40.4deg)' } },
  'bottom-left': { src: waveB, style: { left: '-8.2%', top: '68.4%', width: '24.8%', height: '40.1%' } },
  bottom: { src: waveC, style: { left: '32.5%', top: '83.2%', width: '31%', height: '44.2%', transform: 'rotate(17.5deg)' } },
  'top-right': { src: waveD, style: { left: '87.9%', top: '9.9%', width: '22.4%', height: '40%', transform: 'rotate(33.2deg)' } },
}

const names = () => (Array.isArray(props.show) ? props.show : (props.show ?? '').split(/[ ,]+/)).filter(n => all[n])
</script>

<template>
  <img v-for="n in names()" :key="n" :src="all[n].src" class="kn-wave" :style="all[n].style" alt="" />
</template>

<style scoped>
.kn-wave { position: absolute; z-index: 1; pointer-events: none; }
</style>
