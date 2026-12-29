<script setup lang="ts">
/** Violet quote card with large quote marks, as used for testimonials in keynote decks. */
defineProps<{ author?: string }>()
</script>

<template>
  <figure class="kn-quote">
    <span class="kn-quote-mark kn-quote-open">“</span>
    <blockquote><slot /></blockquote>
    <figcaption v-if="author">{{ author }}</figcaption>
    <span class="kn-quote-mark kn-quote-close">”</span>
  </figure>
</template>

<style scoped>
.kn-quote {
  position: relative;
  margin: 0;
  padding: 22px 30px;
  border-radius: 14px;
  background: var(--kn-violet);
  color: #fff;
  font-size: 18px;
  line-height: 1.4;
  max-width: 460px;
}
.kn-quote blockquote { margin: 0; border: 0; padding: 0; background: none; font-weight: 500; }
.kn-quote figcaption { margin-top: 10px; font-size: 12px; opacity: 0.8; }
.kn-quote-mark {
  position: absolute;
  font-family: Georgia, serif;
  font-size: 72px;
  line-height: 1;
  color: var(--kn-violet);
  font-weight: 700;
}
.kn-quote-open { left: -16px; top: -30px; }
.kn-quote-close { right: -14px; bottom: -52px; }
</style>
