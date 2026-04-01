<script lang="ts">
  import type { PlotConfig } from "../lib/types.ts";
  import { renderPlot } from "../lib/render-plot.ts";

  let {
    config,
    data,
  }: {
    config: PlotConfig;
    data: Record<string, unknown>[];
  } = $props();

  let container: HTMLDivElement;

  $effect(() => {
    if (!container || !data.length || !config.marks.length) return;
    // Clear previous
    container.innerHTML = "";
    try {
      const el = renderPlot(config, data);
      container.appendChild(el);
    } catch (e) {
      container.textContent = `Plot error: ${e}`;
    }
  });
</script>

<div class="plot-preview" bind:this={container}></div>

<style>
  .plot-preview {
    margin: 1rem 0;
    max-width: 800px;
  }
</style>
