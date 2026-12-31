---
id: REV-15.05-1
title: "The shared words for a refused value quote it, call a name registered, or leave out its unit"
area: interface
severity: low
status: fixed
ruling: 'none; found by the review of the screens of WP15.05'
---

# REV-15.05-1: the shared words for a refused value

Owner: Phase 15, at WP15.06.

Two messages that every suite shows depart from the words that WB-81 asks for. Neither is of WP15.05, whose cards show
them (RUL-p988-4).

- **A value out of its bounds:** *Reservoir radius is 0.0. It must be > 0 nm.* The bound has its unit and the value has
  none (`gui/web/fields.py:_bound`). It stands in the panel *Problems* and by the field as well.
- **A name that is not among a setting's options:** *Model 'npp' is not a registered physics model. Use one of: epnp-ns,
  pb, …* It quotes the value as Python does, and *registered* is the program's own word
  (`pipeline/checks/options.py:check_document`). The command line shows it too. The assistant's card gives only the
  options, since its own line says what was not set (`gui/workbench/suites/assistant.py:_options`).

*Recommendation.* Say *Reservoir radius is 0 nm. It must be > 0 nm.* and *npp is no physics model. Use epnp-ns, pb, … or
poisson.*, record the answers in `web/tests/answers/` again, and drop `_options`. It would change if a program outside
reads the second message by its text.

**Fixed** on 31 December 2026, in WP15.06. The value has its field's unit and no closing *.0*. The second message says
*Model is npp, which is not a physics model. Use epnp-ns, pb, … or poisson.*, with *names* in place of *is* for a list
and quotation marks round a value that is empty or has a space. It opens as the first one does, so it differs a little
from the recommendation. The assistant's card shows it whole, and `_options` is gone.
