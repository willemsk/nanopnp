# Report-out of the future-directions spikes — the sources of its numbers

**Status:** stage 1 of the report-out, written on 23 December 2026 with the first report under
the [brief](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/report-out/brief.md) and its ruling 1. It traces every number of the report to a committed file,
lists what the report leaves out under mark R3, and records where sources disagree. The rows of
Spike 2b's *Why W2* follow the corrections of rulings 11 and 13, and the rows that name ruling 12
its three corrections. Spike 4's rows were written on 25 December 2026 under ruling 15, at `aa7bff5`
on `claude/festive-allen-gqh2w1`. Planning only, not normative requirements: `SPECIFICATION.md`
always governs. The first report was removed on 26 December 2026, when the author approved the
report and the deck that replaced it, and stands last at `98ec6da03`. *The report* means that one
here. [paper/sources.md](paper/sources.md) builds on this list.

## How to read the tables

- **One table for each part of the report,** in the report's order. A row holds the numbers that one
  place of one source gives, in the order in which the part first uses them.
- **The file.** A path is relative to `docs/plans/sessions/future-directions/` unless it starts with
  `docs/`. Each table's lead names the spike's folder, and a row then gives the file inside it.
- **The commit.** A spike's `report.md` and its `results/` are read on the spike's branch at the
  commit of the brief's table of sources. Its `brief.md`, `check.md` and rulings are read on this
  branch at `7c190b1`, the revision the writer started from, and so are the overview and the two
  notes. For Spike 2b, `check.md`, the overview's row and the report-out's `ruling-1.md` are read on
  `claude/festive-allen-gqh2w1` at `3c4d132`, by `git show`, and nothing is merged. Spike 4's
  `check.md` is read the same way at `5c3efe9`. The review notes are read on `main` at `854cc02`.
- **The place** is a heading and line numbers of the file at that commit (`l.` for one line, `ll.`
  for a range).
- **Derived** marks a number that the writer computed as a sum, a difference or a ratio of two
  traced numbers, with its arithmetic. The report holds none.
- **Withdrawn** marks a first number that a later section or the check corrects. The report gives it
  only beside its correction.

**What is not a number here,** under rule 5 of the brief: a date; a commit; the number of a spike, a
part, a wave, a phase, a step, a rung, a level, a ruling or a pull request; the dimension in "1D",
"2D" and "3D"; the "1:1" of a salt; a model's name ("Opus 5.6", "Madrid-2019"); a clause identifier
(`FR-47`); a figure's identifier (`S5a-1`); the label of a mark, a case, a model or a route (S1, K1,
A₂, O1); and the position of an entry in a numbered list, with the cross-references to it in the
last column of the front table.

## The front part, *In brief*

The spikes' folders are named in each row.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| V3; W1 and W2 with what each does; 0.50, M1's floor, in every scored cell; admission and M4's fourth objective; "outside the ranges"; the nominal errors, 1 % and 0.005, and the measured ones | The definitions | `spikes/spike-2b-mouth-terms/brief.md`; `check.md` of that folder | `7c190b1`; `3c4d132` | Brief: *What Spike 2 left*, ll. 42–54; *The models*, ll. 77–98; *The reference error*, ll. 169–170; *The filter's objectives*, ll. 204–206; marks, l. 218; *Outside the ranges*, ll. 283–286. Check: verdict, ll. 13–15 | V3 is Spike 2's best variant, and W1 and W2 replace its mouth term. "Several times smaller" is the check's |
| The rulings' words and dates | Table, the column *The author's ruling*; *The author's rulings* | `spikes/spike-5b-coupled-flux/ruling-1.md`; `check.md` of the folders of Spikes 5b, 5c and 1; `spikes/spike-2b-mouth-terms/check.md` and `brief.md`; `spikes/spike-4-md-calibration/brief.md` and `ruling-4.md` | `7c190b1`; Spike 2b's check at `3c4d132` | Ruling 1, status, l. 3, and l. 31; 5b, ll. 117–120; 5c, ll. 69–73; Spike 1, ll. 139–141; Spike 2b's check, ll. 201–215, and its brief, ll. 5–6; Spike 4's brief, ll. 3–4, and its ruling 4, ll. 3–4 and ll. 10–16 | By ruling 3 of the report-out the column holds the rulings that bear on a verdict, and the sub-part holds every ruling |
| "one or two levels finer" | Table, 5a | `00-overview.md`; `spikes/spike-5a-consistent-pair/check.md` | `7c190b1` | Overview, *Spike outcomes*, l. 113; check, caveat 1, l. 45 | — |
| 3 times v1's | Table, 5a | `spikes/spike-5a-consistent-pair/brief.md` | `7c190b1` | Marks, S3, l. 109 | — |
| "one under-resolved configuration" | Table, 5b | `00-overview.md`; `spikes/spike-5b-coupled-flux/check.md` | `7c190b1` | Overview, l. 115; check, caveat 1, ll. 47–50 | — |
| The streamline term as the rescue to rely on; one registered configuration and two exploratory | Table, 5b | `spikes/spike-5b-coupled-flux/check.md`; `report.md` of that folder | `7c190b1`; `08427d0` | Check, caveat 1, ll. 47–55; report, *T2 is one configuration*, ll. 514–521 | It repeats sentences of the spike's section |
| An exact wall distance that the program does not have | Table, 5b | `spikes/spike-5b-coupled-flux/report.md` | `08427d0` | *What the spike does not show*, ll. 459–461 | It repeats a sentence of the spike's section |
| 1.4 % | Table, 5c Part II | `spikes/spike-5c-species-buffer-cost/report.md`; `00-overview.md` | `542fe70`; `7c190b1` | Report, opening, ll. 15–17; overview, l. 118 | The check limits it to the case run: `check.md`, caveat 2, ll. 105–108 |
| About a quarter of a step; about half | Table, 5c Part I | `spikes/spike-5c-species-buffer-cost/report.md` | `542fe70` | *For step 1 of Phase A*, ll. 406–408 | — |
| "about three times" | Table, 5c Part III | `spikes/spike-5c-species-buffer-cost/check.md` | `7c190b1` | Caveat 1, ll. 101–104 | — |
| 2.70 | Table, 5c Part III | `spikes/spike-5c-species-buffer-cost/report.md` | `542fe70` | *The marks*, l. 41; Part III's table, ll. 188–189 | — |
| 2.83; 3.04; the bound of 3 | Table, 5c Part III | `spikes/spike-5c-species-buffer-cost/check.md`; `brief.md` of the same folder | `7c190b1` | Check, ll. 89–90 and caveat 1, ll. 101–102; brief, mark Y2, l. 186 | 2.70 is the session's median, and 2.83 and 3.04 are the checker's |
| 0.2; 0.3 | Table, 3, verdict and caveat | `00-overview.md` | `7c190b1` | *Spike outcomes*, l. 114 | — |
| The flow's part widely; the charge's part for weakly charged analytes at low bias; 0.2; the simpler route; blocked-pore tables | Table, 3, the plan | `spikes/spike-3-open-pore-route/check.md`; `report.md` and `brief.md` of that folder | `7c190b1`; the report at `87110b6` | Check, *What the result means, with the caveats*, ll. 85–91; report, l. 401; brief, ll. 166–167 | It stands in place of the brief's registered consequence, "small analytes alone", which the spike's report and the check qualify |
| The wall's charge not varied; pH | Table, 3, the caveat; *What no spike tested* | `spikes/spike-3-open-pore-route/report.md` | `87110b6` | *What the result means*, l. 390 | — |
| None to 0.1; undecided at 0.1 and failing at 0.2 | Table, 3, the caveat | `spikes/spike-3-open-pore-route/report.md` | `87110b6` | *In brief*, table, ll. 11–16; *L3 and the current*, ll. 174–175 and ll. 179–180 | — |
| A series for each ion that lacks the double layer's conduction near the mouths | Table, 2, the caveat | `00-overview.md`; `spikes/spike-2-1d-rom/check.md` | `7c190b1` | Overview, *Spike outcomes*, l. 117; check, *The spike's own answer*, ll. 127–130 | The one wording used for this failure in the report's three places |
| 1 nm | Table, 2, verdict | `spikes/spike-2-1d-rom/report.md` | `9e12d25` | *In brief*, l. 9 | — |
| 1 nm | Table, 2b, verdict | `spikes/spike-2b-mouth-terms/report.md` | `271764f` | *In brief*, table, ll. 9–12; the sentence beside the classes, ll. 370–372 | The wording is fixed by `report-out/ruling-1.md` at `3c4d132` |
| 0.6 M | Table, 2b, caveat | `spikes/spike-2b-mouth-terms/check.md` | `3c4d132` | *The author's ruling*, ll. 213–215 | — |
| Neither term has earned an unqualified pass | Table, 2b, caveat | `spikes/spike-2b-mouth-terms/check.md` | `3c4d132` | *The parent session's reading*, l. 151 | — |
| W1's conductance is not a prediction; W2's is more than 20 % off for 9 % of the whole set | Table, 2b, caveat | `spikes/spike-2b-mouth-terms/check.md`; `report.md` of that folder | `3c4d132`; `271764f` | Check, *What a plan should carry*, l. 136; report, *The errors in value*, ll. 153–154 | — |
| 50 and 500 hours of a T4; the state point; the friction share | The definitions | `spikes/spike-4-md-calibration/brief.md` | `7c190b1` | *The cost model*, ll. 249–252; *The measures*, ll. 162–168; the friction in Spike 5b's law, ll. 164–166 | A state point holds `D`, the conductivity, the transport number and the permittivity |
| Four statements, each word for word; 1 and 0.1 mol/kg | Table, 4, verdict; the section's verdict | `report-out/ruling-15.md` | `aa7bff5` | *The registered words*, ll. 32–41 | The spike's report at `9d404b2`, ll. 13–31; the check, ll. 8–14 |
| Bulk boxes under a supervisor; v1's fits stay the reference | Table, 4, the plan | `spikes/spike-4-md-calibration/check.md` | `5c3efe9` | *What a plan should carry*, ll. 158–164 | — |
| Blocks of 2 ns; about 0.8 nm | Table, 4, the caveat | `spikes/spike-4-md-calibration/check.md` | `5c3efe9` | Verdict, ll. 12–14; findings 1 and 2, ll. 54–58 and 69–74 | The two narrow classes that ruling 15 names. The 2 ns are the registered blocks |
| "one pore" | Table, 1 | `00-overview.md` | `7c190b1` | *Spike outcomes*, l. 116 | — |
| 0.67 of a solve | Table, 1, the plan | `spikes/spike-1-adjoint/check.md` | `7c190b1` | Caveat 3, ll. 84–87; *The spike's own answer*, ll. 132–133 | Against an undamped solve; good to about a tenth |
| −2.5 × 10⁻⁹ | Decision 1 | `spikes/spike-5c-species-buffer-cost/report.md` | `542fe70` | Opening, ll. 10–12; *Where Q3 fails*, l. 128 | The check gives −2.498 × 10⁻⁹: `check.md`, l. 19 |
| The fifth mesh level; 2.63 | Decision 2 | `spikes/spike-5a-consistent-pair/check.md` | `7c190b1` | Caveat 1, ll. 41–45 | The spike's report repeats it: `report.md` at `b7869d9`, l. 365 |
| A blend, a rounded rim or a mesh refined at the rims; the other two untested | Decision 2 | `spikes/spike-5a-consistent-pair/report.md` | `b7869d9` | *For the plan*, ll. 285–287; *After the independent check*, ll. 404–405 | The report measured the blend alone and did not try a rounded rim |
| 16 and 19 % | Decision 3 | `spikes/spike-5c-species-buffer-cost/report.md` | `542fe70` | Opening, ll. 15–17 | — |
| The corrections' driver; the mean of the two ions' concentrations | Decision 4 | `spikes/spike-5c-species-buffer-cost/brief.md` | `7c190b1` | Part I, ll. 46–49 | "Not a point of cost": the report at `542fe70`, l. 409 |
| 0.2 with −8 e; 1 kT; +70 mV | Decision 5 | `spikes/spike-3-open-pore-route/report.md` | `87110b6` | *What the result means*, ll. 377–378 | By extrapolation, as the report says |
| 0.17 % | Decision 6 | `spikes/spike-1-adjoint/report.md` | `3dbeea8` | *The deposit is carried*, ll. 127–128; *What feasible does not establish*, l. 482 | — |
| The step between meshes; a smoothing metric or a rounded rim | Decision 6 | `spikes/spike-1-adjoint/report.md` | `3dbeea8` | *For Wave 2b*, points 2 and 4, ll. 401–405; *The sensitivity along the wall*, l. 251 | — |
| 4 to 12 %; one charged cylinder; ClyA unmeasured; less than 1 %; about 0.01 | Decision 7 | `spikes/spike-5a-consistent-pair/report.md` | `b7869d9` | *The shift from v1*, ll. 120–122; *K4*, ll. 155–160; *For the decision log's row*, ll. 298–303 | — |
| 3 times v1's step, withdrawn; 1.25 times | Decision 8 | `spikes/spike-5c-species-buffer-cost/report.md` | `542fe70` | *Part III: Y2 holds with a thin margin*, ll. 551–553 | Withdraws *For Rung 5*, l. 440. The 1.25 is of B's step; B is v1 with its dielectric gradient forces switched on, "v1 with its pair" in `spikes/spike-5a-consistent-pair/brief.md`, l. 31: `brief.md` of that folder at `7c190b1`, ll. 14 and 169 |
| Coarser walls | Decision 9 | `spikes/spike-5b-coupled-flux/ruling-1.md` | `7c190b1` | *A finding beside the spike*, ll. 59–61 | The ruling calls it "a question for v1's numerics, not for this spike" |
| The source of a viscosity and the friction's size | Decision 10 | `spikes/spike-4-md-calibration/check.md` | `5c3efe9` | *What a plan should carry*, ll. 168–170 | — |
| A simulated wall's charges beside scaled ions; a wall closer to a protein | Decision 11 | `spikes/spike-4-md-calibration/check.md` | `5c3efe9` | *What a plan should carry*, ll. 165–167 | "A plan for Mode B should test the wall's charges" |
| Entries 1 to 5; entry 6; entry 11; entries 7 to 10 | Decisions, the lead | The files of the eleven entries' rows | — | — | The list's own numbers. That no one is named for entries 7 to 10 is a stated absence: the places of their rows name no one who decides, and the report-out's check at `d266786` found no source that does for the first of them |
| 2 to 4 times; about 6 times; 0.8 of the median, tested once; 240 compute units | *The author's rulings* | `spikes/spike-5b-coupled-flux/check.md`; `spikes/spike-5b-coupled-flux/ruling-1.md`; `spikes/spike-5c-species-buffer-cost/check.md`; `spikes/spike-1-adjoint/check.md`; `spikes/spike-2b-mouth-terms/check.md`; `spikes/spike-4-md-calibration/ruling-4.md` | `7c190b1`; Spike 2b's at `3c4d132` | 5b, ll. 117–120, and ruling 1, ll. 29–33; 5c, ll. 69–73; Spike 1, ll. 139–141; Spike 2b, ll. 211–215; Spike 4's brief, ll. 3–4, and its ruling 4, ll. 10–16 | What each ruling settles, in the source's words |
| Not to be multiplied; 1.2 to 1.4 times the consistent model's step | *The author's rulings*, the last paragraph | `spikes/spike-5b-coupled-flux/report.md` | `08427d0` | *The cost of a step is a range*, ll. 552–557 | S's step over C⁺'s, and over v1's. C⁺ is the consistent model's clean build. The consistent model's own cost against v1: `spikes/spike-5c-species-buffer-cost/check.md`, ll. 101–104 |
| Spike 4 tested Spike 5b's friction | *What no spike tested* | `spikes/spike-4-md-calibration/check.md` | `5c3efe9` | Finding 8, ll. 101–105; *What a plan should carry*, ll. 169–170 | — |
| 2 M | *What no spike tested* | `spikes/spike-4-md-calibration/brief.md` | `7c190b1` | *What the pilot leaves out*, l. 359 | — |

