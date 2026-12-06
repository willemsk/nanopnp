// The properties pane: the active view's form, else the suite's tools, each drawn by the host's form.

import { useEffect, useState } from "react";
import { toolbox } from "../platform/tools";
import { workspace } from "../platform/workspace";
import { SUITES } from "./commands";
import { FormView } from "./Form";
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

export function Properties() {
  useRedraw();
  const { suite } = useFrame();
  const tools = toolbox.of(suite);
  const title = SUITES.find((each) => each.id === suite)?.title ?? suite;
  return (
    <aside className="np-Properties" data-region="properties" aria-label="Properties">
      <h2 className="np-PaneHead">Properties</h2>
      <FormView form={workspace.properties()} empty="The active view has no values to set." />
      <h2 className="np-PaneHead">{title} tools</h2>
      {tools.length === 0 ? (
        <p className="np-Empty" data-not-moved={suite}>
          {title} has not moved to the new workbench yet. Open it with <code>nanopnp gui --classic</code>.
        </p>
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
