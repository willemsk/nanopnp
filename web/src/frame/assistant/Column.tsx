// The assistant's column at the right of the views (FR-57; WB-103): its head, one of its pages and its foot. It is drawn
// while a project is open and the column is not folded, and each of its pages calls the assistant a preview until it
// has passed its trial (RUL-15.05-3).

import { Icon } from "../icons";
import { SizeMenu } from "../PaneHead";

function Head() {
  return (
    <div className="np-PaneHeadRow np-AssistantHead">
      <Icon name="assistant" size={14} />
      <h2 className="np-PaneHead">Assistant</h2>
      <span className="np-Preview">Preview</span>
      <span className="np-AssistantModel" />
      <SizeMenu size="assistant_px" />
    </div>
  );
}

export function AssistantColumn() {
  return (
    <section className="np-Assistant" data-region="assistant" aria-label="Assistant" tabIndex={-1}>
      <Head />
    </section>
  );
}
