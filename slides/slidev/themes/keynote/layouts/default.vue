<script setup lang="ts">
/**
 * White content slide: navy logo, centred title, content below.
 * `waves` picks the decoration (bottom-left | bottom | top-right | none, space separated).
 * `bar: false` hides the accent bar under the title.
 */
withDefaults(defineProps<{ label?: string; waves?: string; bar?: boolean; align?: 'center' | 'left' }>(), {
  waves: 'bottom-left',
  bar: true,
  align: 'center',
})
</script>

<template>
  <div class="slidev-layout kn-default" :class="`kn-align-${align}`">
    <KnWaves :show="waves" />
    <KnLogo />
    <div v-if="label" class="kn-label">{{ label }}</div>
    <div class="kn-default-body kn-content" :class="{ 'kn-no-bar': !bar }">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.kn-default { background: #fff; }
.kn-default-body { position: absolute; left: 7%; right: 7%; top: 17%; bottom: 7%; display: flex; flex-direction: column; }
.kn-align-center .kn-default-body :deep(h1) { text-align: center; }
.kn-default-body :deep(h1) { font-size: 40px; }
.kn-default-body :deep(h1)::after {
  content: ''; display: block; width: 44px; height: 3px; border-radius: 2px;
  background: var(--kn-violet); margin: 18px 0 26px;
}
.kn-align-center .kn-default-body :deep(h1)::after { margin-left: auto; margin-right: auto; }
.kn-no-bar :deep(h1)::after { background: transparent; margin-bottom: 14px; }
.kn-default-body > :deep(*:not(h1)) { flex-shrink: 0; }
</style>
