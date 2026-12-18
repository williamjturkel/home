#!/usr/bin/env python3
"""Build and manage Autonomous History Hacks: AI Methods for the Infinite Archive.

Zero third-party dependencies (Python 3 standard library only), so this works
identically on Omarchy Linux and macOS (iMac).

Draft bundle lifecycle (private, synced via Google Drive):
    drafts/wip/<slug>/
        post.md
        selected/             # Only images actually used in post.md
        screenshots-archive/  # ALL screenshots ingested for this post (used + unused)
    drafts/staged/YYYYMMDD-<slug>/
        post.md               # Timestamped on completion; private archive of post + screenshots
        selected/
        screenshots-archive/
    autonomous-history-hacks/_scheduled/YYYYMMDD-<slug>/
        post.md               # Queued for automatic daily publish (ignored by GitHub Pages)
        selected/             # Only images actually referenced by post.md

Usage:
    python3 autonomous-history-hacks/_tools/build_ahh.py new "Post Title" --draft [--prefix 01] [--youtube ID] [--labels "AI, Archives"]
    python3 autonomous-history-hacks/_tools/build_ahh.py ingest-screenshots <inbox_dir> <draft_bundle> [--select a.png b.png]
    python3 autonomous-history-hacks/_tools/build_ahh.py select-screenshot <draft_bundle> <filename> [...]
    python3 autonomous-history-hacks/_tools/build_ahh.py stage <draft_bundle> [--date YYYY-MM-DD]
    python3 autonomous-history-hacks/_tools/build_ahh.py schedule <draft_bundle> [--date YYYY-MM-DD]
    python3 autonomous-history-hacks/_tools/build_ahh.py queue
    python3 autonomous-history-hacks/_tools/build_ahh.py publish-due [--today YYYY-MM-DD]
    python3 autonomous-history-hacks/_tools/build_ahh.py preview [--port 4000] [--include-wip]
    python3 autonomous-history-hacks/_tools/build_ahh.py publish <draft_bundle_or_md> [--date YYYY-MM-DD]
    python3 autonomous-history-hacks/_tools/build_ahh.py publish-batch [drafts/staged]
    python3 autonomous-history-hacks/_tools/build_ahh.py build
    python3 autonomous-history-hacks/_tools/build_ahh.py check
    python3 autonomous-history-hacks/_tools/build_ahh.py email [YYYYMMDD-slug.md] [--out ../emails]
    python3 autonomous-history-hacks/_tools/build_ahh.py digest [YYYY-MM] [--out ../emails]

Folders whose names start with "_" are ignored by GitHub Pages, so this
script and its templates are not published on the website.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import email.utils
import functools
import html
import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None  # type: ignore[assignment]

SITE_URL = "https://williamjturkel.net"
SECTION_SLUG = "autonomous-history-hacks"
SECTION_TITLE = "Autonomous History Hacks"
SECTION_SUBTITLE = "AI Methods for the Infinite Archive"
AUTHOR_NAME = "William J. Turkel"
AUTHOR_EMAIL = "william.j.turkel@gmail.com"
TIMEZONE_NAME = "America/Toronto"
TIMEZONE_OFFSET = dt.timezone(dt.timedelta(hours=-5))
KIT_API_BASE = "https://api.kit.com/v4"
KIT_EVERY_POST_TAG = "Every Post"
KIT_MONTHLY_DIGEST_TAG = "Monthly Digest"


def local_tz() -> dt.tzinfo:
    if ZoneInfo is not None:
        try:
            return ZoneInfo(TIMEZONE_NAME)
        except Exception:
            pass
    return TIMEZONE_OFFSET


def eastern_now() -> dt.datetime:
    return dt.datetime.now(tz=local_tz())


def eastern_today() -> dt.date:
    return eastern_now().date()


HERE = Path(__file__).resolve().parent
SECTION_DIR = HERE.parent
REPO_ROOT = SECTION_DIR.parent
POSTS_DIR = SECTION_DIR / "posts"
IMAGES_DIR = SECTION_DIR / "images"
SCHEDULED_DIR = SECTION_DIR / "_scheduled"
INDEX_FILE = SECTION_DIR / "README.md"
FEED_FILE = SECTION_DIR / "feed.xml"
SUBSCRIBE_FILE = HERE / "subscribe.md"
DEFAULT_DRAFTS_DIR = REPO_ROOT.parent / "drafts"
DEFAULT_WIP_DIR = DEFAULT_DRAFTS_DIR / "wip"
DEFAULT_STAGED_DIR = DEFAULT_DRAFTS_DIR / "staged"
DEFAULT_EMAILS_DIR = REPO_ROOT.parent / "emails"

NAV_START = "<!-- ahh:nav:start -->"
NAV_END = "<!-- ahh:nav:end -->"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
POST_FILENAME_RE = re.compile(r"^(\d{8})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
BUNDLE_DATE_RE = re.compile(r"^(\d{8})-([a-z0-9]+(?:-[a-z0-9]+)*)$")
WIP_PREFIX_RE = re.compile(r"^\d{2,3}-(.+)$")
SUMMARY_RE = re.compile(r"<!--\s*ahh:summary\s+(.*?)\s*-->", re.DOTALL)
YOUTUBE_RE = re.compile(r"<!--\s*ahh:youtube\s+([A-Za-z0-9_-]{6,20})\s*-->")
LABELS_RE = re.compile(r"^_Labels:\s*(.+?)_\s*$", re.MULTILINE)
DATE_LINE_RE = re.compile(r"^_([A-Z][a-z]+ \d{1,2}, \d{4})_\s*$", re.MULTILINE)
MD_LINK_RE = re.compile(r"(!?)\[([^\[\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


@dataclasses.dataclass
class Post:
    path: Path
    date: dt.date
    slug: str
    title: str
    summary: str
    labels: list[str]
    youtube_id: str | None
    body_markdown: str
    source_kind: str = "published"  # published | staged | wip

    @property
    def filename(self) -> str:
        return f"{self.date.strftime('%Y%m%d')}-{self.slug}.md"

    @property
    def html_filename(self) -> str:
        return f"{self.date.strftime('%Y%m%d')}-{self.slug}.html"

    @property
    def html_url(self) -> str:
        return f"{SITE_URL}/{SECTION_SLUG}/posts/{self.html_filename}"

    @property
    def display_date(self) -> str:
        return f"{self.date.strftime('%B')} {self.date.day}, {self.date.year}"

    @property
    def short_date(self) -> str:
        return f"{self.date.strftime('%b')} {self.date.day}"

    @property
    def rfc2822_date(self) -> str:
        stamp = dt.datetime(
            self.date.year, self.date.month, self.date.day, 12, 0, 0, tzinfo=TIMEZONE_OFFSET
        )
        return email.utils.format_datetime(stamp)


def slugify(text: str) -> str:
    slug = text.lower().strip()
    slug = re.sub(r"['’`]", "", slug)
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    return slug or "untitled"


def strip_nav_block(text: str) -> str:
    pattern = re.compile(
        r"\n*" + re.escape(NAV_START) + r".*?" + re.escape(NAV_END) + r"\s*$",
        re.DOTALL,
    )
    return re.sub(pattern, "", text).rstrip()


def strip_markdown_inline(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_`~]+", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_first_paragraph(body: str) -> str:
    lines = body.splitlines()
    buf: list[str] = []
    in_code = False
    in_html = False
    for raw in lines:
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("<!--"):
            if "-->" not in line:
                in_html = True
            continue
        if in_html:
            if "-->" in line:
                in_html = False
            continue
        if not line:
            if buf:
                break
            continue
        if (
            line.startswith("#")
            or line.startswith("<")
            or line.startswith("![")
            or line.startswith("---")
            or (line.startswith("_") and line.endswith("_"))
        ):
            if buf:
                break
            continue
        buf.append(line)
    para = strip_markdown_inline(" ".join(buf))
    if len(para) > 280:
        para = para[:277].rsplit(" ", 1)[0].rstrip(".,;:") + "..."
    return para


def parse_markdown_fields(
    path: Path,
    post_date: dt.date,
    slug: str,
    source_kind: str = "published",
) -> Post:
    raw = path.read_text(encoding="utf-8")
    body = strip_nav_block(raw)

    title_match = re.search(r"^#\s+(.+?)\s*$", body, re.MULTILINE)
    if not title_match:
        raise ValueError(f"{path}: missing top-level '# Title' heading")
    title = title_match.group(1).strip()

    summary_match = SUMMARY_RE.search(body)
    if summary_match:
        summary = re.sub(r"\s+", " ", summary_match.group(1)).strip()
    else:
        summary = extract_first_paragraph(body)

    labels_match = LABELS_RE.search(body)
    labels = (
        [lbl.strip() for lbl in labels_match.group(1).split(",") if lbl.strip()]
        if labels_match
        else []
    )

    yt_match = YOUTUBE_RE.search(body)
    youtube_id = yt_match.group(1) if yt_match else None

    return Post(
        path=path,
        date=post_date,
        slug=slug,
        title=title,
        summary=summary,
        labels=labels,
        youtube_id=youtube_id,
        body_markdown=body,
        source_kind=source_kind,
    )


def parse_post(path: Path) -> Post:
    m = POST_FILENAME_RE.match(path.name)
    if not m:
        raise ValueError(
            f"{path.name}: filename must match YYYYMMDD-lowercase-slug.md"
        )
    date_str, slug = m.group(1), m.group(2)
    try:
        post_date = dt.datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError as exc:
        raise ValueError(f"{path.name}: invalid date prefix '{date_str}'") from exc
    return parse_markdown_fields(path, post_date, slug, source_kind="published")


def parse_bundle(bundle_dir: Path, source_kind: str) -> Post:
    post_file = bundle_dir / "post.md"
    if not post_file.exists():
        raise ValueError(f"{bundle_dir}: missing post.md")
    m = BUNDLE_DATE_RE.match(bundle_dir.name)
    if m:
        post_date = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
        slug = m.group(2)
    else:
        raw = post_file.read_text(encoding="utf-8")
        dm = DATE_LINE_RE.search(raw)
        if dm:
            try:
                post_date = dt.datetime.strptime(dm.group(1), "%B %d, %Y").date()
            except ValueError:
                post_date = dt.date.today()
        else:
            post_date = dt.date.today()
        wm = WIP_PREFIX_RE.match(bundle_dir.name)
        slug = slugify(wm.group(1) if wm else bundle_dir.name)
    return parse_markdown_fields(post_file, post_date, slug, source_kind=source_kind)


def load_posts() -> list[Post]:
    if not POSTS_DIR.exists():
        return []
    posts = [parse_post(path) for path in sorted(POSTS_DIR.glob("*.md"))]
    posts.sort(key=lambda p: (p.date, p.slug))
    return posts


def load_scheduled() -> list[Post]:
    if not SCHEDULED_DIR.is_dir():
        return []
    scheduled: list[Post] = []
    for entry in sorted(SCHEDULED_DIR.iterdir()):
        if entry.is_dir() and (entry / "post.md").exists():
            scheduled.append(parse_bundle(entry, source_kind="scheduled"))
    scheduled.sort(key=lambda p: (p.date, p.slug))
    return scheduled


def next_available_date(today: dt.date | None = None) -> dt.date:
    candidate = today or eastern_today()
    occupied = {p.date for p in load_posts()} | {p.date for p in load_scheduled()}
    while candidate in occupied:
        candidate += dt.timedelta(days=1)
    return candidate


def format_queue_report(
    today: dt.date | None = None,
    highlight: tuple[dt.date, str] | None = None,
) -> str:
    today = today or eastern_today()
    published = load_posts()
    scheduled = load_scheduled()

    published_today = [p for p in published if p.date == today]
    lines: list[str] = [f"Publication Queue (as of {today.strftime('%A, %B')} {today.day}, {today.year}):"]

    if published_today:
        for p in published_today:
            marker = "  <-- just published" if highlight == (p.date, p.slug) else ""
            lines.append(f"  {p.date.isoformat()} ({p.date.strftime('%a')})  [PUBLISHED TODAY]  {p.title}{marker}")
    else:
        lines.append(f"  {today.isoformat()} ({today.strftime('%a')})  [OPEN TODAY]")
        if published:
            latest = published[-1]
            lines.append(
                f"    (Latest live post: {latest.date.isoformat()} — {latest.title})"
            )

    if scheduled:
        for p in scheduled:
            tag = "DUE NOW" if p.date <= today else "SCHEDULED"
            marker = "  <-- just added" if highlight == (p.date, p.slug) else ""
            lines.append(f"  {p.date.isoformat()} ({p.date.strftime('%a')})  [{tag}]  {p.title}{marker}")
    else:
        lines.append("  (No future posts currently scheduled.)")

    nxt = next_available_date(today)
    lines.append(f"Next available date: {nxt.isoformat()} ({nxt.strftime('%A, %B')} {nxt.day}, {nxt.year})")
    return "\n".join(lines)


def validate_posts(posts: list[Post]) -> list[str]:
    errors: list[str] = []
    seen_slugs: set[tuple[dt.date, str]] = set()
    for post in posts:
        key = (post.date, post.slug)
        if key in seen_slugs:
            errors.append(f"{post.filename}: duplicate date+slug")
        seen_slugs.add(key)

        if not post.summary:
            errors.append(
                f"{post.filename}: no summary found (add a body paragraph or <!-- ahh:summary ... -->)"
            )

        for is_img, _alt, target in MD_LINK_RE.findall(post.body_markdown):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_clean = target.split("#", 1)[0].split("?", 1)[0]
            if not target_clean:
                continue
            resolved = (post.path.parent / target_clean).resolve()
            if not resolved.exists():
                kind = "image" if is_img else "link"
                errors.append(
                    f"{post.filename}: broken local {kind} '{target}' (expected {resolved})"
                )
    return errors


def render_nav_block(older: Post | None, newer: Post | None) -> str:
    lines = [NAV_START, "---", ""]
    if older:
        lines.append(f"Previous: [{older.title}]({older.filename})  ")
    if newer:
        lines.append(f"Next: [{newer.title}]({newer.filename})  ")
    lines.append(
        f"[Back to {SECTION_TITLE}](../README.md) &middot; "
        f"[Subscribe by email](../README.md#subscribe) &middot; [RSS feed](../feed.xml)"
    )
    lines.append(NAV_END)
    return "\n".join(lines) + "\n"


def update_post_navs(posts: list[Post]) -> int:
    changed = 0
    for idx, post in enumerate(posts):
        older = posts[idx - 1] if idx > 0 else None
        newer = posts[idx + 1] if idx + 1 < len(posts) else None
        updated = post.body_markdown + "\n\n" + render_nav_block(older, newer)
        current = post.path.read_text(encoding="utf-8")
        if updated != current:
            post.path.write_text(updated, encoding="utf-8")
            changed += 1
    return changed


def render_index(posts: list[Post]) -> str:
    subscribe_block = (
        SUBSCRIBE_FILE.read_text(encoding="utf-8").strip()
        if SUBSCRIBE_FILE.exists()
        else ""
    )

    lines = [
        f"# {SECTION_TITLE}: {SECTION_SUBTITLE}",
        "",
        (
            "Notes, workflows, code, and experiments in AI-assisted historical "
            "research, picking up the thread from "
            "[_Digital History Hacks_ (2005–2008)](../blog/README.md)."
        ),
        "",
        "[Back to the home page](../README.md)",
        "",
    ]

    if subscribe_block:
        lines.extend([subscribe_block, ""])

    lines.extend(["## Posts", ""])

    if not posts:
        lines.append("_First posts coming soon._")
        lines.append("")
        return "\n".join(lines)

    newest_first = list(reversed(posts))
    current_year: int | None = None
    for post in newest_first:
        if post.date.year != current_year:
            current_year = post.date.year
            lines.extend([f"### {current_year}", ""])
        if post.summary:
            lines.append(
                f"* {post.short_date} &middot; **[{post.title}](posts/{post.filename})**  \n"
                f"  {post.summary}"
            )
        else:
            lines.append(
                f"* {post.short_date} &middot; **[{post.title}](posts/{post.filename})**"
            )
    lines.append("")
    return "\n".join(lines)


def render_rss(posts: list[Post]) -> str:
    feed_url = f"{SITE_URL}/{SECTION_SLUG}/feed.xml"
    home_url = f"{SITE_URL}/{SECTION_SLUG}/"
    now_rfc = email.utils.format_datetime(dt.datetime.now(tz=TIMEZONE_OFFSET))
    newest_first = list(reversed(posts))
    last_build = newest_first[0].rfc2822_date if newest_first else now_rfc

    items_xml: list[str] = []
    for post in newest_first[:50]:
        cats = "".join(
            f"      <category>{html.escape(lbl)}</category>\n" for lbl in post.labels
        )
        desc = html.escape(post.summary or post.title)
        items_xml.append(
            "    <item>\n"
            f"      <title>{html.escape(post.title)}</title>\n"
            f"      <link>{html.escape(post.html_url)}</link>\n"
            f"      <guid isPermaLink=\"true\">{html.escape(post.html_url)}</guid>\n"
            f"      <pubDate>{post.rfc2822_date}</pubDate>\n"
            f"      <author>{AUTHOR_EMAIL} ({AUTHOR_NAME})</author>\n"
            f"{cats}"
            f"      <description>{desc}</description>\n"
            "    </item>"
        )

    items_block = "\n".join(items_xml)
    if items_block:
        items_block = "\n" + items_block + "\n"

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{html.escape(SECTION_TITLE)}: {html.escape(SECTION_SUBTITLE)}</title>\n"
        f"    <link>{home_url}</link>\n"
        f'    <atom:link href="{feed_url}" rel="self" type="application/rss+xml" />\n'
        f"    <description>{html.escape('AI methods for the infinite archive, by ' + AUTHOR_NAME + '.')}</description>\n"
        "    <language>en-us</language>\n"
        f"    <lastBuildDate>{last_build}</lastBuildDate>\n"
        f"    <managingEditor>{AUTHOR_EMAIL} ({AUTHOR_NAME})</managingEditor>\n"
        f"{items_block}"
        "  </channel>\n"
        "</rss>\n"
    )


def youtube_embed_block(video_id: str) -> str:
    return (
        f"<!-- ahh:youtube {video_id} -->\n"
        '<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;max-width:100%;margin:1.25rem 0;">\n'
        f'  <iframe src="https://www.youtube-nocookie.com/embed/{video_id}" '
        'title="YouTube video player" frameborder="0" '
        'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen '
        'style="position:absolute;top:0;left:0;width:100%;height:100%;"></iframe>\n'
        "</div>\n\n"
        f"_Video: [Watch on YouTube](https://www.youtube.com/watch?v={video_id})_\n"
    )


# ------------------------------------------------------------ draft bundles

def cmd_new(args: argparse.Namespace) -> int:
    post_date = (
        dt.datetime.strptime(args.date, "%Y-%m-%d").date()
        if args.date
        else dt.date.today()
    )
    slug = slugify(args.slug or args.title)
    display_date = f"{post_date.strftime('%B')} {post_date.day}, {post_date.year}"

    parts = [f"# {args.title}", "", f"_{display_date}_  "]
    if args.labels:
        clean_labels = ", ".join(x.strip() for x in args.labels.split(",") if x.strip())
        if clean_labels:
            parts.append(f"_Labels: {clean_labels}_")
    parts.extend(
        [
            "",
            "<!-- ahh:summary One or two sentences summarizing this post for RSS and email subscribers. -->",
            "",
        ]
    )
    if args.youtube:
        parts.extend([youtube_embed_block(args.youtube), ""])
    parts.append("Write your post here.\n")
    content = "\n".join(parts)

    if args.draft:
        folder_name = f"{args.prefix}-{slug}" if args.prefix else slug
        bundle_dir = Path(args.wip_dir).expanduser() / folder_name
        post_path = bundle_dir / "post.md"
        if post_path.exists() and not args.force:
            print(f"Error: {post_path} already exists (use --force to overwrite).", file=sys.stderr)
            return 1
        (bundle_dir / "selected").mkdir(parents=True, exist_ok=True)
        (bundle_dir / "screenshots-archive").mkdir(parents=True, exist_ok=True)
        post_path.write_text(content, encoding="utf-8")
        print(f"Created draft bundle: {bundle_dir}")
        print(f"  Edit:        {post_path}")
        print(f"  Images used: {bundle_dir / 'selected'}")
        print(f"  Archive:     {bundle_dir / 'screenshots-archive'}")
        return 0

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    target = POSTS_DIR / f"{post_date.strftime('%Y%m%d')}-{slug}.md"
    if target.exists() and not args.force:
        print(f"Error: {target} already exists (use --force to overwrite).", file=sys.stderr)
        return 1
    target.write_text(content, encoding="utf-8")
    print(f"Created post: {target}")
    print("Next: edit the post, then run `build` to update README.md, Prev/Next links, and feed.xml.")
    return 0


def cmd_ingest_screenshots(args: argparse.Namespace) -> int:
    inbox = Path(args.inbox).expanduser().resolve()
    bundle = Path(args.bundle).expanduser().resolve()
    if not inbox.is_dir():
        print(f"Error: screenshot inbox folder not found: {inbox}", file=sys.stderr)
        return 1
    if not (bundle / "post.md").exists():
        print(f"Error: draft bundle missing post.md: {bundle}", file=sys.stderr)
        return 1

    archive_dir = bundle / "screenshots-archive"
    selected_dir = bundle / "selected"
    archive_dir.mkdir(parents=True, exist_ok=True)
    selected_dir.mkdir(parents=True, exist_ok=True)

    images = sorted(
        p for p in inbox.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    )
    if not images:
        print(f"No image files found in {inbox}.", file=sys.stderr)
        return 1

    archived_names: list[str] = []
    for img in images:
        dst = archive_dir / img.name
        if dst.exists():
            stem, suf = img.stem, img.suffix
            idx = 2
            while (archive_dir / f"{stem}-{idx}{suf}").exists():
                idx += 1
            dst = archive_dir / f"{stem}-{idx}{suf}"
        if args.copy:
            shutil.copy2(img, dst)
        else:
            shutil.move(str(img), str(dst))
        archived_names.append(dst.name)

    manifest = archive_dir / "MANIFEST.txt"
    stamp = dt.datetime.now(tz=TIMEZONE_OFFSET).isoformat(timespec="seconds")
    entry_lines = [
        f"Ingested: {stamp} ({'copied' if args.copy else 'moved'} from {inbox})"
    ] + [f"  - {name}" for name in archived_names] + [""]
    with manifest.open("a", encoding="utf-8") as f:
        f.write("\n".join(entry_lines))

    verb = "Copied" if args.copy else "Moved"
    print(f"{verb} {len(archived_names)} screenshot(s) into {archive_dir}:")
    for name in archived_names:
        print(f"  - {name}")

    if args.select:
        select_list = args.select
        for name in select_list:
            src = archive_dir / name
            if not src.exists():
                print(f"Warning: --select file not found in archive: {name}", file=sys.stderr)
                continue
            shutil.copy2(src, selected_dir / name)
            print(f"Selected: selected/{name}  ->  ![Caption](selected/{name})")

    return 0


def cmd_select_screenshot(args: argparse.Namespace) -> int:
    bundle = Path(args.bundle).expanduser().resolve()
    archive_dir = bundle / "screenshots-archive"
    selected_dir = bundle / "selected"
    if not archive_dir.is_dir():
        print(f"Error: screenshots-archive not found in {bundle}", file=sys.stderr)
        return 1
    selected_dir.mkdir(parents=True, exist_ok=True)
    rc = 0
    for name in args.filenames:
        src = archive_dir / name
        if not src.exists():
            print(f"Error: {name} not found in {archive_dir}", file=sys.stderr)
            rc = 1
            continue
        dst = selected_dir / src.name
        shutil.copy2(src, dst)
        print(f"Selected: {dst}")
        print(f"  Markdown: ![Caption](selected/{src.name})")
    return rc


def find_local_image_targets(text: str) -> list[str]:
    targets: list[str] = []
    for target in re.findall(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        clean = target.split("#", 1)[0].split("?", 1)[0]
        if Path(clean).suffix.lower() in IMAGE_EXTS and target not in targets:
            targets.append(target)
    return targets


def stage_bundle(bundle: Path, stage_date: dt.date, staged_root: Path) -> Path:
    bundle = bundle.expanduser().resolve()
    post_path = bundle / "post.md"
    if not post_path.exists():
        raise FileNotFoundError(f"draft bundle missing post.md: {bundle}")

    raw_name = bundle.name
    bm = BUNDLE_DATE_RE.match(raw_name)
    if bm:
        slug = bm.group(2)
    else:
        wm = WIP_PREFIX_RE.match(raw_name)
        slug = slugify(wm.group(1) if wm else raw_name)

    display_date = f"{stage_date.strftime('%B')} {stage_date.day}, {stage_date.year}"
    text = post_path.read_text(encoding="utf-8")
    if DATE_LINE_RE.search(text):
        text = DATE_LINE_RE.sub(f"_{display_date}_  ", text, count=1)

    selected_dir = bundle / "selected"
    archive_dir = bundle / "screenshots-archive"
    selected_dir.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)

    # Verify every local image referenced in post.md exists inside the bundle
    missing_imgs: list[str] = []
    for target in find_local_image_targets(text):
        resolved = (bundle / target).resolve()
        if resolved.exists():
            # If author referenced screenshots-archive/<file> directly, copy into selected/
            if resolved.parent == archive_dir.resolve():
                dst = selected_dir / resolved.name
                if not dst.exists():
                    shutil.copy2(resolved, dst)
                text = text.replace(f"({target})", f"(selected/{resolved.name})")
        else:
            missing_imgs.append(target)

    if missing_imgs:
        raise FileNotFoundError(
            "referenced image(s) not found in bundle: " + ", ".join(missing_imgs)
        )

    post_path.write_text(text, encoding="utf-8")

    staged_root = staged_root.expanduser().resolve()
    staged_root.mkdir(parents=True, exist_ok=True)
    dest = staged_root / f"{stage_date.strftime('%Y%m%d')}-{slug}"
    if dest.resolve() != bundle:
        if dest.exists():
            raise FileExistsError(f"staged target already exists: {dest}")
        shutil.move(str(bundle), str(dest))

    # Validate parsed fields
    parse_bundle(dest, source_kind="staged")
    return dest


def cmd_stage(args: argparse.Namespace) -> int:
    stage_date = (
        dt.datetime.strptime(args.date, "%Y-%m-%d").date()
        if args.date
        else eastern_today()
    )
    try:
        dest = stage_bundle(Path(args.bundle), stage_date, Path(args.staged_dir))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parsed = parse_bundle(dest, source_kind="staged")
    print(f"Staged (private): {dest}")
    print(f"  Title:     {parsed.title}")
    print(f"  Timestamp: {parsed.display_date}")
    print(f"  Selected:  {len([p for p in (dest / 'selected').iterdir() if p.is_file()])} image(s)")
    print(f"  Archived:  {len([p for p in (dest / 'screenshots-archive').iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS])} screenshot(s)")
    print("Next: back up to Google Drive with `./sync_drafts.sh push` (stays off public GitHub until launch).")
    return 0


def cmd_queue(args: argparse.Namespace) -> int:
    today = (
        dt.datetime.strptime(args.today, "%Y-%m-%d").date()
        if args.today
        else eastern_today()
    )
    print(format_queue_report(today=today))
    return 0


def cmd_schedule(args: argparse.Namespace) -> int:
    today = (
        dt.datetime.strptime(args.today, "%Y-%m-%d").date()
        if args.today
        else eastern_today()
    )
    target_date = (
        dt.datetime.strptime(args.date, "%Y-%m-%d").date()
        if args.date
        else next_available_date(today)
    )

    try:
        staged_dest = stage_bundle(Path(args.bundle), target_date, Path(args.staged_dir))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    parsed = parse_bundle(staged_dest, source_kind="staged")

    if target_date <= today:
        try:
            dest_path = publish_one(staged_dest)
        except Exception as exc:
            print(f"ERROR publishing {staged_dest.name}: {exc}", file=sys.stderr)
            return 1
        rc = cmd_build(args)
        if rc != 0:
            return rc
        rc = cmd_check(args)
        if rc != 0:
            return rc
        print(f"\nPublished immediately for {target_date.isoformat()} ({parsed.display_date}): {dest_path}")
        print()
        print(format_queue_report(today=today, highlight=(target_date, parsed.slug)))
        return 0

    # Future date: copy ONLY post.md + referenced selected/ images into _scheduled/
    SCHEDULED_DIR.mkdir(parents=True, exist_ok=True)
    sched_dest = SCHEDULED_DIR / staged_dest.name
    if sched_dest.exists():
        print(f"ERROR: scheduled target already exists: {sched_dest}", file=sys.stderr)
        return 1
    sched_dest.mkdir(parents=True, exist_ok=True)
    post_text = (staged_dest / "post.md").read_text(encoding="utf-8")
    (sched_dest / "post.md").write_text(post_text, encoding="utf-8")

    copied_imgs: list[str] = []
    for target in find_local_image_targets(post_text):
        src_img = (staged_dest / target).resolve()
        if not (src_img.exists() and src_img.is_file()):
            shutil.rmtree(sched_dest, ignore_errors=True)
            print(f"ERROR: referenced image missing: {target}", file=sys.stderr)
            return 1
        dst_img = sched_dest / target
        dst_img.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_img, dst_img)
        copied_imgs.append(target)

    # Validate scheduled bundle parses cleanly
    parse_bundle(sched_dest, source_kind="scheduled")
    print(f"Staged archive: {staged_dest}")
    print(f"Scheduled for {target_date.isoformat()} ({parsed.display_date}): {sched_dest}")
    if copied_imgs:
        print(f"  Bundled {len(copied_imgs)} selected image(s) (raw screenshots-archive stays private).")
    print()
    print(format_queue_report(today=today, highlight=(target_date, parsed.slug)))
    return 0


def cmd_publish_due(args: argparse.Namespace) -> int:
    today = (
        dt.datetime.strptime(args.today, "%Y-%m-%d").date()
        if args.today
        else eastern_today()
    )
    scheduled = load_scheduled()
    due = [p for p in scheduled if p.date <= today]
    if not due:
        print(f"No scheduled posts due on {today.isoformat()}.")
        if scheduled:
            print()
            print(format_queue_report(today=today))
        return 0

    published_paths: list[Path] = []
    for post in due:
        bundle_dir = post.path.parent
        try:
            dest_path = publish_one(bundle_dir)
        except Exception as exc:
            print(f"ERROR publishing scheduled bundle {bundle_dir.name}: {exc}", file=sys.stderr)
            return 1
        published_paths.append(dest_path)
        shutil.rmtree(bundle_dir)

    rc = cmd_build(args)
    if rc != 0:
        return rc
    rc = cmd_check(args)
    if rc != 0:
        return rc

    print(f"\nAuto-published {len(published_paths)} due post(s) for {today.isoformat()}:")
    for p in published_paths:
        print(f"  - {p.name}")
    if getattr(args, "write_published_list", None):
        list_path = Path(args.write_published_list).expanduser()
        list_path.write_text("\n".join(p.name for p in published_paths) + "\n", encoding="utf-8")
    print()
    print(format_queue_report(today=today))
    return 0


# --------------------------------------------------------------- publishing

def publish_one(draft_target: Path, override_date: str | None = None) -> Path:
    resolved = draft_target.expanduser().resolve()
    if resolved.is_dir():
        bundle_dir = resolved
        draft_path = bundle_dir / "post.md"
        if not draft_path.exists():
            raise FileNotFoundError(f"Bundle missing post.md: {bundle_dir}")
        bm = BUNDLE_DATE_RE.match(bundle_dir.name)
        if override_date:
            post_date = dt.datetime.strptime(override_date, "%Y-%m-%d").date()
            slug = bm.group(2) if bm else slugify(WIP_PREFIX_RE.sub(r"\1", bundle_dir.name))
        elif bm:
            post_date = dt.datetime.strptime(bm.group(1), "%Y%m%d").date()
            slug = bm.group(2)
        else:
            post_date = dt.date.today()
            slug = slugify(WIP_PREFIX_RE.sub(r"\1", bundle_dir.name))
    else:
        draft_path = resolved
        if not draft_path.exists():
            raise FileNotFoundError(f"Draft not found: {draft_path}")
        m = POST_FILENAME_RE.match(draft_path.name)
        if override_date:
            post_date = dt.datetime.strptime(override_date, "%Y-%m-%d").date()
            slug = m.group(2) if m else slugify(draft_path.stem)
        elif m:
            post_date = dt.datetime.strptime(m.group(1), "%Y%m%d").date()
            slug = m.group(2)
        else:
            post_date = dt.date.today()
            slug = slugify(draft_path.stem)

    prefix = f"{post_date.strftime('%Y%m%d')}-{slug}"
    dest_name = f"{prefix}.md"
    raw = draft_path.read_text(encoding="utf-8")
    if override_date:
        display_date = f"{post_date.strftime('%B')} {post_date.day}, {post_date.year}"
        raw = DATE_LINE_RE.sub(f"_{display_date}_  ", raw, count=1)

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    # Copy ONLY images actually referenced by post.md into public images/
    copied_images: list[str] = []
    for target in find_local_image_targets(raw):
        src_img = (draft_path.parent / target).resolve()
        if not (src_img.exists() and src_img.is_file()):
            raise FileNotFoundError(f"Referenced image not found: {target} (expected {src_img})")
        pub_name = src_img.name if src_img.name.startswith(prefix) else f"{prefix}-{src_img.name}"
        dst_img = IMAGES_DIR / pub_name
        if dst_img.resolve() != src_img:
            shutil.copy2(src_img, dst_img)
            copied_images.append(pub_name)
        raw = raw.replace(f"({target})", f"(../images/{pub_name})")

    dest_path = POSTS_DIR / dest_name
    dest_path.write_text(raw, encoding="utf-8")
    print(f"Published: {dest_path}")
    if copied_images:
        print(f"  Copied {len(copied_images)} selected image(s) -> {IMAGES_DIR}: {', '.join(copied_images)}")
    return dest_path


def cmd_publish(args: argparse.Namespace) -> int:
    try:
        dest_path = publish_one(Path(args.draft), override_date=args.date)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    rc = cmd_build(args)
    if rc != 0:
        return rc

    print("\n--- Ready-to-send per-post email (Every Post subscribers) ---\n")
    print(format_single_email(parse_post(dest_path)))
    return 0


def cmd_publish_batch(args: argparse.Namespace) -> int:
    staged_dir = Path(args.staged_dir).expanduser().resolve()
    if not staged_dir.is_dir():
        print(f"Error: staged directory not found: {staged_dir}", file=sys.stderr)
        return 1
    bundles = sorted(p for p in staged_dir.iterdir() if p.is_dir() and (p / "post.md").exists())
    if not bundles:
        print(f"No staged bundles found in {staged_dir}.", file=sys.stderr)
        return 1

    published: list[Path] = []
    for bundle in bundles:
        try:
            published.append(publish_one(bundle))
        except Exception as exc:
            print(f"ERROR publishing {bundle.name}: {exc}", file=sys.stderr)
            return 1

    rc = cmd_build(args)
    if rc != 0:
        return rc
    rc = cmd_check(args)
    if rc != 0:
        return rc

    print(f"\nBatch published {len(published)} staged post(s) into {POSTS_DIR}.")
    print("Unused screenshots remain safely archived privately in your drafts/staged/ folders.")
    return 0


# ------------------------------------------------------------------ preview

PRIMER_CSS = """
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
  line-height: 1.65;
  color: #24292f;
  background: #ffffff;
  margin: 0;
  padding: 2rem 1rem 4rem;
}
main {
  max-width: 780px;
  margin: 0 auto;
}
.site-brand {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 1.25rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid #d0d7de;
}
.site-brand a { color: #0969da; text-decoration: none; }
.badge {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 0.12rem 0.45rem;
  border-radius: 999px;
  margin-left: 0.4rem;
  vertical-align: middle;
}
.badge-staged { background: #fff8c5; color: #7d4e00; border: 1px solid #d4a72c; }
.badge-scheduled { background: #ddf4ff; color: #0969da; border: 1px solid #54aeff; }
.badge-wip { background: #ffebe9; color: #cf222e; border: 1px solid #ff8182; }
.badge-published { background: #dafbe1; color: #116329; border: 1px solid #4ac26b; }
h1 { font-size: 1.9rem; line-height: 1.25; margin-top: 1rem; border-bottom: 1px solid #eaecef; padding-bottom: 0.35rem; }
h2 { font-size: 1.4rem; margin-top: 1.75rem; border-bottom: 1px solid #eaecef; padding-bottom: 0.25rem; }
h3 { font-size: 1.15rem; margin-top: 1.35rem; }
a { color: #0969da; text-decoration: none; }
a:hover { text-decoration: underline; }
img { max-width: 100%; height: auto; border: 1px solid #d0d7de; border-radius: 4px; margin: 0.75rem 0; }
pre { background: #f6f8fa; padding: 0.9rem 1rem; border-radius: 6px; overflow-x: auto; font-size: 0.9rem; }
code { background: #f6f8fa; padding: 0.15rem 0.35rem; border-radius: 4px; font-size: 0.9em; }
pre code { background: transparent; padding: 0; }
blockquote { border-left: 4px solid #d0d7de; margin: 1rem 0; padding: 0.1rem 1rem; color: #57606a; }
hr { border: 0; border-top: 1px solid #d0d7de; margin: 2rem 0 1.25rem; }
.footnotes { font-size: 0.9rem; color: #57606a; margin-top: 2rem; border-top: 1px solid #eaecef; padding-top: 1rem; }
"""


def render_inline_md(text: str) -> str:
    # Preserve raw inline HTML links/entities minimally while escaping normal text
    # Handle images first, then links, code, bold, italic, footnote refs
    tokens: list[str] = []

    def stash(html_frag: str) -> str:
        tokens.append(html_frag)
        return f"\x00TOK{len(tokens) - 1}\x00"

    text = re.sub(
        r"`([^`]+)`",
        lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"),
        text,
    )
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        lambda m: stash(
            f'<img src="{html.escape(m.group(2))}" alt="{html.escape(m.group(1))}">'
        ),
        text,
    )
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: stash(
            f'<a href="{html.escape(m.group(2))}">{html.escape(m.group(1))}</a>'
        ),
        text,
    )
    text = re.sub(
        r"\[\^([^\]]+)\]",
        lambda m: stash(
            f'<sup id="fnref-{html.escape(m.group(1))}"><a href="#fn-{html.escape(m.group(1))}">[{html.escape(m.group(1))}]</a></sup>'
        ),
        text,
    )
    text = html.escape(text)
    text = text.replace(r"\[", "[").replace(r"\]", "]")
    text = text.replace("&amp;middot;", "&middot;")
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    for idx in range(len(tokens) - 1, -1, -1):
        text = text.replace(f"\x00TOK{idx}\x00", tokens[idx])
    return text


def markdown_to_html(md_text: str) -> str:
    # Strip HTML comments
    md_text = re.sub(r"<!--.*?-->", "", md_text, flags=re.DOTALL)
    lines = md_text.splitlines()
    out: list[str] = []
    footnotes: list[tuple[str, str]] = []
    in_code = False
    code_buf: list[str] = []
    in_list = False
    para_buf: list[str] = []

    def flush_para() -> None:
        nonlocal para_buf
        if para_buf:
            joined = "<br>\n".join(
                render_inline_md(ln.rstrip()) for ln in para_buf
            )
            out.append(f"<p>{joined}</p>")
            para_buf = []

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        if stripped.startswith("```"):
            flush_para()
            close_list()
            if in_code:
                out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_buf.append(raw)
            i += 1
            continue

        fn_m = re.match(r"^\[\^([^\]]+)\]:\s*(.+)$", stripped)
        if fn_m:
            flush_para()
            close_list()
            footnotes.append((fn_m.group(1), fn_m.group(2)))
            i += 1
            continue

        if not stripped:
            flush_para()
            close_list()
            i += 1
            continue

        if stripped.startswith("<div") or stripped.startswith("<iframe") or stripped.startswith("</div"):
            flush_para()
            close_list()
            out.append(raw)
            i += 1
            continue

        if stripped == "---":
            flush_para()
            close_list()
            out.append("<hr>")
            i += 1
            continue

        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            flush_para()
            close_list()
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{render_inline_md(hm.group(2))}</h{lvl}>")
            i += 1
            continue

        if stripped.startswith("> "):
            flush_para()
            close_list()
            out.append(f"<blockquote><p>{render_inline_md(stripped[2:])}</p></blockquote>")
            i += 1
            continue

        lm = re.match(r"^[-*]\s+(.+)$", stripped)
        if lm:
            flush_para()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{render_inline_md(lm.group(1))}</li>")
            i += 1
            continue

        close_list()
        para_buf.append(raw)
        i += 1

    flush_para()
    close_list()

    if footnotes:
        out.append('<div class="footnotes"><ol>')
        for fid, ftxt in footnotes:
            out.append(
                f'<li id="fn-{html.escape(fid)}">{render_inline_md(ftxt)} '
                f'<a href="#fnref-{html.escape(fid)}">&#8617;</a></li>'
            )
        out.append("</ol></div>")

    return "\n".join(out)


def wrap_preview_page(title: str, body_html: str, home_href: str = "/") -> str:
    return (
        "<!DOCTYPE html>\n<html lang=\"en-US\">\n<head>\n"
        "<meta charset=\"UTF-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{html.escape(title)} | {html.escape(AUTHOR_NAME)} (Local Preview)</title>\n"
        f"<style>{PRIMER_CSS}</style>\n"
        "</head>\n<body>\n<main>\n"
        f'<div class="site-brand"><a href="{home_href}">William J Turkel</a> '
        '<span class="badge badge-staged">Local Preview</span></div>\n'
        f"{body_html}\n"
        "</main>\n</body>\n</html>\n"
    )


def build_preview_tree(
    out_dir: Path,
    staged_dir: Path,
    wip_dir: Path,
    include_wip: bool,
) -> list[Post]:
    posts_out = out_dir / "posts"
    assets_out = out_dir / "assets"
    posts_out.mkdir(parents=True, exist_ok=True)
    assets_out.mkdir(parents=True, exist_ok=True)

    seen_keys: set[tuple[dt.date, str]] = set()
    all_posts: list[Post] = []
    for p in load_posts():
        seen_keys.add((p.date, p.slug))
        all_posts.append(p)
    for p in load_scheduled():
        if (p.date, p.slug) not in seen_keys:
            seen_keys.add((p.date, p.slug))
            all_posts.append(p)
    if staged_dir.is_dir():
        for b in sorted(staged_dir.iterdir()):
            if b.is_dir() and (b / "post.md").exists():
                p = parse_bundle(b, source_kind="staged")
                if (p.date, p.slug) not in seen_keys:
                    seen_keys.add((p.date, p.slug))
                    all_posts.append(p)
    if include_wip and wip_dir.is_dir():
        for b in sorted(wip_dir.iterdir()):
            if b.is_dir() and (b / "post.md").exists():
                all_posts.append(parse_bundle(b, source_kind="wip"))

    all_posts.sort(key=lambda p: (p.date, p.slug))

    for idx, post in enumerate(all_posts):
        md = post.body_markdown
        # Copy any referenced local images into preview assets/
        for target in find_local_image_targets(md):
            src = (post.path.parent / target).resolve()
            if src.exists() and src.is_file():
                asset_name = f"{post.date.strftime('%Y%m%d')}-{post.slug}-{src.name}"
                shutil.copy2(src, assets_out / asset_name)
                md = md.replace(f"({target})", f"(../assets/{asset_name})")

        older = all_posts[idx - 1] if idx > 0 else None
        newer = all_posts[idx + 1] if idx + 1 < len(all_posts) else None
        nav_lines = ["---", ""]
        if older:
            nav_lines.append(f"Previous: [{older.title}]({older.html_filename})  ")
        if newer:
            nav_lines.append(f"Next: [{newer.title}]({newer.html_filename})  ")
        nav_lines.append(f"[Back to {SECTION_TITLE}](../index.html)")

        badge = f'<span class="badge badge-{post.source_kind}">{post.source_kind}</span>'
        body_html = markdown_to_html(md + "\n\n" + "\n".join(nav_lines))
        body_html = re.sub(r"</h1>", f" {badge}</h1>", body_html, count=1)
        (posts_out / post.html_filename).write_text(
            wrap_preview_page(post.title, body_html, home_href="../index.html"),
            encoding="utf-8",
        )

    # Index page
    idx_lines = [
        f"# {SECTION_TITLE}: {SECTION_SUBTITLE}",
        "",
        "Local preview of your published, staged, and in-progress posts (not yet pushed to GitHub).",
        "",
    ]
    if SUBSCRIBE_FILE.exists():
        idx_lines.extend([SUBSCRIBE_FILE.read_text(encoding="utf-8").strip(), ""])
    idx_lines.extend(["## Posts", ""])
    if not all_posts:
        idx_lines.append("_No posts or drafts yet._")
    else:
        for post in reversed(all_posts):
            summary_tail = f" — {post.summary}" if post.summary else ""
            idx_lines.append(
                f"* {post.short_date} ({post.source_kind}) &middot; **[{post.title}](posts/{post.html_filename})**{summary_tail}"
            )
    (out_dir / "index.html").write_text(
        wrap_preview_page(SECTION_TITLE, markdown_to_html("\n".join(idx_lines)), home_href="index.html"),
        encoding="utf-8",
    )
    return all_posts


def cmd_preview(args: argparse.Namespace) -> int:
    staged_dir = Path(args.staged_dir).expanduser()
    wip_dir = Path(args.wip_dir).expanduser()

    if args.once_dir:
        out_dir = Path(args.once_dir).expanduser().resolve()
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        posts = build_preview_tree(out_dir, staged_dir, wip_dir, include_wip=args.include_wip)
        print(f"Rendered static preview ({len(posts)} post(s)) -> {out_dir / 'index.html'}")
        return 0

    with tempfile.TemporaryDirectory(prefix="ahh-preview-") as tmp:
        out_dir = Path(tmp)
        posts = build_preview_tree(out_dir, staged_dir, wip_dir, include_wip=args.include_wip)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out_dir))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler)
        print(f"Serving local preview ({len(posts)} post(s)) at http://127.0.0.1:{args.port}/")
        print("Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped preview server.")
        finally:
            server.server_close()
    return 0


# ----------------------------------------------------------- build / check

def cmd_build(_args: argparse.Namespace) -> int:
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    posts = load_posts()
    errors = validate_posts(posts)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    nav_changed = update_post_navs(posts)
    INDEX_FILE.write_text(render_index(posts), encoding="utf-8")
    rss_xml = render_rss(posts)
    ET.fromstring(rss_xml)
    FEED_FILE.write_text(rss_xml, encoding="utf-8")

    print(
        f"Built {SECTION_TITLE}: {len(posts)} post(s), "
        f"{nav_changed} footer(s) updated, wrote {INDEX_FILE.name} and {FEED_FILE.name}."
    )
    return 0


def cmd_check(_args: argparse.Namespace) -> int:
    posts = load_posts()
    errors = validate_posts(posts)
    if FEED_FILE.exists():
        try:
            ET.fromstring(FEED_FILE.read_text(encoding="utf-8"))
        except ET.ParseError as exc:
            errors.append(f"{FEED_FILE.name}: invalid XML ({exc})")
    else:
        errors.append(f"{FEED_FILE.name}: missing (run `build`)")

    if not INDEX_FILE.exists():
        errors.append(f"{INDEX_FILE.name}: missing (run `build`)")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: {len(posts)} post(s) verified, {INDEX_FILE.name} and {FEED_FILE.name} valid.")
    return 0


# ---------------------------------------------------------- email / digest

def format_single_email(post: Post) -> str:
    yt_line = (
        f"\nWatch the companion video: https://www.youtube.com/watch?v={post.youtube_id}\n"
        if post.youtube_id
        else ""
    )
    return (
        f"Audience: Every Post subscribers\n"
        f"Subject: [{SECTION_TITLE}] {post.title}\n"
        f"Preview: {post.summary}\n"
        "---\n\n"
        f"New post on {SECTION_TITLE}: {SECTION_SUBTITLE}\n\n"
        f"# {post.title}\n"
        f"_{post.display_date}_\n\n"
        f"{post.summary}\n"
        f"{yt_line}\n"
        f"Read the full post: {post.html_url}\n\n"
        f"Browse all posts: {SITE_URL}/{SECTION_SLUG}/\n"
        f"RSS feed: {SITE_URL}/{SECTION_SLUG}/feed.xml\n"
    )


def format_monthly_digest(year_month: str, month_posts: list[Post]) -> str:
    y, m = (int(x) for x in year_month.split("-"))
    month_label = dt.date(y, m, 1).strftime("%B %Y")
    items: list[str] = []
    for post in month_posts:
        yt_note = (
            f" (includes video: https://www.youtube.com/watch?v={post.youtube_id})"
            if post.youtube_id
            else ""
        )
        items.append(
            f"- **{post.title}** ({post.short_date}){yt_note}\n"
            f"  {post.summary}\n"
            f"  {post.html_url}"
        )
    noun = "post" if len(month_posts) == 1 else "posts"
    return (
        f"Audience: Monthly Digest subscribers\n"
        f"Subject: [{SECTION_TITLE}] {month_label} Digest ({len(month_posts)} {noun})\n"
        f"Preview: {len(month_posts)} new {noun} from {SECTION_TITLE} in {month_label}.\n"
        "---\n\n"
        f"Here is everything published on {SECTION_TITLE}: {SECTION_SUBTITLE} in {month_label}:\n\n"
        + "\n\n".join(items)
        + "\n\n"
        f"Full archive: {SITE_URL}/{SECTION_SLUG}/\n"
        f"RSS feed: {SITE_URL}/{SECTION_SLUG}/feed.xml\n"
    )


def cmd_email(args: argparse.Namespace) -> int:
    posts = load_posts()
    if not posts:
        print("No published posts found yet.", file=sys.stderr)
        return 1
    if args.post:
        matches = [p for p in posts if p.filename == Path(args.post).name]
        if not matches:
            print(f"Error: post '{args.post}' not found in {POSTS_DIR}", file=sys.stderr)
            return 1
        post = matches[0]
    else:
        post = posts[-1]

    content = format_single_email(post)
    if args.out:
        out_dir = Path(args.out).expanduser()
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"post-{post.path.stem}.md"
        out_file.write_text(content, encoding="utf-8")
        print(f"Wrote per-post email draft: {out_file}")
    else:
        print(content)
    return 0


def cmd_digest(args: argparse.Namespace) -> int:
    year_month = args.month or dt.date.today().strftime("%Y-%m")
    if not re.match(r"^\d{4}-\d{2}$", year_month):
        print("Error: month must be in YYYY-MM format (e.g., 2026-12).", file=sys.stderr)
        return 1
    y, m = (int(x) for x in year_month.split("-"))
    posts = load_posts()
    month_posts = [p for p in posts if p.date.year == y and p.date.month == m]
    if not month_posts:
        print(f"No published posts found for {year_month}.", file=sys.stderr)
        return 1

    content = format_monthly_digest(year_month, month_posts)
    if args.out:
        out_dir = Path(args.out).expanduser()
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"digest-{year_month}.md"
        out_file.write_text(content, encoding="utf-8")
        print(f"Wrote monthly digest draft: {out_file}")
    else:
        print(content)
    return 0


# ---------------------------------------------------------- Kit v4 API send

def load_kit_api_key() -> str:
    key = os.environ.get("KIT_API_KEY", "").strip()
    if key:
        return key
    secrets_file = Path.home() / ".config" / "archive-secrets.env"
    if secrets_file.exists():
        for raw_line in secrets_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            if line.startswith("KIT_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def kit_api_request(
    method: str,
    path: str,
    api_key: str,
    payload: dict | None = None,
) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "X-Kit-Api-Key": api_key,
        "Accept": "application/json",
        "User-Agent": "AHH-Publisher/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        f"{KIT_API_BASE}/{path.lstrip('/')}",
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Kit API {method} /{path} failed (HTTP {exc.code}): {body}") from exc


def kit_find_tag_id(api_key: str, tag_name: str) -> int:
    _st, data = kit_api_request("GET", "tags?per_page=100", api_key)
    for tag in data.get("tags", []):
        if str(tag.get("name", "")).strip().lower() == tag_name.strip().lower():
            return int(tag["id"])
    available = ", ".join(repr(t.get("name")) for t in data.get("tags", []))
    raise ValueError(f"Kit tag '{tag_name}' not found (available: {available})")


def kit_existing_subjects(api_key: str) -> set[str]:
    _st, data = kit_api_request("GET", "broadcasts?per_page=100", api_key)
    return {
        str(b.get("subject", "")).strip()
        for b in data.get("broadcasts", [])
        if b.get("subject")
    }


def format_single_email_html(post: Post) -> tuple[str, str, str]:
    subject = f"[{SECTION_TITLE}] {post.title}"
    preview = post.summary or post.title
    yt_html = (
        f'<p>Watch the companion video: <a href="https://www.youtube.com/watch?v={html.escape(post.youtube_id)}">'
        f'https://www.youtube.com/watch?v={html.escape(post.youtube_id)}</a></p>\n'
        if post.youtube_id
        else ""
    )
    home_url = f"{SITE_URL}/{SECTION_SLUG}/"
    feed_url = f"{SITE_URL}/{SECTION_SLUG}/feed.xml"
    body = (
        f"<p>New post on <strong>{html.escape(SECTION_TITLE)}: {html.escape(SECTION_SUBTITLE)}</strong>:</p>\n"
        f'<h2><a href="{html.escape(post.html_url)}">{html.escape(post.title)}</a></h2>\n'
        f"<p><em>{html.escape(post.display_date)}</em></p>\n"
        f"<p>{html.escape(post.summary)}</p>\n"
        f"{yt_html}"
        f'<p><a href="{html.escape(post.html_url)}">Read the full post &rarr;</a></p>\n'
        f"<hr>\n"
        f'<p style="font-size: 0.9em; color: #555;">'
        f'Browse all posts: <a href="{home_url}">{home_url}</a> &middot; '
        f'<a href="{feed_url}">RSS feed</a></p>\n'
    )
    return subject, preview, body


def format_catchup_email_html(posts: list[Post]) -> tuple[str, str, str]:
    noun = "post" if len(posts) == 1 else "posts"
    subject = f"[{SECTION_TITLE}] {len(posts)} new {noun} ({posts[0].short_date}–{posts[-1].short_date})"
    preview = ", ".join(p.title for p in posts)
    if len(preview) > 150:
        preview = preview[:147].rsplit(" ", 1)[0].rstrip(", ") + "..."
    items_html: list[str] = []
    for p in posts:
        items_html.append(
            f'<li><strong><a href="{html.escape(p.html_url)}">{html.escape(p.title)}</a></strong> '
            f"({html.escape(p.short_date)})<br>{html.escape(p.summary)}</li>"
        )
    home_url = f"{SITE_URL}/{SECTION_SLUG}/"
    feed_url = f"{SITE_URL}/{SECTION_SLUG}/feed.xml"
    body = (
        f"<p>Quick catch-up for <strong>Every Post</strong> subscribers: automated email notifications "
        f"for <strong>{html.escape(SECTION_TITLE)}</strong> are now wired up, so future posts will land "
        f"in your inbox automatically on the morning they publish. Here are the {len(posts)} {noun} "
        f"published since launch:</p>\n"
        f"<ul>\n" + "\n".join(items_html) + "\n</ul>\n"
        f"<hr>\n"
        f'<p style="font-size: 0.9em; color: #555;">'
        f'Browse all posts: <a href="{home_url}">{home_url}</a> &middot; '
        f'<a href="{feed_url}">RSS feed</a></p>\n'
    )
    return subject, preview, body


def format_monthly_digest_html(year_month: str, month_posts: list[Post]) -> tuple[str, str, str]:
    y, m = (int(x) for x in year_month.split("-"))
    month_label = dt.date(y, m, 1).strftime("%B %Y")
    noun = "post" if len(month_posts) == 1 else "posts"
    subject = f"[{SECTION_TITLE}] {month_label} Digest ({len(month_posts)} {noun})"
    preview = f"{len(month_posts)} new {noun} from {SECTION_TITLE} in {month_label}."
    items_html: list[str] = []
    for p in month_posts:
        items_html.append(
            f'<li><strong><a href="{html.escape(p.html_url)}">{html.escape(p.title)}</a></strong> '
            f"({html.escape(p.short_date)})<br>{html.escape(p.summary)}</li>"
        )
    home_url = f"{SITE_URL}/{SECTION_SLUG}/"
    feed_url = f"{SITE_URL}/{SECTION_SLUG}/feed.xml"
    body = (
        f"<p>Here is everything published on <strong>{html.escape(SECTION_TITLE)}: "
        f"{html.escape(SECTION_SUBTITLE)}</strong> in {html.escape(month_label)}:</p>\n"
        f"<ul>\n" + "\n".join(items_html) + "\n</ul>\n"
        f"<hr>\n"
        f'<p style="font-size: 0.9em; color: #555;">'
        f'Full archive: <a href="{home_url}">{home_url}</a> &middot; '
        f'<a href="{feed_url}">RSS feed</a></p>\n'
    )
    return subject, preview, body


def cmd_kit_send(args: argparse.Namespace) -> int:
    posts = load_posts()
    if not posts:
        print("No published posts found yet.", file=sys.stderr)
        return 1

    if args.digest:
        year_month = args.digest
        if not re.match(r"^\d{4}-\d{2}$", year_month):
            print("Error: --digest must be YYYY-MM (e.g. 2026-12).", file=sys.stderr)
            return 1
        y, m = (int(x) for x in year_month.split("-"))
        month_posts = [p for p in posts if p.date.year == y and p.date.month == m]
        if not month_posts:
            print(f"No published posts found for {year_month}.", file=sys.stderr)
            return 1
        subject, preview, html_body = format_monthly_digest_html(year_month, month_posts)
        tag_name = args.tag or KIT_MONTHLY_DIGEST_TAG
    elif args.posts:
        by_name = {p.filename: p for p in posts}
        selected: list[Post] = []
        for raw in args.posts:
            fname = Path(raw).name
            if fname not in by_name:
                print(f"Error: post '{raw}' not found in {POSTS_DIR}", file=sys.stderr)
                return 1
            selected.append(by_name[fname])
        selected.sort(key=lambda p: (p.date, p.slug))
        subject, preview, html_body = format_catchup_email_html(selected)
        tag_name = args.tag or KIT_EVERY_POST_TAG
    else:
        if args.post:
            fname = Path(args.post).name
            matches = [p for p in posts if p.filename == fname]
            if not matches:
                print(f"Error: post '{args.post}' not found in {POSTS_DIR}", file=sys.stderr)
                return 1
            post = matches[0]
        else:
            post = posts[-1]
        subject, preview, html_body = format_single_email_html(post)
        tag_name = args.tag or KIT_EVERY_POST_TAG

    if args.draft:
        send_at = None
    else:
        delay = max(1, int(args.delay_minutes))
        send_dt = dt.datetime.now(tz=dt.timezone.utc) + dt.timedelta(minutes=delay)
        send_at = send_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.dry_run:
        print(f"[DRY RUN] Kit Broadcast -> Tag: {tag_name!r}")
        print(f"  Subject: {subject}")
        print(f"  Preview: {preview}")
        print(f"  send_at: {send_at or 'DRAFT (not scheduled)'}")
        print("\n--- HTML Content ---\n" + html_body)
        return 0

    api_key = load_kit_api_key()
    if not api_key:
        print(
            "Error: KIT_API_KEY not found in environment or ~/.config/archive-secrets.env.",
            file=sys.stderr,
        )
        return 1

    try:
        if not args.force:
            existing = kit_existing_subjects(api_key)
            if subject.strip() in existing:
                print(f"Skipping Kit broadcast (already sent/scheduled): {subject}")
                return 0
        tag_id = kit_find_tag_id(api_key, tag_name)
        payload = {
            "subject": subject,
            "content": html_body,
            "preview_text": preview,
            "public": False,
            "send_at": send_at,
            "subscriber_filter": [
                {"all": [{"type": "tag", "ids": [tag_id]}], "any": None, "none": None}
            ],
        }
        status, resp = kit_api_request("POST", "broadcasts", api_key, payload)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    b = resp.get("broadcast", {})
    mode = "Saved DRAFT" if args.draft else f"Scheduled for {b.get('send_at', send_at)}"
    print(f"Kit Broadcast {mode} (HTTP {status}, id={b.get('id')}, tag={tag_name!r} [{tag_id}]): {subject}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build and manage Autonomous History Hacks."
    )
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("build", help="Rebuild README.md, post footers, and feed.xml (default)")
    sub.add_parser("check", help="Validate posts, links, images, and feed.xml without editing")

    p_new = sub.add_parser("new", help="Create a new draft bundle or published post skeleton")
    p_new.add_argument("title", help="Post title")
    p_new.add_argument("--date", help="Date in YYYY-MM-DD (default: today)")
    p_new.add_argument("--slug", help="Override URL slug")
    p_new.add_argument("--prefix", help="Optional ordering prefix for wip bundle (e.g., 01)")
    p_new.add_argument("--labels", help="Comma-separated labels (e.g., 'AI, Archives')")
    p_new.add_argument("--youtube", help="Optional 11-character YouTube video ID")
    p_new.add_argument("--draft", action="store_true", help="Create a bundle in drafts/wip/")
    p_new.add_argument("--wip-dir", default=str(DEFAULT_WIP_DIR), help="WIP drafts directory")
    p_new.add_argument("--force", action="store_true", help="Overwrite if file exists")

    p_ing = sub.add_parser(
        "ingest-screenshots",
        help="Archive ALL screenshots from an inbox folder into a draft bundle so none are reused",
    )
    p_ing.add_argument("inbox", help="Incoming screenshot folder")
    p_ing.add_argument("bundle", help="Target draft bundle directory")
    p_ing.add_argument("--select", nargs="*", help="Filenames to also copy into selected/")
    p_ing.add_argument("--copy", action="store_true", help="Copy instead of moving out of inbox")

    p_sel = sub.add_parser(
        "select-screenshot",
        help="Copy one or more archived screenshots into a bundle's selected/ folder",
    )
    p_sel.add_argument("bundle", help="Target draft bundle directory")
    p_sel.add_argument("filenames", nargs="+", help="Filenames inside screenshots-archive/")

    p_stage = sub.add_parser(
        "stage",
        help="Timestamp a completed WIP bundle and move it to drafts/staged/ (stays private)",
    )
    p_stage.add_argument("bundle", help="Path to WIP draft bundle directory")
    p_stage.add_argument("--date", help="Completion date YYYY-MM-DD (default: today)")
    p_stage.add_argument("--staged-dir", default=str(DEFAULT_STAGED_DIR), help="Staged directory")

    p_sched = sub.add_parser(
        "schedule",
        help="Stage and schedule a finished post for the next available day (publishes immediately if today is open)",
    )
    p_sched.add_argument("bundle", help="Path to WIP or staged draft bundle directory")
    p_sched.add_argument("--date", help="Override target publish date YYYY-MM-DD (default: next available date)")
    p_sched.add_argument("--today", help="Override today's date YYYY-MM-DD (for testing)")
    p_sched.add_argument("--staged-dir", default=str(DEFAULT_STAGED_DIR), help="Staged archive directory")

    p_queue = sub.add_parser(
        "queue",
        help="Show today's publishing status, all scheduled posts, and the next available date",
    )
    p_queue.add_argument("--today", help="Override today's date YYYY-MM-DD (for testing)")

    p_due = sub.add_parser(
        "publish-due",
        help="Publish any posts in _scheduled/ whose date is today or earlier (used by daily GitHub Action)",
    )
    p_due.add_argument("--today", help="Override today's date YYYY-MM-DD (for testing)")
    p_due.add_argument(
        "--write-published-list",
        help="Optional file path to write newly published post filenames (one per line)",
    )

    p_prev = sub.add_parser(
        "preview",
        help="Preview published + staged (and optionally wip) posts locally in a browser",
    )
    p_prev.add_argument("--port", type=int, default=4000, help="Local HTTP port (default: 4000)")
    p_prev.add_argument("--include-wip", action="store_true", help="Also include drafts/wip/")
    p_prev.add_argument("--staged-dir", default=str(DEFAULT_STAGED_DIR))
    p_prev.add_argument("--wip-dir", default=str(DEFAULT_WIP_DIR))
    p_prev.add_argument("--once-dir", help="Render static HTML preview into a folder and exit")

    p_pub = sub.add_parser(
        "publish",
        help="Publish a draft bundle or .md file into posts/, rebuild, and print email copy",
    )
    p_pub.add_argument("draft", help="Path to draft bundle directory or Markdown file")
    p_pub.add_argument("--date", help="Override publication date (YYYY-MM-DD)")

    p_batch = sub.add_parser(
        "publish-batch",
        help="Publish all timestamped bundles in drafts/staged/ in chronological order",
    )
    p_batch.add_argument(
        "staged_dir",
        nargs="?",
        default=str(DEFAULT_STAGED_DIR),
        help=f"Staged bundles directory (default: {DEFAULT_STAGED_DIR})",
    )

    p_email = sub.add_parser("email", help="Generate per-post email broadcast copy")
    p_email.add_argument("post", nargs="?", help="Post filename (default: newest post)")
    p_email.add_argument("--out", help="Optional directory to write email markdown file")

    p_dig = sub.add_parser("digest", help="Generate monthly digest email copy")
    p_dig.add_argument("month", nargs="?", help="Month in YYYY-MM (default: current month)")
    p_dig.add_argument("--out", help="Optional directory to write digest markdown file")

    p_kit = sub.add_parser(
        "kit-send",
        help="Create or schedule a Kit v4 email broadcast filtered by subscriber tag",
    )
    p_kit.add_argument("--post", help="Single post filename to announce (default: newest post)")
    p_kit.add_argument("--posts", nargs="+", help="Multiple post filenames for a single catch-up broadcast")
    p_kit.add_argument("--digest", help="Send monthly digest for YYYY-MM (defaults to Monthly Digest tag)")
    p_kit.add_argument("--tag", help="Override Kit tag name (default: 'Every Post' or 'Monthly Digest')")
    p_kit.add_argument("--delay-minutes", type=int, default=5, help="Minutes from now to schedule send (default: 5)")
    p_kit.add_argument("--draft", action="store_true", help="Save as a Kit draft without scheduling")
    p_kit.add_argument("--dry-run", action="store_true", help="Print payload without calling Kit API")
    p_kit.add_argument("--force", action="store_true", help="Send even if a broadcast with the same subject exists")

    args = parser.parse_args(argv)
    cmd = args.cmd or "build"
    handlers = {
        "build": cmd_build,
        "check": cmd_check,
        "new": cmd_new,
        "ingest-screenshots": cmd_ingest_screenshots,
        "select-screenshot": cmd_select_screenshot,
        "stage": cmd_stage,
        "schedule": cmd_schedule,
        "queue": cmd_queue,
        "publish-due": cmd_publish_due,
        "preview": cmd_preview,
        "publish": cmd_publish,
        "publish-batch": cmd_publish_batch,
        "email": cmd_email,
        "digest": cmd_digest,
        "kit-send": cmd_kit_send,
    }
    return handlers[cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