## Spike 5a

The folder is `spikes/spike-5a-consistent-pair/`. `report.md` is at `b7869d9`; `brief.md` and
`check.md` are at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| Three changes | What was done | `brief.md` | `7c190b1` | *The models compared*, ll. 33–41 | — |
| 2 nm; 6 nm; −0.05 C/m²; 0.1 and 1 M | What was done | `brief.md` | `7c190b1` | Table of cases, l. 72 | — |
| 0.01; a tenth | What was done, S1 and S2 | `brief.md` | `7c190b1` | Marks, ll. 107–108 | — |
| 3 times | What was done, S3; caption S5a-1; caveat 1 | `brief.md` | `7c190b1` | Marks, l. 109 | — |
| Two guards | What was done | `brief.md` | `7c190b1` | Marks, ll. 110–111 | — |
| 1.5 times | What was done, N1 | `brief.md` | `7c190b1` | Marks, l. 112 | — |
| 0.32; 0.022; 0.005 and 0.007 | The result | `report.md` | `b7869d9` | *C's potentials are constant at rest*, ll. 66–67 | The check qualifies what S1 tests: caveat 4 |
| 1.79; four mesh levels | The result | `report.md` | `b7869d9` | *The marks*, l. 25 and ll. 36–37 | — |
| 45; 42 | The result | `report.md` | `b7869d9` | *The marks*, l. 29 | — |
| 0.8 % | The result | `report.md` | `b7869d9` | *The shift from v1*, l. 118 | — |
| About 0.01 | The result | `report.md` | `b7869d9` | *The shift from v1*, ll. 121–122 | — |
| 4 to 6 %; 12 % | The result | `report.md` | `b7869d9` | *The shift from v1*, l. 120 | — |
| The norm falls and the ratio rises; 1.79; 2.63; the fifth level | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 40–44 | — |
| The report's statement on the rims; "leaves the conduction alone" | Caveats 2 and 3 | `check.md` | `7c190b1` | Caveat 2, ll. 51–52; caveat 3, ll. 54–56 | — |
| Two candidates, the first alone measured; the blend, or a rounded rim, to weigh first | What it means | `report.md` | `b7869d9` | *For the plan*, ll. 285–287; *After the independent check*, ll. 404–405 | — |
| 24 % | The result; caveat 3 | `report.md` | `b7869d9` | *The salt flux between unequal reservoirs*, ll. 135–136 | Qualified by the check, caveat 3. At zero applied bias; the same loss at the reversal bias is 21.9 %: `spikes/spike-5b-coupled-flux/report.md` at `08427d0`, l. 120 |
| The fifth level | Caption S5a-1; caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 41–43 | "After the verdict, outside every mark": `results/after-check.csv` at `b7869d9`, column `measured` |
| The ceiling of 0.01 | Caption S5a-2 | `brief.md` | `7c190b1` | Marks, l. 107 | — |
| Four caveats | The check | `check.md` | `7c190b1` | *The caveats*, ll. 39–60 | — |
| 77 comparisons | The check | `check.md` | `7c190b1` | *What was checked*, ll. 23–25 | — |
| 2.63; "one or two levels finer" | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 41–45 | — |
| 99.7 %; 0.05 nm | Caveat 2 | `check.md` | `7c190b1` | Caveat 2, ll. 46–49 | The finest wall size run is 0.0125 nm, the fifth level's |
| K2's blend removes it | Caveat 2 | `check.md` | `7c190b1` | Caveat 2, l. 51 | It supports decision 2 of the front part |
| 4.4 % | Caveat 3 | `check.md` | `7c190b1` | Caveat 3, ll. 54–56 | The report's *After the independent check*, point 3, l. 412, agrees |
| 20 to 30 % | Caveat 4 | `check.md` | `7c190b1` | Caveat 4, ll. 57–60 | Disagrees with the next row |
| 22 to 30 % | Caveat 4 | `report.md` | `b7869d9` | *After the independent check*, point 4, ll. 417–418 | Disagrees with the row above; the overview quotes neither |
| 12 to 19 %; 5 to 6 times | The check | `check.md` | `7c190b1` | *The spike's own answer*, ll. 71–74 | The report: *After the independent check*, point 2, ll. 402–404 |
| One radius; one wall charge; one salt at two concentrations; 150 mV | Limits | `report.md`; `brief.md` | `b7869d9`; `7c190b1` | *What the spike does not show*, l. 307; brief, *The cases, the meshes and the measures*, ll. 72–73 | The spike's report says "two salts": it is NaCl at 0.1 and at 1 M. Corrected in the report under ruling 12 |
| One point | Limits | `report.md` | `b7869d9` | *What the spike does not show*, ll. 309–310 | — |
| 8 × 10⁻⁴; +50 mV | What it means | `report.md` | `b7869d9` | *For step 3 of Phase A*, ll. 280–282 | The mark's own value is 8.2 × 10⁻⁴: *The marks*, l. 27 |
| 4 to 12 % | What it means | `report.md` | `b7869d9` | *For the decision log's row*, ll. 297–299 | — |

## Spike 5b

The folder is `spikes/spike-5b-coupled-flux/`. `report.md` is at `08427d0`; `brief.md`, `check.md`
and `ruling-1.md` are at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| Three models; three modes | What was done | `brief.md` | `7c190b1` | *The models and the stabilised modes*, ll. 75–81 and ll. 93–97 | — |
| 2 nm; 13 nm; 0.5 M | What was done | `brief.md` | `7c190b1` | Table of cases, l. 133 | — |
| 1.5 times C⁺'s | What was done, N1 | `brief.md` | `7c190b1` | Marks, l. 174 | — |
| 1.5 times v1's | What was done, T1 | `brief.md` | `7c190b1` | Marks, l. 175 | — |
| 1.5 times; 1.2 times | What was done, T2 | `brief.md` | `7c190b1` | Marks, l. 176 | — |
| 2.5 times; 3 times | What was done, T4 | `brief.md` | `7c190b1` | Marks, l. 177 | — |
| 45; 42 | The result | `report.md` | `08427d0` | *The marks*, l. 34; ll. 77–78 | — |
| 7 × 10⁻⁵ | The result | `report.md` | `08427d0` | *The marks*, l. 31 | — |
| 1 × 10⁻⁴ | The result | `report.md` | `08427d0` | *The marks*, l. 33 | — |
| 21.9 % | The result | `report.md` | `08427d0` | *The registered expectations*, l. 61; K3's table, l. 120 | The same row gives 24.04 % at zero applied bias, which is Spike 5a's 24 % |
| 0.8 nm; 1.355 ± 0.091 | The result | `report.md` | `08427d0` | *The marks*, l. 36 | The check recomputes it: `check.md`, ll. 34–36 |
| 1.0 nm; −0.12 C/m² | The result; caption A5b-1 | `report.md` | `08427d0` | *The stabilised modes*, ll. 154–155 | — |
| 121; 86; 122; 92 | The result | `report.md` | `08427d0` | *The rescue (T2)*, ll. 159–161 | — |
| 0.1 M; +50 mV; 6.4 % | The result | `report.md` | `08427d0` | *The shift from v1*, l. 89 and ll. 100–102 | "A property of the stand-in friction": `check.md`, ll. 83–85 |
| R1, R2, R3, N1, T1, T2 and T4 hold | The result | `report.md` | `08427d0` | Opening, ll. 3–7 | — |
| Three configurations; "the other two"; two further configurations | Caption S5b-2; caveat 1 | `report.md` | `08427d0` | *T2 is one configuration*, ll. 514–521 | Run after the check |
| Five caveats | The check | `check.md` | `7c190b1` | *The caveats*, ll. 45–71 | — |
| 67; 41; 1.63; 1.41; C⁺ takes 67 too | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 48–50 | The report confirms: ll. 527–529 |
| T2's bound of 1.5 | Caveat 1 | `brief.md` | `7c190b1` | Marks, T2, l. 176 | — |
| 1.2 nm | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 52–53 | — |
| −0.16 C/m²; "for v1 as for S" | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, l. 51 and ll. 54–55 | The report's table: ll. 514–521 |
| Both further configurations | Caveat 1 | `check.md` | `7c190b1` | *The spike's own answer*, ll. 101–102 | — |
| 1.2 to 1.4 | Caveat 2 | `report.md` | `08427d0` | *The cost of a step is a range*, ll. 552–554 | Timed again alone on the machine: `check.md`, ll. 105–106. Corrects 1.66 and 1.92; the check agrees, `check.md`, ll. 105–107 |
| 1.66; 1.92 (withdrawn) | Caveat 2 | `report.md` | `08427d0` | *The marks*, ll. 41–42 | Withdrawn by *The cost of a step is a range*, ll. 553–554 |
| 2.1 to 3.7; 5.6 to 6.4 | Caveat 2 | `report.md` | `08427d0` | *The cost of a step is a range*, ll. 555–557 | Corrects 2.1 to 2.8 and 5.6 to 5.7, ll. 212–213 |
| About two thirds | Caveat 2 | `report.md` | `08427d0` | *The cost of a step is a range*, ll. 558–560 | — |
| 39 to 88 % (withdrawn) | Caveat 2 | `report.md` | `08427d0` | *For step 3 of Phase A*, l. 433 | Withdrawn at ll. 559–560 as "not reliable"; `check.md`, ll. 109–110 |
| +50 mV; 1 M; 0.2 nm; 0.4 nm; the third level | Not checked | `check.md` | `7c190b1` | *Not checked*, ll. 89–93 | — |
| One radius; 150 mV | Limits | `report.md` | `08427d0` | *What the spike does not show*, ll. 455–456 | — |
| 23 % | Limits | `report.md` | `08427d0` | *The rescue (T2)*, ll. 166–168 | — |
| The streamline term to rely on: the check's qualification, and the session agrees | What it means | `check.md` | `7c190b1` | Caveat 1, ll. 54–55; *The spike's own answer*, ll. 100–102 | — |
| The friction's size still needs measured data; Rung 3 | What it means | `report.md` | `08427d0` | *For step 3 of Phase A*, ll. 438–441 | — |
| Two caveats; two items; one limit | Limits | This file | — | *Left out under mark R3* | A count of that list |
| 2 to 4 times; about 6 times | Rulings | `check.md` | `7c190b1` | *The author's ruling on the cost*, ll. 117–120 | — |

## Spike 5c

