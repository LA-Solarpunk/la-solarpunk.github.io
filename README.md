# lasolarpunk.com

The LA Solar Punk website and handbook, built with
[Sonne](https://github.com/MarkCarsonDev/Sonne). Every push to `main` builds
the site and publishes it to GitHub Pages.

## Writing

Everything visitors read is in `content/`, which you can open as an
[Obsidian](https://obsidian.md) vault. See
[How to Write a Blog Post](content/how-to-write-a-post.md) for the details.

- `content/posts/` holds dated posts, named `YYYY-MM-DD-title.md`, with their images beside them.
- `content/handbook/` holds the group handbook.
- Every other `.md` file in `content/` is a page.
- Link between notes with `[[file-name]]` or `[[file-name|link text]]`, and
  embed images with `![[photo.jpg|description of the photo]]`.
- `post-template.md` is a starting point for new files.

## Previewing

```bash
pip install git+https://github.com/MarkCarsonDev/Sonne.git
sonne serve        # builds, then serves http://localhost:8000
```

## Layout

| Path | What it is |
|------|------------|
| `sonne.yaml` | Site settings: title, navigation, blog, images |
| `content/` | Pages and posts (Markdown) |
| `templates/` | Page layouts (Jinja2): `base.html` wraps every page |
| `static/` | Copied as-is: `css/styles.css`, `CNAME`, `.nojekyll` |
| `scripts/garden.py` | Builds the home page feed and redirects old `/#note` links |
| `output/` | The built site (not committed) |
