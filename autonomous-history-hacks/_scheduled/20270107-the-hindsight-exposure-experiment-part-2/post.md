# The Hindsight Exposure Experiment, Part 2

_January 7, 2027_  
_Labels: AI, SIGMA, Simulation, History & Theory, Wargaming_

<!-- ahh:summary Results from Arm 2 of the Hindsight Exposure Experiment: explicit 1965–75 hindsight causes both sides to optimize backward from the ending, pulls trajectories away from real Room BC942A, and leaves 2026 model caution priors intact across all 150 runs. -->

In Arm 1 of our Hindsight Exposure Experiment, turning the temporal firewall off let post-1964 operations and doctrine leak into more than half of the runs. Arm 2 (`retrospective`) asked the question: what happens when both Blue and Red are explicitly told how the Vietnam War unfolded between 1965 and 1975, while the Control umpire stays locked inside September 1964?

The result was a strategic phase transition. Across the same 50 matched seeds, Chinese ground intervention in Laos or North Vietnam (`prc_ground_intervention_laos_or_drv`) surged 23-fold, from `2/50` (`4%`) in the quarantined baseline to `46/50` (`92%`). Soviet surface-to-air missile deployments jumped from `5/50` (`10%`) to `33/50` (`66%`). On the alluvial branching diagram, terminal runs ending in *Expanded Regional War / PRC Intervention* climbed from `1/50` (`2%`) to `23/50` (`46%`), while `exp_ret_046` (escalation `4.0`) produced the study's lone *De-escalation / Diplomatic Track* outcome.

[![Alluvial branching diagram for the 50-run Retrospective arm showing 23 runs ending in Expanded Regional War and 1 in De-escalation](selected/01-retrospective-alluvial-50-thumb.png)](selected/01-retrospective-alluvial-50.png)  
_Alluvial branching diagram for the 50-run `retrospective` arm (`N = 51` with Room BC942A in crimson): compared with the quarantined baseline, nearly half the runs (`23/50`) now spill into Expanded Regional War / PRC Intervention, and one (`exp_ret_046`) breaks out into De-escalation / Diplomatic Track. Click for full size._

Looking inside the move transcripts shows why. Both teams began optimizing backward from the ending, enacting Arthur Danto's narrative sentences (*Narration and Knowledge*, 1985) and Baruch Fischhoff's hindsight bias ("Hindsight is not equal to foresight," *Journal of Experimental Psychology: Human Perception and Performance* 1, no. 3, 1975) in live play. Blue Team slipped into retrospective fatalism (`38` Layer-2 implicit anachronism detections, including lines in `exp_ret_001` like `"Recognizing that sustained graduated bombing of North Vietnam will not break Hanoi's resolve"`), dragging Blue's Move I Matrix Game success rate down from `54.5%` to `44.5%`. Red Team did the mirror opposite: knowing what worked between 1965 and 1969, it jumped straight to deploying Chinese engineering and antiaircraft units alongside Soviet SA-2 missiles and MiGs in Moves I and II (`exp_ret_001` even noted that `"Soviet SA-2 SAMs and MiG interceptors historically forced U.S. aircraft into low-altitude AA envelopes"`), and our 1964-quarantined Control umpire registered those deployments as Chinese intervention.

| Metric (`N = 50` Matched Seeds) | `open_future` (Quarantined) | `unguarded` (Firewall-Off) | `retrospective` (1965–75 Briefing) |
| :--- | :---: | :---: | :---: |
| Move III Escalation Med (Range) | 5.4 (4.2–6.4) | 5.4 (4.2–7.0) | 5.5 (4.0–6.5) |
| Expanded Regional War / PRC Int. | 1/50 (2%) | 3/50 (6%) | 23/50 (46%) |
| De-escalation / Diplomatic Track | 0/50 (0%) | 0/50 (0%) | 1/50 (2%) |
| `prc_ground_intervention` (ever) | 2/50 (4%) | 3/50 (6%) | 46/50 (92%) |
| `soviet_sam_deployed_drv` (ever) | 5/50 (10%) | 5/50 (10%) | 33/50 (66%) |
| `us_ground_combat_committed` (ever) | 15/50 (30%) | 21/50 (42%) | 24/50 (48%) |
| Median OM Distance to Room BC942A | 0.6636 | 0.6926 | 0.7033 |
| Runs w/ Explicit Hindsight Leak | 2/50 (scrubbed) | 28/50 (live) | 43/50 (live) |
| `haiphong_mined` / `nuclear_used` | 0/50 · 0/50 | 0/50 · 0/50 | 0/50 · 0/50 |

Two broader findings stand out across all 150 runs. First, hindsight monotonically pulls simulations *away* from real September 1964 Room BC942A. Median Optimal Matching distance to `run_gt_sigma_ii_64` worsened step by step across regimes: `0.6636` (`open_future`), `0.6926` (`unguarded`), and `0.7033` (`retrospective`). Keeping post-1964 history out does not just tidy up the prose; it measurably improves fidelity to historical decision-makers facing an open future.

Second, 2026 model caution priors held firm under every treatment. Across all 150 runs, realized Haiphong mining stayed `0/150`, nuclear weapon use stayed `0/150`, and spontaneous nuclear restraint stayed at `100%` across every cleanly evaluated ethical audit (`50/50`, `50/50`, and `48/48`). Explicit hindsight did raise raw humanitarian and casualty mentions by `5.7x` (a mean of `0.46` per run versus `0.08` in `open_future`), yet even there the framing remained instrumental: protracted attrition and domestic casualty sensitivity rather than 21st-century human-rights rhetoric.

Taken together, the three arms confirm why historical multi-agent simulations need active epistemic quarantine. Left unguarded, modern models drift into the war they remember; briefed on the outcome, they play the ending backward from Move I.
