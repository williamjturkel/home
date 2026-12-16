# The Julia Wallace Murder (1931), Part 2

_December 15, 2026_  
_Labels: AI, Archives, Detection, Julia Wallace, Skills_

<!-- ahh:summary Building a zero-install, Chromebook-ready offline browser for the 803,542-word Julia Wallace collection with Gemini 4 Neon (high effort), and distilling the entire workflow into a reusable Agent Skill. -->

Once the Julia Wallace digital source collection was organized, transcribed, and validated, I asked Antigravity running **Gemini 4 Neon (high effort)** to build a standalone browser explorer that would work by double-clicking `index.html` right off the local filesystem, with no server, no installs, and no internet connection required. This is the most useful way to share with students and colleagues without making any assumptions about their hardware.

Gemini asked three quick questions (offline `file://` compatibility, classroom handling of the nine graphic forensic items, and how to expose the 376 unique National Archives pages alongside the organized items), then built a pure HTML, CSS, and vanilla JavaScript application backed by about 5.7 MiB of pre-compiled JavaScript data bundles. Because browsers block local `fetch()` calls over `file://`, emitting classic `<script>` bundles sidesteps CORS entirely while keeping the whole thing hostable on any static web server as well. Before handing it back, the agent syntax-checked every script and rendered the views in headless Chrome at Chromebook resolution (`1366x768`) to confirm there were zero console errors.

Here is a quick tour of the browser-based Explorer (click any screenshot for full size).

[![Browse and search interface showing 114 of 123 items with Classroom-Safe Mode enabled](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-01.png)](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-01.png)  
_Browse and full-text search across 803,542 words. Classroom-Safe Mode is on by default, hiding the nine items with graphic forensic or morgue photographs behind an explicit toggle._

[![Faceted filtering by archival series and person mentioned](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-02.png)](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-02.png)  
_Faceted filtering lets students narrow down by source type, series, person, or location (here, Police & Investigation records mentioning Richard Gordon Parry), with collection totals in the sidebar._

[![Side-by-side archival reader with expanded metadata and provenance drawer](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-04.png)](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-04.png)  
_The side-by-side reader pairs formatted Markdown transcripts with a zoomable, rotatable scan viewer. Expanding the provenance drawer reveals people, locations, and the exact `_Unprocessed` file paths from the original HTTrack scrape._

[![Interactive HO 144/17938 Finding Aid for the Kew National Archives photographs](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-06.png)](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-06.png)  
_An interactive Finding Aid indexes all 376 unique pages extracted from the 643 raw Kew photographs of Home Office file `HO 144/17938`; clicking any row opens the scan beside its transcript._

[![People and Locations Index showing 52 historical figures and 15 Liverpool locations](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-07.png)](../images/20261215-the-julia-wallace-murder-1931-part-2-screenshot-browser-07.png)  
_The People & Locations Index maps 52 historical figures and researchers and 15 Liverpool and UK sites, turning every badge into a one-click filter across the whole collection._

At this point I will pause and underline the fact that I did not do any coding to get here. I simply told an autonomous agent what I wanted and why, gave it a few rules and guidelines, and let it go to work. A few hours later we had the organized collection and a powerful tool for exploration and sensemaking.

Building one bespoke collection like this is satisfying on its own, of course, but remember the real constraint behind *The Art of Detection*: I want a fresh million-word case every time I teach the course. Doing all of that exploratory back-and-forth from scratch each year would get old quickly.

This is where Agent Skills earn their keep. Once the Julia Wallace build was working and verified, I had Gemini distill the entire procedure into a single reusable Markdown skill called `historical-archive-builder`. All the lessons from our trial run went straight into it: never modify the raw intake folder; map exact provenance paths and SHA-256 checksums for every file; test PDFs for embedded text before running OCR; never run Tesseract probes on downsampled thumbnails; use perceptual hashing to map near-duplicate camera retakes without silently deleting anything; checkpoint every page to disk so a power outage or quota pause doesn't cost an afternoon's work; fall back to upscaled local Tesseract when a vision model's copyright filter balks at a 1931 newspaper spread; and bundle classic `<script>` data files so `index.html` opens offline on a Chromebook.

Because a skill is just plain Markdown backed up alongside my dotfiles and Google Drive, none of that tacit craft evaporates when a terminal session closes. A one-off hack becomes a repeatable method, ready to point at the next pile of digitized sources.

<!-- ahh:nav:start -->
---

Previous: [The Julia Wallace Murder (1931), Part 1](20261215-the-julia-wallace-murder-1931-part-1.md)  
Next: [The Hall-Mills Double Murder (1922), Part 1](20261216-the-hall-mills-double-murder-1922-part-1.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
