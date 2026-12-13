# Implementation

Streamlit session → generated instance → greedy baseline or CP-SAT → independent audit → proposal diff → explicit approval → audit again → session plan → CSV or printable HTML.

Each required job has an integer start drawn from feasible participant and resource windows, a fixed length interval, a day index and a within-day start. All required jobs are mandatory. Shared staff and equipment use NoOverlap. Each participant follows a complete linear route. Ordered adjacent pairs enforce precedence and same-day rest. Daily activity and incompatible dates are hard constraints. Arbitrary unordered routes and graph edits are unsupported.

B minimizes final finish block plus count of active resource-days. C adds 60 plus one third of synthetic round-trip minutes per extra visit, 5 per same-day idle block and 3 per preference miss. D also charges 250 per moved start by default. These are arbitrary score units. Full-horizon utilization is fixed under identical workloads and calendars. Active resource-days measure consolidation, not throughput.

The outage removes the middle scheduled scanner interval for one hour. The cutoff is the earliest completed appointment end. Started appointments and a future non-scan booking are pinned. Other appointments cannot move into the past. A prior solution provides hints. Movement means a changed start. Affected bookings and collateral adjustments are distinguished without pretending to infer a unique cause.

validate.py imports no optimizer code. It recomputes interval conflicts, coverage, duration, hours, availability, daily load, ordering, exclusions, rest, lock and cutoff checks. Invalid output raises before display or export. No incumbent means no proposal. Greedy failure is UNKNOWN. CP-SAT uses one worker, seed 42 and a deterministic search budget of 0.35 with a 12-second wall cap in the dashboard and benchmark. OPTIMAL applies only to this model and its weights.

Approval and the change history live in the current browser session. Resetting the cohort or rest starts a fresh sandbox. No database, identity verification or actual appointment connections exist.
