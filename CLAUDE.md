# Social post toolkit

Makes social posts for one brand. The owner gives a rough idea, Claude drafts, the owner makes it their own,
the kit renders it. **Read `brand/brand.md` first**: it names the brand and its owner, and adds the brand's
own rules to the ones below. `CONTEXT.md` says which files to read for which job.

"The owner" below means the person named in `brand.md`.

## Who writes what
- Claude drafts copy as a steer. **The owner rewrites it before it's posted.** AI text is never posted as is.
- Only the owner moves a post from `draft` to `approved`. Claude changes `status:` only when they say so.
- After the owner has edited a `post.md`, treat their words as final. Suggest changes; don't rewrite.
- No "No AI-generated content" or "written by me" lines. Drafts start with AI, so those claims aren't safe.

## Always
- Never invent a number, date, routine or story about the owner. If `brand/facts.md` doesn't have it, leave
  a `[gap: what's needed]` in the draft. The build refuses to approve a post with gaps.
- `brand/legacy/`, if there is one, is a frozen copy of old material. Use it as evidence, never as rules,
  and don't edit it.
- `setup/` is only for `/setup`. For posts, `brand/` is the source.
- `demo/` is a made-up brand for people browsing the repo. Never read it, copy from it or point to it when
  working on a post or a brand. New posts start from `kit/templates/`.
- Text lives in `post.md`. The HTML is generated, so never edit it by hand.
- Change the tone in `brand/tone.md` and the look in `brand/theme.css`, not post by post.
- Keep the toolkit generic. Anything about this brand goes in `brand/` or `posts/`, never in `kit/`,
  `stages/` or this file.
