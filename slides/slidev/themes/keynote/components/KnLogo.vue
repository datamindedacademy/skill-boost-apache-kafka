<script setup lang="ts">
import navy from '../assets/wordlogo-navy.png'
import white from '../assets/wordlogo-white.png'
defineProps<{ dark?: boolean }>()
</script>

<template>
  <img :src="dark ? white : navy" class="kn-logo" alt="dataminded" />
</template>

<style scoped>
/* Template position: x 8.6%, y 8.1%, width 13.8% */
.kn-logo {
  position: absolute;
  left: 8.6%;
  top: 8.1%;
  width: 13.8%;
  height: auto;
  z-index: 3;
}
</style>
