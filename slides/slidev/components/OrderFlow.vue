<template>
  <div class="flow" role="img" aria-label="Checkout writes the payment for ORD-101 to orders in Kafka. Shipping, analytics and notifications each read the same event.">
    <div class="role">Producer</div>
    <div class="role">Apache Kafka</div>
    <div class="role">Consumers</div>

    <div class="app checkout"><span class="i-mdi-cart-outline" />Checkout</div>
    <div class="topic">
      <div class="name">orders</div>
      <div class="event">
        <strong>ORD-101</strong>
        <code>PAYMENT_RECEIVED</code>
      </div>
    </div>
    <div class="readers">
      <div class="app"><span class="i-mdi-truck-outline" />Shipping</div>
      <div class="app"><span class="i-mdi-chart-box-outline" />Analytics</div>
      <div class="app"><span class="i-mdi-bell-outline" />Notifications</div>
    </div>

    <svg viewBox="0 0 820 230" aria-hidden="true">
      <g fill="none" stroke="#626184" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round">
        <path d="M189 115 H271 M262 108 l9 7 -9 7" />
        <path d="M519 115 H601 M592 108 l9 7 -9 7" />
        <path d="M551 115 V44 Q551 32 563 32 H601 M592 25 l9 7 -9 7" />
        <path d="M551 115 V186 Q551 198 563 198 H601 M592 191 l9 7 -9 7" />
      </g>
    </svg>
  </div>
</template>

<style scoped>
.flow {
  position: relative;
  margin: auto;
  display: grid;
  grid-template-columns: 180px 230px 210px;
  column-gap: 100px;
  grid-template-rows: auto 230px;
  row-gap: 12px;
  align-items: center;
  font-size: 21px;
  font-weight: 700;
}
.role { color: var(--kn-muted); text-align: center; font-size: 18px; }
.app {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-left: 20px;
  height: 64px;
  border-radius: 12px;
  color: #254eac;
  background: #e5efff;
}
.app span { font-size: 28px; }
.checkout { color: #086354; background: #def6ed; }
.topic {
  background: var(--kn-lilac);
  color: var(--kn-violet);
  border-radius: 16px;
  text-align: center;
  padding: 14px;
}
.name { font-family: monospace; margin-bottom: 12px; }
.event { background: white; color: var(--kn-ink); border-radius: 8px; padding: 14px 0; }
.event code { display: block; margin-top: 3px; font-size: 16px; background: transparent; color: #4332b5; }
.readers { display: grid; gap: 19px; }
svg { position: absolute; bottom: 0; width: 100%; }
</style>
