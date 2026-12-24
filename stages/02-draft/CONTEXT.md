# 2. Draft
**In:** the post's `post.md`. Read `brand/tone.md`, `brand/audience.md`, `brand/facts.md`,
`brand/claims.md`, `brand/hashtags.md`, `kit/structures.md`; add `brand/product.md` if the post mentions
the product.

1. Write three opening hooks, each a different type from `kit/structures.md`. Use the best, set `hook:`
   to its type, and put the other two in `# Notes` labelled with theirs. If `brand/series.md` fixes the
   series' hook, use that and its type, and skip this step.
2. Follow the beats of the post's structure. Draft the visual text, then a caption that adds to it rather
   than repeating it. End on the structure's ask, one thing only.
3. Use `[gap: ...]` for anything only the owner knows.
4. Add sources to `# Notes`, and new ones to `brand/claims.md`.
5. Hashtags: pick up to 5 using the rules in `brand/hashtags.md`, always including the `hashtag:` from
   `brand/brand.md`. If the counts for this topic are missing or over 3 months old, search the web for
   current ones first and add them there with the date. Under `# Notes`, say in one line why each tag was picked.
6. Reels also go on YouTube Shorts, which shows a title rather than the caption. Write one line under
   `# YouTube`: 100 characters at most, with the point in the first 40, since the feed cuts it off there.
   It has to make sense without the caption, so don't say "more in the caption". No hashtags: YouTube
   shows the first three from the description, which is the caption.
7. Run `python3 kit/build.py posts/<folder> --check`. Gaps are fine at this point.
8. Carry on to stage 3, so the owner reviews words and visuals together.

**Out:** a full draft, still `status: draft`.
