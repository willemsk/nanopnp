WP7.15: the continuation trial (NUM-18; FR-17; VER-62; RUL-7.15-1, RUL-7.15-2; REV-283). The
[plan](../docs/plans/phase-7/wp7.15-the-continuation-trial.md) records the work.

- **Changed** (specification): NUM-18's ladder stands. The path that sweeps the salt in the classical model and
  switches the corrections on at the target salt was tried at FR-17's four corners and is refused at a strongly
  charged tube's 5 M corners, past the packing limit; NUM-18's NOTE on the trial states it. No result, stored key or
  pinned number moved.
- **Added** (library): `nanopnp.validation.stability.fold(..., bound=...)` and `merge_number_stability.py --bound`
  refuse an update whose drift from a pin exceeds the bound, naming the walk and the quantity.
