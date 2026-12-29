---
type: Ruling Record
title: "8.2 8.01: The kit's trial, agreed 5 December 2026"
description: "Records the author's rulings at WP8.01's plan: the Colab graphics-card measure signs in with a Google login file the author makes once with gcloud and stores as a secret of the sessions, and the trial's static build is published as a private page to try beside the renders' digest."
---

#### 8.2 8.01: The kit's trial, agreed 5 December 2026

Rulings by the author on 5 December 2026, at `/np-plan wp 8.01` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9) and lanes where they pay (RUL-p722-1), which the plan's estimate
left serial. The draft, committed as `c4230ef` on the code at `ab7fc30`, put two questions in one call, each with
its options, their consequences and a preview; the author took both recommendations. A second helper on Opus 5.5
at high effort, chosen by the author (RUL-p683-1), recorded the rulings and finished the plan. The plan's other
decisions were decided by the plan: they are in [the plan](../../records/plans/phase-8/wp8.01-the-kits-trial.md),
not here.

Not asked again, as already ruled: that the map's smoothness gates in software, and on a Colab T4 where that
route works, with a Google login the author stores once (RUL-P8.1-5); the hardest view, its probes and the
seventeen marks (RUL-P8.1-3; RUL-P8.2-13); that the trial's code is thrown away after the author's verdict on its
renders (RUL-P8.1-4); and that the trial changes nothing a user runs (RUL-P8.1-2).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.01-1 | *Added 5 December 2026, at WP8.01's plan.* **The graphics-card measure signs in with a login file the author makes once.** Asked "How should the graphics-card measurement sign in to your Google account?", with RUL-P8.1-5 having a session do it with a login stored once and Google's Colab command-line tool found to take no simple token, only a login file made by Google's gcloud tool or a person who signs in at a prompt, and offered "A login file, stored once" (*the recommendation*: the measure then never waits for the author), "I run the command myself" and "No graphics-card run now", the author chose "A login file, stored once (Recommended)", with its preview as written | The author signs in once with `gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform,https://www.googleapis.com/auth/userinfo.email,https://www.googleapis.com/auth/colaboratory` and pastes the text of `~/.config/gcloud/application_default_credentials.json` into the sessions' secret `NANOPNP_COLAB_ADC`. The trial's `colab.sh` writes it to a file of mode 600 that `GOOGLE_APPLICATION_CREDENTIALS` names, runs the tool with `--auth adc`, and deletes the file. Without the secret, or where the login is refused, the software mark gates alone and the measure on a card is carried with REV-258 | None: RUL-P8.1-5 and §8.1's Phase 8 gate stand. Open: WP8.01 |
| RUL-8.01-2 | *Added 5 December 2026, at WP8.01's plan.* **A page to try the trial screen is published beside the pictures.** Asked "Do you want a page where you can try the trial screen yourself, beside the pictures?", with the Phase 8 plan having the author judge from rendered pictures alone whether the new foundation limits the design, and the trial building a self-contained copy of the screen anyway for the graphics-card run, and offered "Pictures and a page to try" (*the recommendation*: splitting and dragging are felt, not seen) and "Pictures alone, as planned", the author chose "Pictures and a page to try (Recommended)", with its preview as written | The trial's static build is published as a private page beside the renders' digest, which alone records the verdict. A build the page cannot hold leaves the pictures alone, and the trial's report says so | None: the Phase 8 plan's WP8.01 entry stands, the page added beside its renders. Open: WP8.01 |
