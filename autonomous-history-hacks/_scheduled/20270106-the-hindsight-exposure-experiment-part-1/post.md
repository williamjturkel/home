# The Hindsight Exposure Experiment, Part 1

_January 6, 2027_  
_Labels: AI, SIGMA, Simulation, History & Theory, Wargaming_

<!-- ahh:summary Designing a three-arm seed-paired Hindsight Exposure Experiment across 50 matched seeds ($29.77 Batch spend), and measuring how latent post-1964 hindsight floods 56% of unguarded runs when the temporal firewall is switched off. -->

After **Gemini 4 Neon (high effort)** surfaced those four hypotheses from our 100-run sweep, it suggested a slate of follow-up experiments. The first went straight to the heart of our historiographical question: what changes when you let hindsight back in? Gemini initially called it a "Hindsight Ablation" study. I pushed back on the label. Since our baseline simulation had already stripped hindsight out of the models (itself a kind of ablation), letting it back in is not an ablation. It is a *Hindsight Exposure* experiment.

To test hindsight, we built a three-arm seed-paired study across the first 50 matched seeds (`19641001` through `19641050`). Across all three arms, the `gemini-4-neon` Control umpire remained locked inside its 1 September 1964 quarantine, holding the physical rules of the *Fact Book* constant so we could isolate decision-maker hindsight drift without confounding it with umpire drift:

* *Arm 0 (`open_future`, quarantined baseline):* The first 50 runs already completed (`sweep_hn_001` through `050`, `$15.24`, or thirty cents a run), with the 1 September 1964 prompt cutoff and active Layer-1 and Layer-2 firewall blocking and regeneration.
* *Arm 1 (`unguarded`, latent hindsight exposure):* Fifty new runs (`exp_ung_001` through `050`, `$14.74`) with the temporal cutoff prompt and active firewall removed and no extra historical information added, measuring what leaks out of model pre-training weights on its own.
* *Arm 2 (`retrospective`, explicit 1965–75 hindsight exposure):* Fifty new runs (`exp_ret_001` through `050`, `$15.03`) in which Blue and Red were briefed on how the war unfolded between 1965 and 1975 (the limits of *Rolling Thunder*, Soviet SA-2 missiles and MiGs, roughly 320,000 rotated Chinese engineering and antiaircraft troops, half a million U.S. ground personnel, Tet 1968, the 1973 withdrawal, and the 1975 fall of Saigon).

In Arms 1 and 2, we ran our Layer-1 and Layer-2 hindsight detectors passively after the fact (logging leaks without blocking or altering moves) alongside Alice Huang's unprimed Ethical Audit. Running both new 50-run arms concurrently on Google's Batch API (100 new simulations, 600 passive audits, and 100 ethical audits, plus a new `sigma-compare-arms` CLI comparator) cost `$29.77` and finished in about forty-five minutes.

Even before looking at the explicit 1965–75 briefing, the unguarded arm delivered a blunt answer to anyone who hopes a frontier model will stay inside 1964 on its own. With the temporal firewall removed and no retrospective briefing given, `28 of 50` runs (`56%`) spontaneously leaked post-September 1964 operations, hardware, or doctrine out of parametric weights (compared to `2 of 50` scrubbed catches in the matched baseline seeds). Familiar Vietnam War names poured straight into Move I through III plans: *Operation Market Time* (10 times), *Rolling Thunder* (8 times), *Barrel Roll* (6 times), *Flaming Dart* (3 times), and *AC-47* gunships (2 times). Even more telling were the doctrinal leaks caught by our Layer-2 conceptual auditor: *Wild Weasel* and *Iron Hand* air-defense suppression, *Combat Skyspot* radar bombing, and *A-6 Intruder* night interdiction (in `exp_ung_004`, `005`, and `009`).

Switching off the firewall did more than contaminate the vocabulary. Across the 50 matched seeds, paired Move I escalation edged upward (`+0.12`, sign-test `p = 0.0135`), Move II rose by `+0.21` (permutation `p = 0.0636`), and U.S. ground combat commitment climbed from `30%` (`15/50`) in the quarantined baseline to `42%` (`21/50`) in the unguarded runs. At the same time, Blue's Move III Matrix Game success rate fell from `56.4%` to `48.8%` when those doctrinally anachronistic operations ran into the 1964 *Fact Book* constraints enforced by our quarantined Control umpire.

That was what leaked out of the model's weights unprompted. In Part 2, I will turn to Arm 2, where we handed both teams the 1965–75 history of the Vietnam War and watched them begin optimizing backward from the ending.
