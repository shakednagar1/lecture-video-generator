from engine import *
import math
import re
import numpy as np
from PIL import Image, ImageDraw

L6 = "Lecturs/iml_2026_27_week06_student.pdf"
R6 = "Recitations/Recitation 6.pdf"
R7 = "Recitations/Recitation 7.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EX24 = "exams/67577_2024_2_2_1.pdf"

S = Scene
FWD, BWD, LOC = GREEN, RED, ORANGE   # forward values (green, as in the exam), gradients (red), local derivatives (orange)
PANEL = PANEL2

# ======================================================================
# generic drawing helpers (same style as the pilot scripts and part b)
# ======================================================================
def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def card(d, xy, title=None, fill=CARD, outline=EDGE, tcolor=PURPLE, tsize=36, width=3):
    d.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=width)
    if title:
        d.text((xy[0] + 28, xy[1] + 14), title, font=font(tsize, True), fill=tcolor)

def table(d, x0, y0, colw, rowh, rows, size=32, header=True, hl_rows=(), colors=None, upto=None):
    colors = colors or {}
    y = y0
    n = len(rows) if upto is None else upto
    for r, row in enumerate(rows[:n]):
        x = x0
        h = rowh[r] if isinstance(rowh, (list, tuple)) else rowh
        for c, cell in enumerate(row):
            hdr = header and r == 0
            fill = PALE_PU if hdr else (PALE_OR if r in hl_rows else CARD)
            d.rounded_rectangle([x, y, x + colw[c], y + h], radius=10, fill=fill, outline=(PURPLE if hdr else EDGE), width=2)
            col = colors.get((r, c), PURPLE if hdr else INK)
            center_text(d, x + colw[c] / 2, y + h / 2, cell, size, col, hdr or c == 0, maxw=colw[c] - 16)
            x += colw[c]
        y += h
    return y

