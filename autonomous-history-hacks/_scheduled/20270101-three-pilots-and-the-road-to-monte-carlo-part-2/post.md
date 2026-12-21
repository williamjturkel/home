# Three Pilots and the Road to Monte Carlo, Part 2

_January 1, 2027_  
_Labels: AI, SIGMA, Simulation, Wargaming, Archives_

<!-- ahh:summary Auditing Move 1 primary-source citations in the browser explorer, re-transcribing 476 core LBJ Library pages with Gemini Vision, switching to Gemini Helium on the Batch API, running a 2-run smoke test, and launching a checkpointed 100-run Monte Carlo sweep. -->

In the single-run drill-down tab of `sigma-explore`, each move opens onto a narrative outcome alongside buttons for the Senior Critique, the Unprimed Ethical Audit, and the Temporal Auditor Log. At the bottom of the Move 1 card for `gemini_v2_pilot_01` sat a row of yellow primary-source citation pills. Clicking a pill opened the corresponding declassified page in a side drawer, which looked reassuring until I started reading what was inside. The pills were not tied to any claim in the move text, and it was not obvious why half of those pages had been retrieved at all.

[![Move 1 narrative outcome for gemini_v2_pilot_01 in the Single-Run Drill-Down view](selected/01-sigma-move1-drilldown-thumb.png)](selected/01-sigma-move1-drilldown.png)  
_The Single-Run Drill-Down view in `sigma-explore` showing Move 1 outcomes for `gemini_v2_pilot_01`. Click for full size._

[![Bottom of Move 1 showing the flat row of unattributed primary-source citation pills before the grounding fix](selected/02-sigma-move1-citation-pills-thumb.png)](selected/02-sigma-move1-citation-pills.png)  
_Before the grounding fix, Move 1 pooled Blue's, Red's, and Control's retrieved pages into a flat alphabetical row at the bottom, including Table of Contents and section-divider hits (`Fact Book Page 4` and `Page 193`). Click for full size._

Asking **Gemini 4 Neon (high effort)** to inspect Move 1 turned up four bugs, all of which we fixed in the command-line layer first and then surfaced in the browser:

* *Table of Contents and section-divider hits:* Broad `OR` keyword queries in SQLite FTS5 ranked `Fact Book` Page 4 (the Table of Contents) and Page 193 (a Logistic Capabilities section divider) at the top because contents pages pack many keywords onto a single sheet.
* *A flat, unattributed pill pool:* `sigma-inspect` merged Blue's, Red's, and Control's retrieved pages into one alphabetical list at the bottom of the card without recording who consulted each page or which claim it supported.
* *Missing Initial-Scenario provenance:* Several Move 1 details (the mined destroyer in Saigon harbor, the Bangkok-Korat pipeline, the 11th Air Assault Division alert, CINCPAC's nuclear request) came from `E-1-Blue` and `E-1-Red` injected into the prompt, which had no citation links.
* *Silent UI bugs:* The Move 1 view checked `rulings.length` on a dictionary object (`executive_rulings`), which hid Johnson's and Mao and Ho's Highest Executive Authority rulings.

**Gemini 4 Neon (high effort)** added a `sigma-grounding` CLI command, filtered out contents and divider pages in `retriever.py` (so queries returned substantive pages like Page 228 on port lighterage instead of Page 193), and updated `matrix_adjudicator.py` so Control emits explicit `supporting_citations` per action. In the explorer, the disconnected bottom row became inline claim-linked chips sitting under each ruling and action, opening the drawer with a banner explaining why the page was linked and highlighting the matched terms in place.

Reading those verbatim pages inside the drawer exposed one more thing worth fixing before scaling up: the older OCR on the 1960s LBJ Library scans was noisy. Using `gemini-3.8-flash` in Vision mode (150 DPI page images, zero thinking budget, temperature zero), we wrote a resumable script (`reocr_sigma_primary.py`) and re-transcribed all 476 pages of the four core SIGMA II-64 primary PDFs for `$1.23`, then rebuilt the SQLite index.

Around the same time, Google replaced Gemini 4 Hydrogen with Gemini Helium (`gemini-helium`), priced at `$1.50` per million input tokens and `$7.50` per million output tokens (half off in Batch mode) while using roughly a third fewer output tokens on comparable tasks. Pairing `gemini-helium` for Blue, Red, and the auditor with `gemini-4-neon` for Control brought our projected 100-run Batch cost down to about thirty dollars.

Rather than jumping straight to a hundred runs, we built a checkpointed batch runner (`bin/sigma-batch-sweep`) and ran a two-run live Batch API smoke test (`smoke_hn_001` ending at escalation 4.8, `smoke_hn_002` at 5.6). Measured cost landed at `$0.27` and `$0.29` per run (projecting `$28.17` for 100 runs), with zero temporal rejections across all six team moves and 100% substantive Vision-cleaned *Fact Book* citations (Pages 55, 187, 197, 228, and 233, with zero contents noise). The smoke test also caught one JSON formatting slip during Move 2 Control synthesis, which the automatic repair batch fixed live; we hardened the runner to allow two automatic repair rounds before scaling up.

With the smoke test green, we launched the 100-run sweep (`runs_sweep_helium_neon_100`, seeds `19641001` through `19641100`, alongside the Room BC942A benchmark). Stage 1 uploaded 200 `gemini-helium` requests (a 3.6-megabyte JSONL batch) into Google's Batch API queue, with every stage persisted to `_batch_state.json` so an interruption can re-attach without double-billing. That is where I will pause for now: next, I have to sit down with the 100-run explorer and see what a hundred alternative springs of 1965 look like.
