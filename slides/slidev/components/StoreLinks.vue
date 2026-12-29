<script setup lang="ts">
defineProps<{ expanded?: boolean; offline?: boolean }>()
</script>

<template>
  <div class="store" role="img" :aria-label="offline ? 'Checkout cannot reach shipping. The other services still respond.' : 'Checkout calls each service directly.'">
    <div class="app-tile k-write"><i class="i-mdi-cart-outline" />Checkout</div>
    <svg viewBox="0 0 390 290" aria-hidden="true">
      <g v-for="(y, i) in [35, 145, 255]" :key="y" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"
         :stroke="offline && !i ? '#b57516' : '#626184'">
        <path :d="`M10 145 C110 145 90 ${y} 170 ${y} H380 m-9 -7 9 7 -9 7`" :stroke-dasharray="offline && !i ? '7 6' : undefined" />
        <path v-if="expanded && !(offline && !i)" :d="`M380 ${y+15} H170 C90 ${y+15} 110 160 10 160 m9 -7 -9 7 9 7`" stroke-width="1.7" />
        <text v-if="expanded" x="262" :y="y-11" text-anchor="middle" style="font-size: 17px; font-weight: 600" stroke="none" :fill="offline && !i ? '#875010' : '#4a4870'">
          {{ offline && !i ? 'Payment update failed' : ['Release parcel', 'Count sale', 'Send receipt'][i] }}
        </text>
      </g>
    </svg>
    <div class="teams">
      <div class="app-tile" :class="offline ? 'k-idle' : 'k-read'"><i class="i-mdi-truck-outline" />Shipping</div>
      <div class="app-tile k-read"><i class="i-mdi-chart-box-outline" />Analytics</div>
      <div class="app-tile k-read"><i class="i-mdi-bell-outline" />Notifications</div>
    </div>
    <div v-if="expanded" class="retry" :class="offline ? 'k-idle' : 'k-muted'">
      <i class="i-mdi-refresh" /> {{ offline ? 'Retry for an hour?' : 'Timeouts and retries' }}
    </div>
  </div>
</template>

<style scoped>
.store { display: grid; grid-template-columns: 202px 390px 220px; align-items: center; position: relative; margin: auto; font-size: 21px; }
.teams { height: 290px; display: flex; flex-direction: column; justify-content: space-between; }
.app-tile { height: 70px; display: flex; align-items: center; }
.retry { position: absolute; top: 198px; width: 202px; padding: 9px; border-radius: 10px; text-align: center; font-size: 16px; }
.retry i { display: inline-block; vertical-align: middle; }
</style>
