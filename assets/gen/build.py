#!/usr/bin/env python3
"""Generate the pixel-art SVGs for the GitHub profile README.

    python3 assets/gen/build.py                    # writes assets/*.svg
    PREVIEW=/some/dir python3 assets/gen/build.py  # also writes PNG previews

One restrained palette, one scene. Edit STACK to change the stack panel.
"""
import os
import random

from pixel import Canvas, text_w, to_png

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# --- palette: cold night + a single warm accent ----------------------------
SKY0, SKY1, SKY2 = "#0d0f16", "#11141f", "#161a29"
FAR, NEAR = "#1a1f30", "#222839"
LEDGE, LEDGE_TOP = "#08090e", "#2b3149"
PAPER, MIST, DIM = "#ece6da", "#7f889c", "#3a4157"
AMBER, AMBER_DIM, GLOW = "#e8a54b", "#6e5330", "#2a2219"
HOOD, HOOD_RIM, HAIR = "#262c42", "#8a6a3c", "#07080c"

STYLE = (
    ".tw{animation:tw 5s steps(1) infinite}.tw1{animation-delay:-2.5s}"
    "@keyframes tw{0%{opacity:1}50%{opacity:.35}}"
    ".win{animation:win 9s steps(1) infinite}.win1{animation-delay:-3s}.win2{animation-delay:-6s}"
    "@keyframes win{0%{opacity:1}70%{opacity:0}}"
    ".cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{0%{opacity:1}50%{opacity:0}}"
    ".bcn{animation:cur 2.2s steps(1) infinite}"
)

# seen from behind, sitting on the ledge, facing the city
FIGURE = [
    "....bbbbbb....",
    "...bHHHHHHb...",
    "..bHHHHHHHHb..",
    "..pHHHHHHHHp..",
    "..pHHHHHHHHp..",
    "...HHHHHHHH...",
    "....HHHHHH....",
    ".....HHHH.....",
    "..SSSSSSSSSS..",
    ".SSSSSSSSSSSS.",
    ".SSSSSSSSSSSS.",
    "SSSSSSSSSSSSSS",
    "SSSSSSSSSSSSSS",
    "SSSSSSSSSSSSSS",
    "SSSSSSSSSSSSSS",
]
FIG_MAP = {"H": HAIR, "S": "#0b0d14", "b": "#3a4157", "p": "#4a5270"}


def sky(cv, horizon):
    """Three flat bands with checkerboard dithering between them."""
    b1, b2 = horizon * 6 // 10, horizon * 8 // 10
    cv.rect(0, 0, cv.w, cv.h, SKY0)
    cv.rect(0, b1, cv.w, cv.h - b1, SKY1)
    cv.rect(0, b2, cv.w, cv.h - b2, SKY2)


def stars(cv, n, bottom, seed, avoid=None):
    rnd = random.Random(seed)
    pts = []
    while len(pts) < n:
        x, y = rnd.randrange(cv.w), rnd.randrange(2, bottom)
        if avoid and avoid[0] <= x <= avoid[2] and avoid[1] <= y <= avoid[3]:
            continue
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        if i % 4 == 0:
            cv.layer(f"tw tw{i % 2}")
            cv.px(x, y, PAPER)
            cv.layer()
        else:
            cv.px(x, y, MIST if i % 3 else DIM)


