# Report-out, stage 2 — ruling 11: the storyboard's first part after its third check

**Status:** rulings of the parent session of 23 December 2026, on the third check of the
storyboard's first part at `29eb1e0` ([check.md](check.md), *Stage 2: the third check of the
storyboard*), with two answers of the author of the same day. They apply the brief and rulings 5,
7, 9 and 10. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## The author's two answers

The check found that a sentence of the parent session overstates the case for W2: "W2 is the
better model on every measure but one", in Spike 2b's `check.md` and from there in `report.md`.
The author was shown the two models' scores side by side and answered twice.

- **"Stands (Recommended)".** The ruling "W2, tolerant threshold" stands.
- **"Correct both (Recommended)".** The sentence is corrected in Spike 2b's `check.md`, which
  the commit of this ruling does by a dated correction, and in `report.md`, which the writer
  does.

## For the writer

### The report's one sentence

In *What it means for the replan* of Spike 2b's section, the item **Why W2, though it fails where
W1 passes** loses "on every measure but one". It says instead what holds, with each value from
Spike 2b's report at `271764f` and a row in `sources.md`:

- W2 is the better model for the conductance. It ranks the conductance over its bulk value
  better for all pores together, in the median group and in the lowest scored group, and it
  predicts the conductance where W1 does not.
- W1 leads elsewhere. It keeps every best design at the hard threshold, where W2 has its one
  failed mark. It ranks the cation's share better by 0.001 to 0.004, with both models far above
  the limits. It costs 0.74 ms against 0.80 ms, for a limit of 50 ms.
- The two rank the water flow alike.

The rest of the item stays. The report's status line records that this one sentence was
corrected after the approval at `ed83736`, under this ruling and by the author's word. The
report stays under its ceiling of 17,000 words. Nothing else in `report.md` changes.

### What must be repaired in the storyboard

The numbers are those of `check.md`.

1. **2-03** explains the bulk value as Spike 2's brief defines it: the same pore, with both its
   mouths, filled with a solution that conducts as its ions do at infinite dilution. The slide
   or its notes say so in plain words, and "filled with bulk solution alone" goes.
2. **2b-11** states the facts that carry the choice, and leaves the judgement to the author's
   ruling. It says what W2 does better, which is to rank the conductance over its bulk value in
   all three scores and to predict its value, and what W1 does better, which is to keep every
   best design at a hard threshold. "A reading in the check" and "all measures but one" go. The
   notes may give W1's other two leads.
3. **D2b-07** says where the limit mark of the first row stands at the second setting: after the
   eighteenth of the twenty dots.
4. **K5: the four terms that must be looked up.**
   - Spike 5a's card on 0-03 says laws of what, and which energy. An example, which the writer
     may better: "5a one free energy behind v1's corrections".
   - The ruling quoted on 2b-07 keeps its words. The phrase that introduces it says what it
     decided: the filter test keeps Spike 2's threshold at the median, so that the looser
     threshold stands outside the verdict.
   - The two phrases of 2b-11 go with repair 2.

### What should be repaired

- Findings 4 to 9 of `check.md`, each as it stands there.
- The three K6 points of `check.md`.
- The example of D2-04 shows its count as a sum, such as one best and one near-best over two
  best, so that a lost best pore beside "2 over 2" does not look like a mistake.

### From the reader, for the writer's judgement

These are not orders, and the next check does not ask for them.

- 2-05's title speaks of the conductance and its words of two other quantities; the number that
  proves the title stands in the figure alone.
- "The plan drops the sieve; Spike 2b supersedes that" on 2-09 left the reader unsure what holds
  now.
- 2b-03 does not say on the slide that W1 is the chain of 2-08.
- 2b-10 does not give the size of the tolerant threshold, 0.8 of the median.
- "Without a hard conductance threshold" in 2b-11's title sounds like no threshold; the ruling
  means a lower one.
- On 2b-02 the title speaks of salt counted as conduction and the words of currents that fail
  to cancel.

### The next check

The writer makes these repairs before it goes on with the other parts, and hands the first part
back in one message, so that the builder can finish the part that the author sees first. The
source checker then reads the changed sentences alone, and a new reader takes K5 on the first
part once more, because the words of 2b-11 change.

## For the builder

Thirteen entries have no finding in this check that bears on what is built. The builder builds
them from `deck.md` at `29eb1e0` on `claude/report-out`, with the conventions of that commit.

- **Built before, now brought to the new text:** 0-01, 2-01, 2-02, 2-06, 2-08, 2-09 and 2b-05.
  The words of 2-08 will gain a mention of rank agreement.
- **New:** 0-02, 2b-01, 2b-02, 2b-03, 2b-04 and 2b-10.

Their words may still change in small ways, and then only by a later commit that the parent
session names. The other ten slides of the first part are not built yet: 0-03, 2-03, 2-04, 2-05,
2-07, 2b-06, 2b-07, 2b-08, 2b-09 and 2b-11.

## What this ruling does not change

No registered verdict, no number and no ruling of the author. `figures.md` stays as it is, and
`report.md` changes in the one sentence named above.
