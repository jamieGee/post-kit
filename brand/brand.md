---
name:
owner:
initials:
handle:
hashtag:
link:
author-line:
disclaimer:
logo: assets/logo-white.png
wordmark: assets/wordmark.svg
avatar: assets/avatar.jpg
fonts: assets/fonts.css
theme: theme.css
luts: assets/luts
grades: grades.md
grade: a-clean
grounds:
outro:
retired:
---

# Brand
The settings above are read by `kit/build.py`. Paths are relative to this folder. Everything below is for Claude.

[not set yet: what the brand is, who speaks for it, and where it posts]

| Setting | What it does |
|---|---|
| `name`, `owner`, `initials` | Brand name; who reviews and approves posts; initials shown if the avatar is missing |
| `handle`, `hashtag`, `link` | Slide footer handle; the hashtag every post carries; the link for platforms that allow one |
| `author-line` | Under the owner's name on slide covers |
| `disclaimer` | Small print on the closing slide. `<br>` breaks the line |
| `logo`, `wordmark`, `avatar` | Reel corner logo (white PNG); wordmark on slides (single-colour SVG); round photo on covers |
| `fonts`, `theme` | `@font-face` rules; colours, font and sizes. See `kit/README.md` for the variables |
| `luts`, `grades`, `grade` | Folder of `.cube` colour grades; the settings `kit/grade.py` makes them from; the one used by default |
| `grounds` | Named background images for slides, as `name=path`, comma separated. `dark` and `accent` are always there |
| `outro` | Clip or still that ends every reel |
| `retired` | Wording the build refuses in a post. Separate several with `\|` |

## Rules for this brand
On top of the toolkit's rules in `CLAUDE.md`.
- [not set yet: anything that must never be said or shown]
- Posts are numbered from 001.

## Publishing
[not set yet: the steps for each platform and video editor. Use `timeline.txt`, `caption.txt` and `youtube.txt` from `final/`]

## What's in this folder
| File | Holds |
|---|---|
| `tone.md`, `tone-samples.md` | How the posts sound |
| `visual.md`, `theme.css`, `grades.md`, `assets/` | How they look |
| `facts.md` | The only source for personal facts about the owner |
| `product.md` | The product, its line for captions, and its rules |
| `audience.md` | Who the posts are for |
| `series.md`, `ideas.md` | What to make |
| `claims.md` | Factual claims with sources |
| `hashtags.md` | Hashtag rules and counts |
| `learnings.md` | What has worked |
