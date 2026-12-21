---
title: Values and refusals
states: [refused, charged-tube]
---
# Values and refusals

The workbench refuses an impossible value, says why and what would do, and recovers cleanly once the value is put right (WB-12, WB-25).

## Walk

1. `serve` it on `refused`: a tube whose reservoir radius is the word `wide`. Show the bottom panel, open its *Problems* tab, and judge the one problem listed: does it name the value, where it is and what to write? Follow it to its field.
2. `stop`, then `serve --state charged-tube`. In Physics, *Electrolyte*, set *Concentration* from 1 M to 0.5 M; it has no default, so it carries no mark. In Continuum, *Region*, change one length that has a default: its mark and the count at the top right should follow.
3. In *Concentration*, type in turn `-1`, `0` and `abc`; in a length of *Region*, `-5`. After each, read what the form says, look at it and open the *Problems* tab. For the kept ones, `-1`, `0` and `-5`, go to Study and press *Run study* once, to see how it is refused.
4. Put one of them right by typing, and see that its refusal clears.
5. Undo step by step with `Control+z` until the values are the first ones, redo one with `Control+Shift+z`, and undo it again. See that no refusal is left and that Study offers to run. You need not run it.

## Hold it to

- **Functional:** no wrong value is taken silently; a study whose file holds a refused value solves nothing, and says which value and why; undo and redo restore the values; a value put right clears its refusal.
- **Physical:** a value keeps its unit through an edit, an undo and a redo.
- **Look:** a refusal says in plain words what is wrong and what would do, beside its field, and hides neither the field nor its neighbours.

A negative concentration is kept in the file and refused for the run, while `abc` is never written: the file keeps the last good value, so the study can still run. Both are as designed; judge how clearly each is told.
