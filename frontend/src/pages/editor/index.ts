import { mount } from "svelte";
import EditorPage from "./EditorPage.svelte";

const app = mount(EditorPage, {
  target: document.getElementById("app-root")!,
});

export default app;
