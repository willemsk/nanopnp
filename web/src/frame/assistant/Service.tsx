// The page of the assistant's service (FR-57): its address, its format, its model and its key, what goes to it, and the
// switch for this project; and the kept conversations. Nothing is sent to a service before the switch, and the switch
// holds for the one complete address that the page shows. The key is written into nothing that the page keeps: it
// stands in its box alone, which is emptied as it is sent.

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
import { workspace } from "../../platform/workspace";
import { Info } from "../Info";
import { Icon } from "../icons";
import { PendingButton } from "../PendingButton";
import { store, useFrame } from "../store";
import { type AssistantState, dated, hostOf, type KeptTalk, readKept, type Service, send, show } from "./held";
import { Tip } from "./Tip";

const FORMATS = [
  ["openai", "OpenAI"],
  ["anthropic", "Anthropic"],
] as const;
const nameOf = (format: string): string => FORMATS.find(([id]) => id === format)?.[1] ?? format;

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
            The address of the service's interface, as its own guide gives it. It begins with https://, or is on this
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
      {refusal === null ? (
        goes
      ) : (
        <p className="np-Refusal" id={`${id}-refusal`} role="alert">
          {refusal}
        </p>
      )}
      <div className="np-ServicePair">
        <Select
          className="np-Select np-ServiceRow"
          selectedKey={typed.format}
          onSelectionChange={(key) => key !== null && change({ format: String(key) })}
        >
          <div className="np-LabelLine">
            <Label className="np-Label">Format</Label>
            <Info name="Format" id={`${id}-format`}>
              How a request is written. Most services and the programs that run a model on your own computer take
              OpenAI's format.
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
          <Input className="np-Input" aria-describedby={`${id}-model`} spellCheck={false} autoComplete="off" />
        </TextField>
      </div>
      <p className="np-Hint">Context of the model: 32,000 tokens or more.</p>
    </div>
  );
}

/** What the key's box says where nothing is typed in it, and under it; `moves` for an address that is being changed. */
function keyWords({ key, address }: AssistantState, moves: boolean): [string, string] {
  if (moves && key === "variable")
    return ["From NANOPNP_ASSISTANT_KEY", "This key goes to the new address too. Paste one to send that instead."];
  if (moves && key === "pasted")
    return ["", "The key held is for the address before. Paste one if the new service needs it."];
  if (key === "variable")
    return ["From NANOPNP_ASSISTANT_KEY", `This key goes to ${hostOf(address)}. Paste one to send that instead.`];
  if (key === "pasted") return ["Pasted", "Held until the workbench stops. Paste one to send that instead."];
  return ["", "Empty: no key is sent. Held until the workbench stops."];
}

