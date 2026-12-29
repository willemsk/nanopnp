# Phase 6 plan: the record

The amended text of [the Phase 6 plan](phase-6-library-foundations.md), quoted as it stood before each amendment
restated it to its current scope (§8.2.16 R4). Read it on demand; the plan states what holds now. A later amendment
appends a dated section below.

**Status: a record of replaced text, last added to on 30 November 2026 (RUL-P6.19-1 to RUL-P6.19-4); it states nothing that holds now.**

---

## Amended 22 November 2026 (§8.2.50 AZ8)

At WP6.01's plan the author ruled that the three platforms are checked on a branch only at a phase's close. The
WP6.01 entry read:

> Name the failing test and the stall with per-test names and a timeout; fix both. A dispatch of `ci.yml` on the branch
> shows the three legs before the merge, which a pull request's CI does not; `/np-ship` reads the last full run and stops
> on a red leg.

Open decision 4 read:

> | 4 | Whether a pull request's CI runs the Windows leg | WP6.01's plan |

## Amended 22 November 2026 (§8.2.50 AZ9 to AZ12)

At WP6.02's plan the author ruled what the reading limit counts, its baseline, that nothing leaves the rulings'
history, and that closed items move to archives. The WP6.02 entry read:

> `usage.py` extended to measure what a session reads before its first edit, and its baseline; `prompt-audit` over
> `CLAUDE.md` and `.claude/`; the reading limit and what leaves the history, put to the author; then the decisions
> register, the review register, the history and a plan's length. Its Outcome lists what it found outdated, for the
> rescoping round. Both cleanup packages run on Fable 5.2 (AY7).

Open decision 2 read:

> | 2 | The reading limit; what may leave the history; the baseline's transcripts | **Author**, at WP6.02's plan (AY8) |

The row of *What the author supplies* read:

> | The reading limit; what leaves the history | WP6.02's plan | The cleanup proposes and waits; nothing is deleted |

## Amended 22 November 2026 (§8.2.50 AZ15)

At WP6.02's review the author ruled that the reading limit binds only the first window of an `/np-implement`
session. The WP6.02 entry read:

> *Delivered 22 November 2026.* [The plan](wp6.02-the-cleanup-measure-audit-records.md). Live: AZ13's limit from WP6.03's merge; its Outcome's outdated list.

The end of open decision 2 read:

> inside WP6.02 from the baseline: 6,500 words for a fresh `/np-implement` window, 2,500 for a phase plan (AZ13, AZ14) |

## Amended 23 November 2026 (§8.2.50 AZ18 to AZ21)

At WP6.03's plan the author ruled the limit's number again, confirmed the Copilot host's tag, and put the implementing
and the shipping model to each plan's proposal. The WP6.03 entry read:

> The audit's changes to the instructions; the host's files and rules removed, findable by the author's tag. Done when a
> fresh package session starts under the limit, which then stands in §8.4.4.

The end of open decision 2 read:

> At WP6.02's review: the limit binds the first window of an `/np-implement` session (AZ15) |

Open decision 3 read:

> | 3 | The Copilot tag's name | **Author** confirms at WP6.03's plan (AY5) |

The first row of *What the author supplies* read:

> | The tag on the last commit that holds the Copilot host | WP6.03 | The session prints the command and the hash |

The live line of the WP6.02 entry read:

> Live: AZ13's limit, which binds a session's first window (AZ15), from WP6.03's merge; its Outcome's outdated list.

## Amended 23 November 2026 (§8.2.51 BA4, BA8, BA10 to BA13; §8.2.52 BB1, BB2)

At the rescoping round the author kept Phase 6's drafted content in about ten packages, placed the ground-up review
first and made the axis fix firm; at `/np-plan amend 6` the author ruled that the rulings on the review come before the
axis fix, and that the review designs for the whole program. The Status line read:

> **Status: in progress. Delivered: WP6.01, WP6.02, WP6.03. WP6.01 to WP6.03 as planned on 22 November 2026; then a rescoping round; WP6.04 to WP6.18 provisional until it rules (§8.2.50). Release: v0.7 (`v0.7.0`).**

The entry of the rescoping round read:

> ### The rescoping round (AZ7)
>
> After WP6.03 merges. Open: every requirement of §3, each tool and phase of §8.1, and v1.0's content (OPN-08). It reads
> the cleaned-up records, WP6.02's Outcome, the survey and Phase 5's measured cost, and confirms or reopens AZ1 to AZ6.

The provisional packages read:

> Each waits on the rescoping round; none is planned before it.
>
> | Package | Scope |
> |---|---|
> | WP6.04 | One base for every library error, carrying its case path and file |
> | WP6.05 | A typed run record with one reader |
> | WP6.06 | One catalogue of quantities and units |
> | WP6.07 | Fields with their order, read by the cell's own basis, written by the library |
> | WP6.08 | The definitions' evaluator on arrays |
> | WP6.09 | The results file and its facade |
> | WP6.10 | The shell's numbers into the library |
> | WP6.11 | `Project` split; stages take their upstream |
> | WP6.12 | One registry shape, switches as data, the dead code |
> | WP6.13 | The model's open terms, each measured first; forces share the weak form's terms |
> | WP6.14 | The tolerances argued |
> | WP6.15 | The exports |
> | WP6.16 | The refusals reworded |
> | WP6.17 | The speed-up |
> | WP6.18 | The close: the report and `v0.7.0`; `/np-ship phase 6` ships it |

The first fact of the codebase read:

> - **The Windows leg is red.** `ci.yml`'s `platforms` job has not finished on Windows since 10 November.

The rows of the design decisions on the rescoping and the order read:

> | Rescoping | `/np-plan project` after WP6.03; `/np-plan amend 6` then plans the rest | It reads cleaned-up records; nothing is built for a scope that may be dropped (AZ7) |
> | Order, as drafted | Windows, cleanup, restructure, equations, exports, rewording, speed-up, close | A step that moves no number is reviewed alone (AY3, AY4; AZ4) |

Open decisions 1, 2, 5 and 6 read:

> | 1 | This round's seven rulings | **Settled by the author, 22 November 2026** (AZ1 to AZ7) |
> | 2 | The reading limit; what may leave the history; the baseline's transcripts | **Settled by the author, 22 November 2026**: project text in words, six recent packages, nothing leaves, closed items archived (AZ9 to AZ12). The limit's number and the phase plan's word target: **settled by the author, 22 November 2026**, inside WP6.02 from the baseline: 6,500 words, 2,500 for a phase plan (AZ13, AZ14). At WP6.02's review: the limit binds the first window of an `/np-implement` session (AZ15). At WP6.03's plan, 23 November 2026: 8,000 words, the plan read whole (AZ18) |
> | 5 | The project's scope, and WP6.04 to WP6.18 with it | **Author**, at the rescoping round (AZ7) |
> | 6 | What AM2's "moves one of them" means, and the drift that stops the re-pin | **Author**, at WP6.13's plan, before any measurement |

The first two rows of *What the author supplies* read:

> | The tag `copilot-host`, pushed after WP6.03's merge | WP6.03 | The ship's report prints the commands and the hash |
> | What to keep, cut and add | The rescoping round | The round proposes from the records |

The last row of the verification table and the head of the completion criteria read:

> | WP6.04 to WP6.18 | — | Set by `/np-plan amend 6` |
>
> **The phase is complete when** (§8.1's gate; criteria 2, 3 and 5 are the rescoping round's to confirm):

Criterion 2 read:

> 2. **VER-62 is unmoved at 10⁻⁸** by every package but the equations'. Prediction: round-off alone. A miss is reverted
>    (G10). The equations package re-pins once, within the bound open decision 6 sets; beyond it the package stops.

The In brief told of the three fixed packages, the rescoping round to come and fifteen drafted packages, at 15, 2 and
75 sessions. The exclusions gave the validation runs to Phase 11, and the end-of-phase report named WP6.13's re-pin
and WP6.17's timings.

The second paragraph of the Context, its risks and its exclusions read:

