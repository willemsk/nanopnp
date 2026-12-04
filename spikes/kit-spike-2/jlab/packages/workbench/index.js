// The one object host and plugins must share: Lumino resolves a plugin's `requires` by the token's identity.
import { Token } from "@lumino/coreutils";
export const IWorkbench = new Token("@kitspike/workbench:IWorkbench", "The workbench: the interface a host hands to a plugin.");