/** The key's box: in no form that a browser offers to save, and read by no state of the page. */
function KeyBox({
  state,
  box,
  moves,
}: {
  state: AssistantState;
  box: RefObject<HTMLInputElement | null>;
  moves: boolean;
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
        aria-describedby={`${id}-hint`}
      />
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
      <h3>{host === "" ? "Sent to the service" : `Sent to ${host}`}</h3>
      <ul>
        <li>Everything that you write to the assistant, and the instructions and actions that it gets</li>
        <li>What it reads of this project: names, settings, results and names of files</li>
        <li>The whole conversation again with each request</li>
      </ul>
      <p>Structure files, whole fields and the names of folders outside the project are never sent.</p>
    </section>
    <section className="np-ServiceGroup">
      <h3>On this computer</h3>
      <ul>
        <li>An edit takes effect at once, and you can undo it. A deletion or a solve waits for you.</li>
        <li>Conversations are kept until you delete them.</li>
      </ul>
    </section>
  </>
);

/** Ask before a conversation is deleted, whatever the setting on questions says, since no undo brings it back. */
function forget(talk: KeptTalk, failed: (refusal: string) => void): void {
  store.set({
    dialog: "confirm",
    asking: {
      title: "Delete this conversation?",
      text: `“${talk.words}” and its list of sent data are deleted. This cannot be undone.`,
      action: "Delete",
      always: true,
      run: async () => {
        const refusal = await send("forget", { conversation: talk.id });
        if (refusal !== null) failed(refusal);
      },
    },
  });
}

/** The kept conversations, the newest first. */
function Conversations() {
  const { kept } = useFrame();
  const [refusal, setRefusal] = useState<string | null>(null);
  const listed = kept?.conversations ?? [];
  if (listed.length === 0) return null;
  return (
    <section className="np-ServiceGroup">
      <h3>Conversations</h3>
      <ul className="np-KeptTalks">
        {listed.map((talk) => (
          <li key={talk.id} data-conversation={talk.id}>
            <Button
              className="np-Link np-KeptName"
              data-user-words=""
              onPress={() => show(talk.current ? { page: "talk" } : { page: "kept", id: talk.id })}
            >
              <span title={talk.words}>{talk.words}</span>
            </Button>
            <span className="np-KeptAt">
              <time dateTime={talk.at}>{dated(talk.at)}</time>
              {talk.current && " (goes on)"}
            </span>
            <Button
              className="np-Link"
              aria-label={`Sent data of ${talk.words}`}
              onPress={() => workspace.open("assistant:sent", { conversation: talk.id })}
            >
              Sent data
            </Button>
            <Tip says="Delete conversation">
              <Button
                className="np-Button np-Quiet np-IconButton"
                aria-label={`Delete conversation ${talk.words}`}
                onPress={() => forget(talk, setRefusal)}
              >
                <Icon name="delete" size={14} />
              </Button>
            </Tip>
          </li>
        ))}
      </ul>
      {refusal !== null && (
        <p className="np-Refusal" role="alert">
          {refusal}
        </p>
      )}
      <p className="np-Muted">
        Kept on this computer, outside the project, until you delete them. The list of sent data goes with its
        conversation.
      </p>
    </section>
  );
}

/**
 * The page of the service. `first` stands while no service was set as the page opened: the three boxes are open, and
 * are sent as the focus leaves them, which switches nothing on. Any other change of a service waits for a press.
 */
export function ServicePage({ state }: { state: AssistantState }) {
  const { showing, frame } = useFrame();
  const [first, setFirst] = useState(state.service === null);
  const [changing, setChanging] = useState(showing.page === "service" && showing.change === true);
  const [typed, setTyped] = useState<Service>(state.service ?? EMPTY);
  const [refusal, setRefusal] = useState<string | null>(null);
  const [acting, setActing] = useState<string | null>(null);
  const box = useRef<HTMLInputElement>(null);
  const changer = useRef<HTMLButtonElement>(null);
  /** The service that was last sent, which a box left with nothing changed does not send again. */
  const tried = useRef<Service | null>(null);
  const { service, on, address, before, running } = state;
  useEffect(() => {
    void readKept().catch((error: unknown) => console.error("the conversations were not read", error));
  }, []);
  // *Paste another* opens the page on the key's box.
  // biome-ignore lint/correctness/useExhaustiveDependencies: as the page opens alone
  useEffect(() => {
    if (changing && frame.assistant_open) box.current?.focus();
  }, []);

  /** Run writes in their order, and stop at the first refusal, which is said. */
  const inOrder = async (name: string, ...writes: (() => Promise<string | null>)[]): Promise<boolean> => {
    if (acting !== null) return false;
    setActing(name);
    setRefusal(null);
    try {
      for (const write of writes) {
        const refused = await write();
        if (refused !== null) {
          setRefusal(refused);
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
    tried.current = typed;
    const refused = await send("service", { ...typed });
    // The service is kept as the server writes it, such as with no slash at the address's end.
    const made = store.get().assistant?.service;
    if (refused === null && made) setTyped((now) => (same(now, typed) ? made : now));
    return refused;
  };

  const left = (): void => {
    if (!first || changing || !filled(typed) || same(typed, service) || same(typed, tried.current)) return;
    void inOrder("service", setService);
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
    const done = await inOrder("use", setService, async () => (store.get().assistant?.on ? sendKey() : null));
    if (done) {
      setFirst(false);
      setChanging(false);
      if (store.get().assistant?.on) show({ page: "service" });
    }
  };
  const enable = async (): Promise<void> => {
    if (address == null) return;
    const done = await inOrder("enable", sendKey, () => send("enable", { address }));
    if (done) show({ page: "talk" });
  };

  const open = changing || (first && !on);
  const moved = before != null && !on;
  const settled = service !== null && address != null && (!open || same(typed, service));
  const goesOn = address != null && sameAddress(typed, service);
  const id = useId();
  const foot = changing ? "change" : on ? null : "switch";
  return (
    <>
      {/* biome-ignore lint/a11y/noStaticElementInteractions: Escape leaves the change, as *Cancel* does */}
      <div
        className="np-ServicePage"
        onKeyDown={(event) => {
          if (event.key !== "Escape" || !changing || event.defaultPrevented) return;
          event.stopPropagation();
          close();
        }}
      >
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
        {first && !changing && <p>An assistant reads runs and changes studies, through a service that you choose.</p>}
        {open && (
          <Boxes
            typed={typed}
            change={(patch) => setTyped((now) => ({ ...now, ...patch }))}
            left={left}
            refusal={refusal}
            goes={
              // A place of its own from the start, so that no box moves as the address comes.
              <p className="np-Hint np-GoesTo" role="status">
                {goesOn ? (
                  <span data-address="">
                    Requests go to <Address text={address} />
                  </span>
                ) : changing ? (
                  "Next, you see the complete address and switch the assistant on for it."
                ) : (
                  "The complete address shows here."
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
                    ? "Pasted. Held until the workbench stops."
                    : state.key === "variable"
                      ? "From NANOPNP_ASSISTANT_KEY."
                      : "None is sent."}
                </dd>
              </>
            )}
          </dl>
        )}
        {!open && moved && (
          <>
            <p>
              Nothing goes to the new address until you switch the assistant on again. Then the same things are sent
              there, in a new conversation.
            </p>
            {state.key !== "variable" && (
              <p>Your key was for the old address. Paste one if the new service needs it.</p>
            )}
          </>
        )}
        {(open || !on) && <KeyBox state={state} box={box} moves={changing && !goesOn} />}
        {!open && refusal !== null && (
          <p className="np-Refusal" role="alert">
            {refusal}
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
              onPress={() => void inOrder("forget-key", () => send("forget-key"))}
            >
              Forget key
            </PendingButton>
            <PendingButton
              className="np-Button"
              isPending={acting === "disable"}
              onPress={() => void inOrder("disable", () => send("disable"))}
            >
              Switch off
            </PendingButton>
          </div>
        )}
        {!on && !changing && <Sent host={hostOf(address)} />}
        {!changing && <Conversations />}
      </div>
      {foot === "change" && (
        <div className="np-AssistantFoot">
          {running === true && !same(typed, service) && (
            <p className="np-Why" role="status">
              The answer on its way stops.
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
        <div className="np-AssistantFoot">
          <div className="np-Bills" id={`${id}-bills`}>
            <p>
              <Icon name="warning" size={14} />
              The service may bill you for each request.
            </p>
            <p>Not yet tried on the twelve test tasks. Check its answers.</p>
            {!settled && <p data-held="">Fill in the address and the model first.</p>}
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
    </>
  );
}
