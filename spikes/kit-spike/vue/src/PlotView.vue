<script setup lang="ts">
// A map or a cut line. Created once per view; moving its tab or splitting keeps this instance.
import { onBeforeUnmount, onMounted, ref, watch } from "vue";
import { api, type MapData } from "./shared/api";
import { plotCut, plotMap, purgePlot, resizePlot } from "./shared/plots";
import { bump, labels, mapOf, mounts, revs, saved, zOf } from "./store";

const props = defineProps<{ id: string; kind: "map" | "cut"; run: string; quantity: string }>();
const box = ref<HTMLDivElement>();
let map: MapData | undefined, seq = 0, drawn = false, stale = false;

async function draw() {
  // Plotly cannot draw into a hidden tab: draw when it is shown.
  if (!box.value!.offsetWidth) return void (stale = true);
  stale = false;
  const mine = ++seq, label = labels[props.quantity];
  if (props.kind === "map") {
    map ??= await api.map(props.run, props.quantity);
    if (mine !== seq) return;
    await plotMap(box.value!, map, { ...mapOf(props.id), cutZ: zOf(props.run), label });
  } else {
    const cut = await api.cut(props.run, props.quantity, zOf(props.run));
    if (mine !== seq) return;
    await plotCut(box.value!, cut, label);
  }
  drawn = true;
  bump(revs, props.id);
}

const observer = new ResizeObserver(() => (stale ? draw() : drawn && resizePlot(box.value!)));
onMounted(() => {
  bump(mounts, props.id);
  observer.observe(box.value!);
  draw();
});
onBeforeUnmount(() => {
  observer.disconnect();
  purgePlot(box.value!);
});
watch(() => [zOf(props.run), saved.theme, props.kind === "map" && mapOf(props.id)], draw, { deep: true });
</script>

<template>
  <div ref="box" class="plot" role="img" :aria-label="`${kind === 'map' ? 'Map' : 'Cut line'} of ${labels[quantity]}, run ${run}, cut at z = ${saved.cut[run] ?? 0} nm`" />
</template>
