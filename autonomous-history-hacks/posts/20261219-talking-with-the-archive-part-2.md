# Talking with the Archive, Part 2

_December 19, 2026_  
_Labels: AI, Archives, Detection, Julia Wallace, MCP_

<!-- ahh:summary Putting historical-archive-query to work on a lightweight model (Gemini 4 Hydrogen, low effort) across the Julia Wallace collection: co-occurrence lookups, witness contradictions, source-grounded timelines, and one-keystroke verification down to the original 1931 archival scans. -->

With the `historical-archives` MCP server registered and locked down to a single collection at a time, I switched from Gemini 4 Neon down to a much lighter model (**Gemini 4 Hydrogen, low effort**) inside the Julia Wallace collection to see what grounded research actually felt like in practice.

I started with a simple co-occurrence question: `/historical-archive-query Which sources mention both Julia Wallace and Amy Johnston?` Watching how the lighter model handled an edge case was encouraging. It checked the controlled `people` vocabulary first, noted explicitly that Amy Johnston wasn't indexed as a controlled entity, dropped cleanly to full-text search across all passages, and came back with four sources (carefully distinguishing three where both names appear in the same passage from a fourth where Amy Johnston only appears in an editorial headnote). Every entry carried a verbatim quote plus `Explorer` and `Transcript` verification links.

[![Co-occurrence query in Antigravity CLI using Gemini 4 Hydrogen (low effort)](../images/20261219-talking-with-the-archive-part-2-01-cooccurrence-amy-johnston-thumb.png)](../images/20261219-talking-with-the-archive-part-2-01-cooccurrence-amy-johnston.png)  
_Co-occurrence query in Antigravity running **Gemini 4 Hydrogen (low effort)** via the `historical-archives` MCP server, returning four verified sources with verbatim quotes and clickable links. Click for full size._

Next I tried a harder historical question: `/historical-archive-query What are three places where witness statements disagree on details`. Within seconds it surfaced three classic points of friction in the case: milk boy Alan Croxton Close narrowing his delivery window from *"Between 6.30 and 6.45p.m."* in his first statement to *"6-30 p.m."* at trial, locksmith James Sarginson clashing with charwoman Sarah Jane Draper over the condition of the front and back door locks, and conflicting accounts of whether Julia walked down the back entry to bolt the yard door.

This is also where I fixed a small ergonomic nuisance. Clicking a `file://` transcript link in a terminal shouldn't accidentally open a primary source in a text editor where you might fat-finger a stray character into the evidence. Using keyboard link hints right inside the terminal (`K`, `J`, `F`, `D`, `A`, `S`), pressing a single key on `Transcript` opens a dedicated **Read-Only Verification View** in Chrome with the exact cited lines (`L12–L15`) highlighted in yellow and the source locked against edits. Pressing the neighboring key on `Explorer` jumps straight to the same item in the split-view browser, putting Alan Close's transcript side by side with the photographed 1931 Kew Home Office statement.

[![Witness disagreements with terminal keyboard link hints](../images/20261219-talking-with-the-archive-part-2-02-contradictions-link-hints-thumb.png)](../images/20261219-talking-with-the-archive-part-2-02-contradictions-link-hints.png)  
_Three witness contradictions returned by **Gemini 4 Hydrogen (low effort)**, with keyboard link hints (`K`, `J`, `F`, `D`, `A`, `S`) ready to open any citation without reaching for the mouse. Click for full size._

[![Read-Only Verification View highlighting lines L12 to L15 of Alan Croxton Close's statement](../images/20261219-talking-with-the-archive-part-2-03-readonly-transcript-verification-thumb.png)](../images/20261219-talking-with-the-archive-part-2-03-readonly-transcript-verification.png)  
_Following the `Transcript` link opens a Read-Only Verification View in the browser with the cited lines (`L12–L15`) highlighted in yellow. Click for full size._

[![Split-view Browser Explorer showing Alan Croxton Close's 1931 Kew scan beside the transcript](../images/20261219-talking-with-the-archive-part-2-04-explorer-alan-close-scan-thumb.png)](../images/20261219-talking-with-the-archive-part-2-04-explorer-alan-close-scan.png)  
_Following the `Explorer` link opens Alan Croxton Close's statement in split view alongside the original 1931 typewritten scan from TNA HO 144/17938. Click for full size._

Finally, I asked for a chronology: `/historical-archive-query build a timeline of the evening of 20 Jan 1931`. Calling the MCP tools directly, the model assembled a minute-by-minute reconstruction from Close's milk delivery (`~6:30–6:45 p.m.`) through Wallace leaving at a quarter to seven, Katie Mather answering her door on Menlove Gardens West after 7:00, Constable James Serjeant comparing watches with Wallace at a quarter to eight, Wallace returning around 8:40, and Constable Fred Williams arriving at `9:10 p.m.` to find Julia's body (*"The flesh was slightly warm"*). One keystroke on Williams's citation opened his 1931 police statement right next to the original scan.

[![Split-view Browser Explorer showing Constable Fred Williams's 1931 statement and scan](../images/20261219-talking-with-the-archive-part-2-05-explorer-constable-williams-scan-thumb.png)](../images/20261219-talking-with-the-archive-part-2-05-explorer-constable-williams-scan.png)  
_Jumping straight from the AI-reconstructed timeline to Constable Fred Williams's 1931 statement and original Kew scan. Click for full size._

What makes this workflow so satisfying (and so teachable) is the division of labor. Even a small, fast model handles cross-referencing across 800,000+ words in seconds, never asks you to take a quotation on faith, and hands you straight back to the primary document scan in one keystroke. Of course, keyword search over SQLite FTS5 still has an obvious blind spot whenever historical documents misspell a name, suffer from OCR noise, or describe an idea in 1931 phrasing that doesn't match modern query terms.

<!-- ahh:nav:start -->
---

Previous: [Talking with the Archive, Part 1](20261218-talking-with-the-archive-part-1.md)  
Next: [Knowledge Graphs, Semantic Search, and Factoids, Part 1](20261220-knowledge-graphs-semantic-search-and-factoids-part-1.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
