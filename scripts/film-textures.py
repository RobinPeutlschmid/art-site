#!/usr/bin/env python3
# Usage: python3 scripts/film-textures.py assets/css/custom.css
# Change seeds/counts below and re-run to reshuffle the dirt.
"""Generates the aged-film debris textures for assets/css/custom.css.
Rewrites the --film-chips / --film-scratches / --film-grime custom properties
and removes the old round-noise dust layers."""
import math, random, re, sys, pathlib, urllib.parse

X = "xmlns='http://www.w3.org/2000/svg'"
def uri(svg):
    return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe=" =:/'.,()-") + '")'
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")

def shard(cx, cy, s, rnd):
    """Irregular angular chip: 3-6 vertices at jittered angles/radii."""
    k = rnd.choice((4, 4, 5, 5, 6))
    base = rnd.uniform(0, 2 * math.pi)
    if s > 2.2:   # larger flakes: roughly square, worn corners (like the reference)
        k = 4
        angs = [base + i * math.pi / 2 + rnd.uniform(-0.3, 0.3) for i in range(4)]
    else:
        angs = sorted(base + rnd.uniform(0, 2 * math.pi) for _ in range(k))
    elong = rnd.uniform(1, 1.5); rot = rnd.uniform(0, math.pi)
    pts = []
    for a in angs:
        r = s * rnd.uniform(0.7, 1.1)
        x, y = math.cos(a) * r * elong, math.sin(a) * r
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"

def chips(w, h, seed, n_light, n_dark):
    rnd = random.Random(seed)
    clusters = [(rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(25, 140)) for _ in range(7)]
    def pos():
        if rnd.random() < 0.65:
            cx, cy, sp = rnd.choice(clusters)
            return (cx + rnd.gauss(0, sp)) % w, (cy + rnd.gauss(0, sp)) % h
        return rnd.uniform(0, w), rnd.uniform(0, h)
    def size():   # heavy-tailed: mostly specks, a few big chips
        return min(0.6 + (rnd.paretovariate(2.0) - 1) * 1.8, 6.5)
    groups = {}
    for color, n in (("rgb(238,229,210)", n_light), ("rgb(8,5,3)", n_dark)):
        for _ in range(n):
            o = rnd.choice((".35", ".6", ".9"))
            x, y = pos(); sz = size()
            if sz < 1.3 and rnd.random() < 0.7:   # thin out the tiniest specks
                continue
            groups.setdefault((color, o), []).append(shard(x, y, sz, rnd))
    body = "".join(f"<path fill='{c}' stroke='{c}' stroke-width='1.2' stroke-linejoin='round' opacity='{o}' d='{''.join(d)}'/>" for (c, o), d in groups.items())
    return uri(f"<svg {X} width='{w}' height='{h}'>{body}</svg>")

def scratches(w, h, seed, bands):
    """Bundles of fine parallel streaks along the film (vertical)."""
    rnd = random.Random(seed)
    groups = {}
    for _ in range(bands):
        x0 = rnd.uniform(0, w); light = rnd.random() < 0.75
        for _ in range(rnd.randint(3, 12)):
            x = x0 + rnd.gauss(0, 7); y = rnd.uniform(-h * 0.2, h)
            L = rnd.uniform(30, h * 0.8); dx = rnd.uniform(-2.5, 2.5)
            key = ("rgb(232,222,200)" if light else "rgb(6,4,2)", rnd.choice((".12", ".22", ".35")), rnd.choice((".5", ".8")))
            groups.setdefault(key, []).append(f"M{f(x)} {f(y)}l{f(dx)} {f(L)}")
    body = "".join(f"<path stroke='{c}' opacity='{o}' stroke-width='{sw}' fill='none' d='{''.join(d)}'/>" for (c, o, sw), d in groups.items())
    return uri(f"<svg {X} width='{w}' height='{h}'>{body}</svg>")

def grit(seed, color, matrix_alpha):
    """Dense fine grit: high-frequency noise, hard threshold -> irregular
    1-2px specks (too small to read as round dots)."""
    return uri(f"<svg {X} width='300' height='300'><filter id='n' x='0' y='0' width='100%' height='100%'>"
               f"<feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' seed='{seed}' stitchTiles='stitch'/>"
               f"<feColorMatrix type='matrix' values='0 0 0 0 {color[0]}  0 0 0 0 {color[1]}  0 0 0 0 {color[2]}  {matrix_alpha}'/>"
               f"</filter><rect width='100%' height='100%' filter='url(#n)'/></svg>")

def grime():
    """Dark mottled grime with ragged fractal edges, heavy at the strip edges,
    patchy in the middle. Stretched to the strip width (preserveAspectRatio none)."""
    return uri(
        f"<svg {X} width='860' height='1200' viewBox='0 0 860 1200' preserveAspectRatio='none'>"
        "<defs><linearGradient id='g' x1='0' x2='1'>"
        "<stop offset='0' stop-opacity='1'/><stop offset='.16' stop-opacity='.75'/>"
        "<stop offset='.32' stop-opacity='.3'/><stop offset='.5' stop-opacity='.18'/>"
        "<stop offset='.68' stop-opacity='.3'/><stop offset='.84' stop-opacity='.75'/>"
        "<stop offset='1' stop-opacity='1'/></linearGradient>"
        "<filter id='f' x='0' y='0' width='100%' height='100%'>"
        "<feTurbulence type='fractalNoise' baseFrequency='.011 .009' numOctaves='6' seed='4' stitchTiles='stitch' result='t'/>"
        "<feColorMatrix in='t' type='matrix' values='0 0 0 0 .02  0 0 0 0 .014  0 0 0 0 .008  -7.5 0 0 0 3.85' result='a'/>"
        "<feComposite in='a' in2='SourceGraphic' operator='in'/></filter></defs>"
        "<rect width='100%' height='100%' fill='url(#g)' filter='url(#f)'/></svg>")

css_path = pathlib.Path(sys.argv[1])
s = css_path.read_text()
new = {
    "--film-chips": chips(1000, 1150, 42, 260, 200),
    "--film-chips-photo": chips(720, 760, 7, 130, 100),
    "--film-scratches": scratches(800, 1300, 13, 9),
    "--film-grime": grime(),
    "--film-grit": grit(31, (.93, .9, .82), "22 0 0 0 -18.7"),
    "--film-grit-dark": grit(57, (.02, .015, .01), "-22 0 0 0 3.6"),
}
# drop the old round-noise layers
for old in ("--film-dust", "--film-dust-lg", "--film-dirt-fine", "--film-scratch", "--film-debris"):
    s, n = re.subn(r"\n  " + re.escape(old) + r": url\(\"[^\"]*\"\);", "", s)
for k, v in new.items():
    s, n = re.subn(r"\n  " + re.escape(k) + r": url\(\"[^\"]*\"\);", "", s)
    s = s.replace("\n  --film-perf:", f"\n  {k}: {v};\n  --film-perf:", 1)
css_path.write_text(s)
print({k: len(v) for k, v in new.items()})
