# Spike 5b — ruling 1: the wall distance on case P

**Status:** ruled by the author on 22 December 2026, after the spike's session stopped and asked,
as the [brief](brief.md) requires where it cannot be followed. The brief stays frozen; this file
records the one departure the author has allowed. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

## What could not be followed

Case P, with every correction on, is refused by the program at the wall sizes that marks T1 and T2
need. `NUM-34`'s gate asks `min d ≥ −0.001 nm` of the discrete wall-distance field wherever a wall
correction is active, and on the pore of radius 2 nm through 13 nm with `maxh_nm: 5` the field
fails it at wall sizes of 0.8, 1.0, 1.2 and 1.5 nm, with a minimum between −0.92 and −1.17 nm. It
passes at 0.4 and 0.2 nm. The parent session reproduced the refusal through `nanopnp run` at
0.8 nm: `min d` = −1.05 nm, with 12 % of the fluid's samples negative.

The brief's reviewer did not meet the gate, because its prototype ran at library level and
skipped it. The spike's session showed, on A alone, that the prototype's numbers for T1 and T2 in
the brief's table are those of the program's field with the gate skipped: A's bias under `sl` of
4.11 % and 3.25 % at 0.8 and 0.4 nm, and 93 iterations under `slcw` at the first pinned candidate.
On that field A's current at 0.8 nm is 43 % below its value on the exact distance, so the coarsest
level of T1 measured a different model from the other two.

Read to the letter, the brief would have made T1 and T2 *not testable*, for a reason that has
nothing to do with the coupled flux.

## The ruling

Asked which setup the session should use for case P, and offered the exact wall distance (*the
recommendation*), the program's field with the gate skipped, the brief to the letter, or the wall
corrections switched off on P, the author chose "Exact wall distance (Recommended)":

> For every solve on case P, all models and modes, the script supplies the analytic distance to
> the pore wall (capped at 3 nm) in place of the program's computed field. All corrections stay
> on, the gate passes, and no bound moves because T1 and T2 are relative to v1 on the same setup.
> Recorded as a departure; v1's shift against the unpatched program is reported at 0.4 and 0.2 nm.

## What it changes, and what it does not

- It applies to case P alone, at every wall size, so that T1's three levels are one model. K1, U
  and K3 keep the program's own field.
- The distance is to the pore wall alone, the membrane's faces excluded, with the program's cap.
  Each run still passes through the solve stage, the gate and the manifest.
- It is the one exception to the brief's rule that A's numbers come from unpatched source.
- No bound, mark, path or list of candidates changes. The pilot on A runs as the brief says, on
  this field.
- The prototype's numbers for T1 and T2 in the brief's table are not comparable with the
  session's, and the report says so instead of comparing them.

**What the session had seen before the pilot:** A's current under `none` at 0.8 nm, A's bias under
`sl` at 0.8 and 0.4 nm, and A's result at the first pinned candidate under `none` and `slcw`, each
on three choices of the field. Nothing had been measured on C⁺ or S.

## A finding beside the spike

The gate refuses `epnp-ns` with its wall corrections on a mesh whose wall size is 0.8 nm or more on
this pore. The under-resolved double layers that a stabilised mode is meant to rescue are
therefore out of the program's reach today for the corrected model, whatever the transport law;
`knowledge/06-numerics-fem/04-stabilisation.md`'s rescue is measured on `pnp` with the corrections
off. Whether the discrete distance field should hold on coarser walls is a question for v1's
numerics, not for this spike.
