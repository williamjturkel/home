# Knowledge Graphs, Semantic Search, and Factoids, Part 2

_December 21, 2026_  
_Labels: AI, Archives, Digital Humanities, Knowledge Graphs, Prosopography_

<!-- ahh:summary A methodological digression on Gemini 4 Neon's proposal for reified, speaker-attributed claims in contested historical archives, and how it converges with King's College London's model of prosopographical factoids. -->

In the planning document that **Gemini 4 Neon (high effort)** wrote for our knowledge graph, one section stood out from the rest, where Gemini warned against building a standard `Subject -> Verb -> Object` knowledge graph at all.

In historical case studies, and especially in unsolved crimes, facts are contested. A flat graph edge like `(Frances Hall) --[PRESENT_AT]--> (DeRussey's Lane, Sept 14 1922)` is wrong as history because it erases who said it, when they said it, and on what authority. Worse, naive triple extraction dumps 1926 tabloid rumor into the same bucket as 1922 sworn testimony, leaving one with what Gemini called "triple soup."

Instead, it proposed storing reified assertions: structured JSON records that treat every claim as an object in its own right, bound to a speaker, an epistemic category, a polarity, a document ID, and a verbatim passage.

```json
{
  "subject": "Frances Noel Stevens Hall",
  "predicate": "PLACED_AT_SCENE",
  "object": "DeRussey's Lane / Phillips Farm",
  "claimed_time": "1922-09-14 ~22:30",
  "attributed_to": "Jane Gibson ('The Pig Woman')",
  "epistemic_type": "sworn_testimony",
  "polarity": "affirmed",
  "item_id": "prim-ws-wilson-1922-11-29-beekman-azariah-p350-353",
  "passage_id": 1412,
  "verbatim_quote": "I had called Mrs. Hall there on rather a subterfuge... to give Jane Gibson...",
  "verified": true
}
```

During ingestion, our pipeline checks every extracted quote against the transcript on disk and drops any claim whose quotation cannot be verified verbatim.

Historians who have spent time in digital humanities will recognize this data model right away. Since the mid-1990s, scholars at King's College London (including John Bradley, Harold Short, and Michele Pasin) have developed [Factoid Prosopography](https://www.kcl.ac.uk/factoid-prosopography) ([About](https://www.kcl.ac.uk/factoid-prosopography/about)) around the same epistemological problem. Across projects like the *Prosopography of the Byzantine Empire*, *People of Medieval Scotland*, and the *Digital Prosopography of the Roman Republic*, they abandoned the idea of storing a single reconciled biography for each historical figure. In its place they modeled the 'factoid': a spot in an historical source that says something about a person or persons.

A factoid serves as a nexus connecting a source document, one or more people, and whatever roles, events, places, or relationships that source asserts. It does not force premature consensus when sources disagree. If four documents affirm that William Herbert Wallace visited 25 Menlove Gardens East and four deny it, the database does not pick a winner or overwrite one claim with another. It holds both sides next to each other, tagged with speaker, source type (`sworn testimony`, `official record`, `defense file`, `press report`, `rumor or hearsay`), polarity (`affirmed`, `denied`, `uncertain`), and a link back to the original document.

[![Side-by-side polarity disagreement on whether William Herbert Wallace visited 25 Menlove Gardens East](../images/20261221-knowledge-graphs-semantic-search-and-factoids-part-2-01-affirmed-vs-denied-menlove-thumb.png)](../images/20261221-knowledge-graphs-semantic-search-and-factoids-part-2-01-affirmed-vs-denied-menlove.png)  
_Contradictory factoids held side by side in the Julia Wallace Explorer: four sources affirming and four denying that William Herbert Wallace visited 25 Menlove Gardens East, each tied to a speaker and verbatim quote. Click for full size._

[![Filtering verified claims by epistemic type Rumor / Hearsay in the Julia Wallace Explorer](../images/20261221-knowledge-graphs-semantic-search-and-factoids-part-2-02-rumor-hearsay-filter-thumb.png)](../images/20261221-knowledge-graphs-semantic-search-and-factoids-part-2-02-rumor-hearsay-filter.png)  
_Filtering claims by epistemic type (`Rumor / Hearsay`) keeps neighborhood gossip and later secondhand stories separate from 1931 sworn testimony. Click for full size._

Seeing an AI agent independently land on the KCL factoid model when asked to structure contested historical evidence is worth pausing over. For thirty years, hand-encoding factoids across a corpus meant years of grant-funded editorial work by a team of specialists. Here we extracted 14,668 quote-verified factoids across two million-word collections in an afternoon for a couple of dollars. (They still call for a historian's judgment, of course: a machine can separate sworn testimony from hearsay, and line up contradictions side by side, but the final interpretation remains our job.)

<!-- ahh:nav:start -->
---

Previous: [Knowledge Graphs, Semantic Search, and Factoids, Part 1](20261220-knowledge-graphs-semantic-search-and-factoids-part-1.md)  
Next: [Knowledge Graphs, Semantic Search, and Factoids, Part 3](20261222-knowledge-graphs-semantic-search-and-factoids-part-3.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
