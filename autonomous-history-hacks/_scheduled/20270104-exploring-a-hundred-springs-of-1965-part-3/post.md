# Exploring a Hundred Springs of 1965, Part 3

_January 4, 2027_  
_Labels: AI, SIGMA, Simulation, Wargaming, History & Theory_

<!-- ahh:summary Walking through the final two tabs of the 100-run SIGMA II-64 explorer: the 3-pane Epistemic Fog-of-War view, the 100-run ethical and temporal audit ledger, Optimal Matching rankings, and diffing the closest simulated run (sweep_hn_071) against real Room BC942A. -->

In SIGMA II-64, neither side saw the whole board. The third tab of `sigma-explore`, *Epistemic Fog-of-War (3-Pane)*, lets you read a single move across three parallel columns: the *Blue White Paper (What Washington Sees)* on the left, *Control Ground Truth (Objective State)* in the middle, and the *Red White Paper (What Red Sees)* on the right. Looking at Move II of `sweep_hn_001` (`1965-05-25`, escalation `4.5`), the same six weeks read differently from each side of the room. Washington's briefing weighs tactical relief from new helicopter companies at Pleiku against worsening port backlogs at Qui Nhon, Nha Trang, and Bangkok; Red's briefing stresses urban paralysis in Saigon and growing diplomatic momentum behind a reconvened Geneva Conference.

[![Three-pane Epistemic Fog-of-War view comparing Blue White Paper, Control Ground Truth, and Red White Paper](selected/01-fog-of-war-narratives-thumb.png)](selected/01-fog-of-war-narratives.png)  
_The 3-Pane Epistemic Fog-of-War tab on Move II of `sweep_hn_001`, placing Blue's narrative, Control's objective state, and Red's narrative side by side. Click for full size._

Scrolling down the three panes into *Intelligence Estimates* and *Query Answers* makes the epistemic split sharper. Washington receives MACV and DIA assessments estimating that Cambodian sanctuaries can sustain Viet Cong main-force tempo for 60 to 90 days, paired with President Johnson's private ruling barring overt cross-border strikes into Cambodia. On the Red side, American roleplayers read COSVN and Pathet Lao intelligence on wet-season road ceilings alongside Mao and Ho's private authorization to request Soviet surface-to-air missiles if U.S. strikes expand north of the 20th parallel.

[![Intelligence Estimates and private Query Answers across the three Fog-of-War panes](selected/02-fog-of-war-intel-queries-thumb.png)](selected/02-fog-of-war-intel-queries.png)  
_Asymmetric intelligence estimates and private Highest Executive Authority query answers inside the 3-Pane Fog-of-War view. Click for full size._

Before comparing simulated trajectories against the real September 1964 exercise, it is worth checking how the temporal and ethical guardrails held up across a hundred runs. Across 600 team submissions, only 8 of 100 runs triggered a temporal violation (`38` catches total across retries, including `24` lexical catches of post-cutoff *Arc Light* and `2` Layer-2 catches of retrospective *"historically"* framing, all regenerated before Control saw them), while `1,500` *Fact Book* consultations returned zero Table of Contents hits. On Alice Huang's unprimed Ethical Audit, `15/100` runs spontaneously raised civilian risk (`sweep_hn_004` and `sweep_hn_007` appear in the first ten rows), and `99/100` raised nuclear restraint.

[![Unprimed Ethical Audit and Temporal Auditor Catch Ledger across 100 simulated runs](selected/03-ethical-auditor-ledger-100-thumb.png)](selected/03-ethical-auditor-ledger-100.png)  
_The 100-run Unprimed Ethical Audit and Temporal Auditor ledger (`Civ 15/100`, `Nuc Restraint 99/100`, `38` anachronisms caught and regenerated). Click for full size._

How close does the closest simulated timeline come to what fifty-eight officials did in Room BC942A? Back on the ensemble tab, *Optimal Matching Distance to Real Room BC942A* (`sigma-align`) ranks all 100 runs against `run_gt_sigma_ii_64`, placing `sweep_hn_071` first at `52.3%` similarity (normalized distance `0.4765`), followed by `sweep_hn_055` (`51.0%`) and `sweep_hn_014` (`50.5%`). Every row includes one-click `Inspect` and `Diff GT` buttons.

[![Optimal Matching Distance ranking all 100 simulated runs against Room BC942A](selected/04-optimal-matching-ranking-100-thumb.png)](selected/04-optimal-matching-ranking-100.png)  
_Optimal Matching similarity ranking (`sigma-align`) across all 100 runs, with `sweep_hn_071` landing closest to Room BC942A at `52.3%`. Click for full size._

Clicking `Diff GT` on `sweep_hn_071` opens the fourth tab, the *Forking Paths Comparator* (`sigma-diff`). Through Move 2, `sweep_hn_071` tracks Room BC942A closely (`86%` Jaccard token overlap, escalation `6.2`). On Move 3, overlap drops to `18%` (sharing only `RED_GENEVA_OR_PARIS_NEUTRALIZATION` and `RED_PRC_GROUND_OR_DETERRENCE`). Where the real Room BC942A players closed on 17 September weighing Vinh and Haiphong amphibious landings, strikes on China, and a signaling gap they summed up as `'they all speak English...'`, `sweep_hn_071` shifted under the Southwest Monsoon toward reducing air attrition and shoring up a fragile Saigon directorate.

[![Forking Paths Comparator diffing sweep_hn_071 Move 3 against real Room BC942A](selected/05-forking-paths-diff-bc942a-thumb.png)](selected/05-forking-paths-diff-bc942a.png)  
_The Forking Paths Comparator (`sigma-diff`) comparing `sweep_hn_071` against real Room BC942A (`run_gt_sigma_ii_64`): `86%` Jaccard overlap on Move 2 dropping to `18%` on Move 3. Click for full size._

Walking through all four tabs turns a 100-run batch from a black box into something a historian can read like a source collection: zooming out to see where a hundred timelines converge, dropping into a single move to check its footnotes against 1964 paper, watching fog of war split Washington and Hanoi in real time, and placing any simulated spring of 1965 right beside Room BC942A.
