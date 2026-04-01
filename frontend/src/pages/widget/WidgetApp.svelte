<script lang="ts">
  import PlotEditor from "../../components/PlotEditor.svelte";
  import { defaultMark } from "../../lib/types.ts";
  import type { PlotConfig } from "../../lib/types.ts";

  let show = $state(false);
  let data = $state<Record<string, unknown>[]>([]);
  let columns = $state<string[]>([]);
  let truncated = $state(false);
  let loaded = $state(false);

  let config: PlotConfig = $state({
    title: "",
    marks: [],
    width: 800,
    color_legend: true,
  });

  // Restore from URL params
  const urlParams = new URLSearchParams(window.location.search);
  const plotMarks = urlParams.getAll("_plot-mark");
  if (plotMarks.length > 0) {
    try {
      config.marks = plotMarks.map((s) => JSON.parse(s));
      show = true;
    } catch {
      // ignore bad params
    }
  }

  async function fetchData() {
    if (loaded) return;
    const dataUrl = new URL(
      window.location.origin +
        window.location.pathname +
        ".json" +
        window.location.search,
    );
    if (!dataUrl.searchParams.has("_size")) {
      dataUrl.searchParams.set("_size", "max");
    }
    // Remove plot params from data request
    dataUrl.searchParams.delete("_plot-mark");

    try {
      const resp = await fetch(dataUrl);
      const json = await resp.json();
      const rows = json.rows ?? [];
      if (rows.length > 0) {
        columns = Object.keys(rows[0]);
        // Convert date columns
        for (const col of columns) {
          if (col.toLowerCase() === "date") {
            for (const row of rows) {
              row[col] = new Date(row[col] as string);
            }
          }
        }
      }
      data = rows;
      truncated = json.next != null;
      loaded = true;

      // Initialize marks if empty
      if (config.marks.length === 0 && columns.length >= 2) {
        config.marks = [defaultMark(columns)];
      }
    } catch (e) {
      console.error("datasette-plot: failed to fetch data", e);
    }
  }

  function toggle() {
    show = !show;
    if (show && !loaded) fetchData();
  }

  // Generate shareable URL
  let shareUrl = $derived.by(() => {
    const url = new URL(window.location.href);
    url.searchParams.delete("_plot-mark");
    for (const mark of config.marks) {
      url.searchParams.append("_plot-mark", JSON.stringify(mark));
    }
    return url.toString();
  });
</script>

<div class="datasette-plot-widget">
  <button onclick={toggle}>{show ? "Hide Plot" : "Show Plot"}</button>

  {#if show}
    <div class="plot-container">
      {#if data.length > 0 && columns.length > 0}
        <PlotEditor bind:config {columns} {data} />
        {#if truncated}
          <p class="warning">
            Not all rows returned — only {data.length} rows shown.
          </p>
        {/if}
        <p class="share-link">
          <a href={shareUrl}>Link to this plot</a>
        </p>
      {:else if loaded}
        <p>No data available to plot.</p>
      {:else}
        <p>Loading data...</p>
      {/if}
    </div>
  {/if}
</div>

<style>
  .datasette-plot-widget {
    margin: 1rem 0;
  }
  .plot-container {
    margin-top: 0.5rem;
    background: #fff;
    padding: 1rem;
    border: 1px solid #ddd;
    border-radius: 4px;
    max-width: 800px;
  }
  .warning {
    color: #c60;
    font-style: italic;
  }
  .share-link {
    margin-top: 0.5rem;
  }
</style>
