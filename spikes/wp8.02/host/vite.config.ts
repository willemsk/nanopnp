import { defineConfig } from "vite";

// One build for the measured host (dist/), served by server/server.py, and one for the static page
// (static/, relative paths), which replays the files the server's --freeze wrote.
export default defineConfig(({ mode }) => ({
  define: { __STATIC__: JSON.stringify(mode === "static") },
  base: mode === "static" ? "./" : "/",
  build: { outDir: mode === "static" ? "static" : "dist", emptyOutDir: true, chunkSizeWarningLimit: 2000 },
}));
