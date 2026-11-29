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

You add to the digital garden by creating a new markdown file. File names should be kebab case (lower-case-with-dashes-between-them-like-this) in .md format. All files in the base folder  You can use any plaintext editor, but you can also use specialized tools like [Obsidian notes](https://obsidian.md). 

Our index auto generates when it deploys, so if you try to update index.md directly the changes will be overwritten by our build script. 

Our template for posts can be found in the templates/post.md file. 

## Wiklinks

We use wikilinks for internal links, if you want to reference another file you will use `[[path to file without the trailing .md]]`. Tools like Obsidian have helpers to make internal links easy. 

Request access to the website [here](https://github.com/LA-Solarpunk/la-solarpunk.github.io) to make changes. [Here is a tutorial on how to do that](https://github.nih.gov/start/access/repo).
