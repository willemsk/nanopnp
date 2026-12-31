// The assistant's column at the right of the views (FR-57; WB-103): its head, one of its pages and its foot. It is drawn
// while a project is open and the column is not folded. Every page calls the assistant a preview until it has passed its
// trial (RUL-15.05-3). While the assistant is off a page that leads to its settings takes the talk's place, so that no box
// for words stands where nothing may be sent.

import { useEffect, useRef } from "react";
import { Button } from "react-aria-components";
import { Icon } from "../icons";
import { SizeMenu } from "../PaneHead";
import { useFrame } from "../store";
import { ConversationsPage, OffPage } from "./Conversations";
import { begin, readShown, type Showing, show } from "./held";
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

export function AssistantColumn() {
  const { assistant, showing, talk, page: kept } = useFrame();
  const column = useRef<HTMLElement>(null);
  useEffect(() => (column.current === null ? undefined : keepFocus(column.current)), []);
  useEffect(() => {
    void readShown().catch((error: unknown) => console.error("the assistant was not read", error));
  }, []);
  const on = assistant?.on === true;
  const page = on || showing.page === "kept" ? showing.page : "off";
  // An earlier conversation has the model that it was held with, which may be another by now.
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
      {assistant !== null && page === "off" && <OffPage state={assistant} />}
      {page === "conversations" && <ConversationsPage />}
      {assistant !== null && page === "talk" && <TalkPage state={assistant} talk={talk} />}
      {page === "kept" && <KeptPage talk={kept} />}
    </section>
  );
}
