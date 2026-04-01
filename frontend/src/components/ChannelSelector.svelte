<script lang="ts">
  let {
    title,
    columns,
    value = $bindable(),
    required = false,
  }: {
    title: string;
    columns: string[];
    value: string | null | undefined;
    required?: boolean;
  } = $props();

  let show = $state(required || value != null);

  function toggle() {
    if (required) return;
    show = !show;
    if (!show) value = undefined;
  }
</script>

<div class="channel-selector">
  <div class="channel-header">
    <span class="channel-title">{title}</span>
    {#if show}
      <select bind:value onchange={() => {}}>
        {#each columns as col}
          <option value={col}>{col}</option>
        {/each}
      </select>
    {/if}
    {#if !required}
      <button class="channel-toggle" onclick={toggle}>
        {show ? "−" : "+"}
      </button>
    {/if}
  </div>
</div>

<style>
  .channel-selector {
    margin-bottom: 0.25rem;
  }
  .channel-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .channel-title {
    font-weight: 600;
    min-width: 3rem;
  }
  select {
    flex: 1;
  }
  .channel-toggle {
    background: none;
    border: none;
    cursor: pointer;
    font-size: 1.1rem;
    padding: 0 0.25rem;
  }
</style>
