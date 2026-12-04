<script setup lang="ts">
// Twenty evenly spaced rows of the run's cut, refreshed when the cut moves.
import { nextTick, onMounted, ref, watch } from "vue";
import { api } from "./shared/api";
import { bump, labels, mounts, revs, zOf } from "./store";

const props = defineProps<{ id: string; run: string; quantity: string }>();
const rows = ref<[number, number][]>([]), unit = ref(""), z = ref(0);
let seq = 0;

async function load() {
  const mine = ++seq, cut = await api.cut(props.run, props.quantity, zOf(props.run));
  if (mine !== seq) return;
  const last = cut.r.length - 1;
  rows.value = Array.from({ length: 20 }, (_, i) => Math.round((i * last) / 19)).map((k) => [cut.r[k], cut.values[k]]);
  [unit.value, z.value] = [cut.unit, cut.z];
  await nextTick();
  bump(revs, props.id);
}

onMounted(() => {
  bump(mounts, props.id);
  load();
});
watch(() => zOf(props.run), load);
</script>

<template>
  <div class="table-view" tabindex="0" role="region" :aria-label="`Table ${id}`">
    <q-markup-table dense flat square separator="horizontal" class="cut-table">
      <caption>{{ labels[quantity] }} along the cut at z = {{ z }} nm, run {{ run }}: 20 evenly spaced points</caption>
      <thead><tr><th scope="col">r (nm)</th><th scope="col">{{ labels[quantity] }} ({{ unit }})</th></tr></thead>
      <tbody>
        <tr v-for="[r, value] in rows" :key="r"><td>{{ r.toFixed(3) }}</td><td>{{ value.toPrecision(5) }}</td></tr>
      </tbody>
    </q-markup-table>
  </div>
</template>
