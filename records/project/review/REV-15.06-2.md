---
id: REV-15.06-2
title: "The default map of a cation's concentration has an id that reads as an anion's"
area: interface
severity: low
status: deferred
ruling: 'none; found by the trial of WP15.06, and decided by the session under RUL-15.06-6'
---

# REV-15.06-2: the plot group `c_Na-_mol_m3` draws Na+

Owner: Phase 16.

`ProjectResults.defaults` names each default map after the quantity that it draws, and
`api/project/results/helpers.py:_id_of` writes a hyphen for each character that an id cannot hold. The map of
`c_Na+_mol_m3` so gets the id `c_Na-_mol_m3`, which reads as the concentration of an anion, and a salt with an ion of
each sign, such as `X+` and `X-`, would give one id twice. The map's own quantity, and so what it draws, is right. In
WP15.06's trial the assistant noticed the name in both halves of task 12 and told the user that it misleads.

*Recommendation.* Write the sign in letters, such as `c_Na_plus_mol_m3`, for a project that gets its defaults anew, and
keep each id that a file already holds. It was not done in WP15.06, because it changes the answer of an action and no
task failed by it. It would change if a plot is found to be dropped for a repeated id.
