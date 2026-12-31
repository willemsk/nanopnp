// The tooltip of a button that shows an icon alone, with the key that does the same (WB-22).

import type { ReactNode } from "react";
import { Tooltip, TooltipTrigger } from "react-aria-components";

export const Tip = ({ says, chord, children }: { says: string; chord?: string; children: ReactNode }) => (
  <TooltipTrigger delay={300}>
    {children}
    <Tooltip className="np-Tooltip" offset={4}>
      {says}
      {chord !== undefined && <kbd>{chord}</kbd>}
    </Tooltip>
  </TooltipTrigger>
);
