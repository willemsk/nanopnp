# Every text that the voice changed in the Python of the workbench

Written by lane B of the chore's second pull request (`REV-15.05-3`), so that its join can show the texts to the author
and update the browser tests, the component tests and the user guide. Each line gives a text before and after, and
`{…}` stands for a value. A path is under `src/nanopnp/`.

## `gui/charge.py`

- `The charge stage's record holds no conservation report.` → `The charge stage's record has no conservation report.`

## `gui/convergence.py`

- `The solve was read from the store. It took no Newton step, so there is no convergence history to draw.` → `This solve was already stored. It took no Newton step, so there is no convergence history to show.`

## `gui/web/analysis/charts.py`

- `The shown run records a conductance, the current over the bias, of {picked_choice.conductance_S * 1000000000.0} nS.` → `The conductance of the shown run is its current divided by its bias, {picked_choice.conductance_S * 1000000000.0} nS.`
- `No probe is read over the sweep's points yet.` → `No probe has values for the sweep's points yet.`
- `The current is read through sections between the membrane's faces, {' and '.join(spans)}. A section at or beyond a face does not part the two electrodes, so it has no current here.` → `The current is calculated through sections between the membrane's faces, {' and '.join(spans)}. A section at or beyond a face does not separate the two electrodes, so it has no current here.`
- `{label}: each section's current is the run's within {science(departure, 2)} of its largest species current.` → `{label}: the current through each section matches the run's current within {science(departure, 2)} of its largest species current.`

## `gui/web/analysis/model.py`

- `{count - len(lines)} more counted in the manifest and not described` → `{count - len(lines)} more counted in the manifest but not described`

## `gui/web/blocked.py`

- `A check refused it.` → `A check failed.`
- `{reason} The model that sets it, {self.outside}, is no model of this project. Correct it in that file.` → `{reason} The model that sets it, {self.outside}, is not in this project. Correct it in that file.`

## `gui/web/checks.py`

- `The check of the water-facing boundary failed: a piece of it at {f.at()} lies {f.nm('off_nm')} off the protein's edges.` → `The check of the water-facing boundary failed. A piece of it at {f.at()} is {f.nm('off_nm')} away from the protein's edges.`
- `The check of the water-facing boundary failed: it is {f.nm('length_nm')} long, and the region's edges between protein and water {f.nm('edges_nm')}.` → `The check of the water-facing boundary failed. It is {f.nm('length_nm')} long, but the region's edges between protein and water are {f.nm('edges_nm')} long.`
- `The check of the charge below each plane failed: at z = {f.nm('z_nm')} the {f.named['side']} carries {f.plain('error')} of the net charge more or less than the atoms below it. {_allowed(f)}` → `The check of the charge below each plane failed. Below z = {f.nm('z_nm')}, the charge on the {f.named['side']} differs from the charge of the atoms by {f.plain('error')} of the net charge. {_allowed(f)}`
- `The check of the mesh's charge failed: the mesh carries {f.e('q_mesh_e')} against the lattice's {f.e('q_grid_e')}, a relative error of {f.plain('error')}. {_allowed(f)}` → `The check of the mesh's charge failed. The mesh has a charge of {f.e('q_mesh_e')} and the lattice has {f.e('q_grid_e')}, a relative error of {f.plain('error')}. {_allowed(f)}`
- `The check of the lattice's charge failed: the lattice carries {f.e('q_grid_e')} against the structure's {f.e('q_net_e')}, a relative error of {f.plain('error')}. {_allowed(f)}` → `The check of the lattice's charge failed. The lattice has a charge of {f.e('q_grid_e')} and the structure has {f.e('q_net_e')}, a relative error of {f.plain('error')}. {_allowed(f)}`
- `The check of the quadrature failed: the map's charge moves by {f.plain('error')} of the net charge between the solve's order and {f.count('orders')} orders above it. {_allowed(f)}` → `The check of the quadrature failed. The map's charge changes by {f.plain('error')} of the net charge between the solve's order and {f.count('orders')} orders above it. {_allowed(f)}`
- `The check of the lattice's extent failed: at its edge, near {f.at()}, the charge is {f.plain('ratio')} of its largest value. {_allowed(f)}` → `The check of the lattice's extent failed. At its edge, near {f.at()}, the charge is {f.plain('ratio')} of its largest value. {_allowed(f)}`
- `No form holds this value. Set {LATTICE} in the model's file above 0, and build again.` → `This value is not in any form. Set {LATTICE} in the model's file above 0, and build again.`
- `No form holds this value. Set {LATTICE} in the model's file to {f.nm('limit_nm')} or less, and build again.` → `This value is not in any form. Set {LATTICE} in the model's file to {f.nm('limit_nm')} or less, and build again.`
- `{f.count('nodes')} points of the charge's lattice fall outside the mesh, the largest at {f.at()} with {f.plain('ratio')} of the largest point's charge. {_allowed(f)}` → `{f.count('nodes')} points of the charge's lattice are outside the mesh. The largest of them, at {f.at()}, has {f.plain('ratio')} of the largest point's charge. {_allowed(f)}`
- `{f.share('share')} of the structure's charge lies in the pore's solid. At least {f.share('minimum')} must. {_shifted(f)} to the region's frame.` → `{f.share('share')} of the structure's charge is in the pore's solid. The minimum is {f.share('minimum')}. {_shifted(f)} to the region's frame.`
- `The structure's charge lies outside the pore's solid` → `The structure's charge is outside the pore's solid`
- `No value of this form causes it. Build the molecular model's protonation again, so that each charged atom has its radius.` → `No value in this form is the cause. Build the molecular model's protonation again, so that each charged atom has its radius.`
- `No value of this form causes it. Build over a molecular model whose structure carries a net charge.` → `No value in this form is the cause. Use a molecular model whose structure has a net charge.`
- `The charges add to {f.e('q_net_e')}. At least {f.e('limit_e')} is needed, because each check of the charge map is measured against it.` → `The charges add up to {f.e('q_net_e')}. At least {f.e('limit_e')} is needed, because the checks of the charge map are relative to the net charge.`
- `The structure carries no net charge` → `The structure has no net charge`
- `No value of this form causes it. Build the molecular model's protonation again, or build over a molecular model that carries charge.` → `No value in this form is the cause. Build the molecular model's protonation again, or use a molecular model that has charge.`
- `Every atom of the molecular model's protonation has a charge of 0, so there is no charge to put on the map.` → `Every atom of the molecular model's protonation has a charge of 0, so there is no charge to map.`
- `The structure carries no charge` → `The structure has no charge`
- `Make the size scale smaller, or the sizes near that place, and build again.` → `Reduce the size scale, or the sizes near that place, and build again.`
- `Make the global size smaller, so that the mesher can follow the wall's size, and build again.` → `Reduce the global size and build again.`
- `The mesh is too coarse along the pore wall` → `The mesh is too coarse at the pore wall`
- `A straight inner edge passes {f.nm('clearance_nm')} from the pore. It must keep at least {f.nm('needed_nm')} away.` → `A straight inner edge passes {f.nm('clearance_nm')} from the pore. The minimum is {f.nm('needed_nm')}.`
- `Change the outline so that its points stand further apart, and build again.` → `Change the outline so that its points are further apart, and build again.`
- `Make the reservoir radius larger than {f.nm('distance_nm')}.` → `Increase the reservoir radius to more than {f.nm('distance_nm')}.`
- `Move the membrane centre, or make the membrane thinner, so that both faces cross the pore.` → `Move the membrane centre or reduce the membrane thickness, so that both faces cross the pore.`
- `Make the isolevel smaller, so that the outline follows the atoms, and build again.` → `Reduce the isolevel so that the outline follows the atoms, and build again.`
- `At {f.at()} the outline lies {f.nm('outside_nm')} outside the probe radius of {f.nm('probe_nm')}. At most {f.nm('bound_nm')} is allowed.` → `At {f.at()}, the outline is {f.nm('outside_nm')} outside the probe radius of {f.nm('probe_nm')}. The limit is {f.nm('bound_nm')}.`
- `The outline stands off the atoms` → `The outline is too far from the atoms`
- `Make the isolevel larger, so that the outline stands back from the atoms, and build again.` → `Increase the isolevel so that the outline moves away from the atoms, and build again.`
- `At {f.at()} the outline lies {f.nm('inside_nm')} inside the probe radius of {f.nm('probe_nm')}. At most {f.nm('h_c_nm')} is allowed.` → `At {f.at()}, the outline is {f.nm('inside_nm')} inside the probe radius of {f.nm('probe_nm')}. The limit is {f.nm('h_c_nm')}.`
- `Change the isolevel, so that the outline runs the length of the pore, and build again.` → `Change the isolevel so that the outline covers the length of the pore, and build again.`
- `The outline runs from z = {f.nm('loop_low_z_nm')} to {f.nm('loop_high_z_nm')}, and crosses none of the {f.count('planes')} planes across the axis where the probe radius is measured.` → `The outline runs from z = {f.nm('loop_low_z_nm')} to {f.nm('loop_high_z_nm')}. It crosses none of the {f.count('planes')} planes across the axis where the probe radius is measured.`
- `The outline spans no plane of the map` → `The outline crosses no plane of the map`
- `Change the isolevel, so that the thin part fills out or drops away, and build again.` → `Change the isolevel so that the narrow part becomes wider or disappears, and build again.`
- `At {f.at()} the outline is {f.nm('size_nm')} across. It must be more than {f.nm('bound_nm')}, {f.plain('factor')} times the density's grid spacing.` → `At {f.at()}, the outline is {f.nm('size_nm')} wide. It must be wider than {f.nm('bound_nm')}, which is {f.plain('factor')} times the grid spacing of the density.`
- `The outline pinches too thin` → `The outline is too narrow in one place`
- `Change the isolevel a little, and build again.` → `Change the isolevel slightly and build again.`
- `At {f.at()} two vertices are {f.nm('length_nm')} apart. They must stand at least {f.nm('h_c_nm')} apart, the density's grid spacing.` → `At {f.at()}, two vertices are {f.nm('length_nm')} apart. The minimum is {f.nm('h_c_nm')}, the grid spacing of the density.`
- `Make the simplification smaller, and build again.` → `Reduce the outline's tolerance and build again.`
- `Simplified within {f.nm('tolerance_nm')}, the outline is no longer one closed shape.` → `After simplification with a tolerance of {f.nm('tolerance_nm')}, the outline is no longer one closed shape.`
- `Make the isolevel larger, so that the outline stands off the axis, and build again.` → `Increase the isolevel so that the outline moves away from the axis, and build again.`
- `At {f.at()} the outline is {f.nm('clearance_nm')} from the axis. It must keep at least {f.nm('h_c_nm')} away, the density's grid spacing.` → `At {f.at()}, the outline is {f.nm('clearance_nm')} from the axis. The minimum is {f.nm('h_c_nm')}, the grid spacing of the density.`
- `Make the isolevel smaller, so that the pieces join, and build again.` → `Reduce the isolevel so that the pieces join, and build again.`
- `Make the isolevel smaller, and build again.` → `Reduce the isolevel and build again.`
- `With its gaps and spurs of {f.nm('closing_nm')} smoothed away, nothing of the map stays above the isolevel.` → `After gaps and spurs of {f.nm('closing_nm')} are smoothed away, no part of the map is above the isolevel.`
- `Nothing of the map reaches the isolevel` → `No part of the map reaches the isolevel`
- `Make the isolevel smaller than {f.plain('largest')}, and build again.` → `Reduce the isolevel to less than {f.plain('largest')} and build again.`
- `Make the isolevel larger, so that the outline closes inside the map, and build again.` → `Increase the isolevel so that the outline closes inside the map, and build again.`
- `Make the isolevel larger, so that the pore stays open along the axis, and build again.` → `Increase the isolevel so that the pore stays open along the axis, and build again.`
- `After {f.count('iterations')} tries the line through the channel still turned {f.text(f['turn_rad'], 'rad')} and moved {f.nm('move_nm')}.` → `After {f.count('iterations')} iterations, the estimated axis still rotated by {f.text(f['turn_rad'], 'rad')} and shifted by {f.nm('move_nm')}.`
- `{f.count('planes_open')} of the {f.count('planes')} planes across the axis hold an open channel. At least {_planes_needed(f)} must.` → `The channel is open in {f.count('planes_open')} of the {f.count('planes')} planes across the axis. At least {_planes_needed(f)} are needed.`
- `The {f.count('atoms')} atoms chosen lie flat or in a line, so they hold no space between them.` → `The {f.count('atoms')} selected atoms are in a plane or a line, so they enclose no space.`
- `Along the protein the file's z axis passes {f.nm('displacement_nm')} from the pore's axis: a tilt of {f.deg('tilt_deg')} and an offset of {f.text(f['offset_nm'], 'nm')}. At most {f.nm('budget_nm')} is allowed.` → `Along the protein, the file's z axis is up to {f.nm('displacement_nm')} away from the pore's axis. The tilt is {f.deg('tilt_deg')} and the offset is {f.text(f['offset_nm'], 'nm')}. The limit is {f.nm('budget_nm')}.`
- `The pore's axis is {f.deg('tilt_deg')} from the file's z axis. At most {f.deg('limit_deg')} is allowed, so that +z names the cis end.` → `The pore's axis is tilted {f.deg('tilt_deg')} from the file's z axis. The limit is {f.deg('limit_deg')}.`
- `A turn that puts each chain on the next is {f.deg('angle_deg')}, {f.deg('error_deg')} away from the {f.deg('nominal_deg')} of C{f.count('n')}. At most {f.deg('limit_deg')} is allowed.` → `The rotation from each chain to the next is {f.deg('angle_deg')}, which is {f.deg('error_deg')} away from the {f.deg('nominal_deg')} of C{f.count('n')}. The limit is {f.deg('limit_deg')}.`
- `The chains do not turn into one another` → `The chains are not related by the expected rotation`
- `Under C{f.count('n')} the chains stand {f.deg('nominal_deg')} apart. One gap is {f.deg('gap_deg')}, {f.deg('error_deg')} away from it. At most {f.deg('limit_deg')} is allowed.` → `With C{f.count('n')} symmetry, the chains are {f.deg('nominal_deg')} apart. One gap is {f.deg('gap_deg')}, which is {f.deg('error_deg')} away from that. The limit is {f.deg('limit_deg')}.`
- `At most {facts.plain('tolerance')} is allowed.` → `The limit is {facts.plain('tolerance')}.`
- `Make the ion-exclusion offset smaller than {facts.text(room, 'nm')}, or 0 for no shell.` → `Reduce the ion-exclusion offset to less than {facts.text(room, 'nm')}, or set it to 0 for no shell.`
- `Make the reservoir radius larger, so that the water is one piece.` → `Increase the reservoir radius, so that the water is one piece.`
- `At this offset the shell around the protein comes out invalid.` → `At this offset, the shell around the protein has an invalid shape.`
- `Change a size of the mesh a little and build again. {AGAIN}` → `Change a size of the mesh slightly and build again. {AGAIN}`
- `A check of the mesh itself failed, not of a value you typed.` → `This check tests the mesh itself, not a value that you entered.`
- `Change a value of the region a little and build again. {AGAIN}` → `Change a value of the region slightly and build again. {AGAIN}`
- `A check of the drawing itself failed, not of a value you typed.` → `This check tests the drawing itself, not a value that you entered.`
- `No value of this form causes it. Build the density and the outline again over this molecular model, so that the structure and the region are in one frame, then build again.` → `No value in this form is the cause. Build the density and the outline again with this molecular model, so that the structure and the region share one frame. Then build again.`
- `A check of the method itself failed, not of a value you typed. Report it with the full message below.` → `This check tests the method itself, not a value that you entered. Report the problem with the full message below.`
- `The {which} side of its elements on the wall is {length}, {ratio} times the {target} asked for. At most {bound} times is allowed.` → `The elements at the wall are {length} on average. The limit is {target × bound}. (for the longest: The longest element at the wall is {length}. The limit is {target × bound}.)`

