# Report-out, stage 2 — ruling 8: six small repairs to the static figures

**Status:** rulings of the parent session of 23 December 2026, on the second check of the static
figures ([check.md](check.md), *Stage 2: the second check of the static figures*). The author
confirmed them on 23 December 2026, with ruling 6: asked whether the static figures are accepted
subject to the repairs, the answer was "Accept with repairs". Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

The static figures are checked: the repairs of ruling 6 hold. These six points are drawing
repairs and one of provenance. None changes a number, a caption or an entry of `figures.md`. The
builder makes them in one pass on `claude/report-out-figures`, together with any remark of the
author on the static figures, and reports each in `build.md`.

1. **S2-2.** The points below a conductance ratio of about 1 are drawn so that single markers can
   still be told apart, at 0.3 M as well as at 1 M: thinner strokes, or filled markers with a
   white edge there. The ringed points stay as they are. If some still coincide, `build.md` says
   at which concentrations.
2. **S5b-1 and S3-2.** A series that would hide another is told apart by a means that cannot be
   read as an uncertainty band: a narrower solid line, a dash pattern or a marker of another
   shape. No broad translucent line stands on a figure that plots uncertainties.
3. **S1-2.** The unit per nm stands on the two slopes alone, and the rows in per cent are set
   apart from them.
4. **S2b-1.** The numbers of the three panels take one size.
5. **S5c-2.** The mask behind a label takes the colour of the ground it lies on, and the two
   brackets are set apart far enough to be seen as two. **S5c-1.** The check's diamond no longer
   hides the bar and whiskers of the working mesh, and the legend's diamond stands clear of the
   edge.
6. **Provenance.** The factor 1.5 of S5b-1, the band of 0.1 kT of S3-1 and the floor of 0.50 of
   S2-1 and S2b-1 are read from the spikes' briefs, or tested against them by the extraction
   script as S5a-1's and S1-1's bounds are, and the manifest names the briefs.

The checker of the static figures reads the result once more, with the author's remarks.
