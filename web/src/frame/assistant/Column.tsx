// The assistant's column at the right of the views (FR-57; WB-103): its head, one of its pages and its foot. It is drawn
// while a project is open and the column is not folded. Every page calls the assistant a preview until it has passed its
// trial (RUL-15.05-3). While the assistant is off its service's page takes the talk's place, so that no box for words
// stands where nothing may be sent.

import { useEffect, useRef } from "react";
import { Button } from "react-aria-components";
import { Icon } from "../icons";
import { SizeMenu } from "../PaneHead";
import { useFrame } from "../store";
import { begin, readShown, type Showing, show } from "./held";
import { keepFocus } from "./open";
import { ServicePage } from "./Service";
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
function Head({ page, on, model }: { page: Showing["page"]; on: boolean; model: string | null }) {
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
          <HeadButton name="Service and conversations" icon="settings" press={() => show({ page: "service" })} />
        </>
      )}
      {page === "service" && on && (
        <HeadButton name="Back to the conversation" icon="back" press={() => show({ page: "talk" })} />
      )}
      {page === "kept" && (
        <HeadButton name="Back to the conversations" icon="back" press={() => show({ page: "service" })} />
      )}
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
  const page = showing.page === "talk" && !on ? "service" : showing.page;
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
      <Head page={page} on={on} model={model} />
      {assistant !== null && page === "service" && (
        <ServicePage key={showing.page === "service" && showing.change ? "change" : "service"} state={assistant} />
      )}
      {assistant !== null && page === "talk" && <TalkPage state={assistant} talk={talk} />}
      {page === "kept" && <KeptPage talk={kept} />}
    </section>
  );
}
