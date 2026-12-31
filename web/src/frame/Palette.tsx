// The command palette: the commands run lately first, then every command by its area, searched as typed
// with the typed words marked, each with its chord; one that does not apply now is listed and cannot run, and one
// marked `hidden` is not listed. The ids are not shown (REV-237). Typed words find the settings too, by their
// titles, descriptions and keywords, each opening the settings at it. The list's focus is virtual, so that the
// arrows move through it while the search keeps the keys, and Enter runs the command marked, the first match until
// an arrow moves.

import { Fragment, type ReactNode, useEffect, useMemo, useState } from "react";
import {
  Autocomplete,
  Collection,
  Dialog,
  Header,
  Input,
  ListBox,
  ListBoxItem,
  ListBoxSection,
  Modal,
  ModalOverlay,
  SearchField,
} from "react-aria-components";
import { commands } from "../platform/commands";
import { chordOf } from "./commands";
import { type SettingView, store, useFrame } from "./store";

const RECENT_KEPT = 5;
const recent: string[] = [];

// The areas in the order the palette lists them, each with the ids of the frame's commands it holds; a plugin's
// command stands under *Plugins*.
const AREAS: [string, RegExp][] = [
  [
    "Project",
    /^app:(new-project|open-project|open-library|new-study|import-case|export|requests|reload|settings|assistant-settings|quit)$/,
  ],
  ["Edit", /^app:(undo|redo)$/],
  [
    "View and layout",
    /^(app:(toggle-[a-z]+|focus|changed-only|bottom-[a-z]+|show-(changes|problems|queue|requests|log))|workspace:(?!show-plugins$).+)$/,
  ],
  ["Go to a suite", /^app:(suite-.+|back)$/],
  ["Help", /^(app:(help|route|glossary)|workspace:show-plugins)$/],
];
const PLUGINS = "Plugins";
const SETTINGS = "Settings";

const areaOf = (id: string): string => AREAS.find(([, ids]) => ids.test(id))?.[0] ?? PLUGINS;

/** A setting's words the palette searches: its title, its description and its keywords. */
const settingWords = (setting: SettingView): string =>
  [setting.title, setting.description, ...(setting.keywords ?? [])].join(" ").toLowerCase();

/** The label with each typed word marked. */
function marked(label: string, words: string[]): ReactNode {
  if (words.length === 0) return label;
  const pattern = new RegExp(`(${words.map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "gi");
  return label.split(pattern).map((part, index) =>
    // biome-ignore lint/suspicious/noArrayIndexKey: the parts of one label keep their order
    index % 2 === 1 ? <mark key={index}>{part}</mark> : <Fragment key={index}>{part}</Fragment>,
  );
}

export function Palette() {
  const { dialog, opening, settings } = useFrame();
  const [text, setText] = useState(opening);
  const open = dialog === "palette";
  // Each opening starts from its own text: a search left from the last time is not kept.
  useEffect(() => {
    if (open) setText(opening);
  }, [open, opening]);
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const sections = useMemo(() => {
    if (!open) return [];
    const typed = text.toLowerCase().split(/\s+/).filter(Boolean);
    const listed = commands
      .list()
      .filter((each) => each.id !== "app:palette" && commands.get(each.id)?.hidden !== true)
      .filter((each) => typed.every((word) => each.label.toLowerCase().includes(word)))
      .sort((a, b) => a.label.localeCompare(b.label));
    const lately = recent
      .map((id) => listed.find((each) => each.id === id))
      .filter((each) => each !== undefined)
      .map((each) => ({ ...each, key: `recent:${each.id}` }));
    // A setting is found by a typed word alone: with nothing typed the list holds the commands.
    const found = settings
      .filter(
        (each) => each.id !== "keys" && typed.length > 0 && typed.every((word) => settingWords(each).includes(word)),
      )
      .map((each) => ({ id: each.id, label: each.title, keys: [], key: `setting:${each.id}` }));
    return [
      ...(lately.length > 0 && typed.length === 0 ? [{ id: "Recently used", items: lately }] : []),
      ...[...AREAS.map(([area]) => area), PLUGINS]
        .map((area) => ({
          id: area,
          items: listed.filter((each) => areaOf(each.id) === area).map((each) => ({ ...each, key: each.id })),
        }))
        .filter((section) => section.items.length > 0),
      ...(found.length > 0 ? [{ id: SETTINGS, items: found }] : []),
    ];
  }, [text, open, settings]);
  const close = (): void => {
    setText("");
    store.set({ dialog: null, opening: "" });
  };
  return (
    <ModalOverlay className="np-Overlay" isOpen={open} isDismissable onOpenChange={(isOpen) => !isOpen && close()}>
      <Modal className="np-Palette">
        <Dialog className="np-Dialog" aria-label="Command palette">
          <Autocomplete inputValue={text} onInputChange={setText}>
            <SearchField className="np-PaletteSearch" aria-label="Search the commands" autoFocus>
              <Input className="np-Input" placeholder="Type a command" />
            </SearchField>
            <ListBox
              aria-label="Commands"
              className="np-PaletteList"
              items={sections}
              renderEmptyState={() => <p className="np-Empty">No command matches.</p>}
              onAction={(key) => {
                const chosen = String(key);
                if (chosen.startsWith("setting:")) {
                  const setting = settings.find((each) => `setting:${each.id}` === chosen);
                  store.set({ dialog: "settings", opening: setting?.title ?? "" });
                  return;
                }
                const id = chosen.replace(/^recent:/, "");
                close();
                recent.splice(0, recent.length, id, ...recent.filter((each) => each !== id).slice(0, RECENT_KEPT - 1));
                void commands.execute(id).catch((error: unknown) => console.warn(error));
              }}
            >
              {(section) => (
                <ListBoxSection id={section.id} className="np-PaletteSection">
                  <Header className="np-PaletteHead">{section.id}</Header>
                  <Collection items={section.items}>
                    {(each) => (
                      <ListBoxItem
                        id={each.key}
                        textValue={each.label}
                        className="np-PaletteItem"
                        isDisabled={section.id !== SETTINGS && !commands.enabled(each.id)}
                      >
                        <span>{marked(each.label, words)}</span>
                        {section.id !== SETTINGS && chordOf(each.id) && <kbd>{chordOf(each.id)}</kbd>}
                      </ListBoxItem>
                    )}
                  </Collection>
                </ListBoxSection>
              )}
            </ListBox>
          </Autocomplete>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
