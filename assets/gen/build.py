#!/usr/bin/env python3
"""Generate the pixel-art SVGs for the GitHub profile README.

    python3 assets/gen/build.py                    # writes assets/*.svg
    PREVIEW=/some/dir python3 assets/gen/build.py  # also writes PNG previews

Every image is 320 pixel-units wide, so pixels line up at the same size
down the whole page. Edit the data blocks (PLAYER, STATS, INVENTORY,
HEADERS) and re-run.
"""
import os
import random

from pixel import Canvas, text_w, to_png, vgrad, text_mask, mask_w, fancy

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W = 320

# --- palette ------------------------------------------------------------------
INK = "#1a1c2c"
SKY = ["#1b1442", "#2e1f5e", "#5a2d7a", "#9c3f86", "#e0607e", "#ff9a6b", "#ffd08a"]
SUN, SUN_RING = "#fff1b0", "#ffd08a"
CLOUD = {"w": "#ffe3ea", "p": "#f6a6c1", "s": "#b8649a"}
FAR, FAR_LIT = "#7a4f9c", "#a678c8"
MID, MID_LIT = "#4e2f7a", "#6c4596"
TREE, TREE_LIT = "#2a1b4e", "#3b2766"
GRASS_HI, GRASS, GRASS_DK = "#b6f06a", "#6cc644", "#3f8f3a"
DIRT, DIRT_DK, STONE, DEEP = "#8a4b2f", "#6b3524", "#b0714a", "#4a2219"
TITLE_FILL = ["#fff6c2", "#ffe066", "#ffb233", "#ff7a2f", "#e8453c"]
TITLE_SHADOW = "#4a1f5c"
PAPER, MUTED = "#fff1e8", "#a7a3c9"
PANEL, PANEL_HI, PANEL_LO = "#1e1b38", "#3b3768", "#12101f"

ANIM = (
    ".tw{animation:tw 2.4s steps(1) infinite}.tw1{animation-delay:-.8s}.tw2{animation-delay:-1.6s}"
    "@keyframes tw{0%{opacity:1}50%{opacity:.2}}"
    ".bob{animation:bob 1.2s steps(1) infinite}"
    "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
    ".flt{animation:flt 2.4s steps(1) infinite}"
    "@keyframes flt{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}"
    ".blink{animation:bl 1.2s steps(1) infinite}@keyframes bl{0%{opacity:1}50%{opacity:0}}"
)

# --- sprites ---------------------------------------------------------------------
HERO = [
    "............Cc",
    "....KKKKK...Cc",
    "...KHHHHHK..Cc",
    "..KHhHHHHHK.Cc",
    ".KGHHSSSHHGKCc",
    ".KGSSESSESGKCc",
    "..KSSSSSSSK.Cc",
    "...KSsssSK..Cc",
    "..KRRRRRRRK.Cc",
    ".KRRrRRRrRRKYY",
    ".KRRrRRRrRSSSY",
    ".KSSrRRRrRRK..",
    "..KKRRRRRRKK..",
    "...KBBBBBBK...",
    "...KBBKKBBK...",
    "...KBBK.KBBK..",
    "..KWWWK..KWWWK",
    "..KKKKK..KKKKK",
]
HERO_MAP = {
    "K": INK, "H": "#4a2c1f", "h": "#6e4430", "G": "#29adff", "S": "#f4c49c", "s": "#d49a74",
    "E": INK, "R": "#e43b44", "r": "#a22633", "B": "#2a3a6e", "W": "#fff1e8",
    "C": "#29adff", "c": "#c2f3ff", "Y": "#ffcc33",
}
SLIME = [
    "...KKKK...",
    "..KggggK..",
    ".KgwggggK.",
    ".KgggggggK",
    "KgEgggEggK",
    "KggggggggK",
    "KKKKKKKKKK",
]
SLIME_MAP = {"K": INK, "g": "#6cc644", "w": "#d9ffb0", "E": INK}

