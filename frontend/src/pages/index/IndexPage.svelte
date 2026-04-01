<script lang="ts">
  import { loadPageData } from "../../page_data/load.ts";
  import { appState, basePath } from "../../store.svelte.ts";
  import type { SavedPlot } from "../../lib/types.ts";

  interface IndexPageData {
    database_name: string;
    saved_plots: SavedPlot[];
    can_edit: boolean;
  }

  const pageData = loadPageData<IndexPageData>();
  appState.databaseName = pageData.database_name;

  let plots = $state(pageData.saved_plots);

  async function deletePlot(id: string) {
    if (!confirm("Delete this plot?")) return;
    const resp = await fetch(
      `/${pageData.database_name}/-/api/plot/${id}/delete`,
      { method: "POST", headers: { "Content-Type": "application/json" } },
    );
    if (resp.ok) {
      plots = plots.filter((p) => p.id !== id);
    }
  }
</script>

<h1>Saved Plots</h1>

{#if pageData.can_edit}
  <p><a href="{basePath()}/new">Create new plot</a></p>
{/if}

{#if plots.length === 0}
  <p>No saved plots yet.</p>
{:else}
  <table class="rows-and-columns">
    <thead>
      <tr>
        <th>Title</th>
        <th>Marks</th>
        <th>Updated</th>
        {#if pageData.can_edit}<th>Actions</th>{/if}
      </tr>
    </thead>
    <tbody>
      {#each plots as plot}
        <tr>
          <td><a href="{basePath()}/{plot.id}">{plot.title || "(untitled)"}</a></td>
          <td>{plot.config.marks.length} mark{plot.config.marks.length !== 1 ? "s" : ""}</td>
          <td>{new Date(plot.updated_at).toLocaleDateString()}</td>
          {#if pageData.can_edit}
            <td>
              <a href="{basePath()}/{plot.id}">Edit</a>
              |
              <button class="link-btn" onclick={() => deletePlot(plot.id)}>Delete</button>
            </td>
          {/if}
        </tr>
      {/each}
    </tbody>
  </table>
{/if}

<style>
  .link-btn {
    background: none;
    border: none;
    text-decoration: underline;
    cursor: pointer;
    color: #c00;
    padding: 0;
  }
</style>
