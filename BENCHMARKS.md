# Benchmark results

Run `python benchmark.py` to rebuild [results.csv](results.csv), synthetic.json and the three SVG charts. Recorded on Windows, Python 3.14, OR-Tools 9.15.6755. Each row represents one run. Sizes 4, 8 and 12 × seeds 7, 19 and 41. All methods use the same requirements within each comparison. For disruption, every method starts from the same C schedule, closure and locks. A is deterministic earliest-fit, B resource CP-SAT, C participant CP-SAT, D change-aware repair. D has no separate initial objective.

| Stage | Method | Valid / attempted | Optimal proofs | Visits | Gaps min | Travel min | Utilization % | Finish block | Mean seconds | Moves |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Initial | A | 9/9 | — | 13.33 | 950 | 976.67 | 21.82 | 34.11 | .02 | — |
| Initial | B | 9/9 | 8 | 14.22 | 720 | 1076.67 | 21.82 | 31.56 | .40 | — |
| Initial | C | 9/9 | 6 | 11.33 | 413.33 | 843.33 | 21.82 | 37.44 | 1.07 | — |
| Closure | A | 8/9 | — | 12.88 | 798.75 | 956.25 | 20.58 | 33.88 | .02 | 14.62 |
| Closure | B | 9/9 | 8 | 13.89 | 656.67 | 1033.33 | 21.95 | 36.11 | .32 | 16.11 |
| Closure | C | 9/9 | 7 | 11.00 | 436.67 | 823.33 | 21.95 | 41.56 | .76 | 13.78 |
| Closure | D | 9/9 | 9 | 11.89 | 440 | 880 | 21.95 | 38.11 | .09 | 1.33 |

All 62 returned schedules passed with zero violations. One greedy repair stalled and has UNKNOWN status. Its valid-only averages are not matched against the other nine-case means. All wall times include model construction and checks, exclude rendering, and are averaged across attempts. Counts and time estimates are cohort totals averaged over instances. Working blocks omit overnight time. No confidence intervals, independent replication or clinical endpoints.

![Waiting](waiting.svg)
![Visits](visits.svg)
![Disruption](changed.svg)
