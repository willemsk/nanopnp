import { defineConfig } from "vite";

// One ES module with its own React and Plotly inside, and one stylesheet, into the Python package.
export default defineConfig({
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
  build: {
    lib: { entry: "src/index.tsx", formats: ["es"], fileName: () => "index.js", cssFileName: "index" },
    outDir: "nanopnp_trial_fields/static",
    emptyOutDir: true,
    minify: true,
    rolldownOptions: { output: { minify: true } },
    chunkSizeWarningLimit: 5000,
  },
});
