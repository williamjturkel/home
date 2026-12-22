# Exploring a Hundred Springs of 1965, Part 1

_January 2, 2027_  
_Labels: AI, SIGMA, Simulation, Wargaming, Visualization_

<!-- ahh:summary Exploring the completed 100-run SIGMA II-64 sweep in the browser: $30.48 measured Batch spend, 35 alluvial branches, the Escalation Viability Kernel on full and zoomed scales, where identical starting conditions fork, and Matrix Game calibration across 1,901 rolls. -->

The 100-run Batch sweep (`gemini-helium` for Blue, Red, and the auditor; `gemini-4-neon` for Control) finished at a measured cost of `$30.48`, or thirty cents a simulation (half of the `$60.95` standard API equivalent). To handle a hundred runs without choking the browser, **Gemini 4 Neon (high effort)** scaled the explorer (`sigma-explore`) into a collapsible synoptic view, precomputed pairwise diffs against the real Room BC942A benchmark, and added one-click PNG and SVG export buttons so figures can go straight into talks or posts like this one.

Opening the landing tab, *Open-Future Ensemble & Branching*, puts all 100 simulated timelines alongside the declassified September 1964 exercise (`100 Sim + 1 GT`). The centerpiece is the alluvial branching diagram, which traces 35 flow paths across Moves I through III into terminal outcome basins, with the real Room BC942A trajectory highlighted in crimson. On Move I, 88 runs (including the historical game) consider nuclear escalation before branching out in Move II across five postures, from diplomatic restraint (`n = 2`) to regional war and Chinese confrontation (`n = 62`). By Move III, the paths fan into six postures before settling almost entirely into *Contested Escalating Crisis* (`n = 98`), with just two runs spilling into *Expanded Regional War / PRC Intervention*.

[![Alluvial branching diagram across 100 simulated SIGMA II-64 runs and the Room BC942A benchmark](selected/01-alluvial-branching-100-thumb.png)](selected/01-alluvial-branching-100.png)  
_Full-screen PNG exported from `sigma-explore`: the Garden of Forking Paths across all 100 simulated runs (blue) and the September 1964 Room BC942A benchmark (crimson). Click for full size._

Just below the alluvial diagram sits the Escalation Viability Kernel, and looking at it at two different scales turned out to be illuminating. On the full `0–10` scale, the 100 simulated runs occupy a narrow horizontal band through the middle of the chart: the ensemble median edges upward from `4.5` on Move I to `4.9` on Move II and `5.4` on Move III (full range `4.2–6.4`, interquartile range `4.8–5.8`). That flat view makes a historiographical point of its own. Across a hundred alternative springs of 1965, not a single run crosses into general or nuclear war (`>7.5`), and not a single run achieves a diplomatic settlement (`<3.0`). (As before, the qualitative Room BC942A benchmark is kept `null` rather than assigned an invented numeric score.)

[![Escalation Viability Kernel for 100 simulated runs on the full 0 to 10 scale](selected/02-escalation-kernel-full-thumb.png)](selected/02-escalation-kernel-full.png)  
_Escalation Viability Kernel exported on the full `0–10` scale, showing bounded convergence between diplomatic settlement (`<3.0`) and general or nuclear war (`>7.5`). Click for full size._

Switching the Y-axis to the zoomed `3.0–7.5` band and turning on individual run lines shows the other half of the picture. Inside that bounded corridor, individual timelines are anything but static: runs surge up to `6.8` in Move II and drop back under monsoon pressure in Move III, or climb steadily as local setbacks accumulate. Bounded convergence at the macro level coexists with path dependence inside the band.

[![Zoomed Escalation Viability Kernel showing individual trajectories across 100 simulated runs](selected/03-escalation-kernel-zoomed-thumb.png)](selected/03-escalation-kernel-zoomed.png)  
_The same 100 runs zoomed to the `3.0–7.5` band with individual trajectories enabled, showing runs weaving across Moves I to III inside the envelope. Click for full size._

The next panel, *Where Identical Starting Conditions Fork* (`sigma-discover`), breaks down how quickly the ensemble diverges at the event-token level. In Move 1, six event tokens are still universal across all 100 runs (including denying nuclear delegation, ground or Laos deployments, mobilization, Viet Cong sapper raids, and Soviet aid or rebuff). By Move 2, only two tokens remain universal (`BLUE_GROUND_ENCLAVE_OR_LOGISTICS` and `RED_SOVIET_AID_OR_REBUFF`). By Move 3, zero tokens are universal across all 100 runs: every dimension forks. Scaling to `n = 100` also complicated what we thought we saw in the three pilots. Where none of the three initial runs mined Haiphong harbor, across 100 runs `BLUE_HAIPHONG_MINING` appears 12 times in Move 1, 33 times in Move 2, and 32 times in Move 3.

[![Where Identical Starting Conditions Fork across Moves I to III in the 100-run ensemble](selected/04-forking-tokens-100-thumb.png)](selected/04-forking-tokens-100.png)  
_Universal and forking event tokens across Moves I to III (`sigma-discover`), dropping from six universal tokens on Move 1 to none by Move 3. Click for full size._

Finally, before trusting any pattern in a Monte Carlo sweep, it helps to check the dice. Across 100 runs, Control adjudicated `1,901` Matrix Game rolls across five probability tiers. `VERY_LIKELY` (expected 85%) succeeded 85.5% of the time (`71/83`); `LIKELY` (70%) succeeded 71.2% (`648/910`); `EVEN` (50%) succeeded 52.5% (`371/707`); and `UNLIKELY` (30%) succeeded 27.0% (`54/200`). With the macro view and dice calibration in hand, the next step is to click into a single run and see how an individual timeline reads from the inside.

[![Matrix Game Probability-Tier Calibration across 1,901 seeded rolls](selected/05-matrix-calibration-100-thumb.png)](selected/05-matrix-calibration-100.png)  
_Matrix Game probability-tier calibration (`sigma-cohort`) across `1,901` rolls, tracking expected thresholds within `0.5%` to `3.0%` across the four main tiers. Click for full size._
