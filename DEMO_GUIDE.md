# December 5 live demo

**Saturday, December 5, 2026 · CS246/346 Artificial Intelligence · American University of Armenia**

Start Streamlit before the presentation. Leave **Route Playground** open and make sure the browser text is readable on the projector. The walkthrough takes about six minutes.

| Time | What to click | What to explain |
| --- | --- | --- |
| 0:00–0:50 | Select **A · First optimization** and click **Load Demo Scenario**. Point at the depot and crossing starting route, then click **Run optimization**. | The driver starts and ends at the depot and visits each stop exactly once. Both methods start at **496.88** units on the same map with the same 2-opt neighborhood. |
| 0:50–1:35 | Open **Compare Algorithms**. Point out the two final routes, then open **Search progress**. | Both methods reach the exact optimum of **284.32** units. Steepest HC needs **100** evaluations; SA uses its full **400**-evaluation budget because it cools from T₀ to Tmin over that budget. Contrast evaluation count and measured runtime. Current distance can rise in SA while the best-so-far line never rises. |
| 1:35–2:30 | Return to **Route Playground**, load **B · A local minimum**, run, then go back to **Compare Algorithms**. Expand the random-restart statistics. | A complete scan verifies the steepest result is locally minimal at **283.58**. After that search ends, a new start lets restart HC find **262.23**, the exact Held–Karp optimum, within the shared 480-evaluation ceiling. |
| 2:30–4:10 | Load **C · A longer move helps**, run, open **Algorithm Explorer**, select **Simulated Annealing**, and step forward twice. Step once more. | The shared tour is already the local minimum. Evaluation **2** accepts a longer move because its draw falls below the displayed probability. The changed edges and positive delta show what happened. Evaluation **3** produces a new best. Select **Returned** to view the result retained by SA. |
| 4:10–5:05 | Load **D · Larger map**, run, and open **Compare Algorithms → Quality and effort**. | There are 150 locations. First-choice can move without scoring a complete neighborhood each time. Compare measured runtime and evaluations independently. The exact metrics are unavailable at this size. |
| 5:05–6:00 | Open **Experiments and Insights**. Switch metrics to **Gap to optimum (%)** or **Optimal-hit rate (%)**. | The full dataset covers 30 maps and 1,200 results. Each paired trial shares its start and budget. Exact information is available for the six ten-location maps. |

Use **C** as the anchor if presentation time is tight. It shows a verifiable local minimum, an accepted longer move, a subsequent improvement, and a comparison against the exact optimum. B and C share the nine-location map generated with seed 10. The preset restores the correct starting tour and parameters in one click.

## Offline setup

Install the runtime dependencies on the presentation laptop in advance. Run the command below from the project root and open the local URL printed in the terminal. The local server, examples, chart scripts and benchmark work with the internet disconnected.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If the lab is already installed in the active environment, `python -m streamlit run app.py` also works. If a run appears stale after a settings change, load the scenario again and run it from the Playground.

## Likely questions

| Question | Answer |
| --- | --- |
| Why does hill climbing stop at a local minimum? | The selected single move yields no strictly shorter tour anywhere in the current neighborhood. A different neighborhood, new start or longer move can expose a route outside that neighborhood. |
| Why do steepest and first-choice HC need different numbers of evaluations? | Steepest scores a complete neighborhood before committing. First-choice shuffles the neighborhood and stops its scan at the first improvement. Both check a full neighborhood before declaring a local minimum. |
| How is random-restart effort counted? | The first search starts from the shared tour. A new start begins only after a search reaches a local minimum, and every search draws from the same total budget. Changing the start itself is recorded as a restart. |
| Why is the annealing move at evaluation 2 useful? | At the configured temperature its acceptance draw is below the calculated probability. The resulting route makes a shorter next move available, which is the move taken at evaluation 3. |
| Why can annealing’s returned route differ from its last current route? | It retains the minimum-distance tour encountered across all accepted states, including the start, even if the current route becomes longer later. |
| Why compare effort and wall-clock time? | An evaluation is a scored candidate for every method. The surrounding computations differ, and runtime also depends on the machine. |
| How is the exact optimum computed? | Held–Karp uses subset dynamic programming over visited sets and final stops, then adds the return edge. The exponential state count motivates the 12-location cap. |
| How were exact hits checked? | Returned and exact distances match within relative tolerance 10⁻⁹ or absolute tolerance 10⁻⁸. |

## Contribution template

Fill this in together before presenting.

| Team member | Work contributed | Feature to demonstrate | Implementation decision to explain |
| --- | --- | --- | --- |
| Roman Ghukasyan |  |  |  |
| Elen Aydinyan |  |  |  |
| Levon Hakobyan |  |  |  |
