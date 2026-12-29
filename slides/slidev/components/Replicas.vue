<script setup lang="ts">
defineProps<{ failed?: boolean }>()
</script>

<template>
  <div class="figure" style="gap: 14px">
    <strong class="k-key">{{ failed ? 'failover' : 'orders' }} · Partition 0</strong>
    <div class="row">
      <div class="box k-write">Checkout<small v-if="failed" class="k-key">acks=all</small></div>
      <div class="record-label">Write<br><span class="flow-arrow">→</span></div>
      <div class="box k-write">Broker 1<small>{{ failed ? 'New leader' : 'Leader' }}</small></div>
      <svg width="150" height="180" viewBox="0 0 150 180" aria-hidden="true">
        <g fill="none" stroke="#626184" stroke-width="2.5" stroke-linecap="round">
          <path d="M2 90 H52 Q72 90 72 70 V56 Q72 40 88 40 H146 m-9 -7 9 7 -9 7" />
          <path v-if="!failed" d="M52 90 Q72 90 72 110 V124 Q72 140 88 140 H146 m-9 -7 9 7 -9 7" />
        </g>
      </svg>
      <div class="matrix" style="gap: 20px; width: 200px">
        <div class="box k-read">Broker 2<small>In-sync follower</small></div>
        <div class="box" :class="failed ? 'k-idle' : 'k-read'">Broker 3<small>{{ failed ? 'Offline' : 'In-sync follower' }}</small></div>
      </div>
    </div>
    <div v-if="failed"><span class="k-key">min.insync.replicas=2</span> · Which replicas did checkout wait for?</div>
    <template v-else>
      <div class="hint">In-sync replicas (ISR): 1, 2, 3</div>
      <div class="row hint">
        <strong>Leaders per broker</strong>
        <span class="k-key">B1: 3 · B2: 0 · B3: 0</span> → <span class="k-key">B1: 1 · B2: 1 · B3: 1</span>
      </div>
    </template>
  </div>
</template>
