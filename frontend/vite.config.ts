import { defineConfig } from "vite";
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { readFileSync, writeFileSync } from "fs";
import { compile } from "json-schema-to-typescript";
import { glob } from "glob";

const DEV_PORT = 5180;

export default defineConfig({
  server: {
    port: DEV_PORT,
    strictPort: true,
    cors: true,
    hmr: { host: "localhost", port: DEV_PORT, protocol: "ws" },
  },
  plugins: [
    svelte(),
    {
      name: "page-data-types",
      async buildStart() {
        const files = glob.sync("src/page_data/*_schema.json");
        for (const file of files) {
          const schema = JSON.parse(readFileSync(file, "utf-8"));
          const ts = await compile(schema, "");
          const outFile = file.replace("_schema.json", ".types.ts");
          writeFileSync(outFile, ts);
        }
      },
      async handleHotUpdate({ file, server }) {
        if (!file.endsWith("_schema.json")) return;
        const schema = JSON.parse(readFileSync(file, "utf-8"));
        const ts = await compile(schema, "");
        const outFile = file.replace("_schema.json", ".types.ts");
        writeFileSync(outFile, ts);
        const mod = server.moduleGraph.getModuleById(outFile);
        if (mod) {
          server.moduleGraph.invalidateModule(mod);
          return [mod];
        }
      },
    },
  ],
  build: {
    manifest: "manifest.json",
    outDir: "../datasette_plot",
    assetsDir: "static/gen",
    rollupOptions: {
      input: {
        index: "src/pages/index/index.ts",
        editor: "src/pages/editor/index.ts",
        widget: "src/pages/widget/index.ts",
      },
    },
  },
});