def code_block(d, x0, y0, lines, size=30, w=1500, hl=None, comments=None, ccol=None, lh=None):
    """Monospace code panel. hl: {line_index: fill}; comments: {line_index: (text, colour)} drawn at x0+ccol."""
    f = font(size, mono=True)
    fc = font(max(22, size - 6))
    lh = lh or int(size * 1.5)
    h = lh * len(lines) + 30
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=16, fill=PANEL2, outline=EDGE, width=2)
    for i, l in enumerate(lines):
        y = y0 + 15 + i * lh
        if hl and i in hl:
            d.rounded_rectangle([x0 + 8, y - 2, x0 + w - 8, y + lh - 6], radius=8, fill=hl[i])
        d.text((x0 + 24, y), l, font=f, fill=INK)
        if comments and i in comments:
            t, c = comments[i]
            d.text((x0 + (ccol or w // 2), y + 2), t, font=fc, fill=c)
    return y0 + h

def mat(d, x, y, rows, cw=84, ch=54, size=34, color=INK, bcolor=GREY, colors=None):
    """Matrix with square brackets. Returns (x0, y0, x1, y1)."""
    colors = colors or {}
    n, m = len(rows), len(rows[0])
    w, h = cw * m, ch * n
    for sx in (x, x + w):
        d.line([(sx, y), (sx, y + h)], fill=bcolor, width=4)
        s = 12 if sx == x else -12
        d.line([(sx, y), (sx + s, y)], fill=bcolor, width=4)
        d.line([(sx, y + h), (sx + s, y + h)], fill=bcolor, width=4)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            center_text(d, x + cw * (j + 0.5), y + ch * (i + 0.5), str(v), size, colors.get((i, j), color), False)
    return (x, y, x + w, y + h)

def axes(d, rect, xr, yr, xt=(), yt=(), size=24, bg=PANEL2):
    x0, y0, x1, y1 = rect
    mp = lambda x, y: (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))
    d.rectangle(rect, fill=bg, outline=EDGE, width=2)
    if xr[0] <= 0 <= xr[1]:
        d.line([mp(0, yr[0]), mp(0, yr[1])], fill=DIM, width=2)
    if yr[0] <= 0 <= yr[1]:
        d.line([mp(xr[0], 0), mp(xr[1], 0)], fill=DIM, width=2)
    for t in xt:
        p = mp(t, yr[0]); d.line([(p[0], y1), (p[0], y1 + 8)], fill=GREY, width=2)
        center_text(d, p[0], y1 + 26, f"{t:g}", size, GREY)
    for t in yt:
        p = mp(xr[0], t); d.line([(x0 - 8, p[1]), (x0, p[1])], fill=GREY, width=2)
        d.text((x0 - 14 - d.textlength(f"{t:g}", font=font(size)), p[1] - size * 0.7), f"{t:g}", font=font(size), fill=GREY)
    return mp

def curve(d, mp, f, xr, yr, color, width=5, n=400):
    pts = []
    for x in np.linspace(xr[0], xr[1], n):
        y = min(max(f(x), yr[0]), yr[1])
        pts.append(mp(x, y))
    d.line(pts, fill=color, width=width, joint="curve")

def net(d, layers, x0, x1, ymid, gap=90, colors=None, r=24, edge=EDGE, edge_w=2, labels=None, hl=None):
    """Fully connected network picture. layers: node counts. labels: {(layer, idx): text}. Returns centres[layer][idx]."""
    colors = colors or [(PALE_PK, PINK)] + [(PALE_TE, CYAN)] * (len(layers) - 2) + [(PALE_GR, GREEN)]
    xs = [x0 + (x1 - x0) * i / max(1, len(layers) - 1) for i in range(len(layers))]
    cen = [[(xs[l], ymid + (i - (n - 1) / 2) * gap) for i in range(n)] for l, n in enumerate(layers)]
    for l in range(len(layers) - 1):
        for a in cen[l]:
            for b in cen[l + 1]:
                d.line([a, b], fill=edge, width=edge_w)
    for l, pts in enumerate(cen):
        for i, c in enumerate(pts):
            fill, out = colors[l]
            circle(d, c, r, fill=fill, outline=out, width=4 if (hl and (l, i) in hl) else 3)
            if labels and (l, i) in labels:
                center_text(d, c[0], c[1], labels[(l, i)], 24, INK, True)
    return cen

def where_painter(step, cards, cur=4):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            c = i == cur
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if c else CARD), outline=(PURPLE if c else EDGE), color=(PURPLE if c else GREY), size=30, bold=c)
        center_text(d, 200 + (1720 - 200) * cur / 6, 220, "we are here", 28, ORANGE, True)
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(46, True), fill=c)
            text_block(d, (x + 30, 545), s, 36, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def sc(title, painter, say, **kw):
    return Scene(custom(title, painter), say, **kw)

# ======================================================================
# computation graph in the exam format (2026 Moed A, Q4): forward values green above the wire, gradients red below
# ======================================================================
AQ4_LEAVES = {"w0": (140, 300, 1.00, "J"), "x0": (140, 400, 3.00, "I"), "w1": (140, 540, 2.00, "H"), "x1": (140, 640, -2.00, "G"), "w2": (140, 800, -1.00, "F")}
AQ4_GATES = {"*a": (470, 350, "*"), "*b": (470, 590, "*"), "+c": (830, 470, "+"), "+d": (1180, 610, "+"), "+1": (1450, 610, "+1"), "inv": (1700, 610, "1/x")}
AQ4_GRAD = {"A": "-1", "B": "-1", "C": "-1", "D": "-1", "E": "-1", "F": "-1", "G": "-2", "H": "2", "I": "-1", "J": "-3"}

def _aq4_wires():
    w = {}
    for nm, (x, y, v, let) in AQ4_LEAVES.items():
        w[let] = ((x, y), (x + 100, y), {"w0": "*a", "x0": "*a", "w1": "*b", "x1": "*b", "w2": "+d"}[nm], f"{v:.2f}", nm)
    for let, src, dst, val in [("D", "*a", "+c", "3.00"), ("E", "*b", "+c", "-4.00"), ("C", "+c", "+d", "-1.00"), ("B", "+d", "+1", "-2.00"), ("A", "+1", "inv", "-1.00")]:
        sx, sy, _ = AQ4_GATES[src]
        w[let] = ((sx + 44, sy), (sx + 44 + 90, sy), dst, val, None)
    return w
AQ4_WIRES = _aq4_wires()

def p_aq4(fwd=True, solved=(), hl_gate=None, hl_wires=(), callout=None, out_grad=True, letters=True, note=None, fwd_only=None):
    solved = set(solved)
    def p(d, im):
        for let, (src, lab, dst, val, nm) in AQ4_WIRES.items():
            gx, gy, _ = AQ4_GATES[dst]
            hot = let in hl_wires
            col = ORANGE if hot else GREY
            end = (lab[0] + 40, lab[1])
            d.line([src, end], fill=col, width=4)
            ang = math.atan2(gy - end[1], gx - end[0])
            tip = (gx - 44 * math.cos(ang), gy - 44 * math.sin(ang))
            d.line([end, tip], fill=col, width=4)
            if nm:
                d.text((src[0] - 78, src[1] - 22), nm, font=font(30), fill=GREY)
            if fwd and (fwd_only is None or let in fwd_only):
                center_text(d, lab[0], lab[1] - 26, val, 28, FWD, True)
            if let in solved:
                center_text(d, lab[0], lab[1] + 30, f"{let} = {AQ4_GRAD[let]}.00", 28, BWD, True)
            elif letters:
                center_text(d, lab[0], lab[1] + 30, let, 30, (ORANGE if hot else GREY), True)
        for k, (x, y, t) in AQ4_GATES.items():
            hot = hl_gate == k
            circle(d, (x, y), 44, fill=(PALE_PU if hot else CARD), outline=(PURPLE if hot else EDGE), width=5 if hot else 3)
            center_text(d, x, y, t, 32, INK, True)
        gx, gy, _ = AQ4_GATES["inv"]
        d.line([(gx + 44, gy), (gx + 190, gy)], fill=GREY, width=4)
        if fwd: center_text(d, gx + 120, gy - 26, "-1.00", 28, FWD, True)
        if out_grad: center_text(d, gx + 120, gy + 30, "1.00", 28, BWD, True)
        if callout:
            lines, col = callout
            h = 28 + 44 * len(lines)
            card(d, (1000, 790, 1840, 790 + h), None, fill=PALE_OR, outline=col, width=3)
            for k, t in enumerate(lines):
                center_text(d, 1420, 790 + 14 + 22 + 44 * k, t, 30, col, True)
        if note:
            caption_box(d, note)
    return p

# ======================================================================
# a single gate with forward and backward numbers
# ======================================================================
GATES = {
    "plus":  dict(sym="+",   ins=[3, -4], out=-1, up=-1, loc=["local derivatives: 1 and 1", "a plus gate COPIES the upstream gradient"], res=[-1, -1], rule="da = up x 1 = -1     db = up x 1 = -1"),
    "times": dict(sym="*",   ins=[3, -2], out=-6, up=2, loc=["local derivatives: d(ab)/da = b,  d(ab)/db = a", "a times gate SWAPS the inputs"], res=[-4, 6], rule="da = up x b = 2 x (-2) = -4     db = up x a = 2 x 3 = 6"),
    "plus1": dict(sym="+1",  ins=[4], out=5, up=3, loc=["local derivative of (a + 1) is 1", "the constant just disappears"], res=[3], rule="da = up x 1 = 3"),
    "inv":   dict(sym="1/x", ins=[2], out=0.5, up=1, loc=["local derivative of 1/a is -1/a^2", "here -1/4 = -0.25"], res=[-0.25], rule="da = up x (-1/a^2) = 1 x (-0.25) = -0.25"),
}

def p_gate(kind, step):
    g = GATES[kind]
    def p(d, im):
        cx, cy = 900, 520
        circle(d, (cx, cy), 80, fill=CARD, outline=PURPLE, width=5)
        center_text(d, cx, cy, g["sym"], 54, INK, True)
        n = len(g["ins"])
        ys = [cy] if n == 1 else [cy - 110, cy + 110]
        for k, yy in enumerate(ys):
            tgt = (cx - 80, cy) if n == 1 else (cx - 56, cy + (yy - cy) * 0.5)
            d.line([(350, yy), (560, yy), tgt], fill=GREY, width=5)
            center_text(d, 455, yy - 34, f"{g['ins'][k]:g}", 40, FWD, True)
            if step >= 3:
                center_text(d, 455, yy + 40, f"{g['res'][k]:g}", 40, BWD, True)
        d.line([(cx + 80, cy), (1500, cy)], fill=GREY, width=5)
        center_text(d, 1300, cy - 36, f"{g['out']:g}", 40, FWD, True)
        if step >= 1:
            center_text(d, 1300, cy + 40, f"{g['up']:g}", 40, BWD, True)
            center_text(d, 1300, cy + 92, "upstream gradient (from the right)", 26, BWD)
        if step >= 2:
            card(d, (330, 760, 1590, 760 + 28 + 46 * len(g["loc"])), None, fill=PALE_OR, outline=ORANGE)
            for k, t in enumerate(g["loc"]):
                center_text(d, 960, 760 + 42 + 46 * k, t, 32, ORANGE, True)
        if step >= 3:
            center_text(d, 960, 190, g["rule"], 36, BWD, True)
        center_text(d, 455, 250, "green: forward values", 28, FWD)
        center_text(d, 1300, 250, "red: gradients", 28, BWD)
    return p


# ======================================================================
# the 2 -> 3 -> 1 network of Recitation 7 slides 23-25, drawn as matrix equations
# ======================================================================
def eq_row(d, x, yc, items, cw=80, ch=52, size=34, dim=False):
    """items: ('m', rows, colour, {(i,j): colour}) | ('t', text, colour). Returns the x where the row ends."""
    for it in items:
        if it[0] == "m":
            rows = it[1]; n, m = len(rows), len(rows[0])
            col = GREY if dim else it[2]
            cols = {} if dim else (it[3] if len(it) > 3 else {})
            mat(d, x, yc - ch * n / 2, rows, cw, ch, size, color=col, colors=cols)
            x += cw * m + 26
        else:
            f = font(size + 6, True)
            w = d.textlength(it[1], font=f)
            d.text((x, yc - (size + 6) * 0.68), it[1], font=f, fill=(GREY if dim else it[2]))
            x += w + 26
    return x

def p_rows(rows, n, note=None, size=34):
    """rows: list of (label, items, height). Show the first n rows; the newest is bright, the older ones grey.
    The height is computed from the tallest matrix in the row (the given value is ignored)."""
    CH = 50
    def p(d, im):
        y = 168
        for i, (lab, items, _h) in enumerate(rows[:n]):
            act = i == n - 1
            h = max([CH * len(it[1]) for it in items if it[0] == "m"] + [CH])
            d.text((100, y), lab, font=font(28, True), fill=(CYAN if act else DIM))
            eq_row(d, 130, y + 38 + h / 2, items, cw=78, ch=CH, size=size, dim=not act)
            y += 38 + h + 30
        if note:
            caption_box(d, note)
    return p

M = lambda rows, col=INK, hl=None: ("m", rows, col, hl or {})
T = lambda s, col=INK: ("t", s, col)
W1 = [["1", "0"], ["0", "1"], ["1", "-1"]]
X0 = [["1"], ["2"]]
Z0 = [["0"], ["0"], ["0"]]

FWD_ROWS = [
    ("layer 1, linear:   z1 = W1 x + b1", [M(W1), T("x"), M(X0, CYAN), T("+"), M(Z0), T("="), M([["1"], ["2"], ["-1"]], FWD)], 156),
    ("ReLU, entry by entry:   a1 = max(0, z1)", [M([["1"], ["2"], ["-1"]]), T("ReLU  gives"), M([["1"], ["2"], ["0"]], FWD, {(2, 0): PINK})], 156),
    ("layer 2, linear, no activation:   a2 = z2 = W2 a1 + b2", [M([["1", "1", "-1"]]), T("x"), M([["1"], ["2"], ["0"]]), T("+"), T("0"), T("="), M([["3"]], FWD)], 52),
    ("loss:   L = 1/2 (a2 - y)^2   with y = 1", [T("L  =  1/2 x (3 - 1)^2  =  1/2 x 4  =  2", FWD)], 52),
]
BWD_A = [
    ("start at the loss:   dL/dz2 = dL/da2 = a2 - y", [T("3 - 1  =  2", BWD)], 52),
    ("layer 2 weights:   dL/dW2 = dL/dz2 x (a1)^T,   dL/db2 = dL/dz2", [T("2", BWD), T("x"), M([["1", "2", "0"]], FWD), T("="), M([["2", "4", "0"]], BWD), T("    dL/db2 = 2", BWD)], 52),
    ("pass back to the hidden layer:   dL/da1 = (W2)^T x dL/dz2", [M([["1"], ["1"], ["-1"]]), T("x"), T("2", BWD), T("="), M([["2"], ["2"], ["-2"]], BWD)], 156),
]
BWD_B = [
    ("through the ReLU:   dL/dz1 = dL/da1  (entrywise)  1(z1 > 0)", [M([["2"], ["2"], ["-2"]], BWD), T("*"), M([["1"], ["1"], ["0"]], FWD, {(2, 0): PINK}), T("="), M([["2"], ["2"], ["0"]], BWD, {(2, 0): PINK})], 156),
    ("layer 1 weights:   dL/dW1 = dL/dz1 x (x)^T", [M([["2"], ["2"], ["0"]], BWD), T("x"), M([["1", "2"]], CYAN), T("="), M([["2", "4"], ["2", "4"], ["0", "0"]], BWD, {(2, 0): PINK, (2, 1): PINK})], 156),
    ("layer 1 bias:   dL/db1 = dL/dz1", [T("b1:  ", INK), M([["2"], ["2"], ["0"]], BWD)], 156),
]
UPD1 = [
    ("learning rate 1:   W1  <-  W1 - dL/dW1", [M(W1), T("-"), M([["2", "4"], ["2", "4"], ["0", "0"]], BWD), T("="), M([["-1", "-4"], ["-2", "-3"], ["1", "-1"]], FWD)], 156),
    ("b1  <-  b1 - dL/db1", [M(Z0), T("-"), M([["2"], ["2"], ["0"]], BWD), T("="), M([["-2"], ["-2"], ["0"]], FWD)], 156),
    ("W2  <-  W2 - dL/dW2   and   b2  <-  b2 - dL/db2", [M([["1", "1", "-1"]]), T("-"), M([["2", "4", "0"]], BWD), T("="), M([["-1", "-3", "-1"]], FWD), T("  b2 = 0 - 2 = -2", FWD)], 52),
]
CHK1 = [
    ("new forward pass:   z1 = W1 x + b1", [M([["-1", "-4"], ["-2", "-3"], ["1", "-1"]]), T("x"), M(X0, CYAN), T("+"), M([["-2"], ["-2"], ["0"]]), T("="), M([["-11"], ["-10"], ["-1"]], FWD)], 156),
    ("ReLU:   a1 = max(0, z1)   (every unit is OFF)", [M([["-11"], ["-10"], ["-1"]]), T("ReLU  gives"), M([["0"], ["0"], ["0"]], FWD, {(0, 0): PINK, (1, 0): PINK, (2, 0): PINK})], 156),
    ("output and loss", [T("a2 = b2 = -2,      L = 1/2 x (-2 - 1)^2 = 4.5   (was 2: WORSE)", RED)], 52),
]
UPD01 = [
    ("learning rate 0.1:   W1  <-  W1 - 0.1 dL/dW1", [M([["0.8", "-0.4"], ["-0.2", "0.6"], ["1", "-1"]], FWD)], 156),
    ("b1  <-  b1 - 0.1 dL/db1", [M([["-0.2"], ["-0.2"], ["0"]], FWD)], 156),
    ("W2  <-  W2 - 0.1 dL/dW2   and   b2", [M([["0.8", "0.6", "-1"]], FWD), T("  b2 = -0.2", FWD)], 52),
]
CHK01 = [
    ("new forward pass:   z1 = W1 x + b1", [M([["0.8", "-0.4"], ["-0.2", "0.6"], ["1", "-1"]]), T("x"), M(X0, CYAN), T("+"), M([["-0.2"], ["-0.2"], ["0"]]), T("="), M([["-0.2"], ["0.8"], ["-1"]], FWD)], 156),
    ("ReLU:   a1 = max(0, z1)", [M([["-0.2"], ["0.8"], ["-1"]]), T("ReLU  gives"), M([["0"], ["0.8"], ["0"]], FWD)], 156),
    ("output and loss", [T("a2 = 0.6 x 0.8 - 0.2 = 0.28,    L = 1/2 x (0.28 - 1)^2 = 0.2592   (was 2: MUCH BETTER)", GREEN)], 52),
]

def p_net_ex(stage):
    """stage 0: the architecture, stage 1: forward values on the nodes, stage 2: dead unit marked, gradient values below"""
    def p(d, im):
        layers = [2, 3, 1]
        names = [["x1", "x2"], ["h1", "h2", "h3"], ["a2"]]
        fw = [["1", "2"], ["1", "2", "0"], ["3"]]
        gr = [None, ["2", "2", "0"], ["2"]]
        cen = net(d, layers, 300, 1000, 560, gap=170, r=46, edge_w=3)
        for l, pts in enumerate(cen):
            for i, c in enumerate(pts):
                dead = stage >= 2 and l == 1 and i == 2
                if dead:
                    circle(d, c, 46, fill=PALE_RE, outline=PINK, width=5)
                center_text(d, c[0], c[1], names[l][i], 30, INK, True)
                if stage >= 1:
                    center_text(d, c[0], c[1] - 68, fw[l][i], 34, FWD, True)
                if stage >= 2 and gr[l]:
                    center_text(d, c[0], c[1] + 68, gr[l][i], 32, BWD, True)
        for l, t in enumerate(["input (2 numbers)", "hidden: 3 ReLU units", "output: 1, linear"]):
            center_text(d, cen[l][0][0], 250, t, 28, GREY)
        card(d, (1110, 250, 1840, 900), "The numbers of slide 23", fill=CARD)
        d.text((1140, 330), "x = (1, 2),   y = 1,   L = 1/2 (a2 - y)^2", font=font(30, True), fill=CYAN)
        eq_row(d, 1140, 480, [T("W1 ="), M(W1, INK), T("  b1 = 0")], size=30, cw=70, ch=46)
        eq_row(d, 1140, 620, [T("W2 ="), M([["1", "1", "-1"]], INK), T("  b2 = 0")], size=30, cw=70, ch=46)
        text_block(d, (1140, 690), "Every hidden unit has a ReLU. The output has NO activation.", 30, GREY, maxw=660)
        if stage >= 2:
            text_block(d, (1140, 780), "h3 is OFF (z = -1): its gradient is 0 and nothing flows to its weights.", 30, PINK, True, maxw=660)
        if stage >= 1:
            center_text(d, 650, 930, "green: forward values        red: gradients dL/dz", 28, GREY)
    return p


VIDEO = {
    "id": "v14b-backprop-practice-pytorch",
    "number": 14.5,
    "label": "14b",
    "lecture": 6,
    "lecture_title": "Neural networks and backpropagation",
    "title": "Backpropagation in practice and PyTorch",
    "subtitle": "The recitation's matrix example with a learning rate that overshoots, the gate rules, the lecturer's Moed A question 4 and 2024 question 5 step by step, then tensors, a model, the training loop and an optimization exam question in PyTorch",
    "source": "Week 6, slides 33-48 (applied); Recitation 7, slides 19-25; Recitation 6, slides 34-47; 2026 Moed A, Question 4; 2024 Moed B, Questions 1 and 5",
    "recitation": "Recitation 7, slides 19-25; Recitation 6, slides 34-47",
}

# ======================================================================
# painters for part d
# ======================================================================
def p_code(lines, upto=None, hl=None, comments=None, note=None, y0=180, size=None, w=1720, ccol=None, lh=None):
    """A code panel. lines: list of str. upto: how many lines are shown. hl: {line: fill}. comments: {line: (text, colour)}.
    The font size is chosen so that the longest line fits (and leaves room for the comment column if ccol is given)."""
    n = len(lines) if upto is None else upto
    comments = {k: v for k, v in (comments or {}).items() if k < n}
    hl = {k: v for k, v in (hl or {}).items() if k < n}
    longest = max(len(x) for x in lines)
    room = (ccol - 70) if ccol else (w - 70)
    sz = max(24, min(40, int(room / (0.56 * longest))))
    avail = (905 if note else 990) - y0 - 30
    line_h = min(int(sz * 1.75), int(avail / len(lines)))
    def p(d, im):
        code_block(d, 100, y0, lines[:n], size=sz, w=w, hl=hl, comments=comments, ccol=ccol, lh=line_h)
        if note:
            caption_box(d, note)
    return p

def p_tensor(step):
    """Recitation 6, slide 34: the fields of a tensor, and what autograd adds."""
    def p(d, im):
        def field_card(x0, title, rows):
            d.rounded_rectangle([x0, 200, x0 + 760, 640], radius=18, fill=CARD, outline=EDGE, width=3)
            d.text((x0 + 26, 214), title, font=font(30, True, mono=True), fill=PURPLE)
            for i, (k, v, col) in enumerate(rows):
                d.text((x0 + 40, 290 + i * 66), f"{k} =", font=font(32, mono=True), fill=GREY)
                d.text((x0 + 330, 290 + i * 66), v, font=font(32, True, mono=True), fill=col)
        rq = step >= 1
        g = "tensor(3.)" if step >= 3 else "None"
        field_card(100, "a = torch.tensor(2.0" + (", requires_grad=True)" if rq else ")"), [
            ("data", "tensor(2.)", INK), ("grad", g, (BWD if step >= 3 else INK)), ("grad_fn", "None", INK), ("is_leaf", "True", INK),
            ("requires_grad", "True" if rq else "False", (ORANGE if rq else INK))])
        if step >= 2:
            field_card(1060, "c = a * b      (b = tensor(3.))", [
                ("data", "tensor(6.)", INK), ("grad", "None", INK), ("grad_fn", "<MulBackward0>", ORANGE), ("is_leaf", "False", INK), ("requires_grad", "True", INK)])
            arrow(d, (870, 420), (1050, 420), CYAN, 5, 18)
            center_text(d, 960, 380, "a * b", 28, CYAN, True)
        if step == 0:
            caption_box(d, "A tensor is an array of numbers with five fields. By default it does not track gradients.")
        elif step == 1:
            caption_box(d, "requires_grad=True: PyTorch will track every operation that uses this tensor.")
        elif step == 2:
            caption_box(d, "The result c remembers HOW it was made (grad_fn): that memory is the computation graph.")
        else:
            caption_box(d, "c.backward() walks the graph backward: a.grad = (gradient of c) x b = 1 x 3 = 3. A times gate swaps!")
    return p

def p_shapes(step):
    """Recitation 6, slide 44: the shape of the data after each layer, for a batch of 64 images."""
    def p(d, im):
        names = [("input", "[64, 1, 28, 28]"), ("Flatten", "[64, 784]"), ("Linear\n784 -> 512", "[64, 512]"), ("ReLU", "[64, 512]"),
                 ("Linear\n512 -> 512", "[64, 512]"), ("ReLU", "[64, 512]"), ("Linear\n512 -> 10", "[64, 10]")]
        bw, gap = 214, 36
        x0 = (W - (7 * bw + 6 * gap)) // 2
        for i, (nm, sh) in enumerate(names[:step]):
            x = x0 + i * (bw + gap)
            col = {0: PINK, 1: ORANGE, 3: TEAL, 5: TEAL, 6: GREEN}.get(i, CYAN)
            fill = PALE_PK if i == 0 else (PALE_GR if i == 6 else CARD)
            box(d, (x, 380, x + bw, 500), nm, fill=fill, outline=col, size=28, color=INK, bold=True)
            center_text(d, x + bw / 2, 540, sh, 28, col, True)
            if i > 0:
                arrow(d, (x - gap + 2, 440), (x - 2, 440), GREY, 4, 12)
        d.text((100, 190), "A batch of 64 greyscale images of 28 x 28 pixels flows through the model:", font=font(34, True), fill=INK)
        center_text(d, 960, 640, "shape = [batch size, features]", 30, GREY)
        if step >= 7:
            box(d, (330, 740, 1590, 830), "logits [64, 10]  ->  nn.CrossEntropyLoss (softmax inside)  ->  one number: the loss", fill=PALE_OR, outline=ORANGE, size=30, color=ORANGE, bold=True)
            center_text(d, 960, 890, "the last layer has NO ReLU and NO softmax: the model outputs raw scores", 32, GREY)
    return p

def p_loop(step):
    """The five calls of the training loop and what each one is in the theory of video 14a and this video."""
    def p(d, im):
        items = [("pred = model(X)", "forward pass", "computes and stores z and a", CYAN),
                 ("loss = loss_fn(pred, y)", "the loss", "one number to minimize", TEAL),
                 ("optimizer.zero_grad()", "clear", "erase the old gradients", PINK),
                 ("loss.backward()", "backward pass", "backpropagation fills .grad", ORANGE),
                 ("optimizer.step()", "the update", "theta - lr x grad", GREEN)]
        bw, gap = 320, 24
        x0 = (W - (5 * bw + 4 * gap)) // 2
        for i, (code, nm, desc, col) in enumerate(items[:step]):
            x = x0 + i * (bw + gap)
            d.rounded_rectangle([x, 300, x + bw, 640], radius=18, fill=CARD, outline=col, width=4)
            d.text((x + 20, 316), f"{i + 1}", font=font(48, True), fill=col)
            text_block(d, (x + 20, 390), code, 27, INK, True, maxw=bw - 30)
            text_block(d, (x + 20, 480), nm, 34, col, True, maxw=bw - 30)
            text_block(d, (x + 20, 535), desc, 26, GREY, maxw=bw - 30)
            if i > 0:
                arrow(d, (x - gap + 2, 470), (x - 2, 470), GREY, 4, 12)
        if step >= 5:
            d.line([(x0 + 5 * bw + 4 * gap - 160, 660), (x0 + 5 * bw + 4 * gap - 160, 720), (x0 + 160, 720), (x0 + 160, 664)], fill=ORANGE, width=5)
            center_text(d, 960, 760, "repeat for every batch, and for every epoch", 34, ORANGE, True)
            caption_box(d, "Backprop only COMPUTES the gradients; the optimizer USES them.")
        d.text((100, 190), "One iteration of training, in the order of the lecture (slide 48):", font=font(34, True), fill=INK)
    return p

def gd_run(f, df, x, lr=0.05, n=400):
    for _ in range(n):
        x = x - lr * df(x)
    return x

W_F = lambda x: (x * x - 1) ** 2 + 0.3 * x
W_DF = lambda x: 4 * x ** 3 - 4 * x + 0.3

def p_wcurve(step):
    """2024 Q1 figure: a W-shaped loss with a deep left minimum and a shallow right minimum."""
    def p(d, im):
        rect = (260, 230, 1660, 800)
        mp = axes(d, rect, (-1.7, 1.7), (-0.6, 3.4), xt=[-1, 0, 1], yt=[])
        curve(d, mp, W_F, (-1.7, 1.7), (-0.6, 3.4), CYAN, 6)
        xr = gd_run(W_F, W_DF, 1.4); xl = gd_run(W_F, W_DF, -0.5)
        if step >= 1:
            p0 = mp(1.4, W_F(1.4)); circle(d, p0, 14, fill=ORANGE, outline=ORANGE)
            center_text(d, p0[0] + 20, p0[1] - 44, "start", 28, ORANGE, True)
            for k in range(1, 6):
                a = 1.4 + (xr - 1.4) * k / 6.0
                pa = mp(a, W_F(a)); pb = mp(1.4 + (xr - 1.4) * (k - 1) / 6.0, W_F(1.4 + (xr - 1.4) * (k - 1) / 6.0))
            pe = mp(xr, W_F(xr)); circle(d, pe, 16, fill=PINK, outline=PINK)
            arrow(d, (p0[0] - 10, p0[1] + 4), (pe[0] + 30, pe[1] - 20), ORANGE, 4, 16)
            center_text(d, pe[0], pe[1] + 56, "GD stops here: a LOCAL minimum", 28, PINK, True)
        if step >= 2:
            q0 = mp(-0.5, W_F(-0.5)); circle(d, q0, 14, fill=GREEN, outline=GREEN)
            center_text(d, q0[0] + 10, q0[1] - 44, "new start", 28, GREEN, True)
            qe = mp(xl, W_F(xl)); circle(d, qe, 16, fill=GREEN, outline=GREEN)
            arrow(d, (q0[0] - 12, q0[1] + 4), (qe[0] + 22, qe[1] - 14), GREEN, 4, 16)
            center_text(d, qe[0], qe[1] + 56, "the GLOBAL minimum", 28, GREEN, True)
        text_block(d, (100, 170), "A W-shaped loss: two valleys, the left one deeper.", 34, INK, True)
        center_text(d, 960, 860, "loss as a function of one parameter", 28, GREY)
        if step == 1:
            caption_box(d, "Gradient descent from the right slides down into the nearer, shallower valley and stays: zero gradient.")
        if step == 2:
            caption_box(d, "A different random initialisation can end in the deeper valley: restarting might help.")
    return p

def p_results(step):
    def p(d, im):
        def card_(x0, title, col, rows):
            d.rounded_rectangle([x0, 230, x0 + 780, 640], radius=18, fill=CARD, outline=col, width=4)
            d.text((x0 + 30, 246), title, font=font(38, True), fill=col)
            for i, (k, v) in enumerate(rows):
                d.text((x0 + 40, 330 + i * 80), k, font=font(34), fill=GREY)
                d.text((x0 + 420, 330 + i * 80), v, font=font(36, True), fill=INK)
        card_(100, "Before training", PINK, [("accuracy", "7.3 %"), ("average loss", "2.304802"), ("chance level", "10 %,  ln 10 = 2.30")])
        if step >= 1:
            card_(1040, "After 20 epochs", GREEN, [("accuracy", "78.1 %"), ("average loss", "0.626078"), ("data", "10 clothing classes")])
            arrow(d, (885, 430), (1030, 430), CYAN, 6, 20)
        if step == 0:
            caption_box(d, "An untrained network is just guessing: 10 classes, so about 10 % correct, and loss close to ln(10).")
        else:
            caption_box(d, "Slide 46: after 20 epochs the loss has fallen and the accuracy has risen.")
    return p


SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is lecture six, video fourteen b: backpropagation in practice. In video fourteen a we learned the method on one neuron at a time. "
      "Today we do the same with vectors and matrices, and then on the drawing that the lecturer put in his Moed A exam, with multiplication, addition and one over x. Then an older exam question about a dead ReLU, and finally PyTorch, which does all of this for us.",
      chapter="Welcome", pause=1.0),
    S(bullets("Recap from video 14a", [
        "The chain rule: the derivative of a chain is the product of the local derivatives.",
        "Forward pass: compute and STORE every value. Backward pass: gradient so far x local derivative.",
        "Scalar example: (dL/dw1, dL/db1, dL/dw2, dL/db2) = (8, 4, 6, 2). A dead ReLU blocks the gradient. A learning rate that is too big makes the loss go UP.",
        "Backprop trick: pass the error signal delta back. Matrix form: delta = (W^T delta) * 1(z > 0), dL/dW = delta x^T."]),
      "A quick recap. The chain rule: the derivative of a chain is the product of the local derivatives. The forward pass stores every value; the backward pass multiplies the gradient so far by the local derivative. "
      "In our scalar example the gradient was eight, four, six, two, and a dead ReLU blocks the gradient. The trick passes an error signal back, and in matrix form it uses the transpose of W and an outer product. Today we use all of that."),
    S(custom("Where we are", where_painter(3, [("Video 14a", "Neural networks, and backpropagation on scalars: chain rule, forward and backward by hand, cost O(L).", CYAN), ("This video", "The same recipe on vectors, the lecturer's exam graph, then PyTorch.", ORANGE), ("Next, video 15", "Very deep networks: vanishing gradients and residual connections.", TEAL)])),
      "Where are we? Still in lecture six, in the deep stage. This video is the workshop: the recitation's matrix example, then the lecturer's Moed A question, which was ten points, so we go slowly. After an older exam question about a dead ReLU, we meet PyTorch, from Recitation six."),
]

