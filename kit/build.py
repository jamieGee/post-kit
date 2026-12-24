#!/usr/bin/env python3
"""Turn posts/<slug>/post.md into HTML, PNGs and paste-ready captions.

  python3 kit/build.py posts/001-example          build and render
  python3 kit/build.py posts/001-example --check  check the text only
  python3 kit/build.py posts/001-example --html   write the HTML, skip the PNGs

status: draft     -> preview/  (disposable, not in git)
status: approved  -> final/    (only once the owner has made the words their own)
The post.md format is documented in kit/README.md. Brand settings come from brand/brand.md
(or the folder in BRAND=).
"""
import argparse, html, os, re, shutil, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

KIT = Path(__file__).resolve().parent
BRAND_DIR = Path(os.environ.get("BRAND", KIT.parent / "brand")).resolve()
CHROME = os.environ.get("CHROME", "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe")
JOBS = int(os.environ.get("JOBS", "3"))
CAPTION_WARN = 900      # characters, app line included, hashtags not
YOUTUBE_MAX = 100       # YouTube's limit for a title, hashtags included
STAND_IN = KIT / "stand-in.jpg"  # footage for reels with no frame yet
STATUSES = ("draft", "approved", "posted")
TICK = '<svg viewBox="0 0 10 10" fill="none"><path d="M1.5 5L3.8 7.5 8.5 2.5" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CROSS = '<svg viewBox="0 0 10 10" fill="none"><path d="M2 2l6 6M8 2l-6 6" stroke-width="1.6" stroke-linecap="round"/></svg>'
FIELDS = {
    "cover": "label title sub photo position place ground", "statement": "label title text ground photo position",
    "list": "label title marker ground", "compare": "label title text", "phone": "label title image marker",
    "close": "title sub link ground", "html": "file",
    "hook": "series line accent cta", "point": "line accent cta", "myth": "myth line accent cta",
}
REEL = {"hook", "point", "myth"}


BRAND_KEYS = "name owner initials handle hashtag link author-line disclaimer logo wordmark avatar fonts theme luts grades grade grounds outro".split()


class PostError(Exception):
    pass


