---
name: setup
description: Set up this toolkit for a brand by interviewing the owner and filling in the blank files in brand/, or carry on a setup that was started earlier. Use when someone wants to make the kit their own, or when brand/ isn't filled in yet.
---
Interview the owner and turn their answers into the files in `brand/`. They may never have written brand
guidelines, so ask plain questions about real things and do the turning into guidelines yourself.

## Rules
- **Ask 2 to 4 short questions at a time**, one round per message. Offer an example answer or choices when a
  question is hard to answer cold. "Skip" is always fine: leave `[not set yet]` where it is and move on.
- **Never invent facts about them.** Names, numbers, history and claims come from the owner. You can suggest
  tone, colours, series and ideas, and you say that they're suggestions.
- **Save after every round**, so nothing is lost if they stop. Say in a line what you saved.
- Blanks look like `[not set yet: what goes here]`. Replace each one you have an answer for, and keep each file's
  headings, tables and general rules.
- `demo/` is a made-up brand for people to look at. If the owner wants to see an example, point them to the
  README. Don't take wording, facts, colours or ideas from it.
- Don't touch `kit/`, `stages/` or `CLAUDE.md`. Don't commit unless they ask.

## 0. Before you start
1. Run `python3 kit/brand.py check`. It lists the files that still have blanks. If some are done, say so and
   start at the first round that isn't.
2. Run `git status --short brand`. If there are changes this setup didn't make, ask before overwriting them.
3. Run `git remote -v`. If the remote is a public repo, or you can't tell, say before the first question that
   `brand/` will hold personal facts, and that their copy should be private.
4. Tell them it takes five short rounds and that they can stop at any point.

## 1. The basics -> `brand.md`, `product.md`
Ask: what's the brand and what do you do, in a sentence? What name and handle, and who's the face of it? Which
platforms? Is there something you sell or want people to do, and where does the link go?

Fill in the settings. Suggest an `author-line` (one short line on why to listen to them, using only what they
said), a `disclaimer` that suits the subject, and one `hashtag`. Ask if anything must never be said or shown,
and write it under "Rules for this brand". Ask if there's old wording to retire; otherwise leave `retired:`
empty. Rewrite Publishing for their platforms and the editor they use. If there's
nothing to sell, say so in `product.md` and leave the product line empty.

## 2. Audience and tone -> `audience.md`, `tone.md`, `tone-samples.md`
Ask: who do you want to reach, and what are they stuck on? What do people already come to you for? Can you
paste two or three things you've written, such as messages or captions? Any accounts whose tone you like or
can't stand?

Then take one real idea of theirs and write it three ways, clearly different, two to four lines each. They pick
one and say what's off. Set the dials and rules from that, and save all three samples with the pick marked. Use
their pasted writing as the best evidence of how they sound.

## 3. Facts -> `facts.md`, `claims.md`
Ask: what can posts say about you: experience, qualifications, story, numbers? What's off limits, such as family,
clients or health? Only write down what they're happy to see in a post. Put useful gaps under "Needed from the
owner". If their subject is health, money, law or safety, suggest a rule that posts give
general information only and that every claim needs a source.

## 4. The look -> `theme.css`, `visual.md`, `grades.md`, `assets/`
Ask: do you have a logo, brand colours or a font? They can drop files in `inbox/`. Do you film or photograph,
and what does it usually look like?

Set the names in `brand.md` first, then work in this order:
1. **Colours:** use theirs, or suggest three palettes (accent, dark base, light text), described in words with
   their hex codes. Run `python3 kit/brand.py theme --accent ... --dark ... --text ...`. If it says a colour is
   hard to read, suggest the nearest one that passes.
2. **Font:** suggest two or three open-licensed fonts that suit the brand, or use files they have a licence
   for: `python3 kit/brand.py font ...`. For an open font, download it from its official source and save the
   licence in `assets/fonts/`. Weights 400 and 700 are the minimum.
3. **Logo and wordmark:** `python3 kit/brand.py logo ...` and `wordmark ...`. Open the results and look.
4. **Avatar:** a square photo they supply, saved as `assets/avatar.jpg`. Without one, covers show their initials.
5. **Backgrounds and outro:** use theirs, or leave `grounds:` and `outro:` empty. `ground: accent` always works.
6. **Grades:** the four in `grades.md` are a starting point. Copy a frame of their footage, or
   `kit/stand-in.jpg`, into `inbox/grade-test/` and run `python3 kit/grade.py` on it.
7. **Look at it:** copy `kit/templates/slides` and `kit/templates/reel-points` into `inbox/look-test/`, fill them
   in with the idea from round 2, and build both. Open each `sheet.png`, fix what's wrong, then show the owner
   where they are. Say the words are a rough test and it's the look they're judging. Change it until they're
   happy, and log their choices in `visual.md`.

Never delete anything the owner supplied.

## 5. What to post -> `series.md`, `ideas.md`, `hashtags.md`, `learnings.md`
Ask: what questions do people ask you most? What do people get wrong about your subject? What have you posted
before, and what did well?

Suggest two or three repeatable series, each with a structure and hook type from `kit/structures.md`, and about
ten ideas drawn from their answers. They keep, change or drop each one. Leave the hashtag counts empty;
the draft step searches for those.

## 6. Finish
1. Run `python3 kit/brand.py check` until there's nothing under "To fix".
2. Go through what it lists as still blank, and ask whether to fill it now or leave it.
3. Give them a short summary: what's set, what's missing, and the first idea they could try with `/post`.

Where to start, if they said: $ARGUMENTS
