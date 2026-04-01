<script lang="ts">
  import MarkEditor from "./MarkEditor.svelte";
  import PlotPreview from "./PlotPreview.svelte";
  import { defaultMark } from "../lib/types.ts";
  import type { PlotConfig } from "../lib/types.ts";

  let {
    config = $bindable(),
    columns,
    data,
  }: {
    config: PlotConfig;
    columns: string[];
    data: Record<string, unknown>[];
  } = $props();

  function addMark() {
    config.marks = [...config.marks, defaultMark(columns)];
  }

  function deleteMark(idx: number) {
    config.marks = config.marks.filter((_, i) => i !== idx);
  }
</script>

<div class="plot-editor">
  <PlotPreview {config} {data} />

  <div class="marks-section">
    <strong>Marks</strong>
    {#each config.marks as mark, idx}
      <MarkEditor
        bind:config={config.marks[idx]}
        {columns}
        ondelete={() => deleteMark(idx)}
      />
    {/each}
    <button onclick={addMark}>Add mark</button>
  </div>
</div>

<style>
  .plot-editor {
    background: #fff;
    padding: 1rem;
    border-radius: 4px;
    max-width: 800px;
  }
  .marks-section {
    margin-top: 1rem;
  }
</style>