def settings(raw, what):
    """The --- key: value --- block at the top of a post.md or brand.md, and the text after it."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw.replace("\r\n", "\n"), re.S)
    if not m:
        raise PostError(f"{what} must start with a --- settings block ---")
    meta = {}
    for line in m[1].splitlines():
        if line.strip():
            k, sep, v = line.partition(":")
            if not sep:
                raise PostError(f"bad settings line in {what}: {line}")
            meta[k.strip()] = v.strip()
    return meta, m[2]


def load_brand():
    path = BRAND_DIR / "brand.md"
    if not path.is_file():
        raise PostError(f"no brand settings at {path}")
    meta, _ = settings(path.read_text(encoding="utf-8"), "brand.md")
    missing = [k for k in BRAND_KEYS if k not in meta]
    if missing:
        raise PostError(f"brand.md is missing: {', '.join(missing)}")
    meta["grounds"] = {"dark": None, "accent": None, **{
        n.strip(): BRAND_DIR / f.strip() for n, _, f in (g.partition("=") for g in meta["grounds"].split(",")) if n.strip()}}
    for k in ("logo", "wordmark", "avatar", "fonts", "theme", "luts", "grades", "outro"):
        meta[k] = BRAND_DIR / meta[k]
    meta["retired"] = [x.strip() for x in meta.get("retired", "").split("|") if x.strip()]
    return meta


def shapes():
    """Hook types and structures named in kit/structures.md, plus brand/structures.md if there is one."""
    found = {"hook types": set(), "structures": set()}
    for f in (KIT / "structures.md", BRAND_DIR / "structures.md"):
        if f.is_file():
            part = None
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.startswith("## "):
                    part = line[3:].strip().lower()
                elif line.startswith("### ") and part in found:
                    found[part].add(line[4:].strip())
    return found


try:
    BRAND = load_brand()
except PostError as e:
    sys.exit(f"error: {e}")


def parse(path):
    meta, body = settings(path.read_text(encoding="utf-8"), "post.md")
    parts = re.split(r"^# (.+)$", body, flags=re.M)
    sections = {parts[i].strip().lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}
    if meta.get("format") not in ("reel", "slides"):
        raise PostError("format must be reel or slides")
    if meta.get("status") not in STATUSES:
        raise PostError(f"status must be one of {', '.join(STATUSES)}")
    blocks = []
    visual = re.split(r"^## (.+)$", sections.get("visual", ""), flags=re.M)
    for i in range(1, len(visual), 2):
        kind = visual[i].strip().lower()
        if kind not in FIELDS:
            raise PostError(f"unknown layout '{kind}'. Use: {', '.join(FIELDS)}")
        if (kind in REEL) != (meta["format"] == "reel"):
            raise PostError(f"layout '{kind}' doesn't belong in a {meta['format']} post")
        b = {"kind": kind, "items": []}
        for line in visual[i + 1].splitlines():
            s = line.strip()
            if not s:
                continue
            f = re.match(r"([a-z]+):\s*(.*)", s)
            key = f and f[1]
            if s.startswith("- "):
                b["items"].append(s[2:].strip())
            elif f and key in FIELDS[kind].split():
                b[key] = f[2]
            else:
                raise PostError(f"can't read this line in '{kind}': {s}")
        blocks.append(b)
    if not blocks:
        raise PostError("no layouts found under '# Visual'")
    return meta, sections, blocks


def check(meta, sections, blocks):
    """Things that must be fixed before approval. Returned, not raised."""
    out, caption, youtube = [], sections.get("caption", ""), sections.get("youtube", "")
    public = "\n".join([caption, youtube, sections.get("hashtags", "")] + [v for b in blocks for k, v in b.items() if isinstance(v, str)]
                       + [i for b in blocks for i in b["items"]])
    for gap in re.findall(r"\[[^\]\n]+\]", public):
        out.append(f"unfilled gap: {gap}")
    if re.search(r"no ai.generated|written by me", public, re.I):
        out.append("AI authorship claim in the post; see CLAUDE.md, 'Who writes what'")
    for phrase in BRAND["retired"]:
        if re.search(re.escape(phrase), public, re.I):
            out.append(f"retired wording: '{phrase}' (see retired: in brand/brand.md)")
    if not caption:
        out.append("no caption")
    elif len(caption) > CAPTION_WARN:
        out.append(f"caption is {len(caption)} characters; aim for under {CAPTION_WARN}")
    if meta["format"] == "reel":
        if not youtube:
            out.append("no YouTube title (# YouTube)")
        elif "\n" in youtube:
            out.append("the YouTube title must be one line")
        elif len(youtube) > YOUTUBE_MAX:
            out.append(f"YouTube title is {len(youtube)} characters; YouTube allows {YOUTUBE_MAX}")
    known = shapes()
    for key, part in (("structure", "structures"), ("hook", "hook types")):
        if not meta.get(key):
            out.append(f"no {key}: setting (see kit/structures.md)")
        elif meta[key] not in known[part]:
            out.append(f"unknown {key} '{meta[key]}'. Use: {', '.join(sorted(known[part]))}")
    first, last = blocks[0], blocks[-1]
    if meta["format"] == "reel":
        if first["kind"] != "hook":
            out.append("a reel starts with a hook")
        if not last.get("cta"):
            out.append("the last beat has no cta: end by asking for one thing")
    elif (first["kind"], last["kind"]) != ("cover", "close"):
        out.append("slides start with a cover and end with a close")
    tags = re.findall(r"#\w+", sections.get("hashtags", ""))
    if len(tags) > 5:
        out.append(f"{len(tags)} hashtags; use 3-5")
    return out


def text(s):
    s = html.escape(s or "", quote=False).replace("'", "\u2019")
    s = re.sub(r'"([^"]*)"', "\u201c\\1\u201d", s)
    s = re.sub(r"\*(.+?)\*", r'<span class="accent">\1</span>', s)
    return s.replace(" // ", "<br>")


def grader():
    sys.modules.setdefault("build", sys.modules[__name__])  # grade.py imports this file as `build`
    import grade
    return grade


class Builder:
    def __init__(self, post, out, grade=""):
        self.post, self.out, self.grade, self.graded = post, out, grade, []

    def url(self, p):
        p = Path(p)
        if not p.is_file():
            raise PostError(f"file not found: {p}")
        return quote(os.path.relpath(p, self.out).replace(os.sep, "/"))

    def tag(self, b, key, el, cls):
        return f'<{el} class="{cls}">{text(b[key])}</{el}>' if b.get(key) else ""

    def ground(self, b):
        """Canvas classes and background layers for a slide."""
        if b.get("photo"):
            photo = self.post / b["photo"]
            if self.grade:  # cropped and graded copy, made once per photo and position
                self.url(photo)
                src = self.out / f"graded-{len(self.graded)}.png"
                grader().grade_still(photo, src, (1080, 1350), b.get("position", "50% 50%"), self.grade)
                self.graded.append(src)
                photo, b = src, {**b, "position": "center"}
            src, cls = self.url(photo), "photo"
        elif b.get("ground", "dark") not in BRAND["grounds"]:
            raise PostError(f"unknown ground '{b['ground']}'. Use {', '.join(BRAND['grounds'])}")
        elif BRAND["grounds"][b.get("ground", "dark")] is None:
            return ("light" if b.get("ground") == "accent" else ""), ""
        else:
            src, cls = self.url(BRAND["grounds"][b["ground"]]), "photo light"
        pos = html.escape(b.get("position", "center"))
        return cls, f'<div class="bg" style="background-image:url(\'{src}\');background-position:{pos}"></div><div class="scrim"></div>'

    def bullets(self, b):
        marker, rows = b.get("marker", "tick"), []
        if marker not in ("tick", "cross", "dot", "number"):
            raise PostError(f"unknown marker '{marker}'")
        for n, item in enumerate(b["items"], 1):
            icon = {"tick": f'<span class="tick">{TICK}</span>', "cross": f'<span class="cross">{CROSS}</span>',
                    "dot": '<span class="dot"></span>', "number": f'<span class="num">{n}</span>'}[marker]
            main, _, note = item.partition(" | ")
            note = f'<p class="li-note">{text(note)}</p>' if note else ""
            rows.append(f"<li>{icon}<div>{text(main)}{note}</div></li>")
        return f'<ul class="bullets n{min(len(rows), 6)}">{"".join(rows)}</ul>'

    def slide(self, b, n, total):
        k = b["kind"]
        if k == "html":
            return (self.post / b["file"]).read_text(encoding="utf-8")
        cls, bg = self.ground(b)
        label, count = self.tag(b, "label", "p", "label"), f"{n} / {total}"
        foot = f'<div class="footer"><p class="micro">{html.escape(BRAND["handle"])}</p><p class="micro">{count}</p></div>'
        if k == "cover":
            if b.get("place", "bottom") not in ("top", "bottom"):
                raise PostError("place must be top or bottom")
            cls += " cover-slide" + (" top" if b.get("place") == "top" else "")
            body = f'<div class="content stack">{label}{self.tag(b, "title", "h1", "headline")}{self.tag(b, "sub", "p", "body-lg")}</div>'
            avatar = f' style="background-image:url(\'{self.url(BRAND["avatar"])}\')"' if BRAND["avatar"].is_file() else ""
            foot = (f'<div class="chip"><div class="chip-photo{' has-photo' if avatar else ''}"{avatar}>{html.escape(BRAND["initials"])}</div><div class="chip-text">'
                    f'<span class="chip-name">{html.escape(BRAND["owner"])}</span><span class="chip-role">{text(BRAND["author-line"])}</span></div></div><p class="count">{count}</p>')
        elif k == "statement":
            body = f'<div class="content centred stack">{label}{self.tag(b, "title", "h2", "headline")}{self.tag(b, "text", "p", "body-lg")}</div>'
        elif k == "list":
            cls += " list-slide"
            body = f'<div class="content">{label}{self.tag(b, "title", "h2", "title")}{self.bullets(b)}</div>'
        elif k == "compare":
            cols = []
            for item in b["items"]:
                f = [x.strip() for x in item.split("|")]
                if len(f) != 4:
                    raise PostError("compare items need: Name | fact; fact | big number | unit")
                facts = "".join(f'<p class="prog-fact">{text(x.strip())}</p>' for x in f[1].split(";"))
                cols.append(f'<div class="prog"><p class="prog-name">{text(f[0])}</p>{facts}<p class="prog-total">{text(f[2])}</p><p class="prog-unit">{text(f[3])}</p></div>')
            body = f'<div class="content centred stack">{label}{self.tag(b, "title", "h2", "title")}<div class="columns">{"".join(cols)}</div>{self.tag(b, "text", "p", "body-lg")}</div>'
        elif k == "phone":
            cls += " side"
            body = (f'<div class="content centred stack">{label}{self.tag(b, "title", "h2", "title")}{self.bullets(b)}</div><div class="phones"><div class="phone"><div class="chassis"></div>'
                    f'<div class="screen"><img src="{self.url(self.post / b.get("image", ""))}" alt=""></div><div class="glare"></div></div></div>')
        else:  # close
            body = f'<div class="content centred stack"><hr class="rule accent">{self.tag(b, "title", "h2", "headline")}{self.tag(b, "sub", "p", "body-lg")}{self.tag(b, "link", "span", "cta")}</div>'
            foot = f'<div class="footer"><p class="disclaimer">{BRAND["disclaimer"]}</p><p class="micro">{count}</p></div>'
        return f'<div class="canvas {cls}">{bg}{wordmark()}{body}{foot}</div>'

    def frames(self, blocks):
        """(name, html) per reel overlay. Logo first; the last beat repeats on grey as a legibility proof."""
        logo = f'<img class="reel-logo" src="{self.url(BRAND["logo"])}" alt="">'
        wrap = lambda inner, cls="scrim": f'<div class="canvas reel {cls}">{logo}{inner}</div>'
        out, last = [("logo", wrap("", "scrim logo-only"))], ""
        for b in blocks:
            arrow = '<svg viewBox="0 0 26 14"><path d="M3 3l10 8 10-8"/></svg>' if "caption" in b.get("cta", "").lower() else ""
            cta = f'<div class="reel-cta"><p>{text(b["cta"])}</p>{arrow}</div>' if b.get("cta") else ""
            head = self.tag(b, "series", "p", "reel-series") + self.tag(b, "myth", "p", "reel-myth") + self.tag(b, "line", "p", "reel-line")
            second = "reel-line accent" + ("" if b["kind"] == "hook" else " second")
            if b["kind"] == "hook" and b.get("accent"):  # two beats; the second line holds its space
                out.append(("hook-a", wrap(f'<div class="reel-text">{head}{self.tag(b, "accent", "p", second + " hide")}</div>')))
            last = f'<div class="reel-text">{head}{self.tag(b, "accent", "p", second)}</div>{cta}'
            out.append(("hook-b" if b["kind"] == "hook" else b["kind"], wrap(last)))
        return out + [("PROOF-do-not-post", wrap(last, "proof scrim"))]


def wordmark():
    """The brand's wordmark SVG, inlined so file:// pages need no fetch. Coloured by CSS (currentColor)."""
    svg = BRAND["wordmark"].read_text(encoding="utf-8").strip()
    svg = re.sub(r"<\?xml.*?\?>\s*", "", svg)
    return re.sub(r"<svg\b", '<svg class="wordmark"', svg, count=1)


