#!/usr/bin/env python3
"""Set up and check a brand. The /setup skill uses this; it works by hand too.

  python3 kit/brand.py check                                    what's missing, broken or still blank
  python3 kit/brand.py theme --accent "#e07b39" --dark "#17110d" --text "#fbf4e8"
  python3 kit/brand.py font "Font Name" 400=Regular.ttf 700=Bold.ttf
  python3 kit/brand.py logo my-logo.png                         white version of a logo with a see-through background
  python3 kit/brand.py logo --text AB                           or initials, if there's no logo
  python3 kit/brand.py wordmark "Brand Name"                    the name in the brand font
  python3 kit/brand.py wordmark --file name.svg                 or your own artwork, made one colour
  python3 kit/brand.py colours logo.png                         the main colours in an image

Files go where brand.md says. Set the names there first, and the font before the logo.
"""
import argparse, base64, html, json, re, shutil, sys, tempfile
from pathlib import Path
import build
from build import BRAND, BRAND_DIR, PostError

BLANK = "[not set yet"
VARS = """font accent accent-rgb accent-mid accent-dark accent-dim dark dark-rgb surface1 surface2 border border-strong
border-control text text-rgb text-muted text-faint danger cover-size title-size statement-size support small photo-top
photo-foot reel-align reel-main reel-second reel-label reel-strike""".split()
FILES = "tone tone-samples visual audience facts product series ideas claims hashtags learnings".split()
FONTS = {".ttf": "ttf", ".otf": "otf", ".woff": "woff", ".woff2": "woff2"}


def rgb(s):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        raise PostError(f"colours look like #e07b39, not '{s}'")
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    """a, moved a share t of the way to b, as #rrggbb."""
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def contrast(a, b):
    """WCAG contrast ratio, 1 to 21."""
    def lum(c):
        c = [x / 255 for x in c]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def theme_vars():
    css = re.sub(r"/\*.*?\*/", "", BRAND["theme"].read_text(encoding="utf-8"), flags=re.S)
    return {k: v.strip() for k, v in re.findall(r"--([\w-]+):\s*([^;]+);", css)}


def set_vars(new):
    """Change values in theme.css and leave its comments and layout alone."""
    css = BRAND["theme"].read_text(encoding="utf-8")
    if "accent" in new:
        css = css.replace(f"/* {BLANK}] */\n", "")
    for k, v in new.items():
        css, n = re.subn(rf"(--{k}:\s*)[^;]+;", lambda m: f"{m[1]}{v};", css, count=1)
        if not n:
            raise PostError(f"theme.css has no --{k}")
    BRAND["theme"].write_text(css, encoding="utf-8")


def theme(accent, dark, text):
    a, d, t = rgb(accent), rgb(dark), rgb(text)
    join = lambda c: ",".join(map(str, c))
    set_vars({
        "accent": accent, "accent-rgb": join(a), "accent-mid": mix(a, (0, 0, 0), .15), "accent-dark": mix(a, (0, 0, 0), .4),
        "accent-dim": f"rgba({join(a)},0.14)", "dark": dark, "dark-rgb": join(d), "text": text, "text-rgb": join(t),
        "surface1": mix(d, t, .04), "surface2": mix(d, t, .08), "border": mix(d, t, .13), "border-strong": mix(d, t, .24),
        "border-control": mix(d, t, .18), "text-muted": mix(d, t, .62), "text-faint": mix(d, t, .5), "small": mix(d, t, .62),
        "support": mix(d, t, .78), "reel-label": mix(d, t, .86)})
    print(f"wrote {BRAND['theme']}")
    for w in colour_problems():
        print(f"  ! {w}")


def colour_problems():
    v = theme_vars()
    try:
        a, d, t = (rgb(v[k]) for k in ("accent", "dark", "text"))
    except (KeyError, PostError):
        return ["--accent, --dark and --text need to be #rrggbb colours"]
    out = []
    for name, x, y, least in (("--text on --dark", t, d, 7), ("--accent on --dark", a, d, 4.5)):
        c = contrast(x, y)
        if c < least:
            out.append(f"{name} is hard to read: contrast {c:.1f}, needs {least}")
    return out


