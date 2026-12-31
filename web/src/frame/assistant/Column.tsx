// The assistant's column at the right of the views (FR-57; WB-103): its head, one of its pages and its foot. It is drawn
// while a project is open and the column is not folded. Every page calls the assistant a preview until it has passed its
// trial (RUL-15.05-3). While the assistant is off a page that leads to its settings takes the talk's place, so that no box
// for words stands where nothing may be sent.

import { useEffect, useRef, useState } from "react";
import { Button } from "react-aria-components";
import { Icon } from "../icons";
import { SizeMenu } from "../PaneHead";
import { PendingButton } from "../PendingButton";
import { Refusal } from "../Requests";
import { useFrame } from "../store";
import { ConversationsPage, OffPage } from "./Conversations";
import { begin, readAgain, readShown, type Showing, show } from "./held";
import { keepFocus, setUp } from "./open";
import { KeptPage, TalkPage } from "./Talk";
import { Tip } from "./Tip";

function HeadButton({ name, icon, press }: { name: string; icon: string; press: () => void }) {
  return (
    <Tip says={name}>
      <Button className="np-Button np-Quiet np-IconButton" aria-label={name} onPress={press}>
        <Icon name={icon} size={16} />
      </Button>
    </Tip>
  );
}

/** The head of each page, with the model that the page is of: null while the assistant is off. */
function Head({ page, model }: { page: Showing["page"] | "off"; model: string | null }) {
  return (
    <div className="np-PaneHeadRow np-AssistantHead">
      <Icon name="assistant" size={14} />
      <h2 className="np-PaneHead">Assistant</h2>
      <span className="np-Preview">Preview</span>
      <span className="np-AssistantModel" title={model ?? undefined}>
        {model ?? "Off"}
      </span>
      {page === "talk" && (
        <>
          <HeadButton name="New conversation" icon="add" press={() => void begin()} />
          <HeadButton name="Conversations" icon="conversations" press={() => show({ page: "conversations" })} />
        </>
      )}
      {page === "conversations" && (
        <HeadButton name="Back to the conversation" icon="back" press={() => show({ page: "talk" })} />
      )}
      {page === "kept" && (
        <HeadButton name="Back to the conversations" icon="back" press={() => show({ page: "conversations" })} />
      )}
      <HeadButton name="Assistant settings" icon="settings" press={() => setUp()} />
      <SizeMenu size="assistant_px" />
    </div>
  );
}

/** Why the assistant could not be read, with a way to read it again. */
function Unread({ why }: { why: string }) {
  const [acting, setActing] = useState(false);
  const again = (): void => {
    if (acting) return;
    setActing(true);
    // A read that fails again leaves its reason here.
    void readAgain()
      .catch(() => undefined)
      .finally(() => setActing(false));
  };
  return (
    <div className="np-AssistantPage">
      <Refusal text={`The assistant cannot be read. ${why}`} />
      <div className="np-ServiceActions">
        <PendingButton className="np-Button" isPending={acting} onPress={again}>
          Try again
        </PendingButton>
      </div>
    </div>
  );
}

export function AssistantColumn() {
  const { assistant, showing, talk, page: kept, unheard } = useFrame();
  const column = useRef<HTMLElement>(null);
  useEffect(() => (column.current === null ? undefined : keepFocus(column.current)), []);
  useEffect(() => {
    void readShown().catch((error: unknown) => console.error("the assistant was not read", error));
  }, []);
  const on = assistant?.on === true;
  const page = on || showing.page === "kept" ? showing.page : "off";
  // An earlier conversation has the model that it was held with, which may be another by now.
  const unread = assistant === null ? unheard.assistant : page === "talk" && talk === null ? unheard.talk : null;
  const model = page === "kept" ? (kept?.model ?? "") : on ? (assistant?.service?.model ?? "") : null;
  return (
    <section
      className="np-Assistant"
      data-region="assistant"
      data-page={page}
      aria-label="Assistant"
      tabIndex={-1}
      ref={column}
    >
      <Head page={page} model={model} />
      {unread !== null && <Unread why={unread} />}
      {assistant !== null && page === "off" && <OffPage state={assistant} />}
      {page === "conversations" && <ConversationsPage />}
      {assistant !== null && page === "talk" && unread === null && <TalkPage state={assistant} talk={talk} />}
      {page === "kept" && <KeptPage talk={kept} />}
    </section>
  );
}
