import { defineConfig } from "vite";

// One ES module, into the Python package; scripts/molstar.mjs then puts Mol*'s own two files beside it.
export default defineConfig({
  build: {
    lib: { entry: "src/index.ts", formats: ["es"], fileName: () => "index.js" },
    outDir: "nanopnp_trial_molecule/static",
    emptyOutDir: true,
    minify: true,
    rolldownOptions: { output: { minify: true } },
  },
});