def font(name, faces):
    rules = []
    for face in faces:
        weight, _, f = face.partition("=")
        p = Path(f)
        if not re.fullmatch(r"[1-9]00", weight) or p.suffix.lower() not in FONTS:
            raise PostError(f"can't read '{face}'. Use weight=file, like 700=Bold.ttf")
        if not p.is_file():
            raise PostError(f"file not found: {p}")
        data = base64.b64encode(p.read_bytes()).decode()
        rules.append(f"@font-face{{font-family:'{name}';font-style:normal;font-weight:{weight};font-display:block;"
                     f"src:url(data:font/{FONTS[p.suffix.lower()]};base64,{data})}}\n")
    BRAND["fonts"].parent.mkdir(parents=True, exist_ok=True)
    BRAND["fonts"].write_text(f"/* {name}, embedded so pages render the same offline. */\n" + "".join(rules), encoding="utf-8")
    set_vars({"font": f"'{name}'"})
    print(f"wrote {BRAND['fonts']}\n  keep the font's licence next to it")


def logo(src, initials):
    """White logo on nothing, for the corner of a reel."""
    build.KIT.joinpath(".cache").mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=build.KIT / ".cache"))
    try:
        if initials:
            size = 460 if len(initials) < 3 else 300
            inner = f'<div style="font:800 {size}px var(--font);letter-spacing:-.04em;line-height:800px">{html.escape(initials)}</div>'
        else:
            if not src.is_file():
                raise PostError(f"file not found: {src}")
            copy = tmp / f"src{src.suffix.lower()}"
            shutil.copy(src, copy)
            inner = f'<img src="{copy.name}" style="width:760px;height:760px;object-fit:contain;filter:brightness(0) invert(1);margin:20px">'
        links = ""
        for k in ("fonts", "theme"):
            shutil.copy(BRAND[k], tmp / f"{k}.css")
            links += f'<link rel="stylesheet" href="{k}.css">'
        page = tmp / "logo.html"
        page.write_text(f'<!DOCTYPE html><meta charset="utf-8">{links}<body style="margin:0;width:800px;height:800px;color:#fff;text-align:center;overflow:hidden">{inner}', encoding="utf-8")
        shot = tmp / "logo.png"
        exe = build.CHROME.endswith(".exe")
        r = build.chrome(tmp / "profile", "--window-size=800,800", "--force-device-scale-factor=1", "--default-background-color=00000000",
                         f"--screenshot={build.winpath(tmp)}{chr(92) if exe else '/'}{shot.name}",
                         "file:///" + build.quote(build.winpath(page).replace("\\", "/").lstrip("/"), safe="/:"))
        if not shot.is_file():
            raise PostError(f"Chrome didn't write the logo: {r.stderr[-300:]}")
        BRAND["logo"].parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(shot, BRAND["logo"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"wrote {BRAND['logo']}\n  open it: a solid white square means the original has no see-through background")


COLOURS = """<!DOCTYPE html><img id="i" src="{src}"><pre id="o"></pre><script>onload=()=>{{
let i=document.getElementById("i"),c=document.createElement("canvas"),k=200/Math.max(i.naturalWidth||200,i.naturalHeight||200),n={{}},all=0;
c.width=Math.max(1,(i.naturalWidth||200)*k);c.height=Math.max(1,(i.naturalHeight||200)*k);let x=c.getContext("2d");x.drawImage(i,0,0,c.width,c.height);
let p=x.getImageData(0,0,c.width,c.height).data;for(let j=0;j<p.length;j+=4){{if(p[j+3]<200)continue;all++;
let q=[p[j]>>4,p[j+1]>>4,p[j+2]>>4].join(),e="#"+[p[j],p[j+1],p[j+2]].map(v=>v.toString(16).padStart(2,"0")).join("");
n[q]=n[q]||{{t:0,h:{{}}}};n[q].t++;n[q].h[e]=(n[q].h[e]||0)+1}}
document.getElementById("o").textContent="@@"+JSON.stringify(Object.values(n).sort((a,b)=>b.t-a.t).slice(0,8).map(g=>[Object.entries(g.h).sort((a,b)=>b[1]-a[1])[0][0],Math.round(100*g.t/all)]))+"@@"}}</script>"""
MIME = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp", ".gif": "gif", ".svg": "svg+xml"}


def colours(src):
    """Main colours of an image, most common first, ignoring see-through areas."""
    if not src.is_file():
        raise PostError(f"file not found: {src}")
    if src.suffix.lower() not in MIME:
        raise PostError(f"can't read {src.suffix} files. Use: {', '.join(MIME)}")
    build.KIT.joinpath(".cache").mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=build.KIT / ".cache"))
    try:
        page = tmp / "colours.html"
        data = base64.b64encode(src.read_bytes()).decode()
        page.write_text(COLOURS.format(src=f"data:image/{MIME[src.suffix.lower()]};base64,{data}"), encoding="utf-8")
        r = build.chrome(tmp / "profile", "--dump-dom", "file:///" + build.quote(build.winpath(page).replace("\\", "/").lstrip("/"), safe="/:"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    m = re.search(r"@@(\[.*?\])@@", r.stdout)
    found = json.loads(m[1]) if m else []
    if not found:
        raise PostError(f"no colours found in {src.name}")
    for c, share in found:
        print(f"  {c}  {share}%")


def own_wordmark(src):
    """The owner's artwork, stripped to one colour that the kit can set."""
    if not src.is_file():
        raise PostError(f"file not found: {src}")
    svg = src.read_text(encoding="utf-8", errors="replace") if src.suffix.lower() == ".svg" else ""
    m = re.search(r"<svg\b[^>]*>.*</svg>", svg, re.S)
    if not m:
        raise PostError("the wordmark has to be an SVG. For another format, use the name in the brand font instead")
    svg = m[0]
    if re.search(r"<script|<image|<foreignObject|\son\w+=", svg, re.I):
        raise PostError("this SVG holds a picture or a script, not just shapes, so it can't be recoloured")
    head = re.match(r"<svg\b[^>]*>", svg)[0]
    size = [re.search(rf'\s{k}="([\d.]+)(?:px)?"', head) for k in ("width", "height")]
    new = re.sub(r'\s(?:width|height|fill|class)="[^"]*"', "", head)
    if "viewBox" not in head:
        if not all(size):
            raise PostError("this SVG has no viewBox or size")
        new = new[:-1] + f' viewBox="0 0 {size[0][1]} {size[1][1]}">'
    body = svg[len(head):]
    body = re.sub(r'\b(fill|stroke)="(?!none)[^"]*"', r'\1="currentColor"', body)
    body = re.sub(r"\b(fill|stroke):\s*(?!none)[^;}\"]+", r"\1:currentColor", body)
    BRAND["wordmark"].write_text(new[:-1] + ' fill="currentColor">' + body + "\n", encoding="utf-8")
    print(f"wrote {BRAND['wordmark']}\n  look at it on a slide: every shape is now one colour")


def unanswered():
    """Questions in setup/answers.md with nothing written under them."""
    f = BRAND_DIR.parent / "setup/answers.md"
    if not f.is_file():
        return []
    parts = re.split(r"^### (.+)$", re.sub(r"<!--.*?-->", "", f.read_text(encoding="utf-8"), flags=re.S), flags=re.M)
    return [parts[i].strip() for i in range(1, len(parts), 2) if not re.sub(r"^## .*", "", parts[i + 1], flags=re.M).strip()]


def wordmark(name):
    size = min(26, round(232 / (0.6 * max(len(name), 1)), 1))
    family = theme_vars().get("font", "sans-serif").replace('"', "'")
    BRAND["wordmark"].write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 232 30" fill="currentColor" aria-label="{html.escape(name)}">'
        f'<text x="0" y="22" font-family="{family}, sans-serif" font-weight="700" font-size="{size}">{html.escape(name)}</text></svg>\n', encoding="utf-8")
    print(f"wrote {BRAND['wordmark']}")


def check():
    """(must fix, still blank, worth knowing)"""
    bad, blank, info = [], [], []
    for k in ("logo", "wordmark", "fonts", "theme", "grades"):
        if not BRAND[k].is_file():
            bad.append(f"{k}: no file at {BRAND[k]}")
    for n, p in BRAND["grounds"].items():
        if p and not p.is_file():
            bad.append(f"grounds: no file for '{n}' at {p}")
    for f in FILES:
        if not (BRAND_DIR / f"{f}.md").is_file():
            bad.append(f"brand/{f}.md is missing")
    for k in "name owner initials handle hashtag author-line".split():
        if not BRAND[k]:
            bad.append(f"brand.md: {k} is empty")
    if BRAND["hashtag"] and not re.fullmatch(r"#\w+", BRAND["hashtag"]):
        bad.append("brand.md: hashtag should be one word starting with #")
    if BRAND["theme"].is_file():
        have = theme_vars()
        bad += [f"theme.css has no --{v}" for v in VARS if v not in have]
        bad += colour_problems()
        fam = have.get("font", "").split(",")[0].strip("'\" ")
        if fam != "system-ui" and BRAND["fonts"].is_file() and fam not in BRAND["fonts"].read_text(encoding="utf-8"):
            bad.append(f"theme.css uses the font '{fam}', but fonts.css doesn't have it")
    if BRAND["grades"].is_file():
        g = build.grader()
        if BRAND["grade"] not in g.grades():
            bad.append(f"grade: '{BRAND['grade']}' isn't in grades.md")
        elif not g.lut_path(BRAND["grade"]).is_file():
            bad.append(f"no LUT for '{BRAND['grade']}' yet: run python3 kit/grade.py <frame>")
    for k in ("link", "disclaimer"):
        if not BRAND[k]:
            info.append(f"brand.md: {k} is empty. Fine if you don't need one")
    if not BRAND["avatar"].is_file():
        info.append("no avatar: slide covers will show the initials")
    if not BRAND["outro"].is_file():
        info.append("no outro: reels end on the last beat")
    for f in sorted(BRAND_DIR.glob("*.*")):
        n = f.read_text(encoding="utf-8").count(BLANK) if f.suffix in (".md", ".css") else 0
        if n:
            blank.append(f"brand/{f.name}: {n} blank" + ("s" if n > 1 else ""))
    left = unanswered()
    if left:
        info.append(f"setup/answers.md: {len(left)} questions with no answer yet")
    return bad, blank, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p = sub.add_parser("theme")
    for k in ("accent", "dark", "text"):
        p.add_argument(f"--{k}", required=True)
    p = sub.add_parser("font")
    p.add_argument("name")
    p.add_argument("faces", nargs="+")
    p = sub.add_parser("logo")
    p.add_argument("file", type=Path, nargs="?")
    p.add_argument("--text")
    p = sub.add_parser("wordmark")
    p.add_argument("name", nargs="?")
    p.add_argument("--file", type=Path)
    p = sub.add_parser("colours")
    p.add_argument("file", type=Path)
    a = ap.parse_args()
    if a.cmd == "theme":
        theme(a.accent, a.dark, a.text)
    elif a.cmd == "font":
        font(a.name, a.faces)
    elif a.cmd == "logo":
        if bool(a.file) == bool(a.text):
            raise PostError("give a logo file or --text, not both")
        logo(a.file, a.text)
    elif a.cmd == "wordmark":
        if bool(a.name) == bool(a.file):
            raise PostError("give a name or --file, not both")
        own_wordmark(a.file) if a.file else wordmark(a.name)
    elif a.cmd == "colours":
        colours(a.file)
    else:
        bad, blank, info = check()
        for title, rows in (("To fix", bad), ("Still blank", blank), ("Good to know", info)):
            if rows:
                print(f"{title}:\n" + "\n".join(f"  - {r}" for r in rows))
        print("brand check: " + ("ok" if not bad else f"{len(bad)} to fix") + (f", {len(blank)} files with blanks" if blank else ""))
        return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (PostError, OSError) as e:
        sys.exit(f"error: {e}")
