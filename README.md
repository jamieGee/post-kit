# Post Kit

Turns a rough idea into a finished social post: text overlays for a reel, or a set of slides, plus the
captions. Claude drafts the words and builds the visuals, you rewrite and approve, and the kit makes the
final files.

It starts blank, and `/setup` interviews you to fill in your brand. Here's what it makes, using a made-up brand
called **Grounds for Concern**, a department that investigates bad coffee:

![Four slides asking why your coffee tastes bitter: a chalk outline of a mug, a list of suspects, a comparison and the finding](demo/slides.png)

![Three frames of a reel: a mug under an interrogation lamp, and the myth that dark roast is stronger](demo/reel-myth.png)

![Four frames of a reel: a coffee grinder in a police line-up](demo/reel-tips.png)

Each one comes from a single text file, such as [this one](demo/slides/post.md). The whole demo brand is in
[`demo/`](demo/README.md).

## Make a post

Set up your brand first: see [Make it yours](#make-it-yours).

1. Open Claude Code in this folder and type `/post` with your idea:

       /post three mistakes I made when I started
       /post slides: how I plan my week

   Reels are the default. Send a frame from the clip too, and the preview will use it.
2. Open `posts/<number>-<name>/preview/sheet.png` to see every frame.
3. Edit `post.md` in the same folder until the words are yours, and fill in any `[gap: ...]`.
4. Tell Claude it's approved. The finished files go in `final/`.
5. Post it, following the Publishing section of `brand/brand.md`. Then tell Claude it's out, and a week
   later send a screenshot of the numbers.

Nothing AI-written gets posted as is, and Claude never approves or posts anything itself.

## Change how things come out

| To change | Edit |
|---|---|
| Name, handle, disclaimer, logo, publishing routine | `brand/brand.md` |
| Tone of voice | `brand/tone.md` |
| Colours, font and sizes | `brand/theme.css`, and log why in `brand/visual.md` |
| Colour grades for video | `brand/grades.md` |
| Facts about the owner | `brand/facts.md` |
| The product and the caption's product line | `brand/product.md` |
| Hashtags and their sizes | `brand/hashtags.md` |
| What to make next | `brand/ideas.md`, `brand/series.md` |
| What's working | `brand/learnings.md` |

Or just tell Claude what you want changed.

## What's where

| Folder | What it holds | Brand-specific? |
|---|---|---|
| `brand/` | Who the brand is: settings, tone, facts, theme, logos, fonts, colour grades | Yes |
| `posts/` | One folder per post | Yes |
| `setup/` | Your answers, and a place for your original files, for `/setup`. **Files aren't tracked by git** | Yes |
| `stages/` | Instructions for each step: brief, draft, design, publish | No |
| `kit/` | Build script, layouts, post structures, colour-grade tool, and blank `templates/` | No |
| `demo/` | The made-up brand shown above, to look at. The tool never uses it, so delete it if you like | - |
| `inbox/` | Drop zone for screenshots, exports and clips. **Not tracked by git** | - |

The setup follows ICM (Interpretable Context Methodology): numbered stages, each reading only the files it
needs. `CLAUDE.md` has the rules and `CONTEXT.md` points Claude to the right stage.

## Make it yours

1. Copy this repo and **keep your copy private**: `brand/` and `setup/` will hold personal facts, and `posts/` your drafts.
2. **Gather what you have.** Put your logo, colours, fonts, photos, a few video frames and things you've written in
   `setup/files/`. If they're already in a folder somewhere, you can just tell Claude where. No files is fine too.
3. **Answer the questions**, whichever way suits you:
   - **In a file:** fill in [`setup/answers.md`](setup/answers.md) in any editor, as roughly as you like.
   - **In the chat:** skip this step, and Claude asks you a few at a time and saves your answers to that file.
4. **Open Claude Code in the folder and type `/setup`.** It reads your files and answers, asks about anything
   missing, helps you pick a tone and a look, and fills in `brand/`.

You can stop whenever you like. To change something later, edit `setup/answers.md` and run `/setup` again.

To do it by hand, edit the files in `brand/` (`brand.md` first, keeping every setting name) and run
`python3 kit/brand.py check` until it's happy. The other commands are in [`kit/README.md`](kit/README.md).

## Build by hand

    python3 kit/build.py kit/templates/slides           # build the images
    python3 kit/build.py kit/templates/slides --check   # check the words only

Needs Python 3.12 or later and Chrome. It has only been used on WSL with Windows Chrome so far; `CHROME=`
points to another one. Layouts and the `post.md` format are in [`kit/README.md`](kit/README.md).

## Licence and credits

[MIT](LICENSE), apart from the font: Zilla Slab by The Mozilla Foundation, embedded in `demo/brand/assets/fonts.css`
under the [SIL Open Font License](demo/brand/assets/fonts/OFL.txt).

The demo brand, its people and its app are fictional, and its artwork was drawn for this repo.
