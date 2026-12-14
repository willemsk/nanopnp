// The suites' bar (WB-103): a slim column of icons, Build's four suites over Use's two, each named with its title
// and its chord, the one shown marked. While the project tree is folded, the four suites whose items the tree lists
// carry its branch's count and state, so that the fold leaves no strip of its own. From 768 to 960 px its head holds
// the drawer's button (WB-104).

import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Button, Separator, Toolbar, Tooltip, TooltipTrigger } from "react-aria-components";
import { commands } from "../platform/commands";
import { ariaChordOf, chordOf, SUITES } from "./commands";
import { Icon } from "./icons";
import { folds, setFrame, store, useFrame } from "./store";

/** The tree's branch each suite's icon shows while the tree is folded, with its words for one and for more. */
const BRANCHES: Record<string, { kind: string; one: string; more: string }> = {
  molecular: { kind: "molecular", one: "model", more: "models" },
  continuum: { kind: "continuum", one: "model", more: "models" },
  physics: { kind: "physics", one: "model", more: "models" },
  study: { kind: "study", one: "study", more: "studies" },
};

// The bar draws again as a chord is rebound.
function useChords(): void {
  const [, tick] = useState(0);
  useEffect(() => commands.onChange(() => tick((n) => n + 1)), []);
}

// React Aria's button passes no `aria-keyshortcuts`: the bar writes it on the button itself.
function useKeyShortcuts(chord: string | null) {
  const button = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => {
    if (chord === null) button.current?.removeAttribute("aria-keyshortcuts");
    else button.current?.setAttribute("aria-keyshortcuts", chord);
  });
  return button;
}

function SuiteButton({
  id,
  label,
  current,
  onPress,
  children,
}: {
  id: string;
  label: string;
  current: boolean;
  onPress: () => void;
  children: ReactNode;
}) {
  const button = useKeyShortcuts(ariaChordOf(`app:suite-${id}`));
  return (
    <Button
      ref={button}
      className="np-Suite"
      data-suite={id}
      aria-label={label}
      aria-current={current ? "page" : undefined}
      onPress={onPress}
    >
      {children}
    </Button>
  );
}

export function ActivityBar({ head }: { head?: ReactNode }) {
  useChords();
  const { suite, project, frame } = useFrame();
  const folded = folds(frame).rail && project?.name != null;
  const groups = (["Build", "Use"] as const).map((group) => SUITES.filter((each) => each.group === group));
  return (
    <nav className="np-ActivityBar" data-region="suites" aria-label="Suites">
      {head}
      <Toolbar orientation="vertical" aria-label="Suites" className="np-SuitesToolbar">
        {groups.map((group, index) => [
          index > 0 && <Separator key={`-${group[0].id}`} orientation="horizontal" className="np-SuiteSeparator" />,
          ...group.map((each) => {
            const branch = folded ? BRANCHES[each.id] : undefined;
            const items = branch === undefined ? [] : (project?.items[branch.kind] ?? []);
            const changed = items.some((item) => item.changed);
            const blocked = items.some((item) => item.refused);
            const counted =
              branch === undefined
                ? ""
                : `, ${items.length} ${items.length === 1 ? branch.one : branch.more}${changed ? ", changed" : ""}${blocked ? ", blocked" : ""}`;
            const chord = chordOf(`app:suite-${each.id}`);
            return (
              <TooltipTrigger key={each.id} delay={300}>
                <SuiteButton
                  id={each.id}
                  label={`${each.title}${counted}`}
                  current={each.id === suite}
                  onPress={() => {
                    // The suite shown again unfolds the tree its icon stands for.
                    if (each.id === suite && folded) setFrame({ rail_folded: false });
                    else store.set({ suite: each.id });
                  }}
                >
                  <Icon name={each.id} size={20} />
                  {branch !== undefined && (
                    <span className="np-SuiteCount" aria-hidden="true">
                      {items.length}
                    </span>
                  )}
                  {blocked ? (
                    <span className="np-Refused np-SuiteState" aria-hidden="true">
                      ✕
                    </span>
                  ) : changed ? (
                    <span className="np-Mark np-SuiteState" aria-hidden="true">
                      ◆
                    </span>
                  ) : null}
                </SuiteButton>
                <Tooltip className="np-Tooltip" placement="end" offset={6}>
                  {each.title}
                  {counted}
                  {chord && <kbd>{chord}</kbd>}
                </Tooltip>
              </TooltipTrigger>
            );
          }),
        ])}
      </Toolbar>
    </nav>
  );
}
