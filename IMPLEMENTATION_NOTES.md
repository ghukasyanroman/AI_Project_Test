# Implementation notes

## Project progression

| Deliverable | Role |
| --- | --- |
| 1 | Proposed delivery-route optimization, initially with hill climbing and simulated annealing. The group also considered a separate timetabling topic. |
| 2 | Selected symmetric Euclidean TSP. Specified three hill-climbing variants, annealing, two move operators, replay, an exact small-map reference and repeated experiments. |
| 3 | Implements and verifies the interactive lab for the December 5 presentation. |
| 4 | Uses the exported benchmark, paired differences, plots and methodology as evidence for the final report and source submission. |

## Model and algorithms

- Model points are immutable and can share coordinates while retaining distinct IDs. The depot is stored separately from the stop permutation. Every distance and displayed route includes the closing edge.
- The symmetric move set treats a tour and its reversal as equivalent. 2-opt excludes reversal of the entire stop list. Swap omits equivalent reversals and duplicates on short tours. Edge-delta calculations score a candidate in constant time. Accepted moves are materialized and their full distances are recomputed.
- Hill climbing uses a strict-improvement tolerance of the larger of `1e-9` and eight ULPs of the current distance. Steepest breaks near-ties by fixed move order and requires a full scan before accepting. First-choice uses a seeded lazy shuffle without replacement.
- Random restart lets each search use all remaining evaluations, so a new start begins only after a search reaches a local minimum. A restart draws a seeded new route distinct from the preceding current tour, then uses the selected hill-climbing variant. All hill-climbing scans, including partial scans, count toward the total. Search starts and accepted transitions are recorded separately.
- Annealing accepts equal-cost moves within the same tolerance as well as shorter moves. A longer move passes when a uniform draw is below `exp(-delta / temperature)`. Temperature is multiplied by the cooling factor after each attempt. The best recorded tour is returned.
- Held–Karp uses a bitmask for visited stops, a final-stop index and a predecessor for reconstruction. The cap is 12 total locations.

## Timing, trace and state

The specification for Deliverable 3 uses Python's `time.perf_counter()` in place of the browser timer mentioned in Deliverable 2. A dedicated trace-free pass measures optimization, including proposal generation and accepted-move updates. Building the distance matrix, computing the starting and exact reference tours, logging traces and rendering are outside the measured runtime. In the UI, a separate seeded pass records the trace and checks it against the timed result.

A trace frame holds immutable current and best tour references, scalar metrics, a move and its delta where applicable, and the actual decision context. Frames are sampled by evaluation count for larger runs, with search boundaries retained. Detailed traces on small maps can include every decision. Halt and inspection entries can share an evaluation number with the decision they describe. Annealing temperatures in proposal frames are the values used for acceptance, before that evaluation's cooling.

Playback uses Streamlit 1.44.1 timed fragments, with one increment per tick. The session cursor drives both the position slider and the displayed route. Pausing or navigating away stops autoplay. The application stores one search batch and one recent interactive experiment per session. A search batch is displayed only when its map, initial tour, selected methods, parameters and trace mode match the active specification. Map edits clear the prior batch. Deterministic matrices, starts and move lists use bounded caches.

## Full benchmark protocol

1. Generate six maps at each of 10, 25, 50, 100 and 200 total locations with map master seed **246346**. Each location is sampled from the same square over X and Y and rounded to two decimals. The first location is the depot.
2. Use trial master seed **246347**. For each map, derive ten independent pairs of initial-tour and search seeds. Each trial's four algorithms receive the same random start and search seed. Rotate method execution order across trials.
3. Use 2-opt and a maximum of **80,000** neighbor evaluations per method per trial. Random restart uses steepest HC and three additional restarts. Annealing uses **T₀ = 28** and **Tmin = 0.02**, with α = (Tmin/T₀)^(1/budget) ≈ **0.999909** so that it cools to Tmin exactly when the 80,000-evaluation budget runs out.
4. Warm up each method once per map. Run each paired trial for quality and again for timing, with traces off in both. Stopping conditions can cause different evaluation counts under the same ceiling.
5. Compute Held–Karp for 10-location maps only. Hit tolerance is relative `1e-9` or absolute `1e-8`. Zero-distance instances report 0% improvement when starting distance is zero and 0% gap if the returned and exact distances match.
6. Summarize by size and method with count, mean, sample standard deviation, minimum and maximum for the numeric measures. Optimal-hit rate is the mean of available hit indicators within each size/method group. The paired report subtracts the selected reference distance within each map/trial before aggregating.

Raw output records map/trial IDs, seeds, both tour permutations, parameter values, distances, timing, effort, accepted moves and termination. The delivered results contain all **1,200** rows. `methodology.json` records the generating environment. Use the **Prepare offline charts** button or `python -m experiments.run --output .local/report --plots` to generate an interactive HTML artifact for Deliverable 4.

## Interface choices

Map editing uses a point selector and numeric X/Y inputs. Plotly pan and zoom are available, and labels default off for large maps. Large searches use sampling, rapid playback uses saved frames, and full experiments run through the CLI. Quick experiments remain bounded and run on demand from Streamlit.
