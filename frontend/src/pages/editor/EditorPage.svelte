<script lang="ts">
  import PlotEditor from "../../components/PlotEditor.svelte";
  import { loadPageData } from "../../page_data/load.ts";
  import { appState, basePath } from "../../store.svelte.ts";
  import { defaultMark } from "../../lib/types.ts";
  import type { PlotConfig, SavedPlot } from "../../lib/types.ts";

  interface EditorPageData {
    database_name: string;
    table_name: string | null;
    sql: string | null;
    columns: string[];
    plot: PlotConfig;
    plot_id: string | null;
    saved_plots: SavedPlot[];
    can_edit: boolean;
  }

  const pageData = loadPageData<EditorPageData>();
  appState.databaseName = pageData.database_name;

  let title = $state(pageData.plot.title || "");
  let config: PlotConfig = $state({
    ...pageData.plot,
    marks:
      pageData.plot.marks.length > 0
        ? pageData.plot.marks
        : pageData.columns.length > 0
          ? [defaultMark(pageData.columns)]
          : [],
  });

  let saving = $state(false);
  let savedId = $state<string | null>(pageData.plot_id);
  let message = $state("");

  // Data fetching state
  let data = $state<Record<string, unknown>[]>([]);
  let columns = $state<string[]>(pageData.columns);
  let tableName = $state(pageData.table_name || "");
  let sqlQuery = $state(pageData.sql || "");
  let truncated = $state(false);
  let loading = $state(false);

  async function fetchData() {
    if (!tableName && !sqlQuery) return;
    loading = true;
    try {
      let url: string;
      if (sqlQuery) {
        url = `/${pageData.database_name}.json?sql=${encodeURIComponent(sqlQuery)}&_shape=objects&_size=max`;
      } else {
        url = `/${pageData.database_name}/${encodeURIComponent(tableName)}.json?_shape=objects&_size=max`;
      }
      const resp = await fetch(url);
      const json = await resp.json();
      data = json.rows ?? [];
      truncated = json.truncated ?? false;
      if (data.length > 0) {
        columns = Object.keys(data[0]!);
      }
    } catch (e) {
      console.error("Failed to fetch data:", e);
    }
    loading = false;
  }

  // Auto-fetch on mount if we have a table/sql
  if (tableName || sqlQuery) {
    fetchData();
  }

  async function save() {
    saving = true;
    message = "";
    const body = JSON.stringify({ title, config });

    let resp: Response;
    if (savedId) {
      resp = await fetch(
        `/${pageData.database_name}/-/api/plot/${savedId}/update`,
        { method: "POST", headers: { "Content-Type": "application/json" }, body },
      );
    } else {
      resp = await fetch(`/${pageData.database_name}/-/api/plot/create`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
      });
    }

    if (resp.ok) {
      const json = await resp.json();
      if (!savedId && json.id) {
        savedId = json.id;
        // Update URL without reload
        history.replaceState(null, "", `${basePath()}/${savedId}`);
      }
      message = "Saved!";
    } else {
      message = "Save failed.";
    }
    saving = false;
  }
</script>

<h1>{savedId ? "Edit Plot" : "New Plot"}</h1>

<p><a href={basePath()}>&larr; Back to plots</a></p>

<div class="editor-layout">
  <div class="config-panel">
    <label>
      <strong>Title</strong>
      <input type="text" bind:value={title} placeholder="Plot title" />
    </label>

    <label>
      <strong>Table</strong>
      <input
        type="text"
        bind:value={tableName}
        placeholder="table_name"
      />
    </label>

    <label>
      <strong>SQL</strong>
      <input
        type="text"
        bind:value={sqlQuery}
        placeholder="SELECT * FROM ..."
      />
    </label>

    <button onclick={fetchData} disabled={loading}>
      {loading ? "Loading..." : "Fetch Data"}
    </button>

    {#if truncated}
      <p class="warning">Data truncated — not all rows returned.</p>
    {/if}
  </div>

  {#if columns.length > 0}
    <PlotEditor bind:config {columns} {data} />
  {:else if !loading}
    <p>Enter a table name or SQL query and click "Fetch Data" to start.</p>
  {/if}

  {#if pageData.can_edit}
    <div class="save-bar">
      <button onclick={save} disabled={saving}>
        {saving ? "Saving..." : savedId ? "Update Plot" : "Save Plot"}
      </button>
      {#if message}
        <span class="save-message">{message}</span>
      {/if}
    </div>
  {/if}
</div>

<style>
  .editor-layout {
    max-width: 800px;
  }
  .config-panel {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    margin-bottom: 1rem;
  }
  .config-panel label {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
  }
  .config-panel input {
    padding: 0.25rem 0.5rem;
  }
  .save-bar {
    margin-top: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .save-message {
    color: #080;
  }
  .warning {
    color: #c60;
    font-style: italic;
  }
</style>