ICONS = {
    "heart": ([
        ".oo...oo.",
        "orro.orWo",
        "orrrorrWo",
        "orrrrrrro",
        ".orrrrro.",
        "..orrro..",
        "...oro...",
        "....o....",
    ], {"o": INK, "r": "#e43b44", "W": "#ffb3b3"}),
    "scroll": ([
        "oooooooooo.",
        "oyYYYYYYYyo",
        ".oWWWWWWWo.",
        ".oWlllllWo.",
        ".oWWWWWWWo.",
        ".oWllllWWo.",
        ".oWWWWWWWo.",
        ".oWlllllWo.",
        "oyYYYYYYYyo",
        "oooooooooo.",
    ], {"o": INK, "y": "#b86f3c", "Y": "#e09a4f", "W": "#ffe9b0", "l": "#a0784a"}),
    "chest": ([
        ".oooooooooo.",
        "obbbbbbbbbbo",
        "obBBBBBBBBbo",
        "oooooyyooooo",
        "obbbbyybbbbo",
        "obBBBBBBBBbo",
        "obBBBBBBBBbo",
        "oooooooooooo",
    ], {"o": INK, "b": "#8a4b2f", "B": "#c27a42", "y": "#ffcc33"}),
    "gem": ([
        "...oooooo...",
        "..oCcCCcCo..",
        ".oCcCCCCcCo.",
        "oooooooooooo",
        ".oCCcCCcCCo.",
        "..oCCcCcCo..",
        "...oCCcCo...",
        "....oCCo....",
        ".....oo.....",
    ], {"o": INK, "C": "#29adff", "c": "#c2f3ff"}),
    "trophy": ([
        "..oooooooo..",
        "ooyYYYYYYyoo",
        "oyoyYYYYyoyo",
        "oyoyYYYYyoyo",
        ".ooyYYYYyoo.",
        "...oyYYyo...",
        "....oyyo....",
        "....oyyo....",
        "...oyyyyo...",
        "..oooooooo..",
    ], {"o": INK, "y": "#d98a1c", "Y": "#ffcc33"}),
    "mail": ([
        "oooooooooooo",
        "oWoWWWWWWoWo",
        "oWWoWWWWoWWo",
        "oWWWoWWoWWWo",
        "oWWWWooWWWWo",
        "owWWWWWWWWwo",
        "owwwwwwwwwwo",
        "oooooooooooo",
    ], {"o": INK, "W": "#fff1e8", "w": "#c2c3c7"}),
}


# --- scenery ---------------------------------------------------------------------------
def cloud(cv, x, y, w):
    rnd = random.Random(x * 7 + y)
    blobs = [(x + i, y + rnd.randrange(-2, 2), rnd.randrange(4, 7)) for i in range(0, w, 5)]
    cells = set()
    for bx, by, r in blobs:
        for yy in range(by - r, by + 1):
            for xx in range(bx - r, bx + r + 1):
                if (xx - bx) ** 2 + (yy - by) ** 2 <= r * r:
                    cells.add((xx, yy))
    bottom = max(yy for _, yy in cells)
    for xx, yy in cells:
        c = CLOUD["w"] if (xx, yy - 2) not in cells else CLOUD["p"]
        if yy >= bottom - 1:
            c = CLOUD["s"]
        cv.px(xx, yy, c)


def ridge(cv, base, amp, col, lit, seed, step=3, trees=False):
    rnd = random.Random(seed)
    hs, h = [], base
    for x in range(cv.w + 1):
        if x % step == 0:
            h = max(base - amp, min(base, h + rnd.choice((-2, -1, -1, 0, 1, 1, 2))))
        hs.append(h)
    for x in range(cv.w):
        h = hs[x]
        cv.rect(x, h, 1, cv.h - h, col)
        # light comes from the sun on the right: lit where terrain falls away to the right
        if hs[x + 1] >= h:
            cv.rect(x, h, 1, 2 if hs[x + 1] > h else 1, lit)
    if trees:
        x = rnd.randrange(4)
        while x < cv.w:
            th = rnd.randrange(5, 10)
            top = hs[min(x, cv.w - 1)] - th + 2
            for j in range(th):
                half = j // 2
                cv.rect(x - half, top + j, half * 2 + 1, 1, TREE)
                cv.px(x + half, top + j, TREE_LIT)
            x += rnd.randrange(4, 9)


