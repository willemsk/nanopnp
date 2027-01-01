// How a project that holds nothing yet starts (WB-139, WB-151): one structure, dropped, chosen, fetched by its PDB ID or
// the example pore, makes the first study and its three models in one write, and Prepare structure opens on it. It
// stands in the place of the views of every suite that shows the project's own items.

import { type DragEvent, useEffect, useRef, useState } from "react";
import { Button, Input, Label, ProgressBar, TextField } from "react-aria-components";
import { commands } from "../platform/commands";
import { notices } from "../platform/notices";
import { refusalOf } from "./FormAction";
import { selectItem } from "./selecting";
import { type FirstWork, store, useFrame } from "./store";

const WRITE = "first-study";
const FETCH_SETTING = "fetch_structures";
/** The suffixes of a structure file, which the server reads; it refuses any other in words of its own. */
const STRUCTURE_FILES = [".pdb", ".ent", ".cif", ".mmcif"].flatMap((suffix) => [suffix, `${suffix}.gz`]);

/** What the write answers: the study, and its molecular model with the tool that prepares it. */
interface Made {
  select: string;
  tool: string;
  study: string;
}

const carriesFile = (event: DragEvent): boolean => event.dataTransfer.types.includes("Files");

export function FirstStudy() {
  // The work and its refusal are the page's: the panel goes with its suite while the work goes on.
  const { settings, first } = useFrame();
  const { work, refusal } = first;
  const [entry, setEntry] = useState("");
  const [over, setOver] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const choose = useRef<HTMLButtonElement>(null);
  const cancel = useRef<HTMLButtonElement>(null);
  // *Cancel* goes with the file it stops: the focus it held passes to *Choose a file…*, not to the page.
  const refocus = useRef(false);
  useEffect(() => {
    if (work !== null || !refocus.current) return;
    refocus.current = false;
    choose.current?.focus();
  }, [work]);
  const busy = work !== null;
  const fetching = settings.find((each) => each.id === FETCH_SETTING);
  const fetchable = fetching?.value === true;

  const make = (started: FirstWork, call: () => Promise<Made>): void => {
    if (store.get().first.work !== null) return;
    store.set({ first: { work: started, refusal: null } });
    let refused: string | null = null;
    call()
      .then(({ select, tool, study }) => {
        // The tree unfolds the study once it reads it, with its model selected.
        store.set({ study });
        // The study is made: a tool that cannot be shown leaves its model selected.
        return commands.execute("app:show-tool", { item: select, tool }).catch(() => selectItem(select));
      })
      .catch((error: unknown) => {
        if (!(error instanceof DOMException && error.name === "AbortError")) refused = refusalOf(error);
      })
      .finally(() => {
        refocus.current = cancel.current !== null && cancel.current === document.activeElement;
        store.set({ first: { work: null, refusal: refused } });
        // The user has gone to a suite that shows no panel.
        if (refused !== null && document.querySelector("[data-first-study]") === null) notices.notify("frame", refused);
      });
  };
  const send = (file: File): void => {
    const stop = new AbortController();
    const progress = (share: number): void => {
      const now = store.get().first;
      if (now.work?.stop !== stop) return;
      const sent = Math.round(100 * share);
      const work: FirstWork =
        share < 1
          ? { ...now.work, text: `Sending ${file.name}, ${sent} %`, sent }
          : { text: `Creating a study from ${file.name}…`, sent: null };
      store.set({ first: { ...now, work } });
    };
    make({ text: `Sending ${file.name}, 0 %`, sent: 0, stop }, () =>
      store.upload(WRITE, file, { progress, signal: stop.signal }),
    );
  };
  const named = (what: string, values: Record<string, unknown>): void =>
    make({ text: `Creating a study from ${what}…`, sent: null }, () => store.write(WRITE, values));
  const fetchEntry = (): void => {
    const id = entry.trim();
    if (id === "") return;
    make({ text: `Fetching ${id.toUpperCase()} and creating a study from it…`, sent: null }, () =>
      store.write(WRITE, { pdb_id: id }),
    );
  };

  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: a file is dropped anywhere on it; its buttons do the same by key
    <section
      className="np-StartPage np-First"
      aria-labelledby="np-first-title"
      data-first-study=""
      // The guided route left over an empty project gives the focus here.
      tabIndex={-1}
      data-over={over || undefined}
      onDragOver={(event) => {
        if (busy || !carriesFile(event)) return;
        event.preventDefault();
        event.dataTransfer.dropEffect = "copy";
        setOver(true);
      }}
      onDragLeave={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setOver(false);
      }}
      onDrop={(event) => {
        setOver(false);
        if (busy || !carriesFile(event)) return;
        event.preventDefault();
        const [file] = event.dataTransfer.files;
        if (file) send(file);
      }}
    >
      <h1 id="np-first-title" className="np-StartHead">
        Start from a structure
      </h1>
      <p className="np-FirstText">
        Creates a study from one structure. The study has a molecular model of the file, a continuum model with default
        values and the ePNP-NS physics model in NaCl.
      </p>
      <div className="np-FirstDrop">
        <p>Drop a structure file here, such as a .pdb or .cif file.</p>
        <div className="np-FirstRow">
          <Button
            ref={choose}
            className="np-Button np-Primary"
            isDisabled={busy}
            data-first-choose=""
            onPress={() => input.current?.click()}
          >
            Choose a file…
          </Button>
          <Button
            className="np-Button"
            isDisabled={busy}
            data-browse
            onPress={() =>
              store.set({
                dialog: "file",
                choosing: {
                  label: "Structure file",
                  accepts: STRUCTURE_FILES,
                  choose: (path) => named(path.split(/[\\/]/).pop() ?? path, { path }),
                },
              })
            }
          >
            Browse…
          </Button>
        </div>
        <input
          ref={input}
          type="file"
          hidden
          tabIndex={-1}
          accept={STRUCTURE_FILES.join(",")}
          data-file-input
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = "";
            if (file) send(file);
          }}
        />
      </div>
      <div className="np-FirstOthers">
        <div className="np-FirstOther">
          <div className="np-FirstRow">
            <TextField
              className="np-Text np-Stacked"
              value={entry}
              onChange={setEntry}
              isDisabled={busy || !fetchable}
              onKeyDown={(event) => {
                if (event.key === "Enter") fetchEntry();
              }}
            >
              <Label className="np-Label">PDB ID</Label>
              <Input className="np-Input np-FirstEntry" placeholder="7AHL" data-first-entry="" />
            </TextField>
            <Button
              className="np-Button"
              isDisabled={busy || !fetchable || entry.trim() === ""}
              data-first-fetch=""
              onPress={fetchEntry}
            >
              Fetch
            </Button>
          </div>
          {!fetchable && fetching !== undefined && (
            <p className="np-Muted">
              Fetching is off.{" "}
              <Button
                className="np-Link"
                data-first-setting=""
                onPress={() => store.set({ dialog: "settings", opening: fetching.title })}
              >
                Switch on {fetching.title}
              </Button>
            </p>
          )}
        </div>
        <div className="np-FirstOther">
          <p className="np-Label">Example</p>
          <Button
            className="np-Button"
            isDisabled={busy}
            data-first-example=""
            onPress={() => named("the example pore", { example: true })}
          >
            Use the example pore
          </Button>
          <p className="np-Muted">
            ClyA, twelve chains of PDB entry 2WCD. Takes a few minutes to prepare and tens of minutes to solve.
          </p>
        </div>
      </div>
      <div className="np-FirstSaid" role="status">
        {work !== null && (
          <div className="np-Progress" data-sending>
            <span className="np-ProgressLine">
              <span>{work.text}</span>
              {work.stop && (
                <Button ref={cancel} className="np-Button" data-cancel-upload onPress={() => work.stop?.abort()}>
                  Cancel
                </Button>
              )}
            </span>
            <ProgressBar value={work.sent ?? undefined} isIndeterminate={work.sent === null} aria-label={work.text}>
              <span className="np-ProgressTrack" aria-hidden="true">
                <span
                  className="np-ProgressFill"
                  data-unknown={work.sent === null || undefined}
                  style={work.sent === null ? undefined : { width: `${work.sent}%` }}
                />
              </span>
            </ProgressBar>
          </div>
        )}
      </div>
      {refusal !== null && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <p className="np-Muted np-FirstText">
        No structure?{" "}
        <Button
          className="np-Link"
          onPress={() => void commands.execute("library:show", { node: "library/sources:project" })}
        >
          Create a model or use a built-in one in the Library
        </Button>
      </p>
    </section>
  );
}
