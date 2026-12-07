// A recent project's row, one for the start and the Open dialog: its name on a line of its own, its folder
// under it with the tail kept where it does not fit, the whole row one button.

import { Button } from "react-aria-components";

/** A path on one line that keeps its tail: an ellipsis replaces the start where the line is too narrow. */
export function PathTail({ path }: { path: string }) {
  return (
    <span className="np-Path np-Muted" title={path}>
      <bdi>{path}</bdi>
    </span>
  );
}

export function RecentProject({
  path,
  chosen = false,
  autoFocus = false,
  onPress,
}: {
  path: string;
  chosen?: boolean;
  autoFocus?: boolean;
  onPress: () => void;
}) {
  return (
    <Button
      className="np-StartAction np-RecentProject"
      data-chosen={chosen || undefined}
      aria-current={chosen || undefined}
      onPress={onPress}
      autoFocus={autoFocus}
    >
      <span className="np-StartTitle">{path.split(/[\\/]/).pop()}</span>
      <PathTail path={path} />
    </Button>
  );
}
