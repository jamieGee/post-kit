# 3. Design and review
**In:** the post's `post.md`. Read `brand/visual.md` and `kit/README.md`.

1. Run `python3 kit/build.py posts/<folder>`. Drafts go to `preview/`.
2. Open `sheet.png`, then every PNG, and look: line breaks, text over the subject, anything cramped.
3. Fix problems in `post.md`. If the same problem keeps coming back, change `brand/theme.css` instead.
4. Show the owner the previews, the three hooks and the list of gaps.

**STOP. The owner edits `post.md` into their own words.** When they say it's approved, set
`status: approved` and build again. Finals go to `final/`.

If their edits show a pattern, suggest a change to `brand/tone.md`.

**Out:** `final/` with the PNGs and `caption.txt`, plus `timeline.txt` and `youtube.txt` for reels.
