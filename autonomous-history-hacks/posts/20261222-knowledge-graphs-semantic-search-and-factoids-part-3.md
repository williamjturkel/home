# Knowledge Graphs, Semantic Search, and Factoids, Part 3

_December 22, 2026_  
_Labels: AI, Archives, Knowledge Graphs, Semantic Search, Julia Wallace_

<!-- ahh:summary Putting the upgraded Explorer v2.1 to work in two environments: offline knowledge graph, path finder, and historical synonyms on a zero-install Chromebook fallback, versus live neural hybrid search on Linux. -->

Once the knowledge graph and embeddings were sitting inside `indexes/search.sqlite`, I wanted to use them inside the browser explorer as well as from the command line. That immediately brought up a split between the two environments I build for: a zero-install `file://` browser that students or colleagues can open with no server and no API key, and my Linux ThinkPad (or macOS iMac), where Python and a local Gemini API key are on hand.

Everything in the Knowledge Graph tab works offline out of `explorer/data/graph.js`. Clicking any node in the network map dims the rest of the graph, isolates its subnetwork, lists every resolved alias (for Richard Gordon Parry, eleven variants ranging from `Dick` and `G` to `Mr. Gordon R. Parry`), and opens its quote-verified claims in the sidebar.

[![Richard Gordon Parry subnetwork, resolved aliases, and verified claims in the offline Julia Wallace Explorer](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-01-parry-ego-network-thumb.png)](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-01-parry-ego-network.png)  
_Selecting Richard Gordon Parry in the offline Knowledge Graph isolates his subnetwork, lists all eleven resolved aliases, and shows 231 quote-verified claims. Click for full size._

Exploring physical evidence works the same way as exploring people. Filtering on `mackintosh` gathers all 98 verified claims involving Wallace's burnt raincoat (`ACKNOWLEDGED_OWNERSHIP`, `TOUCHED`, `DID_NOT_HESITATE_ABOUT_OBJECT`, `OWNED_OBJECT`), each linked back to its source document. Switching to the Path Finder traces the shortest 1-to-3-hop verified chains between any two entities (`Julia Wallace -> Alan Croxton Close`) with a verbatim quote at every hop.

[![Verified claims filtered to the mackintosh evidence node](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-02-mackintosh-evidence-claims-thumb.png)](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-02-mackintosh-evidence-claims.png)  
_Filtering verified claims on a physical evidence node (`mackintosh`) brings together ownership, handling, and courtroom questioning across sources. Click for full size._

[![Shortest Verified Connection Path between Julia Wallace and Alan Croxton Close](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-03-verified-path-finder-thumb.png)](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-03-verified-path-finder.png)  
_The offline Path Finder traces shortest verified connections (1 to 3 hops) between entities, showing speaker, source type, polarity, and verbatim quote. Click for full size._

Semantic search in the browser took one extra step. The mackintosh plays a central role in the Wallace case, yet a keyword search for `raincoat` or `overcoat` misses almost every document that calls it a mackintosh. A static `file://` page on a zero-install machine like a Chromebook cannot call an embedding API at query time without exposing a secret key, so Gemini built an offline fallback (`build_synonyms.py`). A single Flash model pass over each collection generates a 45 KB historical thesaurus (`explorer/data/synonyms.js`: 681 lookup terms for Julia Wallace, 729 for Hall-Mills). Typing `overcoat` offline expands the search to `burnt mackintosh, mac, macintosh, mackintosh, raincoat, waterproof`, returning 49 items and highlighting matches inside the reader. (Midway through building this, my cat walked across the keyboard and canceled the run; typing `"Cat walked across keyboard. Please resume what you were doing"` got Gemini right back to editing files.)

[![Offline historical synonyms expanding overcoat to mackintosh over file://](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-04-offline-historical-synonyms-thumb.png)](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-04-offline-historical-synonyms.png)  
_Zero-install offline fallback (`file://`): typing `overcoat` expands through the collection's historical thesaurus to `burnt mackintosh, mac, macintosh, mackintosh, raincoat, waterproof`. Click for full size._

On Linux (or macOS), running `archive-serve julia-wallace` (or `hall-mills`) starts a localhost-only Python companion server (`archive_serve.py`, zero third-party dependencies, bound to `127.0.0.1`) that reads `~/.config/archive-secrets.env` without exposing the key to the browser. The same `index.html` detects `/api/health` and unlocks Live Neural Search (`Hybrid (Semantic AI + Keyword)`, `Semantic AI Only`, or `Offline Keyword + Synonyms`). Typing `something about a rain jacket and fire` returns 30 cosine-ranked passages (`cos 0.689`, `cos 0.668`, `cos 0.654`) pointing straight to the burned mackintosh passages in the 1931 clippings and appeal trial, complete with line-level links into the reader. That same hybrid layer bridges noisy OCR in older scans where literal spelling breaks down.

[![Live neural hybrid search on Linux matching a natural-language query about a rain jacket and fire](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-05-linux-live-neural-search-thumb.png)](../images/20261222-knowledge-graphs-semantic-search-and-factoids-part-3-05-linux-live-neural-search.png)  
_On Linux via `archive_serve.py` (`127.0.0.1:8765`), Live Neural Search matches `"something about a rain jacket and fire"` against 1931 `"mackintosh"` and `"burned"` passages with cosine scores and line-level links. Click for full size._

Both environments open the same folder and the same `index.html`. Students get the factoid graph, path finder, contradiction ledger, and historical thesaurus offline with nothing to install; on Linux or macOS, the same files gain live neural hybrid search and 13 isolated MCP tools.

<!-- ahh:nav:start -->
---

Previous: [Knowledge Graphs, Semantic Search, and Factoids, Part 2](20261221-knowledge-graphs-semantic-search-and-factoids-part-2.md)  
Next: [Your Agent Can Read This Too](20261223-your-agent-can-read-this-too.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