## `gui/web/continuum.py`

- `The continuum model {self.name} holds no edit to save.` → `The continuum model {self.name} has no edits to save.`
- `The project holds no molecular model for this model to be built over.` → `The project has no molecular model to build this model over.`
- `This model {SUPPLIED[supplied]}, so it reads no molecular model.` → `This model {SUPPLIED[supplied]}, so it uses no molecular model.`
- `Save the edited outline or discard it first, in Meso › Outline: a build reads the model's file.` → `Save or discard the edited outline in Meso › Outline first, because a build uses the model's file.`

## `gui/web/fields.py`

- `Distance cap` → `Distance limit`
- `The word wall, or boundary names joined by |.` → `Enter the word wall, or boundary names separated by |.`
- `the table's` → `default size`

## `gui/web/glossary.py`

- `Wave: The points of a sweep that start together. A point starts from the solution of a point in the wave before it, so it waits for that wave.` → `Wave: The points of a sweep that start together. Each point starts from the solution of a point in the previous wave, so that wave must finish first.`
- `Variant: A model derived from a parent and shown as its difference from it, such as a residue's charge changed.` → `Variant: A model derived from a parent model and shown as its differences from it, such as one residue with a changed charge.`
- `Variable: A name a study defines with a value or an expression and its unit. A value of the case can be set to it, and a sweep can vary it.` → `Variable: A name that a study gives to a value or an expression, with its unit. A value of the case can be set to it, and a sweep can vary it.`
- `Titration: The charge state each titratable group takes at the case's pH, set from its pKa when the molecular model is built.` → `Titration: Some groups of a protein gain or lose a proton depending on the pH. Titration gives each of them the charge state that follows from its pKa at the pH of the case. It is done when the molecular model is built.`
- `Sweep: A study run over lists of values. Each point sets one value or more of the study and is a run of its own in the queue.` → `Sweep: A study that is run for lists of values. Each point sets one or more values of the study and is a separate run in the queue.`
- `Study: A Study-suite item pairing one molecular, one continuum and one physics model with its overrides and sweep, and running it.` → `Study: A study combines one molecular, one continuum and one physics model, with its own overrides and sweep. You set it up and run it in the Study suite.`
- `Store: Where artefacts are kept, keyed by their hash.` → `Store: The folder where the project keeps its artefacts, so that they can be used again.`
- `Steric flux: A part of each ion's flux that stops ions from crowding closer than their size allows.` → `Steric flux: Ions have a size, so there is a limit to how closely they can be packed. The steric flux is the part of each ion's flux that keeps them within that limit.`
- `Stabilisation: Terms added to the equations against the wiggles of a coarse mesh. They can change a result, and the validated default has none.` → `Stabilisation: On a coarse mesh, a solution can have false oscillations. Stabilisation adds terms to the equations to reduce them. These terms can change a result, and the validated default has none.`
- `Smeared atoms: The atoms that make the density: the protonated ones, hydrogens included, or those of the file as loaded.` → `Smeared atoms: The atoms that the density is made from. They are either the protonated atoms, with their hydrogens, or the atoms of the file as loaded.`
- `SICN: A mesh triangle's quality, its signed inverse condition number. It is 4√3 times the area over the sum of the sides squared. It is 1 for an equilateral triangle, 0 for a flat one and negative for one turned over.` → `SICN: The equations are solved on small triangles, and their shape affects the accuracy of the result. SICN, the signed inverse condition number, rates that shape as 4√3 times the area divided by the sum of the squared sides. It is 1 for an equilateral triangle, 0 for a flat one and negative for one that is turned over.`
- `Seed: The whole number a random sample is drawn from: the same seed, count and ranges give the same points again.` → `Seed: The whole number that a random sample is drawn from. The same seed, number of points and ranges give the same points again.`
- `Schematic: A drawing that shows where a field lies, not its values.` → `Schematic: A drawing that shows where a field is, not its values.`
- `Sample: Points of a sweep drawn at random over a range per value, by a Latin hypercube or a Sobol sequence. Each point starts from scratch, and all can run at once.` → `Sample: Points of a sweep that are drawn at random from a range for each value, with a Latin hypercube or a Sobol sequence. Every point starts from scratch, so all of them can run at once.`
- `Rung: One step of the continuation ladder, from an easy problem to the one asked for. A run shows "rung x of N".` → `Rung: One step of the continuation, from an easier problem to the one you asked for. The progress of a run is shown as "rung x of N".`
- `Route: A guided path through the suites, a layer over them.` → `Route: A guided path through the suites, step by step.`
- `Resolved case file: The one complete case file a study's run resolves to, written with its manifest.` → `Resolved case file: The complete case file of one run, with every value from the study and its models. It is saved with the run's manifest.`
- `Registration residues: The first and last residue whose C-alpha atoms the prepared structure centres on the axis, at the membrane's height.` → `Registration residues: The registration residues set where the pore is in the membrane. You give the first and the last residue of a range. The centre of its C-alpha atoms is then placed on the axis, at the height of the membrane.`
- `Queue: The builds and runs waiting, running and done, always on screen.` → `Queue: The list of builds and runs that are waiting, running or finished. It is always on screen.`
- `Project: The folder that holds the library, the runs, the store and the project file.` → `Project: The folder that contains the library, the runs, the store and the project file.`
- `Point group: The pore's rotational symmetry: Cn for n identical chains turned into one another about one axis.` → `Point group: The rotational symmetry of the pore. Cn means that n identical chains are arranged around one axis, so that a rotation puts each chain on the next.`
- `pKa: The pH at which a titratable group holds its proton half the time: below it the group mostly holds it, above it mostly not.` → `pKa: The pH at which a titratable group has its proton half of the time. Below it, the group mostly has its proton. Above it, the group mostly does not.`
- `Physics model: A library item built in the Physics suite: the equations chosen from the registry, the electrolyte, the boundary conditions and their discretisation, reused across pores.` → `Physics model: A library item made in the Physics suite. It contains the equations, the electrolyte, the boundary conditions and the discretisation, and can be used for different pores.`
- `Override: A value a study sets in place of a named model's, for a sweep or a ramp. It can be any value of the models it names, their exposed values first. It is recorded in the manifest beside the model's value, and a value equal to the model's is none.` → `Override: A value that a study uses instead of the one in its model, for example in a sweep. Any value of the study's models can be overridden, and the manifest records both values. A value equal to the model's does not count as an override.`
- `Outline tolerance: How far the simplified outline can lie from the smoothed one. A larger one leaves fewer vertices.` → `Outline tolerance: The smoothed outline is simplified to fewer vertices. The tolerance is the largest distance between the simplified outline and the smoothed one. A larger tolerance leaves fewer vertices.`
- `Outline smoothing: Taubin smoothing takes the grid's steps out of the outline and keeps the area it encloses.` → `Outline smoothing: The outline is traced on a grid, so it has small steps. Taubin smoothing removes these steps and keeps the area that the outline encloses.`
- `Origin: The value of a sweep's axis where the warm starts begin. The points there run first. Each other point starts from the solution of its neighbour one step nearer the origin.` → `Origin: Most points of a sweep start from the solution of a neighbouring point. The origin is the value of an axis where this begins, and its points run first. Every other point starts from its neighbour one step nearer the origin.`
- `Meso: The suite between Molecular and Continuum that draws a continuum model's pore and charge from the molecular model it is built over, beside the molecule. It adds no kind of model.` → `Meso: The suite between Molecular and Continuum. It derives the pore and the charge of a continuum model from its molecular model, and shows them beside the molecule. It adds no kind of model.`
- `Log concentrations: Solves for the logarithm of each concentration, which keeps the false flow of water at rest small. Left unset, it is on with the flow, except under the stabilisation of Willems 2020 and beside a setting that refuses it.` → `Log concentrations: Solves for the logarithm of each concentration, which reduces the false flow that a solution shows in water at rest. If it is not set, it is on with the flow. It stays off with the stabilisation of Willems 2020 and with a setting that does not allow it.`
- `Live link: Two views that select together until unlinked.` → `Live link: Two linked views share their selection until you unlink them.`
- `Later phase: A tool drawn with its banner and no working control: designed, not built yet.` → `Later phase: A tool that is planned but does not work yet. It shows a banner and has no working controls.`
- `Kernel width: The width of the Gaussian an atom is smeared with. A distance in kernel widths is a distance over the width of the atom it is measured to.` → `Kernel width: Each atom is smeared into a Gaussian, and the kernel width is the width of that Gaussian. A distance in kernel widths is the distance to an atom divided by the width of that atom.`
- `Kernel sharpness: The factor that sets each atom's kernel width from its radius. The width is the sharpness times the radius, for the density and for the charge alike.` → `Kernel sharpness: Each atom is smeared into a Gaussian. The kernel sharpness sets the width of that Gaussian, which is the sharpness times the radius of the atom. This holds for the density and for the charge.`
- `Isolevel: The density at which the pore's outline is drawn, above 0 and below 1. A higher level gives a thinner wall and a wider lumen.` → `Isolevel: The outline of the pore is drawn where the density of the atoms has one chosen value, the isolevel. It is above 0 and below 1. A higher isolevel gives a thinner wall and a wider lumen.`
- `Ion-exclusion offset: The width of a shell on the pore's surface that ions do not enter. At 0 there is none.` → `Ion-exclusion offset: The pore can have a shell on its surface that ions do not enter. The offset is the width of this shell. At 0, there is no shell.`
- `Grounded side: The reservoir held at 0 V. The bias is the potential of the other one.` → `Grounded side: The reservoir that is kept at 0 V. The bias is the potential of the other reservoir.`
- `Gate: A check a stage passes before its artefact is used, such as the orientation gate or the mesh's quality gate.` → `Gate: A check that the result of a stage must pass before it is used, such as the check of the mesh's quality.`
- `Gamma: A mesh triangle's quality: twice its inscribed circle's radius over its circumscribed circle's, 1 for an equilateral triangle and near 0 for a flat one.` → `Gamma: The equations are solved on small triangles, and their shape affects the accuracy of the result. Gamma rates that shape as twice the radius of the inscribed circle divided by the radius of the circumscribed circle. It is 1 for an equilateral triangle and near 0 for a flat one, so higher is better.`
- `Force field: The set of charges and radii that each atom takes by its residue and its name.` → `Force field: The set of charges and radii for the atoms. Each atom takes its charge and radius by its residue and its name.`
- `Exposed value: A value a model declares for the other suites, with its name, unit, range and default, such as a physics model's concentration and bias. The Study suite lists it first.` → `Exposed value: A model can expose some of its values, such as the concentration and the bias of a physics model. Each has a name, a unit, a range and a default. The Study suite lists these values first, so that you can change them there.`
- `Distance cap: The wall distance is computed up to this value and held at it beyond.` → `Distance cap: Some corrections depend on the distance to the nearest wall. This distance is computed up to the limit. Every point that is further away uses the limit itself.`
- `Dielectric transition width: The distance over which the permittivity goes from the protein's to the water's. At 0 it steps at the outline.` → `Dielectric transition width: The protein and the water have different permittivities. The transition width is the distance over which the permittivity goes from one value to the other. At 0, it changes in one step at the protein's outline.`
- `Deployed charge: The fixed charge as the solve reads it: deposited onto the mesh's elements, one r-weighted mean per element, each atom's charge kept.` → `Deployed charge: The charges of the protein belong to its atoms, but the solver needs them on the mesh. The deployed charge is the result of that transfer: one average value for each mesh element, weighted by the distance to the pore axis. The transfer conserves the charge of each atom.`
- `Data node: A node of the tree of results naming what a plot group draws. It is a run, a sweep's runs, two runs compared or a revolution about the axis.` → `Data node: A node in the tree of results that names what a plot group draws. It can be a run, the runs of a sweep, two compared runs or a revolution around the axis.`
- `Correction: A factor on a property of the electrolyte that follows the local concentration (Bulk) and, for some, the distance to a wall (Wall).` → `Correction: The properties of an electrolyte change with the ion concentration, and some also change near a wall. A correction is the factor that describes this. Its Bulk part depends on the local concentration, and its Wall part on the distance to the wall.`
- `Continuum model: A library item built in the Meso and Continuum suites: the pore's outline and charge drawn from a molecular model, the region and the mesh.` → `Continuum model: A library item made in the Meso and Continuum suites. It contains the region, the mesh, and the pore's outline and charge, which come from a molecular model.`
- `Continuation: How a solve reaches the problem asked for: rung by rung from an easy one, each rung starting from the solution of the one before.` → `Continuation: The full problem can be too difficult to solve in one step. Continuation starts from an easier problem and approaches the full one in steps, called rungs. Each rung starts from the solution of the previous one.`
- `Concentration driver: Which local concentration the corrections follow: the ions' average or the ionic strength.` → `Concentration driver: The corrections to the electrolyte depend on the local concentration. The concentration driver is the measure that they use: the average concentration of the ions or the ionic strength.`
- `Comparison: Two runs as one Data node of the tree of results, on one colour scale. They are drawn mirrored, side by side or as their difference.` → `Comparison: Two runs drawn on one colour scale, either mirrored, side by side or as their difference. A comparison is one Data node in the tree of results.`
- `Cis and trans: The two sides of the membrane: cis the side the +z axis points to, trans the other. A prepared structure names which end of the pore faces cis.` → `Cis and trans: The two sides of the membrane. Cis is the side that the +z axis points to, and trans is the other. A prepared structure records which end of the pore faces cis.`
- `Changed setting: A setting away from its validated default, recorded in every result's manifest.` → `Changed setting: A setting that differs from its validated default. The manifest of every result records it.`
- `Changed mark: A filled diamond on a value set away from its default, and an outlined one on a study's override.` → `Changed mark: A filled diamond marks a value that differs from its default. An outlined diamond marks a value that the study sets in place of the model's.`
- `Blocked: A build a check stops, or a value the library declines at its field. It is shown with the rule, the value, the case path and a remedy.` → `Blocked: A build that a check stopped, or a value that a field does not accept. The message gives the rule, the value, its place in the case file and what to change.`
- `Artefact: What a stage writes: typed, stored, keyed by the hash of its inputs and settings.` → `Artefact: Each stage of a calculation, such as the mesh, saves its result as an artefact. An artefact is identified by the inputs and settings that made it, so an unchanged stage is not computed again.`
- `Distance cap (the term's name)` → `Distance limit (its id is now distance-limit)`
- `Default mesh sizes: The element size each part of a generated mesh takes when none is typed. Global … nm, protein … nm, electrolyte … nm, the reservoir's arc … nm and the pore's axis … nm. The wall takes a fifth of the Debye length, at most 0.05 nm. The size scale multiplies each.` → `Default mesh sizes: The element sizes that a generated mesh uses where you enter none. Global … nm, protein … nm, electrolyte … nm, outer boundary … nm and axis in the pore … nm. The wall size is a fifth of the Debye length, at most 0.05 nm. The size scale multiplies each of them.`
- `The points of a sweep that start together. Each point starts from the solution of a point in the previous wave, so that wave must finish first.` → `The points of a sweep that start together. After the first wave, each point starts from the solution of a point in the previous wave, so that wave must finish first.`