# ---------------- Chapter 2: the recitation example ----------------
SCENES += [
    Scene(slide_image(R7, 19, "Recitation 7, slide 19: layer i has activation sigma^i, weights W^i, and z^i = W^i a^(i-1) + b^i, a^i = sigma^i(z^i).", "Recitation 7: notation for gradients of a network"),
          'The recitation uses a slightly different notation, so let us match it. Layer i has a weight matrix W i, a bias b i, '
          'and an activation sigma i. The linear step gives z i, equal to W i times a of the previous layer, plus b i; the '
          "activation gives a i. The lecture called the activations x; here they are a. The learnable parameters are all the W's "
          "and b's, and we need the gradient of the loss with respect to each.",
          chapter="Matrices: the recitation example"),
]
SCENES += derivation_steps("Backpropagation algorithm (Recitation 7, slide 22)", [
    (r"\mathbf{z}^l=W^l\mathbf{a}^{l-1}+\mathbf{b}^l,\qquad \mathbf{a}^l=\sigma^l(\mathbf{z}^l)", "forward pass: go layer by layer and KEEP every z and a",
     'The algorithm has two passes. Forward, layer by layer: z l equals W l times a l minus one, plus b l, and a l is the '
     "activation of z l. We keep every layer's values for the backward pass."),
    (r"\frac{\partial L}{\partial\mathbf{z}^l}=\frac{\partial L}{\partial\mathbf{a}^l}\odot\sigma^{l\prime}(\mathbf{z}^l)", "backward, step 1: through the activation (this is delta in the lecture)",
     'The backward pass goes from the last layer to the first. Step one: through the activation. The gradient with respect '
     'to z l is the gradient with respect to a l, times the derivative of the activation at z l, entry by entry; for ReLU '
     'that derivative is one or zero. This is the delta of the lecture.'),
    (r"\frac{\partial L}{\partial W^l}=\frac{\partial L}{\partial\mathbf{z}^l}\,(\mathbf{a}^{l-1})^{T},\qquad \frac{\partial L}{\partial\mathbf{b}^l}=\frac{\partial L}{\partial\mathbf{z}^l}", "step 2: the parameters of layer l. An outer product with the INPUT of the layer",
     "Step two: the parameters of layer l. The weight gradient is the gradient with respect to z, times the transposed input of the layer, an outer product. The bias gradient is the gradient with respect to z itself."),
    (r"\frac{\partial L}{\partial\mathbf{a}^{l-1}}=(W^l)^{T}\,\frac{\partial L}{\partial\mathbf{z}^l}", "step 3: hand the gradient to the previous layer, through the TRANSPOSED matrix",
     "Step three: pass the gradient back to the previous layer, by multiplying with the transpose of W l. Then repeat from step one, one layer earlier. Now let us run this on the numbers of the recitation."),
], legend=[(r"\mathbf{a}^{l-1}", "input of layer l"), (r"\sigma^{l\prime}", "derivative of the activation"), (r"\odot", "entrywise product"), (r"(W^l)^T", "transposed weights")], size=54)
SCENES += [
    sc("Numerical example: the network", p_net_ex(0),
       "The recitation's network, slide twenty-three: two inputs, a hidden layer of three ReLU units, and one linear output "
       'with no activation. W one has three rows and two columns; W two has one row and three columns. All biases are zero. '
       'The input is the vector one, two, the target y is one, and the loss is one half of the squared error.'),
    sc("Forward pass: layer 1", p_rows(FWD_ROWS, 1, "z1 = (1, 2, -1): row 1 is 1 x 1 + 0 x 2, row 2 is 0 x 1 + 1 x 2, row 3 is 1 x 1 - 1 x 2."),
       'Forward pass. First linear step: W one times x, plus b one. Row one is one times one plus zero times two, which is '
       'one. Row two is zero times one plus one times two, which is two. Row three is one times one, minus one times two, '
       'which is minus one. So z one is the vector one, two, minus one.'),
    sc("Forward pass: the ReLU", p_rows(FWD_ROWS, 2, "The third hidden unit is OFF: its z is negative."),
       "The ReLU works entry by entry. One stays one, two stays two, and minus one becomes zero. The third unit is off. Remember that: it will matter in the backward pass."),
    sc("Forward pass: output and loss", p_rows(FWD_ROWS, 4, "Keep z1 and a1: the backward pass needs them. L = 2."),
       'The output layer has no activation, so a two equals z two: one times one, plus one times two, minus one times zero, '
       'which is three. The loss is one half of three minus one, squared, which is two. Keep z one and a one for the backward '
       'pass.'),
    sc("The network with its forward values", p_net_ex(1),
       "Here are all the forward values on the network. Inputs one and two, hidden values one, two, zero, and the output three. One unit, the third, is zero."),
    sc("Backward pass: the loss and layer 2", p_rows(BWD_A, 3, "dL/dW2 = (2, 4, 0), dL/db2 = 2, and the gradient sent back is (2, 2, -2)."),
       'Now backward. The output has no activation, so the gradient with respect to z two is just the error, three minus one, '
       'which is two. The weight gradient of layer two is two times the transposed input of the layer, one, two, zero: two, '
       'four, zero. The bias gradient is two. Passing back W two transposed times two gives two, two, minus two.',
       exam="Backward pass on a small network by hand (the lecture's own can-do list)",
       chapter=None),
    sc("Backward pass: through the ReLU", p_rows(BWD_B, 1, "The third unit was off, so its gradient is cut to ZERO, even though -2 arrived."),
       'Layer one. The gradient arriving at the hidden layer is two, two, minus two. Multiply entry by entry by the ReLU '
       'indicator of z one, one, one, zero: the third entry is cut to zero, because that unit was off. The gradient with '
       'respect to z one is two, two, zero.'),
    sc("Backward pass: layer 1 parameters", p_rows(BWD_B, 3, "dL/dW1 has the shape of W1 (3 x 2). The whole third row is zero: the dead unit is not trained."),
       'Now the parameters of layer one. The weight gradient is the column two, two, zero, times the row one, two, the '
       'transposed input: an outer product, three by two, the shape of W one. Rows one and two are two, four. The whole third '
       'row is zero, because the third unit was dead. The bias gradient is two, two, zero.'),
    sc("All the gradients on the network", p_net_ex(2),
       'The picture of the backward pass: gradient two at the output, and two, two, zero at the hidden units. The dead unit is '
       'marked in pink. A unit that is off for this input receives no gradient, so its weights do not change in this example.'),
]
SCENES += derivation_steps("Is it right? A quick check of one entry", [
    (r"\frac{\partial L}{\partial (W^1)_{11}}=2", "the first entry of dL/dW1 is 2",
     "Let us check one entry numerically, the top left entry of W one, which the backward pass says is two. Increase it from one to one point zero one."),
    (r"z^1_1=1.01,\ a^1=(1.01,2,0),\ a^2=3.01,\ L=\frac{1}{2}(2.01)^2=2.02005", "redo the forward pass with the nudge",
     'Then z one one becomes one point zero one, the hidden vector is one point zero one, two, zero, the output is three '
     'point zero one, and the loss is one half of two point zero one, squared: two point zero two zero zero five.'),
    (r"\frac{2.02005-2}{0.01}=2.005\approx 2", "slope measured with the nudge: matches the gradient", 'The loss rose by zero point zero two zero zero five for a step of zero point zero one: slope about two, which matches. '
                                                                                                      'Same method as the numerical check in video fourteen a.'),
], legend=[(r"(W^1)_{11}", "top-left weight of layer 1"), (r"L", "loss after the nudge")], size=54)
SCENES += [
    sc("One SGD step with learning rate 1 (slide 25)", p_rows(UPD1, 3, "Slide 25 uses learning rate 1 only because the arithmetic is easy."),
       'Now the update, slide twenty-five. Every parameter moves against its gradient, scaled by the learning rate. The slide '
       'uses a learning rate of one, for easy arithmetic. W one becomes W one minus its gradient. The first row is one minus '
       'two, zero minus four: minus one, minus four. And so on, as you can see. The bias b one is minus two, minus two, zero. '
       'W two is minus one, minus three, minus one, and b two is minus two.'),
    sc("Rerun the forward pass after the step", p_rows(CHK1, 3, "Learning rate 1 is far too big: the loss goes UP from 2 to 4.5, and all the ReLUs die."),
       'But rerun the forward pass. z one is minus eleven, minus ten, minus one: all negative. Every ReLU is off, so the '
       'hidden vector is zero, and the output is just b two, minus two. The loss is one half of minus three squared: four '
       'point five. It went up from two. A learning rate of one is a big overshoot, and now every unit is dead, so no gradient '
       "would flow to layer one in the next step. The slide's learning rate is for easy arithmetic only."),
    sc("The same step with learning rate 0.1", p_rows(UPD01, 3, "Same gradients, ten times smaller step."),
       'The same gradients with a learning rate of zero point one: subtract a tenth of each gradient. W one becomes zero point '
       'eight, minus zero point four, minus zero point two, zero point six, and one, minus one. The bias b one is minus zero '
       'point two, minus zero point two, zero. W two is zero point eight, zero point six, minus one, and b two is minus zero '
       'point two.'),
    sc("Rerun the forward pass: learning rate 0.1", p_rows(CHK01, 3, "The loss fell from 2 to 0.2592. A smaller learning rate works."),
       'Rerun the forward pass. z one is minus zero point two, zero point eight, minus one. After the ReLU only the middle '
       'unit is on, with value zero point eight. The output is the second-layer weight zero point six times zero point eight, '
       'minus zero point two, which is zero point two eight; only the middle weight counts. The loss is one half of zero point '
       'seven two, squared: zero point two five nine two. It fell from two to about a quarter. This is how a good step looks. '
       'Important for the exam: backpropagation gives the direction, and the learning rate decides whether the step helps.',
       exam="Learning rate too high: loss goes up (2026 Moed B, Q12)"),
]
SCENES += pause_question(
    "Same network (W1, W2 and zero biases as before), but now x = (2, -1) and y = 0. What is dL/dz1, the gradient at the hidden pre-activations?",
    ["(-1, -1, 1)", "(-1, 0, 1)", "(0, -1, 0)", "(-2, 0, 3)"], 1,
    "z1 = (2, -1, 3), a1 = (2, 0, 3), a2 = 2 + 0 - 3 = -1. dL/dz2 = a2 - y = -1. Back: W2^T (-1) = (-1, -1, 1); the ReLU mask (1, 0, 1) kills the second unit, so dL/dz1 = (-1, 0, 1).",
    "Pause and think. Same network, but now the input is two, minus one and the target is zero. What is the gradient of the loss with respect to z one? Is it A, minus one, minus one, one? B, minus one, zero, one? C, zero, minus one, zero? Or D, minus two, zero, three?",
    'The answer is B. Forward: z one is two, minus one, three, so the hidden vector is two, zero, three, and the output is '
    'two plus zero minus three, minus one. The error is minus one. Passing back through W two transposed gives minus one, '
    'minus one, one. Now the second unit is off, so we multiply by the mask one, zero, one: minus one, zero, one. Notice '
    'the dead unit changed: it depends on the input.')

