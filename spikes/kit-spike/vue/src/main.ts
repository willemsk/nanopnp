import { createApp } from "vue";
import { Quasar } from "quasar";
import iconSet from "quasar/icon-set/svg-material-icons";
import "quasar/dist/quasar.css";
import "dockview-vue/dist/styles/dockview.css";
import "./shared/tokens.css";
import "./app.css";
import App from "./App.vue";

createApp(App).use(Quasar, { iconSet }).mount("#app");
