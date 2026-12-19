---
title: How to Write a Blog Post
description: A quick guide to adding new posts to this site.
hidden: true
created: 2026-11-29T10:05
updated: 2026-11-29T14:05
author: LNSY
date: 2026-11-29
---
LA Solarpunk is a [digital garden](https://maggieappleton.com/garden-history) that utilizes [markdown with YAML front matter](https://www.markdownlang.com/advanced/frontmatter.html) to create articles. We use wikilink style for internal links. We use [git](https://git-scm.com/docs/gittutorial) for version management.  

## Creating New Files

You add to the digital garden by creating a new markdown file. File names should be kebab case (lower-case-with-dashes-between-them-like-this) in .md format. Everything on the site lives in the `content` folder, and you can open that folder as a vault in [Obsidian notes](https://obsidian.md), or use any plaintext editor.

- **Posts** (dated articles, like a write-up of an event) go in `content/posts/`. Give each post its own folder, named with the date first, and call the post `index.md`. Its photos go in the same folder:

  ```
  content/posts/2026-06-21-westwood-greenway/
    index.md
    charles_teaching.jpg
    cherries.jpg
  ```

  Posts appear on the home page, on the Posts page and in the RSS feed.
- **Pages** go anywhere else in `content/`. Handbook pages go in `content/handbook/`. A page's address follows its file: `content/handbook/governance.md` is `/handbook/governance/`. Moving or renaming a file moves the page, so fix any `[[links]]` to it.

Start from the template in `post-template.md` at the top of the repository. Every file needs a `title`, and a `date` and `description` if it should show up nicely in the home page feed. Add `hidden: true` to keep a page out of the feed.

The home page, the Posts page and the tag, category and date pages build themselves from the files whenever the site is built, so there is nothing else to update.

## Post settings

The front matter at the top of a post (between the `---` lines) can also have:

- `tags: [native plants, volunteering]`: topics. Each tag gets a page listing its posts, and posts that share tags are suggested under each other.
- `categories: [field notes]`: the kind of post. Keep these few and broad; current ones are listed on the [categories page](/posts/categories/).
- `cover_img: photo.jpg` and `cover_alt: what the photo shows`: the photo shown beside the post on the home page.
- `draft: true`: keeps the post off the site until you remove it. A post in `content/posts/_drafts/` is left out too.

Posts are listed by year and month at addresses like `/posts/2026/`, made from each post's `date`.

## Wikilinks

We use wikilinks for internal links: to reference another file, write `[[file name without the trailing .md]]`, or `[[file name|the text to show]]`. You can also link to a heading with `[[file name#Heading]]`. Tools like Obsidian have helpers to make internal links easy.

## Images

Put images in the post's folder and embed them with `![[photo.jpg|a description of the photo]]`. The text after the `|` is the image's alt text, read aloud to people using screen readers, so describe what the photo shows. It also appears as the caption.

The site prints photos dithered in its two colours, which makes them a fraction of the size, with a button to see the original. Upload photos as they are; the build does the rest.

## Meetings

The meeting dates on the site come from [CRASH Space's calendar](https://blog.crashspace.org/events/): any event with "Solarpunk" in its title shows up. To add, move or cancel a meeting, change it there. The site rebuilds every night, so the dates stay current. The sentence about when we meet is `status` in `sonne.yaml`.

## Previewing your changes

The site is built with [Sonne](https://github.com/MarkCarsonDev/Sonne). To preview it on your computer, install Sonne and run `sonne serve` in the repository folder, then open http://localhost:8000. Every push to `main` builds and publishes the site automatically.

Request access to the website [here](https://github.com/LA-Solarpunk/la-solarpunk.github.io) to make changes. [Here is a tutorial on how to do that](https://github.nih.gov/start/access/repo).
