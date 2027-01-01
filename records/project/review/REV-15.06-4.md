---
id: REV-15.06-4
title: "The whole solve of QR-07 takes 2,227 s, past the 2,000 s that its NOTE states"
area: numerics
severity: medium
status: deferred
ruling: 'none; measured at Phase 15''s close, and decided by the session under RUL-15.06-6'
---

# REV-15.06-4: QR-07's whole solve is slower than its bound since Phase 8

Owner: Phase 12, at its close.

QR-07's NOTE bounds the whole solve of a production-sized problem at 2,000 s and 9.6 GiB on a named container, and has it
measured again at each phase's close, recorded and not gated. Measured alone on the machine on 1 January 2027, on
`cbff4feea` (`docs/project/speed-up.json`, `whole`), against Phase 8's close on `a3d7a382a`:

| | Phase 8's close | Phase 15's close |
|---|---|---|
| Wall time | 1,499 s | 2,227 s |
| Linear solves | 1,327 s, 33 factorisations | 1,827 s, 35 factorisations |
| One factorisation, the median | 32.7 s | 40.5 s |
| Jacobians | 97 s | 259 s |
| Residuals | 16 s | 41 s |
| Peak memory | 8,205 MB | 8,196 MB |
| Processor, 4 cores | Xeon at 2.10 GHz | Xeon at 2.80 GHz |

Neither processor is the one of 2.30 GHz that the NOTE names. No part of this phase touches the solver. In between,
WP12.01 added one integration order to every form (RUL-12.01-2) and made the logarithms the default with the flow
(RUL-12.01-4). That fits the slower assembly and the two more factorisations, but nobody has measured the share of each. A
single factorisation of the same 1,000,560 unknowns is slower too, which the machine alone could explain.

*Recommendation.* Run the harness's `whole` leg at the commits before and after WP12.01 on one machine, one after the
other, at Phase 12's close, which measures QR-07 in any case. If the change is WP12.01's, ask the author whether the bound
moves, since each of its causes was ruled for the accuracy. It would change if the two commits take equally long, for the
machine is then the cause.
