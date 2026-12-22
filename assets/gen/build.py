#!/usr/bin/env python3
"""Generate the pixel art for the GitHub profile README and the playable level.

    python3 assets/gen/build.py                  # assets/hero.svg (sunset) + play/sprites.js
    python3 assets/gen/build.py --hero out.svg   # live hero only: phase from IST time,
                                                 # speech bubble from latest public push
    PHASE=night LAST_REPO=canvas-ui python3 assets/gen/build.py --hero /tmp/h.svg
    PREVIEW=/some/dir python3 assets/gen/build.py   # also writes PNG previews

The hourly `profile` workflow runs the --hero form and publishes the result to
the `output` branch, which the README links to. sprites.js is committed, so
the GitHub Pages build needs no Python.
"""
import argparse
import json
import os
import random
import urllib.request
from datetime import datetime, timedelta, timezone

from pixel import FONT, Canvas, text_w, to_png, vgrad, text_mask, mask_w, fancy

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..")
PLAY = os.path.join(HERE, "..", "..", "play")
USER = "Prathamesh-Chavan-232"
IST = timezone(timedelta(hours=5, minutes=30))   # no DST, so no tzdata needed
W = 320

# --- fixed palette ----------------------------------------------------------------
INK = "#1a1c2c"
TITLE_FILL = ["#fff6c2", "#ffe066", "#ffb233", "#ff7a2f", "#e8453c"]
TITLE_SHADOW = "#4a1f5c"
PAPER, MUTED = "#fff1e8", "#a7a3c9"
PANEL, PANEL_HI, PANEL_LO = "#1e1b38", "#3b3768", "#12101f"

GROUND_DAY = {"hi": "#b6f06a", "grass": "#6cc644", "dk": "#3f8f3a",
              "dirt": "#8a4b2f", "dirt_dk": "#6b3524", "stone": "#b0714a", "deep": "#4a2219"}

# --- time-of-day themes -------------------------------------------------------------
# body: (kind, x, y, r, core, ring). Everything the scene paints comes from here,
# so the hero and the game's sky stay in sync.
PHASES = {
    "dawn": {
        "sky": ["#2b2a6b", "#4b3f8a", "#7a55a0", "#b86aa6", "#ec8fa0", "#ffb8a0", "#ffe1b8"],
        "stars": (12, 18), "body": ("sun", 276, 80, 13, "#fff4d0", "#ffc9a0"),
        "cloud": {"w": "#fff0f0", "p": "#f8b8cc", "s": "#c07aa6"},
        "far": ("#8c6aac", "#b693d0"), "mid": ("#5e4088", "#7a58a4"), "tree": ("#32225a", "#45307a"),
        "ground": GROUND_DAY,
    },
    "day": {
        "sky": ["#2f6fd0", "#3f80dc", "#5293e6", "#68a7ee", "#80bbf3", "#9bcdf6", "#bfe2fa"],
        "stars": (0, 0), "body": ("sun", 262, 24, 11, "#fffbe0", "#ffe98a"),
        "cloud": {"w": "#ffffff", "p": "#e6f1ff", "s": "#b5cdee"},
        "far": ("#7f9fd4", "#a8c2ea"), "mid": ("#3f8a6a", "#5aa682"), "tree": ("#2a6a4c", "#3c8660"),
        "ground": GROUND_DAY,
    },
    "sunset": {
        "sky": ["#1b1442", "#2e1f5e", "#5a2d7a", "#9c3f86", "#e0607e", "#ff9a6b", "#ffd08a"],
        "stars": (36, 30), "body": ("sun", 248, 84, 18, "#fff1b0", "#ffd08a"),
        "cloud": {"w": "#ffe3ea", "p": "#f6a6c1", "s": "#b8649a"},
        "far": ("#7a4f9c", "#a678c8"), "mid": ("#4e2f7a", "#6c4596"), "tree": ("#2a1b4e", "#3b2766"),
        "ground": GROUND_DAY,
    },
    "night": {
        "sky": ["#04051a", "#080b26", "#0e1336", "#151b48", "#1c2458", "#232d68", "#2b3676"],
        "stars": (72, 80), "body": ("moon", 296, 20, 9, "#fff6d8", "#c9c3e6"),
        "cloud": {"w": "#5b5f96", "p": "#3d4078", "s": "#2a2c5c"},
        "far": ("#262a5c", "#353a78"), "mid": ("#1a1d4a", "#252a62"), "tree": ("#0f1130", "#191c46"),
        "ground": {"hi": "#5f9a4a", "grass": "#3a7038", "dk": "#264f2a",
                   "dirt": "#55301f", "dirt_dk": "#3d2016", "stone": "#7a4f3a", "deep": "#24110b"},
    },
}
# hour (0-23, local) -> phase. Shared with the game, which uses the visitor's clock.
PHASE_BY_HOUR = ["night"] * 5 + ["dawn"] * 3 + ["day"] * 9 + ["sunset"] * 3 + ["night"] * 4
assert len(PHASE_BY_HOUR) == 24