def winpath(p):
    if not CHROME.endswith(".exe"):
        return str(p)
    return subprocess.run(["wslpath", "-w", str(p)], check=True, capture_output=True, text=True).stdout.strip()


def chrome(profile, *args):
    cmd = [CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           f"--user-data-dir={winpath(profile)}", "--virtual-time-budget=3000", *args]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)


def screenshot(page, png, size):
    """One plain screenshot with its own throwaway Chrome profile."""
    (KIT / ".cache").mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=KIT / ".cache"))
    try:
        png.unlink(missing_ok=True)
        url = "file:///" + quote(winpath(page).replace("\\", "/").lstrip("/"), safe="/:")
        target = winpath(png.parent) + ("\\" if CHROME.endswith(".exe") else "/") + png.name
        r = chrome(tmp, f"--window-size={size[0]},{size[1]}", "--force-device-scale-factor=1", f"--screenshot={target}", url)
        if not png.is_file():
            raise PostError(f"Chrome didn't write {png.name}: {r.stderr[-300:]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def sheet(out, pngs, reel):
    """All frames side by side, for a quick review."""
    w, h = 432, 768 if reel else 540
    page = out / "sheet.tmp.html"
    imgs = "".join(f'<img src="{quote(os.path.relpath(p, out))}" style="width:{w}px;height:{h}px;display:block">' for p in pngs)
    page.write_text(f'<!DOCTYPE html><body style="margin:0;background:#444;display:flex;gap:16px;padding:16px">{imgs}', encoding="utf-8")
    try:
        screenshot(page, out / "sheet.png", (len(pngs) * (w + 16) + 16, h + 32))
    finally:
        page.unlink()


def render(page, names, size, reel):
    url = "file:///" + quote(winpath(page).replace("\\", "/").lstrip("/"), safe="/:")
    cache = KIT / ".cache"
    cache.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=cache))  # own profiles, so runs never touch your real Chrome
    try:
        def shot(n):
            png = page.parent / f"{names[n]}.png"
            profile = tmp / str(n)
            profile.mkdir()
            clear = ["--default-background-color=00000000"] if reel and "PROOF" not in names[n] else []
            r = chrome(profile, f"--window-size={size[0]},{size[1]}", "--force-device-scale-factor=1", *clear,
                       f"--screenshot={winpath(page.parent)}{chr(92) if CHROME.endswith('.exe') else '/'}{png.name}", f"{url}#{n + 1}")
            if not png.is_file():
                raise PostError(f"Chrome didn't write {png.name}: {r.stderr[-300:]}")
            got = struct.unpack(">II", png.read_bytes()[16:24])
            if got != size:
                raise PostError(f"{png.name} is {got}, expected {size}")
        with ThreadPoolExecutor(JOBS) as pool:
            list(pool.map(shot, range(len(names))))
        (tmp / "dom").mkdir()
        dom = chrome(tmp / "dom", f"--window-size=1200,{size[1]}", "--dump-dom", url).stdout
        m = re.search(r'data-overflow="([^"]*)"', dom)
        if not m:
            raise PostError("overflow check didn't run")
        return [] if m[1] == "none" else [names[int(i) - 1] for i in m[1].split(",")]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def timeline(names):
    """Cue sheet for the video editor: hook beat one 0.5s, every other beat 3s, then the outro clip."""
    t, rows = 0.0, []
    for n in names[1:-1]:
        length = 0.5 if n.endswith("hook-a") else 3.0
        rows.append(f"{t:5.1f}s - {t + length:4.1f}s   {n}.png")
        t += length
    return ("\n".join(rows) + f"\n\nLength: {t:.1f}s, or longer if the last beat trails on." + (f" Then 2s of {BRAND['outro'].name}." if BRAND["outro"].is_file() else "")
            + f"\n{names[0]}.png is for any stretch with no text on screen. Leave out the PROOF frame.\n")


