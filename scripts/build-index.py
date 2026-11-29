#!/usr/bin/env python3
"""Generate index.md and rss.xml for this repository.

index.md is fully generated -- there are no marker comments wrapping
the entries, so the file the renderer in index.html displays is simply
the contents of introduction.md followed by a series of headings and
paragraphs:

    ## [[2026-06-21-westwood-greenway|Visiting the Westwood Greenway]]

    ### 2026-06-21

    Volunteering at the greenway

Do not edit index.md by hand; edit the Markdown posts themselves and
rerun this script (the GitHub Actions workflow does so on every push).

Each entry starts with a level-two Markdown heading containing a
wikilink, ``[[path-without-.md|Title]]``, using the file's front-matter
`title:` when present, then its first `# Heading`, then a humanised
version of the file name. The file's front-matter `date:` (falling
back to its `YYYY-MM-DD-` file-name prefix) is shown underneath as a
level-three heading, and a front-matter `description:` follows as its
own paragraph. Entries are sorted newest first by that date; undated
files follow, in title order.

introduction.md is prepended to the page (including its front matter)
and is deliberately not listed as an entry alongside the other posts.

rss.xml is also generated at the repository root and includes the most
recently updated Markdown files.

Usage:
    python3 scripts/build-index.py              # regenerate index.md and rss.xml
    python3 scripts/build-index.py --site-dir _site
        # regenerate index.md and rss.xml and assemble a deployable
        # copy of the site (index.html, index.md, rss.xml, every
        # Markdown file, and any other static assets) under _site/

The generated index.md itself, build output, VCS/CI metadata, hidden
directories, and the templates/ folder are never indexed. Standard
library only.

Image/media embeds must use wikilink embed style, ``![[file.jpg|alt]]``
(the form the renderer in index.html understands, for images, video,
audio, and page embeds alike). Standard Markdown images
``![alt](file.jpg)`` and raw ``<img>`` tags fail the build, as do
embeds pointing at local files that do not exist.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
INDEX_FILE = ROOT / "index.md"
INTRODUCTION_FILE = ROOT / "introduction.md"
RSS_FILE = ROOT / "rss.xml"
CNAME_FILE = ROOT / "CNAME"
RSS_LIMIT = 20

# Directories that are never scanned for Markdown and never copied to
# the deployable site. Anything hidden (``.git``, ``.github``, ...) is
# skipped as well, as are ``node_modules``, build output, and templates.
SKIP_DIRS = {"_site", "dist", "node_modules", "vendor", "__pycache__",
             "scripts", "templates"}

DATE_PREFIX = re.compile(r"^(\d{4}-\d{2}-\d{2})-(.+)$")
DATE_VALUE = re.compile(r"^(\d{4}-\d{2}-\d{2})")

# Media extensions the renderer's ![[...]] embed handler recognises.
MEDIA_EXTS = {
    "png", "jpg", "jpeg", "gif", "svg", "webp", "bmp", "avif", "ico",
    "mp4", "webm", "ogg", "ogv", "mov", "m4v", "avi",
    "mp3", "wav", "oga", "m4a", "aac", "flac",
}
STANDARD_IMAGE = re.compile(r"!\[[^\]\n]*\]\([^)\n]+\)")
HTML_IMAGE = re.compile(r"<img\b", re.IGNORECASE)
WIKILINK_EMBED = re.compile(r"!\[\[([^\]\n]+)\]\]")


def is_skipped(path: Path) -> bool:
    """True if any part of path (relative to ROOT) is a skipped dir."""
    rel = path.relative_to(ROOT)
    return any(
        part in SKIP_DIRS or part.startswith(".") or part.startswith("_")
        for part in rel.parts[:-1]
    )


def find_markdown_files() -> list[Path]:
    """Every Markdown file listed in the index.

    The generated index and introduction.md are excluded: the former
    cannot list itself, and the latter is rendered at the top of the
    page rather than as an entry.
    """
    excluded = {INDEX_FILE.resolve(), INTRODUCTION_FILE.resolve()}
    found = []
    for path in sorted(ROOT.rglob("*.md")):
        if path.resolve() in excluded:
            continue
        if is_skipped(path):
            continue
        found.append(path)
    return found


def front_matter(text: str) -> dict[str, str]:
    """Simple `key: value` pairs from a YAML front-matter block.

    Standard library only: handles quoted scalars and `>`/`|` blocks,
    and ignores comments and nested data (which the index does not use).
    """
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}

    fields: dict[str, str] = {}
    lines = text[3:end].splitlines()
    i = 0
    while i < len(lines):
        match = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*$", lines[i])
        i += 1
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if value in {">", "|", ">-", "|-", ">+", "|+"}:
            folded = value.startswith(">")
            block = []
            while i < len(lines) and (
                not lines[i].strip() or lines[i][0] in " \t"
            ):
                block.append(lines[i].strip())
                i += 1
            value = (" " if folded else "\n").join(block).strip()
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            quote = value[0]
            value = value[1:-1]
            if quote == '"':
                value = re.sub(r'\\(["\\])', r"\1", value)
        fields[key] = value
    return fields


def title_for(path: Path) -> str:
    """Best display title: front matter, first heading, or file name."""
    text = path.read_text(encoding="utf-8", errors="replace")

    title = front_matter(text).get("title", "")
    if title:
        return " ".join(title.split())

    for line in text.splitlines():
        match = re.match(r"^#\s+(.+?)\s*#*\s*$", line)
        if match:
            return match.group(1).strip()

    stem = path.stem
    date = DATE_PREFIX.match(stem)
    if date:
        stem = date.group(2)
    return stem.replace("-", " ").replace("_", " ").title()


def description_for(path: Path) -> str:
    """Front-matter description, collapsed to one index line."""
    text = path.read_text(encoding="utf-8", errors="replace")
    return " ".join(front_matter(text).get("description", "").split())


def date_for(path: Path) -> str:
    """Effective date: front-matter `date:`, else filename prefix."""
    text = path.read_text(encoding="utf-8", errors="replace")
    match = DATE_VALUE.match(front_matter(text).get("date", ""))
    if match:
        return match.group(1)
    match = DATE_PREFIX.match(path.stem)
    return match.group(1) if match else ""


def updated_for(path: Path) -> str:
    """Effective update time: front-matter `updated:`, else `date:`."""
    text = path.read_text(encoding="utf-8", errors="replace")
    fm = front_matter(text)
    for key in ("updated", "date"):
        value = fm.get(key, "").strip()
        if value:
            return value
    match = DATE_PREFIX.match(path.stem)
    return match.group(1) if match else ""


def sort_key(path: Path) -> tuple[str, str, str]:
    """By effective date, then title, then path."""
    return (date_for(path), title_for(path).lower(),
            path.relative_to(ROOT).as_posix())


def rss_updated_key(path: Path) -> tuple[float, str, str]:
    """By effective update time, then title, then path."""
    return (updated_timestamp(path), title_for(path).lower(),
            path.relative_to(ROOT).as_posix())


def parse_datetime(value: str) -> datetime | None:
    """Parse common front-matter date/time formats into UTC."""
    value = value.strip()
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M",
                "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            dt = datetime.strptime(normalized, fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def updated_timestamp(path: Path) -> float:
    dt = parse_datetime(updated_for(path))
    if dt is not None:
        return dt.timestamp()
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def site_base_url() -> str:
    """Canonical site URL from CNAME, or a root-relative fallback."""
    if not CNAME_FILE.is_file():
        return ""
    host = CNAME_FILE.read_text(encoding="utf-8", errors="replace").strip()
    host = host.splitlines()[0].strip() if host else ""
    if not host:
        return ""
    if host.startswith("http://") or host.startswith("https://"):
        return host.rstrip("/")
    return f"https://{host.rstrip('/')}"


def item_link(path: Path, base_url: str) -> str:
    rel = path.relative_to(ROOT).as_posix()
    target = rel[:-3] if rel.lower().endswith(".md") else rel
    fragment = quote(target, safe="/")
    if base_url:
        return f"{base_url}/index.html#{fragment}"
    return f"index.html#{fragment}"


def render_entries(files: list[Path]) -> str:
    ordered = sorted(files, key=sort_key, reverse=False)
    # Newest first: sort dated entries descending, undated last.
    dated = [p for p in ordered if date_for(p)]
    undated = [p for p in ordered if not date_for(p)]
    dated.sort(key=date_for, reverse=True)
    entries = []
    for path in dated + undated:
        rel = path.relative_to(ROOT).as_posix()
        # Wikilink target: the path without its .md extension; the
        # renderer (index.html) appends .md and loads it in-page.
        target = rel[:-3] if rel.lower().endswith(".md") else rel
        # A title containing | or ] would break the wikilink syntax.
        title = title_for(path).replace("|", "/").replace("]", "")
        blocks = [f"## [[{target}|{title}]]"]
        date = date_for(path)
        if date:
            blocks.append(f"### {date}")
        description = description_for(path)
        if description:
            blocks.append(description)
        entries.append("\n\n".join(blocks))
    return "\n\n".join(entries) if entries else "_No posts yet._"


def introduction_text() -> str:
    """The introduction to place above the generated entries."""
    if not INTRODUCTION_FILE.is_file():
        return ""
    return INTRODUCTION_FILE.read_text(
        encoding="utf-8", errors="replace"
    ).strip()


def render_rss(files: list[Path]) -> str:
    """Render an RSS 2.0 feed for the most recently updated files."""
    base_url = site_base_url()
    ordered = sorted(files, key=rss_updated_key, reverse=True)
    items = []
    for path in ordered[:RSS_LIMIT]:
        title = title_for(path)
        link = item_link(path, base_url)
        description = description_for(path)
        pub_dt = parse_datetime(updated_for(path))
        pub_date = format_datetime(pub_dt) if pub_dt else ""
        item = [
            "    <item>",
            f"      <title>{escape(title)}</title>",
            f"      <link>{escape(link)}</link>",
            f"      <guid isPermaLink=\"false\">{escape(path.relative_to(ROOT).as_posix())}</guid>",
        ]
        if pub_date:
            item.append(f"      <pubDate>{escape(pub_date)}</pubDate>")
        if description:
            item.append(f"      <description>{escape(description)}</description>")
        item.append("    </item>")
        items.append("\n".join(item))

    channel_link = f"{base_url}/" if base_url else "index.html"
    self_link = f"{base_url}/rss.xml" if base_url else "rss.xml"
    now = format_datetime(datetime.now(timezone.utc))
    channel = [
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>",
        "<rss version=\"2.0\" xmlns:atom=\"http://www.w3.org/2005/Atom\">",
        "  <channel>",
        "    <title>LA Solar Punk</title>",
        f"    <link>{escape(channel_link)}</link>",
        "    <description>Recent updates from LA Solar Punk.</description>",
        f"    <lastBuildDate>{escape(now)}</lastBuildDate>",
        f"    <atom:link href=\"{escape(self_link)}\" rel=\"self\" type=\"application/rss+xml\" />",
    ]
    channel.extend(items)
    channel.extend(["  </channel>", "</rss>", ""])
    return "\n".join(channel)


def check_image_links(files: list[Path]) -> list[str]:
    """Problems with image/media links, in wikilink-embed terms.

    Returns a list of human-readable errors: standard Markdown images
    or <img> tags (which must be ![[file|alt]] instead), and ![[...]]
    embeds whose local media file does not exist. Code examples are
    ignored, so documenting the old syntax in backticks is fine.
    """
    errors = []
    to_check = list(files)
    # The introduction is not in `files`, but its embeds end up in the
    # generated index, so validate it here too.
    for path in (INTRODUCTION_FILE, INDEX_FILE):
        if path.is_file() and path not in to_check:
            to_check.append(path)
    for path in to_check:
        text = path.read_text(encoding="utf-8", errors="replace")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`\n]*`", "", text)
        rel = path.relative_to(ROOT).as_posix()
        for match in STANDARD_IMAGE.finditer(text):
            errors.append(
                f"{rel}: standard image link {match.group(0)!r} — "
                "use wikilink embed style, e.g. ![[file.jpg|alt text]]"
            )
        if HTML_IMAGE.search(text):
            errors.append(f"{rel}: <img> tag — use ![[file.jpg|alt text]] instead")
        for match in WIKILINK_EMBED.finditer(text):
            target = match.group(1).split("|", 1)[0].strip()
            ext = target.rsplit(".", 1)[-1].lower() if "." in target else ""
            if ext not in MEDIA_EXTS or "://" in target:
                continue  # page wikilink, remote URL, or extensionless
            if not ((ROOT / target).exists() or (path.parent / target).exists()):
                errors.append(f"{rel}: embed target does not exist: {target!r}")
    return errors


def write_index(files: list[Path]) -> None:
    """Write index.md as the introduction followed by generated entries.

    No marker comments: index.md is generated in full on every run,
    so old marker-wrapped files are replaced by the plain content.
    """
    parts = [part for part in (introduction_text(), render_entries(files)) if part]
    text = "\n\n".join(parts) + "\n"
    INDEX_FILE.write_text(text, encoding="utf-8")


def write_rss(files: list[Path]) -> None:
    """Write rss.xml for the most recently updated files."""
    RSS_FILE.write_text(render_rss(files), encoding="utf-8")


def build_site(files: list[Path], site_dir: Path) -> None:
    """Assemble a deployable copy of the site under site_dir."""
    if site_dir.exists():
        shutil.rmtree(site_dir)
    site_dir.mkdir(parents=True)

    include = list(files)
    # introduction.md is not an index entry, but keep the source files
    # deployable alongside the other Markdown documents and feed.
    for path in (INDEX_FILE, INTRODUCTION_FILE, RSS_FILE):
        if path.is_file() and path not in include:
            include.append(path)
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() == ".md":
            continue
        # .nojekyll is the one dotfile that must ship: it stops GitHub
        # Pages' Jekyll build from converting .md files with front
        # matter into .html (which deletes the .md the renderer
        # fetches). All other dotfiles stay excluded.
        if path.name != ".nojekyll" and (
            path.name.startswith(".") or is_skipped(path)
        ):
            continue
        include.append(path)

    for path in include:
        dest = site_dir / path.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--site-dir",
        type=Path,
        default=None,
        help="also assemble a deployable copy of the site in this directory",
    )
    args = parser.parse_args(argv)

    files = find_markdown_files()
    errors = check_image_links(files)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1
    write_index(files)
    write_rss(files)
    print(f"index.md: listed {len(files)} Markdown file(s)")
    print(f"rss.xml: listed {min(len(files), RSS_LIMIT)} most recently updated file(s)")
    for path in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):
        print(f"  - {path.relative_to(ROOT).as_posix()}")

    if args.site_dir:
        site_dir = args.site_dir if args.site_dir.is_absolute() else ROOT / args.site_dir
        build_site(files, site_dir)
        print(f"site: assembled in {site_dir.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
