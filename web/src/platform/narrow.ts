// The width under which the frame stands in one column (WB-73), as its style sheet has it.

/** The media query of a window whose frame stands in one column. */
export const STACKED = "(width < 768px)";

/** Whether the frame stands in one column now. */
export const isStacked = (): boolean => window.matchMedia(STACKED).matches;
