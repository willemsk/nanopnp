// Help: the glossary's terms, searched, and the versions; from F1 or the title bar.

import { useState } from "react";
import { Button, Dialog, Heading, Input, Modal, ModalOverlay, SearchField } from "react-aria-components";
import { store, useFrame } from "./store";

export function Help() {
  const { dialog, glossary, project } = useFrame();
  const [text, setText] = useState("");
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const found = glossary.filter((each) =>
    words.every((word) => `${each.term} ${each.text}`.toLowerCase().includes(word)),
  );
  const close = (): void => store.set({ dialog: null });
  return (
    <ModalOverlay
      className="np-Overlay"
      isOpen={dialog === "help"}
      isDismissable
      onOpenChange={(open) => !open && close()}
    >
      <Modal className="np-Sheet">
        <Dialog className="np-Dialog" aria-labelledby="np-help-title">
          <div className="np-DialogHead">
            <Heading slot="title" id="np-help-title" className="np-DialogTitle">
              Help
            </Heading>
            <Button className="np-Button" onPress={close}>
              Close
            </Button>
          </div>
          <p className="np-Muted">nanopnp {project?.version}</p>
          <SearchField aria-label="Search the glossary" value={text} onChange={setText} autoFocus>
            <Input className="np-Input" placeholder="Search the glossary" />
          </SearchField>
          <dl className="np-Glossary">
            {found.map((each) => (
              <div key={each.term}>
                <dt>{each.term}</dt>
                <dd>{each.text}</dd>
              </div>
            ))}
          </dl>
        </Dialog>
      </Modal>
    </ModalOverlay>
  );
}