The folder is `spikes/spike-5c-species-buffer-cost/`. `report.md` is at `542fe70`; `brief.md` and
`check.md` are at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| A third and a fourth species; three parts | The question | `brief.md` | `7c190b1` | *The question*, l. 21 | — |
| Parts I and II on K1; Part III on K1 and on ClyA | What was done | `brief.md` | `7c190b1` | Part I, *The measures*, l. 59; Part II, marks, ll. 132–137; Part III, *The measures*, ll. 178–179 | Part II's scan over thickness has K1's pore at 13 and 30 nm, l. 163: *Limits*. Corrected in the report under ruling 12 |
| Two species; one and two tracers; one and two ions of a mixture | What was done, Part I | `brief.md` | `7c190b1` | Part I, table of models, ll. 34–38; the two kinds, ll. 40–46 | — |
| The corrections' driver; half the sum of the ions' concentrations | What was done, Part I | `brief.md` | `7c190b1` | Part I, ll. 46–49 | "An open point of step 1" |
| 1.4; 1.8; 1.8; 2.6 | What was done, X1; the table | `brief.md` | `7c190b1` | Part I, marks, l. 68 | — |
| pH 7.5; pH 4 | What was done, Part II | `brief.md` | `7c190b1` | Part II, table of buffers, ll. 90–91 | — |
| Four reacting species; *s* of 0 and 1 | What was done, Part II | `brief.md` | `7c190b1` | Part II, F4, ll. 108–114 | — |
| 10, 1, 0.1 and 0 mM | What was done, Q3 | `brief.md` | `7c190b1` | Part II, marks, l. 134 | — |
| The gate; −10⁻¹² | What was done, Q3 | `brief.md` | `7c190b1` | Part II, ll. 101–102 | Why the floor: `check.md`, ll. 55–57. The rule that makes the part not sound: `report.md` at `542fe70`, ll. 9–10 |
| 10⁵ | What was done, Q6 | `brief.md` | `7c190b1` | Part II, marks, l. 136 | — |
| 1.25; 3 | What was done, Y1 and Y2; the table | `brief.md` | `7c190b1` | Part III, marks, ll. 185–186 | B is v1 with its own dielectric pair: ll. 14 and 169 |
| X1, X2 and X3 hold | The result, Part I | `report.md` | `542fe70` | Table of verdicts, l. 5 | — |
| 1.24 and 1.26; 1.49 and 1.56; 1.51 and 1.55; 2.33 and 2.24 | The result, Part I, the table | `report.md` | `542fe70` | *Part I*, table, ll. 78–81, the direct solver's columns | The overview rounds the second and fourth to 1.6 and 2.3, which the report-out does not quote |
| A quarter of a step; half a step; the driver | The result, Part I | `report.md` | `542fe70` | *Part I*, ll. 84–88; *For step 1 of Phase A*, ll. 406–408 | — |
| 42 to 43; six iterations | The result, Part I | `report.md` | `542fe70` | *Part I*, ll. 89–91 | — |
| 6 iterations each; 0.1 mM; −2.5 × 10⁻⁹ | The result, Part II | `report.md` | `542fe70` | Opening, ll. 10–12; *Where Q3 fails*, ll. 118–120 | The check gives −2.498 × 10⁻⁹ and the 6 iterations: `check.md`, ll. 18–19 |
| 5 iterations | The result, Part II | `report.md` | `542fe70` | *Where Q3 fails*, l. 127 | A diagnosis run after the mark, ll. 122–123; the check repeats it, `check.md`, ll. 20–21 |
| 1.7 × 10⁻⁴; 2 × 10⁻³ | The result, what holds | `report.md` | `542fe70` | *The marks*, Q1, l. 42 | — |
| The regulated wall; 1.11; 1.3 | The result, what holds | `report.md` | `542fe70` | *The marks*, Q4, l. 49, and Q5, l. 54 | The step of v1 with two tracers is A₄'s |
| 1 to 10⁶; 19 %; 3 × 10⁻⁵; 10³ | The result | `report.md` | `542fe70` | *Part II: what the reduction gets right*, ll. 98–100 | — |
| 10 mM; pH 4; ±100 mV; 6 nm | The result; caption S5c-2 | `check.md` | `7c190b1` | Caveat 2, ll. 105–106 | The report: opening, ll. 15–17, and ll. 572–574 |
| +19.0 %; −15.9 % | The result | `report.md` | `542fe70` | *The registered expectations*, l. 66 | — |
| 1.4 % | The result | `report.md` | `542fe70` | Opening, ll. 15–17 | — |
| 0.152; 0.23 % at +100 mV | The result | `report.md` | `542fe70` | *Is the reaction fast enough?*, table, ll. 158–159 | — |
| 1.2 × 10⁻⁴; the rate constant assumed | The result | `report.md` | `542fe70` | ll. 163–166 | — |
| Six iterations; 18 to 20; 1.4 to 1.6 | The result | `report.md` | `542fe70` | ll. 167–168 | — |
| 2.67, 2.72 and 2.08; 1.01, 0.99 and 1.02; 2.70, 2.70 and 2.24 | The result, Part III, the table | `report.md` | `542fe70` | *Part III*, table, ll. 188–190 | Y2's margin: under the check |
| The decrement's drift; the linear solve's share | The result, Part III | `report.md` | `542fe70` | *Part III*, ll. 192–198 | — |
| Seven caveats; six given | The check | `check.md` | `7c190b1` | *Caveats*, ll. 99–126 | One is in *Left out under mark R3* |
| −1.58 × 10⁻⁹; a neutral one; +50 mV alone | The check, Part II | `check.md` | `7c190b1` | *Q3, the mark that fails*, ll. 43–49 | — |
| Production's gate is strict | The check, Part II | `check.md` | `7c190b1` | *How the gate reads*, ll. 28–30 | — |
| Another acid, total, pH or pore | The check, Part II | `report.md` | `542fe70` | ll. 572–574 | `check.md`, caveat 2, ll. 105–108 |
| 6 to 30 nm; 0.067; 0.066 | The check, Part II | `report.md` | `542fe70` | *The scan over thickness*, ll. 566–567 | Withdraws "A longer membrane helps slowly", l. 170; `check.md`, ll. 142–144 |
| +100 mV; 0.131 at 13 nm; 0.085 at 30 nm; +9.6 and −14.2 %; +3.9 and −9.6 % | The check, Part II | `report.md` | `542fe70` | *Is the reaction fast enough?*, table, ll. 176–177 | The gaps also in `check.md`, caveat 3, ll. 109–112 |
| 4 × 10⁻⁴; 2 × 10⁻³; the third mesh level | The check, Part II | `report.md` | `542fe70` | ll. 626–640 | `check.md`, caveat 7, ll. 125–126, and the session's answer, ll. 152–158 |
| Two departures | The check, Part II | `check.md` | `7c190b1` | Caveat 6, ll. 120–124 | — |
| 2.83; 3; 3.04; "about three times" | The check, Part III | `check.md` | `7c190b1` | Caveat 1, ll. 101–104 | — |
| The bound of 3, withdrawn for Rung 5; 1.25 times B's step, kept | The check, Part III | `report.md` | `542fe70` | *Part III: Y2 holds with a thin margin*, ll. 551–553 | Withdraws *For Rung 5*, ll. 440–441 |
| Three times, not once | The check, Part III | `check.md` | `7c190b1` | Caveat 5, ll. 117–119; the session's answer, l. 145 | The report: ll. 589–590, correcting l. 380 |
| The items not checked | Not checked | `check.md` | `7c190b1` | l. 127 | — |
| One radius; one wall charge; one salt; 150 mV; one state | Limits | `report.md` | `542fe70` | *What the spike does not show*, ll. 450–453 | — |
| One caveat | Limits | This file | — | *Left out under mark R3* | A count of that list |
| A quarter; half; 2.2 to 2.3 times | What it means, step 1 | `report.md` | `542fe70` | *For step 1 of Phase A*, ll. 406–413 | — |
| The gate's rule: the converged state, or a floor scaled to the last total | What it means, step 2 | `check.md` | `7c190b1` | *The parent session's reading*, ll. 59–61 | The report: ll. 418–419 |
| A comparison and no threshold: fast against transit; well beyond the reaction length; the nearer limit; the two bracket the truth | What it means | `first-principles-electrolyte-models.md` | `7c190b1` | *Correction of 23 December 2026*, ll. 240–253 | — |
| 1 ns; 8 ns; 15 to 1,280 ns; 7 to 9 nm; 6 nm | What it means | `check.md` | `7c190b1` | Caveat 2, ll. 105–108 | The membrane of 6 nm is K1's. The note repeats the figures: ll. 242–248 |
| 0.58; 0.15; 0.09 | What it means | `report.md` | `542fe70` | *For step 2 of Phase A*, ll. 429–430 | The report's estimate from the titration curve, not a solve |
| Two more fields; a rate constant; no reservoir without buffer | What it means | `report.md` | `542fe70` | *For step 2 of Phase A*, ll. 425–428 | — |
| About three times, by the check; what a step's time covers; the whole run; two costs of v1's own | What it means, Rung 5 | `report.md`; `check.md` | `542fe70`; `7c190b1` | Report, *For Rung 5*, ll. 444–447; check, ll. 103–104; `brief.md`, ll. 248–252; report, ll. 204–214 | The diagnostic's fix: `docs/code_reviews/pr1031.md` on `main` at `854cc02` |
| No 3D mesh; the direct solver in 2D | What it means, `NUM-22` | `report.md` | `542fe70` | *For `NUM-22`*, ll. 434–436 | — |

## Spike 3

