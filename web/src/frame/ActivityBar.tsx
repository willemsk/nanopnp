// The suites' bar (WB-103): a slim column of icons, the Library over the Build suites over the Use suites, as the listing declares them
// (D1), each named with its title and its chord, the one shown marked. While the project tree is folded, each suite
// a kind of item belongs to carries its branch's count and state, so that the fold leaves no strip of its own. From 768 to 960 px its head holds
// the drawer's button (WB-104).

import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Button, Separator, Toolbar, Tooltip, TooltipTrigger } from "react-aria-components";
import { commands } from "../platform/commands";
import { STACKED } from "../platform/narrow";
import { countWords, suitebox } from "../platform/suites";
import { ariaChordOf, chordOf } from "./commands";
import { Icon } from "./icons";
import { useMedia } from "./media";
import { useSuites } from "./selecting";
import { folds, setFrame, store, useFrame } from "./store";

/** The tree's branch a suite's icon shows while the tree is folded: its kind's, with its words for one and more. */
function branchOf(suite: string): { kind: string; one: string; more: string } | undefined {
  const kind = suitebox.kinds().find((each) => each.suite === suite);
  return kind === undefined ? undefined : { kind: kind.kind, ...countWords(kind) };
}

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
  useSuites();
  const { suite, project, frame } = useFrame();
  // In a frame of one column the bar is a row, whose arrow keys are left and right.
  const across = useMedia(STACKED);
  const folded = folds(frame).rail && project?.name != null;
  const groups = (["library", "build", "use"] as const)
    .map((group) => suitebox.all().filter((each) => each.group === group))
    .filter((group) => group.length > 0);
  return (
    <nav className="np-ActivityBar" data-region="suites" aria-label="Suites">
      {head}
      <Toolbar orientation={across ? "horizontal" : "vertical"} aria-label="Suites" className="np-SuitesToolbar">
        {groups.map((group, index) => [
          index > 0 && (
            <Separator
              key={`-${group[0].id}`}
              orientation={across ? "vertical" : "horizontal"}
              className="np-SuiteSeparator"
            />
          ),
          ...group.map((each) => {
            const branch = folded ? branchOf(each.id) : undefined;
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
                    // The suite shown again unfolds the tree its icon stands for, and so does another in one column.
                    if (each.id === suite && folded) setFrame({ rail_folded: false });
                    store.set({ suite: each.id, treeFolded: false });
                  }}
                >
                  <Icon name={each.icon} size={20} />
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