# ---------------- Chapter 3: The lecturer's exam question ----------------
GT = "Gate rule: "
SCENES += [
    Scene(slide_image(EXA, 6, "2026 Moed A, Question 4 (10 points): fill in the gradients A to J of a computation graph.", "Exam workshop: The lecturer's Moed A, Question 4", crop=(0.04, 0.07, 0.97, 0.60)),
          "Now the main event of this video: question four of the lecturer's Moed A exam, worth ten points. A computation graph is drawn, with multiplication, addition, adding a constant, and one over x.",
          chapter="Exam workshop: The lecturer's Question 4"),
    Scene(slide_image(EXA, 6, "The diagram of Question 4: green = forward values, letters A-J = gradients to fill, red 1.00 = given.", "Exam workshop: the diagram", crop=(0.12, 0.33, 0.94, 0.61)),
          'The numbers above the wires, in green, are the forward values, already computed. The final loss has gradient one at '
          'the output. Fill in the ten gradients, A to J: each is the derivative of the loss with respect to the value on that '
          'wire. A small trap: the English key in the exam says the forward values are under the line, but the picture and the '
          'Hebrew version put them above. Trust the picture. You answer using only the letters.',
          ),
    Scene(bullets("The method: four gate rules", [
        "Start at the output: the gradient there is given (1). Walk BACKWARD, one gate at a time.",
        "At every gate:  gradient of an input  =  upstream gradient  x  local derivative of that input.",
        "PLUS gate: local derivatives are 1 and 1: it COPIES the upstream gradient to both inputs.",
        "TIMES gate: each input gets upstream x the OTHER input: it SWAPS the inputs.",
        "+1 gate: the constant disappears, the gradient passes through unchanged.   1/x gate: local derivative = -1/x^2, using the forward INPUT x."]),
          'Here is the whole method on one slide. Start at the output, where the gradient is given. Walk backward, one gate at a '
          'time: the gradient of an input is the upstream gradient times the local derivative of that input. A plus gate has '
          'local derivatives one and one, so it copies the upstream gradient to both inputs. A times gate gives each input the '
          'upstream gradient times the other input: it swaps. A plus one gate passes the gradient through. A one over x gate has '
          'local derivative minus one over x squared, using the forward input. Important for the exam: all ten answers come from '
          'these four rules.',
          exam="2026 Moed A Q4 (10 pts): backprop on a graph", chapter=None),
    Scene(bullets("Analogy: who is to blame?", [
        "A PLUS gate is a shared bill: the total went up by 1 because each part went up by 1, so each part gets the FULL blame.",
        "A TIMES gate is a lever: how much input a matters depends on how big b is. So a's blame uses b, and b's blame uses a.",
        "A 1/x gate is a see-saw: when x goes up, the output goes DOWN, so the sign is negative.",
        "The upstream gradient is the blame arriving from the right; the local derivative is how much this gate passes on."]),
          'A few pictures to remember the rules. A plus gate is like a shared bill: if the total rises by one because one part '
          'rose by one, that part gets the full blame, and so does the other. That is why the gradient is copied. A times gate is '
          'like a lever: how much input a matters depends on how big b is, so the blame of a uses b, and the blame of b uses a. A '
          'one over x gate is like a see-saw: when x goes up, the output goes down, so the sign is negative.'),
]
for _k, _name in [("plus", "plus"), ("times", "times"), ("plus1", "plus one"), ("inv", "one over x")]:
    SCENES += [
        sc(GT + _name + ": the setup", p_gate(_k, 1), {
            "plus": "First, the plus gate, with inputs three and minus four. The forward output is minus one. Suppose the upstream gradient, arriving from the right, is minus one.",
            "times": "Now the times gate, with inputs three and minus two. The forward output is minus six. Suppose the upstream gradient is two.",
            "plus1": "The plus one gate: the input is four, the forward output is five, and the upstream gradient is three.",
            "inv": "The one over x gate: the input is two, so the forward output is one half. Suppose the upstream gradient is one."}[_k]),
        sc(GT + _name + ": the answer", p_gate(_k, 3), {
            "plus": "The local derivatives of a sum are one and one. So each input gets minus one times one, which is minus one. The plus gate copies the upstream gradient to every input.",
            "times": 'The local derivative with respect to a is b, and with respect to b is a. So the first input gets two times minus two, '
                     'minus four, and the second gets two times three, six. The times gate swaps the inputs; mixing up which input to use is '
                     'the classic slip.',
            "plus1": "The local derivative of a plus one is one, so the gradient passes through unchanged: three. The constant just disappears.",
            "inv": 'The local derivative of one over a is minus one over a squared. With a equal to two, that is minus one quarter, so the '
                   'gradient is one times minus zero point two five. We used the forward input, two, not the output.'}[_k]),
    ]
SCENES += [
    sc("The exam graph: forward values", p_aq4(fwd=True, letters=True, out_grad=True, note="Green: forward values (given). Under each wire: the letter to fill. Only the output gradient 1.00 is given."),
       'Now the exam graph. The five inputs: w zero equal to one, x zero equal to three, w one equal to two, x one equal to '
       'minus two, and w two equal to minus one. The first times gate gives one times three, three. The second gives two times '
       'minus two, minus four. A plus gate adds them: minus one. Another plus gate adds w two: minus two. Plus one gives minus '
       'one, and one over x gives minus one. The gradient at the output, in red, is one.',
       chapter=None),
    sc("Step 1: the 1/x gate gives A", p_aq4(solved=(), hl_gate="inv", hl_wires=("A",), callout=(["1/x gate: local derivative = -1/a^2", "forward input a = -1  (the green value on wire A)", "A = 1.00 x (-1 / (-1)^2) = -1"], ORANGE)),
       'Step one, the last gate: one over x. The upstream gradient is one. The local derivative is minus one over a squared, '
       'where a is the forward input of this gate, minus one, on wire A. Minus one squared is one, so the local derivative is '
       'minus one, and A equals one times minus one: minus one.'),
    sc("Step 2: the +1 gate gives B", p_aq4(solved=("A",), hl_gate="+1", hl_wires=("B",), callout=(["+1 gate: local derivative = 1", "B = A x 1 = -1"], ORANGE)),
       "Step two: the plus one gate. The constant disappears when we differentiate, so the local derivative is one. B equals A times one, which is minus one."),
    sc("Step 3: a plus gate copies: C and F", p_aq4(solved=("A", "B"), hl_gate="+d", hl_wires=("C", "F"), callout=(["plus gate: copies the upstream gradient", "C = B = -1      F = B = -1"], ORANGE)),
       "Step three: the plus gate with two inputs. A plus gate copies the upstream gradient to both inputs. So C equals B, which is minus one, and F, the gradient of w two, also equals B, which is minus one."),
    sc("Step 4: another plus gate: D and E", p_aq4(solved=("A", "B", "C", "F"), hl_gate="+c", hl_wires=("D", "E"), callout=(["plus gate: copies the upstream gradient", "D = C = -1      E = C = -1"], ORANGE)),
       "Step four: the first plus gate. Again a copy. D equals C, which is minus one, and E equals C, which is minus one."),
    sc("Step 5: a times gate: J and I", p_aq4(solved=("A", "B", "C", "F", "D", "E"), hl_gate="*a", hl_wires=("J", "I"), callout=(["times gate: each input gets upstream x the OTHER input", "J = dL/dw0 = D x x0 = -1 x 3 = -3", "I = dL/dx0 = D x w0 = -1 x 1 = -1"], ORANGE)),
       'Step five: the first times gate, with inputs w zero equal to one and x zero equal to three, and upstream gradient D '
       'equal to minus one. The gradient of w zero is D times the other input, x zero: minus three. That is J. The gradient of '
       'x zero is D times w zero: minus one. That is I.'),
    sc("Step 6: the other times gate: H and G", p_aq4(solved=("A", "B", "C", "F", "D", "E", "J", "I"), hl_gate="*b", hl_wires=("H", "G"), callout=(["times gate: swap the inputs", "H = dL/dw1 = E x x1 = -1 x (-2) = +2", "G = dL/dx1 = E x w1 = -1 x 2 = -2"], ORANGE)),
       'Step six: the second times gate, with inputs w one equal to two and x one equal to minus two, and upstream gradient E '
       'equal to minus one. H, the gradient of w one, is E times x one, minus one times minus two, plus two. G, the gradient '
       'of x one, is E times w one, minus one times two, minus two. Watch the signs: two minus signs make a plus.'),
    sc("The final answer", p_aq4(solved=tuple("ABCDEFGHIJ"), note="A = B = C = D = E = F = -1,   G = -2,   H = +2,   I = -1,   J = -3"),
       'All ten gradients. A, B, C, D, E and F are all minus one. G is minus two, H is plus two, I is minus one, J is minus '
       'three. This matches the official answer. Important for the exam: write the rule you used at each gate. If you slip on '
       'one arithmetic step, the marker can still follow your logic.',
       exam="2026 Moed A Q4: A..F = -1, G = -2, H = 2, I = -1, J = -3"),
    Scene(slide_image(EXAA, 3, "The official answer to Moed A Question 4 (exams/IML_2026_Moed_A_Answer.pdf, page 3).", "Official answer", crop=(0.45, 0.17, 0.95, 0.44)),
          "And here is the official answer from the exam. Compare it with what we computed: the same ten numbers."),
]
SCENES += derivation_steps("Check: differentiate the whole formula", [
    (r"L=\frac{1}{1+(w_0x_0+w_1x_1+w_2)}=\frac{1}{1+(3-4-1)}=\frac{1}{-1}=-1", "the whole graph is one formula: forward value -1, as the exam shows",
     "How can we be sure? The whole graph is one formula: one over, one plus, w zero x zero plus w one x one plus w two. With the numbers, one plus minus two is minus one, and one over minus one is minus one, as the exam shows."),
    (r"\frac{\partial L}{\partial w_0}=-\frac{1}{s^{2}}\cdot x_0=-\frac{1}{(-1)^2}\cdot 3=-3", "s = 1 + w0 x0 + w1 x1 + w2 = -1. The chain rule gives J = -3",
     "Call the denominator s, which is minus one. By the chain rule, the derivative with respect to w zero is minus one over s squared, times x zero. That is minus one times three, minus three. It equals J."),
    (r"w_0=1.01:\ L=\frac{1}{-0.97}=-1.0309,\quad \frac{-1.0309-(-1)}{0.01}\approx -3.09", "a numerical nudge agrees: about -3",
     "A numerical nudge also agrees. Change w zero to one point zero one: the denominator becomes minus zero point nine seven, the loss is minus one point zero three zero nine, and the slope is about minus three point zero nine. Close to minus three."),
], legend=[(r"s", "the denominator 1 + w0 x0 + w1 x1 + w2"), (r"L", "the output of the graph"), (r"\partial L/\partial w_0", "this is the exam's J")], size=52)
SCENES += pause_question(
    "In a computation graph, a times gate has inputs a = 5 and b = -3, and the upstream gradient is 2. What are the gradients of a and b?",
    ["a: -6, b: 10", "a: 10, b: -6", "a: 2, b: 2", "a: -15, b: -15"], 0,
    "A times gate swaps: da = upstream x b = 2 x (-3) = -6, and db = upstream x a = 2 x 5 = 10. (Like the times gates in 2026 Moed A, Q4.)",
    "Pause and think. A times gate has inputs a equal to five and b equal to minus three, and the upstream gradient is two. What are the gradients of a and of b?",
    'The answer is A. A times gate swaps the inputs. The gradient of a is the upstream gradient two times b, minus three: '
    'minus six. The gradient of b is two times a, five: ten. A plus gate would have copied two to both, and answer C is '
    'that mistake.')
# ---------------- Chapter: older exam practice, 2024 Question 5 ----------------
N24 = {"i1": (330, 430), "i2": (330, 740), "h0": (940, 260), "h1": (940, 470), "h2": (940, 720), "o1": (1500, 520)}
E24 = [("i1", "h1", "w1 = 3", 0.36), ("i1", "h2", "w2 = 1", 0.30), ("i2", "h2", "w3 = 2", 0.36), ("h0", "o1", "w4 = 1", 0.5), ("h1", "o1", "w5 = 1", 0.5), ("h2", "o1", "w6 = 1", 0.5)]