The folder is `spikes/spike-3-open-pore-route/`. `report.md` is at `87110b6`; `brief.md` and
`check.md` are at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| 0.2; 0.3 in the verdict | Verdict; the result | `00-overview.md` | `7c190b1` | *Spike outcomes*, l. 114 | The report gives crossovers and no class in words |
| The multiscale note's guess of 0.3 | The question; what it means | `brief.md`; `report.md` | `7c190b1`; `87110b6` | Brief, *The question*, ll. 18–19; report, *What the result means*, l. 374 | "The guess is close, and the plan should take 0.2" |
| 360; fifteen positions; −14 to +14 nm; ±6.5 nm | What was done | `brief.md` | `7c190b1` | *The case*, table, l. 46, and ll. 49–50; the landscape's rule, ll. 62–63 | The mouths at ±6.5 nm: `report.md` at `87110b6`, l. 270 |
| 4.5 nm; 13 nm; −0.02 C/m²; 0.3 M | What was done | `brief.md` | `7c190b1` | *The case*, ll. 36–37 | — |
| 0.1, 0.2, 0.3, 0.5 and 0.7 | What was done | `brief.md` | `7c190b1` | Table of parameters, l. 45 | — |
| Five conditions: +50 mV with 0, −4 and −8 e; −4 e at +25 and +100 mV; −8 e left out at 0.1 | What was done | `brief.md` | `7c190b1` | Table of parameters, l. 47; ll. 49–50 | — |
| Four routes; O1 and O2 as described; 3/2 | What was done | `brief.md` | `7c190b1` | *The routes compared*, ll. 97–107 | O2 replaces the flow's part of O1 and keeps its charge's part: ll. 99–101 |
| The landscape, the step and the blockade | What was done | `brief.md` | `7c190b1` | *The measures*, ll. 62–66 | — |
| L1: half the largest size; 0.5 kT; 1 kT | What was done | `brief.md` | `7c190b1` | Marks, l. 135 | The mark is `min(1, max(0.5, S/2))` kT, with `S` the largest size of the reference's landscape |
| L2: 0.5 kT | What was done | `brief.md` | `7c190b1` | Marks, l. 136 | — |
| L3: a fifth; 2 %; 0.4 % | What was done | `brief.md` | `7c190b1` | Marks, l. 137 | The brief writes 0.02 and 0.004 of the open current |
| 0.1 kT; the three steps to a crossover | What was done; caption S3-1 | `brief.md` | `7c190b1` | *Undecided*, ll. 141–145, with the bands of L2 and L3; *The verdict*, ll. 156–161 | — |
| The probes: five ratios at +50 mV; L1's allowance, L3 and C2 | What was done; what it means | `brief.md` | `7c190b1` | *What was seen before these marks were set*, ll. 27–32; l. 107 | The report: ll. 52–55 and ll. 205–206, "not independent evidence" |
| 0.2 to 0.3; none to 0.1; 0.2; none | The result, the crossovers | `report.md` | `87110b6` | *In brief*, table, ll. 11–16 | The plan takes the lower end of a range: `brief.md`, ll. 159–161 |
| The table of O1's differences and marks. At 0.1: 0.000 of 0.50, 0.192 of 0.95, 0.383 of 1.00, 0.761 of 1.00. At 0.2: 0.007 of 1.00, 0.107 of 0.50, 0.213 of 0.98, 0.425 of 1.00, 0.735 of 1.00. At 0.3: 0.033 of 1.00, 0.127 of 0.50, 0.254 of 0.50, 0.511 of 0.50, 0.640 of 1.00. At 0.5: 0.204 of 1.00, 0.250 of 1.00, 0.503 of 1.00, 1.036 of 1.00, 1.225 of 0.84. At 0.7: 0.618 of 1.00, 0.482 of 1.00, 0.978 of 1.00, 2.070 of 1.00, 2.546 of 1.00 | The result | `report.md` | `87110b6` | *L1 and the landscapes*, table, ll. 113–136, columns *Mark* and *O1* | "An entry without a word holds": l. 108. The states of the ratios: *In brief*, ll. 18–21. The order of the conditions here is the report-out's table's |
| O2: three entries; 0.525 kT | The result | `report.md` | `87110b6` | The same table, column *O2*, ll. 126, 131, 133 and 135 | A count of the entries where O2's state differs from O1's |
| 0.61 kT; 0.5 kT; 0.011 kT | The result | `report.md` | `87110b6` | *The measure at 0.3*, ll. 146–150 | — |
| 0.034 kT; 0.20 kT; 6 to 10 %; 20 %; 40 % | The result | `report.md` | `87110b6` | *In brief*, ll. 23–25 | Errors of the step: caveat 3 |
| Proportional to the bias | The result | `report.md` | `87110b6` | *L1 and the landscapes*, ll. 143–144 | — |
| Five ratios; 6 to 14 %; 20 %; 41 % | The result, the trends | `report.md` | `87110b6` | *In brief*, ll. 27–29 | — |
| 1.33 and 6.75 %; 1.41 and 6.74 %; 0.60 to 0.68 | The result, the current | `report.md` | `87110b6` | *L3 and the current*, ll. 203–205 | — |
| Inside the lumen, at every ratio | The result; what it means | `check.md` | `7c190b1` | *What the result means, with the caveats*, ll. 90–91 | The report: ll. 392–394 and ll. 567–570 |
| 0.1; 0.21 to 0.33 %; −4 e; +50 mV | The result, the charge | `report.md` | `87110b6` | *In brief*, ll. 30–32; *After the independent check*, ll. 541–543 | The corrected odd part: `check.md`, ll. 76–79 |
| Up to 0.3; 0.2 and +100 mV | The result, the charge | `report.md` | `87110b6` | *L3 and the current*, ll. 218–221 | — |
| None to 0.1: undecided at 0.1, fails at 0.2; 0.49 % | The result | `report.md` | `87110b6` | *L3 and the current*, table, ll. 174–175 and ll. 179–180; ll. 224–226 | — |
| 10 nm; 2.7 %; 0.9 % | The result, the mouths | `report.md` | `87110b6` | *The mouths and the reservoirs*, ll. 269–270 | — |
| 0.1 and 0.3; +50 mV | Caption S3-2 | `report.md` | `87110b6` | *The mouths and the reservoirs*, ll. 228–267 | The figure's own choice of two ratios |
| Three gates; 76 meshes; the pilot's meshes not gated | The check | `check.md` | `7c190b1` | *The gates*, ll. 25–29; *The spike's own answer*, ll. 72–74 | The report: point 5, ll. 546–558 |
| Four caveats | The check | `check.md` | `7c190b1` | *The caveats*, ll. 46–65 | — |
| 0.76 kT at 0.1; 0.2 and 0.3; 1 kT; +130 mV; −8 e never posed | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 48–53 | — |
| −100 mV; −3.9 mV; 0.2 | Caveat 2 | `check.md` | `7c190b1` | Caveat 2, ll. 54–58 | The report's table: ll. 495–501 |
| +16 %; +45 %; +190 % | Caveat 3 | `check.md` | `7c190b1` | Caveat 3, ll. 59–62 | The report gives +15.7, +44.9 and +190 %: ll. 513–517 |
| 0.03 to 0.36 %; 0.68 % | Caveat 4 | `check.md` | `7c190b1` | Caveat 4, ll. 63–65 | — |
| "At every ratio for a charged analyte"; 0.7; 0.1 to 0.3 | The session's answer | `report.md` | `87110b6` | *Three smaller points*, ll. 567–570 | — |
| 350 of 360; four checks | Not checked | `check.md` | `7c190b1` | *Not checked*, ll. 42–44 | A count of the four the check names |
| 0.2 with −8 e; 1 kT; +70 mV; +50 mV alone | Limits | `report.md` | `87110b6` | *What the result means*, ll. 377–379 | By extrapolation, as the report says. The growth with bias and charge: `check.md`, ll. 86–87 |
| −4 e; −8 e; 11 to 41 % | Limits | `report.md` | `87110b6` | *What the result means*, ll. 386–388 | The 6 to 41 % of *The result*: *In brief*, ll. 27–29. That the first is for −4 e to −8 e alone and the second for every pair of charges is the report-out's fourth check's reading; the report's table of the charge's part, ll. 286–296, bears it out |
| 0.7 kT; 0.2 with −8 e; a factor of 2 | Limits | `report.md` | `87110b6` | *What the result means*, l. 389 | — |
| The wall's charge not varied; pH | Limits | `report.md` | `87110b6` | *What the result means*, l. 390 | — |
| The uncharged sphere at +50 mV alone | Limits | `report.md` | `87110b6` | *After the independent check*, l. 544 | — |
| Two points left out | Limits | This file | — | *Left out under mark R3* | A count of that list |
| Whose statements: the force and the range; the route, the trends, the higher crossover and the trace; the current | What it means, the opening line | `report.md`; `check.md` | `87110b6`; `7c190b1` | Report, *What this changes for BD-1*, ll. 577–580, and *What the result means*, ll. 372–403; check, ll. 85–91 | — |
| The flow's part widely; weakly charged analytes at low bias; 0.2; `FR-22` | What it means | `check.md`; `brief.md` | `7c190b1` | Check, *What the result means, with the caveats*, ll. 85–89; brief, ll. 166–167 | The same passage calls the 0.2 "not a size limit". No source puts a number on "weakly" or "low" |
| Each bias alone: +25 mV, 0.7, with 0.2 and 0.3 untested by L1; +50 mV, 0.3; +100 mV, 0.3 to 0.5, with 0.3 untested by L1; only −4 e judged at +25 and +100 mV | What it means | `report.md` | `87110b6` | *Each bias alone*, table, l. 361; ll. 366–368 | Outside the verdict, by `brief.md`, ll. 152–154 |
| O1 is the simpler and does as well | What it means | `report.md` | `87110b6` | *For the plan of the open route*, l. 401 | Also ll. 301–302 |
| Signs and orders up to 0.7 | What it means | `report.md` | `87110b6` | *What the result means*, ll. 382–384 | — |
| The diagnostic: 1.2 % at 0.1; 26 % at 0.7 | What it means | `report.md` | `87110b6` | ll. 303–305; *For the plan of the open route*, ll. 401–403 | The diagnostic is defined in `brief.md`, ll. 109–112 |
| +50 mV; 3/2; late and early | What it means | `check.md`; `report.md` | `7c190b1`; `87110b6` | Check, ll. 90–91; report, ll. 397–399 | — |

## Spike 2

The folder is `spikes/spike-2-1d-rom/`. `report.md` is at `9e12d25`; `brief.md` and `check.md` are
at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| 1 nm | Verdict; the result | `report.md` | `9e12d25` | *In brief*, l. 9 | The range is the brief's: `brief.md`, l. 158 |
| A one-line index of the wall charge, the concentration and the radius | The question | `brief.md` | `7c190b1` | *The models compared*, ll. 82–84 | One index for each observable; the report gives `−σ/(c₀R)` for the transport number: `report.md` at `9e12d25`, l. 30 |
| 450; +50 mV | What was done | `brief.md` | `7c190b1` | *The design set*, ll. 33–34 | — |
| 0.01 to 1 M; 0.5 to 5 nm; −0.1 to +0.03 C/m²; 4, 6 and 12 nm | What was done | `brief.md` | `7c190b1` | Table of levels, ll. 38–41 | — |
| Three observables; three variants | What was done | `brief.md` | `7c190b1` | ll. 47–49; *The models compared*, ll. 86–107 | — |
| The designs *admitted* | What was done, M4 | `brief.md` | `7c190b1` | *The filter's objectives*, ll. 134–136 | — |
| 15 designs | What was done | `brief.md` | `7c190b1` | Marks, definitions, l. 123 | — |
| 0.90; 0.80; 0.50 | What was done, M1; the table | `brief.md` | `7c190b1` | Marks, l. 146 | — |
| Three tenths; the best tenth; 0.90; a regret of at most 0.05 | What was done, M4, with its four objectives; the table | `brief.md` | `7c190b1` | *The filter's objectives*, ll. 136–140; marks, l. 149 | — |
| 0.03; an interval that excludes zero | What was done, M5; the table | `brief.md` | `7c190b1` | Marks, l. 150 | — |
| 50 ms | What was done, M6 | `brief.md` | `7c190b1` | Marks, l. 151 | — |
| 12 designs; 1 % | What was done | `brief.md` | `7c190b1` | *The pilot*, ll. 64–70 | Not a bound over the set: caveat 3 |
| 0.938, 0.864, 0.093; 0.76; +0.163 | The result, table | `report.md` | `9e12d25` | *The marks*, the whole set, l. 49 | The checker's scorer reproduces them: `check.md`, ll. 24–26 |
| 0.874, 0.705, 0.093; 0.80; +0.138 | The result, table | `report.md` | `9e12d25` | *The marks*, radii of 1 nm and above, l. 61 | — |
| 0.996; 0.997; 0.46 ms | The result | `report.md` | `9e12d25` | *The marks*, the whole set, l. 49 | — |
| 5 of 28 cells; 3.5 and 5 nm | The result | `report.md` | `9e12d25` | *In brief*, ll. 16–17 | The cells are named in `check.md`, l. 82 |
| 2.7 times | The result | `report.md` | `9e12d25` | *In brief*, ll. 22–23; *Why V3 fails*, l. 117 | A diagnosis written after the scores were seen: *Departures*, 6, ll. 271–272 |
| 450 solved | The result | `report.md` | `9e12d25` | *In brief*, ll. 24–25 | — |
| The floor of 0.50 | Caption S2-1 | `brief.md` | `7c190b1` | Marks, l. 146 | — |
| Four caveats | The check | `check.md` | `7c190b1` | *The caveats*, ll. 45–78 | — |
| No error of the reference brings V3 near passing M1 | The check | `check.md` | `7c190b1` | Verdict, ll. 11–12 | — |
| 2.55 times | Caveat 1 | `check.md` | `7c190b1` | Caveat 1, ll. 51–52 | The report: *The cause was misnamed*, ll. 318–320 |
| The session's reading; "supports that reading" and does not prove it; the parent session's wording | Caveat 1 | `check.md` | `7c190b1` | *The spike's own answer*, ll. 126–130 | The report: *The cause was misnamed*, ll. 342–345 |
| A second fault of the same series; what W2 keeps, adds and takes out | Caveat 1 | `spikes/spike-2b-mouth-terms/brief.md` | `7c190b1` | *What Spike 2 left*, ll. 49–54; *The models*, ll. 80–98 | The one wording used for this failure in the report's three places |
| 0.975, 0.907 and 0.629 | Caveat 2 | `check.md` | `7c190b1` | Caveat 2, table, l. 60 | The session confirms: `report.md`, l. 355 |
| 98 % | Caveat 2 | `report.md` | `9e12d25` | *One series for the total current*, ll. 366–368 | `check.md`, ll. 131–133 |
| The three variants that the brief defined; W1 | Caveat 2 | `report.md` | `9e12d25` | *One series for the total current*, ll. 362–364 and ll. 369–371 | The series is Spike 2b's W1: its brief, ll. 77–78 |
| 1 %; 35 designs; −2.75 % | Caveat 3 | `check.md` | `7c190b1` | Caveat 3, ll. 68–75 | The session's table: `report.md`, ll. 382–385 |
| 0.16 % | Caveat 3 | `spikes/spike-2b-mouth-terms/report.md` | `271764f` | ll. 189–190 | Its reference is corrected to an unbounded reservoir: `spikes/spike-2b-mouth-terms/brief.md`, ll. 157–160 |
| Three parts of M1; 1 nm | Caveat 4 | `check.md` | `7c190b1` | Caveat 4, ll. 76–78 | — |
| 20 to 29 times at 1 nm; 3 to 4 times at 5 nm | The check | `check.md` | `7c190b1` | *What carries the failure*, ll. 89–90 | — |
| 0.03 and 0.3 M | Not checked | `check.md` | `7c190b1` | *Not checked*, l. 108 | — |
| One paper | Not checked | `check.md` | `7c190b1` | *Not checked*, ll. 111–112 | — |
| +50 mV | Limits | `report.md` | `9e12d25` | *Limits*, ll. 296–298 | — |
| Three thicknesses | Limits | `report.md` | `9e12d25` | *Limits*, ll. 300–301 | Written after the scores were seen: *Departures*, 6, ll. 271–272 |
| 1 nm; V3 fails M1 either way | Limits, M4's second reading | `report.md` | `9e12d25` | *Smaller points*, ll. 402–404 | `check.md`, ll. 97–99 |
| One limit left out | Limits | This file | — | *Left out under mark R3* | A count of that list |
| 0.98 | What it means | `report.md` | `9e12d25` | *In brief*, ll. 30–31 | — |
| 0.97 | What it means | `report.md` | `9e12d25` | *What it means for Tier B's Level 1*, ll. 160–161 | — |
| Superseded: the author's ruling of 23 December 2026 | What it means | `spikes/spike-2b-mouth-terms/check.md` | `3c4d132` | *The author's ruling*, ll. 211–212 | The second brief is asked for in `00-overview.md` at `7c190b1`, l. 117, and in the report, ll. 369–371 |

## Spike 2b

