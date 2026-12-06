// The title bar: the product, the project open, the suite shown, and the palette's and settings' doors.

import { Button } from "react-aria-components";
import { commands } from "../platform/commands";
import { SUITES } from "./commands";
import { useFrame } from "./store";

export function TitleBar() {
  const state = useFrame();
  const suite = SUITES.find((each) => each.id === state.suite);
  return (
    <header className="np-TitleBar" data-region="title">
      <span className="np-Brand">nanopnp</span>
      <span className="np-Project">{state.project?.name ?? "No project"}</span>
      {suite && <span className="np-SuiteName">{suite.title}</span>}
      <span className="np-Spacer" />
      <Button className="np-Button np-PaletteButton" onPress={() => void commands.execute("app:palette")}>
        Commands
        <kbd>Ctrl K</kbd>
      </Button>
      <Button className="np-Button" onPress={() => void commands.execute("app:settings")}>
        Settings
      </Button>
      <Button className="np-Button" onPress={() => void commands.execute("app:help")}>
        Help
      </Button>
    </header>
  );
}