> `SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are §8.2.49 (AY1 to AY8) and §8.2.50 (AZ1
> to AZ21; AZ8 ruled at WP6.01's plan, AZ13 and AZ14 at WP6.02's item 5, AZ15 to AZ17 at its review, AZ18 to AZ21 at
> WP6.03's plan).
>
> Risks: none is retired; WP6.13 mitigates **RSK-15** (AY6).
>
> Excluded: §5.4.1's interface, Phase 8's round (AZ1); the workbench's foundations and the suites' words, Phase 7; the
> validation runs, Phase 11 (AY6); the structure pipeline's loose ends, Phase 9; a converter for v0.6 runs (AZ5); a
> linear-solver swap (Z6).

The rows of the design decisions on the field reading and the speed read:

> | Field reading | By the cell's own P2 basis, in WP6.07 | v0.7's exports hold the solved field (AZ2) |
> | Speed | No fixed target; thresholds registered in WP6.17's plan | AZ6; M2, Z6 |

The lead of the work packages, and the live lines of the WP6.01 and WP6.03 entries, read:

> WP6.02 takes `v0.7.0-alpha.2`; the close takes `v0.7.0` alone (§8.4.1). Each is about 5 sessions, 3 to 6 agent hours
> and 8 touches (§8.3).
>
> Live: AZ8's ship rule; REV-279 waits for the rescoping round.
>
> Live: the 8,000 words of AZ18 bind every `/np-implement` session's first window (§8.4.4), measured at 7,186; each plan proposes its two models (AZ20, AZ21); the tag `copilot-host` waits for the author's push (AZ19).

## Amended 23 November 2026 (§8.2.52 BB3 to BB5)

At WP6.04's plan the author ruled the review's guard, its report's place and its two models. The In brief's cost and
the Context's rulings read:

> **Cost.** The review: about 9 sessions, 6 to 12 agent hours and 12 times you act.
>
> §8.2.51 (BA1 to BA15) and §8.2.52 (BB1, BB2).

The WP6.04 entry was headed "(BA10 to BA13; BB2)" and opened "*Planned; next.*"; it had no line on the guard, its
report's bullet began "**It delivers one report:**" and marked each difference "keep, change now, change later or
drop", and it closed:

> About 9 sessions, 6 to 12 agent hours and 12 touches. Its plan settles open decision 9.

Open decision 9 read:

> | 9 | How the review guards against reasoning from the program as it is; where its report lives; its two models | **Author**, at WP6.04's plan |

Open decisions 5 and 8, shortened to their rulings to hold the plan's 2,750 words, ended:

> **Settled by the author, 23 November 2026**: the content kept in about ten packages, the ground-up review first, the axis fix firm (BA1 to BA15) |
>
> **Settled by the author, 23 November 2026**: the rulings before the axis fix; the whole program, built and planned (BB1, BB2) |

Open decision 2, shortened for the same reason, read:

> | 2 | The reading limit; what may leave the history; the baseline's transcripts | **Settled by the author, 22 and 23 November 2026**: project text in words, six recent packages, nothing leaves, closed items archived (AZ9 to AZ12); 2,500 words for a phase plan (AZ14); the limit binds the first window of an `/np-implement` session (AZ15) at 8,000 words, the plan read whole (AZ18) |

## Amended 23 November 2026 (§8.2.52 BB6)

At the review of WP6.04's plan the author ruled that the review opens with an interview. The In brief's cost for the
review read "13 times you act"; the WP6.04 entry was headed "(BA10 to BA13; BB2 to BB5)", its guard began "the
author's view;", and it closed:

> About 10 sessions, 7 to 13 agent hours and 13 touches (BB3).

## Amended 24 November 2026 (§8.2.52 BB7)

At WP6.04's ship the author ruled that Fable 5.2 ships the package in the implementing session. Open decision 9 ended:

> blind designs from the program's purpose, then rule by rule; the project's pages; Fable 5.2, then Opus 5.5 (BB3 to
> BB5) |

WP6.04's plan read, in its In brief and its Execution brief:

> **Your call.** Settled today: the guard, the interview, the report's place, and that Fable writes it and Opus checks
> it.
>
> **Implementing session: Fable 5.2, high effort. Ship: Opus 5.5, high effort, in a new session; `NANOPNP_AUTO_SHIP`
> never chains it** (BB5; §8.4.5).

## Amended 24 November 2026 (§8.2.53 BC1 to BC5, BC7, BC10, BC15; §8.2.54 BD1)

At `/np-plan project` the author ruled the ground-up review's proposals: the kernel is built in Phase 6, and the
library's foundations become Phase 7. At `/np-plan amend 6` the author ruled that the packages are numbered in the
order they are built. In every section above this one, and in the quotations below, WP6.05 is the axis package,
which is WP6.06 from this amendment. The plan's title read:

> # Phase 6 (Cleanup and the library's foundations): a library the workbench and the tools can build on

Its Status line read:

> **Status: in progress. Delivered: WP6.01, WP6.02, WP6.03, WP6.04. Amended 23 November 2026 (§8.2.51; §8.2.52): WP6.05, the axis fix, is planned; the rest is provisional until the author rules on the ground-up review (REV-280). Release: v0.7 (`v0.7.0`).**

Its In brief read:

> **What changes.** The next package reviews the program from the ground up: how would it be built if we started over
> today? It designs for the whole program, built and planned, and takes only the paper's physics as given. It changes no
> code. Its report holds the design it would choose, and each difference from today's program marked keep, change now,
> change later or drop, with its gain, risk and cost. You then rule on each proposal. Then comes a small fix for the
> pore's axis, which rounding can lock 0.6 degrees off at a ragged rim. The rest waits for your rulings: about ten
> packages that restructure the library, close the gaps in the flow equations, add exports and speed up the solve.
>
> **Cost.** The review: about 10 sessions, 7 to 13 agent hours and 16 times you act. Your ruling round: 2 sessions and 3.
> The axis fix: 4 sessions, 2 to 4 hours and 6. The rest, if the review changes nothing: 50 sessions, 45 to 90 hours
> and 80.
>
> **What could go wrong.** The review could reason from the program as it is and find it sound: its plan says how it
> guards against that, and a report proposing nothing would show it. It could propose more than one round can rule:
> each proposal carries its cost, so you can rank them. The axis fault stays until you have ruled; it is recorded.
>
> **Your call.** Settled on 23 November 2026: your rulings come before the axis fix, and the review designs for the whole
> plan. Still yours: the rulings on the review's proposals. *Recommendation:* read the report's table of differences
> first.

Its Context read, from its second paragraph to its exclusions:

> Phase 6 answers one question: **can the library be made one sound base, without moving a number, before the workbench
> is rebuilt and three tools are built on it?** Its gate is §8.1's. Since the rescoping round it asks a second one first:
> **given what the program is now, how would it be built if it were started over?** (BA10) Only WP6.04 and WP6.05 are
> firm (BA8, BA11); the [architecture survey](../../../docs/project/architecture-survey.md) shapes the rest.
>
> True of the codebase today:
>
> - **A pore's axis found from its channel can lock off the true one.** `structure/cavity.py` `channel_axis` holds a
>   second fixed point at a ragged rim, up to about 0.6° off, and rounding decides which one it reaches (REV-279).
>   `structure/stage.py` `align` takes that axis only under C1 or `axis: cavity`, and `structure/orient.py`
>   `_channel_line` where no covariance axis stands apart; every walk of VER-62 takes the ring's.
> - **A run's record is an untyped dict.** `pipeline/run.py` `RunResult.write` writes `run.json`; 13 sites parse it raw.
> - **A field carries neither its order nor its log branch.** `post/fields.py` `field_at` reads P2 values linearly;
>   `gui/render.py` `render_fields` writes the fields file.
> - **The shell computes numbers at 12 sites**, among them `gui/render.py` `render_charge_elements`.
> - **A switch is code.** `physics/models.py` `SWITCHES` is a closed tuple; `post/forces.py` `_domain_force` assembles
>   again the terms of `physics/flow.py`.
> - **69 error classes share no base** (`core/errors.py` `classify`).
>
> Risks: none is retired; the equations package mitigates **RSK-15** (AY6).
>
> Excluded: any change of code, and any trial of a design, in WP6.04 (BA13); §5.4.1's interface, Phase 8's round (AZ1);
> the workbench's foundations and the suites' words, Phase 7; the analyte forces, Phase 11, and the validation runs,
> Phase 12 (BA5); the structure pipeline's loose ends, Phase 9; a converter for v0.6 runs (AZ5); a linear-solver swap
> (Z6); a comparison with the published results (BA3).

Its Design decisions read, in part (the rest of the table is quoted at this section's end):

> | Decision | Choice | Why |
> |---|---|---|
> | Order | The review, the author's rulings, a further amendment, the axis fix, then what that amendment plans | A proposal on how an axis is found is ruled before the fix is built (BA11; BB1) |
> | Order of the provisional content | The error base, the restructure, the equations, the exports, the rewording, the speed-up, the close | A step that moves no number is reviewed alone (AY3, AY4; AZ4; BA4) |
> | Field reading | By the cell's own P2 basis, in the fields package | v0.7's exports hold the solved field (AZ2) |
> | Refusals | The base first; the words after the restructure | No refusal is written twice (AZ3) |
> | Speed | No fixed target; thresholds registered in the speed-up's plan | AZ6; M2, Z6 |

The line on tags, the entry of the ruling round, the WP6.05 entry and the provisional packages read:

> WP6.04 takes `v0.7.0-alpha.4` and WP6.05 `v0.7.0-alpha.5`; the close takes `v0.7.0` alone (§8.4.1).

> ### The ruling round on the review (BA11, BA13)
>
> After WP6.04 merges, at `/np-plan project`, since a proposal may move a requirement or a phase. The author rules each
> proposal; a declined one leaves Phase 6 as BA4 has it. `/np-plan amend 6` then confirms WP6.05's entry on the phase as
> the round leaves it, and numbers what is left. About 2 sessions and 3 touches.
>
> ### WP6.05 — The channel's axis at a ragged rim (REV-279; VER-48; BA8; BB1)
>
> *Firm; planned after the ruling round and its amendment (BB1).* It makes a plane's centre robust to a broken tie at a
> ragged rim, and measures 2WCD's channel axis again. From v0.7 a structure with a ragged rim may be given an axis up to
> about 0.6° different from v0.6's, the third exception to AY1's rule that Phase 6 changes no number a user sees (BA8);
> `CHANGELOG.md` says so. VER-48's gate test tilts the wall with the ragged rim again; the perturbed draws read
> `cavity.channel_axis` itself, since the gate's refusal prints 0.01°. The oracle is the axis the test wall is built
> about. §5.2's NOTE on stage 1 takes the new method and 2WCD's numbers. No Tier 3 leg. About 4 sessions, 2 to 4 agent
> hours and 6 touches. Its plan settles open decision 11.
>
> ### Provisional (BA4; BA11)
>
> Each waits on the author's rulings on the review. None is planned or numbered before the amendment that follows them.
> The round's input, in order:
>
> | Package | Scope |
> |---|---|
> | The error base | One base for every library error, carrying its case path and file |
> | The run record and the quantity catalogue | A typed run record with one reader; one catalogue of quantities and units |
> | The fields | Fields with their order, read by the cell's own basis, written by the library; a package of its own |
> | The definitions and the results file | The definitions' evaluator on arrays; the results file and its facade |
> | The shell's numbers | The numbers the shell computes, moved into the library |
> | The library's shape | `Project` split; stages take their upstream; one registry shape, switches as data; the dead code |
> | The model's open terms | Each measured first; forces share the weak form's terms; a package of its own |
> | The tolerances and the exports | The tolerances argued; the field and region exports |
> | The refusals reworded | The stages' diagnostics and the command line's messages |
> | The speed-up | Each cost against a threshold registered first |
> | The close | The report and `v0.7.0`; `/np-ship phase 6` ships it |

Open decisions 6, 7 and 10 to 12 read:

> | # | Decision | Owner and status |
> |---|---|---|
> | 6 | What AM2's "moves one of them" means, and the drift that stops the re-pin | **Author**, at the equations package's plan, before any measurement |
> | 7 | A run above order 2; the speed-up's thresholds; the names after `Project` splits | Their packages' plans |
> | 10 | The review's proposals, which may reopen any ruling | **Author**, at `/np-plan project` after WP6.04 (BA13) |
> | 11 | What §5.2's two limits become if the fix moves 2WCD's measured axis (REV-239) | **Author**, at WP6.05's plan, before the fix is measured |
> | 12 | The provisional packages' numbers and grouping | `/np-plan amend 6`, after the round on the review (BA4) |

The first row of *What the author supplies* read:

> | Item | Needed by | If it does not arrive |
> |---|---|---|
> | Rulings on the ground-up review's proposals | The round after WP6.04 | WP6.05's plan stays unwritten and the rest provisional (BA11; BB1) |

The last two rows of the Verification table, and criteria 2, 5 and 7 with the sentence above them, read:

> | WP6.05 | 1 | VER-48 |
> | The provisional packages | — | Set by the `/np-plan amend 6` after the round |

> **The phase is complete when** (§8.1's gate; criteria 2 and 5 rest on provisional packages and stand as BA4 keeps them
> until the round on the review rules):

> 2. **VER-62 is unmoved at 10⁻⁸** by every package but the equations'. Prediction: round-off alone; WP6.05 moves none,
>    since no walk takes the channel's axis. A miss is reverted (G10). The equations package re-pins once, within the
>    bound open decision 6 sets; beyond it the package stops.

> 5. **Each cost the speed-up names is measured against its registered threshold**, and each one over it is fixed or
>    carried. No factor is predicted (AZ6). **FR-28 has its test.**

> 7. **Each proposal of the ground-up review is ruled by the author or carried with its owner** (BA13); the round's
>    record names each. The phase does not close on one neither ruled nor carried.

Two lines of the End-of-phase report read:

> - VER-62's largest relative drift per walk and platform, and the equations package's re-pin, old against new;
> - the tube's solve time, with its assembly, factorisation and residual shares, before and after the speed-up, and each
>   threshold with its measured cost (stabilisation mode named);

The first paragraph of its Context read:

> `SPECIFICATION.md` governs; identifiers here are pointers, and the rulings are §8.2.49 (AY1 to AY8), §8.2.50 (AZ1 to
> AZ21), §8.2.51 (BA1 to BA15) and §8.2.52 (BB1 to BB6; BB3 to BB6 ruled at WP6.04's plan). The text each amendment replaced is in
> [the record](phase-6-record.md).

Three more rows of its Design decisions read:

> | The ground-up review | WP6.04, delivered: a report and no code; everything open but §4's physics | The survey took every constraint as given; after the restructure the answer could no longer shape it (BA10 to BA13) |
> | What the review designs for | The whole of §3, what is built and what is planned up to v0.13 | The tools stay before validation, so the design must carry them (BA1; BB2) |
> | Old runs | Refused by schema, never converted | AZ5; F4 |

The WP6.04 entry read:

> ### WP6.04 — The ground-up review (BA10 to BA13; BB2 to BB7)
>
> *Delivered 24 November 2026.* [The plan](wp6.04-the-ground-up-review.md). Live: each verdict of the report is a
> proposal until the ruling round (BA11, BA13); REV-280 holds the proposals and REV-281 to REV-287 seven questions
> for a trial; AZ1 to AZ6 and BA1 to BA9 hold until the round rules (BA4).

The settled rows of its Open decisions, which the plan now holds as one row, read:

> | 1 | §8.2.50's seven rulings | **Settled by the author, 22 November 2026** (AZ1 to AZ7) |
> | 2 | The reading limit; what may leave the history; the baseline's transcripts | **Settled by the author, 22 and 23 November 2026** (AZ9 to AZ12, AZ14, AZ15, AZ18; §8.4.4) |
> | 3 | The Copilot tag's name | **Settled by the author, 23 November 2026**: the git tag `copilot-host` (AZ19) |
> | 4 | Whether a pull request's CI runs the Windows leg | **Settled by the author, 22 November 2026**: no; the three platforms at the close alone (AZ8) |
> | 5 | The project's scope, and Phase 6's packages with it | **Settled by the author, 23 November 2026** (BA1 to BA15) |
> | 8 | What comes first after the review; what the review designs for | **Settled by the author, 23 November 2026** (BB1, BB2) |
> | 9 | How the review guards against reasoning from the program as it is; where its report lives; its two models | **Settled by the author, 23 November 2026**: blind designs from the program's purpose, then rule by rule; the project's pages; Fable 5.2 writes and ships (BB3 to BB5, BB7) |

Criteria 4 and 8, which are now criteria 4 and 10, read:

> 4. **A fresh package session starts under the reading limit** (`usage.py`). A miss continues the cleanup; the limit is
>    re-ruled only before a measurement.

> 8. **The wall with a ragged rim recovers its known axis to VER-48's 10⁻⁶ rad** on every perturbed draw, and on the three
>    platforms at the close. Today 3 of 8 draws lock 0.22° to 0.62° off (REV-279); prediction: none locks. A draw that
>    still locks is investigated, and the tolerance stands. **2WCD's channel axis is measured again** against its
>    0.0073 nm. Prediction: unmoved within VER-48's 10⁻⁴ nm if none of 2WCD's planes holds a split tie, which WP6.05's
>    plan measures first. A move, of it or of the farthest centre's 0.0148 nm, amends VER-48 and §5.2's NOTE in the
>    fix's commit and goes to the author with the two limits (open decision 11).

One more line of the End-of-phase report read:

> - the ragged-rim wall's axis over its perturbed draws, and 2WCD's channel axis against 0.0073 nm (WP6.05);

The entries of WP6.01 to WP6.03, which the plan now holds as rows of one table, read, with WP6.01's line already
naming REV-279's package by its new number:

> ### WP6.01 — The Windows leg (REV-277; AY4)
>
> *Delivered 22 November 2026.* [The plan](wp6.01-the-windows-leg.md). Live: AZ8's ship rule; REV-279 is WP6.06's.
>
> ### WP6.02 — The cleanup: measure, audit, records (REV-271, REV-272; AY8; AZ9 to AZ17)
>
> *Delivered 22 November 2026.* [The plan](wp6.02-the-cleanup-measure-audit-records.md). Live: the limit of AZ13 and AZ18, which binds a session's first window (AZ15); its Outcome's outdated list.
>
> ### WP6.03 — The cleanup: instructions, the Copilot host retired (AY5; AZ18 to AZ21; REV-166 to REV-168, REV-278)
>
> *Delivered 23 November 2026.* [The plan](wp6.03-the-cleanup-instructions-copilot-host.md). Live: the 8,000 words of AZ18 bind every `/np-implement` session's first window (§8.4.4), measured at 7,186; each plan proposes its two models (AZ20, AZ21); the tag `copilot-host` is pushed (AZ19).

The last row of its Design decisions, dropped with the rows on old runs and speed as each is held by its ruling, read:

> | Restructuring beyond a plan | Allowed while the push gate passes; never in WP6.04 | BA7, BA13, BA14 |

## Amended 24 November 2026, at WP6.05's plan (§8.2.54 BD2 to BD6)

WP6.05's plan checked BC10's three facts, and the author ruled the orchestrator's shape, the reading limit's count,
the count of pushes, the package's two models and the command's name. The entry of WP6.05 read:

> ### WP6.05 — The orchestrator (BC10, BC15)
>
> *Planned by scope; next.* One session that the author starts carries a package: it hands the plan, its review, each
> stretch of the implementation and the ship to a sub-agent with an empty context, and brings the author the rulings,
> the plan's approval and the merge. The three commands stay, and a ruling round stays a session of its own.
>
> It first checks three facts: that the commit gate runs inside a sub-agent, that a sub-agent can start its own, and
> that it can put a question to the author. If one fails it builds separate sessions. It counts how many of the last
> 100 pushes a safe path rule for the browser tests would have skipped, and applies the rule above a third; a pull
> request's CI still runs every browser test. §8.4.4 and §8.4.5 change with it, and §7.6 if the count passes. Its plan settles open decision 13.
> About 5 sessions, 3 to 6 agent hours and 8 touches.

The In brief's first risk read:

> **What could go wrong.** The helpers may be unable to run the commit checks or to ask you a question: the first
> package tests that first, and falls back to separate sessions.

Open decisions 13 and 17 read:

> | 13 | What the reading limit counts once an orchestrator carries a package | **Author**, at WP6.05's plan, before any measurement (AZ18; criterion 4) |
> | 17 | Helpers inside one session or separate sessions; the browser tests chosen by path | WP6.05, by its three checks and its count (BC10, BC15) |

The first row of *What the author supplies* read:

> | What the reading limit counts under the orchestrator | WP6.05's plan | The plan waits; nothing is measured against a limit not ruled |

Criterion 4 ended "counted as open decision 13 rules", and criterion 11 ended:

> hours and touches** (BC10). A fact that fails builds separate sessions; a package it cannot carry goes back to
>     the three commands.

## Amended 26 November 2026, at WP6.08's plan (§8.2.59 BI1, BI2)

WP6.08's plan checked BC3's claim at its source, and the author ruled that six settings are stored, three beyond the
entry, and that the numbers are held in the reference environment alone. The entry of WP6.08 read:

> ### WP6.08 — The guard numbers (BC3)
>
> *Planned by scope.* Reference numbers for the switches off their default: PHY-23's terms, the log branch and NUM-14's
> mode. It first checks that VER-62's walks cover the default switches alone, and stores only what is missing. The numbers are recorded once, on this package's tree, on which VER-62 passes and which
> no kernel package has touched. They are a regression reference with no independent oracle, reproduced to 10⁻⁸
> relative as VER-62's are, each with its stabilisation mode; a later change to one is a re-pin by ruling (G10). It
> changes no physics. Its plan settles open decision 14; this plan's input is that the nightly run holds them (BA14). About 3 sessions, 2 to 3 agent hours
> and 4 touches.

Of the code, *Context* read:

> - **VER-62's stored numbers cover the default switches alone**: the review's claim, not checked at its source
>   (§8.2.53); WP6.08 checks it first.

Open decision 14's owner read "WP6.08's plan (BC3)", the verification table's row for WP6.08 read "VER-62's walks with
the switches off their default; the identifier is open decision 14", and criterion 12 ended:

> Prediction: the walks cover the default switches alone; if not, WP6.08 stores only what is missing.

## Amended 26 November 2026, at WP6.09's plan (§8.2.60 BJ1 to BJ3)

WP6.09's plan read the entry against the code: example 01's walk already solves the coupled model at its validated
default. The author ruled that the prototype rebuilds every path of that model and reports all thirteen stored walks,
that the 3D benchmark is priced from a bounded trial, and that the prototype lives on a branch of its own. The entry
of WP6.09 read:

> ### WP6.09 — The kernel's design (BC2, BC5)
>
> *Planned by scope.* A design page and a throwaway prototype. The page states the term, a correction as a coefficient
> that terms share, the rule that binds terms (PHY-08), each flux integrated once, the nine names of `physics/` the
> workbench reads, how an installed package registers, and §5.4.1's interface (MOD-10; AZ1). The prototype rebuilds the
> simplest model from terms. The package reports whether example 01's walk of VER-62 holds to 10⁻⁸, with the commit
> that holds the prototype, the command and the stabilisation mode, so the run can be repeated; the tree it merges
> holds none of the prototype's code. It proposes the kernel's packages and their Tier 1 and Tier 2
> tests (FR-40), and prices the benchmark that solves VER-13 or VER-17 on a coarse 3D mesh (BC5). The page is a
> proposal until the round below, which rewrites ADR-005, §5.4 and §5.5. About 5 sessions, 3 to 6 agent hours and 8
> touches.

The verification table's row for WP6.09 read "Example 01's walk of VER-62 on the prototype, reported with its commit
and command", criterion 5 ended at "(BC2).", and the end-of-phase report asked for "the prototype's drift on example
01's walk".

## Amended 27 November 2026 (§8.2.62 BL1 to BL10)

At `/np-plan amend 6`, after WP6.09 merged, the author ruled the kernel's design: the more modular structure before a
held number, a stored number re-pinned once its move is explained, three kernel packages, two benchmarks in 3D with the
flow there priced, the wind reading every drift, no term naming the backend, the log branch a case key, one registrar,
the 3D packages before the installed packages, and no target for the author's touches. The amendment numbered WP6.10
to WP6.16, folded the entries of WP6.05 to WP6.09 into the table of delivered packages, and restated the criteria. The
status line read:

> **Status: in progress. Delivered: WP6.01, WP6.02, WP6.03, WP6.04, WP6.05, WP6.06, WP6.07, WP6.08, WP6.09. Amended 24 to 26 November 2026 (§8.2.53; §8.2.54; §8.2.56 BF10; §8.2.59; §8.2.60): WP6.06 to WP6.09 are numbered in build order; the kernel's packages, the installed packages and the close are provisional until the author rules the kernel's design. Release: v0.7 (`v0.7.0`).**

The In brief read:

> **What changes.** First comes a package that changes how a package is carried: one session that you start hands the
> plan, its review, the building and the shipping to fresh helpers, and comes to you only for rulings, the plan's
> approval and the merge. It is tried on the next two packages: the fix for the pore's axis, which rounding could lock
> about one degree off, and stored reference numbers for the model's optional switches. Then a design package writes how the physics will be rebuilt from small
> registered terms, with a throwaway prototype. You rule that design; only then are the kernel's packages planned.
> Packages are numbered in the order they are built.
>
> **Cost.** About 43 sessions, 26 to 49 agent hours and 66 times you act, at today's rates. Your ruling round on the
> design adds about 2 sessions and 3.
>
> **What could go wrong.** A helper cannot ask you a question or start its own helper, so the session you start does
> both; the next two packages show whether that holds. The prototype may miss the stored numbers: that comes
> to you before any kernel package is planned. The kernel is checked in full only at its last package, so a moved
> result may be found late; the nightly run would show it. Its size is a draft count that the review found low.
>
> **Your call.** Do you approve this amendment, by merging its pull request? Yours later: the kernel's design,
> and the target for how often a package needs you. *Recommendation:* approve; it departs from none of your rulings.

The question the phase answers, the list of what is true of the codebase, and the exclusions read:

> Phase 6 answers one question: **can the physics be rebuilt from registered terms, without moving a number, before the
> library's foundations and the workbench are built on it?** Its gate is §8.1's.
> [The ground-up review](../../../docs/project/ground-up-review.md) is delivered and ruled (§8.2.53).
>
> True of the codebase today:
>
> - **A pore's axis found from its channel holds at a flat rim** (WP6.06; REV-279 fixed). `structure/stage.py` `align`
>   takes that axis only under C1 or `axis: cavity`; every walk of VER-62 takes the ring's.
> - **A model is assembled in one class.** `physics/models.py` `CoupledModel` assembles the weak forms, and
>   `physics/terms.py` holds a `Term` for each, for display alone (GU-01).
> - **A switch is code.** `physics/models.py` `SWITCHES` is a closed tuple; `post/forces.py` `_domain_force` assembles
>   again the terms of `physics/flow.py`.
> - **Nothing finds a registration in an installed package** when the command line or the workbench starts (REV-67).
> - **No stored number of VER-62 takes PHY-23's terms, the log branch or a stabilised mode**: five of its seven walks
>   take every switch at its default and two take the flow off (WP6.08's plan, D1).
>   No Tier 1 or Tier 2 test solves the flow at constant density or without inertia.
> - **A package takes at least four sessions the author starts** (§8.3) and about eight touches (BC10). The browser
>   tests take 468 s of the push gate's 539 s (BC15).
>
> Risks: none is retired.
>
> Excluded: the library's foundations but for "switches as data", Phase 7 (BC3, BC7); the workbench's rebuild and the composer's tool,
> Phase 8 (BC6); the benchmark on a coarse 3D mesh, until WP6.09 prices it and the author rules (BC5); a comparison with the published results (BC8 records one at Phase 7's close).

The design decisions read:

> | Decision | Choice | Why |
> |---|---|---|
> | Order and numbers | The orchestrator, the axis fix, the guard numbers, the kernel's design, the author's ruling, the kernel, the installed packages, the close; numbered as built | The kernel is checked against numbers nothing else has moved (BC3; BC10; BD1) |
> | How a package is carried | From WP6.06 by the orchestrator; the three commands stay | A fresh helper is the checkpoint without the compaction (BC10) |
> | The kernel's design | A package of its own with a throwaway prototype, ruled before any kernel package is planned | The composition is a design problem, not a refactor (BC2) |

The entries of WP6.05 to WP6.09, the ruling round and the provisional packages read:

> ### WP6.05 — The orchestrator (BC10, BC15; BD2 to BD6)
>
> *Delivered 24 November 2026.* [The plan](wp6.05-the-orchestrator.md). Live: `/np-carry wp <n>` carries WP6.06 and
> WP6.08, which are measured (BC10); the reading limit binds every helper that implements (BD3); the browser-path
> count missed, 32 < 34, so the push gate keeps the browser tests (BC15 spent).
>
> ### WP6.06 — The channel's axis at a ragged rim (REV-279; VER-48; BA8; BB1)
>
> *Delivered 25 November 2026.* [The plan](wp6.06-the-channel-axis-at-a-ragged-rim.md). Live: a channel's axis
> no longer locks at a flat rim, and may differ by up to about 1° from v0.6's (BA8); a change that moves it bumps
> stage 1's `channel_axis_revision` (BE2); the two limits stay (BE1); an axis found from joggled input is warned of
> (BE6); a lumen with atoms on its axis is warned of (AO4).
>
> ### WP6.07 — The lean carry (BF1 to BF11)
>
> *Delivered 26 November 2026.* [The plan](wp6.07-the-lean-carry.md). Live: Fable 5.2 only plans, or Opus 5.5 at the
> author's pick; Sonnet 5.5 runs the carry and ships; Opus 5.5 builds, reviews once and takes a red CI (BF1, BF4,
> BF9); a helper that waits hands off to a fresh one through a note (BF2); a helper commits and the main session lands
> with `just land` (BF11); WP6.08, the first package carried the lean way, measures it (BF7).
>
> ### WP6.08 — The guard numbers (BC3; BI1, BI2; VER-80)
>
> *Delivered 26 November 2026* ([the plan](wp6.08-the-guard-numbers.md)). Live: six guard walks of example 02's ePNP-NS
> case hold their numbers at 10⁻⁸ relative, nightly, in the reference environment alone (VER-80; BI1, BI2); a change to
> one is a re-pin by ruling (G10); the kernel's last package checks against them (BC4); REV-298 is WP6.09's.
>
> ### WP6.09 — The kernel's design (BC2, BC5; BJ1 to BJ3)
>
> *Delivered 26 November 2026* ([the plan](wp6.09-the-kernels-design.md); [the design](../../../docs/design/kernel.md)). Live:
> the design is a proposal that the round below rules in seven choices; the prototype, `prototype/wp6.09-kernel` at
> `1b5f5e3`, held example 01's walk to 8.7 × 10⁻¹⁴ and the other twelve with no miss, and its branch stays until the
> kernel's last package merges (BJ3); REV-300 is the round's.
>
> ### The ruling round on the kernel's design (BC2)
>
> After WP6.09 merges, at `/np-plan amend 6` (BC10). The author rules the design, a prototype that missed 10⁻⁸ first,
> and the 3D benchmark on its price (BC5), and sets the touches target; the round numbers what follows from WP6.10. About 2 sessions and 3 touches.
>
> ### Provisional (BC1, BC4, BC5)
>
> Input to that round, in order; none is numbered before it:
>
> | Package | Scope |
> |---|---|
> | The kernel | FR-40's library half, in about four packages until the design sets the number: FR-20's interface as the composition, §5.4.1's interface (MOD-10), switches as data, the forces sharing the weak form's terms. The shell follows a moved name; no screen changes. About 20 sessions, 12 to 24 agent hours and 32 touches |
> | The installed packages | A term, a correction, a shape or a solver that an installed package declares, found at start-up and named in the manifest; a term with no analytic case marked unverified; the public registering names (REV-67); QR-14 and §5.5. About 3 sessions, 2 to 3 agent hours and 4 touches |
> | The close | The end-of-phase report, the three platforms' full run and `v0.7.0`; `/np-ship phase 6` ships it. About 3 sessions, 2 to 3 agent hours and 4 touches |

The open decisions and what the author supplies read:

> | # | Decision | Owner and status |
> |---|---|---|
> | 1 to 5, 8 to 10 | The cleanup's limits, the Copilot tag, the Windows leg, the project's scope, the review and its proposals | **Settled by the author, 22 to 24 November 2026** (AZ, BA, BB, BC); the record holds the rows |
> | 6, 7 | AM2's drift bound; a run above order 2; the speed-up's thresholds; the names after `Project` splits | **Moved to Phase 7** (BC7); the input note carries them |
> | 11 | What §5.2's two limits become if the fix moves 2WCD's measured axis (REV-239) | **Settled by the author, 25 November 2026**, at WP6.06's plan, before the fix was measured: the limits stay (BE1) |
> | 12 | The numbers of the packages after the review | **Settled by the author, 24 November 2026**: in build order (BD1) |
> | 13, 17 | What the reading limit counts under the orchestrator; helpers or separate sessions | **Settled by the author, 24 November 2026**: every helper that implements; helpers (BD2, BD3). The browser tests' rule is not built: WP6.05's count missed, 32 < 34 (BD4; BC15 spent) |
> | 14 | Which walk carries each switch off its default; the guard numbers' identifier in §7; whether the nightly run holds them | **Settled at WP6.08's plan, 26 November 2026**: six walks of example 02's ePNP-NS case, one setting each (BI1, the author); VER-80; the nightly run holds them, on Linux alone (BI2, the author) |
> | 15 | The target for the author's touches a package | **Author**, at the round after WP6.09, from WP6.06's and WP6.08's measured lines (BC10) |
> | 16 | The kernel's design; the number and order of its packages; whether the 3D benchmark is built, on its price | **Author**, at the round after WP6.09 (BC2, BC5) |
> | 18 | The model a carried package's main session is started on, which both of its reviews take (REV-288) | **Author**, at the round after WP6.09, with WP6.06's and WP6.08's measured lines; left open by the author, 24 November 2026 |
>
> ## What the author supplies
>
> | Item | Needed by | If it does not arrive |
> |---|---|---|
> | The kernel's design ruled; the 3D benchmark; the touches target | The round after WP6.09 | No kernel package is planned (BC2) |
> | Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |

The verification table's rows and the criteria read:

> | Package | Tier | Identifiers |
> |---|---|---|
> | WP6.05 | none | Outside N1's scope. Review: the record of the three facts and of the count; CI still runs every browser test |
> | WP6.06 | 1 | VER-48 |
> | WP6.08 | 2 | VER-80: six walks of example 02's ePNP-NS case, one setting off its default each, `nightly` |
> | WP6.09 | none kept | VER-62's seven walks and VER-80's six on the prototype, reported with its branch's sha and command; example 01's is the pass mark (BJ1) |
> | The provisional packages | 1, 2 | FR-40's tests, which the design names; criterion 3's; set at the round after WP6.09 |
>
> **The phase is complete when** (§8.1's gate; that round restates criteria 3 and 6 with their tests):
>
> 1. **Tiers 1 and 2 pass on Linux, macOS and Windows**, on the close's own full run. No waiver (AY4); a miss is fixed.
> 2. **VER-62 is unmoved at 10⁻⁸** by every package: on a push its two walks, on the nightly run the other five (BA14).
>    Prediction: round-off alone: WP6.05 changes no `src/`, no walk takes the channel's axis, WP6.08 only adds
>    numbers, WP6.09 merges no prototype. A miss is reverted, or re-pinned only by ruling (G10).
> 3. **The kernel's last package reproduces all seven walks and the guard numbers (VER-80) to 10⁻⁸ before it merges, and
>    VER-12 to VER-22, VER-31, VER-42 and VER-77 pass unchanged** (BC4). Prediction: it holds where each flux is
>    integrated once (the physics reviewer, at BC2). A miss is fixed or
>    reverted, and re-pinned only by ruling (G10).
> 4. **A fresh package session starts under the reading limit** of 8,000 words (`usage.py`; AZ18), by every helper
>    that implements (BD3). A miss continues the cleanup.
> 5. **The author rules the kernel's design before its packages are planned**; the prototype holds example 01's walk
>    to 10⁻⁸, or the miss is put to the author (BC2). The other twelve stored walks are reported on it (BJ1).
>    Prediction met by WP6.09: 8.7 × 10⁻¹⁴, the other twelve at most 2.9 × 10⁻¹²; the ruling waits for the round.
> 6. **The kernel's own Tier 1 and Tier 2 tests pass** (FR-40), **and a term an installed package registers is found
>    by the command line and the workbench and named in the manifest, with its test** (BC5).
> 7. **VER-61 and VER-65 hold.** A cycle or a new backend subpackage goes to the author (H6).
> 8. **Each row the phase owns is `fixed` or ruled** (AM4): REV-279, REV-67, MOD-10.
> 9. **Each proposal of the ground-up review is ruled or carried with its owner** (BA13). Met by §8.2.53.
> 10. **The wall with a ragged rim recovers its known axis to VER-48's 10⁻⁶ rad** on every perturbed draw, and on the
>     three platforms at the close. Today 3 of 8 draws lock 0.22° to 0.62° off, and 17 of the 24 of WP6.06's plan up
>     to 0.84°; prediction: none locks. A draw that
>     still locks is investigated, and the tolerance stands. **2WCD's channel axis is measured again** against its
>     0.0073 nm. Prediction: unmoved within VER-48's 10⁻⁴ nm if none of its planes holds a split tie, which WP6.06's
>     plan measures first. A move, of it or of the farthest centre's 0.0148 nm, amends VER-48 and §5.2's NOTE in the
>     fix's commit and is reported; the limits stay, and the package stops for the author only if 2WCD would pass one
>     (BE1).
> 11. **The orchestrator's three facts are recorded, and WP6.06 and WP6.08 are reported with their sessions, agent
>     hours and touches** (BC10; BD2). A package it cannot carry goes back to the three commands.
> 12. **The guard numbers are stored** after the check of VER-62's coverage (BC3; VER-80). The check is made: no walk
>     takes one of the six settings, so WP6.08 stores all six (BI1).

The end-of-phase report's second bullet ended "at the kernel's last package (stabilisation mode named);", and it had no
line for the 3D benchmarks.

## Amended 28 November 2026, at WP6.11's plan (§8.2.63 BM1 to BM3)

WP6.11's plan read the entry against the code: the model's four switches sit under `physics:`, the ladder fixes them
and refuses a case that sets one differently, and the workbench's Equations tool lists them from a tuple the package
replaces by the records. The author ruled that the log branch's key is `numerics.log_variables`, that the ladder
refuses it, and that the Equations tool shows it. The package keeps its size. The entry of WP6.11 read:

> ### WP6.11 — Switches as data and the forces (BC3; BL7; REV-298)
>
> *Planned by scope.* The switch records, the log branch's among them: a case key, off by default, that excludes
> PHY-23's switch and is a deviation in the manifest. Every list of switches and deviations is derived from the
> records, or its reader reads them; the two refusals become `requires` and `excludes`; `post/forces.py` reads the
> force densities. The schema gains a key (F4). Proposed VER-82, Tier 1: PHY-23's switch brings both terms or
> neither, and a run on the log key names it as a deviation. About 3 sessions, 2 to 4 agent hours and 5 touches.

Open decision 20 read "WP6.11's plan" as its owner and status, and the verification table's row for WP6.11 began
"VER-82, proposed".

## Amended 29 November 2026, at WP6.14's implementation (§8.2.64 BN1)

WP6.14's measure of the direct solve missed both marks its plan registered: one Newton step of VER-17's three fields
on the planned mesh, 212,466 unknowns, took 6.00 GiB and 51.5 s against 4 GiB and 10 s. The author ruled "Another
solver first": NUM-22's iterative fallback is built as WP6.15 and measured on the planned mesh against the same marks.
VER-17 in 3D became WP6.16 and the installed packages WP6.17, each tag with its number; live texts were rewritten to
the new numbers, and the records before this one keep theirs. The package entries read:

> ### WP6.14 — The pore's 3D mesh, its solve measured first (BL4; REV-301)
>
> *Planned* ([the plan](wp6.14-the-pores-3d-mesh.md)). A 3D path in the mesher for the idealised pore's fluid, with
> the quality gates on tetrahedra, reached by a benchmark alone; REV-301's three citations with it. Then a bounded
> measure of the direct solve of VER-17's three fields at the coarsest size: its peak memory and its time, against the
> marks of open decision 22. A miss goes to the author. The gated mesh has 212,466 unknowns: BL4's 260,406 is netgen's
> default mesh, which fails gamma on two tetrahedra, so the mesh is built before the measure. About 1 session carried,
> 1 to 2 agent hours and 3 touches, 4 at a miss.
>
> ### WP6.15 — VER-17 on a 3D mesh, and the flow in 3D priced (BL4)
>
> *Planned by scope.* The indicator current along a 3D axis, and VER-17's conductance on WP6.14's mesh with the
> potential and the ions (criterion 14). Then a bounded trial prices the flow in 3D on a branch that is never merged,
> as BJ3 has it. Proposed VER-84, Tier 2: the access conductance on a 3D mesh. About 3 sessions, 3 to 6 agent hours and 5
> touches.
>
> ### WP6.16 — The installed packages (BC5; BL8; REV-67; QR-14)
>
> *Planned by scope.* §5.5's NOTE built: one registrar, a failed extension refused, each registration named in the
> manifest, a term with no analytic case marked unverified. `register_model` and `registered_models` leave
> `nanopnp.PUBLIC` (F4); QR-14 is amended, and the reference of registered terms written. Proposed VER-85, Tier 2: a term
> from an installed package. About 3 sessions, 2 to 3 agent hours and 4 touches.

Open decision 22's status ended "a miss is the author's, with three coarser meshes measured (D6)"; 23 and 24 named
WP6.15's trial and WP6.16's plan, and there was no 25. *What the author supplies* read "WP6.15 waits, and WP6.16 is
built meanwhile (BL9)" for a miss of WP6.14's measure. Criterion 14 read "after WP6.14's measure of the direct solve
meets the marks its plan registered", there was no criterion 16, and the In brief's cost was about 24 sessions, 20 to
37 agent hours and 38 times the author acts, for seven packages and the close.

## Amended 29 November 2026 (§8.2.65 BO1)

At WP6.15's plan the author ruled that the package builds both blocks of NUM-22's fallback, and the plan settled
open decision 25: the route, the preconditioner and the tolerance against the direct solve. The package entry read:

> ### WP6.15 — NUM-22's iterative solver, measured on the pore's 3D mesh (BN1; NUM-22)
>
> *Planned by ruling.* NUM-22's iterative fallback, which the specification requires before any 3D capability: a
> Krylov method with a multiplicative block preconditioner over `(φ, c_i)` and `(u, p)`, algebraic multigrid on each
> scalar block, the Stokes Schur complement by `selfp` or the pressure mass matrix. It is checked against the direct
> solve in 2D, then measured as WP6.14's item 2 was: one Newton step of VER-17's three fields on WP6.14's planned mesh,
> 212,466 unknowns, against WP6.14's marks, 4 GiB and 10 s, which stand. A miss goes to the author again. Its plan
> settles the route within CON-07 (open decision 25). About 3 sessions, 3 to 6 agent hours and 5 touches.

Open decision 25's status read "WP6.15's plan, before any run; NUM-22 amended in its commit if the second", and
*What the author supplies* had no row for how much of the solver WP6.15 builds.

## Amended 29 November 2026 (§8.2.66 BP1)

At WP6.16's plan the author ruled that VER-17's pore in 3D runs on the coarse mesh, `R/6`, on every push, and on the
planned mesh, `R/12`, under `slow`: the whole test takes 60 s on the planned mesh, where WP6.14's plan had registered
it on every push with no marker. The package entry read:

> ### WP6.16 — VER-17 on a 3D mesh, and the flow in 3D priced (BL4)
>
> *Planned by scope.* The indicator current along a 3D axis, and VER-17's conductance on WP6.14's mesh with the
> potential and the ions (criterion 14), solved by WP6.15's solver. Then a bounded trial prices the flow in 3D on a
> branch that is never merged, as BJ3 has it. Proposed VER-84, Tier 2: the access conductance on a 3D mesh. About 3
> sessions, 3 to 6 agent hours and 5 touches.

Open decision 22's status ended "**Met by WP6.15's solver**: 0.64 GiB and 9.02 s"; criterion 14 named no mesh for
every push; *What the author supplies* had no row for the benchmark's size on every push; and *Verification*'s row
for WP6.16 read "VER-84, proposed", in Tier 2 alone.

## Amended 30 November 2026 (RUL-P6.19-1 to RUL-P6.19-4)

The author ruled the flow in 3D built, as WP6.18 before the close, and the corrections in 3D not built; the flow held
to VER-14's closed form on a 3D tube and to the small charged pore's 2D twin; and the three process items left open,
REV-294, REV-295 and REV-299, settled ([the record](../../../specification/history/phase-6.19-the-flow-in-3d-built.md)).
The amendment added WP6.18's entry, open decisions 26 to 28, two rows of *What the author supplies*, WP6.18's row of
*Verification* and criterion 17, and it condensed the evidence of the criteria met. The text it replaced follows.

The status line read:
> **Status: in progress. Delivered: WP6.01, WP6.02, WP6.03, WP6.04, WP6.05, WP6.06, WP6.07, WP6.08, WP6.09, WP6.10, WP6.11, WP6.12, WP6.13, WP6.14, WP6.15, WP6.16, WP6.17. Amended 27 November 2026 (§8.2.62): the author ruled the kernel's design; WP6.13 to WP6.16 and the close by scope. This amendment was written by Fable 5.2 at high effort. Amended 29 November 2026 at WP6.14's implementation (§8.2.64 BN1), by Opus 5.5 at high effort: NUM-22's iterative solver is WP6.15, VER-17 in 3D WP6.16 and the installed packages WP6.17. Amended 29 November 2026 at WP6.15's plan (§8.2.65 BO1), by Fable 5.2 at high effort: WP6.15 builds both blocks of the solver. Amended 29 November 2026 at WP6.16's plan (§8.2.66 BP1), by Fable 5.2 at high effort: VER-17's pore in 3D runs on a coarse mesh on every push and on the planned mesh each night. Release: v0.7 (`v0.7.0`).**

The In brief read:

> **What changes.** You ruled the kernel's design. The model's equations are rebuilt from small registered pieces, and
> where a cleaner structure and an old number disagree, the structure wins. Three packages build it; a term names
> neither the finite-element library nor two dimensions. Then four packages solve two benchmarks on a 3D mesh, the
> charged cylinder and the uncharged pore's conductance, with the iterative solver the pore needs, and price the flow
> in 3D. Last, an installed package adds a
> term through one registrar. A case file can ask for the log branch, and the optional stabilisation steers by every
> drift.
>
> **Cost.** About 27 sessions, 23 to 43 agent hours and 43 times you act, for the eight packages and the close; the
> packages carried so far took one session each. One step of the direct solve on the 3D pore takes 6 GB and 51 seconds.
>
> **What could go wrong.** A lost term could hide behind a re-pinned number, so a package that moves one shows that the
> old value returns when its one change is undone, and lists old and new in the pull request you merge. The 3D pore's
> direct solve missed the marks set beforehand, so the iterative solver is measured against the same marks, and a
> miss comes to you again. The layer
> that hides the library is tested in 3D, not against a second library.
>
> **Your call.** Do you approve this amendment, by merging its pull request? Yours later: the iterative solve if it misses its
> marks, and whether the flow in 3D is built, on its price. *Recommendation:* approve; it records your ten rulings and
> departs from none.

The Context's pointer to the rulings read:

> identifiers here are pointers, and the rulings are §8.2.49 to §8.2.64 (AY to BN).

The Context's exclusions read:

> a case file in 3D, and the flow, the forces and the corrections solved in 3D (N4; BL4 prices the flow); a comparison
> with the published results (BC8).

The design decisions' order row read:

> | Order | The kernel, the 3D benchmarks, the installed packages, the close | 3D exercises the interface before it is public (BD1; BL9) |

The design decisions' 3D row read:

> | 3D | Two benchmarks, NUM-22's iterative solver before the pore's, and the flow priced | CON-01 becomes a test that can fail (BL4); the direct solve missed its marks (BN1) |

The work packages' lead read:

> WP6.10 to WP6.17 take `v0.7.0-alpha.10` to `v0.7.0-alpha.17`; the close takes `v0.7.0` alone (§8.4.1; BD1). A
> package's plan claims its proposed clause, numbered on from VER-80.

Open decision 22 read:

> | 22 | The marks of the 3D direct solve, on CI's runners: peak memory and time; the benchmark's marker | **Settled**, WP6.14's plan, before any run: a peak of at most 4 GiB and a step of at most 10 s, the benchmark then on every push with no marker (D5); a miss is the author's, with three coarser meshes measured (D6). **Missed, and ruled by the author, 29 November 2026** (§8.2.64 BN1): 6.00 GiB and 51.5 s at `R/12`; NUM-22's iterative solver first, WP6.15, measured on the same mesh against the same marks. **Met by WP6.15's solver**: 0.64 GiB and 9.02 s. **The marker ruled by the author, 29 November 2026** (§8.2.66 BP1), at WP6.16's plan: the whole test takes 60 s at `R/12`, NUM-17's gates 15 s of it, and 19 s at `R/6`; `R/6` on every push with no marker, `R/12` under `slow` |

Open decision 23 read:

> | 23 | Whether the flow in 3D is built | **Author**, on WP6.16's price (its item 5): a Tier 2 benchmark of the flow on the small charged pore, held to its 2D twin at 0.30 % in the current and 0.75 % in the flow rate, takes 71 s and 1.2 GiB a push and one package, 1 session, 2 to 4 agent hours and 3 to 5 touches; the corrections in 3D a second such package, their wall distance needing a finer wall and their solve 13 times the flow's |

Open decision 25 read:

> | 25 | NUM-22's route within CON-07: PETSc's `PCFIELDSPLIT`, on NUM-21's source-build path, or the same blocks from NGSolve's own Krylov methods and multigrid; its tolerance against the direct solve | **Settled**, WP6.15's plan, before any run at a rung: NGSolve's own GMRES, block smoother and UMFPACK (D2), both blocks built (§8.2.65 BO1; D1), a coupled two-level multigrid and the pressure mass matrix (D3), NUM-22 amended in its commit; 10⁻⁸ per field against the direct solve (D4) |

*What the author supplies* read, of the flow's ruling:

> | The ruling on the flow in 3D | After WP6.16 | It is not built; the price stays in WP6.16's record |

and of the prototype:

> | The prototype's branch deleted | After WP6.12 merges (BJ3) | It stays on `origin` |

Criterion 8 read:

> 8. **Each row the phase owns is `fixed` or ruled** (AM4): REV-279, REV-67, REV-298, REV-300, REV-301, MOD-10.

Criterion 3's evidence read:

>    Met by WP6.10 for the coupled models: the thirteen walks at most 2.898 × 10⁻¹² (`2wcd-charged`), none re-pinned.
>    Met by WP6.12 at its last land: the thirteen walks at most 2.898 × 10⁻¹² (`2wcd-charged`), none re-pinned; the
>    benchmarks unchanged on the land's push gate.

Criterion 6's evidence read:

> Met by WP6.17:
>    VER-85's term, from a fixture distribution found by fresh processes, is 0.155 % from 1.5 times VER-17's closed
>    form, and the manifest names its package, version, digest and case.

Criterion 13's evidence read:

>    Met by WP6.13: relative `L²` errors 3.765 × 10⁻³, 4.586 × 10⁻⁴ and 6.055 × 10⁻⁵ at `h` 0.2559, 0.1225 and
>    0.0630 nm; orders 2.86 and 3.04 against a floor of 2.5 (VER-83).

Criterion 14's evidence read:

>    WP6.14's direct solve missed both at the planned mesh, `R/12` with 212,466 unknowns: 6.00 GiB and 51.5 s, the
>    factor 89 % of it; of the three coarser meshes only `R/6` met both, at 1.71 GiB and 9.98 s. The author ruled
>    NUM-22's iterative solver first, measured on the planned mesh (§8.2.64 BN1; criterion 16).
>    Met by WP6.16 with WP6.15's solver: VER-84's conductance is 0.194 % from the closed form on `R/6`, 85,317
>    unknowns in 19 s, and on `R/12`, 212,466 unknowns in 61 s.

Criterion 15's evidence read:

>    Met by WP6.16: `pnp-ns` solves on the pore's 3D mesh with no change to the code, in 117 s and 1.64 GiB at `R/6`,
>    and a step at `R/12` takes 54 s and 3.1 GiB; the price is open decision 23's.

Criterion 16's evidence read:

>    Met by WP6.15: at `R/12`, 212,466 unknowns, a peak of 0.64 GiB, the largest of three, and a step of 9.02 s, the
>    median of three, in 21 iterations; each field within 2.7 × 10⁻¹⁰ of the direct step against D4's 10⁻⁸. The
>    direct step took 6.00 GiB and 47.3 s in the same measure.

The end-of-phase report's line on 3D read:

>   against the closed form, the direct and the iterative solve's peak memory and time, and the price of the flow in 3D;

## Reviewed 30 November 2026 (PR #655)

The review of the amendment ([its report](../../code_reviews/pr655.md)) found the tube's entry claiming the five fields
of `pnp-ns` where VER-14's test builds a linear double layer and the Stokes flow by hand, the tube narrowed to the
thick double layer with no ruling, and the twin's membrane unnamed; it fixed each, with CON-01's NOTE and the ruling
record's consequences. It found the plan at 3,865 words against `phase.md`'s 2,750, so the review turn cut it to the
cap: the settled rows of *Open decisions* and *What the author supplies* folded into one each, the delivered
packages' rows and the criteria met condensed, and *Context*'s list of the codebase brought to this head, where the
kernel's packages had made its first three items untrue. The text it replaced follows; the In brief's wording was
corrected in place.

WP6.18's entry opened:

> Solves the flow on a 3D mesh in kept Tier 2 tests, under `PLANAR_3D` and `SplitGmres`, NUM-17's gates on, through the
> production functions; no case file, screen or public name changes (N4). Two benchmarks, whose clauses its plan claims in
> §7.3, with Appendix A's CON-01 row:
>
> - **The tube**: VER-14's Rice and Whitehead capillary on a 3D cylinder, the double layer and the Stokes flow built as
>   `tests/tier2/test_electroosmosis.py` builds them in 2D, its velocity profile within VER-14's 10⁻³ of the closed form,
>   in the thick double layer at least. The tube's length, mesh and end conditions are its plan's.
> - **The twin**: WP6.16's small charged pore, `pnp-ns` at 1 M and 25 mV by `CoupledModel.solve` and `qoi.extract`, its
>   current and flow rate against the axisymmetric twin solved in the same test, NUM-26's two routes agreeing, within a
>   tolerance its plan argues before its first run from the 3D mesh's own refinement. WP6.16's trial: 0.30 % and 0.75 %
>   at `maxh` 1.25 and wall 0.5, 71 s and 1.2 GiB, and 8 s in 2D.

*Context*'s list read:

> True of the codebase today:
>
> - **A model is assembled in one class.** `physics/models.py` `CoupledModel.residual_form` assembles the weak forms,
>   and `physics/terms.py` holds a `Term` for each, for display alone (GU-01).
> - **A switch is code, and the log branch has no case key.** `physics/models.py` `SWITCHES` is a closed tuple that
>   `io/defaults.py` `SWITCH_PATHS` repeats; only `models.create(..., log_variables=True)` reaches NUM-02's branch
>   (REV-298).
> - **A drift and a force are written three times.** The ionic force is in `physics/flow.py`
>   `electrical_body_force`, `CoupledModel._flow_state` and `post/forces.py` `_integrands`;
>   `physics/stabilisation.py` `advective_velocity` writes the drifts again and leaves out PHY-23's decrement
>   (REV-300).
> - **Two dimensions are written into the forms.** `ngs.Id(2)` in `stabilisation.py` and `post/forces.py`;
>   `mesh/adapter.py` `from_ngsolve` refuses a 3D mesh. Since WP6.13
>   `numerics/measures.py` has a planar 3D measure with a stated rule on tetrahedra, and each measure refuses a mesh
>   of another dimension. Since WP6.14 `mesh/primitives.py` `mesh_cylinder_pore_3d` meshes the pore's fluid in 3D,
>   gated on its tetrahedra; one step of the direct solve on it takes 6.00 GiB and 51.5 s. Since WP6.15
>   `numerics/iterative.py` `SplitGmres`, NUM-22's split-preconditioned GMRES, takes the step in 0.64 GiB and 9.0 s;
>   a solve takes it as `solver=SplitGmres`, and no case file can choose it. Since WP6.16 NUM-17's gates sample a
>   tetrahedral mesh, the indicator steps along the mesh's last coordinate and `Measures.azimuthal_factor` restores
>   NUM-27's factor, so `CoupledModel.solve` and `qoi.extract` run on the pore's 3D mesh (VER-84). WP6.16's trial solved `pnp-ns` there
>   with no change to the code (`prototype/wp6.16-flow-3d`); VER-14's test builds its Stokes context by hand, under the
>   axisymmetric measure alone.
> - **An installed package registers through `nanopnp.Registrar`** since WP6.17, found once a process by the
>   entry-point group `nanopnp.extensions`; `PUBLIC` holds no registering function (REV-67, fixed).
> - **Thirteen walks are stored** (VER-62's seven, VER-80's six). None takes PHY-23's switch with a stabilised mode,
>   and none holds a cell Péclet number.

The delivered packages read:

> | Package | Live |
> |---|---|
> | [WP6.01](wp6.01-the-windows-leg.md), the Windows leg (REV-277; AY4), 22 November 2026 | AZ8's ship rule |
> | [WP6.02](wp6.02-the-cleanup-measure-audit-records.md), the cleanup's measure and records (AZ9 to AZ17), 22 November 2026 | The reading limit binds a session's first window (AZ15) |
> | [WP6.03](wp6.03-the-cleanup-instructions-copilot-host.md), the instructions (AZ18 to AZ21), 23 November 2026 | The limit is 8,000 words |
> | [WP6.04](wp6.04-the-ground-up-review.md), the ground-up review (BA10 to BA13), 24 November 2026 | Its proposals are ruled or carried (§8.2.53) |
> | [WP6.05](wp6.05-the-orchestrator.md), the orchestrator (BC10, BC15; BD2 to BD6), 24 November 2026 | `/np-carry wp <n>` carries a package; the limit binds every helper that implements (BD3) |
> | [WP6.06](wp6.06-the-channel-axis-at-a-ragged-rim.md), the channel's axis at a ragged rim (REV-279; VER-48; BA8; BB1), 25 November 2026 | The axis may differ by about 1° from v0.6's; a change that moves it bumps `channel_axis_revision` (BE2) |
> | [WP6.07](wp6.07-the-lean-carry.md), the lean carry (BF1 to BF11), 26 November 2026 | A helper commits and the main session lands (BF11) |
> | [WP6.08](wp6.08-the-guard-numbers.md), the guard numbers (BC3; BI1, BI2; VER-80), 26 November 2026 | Six guard walks held at 10⁻⁸, nightly, in the reference environment alone |
> | [WP6.09](wp6.09-the-kernels-design.md), the kernel's design (BC2, BC5; BJ1 to BJ3), 26 November 2026 | The prototype's branch, `prototype/wp6.09-kernel` at `1b5f5e3`, stays until WP6.12 merges (BJ3) |
> | [WP6.10](wp6.10-the-composition.md), the composition (FR-40; §5.4.4; BL1, BL5, BL6; REV-300; VER-81), 27 November 2026 | No term names the backend, its module on `term_modules:` (VER-65); `CoupledModel.terms_in_force()` decides from the switch records since WP6.11; PHY-23 under a stabilised mode assembled fifty times slower until WP6.11's ship compiled each slot (REV-302, fixed) |
> | [WP6.11](wp6.11-switches-as-data-and-the-forces.md), switches as data and the forces (FR-40; FR-25; NUM-02; BL7; BM1 to BM3; REV-298; VER-82), 28 November 2026 | Readers take `io/switches.py`'s records; `numerics.log_variables` is a deviation the ladder refuses (BM2) |
> | [WP6.12](wp6.12-a-model-as-a-list-of-terms.md), a model as a list of terms, and the full check (FR-20; QR-13; QR-14; VER-56, VER-65; BC1, BC4; BL1 to BL3, BL6; MOD-10), 28 November 2026 | A model is a registered list of terms, its declared terms derived (VER-56); `CoupledModel` builds the three coupled lists; `physics/models.py` is five modules, no re-export; every model's terms name no backend (VER-65) |
> | [WP6.13](wp6.13-ver-13-on-a-3d-mesh.md), VER-13 on a 3D mesh (CON-01; BL4; VER-83), 28 November 2026 | VER-83 on every push, at orders 2.86 and 3.04 against a floor of 2.5; a measure refuses a mesh of another dimension |
> | [WP6.14](wp6.14-the-pores-3d-mesh.md), the pore's 3D mesh, its solve measured first (CON-01; VER-10; BL4; BN1; REV-301), 29 November 2026 | `mesh_cylinder_pore_3d` gates its tetrahedra at the triangle's floor, `optsteps3d` 8: 212,466 unknowns at `R/12`. One direct step there takes 6.00 GiB and 51.5 s against marks of 4 GiB and 10 s, so NUM-22's solver comes first (BN1) |
> | [WP6.15](wp6.15-the-iterative-solver.md), NUM-22's iterative solver, measured on the pore's 3D mesh (NUM-22; CON-07; BN1; BO1), 29 November 2026 | `SplitGmres` takes one step at `R/12` in 0.64 GiB and 9.02 s, 21 iterations, within 2.7 × 10⁻¹⁰ of the direct step; the flow's block is checked in 2D alone; no case file or screen offers it (D5) |
> | [WP6.16](wp6.16-ver-17-on-a-3d-mesh.md), VER-17 on a 3D mesh, and the flow in 3D priced (CON-01; NUM-17; NUM-24; NUM-27; BL4; BP1; VER-84), 29 November 2026 | VER-84 on every push at `R/6` and under `slow` at `R/12`, each 0.194 % from the closed form; the flow in 3D runs with no change to the code, priced for decision 23; the prototype's branch, `prototype/wp6.16-flow-3d` at `a63c036`, stays until the author rules (BJ3) |
> | [WP6.17](wp6.17-the-installed-packages.md), the installed packages (FR-25; FR-40; FR-45; QR-14; BC5; BL8; REV-67; VER-85), 30 November 2026 | An installed package registers through `nanopnp.Registrar` alone, declaring interface version 1; a failed one stops every command, exit 3; a selected registration's digest keys the solve; each term in force is listed with its case, three shipped ones `unverified` (REV-6.17-2); a break of the interface raises `Registrar.API_VERSION` |

*Open decisions* read:

> | # | Decision | Owner and status |
> |---|---|---|
> | 1 to 14, 17, 18 | The cleanup, the review, the numbering, the guard numbers, the main session's model | **Settled**, 22 to 26 November 2026; the record holds the rows. 6 and 7 moved to Phase 7 (BC7) |
> | 15, 16 | The touches target; the kernel's design, its packages, the 3D benchmark | **Settled by the author, 27 November 2026**: no target (BL10); BL1 to BL9 |
> | 19 | The slots' cut, each slot's rule, and the names of the context's operators | **Settled**, WP6.10's plan (D2, D3) |
> | 20 | The path of the log branch's case key; where the records live for `io/` (VER-61) | **Settled**, WP6.11's plan: `numerics.log_variables` (BM1); `io/switches.py` (D1) |
> | 21 | The floor of VER-13's observed order on a 3D mesh, and its three sizes | **Settled**, WP6.13's plan, before any run: 2.5, against the meshes' own sizes; 0.4, 0.2 and 0.1 nm on a cylinder 1 nm long (D5, D6) |
> | 22 | The marks of the 3D direct solve, on CI's runners: peak memory and time; the benchmark's marker | **Settled**, WP6.14's plan, before any run: a peak of at most 4 GiB and a step of at most 10 s (D5). **Missed**: 6.00 GiB and 51.5 s at `R/12`; **ruled by the author, 29 November 2026** (§8.2.64 BN1): NUM-22's iterative solver first, which **met them**, 0.64 GiB and 9.02 s. **The marker ruled by the author, 29 November 2026** (§8.2.66 BP1): `R/6` on every push, `R/12` under `slow` |
> | 23 | Whether the flow in 3D is built, on WP6.16's price | **Settled by the author, 30 November 2026**: built, as WP6.18 (RUL-P6.19-1); the corrections in 3D not built (RUL-P6.19-2) |
> | 24 | Whether a script may take the registrar | **Settled by the author, 30 November 2026**, at WP6.17's plan: an installed package alone registers, and the guide carries a package of two files to copy (RUL-6.17-1) |
> | 25 | NUM-22's route within CON-07, and its tolerance against the direct solve | **Settled**, WP6.15's plan, before any run: NGSolve's own GMRES, block smoother and UMFPACK, both blocks (§8.2.65 BO1), NUM-22 amended in its commit; 10⁻⁸ per field (D1 to D4) |
> | 26 | The flow's references in 3D | **Settled by the author, 30 November 2026** (RUL-P6.19-3): VER-14's profile on a 3D tube at its 10⁻³, and the small charged pore against its 2D twin |
> | 27 | The twin's tolerance, argued from the 3D mesh's refinement; the tube's mesh and regimes; which mesh runs on every push | **WP6.18's plan**, before its first run (RUL-P6.19-3) |
> | 28 | The process items left open in Phase 6: REV-294, REV-295, REV-299 | **Settled by the author, 30 November 2026** (RUL-P6.19-4): REV-294 and REV-299 fixed in this amendment; REV-295 the author's setting |

*What the author supplies* read:

> | Item | Needed by | If it does not arrive |
> |---|---|---|
> | Merges; tags a session cannot push | Each package | The session dispatches `tag.yml` and prints the commands |
> | A ruling, if WP6.14's measure misses its marks | WP6.15 | **Ruled 29 November 2026** (§8.2.64 BN1): "First build the iterative solver the specification already requires before any 3D capability (NUM-22). Then measure the planned mesh again." |
> | How much of NUM-22's solver WP6.15 builds | WP6.15's plan | **Ruled 29 November 2026** (§8.2.65 BO1): "Both parts now" |
> | A ruling, if WP6.15's measure misses the same marks | WP6.16 | **Not needed**: the measure met them, 29 November 2026 |
> | How large the 3D pore's benchmark is on every push | WP6.16's plan | **Ruled 29 November 2026** (§8.2.66 BP1): "Coarse every push, planned nightly" |
> | The ruling on the flow in 3D | After WP6.16 | **Ruled 30 November 2026** (RUL-P6.19-1): "Flow in 3D as a new WP in phase 6." |
> | A ruling, if WP6.18's tube misses VER-14's 10⁻³ on the finest mesh the machine reaches | WP6.18 | The tube stops at its mesh, its miss carried to the close; the twin still gates |
> | "Require branches to be up to date before merging" on `main`'s ruleset (§8.2.67 BQ7; REV-295) | Before the close | A pull request behind `main` can still be merged by the button; REV-295 stays open |
> | The prototypes' branches deleted: `prototype/wp6.09-kernel` now, `prototype/wp6.16-flow-3d` after WP6.18 merges (BJ3) | After the merges | They stay on `origin` |

*Verification*'s table read:

> | Package | Tier | Identifiers |
> |---|---|---|
> | WP6.05, WP6.09 | none kept | Outside N1's scope, or the prototype's runs (BJ1) |
> | WP6.06 | 1 | VER-48 |
> | WP6.08 | 2 | VER-80 |
> | WP6.10 | 1, 2 | VER-81; VER-65; VER-14 to VER-18, VER-42, VER-77; VER-62's and VER-80's thirteen walks |
> | WP6.11 | 1, 2 | VER-82; VER-22; VER-80's dielectric and log guards |
> | WP6.12 | 1, 2 | VER-56 and QR-14's one class restated; VER-12, VER-13, VER-31; criterion 3's full check |
> | WP6.13 | 1, 2 | VER-83; CON-01's two tests in `tests/tier1/test_measures.py`; VER-07, VER-12, VER-13 unchanged |
> | WP6.14 | 1 | VER-10, restated for a 3D mesh |
> | WP6.15 | 1, 2 | NUM-22's two Tier 1 tests in `tests/tier1/test_iterative_solver.py` and three Tier 2, one run twice, in `tests/tier2/test_iterative_solve_2d.py`; VER-17 at `R` 50 under both solvers |
> | WP6.16 | 1, 2 | VER-84 in `tests/tier2/test_three_d_benchmarks.py`, on `R/6` and, under `slow`, on `R/12`; five Tier 1 tests of the gates, the indicator and the restored factor on a 3D mesh, and CON-01's refusal test restated |
> | WP6.17 | 1, 2 | VER-85 in `tests/tier2/test_installed_package.py`, its fixture distribution found by fresh processes; `tests/tier1/test_extensions.py` for each refusal, each registry's read, the record and the keys, and each term's case |
> | WP6.18 | 2 | The tube's and the twin's clauses, numbered by its plan, with VER-84's file or one its plan names |

Criteria 3, 6 and 13 to 17 read:

> 3. **WP6.12 holds all seven walks and the guard numbers (VER-80) within 10⁻⁸ of their pins before it merges, and
>    VER-12 to VER-22, VER-31, VER-42 and VER-77 pass unchanged** (BC4). A walk that the kernel's structure moved is
>    re-pinned in its package on VER-62's three conditions, the pull request listing old and new (BL2).
>    Prediction: round-off alone where a slot is today's integral (the prototype: at most 2.9 × 10⁻¹²); a slot cut
>    otherwise may move a walk by its quadrature error. A move that fails one of the three stops the package for the
>    author; any other miss is fixed or reverted.
>    Met by WP6.10 and WP6.12: the thirteen walks at most 2.898 × 10⁻¹² (`2wcd-charged`), none re-pinned; the
>    benchmarks unchanged.
> 6. **The kernel's own Tier 1 tests pass** (FR-40; §5.4.4), **and a term an installed package registers is found by
>    the command line and the workbench and named in the manifest, with its test** (BC5; WP6.17). Met by WP6.17:
>    VER-85 at 0.155 %, the manifest naming the package, its version, digest and case.
> 13. **VER-13 on a 3D mesh converges at its order** (CON-01; BL4): on three meshes, each half the size of the last,
>     the error against the closed form falls at an observed order above a floor that WP6.13's plan argues before
>     any run. Prediction: order 3, for elements of order 2 on a curved mesh; the trial measured 3.8 × 10⁻³ at size
>     0.4. A miss is investigated, and the floor stands.
>    Met by WP6.13: orders 2.86 and 3.04 against a floor of 2.5 (VER-83).
> 14. **VER-17 on a 3D mesh holds VER-17's 2 %**, with the potential and the ions (BL4), after a measure of its solve
>     meets the marks WP6.14's plan registered: a peak of at most 4 GiB and a step of at most 10 s. A measure that
>     misses goes to the author: a coarser mesh, another solver, or the benchmark stops at its mesh. A conductance
>     outside 2 % is investigated, on a finer mesh where the measure allows; the tolerance stands. It is held on
>     two meshes: `R/6` on every push, and the planned mesh under `slow` (§8.2.66 BP1).
>    WP6.14's direct solve missed both at `R/12`, 6.00 GiB and 51.5 s (§8.2.64 BN1). Met by WP6.16 with WP6.15's
>    solver: 0.194 % on `R/6` in 19 s and on `R/12` in 61 s (VER-84).
> 15. **The flow in 3D is priced** by WP6.16's trial, in §8.3's units with its numbers; the author rules on it.
>    Met by WP6.16: `pnp-ns` solves in 3D with no change to the code, 117 s and 1.64 GiB at `R/6`. The author ruled
>    it built and the corrections not (RUL-P6.19-1, RUL-P6.19-2).
> 16. **NUM-22's iterative solver is built and measured on the pore's planned 3D mesh** (BN1): one Newton step of
>     VER-17's three fields at `R/12` against WP6.14's marks, which stand, and its answer against the direct solve's
>     at a tolerance WP6.15's plan argues before any run. A miss goes to the author again.
>    Met by WP6.15: 0.64 GiB and 9.02 s at `R/12`, each field within 2.7 × 10⁻¹⁰ of the direct step against 10⁻⁸;
>    the direct step took 6.00 GiB and 47.3 s.
> 17. **The flow on a 3D mesh holds both references** (CON-01's NOTE; RUL-P6.19-3): VER-14's profile on a 3D tube within
>     VER-14's 10⁻³ of the closed form; and the small charged pore's current and flow rate within a tolerance of its
>     axisymmetric twin that WP6.18's plan argues before its first run from the 3D mesh's own refinement, NUM-26's two
>     routes agreeing in 3D. Prediction: the twin 0.30 % and 0.75 % (WP6.16's trial); the tube unmeasured in 3D, within
>     10⁻³ in 2D at `maxh` 0.2. A miss is investigated on a finer mesh and the tolerance stands; a miss the machine
>     cannot reach goes to the author.