The folder is `spikes/spike-2b-mouth-terms/`. `report.md` is at `271764f` on
`claude/spike-2b-mouth-terms`; `brief.md` is at `7c190b1` on this branch; `check.md` is at `3c4d132`
on `claude/festive-allen-gqh2w1`. The report's section *After the independent check* governs the
text above it, by ruling 1 of the report-out. `development.md` is not quoted.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| The classes and their qualifiers; 1 nm | Verdicts; the result | `report.md` | `271764f` | *In brief*, table, ll. 9–12 | The wording is fixed by `report-out/ruling-1.md` at `3c4d132` |
| The sentence beside the classes | Verdicts; the result | `report.md` | `271764f` | *After the independent check*, ll. 370–372 | Ruling 1 orders it wherever the classes are given |
| What Spike 2 left: the spilled cloud; the flow's charge as bulk salt | What was done | `brief.md` | `7c190b1` | *What Spike 2 left*, ll. 42–54 | — |
| W1 as one series for the total current; V3's transport number | What was done | `brief.md` | `7c190b1` | *The models*, ll. 77–78 | The same series as in `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 349–351, tried after the fact, ll. 358–360; the request for a second brief, ll. 369–371 |
| W2: the geometric mean; the flow's bulk salt | What was done | `brief.md` | `7c190b1` | *The models*, ll. 80–98 | V3 as the control: *Three qualifiers*, l. 276 |
| 450 reference values; a fit and not a test | What was done | `brief.md` | `7c190b1` | *Why the designs must be new*, ll. 27–29 | — |
| 360; +50 mV; 0.02, 0.06, 0.2 and 0.6 M; 0.6 to 5 nm; −0.1 to +0.02 C/m²; 5, 8 and 12 nm | What was done | `brief.md` | `7c190b1` | *The design set*, ll. 126–133 | At or between Spike 2's levels: ll. 31–32, with Spike 2's own levels in `spikes/spike-2-1d-rom/brief.md`, ll. 38–41, which share 5 nm, −0.1 and 0 C/m² and 12 nm |
| How new the designs are: no concentration of Spike 2's; the strongest charge and the widest pore kept; smooth between the levels seen; the forecast; 28 designs | What was done | `brief.md` | `7c190b1` | *How far the new designs test*, ll. 31–38; *The design set*, ll. 135–137 | — |
| 48 designs; 20 nm; −0.15 C/m² | What was done | `brief.md` | `7c190b1` | *The block outside*, ll. 139–142 | — |
| The reservoir's correction | What was done | `brief.md` | `7c190b1` | *The reservoir's correction*, ll. 157–160 | Both references are scored: ll. 279–281 |
| M1 to M6; M1, M2, M4, M5 and M6 for a pass; two ranges | What was done | `brief.md` | `7c190b1` | Marks, ll. 218–223; *The verdict*, ll. 250–253 | — |
| 15 designs; five reference errors; 1 % of the cell's median | What was done, the cells | `brief.md`; `check.md` | `7c190b1`; `3c4d132` | Brief, definitions, ll. 193–195, and *The reference error*, ll. 169–170; check, finding 1, ll. 55–56 | — |
| 0.90; 0.80; 0.50, M1's floor | What was done; the table; caption S2b-1 | `brief.md` | `7c190b1` | Marks, l. 218 | — |
| Four objectives; a tenth; three tenths; five, 20 and 12; near-best; 0.005; capped at 1; 0.90; 18 of 20; 0.05 | What was done, M4 | `brief.md` | `7c190b1` | *The filter's objectives*, ll. 204–214; marks, l. 221 | 12 best designs at 1 nm and above: `report.md` at `271764f`, l. 22 |
| 1 % of G; 0.005; "as registered, gives the verdict" | What was done; the check | `brief.md` | `7c190b1` | *The reference error*, ll. 169–170; ll. 290–291 | — |
| 0.8 of the median; chosen with Spike 2's scores in view | What was done; rulings | `brief.md`; `check.md` | `7c190b1`; `3c4d132` | Brief, marks, ll. 245–248; check, *The spike's own answer*, ll. 166–170 | Fixed before any solve, by the same passage |
| 0.980, 0.898, 0.718; 1.00 | The table, W1, the whole set | `report.md` | `271764f` | *The marks*, l. 47 | The checker's scorer agrees with every digit: `check.md`, ll. 22–25 |
| 0.991, 0.952, 0.854; 0.90 | The table, W2, the whole set | `report.md` | `271764f` | *The marks*, l. 48 | — |
| 0.973, 0.868, 0.718; 1.00 | The table, W1, 1 nm and above | `report.md` | `271764f` | *The marks*, l. 59 | — |
| 0.992, 0.948, 0.854; 0.75 | The table, W2, 1 nm and above | `report.md` | `271764f` | *The marks*, l. 60 | — |
| −0.146; 0.80 and 0.75 | The table, V3 | `report.md` | `271764f` | *The marks*, l. 49 and l. 61 | — |
| The uncorrected reference; 0.36 %; 1 %; 40 designs | The result | `report.md` | `271764f` | *In brief*, ll. 14–16; *The pilot*, ll. 297–298 | The check confirms the 40: `check.md`, ll. 47–49 |
| 0 to −0.1 C/m²; 71 of 72; 28, one and none | The result, V3 | `report.md` | `271764f` | *Why V3 fails again*, ll. 196–197 | The check confirms both: `check.md`, ll. 47–49 |
| 0.6 M; 4 and 5 nm; 4.09 and 3.13 | The result; caption S2b-1 | `check.md` | `3c4d132` | Finding 1, ll. 56–57 | The report: ll. 25–28 and l. 96 |
| 17 of the 20; one near-best design; 0.90; 9 of 12 | The result; finding 2 | `check.md`; `report.md` | `3c4d132`; `271764f` | Check, finding 2, ll. 69–73; report, l. 22 and l. 431 | — |
| −0.1 C/m²; 0.02 or 0.06 M; 14 %; 6 % | The result | `report.md` | `271764f` | *Where W2 loses designs*, ll. 166–168; ll. 218–220 | — |
| Every best design on both ranges | The result; the session's answer | `report.md` | `271764f` | *The fourth objective with a tolerance*, ll. 83–89 | `check.md`, ll. 133–135 |
| The block: W1, W2 and V3 hold | The result | `report.md` | `271764f` | *In brief*, ll. 14–16; *The block outside*, ll. 117–118 | `check.md`, ll. 96–98 |
| The whole set: 20 %, 9 %, 1.68 at 0.6 nm; 1 nm and above: 2 %; the block: none; 0.051 on the transport number | The result, the values; what it means | `report.md` | `271764f` | *The errors in value*, ll. 153–158 | `check.md`, ll. 136–138, has it as within 20 % for 98 % of the designs at 1 nm and above. The report-out's ruling 2 at `2125b12` records the checker's own count, 97.5 %, and 90.6 % for the whole set |
| 360; 15 %; 2.1 | The result, the values | `report.md` | `271764f` | *In brief*, ll. 23–24 | `check.md`, l. 136 |
| 35 designs; 1 % | The check, the two errors | `spikes/spike-2-1d-rom/check.md` | `7c190b1` | Caveat 3, ll. 68–75 | Spike 2's reference, uncorrected |
| 0.05 %; 0.16 %; two ladders; 0.00005; 0.0002 | The check, the two errors | `report.md` | `271764f` | ll. 189–190; the reservoir doubled, ll. 288–294; *After the independent check*, ll. 381–383 | `check.md`, ll. 13–16 and ll. 85–88; the 0.00005 is the reservoir's, and the ladders give 0.00001 and 0.00002, `report.md`, ll. 103–106 |
| The classes by the errors in the rule; 0.454; 0.85; 0.75 | The check, the table | `check.md` | `3c4d132` | *The spike's own answer*, ll. 172–180 | The report: ll. 386–390 |
| 0.627 %; 0.0031 | The check | `check.md` | `3c4d132` | *The spike's own answer*, ll. 182–183 | — |
| Which to believe; "a real, if small, failure"; no unqualified pass | The check; what it means | `check.md` | `3c4d132` | *The parent session's reading*, ll. 144–156 | — |
| Five of seven findings | The check | `check.md` | `3c4d132` | *What the check found*, ll. 53–98 | Two are in *Left out under mark R3* |
| 0.561 at 4 nm, above the floor; 0.454 at 5 nm, under it; 1.5 times; 1 M, 3.5 and 5 nm; 0.454 and 0.111 | Finding 1 | `check.md` | `3c4d132` | Finding 1, ll. 56–65 | It withdraws "At that size every class holds": `report.md`, ll. 411–413 |
| 3 to 4 %; 0.74 and 0.64 | Finding 1 | `check.md` | `3c4d132` | *What a plan should carry*, ll. 129–131 | — |
| 0.005; 0.0031; 0.85; 0.02 M and 0.06 M | Finding 2 | `check.md` | `3c4d132` | Finding 2, ll. 69–76 | — |
| 18 (withdrawn) | Finding 2 | `report.md` | `271764f` | *In brief*, l. 20 | Withdrawn at ll. 424–426 |
| The second reading; 1.00 on both ranges | Finding 3 | `check.md` | `3c4d132` | Finding 3, ll. 82–84 | For V3: `spikes/spike-2-1d-rom/report.md` at `9e12d25`, ll. 402–404 |
| 0.16 %; two designs; a factor of 3 | Finding 4 | `check.md` | `3c4d132` | Finding 4, ll. 85–88; ll. 196–197 | "A cautious bar": `report.md`, ll. 443–446 |
| The thickness and the charge alone | Finding 5 of the report-out | `check.md` | `3c4d132` | Finding 7, ll. 96–98 | — |
| 0.8; 360; one test | The session's answer | `check.md` | `3c4d132` | *The spike's own answer*, ll. 166–170 | The report: ll. 432–433 |
| 1 M; 5 nm; 0.314; 0.407; 0.6 M | The session's answer | `check.md` | `3c4d132` | *The spike's own answer*, ll. 187–189 | The session's own, not verified by the check; `report.md`, ll. 420–423 |
| 0.30 to 0.90; 0.95; 19 of 20 and 9 of 12 | The session's answer | `check.md` | `3c4d132` | *The spike's own answer*, ll. 190–192 | The session's own, exploratory, not verified; `report.md`, ll. 509–511 |
| The items not checked; 0.02 M | Not checked | `check.md` | `3c4d132` | *What was not checked*, ll. 118–125 | — |
| +50 mV | Limits | `report.md` | `271764f` | *Limits*, ll. 224–226 | — |
| 0.02 M; 0.26 to 0.46; one flow | Limits | `check.md`; `report.md` | `3c4d132`; `271764f` | Check, l. 139; report, ll. 91–93 | — |
| Two findings; five points | Limits | This file | — | *Left out under mark R3* | A count of that list |
| W2 on the whole set, W1 on 1 nm and above; nested ranges | What it means | `report.md` | `271764f` | *What it means for Tier B's Level 1*, ll. 207–214 | — |
| Why W2; one failed mark; 0.8 | What it means | `check.md` | `3c4d132` | *The parent session's reading*, ll. 151–155 | "On every measure but one" is corrected there at `bed88d1`, ll. 158–167, and in the report under ruling 11 |
| W2 ahead on G over its bulk value: pooled, median, lowest cell | What it means | `report.md` | `271764f` | *The marks*, ll. 47–48 and 59–60 | 0.991, 0.952, 0.854 against 0.980, 0.898, 0.718 on the whole set |
| 1.00 at the hard threshold, both ranges | What it means | `report.md` | `271764f` | ll. 47 and 59 | A recall, not every best design kept: W1 loses one of the 20, which a near-best design covers, ll. 427–428 |
| W1 leads or ties on the other marks | What it means | `check.md`; `ruling-13.md` | `28ba859` | Check: the correction of 23 December 2026, ll. 158–167; ruling: *What should be repaired*, l. 45 | The words are ruling 13's |
| 0.001 to 0.004 | What it means | `check.md` | `bed88d1` | The correction, ll. 158–167 | `report.md` at `271764f`, ll. 47–48 and 59–60: 0.998, 0.996, 0.993 against 0.997, 0.993, 0.989 on both ranges |
| 0.74 ms; 0.80 ms; 50 ms; the flow alike | What it means | `report.md` | `271764f` | ll. 46–48 | — |
| No hard threshold; 0.02 and 0.06 M | What it means | `check.md` | `3c4d132` | *What a plan should carry*, ll. 132–133 | — |
| A tolerance drawn from the errors; 20 %; 98 %; 1 nm; 1.68 | What it means | `brief.md`; `check.md` | `7c190b1`; `3c4d132` | Brief, ll. 261–263; check, ll. 137–138 | — |
| The index loses nothing | What it means | `check.md` | `3c4d132` | *What a plan should carry*, l. 140 | The report: ll. 227–228 |
| "Keep Spike 2's mark" | Rulings | `brief.md` | `7c190b1` | Status, ll. 5–6; ll. 244–248 | — |
| The second answer; four terms; 0.8; 0.6 M | Rulings | `check.md` | `3c4d132` | *The author's ruling*, ll. 201–215 | The report records the same terms: ll. 513–527 |

## Spike 1

