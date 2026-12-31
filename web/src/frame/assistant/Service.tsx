// The assistant's service, set in the section *Assistant* of the settings (FR-57; RUL-15.05-9): its address, its format,
// its model and its key, what goes to it, and the switch for this project. Nothing is sent to a service before the
// switch, and the switch holds for the one complete address that the section shows. The key is written into nothing
// that the page keeps: it stands in its box alone, which is emptied as it is sent and goes as the settings close.

import { type ReactNode, type RefObject, useEffect, useId, useRef, useState } from "react";
import {
  Button,
  Input,
  Label,
  ListBox,
  ListBoxItem,
  Popover,
  Select,
  SelectValue,
  TextField,
} from "react-aria-components";
import { Info } from "../Info";
import { Icon } from "../icons";
import { PendingButton } from "../PendingButton";
import { store, useFrame } from "../store";
import { type AssistantState, hostOf, type Service, send, show } from "./held";
import { keepFocus, showAssistant } from "./open";

const FORMATS = [
  ["openai", "OpenAI"],
  ["anthropic", "Anthropic"],
] as const;
const nameOf = (format: string): string => FORMATS.find(([id]) => id === format)?.[1] ?? format;

/** The first box or button of the section. */
const firstOf = (section: HTMLElement | null): HTMLElement | null =>
  section?.querySelector<HTMLElement>(".np-Input, .np-ServiceFoot button, .np-ServiceActions button") ?? null;

/** The longest name of a model that the server takes, so that what it refuses of the three boxes is the address. */
const MODEL_MOST = 200;
const EMPTY: Service = { address: "", format: "openai", model: "" };
const filled = ({ address, model }: Service): boolean => address.trim() !== "" && model.trim() !== "";
/** Whether two services have one complete address, whatever their models. */
const sameAddress = (a: Service, b: Service | null): boolean =>
  b !== null && a.address === b.address && a.format === b.format;
const same = (a: Service, b: Service | null): boolean => sameAddress(a, b) && a.model === b?.model;

/** An address, which may break after its host and at each slash. */
const Address = ({ text }: { text: string }) => (
  <>
    {text.split(/(?<=[^/:]\/)/).map((part, index) => (
      // biome-ignore lint/suspicious/noArrayIndexKey: the pieces of one text, in their order
      <span key={index}>
        {part}
        <wbr />
      </span>
    ))}
  </>
);

/** Why a write was refused, and which it was: the service's own is said at its boxes, and the key's at the key's box. */
interface Refused {
  of: "service" | "key" | "other";
  why: string;
}

/** The three boxes of the service, with where requests `go` under the address. `left` hears the focus leave them. */
function Boxes({
  typed,
  change,
  left,
  refusal,
  goes,
}: {
  typed: Service;
  change: (patch: Partial<Service>) => void;
  left: () => void;
  refusal: string | null;
  goes: ReactNode;
}) {
  const id = useId();
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: the wrapper only hears the focus leave its boxes
    <div
      className="np-ServiceBoxes"
      onBlur={(event) => {
        const to = event.relatedTarget;
        // The list of formats opens in a box of its own, outside this one.
        if (to instanceof Element && (event.currentTarget.contains(to) || to.closest(".np-Popover"))) return;
        left();
      }}
    >
      <TextField
        className="np-ServiceRow"
        value={typed.address}
        onChange={(address) => change({ address })}
        isInvalid={refusal !== null}
      >
        <div className="np-LabelLine">
          <Label className="np-Label">Address</Label>
          <Info name="Address" id={`${id}-address`}>
            The API address from the service's documentation. It starts with https://, unless the service runs on this
            computer.
          </Info>
        </div>
        <Input
          className="np-Input"
          aria-describedby={`${id}-address${refusal === null ? "" : ` ${id}-refusal`}`}
          placeholder="https://models.example.org/v1"
          spellCheck={false}
          autoComplete="off"
        />
      </TextField>
      {refusal !== null && (
        <p className="np-Refusal" id={`${id}-refusal`} role="alert">
          {refusal}
        </p>
      )}
      {goes}
      <div className="np-ServicePair">
        <Select
          className="np-Select np-ServiceRow"
          selectedKey={typed.format}
          onSelectionChange={(key) => key !== null && change({ format: String(key) })}
        >
          <div className="np-LabelLine">
            <Label className="np-Label">Format</Label>
            <Info name="Format" id={`${id}-format`}>
              The format of the requests. Most services, and programs that run a model on your own computer, use the
              OpenAI format.
            </Info>
          </div>
          <Button className="np-Button np-SelectButton">
            <SelectValue />
            <Icon name="down" size={14} />
          </Button>
          <Popover className="np-Popover">
            <ListBox className="np-ListBox">
              {FORMATS.map(([format, name]) => (
                <ListBoxItem key={format} id={format} className="np-Option" textValue={name}>
                  {name}
                </ListBoxItem>
              ))}
            </ListBox>
          </Popover>
        </Select>
        <TextField className="np-ServiceRow" value={typed.model} onChange={(model) => change({ model })}>
          <div className="np-LabelLine">
            <Label className="np-Label">Model</Label>
            <Info name="Model" id={`${id}-model`}>
              The model's name, as the service lists it.
            </Info>
          </div>
          <Input
            className="np-Input"
            aria-describedby={`${id}-model`}
            maxLength={MODEL_MOST}
            spellCheck={false}
            autoComplete="off"
          />
        </TextField>
      </div>
      <p className="np-Hint">The model needs a context of at least 32,000 tokens.</p>
    </div>
  );
}

