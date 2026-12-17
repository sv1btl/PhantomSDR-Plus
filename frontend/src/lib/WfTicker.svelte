<!--
  The admin's waterfall message as a ticker: the text moves right to left
  across the top of whatever follows it (the waterfall, or the S-meter on
  /mobile). It sits in a zero-height anchor, so the layout does not move, and
  takes no pointer events, so tuning clicks and drags reach the waterfall
  underneath. Screen readers get the message from the page's own announcement
  once, not from this moving copy (aria-hidden). With "reduce motion" set in
  the browser or the system, the text stands still and wraps instead.
-->
<script>
  export let text = "";
  export let color = "#ffffff";
  export let top = 6; // px from the top of what follows

  // About 90 px a second whatever the length; never faster than 14 s a pass.
  $: seconds = Math.max(14, Math.round((String(text).length * 9 + 900) / 90));
</script>

{#if text}
  <div class="wf-ticker-anchor" aria-hidden="true">
    <div class="wf-ticker" style="top:{top}px">
      <span class="wf-ticker-text" style="color:{color};animation-duration:{seconds}s"
        ><span class="wf-ticker-star">★</span> {text}</span
      >
    </div>
  </div>
{/if}

<style>
  .wf-ticker-anchor {
    position: relative;
    height: 0;
    width: 100%;
    z-index: 6;
    pointer-events: none;
  }
  .wf-ticker {
    position: absolute;
    left: 0;
    right: 0;
    overflow: hidden;
    white-space: nowrap;
    pointer-events: none;
  }
  .wf-ticker-text {
    display: inline-block;
    padding-left: 100%;
    font: bold 14px/1.5 monospace;
    text-shadow:
      0 0 3px #000,
      1px 1px 0 #000,
      -1px -1px 0 #000,
      1px -1px 0 #000,
      -1px 1px 0 #000;
    background: rgba(0, 0, 0, 0.35);
    animation-name: wf-ticker-move;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
  }
  .wf-ticker-star {
    color: #ffb000;
  }
  @keyframes wf-ticker-move {
    from {
      transform: translateX(0);
    }
    to {
      transform: translateX(-100%);
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .wf-ticker {
      white-space: normal;
      text-align: center;
    }
    .wf-ticker-text {
      animation: none;
      padding: 0 6px;
    }
  }
</style>