def need_brand():
    if not BRAND["name"]:
        raise PostError("the brand isn't set up yet: run /setup in Claude Code, or fill in brand/brand.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("post", type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--html", action="store_true")
    a = ap.parse_args()
    post = a.post.resolve()
    meta, sections, blocks = parse(post / "post.md")
    problems = check(meta, sections, blocks)
    for p in problems:
        print(f"  ! {p}")
    if a.check:
        print("text check: " + (f"{len(problems)} to fix" if problems else "ok"))
        return 1 if problems else 0
    need_brand()
    ready = meta["status"] != "draft"
    if ready and problems:
        raise PostError("marked approved, but the points above need fixing first")

    top = post / ("final" if ready else "preview")
    reel = meta["format"] == "reel"
    # Draft reels: preview/ shows the overlays on footage, preview/overlays/ holds the transparent files.
    out = top / "overlays" if reel and not ready else top
    shutil.rmtree(top, ignore_errors=True)  # everything in here is generated
    out.mkdir(parents=True)
    title = html.escape(meta.get("title", post.name))

    def document(b, pages):
        sheets = [BRAND["fonts"]] + [KIT / "styles" / f for f in ["base.css"] + (["reel.css"] if reel else []) + ["layout.css"]] + [BRAND["theme"]]
        css = "".join(f'<link rel="stylesheet" href="{b.url(f)}">\n' for f in sheets)
        return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="UTF-8">\n<title>{title}</title>\n'
                f'<!-- Generated from post.md. Edit that, not this. -->\n{css}</head><body>\n' + "\n".join(pages)
                + f'\n<script src="{b.url(KIT / "kit.js")}"></script>\n</body></html>\n')

    b = Builder(post, out, "" if reel or a.html else meta.get("grade", ""))
    pages = b.frames(blocks) if reel else [(x["kind"], b.slide(x, i, len(blocks))) for i, x in enumerate(blocks, 1)]
    names = [f"{i:02d}-{name}" for i, (name, _) in enumerate(pages, 1)]
    (out / "post.html").write_text(document(b, [h for _, h in pages]), encoding="utf-8")
    caption = sections.get("caption", "") + "\n\n" + sections.get("hashtags", "")
    (top / "caption.txt").write_text(caption.strip() + "\n", encoding="utf-8")
    if reel:
        (top / "timeline.txt").write_text(timeline(names), encoding="utf-8")
        (top / "youtube.txt").write_text(f"Title:\n{sections.get('youtube', '')}\n\nDescription:\n{caption.strip()}\n", encoding="utf-8")
    over = [] if a.html else render(out / "post.html", names, (1080, 1920 if reel else 1350), reel)
    if not a.html and not ready:
        shown = names
        if reel:
            still = post / meta["still"] if meta.get("still") else STAND_IN
            if not meta.get("still"):
                print("  (no still: set yet, so this preview uses a stand-in frame)")
            b.url(still)
            grader().grade_still(still, top / "footage.png", (1080, 1920), meta.get("position", "50% 50%"), meta.get("grade", BRAND["grade"]))
            bg = '<img src="footage.png" style="position:absolute;inset:0;width:1080px;height:1920px;z-index:-1">'
            m = Builder(post, top)
            shown = names[1:-1]  # the logo-only frame and the grey proof add nothing here
            frames = [h.replace('">', '" style="isolation:isolate">' + bg, 1) for _, h in m.frames(blocks)[1:-1]]
            (top / "post.html").write_text(document(m, frames), encoding="utf-8")
            render(top / "post.html", shown, (1080, 1920), False)
        sheet(top, [top / f"{n}.png" for n in shown], reel)
    for n in over:
        print(f"  ! text doesn't fit: {n}")
    print(f"{meta['status']}: {len(names)} frames -> {os.path.relpath(top)}")
    return 1 if over else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (PostError, FileNotFoundError, subprocess.SubprocessError) as e:
        sys.exit(f"error: {e}")
