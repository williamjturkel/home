# The Hall-Mills Double Murder (1922), Part 2

_December 17, 2026_  
_Labels: AI, Archives, Detection, Hall-Mills, Skills_

<!-- ahh:summary Testing the reusable historical-archive-builder skill on the 1922 Hall-Mills collection with Gemini 4 Neon (high effort), turning 5.15 GiB of heterogeneous scans, newspapers, and 1969 radio broadcasts into a verified 986,451-word offline student collection. -->

Having an agent assemble 4,721 primary-source files on its own was one thing. The real test of the `historical-archive-builder` skill we had packaged after Julia Wallace was whether it would generalize to a completely different kind of mess.

Julia Wallace had come from a single HTTrack webscrape of HTML pages and forum threads. Hall-Mills was a heterogeneous pile of archival formats: 119 scanned PDFs of 1922 sworn depositions from the New Brunswick Free Public Library (not a single one with embedded text), 965 PDFs from the Timothy Pfeiffer defense archive (most with usable Internet Archive DjVu OCR, about a hundred handwritten or un-OCR'd), 118 pages of the 1926 *New York Evening Graphic*, 97 full-issue newspapers and magazines (including ten ~175 MB full-issue *New York Times* PDFs and 23 issues of *The Literary Digest*), a 1969 WINS Radio eight-part investigative series with both a PDF transcript and eight MP3 episodes, and a set of Wikimedia primary artifacts.

Working again with **Gemini 4 Neon (high effort)**, I pointed the `historical-archive-builder` skill at the local `_Unprocessed/hall-mills-1922/` folder. Before touching a file, the agent ran a non-destructive inventory, noticed the major structural differences from Julia Wallace, proposed a nine-series taxonomy (`witness-statements`, `court-and-trial`, `police-and-investigation`, `personal-writings`, `forensic-and-medical`, `press-and-contemporary`, `maps-and-diagrams`, `photographs`, and `retrospective-accounts`), and asked clarifying questions about OCR strategy, full-issue press trimming, and the final Google Drive destination.

The press trimming was a good example of sensible engineering. Rather than bloating the source collection with 1.75 GB of unrelated 1922 and 1926 *New York Times* classifieds and shipping news (or letting 34 zero-hit issues, including all 23 *Literary Digest* numbers, clutter search results), Gemini scanned for Hall-Mills hits, used `qpdf` to extract only the matching newspaper pages into compact self-contained PDFs, and logged every excluded zero-hit issue in `indexes/excluded-nonmatching.json`. That cut the finished collection from 5.15 GB down to 3.3 GB while keeping unbroken SHA-256 provenance links back to the full-issue originals in `_Unprocessed/`.

[![Jane Gibson, known as the Pig Woman, testifying from her hospital bed in the Somerset County courtroom on November 18, 1926](../images/20261217-the-hall-mills-double-murder-1922-part-2-1926-jane-gibson-hospital-bed-courtroom-thumb.jpg)](../images/20261217-the-hall-mills-double-murder-1922-part-2-1926-jane-gibson-hospital-bed-courtroom.jpg)  
_Jane Gibson ("the Pig Woman"), the prosecution's star witness, testifying from a hospital bed wheeled into the Somerville courtroom on November 18, 1926 (public domain, via Wikimedia Commons). Click for full size._

Transcription used four different paths matched to the material: `pdftotext` for the clean 1969 WINS radio transcript, imported Internet Archive DjVu OCR for 982 Pfeiffer and *Evening Graphic* items, checkpointed local Tesseract across all 258 un-OCR'd PDFs (1,045 pages), and multimodal vision transcription on the core visual exhibits (death certificate, autopsy diagram, calling card, Rev. Hall's 1921 handwritten poem, 1920 plat map, and the 1922 crime-scene diagram). Just as important, the agent didn't pretend that faint carbon copies and hurried legal handwriting had turned into pristine text. It preserved best-effort OCR alongside the original scans and logged 188 low-confidence items in `indexes/ocr-needed.json` for a future vision pass.

Finally, Gemini built the zero-install offline browser (`index.html`), verified in headless Chrome over `file://` with no console errors. Because Hall-Mills includes audio and sensitive forensic material, the explorer picked up two welcome additions: inline playable MP3 episodes paired directly with the 1969 WINS transcript, and a Classroom-Safe Mode enabled by default that hides four graphic forensic and crime-scene exhibits that can be clicked to reveal.

The verified collection came out to **1,301 primary items, 986,451 searchable words, and 2,064 pages, scans, and audio files**, passing strict YAML and SHA-256 validation with no errors before syncing up to Google Drive (3,887 verified files). Putting `primary-source-acquisition` and `historical-archive-builder` together meant I could go in one afternoon from choosing an unsolved 1922 case to holding a nearly million-word, provenance-linked, browser-ready student source collection. (I still have to teach the class, of course, which is the fun part.)

<!-- ahh:nav:start -->
---

Previous: [The Hall-Mills Double Murder (1922), Part 1](20261216-the-hall-mills-double-murder-1922-part-1.md)  
Next: [Talking with the Archive, Part 1](20261218-talking-with-the-archive-part-1.md)  
[Back to Autonomous History Hacks](../README.md) &middot; [Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)
<!-- ahh:nav:end -->