def p_net24(step, note=None):
    """2024 Moed B Q5: step 0 structure, 1 forward values, 2 the missing edge, 3 the dead ReLU and the blocked gradient."""
    def p(d, im):
        for a, b, lab, t in E24:
            (xa, ya), (xb, yb) = N24[a], N24[b]
            hot = step >= 3 and ((a, b) == ("i1", "h2") or (a, b) == ("h2", "o1"))
            d.line([(xa, ya), (xb, yb)], fill=(ORANGE if hot else DIM), width=(6 if hot else 3))
            mx, my = xa + (xb - xa) * t, ya + (yb - ya) * t
            off = -34 if (a, b) in [("h0", "o1"), ("h1", "o1")] else (-30 if a == "i1" else 34)
            center_text(d, mx, my + off, lab, 28, (ORANGE if hot else GREY), True)
        if step == 2:
            (xa, ya), (xb, yb) = N24["i2"], N24["h1"]
            dashed(d, (xa, ya), (xb, yb), RED, 4, 14, 10)
            center_text(d, 640, 585, "no edge i2 -> h1 !", 30, RED, True)
        names = {"i1": "i1", "i2": "i2", "h0": "h0", "h1": "h1", "h2": "h2", "o1": "o1"}
        for k, (x, y) in N24.items():
            relu = k in ("h1", "h2")
            dead = step >= 3 and k == "h2"
            fill = PALE_RE if dead else (PALE_TE if relu else CARD)
            out = PINK if dead else (CYAN if relu else EDGE)
            circle(d, (x, y), 52, fill=fill, outline=out, width=4)
            center_text(d, x, y, names[k], 32, INK, True)
        d.text((1560, 590), "o1: identity,", font=font(26), fill=GREY); d.text((1560, 622), "no activation", font=font(26), fill=GREY)
        d.text((1010, 408), "ReLU", font=font(26), fill=CYAN); d.text((1010, 658), "ReLU", font=font(26), fill=CYAN)
        center_text(d, 330, 340, "inputs", 28, GREY); center_text(d, 940, 170, "constant node", 26, GREY)
        if step >= 1:
            for k, v in [("i1", "+1"), ("i2", "-1"), ("h0", "1")]:
                x, y = N24[k]; center_text(d, x - 84, y - 20 if k == "h0" else y - 62, v, 34, FWD, True)
            x, y = N24["h1"]; center_text(d, x, y - 82, "z = 3  ->  3", 30, FWD, True)
            x, y = N24["h2"]; center_text(d, x, y + 84, "z = -1  ->  0", 30, (PINK if step >= 3 else FWD), True)
            x, y = N24["o1"]; center_text(d, x, y - 82, "o1 = 4", 38, FWD, True)
        if step >= 3:
            center_text(d, 1500, 780, "dL/dw2 = dL/do1 x w6 x 1(z2 > 0) x i1", 28, RED, True)
            center_text(d, 1500, 825, "= dL/do1 x 1 x 0 x 1 = 0", 28, RED, True)
        if note:
            caption_box(d, note)
    return p

SCENES += [
    Scene(slide_image(EX24, 9, "2024 Moed B (IML staff), Question 5, ten points: a small network with a ReLU, five short parts.", "Older exam practice: 2024 Moed B, Question 5", crop=(0.08, 0.13, 0.96, 0.72)),
          'As secondary practice, an older exam question: 2024 Moed B, worth ten points. Not written by the lecturer, but it is the one '
          'older question that looks like a small backpropagation exercise. A small network is drawn, the activations are given, '
          'and there are five short parts: true or false, bias terms, the output, a claim about backpropagation, and the number '
          'of parameters.',
          chapter="Older exam: 2024 Question 5"),
    sc("2024 Q5: the network", p_net24(0, "Two inputs i1, i2, a constant h0 = 1, two ReLU neurons h1, h2, and a linear output o1. Weights w1 to w6."),
       'Here is the network. The inputs are i one equal to plus one and i two equal to minus one. A constant node h zero '
       'equals one. Two hidden neurons, h one and h two, have a ReLU, and the output o one has no activation. The six weights: '
       'w one equals three, from i one to h one. W two equals one, from i one to h two. W three equals two, from i two to h '
       'two. W four equals one, from h zero to o one. W five and w six both equal one, from h one and h two to o one.'),
    sc("2024 Q5, parts 1 and 2: fully connected? biases?", p_net24(2, "Part 1: FALSE (the edge i2 -> h1 is missing).  Part 2: yes, h0 = 1 with weight w4 is the bias of the output o1."),
       'Part one: the claim is that this is a fully connected feedforward network. False: in a fully connected network every '
       'neuron links to every neuron of the next layer, and the edge from i two to h one is missing. Part two: are there bias '
       'terms? Yes. The constant node h zero, equal to one, times w four, is a bias for the output neuron. The hidden neurons '
       'have no bias.'),
    sc("2024 Q5, part 3: the forward pass", p_net24(1, "h1 = ReLU(3 x 1) = 3.   h2 = ReLU(1 x 1 + 2 x (-1)) = ReLU(-1) = 0.   o1 = 1 x 1 + 1 x 3 + 1 x 0 = 4."),
       'Part three: compute the output. Neuron h one: three times one is three, and the ReLU keeps it. Neuron h two: one times '
       'one plus two times minus one is minus one, and the ReLU turns it into zero. The output is w four times one, plus w '
       'five times three, plus w six times zero: one plus three plus zero, equal to four.'),
]
SCENES += derivation_steps("2024 Q5, part 4: is w2 updated?", [
    (r"\frac{\partial L}{\partial w_2}=\frac{\partial L}{\partial o_1}\cdot w_6\cdot\mathbf{1}(z_2>0)\cdot i_1", "the path from w2 to the loss: output, weight w6, the ReLU of h2, the input i1",
     'Part four: running backpropagation on this input, the weight w two is not updated. True or false? Write the path from '
     'w two to the loss: through the output, the weight w six, the ReLU of neuron h two, and the input i one. The gradient '
     'is the product of the four local derivatives.'),
    (r"z_2=w_2 i_1+w_3 i_2=1\cdot 1+2\cdot(-1)=-1\ \Rightarrow\ \mathbf{1}(z_2>0)=0", "neuron h2 is OFF for this input: a dead ReLU",
     "The pre-activation of h two is minus one, so the ReLU is off, and its indicator is zero."),
    (r"\frac{\partial L}{\partial w_2}=\frac{\partial L}{\partial o_1}\cdot 1\cdot 0\cdot 1=0\ \Rightarrow\ \text{TRUE: } w_2\text{ is not updated}", "zero gradient, so the gradient step leaves w2 unchanged",
     'So the gradient for w two is zero, and the claim is true: w two does not change on this input. Important for the exam: '
     'this is the dead ReLU idea from video fourteen a. A weight in front of an off ReLU gets zero gradient.'),
], legend=[(r"z_2", "pre-activation of h2"), (r"\mathbf{1}(z_2>0)", "ReLU on/off"), (r"w_6", "weight from h2 to the output"), (r"i_1", "input of w2")], size=52, exam="Dead ReLU: weight not updated (2024 Q5)")
SCENES += [
    sc("2024 Q5, part 5: how many parameters?", p_net24(3, "Part 5: 6 parameters, w1 to w6 (w4 is the bias of the output). Part 4: w2 gets gradient 0."),
       'Part five: how many parameters? Count the weights, w one to w six: six. The weight w four is the bias of the output, '
       'and it is counted. So the answer is six. In the picture, the dead neuron h two is marked, with the edges that carry '
       'the blocked gradient to w two highlighted. That is the whole question: ten points for a few lines of reasoning.'),
]


# ---------------- Chapter 2: tensors and autograd ----------------
SCENES += [
    Scene(bullets("Tensors: numpy arrays that remember", [
        "A TENSOR is an array of numbers: a number (0 dimensions), a vector (1), a matrix (2), or more dimensions.",
        "Analogy: a calculator with a paper tape. It does the arithmetic AND keeps a record of every step.",
        "Like numpy arrays, but tensors can run on a GPU, and PyTorch records the computation graph and computes gradients automatically (autograd).",
        "A tensor has fields: data, grad, grad_fn, is_leaf, requires_grad."]),
          'Now PyTorch, starting with tensors, its basic object. A tensor is an array of numbers: a single number, a vector, a '
          'matrix, or more dimensions. An everyday picture: a calculator with a paper tape, which does the arithmetic and also '
          'keeps a record of every step. That record is what we need for the backward pass. Tensors are like numpy arrays, but '
          'they can run on a GPU, and PyTorch records the computational graph and computes gradients automatically. This feature '
          'is called autograd.',
          chapter="Tensors and automatic gradients"),
    sc("A tensor and its five fields (Recitation 6, slide 34)", p_tensor(0),
       'Slide thirty-four shows a tensor as a small object with five fields. Data holds the values. Grad will hold the '
       'gradient, and starts as None. Grad f n records how the tensor was computed. Is leaf says whether it is an input. '
       'Requires grad says whether PyTorch should track it; by default it does not.'),
    sc("requires_grad: switch the tape recorder on", p_tensor(1),
       "If we create a with requires grad equal to True, PyTorch tracks every operation that uses it. Parameters that we want to train, the weights and biases, are created this way."),
    sc("The result remembers how it was made", p_tensor(2),
       'Now c equals a times b. The result c is not a leaf: its grad f n is Mul Backward, a record that it came from a '
       'multiplication. Chained together, these records are the computation graph we drew by hand in video fourteen a.'),
    sc("c.backward(): the backward pass in one line", p_tensor(3),
       "Calling c dot backward walks the graph backward, applying the local derivatives. The gradient of a appears in a dot grad: it is one times b, which is three. Exactly the times gate rule from the exam: swap the inputs."),
    Scene(custom("Creating tensors (slides 35-37)", p_code([
        "data = [[1, 2], [3, 4]]",
        "x_data = torch.tensor(data)                      # from a list",
        "x_np = torch.from_numpy(np.array(data))          # from a numpy array",
        "x_ones = torch.ones_like(x_data)                 # [[1, 1], [1, 1]]: same shape and type",
        "x_rand = torch.rand_like(x_data, dtype=torch.float)   # random, but override the type",
        "shape = (2, 3, 4, 1, 8)                          # a tuple of dimensions",
        "t = torch.rand(shape)   # also torch.ones(shape), torch.zeros(shape)"],
        comments={}, lh=52)),
          'Creating tensors, slides thirty-five to thirty-seven. From a Python list with torch dot tensor, or from a numpy array '
          'with torch dot from numpy. Ones like gives ones with the same shape and type as an existing tensor. Rand like gives '
          'random values, and here we override the type. For a new shape, give a tuple of dimensions to torch dot rand, ones, or '
          'zeros.'),
    Scene(custom("Attributes and the device (slide 38)", p_code([
        "tensor = torch.rand(3, 4)",
        "tensor.shape      # torch.Size([3, 4])",
        "tensor.dtype      # torch.float32",
        "tensor.device     # cpu: tensors live on the CPU by default",
        "",
        "if torch.cuda.is_available():",
        "    tensor = tensor.to(\"cuda\")     # now device = cuda:0, on the GPU"], lh=54)),
          'Every tensor has a shape, a data type, and a device. By default it lives on the CPU. If a GPU is available, we move it '
          'with dot to cuda, and computations on it run on the GPU. That is why networks train fast: the big matrix '
          'multiplications run on the GPU.'),
    Scene(custom("Indexing and slicing (slide 39)", p_code([
        "tensor = torch.ones(4, 4)",
        "tensor[0]            # first row",
        "tensor[:, 0]         # first column",
        "tensor[..., -1]      # last column",
        "tensor[:, 1] = 0     # set column 1 to zero",
        "t1 = torch.cat([tensor, tensor, tensor], dim=1)   # glue side by side: 4 x 12"], lh=54)),
          'Indexing works like numpy. Tensor of zero is the first row. Colon comma zero is the first column. Dot dot dot comma '
          'minus one is the last column. We can assign: set column one to zero. Torch dot cat glues tensors together, here three '
          'copies side by side along dimension one, giving a four by twelve tensor. There are over a hundred such operations.'),
    Scene(custom("Operations (slides 40-41)", p_code([
        "y1 = tensor @ tensor.T        # matrix product (same as tensor.matmul(tensor.T))",
        "z1 = tensor * tensor          # ELEMENT-WISE product (same as tensor.mul(tensor))",
        "",
        "agg = tensor.sum()            # a one-element tensor",
        "agg_item = agg.item()         # a plain Python number: 12.0",
        "",
        "# The 4 x 4 ones tensor with column 1 zeroed has 12 ones, so the sum is 12."], lh=54)),
          'Operations. The at sign is the matrix product. A plain star is the element-wise product, the circled dot of the '
          'backward pass. Sum adds up all the entries into a one-element tensor, and dot item turns it into a Python number. For '
          'the four by four tensor of ones with column one zeroed, there are twelve ones, so the sum is twelve.'),
]
SCENES += [
    Scene(custom("Autograd on OUR network from video 14a (not on the slides)", p_code([
        "w1 = torch.tensor(2.0, requires_grad=True)     # parameters to learn",
        "b1 = torch.tensor(-1.0, requires_grad=True)",
        "w2 = torch.tensor(2.0, requires_grad=True)",
        "b2 = torch.tensor(-1.0, requires_grad=True)",
        "x0, y = 2.0, 3.0                               # one example",
        "z1 = w1 * x0 + b1                              # 3   (grad_fn recorded)",
        "x1 = torch.relu(z1)                            # 3",
        "o  = w2 * x1 + b2                              # 5",
        "L  = (o - y) ** 2 / 2                          # 2"], lh=54, ccol=None, note="This is exactly the scalar network of video 14b: forward values 3, 3, 5 and loss 2.")),
          'A little experiment that is not on the slides, but connects everything: the scalar network of video fourteen a, in '
          'PyTorch. The four parameters are tensors with requires grad. We compute z one, the ReLU, the output and the loss in '
          'the same four lines as by hand, and PyTorch quietly builds the graph. The values are three, three, five, and the loss '
          'is two, as before.'),
    Scene(custom("Autograd: one line gives all four gradients", p_code([
        "L.backward()                                   # the whole backward pass",
        "",
        "print(w1.grad, b1.grad, w2.grad, b2.grad)",
        "# tensor(8.) tensor(4.) tensor(6.) tensor(2.)",
        "",
        "# the same numbers as our hand computation:",
        "#   dL/dw1 = 8,  dL/db1 = 4,  dL/dw2 = 6,  dL/db2 = 2"], lh=56,
        hl={0: PALE_OR, 3: PALE_GR}, note="loss.backward() IS backpropagation: it fills .grad of every tensor that has requires_grad=True.")),
          'Now one line: L dot backward. PyTorch walks the graph backward and fills the grad field of every parameter. Printing '
          'them: eight, four, six, two, the same numbers we computed by hand. The backward pass of the lecture is one line of '
          'code. The rest of this video is about the other lines around it.'),
]
SCENES += pause_question(
    "After L.backward() in the code above, with x0 = 2, y = 3, w1 = 2, b1 = -1, w2 = 2, b2 = -1, what does w2.grad contain?",
    ["tensor(8.)", "tensor(6.)", "tensor(4.)", "None"], 1,
    "dL/dw2 = (o - y) x x1 = 2 x 3 = 6. (w1.grad is 8 and b1.grad is 4; before backward() all .grad fields are None.)",
    "Pause and think. After L dot backward, what does w two dot grad contain? Is it A, tensor eight? B, tensor six? C, tensor four? Or D, None?",
    'The answer is B, six. The gradient with respect to w two is the error o minus y, two, times the input of that layer, x '
    'one, three. Eight is the gradient of w one, four is the gradient of b one, and None is what grad holds before we call '
    'backward.')

