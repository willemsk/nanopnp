import { defineConfig } from "vite";

// One ES module with its own libraries inside, into the Python package.
export default defineConfig({
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
  build: {
    lib: { entry: "src/index.ts", formats: ["es"], fileName: () => "index.js", cssFileName: "index" },
    outDir: "nanopnp_trial_volume/static",
    emptyOutDir: true,
    minify: true,
    rolldownOptions: { output: { minify: true } },
    chunkSizeWarningLimit: 5000,
  },
});
