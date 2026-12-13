---
id: REV-7.18-2
title: A renamed field can take the symbol of a number of the run record, and the run then reads nothing
area: interface
severity: medium
status: fixed
ruling: 'RUL-7.07-2: an output states the record keys it writes, and resolution refuses a name in `physics.names` that a number of the record holds, naming its key and `physics.names`; built by WP7.07''s item 10 (§5.3.1''s NOTE on `physics.names`; VER-93 (c))'
---

# REV-7.18-2: A renamed field can take the symbol of a number of the run record, and the run then reads nothing

Found by the hunt and confirmed by the review of WP7.18 ([wp7.18](../../code_reviews/wp7.18.md), finding 2).
Resolution checks a field's name against the fields, `r`, `z`, the reserved symbols and the library's names, and not
against the symbols of the run record's numbers (`bias`, `current`, `conductance`, `transport_number`, `eof_rate`).
`names: {phi: bias}` resolves and solves; then `for_fields` refuses `bias_V` against the field `bias`, and
`RunData(run).definitions()` raises on every call. The §5.3.1 NOTE lists no number among its refusals, so fixing it
moves the clause.

*Recommendation:* give `register_output` the keys each output writes; reserve at resolution the symbols of the keys the
case's `outputs` can write, beside `r`, `z` and the library's names, refusing with a message that names
`physics.names`; add "or a number of the record" to the §5.3.1 NOTE.
