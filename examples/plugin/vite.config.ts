// One ES module, index.js, with the plugin as its default export, into the Python package's static/.
import { defineConfig } from "vite";

export default defineConfig({
  publicDir: false,
  build: {
    outDir: "nanopnp_example_plugin/static",
    emptyOutDir: true,
    lib: { entry: "src/index.ts", formats: ["es"], fileName: () => "index.js" },
  },
});
