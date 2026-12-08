// The suites' bar: Build's four suites and Use's two, each with its Lucide icon, the one shown marked. A suite
// no plugin has moved yet shows the frame's notice in its tools.

import { Button, Group, Toolbar } from "react-aria-components";
import { SUITES } from "./commands";
import { Icon } from "./icons";
import { store, useFrame } from "./store";

export function ActivityBar() {
  const { suite } = useFrame();
  return (
    <nav className="np-ActivityBar" data-region="suites" aria-label="Suites">
      <Toolbar orientation="vertical" aria-label="Suites" className="np-SuitesToolbar">
        {(["Build", "Use"] as const).map((group) => (
          <Group key={group} aria-labelledby={`np-suites-${group}`} className="np-SuiteGroup">
            <div id={`np-suites-${group}`} className="np-SuiteHead">
              {group}
            </div>
            {SUITES.filter((each) => each.group === group).map((each) => (
              <Button
                key={each.id}
                className="np-Suite"
                data-suite={each.id}
                aria-current={each.id === suite ? "page" : undefined}
                onPress={() => store.set({ suite: each.id })}
              >
                <Icon name={each.id} size={20} />
                <span>{each.title}</span>
              </Button>
            ))}
          </Group>
        ))}
      </Toolbar>
    </nav>
  );
}
