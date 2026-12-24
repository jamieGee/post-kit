# Kit

    python3 kit/build.py posts/001-example           # build and render
    python3 kit/build.py posts/001-example --check   # check the words only
    python3 kit/grade.py inbox/grade-test/frame.png  # make colour grades and mock them up on a frame
    python3 kit/brand.py check                       # what the brand folder still needs

Needs Python 3.12 or later and Chrome, nothing to install. `CHROME=` sets another Chrome; `JOBS=` sets how many
images render at once (3 by default). `BRAND=` points at a brand folder other than `brand/`.

The kit is generic. Everything about the brand comes from `brand/brand.md` (names, handle, disclaimer, logo,
wordmark, avatar, fonts, grades, backgrounds, outro clip) and `brand/theme.css` (colours, font, sizes).

## post.md
    ---
    title: Three things I'd do differently
    format: reel            (reel or slides)
    structure: list         (from structures.md)
    hook: number            (from structures.md)
    status: draft           (draft, approved or posted)
    ---
    # Visual                (one ## block per slide or beat)
    # Caption
    # Hashtags              (3-5)
    # YouTube               (reels: one-line Shorts title, 100 characters at most)
    # Notes                 (never published)

Optional settings: `grade: a-clean` picks a colour grade from the brand's LUT folder (default: `grade:` in
`brand.md`). For reels, add `still: frame.png` (a frame from the clip); without one the preview uses a stand-in.
`position: 48% 50%` picks the crop.

What a draft produces in `preview/`:
- `sheet.png`: every frame side by side. Start here
- numbered PNGs and `post.html`: reels are shown on footage, graded
- `overlays/` (reels): the transparent files, plus a grey proof
- `caption.txt`, and for reels `timeline.txt` and `youtube.txt` (the Shorts title, then the caption as the
  description)

An approved reel puts the transparent overlays straight in `final/`.

In text, `*word*` makes it the accent colour and ` // ` forces a line break.

| Reel layout | Fields |
|---|---|
| `hook` | series, line, accent, cta. Makes two frames so the accent line can land second. A cta that mentions the caption gets a down arrow |
| `point` | line, accent, cta |
| `myth` | myth, line, accent, cta |

| Slide layout | Fields |
|---|---|
| `cover` | label, title, sub, photo, position, place (top or bottom), ground. Shows the owner's avatar, name and author line |
| `statement` | label, title, text, photo, position, ground |
| `list` | label, title, marker (tick, cross, dot, number), ground, then `- item` or `- item \| note` |
| `compare` | label, title, text, then `- Name \| fact; fact \| big number \| unit` |
| `phone` | label, title, image, marker, then `- item` |
| `close` | title, sub, link, ground. Adds the brand's disclaimer |
| `html` | file: your own `<div class="canvas">`, for one-offs |

`ground` is `dark` (default), `accent` (the accent colour, flat) or one of the named backgrounds in `grounds:` in `brand.md`. Photos sit in the
post's folder.

The build stops an approved post that has gaps, AI authorship claims, wording listed in `retired:` in
`brand.md`, a long caption, too many hashtags, a missing or unknown structure or hook, a reel that
doesn't start with a hook or end on a cta, slides that don't start with a cover and end with a close, or a
reel with no YouTube title or one over 100 characters. It also warns when text doesn't fit. It can't judge
looks, so open the images.

## Structures and hooks
`structures.md` lists the hook types and post structures, with the beats and layouts for each. A brand can
add its own in `brand/structures.md`, in the same format.

## Styles
Loaded in this order, so later files win:
1. `fonts:` from `brand.md`: the `@font-face` rules
2. `styles/base.css` and, for reels, `styles/reel.css`: shapes and structure
3. `styles/layout.css`: the current layouts
4. `theme:` from `brand.md`: the brand's variables

A theme has to define every variable in `brand/theme.css`: `--font`, `--accent` (with `-rgb`, `-mid`, `-dark`,
`-dim`), `--dark` (with `-rgb`), surfaces, borders, text colours (with `--text-rgb`), and the sizes under
"Calibration". The kit never writes a colour itself.

## Colour grades
`grade.py` reads the grades in the brand's `grades:` file (`brand/grades.md`, which explains each setting),
writes them as 33-point `.cube` LUTs to the brand's `luts:` folder as `<brand>-<grade>.cube`, and saves a
`compare.png` next to the frame. To try a new look, add a line to `grades.md` and run it again. The `accent`
setting pulls greens towards the theme's `--accent` hue. The files work in most phone and desktop video editors.

## Setting up a brand
`/setup` in Claude Code interviews the owner and fills in `brand/`. It uses `brand.py`, which also works by hand:
`theme` works out every colour from three, `font` embeds font files, `logo` makes the white corner logo from an
image or initials, `wordmark` sets the name in the brand font or
adapts your own SVG, `colours` lists the main colours in an image, and `check` lists what's missing, hard to read or
still blank.

## Templates
`templates/` holds one blank post per kind of layout, to copy when starting a post. Every blank is a `[gap: ...]`,
so a half-filled post can't be approved. Add `photo:` to a cover or statement slide to use a picture.
`stand-in.jpg` takes the place of footage in a preview when a reel has no `still:` yet.