def ground(cv, y, seed=3):
    rnd = random.Random(seed)
    cv.rect(0, y, cv.w, cv.h - y, DIRT)
    cv.rect(0, y, cv.w, 1, GRASS_HI)
    cv.rect(0, y + 1, cv.w, 2, GRASS)
    cv.rect(0, y + 3, cv.w, 1, GRASS_DK)
    for x in range(0, cv.w):                       # grass drips over the dirt edge
        if rnd.random() < .3:
            cv.px(x, y + 4, GRASS_DK)
        if x % 3 == 0 and rnd.random() < .4:
            cv.px(x, y - 1, GRASS)
    for ty, row in enumerate(range(y + 6, cv.h, 6)):  # 12x6 soil tiles with stones
        off = 6 if ty % 2 else 0
        cv.rect(0, row, cv.w, 1, DIRT_DK)
        for x in range(off, cv.w, 12):
            cv.rect(x, row, 1, 6, DIRT_DK)
            if rnd.random() < .35:
                sx, sy = x + rnd.randrange(3, 9), row + rnd.randrange(2, 4)
                cv.rect(sx, sy, 2, 1, STONE)
                cv.px(sx, sy + 1, DEEP)


def term_block(cv, x, y):
    cv.rect(x, y, 16, 16, INK)
    cv.rect(x + 1, y + 1, 14, 14, "#ffa300")
    cv.rect(x + 1, y + 1, 14, 1, "#ffe066")
    cv.rect(x + 1, y + 1, 1, 14, "#ffe066")
    cv.rect(x + 1, y + 14, 14, 1, "#b85a00")
    cv.rect(x + 14, y + 1, 1, 14, "#b85a00")
    cv.rect(x + 3, y + 3, 10, 10, "#5a2a12")
    cv.text(">", x + 4, y + 5, PAPER, track=0)
    cv.rect(x + 9, y + 11, 3, 1, "#b6f06a")


