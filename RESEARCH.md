# Can participant-centered scheduling reduce logistical burden?

**Finding.** On nine synthetic planning instances, weighting participant burden reduced average visits by 2.00 per cohort and average same-day gaps by 536.67 minutes versus earliest-fit. These are 15.0% and 56.5% reductions in aggregate means. All normal schedules passed validation. This is an engineering experiment. It cannot predict clinical benefits.

## Alternatives and question

- [OR-Tools job shop scheduling](https://developers.google.com/optimization/scheduling/job_shop) models ordered operations on limited machines and minimizes the last finish. The analogy is useful, but a participant who returns tomorrow pays a travel cost absent from that example.
- [Timefold field service routing](https://docs.timefold.ai/field-service-routing/latest/visit-service-constraints/multi-day-schedules-and-movable-visits) addresses multi-day scheduling with movable visits. Here the participants travel to one fixed site. We do not model a vehicle route or travel between customers.
- [Moradi, Sauré and Patrick](https://doi.org/10.1177/10591478251356474) address multi-priority appointments with precedence and lead times. This prototype instead studies a known finite workload and a single equipment outage. It does not model arriving demand or estimate priority.

The contribution is an inspectable combination of travel-aware objectives, frozen bookings, independent checks and a coordinator decision. No claim of algorithmic novelty or commercial superiority is made.

## Design and findings

[Data](DATA_CARD.md) · [Formulation](ARCHITECTURE.md) · [Full benchmark](BENCHMARKS.md)

For a participant, a visit is a distinct study day. Gaps sum the time between adjacent appointments on that day, including mandatory breaks. Travel is visits multiplied by each participant's fictional round trip. The utilization denominator sums available resource blocks. This weights staff and machines equally and counts simultaneous use separately. A late finish and expanded staffing footprint are possible even when gaps shrink.

C reduced mean travel by 133.34 minutes relative to A using rounded means. C finished about 3.33 working blocks later and required 12.78 active resource-days versus 11 for A. B finished earliest but required the most visits. Overall utilization stayed fixed because every successful plan performs the same tasks. After closure the denominator falls. A utilization increase therefore cannot be claimed as increased productivity.

Compared with C under closure, D moved 12.45 fewer bookings on average using the rounded table. D also added about 3.33 gap minutes, 56.67 travel minutes and 0.89 visits. Treat the weight as a coordinator choice. For example, if travel dominates, inspect a repair with zero movement penalty before deciding.

## Next experiment

Use independently sampled, larger scenarios and multiple cancellation times. Report paired distributions, worst individual burden, fairness across travel groups and solver bounds. Review priorities with coordinators and participant representatives before any prospective feasibility study. Do not ingest real data into this prototype.
