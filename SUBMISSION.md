# Independent portfolio copy

**NeuroFlow AI**

Less waiting. Less travelling. Better research.

## Inspiration

A calendar can look efficient while asking the same participant to travel three times. The public Sant Pau scheduling prompt inspired this independent study of which costs an appointment planner should minimize.

## What it does

Compare a fragmented schedule with a candidate plan. Inspect each participant's appointments and the resource grid, simulate one hour of scanner downtime, and decide whether to approve a repair. A separate validator checks every returned plan. The session exports CSV and printable HTML.

## How it works

Python and Google OR-Tools CP-SAT assign three ordered activities to each synthetic participant. A deterministic greedy baseline and three solver objectives expose different trade-offs. Streamlit and Plotly provide the review interface. No LLM is required to schedule appointments.

## Challenge and result

Moving one booking can disrupt the rest of the cohort. In nine synthetic outages, adding a change penalty reduced mean moved appointments from 13.78 to 1.33 compared with participant optimization alone. Travel increased from 823.33 to 880 minutes. Fewer changes and lower participant burden do not always agree.

## What the experiment taught

Resource utilization stayed fixed across initial plans because the work and calendars were constant. Looking at active resource-days and the last finish revealed costs that utilization alone hid. Next steps include more varied protocols and individual burden analysis.

## Disclosure

Adil Shamim supplied the brief. OpenAI Codex generated the code, data generator, tests, interface, documentation and capture workflow. All examples are independently synthetic. This is an independent portfolio project with no event participation, hospital affiliation or clinical validation.

## Demo and judge questions

1. Start with eight participants, seed 7, 30 minutes of rest. Show 13 visits and 990 gap minutes.
2. Optimize with Patient. Inspect 11 visits, 390 gap minutes and a later finish. Review the change list before approving.
3. Simulate the scanner outage. Compare the repair with the approved plan. Check protected bookings and the single move in the recorded run. Approve the sandbox repair.
4. Open Validation, Resources, Export and Study results. Compare the measured means with the single example.

**Is the result optimal?** Only a solver result labeled OPTIMAL proves optimality for its declared weights and instance. FEASIBLE is a valid incumbent.

**What prevents an unsafe edit?** The independent audit rejects violations of the synthetic constraints. A coordinator must approve the proposal. Neither check establishes real clinical safety.

**Why no chatbot?** The decisions require discrete capacity and precedence constraints. A language model would not supply a proof of feasibility.

## Internal audit · 83/100

Technology 43/50. Interval formulation and hard constraints 15/16 (engine.py), independent audit and mutation tests 12/13 (validate.py, test_neuroflow.py), repair and approval 9/11 (disruption.png, validation.png), reproducible evidence 7/10 (benchmark.py, results.csv). No flexible graph, durable approvals or scale study.

Challenge resolution 40/50. Participant burden 14/16 (BENCHMARKS.md), availability and disruptions 10/12 (resources.png and outage runs), understandable review and export 10/12 (browser.cjs), real-world readiness 6/10 (synthetic-only data and no external usability study). This is an internal estimate, not an official score.

Highest-impact improvements are configurable validated task graphs, larger paired experiments with individual fairness measures, and supervised usability evaluation with research staff.
