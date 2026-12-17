"""Tiny pixel-art SVG toolkit: a layer grid, a 5x7 bitmap font, sprites.

Everything is drawn in "pixel units"; the SVG viewBox is in units and the
width/height attributes scale it up, with crispEdges so it stays blocky.
"""

# --- palette (PICO-8 flavoured, plus a few extras) -------------------------
P = {
    "black": "#000000", "ink": "#1a1c2c", "navy": "#1d2b53", "plum": "#7e2553",
    "green": "#008751", "brown": "#ab5236", "dgray": "#5f574f", "lgray": "#c2c3c7",
    "white": "#fff1e8", "red": "#ff004d", "orange": "#ffa300", "yellow": "#ffec27",
    "lime": "#00e436", "blue": "#29adff", "lav": "#83769c", "pink": "#ff77a8",
    "peach": "#ffccaa", "night": "#0b0e24", "deep": "#141a3c", "violet": "#3a1f5d",
    "indigo": "#2a2465", "sky": "#c2f3ff", "dirt": "#6b3a2a", "teal": "#1e7f86",
}

# --- 5x7 font ---------------------------------------------------------------
_F = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. #..#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# #.#.# #..## #...# #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. ..#.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
- ..... ..... ..... .###. ..... ..... .....
_ ..... ..... ..... ..... ..... ..... #####
/ ....# ....# ...#. ..#.. .#... #.... #....
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
? .###. #...# ....# ..##. ..#.. ..... ..#..
> .#... ..#.. ...#. ....# ...#. ..#.. .#...
< ...#. ..#.. .#... #.... .#... ..#.. ...#.
' ..#.. ..#.. ..... ..... ..... ..... .....
# .#.#. ##### .#.#. .#.#. .#.#. ##### .#.#.
& .##.. #..#. .##.. .#... #.#.# #..#. .##.#
( ...#. ..#.. .#... .#... .#... ..#.. ...#.
) .#... ..#.. ...#. ...#. ...#. ..#.. .#...
* ..... #.#.# .###. ##### .###. #.#.# .....
@ .###. #...# #.### #.#.# #.### #.... .###.
= ..... ..... ##### ..... ##### ..... .....
| ..#.. ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
$ ..#.. .#### #.#.. .###. ..#.# ####. ..#..
% ##..# ##.#. ...#. ..#.. .#... .#.## #..##
~ ..... ..... .#... #.#.# ...#. ..... .....
^ ..#.. .#.#. #...# ..... ..... ..... .....
"""
FONT = {}
for line in _F.strip("\n").splitlines():
    ch, *rows = line.split(" ")
    FONT[ch] = rows
FONT[" "] = ["....."] * 7
# special glyphs
FONT["{star}"] = ["..#..", "..#..", "#####", ".###.", ".#.#.", "#...#", "....."]
FONT["{play}"] = ["#....", "##...", "###..", "####.", "###..", "##...", "#...."]
FONT["{heart}"] = [".....", ".#.#.", "#####", "#####", ".###.", "..#..", "....."]
FONT["{dot}"] = [".....", ".....", ".....", "..#..", ".....", ".....", "....."]


def tokens(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "{":
            j = s.index("}", i)
            out.append(s[i:j + 1]); i = j + 1
        else:
            out.append(s[i].upper()); i += 1
    return out


def text_w(s, size=1, track=1):
    n = len(tokens(s))
    return n * (5 + track) * size - track * size if n else 0


# --- layered canvas ----------------------------------------------------------
class Canvas:
    def __init__(self, w, h, scale):
        self.w, self.h, self.scale = w, h, scale
        self.layers = []          # [(css_class or None, {(x,y): color})]
        self.style = ""
        self.extra = []           # raw svg snippets appended at the end
        self.layer()

    def layer(self, cls=None):
        self.layers.append((cls, {}))
        return self

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.layers[-1][1][(x, y)] = P.get(c, c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def sprite(self, rows, x, y, cmap, flip=False):
        for j, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                if ch in cmap and cmap[ch]:
                    self.px(x + i, y + j, cmap[ch])

    def text(self, s, x, y, c, size=1, track=1, shadow=None, sdx=1, sdy=1):
        if shadow:
            self.text(s, x + sdx, y + sdy, shadow, size, track)
        cx = x
        for t in tokens(s):
            g = FONT.get(t, FONT["?"])
            for j, row in enumerate(g):
                for i, ch in enumerate(row):
                    if ch == "#":
                        self.rect(cx + i * size, y + j * size, size, size, c)
            cx += (5 + track) * size
        return cx

    def text_c(self, s, cx, y, c, size=1, **kw):
        return self.text(s, cx - text_w(s, size, kw.get("track", 1)) // 2, y, c, size, **kw)

    def box(self, x, y, w, h, fill, border, bevel=1, inner=None):
        """RPG dialog box: cut corners, 1px border, optional inner highlight."""
        self.rect(x + 1, y, w - 2, h, border)
        self.rect(x, y + 1, w, h - 2, border)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)
        if inner:
            self.rect(x + 2, y + 2, w - 4, 1, inner)
            self.rect(x + 2, y + 2, 1, h - 4, inner)

    def svg(self, title):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w * self.scale}" height="{self.h * self.scale}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{title}">',
            f"<title>{title}</title>",
        ]
        if self.style:
            out.append(f"<style>{self.style}</style>")
        for cls, grid in self.layers:
            if not grid:
                continue
            out.append(f'<g class="{cls}">' if cls else "<g>")
            out.extend(_runs(grid))
            out.append("</g>")
        out.extend(self.extra)
        out.append("</svg>")
        return "\n".join(out)


def _runs(grid):
    """Merge horizontal runs, then stack identical runs vertically."""
    rows = {}
    for (x, y), c in grid.items():
        rows.setdefault(y, {})[x] = c
    runs = []
    for y in sorted(rows):
        r = rows[y]
        xs = sorted(r)
        start = xs[0]
        for a, b in zip(xs, xs[1:] + [None]):
            if b is None or b != a + 1 or r[b] != r[a]:
                runs.append((start, y, a - start + 1, r[a]))
                start = b
    # vertical merge of identical (x, w, color) runs on consecutive rows
    open_, done = {}, []
    for x, y, w, c in runs:
        k = (x, w, c)
        if k in open_ and open_[k][1] + open_[k][3] == y:
            open_[k][3] += 1
        else:
            if k in open_:
                done.append(open_[k])
            open_[k] = [x, y, w, 1, c]
    done.extend(open_.values())
    by_c = {}
    for x, y, w, h, c in done:
        by_c.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
    return [f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by_c.items()]


def to_png(cv, path, scale=None):
    """Rasterise the canvas (static frame, all layers visible) for previewing."""
    import struct, zlib
    s = scale or cv.scale
    flat = {}
    for _, grid in cv.layers:
        flat.update(grid)
    raw = bytearray()
    for y in range(cv.h):
        row = bytearray([0])
        for x in range(cv.w):
            c = flat.get((x, y))
            px = bytes([int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255]) if c else b"\0\0\0\0"
            row += px * s
        raw += bytes(row) * s
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    hdr = struct.pack(">IIBBBBB", cv.w * s, cv.h * s, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", hdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


# --- shading helpers ------------------------------------------------------------
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def vgrad(cv, x0, y0, w, h, stops):
    """Vertical gradient through `stops`, ordered-dithered (4x4 Bayer)."""
    n = len(stops) - 1
    for y in range(y0, y0 + h):
        t = (y - y0) / max(1, h - 1) * n
        i = min(int(t), n - 1)
        f = t - i
        for x in range(x0, x0 + w):
            cv.px(x, y, stops[i + 1] if f * 16 > BAYER[y % 4][x % 4] + .5 else stops[i])


# chunky 8x8 display glyphs (2px stems) for the title logo
BIG = {
    "P": ["#######.", "##....##", "##....##", "##....##", "#######.", "##......", "##......", "##......"],
    "R": ["#######.", "##....##", "##....##", "#######.", "##..##..", "##...##.", "##....##", "##....##"],
    "A": ["..####..", ".##..##.", "##....##", "##....##", "########", "##....##", "##....##", "##....##"],
    "T": ["########", "########", "...##...", "...##...", "...##...", "...##...", "...##...", "...##..."],
    "H": ["##....##", "##....##", "##....##", "########", "########", "##....##", "##....##", "##....##"],
    "M": ["##....##", "###..###", "########", "##.##.##", "##....##", "##....##", "##....##", "##....##"],
    "E": ["########", "##......", "##......", "######..", "##......", "##......", "##......", "########"],
    "S": [".######.", "##....##", "##......", ".######.", "......##", "......##", "##....##", ".######."],
    "C": [".######.", "##....##", "##......", "##......", "##......", "##......", "##....##", ".######."],
    "V": ["##....##", "##....##", "##....##", "##....##", ".##..##.", ".##..##.", "..####..", "...##..."],
    "N": ["##....##", "###...##", "####..##", "##.##.##", "##..####", "##...###", "##....##", "##....##"],
    " ": ["........"] * 8,
}


def text_mask(s, size=1, bold=True, big=False, track=1):
    """Set of (x, y) pixels for a string. bold = 5x7 glyphs thickened sideways."""
    m, cx = set(), 0
    for t in tokens(s):
        g = BIG[t] if big else FONT.get(t, FONT["?"])
        gw = len(g[0]) + (1 if bold and not big else 0)
        for j, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == "#":
                    for k in ((0, 1) if bold and not big else (0,)):
                        for a in range(size):
                            for b in range(size):
                                m.add((cx + (i + k) * size + a, j * size + b))
        cx += (gw + track) * size
    return m


def mask_w(m):
    return max(x for x, _ in m) + 1 if m else 0


def dilate(m):
    return {(x + dx, y + dy) for x, y in m for dx in (-1, 0, 1) for dy in (-1, 0, 1)}


def fancy(cv, m, x, y, fill, outline="#1a1c2c", shadow=None, sd=2, hi=None):
    """Draw a mask with gradient fill (list of colours top->bottom), outline, drop shadow."""
    h = max(yy for _, yy in m) + 1
    if shadow:
        for px, py in dilate(m):
            for k in range(1, sd + 1):
                cv.px(x + px + k, y + py + k, shadow)
    for px, py in dilate(m):
        cv.px(x + px, y + py, outline)
    for px, py in m:
        c = fill[min(len(fill) - 1, py * len(fill) // h)]
        if hi and (px, py - 1) not in m:
            c = hi
        cv.px(x + px, y + py, c)
