---
layout: post-no-feature
title: How to Write a Blog Post
description: A quick guide to adding new posts to this site.
category: articles
hidden: true
created: 2026-11-29T10:05
updated: 2026-11-29T14:05
author: LNSY
date: 2026-11-29
---
LA Solar Punk is a [digital garden](https://maggieappleton.com/garden-history) that utilizes [markdown with YAML front matter](https://www.markdownlang.com/advanced/frontmatter.html) to create articles. We use wikilink style for internal links. We use [git](https://git-scm.com/docs/gittutorial) for version management.  

## Creating New Files

You add to the digital garden by creating a new markdown file. File names should be kebab case (lower-case-with-dashes-between-them-like-this) in .md format. Everything on the site lives in the `content` folder, and you can open that folder as a vault in [Obsidian notes](https://obsidian.md), or use any plaintext editor.

- **Posts** (dated articles, like a write-up of an event) go in `content/posts/`, named with the date first: `2026-06-21-westwood-greenway.md`. They appear on the home page, on the Posts page and in the RSS feed.
- **Pages** go anywhere else in `content/`. Handbook pages go in `content/handbook/`.

Start from the template in `post-template.md` at the top of the repository. Every file needs a `title`, and a `date` and `description` if it should show up nicely in the home page feed. Add `hidden: true` to keep a page out of the feed.

The home page feed builds itself from the files whenever the site is built, so there is nothing else to update.

## Wikilinks

We use wikilinks for internal links: to reference another file, write `[[file name without the trailing .md]]`, or `[[file name|the text to show]]`. You can also link to a heading with `[[file name#Heading]]`. Tools like Obsidian have helpers to make internal links easy.

## Images

Put images in the same folder as the post and embed them with `![[photo.jpg|a description of the photo]]`. The text after the `|` is the image's alt text, read aloud to people using screen readers, so describe what the photo shows.

## Previewing your changes

The site is built with [Sonne](https://github.com/MarkCarsonDev/Sonne). To preview it on your computer, install Sonne and run `sonne serve` in the repository folder, then open http://localhost:8000. Every push to `main` builds and publishes the site automatically.

Request access to the website [here](https://github.com/LA-Solarpunk/la-solarpunk.github.io) to make changes. [Here is a tutorial on how to do that](https://github.nih.gov/start/access/repo).