def skyline(cv, ground, seed, x0=0, x1=None, tall_from=0, lit=0.12):
    """Two rows of blocky buildings; returns the antenna position."""
    rnd = random.Random(seed)
    x1 = cv.w if x1 is None else x1
    antenna = None
    for col, hmin, hmax, wmin, wmax in ((FAR, 10, 26, 10, 22), (NEAR, 6, 20, 8, 18)):
        x = x0 - rnd.randrange(6)
        while x < x1:
            w = rnd.randrange(wmin, wmax)
            boost = 1.0 if x >= tall_from else 0.45
            h = int(rnd.randrange(hmin, hmax) * boost) + 4
            top = ground - h
            cv.rect(x, top, w, h, col)
            if col == FAR and rnd.random() < .3:          # stepped roof
                cv.rect(x + 2, top - 3, w - 4, 3, col)
            if col == FAR and x > tall_from and (antenna is None or top - 8 < antenna[1]):
                antenna = (x + w // 2, top - 3 - 5)
            if col == NEAR:                                # windows on the near row only
                for wy in range(top + 3, ground - 2, 4):
                    for wx in range(x + 2, x + w - 2, 3):
                        r = rnd.random()
                        if r < lit:
                            cv.layer(f"win win{rnd.randrange(3)}" if r < lit / 3 else None)
                            cv.px(wx, wy, AMBER if r < lit / 2 else AMBER_DIM)
                            cv.layer()
            x += w + rnd.randrange(0, 3)
    return antenna


def ledge(cv, y):
    cv.rect(0, y, cv.w, cv.h - y, LEDGE)
    cv.rect(0, y, cv.w, 1, LEDGE_TOP)
    for x in range(0, cv.w, 24):                 # expansion joints
        cv.rect(x, y + 1, 1, cv.h - y - 1, "#0f1118")


def hero():
    cv = Canvas(320, 100, 3)
    cv.style = STYLE
    ground = 90
    sky(cv, ground)
    stars(cv, 34, 52, seed=4, avoid=(10, 10, 230, 52))
    mx, my = 284, 14                             # small crescent moon
    for y in range(-4, 5):
        for x in range(-4, 5):
            if x * x + y * y <= 17 and not ((x + 2) ** 2 + (y - 1) ** 2 <= 13):
                cv.px(mx + x, my + y, PAPER)
    ant = skyline(cv, ground, seed=12, tall_from=170)
    if ant:                                      # antenna + slow beacon
        ax, ay = ant
        cv.rect(ax, ay + 1, 1, 7, FAR)
        cv.layer("bcn")
        cv.px(ax, ay, "#c4463a")
        cv.layer()
    ledge(cv, ground)
    # warm screen glow spilling onto the ledge in front of the figure
    big = ["".join(ch * 2 for ch in r) for r in FIGURE for _ in (0, 1)]
    fw = len(big[0])
    fx, fy = 240, ground - len(big)
    cx, cy = fx + fw // 2, ground - 6
    for y in range(cy - 14, ground):            # laptop glow: small warm halo, dithered edge
        for x in range(cx - 26, cx + 27):
            d = ((x - cx) / 26) ** 2 + ((y - cy) / 13) ** 2
            if d < .45:
                cv.px(x, y, "#3b2e20")
            elif d < 1 and (x + y) % 2 == 0:
                cv.px(x, y, "#2a2219")
    cv.sprite(big, fx, fy, FIG_MAP)
    for x in range(cx - 10, cx + 11):           # lit ledge edge under the laptop
        cv.px(x, ground, AMBER if abs(x - cx) < 6 else AMBER_DIM)
    cv.text("PRATHAMESH CHAVAN", 16, 20, PAPER, size=2)
    end = cv.text("FULL-STACK ENGINEER  {dot}  PUNE, IN", 16, 42, MIST)
    cv.layer("cur")
    cv.rect(end + 1, 42, 5, 7, AMBER)
    cv.layer()
    return cv, "Prathamesh Chavan, full-stack engineer in Pune. Pixel art of a coder on a rooftop at night."


# --- stack panel -----------------------------------------------------------------
STACK = [
    ("LANGUAGES", ["TYPESCRIPT", "GO", "PYTHON", "C++", "C#", "DART", "LUA", "SQL"]),
    ("FRONTEND", ["REACT", "NEXT.JS", "TAILWIND", "ASTRO", "CANVAS"]),
    ("MOBILE", ["REACT NATIVE", "EXPO", "FLUTTER"]),
    ("BACKEND", ["NODE", "NESTJS", "DJANGO", "CELERY", "PRISMA"]),
    ("DATA", ["POSTGRES", "PGVECTOR", "REDIS", "MONGODB"]),
    ("INFRA", ["DOCKER", "GH ACTIONS", "TURBOREPO", "AZURE"]),
    ("ML", ["NUMPY", "PANDAS", "JUPYTER", "PLAYWRIGHT"]),
    ("GAMES", ["UNITY", "UNREAL", "PIXEL ART"]),
    ("DAILY", ["FEDORA", "NEOVIM", "TMUX", "ZSH", "GIT"]),
]


def stack():
    W, pad, label_w, lh = 320, 14, 74, 12
    sep = " {dot} "
    lines = []                                   # wrap first to know the height
    for label, items in STACK:
        cur, first = "", True
        for it in items:
            cand = it if not cur else cur + sep + it
            if label_w + text_w(cand) > W - pad and cur:
                lines.append((label if first else "", cur))
                cur, first = it, False
            else:
                cur = cand
        lines.append((label if first else "", cur))
    H = pad * 2 + len(lines) * lh - (lh - 7)
    cv = Canvas(W, H, 3)
    cv.rect(0, 0, W, H, LEDGE_TOP)
    cv.rect(1, 1, W - 2, H - 2, SKY0)
    for i, (label, txt) in enumerate(lines):
        y = pad + i * lh
        if label:
            cv.text(label, pad, y, MIST)
        x = label_w
        for j, it in enumerate(txt.split(sep)):
            if j:
                x = cv.text(sep, x, y, DIM)
            x = cv.text(it, x, y, PAPER)
    return cv, "Stack: " + "; ".join(f"{l.title()}: {', '.join(i)}" for l, i in STACK)


# --- footer strip: the same city, no text ---------------------------------------------
def footer():
    cv = Canvas(320, 40, 3)
    cv.style = STYLE
    sky(cv, 34)
    stars(cv, 14, 18, seed=9)
    skyline(cv, 34, seed=31, tall_from=cv.w, lit=0.10)
    ledge(cv, 34)
    return cv, "Pixel-art city skyline at night"


def main():
    files = {"hero": hero(), "stack": stack(), "footer": footer()}
    preview = os.environ.get("PREVIEW")
    for name, (cv, title) in files.items():
        svg = cv.svg(title)
        with open(os.path.join(OUT, f"{name}.svg"), "w") as f:
            f.write(svg + "\n")
        print(f"assets/{name}.svg  {len(svg) // 1024} KiB")
        if preview:
            to_png(cv, os.path.join(preview, f"{name}.png"))


if __name__ == "__main__":
    main()
