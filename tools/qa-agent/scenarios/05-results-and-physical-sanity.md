---
title: Results and physical sanity
states: [solved]
---
# Results and physical sanity

A scientist reads a solved run's quantities and fields, places cuts and probes, and compares two biases. Every number agrees with the record and with the specification's signs.

## Walk

1. `serve` it, which first solves the charged tube at 0.05 V and a sweep over -0.05 and 0.05 V. Give `serve` the longer time.
2. In Analysis, show the bottom panel's *Quantities* tab, and hold each value to `record`.
3. Open each of the *Plot groups* for the shown run: the potential, each ion's concentration, the axial velocity, the potential along the axis and the current against the bias. Look at each one's colour bar or axes. Change the colours' range once, with *Colours from* and *Colours to* at the end of a map's form.
4. With the map's *Probe* tool place a probe in the pore, and with its *Cut* tool a cut along z. Turn the cut across the pore in its form, *Line*, *Along r, at a fixed z*, at z = 0. Read the *Probes* and *Cut values* tabs, and hold the probe's `r` and `z` to where you clicked.
5. In *Data*, open the comparison of the runs at +50 and -50 mV, named *bias +50 or −50 mV*, and its map under *Plot groups*. Hold what the map shows, the probe's label among it, to the run or the difference it names.
6. `file` one point on the potential's map with `--checkpoint` and the text `The potential in the pore.`

## Hold it to

- **Functional:** each group draws; the probe and the cut go where they are put, by a click and by a typed place; the comparison opens both runs.
- **Physical:** each quantity equals the record to the figures shown; the current is positive at +50 mV and negative at -50 mV, and the conductance positive at both; no concentration on a colour bar, a probe or a cut is negative; along the axis the potential goes from 0 far in cis to the bias far in trans.
- **Look:** each colour bar, axis and tick has its quantity and unit and overlaps nothing, and the colours show the change inside the pore.

The two conductances differ by 0.15 %, since the tube is charged and not symmetric: that is no fault.
