# Talking with the Archive, Part 1

_December 18, 2026_  
_Labels: AI, Archives, MCP, SQLite, Skills_

<!-- ahh:summary Building historical-archive-query with Gemini 4 Neon (high effort): a zero-dependency SQLite FTS5 tool suite and MCP server that lets lightweight models hold strictly source-grounded conversations over million-word collections without ever conflating separate cases. -->

Once both the Julia Wallace and Hall-Mills source collections were organized, indexed, and browsable offline, the next question was obvious. A human can search and read a million-word collection in the browser explorer, but what if you want to have a working research conversation with an AI that is strictly grounded in those sources?

Google's Gemini Notebook does something like this very well for a modest handful of documents, and I have frequently used it in my classes over the last few years. What I wanted for my own research workflow (and as a template for larger collections) was the same kind of source-grounded discussion at the scale of an entire million-word historical case, running on a lighter, faster model rather than burning frontier reasoning on every lookup. I wanted to be able to ask things like "which sources mention both person X and person Y?", "where do witness accounts disagree?", or "give me a timeline of the evening of the 20th" and get back verbatim quotes with clickable links straight to the original document and line range so I could check every claim myself. (This will also be crucial for students learning how to do accountable and verifiable work with AI agents.) Since I split my writing between Omarchy Linux and an iMac, the whole thing also had to work identically on Linux and macOS without dependency headaches.

Working with **Gemini 4 Neon (high effort)**, I designed and packaged this as a third reusable skill called `historical-archive-query`. Under the hood it uses only Python 3's standard library and built-in SQLite FTS5 (no `pip install`, no external database server). A command-line tool (`archive_query.py`) builds a portable `indexes/search.sqlite` file storing relative paths, and computes clickable local links dynamically for whichever machine you happen to be sitting at. Indexing both cases took a few seconds: Hall-Mills indexed 1,301 items, 3,262 passages, and 986,451 words into a 26.4 MB SQLite file in 3.08 seconds; Julia Wallace indexed 123 items, 2,404 passages (including the National Archives Kew chunks), and 803,542 words into 20.4 MB in 1.22 seconds.

Rather than handing the model a single generic search box, the tool suite exposes nine grounded research commands: `build`, `stats`, `entities`, `search`, `cooccur`, `timeline`, `compare`, `read`, and `verify`. Paired with a strict grounding skill (`SKILL.md`) and a copy-pasteable system prompt for smaller cloud or local models, the workflow forces the AI to orient itself against the collection's controlled vocabulary of people and places first, pull candidate passages, read the surrounding context before quoting, run `verify` to confirm that any quoted string actually exists verbatim on disk (rejecting fabricated quotes outright), and attach clickable `Explorer` and `Transcript` links to every claim.

To make those tools feel native to lighter models without brittle shell escaping, Gemini also wrapped them in a zero-dependency stdio Model Context Protocol (MCP) server (`archive_mcp.py`) that auto-discovers any `historical-archive-builder` collection under my `~/Work` directory. That works with Antigravity, Claude Desktop, OpenCode, or local models via Ollama and LM Studio.

That auto-discovery immediately revealed a subtle trap. If one MCP server exposes both 1922 New Jersey and 1931 Liverpool at the same time, an unconstrained search across multiple collections would mix unrelated cases together and turn every answer into historical soup. Before I ran a single real query, I had Gemini harden single-archive isolation in both code and skill instructions. Whenever more than one collection is configured, every tool schema dynamically requires an explicit `archive` slug from a strict enum. Any call that omits the selector, tries wildcards like `all` or `*`, or passes a comma-separated list is hard-rejected at runtime, and every response stamps `"queried_archive"` right at the top so you can see at a glance which case answered.

With the MCP server registered and locked down, I was ready to switch from Gemini 4 Neon down to a much lighter model (**Gemini 4 Hydrogen, low effort**) and start interrogating the sources.

<!-- ahh:nav:start -->
---

Previous: [The Hall-Mills Double Murder (1922), Part 2](20261217-the-hall-mills-double-murder-1922-part-2.md)  
Next: [Talking with the Archive, Part 2](20261219-talking-with-the-archive-part-2.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
