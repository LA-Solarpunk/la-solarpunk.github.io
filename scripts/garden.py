"""The home page feed and the redirects for links to the old site.

Sonne runs every scripts/*.py on each build, after it has read all pages
and posts. This one publishes two variables for templates:

- data.garden: every page and post, newest first, for the home page's
  Feed.
  Pages with `hidden: true` in their front matter, and the home page
  itself, are left out.
- data.old_links: old-site address -> new URL. The old site showed every
  note at /#<file-name> (e.g. /#governance); the home page sends those
  links to the note's new page.
"""

from datetime import date, datetime
from pathlib import Path

from sonne.script_api import get_variable, sonne_var


def _day(value):
    """YYYY-MM-DD for a front-matter date (date, datetime or string), else ''."""
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")
    return str(value or "")[:10]


def _note_name(source_path):
    """The name the old site used for a note: its file name, or its folder's
    name for an index.md (a post kept in its own folder with its photos)."""
    path = Path(source_path)
    return path.parent.name if path.stem == "index" else path.stem


entries = []
old_links = {}

for page in get_variable("all_pages", []):
    if page["url"] == "/":
        continue
    old_links[_note_name(page["source_path"])] = page["url"]
    if page.get("hidden"):
        continue
    entries.append(
        {
            "title": page["title"],
            "url": page["url"],
            "date": _day(page.get("date")),
            "description": page.get("description", ""),
            # The page's top-level folder under content/ ("handbook"), or ""
            # at the top level, for templates that group entries.
            "section": page.get("section", ""),
        }
    )

for post in get_variable("all_blog_posts", []):
    old_links[_note_name(post["source_path"])] = post["full_url"]
    entries.append(
        {
            "title": post["title"],
            "url": post["full_url"],
            "date": post["date_str"],
            "description": post.get("description") or post.get("excerpt", ""),
            "section": "posts",
        }
    )

# The handbook was README.md on the old site.
for page in get_variable("all_pages", []):
    if Path(page["source_path"]).parent.name == "handbook" and Path(page["source_path"]).stem == "index":
        old_links["README"] = page["url"]

# Newest first; undated entries last, by title.
entries.sort(key=lambda e: e["title"].lower())
entries.sort(key=lambda e: e["date"] or "", reverse=True)

sonne_var("garden", entries)
sonne_var("old_links", old_links)