## `gui/web/layers.py`

- `A layer's residues or chain take 256 characters at most.` → `The residues or chain of a layer can have at most 256 characters.`
- `The list holds no layer {index + 1}.` → `There is no layer {index + 1}.`
- `A structure is drawn in {MAX_LAYERS} layers at most.` → `A structure can have at most {MAX_LAYERS} layers.`
- `A chain, as A, or residues, as GLU 57, 60-64.` → `Enter a chain, such as A, or residues, such as GLU 57, 60-64.`
- `Name residues as GLU 57, 57, 60-64 or A:57, with commas between.` → `Enter residues as GLU 57, 57, 60-64 or A:57, separated by commas.`
- `A structure is drawn in one layer at least.` → `A structure needs at least one layer.`

## `gui/web/library.py`

- `turned continuation off for study {study}: {physics} is solved in one step and admits no other way` → `turned continuation off for study {study}, because {physics} can only be solved in one step`
- `The file does not load` → `The file cannot be loaded`
- `This project holds no study, so no model counts as unused.` → `This project has no study, so no model counts as unused.`

## `gui/web/manifests.py`

- `{len(one)} {'entry' if len(one) == 1 else 'entries'}, {apart} not alike` → `{len(one)} {'entry' if len(one) == 1 else 'entries'}, {apart} different`
- `{MANIFEST_FILENAME} is not a run's manifest. It holds no groups.` → `{MANIFEST_FILENAME} is not a run's manifest. It has no groups.`

