# The Hall-Mills Double Murder (1922), Part 1

_December 16, 2026_  
_Labels: AI, Archives, Detection, Hall-Mills, Skills_

<!-- ahh:summary Testing whether Gemini 4 Neon (high effort) can handle archival reconnaissance and polite primary-source retrieval on its own for the 1922 Hall-Mills double murder, and packaging the workflow into a reusable primary-source-acquisition skill. -->

For the second case in *The Art of Detection*, I chose the 1922 Hall-Mills double murder in Somerset County, New Jersey. On September 14, 1922, the bodies of the Reverend Edward Wheeler Hall, a wealthy Episcopal rector, and Eleanor Reinhardt Mills, a choir singer with whom he had been having an affair, were discovered under a crabapple tree outside New Brunswick, posed side by side with torn love letters scattered between them. Four years later, a tabloid-driven re-investigation led to a sensational 1926 trial of Hall's widow, Frances Stevens Hall, and her two eccentric brothers. All of them were acquitted, and the murders remain officially unsolved.

With the Julia Wallace case, I had already done the gathering myself earlier using HTTrack. This time I wanted to test a bigger leap: could an autonomous agent handle the archival research and retrieval from scratch, before any organizing or indexing began?

Working with Antigravity running **Gemini 4 Neon (high effort)**, I started by planning a three-stage workflow and packaging it as a reusable Agent Skill called `primary-source-acquisition`. Stage 1 is archival reconnaissance: probe open repositories and produce a ranked acquisition plan separating freely downloadable public-domain and institutional holdings from paywalled, borrow-only, or physical collections, without downloading any sources until I review and approve. Stage 2 is polite, provenance-first retrieval into a local `_Unprocessed/<case-slug>/` staging folder, throttling requests per host, honoring `robots.txt`, never trying to bypass paywalls or anti-bot gates, and writing a SHA-256 intake log with crash-safe checkpoints. Stage 3 copies that immutable `_Unprocessed` collection straight up to Google Drive so it is safely backed up before downstream work begins.

After asking clarifying questions about packaging, approval gates, press scope, and my Google Drive layout, Gemini built and unit-tested four zero-dependency Python helper scripts (`probe_repositories.py`, `fetch_approved.py`, `verify_intake.py`, and `sync_unprocessed.py`) and launched Stage 1 reconnaissance on the Hall-Mills case.

What it turned up on its own was impressive. From the New Brunswick Free Public Library, it located 119 openly downloadable PDFs of sworn 1922 depositions and witness statements (George Wilson Collection, Box 5). On the Internet Archive, it found 2,955 openly downloadable primary records from the Timothy Pfeiffer defense archive (defense overviews, court documents, Rev. Hall's diary, building-a-case notes, preliminary hearing transcripts, trial prep, and witness interviews) alongside 118 digitized 1926 pages of the *New York Evening Graphic* and the 1969 WINS Radio eight-part investigative broadcast series (both a full PDF transcript and eight MP3 episodes). On Wikimedia Commons, it catalogued 41 verified public-domain and Creative Commons artifacts, including both official 1922 death certificates, Dr. Otto Schultze's autopsy diagram of Eleanor Mills, a 1920 New Brunswick plat map showing the murder site and residences, an October 1922 crime-scene diagram, Rev. Hall's 1921 handwritten poem to Eleanor Mills, his calling card, and contemporary courtroom and crime-scene photographs.

[![Hall-Mills murder case diagram by E. R. Higgins for the Newspaper Enterprise Association, October 23, 1922](../images/20261216-the-hall-mills-double-murder-1922-part-1-1922-higgins-crime-scene-diagram-thumb.jpg)](../images/20261216-the-hall-mills-double-murder-1922-part-1-1922-higgins-crime-scene-diagram.jpg)  
_Crime-scene diagram by E. R. Higgins for the Newspaper Enterprise Association, published in The Gastonia Gazette on October 23, 1922 (public domain, via Wikimedia Commons). Click for full size._

Just as revealing was how the agent handled real-world friction. When live probing hit a Cloudflare anti-bot challenge (`HTTP 403`) on the Library of Congress (`www.loc.gov`, including Chronicling America), Gemini didn't try to circumvent it. Following the skill's guardrails, it logged the Library of Congress in Section C (excluded from automated download) right alongside physical Rutgers Special Collections holdings (such as the Clarence E. Case Papers, Conover Papers, Stevens Letters, and Van Derveer photographs), commercial newspaper databases, and borrow-only books. Then it went looking for an open alternative and found 61 pre-1928 public-domain daily editions of *The New York Times* on the Internet Archive spanning September and October 1922 and the entire November–December 1926 Somerville trial, plus contemporary issues of *Time*, *The Literary Digest*, and 1926 international wire reports.

Once I reviewed `acquisition-plan.md` and approved the tiers, Stage 2 ran unattended, pacing requests politely (even respecting Wikimedia's rolling rate-limit cooldown) and logging every byte to `intake-log.json`. Final verification passed with zero errors across **4,721 SHA-256-verified files (5.15 GiB)**, which Stage 3 synced straight up to Google Drive alongside the new `primary-source-acquisition` skill.

At that point, without having written any code or manually saved any sources, I had an immutable, provenance-logged collection ready to hand straight into the `historical-archive-builder` skill we had created for Julia Wallace.

<!-- ahh:nav:start -->
---

Previous: [The Julia Wallace Murder (1931), Part 2](20261215-the-julia-wallace-murder-1931-part-2.md)  
Next: [The Hall-Mills Double Murder (1922), Part 2](20261217-the-hall-mills-double-murder-1922-part-2.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
