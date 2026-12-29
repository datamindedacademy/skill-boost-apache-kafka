<script setup lang="ts">
import { resolveAssetUrl } from '../layoutHelper'
import play from '../assets/play.png'
/** Title slide. Mirrors slide 1 of the Keynote template. */
defineProps<{
  date?: string
  occasion?: string
  speaker?: string
  role?: string
  photo?: string
  url?: string
}>()
</script>

<template>
  <div class="slidev-layout kn-dark kn-cover">
    <div class="kn-cover-bg" />
    <img src="../assets/wordlogo-white.png" class="kn-cover-logo" alt="dataminded" />
    <div v-if="date || occasion" class="kn-cover-meta">
      <div v-if="date">{{ date }}</div>
      <div v-if="occasion">{{ occasion }}</div>
    </div>
    <div class="kn-cover-title kn-content"><slot /></div>
    <svg width="0" height="0" class="kn-clip-defs" aria-hidden="true">
      <clipPath id="kn-photo-shape" clipPathUnits="objectBoundingBox">
        <path d="M .74995 0 L .25005 0 L 0 .5 L 0 .71131 C 0 .87067 .11201 1 .25005 1 L .74995 1 L 1 .5 L 1 .28869 C 1 .12933 .88799 0 .74995 0 Z" />
      </clipPath>
    </svg>
    <div v-if="photo" class="kn-cover-photo" :style="{ backgroundImage: `url('${resolveAssetUrl(photo)}')` }" />
    <div v-if="speaker || role" class="kn-cover-speaker">
      <div class="kn-cover-name">{{ speaker }}</div>
      <div class="kn-cover-role">{{ role }}</div>
    </div>
    <div class="kn-cover-url">
      <img :src="play" alt="" />
      <span>{{ url ?? 'www.dataminded.com' }}</span>
    </div>
    <div class="kn-cover-rule" />
  </div>
</template>

<style scoped>
.kn-cover-bg { position: absolute; inset: 0; background: linear-gradient(90deg, #080635 0%, #543edc 100%); }
.kn-cover-logo { position: absolute; left: 5.6%; top: 10.6%; width: 20.6%; z-index: 2; }
.kn-cover-meta { position: absolute; right: 6.1%; top: 9.6%; text-align: right; font-size: 10px; line-height: 1.7; }
.kn-cover-title { position: absolute; left: 5.6%; top: 33%; width: 54%; }
.kn-cover-title :deep(h1) { font-size: 50px; font-weight: 700; line-height: 1.15; }
.kn-cover-title :deep(p) { margin-top: 14px; font-size: 18px; opacity: 0.9; }
/* Hexagon with two rounded corners: the template's custom geometry, normalised to 0..1 */
.kn-clip-defs { position: absolute; }
.kn-cover-photo {
  position: absolute; left: 72%; top: 32.5%; width: 22.3%; height: 34.4%;
  background-size: cover; background-position: center top;
  clip-path: url(#kn-photo-shape);
}
.kn-cover-speaker { position: absolute; left: 70%; width: 26.6%; top: 80%; text-align: center; }
.kn-cover-name { font-size: 13px; font-weight: 700; }
.kn-cover-role { font-size: 11px; margin-top: 6px; opacity: 0.9; }
.kn-cover-url { position: absolute; left: 5.6%; top: 84.3%; display: flex; align-items: center; gap: 10px; font-size: 11px; }
.kn-cover-url img { width: 12px; filter: brightness(0) invert(1); }
.kn-cover-rule { position: absolute; left: 5.6%; top: 89.8%; width: 54.4%; height: 1px; background: rgba(255, 255, 255, 0.55); }
</style>
