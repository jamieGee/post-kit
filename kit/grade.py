#!/usr/bin/env python3
"""Colour grades for video. Reads the brand's grades (grades: in brand.md), writes them as .cube LUTs to the
brand's LUT folder (luts:) and mocks them up on a still.

  python3 kit/grade.py inbox/grade-test/frame.png

Mockups are made by applying the .cube itself, so they show what the LUT does.
Expects ordinary Rec.709 footage, not log.
"""
import base64, colorsys, json, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import build

N = 33
clamp = lambda v: min(1.0, max(0.0, v))


def smooth(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def near(h, centre, width):
    """1 at the hue, fading to 0 at `width` degrees away."""
    d = abs((h - centre + 180) % 360 - 180)
    return 1 - smooth(width * 0.5, width, d)


def accent_hue():
    """Hue of --accent in the brand's theme.css, in whole degrees."""
    m = re.search(r"--accent:\s*#([0-9a-fA-F]{6})", build.BRAND["theme"].read_text(encoding="utf-8"))
    if not m:
        raise build.PostError("theme.css needs --accent as a #rrggbb colour")
    r, g, b = (int(m[1][i:i + 2], 16) / 255 for i in (0, 2, 4))
    return int(colorsys.rgb_to_hsv(r, g, b)[0] * 360)


def grade(r, g, b, sat=1.0, red=1.0, blue=1.0, accent=0.0, contrast=0.0, shadow=(0, 0, 0), light=(0, 0, 0), mono=0.0):
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h *= 360
    chroma = s * v
    # Strong reds only: skin is the same hue family but far less saturated.
    reds = near(h, 0, 32) * smooth(0.50, 0.72, s)
    greens = near(h, 115, 60) * smooth(0.25, 0.5, s) * smooth(0.04, 0.16, chroma)
    blues = near(h, 205, 55) * smooth(0.25, 0.5, s)
    k = sat * (1 + (red - 1) * reds) * (1 + (blue - 1) * blues)
    k *= 1 - mono * (1 - greens)
    k += (1 - k) * greens * accent
    h += (HUE - h) * greens * accent           # greens towards the brand's accent hue
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    c = colorsys.hsv_to_rgb((h % 360) / 360, s, v)
    l2 = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    c = [luma + (x - l2) * k for x in c]
    out = []
    for i, x in enumerate(c):
        x = clamp(x)
        x += contrast * (x * x * (3 - 2 * x) - x)
        x += shadow[i] * (1 - luma) ** 3 + light[i] * luma * luma
        out.append(clamp(x))
    return out


NUMS = {"sat", "red", "blue", "accent", "mono", "contrast"}
RGB = {"shadow", "light"}


def grades():
    """{key: (label, settings)} from the brand's grades file (grades: in brand.md)."""
    meta, _ = build.settings(build.BRAND["grades"].read_text(encoding="utf-8"), "grades.md")
    out = {}
    for key, line in meta.items():
        label, _, rest = line.partition("|")
        opts = {}
        for item in rest.split():
            k, _, v = item.partition("=")
            try:
                if k in NUMS:
                    opts[k] = float(v)
                elif k in RGB and len(v.split(",")) == 3:
                    opts[k] = tuple(float(x) for x in v.split(","))
                else:
                    raise ValueError
            except ValueError:
                raise build.PostError(f"grades.md, {key}: can't read '{item}'. Settings: {', '.join(sorted(NUMS | RGB))}")
        out[key] = (label.strip(), opts)
    if not out:
        raise build.PostError("grades.md has no grades")
    return out

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{fonts}"><link rel="stylesheet" href="{kit}/styles/base.css">
<link rel="stylesheet" href="{kit}/styles/reel.css"><link rel="stylesheet" href="{kit}/styles/layout.css"><link rel="stylesheet" href="{theme}">
<style>body{{padding:0!important;gap:0!important}} #shot{{position:absolute!important;inset:0;width:1080px;height:1920px;z-index:0!important}}
.scrim::before{{z-index:1!important}} .reel-logo,.reel-text{{z-index:2!important}}</style></head><body>
<div class="canvas reel scrim"><canvas id="shot" width="1080" height="1920"></canvas>
<img class="reel-logo" src="{logo}"><div class="reel-text"><p class="reel-series">Series name</p>
<p class="reel-line">The headline goes here</p><p class="reel-line accent">And the accent line</p></div></div>
<img id="src" hidden src="data:image/png;base64,{img}"><script>
var L={lut},N={n};window.addEventListener('load',function(){{  // sync, so Chrome waits for it
var im=document.getElementById('src'),c=document.getElementById('shot').getContext('2d');
var s=Math.max(1080/im.naturalWidth,1920/im.naturalHeight),w=im.naturalWidth*s,h=im.naturalHeight*s;
c.imageSmoothingQuality='high';c.drawImage(im,(1080-w)/2,(1920-h)/2,w,h);
if(L){{var d=c.getImageData(0,0,1080,1920),p=d.data;for(var i=0;i<p.length;i+=4){{
var r=p[i]/255*(N-1),g=p[i+1]/255*(N-1),b=p[i+2]/255*(N-1),r0=Math.min(r|0,N-2),g0=Math.min(g|0,N-2),b0=Math.min(b|0,N-2),o=[0,0,0];
for(var q=0;q<8;q++){{var x=q&1,y=q>>1&1,z=q>>2&1,m=(x?r-r0:1-r+r0)*(y?g-g0:1-g+g0)*(z?b-b0:1-b+b0),k=3*((r0+x)+N*(g0+y)+N*N*(b0+z));
o[0]+=m*L[k];o[1]+=m*L[k+1];o[2]+=m*L[k+2];}}p[i]=o[0]*255;p[i+1]=o[1]*255;p[i+2]=o[2]*255;}}c.putImageData(d,0,0);}}
}});</script></body></html>"""


STILL = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden}}canvas{{display:block}}</style></head><body>
<canvas id="c" width="{w}" height="{h}"></canvas><img id="src" hidden src="data:image;base64,{img}"><script>
var L={lut},N={n},W={w},H={h};window.addEventListener('load',function(){{
var im=document.getElementById('src'),c=document.getElementById('c').getContext('2d');
var s=Math.max(W/im.naturalWidth,H/im.naturalHeight),w=im.naturalWidth*s,h=im.naturalHeight*s;
c.imageSmoothingQuality='high';c.drawImage(im,(W-w)*{x},(H-h)*{y},w,h);
var d=c.getImageData(0,0,W,H),p=d.data;for(var i=0;i<p.length;i+=4){{
var r=p[i]/255*(N-1),g=p[i+1]/255*(N-1),b=p[i+2]/255*(N-1),r0=Math.min(r|0,N-2),g0=Math.min(g|0,N-2),b0=Math.min(b|0,N-2),o=[0,0,0];
for(var q=0;q<8;q++){{var x=q&1,y=q>>1&1,z=q>>2&1,m=(x?r-r0:1-r+r0)*(y?g-g0:1-g+g0)*(z?b-b0:1-b+b0),k=3*((r0+x)+N*(g0+y)+N*N*(b0+z));
o[0]+=m*L[k];o[1]+=m*L[k+1];o[2]+=m*L[k+2];}}p[i]=o[0]*255;p[i+1]=o[1]*255;p[i+2]=o[2]*255;}}c.putImageData(d,0,0);}});</script></body></html>"""


def lut_path(key):
    """brand/assets/luts/<brand>-<key>.cube"""
    return build.BRAND["luts"] / f"{re.sub(r'[^a-z0-9]+', '-', build.BRAND['name'].lower()).strip('-')}-{key}.cube"


def grade_still(src, png, size, position, name):
    """Crop `src` to `size` at an 'x% y%' position, apply a saved LUT, write `png`."""
    cube = lut_path(name)
    if not cube.is_file():
        prefix = lut_path("").stem
        have = ", ".join(sorted(p.stem[len(prefix):] for p in cube.parent.glob(f"{prefix}*.cube")))
        raise build.PostError(f"unknown grade '{name}'. Use: {have}")
    m = re.fullmatch(r"(\d+)% (\d+)%", position)
    if not m:
        raise build.PostError(f"position must look like '50% 50%', not '{position}'")
    lut = [float(v) for line in cube.read_text().splitlines()[2:] for v in line.split()]
    page = png.with_suffix(".tmp.html")
    page.write_text(STILL.format(w=size[0], h=size[1], img=base64.b64encode(src.read_bytes()).decode(), lut=json.dumps(lut),
                                 n=N, x=int(m[1]) / 100, y=int(m[2]) / 100), encoding="utf-8")
    try:
        build.screenshot(page, png, size)
    finally:
        page.unlink()
    if png.stat().st_size < 150_000:
        raise build.PostError(f"{png.name} looks blank")


def main(still):
    global HUE
    build.need_brand()
    HUE = accent_hue()
    out, kit = still.parent, build.KIT
    build.BRAND["luts"].mkdir(parents=True, exist_ok=True)
    (kit / ".cache").mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=kit / ".cache"))
    img = base64.b64encode(still.read_bytes()).decode()
    b = build.Builder(out, out)
    rel = b.url(kit / "kit.js").rsplit("/", 1)[0]

    def shoot(name, page, size):
        p, png = out / f"{name}.html", out / f"{name}.png"
        p.write_text(page, encoding="utf-8")
        png.unlink(missing_ok=True)
        prof = tmp / name
        prof.mkdir()
        url = "file:///" + build.quote(build.winpath(p).replace("\\", "/").lstrip("/"), safe="/:")
        build.chrome(prof, f"--window-size={size[0]},{size[1]}", "--force-device-scale-factor=1",
                     f"--screenshot={build.winpath(out)}{chr(92) if build.CHROME.endswith('.exe') else '/'}{name}.png", url)
        if not png.is_file():
            raise build.PostError(f"Chrome didn't write {name}.png")
        if png.stat().st_size < 400_000:  # a blank frame is about 50 KB, a photo is over 1 MB
            raise build.PostError(f"{name}.png looks blank")
        p.unlink()
        print(f"  {png}")

    try:
        cells, jobs = [("0-original", "Original")], [("0-original", "null")]
        for key, (label, opts) in grades().items():
            rows = [grade(r / (N - 1), g / (N - 1), bl / (N - 1), **opts) for bl in range(N) for g in range(N) for r in range(N)]
            lut_path(key).write_text(
                f'TITLE "{build.BRAND["name"]} {label}"\nLUT_3D_SIZE {N}\n' + "\n".join("%.6f %.6f %.6f" % tuple(x) for x in rows) + "\n")
            jobs.append((key, json.dumps([round(v, 5) for x in rows for v in x])))
            cells.append((key, label))
        with ThreadPoolExecutor(build.JOBS) as pool:
            list(pool.map(lambda j: shoot(j[0], PAGE.format(kit=rel, fonts=b.url(build.BRAND["fonts"]), theme=b.url(build.BRAND["theme"]), logo=b.url(build.BRAND["logo"]), img=img, lut=j[1], n=N), (1080, 1920)), jobs))
        sheet = "".join(f'<div><img src="{k}.png"><p>{t}</p></div>' for k, t in cells)
        shoot("compare", f'<!DOCTYPE html><link rel="stylesheet" href="{b.url(build.BRAND["fonts"])}"><link rel="stylesheet" href="{b.url(build.BRAND["theme"])}">'
              f'<style>body{{margin:0;background:#101010;color:var(--text);font:700 26px var(--font)}}main{{display:flex;gap:16px;padding:16px}}img{{width:480px;display:block}}p{{margin:14px 0 0}}</style><main>{sheet}</main>', (len(cells) * 496 + 16, 940))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        sys.exit("usage: python3 kit/grade.py <frame.png or .jpg>")
    try:
        main(Path(sys.argv[1]).resolve())
    except build.PostError as e:
        sys.exit(f"error: {e}")
