import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";

export default defineConfig({
  plugins: [vue({ template: { transformAssetUrls } }), quasar({ sassVariables: false })],
  // Plotly in a chunk of its own, so the size measure can tell the candidate's code from it.
  build: { rolldownOptions: { output: { codeSplitting: { groups: [{ name: "plotly", test: /plotly/ }] } } } },
});