def stars(cv, n, bottom, seed):
    rnd = random.Random(seed)
    for g in range(3):
        cv.layer(f"tw tw{g}")
        for _ in range(n // 3):
            x, y = rnd.randrange(cv.w), rnd.randrange(1, bottom)
            cv.px(x, y, rnd.choice((PAPER, "#c2f3ff", "#ffe066")))
    cv.layer()


def sun(cv, sx, sy, r):
    for y in range(sy - r - 3, sy + 1):
        for x in range(sx - r - 3, sx + r + 4):
            d2 = (x - sx) ** 2 + (y - sy) ** 2
            if d2 <= r * r:
                cv.px(x, y, SUN if d2 < (r - 3) ** 2 else SUN_RING)
            elif d2 <= (r + 3) ** 2 and (x + y) % 2 == 0:
                cv.px(x, y, SUN_RING)


# --- hero banner -------------------------------------------------------------------------
def hero():
    cv = Canvas(W, 124, 3)
    cv.style = ANIM
    vgrad(cv, 0, 0, W, 96, SKY)
    stars(cv, 36, 30, seed=7)
    sun(cv, 248, 84, 18)
    cloud(cv, 22, 58, 30)
    cloud(cv, 268, 40, 22)
    ridge(cv, 86, 16, FAR, FAR_LIT, seed=11, step=4)
    ridge(cv, 94, 8, MID, MID_LIT, seed=5, step=3, trees=True)
    ground(cv, 102)
    # title lockup
    first = text_mask("PRATHAMESH", size=2, big=True, track=1)
    fx = (W - mask_w(first)) // 2
    fancy(cv, first, fx, 8, TITLE_FILL, shadow=TITLE_SHADOW, sd=2, hi="#ffffff")
    last = text_mask("CHAVAN", big=True, track=1)
    fancy(cv, last, fx + mask_w(first) - mask_w(last), 29, TITLE_FILL, shadow=TITLE_SHADOW, sd=1, hi="#ffffff")
    sub = text_mask("FULL-STACK {dot} GAME DEV {dot} ML", bold=False)
    fancy(cv, sub, (W - mask_w(sub)) // 2, 43, ["#c2f3ff"], outline=INK)
    cv.layer("blink")
    ps = text_mask("{play} PRESS START", bold=True)
    fancy(cv, ps, (W - mask_w(ps)) // 2, 58, [PAPER], outline=INK)
    cv.layer("flt")
    term_block(cv, 30, 54)
    cv.layer("bob")
    cv.sprite(HERO, 31, 85, HERO_MAP)
    cv.layer()
    cv.sprite(SLIME, 196, 96, SLIME_MAP)
    return cv, "Prathamesh Chavan: full-stack, game dev, ML. Pixel-art title screen."


# --- section header strips ---------------------------------------------------------------
HEADERS = {
    "h-player": ("PLAYER SELECT", "heart", ["#ffd1dc", "#ff77a8", "#e43b44"]),
    "h-quests": ("QUEST LOG", "scroll", ["#f6ffc2", "#b6f06a", "#3fa83a"]),
    "h-inventory": ("INVENTORY", "chest", TITLE_FILL[1:]),
    "h-side": ("SIDE QUESTS", "gem", ["#e6fbff", "#7fd8ff", "#29adff"]),
    "h-hiscores": ("HI-SCORES", "trophy", ["#fff6c2", "#ffcc33", "#d98a1c"]),
    "h-save": ("SAVE POINTS", "mail", ["#ffffff", "#e6e1f5", "#a7a3c9"]),
}


def header(title, icon, fill):
    H = 30
    cv = Canvas(W, H, 3)
    vgrad(cv, 0, 0, W, H, [PANEL_LO, PANEL, "#2a2550"])
    cv.rect(0, 0, W, 1, PANEL_HI)
    cv.rect(0, H - 1, W, 1, PANEL_LO)
    spr, cmap = ICONS[icon]
    spr = ["".join(ch * 2 for ch in r) for r in spr for _ in (0, 1)]
    cv.sprite(spr, 8, (H - len(spr)) // 2, cmap)
    m = text_mask(title, size=2, bold=True)
    tx = 8 + len(spr[0]) + 8
    fancy(cv, m, tx, 8, fill, shadow=TITLE_SHADOW, sd=1, hi="#ffffff")
    x = tx + mask_w(m) + 10                        # trailing dotted rule
    while x < W - 14:
        cv.px(x, 15, PANEL_HI)
        x += 4
    for i, c in enumerate((fill[-1], fill[1], fill[0])):
        cv.rect(W - 14 + i * 4, 14, 2, 2, c)
    return cv, title.title()


# --- player card ---------------------------------------------------------------------------
PLAYER = [
    ("CLASS", "FULL-STACK ENGINEER"),
    ("MAIN", "TYPESCRIPT / GO / PYTHON"),
    ("SIDE", "UNITY / C# / C++"),
    ("SETUP", "FEDORA + NEOVIM + TMUX"),
    ("QUEST", "DEV TOOLS & SMALL GAMES"),
]
STATS = [  # self-rated, out of 10
    ("FRONTEND", 9, ("#ff6b6b", "#e43b44", "#a22633")),
    ("BACKEND", 8, ("#ffd27a", "#ffa300", "#b85a00")),
    ("DEVOPS", 7, ("#fff38a", "#ffd21f", "#b8960f")),
    ("ML / AI", 6, ("#b6f06a", "#6cc644", "#3f8f3a")),
    ("GAME DEV", 6, ("#c2f3ff", "#29adff", "#1a6fb0")),
    ("ALGOS", 7, ("#ffc2dc", "#ff77a8", "#b8487a")),
]


def panel(cv, x, y, w, h):
    cv.rect(x + 1, y, w - 2, h, INK)
    cv.rect(x, y + 1, w, h - 2, INK)
    cv.rect(x + 1, y + 1, w - 2, h - 2, PANEL_HI)
    cv.rect(x + 2, y + 2, w - 4, h - 4, PANEL)
    cv.rect(x + 2, y + h - 3, w - 4, 1, PANEL_LO)


def card():
    cv = Canvas(W, 126, 3)
    cv.style = ANIM
    panel(cv, 0, 0, W, 126)
    px, py, pw, ph = 10, 10, 64, 84             # portrait: a window onto the title-screen world
    cv.rect(px - 1, py - 1, pw + 2, ph + 2, INK)
    vgrad(cv, px, py, pw, ph - 16, SKY[1:])
    for x in range(px, px + pw):
        cv.px(x, py + ph - 16, GRASS_HI)
        cv.rect(x, py + ph - 15, 1, 3, GRASS)
        cv.rect(x, py + ph - 12, 1, 12, DIRT if (x // 6) % 2 else DIRT_DK)
    big = ["".join(ch * 3 for ch in r) for r in HERO for _ in range(3)]
    cv.layer("bob")
    cv.sprite(big, px + 10, py + ph - 16 - len(big) + 2, HERO_MAP)
    cv.layer()
    p1 = text_mask("P1", size=2, bold=True)
    fancy(cv, p1, px + (pw - mask_w(p1)) // 2, 102, TITLE_FILL, shadow=TITLE_SHADOW, sd=1, hi="#ffffff")
    x0 = 86
    name = text_mask("PRATHAMESH", bold=True)
    fancy(cv, name, x0, 11, TITLE_FILL, shadow=TITLE_SHADOW, sd=1, hi="#ffffff")
    cv.rect(x0, 22, W - x0 - 10, 1, PANEL_HI)
    for i, (k, v) in enumerate(PLAYER):
        y = 28 + i * 11
        cv.text(k, x0, y, MUTED)
        cv.text(v, x0 + 40, y, PAPER)
    cv.rect(x0, 85, W - x0 - 10, 1, PANEL_HI)
    for i, (label, val, (hi, mid, lo)) in enumerate(STATS):
        cx = x0 + (i % 2) * 116
        cy = 91 + (i // 2) * 10
        cv.text(label, cx, cy, MUTED)
        bx = cx + 52
        cv.rect(bx - 1, cy - 1, 62, 9, INK)
        for s in range(10):
            if s < val:
                cv.rect(bx + s * 6, cy, 5, 7, mid)
                cv.rect(bx + s * 6, cy, 5, 1, hi)
                cv.rect(bx + s * 6, cy + 6, 5, 1, lo)
            else:
                cv.rect(bx + s * 6, cy, 5, 7, PANEL_LO)
    return cv, "Player card: Prathamesh, full-stack engineer; main TypeScript, Go, Python"


# --- inventory -----------------------------------------------------------------------------
INVENTORY = [
    ("LANGUAGES", "#ff6b6b", ["TYPESCRIPT", "JAVASCRIPT", "GO", "PYTHON", "C++", "C#", "DART", "LUA", "SQL"]),
    ("FRONTEND", "#ffa300", ["REACT", "NEXT.JS", "TAILWIND", "ASTRO", "VITE", "CANVAS API"]),
    ("MOBILE", "#ff77a8", ["REACT NATIVE", "EXPO", "FLUTTER"]),
    ("BACKEND", "#ffd21f", ["NODE.JS", "NESTJS", "EXPRESS", "DJANGO", "CELERY", "PRISMA"]),
    ("DATA", "#6cc644", ["POSTGRES", "PGVECTOR", "REDIS", "MONGODB", "MYSQL", "FIREBASE"]),
    ("DEVOPS", "#29adff", ["DOCKER", "GH ACTIONS", "TURBOREPO", "PNPM", "AZURE"]),
    ("ML / AI", "#b48cff", ["NUMPY", "PANDAS", "JUPYTER", "PLAYWRIGHT", "LLM AGENTS"]),
    ("GAME DEV", "#c2f3ff", ["UNITY 6", "UNREAL 5", "PIXEL ART"]),
    ("TOOLS", "#ffccaa", ["NEOVIM", "TMUX", "ZSH", "GIT", "FEDORA", "WEZTERM"]),
]


def inventory():
    pad, label_w, row_h = 10, 66, 15
    layout, y = [], 10
    for cat, col, items in INVENTORY:
        x = label_w
        layout.append(("label", cat, col, pad, y))
        for it in items:
            w = text_w(it) + 13
            if x + w > W - pad:
                y += row_h
                x = label_w
            layout.append(("item", it, col, x, y))
            x += w + 3
        y += row_h + 3
    H = y + 6
    cv = Canvas(W, H, 3)
    panel(cv, 0, 0, W, H)
    for kind, txt, col, x, y in layout:
        if kind == "label":
            cv.text(txt, x, y + 3, col)
            continue
        w = text_w(txt) + 13
        cv.rect(x + 1, y, w - 2, 13, INK)
        cv.rect(x, y + 1, w, 11, INK)
        cv.rect(x + 1, y + 1, w - 2, 11, "#2c2856")
        cv.rect(x + 1, y + 1, w - 2, 1, "#4a4588")
        cv.rect(x + 1, y + 11, w - 2, 1, PANEL_LO)
        cv.rect(x + 3, y + 4, 4, 5, col)        # gem slot
        cv.px(x + 3, y + 4, PAPER)
        cv.text(txt, x + 10, y + 3, PAPER)
    return cv, "Inventory: languages, frameworks and tools"


# --- footer ----------------------------------------------------------------------------------
def footer():
    cv = Canvas(W, 64, 3)
    cv.style = (ANIM + "".join(f".d{i}{{animation-delay:{9 - i}s}}" for i in range(10))
                + ".d{opacity:0;animation:cd 10s steps(1) infinite}"
                "@keyframes cd{0%{opacity:1}10%{opacity:0}100%{opacity:0}}")
    vgrad(cv, 0, 0, W, 48, SKY[:4])
    stars(cv, 30, 26, seed=21)
    ridge(cv, 44, 8, MID, MID_LIT, seed=2, step=3, trees=True)
    ground(cv, 48, seed=9)
    t = text_mask("THANKS FOR PLAYING", bold=True)
    fancy(cv, t, (W - mask_w(t)) // 2, 8, TITLE_FILL, shadow=TITLE_SHADOW, sd=1, hi="#ffffff")
    c = text_mask("CONTINUE?", bold=True)
    cx = (W - mask_w(c) - 12) // 2
    fancy(cv, c, cx, 22, [PAPER], outline=INK)
    for i in range(10):
        cv.layer(f"d d{i}")
        fancy(cv, text_mask(str(i), bold=True), cx + mask_w(c) + 6, 22, ["#ff6b6b", "#e43b44"], outline=INK)
    cv.layer("bob")
    cv.sprite(HERO, 230, 31, HERO_MAP, flip=True)
    cv.layer()
    cv.sprite(SLIME, 70, 42, SLIME_MAP)
    return cv, "Thanks for playing. Continue?"


def main():
    files = {"hero": hero(), "player": card(), "inventory": inventory(), "footer": footer()}
    for k, (t, icon, fill) in HEADERS.items():
        files[k] = header(t, icon, fill)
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