The folder is `spikes/spike-1-adjoint/`. `report.md` is at `3dbeea8`; `brief.md` and `check.md` are
at `7c190b1`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| 2 nm; 6 nm; −0.05 C/m² | What was done | `brief.md` | `7c190b1` | *The case*, ll. 129–131 | — |
| Three states; 0.1 M at +100 and −100 mV; 1 M at +100 mV | What was done | `brief.md` | `7c190b1` | *The case*, ll. 132–134 | — |
| Five shape parameters; six charge parameters | What was done | `brief.md` | `7c190b1` | Tables of parameters, ll. 153–176 | — |
| An order of at least 1.9; 10⁻⁶ | What was done, C1 and S1; caption S1-1 | `brief.md` | `7c190b1` | *The tests*, ll. 205–207; marks, ll. 257–258 | — |
| 10⁻³ | What was done, N1 | `brief.md` | `7c190b1` | Marks, l. 260 | — |
| 2 %; 9 pores | What was done, M1; caption S1-2 | `brief.md` | `7c190b1` | Marks, l. 263 | Nine for each of the two parameters |
| 17 pores in all | Caption S1-2 | `check.md` | `7c190b1` | *The marks*, l. 26 | The base is shared. Corrected in the report under ruling 12 |
| One solve | What was done, K1 | `brief.md` | `7c190b1` | Marks, l. 264 | — |
| Two measures | What was done | `check.md` | `7c190b1` | *The reading of D2*, ll. 52–53 | — |
| D2: a smoothed variant of the distance chain; the identity to 10⁻¹⁰ | What was done | `brief.md`; `check.md` | `7c190b1` | Brief, diagnostic D2, ll. 288–289; check, *The reading of D2*, ll. 48–50 | The variant has the mollifying pass |
| 117; 1.0 × 10⁻⁷ | The result | `report.md` | `3dbeea8` | Opening, ll. 16–18; *The marks*, l. 36 | Rests on the size guard: caveat 4 of the check |
| A1, C1, S1, G1, N1, M1, E1, E2 and K1 hold | The result | `report.md` | `3dbeea8` | Opening, ll. 3–5 | — |
| 0.019 %; 0.16 % | The result | `report.md` | `3dbeea8` | M1's fits, ll. 57–59 | Qualified by the check, caveat 2 |
| 11 parameters; 0.40 | The result | `report.md` | `3dbeea8` | Opening, l. 16; *The marks*, l. 45 | Against a damped solve: caveat 3 of the check |
| 2.1 × 10⁻² at 0.1 M | The result, N1 | `report.md` | `3dbeea8` | *The marks*, l. 41 | 1.9 × 10⁻² at 1 M, which the report-out does not quote |
| 11 parameters; two states; 1.4 × 10⁻¹² | The check | `check.md` | `7c190b1` | Verdict, ll. 10–12 | — |
| 1.02 × 10⁻¹⁰; 10⁻¹⁰; 7.8 × 10⁻¹⁴ and 2.0 × 10⁻¹⁴ | The check | `check.md` | `7c190b1` | *The reading of D2*, ll. 49–53 | — |
| Six caveats | The check | `check.md` | `7c190b1` | *The caveats*, ll. 64–97 | One is in *Left out under mark R3* |
| One state; the other three shapes | Caveat 2 of the check | `check.md` | `7c190b1` | Caveat 2, ll. 80–81 | — |
| 0.16 %; 0.57 %; 0.96 %; about 1 % | Caveat 2 of the check | `check.md` | `7c190b1` | Caveat 2, ll. 82–83 | The session's fits agree: `report.md`, ll. 517–522 |
| 0.67 | Caveat 3 of the check | `check.md` | `7c190b1` | Caveat 3, ll. 84–87 | Corrects 0.40 as an optimiser's budget; `report.md`, ll. 506–510, which has it "good to about a tenth" |
| 2.2 × 10⁻⁷ | Caveat 4 of the check | `check.md` | `7c190b1` | Caveat 4, ll. 88–90 | The size is the larger of the central difference and 10⁻⁴ of the quantity: `brief.md`, ll. 197–199 |
| −100 mV; five parameters; two checks and a control; the wall's sensitivity and the second extension | Not checked | `check.md` | `7c190b1` | *Not checked*, ll. 110–114 | The check also names the reach, the clamps' counts and the memory |
| 3 nm | Limits | `report.md` | `3dbeea8` | *What feasible does not establish*, ll. 478–479 | — |
| One pore; the mode `none`; affine elements | Limits | `check.md` | `7c190b1` | Caveat 1, ll. 66–67 | It supports the front part's row |
| Two rim nodes; 7 to 34 %; about half at 0.1 M; 31 % and 67 % at 1 M | Limits | `report.md` | `3dbeea8` | *What feasible does not establish*, ll. 480–481 | Within 0.5 nm of a rim, about half: *The sensitivity along the wall*, ll. 243–250, where the shares are 52, 53 and 47 % at 0.1 M and 31 and 67 % at 1 M |
| 0.17 % | Limits | `report.md` | `3dbeea8` | *What feasible does not establish*, l. 482 | — |
| One caveat left out | Limits | This file | — | *Left out under mark R3* | A count of that list |
| Three questions | What it means | `report.md` | `3dbeea8` | *For Wave 2b*, points 1, 2 and 4, ll. 400–405 | The writer's count of the three it names |
| About half; 0.1 M; 17 %; within 0.5 nm of a rim | What it means | `report.md` | `3dbeea8` | *For Wave 2b*, point 4, l. 405 | The measured shares: ll. 245–250. "A smoothing metric or a rounded rim": l. 251 |
| Two decisions | Rulings | `check.md` | `7c190b1` | *The author's confirmation*, ll. 139–141 | — |

## Spike 4

The folder is `spikes/spike-4-md-calibration/`. `brief.md` and the four rulings are read at
`7c190b1`, `report.md` and `results/analysis/` on `claude/spike-4-md-calibration` at `9d404b2`, and
`check.md` on `claude/festive-allen-gqh2w1` at `5c3efe9`. The report is the
one corrected after the check, and the two agree.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| The four statements | Verdict | `report-out/ruling-15.md` | `aa7bff5` | *The registered words*, ll. 32–41 | Quoted word for word |
| 0.1 and 1 mol/kg | The question | `brief.md` | `7c190b1` | Opening, ll. 15–17 | — |
| Four things | The question | `brief.md` | `7c190b1` | *The question*, ll. 21–27 | — |
| Two force fields | The question | `brief.md` | `7c190b1` | *The question*, l. 25 | — |
| Five replicas of 40 ns | What was done | `brief.md` | `7c190b1` | *The systems*, ll. 129–136 | — |
| 0.75 of a charge; −0.05 C/m²; 18 whole charges, 24 sites and 18 sites of 0.75 | What was done | `brief.md` | `7c190b1` | *The wall*, ll. 296–306 | Model M's charges: `report.md` at `9d404b2`, l. 78; model O's are unscaled: brief, ll. 108–111 |
| Every production run on an L4; costs in T4-hours | What was done | `report.md` | `9d404b2` | *The runtimes*, ll. 268–270; *The cost*, ll. 102–104 | The L4 is 1.6 to 2.3 times as fast: ll. 124–125 |
| 2 hours | Marks, G0 | `brief.md` | `7c190b1` | Stage 0, l. 77 | — |
| 50; 500 | Marks, the cost | `brief.md` | `7c190b1` | *The cost model*, ll. 249–252 | — |
| The worse of the two models; a state point; the friction share | Marks, the cost | `brief.md` | `7c190b1` | *The cost model*, ll. 249–252; *The measures*, ll. 162–166 | — |
| 0.5 %; 10 %; 10 % and 15 %; 0.04 and 0.05; 10 % | Marks, the calibration | `brief.md` | `7c190b1` | *The calibration*, table, ll. 264–268 | The conductivity's 10 % and the transport number's 0.04 are at 1 mol/kg, the 15 % and 0.05 at 0.1 mol/kg; the last 10 % is the permittivity's, at 0.1 mol/kg alone |
| Two standard errors | Marks, the calibration | `brief.md` | `7c190b1` | *Marks*, ll. 198–199 | — |
| 0.15 | Marks, the wall | `brief.md` | `7c190b1` | *The wall*, ll. 314–316 | — |
| The distortion | Marks, the wall | `brief.md` | `7c190b1` | *The wall*, ll. 309–314 | W1's share less W2′'s, over W2′'s |
| Two runtimes of two; 50.6 hours; one GPU runtime at a time | The result, the executor | `report.md` | `9d404b2` | Statement 1, ll. 13–16 | The check has 50.55, ll. 45–46 |
| G1 for both models; G2 for model M alone | The result, the set-up | `report.md` | `9d404b2` | *Stage 0, G1 and G2*, ll. 230–250 | G2 is registered on model M: `brief.md`, l. 215 |
| 19 %; 15 % | The result, the set-up | `report.md` | `9d404b2` | *Stage 0, G1 and G2*, ll. 242–246 | The check confirms the failure, ll. 141–142. The 0.855 mPa·s is the published value for model M's water: `brief.md`, ll. 152–153 and 211–213 |
| 10.5, 10.0, 60 and 72; 42, 25, 178 and 192 | The result, the cost, the table | `report.md` | `9d404b2` | *The cost*, table, ll. 115–116 | `results/analysis/cost-M.json` and `cost-O.json`; the check, ll. 29–30 |
| 0.77 and 1.35; 95 %; 32 to 57 hours | The result, the cost | `report.md` | `9d404b2` | *The cost*, ll. 118–120 | The factors, from a hundred blocks, at 95 %: `brief.md`, ll. 237–238 |
| 8 nm; 72, 165 and 233 ns a day; the G4 | The result, the cost | `report.md` | `9d404b2` | *The size of the dilute box*, ll. 158–159 | One job at a time, with sampling |
| 1033.4, 1032.7, 1001.2 and 1000.7; 1035.8 and 1001.0 | The result, the calibration, the table | `results/analysis/calibration-M.json`; `calibration-O.json` | `9d404b2` | `density, b1` and `density, b01` under `marks` | The spike's report first printed three of them wrongly: `check.md`, ll. 123–126 |
| +7, −26, +13 and −21 %; −10, −21, −10 and −11 %; −3, −32 and −3 %; −25 and −1 % | The result, the calibration, the table | `report.md` | `9d404b2` | *Calibration*, table, ll. 49–60 | The same two files; the first −3 % and the text's "right to 3 %" are both ll. 51 and 58 |
| Whole charges; 4.62 ± 0.14 S/m; 8.41 | The result, the calibration | `report.md` | `9d404b2` | *Calibration*, l. 43; table, l. 51; l. 78 | `brief.md`, ll. 168–169 |
| −17 % | The result, the calibration, the table | `check.md` | `5c3efe9` | *Slips*, ll. 124–126 | The spike's report first had −18 % |
| 0.432 for 0.366; 0.332; 0.450 for 0.385; 0.340 | The result, the calibration, the table | `report.md` | `9d404b2` | *Calibration*, table, ll. 52 and 59 | — |
| Model M's split between the ions; model O too slow | The result, the calibration | `report.md` | `9d404b2` | *Calibration*, ll. 62–75 | — |
| 0.575 nm; 0.846, 0.638 and 0.587; 0.326 ± 0.012; a third | The result, the wall; caption S4-3 | `report.md` | `9d404b2` | *The wall*, ll. 163–175 | `results/analysis/wall.json`; the check, ll. 29–31. "33 ± 1 % more" stands as relative: ll. 138–139 |
| 0.097 ± 0.047 and 0.251 ± 0.036 for 0.255; 0.072 ± 0.055 and 0.112 ± 0.057 for 0.125 | The result, the friction share | `report.md` | `9d404b2` | *The cost*, table, ll. 138–140 | — |
| Three densities; the conductivity | The check | `check.md` | `5c3efe9` | *Slips*, ll. 123–126 | — |
| Ten findings | The check | `check.md` | `5c3efe9` | *What the check found*, ll. 54–119 | The spike's corrected report takes up each: its last section, ll. 356–373 |
| 2 ns; 0.042 for 0.040; 4 to 40 ns; 0.029 to 0.038; 20 ns; 40 ns; 5 to 50 ps; 0.429 ± 0.004 | Finding 1 | `check.md` | `5c3efe9` | Finding 1, ll. 54–68 | — |
| 0.80 nm; 0.85 nm; 1.0 nm; 0.575 nm | Finding 2 | `check.md` | `5c3efe9` | Finding 2, ll. 69–74 | — |
| 0.75; 44 %; 1.92 times | Finding 3 | `check.md` | `5c3efe9` | Finding 3, ll. 75–79 | — |
| "Mode B must not put scaled ions against an unscaled wall"; a third | Finding 4 | `check.md` | `5c3efe9` | Finding 4, ll. 80–85 | The sentence is of the report before its correction, at `e2bf778`, ll. 34–35; withdrawn: `report.md` at `9d404b2`, ll. 364–366 |
| 18.7 to 63.6 minutes; 18.8 to 36.6; one pair of runs | Finding 5 | `check.md` | `5c3efe9` | Finding 5, ll. 86–90 | The corrected report has the same: ll. 221–225 of `report.md` at `9d404b2` |
| 12 minutes; about 100 minutes; five scheduled tasks | Finding 6 | `check.md` | `5c3efe9` | Finding 6, ll. 91–94 | — |
| 1.68; 0.006; 120 and 320 T4-hours | Finding 7 | `check.md` | `5c3efe9` | Finding 7, ll. 95–100 | A ratio of variances: `report.md` at `9d404b2`, ll. 84–86 |
| 0.00 to 0.19; 0.18 to 0.32; 5 to 50 ps | Finding 8 | `check.md` | `5c3efe9` | Finding 8, ll. 101–105 | — |
| One spike in seven; 87 % | Finding 9 | `check.md` | `5c3efe9` | Finding 9, ll. 106–110 | — |
| One test of three; 2.5 %; 8 nm | Finding 9 | `report.md` | `9d404b2` | *The size of the dilute box*, ll. 142–156 | — |
| 60 seconds; about 5 %; 55 T4-hours for a limit of 50 | Finding 10 | `check.md` | `5c3efe9` | Finding 10, ll. 111–119 | — |
| Two lost runtimes; 19 % | Not checked | `check.md` | `5c3efe9` | *What was not checked*, ll. 146–154 | — |
| A state point at the same concentration; 0.1 to 1 mol/kg; 1.3 times; below 0.1 mol/kg | Limits | `report.md` | `9d404b2` | *What this pilot does not show*, ll. 344–349 | — |
| 8 nm; 20 ns | Limits | `report.md` | `9d404b2` | *What this pilot does not show*, ll. 350–351 | — |
| One charge; model M alone; the two viscosities | Limits | `report.md` | `9d404b2` | *What this pilot does not show*, ll. 352–354 | "Indicates the size of the effect": ll. 330–331, and the check, ll. 80–85 |
| 85 to 98 compute units; about 260; 280 | What it means | `check.md` | `5c3efe9` | *What a plan should carry*, ll. 158–160 | Finding 10, ll. 111–116. One model alone takes 264 (M) or 261 (O): *The spike's own answer*, ll. 189–192 |
| 10 %; model M narrow, model O clear | What it means | `check.md` | `5c3efe9` | *What a plan should carry*, ll. 162–164 | — |
| The wall; the viscosity, 19 %; the friction at 1 mol/kg | What it means | `check.md` | `5c3efe9` | *What a plan should carry*, ll. 165–170 | — |
| Three points left out | Not checked | This file | — | *Left out under mark R3* | A count of that list |
| 110 T4-hours | Rulings | `brief.md` | `7c190b1` | Status, ll. 3–4; l. 66 | The T4 is a GPU: l. 67 |
| A third survival try | Rulings | `ruling-1.md` | `7c190b1` | *The ruling*, ll. 34–35 | — |
| One GPU at a time | Rulings | `ruling-2.md` | `7c190b1` | Title, l. 1; *The ruling*, ll. 35–39 | — |
| 240 units | Rulings | `ruling-4.md` | `7c190b1` | *The rulings*, ll. 13–16 | — |

