<script lang="ts">
  import ChannelSelector from "./ChannelSelector.svelte";
  import { MARK_TYPE_LABELS, MARK_TYPES } from "../lib/types.ts";
  import type { MarkConfig, MarkType } from "../lib/types.ts";

  let {
    config = $bindable(),
    columns,
    ondelete,
  }: {
    config: MarkConfig;
    columns: string[];
    ondelete: () => void;
  } = $props();

  /** Which optional channels each mark type supports. */
  const OPTIONAL_CHANNELS: Record<MarkType, ("fill" | "stroke")[]> = {
    dot: ["fill", "stroke"],
    "line-y": ["stroke"],
    "bar-y": ["fill"],
    "area-y": ["fill"],
    "linear-regression-y": ["stroke"],
  };

  let optionals = $derived(OPTIONAL_CHANNELS[config.mark] ?? []);
</script>

<div class="mark-editor">
  <div class="mark-editor-header">
    <select bind:value={config.mark}>
      {#each MARK_TYPES as mt}
        <option value={mt}>{MARK_TYPE_LABELS[mt]}</option>
      {/each}
    </select>
    <button class="delete-mark" onclick={ondelete}>Delete</button>
  </div>

  <ChannelSelector title="X" columns={columns} bind:value={config.x} required />
  <ChannelSelector title="Y" columns={columns} bind:value={config.y} required />

  {#if optionals.includes("fill")}
    <ChannelSelector title="Fill" columns={columns} bind:value={config.fill} />
  {/if}
  {#if optionals.includes("stroke")}
    <ChannelSelector title="Stroke" columns={columns} bind:value={config.stroke} />
  {/if}
</div>

<style>
  .mark-editor {
    border: 1px solid #ddd;
    padding: 0.75rem;
    margin-bottom: 0.5rem;
    border-radius: 4px;
  }
  .mark-editor-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
  }
  .delete-mark {
    background: none;
    border: none;
    text-decoration: underline;
    cursor: pointer;
    color: #c00;
  }
</style>
