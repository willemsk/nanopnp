import { defineConfig } from "vite";

// One build for the measured host (dist/) and one for the server-free demo (demo/, relative paths).
export default defineConfig(({ mode }) => ({
  define: { __DEMO__: JSON.stringify(mode === "demo") },
  base: mode === "demo" ? "./" : "/",
  build: { outDir: mode === "demo" ? "demo" : "dist", emptyOutDir: true, chunkSizeWarningLimit: 2000 },
}));
