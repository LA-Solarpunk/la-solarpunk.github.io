# lasolarpunk.com

The LA Solarpunk website and handbook, built with
[Sonne](https://github.com/MarkCarsonDev/Sonne). Every push to `main` builds
the site and publishes it to GitHub Pages.

## Writing

Everything visitors read is in `content/`, which you can open as an
[Obsidian](https://obsidian.md) vault. See
[How to Write a Blog Post](content/how-to-write-a-post.md) for the details.

- `content/posts/` holds dated posts, each in its own folder (`2026-06-21-westwood-greenway/index.md`) with its photos.
- `content/handbook/` holds the group handbook.
- Every other `.md` file in `content/` is a page.
- Link between notes with `[[file-name]]` or `[[file-name|link text]]`, and
  embed images with `![[photo.jpg|description of the photo]]`.
- `post-template.md` is a starting point for new files.

## Previewing

The site is built with one fixed version of Sonne, the commit named in
`.github/workflows/deploy.yml`. Preview with the same one:

```bash
pip install git+https://github.com/MarkCarsonDev/Sonne.git@7ed4125aa9edc83c56b1de324588581358ecbf9a
pip install -r requirements.txt   # for the meeting dates
sonne serve        # builds, then serves http://localhost:8000
```

## Layout

| Path | What it is |
|------|------------|
| `sonne.yaml` | Site settings: title, navigation, blog, images |
| `content/` | Pages and posts (Markdown) |
| `templates/` | Page layouts (Jinja2): `base.html` wraps every page; `macros.html` holds the pieces post lists share |
| `static/` | Copied as-is: `css/styles.css`, `js/scheme.js` (the light/dark switch), `CNAME`, `.nojekyll` |
| `data/meetings.yaml` | Where our meetings come from: CRASH Space's calendar |
| `scripts/garden.py` | Builds the home page feed and redirects old `/#note` links |
| `scripts/meetings.py` | Reads the next meetings from that calendar |
| `requirements.txt` | Python packages the scripts need |
| `.github/workflows/deploy.yml` | Builds and publishes on every push to `main`, and every night |
| `output/` | The built site (not committed) |