ANIM = (
    ".tw{animation:tw 2.4s steps(1) infinite}.tw1{animation-delay:-.8s}.tw2{animation-delay:-1.6s}"
    "@keyframes tw{0%{opacity:1}50%{opacity:.2}}"
    ".bob{animation:bob 1.2s steps(1) infinite}"
    "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(1px)}}"
    ".flt{animation:flt 2.4s steps(1) infinite}"
    "@keyframes flt{0%{transform:translateY(0)}50%{transform:translateY(-1px)}}"
    ".blink{animation:bl 1.2s steps(1) infinite}@keyframes bl{0%{opacity:1}50%{opacity:0}}"
)

# --- sprites (also exported to play/sprites.js) -----------------------------------------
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
SIGN = [
    ".KKKKKKKKKKKK.",
    "KwWWWWWWWWWWwK",
    "KWllllllllllWK",
    "KWWWWWWWWWWWWK",
    "KWllllllllWWWK",
    "KWWWWWWWWWWWWK",
    "KwwwwwwwwwwwwK",
    ".KKKKKpPKKKKK.",
    "......pP......",
    "......pP......",
    "......pP......",
    ".....KpPK.....",
]
SIGN_MAP = {"K": INK, "W": "#e09a4f", "w": "#b86f3c", "l": "#8a4b2f", "p": "#8a4b2f", "P": "#6b3524"}
GEM = [
    "...oooooo...",
    "..oCcCCcCo..",
    ".oCcCCCCcCo.",
    "oooooooooooo",
    ".oCCcCCcCCo.",
    "..oCCcCcCo..",
    "...oCCcCo...",
    "....oCCo....",
    ".....oo.....",
]
GEM_MAP = {"o": INK, "C": "#29adff", "c": "#c2f3ff"}


# --- scenery -----------------------------------------------------------------------------
def cloud(cv, T, x, y, w):
    rnd = random.Random(x * 7 + y)
    blobs = [(x + i, y + rnd.randrange(-2, 2), rnd.randrange(4, 7)) for i in range(0, w, 5)]
    cells = set()
    for bx, by, r in blobs:
        for yy in range(by - r, by + 1):
            for xx in range(bx - r, bx + r + 1):
                if (xx - bx) ** 2 + (yy - by) ** 2 <= r * r:
                    cells.add((xx, yy))
    bottom = max(yy for _, yy in cells)
    C = T["cloud"]
    for xx, yy in cells:
        c = C["w"] if (xx, yy - 2) not in cells else C["p"]
        if yy >= bottom - 1:
            c = C["s"]
        cv.px(xx, yy, c)