# ---------------- Chapter 3: data and model ----------------
MODEL_CODE = [
    "class NeuralNetwork(nn.Module):",
    "    def __init__(self):",
    "        super().__init__()",
    "        self.flatten = nn.Flatten()",
    "        self.linear_relu_stack = nn.Sequential(",
    "            nn.Linear(28*28, 512), nn.ReLU(),",
    "            nn.Linear(512, 512), nn.ReLU(),",
    "            nn.Linear(512, 10))",
    "    def forward(self, x):",
    "        x = self.flatten(x)",
    "        logits = self.linear_relu_stack(x)",
    "        return logits",
]
MODEL_COMM = {3: ("each 28 x 28 image becomes 784 numbers", CYAN), 4: ("modules applied IN ORDER", CYAN), 5: ("784 -> 512, then ReLU", CYAN),
              6: ("512 -> 512, then ReLU", CYAN), 7: ("512 -> 10: NO ReLU after the last layer", GREEN), 11: ("raw scores, called LOGITS", GREEN)}
SCENES += [
    Scene(slide_image(R6, 42, "Recitation 6, slide 42: a Dataset gives one (image, label) pair at a time.", "Datasets (slide 42)"),
          "Now data. A dataset is a class that gives you one example at a time, an image and its label. Many are pre-loaded, for images, text and audio, and you can write your own. "
          "The recitation uses FashionMNIST: twenty-eight by twenty-eight greyscale pictures of clothes, such as ankle boots, shirts, bags, and trousers, with ten classes.",
          chapter="Data and the model"),
    Scene(custom("Datasets and DataLoaders (slides 42-43)", p_code([
        "training_data = datasets.FashionMNIST(root=\"data\", train=True, download=True,",
        "        transform=ToTensor(),",
        "        target_transform=Lambda(lambda y: torch.zeros(10, dtype=torch.float)",
        "                                .scatter_(0, torch.tensor(y), value=1)))   # one-hot label",
        "",
        "train_dataloader = DataLoader(training_data, batch_size=64, shuffle=True)",
        "for batch_idx, (imgs, labels) in enumerate(train_dataloader):",
        "    print(batch_idx, imgs.shape, labels.shape)",
        "# 0  torch.Size([64, 1, 28, 28])  torch.Size([64])"], size=28, lh=52,
        note="The DataLoader serves mini-batches of 64, reshuffled each epoch (one-hot labels would be [64, 10]).")),
          'The code. ToTensor turns an image into a tensor. The target transform turns the integer label into a one-hot vector. A '
          'dataset gives one example at a time, but for training we want mini-batches in a new random order each epoch: that is '
          'the DataLoader, with batch size sixty-four and shuffle equals True. Looping over it gives batches of images of shape '
          'sixty-four, one, twenty-eight, twenty-eight: batch, channel, height, width. One note: the slide prints the labels as '
          'shape sixty-four, which fits a version without the one-hot transform. With it, they would be sixty-four by ten.'),
    Scene(custom("Defining a model: the constructor (slide 44)", p_code(MODEL_CODE, upto=8, comments=MODEL_COMM, ccol=1050, lh=54, size=30, hl={3: PALE_PU, 4: PALE_PU})),
          'Now the model, slide forty-four. A model is a class that inherits from nn dot Module, and the constructor creates the '
          'layers. Flatten turns each two-dimensional image into an array of seven hundred eighty-four numbers. Sequential is an '
          'ordered container: data passes through the modules in order. First a linear layer from seven hundred eighty-four to '
          'five hundred twelve, then a ReLU, another linear layer and a ReLU, and a last linear layer to ten outputs. The last '
          'layer has no ReLU, as in every network we have seen.'),
    Scene(custom("Defining a model: the forward method", p_code(MODEL_CODE, comments=MODEL_COMM, ccol=1050, lh=54, size=30, hl={8: PALE_PU, 9: PALE_PU, 10: PALE_PU, 11: PALE_PU})),
          'The forward method says what happens to an input: flatten it, run it through the stack, return the result: the logits, '
          'ten raw scores, one per class. There is no backward method: PyTorch builds the backward pass itself, from the '
          "operations recorded in the forward pass. That is the autograd we just saw. Important: the lecture's can-do list says "
          'you should be able to write a fully connected network with ReLU, and this is the way.',
          exam="Write a fully connected ReLU network in PyTorch (lecture 6 can-do list)"),
    sc("The shapes flowing through the model", p_shapes(4),
       "Let us follow the shapes, for a batch of sixty-four images. The input is sixty-four, one, twenty-eight, twenty-eight. Flatten gives sixty-four by seven hundred eighty-four, one row per image. The first linear layer gives sixty-four by five hundred twelve. The ReLU does not change the shape."),
    sc("The shapes flowing through the model", p_shapes(8),
       'The second linear layer keeps five hundred twelve. The last gives sixty-four by ten: ten logits per image. These go '
       'into the loss function, here cross entropy, which gives one number. Rule of thumb: the output size of each layer must '
       'match the input size of the next, and the last output size equals the number of classes.'),
]
SCENES += derivation_steps("How many parameters?", [
    (r"784\cdot 512+512=401{,}920", "layer 1: a 512 x 784 weight matrix plus 512 biases",
     "How many parameters does this model have? Count weights plus biases, layer by layer. Layer one: seven hundred eighty-four times five hundred twelve weights, plus five hundred twelve biases, which is four hundred one thousand, nine hundred twenty."),
    (r"512\cdot 512+512=262{,}656", "layer 2: a 512 x 512 weight matrix plus 512 biases",
     "Layer two: five hundred twelve times five hundred twelve, plus five hundred twelve, which is two hundred sixty-two thousand, six hundred fifty-six."),
    (r"512\cdot 10+10=5{,}130", "layer 3: a 10 x 512 weight matrix plus 10 biases",
     "Layer three: five hundred twelve times ten, plus ten, which is five thousand, one hundred thirty. ReLU and Flatten have no parameters."),
    (r"401{,}920+262{,}656+5{,}130=669{,}706", "about 0.67 million parameters, all trained by backprop",
     'The total is six hundred sixty-nine thousand, seven hundred six. Important for the exam: counting parameters of a '
     'small network, weights times inputs plus biases, appeared in the 2024 exam question we solved earlier in this video, '
     'and in a 2022 question.'),
], legend=[(r"n_{in}\cdot n_{out}", "weights of a linear layer"), (r"n_{out}", "biases of a linear layer"), (r"\mathrm{ReLU}", "no parameters")], size=56, exam="Count parameters of a fully connected net (2024 Q5, 2022)")
SCENES += [
    Scene(bullets("Logits, softmax and the loss", [
        "The model returns LOGITS: raw scores, one per class, any real numbers.",
        "loss_fn = nn.CrossEntropyLoss() already CONTAINS the softmax: give it logits, do not add a softmax inside the model.",
        "To get probabilities at test time: nn.Softmax(dim=1)(logits); the predicted class is the argmax.",
        "Before training the loss is about ln(10) = 2.3026: ten classes, all equally likely."]),
          'A word about the output. The model returns logits: raw scores, any real numbers. The loss function, nn dot Cross '
          'Entropy Loss, already contains the softmax, so we give it logits and do not add a softmax inside the model. At test '
          'time, for probabilities we apply softmax ourselves, and the predicted class is the argmax. Before training the network '
          'is guessing, so the loss is about the natural log of ten, two point three zero two six.'),
]

# ---------------- Chapter 4: the training loop ----------------
LOOP48 = [
    "optimizer = torch.optim.SGD(model.parameters(), lr=0.001)",
    "for n in range(num_epochs):",
    "    y_pred = model(X)                 # forward pass",
    "    loss = loss_fn(y_pred, y)         # the loss",
    "    optimizer.zero_grad()             # clear gradients of the previous iteration",
    "    loss.backward()                   # backward pass: backpropagation",
    "    optimizer.step()                  # one step against the gradient",
]
SCENES += [
    Scene(slide_image(L6, 48, "Lecture 6, slide 48: the PyTorch optimization code.", "The training loop (lecture slide 48)"),
          "Now the heart of the matter: training. This is the last slide of the lecture, slide forty-eight. Let us read it line by line.",
          chapter="The training loop"),
    Scene(custom("The training loop, call by call", p_code(LOOP48, lh=62, size=32, hl={5: PALE_OR},
                                                           note="Lecture slide 48. The optimizer is told which tensors to train: model.parameters().")),
          "First we create the optimizer, here plain SGD, and tell it which tensors to train: the model's parameters. The "
          'learning rate is zero point zero zero one. Then for every epoch, the same five steps. One: y pred equals model of X, '
          'the forward pass. Two: the loss. Three: zero grad, which clears the gradients left from the previous iteration. Four: '
          'loss dot backward, the backward pass, the backpropagation we did by hand. Five: optimizer dot step, which updates '
          'every parameter against its gradient.'),
    sc("The five calls and the theory", p_loop(5),
       "The five calls next to the theory. The forward pass computes and stores the z's and a's. The loss turns the output "
       'into one number. Zero grad erases old gradients. The backward pass fills the gradient of every parameter. The step '
       'updates each parameter: theta minus the learning rate times the gradient. Backpropagation only computes the gradient; '
       'the optimizer uses it. Mixing them up is a classic mistake.'),
    Scene(custom("Why zero_grad? Gradients ACCUMULATE", p_code([
        "L.backward()",
        "print(w1.grad)          # tensor(8.)",
        "",
        "# next iteration: rebuild the graph with a new forward pass, call backward again,",
        "# but we forgot optimizer.zero_grad() ...",
        "print(w1.grad)          # tensor(16.)   8 + 8: the new gradient was ADDED to the old one",
        "",
        "optimizer.zero_grad()   # every .grad is cleared, so the next backward gives 8 again"], lh=56, hl={5: PALE_RE, 7: PALE_GR},
        note="Without zero_grad, each batch's gradient is added to the previous ones: the update goes in the wrong direction.")),
          'Why zero grad? Because backward does not overwrite the gradients, it adds to them. In our little experiment the first '
          'backward gives eight; another forward and backward without clearing adds a new eight to the old one, and w one dot '
          'grad shows sixteen. The step would use a mixture of old and new gradients, which is wrong. Zero grad clears them, so '
          'every iteration starts fresh.'),
    Scene(custom("The recitation's version: mini-batches (slide 45)", p_code([
        "loss_fn = nn.CrossEntropyLoss()",
        "optimizer = torch.optim.SGD(model.parameters(), lr=learning_rate)",
        "",
        "def train_loop(dataloader, model, loss_fn, optimizer):",
        "    model.train()",
        "    for batch, (X, y) in enumerate(dataloader):     # one mini-batch at a time",
        "        pred = model(X)                  # forward",
        "        loss = loss_fn(pred, y)",
        "        loss.backward()                  # gradients -> .grad of every parameter",
        "        optimizer.step()                 # update the parameters",
        "        optimizer.zero_grad()            # clear, after each batch"], size=29, lh=54, hl={8: PALE_OR, 9: PALE_OR, 10: PALE_OR},
        note="Same five calls. zero_grad: after step (here) or before backward (slide 48), once per iteration.")),
          'Slide forty-five of the recitation gives a complete training loop as a function. It loops over the DataLoader, so each '
          'iteration works on one mini-batch of sixty-four examples. Inside, the same calls: forward pass, loss, backward, step '
          'and zero grad. The three boxed lines are backward, step and zero grad. Here zero grad comes at the end of each '
          'iteration, in the lecture before backward; both are fine, as long as it happens once per iteration. Model dot train '
          'switches the model to training mode.'),
    Scene(bullets("Gradient descent or SGD? Epochs and batches", [
        "Lecture slide 48 passes ALL of X at every step: that is full-batch gradient descent (every step costs a pass over all the data).",
        "The recitation's loop uses a DataLoader: each step uses ONE mini-batch of 64: that is mini-batch SGD (cheaper steps, noisy gradients, helps escape local minima and saddle points).",
        "One EPOCH = one complete pass over the training set = many steps. Training usually runs many epochs.",
        "Cost of one forward + backward pass on one example: O(L) (video 14b)."]),
          'A small remark. Slide forty-eight passes all of X in every step: full-batch gradient descent, although week five '
          "called it SGD. The recitation's loop uses a DataLoader, so every step uses one mini-batch: mini-batch SGD. The steps "
          'are cheaper and noisier, and the noise helps escape local minima and saddle points, as we saw in video fourteen a. One '
          'epoch is one complete pass over the training set, made of many steps, and training usually needs many epochs.'),
]
SCENES += pause_question(
    "In a PyTorch training loop you forget optimizer.zero_grad() completely. What happens?",
    ["Nothing: PyTorch clears the gradients automatically", "Gradients of all batches add up in .grad: wrong updates", "backward() raises an error", "The learning rate becomes zero"], 1,
    "loss.backward() ADDS to .grad. Without zero_grad the gradients of all previous batches accumulate, so the update direction is a mixture of old and new gradients.",
    "Pause and think. In a PyTorch training loop you forget optimizer dot zero grad completely. What happens? A, nothing, PyTorch clears the gradients automatically. B, the gradients of all batches add up in dot grad, so the updates are wrong. C, backward raises an error. D, the learning rate becomes zero.",
    "The answer is B. Backward adds to the grad field, it does not overwrite it. Without zero grad, the gradients of all previous batches accumulate, so the update direction becomes a mixture of old and new gradients. PyTorch does not clear them for you, and there is no error.")
SCENES += [
    sc("Training results (slide 46)", p_results(0),
       "Slide forty-six shows the result. Before training, the network is just guessing: accuracy seven point three percent, and an average loss of two point three zero four eight, almost exactly the natural log of ten. With ten classes, guessing gives about ten percent."),
    sc("Training results (slide 46)", p_results(1),
       "After twenty epochs of SGD, the accuracy is seventy-eight point one percent and the average loss is zero point six two six. The loss fell, and the accuracy rose. That is the whole story: forward, backward, step, many times."),
    Scene(custom("Using the trained model, and saving it (slides 46-47)", p_code([
        "X, y = test_data[0]                          # one test example",
        "logits = model(X)",
        "pred_probab = nn.Softmax(dim=1)(logits)      # probabilities",
        "y_pred = pred_probab.argmax(1).item()        # most likely class",
        "# Real class: 9, Predicted class: 9          # class 9 = ankle boot",
        "",
        "torch.save(model.state_dict(), 'model_weights.pth')       # save the learned parameters",
        "",
        "loaded_model = NeuralNetwork().to(device)                  # first create the SAME architecture",
        "loaded_model.load_state_dict(torch.load('model_weights.pth', weights_only=True))",
        "# <All keys matched successfully>"], size=27, lh=52,
        note="A saved model is just the parameters (state_dict). To load, build the same architecture first.")),
          'Using the model. We take a test example, run it through the model, apply softmax, and take the argmax. Here the real '
          'class is nine, an ankle boot, and the predicted class is nine. Slide forty-seven: saving. We save the learned '
          'parameters, the state dict, with torch dot save. To load, we first create a model of the same architecture, then load '
          'the state dict into it; the message says all keys matched successfully. A saved model is just a file of numbers.'),
    Scene(bullets("A first look at momentum (Recitation 7, slides 17-18)", [
        "Plain SGD: each step uses only the current mini-batch gradient, which is NOISY.",
        "Momentum: keep a running average of past gradients and step along it: like a heavy ball that keeps rolling through small bumps and saddle points.",
        "In PyTorch it is one more argument: torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9).",
        "Momentum, Adam and AdamW are studied later in the course; the lecturer's Moed A, Question 12 asks about them."]),
          'A last remark from Recitation seven, which linked a video on escaping local minima with momentum. Plain SGD uses only '
          'the current mini-batch gradient, which is noisy. Momentum keeps a running average of the past gradients, like a heavy '
          'ball that keeps rolling through small bumps. In PyTorch it is one more argument, momentum equals zero point nine. We '
          "study momentum, Adam and AdamW later in the course; the lecturer's Moed A exam has a question on them, so remember the name."),
    Scene(bullets("Exam-style: the training loop in pseudocode", [
        "1. Initialize the parameters theta (randomly) and choose the learning rate alpha.",
        "2. For each epoch, and for each mini-batch (X, y):",
        "     a. Forward pass: pred = model(X), storing every layer's values.",
        "     b. Loss: loss = loss_fn(pred, y).",
        "     c. Zero the gradients, then backward pass: compute dL/dtheta for every parameter (backprop).",
        "     d. Update: theta <- theta - alpha * dL/dtheta.",
        "3. Stop after enough epochs, or when the validation loss stops improving."], highlight_last=False),
          'If an exam asks for the training loop in pseudocode, this is the answer. Initialize the parameters and choose a '
          'learning rate. For each epoch and each mini-batch: forward pass, storing the values; compute the loss; zero the '
          'gradients; backward pass, which is backpropagation, giving the gradient of the loss with respect to every parameter; '
          'update: theta becomes theta minus alpha times the gradient. Stop after enough epochs, or when the validation loss '
          'stops improving. Important for the exam: name the forward pass, the loss, the backward pass and the update, and say '
          'that the gradients are cleared every iteration.',
          exam="Lecture 6 can-do list: forward pass, backward pass, update"),
]

