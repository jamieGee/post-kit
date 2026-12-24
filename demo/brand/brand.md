---
name: Grounds for Concern
owner: Robin Mugford
initials: RM
handle: @groundsforconcern.example
hashtag: #groundsforconcern
link: groundsforconcern.example
author-line: 14 years of enquiries. Mostly before 9am.
disclaimer: General information, not personal advice.<br>Findings may change after a second cup.
logo: assets/logo-white.png
wordmark: assets/wordmark.svg
avatar: assets/avatar.jpg
fonts: assets/fonts.css
theme: theme.css
luts: assets/luts
grades: grades.md
grade: a-clean
grounds: folder=assets/grounds/folder.png, ring=assets/grounds/ring.png
outro: assets/outro.png
retired: currently in beta
---

# Grounds for Concern
**This is a made-up demo brand.** Robin Mugford, the department and the Case File app don't exist.

The settings above are read by `kit/build.py`. Paths are relative to this folder. Everything below is for Claude.

Grounds for Concern investigates bad coffee as if each cup were a formal case. Robin is the Senior
Investigator. There is no junior. Posts go to Instagram (main), TikTok, Facebook and YouTube Shorts.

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
- Never mock what anyone drinks. Instant included. The department investigates coffee, not people.
- No health claims about caffeine or coffee.
- No naming or shaming real cafés, roasters or products.
- Posts are numbered from 001.

## Publishing
- **Reels:** edit on a phone. Crop to 9:16, cut to about 20 seconds, apply the LUT for the chosen grade, add
  the overlays from `final/` using `timeline.txt` (leave out the PROOF frame), hold the outro for 2 seconds,
  paste `caption.txt`.
- **YouTube Shorts:** upload the same video with the title and description from `youtube.txt`.
- **Slides:** upload the numbered images from `final/`.
- **Facebook:** swap "link in bio" for the link above and drop most hashtags.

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
