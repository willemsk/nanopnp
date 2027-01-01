// Help: a page in sections, listed on the left: getting started, the keys, the glossary with its search,
// and about, with the versions and the plugins; from F1 or the Help menu.

import { type ReactNode, useEffect, useState } from "react";
import { Button, Dialog, Heading, Input, Modal, ModalOverlay, SearchField } from "react-aria-components";
import { commands } from "../platform/commands";
import { chordOf } from "./commands";
import { DOCUMENTATION } from "./documentation";
import { Sentence } from "./Math";
import { store, useFrame } from "./store";
import { Term } from "./Term";

const SECTIONS: [string, string][] = [
  ["start", "Getting started"],
  ["keys", "Keys"],
  ["glossary", "Glossary"],
  ["about", "About"],
];

function Start() {
  return (
    <>
      <p>
        A <Term id="project" /> contains the models you build and the <Term id="study">studies</Term> that use them. The{" "}
        <Term id="suite">suites</Term> on the left take you from a structure to a result. Molecular, Meso, Continuum and
        Physics build the models, Study runs them, and Analysis shows the results.
      </p>
      <ol className="np-Steps">
        <li>
          Create an empty project, or one from a <Term id="case-file" />, on the start page or in the File menu.
        </li>
        <li>Select an item in the project tree to see its values in the properties panel.</li>
        <li>
          A <Term id="changed-mark">diamond</Term> marks a value changed from its default. The title bar shows how many
          there are. Press the number to see the list.
        </li>
        <li>
          The <Term id="queue" />, the log and the problems are in the bottom panel. A <Term id="blocked" /> build shows
          which field to fix.
        </li>
      </ol>
      <p>
        The user guide has the full walk-through:{" "}
        <a href={`${DOCUMENTATION}guide/`} target="_blank" rel="noreferrer">
          nanopnp user guide
        </a>
        .
      </p>
    </>
  );
}

function Keys() {
  const listed = commands
    .list()
    .filter((each) => each.keys.length > 0)
    .sort((a, b) => a.label.localeCompare(b.label));
  return (
    <>
      <table className="np-Table">
        <tbody>
          {listed.map((each) => (
            <tr key={each.id}>
              <td>{each.label}</td>
              <td>
                <kbd>{chordOf(each.id)}</kbd>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="np-Help">Change a key in Settings, Keyboard shortcuts.</p>
    </>
  );
}

function Glossary({ at }: { at: string }) {
  const { glossary } = useFrame();
  const [text, setText] = useState("");
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const found = glossary.filter((each) =>
    words.every((word) => `${each.name} ${each.meaning}`.toLowerCase().includes(word)),
  );
  useEffect(() => {
    if (!at) return;
    setText("");
    document.getElementById(`np-glossary-${at}`)?.scrollIntoView({ block: "center" });
  }, [at]);
  return (
    <>
      <SearchField aria-label="Search the glossary" value={text} onChange={setText}>
        <Input className="np-Input" placeholder="Search the glossary" />
      </SearchField>
      <dl className="np-Glossary">
        {found.map((each) => (
          <div
            key={each.id}
            id={`np-glossary-${each.id}`}
            data-glossary={each.id}
            className={each.id === at ? "np-At" : undefined}
          >
            <dt>{each.name}</dt>
            <dd>
              <Sentence text={each.meaning} />
            </dd>
          </div>
        ))}
      </dl>
      {found.length === 0 && <p className="np-Empty">No term matches.</p>}
    </>
  );
}

function About() {
  const { project } = useFrame();
  return (
    <>
      <p>
        nanopnp <span className="np-Num">{project?.version}</span>
      </p>
      <p>Open source under the BSD 3-Clause licence.</p>
      <Button
        className="np-Button"
        onPress={() => {
          store.set({ dialog: null });
          void commands.execute("workspace:show-plugins");
        }}
      >
        Show plugins
      </Button>
    </>
  );
}

const BODIES: Record<string, (props: { at: string }) => ReactNode> = {
  start: Start,
  keys: Keys,
  glossary: Glossary,
  about: About,
};

export function Help() {
  const { dialog, opening } = useFrame();
  const [section, setSection] = useState("start");
  // A marker opens the help at `glossary#<term>`; F1 and the menus open it where it was left.
  const [opened, at = ""] = dialog === "help" ? opening.split("#") : [""];
  useEffect(() => {
    if (opened && SECTIONS.some(([id]) => id === opened)) setSection(opened);
  }, [opened]);
  const close = (): void => store.set({ dialog: null, opening: "" });
  const Body = BODIES[section];
  return (
    <ModalOverlay
      className="np-Overlay"
      isOpen={dialog === "help"}
      isDismissable
      onOpenChange={(open) => !open && close()}
    >
      <Modal className="np-Sheet np-SettingsSheet np-HelpSheet">
        <Dialog className="np-Dialog np-SettingsDialog" aria-labelledby="np-help-title">
          <div className="np-DialogHead">
            <Heading slot="title" id="np-help-title" className="np-DialogTitle">
              Help
            </Heading>
            <Button className="np-Button" onPress={close} autoFocus>
              Close
            </Button>
          </div>
          <div className="np-SettingsBody">
            <nav className="np-SettingsNav" aria-label="Help sections">
              <ul>
                {SECTIONS.map(([id, title]) => (
                  <li key={id}>
                    <Button
                      className="np-NavItem"
                      aria-current={id === section ? "page" : undefined}
                      onPress={() => setSection(id)}
                    >
                      {title}
                    </Button>
                  </li>
                ))}
              </ul>
            </nav>
            <section className="np-SheetBody" aria-labelledby="np-help-section" data-help={section}>
              <h3 className="np-SectionHead" id="np-help-section">
                {SECTIONS.find(([id]) => id === section)?.[1]}
              </h3>
              <Body at={section === "glossary" ? at : ""} />
            </section>
          </div>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