# ---------------- Chapter 5: optimization exam question ----------------
SCENES += [
    Scene(slide_image(EX24, 4, "2024 Moed B, Question 1 (IML staff): optimization, a W-shaped loss, local minima.", "Optimization exam question: 2024 Moed B, Question 1", crop=(0.08, 0.12, 0.96, 0.66)),
          'A second older question: 2024 Moed B, question one, about optimization. Part one asks for an advantage of analytical '
          'methods, part two for an advantage of numerical methods. Part three shows a W-shaped loss curve with two valleys and '
          'claims that gradient descent is guaranteed to converge to the optimal solution. Part four is about training a neural '
          'network with SGD when you worry you are stuck near a local minimum.',
          chapter="Optimization question: 2024 Q1"),
    sc("2024 Q1, part 3: the W-shaped loss", p_wcurve(1),
       "Part three. The claim is false. If we start in the basin of the shallower valley, gradient descent slides down into it, and then the gradient is zero, so it stays there. That is a local minimum, not the global one. A guarantee holds only for convex functions."),
    sc("2024 Q1, part 4: restart from another point", p_wcurve(2),
       "Part four, b: restarting training with a different random initialisation might help. A new starting point may land in a different valley, perhaps a deeper one. "
       "That is also why training the same network several times with different seeds is common practice."),
    Scene(bullets("2024 Q1: the answers", [
        "1. Analytical (closed form) solution: exact, no learning rate or iterations, the true global optimum (e.g. ridge regression).",
        "2. Numerical (GD, SGD): works when there is no closed form (non-linear models, neural networks) and scales to big data with mini-batches.",
        "3. FALSE: from the shallow side, GD converges to the local minimum and stays (zero gradient). Only convex losses give a guarantee.",
        "4a. A bigger learning rate with more steps MIGHT help (it can jump out of a narrow valley) but may also diverge.  4b. Restart from a different random initialisation: might help."]),
          "The answers. One: an analytical solution is exact, needs no learning rate or iterations, and gives the true global optimum, as in ridge regression. Two: numerical methods work when there is no closed form, as for neural networks, and scale to big data with mini-batches. "
          "Three: false, because gradient descent stops at a local minimum. Four, a: increasing the learning rate and running more steps might help, since a big step can jump out of a narrow valley, but it can also diverge. Four, b: restarting from a different initialisation might help. "
          "In true or false questions, 'might help' is usually true.",
          exam="Local minima, restarts, learning rate (2024 Q1; 2026 Moed B Q12)"),
]


# ---------------- Mix-ups, summary, recall ----------------
SCENES += [
    Scene(bullets("Common mix-ups", [
        "TIMES gate: the SAME input instead of the OTHER one. PLUS gate: it COPIES the gradient, it does not split it.",
        "1/x gate: forgetting the minus sign, or using the output instead of the forward INPUT. Minus times minus is plus.",
        "Using the forward value of the wrong wire: label every wire first.",
        "dL/dW = delta x INPUT^T, dL/db = delta. The ReLU derivative looks at z BEFORE the ReLU. Dead ReLU: gradient 0.",
        "Backprop COMPUTES the gradient; the optimizer USES it. Forgetting zero_grad(): gradients ACCUMULATE.",
        "Softmax inside the model AND CrossEntropyLoss. The network loss is NON-convex: no global guarantee."]),
          'Common mix-ups. One: at a times gate, using the same input instead of the other one; a plus gate copies the gradient, '
          'it does not split it. Two: at a one over x gate, forgetting the minus sign, or using the output instead of the input; '
          'minus times minus is plus. Three: using the forward value of the wrong wire: label every wire first. Four: the weight '
          'gradient uses the input of the layer, the bias gradient does not, the ReLU derivative looks at z before the ReLU, and '
          'a dead ReLU blocks the gradient. Five: backpropagation computes the gradient, the optimizer uses it, and forgetting '
          'zero grad makes gradients accumulate. Six: a softmax inside the model with a loss that already contains it. And the '
          'loss is not convex, so there is no global guarantee.',
          chapter="Mix-ups and summary"),
    Scene(bullets("What you should be able to do (lecture 6, slide 49)", [
        "Fill a confusion matrix and compute precision, recall and F1; say why accuracy is not enough; read an ROC curve (video 13).",
        "Explain why stacked linear layers are still linear (video 14a).",
        "Write a fully connected network with ReLU (video 14a, and nn.Sequential, Linear, ReLU in this video).",
        "Run a forward and a backward pass on a small network (videos 14a and 14b).",
        "Explain why backpropagation costs O(L) and not O(L^2) (video 14a)."]),
          "The last slide of the lecture lists what you should be able to do. Fill a confusion matrix, compute precision, recall and F one, say why accuracy is not enough, and read an ROC curve: that was video thirteen. "
          "Explain why stacked linear layers are still linear, write a fully connected network with ReLU, run a forward and a backward pass on a small network, and explain why backpropagation costs order L and not L squared: videos fourteen a and fourteen b. "
          "Use this list as your checklist. If you can do all five from a blank page, you are ready for the exam questions on this lecture."),
    Scene(bullets("Summary", [
        "Matrix backprop: dL/dz = dL/da * sigma'(z); dL/dW = dL/dz a^T; dL/db = dL/dz; pass back W^T dL/dz. The dead third unit gives a zero row in dL/dW1.",
        "Learning rate 1 overshoots: loss 2 -> 4.5. Learning rate 0.1: loss 2 -> 0.2592.",
        "Gates: plus copies, times swaps, +1 passes, 1/x gives -1/x^2. The lecturer's Q4: A..F = -1, G = -2, H = 2, I = -1, J = -3. 2024 Q5: w2 gradient 0.",
        "PyTorch: loss.backward() = backprop; optimizer.step() = update; zero_grad() every iteration.",
        "Dead ReLU: gradient 0. Too big a learning rate: loss UP. Non-convex loss: local minima."]),
          'Summary. In matrix form, backpropagation uses the activation derivative, an outer product for the weights, the bias '
          'gradient, and the transpose to pass the gradient back. In the example a dead unit gave a zero row in the gradient of '
          'layer one; a learning rate of one made the loss go up, zero point one worked. On a graph: plus copies, times swaps, '
          "plus one passes through, one over x gives minus one over x squared. The lecturer's answers: A to F minus one, G minus two, H "
          'two, I minus one, J minus three. In the 2024 question w two got zero gradient. In PyTorch, backward is '
          'backpropagation, step is the update, zero grad every iteration. A dead ReLU gives zero gradient, a too big learning '
          'rate raises the loss, and the loss is non-convex.'),
    Scene(bullets("Answer from memory before video 15", [
        "1. State the four gate rules and use them: a times gate has inputs 4 and -3 and upstream gradient 5. For L = 1 / (1 + w x) with w = 2, x = 1: dL/dw and dL/dx?",
        "2. z1 = (3, -2, 1) and the arriving gradient is dL/da1 = (1, 4, -2): what is dL/dz1 for a ReLU layer, and which weights get none? Why can a learning rate that is too big make the loss go UP?",
        "3. Write the training loop in pseudocode (five calls): which call is backpropagation and which is gradient descent? Why does a dead ReLU stop the gradient?"]),
          'Before video fifteen, answer from memory. One: state the four gate rules. A times gate with inputs four and minus '
          'three and upstream gradient five: what are the two gradients? And for L equals one over, one plus w times x, with w '
          'equal to two and x equal to one: the gradients of w and x. Two: z one is three, minus two, one, and the arriving '
          'gradient is one, four, minus two: what is the gradient with respect to z one, and which weights get none? Why can a '
          'too big learning rate make the loss go up? Three: write the training loop in pseudocode: which call is '
          'backpropagation, which is gradient descent? Why does a dead ReLU stop the gradient? See you in the next video.'),
]


def _split_long(scenes, limit=125):
    """Split any narration over `limit` words into two scenes with the same picture (at a sentence boundary)."""
    import dataclasses
    out = []
    for s_ in scenes:
        words = s_.say.split()
        if len(words) <= limit:
            out.append(s_); continue
        sents = re.split(r"(?<=[.?!])\s+", s_.say.strip())
        best, acc, k = None, 0, 0
        for i, t in enumerate(sents[:-1]):
            acc += len(t.split())
            dist = abs(acc - len(words) / 2)
            if best is None or dist < best[0]:
                best = (dist, i)
        i = best[1]
        a, b = " ".join(sents[:i + 1]), " ".join(sents[i + 1:])
        out.append(dataclasses.replace(s_, say=a, pause=0.3))
        out.append(dataclasses.replace(s_, say=b, chapter=None))
    return out

SCENES = _split_long(SCENES)

QUESTIONS = [{'q': 'Recitation network: x = (1, 2), y = 1, W1 = [[1,0],[0,1],[1,-1]], W2 = (1, 1, -1), zero biases. What is the output a2 and the loss?',
  'options': ['a2 = 3, L = 2', 'a2 = 2, L = 0.5', 'a2 = 3, L = 4', 'a2 = 1, L = 0'],
  'answer': 0,
  'explain': 'z1 = (1, 2, -1), a1 = (1, 2, 0), a2 = 1 + 2 - 0 = 3, L = (3 - 1)^2 / 2 = 2.'},
 {'q': 'In that example, why is the third row of dL/dW1 equal to zero?',
  'options': ['The third hidden unit was off (z = -1 < 0), so the ReLU mask cut its gradient to 0',
              'The third weight is zero',
              'The output weight w3 is negative',
              'Because the bias is zero'],
  'answer': 0,
  'explain': 'dL/dz1 = (2, 2, -2) masked by (1, 1, 0) = (2, 2, 0). The third entry of dL/dz1 is 0, so the whole third row of the outer product '
             'dL/dz1 x^T is 0. (The weights are not zero.)',
  'exam': True},
 {'q': 'A 1/x gate has forward input a = -1 and upstream gradient 1. What gradient does it pass back?',
  'options': ['-1', '1', '-1/2', '0'],
  'answer': 0,
  'explain': 'The local derivative of 1/a is -1/a^2 = -1/1 = -1, so the gradient is 1 x (-1) = -1. This is A in 2026 Moed A, Q4.',
  'exam': True},
 {'q': 'A times gate has inputs w = 1 and x = 3 and upstream gradient -1. What are dL/dw and dL/dx?',
  'options': ['dL/dw = -3, dL/dx = -1', 'dL/dw = -1, dL/dx = -3', 'dL/dw = -3, dL/dx = -3', 'dL/dw = 3, dL/dx = 1'],
  'answer': 0,
  'explain': 'A times gate swaps: dL/dw = upstream x x = -1 x 3 = -3 and dL/dx = upstream x w = -1 x 1 = -1. (This is J and I in 2026 Moed A, '
             'Q4.)',
  'exam': True},
 {'q': "In the lecturer's Moed A Q4 the times gate has inputs w1 = 2 and x1 = -2 and upstream gradient E = -1. What is the gradient of w1 (letter H)?",
  'options': ['+2', '-2', '-1', '-4'],
  'answer': 0,
  'explain': 'H = E x (the OTHER input, x1) = (-1) x (-2) = +2. G, the gradient of x1, is E x w1 = -2.',
  'exam': True},
 {'q': "(Open) Write the four steps of the backward pass for one layer l in the recitation's notation, with the shape of each result for W^l of size "
       'm x n.',
  'open': True,
  'explain': "(1) dL/dz^l = dL/da^l (entrywise) sigma'(z^l): size m x 1. (2) dL/dW^l = dL/dz^l (a^(l-1))^T: outer product, size m x n, like W^l. (3) "
             'dL/db^l = dL/dz^l: m x 1. (4) dL/da^(l-1) = (W^l)^T dL/dz^l: n x 1, handed to the previous layer. Forward values z^l and a^(l-1) must '
             'have been stored.',
  'exam': True},
 {'q': '(Open) A graph has a times gate with inputs 2 and 5 whose output goes into a +1 gate, then a 1/x gate whose output is the loss (gradient 1). '
       'Find the gradients of the two inputs.',
  'open': True,
  'explain': 'Forward: 2 x 5 = 10, +1 = 11, 1/11 = 0.0909. Backward: 1/x gate: -1/11^2 = -1/121 = -0.00826. The +1 gate passes it through: -0.00826. '
             'The times gate swaps: gradient of the input 2 is -0.00826 x 5 = -0.0413; gradient of the input 5 is -0.00826 x 2 = -0.0165. (Like '
             '2026 Moed A, Q4.)',
  'exam': True},
 {'q': 'In PyTorch, what does loss.backward() do?',
  'options': ['Runs backpropagation: fills .grad of every tensor with requires_grad=True',
              'Updates the parameters with the learning rate',
              'Sets all gradients to zero',
              'Runs the forward pass again'],
  'answer': 0,
  'explain': 'backward() is the backward pass (backpropagation): it computes dL/d(parameter) and stores it in .grad. The update is optimizer.step(); '
             'clearing is optimizer.zero_grad().',
  'exam': True},
 {'q': 'Why must we call optimizer.zero_grad() in every iteration?',
  'options': ['backward() ADDS to .grad, so old gradients would pile up and corrupt the update',
              'Because the learning rate must be reset',
              'Because PyTorch forgets the model weights',
              'Because the loss would be negative'],
  'answer': 0,
  'explain': "Gradients accumulate in .grad. Without clearing them each iteration's update would use a sum of the gradients of all previous batches.",
  'exam': True},
 {'q': 'The model ends with nn.Linear(512, 10) and we train with nn.CrossEntropyLoss(). Where is the softmax?',
  'options': ['Inside CrossEntropyLoss: the model outputs raw logits',
              'At the end of the model, as an extra layer',
              'Nowhere: softmax is not needed for 10 classes',
              'In the DataLoader'],
  'answer': 0,
  'explain': 'nn.CrossEntropyLoss includes the softmax (and the log), so the model returns logits. For probabilities at test time use '
             'nn.Softmax(dim=1)(logits).'},
 {'q': 'A model has Flatten, Linear(784, 512), ReLU, Linear(512, 512), ReLU, Linear(512, 10). How many parameters?',
  'options': ['669,706', '401,920', '784 x 512 + 512 x 512 + 512 x 10 = 668,672 (no biases)', '1,319,424'],
  'answer': 0,
  'explain': '(784 x 512 + 512) + (512 x 512 + 512) + (512 x 10 + 10) = 401,920 + 262,656 + 5,130 = 669,706. Option C forgets the biases. (Like 2024 '
             'Moed B, Q5 part 5.)',
  'exam': True},
 {'q': "2024 Moed B Q1 part 3: 'gradient descent is guaranteed to converge to the optimal solution' for a W-shaped loss with two valleys. True or "
       'false?',
  'options': ['False: from the shallow side it stops in the local minimum',
              'True: gradient descent always finds the global minimum',
              'True, if the learning rate is small enough',
              'False, because the loss is not differentiable'],
  'answer': 0,
  'explain': 'A guarantee needs convexity. From a start in the basin of the shallower valley, GD reaches that local minimum, where the gradient is '
             'zero, and stays. (Restarting from another initialisation might help.)',
  'exam': True},
 {'q': '2024 Moed B Q5: i1 = +1, i2 = -1, h1 = ReLU(3 i1), h2 = ReLU(1 i1 + 2 i2), o = 1 + h1 + h2. Is w2 (the weight i1 -> h2) updated in backprop '
       'on this input?',
  'options': ['No: z2 = -1 so the ReLU is off and dL/dw2 = 0',
              'Yes: it always gets the gradient o - y',
              'Yes, because i1 = 1',
              'No, because w2 is the smallest weight'],
  'answer': 0,
  'explain': 'dL/dw2 = dL/do x w6 x 1(z2 > 0) x i1 and z2 = 1 - 2 = -1 < 0, so the product is 0. (Dead ReLU, 2024 Q5 part 4.)',
  'exam': True},
 {'q': '(Open) Write the body of one training iteration in PyTorch (or pseudocode) and say what each call does in the theory of backpropagation and '
       'gradient descent.',
  'open': True,
  'explain': 'pred = model(X): forward pass, stores every z and a. loss = loss_fn(pred, y): the loss, one number. optimizer.zero_grad(): clear the '
             'gradients left from the previous iteration (they accumulate). loss.backward(): the backward pass, i.e. backpropagation: the chain rule '
             'gives dL/dtheta for every parameter, stored in .grad. optimizer.step(): gradient descent update theta <- theta - alpha x grad. Repeat '
             'for every mini-batch and every epoch.',
  'exam': True}]

