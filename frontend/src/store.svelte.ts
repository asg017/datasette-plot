/**
 * Global reactive state using Svelte 5 $state rune.
 */
export const appState = $state({
  databaseName: "",
});

export function basePath(): string {
  return appState.databaseName ? `/${appState.databaseName}/-/plot` : "";
}

export function apiBasePath(): string {
  return appState.databaseName ? `/${appState.databaseName}/-/api/plot` : "";
}
