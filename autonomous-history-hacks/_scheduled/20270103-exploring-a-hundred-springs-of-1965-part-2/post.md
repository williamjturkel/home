# Exploring a Hundred Springs of 1965, Part 2

_January 3, 2027_  
_Labels: AI, SIGMA, Simulation, Wargaming, Archives_

<!-- ahh:summary Drilling into a single simulated run in sigma-explore (sweep_hn_001, Move 3): claim-linked Fact Book and scenario drawers, Highest Executive Authority rulings, side-by-side Blue and Red strategies, Matrix Game rolls with weighed pros and cons, and the Move 3 provenance audit. -->

Macro charts show the shape of a hundred timelines, but a historian still wants to read a single move from the inside and check its footnotes. Clicking the second tab of `sigma-explore`, *Single-Run Drill-Down & Sources*, lets you pick any of the 101 runs (or jump straight to `Real Room BC942A`) and walk through Moves I to III alongside the Senior Critique, Ethical Audit, and Temporal Auditor log. Here I opened the first simulated run, `sweep_hn_001` (seed `19641001`, final escalation `5.2`), on Move 3: *"Monsoon Shields Hanoi Logistics and Boosts Geneva Push as Saigon Stumbles into Brittle Stalemate."*

The first bullet under Military Developments reports that Southwest Monsoon weather averaging 85 percent cloud cover with thunderstorms to 70,000 feet degraded USAF and Seventh Fleet reconnaissance over the Laos panhandle. Right beneath the outcome card sit the inline claim-linked source chips that replaced the flat bottom row from our pilot runs. Clicking `Fact Book Page 233` slides open a verification drawer backed by `sigma-source`, showing the Vision-cleaned LBJ Library page (`[CONFIDENTIAL crossed out]`) with `"85 percent during the Southwest Monsoon to include thunderstorms up to 70,000 feet"` highlighted in place. Every figure in the narrative can be checked against the declassified source in one click.

[![Move 3 outcome in sweep_hn_001 with the Fact Book Page 233 verification drawer open](selected/01-move3-factbook-drawer-thumb.png)](selected/01-move3-factbook-drawer.png)  
_Clicking `Fact Book Page 233` under Move 3's narrative opens the Vision-cleaned LBJ Library page in the side drawer, highlighting the Southwest Monsoon cloud-cover and thunderstorm figures cited in the simulation. Click for full size._

Scrolling down brings up the panel that had been hidden by a JavaScript bug during the pilot runs: *Highest Executive Authority Rulings*. Control renders separate directives for both sides. President Johnson authorizes graduated air interdiction south of the 19th parallel, civilian-contracted work on the Bangkok-Korat pipeline, and emergency Far East lighterage while keeping three STRICOM divisions on alert for Berlin and barring overt incursions into Cambodia. Chairman Mao and President Ho authorize urban agitation in Saigon and Hue, diplomatic notes proposing a 14-nation Geneva Conference, and nocturnal panhandle logistics while withholding regular Chinese ground divisions to avoid provoking strikes on Hanoi and Haiphong. Each ruling carries its own inline `E-1-Blue` and `E-1-Red` chips.

[![Highest Executive Authority Rulings for President Johnson and Chairman Mao and President Ho](selected/02-executive-rulings-grounded-thumb.png)](selected/02-executive-rulings-grounded.png)  
_Control's Highest Executive Authority Rulings for Blue (LBJ) and Red (Mao and Ho) on Move 3, each linked inline to Initial Scenario pages. Click for full size._

Below the rulings, the submitted strategies and courses of action for Blue Team (U.S. officials) and Red Team (American officials roleplaying Peking, Hanoi, and the Viet Cong) sit side by side. Clicking `E-1-Blue Page 70` under Blue's strategy opens the `SECRET - NOFORN` scenario briefing in the drawer, highlighting the September 1964 Buddhist compromise, Premier Khanh's diluted power, De Gaulle's push for neutralization, and the intelligence estimate projecting China's first nuclear test for mid-1965.

[![Side-by-side Blue and Red Move 3 strategies with Initial Blue Scenario Page 70 open in the drawer](selected/03-strategies-e1blue-drawer-thumb.png)](selected/03-strategies-e1blue-drawer.png)  
_Blue and Red Team strategies side by side, with `E-1-Blue Page 70` open in the source drawer showing the 1964 scenario framing on Saigon politics, De Gaulle, and China's projected nuclear test. Click for full size._

Next comes the engine room of the turn: *True Matrix Game Adjudication Rolls* (`10 actions`: `Blue 2/5 succeeded`, `Red 4/5 succeeded`, filterable by side or friction). Expanding `BLUE-M03-01` (Ambassador Taylor pressing Khanh and rival ARVN generals to broaden the Saigon coalition) displays the pros and cons Control weighed before assigning `UNLIKELY (<= 0.30)`. The seeded roll lands at `0.773` on the visual gauge, returning `FAILURE_OR_BACKFIRE`, with Control's written rationale and inline scenario chips right beside it. Immediately below, `BLUE-M03-02` (resuming civilian-contracted pipeline construction in Thailand) is rated `LIKELY (<= 0.70)`, rolls `0.643`, and succeeds.

[![True Matrix Game Adjudication Rolls showing expanded pros and cons and visual roll gauges](selected/04-matrix-rolls-pros-cons-thumb.png)](selected/04-matrix-rolls-pros-cons.png)  
_The Matrix Game adjudication table for Move 3, showing expanded pros and cons, probability tier and roll gauge, outcome badge, and Control's grounded rationale. Click for full size._

At the bottom of the move sits the *Source Grounding & Provenance Audit*, which flips the relationship around. Instead of going from claim to document, it lists all `14` claim-linked primary sources (plus `3` background pages) and shows every claim each page grounded. `E-1-Red Page 85`, for instance, grounds seven separate claims across Blue, Red, and Control; clicking `Inspect Highlighted Page` opens the verbatim briefing on the mined destroyer in Saigon harbor and Washington's erroneous aerial intelligence about a Chinese light division in Northern Laos. Having traced a single move down to its primary sources, the next post looks at the final two tabs: the three-pane Fog-of-War view and diffing our closest simulated run against real Room BC942A.

[![Source Grounding and Provenance Audit for Move 3 with Initial Red Scenario Page 85 open](selected/05-provenance-audit-e1red-thumb.png)](selected/05-provenance-audit-e1red.png)  
_The Move 3 Source Grounding & Provenance Audit mapping 14 primary sources back to individual claims, with `E-1-Red Page 85` open in the side drawer. Click for full size._