EXAM_FOCUS = ['Fill in gradients on a computation graph with *, +, +1 and 1/x gates (2026 Moed A, Q4, ten points): plus copies, times swaps, +1 passes '
 'through, 1/x gives -1/x^2 with the forward input. Label forward values first, go backward, write each rule.',
 'Run a forward and backward pass by hand on a small network with vectors: z = W a + b, ReLU mask, dL/dW as an outer product, pass back through W '
 'transposed; know that a dead unit gives zero gradient to its weights.',
 'Know why the learning rate matters: the gradient gives the direction, a too-big step makes the loss go UP (loss 2 to 4.5 with learning rate 1, to '
 '0.2592 with 0.1).',
 'Write the training loop in pseudocode or PyTorch: forward pass, loss, zero the gradients, backward pass (backpropagation), update step; say that '
 'backprop computes the gradient and the optimizer uses it.',
 'Know what the PyTorch calls mean: requires_grad, .grad, loss.backward() fills .grad, optimizer.step() updates, zero_grad() prevents accumulation; '
 'write a fully connected ReLU network with nn.Sequential and count its parameters.',
 'Older-exam style: a dead ReLU gives zero gradient (2024 Q5), gradient descent on a non-convex loss can stop in a local minimum and restarting may '
 'help (2024 Q1).']

EXAM_PRACTICE = ['2026 Moed A, Question 4 (exams/IML_2026_Moed_A.pdf, page 6): backpropagation on a computation graph, gradients A-J; official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf, page 3.',
 '2026 Moed B, Question 12 (exams/IML_2026_Moed_B.pdf): mini-batch SGD and a learning rate that is too high; official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf.',
 '2024 Moed B, Question 5 (exams/67577_2024_2_2_1.pdf, page 9): forward pass in a small network, bias terms, a dead ReLU and a parameter count '
 '(solved in this video). Our answer: notes/exams_older.md.',
 '2026 Moed A, Question 12 (exams/IML_2026_Moed_A.pdf): momentum, Adam, AdamW (later in the course); and Moed B, Question 12 '
 '(exams/IML_2026_Moed_B.pdf): mini-batch SGD and a learning rate that is too high. Official answers in the _Answer.pdf files.',
 'Secondary (older exam, our answer in notes/exams_older.md): 2024 Moed B, Question 1 (exams/67577_2024_2_2_1.pdf, page 4): analytical vs numerical '
 'optimisation, a W-shaped loss, escaping local minima.']

RECITATION_PRACTICE = ['Recitation 7, slides 23-25: redo the example with x = (2, -1), y = 0 (answer: dL/dW2 = (-2, 0, -3), dL/dz1 = (-1, 0, 1), dL/dW1 = [[-2, 1], [0, '
 '0], [2, -1]]), then update with learning rate 0.1 and rerun the forward pass.',
 'Recitation 7, slide 22: write the four backward formulas and the shape of every result for a layer with m outputs and n inputs.',
 "Draw your own graph with *, +, +1 and 1/x gates (as in the lecturer's Q4), choose forward values, and fill the gradients. Check one of them with a small "
 'nudge of the input.',
 'Recitation 6, slides 44-45: for the NeuralNetwork class and batch size 64 write the shape after every layer ([64,1,28,28] -> [64,784] -> [64,512] '
 '-> [64,512] -> [64,10]) and count the parameters (669,706); explain what happens without optimizer.zero_grad().',
 'Lecture 6, slide 48: write the training loop from memory in PyTorch and in plain pseudocode.',
 'Recitation 6, slides 34-41: predict the output of the tensor indexing and operations on a 4 x 4 tensor of ones without running the code.',
 'Exercise 3, Sec 5-6: PyTorch autograd, nn.Linear, CrossEntropyLoss on raw logits, optimizer/zero_grad training loop']

CHEATSHEET = ["Recitation notation: z^l = W^l a^(l-1) + b^l, a^l = sigma(z^l). Backward: dL/dz^l = dL/da^l (entrywise) sigma'(z^l); dL/dW^l = dL/dz^l "
 '(a^(l-1))^T; dL/db^l = dL/dz^l; dL/da^(l-1) = (W^l)^T dL/dz^l.',
 'Example (2 -> 3 ReLU -> 1, W1 = [[1,0],[0,1],[1,-1]], W2 = (1,1,-1), x = (1,2), y = 1): z1 = (1,2,-1), a1 = (1,2,0), a2 = 3, L = 2.',
 'Backward of the example: dL/dz2 = 2, dL/dW2 = (2,4,0), dL/da1 = (2,2,-2), dL/dz1 = (2,2,0), dL/dW1 = [[2,4],[2,4],[0,0]], dL/db1 = (2,2,0). The '
 'dead unit 3 gets a zero row.',
 'Learning rate 1: W1 = [[-1,-4],[-2,-3],[1,-1]], all ReLUs off, loss 2 -> 4.5 (overshoot). Learning rate 0.1: loss 2 -> 0.2592.',
 'Gates: PLUS copies the upstream gradient; TIMES swaps the inputs (da = up x b, db = up x a); +1 passes it through; 1/x gives -1/x^2 x upstream '
 '(forward input x).',
 '2026 Moed A Q4: forward 1/(1 + w0 x0 + w1 x1 + w2) with w0=1, x0=3, w1=2, x1=-2, w2=-1. Answer: A=B=C=D=E=F=-1, G=-2, H=2, I=-1, J=-3.',
 'Method on a graph: label every wire with its forward value, start from the output gradient (1), go backward gate by gate, write the rule used at '
 'each gate.',
 'Tensor fields: data, grad, grad_fn, is_leaf, requires_grad. requires_grad=True: PyTorch records the graph; c.backward() fills a.grad (times gate: '
 'a.grad = b).',
 'Training iteration (slide 48): pred = model(X); loss = loss_fn(pred, y); optimizer.zero_grad(); loss.backward(); optimizer.step(). backward = '
 'backpropagation, step = gradient descent update.',
 'zero_grad is needed because backward() ADDS to .grad (accumulation). One epoch = one pass over the training set; a DataLoader gives mini-batches '
 '(batch_size=64, shuffle=True).',
 'Model: class NeuralNetwork(nn.Module) with __init__ (Flatten, Linear, ReLU in nn.Sequential, no ReLU at the end) and forward(x). The model returns '
 'LOGITS; nn.CrossEntropyLoss contains the softmax.',
 'Shapes for a batch of 64: [64,1,28,28] -> Flatten [64,784] -> Linear [64,512] -> ReLU -> Linear [64,512] -> ReLU -> Linear [64,10]. Parameters: '
 '784x512+512 + 512x512+512 + 512x10+10 = 669,706.',
 'Save: torch.save(model.state_dict(), path); load: build the same NeuralNetwork(), then load_state_dict(torch.load(path)).',
 'Non-convex loss: GD may stop in a local minimum (2024 Q1); restart with another initialisation, noise of SGD and momentum (momentum=0.9) can help. '
 'Dead ReLU: gradient 0 (2024 Q5).']

FLASHCARDS = [{'front': 'Recitation 7: the four backward formulas for layer l?',
  'back': "dL/dz = dL/da (entrywise) sigma'(z); dL/dW = dL/dz (a_prev)^T; dL/db = dL/dz; dL/da_prev = W^T dL/dz.",
  'exam': True},
 {'front': 'Recitation example: backward results?',
  'back': 'dL/dz2 = 2, dL/dW2 = (2,4,0), dL/da1 = (2,2,-2), dL/dz1 = (2,2,0), dL/dW1 = [[2,4],[2,4],[0,0]].',
  'exam': True},
 {'front': 'What does the dead third unit do to dL/dW1?',
  'back': 'dL/dz1 is zero for that unit, so its whole row of dL/dW1 (and its bias gradient) is zero: it is not trained on this example.',
  'exam': True},
 {'front': 'Learning rate 1 in the recitation example?',
  'back': 'A big overshoot: all hidden z become negative, every ReLU is off, loss goes from 2 to 4.5. Learning rate 0.1 gives loss 0.2592.',
  'exam': True},
 {'front': 'Gate rule: PLUS.', 'back': 'Copies the upstream gradient to every input (local derivatives 1 and 1).', 'exam': True},
 {'front': 'Gate rule: TIMES.', 'back': 'Each input gets upstream x the OTHER input (swap): da = up x b, db = up x a.', 'exam': True},
 {'front': 'Gate rule: +1 and 1/x.',
  'back': '+1: gradient passes through unchanged. 1/x: upstream x (-1/x^2), with x the forward input of the gate.',
  'exam': True},
 {'front': '2026 Moed A Q4: the ten answers?',
  'back': 'A=B=C=D=E=F=-1, G=-2, H=+2, I=-1, J=-3 (output gradient 1; forward 1/(1 + w0 x0 + w1 x1 + w2) with w0=1, x0=3, w1=2, x1=-2, w2=-1).',
  'exam': True},
 {'front': 'Method for a computation-graph question?',
  'back': 'Label each wire with its forward value, start from the given output gradient, go gate by gate backward writing the rule, and check with a '
          'small nudge if time allows.',
  'exam': True},
 {'front': '2024 Moed B Q5 (i1 = +1, i2 = -1, h1 = ReLU(3 i1), h2 = ReLU(w2 i1 + w3 i2), o = h0 w4 + h1 w5 + h2 w6)?',
  'back': 'Not fully connected (no edge i2 -> h1). Output 4 (h1 = 3, h2 = ReLU(-1) = 0). w2 is NOT updated (dead ReLU: gradient 0). 6 parameters.',
  'exam': True},
 {'front': 'Write one training iteration in PyTorch (lecture slide 48).',
  'back': 'y_pred = model(X); loss = loss_fn(y_pred, y); optimizer.zero_grad(); loss.backward(); optimizer.step().',
  'exam': True},
 {'front': 'What does loss.backward() do?',
  'back': 'Backpropagation: computes dL/d(parameter) for every tensor with requires_grad=True and stores it in .grad.',
  'exam': True},
 {'front': 'What does optimizer.step() do?',
  'back': 'Updates each parameter with its stored gradient (SGD: theta <- theta - lr x grad). Backprop computes the gradient, the optimizer uses it.',
  'exam': True},
 {'front': 'Why call optimizer.zero_grad() every iteration?',
  'back': 'backward() ADDS to .grad. Without clearing, the gradients of all earlier batches accumulate and the update is wrong.',
  'exam': True},
 {'front': 'How is a model defined in PyTorch?',
  'back': 'class NeuralNetwork(nn.Module): __init__ creates Flatten and nn.Sequential(Linear, ReLU, ..., Linear); forward(x) flattens and runs the '
          'stack and returns logits. No backward method is needed.',
  'exam': True},
 {'front': 'Logits and CrossEntropyLoss?',
  'back': 'The model outputs raw scores (logits); nn.CrossEntropyLoss contains the softmax, so do not add a softmax inside the model. For '
          'probabilities use nn.Softmax(dim=1).',
  'exam': False},
 {'front': 'Parameters of Flatten, Linear(784,512), ReLU, Linear(512,512), ReLU, Linear(512,10)?',
  'back': '401,920 + 262,656 + 5,130 = 669,706 (weights n_in x n_out plus n_out biases per linear layer; ReLU and Flatten have none).',
  'exam': True},
 {'front': 'How do you save and load a PyTorch model?',
  'back': "torch.save(model.state_dict(), 'w.pth'); to load, create the same architecture, then model.load_state_dict(torch.load('w.pth', "
          'weights_only=True)).',
  'exam': False},
 {'front': 'Loss of an untrained 10-class network?',
  'back': 'About ln(10) = 2.3026 and accuracy about 10% (slide 46: 7.3% and 2.3048). After 20 epochs: 78.1% and 0.626.',
  'exam': False},
 {'front': '2024 Moed B Q1: GD on a W-shaped loss, guaranteed to find the optimum? Escaping a local minimum?',
  'back': 'False: from the shallow side GD stays in the local minimum. A bigger learning rate with more steps might help; restarting from a '
          'different random initialisation might help.',
  'exam': True}]