/** What the key's box says where nothing is typed in it, and under it; `moves` for an address that is being changed. */
function keyWords({ key, address }: AssistantState, moves: boolean): [string, string] {
  if (moves && key === "variable")
    return [
      "From NANOPNP_ASSISTANT_KEY",
      "This key will also be sent to the new address. Paste another key to use that instead.",
    ];
  if (moves && key === "pasted")
    return ["", "Your current key is for the previous address. Paste a key if the new service needs one."];
  if (key === "variable")
    return [
      "From NANOPNP_ASSISTANT_KEY",
      `This key is sent to ${hostOf(address)}. Paste another key to use that instead.`,
    ];
  if (key === "pasted") return ["Pasted", "Forgotten when the workbench stops. Paste another key to replace it."];
  return ["", "Optional. Never saved to disk, and forgotten when the workbench stops."];
}

/** The key's box: in no form that a browser offers to save, and read by no state of the page. */
function KeyBox({
  state,
  box,
  moves,
  refusal,
}: {
  state: AssistantState;
  box: RefObject<HTMLInputElement | null>;
  moves: boolean;
  refusal: string | null;
}) {
  const id = useId();
  const [placeholder, hint] = keyWords(state, moves);
  return (
    <div className="np-ServiceRow">
      <label className="np-Label" htmlFor={id}>
        Key
      </label>
      <input
        className="np-Input"
        id={id}
        ref={box}
        type="password"
        autoComplete="off"
        data-1p-ignore=""
        data-lpignore="true"
        data-key-box=""
        spellCheck={false}
        placeholder={placeholder}
        aria-invalid={refusal !== null || undefined}
        aria-describedby={`${id}-hint${refusal === null ? "" : ` ${id}-refusal`}`}
      />
      {refusal !== null && (
        <p className="np-Refusal" id={`${id}-refusal`} role="alert">
          {refusal}
        </p>
      )}
      <p className="np-Hint" id={`${id}-hint`}>
        {hint}
      </p>
    </div>
  );
}

/** What goes to the service, and what stays here. */
const Sent = ({ host }: { host: string }) => (
  <>
    <section className="np-ServiceGroup">
      <h4>{host === "" ? "Sent to the service" : `Sent to ${host}`}</h4>
      <ul>
        <li>Your messages, and the assistant's instructions and list of actions</li>
        <li>Anything it reads from this project: names, settings, results and file names</li>
        <li>The full conversation so far, with every request</li>
      </ul>
      <p>Never sent: structure files, full field data, and names of folders outside the project.</p>
    </section>
    <section className="np-ServiceGroup">
      <h4>On this computer</h4>
      <ul>
        <li>Edits apply immediately, and you can undo them. Deletions and solves need your approval.</li>
        <li>Conversations are stored until you delete them.</li>
      </ul>
    </section>
  </>
);

/** What the search of the settings finds the section by. */
export const SETUP_WORDS =
  "assistant service address format model key context switch on switch off openai anthropic sent data preview";

/** The section of the settings, which is about the open project alone. */
export function AssistantSetup() {
  const { assistant, project, unheard } = useFrame();
  if (project?.name != null && assistant === null && unheard.assistant !== null)
    return (
      <p className="np-Refusal" role="alert">
        The assistant cannot be read. {unheard.assistant}
      </p>
    );
  if (project?.name == null || assistant === null)
    return <p className="np-Help">Open a project to set up its assistant.</p>;
  return <ServiceSetup key={assistant.root} state={assistant} />;
}

