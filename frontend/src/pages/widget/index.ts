/**
 * Inline plot widget injected on table/query pages via extra_js_urls.
 * Provides a "Show Plot" toggle that renders an Observable Plot inline.
 */
import { mount, unmount } from "svelte";
import WidgetApp from "./WidgetApp.svelte";

function init() {
  // Find the target element (after the filter/SQL form)
  const target =
    document.querySelector("form.sql") ??
    document.querySelector("form.filters");

  if (!target) return;

  const container = document.createElement("div");
  container.id = "datasette-plot-widget";
  target.insertAdjacentElement("afterend", container);

  mount(WidgetApp, { target: container });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