## `gui/web/map.py`

- `does not load` → `cannot be loaded`
- `The study's runs do not read.` → `The study's runs cannot be read.`

## `gui/web/meso/map.py`

- `Charge whose atoms lie in the solid` → `Charge of atoms in the solid`
- `The scale opens on {figures(clip)} {unit}, the {CLIP_PERCENTILE}th percentile of the charge's size. The largest is {figures(largest)} {unit}.` → `Default: {figures(clip)} {unit} ({CLIP_PERCENTILE}th percentile). Maximum: {figures(largest)} {unit}.`
- `No charge is built: build the charge map to draw it.` → `The charge map is not built yet. Build it to see the charge.`
- `A build is running: the view draws the model when it ends.` → `A build is running. The model appears when it is ready.`
- `{MODEL_BLOCKED}, so nothing is drawn. The pane says why.` → `{MODEL_BLOCKED}, so nothing is drawn. The reason is in the properties pane.`
- `Read from the supplied solid fraction.` → `Uses the supplied solid fraction.`
- `Derived from the outline: the solid fraction falls from 1 to 0 across {figures(float(width)) if isinstance(width, int | float) else width} nm at the protein's surface.` → `Derived from the outline. The solid fraction falls from 1 to 0 over {figures(float(width)) if isinstance(width, int | float) else width} nm at the protein's surface.`
- `The {materials} keeps / keep a solid fraction of 1.` → `The {materials} has / have a solid fraction of 1.`

## `gui/web/meso/sites.py`

- `The charge does not come from a structure, so no residue is listed.` → `The charge does not come from a structure, so there are no residues to list.`
- `Correct the value the form names, then build the charge.` → `Correct the value marked in the form, then build the charge map.`
- `No atom crosses the outline either way.` → `No atoms cross the outline.`
- `Edit the outline to list the residues the edit moves across it.` → `Edit the outline to list the residues that it moves in or out of the protein.`
- `No atom is near the point.` → `No atoms near this point.`
- `Probe a point of the map to name the residues whose atoms reach it first at any angle about the axis. Each has its distance in its own atom's kernel width.` → `Probe a point on the map to list the residues with the nearest atoms, at any angle around the axis. Each distance is in kernel widths of the residue's own atom.`
- `Build the density to name the residues near a point.` → `Build the density to list the residues near a point.`
- `This model draws no density, so no atom is named near a point.` → `This model has no density map, so atoms near a point cannot be listed.`

## `gui/web/misread.py`

- `The file {self.file} holds “{self.text}”, and this value takes {self._taken(look)}.` → `The file {self.file} contains “{self.text}”, but this value must be {self._taken(look)}.`
- `The file {self.file} holds “{self.text}”. {do}: it replaces “{self.text}”.` → `The file {self.file} contains “{self.text}”. {do} to replace it.`
- `Type {self._taken(look)}` → `Enter {self._taken(look)}`

## `gui/web/molecular.py`

- `The registration residues are {text}. Give the first and the last, as 164:186.` → `The registration residues are {text}. Enter the first and the last residue, such as 164:186.`
- `The model names no structure file to prepare.` → `The model has no structure file to prepare.`
- `The model names no structure file to estimate its axis from.` → `The model has no structure file, so its axis cannot be estimated.`
- `No study names this model yet: the leaflets drawn are the default membrane, {shape}.` → `No study uses this model yet, so the leaflets show the default membrane, {shape}.`
- `The leaflets drawn are study {study}'s membrane, {shape}, set in its continuum model.` → `The leaflets show the membrane of study {study}, {shape}. It is set in the study's continuum model.`
- `The registration residues' centre is at z = {text(record.centroid_z_nm, 'nm')} and {whose} is centred at {centre}, so the pore sits {text(abs(off), 'nm')} off it. Set Centre, z to {centre} and save, or move the membrane in the continuum model.` → `The registration residues are centred at z = {text(record.centroid_z_nm, 'nm')}, but {whose} is centred at {centre}. The pore is {text(abs(off), 'nm')} away from the membrane's centre. Set Centre, z to {centre} and save, or move the membrane in the continuum model.`
- `The pore keeps its place in the OPM file, whose membrane is centred at z = 0, and {whose} is centred at {centre}. Centre the membrane at 0 in the continuum model, or type a height in Centre, z and save.` → `The pore keeps its position from the OPM file. The membrane there is centred at z = 0, but {whose} is centred at {centre}. Centre the membrane at 0 in the continuum model, or enter a height in Centre, z and save.`
- `{text(measured.get('measured_nm'), 'nm')}, warned above {text(measured.get('limit_nm'), 'nm', exact=True)}` → `{text(measured.get('measured_nm'), 'nm')}, warning above {text(measured.get('limit_nm'), 'nm', exact=True)}`
- `Save the staged edits as a variant, or remove them, first: a build reads the model's file.` → `Save the staged edits as a variant or remove them first, because a build uses the model's file.`
- `reads its atoms and charges from a PQR file` → `takes its atoms and charges from a PQR file`
- `Prepare holds no value {name}.` → `Prepare has no value {name}.`

## `gui/web/molview/tables.py`

- `{residue} already holds a {other} edit. Do not set a state and a charge change on one residue.` → `{residue} already has a {other} edit. Do not set a state and a charge change on one residue.`
- `{residue} already holds a {kind} edit. Use one {kind} edit for each residue.` → `{residue} already has a {kind} edit. Use one {kind} edit for each residue.`

## `gui/web/physics/chosen.py`

- `Type the concentration. It has no default.` → `Enter the concentration. It has no default.`

## `gui/web/physics/model.py`

- `Not among this model's terms.` → `Not part of this model.`
- `{name} does not read this value. Choose another model {where}.` → `{name} does not use this value. Choose another model {where}.`
- `{name} keeps {_label(path).lower()} {state}. It cannot change.` → `{name} always has {_label(path).lower()} {state}.`
- `{name} has no {equation} equation, so this switch changes nothing.` → `{name} has no {equation} equation, so this switch has no effect.`
- `{name} reads no density correction, so the density is constant.` → `{name} uses no density correction, so the density is constant.`
- `Type the {label_of(path).lower()}. It has no default.` → `Enter the {label_of(path).lower()}. It has no default.`
- `Type the relative permittivity of the {solid}. It has no default.` → `Enter the relative permittivity of the {solid}. It has no default.`

## `gui/web/plane/charts.py`

- `The shown study is blocked. The pane says why.` → `The shown study is blocked. The reason is in the properties pane.`

## `gui/web/plane/drawing.py`

- `The symmetry stage's artefact {artefact.hash[:12]} holds no map.` → `The symmetry stage's artefact {artefact.hash[:12]} contains no map.`

## `gui/web/plane/layers.py`

- `Drawing the dielectric: the map shows it when the drawing ends.` → `Drawing dielectric…`
- `The dielectric transition width is 0, so each material takes its constant permittivity and there is no solid fraction to draw.` → `The dielectric transition width is 0, so each material has its constant permittivity and there is no solid fraction to show.`
- `The dielectric is read from the charge's run record. Build the charge map to write one.` → `The dielectric is not recorded yet. Build the charge map to record it.`
- `Drawing the deployed charge: the map shows it when the drawing ends.` → `Drawing deployed charge…`
- `The deployed charge is read from the charge's run record. Build the charge map to write one.` → `The deployed charge is not recorded yet. Build the charge map to record it.`
- `The charge stores no lattice to draw: it is supplied on the mesh.` → `The charge is supplied on the mesh, so there is no lattice to show.`

## `gui/web/plane/mesh.py`

- `The mesh is not built yet: build it to see its quality.` → `The mesh is not built yet. Build it to see its quality.`
- `The mesh stage's artefact {artefact.hash[:12]} holds no mesh.` → `The mesh stage's artefact {artefact.hash[:12]} contains no mesh.`

## `gui/web/plane/physics.py`

- `The mesh does not read: {error}` → `The mesh cannot be read: {error}`
- `The shown study is blocked with this model, so no boundary is shown. The region is its continuum model's.` → `The shown study is blocked with this model, so no boundary is shown. The region is from its continuum model.`

## `gui/web/plane/region.py`

- `The region is not built yet. Its lines are drawn from the values: build it to see its domains.` → `The region is not built yet. The lines show the current values. Build it to see its domains.`
- `A build is running: the view draws the model when it ends.` → `A build is running. The model appears when it is ready.`
- `Nothing is built yet: build {built_by} to draw it.` → `Nothing is built yet. Build {built_by} to see it.`
- `The model supplies its outline, so Density and Outline do not run.` → `The model supplies its outline, so Density and Outline are not used.`

## `gui/web/plane/view.py`

- `The mesh is not built yet: build it to draw it.` → `The mesh is not built yet. Build it to see it here.`
- `The region is not built yet: build it to draw it.` → `The region is not built yet. Build it to see it here.`
- `{MODEL_BLOCKED}, so nothing is drawn. The pane says why.` → `{MODEL_BLOCKED}, so nothing is drawn. The reason is in the properties pane.`

## `gui/web/queue.py`

- `{entry.label} cannot be queued again. Only a failed build or run can, once.` → `{entry.label} cannot be queued again. Only a failed build or run can be queued again, and only once.`

## `gui/web/route.py`

