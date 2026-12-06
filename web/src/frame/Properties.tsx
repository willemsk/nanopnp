// The properties pane: one form, titled with what it belongs to. The active view's form where it gives
// one, else the suite's tools, each drawn by the host's form. A suite no plugin has moved yet shows its
// notice in the view area, not here.

import { useEffect, useState } from "react";
import { toolbox } from "../platform/tools";
import { workspace } from "../platform/workspace";
import { SUITES } from "./commands";
import { FormView } from "./Form";
import { PaneHead } from "./PaneHead";
import { useFrame } from "./store";

function useRedraw(): void {
  const [, tick] = useState(0);
  useEffect(() => {
    const again = () => tick((n) => n + 1);
    const stops = [workspace.onProperties(again), workspace.onLayout(again), toolbox.on(again)];
    return () => {
      for (const stop of stops) stop();
    };
  }, []);
}

const hasFields = (form: ReturnType<typeof workspace.properties>): boolean =>
  form?.sections.some((section) => section.fields.length > 0) === true;

export function Properties({ head = true }: { head?: boolean }) {
  useRedraw();
  const { suite } = useFrame();
  const tools = toolbox.of(suite);
  const title = SUITES.find((each) => each.id === suite)?.title ?? suite;
  const form = workspace.properties();
  const view = workspace.activeTitle();
  const following = hasFields(form);
  return (
    <aside className="np-Properties" data-region="properties" aria-label="Properties">
      {head && <PaneHead size="properties_px" title="Properties" />}
      {following ? (
        <section className="np-Tool" aria-label={`${view}: properties`} data-follows="view">
          <p className="np-Follows">
            <span className="np-Muted">Active view</span> <strong>{view}</strong>
          </p>
          <FormView form={form} empty="" />
        </section>
      ) : tools.length === 0 ? (
        <p className="np-Empty">{view ? `${view} has no values to set.` : `${title} has no tools yet.`}</p>
      ) : (
        tools.map((tool) => (
          <section key={tool.id} className="np-Tool" aria-label={tool.title} data-tool={tool.id}>
            <h3 className="np-ToolHead">{tool.title}</h3>
            <FormView form={tool.pane()} empty="This tool has no values." />
          </section>
        ))
      )}
    </aside>
  );
}
