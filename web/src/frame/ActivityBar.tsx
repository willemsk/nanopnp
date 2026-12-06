// The suites' bar: Build's four suites and Use's two, the one shown marked. A suite no plugin has moved
// yet shows the frame's notice in its tools.

import { Button, Group, Toolbar } from "react-aria-components";
import { SUITES } from "./commands";
import { store, useFrame } from "./store";

const ICONS: Record<string, string> = {
  molecular: "M12 3l7.8 4.5v9L12 21l-7.8-4.5v-9z",
  meso: "M5 19V9l7-5 7 5v10M9 19v-6h6v6",
  continuum: "M12 4l8 15H4z",
  physics: "M4 12c3-7 5-7 8 0s5 7 8 0",
  study: "M5 5h10v10H5zM9 9h10v10H9z",
  analysis: "M3 13c3 0 3-7 6-7s3 12 6 12 3-7 6-7",
};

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
                <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">
                  <path d={ICONS[each.id]} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
                </svg>
                <span>{each.title}</span>
              </Button>
            ))}
          </Group>
        ))}
      </Toolbar>
    </nav>
  );
}