- `The run records no conductance.` → `No conductance was recorded for this run.`
- `The run failed. The log says why.` → `The run failed. See the log for the reason.`
- `Press Retry in the queue once it can run.` → `Press Retry in the queue when the study can run again.`
- `You can go on working in the project meanwhile.` → `You can continue working in the project in the meantime.`
- `The queue shows the run and how far it is.` → `The queue shows the progress of the run.`
- `The run goes on if you close this page.` → `The run continues if you close this page.`
- `Press Run study. A whole pore at the published mesh can take tens of minutes.` → `Press Run study to solve the equations. For a whole pore with the published mesh, this can take tens of minutes.`
- `The bias has no value. Set one that is not 0.` → `The bias is not set. Set a bias other than 0.`
- `The salt has no value.` → `The salt concentration is not set.`
- `{kept} The corrections hold for {self.salt_range()}.` → `{kept} The corrections are valid for {self.salt_range()}.`
- `Type a value.` → `Enter the salt concentration.`
- `The study takes {now}. Keep it, or type another.` → `The salt concentration is {now}. Keep it or enter another value.`
- `Each size starts at the reference model's.` → `Press Build mesh to create it. The element sizes are already set to those of the reference model, so you can start without changing them.`
- `Press Build mesh: it draws the pore's outline, the membrane and the reservoirs, and divides them into triangles.` → `The equations are solved on a mesh: the pore, the membrane and the reservoirs, divided into small triangles.`
- `A whole pore takes a minute or two.` → `This takes a minute or two for a whole pore.`
- `Press Build molecular model: it gives each residue its charge at the pH shown.` → `The charge of a protein depends on the pH. Press Build molecular model to assign a charge to each residue at the pH shown.`
- `The study reads no structure, so there are no charges to build.` → `The study uses no structure, so there are no charges to build.`
- `The PQR file gives each atom its charge: there is nothing to build.` → `The PQR file already gives the charge of each atom, so there is nothing to build.`
- `Press Save prepared: it turns the pore, and keeps your file as it is.` → `Press Save prepared to align the pore in a copy. Your original file stays as it is.`
- `The pore of this file does not stand along the z axis yet.` → `The equations are solved around the z axis, but the pore in this file is not aligned with it yet.`
- `Press Build: it reads the chains and finds the symmetry axis.` → `Press Build to load its chains and find the symmetry axis that they share.`
- `The structure stands along the z axis.` → `The structure is aligned with the z axis.`
- `The run reads the structure and finds its axis on its way.` → `The run loads the structure and finds its axis, so there is nothing to build first.`
- `The structure is loaded and stands along the z axis.` → `The structure is loaded and aligned with the z axis.`
- `A PQR file gives the atoms where they stand: there is nothing to prepare.` → `A PQR file already gives the position of each atom, so there is nothing to prepare.`
- `Choose one in the lit field: it becomes the molecular model's structure.` → `Choose a structure file in the highlighted field to add it to the molecular model.`
- `The study needs a structure file.` → `The study needs the atomic structure of a pore.`
- `The molecular model names no structure file.` → `The molecular model has no structure file.`
- `Type the voltage across the pore, such as 0.05 V. It is set for this study alone.` → `The bias is the voltage across the pore, and it drives the ionic current. Enter a value, such as 0.05 V. It applies to this study only.`
- `The project holds no study yet.` → `The project has no study yet.`
- `The project holds models and no study. Make a study that pairs three of them.` → `The project has models but no study yet. Create a study that uses one model of each kind.`
- `It makes a study and the three models that the study pairs.` → `This creates a study with its three models: molecular, continuum and physics.`
- `Drop a structure file, choose one, fetch one by its PDB ID, or use the example pore.` → `A calculation starts from the atomic structure of a pore. Drop a structure file, choose one, fetch one by its PDB ID, or use the example pore.`
- `At 0 V there is no conductance. Set a bias that is not 0.` → `The conductance cannot be calculated at 0 V. Set a bias other than 0.`
- `The continuum model gives the pore, so the study reads no structure.` → `The pore comes from the continuum model, so the study uses no structure.`
- `Give it its charges` → `Assign the charges`

## `gui/web/runs.py`

- `These steps are of another solve. They differ from this run's record.` → `These steps are from another solve and differ from this run's record.`
- `The solve was read from the store. These are the steps of the solve that made it.` → `This solve was already stored. These are its original steps.`
- `The sweep's plan is not there or does not read, so none of its points can run. Run the sweep again from Sweep.` → `The sweep's plan is missing or cannot be read, so none of its points can run. Run the sweep again from Sweep.`

## `gui/web/settings.py`

- `Prepare structure downloads an entry by its PDB ID from RCSB (files.rcsb.org) or OPM (biomembhub.org). Off, the workbench reaches no address outside this computer.` → `Prepare structure downloads an entry by its PDB ID from RCSB (files.rcsb.org) or OPM (biomembhub.org). When off, the workbench does not connect to any address outside this computer.`
- `For display and typing. Stored values keep their units.` → `Display and input only. Stored values keep their units.`
- `For display. Stored values keep every figure.` → `Display only. Stored values keep every figure.`
- `More can change a result's last digits.` → `More threads can change the last digits of a result.`
- `Builds and runs beyond it wait in the queue.` → `Further builds and runs are queued.`
- `Looks through the store's folders every 5 seconds. Slow on a network drive.` → `Checks every 5 seconds. Slow on network drives.`
- `Notice files deleted from the store by hand` → `Watch storage folder`
- `Above it, the store removes unused results, oldest first. Blank for no cap.` → `Deletes the oldest unused results first. Blank: no limit.`
- `Store size cap` → `Storage limit`
- `Holds the models you share between projects. Blank for the folder beside these settings.` → `Contains the models you share between projects. Blank: the folder beside these settings.`
- `How many projects the welcome screen and dialogs list.` → `Number shown on the welcome screen and in dialogs.`
- `In the 3D view, the maps of signed quantities and the figures saved.` → `Used in the 3D view, maps of signed quantities and saved figures.`

## `gui/web/study/rows.py`

- `The continuum model {continuum} is built over another molecular model. Its charge map is shown over {molecular}, the study's, and the model keeps that pairing.` → `The continuum model {continuum} is built over another molecular model. To show its charge map for this study, it will be paired with {molecular} and stay paired with it.`

## `gui/web/study/sweeps.py`

- `A sample draws numbers between two ends. {labels.get(row.path, row.path)} takes other values, so remove its axis first.` → `A sample draws numbers between a minimum and a maximum. {labels.get(row.path, row.path)} takes other values, so remove its axis first.`
- `This makes {count} points. A sweep set up here holds {MOST_POINTS} at most.` → `This makes {count} points. A sweep set up here can have at most {MOST_POINTS}.`

## `gui/workbench/console.py`

- `The console's process ended. The next source starts another.` → `The console has stopped. It restarts when you run code again.`
- `Another project was made in this folder: no name set before is kept.` → `A new project was created in this folder. Earlier variables are cleared.`
- `Restarted: no name set before is kept.` → `Console restarted. Earlier variables are cleared.`
- `The console's process has ended. Send the source again to start it.` → `The console has stopped. Run the code again to restart it.`
- `A source is still running. Wait for it to end, or interrupt it.` → `Code is still running. Wait until it ends, or interrupt it.`
- `The source is {size} bytes. The console takes at most {SOURCE_MOST_BYTES}. Save a longer one as a file and run it with exec(open(path).read()).` → `The code is {size} bytes long. The limit is {SOURCE_MOST_BYTES}. Save it as a file and run it with exec(open(path).read()).`

## `gui/workbench/console_worker.py`

- `` The project did not open, so `project` is not set: {error} `` → `` The project cannot be opened, so `project` is not set: {error} ``
- `The project file changed and does not read: {error}` → `The project file changed and cannot be read: {error}`

## `gui/workbench/frame/items.py`

- `The project holds no study {study}.` → `The project has no study {study}.`
- `A first study is made of one structure: a file, a PDB ID or the example pore.` → `The first study needs one structure: a file, a PDB ID or the example pore.`

## `gui/workbench/frame/views.py`

- `The queue holds no entry {number}.` → `The queue has no entry {number}.`
- `The project holds no {_one(kind)} {name}.` → `The project has no {_one(kind)} {name}.`
- `The project holds no {kind} model {name}.` → `The project has no {kind} model {name}.`
- `The environment variable {LIBRARY_VARIABLE} names the folder in use.` → `Set by the environment variable {LIBRARY_VARIABLE}.`

## `gui/workbench/held.py`

- `A run of {name} waits or runs. Wait for it to end, or cancel it` → `A run of {name} is queued or running. Wait for it to end, or cancel it`

## `gui/workbench/history.py`

- `The project file's {key} was changed outside the workbench since this edit, so it is not {verb}. The history is cleared.` → `The project file's {key} was changed outside the workbench since this edit, so it cannot be {verb}. The history is cleared.`
- `{path.relative_to(self.root).as_posix()} was changed outside the workbench since this edit, so it is not {verb}. The history is cleared.` → `{path.relative_to(self.root).as_posix()} was changed outside the workbench since this edit, so it cannot be {verb}. The history is cleared.`
- `{PROJECT_FILENAME} cannot be read, so this edit is not {verb}. The history is cleared.` → `{PROJECT_FILENAME} cannot be read, so this edit cannot be {verb}. The history is cleared.`
- `This edit is undone already.` → `This edit is already undone.`
- `Another edit was made after this one, so it is not undone alone. Undo the later one first.` → `Cannot undo this edit, because a later edit was made after it. Undo the later edit first.`

## `gui/workbench/notebooks.py`

- `` Open in Marimo needs the notebook extra: marimo is not installed. Install the extras with `uv sync --all-extras`. `` → `` Open in Marimo needs the notebook extra, but marimo is not installed. Install the extras with `uv sync --all-extras`. ``

## `gui/workbench/opened.py`

- `What the earlier project in {root} was running has not stopped yet, so no project is made or opened there. Try again in a moment, or choose another folder.` → `A build or run of the earlier project in {root} is still stopping, so no project can be created or opened there. Try again in a moment, or choose another folder.`

## `gui/workbench/outdated.py`

- `{name} is blocked: see Problems` → `{name} is blocked (see Problems)`
- `the run's case is not one this version reads` → `this version cannot read the run's case`

## `gui/workbench/scenes/maps.py`

- `Colours to ±{bar.high_text}, {_reach_words(near, percentile)}` → `Colour range: ±{bar.high_text}, {_reach_words(near, percentile)}`
- `Colours to {reach}, the {MAP_PERCENTILE}th percentile of |values|. A value beyond takes the end's colour.` → `Colour range: up to {reach} ({MAP_PERCENTILE}th percentile of |values|). Larger values take the end colour.`
- `The first run's field is zero everywhere here: no relative difference is drawn.` → `The first run's field is zero everywhere here, so there is no relative difference to show.`

## `gui/workbench/scenes/scales.py`

- `The colour bar {bar} takes Colours from and Colours to together: give both.` → `Enter both Colours from and Colours to for the colour bar {bar}.`
- `No value is above zero: the colours are linear.` → `No value is above zero, so the colours are linear.`

## `gui/workbench/suites/analysis/charts.py`

- `The entry {found.data} reads no run yet. Run its study.` → `The entry {found.data} has no run yet. Run its study.`
- `{head}, simulated less measured: RMSE {look.text(held.rmse * factor, unit)}, MAE {look.text(held.mae * factor, unit)}, largest {look.text(held.largest * factor, unit)}{chi}. {held.count} point{'' if held.count == 1 else 's'} read, {held.left_out} beyond the line's ends.` → `{head}, simulated minus measured: RMSE {look.text(held.rmse * factor, unit)}, MAE {look.text(held.mae * factor, unit)}, largest {look.text(held.largest * factor, unit)}{chi}. {held.count} point{'' if held.count == 1 else 's'} used, {held.left_out} beyond the line's ends.`
- `{head}: no measured point lies between the line's ends.` → `{head}: no measured point is between the line's ends.`

