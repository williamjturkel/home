# Project Rules: williamjturkel.net (`williamjturkel.github.io`)

## Site Architecture
* Plain-Markdown static site hosted on GitHub Pages (`https://williamjturkel.net`, default Primer theme).
* **No Ruby / Bundler / Jekyll local build required.** All automation lives in zero-dependency Python 3 stdlib scripts inside `_tools/` (ignored by GitHub Pages because directories starting with `_` or `.` are not published).
* **CRITICAL — Immutable Archives:** Never alter existing permalinks, filenames, folder structures, or archived post contents under:
  * `blog/` (*Digital History Hacks*, 2005–2008)
  * `williamjturkel/` (WordPress *Updates*, 2011–2021)
  * `digital-research-methods-with-mathematica/`

## Writing Voice & "Stamp and Stage" Gate
* Always follow the bundled **`turkel-blog-voice`** skill (`.agents/skills/turkel-blog-voice/SKILL.md`) when drafting or revising posts for *Autonomous History Hacks*.
* **Mandatory Proofreading Gate:** Whenever the user says `"stamp and stage"`, ALWAYS proofread `post.md` first (spelling, typos, grammar, Markdown syntax, `<!-- ahh:summary ... -->`, links/images, and overall smell test). If anything needs fixing, stop and report it before staging; only proceed to voice-skill refinement, `build_ahh.py stage`, and Google Drive backup once it passes cleanly.

## Series: Autonomous History Hacks: AI Methods for the Infinite Archive
* Directory: `autonomous-history-hacks/`
* Published posts: `autonomous-history-hacks/posts/YYYYMMDD-lowercase-slug.md`
* Published images: `autonomous-history-hacks/images/` (referenced from published posts as `../images/<filename>`)
* Builder & validator: `python3 autonomous-history-hacks/_tools/build_ahh.py`
* Subscribe block source: `autonomous-history-hacks/_tools/subscribe.md` (edit here, then run `build`)
* Generated files (do not hand-edit): `autonomous-history-hacks/README.md`, `autonomous-history-hacks/feed.xml`, and the `<!-- ahh:nav:start --> ... <!-- ahh:nav:end -->` footer inside each post.

## Private Draft Bundles, Screenshot Archival & Staging (Omarchy + iMac)
* Keep unpublished drafts **outside** this public repository in `../drafts/` (synced non-destructively with `gdrive-rw:10 Research/Autonomous History Hacks/drafts` via `../sync_drafts.sh`):
  * `../drafts/wip/<prefix>-<slug>/` — Active drafts (`post.md`, `selected/`, `screenshots-archive/`)
  * `../drafts/staged/YYYYMMDD-<slug>/` — Completed, timestamped posts kept private until launch
* **Screenshot rule:** Whenever a screenshot inbox folder is used for a post, run `ingest-screenshots` (or move the relevant subset) so **every** screenshot (used and unused) is moved into that post's `screenshots-archive/` and never reused later. Copy only used images into `selected/`. On publish, only referenced images are copied to public `autonomous-history-hacks/images/`.
* **Standing Drive `_inbox` cleanup rule (user-authorized):** After copying a post's `screenshots-archive/` to Google Drive and verifying `0 differences found` with `rclone check --one-way`, remove **only those exact archived filenames** from `gdrive-rw:10 Research/Autonomous History Hacks/_inbox/...` using `rclone delete ... --drive-use-trash=true` so the Drive `_inbox` stays clean and mirrors local inboxes.
* **Local preview before launch:** `python3 autonomous-history-hacks/_tools/build_ahh.py preview --include-wip`
* **Launch batch publish:** `python3 autonomous-history-hacks/_tools/build_ahh.py publish-batch ../drafts/staged`

## Pre-Commit Verification (Mandatory)
Before committing or pushing any change to `autonomous-history-hacks/`:
1. Run `python3 autonomous-history-hacks/_tools/build_ahh.py build`
2. Run `python3 autonomous-history-hacks/_tools/build_ahh.py check`
3. Confirm `git status` shows no unintended edits under `blog/`, `williamjturkel/`, or `digital-research-methods-with-mathematica/`.