def ridge(cv, T, base, amp, cols, seed, step=3, trees=False):
    col, lit = cols
    tree, tree_lit = T["tree"]
    rnd = random.Random(seed)
    hs, h = [], base
    for x in range(cv.w + 1):
        if x % step == 0:
            h = max(base - amp, min(base, h + rnd.choice((-2, -1, -1, 0, 1, 1, 2))))
        hs.append(h)
    for x in range(cv.w):
        h = hs[x]
        cv.rect(x, h, 1, cv.h - h, col)
        if hs[x + 1] >= h:                        # lit where terrain falls away to the right
            cv.rect(x, h, 1, 2 if hs[x + 1] > h else 1, lit)
    if trees:
        x = rnd.randrange(4)
        while x < cv.w:
            th = rnd.randrange(5, 10)
            top = hs[min(x, cv.w - 1)] - th + 2
            for j in range(th):
                half = j // 2
                cv.rect(x - half, top + j, half * 2 + 1, 1, tree)
                cv.px(x + half, top + j, tree_lit)
            x += rnd.randrange(4, 9)


def ground(cv, T, y, seed=3):
    G = T["ground"]
    rnd = random.Random(seed)
    cv.rect(0, y, cv.w, cv.h - y, G["dirt"])
    cv.rect(0, y, cv.w, 1, G["hi"])
    cv.rect(0, y + 1, cv.w, 2, G["grass"])
    cv.rect(0, y + 3, cv.w, 1, G["dk"])
    for x in range(0, cv.w):                       # grass drips over the dirt edge
        if rnd.random() < .3:
            cv.px(x, y + 4, G["dk"])
        if x % 3 == 0 and rnd.random() < .4:
            cv.px(x, y - 1, G["grass"])
    for ty, row in enumerate(range(y + 6, cv.h, 6)):  # 12x6 soil tiles with stones
        off = 6 if ty % 2 else 0
        cv.rect(0, row, cv.w, 1, G["dirt_dk"])
        for x in range(off, cv.w, 12):
            cv.rect(x, row, 1, 6, G["dirt_dk"])
            if rnd.random() < .35:
                sx, sy = x + rnd.randrange(3, 9), row + rnd.randrange(2, 4)
                cv.rect(sx, sy, 2, 1, G["stone"])
                cv.px(sx, sy + 1, G["deep"])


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
    if not n:
        return
    rnd = random.Random(seed)
    for g in range(3):
        cv.layer(f"tw tw{g}")
        for _ in range(n // 3):
            x, y = rnd.randrange(cv.w), rnd.randrange(1, bottom)
            cv.px(x, y, rnd.choice((PAPER, "#c2f3ff", "#ffe066")))
    cv.layer()


def sky_body(cv, T):
    kind, sx, sy, r, core, ring = T["body"]
    for y in range(sy - r - 3, sy + r + 4):
        for x in range(sx - r - 3, sx + r + 4):
            d2 = (x - sx) ** 2 + (y - sy) ** 2
            if kind == "moon":
                bite = (x - sx - r // 2) ** 2 + (y - sy + r // 3) ** 2 <= r * r   # crescent
                if d2 <= r * r and not bite:
                    cv.px(x, y, core)
                elif d2 <= (r + 2) ** 2 and (x + y) % 3 == 0 and not bite:
                    cv.px(x, y, ring)
                continue
            if d2 <= r * r:
                cv.px(x, y, core if d2 < (r - 3) ** 2 else ring)
            elif d2 <= (r + 3) ** 2 and (x + y) % 2 == 0:
                cv.px(x, y, ring)


def bubble(cv, text, x, y):
    """Speech bubble whose tail points down-left at the hero's head."""
    w, h = text_w(text) + 8, 11
    cv.box(x, y, w, h, PAPER, INK)
    cv.rect(x + 3, y + h - 1, 3, 1, PAPER)          # open the border for the tail
    cv.px(x + 2, y + h - 1, INK)
    cv.px(x + 6, y + h - 1, INK)
    cv.rect(x + 3, y + h, 2, 1, PAPER)
    cv.px(x + 2, y + h, INK)
    cv.px(x + 5, y + h, INK)
    cv.rect(x + 2, y + h + 1, 3, 1, INK)
    cv.text(text, x + 4, y + 2, INK)


# --- live data -----------------------------------------------------------------------------
def phase_now():
    return PHASE_BY_HOUR[datetime.now(IST).hour]


def last_repo():
    """Name of the repo in the latest public push, or None (offline, rate limit...)."""
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/events/public?per_page=30",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-hero"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            events = json.load(r)
    except Exception as e:                          # the hero must still render
        print(f"events API failed: {e}")
        return None
    for ev in events:
        name = ev["repo"]["name"].split("/")[-1]
        if ev["type"] == "PushEvent" and name != USER:   # README edits aren't "work"
            return name
    return None


# --- hero banner -------------------------------------------------------------------------
def hero(phase="sunset", repo=None):
    T = PHASES[phase]
    cv = Canvas(W, 124, 3)
    cv.style = ANIM
    vgrad(cv, 0, 0, W, 96, T["sky"])
    stars(cv, *T["stars"], seed=7)
    sky_body(cv, T)
    cloud(cv, T, 22, 58, 30)
    cloud(cv, T, 268, 40, 22)
    ridge(cv, T, 86, 16, T["far"], seed=11, step=4)
    ridge(cv, T, 94, 8, T["mid"], seed=5, step=3, trees=True)
    ground(cv, T, 102)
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
    cv.layer()
    if repo:
        bubble(cv, "WORKING ON " + repo[:24], 50, 73)
    cv.layer("bob")
    cv.sprite(HERO, 31, 85, HERO_MAP)
    cv.layer()
    cv.sprite(SLIME, 196, 96, SLIME_MAP)
    alt = f"Pixel-art title screen at {phase}: Prathamesh Chavan, full-stack, game dev, ML."
    if repo:
        alt += f" Currently working on {repo}."
    return cv, alt


# --- game data export ------------------------------------------------------------------------
def export_js(path):
    data = {
        "FONT": FONT, "HERO": HERO, "HERO_MAP": HERO_MAP, "SLIME": SLIME, "SLIME_MAP": SLIME_MAP,
        "SIGN": SIGN, "SIGN_MAP": SIGN_MAP, "GEM": GEM, "GEM_MAP": GEM_MAP,
        "PHASES": PHASES, "PHASE_BY_HOUR": PHASE_BY_HOUR,
        "INK": INK, "PAPER": PAPER, "MUTED": MUTED, "PANEL": PANEL, "PANEL_HI": PANEL_HI,
        "TITLE_FILL": TITLE_FILL,
    }
    lines = ["// Generated by assets/gen/build.py. Do not edit: change the Python and re-run."]
    lines += [f"export const {k} = {json.dumps(v)};" for k, v in data.items()]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{os.path.relpath(path)}  {os.path.getsize(path) // 1024} KiB")


def write_svg(cv, alt, path):
    svg = cv.svg(alt)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        f.write(svg + "\n")
    print(f"{os.path.relpath(path)}  {len(svg) // 1024} KiB  ({alt})")
    if os.environ.get("PREVIEW"):
        to_png(cv, os.path.join(os.environ["PREVIEW"], os.path.basename(path)[:-4] + ".png"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hero", metavar="SVG", help="write only the live hero to this path")
    args = ap.parse_args()
    if args.hero:
        phase = os.environ.get("PHASE") or phase_now()
        repo = os.environ.get("LAST_REPO") or last_repo()
        write_svg(*hero(phase, repo), args.hero)
        return
    write_svg(*hero("sunset"), os.path.join(ASSETS, "hero.svg"))   # static fallback
    export_js(os.path.join(PLAY, "sprites.js"))


if __name__ == "__main__":
    main()