## `gui/workbench/suites/analysis/forms.py`

- `On a map, drag either end of the last cut between two points.` → `Drag either end of the last cut between two points on a map.`
- `A cut between two points keeps its kind. Add a cut on a map for one along r or z.` → `This cut stays between two points. For a cut along r or z, add a new one on a map.`
- `The results hold no mark {key}.` → `The results have no mark {key}.`
- `The results hold no probe {ident}.` → `The results have no probe {ident}.`
- `A number, or an expression of the fields and the other definitions.` → `Enter a number, or an expression that uses fields and other definitions.`
- `A definition keeps the name it was added with.` → `The name cannot be changed after the definition is added.`
- `The results hold no definition {key}.` → `The results have no definition {key}.`
- `A plot below, of each line of a sweep less each measured file.` → `Adds a plot below with each line of a sweep minus each measured file.`
- `Through sections between the membrane's faces alone, where a section parts the two electrodes.` → `Uses only sections between the membrane's faces, where a section separates the two electrodes.`
- `The results hold no plot group {ident}.` → `The results have no plot group {ident}.`
- `The run recorded no quantity.` → `The run recorded no quantities.`
- `The run's fields cannot be read until it is solved again.` → `The run's fields are not available until it is solved again.`

## `gui/workbench/suites/analysis/maps.py`

- `The sweep {node.id} reads no point: {error}` → `The sweep {node.id} has no points to show: {error}`
- `The entry {found.data} reads no run yet. Run its study.` → `The entry {found.data} has no run yet. Run its study.`
- `Side by side: select the group in the tree to open the second run's map beside this one.` → `Side by side. Select the group in the tree to open the second run's map beside this one.`
- `The group {group} draws no two runs compared.` → `The group {group} does not compare two runs.`

## `gui/workbench/suites/analysis/marks.py`

- `{data} compares no two runs.` → `{data} does not compare two runs.`
- `The shown run records none of the quantities listed.` → `The shown run has none of the listed quantities.`
- `The two runs record no number in common.` → `The two runs have no numbers in common.`
- `No two runs are compared yet. Choose Compare with shown in a run's menu.` → `No comparison yet. Choose Compare with shown in a run's menu.`

## `gui/workbench/suites/analysis/read.py`

- `The results hold no {kind.model_fields['kind'].default} group {group}.` → `The results have no {kind.model_fields['kind'].default} group {group}.`
- `The run {run.name}'s solve is not in the project's store. Solve it again.` → `The solve of the run {run.name} is no longer stored. Solve it again.`

## `gui/workbench/suites/analysis/saving.py`

- `{NOTEBOOKS_FOLDER}/{path.name} is a notebook of chosen runs and not of this plot group. Give that file another name, then open the plot group again.` → `{NOTEBOOKS_FOLDER}/{path.name} is a notebook of chosen runs, not of this plot group. Rename that file, then open the plot group again.`

## `gui/workbench/suites/analysis/segments.py`

- `{_initial(listed_words(traced))}{whose} near the pore only.` → `{_initial(listed_words(traced))}{whose} only near the pore.`

## `gui/workbench/suites/analysis/sets.py`

- `The results hold no plot group {ident}.` → `The results have no plot group {ident}.`
- `The cut {ident} runs along r or z: it has no ends.` → `The cut {ident} is along r or z, so it has no ends.`
- `The results hold no definition {key}.` → `The results have no definition {key}.`
- `runs between two points: drag its ends on the map, or type them in its form.` → `is between two points. Drag its ends on the map, or enter them in its form.`

## `gui/workbench/suites/analysis/words.py`

- `Nothing is known yet.` → `Nothing to show yet.`
- `The results hold no entry {key}.` → `The results have no entry {key}.`
- `It is last.` → `Already last.`
- `It is first.` → `Already first.`
- `A table with a header row, read by the columns above and copied into the project's inputs.` → `A table with a header row and the columns named above. It is copied into the project's inputs.`
- `The column's header.` → `Name in the header row.`
- `The column's header. The bias is the trans side's less the cis.` → `Name in the header row. The bias is the trans side minus the cis side.`
- `A PDF and an SVG are drawn as vectors.` → `PDF and SVG figures are vector drawings.`
- `85 mm is a journal's column, 175 mm its page.` → `A journal column is 85 mm wide, and a page is 175 mm.`
- `This plot is a 3D revolution, which no script draws. Use Save PNG on its view.` → `This plot is a 3D revolution, which a script cannot draw. Use Save PNG in its view.`
- `The results hold no plot group {group}.` → `The results have no plot group {group}.`
- `Where |first| is under it, the difference is divided by it.` → `Where |first| is below the floor, the difference is divided by the floor.`
- `Type a colour as # and six hexadecimal digits, as #a0a0a0.` → `Enter a colour as # and six hexadecimal digits, such as #a0a0a0.`

## `gui/workbench/suites/analysis/writes.py`

- `The run's solve is still in the store, so the run is not solved again.` → `The run's solve is still stored, so there is no need to solve it again.`
- `The results hold no plot group {group} that draws one entry.` → `The results have no plot group {group} that draws one entry.`
- `{_relative(project, folder)} holds no run record.` → `{_relative(project, folder)} has no run record.`
- `The results hold no cut {cut} between two points.` → `The results have no cut {cut} between two points.`
- `The results hold no cut {id}.` → `The results have no cut {id}.`
- `The results hold no probe {id}.` → `The results have no probe {id}.`
- `A column and its unit are each named. Type one.` → `A column and its unit are both needed. Enter the missing one.`
- `The results hold no plot group {ident}.` → `The results have no plot group {ident}.`
- `A plot against a swept value draws more runs than one.` → `A plot against a swept value always shows several runs.`
- `{folder} holds no run record.` → `{folder} has no run record.`
- `A set holds two runs at least. Check another run before this one goes.` → `A set needs at least two runs. Add another run before you remove this one.`
- `This is one run. Compare it with another run.` → `This is the same run. Compare it with another run.`
- `The entry {key} reads no run yet. Run its study.` → `The entry {key} has no run yet. Run its study.`
- `No run is read yet. Run a study first.` → `There is no run yet. Run a study first.`
- `{key} is no run: a revolution turns one run.` → `{key} is not a run. Only a run can be turned in 3D.`
- `The shown run is not deleted. Show another run instead.` → `The shown run cannot be deleted. Show another run first.`
- `The project holds no study. Make one in Study first.` → `The project has no study yet. Create one in Study first.`

## `gui/workbench/suites/assistant.py`

- `the disk refused it` → `disk error`
- `The address, the format or the model's name contains the key of the service, which is never saved to a file. Remove it.` → `The address, the format or the model's name contains the service's key, which is never saved to a file. Remove it.`

## `gui/workbench/suites/continuum/form.py`

- `The mesh is not built yet: build it to see its worst elements.` → `The mesh is not built yet. Build it to see its worst elements.`
- `The mesh is not built yet: build it to see its quality.` → `The mesh is not built yet. Build it to see its quality.`
- `Blank uses the default, {table} nm.` → `Blank: default, {table} nm.`
- `Built alone at {salt}. A study at another salt builds its own mesh.` → `Without a study, the mesh is built for {salt}. A study with another salt concentration builds its own mesh.`
- `An idealised pore's mesh reads only the global and wall sizes.` → `The mesh of an idealised pore uses only the global and wall sizes.`
- `The model supplies its mesh, so no size is read.` → `The model supplies its mesh, so no size is used.`
- `The membrane takes the global size.` → `The membrane uses the global size.`
- `Size the build uses` → `Size for the build`
- `SICN and gamma each above {QUALITY_FLOOR}. The mesh is not built yet.` → `SICN and gamma must each be above {QUALITY_FLOOR}. The mesh is not built yet.`
- `Waiting for the queue: the build walks {n} stages` → `Queued: {n} stages to build`
- `The molecular model this model is built over outside a study. A study names its own.` → `The molecular model to use when no study is involved. A study uses its own.`
- `The project holds no molecular model.` → `The project has no molecular model.`
- `Not used: the model draws its own pore.` → `Not used, because the model draws its own pore.`
- `Refinement regions and boundary layers come in a later phase.` → `Refinement regions and boundary layers are not available yet.`
- `Drawing the domains by hand comes in a later phase.` → `Drawing the domains by hand is not available yet.`

## `gui/workbench/suites/continuum/words.py`

- `The model supplies its outline, so this value is not read.` → `The model supplies its outline, so this value is not used.`
- `An idealised pore sits at z = 0 and is meshed by netgen.` → `An idealised pore is at z = 0 and is meshed by netgen.`

## `gui/workbench/suites/library/side.py`

- `The project already holds this model.` → `The project already has this model.`
- `My library now holds a {ONE[kind]} named {name}. Nothing was saved. Save it again to choose whether to replace that one.` → `My library now has a {ONE[kind]} named {name}. Nothing was saved. Save it again to choose whether to replace that one.`
- `Only a model of this project can be changed.` → `Only the models of this project can be changed.`
- `Choose the study that is to use the model.` → `Choose a study for the model.`
- `The Library no longer holds this model.` → `This model is no longer in the Library.`
- `{source} takes {_and_more(values, len(sent.values))}. This {reached}, and leaves {runs} out of date.` → `{source} takes {_and_more(values, len(sent.values))}. This {reached}, and {runs} will then be out of date.`
- `The fork changes no value of {source}.` → `The fork does not differ from {source}.`
- `My library already holds a {ONE[kind]} named {name}. Replace it with this one? An undo here leaves the library's copy as it then is.` → `My library already has a {ONE[kind]} named {name}. Replace it with this one? Undo does not restore the library's copy.`
- `{built.source}, which it follows` → `{built.source}, linked`
- `The project holds no study.` → `The project has no study.`
- `does not load` → `cannot be loaded`
- `This project is your own library. Another project takes models from it.` → `This project is your own library. Other projects take models from it.`

## `gui/workbench/suites/library/words.py`

- `My library does not load` → `My library cannot be loaded`
- `Delete {_counted(names, 'model', 'models')} no study uses: {listed}? {PAST_RUNS}` → `Delete {_counted(names, 'model', 'models')} that no study uses: {listed}? {PAST_RUNS}`
- `No model is ticked.` → `No model is selected.`
- `This project holds no model yet.` → `This project has no models yet.`
- `My library holds no model yet. Save a model of a project to it.` → `My library has no models yet. Save a model of a project to it.`
- `{title} is left out. {found.refusals[source]}` → `{title} is not listed. {found.refusals[source]}`
- `The project holds no study {study}.` → `The project has no study {study}.`

