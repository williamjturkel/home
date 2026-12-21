# Knowledge Graphs, Semantic Search, and Factoids, Part 1

_December 20, 2026_  
_Labels: AI, Archives, Knowledge Graphs, Semantic Search, SQLite_

<!-- ahh:summary Using Antigravity's /plan mode with Gemini 4 Neon (high effort) to weigh the cost and utility of adding hybrid semantic search, targeted vision OCR, and a quote-verified knowledge graph to both historical collections inside a single portable SQLite file. -->

Once lexical search over SQLite FTS5 was working reliably, I wanted to think through the next layer of tools rather than just jumping straight to implementation. In Antigravity you can switch into `/plan` mode, which tells the agent to research, analyze trade-offs, and write a structured design document for you to review before it touches a file or spends a cent on API calls.

Using `/plan` with **Gemini 4 Neon (high effort)**, I asked "what is the actual utility versus cost of adding semantic search, a structured knowledge graph, or both to our organized collections?" I had already noticed that Gemini's Flash models are remarkably inexpensive for summarizing whole books, and I had a prepaid API plan already.

A couple of minutes later, Gemini produced a planning artifact (`archive_intelligence_plan.md`) grounded in the token counts of both collections (`hall-mills-archive` at roughly 1.33 million tokens; `julia-wallace-archive` at roughly 1.20 million tokens). At a million and a quarter tokens per case, API cost isn't a bottleneck at all. Embedding every passage and extracting a full knowledge graph came out to **under two dollars combined per collection** on the standard online API (and under fifty cents using the asynchronous Batch API). The real bottleneck is architectural discipline and provenance.

Three design decisions in that plan stood out right away:

* **Keep everything in one portable file.** Instead of standing up a Neo4j server or a separate vector database daemon, store 768-dimensional embeddings as binary BLOBs and normalized knowledge-graph tables right inside each collection's existing `indexes/search.sqlite`. Scanning 3,262 vectors in pure Python takes a few dozen milliseconds on a 2013 ThinkPad, requires no third-party packages, works identically on Linux and macOS, keeps single-archive isolation intact, and backs up cleanly to Google Drive.
* **Fuse semantic and keyword search rather than replacing FTS5.** Pure vector search is wonderful for messy OCR typos and conceptual queries, but it blurs proper names (treating *Henry Stevens* and *Willie Stevens* as near neighbors). Combining SQLite FTS5 BM25 scores with cosine similarity through Reciprocal Rank Fusion gives you exact name matching and conceptual recall at the same time.
* **Clean the worst scans first.** Because Hall-Mills still had 188 handwritten or faint-carbon PDFs queued in `indexes/ocr-needed.json` (457 pages), the plan proposed running targeted Flash vision OCR first (Phase C), then building embeddings (Phase A), then extracting the knowledge graph (Phase B), and finally exporting a versioned **Explorer v2.0** while keeping untouched **v1.0** accessible at `index-v1.html`.

I saved my Gemini API key in a gitignored local config file (`~/.config/archive-secrets.env`), approved all three phases for both collections, and let Gemini run. Phase C upgraded all 188 low-confidence Hall-Mills documents (including upside-down and handwritten 1922 depositions) with no fallbacks, dropping `ocr-needed.json` to zero and bringing the collection to 995,603 searchable words with no validation errors. Phase A embedded all 2,404 Julia Wallace passages and 3,262 Hall-Mills passages in under a minute each. Phase B extracted 7,917 quote-verified claims across 359 canonical entities (1,590 aliases) for Julia Wallace and 6,751 quote-verified claims across 702 canonical entities (2,738 aliases) for Hall-Mills, expanded the MCP server to 13 tools, and added an interactive Knowledge Graph tab directly into the offline browser.

[![Interactive Knowledge Graph Network Map in the Julia Wallace Explorer v2.0](../images/20261220-knowledge-graphs-semantic-search-and-factoids-part-1-01-jw-interactive-network-map-thumb.png)](../images/20261220-knowledge-graphs-semantic-search-and-factoids-part-1-01-jw-interactive-network-map.png)  
_The offline Interactive Network Map in the Julia Wallace Explorer, built directly from quote-verified SQLite knowledge-graph tables with no server required. Click for full size._

What really caught my eye in that planning artifact, though, wasn't the pricing table or the SQLite schema. It was Gemini's unsolicited warning *against* building a conventional knowledge graph at all, and the structured representation it proposed instead.

<!-- ahh:nav:start -->
---

Previous: [Talking with the Archive, Part 2](20261219-talking-with-the-archive-part-2.md)  
Next: [Knowledge Graphs, Semantic Search, and Factoids, Part 2](20261221-knowledge-graphs-semantic-search-and-factoids-part-2.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
