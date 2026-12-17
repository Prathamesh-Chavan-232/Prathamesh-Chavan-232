#!/usr/bin/env python3
"""Generate the pixel-art SVGs for the GitHub profile README.

    python3 assets/gen/build.py        # writes assets/*.svg

Edit the data blocks (STATS, INVENTORY, HEADERS) and re-run.
"""
import os
import random

from pixel import Canvas, text_w, to_png

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# --- the player sprite (14 x 18), facing right, holding a code-blade ---------
HERO = [
    "............Cc",
    "....KKKKK...Cc",
    "...KHHHHHK..Cc",
    "..KHHHHHHHK.Cc",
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
    "K": "ink", "H": "#3b2a20", "G": "blue", "S": "peach", "s": "#e0a080",
    "E": "ink", "R": "red", "r": "plum", "B": "navy", "W": "white",
    "C": "blue", "c": "sky", "Y": "yellow",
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
SLIME_MAP = {"K": "ink", "g": "lime", "w": "white", "E": "ink"}


def stars(cv, n, top, bottom, seed):
    rnd = random.Random(seed)
    groups = {0: [], 1: [], 2: []}
    for _ in range(n):
        x, y = rnd.randrange(cv.w), rnd.randrange(top, bottom)
        groups[rnd.randrange(3)].append((x, y, rnd.choice(["white", "sky", "lav", "yellow"])))
    for g, pts in groups.items():
        cv.layer(f"tw tw{g}")
        for x, y, c in pts:
            cv.px(x, y, c)
            if c == "yellow":           # a few cross-shaped bright stars
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.px(x + dx, y + dy, "lav")


def ridge(cv, base, amp, color, seed, step=3):
    rnd = random.Random(seed)
    h = base
    for x in range(cv.w):
        if x % step == 0:
            h = max(base - amp, min(base, h + rnd.choice((-2, -1, -1, 0, 1, 1, 2))))
        cv.rect(x, h, 1, cv.h - h, color)


def ground(cv, y, seed=3):
    rnd = random.Random(seed)
    cv.rect(0, y, cv.w, cv.h - y, "dirt")
    cv.rect(0, y, cv.w, 2, "lime")
    cv.rect(0, y + 2, cv.w, 1, "green")
    for x in range(0, cv.w, 2):             # grass tufts
        if rnd.random() < .35:
            cv.px(x, y - 1, "lime")
    for row, off in ((y + 5, 0), (y + 9, 4), (y + 13, 0)):   # brick-ish soil
        for x in range(off, cv.w, 8):
            cv.px(x, row, "brown"); cv.px(x + 1, row, "brown")
            if rnd.random() < .2:
                cv.px(x + 4, row + 2, "dgray")


def term_block(cv, x, y):
    cv.rect(x, y, 16, 14, "ink")
    cv.rect(x + 1, y + 1, 14, 12, "orange")
    cv.rect(x + 2, y + 2, 12, 10, "brown")
    cv.rect(x + 2, y + 2, 12, 1, "yellow")
    cv.text(">", x + 2, y + 4, "white", track=0)
    cv.rect(x + 8, y + 10, 5, 1, "lime")
    for cx, cy in ((x + 1, y + 1), (x + 14, y + 1), (x + 1, y + 12), (x + 14, y + 12)):
        cv.px(cx, cy, "ink")


def hero():
    cv = Canvas(240, 84, 4)
    cv.style = (
        ".tw{animation:tw 2.4s steps(1) infinite}"
        ".tw1{animation-delay:-.8s}.tw2{animation-delay:-1.6s}"
        "@keyframes tw{0%{opacity:1}50%{opacity:.15}}"
        ".bob{animation:bob 1.2s steps(1) infinite}"
        "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
        ".flt{animation:flt 2.4s steps(1) infinite}"
        "@keyframes flt{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}"
        ".blink{animation:bl 1s steps(1) infinite}"
        "@keyframes bl{0%{opacity:1}50%{opacity:0}}"
        ".cur{animation:bl .8s steps(1) infinite}"
    )
    # sky bands with dithered seams
    bands = [(0, "night"), (14, "deep"), (28, "navy"), (40, "indigo"), (50, "violet"), (58, "plum")]
    for i, (y, c) in enumerate(bands):
        y2 = bands[i + 1][0] if i + 1 < len(bands) else cv.h
        cv.rect(0, y, cv.w, y2 - y, c)
        if i:
            prev = bands[i - 1][1]
            for x in range(0, cv.w, 2):
                cv.px(x + (y % 2), y, prev)
                cv.px(x + ((y + 1) % 2), y + 1, prev) if x % 4 == 0 else None
    # synthwave sun, striped
    sx, sy, r = 196, 60, 19
    for y in range(sy - r, sy + 1):
        for x in range(sx - r, sx + r + 1):
            if (x - sx) ** 2 + (y - sy) ** 2 <= r * r:
                t = (y - (sy - r)) / r
                c = "yellow" if t < .35 else "orange" if t < .65 else "pink"
                if t > .45 and (y - sy) % 3 == 0:   # synthwave stripes
                    continue
                cv.px(x, y, c)
    stars(cv, 90, 0, 46, seed=7)
    cv.layer()
    ridge(cv, 62, 14, "#4b2a6e", seed=11, step=4)
    ridge(cv, 67, 9, "#24183f", seed=5, step=3)
    ground(cv, 70)
    # title
    cv.text_c("PRATHAMESH CHAVAN", 120, 7, "yellow", size=2, shadow="red", sdx=1, sdy=1)
    cv.text_c("FULL-STACK {dot} GAME DEV {dot} ML", 120, 27, "sky", shadow="ink")
    cv.layer("blink")
    cv.text_c("{play} PRESS START", 120, 42, "white", shadow="ink")
    # floating terminal blocks
    cv.layer("flt")
    term_block(cv, 18, 36)
    term_block(cv, 50, 36)
    # hero + enemy slime
    cv.layer("bob")
    cv.sprite(HERO, 34, 52, HERO_MAP)
    cv.layer()
    cv.sprite(SLIME, 128, 63, SLIME_MAP)
    return cv, ("Prathamesh Chavan — full-stack, game dev, ML, Linux")


# --- player card -------------------------------------------------------------
PLAYER = [
    ("CLASS", "FULL-STACK ENGINEER"),
    ("BASE", "PUNE, INDIA"),
    ("MAIN", "TYPESCRIPT / GO / PYTHON"),
    ("SIDE", "UNITY / C# / C++"),
    ("SETUP", "FEDORA + NEOVIM + TMUX"),
    ("STATUS", "SHIPPING SIDE QUESTS"),
]
# self-rated, out of 10 -- edit freely
STATS = [
    ("FRONTEND", 9, "red"),
    ("BACKEND", 8, "orange"),
    ("DEVOPS", 7, "yellow"),
    ("ML / AI", 6, "lime"),
    ("GAME DEV", 6, "blue"),
    ("ALGOS", 7, "pink"),
]


def card_final():
    cv = Canvas(320, 124, 3)
    cv.style = (".bob{animation:bob 1.2s steps(1) infinite}"
                "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(2px)}}"
                ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{0%{opacity:1}50%{opacity:0}}")
    cv.box(0, 0, 320, 124, "night", "lav", inner="navy")
    # portrait frame
    cv.box(8, 10, 62, 82, "deep", "white", inner="indigo")
    for y in range(13, 90, 3):
        cv.rect(10, y, 58, 1, "#10163a")
    big = ["".join(ch * 3 for ch in r) for r in HERO for _ in range(3)]
    cv.layer("bob")
    cv.sprite(big, 18, 20, HERO_MAP)     # 42 x 54
    cv.layer()
    cv.text_c("P1", 39, 98, "yellow", shadow="red")
    cv.layer("blink")
    cv.text_c("READY", 39, 109, "lime")
    cv.layer()
    x0 = 80
    cv.text("PLAYER 1 {play} PRATHAMESH", x0, 10, "yellow", shadow="red")
    cv.rect(x0, 20, 232, 1, "lav")
    for i, (k, v) in enumerate(PLAYER):
        y = 25 + i * 10
        cv.text(k, x0, y, "lav")
        cv.text(v, x0 + 42, y, "white")
    cv.rect(x0, 86, 232, 1, "lav")
    for i, (name, val, col) in enumerate(STATS):
        cx = x0 + (i % 2) * 118
        cy = 91 + (i // 2) * 10
        cv.text(name, cx, cy, "lgray")
        bx = cx + 52
        for s in range(10):
            c = col if s < val else "#2a2f4e"
            cv.rect(bx + s * 6, cy, 5, 7, c)
            if s < val:
                cv.rect(bx + s * 6, cy, 5, 1, "white")
    return cv, ("Player card: full-stack engineer from Pune")


# --- inventory -----------------------------------------------------------------
INVENTORY = [
    ("LANGUAGES", "red", ["TYPESCRIPT", "JAVASCRIPT", "GO", "PYTHON", "C++", "C#", "DART", "LUA", "SQL"]),
    ("FRONTEND", "orange", ["REACT", "NEXT.JS", "TAILWIND", "ASTRO", "VITE", "CANVAS API"]),
    ("MOBILE", "pink", ["REACT NATIVE", "EXPO", "FLUTTER"]),
    ("BACKEND", "yellow", ["NODE.JS", "NESTJS", "EXPRESS", "DJANGO + DRF", "CELERY", "PRISMA"]),
    ("DATA", "lime", ["POSTGRES", "PGVECTOR", "REDIS", "MONGODB", "MYSQL", "FIREBASE"]),
    ("DEVOPS", "blue", ["DOCKER", "COMPOSE", "GH ACTIONS", "TURBOREPO", "PNPM", "AZURE"]),
    ("ML / AI", "lav", ["NUMPY", "PANDAS", "JUPYTER", "PLAYWRIGHT", "LLM AGENTS"]),
    ("GAME DEV", "sky", ["UNITY 6", "UNREAL 5", "PIXEL ART"]),
    ("TOOLS", "peach", ["NEOVIM", "TMUX", "ZSH", "GIT", "FEDORA", "WEZTERM"]),
]


def inventory():
    W, label_w, pad = 320, 70, 8
    # lay out first to know the height
    rows, y = [], 26
    for cat, col, items in INVENTORY:
        x, line = label_w, []
        for it in items:
            w = text_w(it) + 10
            if x + w > W - pad:
                rows.append((y, line)); y += 14; x, line = label_w, []
            line.append((x, w, it, col)); x += w + 4
        rows.append((y, line))
        y += 16
    H = y + 4
    cv = Canvas(W, H, 3)
    cv.box(0, 0, W, H, "night", "lav", inner="navy")
    cv.text("INVENTORY", pad, 8, "yellow", shadow="red")
    cv.text("{star} ITEMS EQUIPPED", W - pad - text_w("{star} ITEMS EQUIPPED"), 8, "lav")
    cv.rect(pad, 18, W - 2 * pad, 1, "lav")
    y = 26
    for cat, col, items in INVENTORY:
        cv.text(cat, pad, y + 3, col)
        x = label_w
        for it in items:
            w = text_w(it) + 10
            if x + w > W - pad:
                y += 14; x = label_w
            cv.box(x, y, w, 13, "deep", "#3b4170")
            cv.rect(x + 1, y + 1, 2, 11, col)
            cv.text(it, x + 6, y + 3, "white")
            x += w + 4
        y += 16
    return cv, ("Inventory: languages, frameworks and tools")


# --- section headers -------------------------------------------------------------
HEADERS = {
    "h-player": ("{play} PLAYER SELECT", "yellow"),
    "h-quests": ("{play} QUEST LOG", "lime"),
    "h-inventory": ("{play} INVENTORY", "orange"),
    "h-side": ("{play} SIDE QUESTS", "blue"),
    "h-hiscores": ("{play} HI-SCORES", "pink"),
    "h-save": ("{play} SAVE POINTS", "red"),
}


def header(text, col):
    w = text_w(text, 2) + 16
    cv = Canvas(w, 24, 3)
    cv.rect(0, 20, w, 2, col)
    cv.rect(0, 22, w, 1, "ink")
    cv.text(text, 4, 2, col, size=2, shadow="ink", sdx=1, sdy=1)
    return cv, (text.replace("{play} ", "").title())


# --- footer ----------------------------------------------------------------------
def footer():
    cv = Canvas(240, 52, 4)
    cv.style = (".d{opacity:0;animation:cd 10s steps(1) infinite}"
                "@keyframes cd{0%{opacity:1}10%{opacity:0}100%{opacity:0}}"
                + "".join(f".d{i}{{animation-delay:{9 - i}s}}" for i in range(10))
                + ".tw{animation:tw 2.4s steps(1) infinite}.tw1{animation-delay:-.8s}.tw2{animation-delay:-1.6s}"
                "@keyframes tw{0%{opacity:1}50%{opacity:.15}}"
                ".bob{animation:bob 1.2s steps(1) infinite}"
                "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}")
    cv.rect(0, 0, cv.w, cv.h, "night")
    stars(cv, 30, 0, 30, seed=21)
    cv.layer()
    ground(cv, 40, seed=9)
    cv.text_c("THANKS FOR PLAYING", 120, 6, "yellow", shadow="red")
    cv.text("CONTINUE?", 88, 20, "white", shadow="ink")
    # countdown digits 9..0 stacked, one visible at a time
    for i in range(10):
        cv.layer(f"d d{i}")
        cv.text(str(i), 148, 20, "red", shadow="ink")
    cv.layer("bob")
    cv.sprite(HERO, 200, 22, HERO_MAP, flip=True)
    cv.layer()
    cv.sprite(SLIME, 26, 33, SLIME_MAP)
    return cv, ("Thanks for playing — continue?")


def main():
    files = {"hero": hero(), "player": card_final(), "inventory": inventory(), "footer": footer()}
    for k, (t, c) in HEADERS.items():
        files[k] = header(t, c)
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