## *How the spikes were run*

Each row names its folder under `spikes/`.

| Number in the report | Where | File | Commit | Place in the source | Correction or note |
|---|---|---|---|---|---|
| 24 core-hours | Table, 5a, 5b, 5c | `spike-5a-consistent-pair/brief.md`; `spike-5b-coupled-flux/brief.md`; `spike-5c-species-buffer-cost/brief.md` | `7c190b1` | *Rules of the spike*, l. 173; l. 256; l. 260 | — |
| About 3.6 | Table, 5a | `spike-5a-consistent-pair/report.md` | `b7869d9` | *After the independent check*, ll. 354–355 | It holds the first 2.8 and the 0.8 after the check, l. 341 |
| About 1.1 | Table, 5a | `spike-5a-consistent-pair/check.md` | `7c190b1` | Verdict, ll. 11–12 | — |
| About 3.5; about 0.4 | Table, 5b | `spike-5b-coupled-flux/report.md` | `08427d0` | *Core-hours*, l. 495; *After the independent check*, ll. 506–507 | — |
| About 1 | Table, 5b | `spike-5b-coupled-flux/check.md` | `7c190b1` | Verdict, l. 13 | — |
| 10.0 | Table, 5c | `spike-5c-species-buffer-cost/report.md` | `542fe70` | *Core-hours*, l. 506 | — |
| Under 2 | Table, 5c | `spike-5c-species-buffer-cost/check.md` | `7c190b1` | Verdict, l. 13 | — |
| 30 core-hours | Table, 3 | `spike-3-open-pore-route/brief.md` | `7c190b1` | *Rules of the spike*, l. 185 | — |
| About 11.4 | Table, 3 | `spike-3-open-pore-route/report.md` | `87110b6` | *Core-hours*, l. 441 | — |
| About 1 | Table, 3 | `spike-3-open-pore-route/check.md` | `7c190b1` | Verdict, ll. 13–14 | — |
| 8 core-hours | Table, 1 | `spike-1-adjoint/brief.md` | `7c190b1` | *Rules of the spike*, l. 371 | — |
| 1.56 | Table, 1 | `spike-1-adjoint/report.md` | `3dbeea8` | *Budget*, l. 440 | — |
| About 0.8 | Table, 1 | `spike-1-adjoint/check.md` | `7c190b1` | Verdict, l. 14 | — |
| 16 core-hours | Table, 2 | `spike-2-1d-rom/brief.md` | `7c190b1` | *Rules of the spike*, l. 180 | — |
| 22.1 | Table, 2 | `spike-2-1d-rom/report.md` | `9e12d25` | *How it was run*, ll. 202–203 | The log is committed: ll. 410–411 |
| About 2 | Table, 2 | `spike-2-1d-rom/check.md` | `7c190b1` | Verdict, ll. 14–15 | — |
| 12 core-hours | Table, 2b | `spike-2b-mouth-terms/brief.md` | `7c190b1` | *Rules of the spike*, l. 309 | — |
| 7.00 | Table, 2b | `spike-2b-mouth-terms/report.md` | `271764f` | *How it was run*, ll. 263–264 | — |
| About 0.8 | Table, 2b | `spike-2b-mouth-terms/check.md` | `3c4d132` | Verdict, l. 18 | — |
| 139.1 compute units; 78.2 T4-hours as the brief counts | Table, 4 | `spike-4-md-calibration/report.md` | `9d404b2` | *The runtimes*, table, ll. 254–262 | The brief counts an L4's hour as 1.5 of a T4's: 22.36 hours are 33.54, l. 259. The check confirms both totals, ll. 45–46 |
| No molecular dynamics | Table, 4 | `spike-4-md-calibration/check.md` | `5c3efe9` | Verdict, ll. 16–17 | The check names no hours |
| 110 T4-hours; 132 compute units; 240 | Table, 4 | `spike-4-md-calibration/brief.md`; `ruling-2.md`, `ruling-3.md` and `ruling-4.md` of the same folder | `7c190b1` | Brief, ll. 66–69; ruling 2, ll. 40–41; ruling 3, l. 30; ruling 4, ll. 14–16 | The figures are not a sum: ruling 2 counts the budget in compute units at the T4's rate, ruling 3 has it as 132, and ruling 4 raises it to 240 |
| About 20 core-hours; 23 | Below the table | `spike-2-1d-rom/report.md` | `9e12d25` | *Departures from the brief*, 1, ll. 254–256 | It rests on the session's word: `check.md`, ll. 100–101 |
| "Twice" | The protocol | Each closed spike's `brief.md` | `7c190b1` | Status, ll. 3–5 | A first draft's review, then the reviewer's second pass |
| "Were to be committed"; "was to be measured once" | The protocol | Each closed spike's `brief.md` | `7c190b1` | *Rules of the spike* | A rule of the briefs. For Spike 2 the check could not confirm that the marks ran once: `spike-2-1d-rom/check.md`, ll. 100–101 |
| Void timing sets taken again; no retake turned a verdict | The protocol | `spike-5c-species-buffer-cost/check.md` | `7c190b1` | Caveat 5, ll. 117–119 | The report at `542fe70`: *Void sets*, ll. 371–382, and ll. 589–590, where the marks of each void set had been seen and all held |
| One thread; one patch | The protocol | Each spike's `brief.md`; `spike-1-adjoint/check.md` | `7c190b1` | *Rules of the spike*; the check, *The process*, ll. 42–45 | The patch is the spike's own repair of the seam: `spike-1-adjoint/brief.md`, ll. 120–125. The fix on `main` is pull request 1033: `docs/code_reviews/pr1033.md` at `854cc02` |

## *Where everything is*

The part holds commits and paths, which are not numbers. Its "four further sources" counts the four
that the brief lists under *The sources*, and its "three faults" the three review notes.

## The stated absences of *What no spike tested*

Rule 4 of the brief lets an entry state that something was not run. Each is shown by a brief or a
report, at `7c190b1` unless a commit is given.