## `gui/workbench/suites/meso/form.py`

- `Not linked: a click on the map or the molecule picks nothing.` → `Not linked. A click on the map or the molecule picks nothing.`
- `Each charged atom smoothed to at least {least}, drawn at plus and minus a level.` → `The charge of each atom is smoothed to at least {least} and drawn at plus and minus a level.`
- `How far the colour scale runs each side of zero.` → `The largest value of the colour scale, on both sides of zero.`
- `No charge is built, so nothing is checked yet.` → `The charge map is not built yet, so nothing is checked.`
- `No structure deposits this charge, so it has no conservation check.` → `This charge does not come from a structure, so it has no conservation check.`
- `Move the outline at the mark.` → `Move the outline at the marked point.`
- `The outline meets every check.` → `The outline passes every check.`
- `The outline does not load. Correct it first.` → `The outline cannot be loaded. Correct it first.`
- `This model reads no structure to measure the outline against.` → `This model uses no structure, so the outline cannot be measured against one.`
- `Click a vertex or press [ and ]. Drag it or press the arrows to move it. Double-click an edge to insert one. Shift and a click or a drag selects several, which the tools on the map's strip act on.` → `Click a vertex or press [ and ] to select it. Drag it or press the arrow keys to move it. Double-click an edge to insert a vertex. Shift with a click or a drag selects several vertices for the tools above the map.`
- `Editing {parent}: no change yet.` → `Editing {parent}: no changes yet.`
- `Editing {parent}: {count} vertices, edited, not saved.` → `Editing {parent}: {count} vertices, not saved.`
- `Where the outline does not build, Seed from map traces one to edit.` → `If the outline cannot be built, use Seed from map to trace one and edit it.`
- `Edit the built outline, or the one the model supplies.` → `Edit the built outline, or the one that the model supplies.`
- `A measure of the outline is running.` → `A measurement of the outline is running.`
- `Build the density to name the residues near a point.` → `Build the density to list the residues near a point.`
- `Build the density to draw its pictures.` → `Build the density to see its maps.`
- `Set in Molecular, Prepare, of {molecular}.` → `Set in Molecular › Prepare for {molecular}.`
- `This model {said}, so Density and Outline do not run. Edit the outline {where}.` → `This model {said}, so Density and Outline are not used. Edit the outline {where}.`
- `reads no structure` → `uses no structure`
- `The charge on the lattice, the deployed charge as the solve reads it, or the solid fraction by which the dielectric blends each element's permittivity.` → `The charge on the lattice, the deployed charge that the solve uses, or the solid fraction that sets the permittivity of each element.`
- `The residues listed are the five nearest, by distance in kernel widths.` → `Lists the five nearest residues, by distance in kernel widths.`
- `Probe a point of the map, or type one.` → `Click a point on the map, or enter one.`
- `The overlay shows the charge in this subunit's wedge, a neighbour's share included.` → `Shows the charge in this subunit's wedge, including the share of its neighbours.`
- `Drawing the pore's outline by hand comes in a later phase.` → `Drawing the pore's outline by hand is not available yet.`
- `No atoms are built to draw yet.` → `The atoms are not built yet.`

## `gui/workbench/suites/meso/outline.py`

- `The measure ended with no answer. Measure the outline again.` → `The measurement ended without a result. Measure the outline again.`
- `{MODEL_BLOCKED}, so no outline is measured.` → `{MODEL_BLOCKED}, so the outline cannot be measured.`
- `A measure of the outline is running. Wait for its answer.` → `A measurement of the outline is running. Wait for its result.`
- `The text holds no vertex. Paste rows of r and z in nm.` → `The text has no vertices. Paste rows of r and z in nm.`
- `Paste vertices sends the clipboard's text: press Ctrl+V on the Vertices table.` → `Paste vertices needs the clipboard's text. Press Ctrl+V on the Vertices table.`
- `The outline or the model changed during the measure. Measure it again.` → `The outline or the model changed while it was being measured. Measure it again.`

## `gui/workbench/suites/meso/read.py`

- `A loop keeps three vertices.` → `An outline needs at least three vertices.`

## `gui/workbench/suites/meso/shown.py`

- `the residues nearest it are listed in Residues` → `the nearest residues are listed in Residues`
- `The model deposits no charge to overlay.` → `The model has no deposited charge to overlay.`

## `gui/workbench/suites/meso/words.py`

- `The molecule is not built yet: build the {TITLES[tool].lower()} to draw it.` → `The molecule is not built yet. Build the {TITLES[tool].lower()} to see it.`
- `The molecule is not built yet: build the molecular model to draw it.` → `The molecule is not built yet. Build the molecular model to see it.`
- `No edit of the outline is held. Press Edit outline first.` → `The outline is not being edited. Press Edit outline first.`
- `Type a point` → `Enter a point`

## `gui/workbench/suites/meso/writes.py`

- `Show the volume first: its level is set while it is drawn.` → `Show the volume first. Its level can only be set while it is shown.`
- `Build the charge map first: it has no range to set.` → `Build the charge map first, because it has no range to set yet.`
- `This model deposits no charge to overlay.` → `This model has no deposited charge to overlay.`
- `The overlay is refused: {plain(str(error), context.look)}` → `The overlay cannot be drawn: {plain(str(error), context.look)}`
- `Outline takes no point: choose a vertex.` → `Outline has no points to place. Choose a vertex.`

## `gui/workbench/suites/molecular/form.py`

- `As in the settings ({offered.get(current, current)})` → `Same as in Settings ({offered.get(current, current)})`
- `{found.copies} copies: {change}, the net charge from {before} to {after}.` → `{found.copies} copies: {change}. Net charge from {before} to {after}.`
- `Add an edit first: a variant holds its edits.` → `Add an edit first, because a variant needs at least one.`
- `Full copy: holds every value itself` → `Full copy: contains every value itself`
- `Linked: follows its parent's values` → `Linked: follows the parent's values`
- `An edit acts on the residue in every chain and frame.` → `An edit applies to the residue in every chain and frame.`
- `Not saved yet: save them as a variant.` → `Not saved yet. Save the edits as a variant.`
- `Build the ensemble first: its residues are listed.` → `Build the ensemble first to list its residues.`
- `Type to find one, or pick one in the molecule or the titratable groups.` → `Search for one, or select it in the molecule or in the titratable groups.`
- `Blank: the entry as deposited.` → `Blank: entry as deposited.`
- `Use one where the deposited entry holds only part of the ring.` → `Needed when the deposited entry contains only part of the ring.`
- `OPM holds membrane proteins only. Its files put the membrane's centre at z = 0.` → `OPM contains only membrane proteins. In its files, the membrane is centred at z = 0.`
- `The registration residues' centre, or all C-alphas', sits at this height.` → `This is the height of the centre of the registration residues, or of all C-alpha atoms.`
- `First and last, as 164:186.` → `First and last residue, such as 164:186.`
- `Blank: the axis is estimated when the structure is saved.` → `Blank: estimated when the structure is saved.`
- `The file is read once a structure is named.` → `Choose a structure file to see its chains.`
- `A PQR file is read whole.` → `All chains of a PQR file are used.`
- `As GLU 57, 57 or A:57.` → `Enter a residue as GLU 57, 57 or A:57.`
- `Not built: {listed(missing, 'and')}. Build it in its tool.` → `Not built: {listed(missing, 'and')}. Build each one in its tool.`
- `Waiting for the queue: the build walks {n} stages` → `Queued: {n} stages to build`
- `A PQR file supplies the atoms and charges: nothing to prepare, align or protonate.` → `A PQR file supplies the atoms and charges, so there is nothing to prepare, align or protonate.`
- `PROPKA compares each group's pKa with it.` → `PROPKA compares the pKa of each group with this pH.`
- `C1 where the pore has no symmetry.` → `Use C1 for a pore without symmetry.`
- `A structure, or a PQR file, which gives the atoms with their charges and radii in place of a structure.` → `Choose a structure, or a PQR file, which already contains the charges and radii of the atoms.`
- `OPM holds one file for each entry.` → `OPM has only one file for each entry.`
- `Type a PDB ID first, such as 2WCD.` → `Enter a PDB ID first, such as 2WCD.`
- `The ensemble holds one frame.` → `The ensemble has only one frame.`
- `Name a structure file first.` → `Choose a structure file first.`
- `The chains are named in groups, as A+B: change the groups in Chains.` → `The chains are named in groups, as A+B. Change the groups in Chains.`

## `gui/workbench/suites/molecular/scenes.py`

- `The net charge does not vary with pH: the protonation titrated no group.` → `The net charge does not depend on the pH, because no group was titrated.`
- `The net charge does not vary with pH: the PQR file sets every charge.` → `The net charge does not depend on the pH, because the PQR file sets every charge.`
- `No structure yet: drop a file here, or choose it in Prepare structure.` → `No structure yet. Drop a file here, or choose it in Prepare structure.`

## `gui/workbench/suites/molecular/words.py`

- `Blank: the membrane's place in the OPM file is kept.` → `Blank: position in the OPM file.`
- `Kept from the OPM file: its membrane's centre is z = 0.` → `Kept from the OPM file, whose membrane is centred at z = 0.`
- `The structure has no residue {text}. Give one as GLU 57, 57 or A:57.` → `The structure has no residue {text}. Enter one as GLU 57, 57 or A:57.`
- `A PQR file holds one frame: there is no RMSD to show.` → `A PQR file has one frame, so there is no RMSD to show.`
- `No structure yet: choose its file in Prepare structure.` → `No structure yet. Choose its file in Prepare structure.`
- `This model reads a structure. Make a new model for a PQR file.` → `This model uses a structure. Create a new model for a PQR file.`

## `gui/workbench/suites/molecular/writes.py`

- `A molecular model names a structure file.` → `A molecular model needs a structure file.`
- `{file.name} does not read as a PQR file. It is not UTF-8 text.` → `{file.name} cannot be read as a PQR file. It is not UTF-8 text.`
- `Add an edit first: a variant holds its parent's values and its edits.` → `Add an edit first, because a variant needs at least one.`
- `Give the {EDIT_KINDS[kind].lower()}.` → `Enter the {EDIT_KINDS[kind].lower()}.`
- `The model holds no edit {int(what) + 1}.` → `The model has no edit {int(what) + 1}.`
- `Fetching by PDB ID is off. Switch on Fetch structures by PDB ID in Settings, Network.` → `Fetching by PDB ID is off. Turn on Fetch structures by PDB ID in Settings › Network.`

## `gui/workbench/suites/physics/form.py`