/**
 * The service and its switch. `first` stands while no service was set as the settings opened: the three boxes are open,
 * and are sent as the focus leaves them, which switches nothing on. Any other change of a service waits for a press.
 */
function ServiceSetup({ state }: { state: AssistantState }) {
  const { setup } = useFrame();
  const [first, setFirst] = useState(state.service === null);
  const [changing, setChanging] = useState(setup === "key" && state.service !== null);
  const [typed, setTyped] = useState<Service>(state.service ?? EMPTY);
  const [refusal, setRefusal] = useState<Refused | null>(null);
  const [acting, setActing] = useState<string | null>(null);
  const section = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLInputElement>(null);
  const changer = useRef<HTMLButtonElement>(null);
  const { service, on, address, before, running } = state;
  useEffect(() => {
    const { current } = section;
    return current === null ? undefined : keepFocus(current, () => firstOf(current) ?? current);
  }, []);
  // What leads here from the assistant's column puts the focus on the section's first control, or on the key's box,
  // once the settings have put it on their search.
  // biome-ignore lint/correctness/useExhaustiveDependencies: as the settings open alone
  useEffect(() => {
    if (setup === null) return;
    store.set({ setup: null });
    requestAnimationFrame(() => (setup === "key" ? box.current : firstOf(section.current))?.focus());
  }, []);

  /** Run writes in their order, and stop at the first refusal, which is said. */
  const inOrder = async (
    name: string,
    ...writes: [Refused["of"], () => Promise<string | null>][]
  ): Promise<boolean> => {
    if (acting !== null) return false;
    setActing(name);
    setRefusal(null);
    try {
      for (const [of, write] of writes) {
        const why = await write();
        if (why !== null) {
          setRefusal({ of, why });
          return false;
        }
      }
      return true;
    } finally {
      setActing(null);
    }
  };
  /** Send the key that is typed, if any, for the complete address that the page shows; its box is emptied first. */
  const sendKey = async (): Promise<string | null> => {
    const key = box.current?.value ?? "";
    if (key === "" || box.current === null) return null;
    box.current.value = "";
    return send("key", { address: store.get().assistant?.address ?? null, key });
  };
  const setService = async (): Promise<string | null> => {
    const refused = await send("service", { ...typed });
    // The service is kept as the server writes it, such as with no slash at the address's end.
    const made = store.get().assistant?.service;
    if (refused === null && made) setTyped((now) => (same(now, typed) ? made : now));
    return refused;
  };

  const left = (): void => {
    // One that was refused is sent again, since the cause may be gone, such as a disk that was full.
    if (!first || changing || !filled(typed) || same(typed, service)) return;
    void inOrder("service", ["service", setService]);
  };
  const close = (): void => {
    setChanging(false);
    setTyped(service ?? EMPTY);
    setRefusal(null);
    if (box.current !== null) box.current.value = "";
    requestAnimationFrame(() => changer.current?.focus());
  };
  const use = async (): Promise<void> => {
    // With the assistant still on, the key goes for the same address; for a new one it stays in its box.
    const done = await inOrder(
      "use",
      ["service", setService],
      ["key", async () => (store.get().assistant?.on ? sendKey() : null)],
    );
    if (done) {
      setFirst(false);
      setChanging(false);
    }
  };
  const enable = async (): Promise<void> => {
    if (address == null) return;
    const done = await inOrder("enable", ["key", sendKey], ["other", () => send("enable", { address })]);
    if (!done) return;
    store.set({ dialog: null, opening: "" });
    show({ page: "talk" });
    await showAssistant(true);
  };

  const open = changing || (first && !on);
  const moved = before != null && !on;
  const settled = service !== null && address != null && (!open || same(typed, service));
  const goesOn = address != null && sameAddress(typed, service);
  const id = useId();
  const foot = changing ? "change" : on ? null : "switch";
  return (
    // biome-ignore lint/a11y/noStaticElementInteractions: Escape leaves the change, as *Cancel* does
    <div
      className="np-ServiceSetup"
      data-assistant-setup=""
      tabIndex={-1}
      ref={section}
      onKeyDown={(event) => {
        if (event.key !== "Escape" || !changing || event.defaultPrevented) return;
        event.stopPropagation();
        close();
      }}
    >
      <p className="np-Muted">For this project only. Stored in your own settings folder, not in the project.</p>
      {!open && on && (
        <p className="np-ServiceState" data-on="">
          <Icon name="copied" size={16} />
          On for this project
        </p>
      )}
      {!open && moved && (
        <p className="np-ServiceState" data-moved="">
          <Icon name="warning" size={16} />
          The address changed
        </p>
      )}
      {first && !changing && (
        <p>The assistant can read your runs and edit your studies. It uses a model service that you choose.</p>
      )}
      {open && (
        <Boxes
          typed={typed}
          change={(patch) => setTyped((now) => ({ ...now, ...patch }))}
          left={left}
          refusal={refusal?.of === "service" ? refusal.why : null}
          goes={
            // A place of its own from the start, so that no box moves as the address comes.
            <p className="np-Hint np-GoesTo" role="status">
              {goesOn ? (
                <span data-address="">
                  Requests go to <Address text={address} />
                </span>
              ) : changing ? (
                "Next, you confirm the full address and switch the assistant on."
              ) : (
                "The full address appears here."
              )}
            </p>
          }
        />
      )}
      {!open && service !== null && (
        <dl className="np-ServiceFacts">
          {moved && (
            <>
              <dt>Before</dt>
              <dd>
                <Address text={before} />
              </dd>
            </>
          )}
          <dt>{moved ? "Now" : "Address"}</dt>
          <dd data-address="">
            <Address text={address ?? ""} />
          </dd>
          <dt>Format</dt>
          <dd>{nameOf(service.format)}</dd>
          <dt>Model</dt>
          <dd>{service.model}</dd>
          {on && (
            <>
              <dt>Key</dt>
              <dd>
                {state.key === "pasted"
                  ? "Pasted. Forgotten when the workbench stops."
                  : state.key === "variable"
                    ? "From NANOPNP_ASSISTANT_KEY."
                    : "No key is sent."}
              </dd>
            </>
          )}
        </dl>
      )}
      {!open && moved && (
        <>
          <p>
            The assistant stays off until you switch it on for the new address. It then starts a new conversation and
            sends the same kinds of data.
          </p>
          {state.key !== "variable" && (
            <p>Your key was for the previous address. Paste a key if the new service needs one.</p>
          )}
        </>
      )}
      {(open || !on) && (
        <KeyBox
          state={state}
          box={box}
          moves={changing && !goesOn}
          refusal={refusal?.of === "key" ? refusal.why : null}
        />
      )}
      {refusal?.of === "other" && (
        <p className="np-Refusal" role="alert">
          {refusal.why}
        </p>
      )}
      {!open && on && (
        <div className="np-ServiceActions">
          <Button className="np-Button" ref={changer} onPress={() => setChanging(true)}>
            Change…
          </Button>
          <PendingButton
            className="np-Button"
            isDisabled={state.key == null}
            isPending={acting === "forget-key"}
            onPress={() => void inOrder("forget-key", ["other", () => send("forget-key")])}
          >
            Forget key
          </PendingButton>
          <PendingButton
            className="np-Button"
            isPending={acting === "disable"}
            onPress={() => void inOrder("disable", ["other", () => send("disable")])}
          >
            Switch off
          </PendingButton>
        </div>
      )}
      {!changing && <Sent host={hostOf(address)} />}
      {foot === "change" && (
        <div className="np-ServiceFoot">
          {running === true && !same(typed, service) && (
            <p className="np-Why" role="status">
              This stops the answer in progress.
            </p>
          )}
          <Button className="np-Button" onPress={close}>
            Cancel
          </Button>
          <PendingButton
            className="np-Button np-Primary"
            isDisabled={!filled(typed)}
            isPending={acting === "use"}
            onPress={() => void use()}
          >
            Use this service
          </PendingButton>
        </div>
      )}
      {foot === "switch" && (
        <div className="np-ServiceFoot">
          <div className="np-Bills" id={`${id}-bills`}>
            <p>
              <Icon name="warning" size={14} />
              The service may bill you for each request.
            </p>
            <p>Not yet tested on our twelve trial tasks. Check its answers.</p>
            {!settled && <p data-held="">Enter the address and the model first.</p>}
          </div>
          {!open && (
            <Button className="np-Button" ref={changer} onPress={() => setChanging(true)}>
              Change…
            </Button>
          )}
          <PendingButton
            className="np-Button np-Primary"
            aria-describedby={`${id}-bills`}
            isDisabled={!settled || (acting !== null && acting !== "enable")}
            isPending={acting === "enable"}
            onPress={() => void enable()}
          >
            {moved ? "Switch on for this address" : "Switch on for this project"}
          </PendingButton>
        </div>
      )}
    </div>
  );
}