| Stated absence | What shows it |
|---|---|
| Spike 4 leaves out KCl, 2 M, Madrid-2019 in bulk, a salt solution's viscosity and a protein wall | `spikes/spike-4-md-calibration/brief.md`, *What the pilot leaves out*, ll. 359–363, against the overview's list, `00-overview.md`, l. 102 |
| The coupled flux was not run across the blend band | `spikes/spike-5b-coupled-flux/brief.md`, ll. 85–86, against the overview's list, l. 103 |
| The coupled flux was not run in log-concentration variables | `spikes/spike-5b-coupled-flux/brief.md` names no case or mark under `numerics.log_variables`; Spike 5a's log branch serves its own model on the sharp wall alone, `spikes/spike-5a-consistent-pair/brief.md`, ll. 57–60 |
| No 3D mesh was solved | `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, *For `NUM-22`*, ll. 434–436 |
| Further species, the buffer and the adjoint ran on v1 alone in the mode `none` | `spikes/spike-5c-species-buffer-cost/brief.md`, Part I, l. 31, and Part II, l. 74; it "does not depend on Spike 5b", ll. 16–17. `spikes/spike-1-adjoint/brief.md`, *The case*, ll. 129–132, and *Outside this spike*, ll. 82–85 |
| The references of Spikes 2, 2b and 3 ran on v1 alone | `spikes/spike-2-1d-rom/brief.md`, ll. 30–32; `spikes/spike-2b-mouth-terms/brief.md`, ll. 124–125; `spikes/spike-3-open-pore-route/brief.md`, ll. 36–38. Each names the validated `epnp-ns` and neither the consistent model nor the coupled flux |
| The coupled flux's cost mark, T4, left out the streamline term alone | `spikes/spike-5b-coupled-flux/brief.md`, mark T4, l. 177: its modes are `none` and `slcw`. The spike's `results/runs.csv` at `08427d0` holds median step times under `sl`, though not under T4's conditions |
| Which spike builds on which | `spikes/spike-5b-coupled-flux/brief.md`, ll. 13–16; `spikes/spike-5c-species-buffer-cost/brief.md`, ll. 14–17; `spikes/spike-2b-mouth-terms/brief.md`, ll. 58–60 and l. 189; `spikes/spike-4-md-calibration/brief.md`, ll. 164–166 |

The report holds no sentence marked *The writer's reading:*. Every statement under *What it means
for the replan* repeats a source.

## The findings beside the questions

| Statement of the front part | What shows it |
|---|---|
| A seam at a pore's mouth named as an electrode, fixed by pull request 1033 | `docs/code_reviews/pr1033.md` on `main` at `854cc02`, title and finding 1; found in `spikes/spike-1-adjoint/brief.md`, ll. 120–125, and `spikes/spike-1-adjoint/check.md`, ll. 116–120 |
| Spike 1's own repair of the seam, given in *How the spikes were run* | `spikes/spike-1-adjoint/brief.md`, ll. 120–125: "The rules below repair it on the spike's branch"; `docs/code_reviews/pr1033.md` on `main` at `854cc02`, the fix on `main` |
| An uncompiled cell-Péclet diagnostic, fixed by pull request 1031 | `docs/code_reviews/pr1031.md` on `main` at `854cc02`, title and *Checked and found true*; found in `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 213–214, and its `check.md`, ll. 96–97 |
| An uncaught error for a species missing from the corrections file, fixed by pull request 1032 | `docs/code_reviews/pr1032.md` on `main` at `854cc02`, title and *Checked and found true*; found in `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, ll. 304–305 |
| The wall-distance gate refuses `epnp-ns` with its wall corrections on a coarse mesh of Spike 5b's pore | `spikes/spike-5b-coupled-flux/ruling-1.md`, *A finding beside the spike*, ll. 56–61 |
| v1's gate cannot state a concentration of zero | `spikes/spike-5c-species-buffer-cost/check.md`, ll. 29–30 |
| v1's update test and damping do not see a species far below the salt | `spikes/spike-5c-species-buffer-cost/report.md` at `542fe70`, *For step 1 of Phase A*, ll. 410–411 |
| The electrolyte note's correction of 23 December 2026 | `first-principles-electrolyte-models.md`, ll. 240–255 |
| The multiscale note's guess of 0.3; the report takes 0.2 | `spikes/spike-3-open-pore-route/report.md` at `87110b6`, *What the result means*, l. 374; the guess itself: `spikes/spike-3-open-pore-route/brief.md`, ll. 18–19 |

## Left out under mark R3

Mark R3 lets a caveat, an item not checked or a limit be left out where it changes no verdict, no
number of the report-out and no statement on the replan. Ruling 2 of the report-out adds a second
test: with the limits on length gone, an item stays out only where a planner would also not use it.
A spike's section says how many it leaves out, and each is listed here with its reason.

**Spike 5a.** Nothing is left out.

**Spike 5b.** Two caveats, two items not checked and one limit.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| Caveat 5: the account of the manifest hashes is incomplete, because every manifest hash changes from run to run | `check.md`, ll. 69–71 | The check itself says that no number depends on it; it is a point of the record |
| Caveat 3: T4 cannot be recomputed from what was first committed | `check.md`, ll. 63–65 | The raw step times are committed since, by the report, ll. 567–569, and T4 holds in both runs |
| Not checked: the momentum row was compared by the identity of the code and by C⁺'s stored flow | `check.md`, ll. 90–91 | The section's numbers are of the fluxes, the iterations and the step's time |
| Not checked: the session's `checks.py` and `profile_step.py` were read and not rerun | `check.md`, ll. 91–92 | The checker ran checks of its own on the law and the stabilisation, ll. 18–30 |
| Limit: the flow terms of the mode `reference` were left out | `report.md` at `08427d0`, l. 463 | The brief set them outside the spike, and the plan rests on the transport rows' operators |

**Spike 5c.** One caveat.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| Caveat 4: some timing sets are kept as summaries alone | `check.md`, ll. 114–116 | Each ratio the section quotes can still be recomputed from the medians, by the report, ll. 586–587; it is a point of the record |

**Spike 3.** Two smaller points of the session's answer.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| The margin at 0.3 depends on the quadrature: 0.499 and 0.508 kT by a cubic spline, where the check quotes 0.502 and 0.510 | `report.md` at `87110b6`, ll. 562–566; `check.md`, ll. 75–76 | Every reading leaves 0.3 undecided, and the plan takes 0.2 either way |
| The screening length in the routes is the classical one, 0.542 nm, where the model screens over 0.599 nm | `report.md`, ll. 571–575 | Henry's function falls by 0.3 to 1.2 %, far less than the error of the charge's part |

**Spike 2.** One limit.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| "No exploratory variant is reported" | `report.md` at `9e12d25`, *Limits*, ll. 302–304 | The report's later section supersedes it, ll. 358–360: the total-current variant is its one exploratory variant, and the section gives it under caveat 2 |

**Spike 2b.** Two findings and five further points. Ruling 1 of the report-out names what mark R3
reads for this spike.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| Finding 5: the share of designs too high in the flow is 45 % and 24 % by magnitude, where the report had 47 % and 40 % | `check.md` at `3c4d132`, ll. 89–92; `report.md` at `271764f`, ll. 450–453 | The section quotes no share of the flow, and the check says that no mark is touched |
| Finding 6: four of the 72 sweeps had run when the scorer's layout last changed | `check.md`, ll. 93–95; `report.md`, ll. 454–458 | The change moved one printed mean, and no value of the new reference had been scored |
| Part of finding 3: W2's recall of 0.90 is not an accident of ties, rounding, the seed or the median | `check.md`, ll. 79–82 | It confirms the registered number and qualifies nothing. The second reading of admission, from the same finding, is given |
| Part of finding 2: W1 also loses the best design at 0.02 M and is covered by the same near-best design | `check.md`, ll. 77–78 | W1's class does not turn on it: without it W1 passes M4 at 0.95, and the plan does not take W1 |
| The trials with a random error, the checker's and the session's | `check.md`, ll. 100–107; `report.md`, ll. 411–415 | The section gives the classes by the error in the rule, which the trials support |
| The clamp on each ion's concentration, which the brief does not mention | `check.md`, ll. 28–31; `report.md`, ll. 464–470 | The models and the 2D reference apply the same clamp, and it moves the conductance by at most 0.52 % |
| "None infeasible" is a statement about these sweeps with the program's fallback to a cold start: one design fails the positivity gate from cold and solves in a sweep of the charge | `check.md`, ll. 109–114; `report.md`, ll. 471–474 | No class counts an infeasible design, and a start does not move a converged answer |

**Spike 1.** One caveat.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| Caveat 5: one sentence of the report claimed too much, because a shared function was edited after the marks | `check.md`, ll. 91–94 | Gradients run again equal the stored ones, so nothing moved |

**Spike 4.** Three of the check's smaller points. Its ten findings, its items not checked and the
limits of the spike's *What this pilot does not show* are all given.

| Left out | Place in the source | Why it changes nothing, and why a planner would not use it |
|---|---|---|
| W2′'s profile of Na⁺ has a small earlier peak that the registered smoothing removes, and its main minimum is flat from 0.55 to 0.60 nm | `check.md` at `5c3efe9`, ll. 127–130 | The distortion runs from about 0.34 to 0.31 there, far above the threshold, and finding 2 gives how the class depends on the distance |
| Three small departures, which the report first did not list and now does | `check.md`, ll. 131–133 | Finding 10 gives the timings' 60 seconds; the others are points of the record |
| A hand-run of model M at 1 mol/kg before G1 overlapped the commit of the analysis | `check.md`, ll. 134–136; `report.md` at `9d404b2`, ll. 274–276 | The check finds nothing that shows it steered a choice |

The writer read *caveat* as an entry under a check's heading *The caveats* or *Caveats*. A check's
*Smaller points* are carried only where a section needs them.

## Where sources disagree

| Matter | The two readings | What the report does |
|---|---|---|
| Spike 5a: C's spread as a share of the decrement's contribution | 20 to 30 % in `check.md`, l. 59; 22 to 30 % in the report, l. 418 | States both; the overview quotes neither |
| Spike 5b: the cost of a step | 1.66 and 1.92 in the report's first table; about 1.2 to 1.4 after the check | Uses the corrected range, as the overview does, and labels the first as withdrawn |
| Spike 5b: the error of the analytic wall distance in the reservoirs | 0.055 and 0.16 nm in the report, ll. 595–596; 0.06 and 0.19 nm in `check.md`, ll. 78–79 | Quotes neither |
| Spike 5c: the wording of Part II's verdict and of the author's ruling | "Not sound, by the brief's rule" and "Sound." in the report; "not sound, as registered, on Q3 alone" and "Sound for planning" in `check.md` | Follows the brief's table: both verdict wordings, and the check's wording of the ruling |
| Spike 5c: which quantity shows a plateau | Q1's error in `check.md`, caveat 7; Q6's gap in the report, ll. 626–629 | Gives the session's reading, which the parent session takes, and says that the cause is open |
| Spike 5c: how often the repeats were raised | Once in the report, l. 380; three times in its later section, ll. 589–590 | Gives the corrected count |
| Spike 5c: the bootstrap on K1's finest mesh | 2.29 to 2.98 in `check.md`, l. 102; 2.27 to 2.99 in the report, l. 543 | Quotes neither |
| Spike 5c: the commit of the report | `faf7ccc` in `check.md`, l. 5; `542fe70` in the report-out's brief | Reads `542fe70`, as the brief orders. The branch's head, `c4f5322`, adds a measures log alone |
| Spike 3: the landscape's error at 0.3 by a cubic spline | 0.502 and 0.510 kT in `check.md`; 0.499 and 0.508 kT in the report | Left out under mark R3; every reading leaves 0.3 undecided |
| Spike 3: the verdict's words | A table of crossovers in the report; a sentence in the overview | Quotes the overview's sentence, as the brief orders, and gives the table beside it |
| Spike 1: the cost of a gradient | 0.40 of a damped solve in the marks; 0.67 of an undamped one in `check.md` | Gives 0.40 as the mark's number and 0.67 as the check's number for an optimiser |
| Spike 1: the rule control for the flow at 1 M | 2 × 10⁻⁶ in `check.md`, l. 103; 1.6 × 10⁻⁶ in the report, l. 529 | Quotes neither |
| Spike 2: the name of the failure's cause | "The access term of an uncharged pore" in the report; the brief's ion-by-ion mouth term in `check.md` | Uses the check's, and labels the first as withdrawn |
| Spike 2: whether the mouth term is a fault | "A fault of the brief" in `check.md`, caveat 1; a choice, in the report; a second fault of the same series in Spike 2b's brief, ll. 49–54 | States all three and the parent session's wording, which the overview's row follows: the brief's mouth term, "ion by ion with no conduction by the double layer near the mouths". The check says of the session's reading that the evidence supports it and does not prove it |
| Spike 2: the pooled ρ of the conductance in the overview's row | "Above 0.99" in `00-overview.md` at `7c190b1`, l. 117; 0.938 and 0.874 in the report, ll. 49 and 61 | Gives the report's numbers. The parent session corrected the row at `d266786`: the transport number and the flow are above 0.99 |
| Spike 2: the bootstrap interval of the total-current variant | 0.156 to 0.252 in `check.md`; +0.158 to +0.253 in the report | Quotes neither |
| Spike 2b: when the level of 0.8 was fixed | After the scores, in the first text of `check.md`; before any solve, in the report, ll. 504–508 | Uses the report's, which the check has taken up, ll. 166–170, with the check's caveat that the level was chosen with Spike 2's scores in view |
| Spike 2b: the share of designs whose conductance W2 gives within 20 % | 98 % at 1 nm and above in `check.md`, l. 137; more than 20 % off for 2 % there and for 9 % of the whole set in the report, ll. 153–154; 97.5 % and 90.6 % by the report-out's checker, in `report-out/ruling-2.md` at `2125b12` | Gives the report's shares and the check's 98 %; the checker's own counts are not quoted |
| Spike 2b: the count of best designs that W2 keeps | 18 of 20 in the report's *In brief*; 17 and one near-best design in `check.md` and the report's last section | Uses the corrected count and labels the first as withdrawn |
| Spike 2b: whether every class holds at the measured error | "At that size every class holds" in the report, ll. 190–191; nothing passes, in `check.md` and the report's last section | Uses the corrected reading; the first sentence is not quoted |
| Spike 2b: the trials with a random error | 63 and 87 in `check.md`, 70 and 90 in the report; 47 in `check.md`, 54 and 59 in the report | Left out under mark R3 |
| Spike 4: three densities and model O's conductivity at 0.1 mol/kg | 1033.0, 1001.0 and 1001.0 kg/m³ and −18 % in the report at `e2bf778`; 1032.7, 1001.2 and 1000.7 and −17 % in `check.md`, ll. 123–126 | Follows the check. The report was corrected at `9d404b2`, and the two agree |
| Spike 4: when the two runtimes were lost | 19 to 37 minutes after the last call in the report at `e2bf778`; 18.7 to 63.6 and 18.8 to 36.6 in `check.md` | Follows the check, as the report does at `9d404b2` |
| Spike 4: the friction share at 1 mol/kg | "Somewhere between 0.1 and 0.3" in the report at `e2bf778`; 0.00 to 0.19 and 0.18 to 0.32 in `check.md` | Follows the check, as the report does at `9d404b2` |
| Spike 5c: the overview's rounding | 1.6 and 2.3 in the overview for 1.49 to 1.56 and 2.24 to 2.33; "about 2.8" for 2.70 and 2.83 | Gives the report's numbers. The overview's roundings are not quoted |

## Departures from the brief

1. **The verdict leads each section in a line of its own,** before *The question*. The brief fixes
   the order of a section's parts and also asks, in rule 6, that the verdict come first. The verdict
   is repeated in bold under *The result*.
2. **The four animations have captions in the report,** beside the static figures', so that the
   author approves their wording with the text. The interactive figures have captions in
   [figures.md](figures.md) alone, because they draw the same tables as the static ones.
3. **Spike 4's section gives each ruling** by its date and what it decides, as it did while the
   section was an open slot.
4. **The row *v1's own phases* names its verdicts by reference** to the rows of Spikes 1 and 3.
5. **Counts of words include headings and bold labels,** which is stricter than mark R5 asks.
6. **No sentence is marked *The writer's reading:*.** The writer drew no consequence that a source
   does not state.
7. **Spike 2b's `check.md`, its row of the overview and ruling 1 are not on this branch.** They are
   read on `claude/festive-allen-gqh2w1` at `3c4d132`, as the brief orders, so the report's links to
   them resolve only once this branch and that one meet.
8. **In Spike 2b's section the classes stand in the table of *The result*,** in bold and in their
   registered words, and not a second time in the sentence above it. The lead gives them in full.
9. **Rulings 2 and 3 of the report-out replace mark R5.** No part but the front part has a limit.
   The whole stays under 17,000 words, counted as before, and the front part under 2,000. The
   rulings are read on `claude/festive-allen-gqh2w1` at `2125b12` and `5611c7b`.
10. **The front part has a sub-part *The author's rulings*.** By ruling 3 the table's column holds
    the rulings that bear on a verdict, with their words and dates, and the sub-part holds every
    ruling and what it settles. Its last paragraph says how two costs of the front part relate.
11. **In Spike 5c's section three parts of the fixed order are divided by the spike's Parts I to
    III:** *The result*, *What the independent check found* and *What it means for the replan*. The
    order of the section's parts is the brief's.
12. **Spike 2b's *Rulings* also gives the author's answer at the brief's approval,** "Keep Spike 2's
    mark", because the tolerant admission stands outside the verdict by it.
13. **The sub-part *What the spikes found beside their questions* is a section of its own,** after
    Spike 4's, where the brief has it in the front part. Not a word of it changed. The front part
    stood one word under its ceiling of 2,000, and Spike 4's row and its two decisions needed the
    room.