- `{CANNOT_RUN}, so no role is shown.` → `{CANNOT_RUN}, so no boundary role is shown.`
- `No mesh is stored for the shown study. Build it in Continuum › Mesh.` → `The shown study has no stored mesh. Build it in Continuum › Mesh.`
- `The parameter set does not read: {plain(str(error), self.look)}` → `The parameter set cannot be read: {plain(str(error), self.look)}`
- `Leaving the box saves the text. A text the reader refuses is not saved.` → `Saved when you leave the box. Text that is not a valid parameter set is not saved.`
- `The file is copied into the project's inputs and chosen.` → `Copies the file into the project's inputs and selects it.`
- `It runs {runs}. The equations show the model's terms.` → `It uses {runs}. The equations show the model's terms.`
- `The file of this model holds one.` → `The model's file has one.`
- `{name} takes no list of terms` → `{name} does not take a list of terms`
- `The correction is none: no part of it applies.` → `The correction is none, so no part of it applies.`
- `The study whose case gives the values around the model.` → `The study that gives the other values, such as the mesh and the bias.`
- `{name} reads none of these values. Choose another model {where}.` → `{name} uses none of these values. Choose another model {where}.`
- `Type a value.` → `Enter a value.`

## `gui/workbench/suites/physics/side.py`

- `The parameter set is not the project's own. Clone it to edit its text.` → `The project does not own this parameter set. Clone it to edit its text.`
- `{source.name} is not a parameter set. One is a .yaml file.` → `{source.name} is not a parameter set. Choose a .yaml file.`

## `gui/workbench/suites/physics/words.py`

- `{model.shown(MODEL)} reads no correction. Choose another model in Equations.` → `{model.shown(MODEL)} uses no correction. Choose another model in Equations.`
- `Sets a property that the equations read.` → `Sets a property that the equations use.`
- `The model does not build: {plain(str(error), look)}` → `The model cannot be built: {plain(str(error), look)}`
- `{CANNOT_RUN}. The fields are not shown. The equations use the switches of the model.` → `{CANNOT_RUN}, so the fields are not shown. The equations use the switches of the model.`

## `gui/workbench/suites/served.py`

- `Every value the model can expose is listed.` → `Every value that the model can expose is already listed.`
- `The model exposes no value.` → `The model exposes no values.`
- `{MODEL_BLOCKED}, so its list is not read.` → `{MODEL_BLOCKED}, so its list cannot be read.`
- `{self.source} gives {value_words(self.look, field.id, given)}.` → `Value in {self.source}: {value_words(self.look, field.id, given)}.`
- `The fork holds no own value yet. A value set here changes this model alone.` → `The fork has no values of its own yet. A value set here changes this model only.`
- `Own values: {listed(labels, 'and')}. The source gives every other value.` → `Own values: {listed(labels, 'and')}. All other values come from the source.`
- `{MODEL_BLOCKED}. Its file, {within}, does not read. Correct it in a text editor, outside the workbench, and its values can be set here.` → `{MODEL_BLOCKED}. Its file, {within}, cannot be read. Correct it in a text editor to set its values here.`
- `Type a value.` → `Enter a value.`

## `gui/workbench/suites/study/acts.py`

- `The sweep has no point left to stop.` → `The sweep has no points left to stop.`

## `gui/workbench/suites/study/form.py`

- `A second run or sweep point to compare the picked one with.` → `A second run or sweep point to compare with the picked one.`
- `Empty is a number without a unit.` → `Blank: no unit.`
- `A number, or an expression of other variables.` → `Enter a number, or an expression that uses other variables.`
- `A variable a value or a sweep can use.` → `Used by values and sweeps.`
- `The study defines no variable.` → `The study has no variables.`
- `The value becomes a row of Values.` → `Adds the value as a row of Values.`
- `No model exposes a value, and the study sets none.` → `The models expose no values, and the study sets none.`
- `The study sets no value. Its models' values show once it forms a case.` → `The study sets no values. The values of its models appear when the study is no longer blocked.`
- `Adds each default to the values the files set.` → `Adds the default values to those set in the files.`
- `The study names no {kind} model.` → `The study has no {kind} model.`
- `Type a name and a value first.` → `Enter a name and a value first.`

## `gui/workbench/suites/study/read.py`

- `The sweep cannot be planned. The note says why.` → `The sweep cannot be planned. See the note for the reason.`
- `The CSV of points is not read. {row} says why.` → `The CSV of points cannot be read. See {row} for the reason.`
- `The row of its axis` → `the row of its axis`
- `The note` → `the note`
- `The sweep's file does not load. The note says why.` → `The sweep's file cannot be loaded. See the note for the reason.`

## `gui/workbench/suites/study/shown.py`

- `Nothing differs between the two runs.` → `The two runs do not differ.`
- `No switch is set away from the validated default.` → `Every switch has its validated default.`
- `The run's manifest does not read.` → `The run's manifest cannot be read.`
- `The run reported no rung yet.` → `The run has not reported a rung yet.`
- `Rectification pairs {len(plan.pairs)} points by their resolved bias.` → `Rectification compares points in pairs of opposite bias. Pairs: {len(plan.pairs)}.`
- `nothing, as the store holds each stage` → `nothing, because all stages are stored`

## `gui/workbench/suites/study/sweep_form.py`

- `The first row names what each column sets, such as boundary_conditions.bias_V, and each later row is a point.` → `The first row names what each column sets, such as boundary_conditions.bias_V. Each later row is one point.`
- `On, the sweep reads the file each time it is planned. Off, its rows are copied into the sweep.` → `On: the file is read each time the sweep is planned. Off: its rows are copied into the sweep.`
- `The CSV is not read, so it has no points to copy.` → `The CSV cannot be read, so it has no points to copy.`
- `The same seed draws the same points again.` → `The same seed gives the same points again.`
- `The script runs every point of the sweep outside the workbench, wave by wave, and Runs lists them.` → `Runs every point of the sweep outside the workbench, wave by wave. Runs lists the points.`
- `Read the script, then run bash {files[0].name} there. The script holds this computer's paths, so write it on the computer that runs it.` → `Check the script, then run bash {files[0].name} there. It contains this computer's paths, so write it on the computer that runs it.`
- `A new axis starts at the study's value. Type more in its row.` → `A new axis starts at the study's value. Add more values in its row.`
- `A new axis starts around the study's value. Set its ends in its row.` → `A new axis starts around the study's value. Set its limits in its row.`

## `gui/workbench/suites/study/sweeps.py`

- `The sweep links no CSV.` → `The sweep has no linked CSV.`
- `The column {naming[0]} chooses a model, which a linked CSV cannot. Turn Keep the file linked off, and choose the CSV again.` → `The column {naming[0]} chooses a model, which a linked CSV cannot do. Turn off Keep the file linked and choose the CSV again.`
- `A CSV's points make a stepped list. Choose that first.` → `Points from a CSV need a stepped list. Choose Stepped list first.`
- `The axis holds no value {text_of(value)}.` → `The axis has no value {text_of(value)}.`
- `An axis takes one value or more, separated by commas.` → `An axis needs one or more values, separated by commas.`
- `The row's values are made, not typed. Set it to Typed first.` → `The values of this row are generated. Set the row to Typed to enter them.`
- `A sample draws numbers between two ends. {offered_paths[path]} takes other values.` → `A sample draws numbers between a minimum and a maximum. {offered_paths[path]} takes other values.`
- `{offered_paths[path]} has an axis already.` → `{offered_paths[path]} already has an axis.`

## `gui/workbench/suites/study/words.py`

- `The solve recorded no Newton history.` → `The solve has no Newton history.`
- `Set by the study in place of the {value.kind} model's. {_limit_line(look, value)}` → `Set by the study instead of the {value.kind} model. {_limit_line(look, value)}`
- `The run wrote no record. The log says why.` → `The run wrote no record. See the log for the reason.`
- `not known, as no run built these stages together` → `unknown, because no run built these stages together`
- `Each study with no run yet is blocked, waiting or running.` → `Every study without a run is blocked, queued or running.`
- `This project holds no study yet.` → `This project has no study yet.`
- `The axis does not take {text_at(look, path, value)}. {words}` → `The axis cannot use {text_at(look, path, value)}. {words}`
- `Type a whole number{floor}.` → `Enter a whole number{floor}.`
- `Type a finite number.` → `Enter a finite number.`
- `Type a number.` → `Enter a number.`
- `Cap on the wall distance` → `Limit of the wall distance`
- `A point waits for the wave before it, whose solution it starts from.` → `After the first wave, each point starts from the solution of a point in the previous wave, so that wave must finish first.`
- `What it builds and how long it takes are not known yet.` → `Working out what the sweep builds and how long it takes…`
- `The points are being checked.` → `Checking the points…`
- `What each point builds is being worked out.` → `Working out what each point builds…`
- `The points are being checked. What each builds is not known yet.` → `Checking the points…`
- `The points are the linked CSV's. Copy them into the sweep to add an axis.` → `The points come from the linked CSV. Copy them into the sweep to add an axis.`
- `The sweep's file does not load. Correct it in the file.` → `The sweep's file cannot be loaded. Correct it in the file.`
- `Each point takes a value of each row's range, drawn at random from the seed. The sweep runs the study once a point, each point of the sample from scratch.` → `Runs the study once for each point, from scratch. Each point uses random values from the range of each row, set by the seed.`
- `Point k takes each row's k-th value. A row of one value keeps it. The sweep runs the study once a point.` → `Runs the study once for each point. Point k uses the k-th value of each row. A row with one value uses it for every point.`
- `Each combination of the rows' values is a point. The sweep runs the study once a point, first at each axis's origin.` → `Runs the study once for each combination of the rows' values, starting at the origin of each axis.`
- `The sweep's file writes its axes in another form. Edit them in the file.` → `The axes in the sweep's file have a form that cannot be shown here. Edit them in the file.`
- `A number that only one of the two runs records is not compared.` → `Only numbers that both runs recorded are compared.`
- `The run has written no manifest.` → `The run has no manifest.`
- `No point is left to run.` → `No points left to run.`
- `No point failed.` → `No points failed.`

## `gui/workbench/suites/study/writes.py`

- `Runs holds no record of {text_of(value)}.` → `Runs has no record of {text_of(value)}.`
- `The units library does not know {text}. Write a unit such as nm, mV or angstrom, or leave it empty for a number without a unit.` → `The unit {text} is not known. Enter a unit such as nm, mV or angstrom, or leave it blank for a number without a unit.`
- `Type the variable's name and its value first.` → `Enter the variable's name and its value first.`
- `The study names no {what} model.` → `The study has no {what} model.`
- `The run picked has ended. Pick a run that runs.` → `The picked run has ended. Pick a run that is still running.`
