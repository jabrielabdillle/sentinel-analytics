# Cost and capacity model

All outcomes are simulations conditional on known dataset labels and user assumptions. A flagged transaction is not confirmed fraud. An investigation does not guarantee recovery.

For a selected review set R, transaction amount A_i, fraud indicator y_i, recovery fraction r, review cost c_r, and incremental false-positive friction cost c_f:

- Baseline exposure = sum(A_i * y_i).
- Potential loss prevented = r * sum(A_i * y_i for i in R).
- Residual loss = baseline exposure - potential loss prevented (includes unrecovered flagged fraud).
- Review cost = c_r * count(R).
- False-positive cost = c_f * count(legitimate transactions in R).
- Total policy cost = residual loss + review cost + false-positive cost.
- Simulated net benefit = baseline exposure - total policy cost.
- ROI = net benefit / (review cost + false-positive cost); undefined when denominator is zero.

False-positive friction excludes analyst labor already in review cost. Avoid adding missed-fraud exposure to residual loss again. Round monetary recovery consistently to minor units. Never add different currencies.

Threshold chooses eligible transactions; a daily capacity cap selects the highest scores within each day, breaking ties by stable source ID. Capacity is not applied across the whole reporting period. Compare risk ranking and amount ranking under the same capacity. Historical labels are only used to evaluate the selected policy, not select individual alerts.

Recovery rate, review cost, friction cost, and capacity are editable assumptions with sensitivity analysis. No default represents an actual bank's costs. Implementation and ongoing platform costs must be disclosed as excluded until explicitly modeled.
