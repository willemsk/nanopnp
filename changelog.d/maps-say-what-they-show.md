A map's probe labels and Region's reservoir line say what is drawn (VER-112, VER-118).

- **Added**: `post.fields.field_difference_at` reads two runs and their difference at points, and
  `FieldDifference.relative_at` gives the relative difference there on the grid's floor.
- **Fixed**: in Analysis, a probe's label on a map of two runs or of a sweep gives the value that the map draws there,
  where it gave the first run's; a mirrored map marks the probe on both halves, each with its own run's value; and a
  probe placed or typed at −r is kept at r.
- **Fixed**: in Continuum, an idealised pore's *Reservoir boundary*, its picked *Outer boundary* and its *Whole region*
  follow the two quarter discs about the mouths, where they followed one circle about z = 0.
