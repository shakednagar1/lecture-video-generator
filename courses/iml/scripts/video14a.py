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
# generic drawing helpers (same style as the pilot scripts)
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
# the scalar network as a computation graph (slides 35-45): forward values above, gradients below
# ======================================================================
CX = [250, 610, 970, 1330, 1690]
CY = 560
CN = ["x0", "z1", "x1", "o", "L"]
OPS = ["w1*x0 + b1", "max(0, z1)", "w2*x1 + b2", "(o - y)^2 / 2"]
FW = ["2", "3", "3", "5", "2"]

def p_chain(nfwd=0, gr=None, par=False, pg=None, loc=None, hl=None, bw=0, note=None, vals=FW, ops=True, pvals=None):
    """nfwd: how many forward values are shown (0-5). gr: {node index: text} gradient under that circle.
    par: show parameter boxes; pg: {'w1': '8', ...} parameter gradients to show. loc: {arrow index: [lines]} local derivatives.
    hl: ('node', i), ('arrow', i) or ('par', name). bw: number of backward arrows shown (counted from the right).
    pvals: (w1, b1, w2, b2, y) strings to show in the parameter boxes."""
    gr = gr or {}; pg = pg or {}; loc = loc or {}
    pv = pvals or ("2", "-1", "2", "-1", "3")
    def p(d, im):
        R = 60
        for i in range(4):
            xa, xb = CX[i] + R, CX[i + 1] - R
            col = CYAN if i < nfwd - 1 else DIM
            hot = hl == ("arrow", i)
            arrow(d, (xa, CY), (xb, CY), ORANGE if hot else col, 6 if hot else 5, 20)
            if ops:
                center_text(d, (xa + xb) / 2, CY + 42, OPS[i], 27, GREY)
            if i >= 4 - bw:
                arrow(d, (xb - 6, CY + 78), (xa + 6, CY + 78), BWD, 4, 16)
        for i, x in enumerate(CX):
            hot = hl == ("node", i)
            circle(d, (x, CY), R, fill=(PALE_PU if hot else CARD), outline=(PURPLE if hot else EDGE), width=5 if hot else 3)
            center_text(d, x, CY, CN[i], 36, INK, True)
            if i < nfwd:
                center_text(d, x, CY - 100, vals[i], 44, FWD, True)
            if i in gr:
                center_text(d, x, CY + 128, gr[i], 34, BWD, True)
        if par:
            specs = [(0, f"w1 = {pv[0]}", f"b1 = {pv[1]}", "w1", "b1"), (2, f"w2 = {pv[2]}", f"b2 = {pv[3]}", "w2", "b2")]
            for k, (ai, t1, t2, n1, n2) in enumerate(specs):
                mx = (CX[ai] + CX[ai + 1]) / 2
                hot = hl == ("par", n1)
                h = 118 if (n1 in pg or n2 in pg) else 78
                top = 212
                card(d, (mx - 215, top, mx + 215, top + h), None, fill=(PALE_PU if hot else CARD), outline=(PURPLE if hot else EDGE), width=3)
                d.text((mx - 195, top + 10), t1 + "    " + t2, font=font(34, True), fill=FWD)
                if n1 in pg or n2 in pg:
                    s = f"dL/d{n1} = {pg.get(n1, '?')}   dL/d{n2} = {pg.get(n2, '?')}"
                    d.text((mx - 195, top + 62), s, font=font(27, True), fill=BWD)
                d.line([(mx, top + h), (mx, CY - 4)], fill=EDGE, width=3)
            mx = (CX[3] + CX[4]) / 2
            card(d, (mx - 130, 212, mx + 130, 290), None, fill=CARD, outline=EDGE)
            d.text((mx - 100, 222), f"target y = {pv[4]}", font=font(34, True), fill=CYAN)
            d.line([(mx, 268), (mx, CY - 4)], fill=EDGE, width=3)
        for ai, lines in loc.items():
            mx = (CX[ai] + CX[ai + 1]) / 2
            h = 18 + 38 * len(lines)
            card(d, (mx - 175, 726, mx + 175, 726 + h), None, fill=PALE_OR, outline=ORANGE, width=3)
            for k, t in enumerate(lines):
                center_text(d, mx, 726 + 18 + 19 + 38 * k, t, 28, ORANGE, True)
        if note:
            caption_box(d, note)
    return p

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


VIDEO = {
    "id": "v14a-neural-networks-backprop",
    "number": 14,
    "label": "14a",
    "lecture": 6,
    "lecture_title": "Neural networks and backpropagation",
    "title": "Neural networks and backpropagation",
    "subtitle": "Why linear models are not enough, ReLU and fully connected networks, how a network is trained, then the chain rule, a full forward and backward pass by hand, the cost of backpropagation, and the matrix form",
    "source": "Week 6, slides 18-47",
    "recitation": "Recitation 7, slides 5-18 and 20-21",
}


# ======================================================================
# diagrams for part a
# ======================================================================
def p_models_table(upto):
    def p(d, im):
        rows = [["", "Distance (kNN)", "Trees", "Linear"],
                ["Parameters", "None", "Structure; per node: dimension and threshold", "Weights and bias"],
                ["Hyper-parameters", "K, distance function", "Max depth, max nodes", "L2 strength; ridge or logistic"],
                ["Optimization", "None", "Greedy", "SGD or closed form"],
                ["Loss", "None", "Accuracy or entropy (average surprise)", "L2 or negative log-likelihood"]]
        table(d, 110, 200, [280, 400, 560, 460], [80, 130, 130, 130, 130], rows, size=31, upto=upto)
        if upto >= 5:
            caption_box(d, "kNN, trees and linear models: three different recipes. A neural network will re-use the linear recipe.", 880, 980)
    return p

def p_challenge(step):
    rng = np.random.RandomState(3)
    def p(d, im):
        cols = [("kNN", TEAL), ("Trees", ORANGE), ("Linear", PINK)]
        for i, (nm, c) in enumerate(cols[:step]):
            x0 = 100 + i * 600
            box(d, (x0, 200, x0 + 560, 840), "", fill=CARD, outline=c, width=4)
            d.text((x0 + 24, 214), nm, font=font(44, True), fill=c)
            cx, cy = x0 + 280, 560
            if i == 0:
                for k in range(14):
                    px, py = x0 + 60 + rng.rand() * 440, 320 + rng.rand() * 380
                    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(CYAN if k % 2 else PINK))
                d.polygon([(cx, cy - 22), (cx + 7, cy - 6), (cx + 24, cy - 6), (cx + 11, cy + 4), (cx + 16, cy + 22), (cx, cy + 10), (cx - 16, cy + 22), (cx - 11, cy + 4), (cx - 24, cy - 6), (cx - 7, cy - 6)], fill=ORANGE)
                text_block(d, (x0 + 24, 706), "Slow: every query scans all training data. In many dimensions the neighbours are far away.", 28, INK, maxw=520)
            elif i == 1:
                for k in range(26):
                    px, py = x0 + 60 + rng.rand() * 440, 320 + rng.rand() * 380
                    above = (py - 320) < (px - x0 - 60) * 380 / 440
                    d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=(CYAN if above else PINK))
                d.line([(x0 + 60, 320), (x0 + 500, 700)], fill=INK, width=3)
                pts = [(x0 + 60, 320)]
                for k in range(1, 6):
                    qx = x0 + 60 + 440 * k / 5; qy = 320 + 380 * k / 5
                    pts += [(pts[-1][0], qy), (qx, qy)]
                d.line(pts, fill=ORANGE, width=4)
                text_block(d, (x0 + 24, 706), "Only axis-aligned cuts: a diagonal boundary needs a staircase.", 28, INK, maxw=520)
            else:
                d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=PALE_TE, outline=CYAN, width=3)
                for k in range(20):
                    a = rng.rand() * 6.28; r = rng.rand() * 100
                    d.ellipse([cx + r * math.cos(a) - 8, cy + r * math.sin(a) - 8, cx + r * math.cos(a) + 8, cy + r * math.sin(a) + 8], fill=CYAN)
                    a = rng.rand() * 6.28; r = 145 + rng.rand() * 80
                    d.ellipse([cx + r * math.cos(a) - 8, cy + r * math.sin(a) - 8, cx + r * math.cos(a) + 8, cy + r * math.sin(a) + 8], fill=PINK)
                d.line([(x0 + 40, 520), (x0 + 520, 600)], fill=RED, width=4)
                text_block(d, (x0 + 24, 706), "Only simple decisions: no straight line separates a circle from its surroundings.", 28, INK, maxw=520)
    return p

VR = (160, 190, 960, 850)
VXR, VYR = (-2, 2), (-1.5, 2.5)

def p_vplot(mode, side=None, pts=()):
    def p(d, im):
        x0, y0, x1, y1 = VR
        w, h = x1 - x0, y1 - y0
        X, Y = np.meshgrid(np.arange(w), np.arange(h))
        lon = VXR[0] + X / w * (VXR[1] - VXR[0]); lat = VYR[1] - Y / h * (VYR[1] - VYR[0])
        base = np.zeros((h, w, 3), np.uint8); base[:] = PANEL2
        h1 = np.maximum(-lon - lat, 0); h2 = np.maximum(lon - lat, 0); o = 1 - 10 * (h1 + h2)
        inV = lat >= np.abs(lon)
        if mode in ("region", "line"):
            base[inV] = PALE_TE; base[~inV] = PALE_OR
        elif mode == "h1":
            base[:] = PALE_TE; base[h1 > 0] = PALE_RE
        elif mode == "h2":
            base[:] = PALE_TE; base[h2 > 0] = PALE_GR
        elif mode == "both":
            base[:] = PALE_TE; base[h1 > 0] = PALE_RE; base[h2 > 0] = PALE_GR; base[(h1 > 0) & (h2 > 0)] = PALE_PU
        elif mode == "o":
            base[o > 0] = PALE_TE; base[o <= 0] = PALE_OR
        im.paste(Image.fromarray(base), (x0, y0))
        mp = axes(d, VR, VXR, VYR, xt=(-2, -1, 0, 1, 2), yt=(-1, 0, 1, 2), bg=None)
        center_text(d, (x0 + x1) / 2, y1 + 56, "lon", 26, GREY); d.text((x0 - 70, y0 - 4), "lat", font=font(26), fill=GREY)
        if mode in ("region", "o"):
            center_text(d, mp(0, 2.0)[0], mp(0, 2.0)[1], "blue: lat >= |lon|" if mode == "region" else "o > 0: called blue", 30, CYAN, True)
        if mode in ("region", "line", "h1", "both", "o"):
            dashed(d, mp(-1.5, 1.5), mp(1.5, -1.5), RED, 4)
        if mode in ("region", "line", "h2", "both", "o"):
            dashed(d, mp(-1.5, -1.5), mp(2.0, 2.0), GREEN, 4)
        if mode == "h1":
            arrow(d, mp(-0.2, -0.2), mp(-0.9, -0.9), RED, 5, 18)
        if mode == "h2":
            arrow(d, mp(0.6, -0.2), mp(1.3, -0.9), GREEN, 5, 18)
        if mode == "line":
            dashed(d, mp(-2, 0.35), mp(2, 1.0), ORANGE, 6)
            cx_, cy_ = mp(0, 0.7)
            d.line([(cx_ - 40, cy_ - 40), (cx_ + 40, cy_ + 40)], fill=RED, width=8); d.line([(cx_ - 40, cy_ + 40), (cx_ + 40, cy_ - 40)], fill=RED, width=8)
        for (px, py, lab, col) in pts:
            c = mp(px, py)
            d.ellipse([c[0] - 11, c[1] - 11, c[0] + 11, c[1] + 11], fill=INK, outline=BG, width=2)
            d.text((c[0] + 16, c[1] - 14), lab, font=font(30, True), fill=col)
        if side:
            y = 200
            for t, col, sz in side:
                y = text_block(d, (1030, y), t, sz, col, maxw=800) + 14
    return p

def p_bend(step):
    xr, yr = (-2, 2), (-11, 15)
    def p(d, im):
        rect = (150, 200, 950, 840)
        mp = axes(d, rect, xr, yr, xt=(-2, -1, 0, 1, 2), yt=(-10, -5, 0, 5, 10, 15))
        curve(d, mp, lambda x: 6 * x + 2, xr, yr, CYAN, 5)
        d.text((mp(1.0, 8)[0] + 16, mp(1.0, 8)[1] - 20), "6x + 2", font=font(32, True), fill=CYAN)
        if step >= 1:
            curve(d, mp, lambda x: 3 * max(0, 2 * x + 1) - 1, xr, yr, PINK, 6)
            c = mp(-0.5, -1); d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=PINK)
            d.text((c[0] - 150, c[1] + 20), "bend at x = -0.5", font=font(28, True), fill=PINK)
        yy = 220
        formula(im, (1010, yy), [(r"o=W_2(W_1x+b_1)+b_2", CYAN)], 54, maxw=800); yy += 90
        text_block(d, (1010, yy), "With W1 = 2, b1 = 1, W2 = 3, b2 = -1:  o = 3(2x + 1) - 1 = 6x + 2. At x = 2 that is 14. Always a straight line.", 30, INK, maxw=800)
        if step >= 1:
            yy = 520
            formula(im, (1010, yy), [(r"o=W_2\,\max(0,W_1x+b_1)+b_2", PINK)], 54, maxw=800); yy += 90
            text_block(d, (1010, yy), "Now o = 3 max(0, 2x + 1) - 1. At x = -1: 2x + 1 = -1, the ReLU gives 0, so o = -1 (the line said -4). At x = 2: o = 14.", 30, INK, maxw=800)
    return p

def p_acts(step):
    def p(d, im):
        specs = [("Sigmoid", (-6, 6), (-0.2, 1.2), lambda z: 1 / (1 + math.exp(-z)), r"\sigma(z)=\frac{1}{1+e^{-z}}", "squashes to 0..1", CYAN, (-6, 0, 6), (0, 1)),
                 ("Tanh", (-4, 4), (-1.4, 1.4), math.tanh, r"\tanh(z)=\frac{e^{z}-e^{-z}}{e^{z}+e^{-z}}", "squashes to -1..1", TEAL, (-4, 0, 4), (-1, 0, 1)),
                 ("ReLU", (-3, 3), (-1, 3.2), lambda z: max(z, 0), r"\max(0,z)", "0 for negative, z for positive", PINK, (-3, 0, 3), (0, 1, 2, 3)),
                 ("Leaky ReLU", (-3, 3), (-1, 3.2), lambda z: z if z > 0 else 0.1 * z, r"z\ \mathrm{if}\ z>0,\ \ \alpha z\ \mathrm{else}", "small slope alpha for negatives", ORANGE, (-3, 0, 3), (0, 1, 2, 3))]
        for i, (nm, xr, yr, f, tex, note, col, xt, yt) in enumerate(specs[:step]):
            x0 = 100 + i * 440
            box(d, (x0, 200, x0 + 410, 880), "", fill=CARD, outline=col, width=3)
            d.text((x0 + 20, 212), nm, font=font(36, True), fill=col)
            rect = (x0 + 50, 290, x0 + 370, 580)
            mp = axes(d, rect, xr, yr, xt=xt, yt=yt, size=20)
            curve(d, mp, f, xr, yr, col, 5)
            formula(im, (x0 + 205, 690), [(tex, INK)], 44, anchor="mm", maxw=370)
            text_block(d, (x0 + 20, 780), note, 28, GREY, maxw=370)
    return p

def p_vnet(step):
    def p(d, im):
        xs = [330, 960, 1590]
        inp = [(xs[0], 400), (xs[0], 700)]
        hid = [(xs[1], 400), (xs[1], 700)]
        out = (xs[2], 550)
        def lab(a, b, t, col, tt=0.35, dy=0):
            x, y = a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt + dy
            w = d.textlength(t, font=font(30, True)) + 20
            d.rounded_rectangle([x - w / 2, y - 21, x + w / 2, y + 21], radius=10, fill=BG, outline=col, width=2)
            center_text(d, x, y, t, 30, col, True)
        edges = []
        if step >= 1: edges += [(inp[0], hid[0], "-1", RED, 0.3), (inp[1], hid[0], "-1", RED, 0.7)]
        if step >= 2: edges += [(inp[0], hid[1], "+1", GREEN, 0.7), (inp[1], hid[1], "-1", GREEN, 0.3)]
        if step >= 3: edges += [(hid[0], out, "-10", RED, 0.5), (hid[1], out, "-10", GREEN, 0.5)]
        for a, b, t, col, tt in edges:
            d.line([a, b], fill=col, width=4)
        for a, b, t, col, tt in edges:
            lab(a, b, t, col, tt)
        for c, nm in zip(inp, ["lon", "lat"]):
            circle(d, c, 52, fill=PALE_PK, outline=PINK, width=4); center_text(d, c[0], c[1], nm, 34, INK, True)
        for k, (c, nm) in enumerate(zip(hid, ["h1", "h2"])):
            on = step >= k + 1
            circle(d, c, 52, fill=(PALE_TE if on else CARD), outline=(CYAN if on else DIM), width=4); center_text(d, c[0], c[1], nm, 34, INK if on else DIM, True)
            if on: center_text(d, c[0], c[1] - 80, "ReLU", 28, CYAN, True)
        circle(d, out, 52, fill=(PALE_GR if step >= 3 else CARD), outline=(GREEN if step >= 3 else DIM), width=4); center_text(d, out[0], out[1], "o", 34, INK, True)
        if step >= 3:
            box(d, (out[0] - 90, 330, out[0] + 90, 400), "bias +1", fill=CARD, outline=ORANGE, size=30, color=ORANGE, bold=True)
            d.line([(out[0], 400), (out[0], out[1] - 52)], fill=ORANGE, width=3)
            center_text(d, 960, 880, "o = 1 - 10 h1 - 10 h2      (identity activation on the output)", 34, INK, True)
        if step >= 1:
            formula(im, (960, 235), [(r"h_1=\max(-\mathrm{lon}-\mathrm{lat},\,0)", RED)] if step == 1 else [(r"h_1=\max(-\mathrm{lon}-\mathrm{lat},0)\quad h_2=\max(\mathrm{lon}-\mathrm{lat},0)", INK)], 40, anchor="mt", maxw=1500)
    return p

def p_net41(step):
    def p(d, im):
        cen = net(d, [3, 4, 4, 1], 330, 1590, 420, gap=125, r=30)
        names = ["input layer", "hidden layer 1", "hidden layer 2", "output layer"]
        sizes = ["3 numbers", "4 neurons", "4 neurons", "1 number"]
        for l in range(4):
            x = cen[l][0][0]
            center_text(d, x, 700, names[l], 28, GREY, True); center_text(d, x, 732, sizes[l], 26, GREY)
        if step >= 1:
            for l, (t, col) in enumerate([("W1: 4 x 3  (12)  b1: 4", CYAN), ("W2: 4 x 4  (16)  b2: 4", TEAL), ("W3: 1 x 4  (4)  b3: 1", GREEN)]):
                mx = (cen[l][0][0] + cen[l + 1][0][0]) / 2
                box(d, (mx - 210, 780, mx + 210, 850), t, fill=CARD, outline=col, size=30, color=col, bold=True)
        if step >= 2:
            center_text(d, 960, 940, "12 + 4 + 16 + 4 + 4 + 1 = 41 parameters", 40, ORANGE, True)
    return p

def p_hat(step):
    xr, yr = (-0.5, 1.5), (-0.5, 1.5)
    f = lambda x: max(0, 2 * max(x, 0) - 4 * max(x - 0.5, 0))
    def p(d, im):
        mp = axes(d, (150, 200, 950, 840), xr, yr, xt=(-0.5, 0, 0.5, 1, 1.5), yt=(0, 0.5, 1, 1.5))
        curve(d, mp, f, xr, yr, CYAN, 6)
        for x in (0, 0.5, 1):
            c = mp(x, f(x)); d.ellipse([c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10], fill=PINK)
        if step >= 1:
            dashed(d, mp(0, 0), mp(1, 0), ORANGE, 5)
            c = mp(0.5, 0.0); d.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=ORANGE)
            center_text(d, mp(0.5, -0.17)[0], mp(0.5, -0.17)[1], "chord midpoint: 0", 26, ORANGE, True)
            center_text(d, mp(0.5, 1.12)[0] + 130, mp(0.5, 1.12)[1], "f(0.5) = 1 is ABOVE the chord", 28, PINK, True)
        y = 230
        for t, col, sz in [("The tiny network from the recitation:", GREY, 30), ("f(x) = ReLU( 2 ReLU(x) - 4 ReLU(x - 0.5) )", CYAN, 36), ("f(0) = 0,   f(0.5) = 1,   f(1) = 0", INK, 36)] + ([("The chord from (0, 0) to (1, 0) has height 0 at x = 0.5, but the curve is at 1. A convex function must stay BELOW its chords, so f is not convex.", ORANGE, 34)] if step >= 1 else []):
            y = text_block(d, (1010, y), t, sz, col, maxw=820) + 18
    return p

def p_landscape(step):
    g = lambda x: 0.25 * x ** 4 - x ** 2 + 0.3 * x
    dg = lambda x: x ** 3 - 2 * x + 0.3
    xr, yr = (-2.2, 2.2), (-1.4, 1.8)
    def path(x, n=40, a=0.12):
        out = [x]
        for _ in range(n):
            x = x - a * dg(x); out.append(x)
        return out
    def p(d, im):
        mp = axes(d, (150, 200, 1150, 840), xr, yr)
        curve(d, mp, g, xr, yr, CYAN, 6)
        if step >= 1:
            for x0, col in ((0.6, PINK), (-0.4, GREEN)):
                pa = path(x0)
                for a, b in zip(pa[:-1], pa[1:]):
                    d.line([mp(a, g(a)), mp(b, g(b))], fill=col, width=3)
                for a in pa[::4]:
                    c = mp(a, g(a)); d.ellipse([c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7], fill=col)
                c = mp(pa[0], g(pa[0])); center_text(d, c[0], c[1] - 30, "start", 26, col, True)
        if step >= 2:
            l = path(-0.4)[-1]; r = path(0.6)[-1]
            c = mp(r, g(r)); center_text(d, c[0], c[1] + 40, "local minimum", 28, PINK, True)
            c = mp(l, g(l)); center_text(d, c[0], c[1] + 40, "deeper minimum", 28, GREEN, True)
        y = 220
        for t, col in [("Same loss curve, same learning rate.", INK), ("Start on the right of the small bump: gradient descent slides into the shallow valley and stays.", PINK), ("Start on the left: it finds the deeper valley.", GREEN), ("A neural network's loss has many such valleys, in millions of dimensions.", GREY)][:1 + step + (1 if step >= 1 else 0)]:
            y = text_block(d, (1190, y), t, 32, col, maxw=660) + 16
    return p


# ======================================================================
# diagrams for part b
# ======================================================================
def p_chain3(step):
    """chain rule on o = z^2, z = x^3 at x = 2"""
    def p(d, im):
        xs = [420, 960, 1500]; y = 430
        names = ["x", "z", "o"]
        for i, x in enumerate(xs):
            circle(d, (x, y), 60, fill=CARD, outline=EDGE, width=3); center_text(d, x, y, names[i], 40, INK, True)
        arrow(d, (xs[0] + 62, y), (xs[1] - 62, y), CYAN, 5, 20); arrow(d, (xs[1] + 62, y), (xs[2] - 62, y), CYAN, 5, 20)
        center_text(d, (xs[0] + xs[1]) / 2, y + 44, "z = x^3", 32, GREY, True); center_text(d, (xs[1] + xs[2]) / 2, y + 44, "o = z^2", 32, GREY, True)
        if step >= 1:
            for x, v in zip(xs, ["2", "8", "64"]): center_text(d, x, y - 100, v, 44, FWD, True)
        if step >= 2:
            card(d, (xs[0] + 90, 560, xs[1] - 90, 660), None, fill=PALE_OR, outline=ORANGE)
            center_text(d, (xs[0] + xs[1]) / 2, 610, "dz/dx = 3x^2 = 12", 34, ORANGE, True)
            card(d, (xs[1] + 90, 560, xs[2] - 90, 660), None, fill=PALE_OR, outline=ORANGE)
            center_text(d, (xs[1] + xs[2]) / 2, 610, "do/dz = 2z = 16", 34, ORANGE, True)
        if step >= 3:
            box(d, (560, 760, 1360, 860), "do/dx = 16 x 12 = 192", fill=PALE_PU, outline=PURPLE, size=44, color=BWD, bold=True)
            caption_box(d, "Check: o = x^6, so do/dx = 6 x^5 = 6 x 32 = 192. The slope of the whole chain = the product of the slopes of its links.", 880, 980, 32)
    return p

BOXCOL = {4: CYAN, 3: TEAL, 2: ORANGE}

def p_complexity(step):
    """L = 4: one chain per weight, the layer boxes are recomputed again and again"""
    def p(d, im):
        rows = [(4, ["err", "x3"]), (3, ["err", "L4", "x2"]), (2, ["err", "L4", "L3", "x1"]), (1, ["err", "L4", "L3", "L2", "x0"])]
        bw_, bh, gap = 170, 62, 16
        for ri, (k, boxes) in enumerate(rows):
            if ri >= min(step, 4): break
            y = 220 + ri * 120
            d.text((90, y + 12), f"dL/dw{k} =", font=font(36, True), fill=INK)
            x = 360
            for b in boxes:
                if b == "err": fill, out, txt, col = PALE_PU, PURPLE, "(o - y)", PURPLE
                elif b.startswith("x"): fill, out, txt, col = PALE_PK, PINK, b[0] + "_" + b[1:] if False else b, PINK
                else: fill, out, txt, col = CARD, BOXCOL[int(b[1])], "layer " + b[1], BOXCOL[int(b[1])]
                red = step >= 5 and b == "L4" and k != 4
                d.rounded_rectangle([x, y, x + bw_, y + bh], radius=14, fill=fill, outline=(RED if red else out), width=(6 if red else 3))
                center_text(d, x + bw_ / 2, y + bh / 2, txt, 30, col, True)
                x += bw_ + gap
        if step >= 4:
            center_text(d, 1500, 330, "layer k box = w_k * I(z_(k-1) > 0)", 28, GREY)
        if step >= 5:
            center_text(d, 1500, 440, "The red framed box (layer 4) is computed 3 times.", 30, RED, True)
        if step >= 6:
            box(d, (360, 730, 1560, 810), "number of boxes:  0 + 1 + 2 + 3 = 6  =  L(L-1)/2   ->   O(L^2)", fill=PALE_OR, outline=ORANGE, size=36, color=ORANGE, bold=True)
            box(d, (360, 830, 1560, 910), "L = 100 layers:  100 x 99 / 2 = 4,950 boxes.   The idea: REUSE the products.", fill=CARD, outline=EDGE, size=34, color=INK, bold=False)
    return p

def p_flow(step):
    """forward values stored, error signal passed back, one sweep"""
    def p(d, im):
        n = 5
        xs = [250 + i * 355 for i in range(n)]; y = 480
        for i, x in enumerate(xs):
            circle(d, (x, y), 52, fill=CARD, outline=EDGE, width=3)
            center_text(d, x, y, ["x0", "z1", "z2", "z3", "L"][i], 32, INK, True)
        for i in range(n - 1):
            arrow(d, (xs[i] + 56, y - 18), (xs[i + 1] - 56, y - 18), CYAN, 5, 18)
        if step >= 1:
            center_text(d, 960, 350, "FORWARD pass: compute and STORE every z_j and x_j", 36, FWD, True)
        if step >= 2:
            for i in range(n - 1):
                arrow(d, (xs[i + 1] - 56, y + 28), (xs[i] + 56, y + 28), RED, 5, 18)
            center_text(d, 960, 610, "BACKWARD pass: pass the error signal  delta  back, one layer at a time", 36, RED, True)
        if step >= 3:
            box(d, (300, 720, 1620, 810), "each step reuses the previous delta:   cost O(L) for all the gradients", fill=PALE_OR, outline=ORANGE, size=38, color=ORANGE, bold=True)
    return p


# ======================================================================
# SCENES
# ======================================================================
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      'Welcome to Introduction to Machine Learning. This is lecture six, video fourteen a: neural networks and '
      'backpropagation. A neural network is just linear models with a bend between them, trained by the same gradient descent '
      'you already know. First we build the network, then we learn backpropagation, the algorithm that computes its '
      "gradients. Video fourteen b applies it to a matrix example, the lecturer's exam question, and PyTorch.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "Our linear models draw one straight boundary. What if the truth is a V shape, or a circle?",
        "Idea: stack linear models, but put a small bend, a non-linearity, between them.",
        "The result is a neural network: the model behind modern deep learning.",
        "  Today: what it is, why the bend matters, how big it is, and how it is trained."]),
      'Here is the question for today. A linear model draws one straight boundary: in the patient example, one threshold on '
      'the temperature. But what if the real world has a V-shaped region, or a circle? The idea: stack linear models with a '
      'small bend between them. That is a neural network, the engine of modern deep learning.'),
    S(custom("Where we are", where_painter(3, [("Week 5", "Linear models: logistic regression, softmax, SGD, and SVM.", CYAN), ("Video 13", "Metrics: confusion matrix, ROC and AUC, to measure how good a classifier is.", TEAL), ("This video", "Beyond linear: neural networks, and backpropagation to compute their gradients. Video 14b: practice.", ORANGE)])),
      'Where are we? With this lecture we step from the linear stage of the roadmap into the deep stage. Last week we '
      'finished linear models: logistic regression, softmax and the SVM. Last video we learned to measure a classifier with '
      'the confusion matrix and the ROC curve.'),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/2): the linear model", [
        "Score of one class: z = w . x + b. For k classes, one score per class: the vector z = W x.",
        "Softmax turns scores into probabilities that add up to one.",
        "Loss on one example: minus the log of the probability of the TRUE class.",
        "Training: gradient descent on the weights."]),
      'First, the linear model from last week. It computes a score: z equals w dot x plus b. With k classes we keep one score '
      'per class, so the scores form a vector z equal to a matrix W times x, one row of W per class. Softmax turns the scores '
      'into probabilities that add up to one, and the loss is minus the log of the probability of the true class. We '
      'will reuse all of this.',
      ),
]
SCENES += derivation_steps("Recap: scores, softmax, loss (three classes)", [
    (r"\mathbf{z}=W\mathbf{x}=(2,\,1,\,0)", "three scores, one per class",
     "Suppose a linear model gives three scores, two, one and zero, for classes one, two and three."),
    (r"p_i=\frac{e^{z_i}}{\sum_{j=1}^{3}e^{z_j}}\ \Rightarrow\ \mathbf{p}\approx(0.665,\,0.245,\,0.090)", "e^2 = 7.39, e^1 = 2.72, e^0 = 1; their sum is 11.1",
     "Softmax raises e to each score. That gives seven point three nine, two point seven two, and one. They add up to about eleven point one. Dividing each by the sum gives the probabilities: sixty-six percent, twenty-four percent, nine percent."),
    (r"\ell=-\log p_{\mathrm{true}}=-\log 0.665\approx 0.41", "if the true class is class 1; if it were class 3 the loss would be 2.41",
     "If the true class is class one, the loss is minus the log of zero point six six five, which is about zero point four one. If the true class were class three, the loss would be minus the log of zero point zero nine, about two point four one. A confident wrong answer is expensive."),
], legend=[(r"\mathbf{z}", "vector of scores"), (r"W", "weight matrix, one row per class"), (r"p_i", "probability of class i"), (r"\ell", "loss on this example")], size=58)
SCENES += [
    S(bullets("What you need first (2/2): gradient descent", [
        "Parameters theta; loss L(theta) measures the error on the training data.",
        "Update rule:  theta  <-  theta - alpha * gradient of L.   alpha is the learning rate.",
        "Positive gradient: increasing this parameter increases the loss, so we decrease it.",
        "SGD: the gradient is estimated on one example or a small batch, not all the data.",
        "Regression loss for one example:  L = 1/2 (o - y)^2.  Example: o = 5, y = 3 gives L = 2."]),
      'Second, gradient descent. We keep parameters, theta, and a loss that measures the training error. The update: theta '
      'becomes theta minus alpha times the gradient of the loss. Alpha is the learning rate, the step size. If a gradient is '
      'positive, raising that parameter raises the loss, so we lower it. SGD estimates the gradient on one example or a small '
      'batch. For regression, the loss on one example is one half of the squared gap between output o and target y: with '
      'output five and target three, one half times four, which is two.'),
]

# ---------------- Chapter 3: Why linear is not enough ----------------
SCENES += [
    sc("What model types did we learn so far?", p_models_table(3),
       "Let's take stock of the three families so far: k-nearest neighbors, trees, and linear models. Parameters: kNN has "
       "none, the data is the model. A tree's parameters are its structure: per node, the feature and the threshold. A linear "
       'model has weights and a bias. Hyper-parameters, the choices made before training: K and the distance for kNN; maximum '
       'depth or number of nodes for trees; the strength of the L2 penalty, and ridge or logistic, for linear models.', chapter="Why linear is not enough"),
    sc("What model types did we learn so far?", p_models_table(5),
       'Optimization: kNN needs none. Trees are built greedily, one split at a time, because trying every tree is impossible. '
       'Linear models use SGD, or a closed form as in ridge regression. The loss: kNN has none; trees use accuracy or entropy, '
       'the average surprise; linear models use the squared error or the negative log-likelihood. Now the important question: '
       'each family has a weakness. Which dataset challenges each?'),
    sc("Limitations of our model classes", p_challenge(1),
       'Start with k-nearest neighbors. It is slow: for every new query we scan the whole training set. And in high dimension '
       'points are spread so thinly that even the nearest neighbor is far away, so you need very many examples.'),
    sc("Limitations of our model classes", p_challenge(2),
       "Trees ask one question about one feature at a time, so their boundaries are axis-aligned, parallel to the axes. A diagonal boundary needs a whole staircase of cuts. And in high dimension, trees struggle too."),
    sc("Limitations of our model classes", p_challenge(3),
       "And linear models can only make very simple decisions. A single hyperplane cannot separate a circle of positive points from the negatives around it. That is the weakness we attack in this video."),
    sc("Linear models: a V-shaped region", p_vplot("region", side=[("Slide 20: multiclass linear model", PURPLE, 34), ("logits  z = W x", INK, 36), ("softmax  p(i | z) = e^(z_i) / sum_j e^(z_j)", INK, 36), ("Question: can ONE line separate the blue region from the yellow region?", CYAN, 36)]),
       "Here is the lecture's example. Each point on this map has a longitude and a latitude. The blue region is a V: every "
       'point whose latitude is at least the absolute value of the longitude. The rest is yellow. On the right is the linear '
       'model in its final form: logits z equal to W times x, with softmax on top. Can a single line separate blue from '
       'yellow?'),
    sc("Linear models: a V-shaped region", p_vplot("line", side=[("No!", RED, 56), ("One line cuts the plane into two halves.", INK, 36), ("Blue is the INTERSECTION of two half-planes: above the red line AND above the green line.", INK, 36), ("One hyperplane cannot do an AND. We need a new ingredient.", ORANGE, 36)]),
       'No. A single line cuts the plane into two halves, and whichever line you try, some blue points end up on the wrong '
       'side. The blue region is the intersection of two half-planes: above the red line and above the green line. One '
       'hyperplane cannot express an AND of two conditions. We need a new ingredient. Notice also that a real border, like the '
       "one on the lecture's map, is not a straight line either."),
    Scene(slide_image(R7, 5, "4 noisy classes: trees? linear? logistic? kNN? (see the narration)", "Recitation 7: a dataset that challenges everything we know"),
          'The recitation shows the same difficulty with a four-class dataset: four noisy triangles meeting at the center. Trees '
          'could work, but the boundaries are not axis-aligned. A linear model is clearly wrong: multi-class logistic regression '
          'will underfit, meaning it is too simple. kNN could work well, but remember higher dimensions. We want a model that is '
          'flexible and still efficient.'),
]

# ---------------- Chapter 4: Non-linearity ----------------
SCENES += [
    sc("Expressivity: stacking linear models", p_bend(0),
       "Let's try the naive idea first. Expressivity is the variety of hypotheses a class contains: the more functions it can "
       'represent, the more expressive it is. The naive idea: put a linear model on the output of a linear model. Think of two '
       'machines in a row. The first doubles a number and adds one. The second triples it and subtracts one. Together: '
       'multiply by six and add two. Still a straight line.', chapter="Non-linearity"),
]
SCENES += derivation_steps("Stacked linear layers are still linear", [
    (r"\mathbf{o}=W_2(W_1\mathbf{x}+\mathbf{b}_1)+\mathbf{b}_2", "layer 1 makes x1 = W1 x + b1; layer 2 makes o = W2 x1 + b2",
     "In symbols. The first layer computes x one equal to W one times x plus b one. The second layer computes the output o equal to W two times x one plus b two. Put the first into the second, and we get this line."),
    (r"\mathbf{o}=W_2W_1\mathbf{x}+(W_2\mathbf{b}_1+\mathbf{b}_2)", "multiply W2 into both terms inside the bracket",
     "Multiply W two into both terms inside the brackets. We get W two times W one, times x, plus W two times b one, plus b two."),
    (r"\mathbf{o}=W'\mathbf{x}+\mathbf{b}'\quad W'=W_2W_1,\ \mathbf{b}'=W_2\mathbf{b}_1+\mathbf{b}_2", "this is ONE linear layer",
     'The product of two matrices is one matrix, W prime, and the rest is one bias, b prime. So the whole thing is a single '
     'linear model: we added parameters but no new hypotheses. Check with numbers: W one equals two, b one equals one, W two '
     'equals three, b two equals minus one gives three times two x plus one, minus one, which is six x plus two. At x equal '
     'two, that is fourteen either way.'),
], legend=[(r"W_1,\mathbf{b}_1", "first layer"), (r"W_2,\mathbf{b}_2", "second layer"), (r"W'", "one combined matrix"), (r"\mathbf{b}'", "one combined bias")], size=60)
SCENES += [
    sc("A better idea: put a non-linearity between them", p_bend(0),
       "The fix is to insert a non-linear function, which we call s, between the two linear maps. It has no parameters, and it acts on each entry of the vector separately."),
]
SCENES += derivation_steps("A linear layer, a bend, a linear layer", [
    (r"\mathbf{z}_1=W_1\mathbf{x}+\mathbf{b}_1", "first linear map",
     "First, a linear map, giving the vector z one."),
    (r"\mathbf{x}_1=s(\mathbf{z}_1)", "the non-linearity s, applied to every entry separately",
     "Then the bend: x one equals s of z one, applied to each entry separately. For example, s could be the sigmoid, or the ReLU that we meet in a moment."),
    (r"\mathbf{o}=W_2\mathbf{x}_1+\mathbf{b}_2", "second linear map on the bent values",
     "And a second linear map on the bent values gives the output. Now we cannot merge the two layers, because s sits in the way."),
], legend=[(r"\mathbf{z}_1", "pre-activation (before the bend)"), (r"s", "non-linearity, no parameters"), (r"\mathbf{x}_1", "post-activation"), (r"\mathbf{o}", "output")], size=64)
SCENES += [
    sc("ReLU bends the line", p_bend(1),
       'Watch what one ReLU does to the same numbers. The ReLU, short for rectified linear unit, is max of x and zero: '
       'negative values become zero, positive values stay. The output is now three times the max of zero and two x plus one, '
       'minus one. It is flat at minus one until x is minus a half, then climbs with slope six. At x equal to minus one, the '
       'line said minus four; now we get minus one. A bend appeared, so the model is no longer linear.'),
    sc("Activation functions", p_acts(2),
       "Several non-linearities are in use. The sigmoid, one over one plus e to the minus z, squashes any number into zero to one; we met it in logistic regression. "
       "The tanh, hyperbolic tangent, is similar but squashes into minus one to one."),
    sc("Activation functions", p_acts(4),
       'The ReLU, max of zero and z, is the most popular. The leaky ReLU keeps a small slope, alpha, for negative inputs '
       'instead of exactly zero. All of them act on each entry separately and have no trainable parameters. The softmax from '
       'last week is also an activation, but it is used on the last layer to make probabilities, not between hidden layers.'),
    Scene(bullets("Why ReLU?", [
        "Non-linear: but only barely, just a bend at zero.",
        "Efficient: no exponential, only a comparison with zero.",
        "Simple gradient: for z > 0 the gradient passes through unchanged; for z <= 0 it is zero.",
        "Sparse: many units output exactly zero, so many neurons are 'off' for a given input."]),
          'Why is ReLU so popular? It is non-linear, but only just: a single bend at zero. It is cheap to compute, a comparison '
          'with zero. Its gradient is simple: for positive inputs the gradient passes through unchanged, and for negative inputs '
          'it is zero. And it is sparse: for any input many neurons output exactly zero.'),
]
SCENES += pause_question(
    "In o = W2 s(W1 x + b1) + b2, what happens if we remove the non-linearity s?",
    ["Nothing: the network is just as powerful", "It collapses into a single linear layer W'x + b'", "It becomes non-linear", "It cannot be trained"], 1,
    "Without s, W2(W1 x + b1) + b2 = (W2 W1) x + (W2 b1 + b2): one linear layer. The non-linearity must sit BETWEEN linear layers.",
    "Pause and think. In the network o equals W two times s of W one x plus b one, plus b two, what happens if we remove the non-linearity s? Nothing, it collapses to one linear layer, it becomes non-linear, or it cannot be trained?",
    'The answer is B. Without s, the two matrices multiply into one, and the network is a single linear layer. A question '
    'from the lecture: putting the ReLU before both layers does not help either, since the two linear layers are still '
    'glued together. What adds power is a non-linearity between every two linear layers.')

# ---- worked example: two ReLUs make a V ----
SCENES += [
    sc("Worked example: two ReLUs make a V", p_vplot("region", pts=[(0, 1, "(0, 1)", INK), (1, 0, "(1, 0)", INK), (0, -1, "(0, -1)", INK)],
                                                  side=[("Goal: a network that outputs a positive number inside the blue V and a negative number outside.", INK, 36), ("Idea: ONE ReLU unit for EACH line of the V.", CYAN, 38), ("Test points from the slide:  (0, 1) inside,  (1, 0) outside,  (0, -1) outside.", GREY, 32)]),
       "Now the lecture's worked example: a network that detects the V. The idea: one ReLU unit for each line of the V. The "
       'blue region is where latitude is at least the absolute value of longitude. We test three points: zero comma one, '
       'inside the V; one comma zero, outside; and zero comma minus one, far outside.'),
    sc("Worked example: two ReLUs make a V", p_vplot("h1", pts=[(0, 1, "(0,1): h1 = 0", INK), (0, -1, "(0,-1): h1 = 1", INK)],
                                                  side=[("h1 = max( -lon - lat , 0 )", RED, 42), ("It is ZERO above the red line  lat = -lon.", INK, 34), ("It GROWS as we go below the line.", INK, 34), ("(0, 1): -0 - 1 = -1, so h1 = 0.", GREY, 32), ("(0, -1): 0 + 1 = 1, so h1 = 1.", GREY, 32)]),
       "The first hidden unit is h one, equal to max of minus longitude minus latitude, and zero. It is exactly zero above the red line, where latitude equals minus longitude, and it grows as we move below that line, in the direction of the arrow. "
       "At the point zero comma one, we get minus one, so h one is zero. At zero comma minus one we get plus one, so h one is one."),
    sc("Worked example: two ReLUs make a V", p_vplot("h2", pts=[(0, 1, "(0,1): h2 = 0", INK), (1, 0, "(1,0): h2 = 1", INK)],
                                                  side=[("h2 = max( lon - lat , 0 )", GREEN, 42), ("It is ZERO above the green line  lat = lon.", INK, 34), ("It GROWS as we go below that line.", INK, 34), ("(0, 1): 0 - 1 = -1, so h2 = 0.", GREY, 32), ("(1, 0): 1 - 0 = 1, so h2 = 1.", GREY, 32)]),
       "The second hidden unit is h two, equal to max of longitude minus latitude, and zero. It is zero above the green line, where latitude equals longitude, and it grows below it. "
       "At zero comma one it is zero. At one comma zero it is one. Inside the V, both units are zero. Outside, at least one of them is positive."),
    Scene(custom("The network that builds the V", p_vnet(3)),
          'Now the output unit: o equals one minus ten times h one minus ten times h two. In picture form: two inputs, two hidden '
          'ReLU units, one output with a bias of one. Inside the V, both hidden units are zero, so o equals one. Just outside, '
          'one of them becomes positive and o drops fast, because of the weight minus ten.'),
    sc("Worked example: two ReLUs make a V", p_vplot("both", pts=[(0, 1, "o = 1", INK), (1, 0, "o = -9", INK), (0, -1, "o = -19", INK)],
                                                  side=[("o = 1 - 10 ( h1 + h2 )", INK, 42), ("(0, 1):   1 - 10 (0 + 0) = 1", GREEN, 34), ("(1, 0):   1 - 10 (0 + 1) = -9", PINK, 34), ("(0, -1):  1 - 10 (1 + 1) = -19", PINK, 34), ("Read the sign of o: positive = blue, negative = yellow.", CYAN, 34)]),
       'Compute the three test points. At zero comma one: one minus ten times zero plus zero, equals one: positive, so blue. '
       'At one comma zero: one minus ten times zero plus one, equals minus nine: negative, so yellow. At zero comma minus one: '
       'one minus ten times one plus one, equals minus nineteen, very negative. The sign of the output classifies the points. '
       'Two hidden neurons solved a problem that no linear model can.'),
    sc("Where do the constants 1 and 10 come from?", p_vplot("o", side=[("The shading now shows the sign of o.", INK, 34), ("The bias 1: the score of every point inside the V. Any positive number would do.", CYAN, 34), ("The weight -10: how fast the score falls outside. With -1, o stays positive until h1 + h2 > 1, so many outside points would be called blue.", ORANGE, 34), ("The sign boundary is o = 0, at h1 + h2 = 0.1: a thin band outside the V is still called blue. A bigger weight sharpens the edge.", GREY, 32)]),
       'Where do the constants come from? The bias, one, is the score of every point inside the V; any positive number would '
       'work. The weight, minus ten, sets how fast the score falls outside. With only minus one, the output stays positive '
       'until h one plus h two exceeds one, and many outside points would be called blue. The larger the weight, the closer '
       'the boundary is to the V. Even with minus ten, o is positive while h one plus h two is below zero point one, so the V '
       'is only approximate, as the thin band shows.'),
]
SCENES += [
    Scene(bullets("Non-linearity: summary", [
        "Stacked linear layers collapse into one linear layer.",
        "A non-linearity s (sigmoid, tanh, ReLU) between linear layers breaks the collapse.",
        "Each ReLU unit makes one bend; units together can build shapes like the V.",
        "More layers and more units mean more expressive hypotheses."]),
          'Summary of this chapter. Stacked linear layers collapse into one and add no power. A non-linearity between them breaks '
          'the collapse. Each ReLU unit makes one bend, and several together can build shapes like the V. More layers and units '
          "mean more expressive hypotheses. Now let's name the whole construction.")
]

# ---------------- Chapter 5: Fully connected networks ----------------
SCENES += [
    sc("A neural network: stacking more layers", p_net41(0),
       'Picture an assembly line. At each station, workers first mix the incoming ingredients, a linear layer, then shape the '
       'product with a press, the bend. That is a neural network. This picture shows one: three inputs on the left, two hidden '
       'layers of four neurons each, and one output. Every neuron connects to every neuron in the next layer, so the network '
       'is called fully connected.',
       chapter="Fully connected networks"),
]
SCENES += derivation_steps("The hypothesis class: neural networks", [
    (r"f_\theta(x)=W_1x+b_1", "no hidden layer: a plain linear model",
     "Here is the hierarchy of hypothesis classes. With no hidden layer, the function f theta of x is W one x plus b one, our old linear model."),
    (r"f_\theta(x)=W_2\,\max(W_1x+b_1,\,0)+b_2", "one hidden layer",
     "With one hidden layer, we apply the ReLU after the first linear layer, and then a second linear layer. That is exactly the V network we just built."),
    (r"f_\theta(x)=W_3\max(W_2\max(W_1x+b_1,0)+b_2,\,0)+b_3", "two hidden layers; parameters theta = [W1, W2, W3, b1, b2, b3]",
     "With two hidden layers, we repeat. All the weight matrices and bias vectors together are the parameters theta. The ReLUs themselves have no parameters. Learning means choosing good values for theta."),
], legend=[(r"W_k", "weight matrix of layer k"), (r"b_k", "bias vector of layer k"), (r"\theta", "all weights and biases together"), (r"\max(\cdot,0)", "ReLU, applied entrywise")], size=54)
SCENES += [
    sc("Shapes and parameter count", p_net41(1),
       'Count the parameters of the picture. W one maps three numbers to four neurons: four rows and three columns, twelve '
       'numbers, plus a bias of four. W two maps four neurons to four: sixteen numbers plus four biases. W three maps four '
       'neurons to one output: four numbers plus one bias. The rule: columns are the neurons coming in, rows are the neurons '
       'going out.'),
    sc("Shapes and parameter count", p_net41(2),
       'Add them up: twelve plus four, plus sixteen plus four, plus four plus one, gives forty-one parameters, for a tiny '
       'network. The output size of one layer must match the input size of the next, otherwise the matrices cannot be '
       'multiplied.'),
    Scene(bullets("General fully connected network with L layers", [
        "z1 = W1 x + b1,   x1 = s(z1)",
        "z2 = W2 x1 + b2,   x2 = s(z2)",
        "...",
        "o = WL x(L-1) + bL     (NO activation after the last layer)",
        "Hidden layers: all but the last linear layer. So #hidden layers = L - 1.",
        "The last linear layer is the OUTPUT layer."]),
          'The general network repeats a pair of steps L times: compute z, the linear part, then x, the bent part. The last layer '
          'has no activation: the output is just a linear map of the previous values. The last linear layer is the output layer '
          'and the ones before it are hidden layers, so the number of hidden layers is one less than the number of linear layers. '
          'Hidden means we never observe their values: they are internal.'),
    Scene(custom("The same network in PyTorch", lambda d, im: (
        code_block(d, 160, 200, ["model = nn.Sequential(", "    nn.Linear(784, 100), nn.ReLU(),", "    nn.Linear(100, 50),  nn.ReLU(),", "    nn.Linear(50, 10))"], size=38, w=1600, hl={}, comments={1: ("layer 1: 784*100 + 100 = 78,500", CYAN), 2: ("layer 2: 100*50 + 50 = 5,050", CYAN), 3: ("layer 3: 50*10 + 10 = 510", CYAN)}, ccol=820),
        text_block(d, (160, 560), "784 = a 28 x 28 image flattened to a vector.   10 = the number of classes (for example the digits of MNIST).", 36, INK, maxw=1600),
        text_block(d, (160, 680), "Total: 78,500 + 5,050 + 510 = 84,060 parameters.", 44, ORANGE, maxw=1600, bold=True),
        caption_box(d, "Each Linear holds a weight matrix and a bias vector; the output of one must match the input of the next.", 860, 960))),
          "In PyTorch, this whole construction is a few lines. nn dot Sequential chains layers. Linear of seven hundred eighty-four to one hundred takes a flattened twenty-eight by twenty-eight image and produces one hundred neurons. Then a ReLU, then Linear from one hundred to fifty, another ReLU, and a last Linear from fifty to ten, one output per class. "
          "Parameters: seven hundred eighty-four times one hundred plus one hundred is seventy-eight thousand five hundred; then five thousand and fifty; then five hundred and ten. In total, eighty-four thousand and sixty."),
    Scene(bullets("One layer, one neuron: the recitation's view", [
        "Each neuron of layer l is connected to ALL neurons of layer l-1.",
        "Its value:  x_i(l) = s( W_i . x(l-1) + b_i ):  a weighted sum of the previous layer, plus a bias, then the activation.",
        "MLP (multi-layered perceptron) = a feed-forward network made only of fully connected layers with activations.",
        "Output: regression = one number;  classification = a vector of k scores, turned into probabilities by softmax."]),
          'The recitation looks at the same thing neuron by neuron. Each neuron in layer l is connected to all neurons of layer l '
          'minus one: its value is the activation applied to a weighted sum of the previous layer, plus a bias. A network of only '
          'such fully connected layers is a multi-layered perceptron, or MLP. For regression the output is one number; for '
          'classification a vector of k scores, turned into probabilities by softmax, like k-class logistic regression.'),
    sc("Models from last week are the special cases", lambda d, im: (
        table(d, 100, 210, [260, 460, 520, 480], [80, 110, 150, 190],
              [["", "Linear regression", "Binary logistic regression", "k-class logistic regression"],
               ["Parameters", "w in R^(d+1)", "w in R^(d+1)", "W in R^(k x (d+1))"],
               ["Prediction", "w^T x", "sigmoid(w^T x)", "Softmax(W x)"],
               ["Loss for x_i", "(w^T x_i - y_i)^2", "-log sigmoid(w^T x_i) if y = 1\n-log(1 - sigmoid(w^T x_i)) if y = 0", "-log Softmax(W x_i)_c\n(c = the correct class)"]], size=30),
        caption_box(d, "A neural network = these models combined with activations: its LAST layer is exactly one of these.", 820, 920)),
       "Recitation seven reminds us of last week's three models: linear regression, binary logistic regression, and k-class "
       'logistic regression, each with its prediction and loss. A neural network combines such models and activations: its '
       'last layer is exactly one of them, and the hidden layers prepare better features for it.'),
    Scene(bullets("Architecture hyper-parameters", [
        "Depth = number of hidden layers.   Width = number of neurons in a hidden layer (the number of ROWS of W).",
        "Activation type (usually the same everywhere, but it may differ).",
        "More depth or more width = more expressive (a narrow layer fits inside a wider one: pad with zeros).",
        "Input and output sizes are fixed by the problem. Widths can differ from layer to layer.",
        "Danger: many parameters and little data = overfitting (high variance). More data always helps."]),
          'These choices together are the architecture, and they are the hyper-parameters of a network. Depth is the number of '
          'hidden layers. Width is the number of neurons in a hidden layer, the number of rows of its weight matrix. Wider and '
          'deeper networks are more expressive; a narrow layer fits inside a wider one by filling the extra entries with zeros. '
          'The input and output sizes are fixed by the problem. The cost is the usual one: many parameters and little data lead '
          'to overfitting, and more data always helps. In theory such networks can approximate any continuous function, but that '
          'says nothing about how easy they are to train.'),
    Scene(bullets("Why are they called neural networks?", [
        "The original motivation: networks of neurons in the brain.",
        "A neuron fires or does not fire, a bit like a ReLU being on or off.",
        "But the connection to the brain is very weak. Today, neuroscience is getting inspired by deep learning, not the other way around.",
        "Try it: playground.tensorflow.org lets you train small networks on 2-D datasets in your browser."]),
          'Why are these called neural networks? The original motivation was the networks of neurons in the brain: a neuron fires '
          'or does not, a bit like a ReLU being on or off. But today the connection is very weak, and neuroscience is getting '
          'inspired by deep learning. The recitation suggests an optional exploration: the TensorFlow Playground website, where '
          'you train small networks on two-dimensional datasets and watch the decision regions bend.'),
]
SCENES += pause_question(
    "A network has 2 inputs, a hidden layer of 5 ReLU neurons, a second hidden layer of 3 ReLU neurons, and 1 output. How many parameters (weights and biases)?",
    ["21", "30", "37", "45"], 2,
    "W1: 5x2 = 10, b1: 5; W2: 3x5 = 15, b2: 3; W3: 1x3 = 3, b3: 1. Total 10+5+15+3+3+1 = 37.",
    "Pause and think. A network has two inputs, a hidden layer with five neurons, a second hidden layer with three neurons, and one output. How many parameters does it have, counting weights and biases? Twenty-one, thirty, thirty-seven, or forty-five?",
    'The answer is C, thirty-seven. Layer one: five by two is ten weights, plus five biases. Layer two: three by five is '
    'fifteen, plus three biases. Layer three: one by three is three, plus one bias. Ten plus five plus fifteen plus three '
    'plus three plus one is thirty-seven. This counting skill appears in exams, for example in a question from 2024 that we '
    'solve in video fourteen b.')

# ---------------- Chapter 6: Training and its challenges ----------------
SCENES += [
    Scene(bullets("Training a neural network", [
        "Regression: loss  L = 1/2 || o - y ||^2   (same as linear regression, but o is the output of the NETWORK).",
        "Binary classification: sigmoid on the output + cross-entropy.",
        "k classes: the output (logits) has k entries, one per class; softmax and the loss go on top. Other layers can have any width.",
        "Optimize ALL weights and biases with SGD:  theta <- theta - alpha * gradient of L(theta)."]),
          'How do we train a neural network? Exactly like before. For regression, the loss is one half of the squared distance '
          "between the network's output and the target; only now the output comes from the network. For binary classification: a "
          'sigmoid on the output with cross-entropy. For k classes: the output layer has k entries, the logits, with softmax and '
          'the loss on top. Then SGD updates all weights and biases: theta becomes theta minus alpha times the gradient. A weight '
          'with a positive gradient is lowered, and the other way around.',
          chapter="Training and its challenges"),
    Scene(bullets("Mazal tov: you know deep learning!", [
        "Deep learning = training neural networks with many layers using SGD.",
        "It is nearly the same idea as linear and logistic regression.",
        "From a classical learning point of view, that is all there is.",
        "Why is it interesting? Because it works extremely well. From here on most claims are justified by intuition and experiments, not proofs."]),
          'Mazal tov! You now know what deep learning is: training neural networks with many layers using SGD. So why is it '
          'interesting? Because it works so well. The lecturer warned: from here on, most claims are justified by intuition and '
          'experiments, not proofs.'),
    Scene(slide_image(L6, 30, "CIFAR-10: linear model about 40% accuracy, recent networks above 99% (slide claim).", "Linear vs neural network"),
          'Here is the evidence. CIFAR-10 is a dataset of small pictures from ten classes: plane, car, bird, cat, deer, dog, '
          'frog, horse, ship and truck. A linear model gets about forty percent accuracy. The most recent neural networks, '
          'according to the slide, reach more than ninety-nine percent. That jump is why a whole field grew around this idea.'),
]
SCENES += derivation_steps("The loss of a network is not convex", [
    (r"f(x)=\max(0,\ 2\max(0,x)-4\max(0,x-0.5))", "a tiny network: two ReLUs in the hidden layer, one ReLU on the output (Recitation 7, slide 13)",
     "Recitation seven shows why training is hard with a tiny network: f of x equals ReLU of two times ReLU of x, minus four times ReLU of x minus a half. Let's evaluate it piece by piece."),
    (r"f(x)=0\ (x\leq 0),\quad 2x\ (0<x\leq 0.5),\quad 2-2x\ (0.5<x\leq 1),\quad 0\ (x\geq 1)", "for x between 0.5 and 1: 2x - 4(x - 0.5) = 2 - 2x",
     "For x at most zero, both inner ReLUs are zero, so f is zero. Between zero and a half, only the first is on, so f equals two x. Between a half and one, both are on: two x minus four x plus two, which is two minus two x. Above one, that is negative and the outer ReLU makes it zero."),
    (r"f(0.5)=1\ >\ \frac{f(0)+f(1)}{2}=0\ \Rightarrow\ f\ \mathrm{is\ NOT\ convex}", "the point on the curve is above the chord: the convexity inequality fails",
     'The function is a triangular hat: zero, up to one at x equal a half, and back to zero. A convex function lies below '
     'its chords, but here f at a half is one, above the chord average of zero. So f is not convex: even two ReLUs give a '
     'non-convex function. What matters for training is convexity in the parameters, but the same thing happens there.'),
], legend=[(r"\max(0,\cdot)", "ReLU"), (r"f(x)", "output of the tiny network"), (r"\frac{f(0)+f(1)}{2}", "value of the chord at x = 0.5")], size=56)
SCENES += [
    sc("A hat: two ReLUs are already non-convex", p_hat(1),
       'Here is the hat. The three pink points are at zero, one half, and one. The orange chord from zero to one has its '
       'midpoint at height zero, while the curve at one half reaches height one. Convex functions have one valley, which '
       'gradient descent finds. Neural network losses are usually not convex: there may be many valleys.', ),
    sc("Gradient descent may get stuck", p_landscape(1),
       'Imagine the loss as a landscape of hills and valleys, and gradient descent as a ball rolling downhill. Here the loss '
       'has two valleys. A ball starting right of the small bump rolls into the shallow valley and stops: a local minimum. A '
       'ball starting on the left reaches the deeper valley. So the result depends on where we start. For linear models '
       'gradient descent reaches the global minimum; for neural networks there is no such guarantee.'),
    sc("Gradient descent may get stuck", p_landscape(2),
       'Despite this, in practice SGD works surprisingly well. The local minimum we reach is usually not far from the global '
       'one, and many theoretical works try to explain why. A closed-form solution is not available either, so we accept this '
       'compromise. The recitation shows an animation of simulated SGD on a bumpy bowl: the ball ends very near the center, '
       'and the small ripples do not stop it.'),
    Scene(slide_image(R7, 14, "Loss surfaces of a 56-layer network on CIFAR-10 (Goldstein et al.): rugged (left) and much smoother (right).", "Recitation 7: what real loss surfaces look like"),
          'The recitation shows real pictures of loss surfaces of a deep network. On the left, a very rugged landscape with many '
          'peaks and a narrow deep minimum. On the right, a much smoother one that looks like a single wide bowl; the slide does '
          'not label this network. The lesson: the shape of the loss depends a lot on the architecture, and some architectures '
          'are far easier to train.'),
    Scene(slide_image(R7, 16, "A saddle point: the gradient is zero but it is neither a minimum nor a maximum. Slide 17: SGD noise helps to escape.", "Recitation 7: saddle points are also dangerous"),
          'Local minima are not the only danger. At a saddle point the gradient is zero, but the point is a minimum along one '
          'direction and a maximum along another, and plain gradient descent can stall there. Stochastic gradient descent helps: '
          'each step uses a random subset of the data, and the noise tends to kick us out of small local minima and saddle '
          'points. We take small steps on random subsets, and one complete pass over the training set is an epoch. Usually many '
          'epochs are needed.'),
    Scene(bullets("Challenges for neural networks, and momentum", [
        "Many calculations: lots of matrix multiplications. Fix: special hardware, the GPU (Graphics Processing Unit), expensive and power-hungry.",
        "Non-convex: hard to optimize. Fixes later in the course. A taste: MOMENTUM, like a heavy ball that keeps rolling through small bumps (recitation video).",
        "Too expressive: they can overfit the training set.",
        "The field that tackles these is called Deep Learning. The next weeks give the main ideas."]),
          'The three big challenges. First, many calculations: mostly huge matrix multiplications. The fix is special hardware, '
          'the GPU, born for computer games; the main supplier is Nvidia. It is fast, but expensive and power hungry. Second, the '
          'loss is non-convex and hard to optimize. A trick the recitation previews is momentum: a heavy ball that keeps rolling '
          'through small bumps. Third, networks are so expressive that they can overfit. The next weeks tackle these three.'),
]
SCENES += pause_question(
    "For a neural network trained with gradient descent, which statement is TRUE?",
    ["It always reaches the global minimum, like for linear regression", "The loss is generally non-convex, so we may only reach a local minimum", "The loss is convex whenever the activation is ReLU", "There is no loss, only a hypothesis class"], 1,
    "Composing linear layers with non-linearities makes the loss non-convex (even a two-ReLU network is). We usually reach a good local minimum, with no guarantee.",
    "Pause and think. For a neural network trained with gradient descent, which statement is true? A, it always reaches the global minimum. B, the loss is generally non-convex, so we may only reach a local minimum. C, the loss is convex whenever the activation is ReLU. D, there is no loss.",
    'The answer is B. We just saw a two-ReLU function that is not convex, so training has no guarantee of reaching the '
    'global minimum. A related 2022 exam question asks whether backpropagation is guaranteed to find a global optimum: '
    'false.')


# ---------------- Chapter 2: The chain rule ----------------
SCENES += [
    Scene(bullets("Calculating the gradients of a neural network", [
        "SGD step:  theta <- theta - alpha * (gradient of L with respect to theta).",
        "theta = every weight and bias of every layer.",
        "For a deep network the loss is a composition of many functions: messy to differentiate directly.",
        "The trick: the CHAIN RULE (video 3, Recitation 1)."]),
          'Slide thirty-three of the lecture says it directly: the SGD step needs the gradient of the loss with respect to all '
          'parameters theta, every weight and bias of every layer. The loss of a deep network is a function of a function of a '
          'function, and differentiating it in one go is messy. The trick is the chain rule, from the math toolkit, video three.',
          chapter="Chain rule and scalar network"),
    sc("Analogy: a chain of gears", p_chain3(0),
       'An everyday picture of the chain rule: three gears in a row. When the first gear turns once, the second turns three '
       'times. When the second turns once, the third turns twice. So when the first turns once, the third turns three times '
       'two, six times. The ratios multiply. A derivative is such a ratio: how much the output moves per unit of movement of '
       'the input.'),
]
SCENES += derivation_steps("The chain rule", [
    (r"o=f(z),\quad z=g(x)\ \Rightarrow\ \frac{\partial o}{\partial x}=\frac{\partial o}{\partial z}\cdot\frac{\partial z}{\partial x}", "derivative of the whole chain = product of the local derivatives",
     'The chain rule. If o is a function f of z, and z is a function g of x, then the derivative of o with respect to x is '
     'the derivative of o with respect to z, times the derivative of z with respect to x. Each factor is a local derivative: '
     'it looks at one link only.'),
    (r"o=z^2,\ z=x^3:\quad \frac{\partial o}{\partial x}=2z\cdot 3x^2=6x^5", "the lecture's example: o = z^2 and z = x^3, so o = x^6",
     "The lecture's example: o equals z squared, and z equals x cubed. The derivative of o with respect to z is two z, and the derivative of z with respect to x is three x squared. The product is six x to the fifth. Indeed, o equals x to the sixth, and its derivative is six x to the fifth."),
    (r"x=2:\ z=8,\ \ 2z=16,\ \ 3x^2=12,\ \ 16\cdot 12=192=6\cdot 2^5", "check with numbers",
     "With numbers: at x equal to two, z is eight. The local derivatives are two z, which is sixteen, and three x squared, which is twelve. Sixteen times twelve is one hundred ninety-two, and six times two to the fifth is also one hundred ninety-two."),
], legend=[(r"o", "the final output"), (r"z", "the middle value"), (r"\frac{\partial o}{\partial z}", "local derivative: how o reacts to z"), (r"\frac{\partial z}{\partial x}", "local derivative: how z reacts to x")], size=54)
SCENES += [
    sc("The chain rule on a graph", p_chain3(3),
       "As a computation graph. The value flows forward: two, then eight, then sixty-four. Each arrow has a local derivative. Going backward, we multiply them: sixteen times twelve is one hundred ninety-two. "
       "This is backpropagation in miniature. Notice that the local derivatives need the forward values, z equals eight, so we must remember the forward pass."),
]

# ---------------- Chapter 3: The scalar network, forward pass ----------------
SCENES += [
    sc("A tiny network: one hidden neuron, all numbers", p_chain(0, note="One example (x0, y). Loss L = (o - y)^2 / 2. The hidden neuron uses ReLU."),
       'Now a real neural network, as small as possible. One input, one hidden neuron, one output: everything is a single '
       'number, so no matrices yet. The input is x zero. The first linear step gives z one, equal to w one times x zero plus b '
       'one. The ReLU gives x one, equal to max of zero and z one. The second linear step gives the output o, equal to w two '
       'times x one plus b two. And the loss is one half of o minus y, squared, for one example with target y.',
       chapter=None),
    sc("Worked example: the forward pass", p_chain(1, par=True, note="Parameters: w1 = 2, b1 = -1, w2 = 2, b2 = -1.  Input x0 = 2.  Target y = 3."),
       "The numbers of the lecture's worked example. Parameters: w one equals two, b one equals minus one, w two equals two, b "
       'two equals minus one. The input is x zero equals two, the target y equals three. We run the forward pass from left to '
       'right.',
       ),
    sc("Worked example: the forward pass", p_chain(2, par=True, hl=("arrow", 0), note="z1 = w1 x0 + b1 = 2 x 2 - 1 = 3"),
       "First linear step: z one equals two times two, minus one, which is three."),
    sc("Worked example: the forward pass", p_chain(3, par=True, hl=("arrow", 1), note="x1 = max(0, z1) = max(0, 3) = 3   (the ReLU is ON, because z1 > 0)"),
       "The ReLU: the max of zero and three is three. The neuron is on, since z one is positive."),
    sc("Worked example: the forward pass", p_chain(4, par=True, hl=("arrow", 2), note="o = w2 x1 + b2 = 2 x 3 - 1 = 5"),
       "Second linear step: the output o is two times three, minus one, which is five."),
    sc("Worked example: the forward pass", p_chain(5, par=True, hl=("arrow", 3), note="L = (o - y)^2 / 2 = (5 - 3)^2 / 2 = 2.   KEEP all the green values: the backward pass needs them."),
       'And the loss: one half of five minus three, squared, equals two. Our network is a bit wrong: output five, target '
       'three. Important rule: keep every one of these green values, because the backward pass needs them.'),
]

# ---------------- Chapter 4: Local derivatives ----------------
SCENES += derivation_steps("Local derivatives: one rule per kind of box", [
    (r"L=\frac{1}{2}(o-y)^2\ \Rightarrow\ \frac{\partial L}{\partial o}=o-y", "the loss box",
     'Every box has a local derivative, and we need only four rules. The loss box: the derivative of one half of o minus y, '
     'squared, with respect to o, is o minus y. The two comes down and cancels the one half. It is the error.'),
    (r"x=\max(0,z)\ \Rightarrow\ \frac{\partial x}{\partial z}=\mathbf{1}(z>0)", "the ReLU box: 1 if z is positive, else 0",
     "The ReLU box: x equals max of zero and z. If z is positive, x equals z and the slope is one. If z is negative, x is zero and the slope is zero. We write that as the indicator that z is greater than zero."),
    (r"z=wx+b\ \Rightarrow\ \frac{\partial z}{\partial x}=w", "the linear box, with respect to its input x",
     "The linear box: z equals w times x plus b. With respect to the input x, the derivative is w."),
    (r"\frac{\partial z}{\partial w}=x,\qquad \frac{\partial z}{\partial b}=1", "the linear box, with respect to its own parameters",
     'And with respect to its own parameters: the derivative with respect to the weight w is the input x, and with respect '
     'to the bias b it is one. Remember these four. Important for the exam: you will compute backward passes by hand, and '
     'each one is built from these local rules.'),
], legend=[(r"o,\ y", "output and target"), (r"\mathbf{1}(z>0)", "1 if z > 0, else 0 (ReLU on or off)"), (r"w,\ b", "weight and bias of a linear box"), (r"x", "input of a linear box")], size=60)
SCENES += [
    sc("Worked example: the local derivatives", p_chain(5, par=True, loc={0: ["dz1/dw1 = x0 = 2", "dz1/db1 = 1"], 1: ["dx1/dz1 = I(z1 > 0) = 1"]}, note="Each local derivative uses the stored forward values: x0 = 2 and z1 = 3 > 0."),
       "Now put numbers on the arrows, using the stored forward values. The first linear box: the derivative of z one with respect to w one is the input, x zero, which is two. With respect to b one it is one. "
       "The ReLU box: z one is three, which is positive, so the derivative is one."),
    sc("Worked example: the local derivatives", p_chain(5, par=True, loc={0: ["dz1/dw1 = x0 = 2", "dz1/db1 = 1"], 1: ["dx1/dz1 = 1"], 2: ["do/dw2 = x1 = 3", "do/db2 = 1", "do/dx1 = w2 = 2"], 3: ["dL/do = o - y = 2"]}, note="Seven local derivatives: 2, 1, 1, 3, 1, 2, 2."),
       'The second linear box: the derivative of o with respect to w two is x one, which is three. With respect to b two, it '
       'is one. With respect to its input x one, it is w two, which is two. Finally the loss box: o minus y is five minus '
       'three, which is two. These seven numbers are all the local information we need. Nothing has been multiplied yet.'),
]

# ---------------- Chapter 5: The backward pass ----------------
SCENES += [
    sc("Analogy: a defective product", p_chain(5, par=True, note="The error is known only at the END of the line, so we start there and walk backward."),
       'Think of a factory production line with a defective product at the end. You start from the defective product, check '
       'the last machine that touched it, then the one before, until you find the source. The error is known only at the end. '
       'So we go backward: start from the loss and push the blame back through each box, multiplying by its local derivative.',
       chapter="The backward pass"),
    sc("Backward pass, layer 2: start at the loss", p_chain(5, gr={4: "1", 3: "2"}, bw=1, par=True, hl=("node", 3), note="dL/dL = 1.  dL/do = 1 x (o - y) = 5 - 3 = 2.   Rule: gradient so far  x  local derivative."),
       "Start at the right. The derivative of the loss with respect to itself is one. Multiply by the local derivative of the loss box, o minus y, and we get the derivative of the loss with respect to o: two. "
       "The rule at every step: the gradient so far, times the local derivative of the box."),
    sc("Backward pass, layer 2: its parameters", p_chain(5, gr={4: "1", 3: "2"}, bw=1, pg={"w2": "6", "b2": "2"}, par=True, hl=("par", "w2"), loc={2: ["dL/dw2 = 2 x x1 = 6", "dL/db2 = 2 x 1 = 2"]}, note="Slide 39: dL/dw2 = 2 x 3 = 6 and dL/db2 = 2 x 1 = 2."),
       "Now the parameters of layer two. The gradient with respect to w two is the gradient so far, two, times the local derivative of o with respect to w two, which is x one, three. Two times three is six. "
       "For the bias, two times one is two. These are the first two gradients we wanted."),
    sc("Backward pass, layer 1: back to x1", p_chain(5, gr={4: "1", 3: "2", 2: "4"}, bw=2, pg={"w2": "6", "b2": "2"}, par=True, hl=("node", 2), loc={2: ["dL/dx1 = 2 x w2 = 4"]}, note="Slide 40: dL/dx1 = 2 x w2 = 2 x 2 = 4."),
       "Now we continue backward to layer one. The gradient with respect to x one is the gradient so far, two, times the local derivative of o with respect to x one, which is w two, equal to two. That is four."),
    sc("Backward pass, layer 1: through the ReLU", p_chain(5, gr={4: "1", 3: "2", 2: "4", 1: "4"}, bw=3, pg={"w2": "6", "b2": "2"}, par=True, hl=("node", 1), loc={1: ["dL/dz1 = 4 x 1 = 4"]}, note="The ReLU was ON (z1 = 3 > 0), so it lets the gradient pass unchanged: 4 x 1 = 4."),
       'Through the ReLU: the gradient so far, four, times the local derivative, one, because the neuron was on. So the '
       'gradient with respect to z one is four. Had the neuron been off, we would multiply by zero and the gradient would stop '
       'here. We see that case in a moment.'),
    sc("Backward pass, layer 1: its parameters", p_chain(5, gr={4: "1", 3: "2", 2: "4", 1: "4"}, bw=4, pg={"w1": "8", "b1": "4", "w2": "6", "b2": "2"}, par=True, hl=("par", "w1"), loc={0: ["dL/dw1 = 4 x x0 = 8", "dL/db1 = 4 x 1 = 4"]},
       note="Final gradient:  (dL/dw1, dL/db1, dL/dw2, dL/db2) = (8, 4, 6, 2)."),
       'Finally the parameters of layer one. The gradient with respect to w one is four times the input x zero, which is two: '
       'eight. The gradient with respect to b one is four times one: four. So the full gradient is eight, four, six, two. '
       'Important for the exam: a forward pass that stores every value, then a backward pass multiplying local derivatives, is '
       'exactly what you must do by hand.',
       exam="Run a forward and backward pass by hand"),
]
SCENES += derivation_steps("Is the gradient right? A numerical check", [
    (r"L(w_1=2)=2", "the loss with the original weights",
     "How can we be sure that eight is right? Check it numerically. The loss with the original weights is two."),
    (r"w_1=2.01:\ z_1=3.02,\ x_1=3.02,\ o=5.04,\ L=\frac{1}{2}(2.04)^2=2.0808", "nudge w1 by 0.01 and redo the forward pass",
     'Now nudge w one by zero point zero one, to two point zero one, and redo the forward pass. z one is three point zero '
     'two, so x one is three point zero two, the output is five point zero four, and the loss is one half of two point zero '
     'four squared: two point zero eight zero eight.'),
    (r"\frac{2.0808-2}{0.01}=8.08\approx 8", "the loss rose by 0.0808 for a step of 0.01: slope about 8",
     'The loss rose by zero point zero eight zero eight for a step of zero point zero one. The slope is about eight point '
     'zero eight, which agrees with the gradient eight: raising w one by a tiny amount raises the loss by about eight times '
     'that amount.'),
], legend=[(r"w_1", "first weight"), (r"L", "loss"), (r"\frac{\Delta L}{\Delta w_1}", "slope measured with a small nudge")], size=56)
SCENES += derivation_steps("One SGD step, and the learning rate", [
    (r"\alpha=0.01:\ w_1=1.92,\ b_1=-1.04,\ w_2=1.94,\ b_2=-1.02", "theta <- theta - alpha x gradient, with gradient (8, 4, 6, 2)",
     "Now use the gradient. With learning rate zero point zero one, we subtract zero point zero one times the gradient. w one becomes one point nine two, b one becomes minus one point zero four, w two becomes one point nine four, and b two becomes minus one point zero two."),
    (r"z_1=2.8,\ x_1=2.8,\ o=4.412,\ L=\frac{1}{2}(1.412)^2\approx 0.997", "the loss went DOWN from 2 to about 1",
     "Rerun the forward pass. z one is two point eight, the output is four point four one two, and the loss is about zero point nine nine seven. It fell from two to about one. The step worked."),
    (r"\alpha=0.1:\ w_1=1.2,\ b_1=-1.4,\ w_2=1.4,\ b_2=-1.2\ \Rightarrow\ o=0.2,\ L=3.92", "the loss went UP: the step was too big and overshot",
     'But with learning rate zero point one, the new parameters are one point two, minus one point four, one point four, '
     'minus one point two, and the output is zero point two, which overshoots the target of three. The loss is three point '
     'nine two, higher than before. A learning rate that is too big can make the loss go up. Remember this for the '
     "recitation's version, which uses learning rate one."),
], legend=[(r"\alpha", "learning rate"), (r"\theta", "all parameters"), (r"o", "output after the update"), (r"L", "loss after the update")], size=56)
SCENES += [
    sc("What if the ReLU is off? A dead neuron", p_chain(5, gr={4: "1", 3: "-4", 2: "-8", 1: "0"}, bw=4, pg={"w1": "0", "b1": "0", "w2": "0", "b2": "-4"}, par=True, vals=("2", "-1", "0", "-1", "8"), pvals=("2", "-5", "2", "-1", "3"), hl=("node", 1),
       note="b1 = -5: z1 = -1, ReLU off, x1 = 0. dL/dz1 = -8 x 0 = 0: layer 1 gets NO gradient."),
       'What if the ReLU is off? Change b one to minus five. Then z one is minus one, negative, so x one is zero, the output '
       'is minus one, and the loss is eight. Going backward: the loss gradient o minus y is minus four. The gradient with '
       'respect to x one is minus four times w two, minus eight. But through the ReLU we multiply by zero, since z one is '
       'negative. So the gradient with respect to z one is zero, and w one and b one get gradient zero: they are not updated. '
       'Also w two gets zero, because its input x one is zero. A neuron that is off for this input passes no gradient back. '
       'Important for the exam: this is the idea behind a dead ReLU question in the 2024 exam.',
       exam="Dead ReLU: weight not updated (2024 Q5)"),
]
SCENES += pause_question(
    "Same network, but the input is x0 = 3 (w1 = 2, b1 = -1, w2 = 2, b2 = -1, y = 3). What is dL/dw1?",
    ["8", "24", "36", "48"], 2,
    "z1 = 5, x1 = 5, o = 9, error 6. dL/dx1 = 12; ReLU on: dL/dz1 = 12; dL/dw1 = 12 x 3 = 36.",
    "Pause and think. Same network, same parameters, but now the input is x zero equals three. What is the gradient of the loss with respect to w one? Eight, twenty-four, thirty-six, or forty-eight?",
    'The answer is C, thirty-six. Forward: z one is two times three minus one, five; x one is five; the output is two times '
    'five minus one, nine. The error o minus y is six. Backward: six times w two gives twelve, the ReLU is on so it stays '
    'twelve, and twelve times the input three gives thirty-six. In one product: six times two times one times three.')

# ---------------- Chapter 6: Many layers ----------------
SCENES += derivation_steps("All the steps for w1 as one product", [
    (r"\frac{\partial L}{\partial w_1}=\frac{\partial L}{\partial o}\cdot\frac{\partial o}{\partial x_1}\cdot\frac{\partial x_1}{\partial z_1}\cdot\frac{\partial z_1}{\partial w_1}", "the chain rule along the path from w1 to the loss",
     'Another way to see it. The path from w one to the loss goes through z one, x one and o. By the chain rule, the '
     'gradient is the product of four local derivatives along that path.'),
    (r"=(o-y)\cdot w_2\cdot\mathbf{1}(z_1>0)\cdot x_0", "error, layer 2, ReLU, input",
     "Substituting the local rules: the error, o minus y; then w two from layer two; then the ReLU indicator; then the input x zero. Error, layer, ReLU, input."),
    (r"=2\cdot 2\cdot 1\cdot 2=8", "the same number as the backward pass",
     "Plugging in the numbers, two times two times one times two, is eight. The same answer. The backward pass is just this product computed from the right, one factor at a time."),
], legend=[(r"o-y", "the error"), (r"w_2", "weight of layer 2"), (r"\mathbf{1}(z_1>0)", "ReLU on/off"), (r"x_0", "input")], size=54)
SCENES += derivation_steps("L layers: one more weight and one more ReLU per layer", [
    (r"z_l=w_lx_{l-1}+b_l,\quad x_l=\max(0,z_l)\ (l<L),\quad o=z_L", "L layers of the scalar network; no ReLU after the last",
     "Now L layers, still with single numbers. Layer l computes z l equal to w l times x l minus one, plus b l, and the ReLU gives x l, except at the last layer, where the output o equals z L."),
    (r"L=3:\ \ \frac{\partial L}{\partial w_1}=(o-y)\,w_3\,\mathbf{1}(z_2>0)\,w_2\,\mathbf{1}(z_1>0)\,x_0", "three layers: each extra layer adds ONE weight and ONE ReLU indicator",
     "For three layers, the gradient for w one is the error, times w three, times the indicator for z two, times w two, times the indicator for z one, times the input. Each extra layer adds exactly one weight and one ReLU indicator."),
    (r"\frac{\partial L}{\partial w_j}=(o-y)\prod_{k=j+1}^{L}\left(w_k\cdot\mathbf{1}(z_{k-1}>0)\right)\cdot x_{j-1}", "error, one factor per later layer, input of layer j",
     "In general, the gradient for the weight of layer j is the error, times a product over all later layers k, from j plus one up to L, of the weight times the ReLU indicator, times the input of layer j."),
    (r"\frac{\partial L}{\partial b_j}=(o-y)\prod_{k=j+1}^{L}\left(w_k\cdot\mathbf{1}(z_{k-1}>0)\right)\cdot 1", "for the bias only the last factor changes: 1 instead of x_(j-1)",
     'For the bias of layer j, only the last factor changes: it is one instead of the input. A warning: if even one ReLU on '
     'the path is off, the whole product is zero. In a real network each layer has many neurons, so the chance that all of '
     'them are off is very small. If the last layer also had a ReLU, we would add one more indicator; with another '
     'activation, replace the indicator by its derivative.'),
], legend=[(r"w_k", "weight of layer k"), (r"\mathbf{1}(z_{k-1}>0)", "is the ReLU before layer k on?"), (r"x_{j-1}", "input of layer j"), (r"\prod", "product of the factors")], size=50)

# ---------------- complexity and the trick ----------------
SCENES += [
    sc("The cost of computing every gradient naively", p_complexity(4),
       'A practical question: how expensive is this for L layers? Take L equal to four, one product per weight. The gradient '
       'for w four has just the error and an input. For w three we add the layer-four box. For w two, boxes for layers four '
       'and three. For w one, layers four, three and two. A layer box is the weight times the ReLU indicator.',
       chapter="Backprop trick and matrix form"),
    sc("The cost of computing every gradient naively", p_complexity(5),
       "Notice the red frame: the layer-four box is computed again for w three, for w two, and for w one: three times, with exactly the same value. Layer three is computed twice. We are repeating work."),
    sc("The cost of computing every gradient naively", p_complexity(6),
       'Count the boxes: zero plus one plus two plus three, which is six. In general L times L minus one, over two, which '
       'grows like L squared. For one hundred layers that is four thousand nine hundred and fifty boxes. The fix is simple: '
       'reuse the products.',
       exam="Why backprop is O(L), not O(L^2)"),
]
SCENES += pause_question(
    "A network has L = 10 layers. How many layer-factors does the naive method (one separate chain per weight) compute?",
    ["10", "45", "90", "100"], 1,
    "L(L-1)/2 = 10 x 9 / 2 = 45. Backpropagation reuses them and needs only about L steps.",
    "Pause and think. A network has ten layers. How many layer factors does the naive method compute, with one separate chain per weight? Ten, forty-five, ninety, or one hundred?",
    "The answer is B, forty-five. The formula is L times L minus one, over two. Ten times nine, over two, is forty-five. Backpropagation reuses the products, so it needs only about ten steps, one per layer.")
SCENES += derivation_steps("The backpropagation trick: pass the product back", [
    (r"\delta_j=\frac{\partial L}{\partial z_j},\qquad \delta_L=o-y", "the error signal at layer j. Start: delta_L = o - y (example: delta_2 = 5 - 3 = 2)",
     'Here is the trick, from the 1980s. It is dynamic programming: keep the product so far and pass it back. Name it the '
     'error signal: delta j is the derivative of the loss with respect to z j. At the last layer, delta L is just the error '
     'o minus y. In our example, delta two is five minus three, which is two.'),
    (r"\delta_j=\delta_{j+1}\cdot w_{j+1}\cdot\mathbf{1}(z_j>0)", "one step back: multiply by the weight and the ReLU indicator (example: delta_1 = 2 x 2 x 1 = 4)",
     "One step back: delta j equals delta j plus one, times the weight w j plus one, times the ReLU indicator of z j. In the example, delta one is two times two times one, which is four. It re-uses the delta we already have."),
    (r"\frac{\partial L}{\partial w_j}=\delta_j\cdot x_{j-1},\qquad \frac{\partial L}{\partial b_j}=\delta_j", "gradients of layer j (example: dL/dw1 = 4 x 2 = 8, dL/db1 = 4)",
     "And the gradients of layer j come for free: for the weight, delta j times the input to that layer; for the bias, just delta j. In the example, four times two is eight, and four. The same numbers as before."),
], legend=[(r"\delta_j", "error signal: dL/dz_j"), (r"x_{j-1}", "input of layer j (stored in the forward pass)"), (r"w_{j+1}", "weight of the next layer"), (r"\mathbf{1}(z_j>0)", "ReLU on/off")], size=56)
SCENES += [
    sc("Forward, then backward: one sweep each", p_flow(3),
       'So the whole algorithm is two sweeps. The forward pass goes left to right and stores every z and x. The backward pass '
       'goes right to left, computing each delta from the previous one, and every gradient on the way. Each layer is visited a '
       'constant number of times, so all the gradients cost order L, not order L squared. The lecturer added that this sounds '
       'like a very simple trick, but thanks to it we reached very significant results, and the person who showed it works for '
       'neural networks recently won the Turing award.'),
    Scene(slide_image(R7, 21, "Recitation 7, slide 21: the same idea. The coloured factors are shared by several parameters, so compute them once.", "Recitation 7: chain rule for 4 composed layers"),
          'The recitation draws the same idea for four composed layers. The gradient for theta one is a product of four factors, '
          'for theta two three factors, and so on. The coloured boxes are factors shared by several parameters. Backpropagation '
          'computes each shared factor once, from the end, and hands it to the earlier layers. The slide before it states the '
          'general idea: the network is a composition of layers, and early layers receive gradients that measure their indirect '
          'effect on the loss through the later layers.'),
]

# ---------------- Chapter 7: Matrix form and generality ----------------
SCENES += derivation_steps("From scalars to matrices", [
    (r"\mathbf{z}_j=W_j\mathbf{x}_{j-1}+\mathbf{b}_j,\qquad \mathbf{x}_j=\max(0,\mathbf{z}_j)", "forward: now every layer is a vector and W_j is a matrix",
     "Real layers hold many neurons, so each layer is a vector, and each weight is a matrix. The forward pass is the same: z j equals W j times x j minus one, plus b j, and then the ReLU entry by entry."),
    (r"\delta_j=\left(W_{j+1}^{T}\,\delta_{j+1}\right)\odot\mathbf{1}(\mathbf{z}_j>0)", "backward: multiply by the TRANSPOSED matrix, then mask with the ReLU indicator, entry by entry",
     'The backward recursion: delta j equals the transpose of W j plus one, times delta j plus one, then the elementwise '
     'product with the ReLU indicator. The elementwise product, written with a circled dot, switches off the entries whose '
     'neuron was off. We use the transpose because going backward reverses the direction of the matrix: W maps the previous '
     'layer to the next, and W transposed maps blame from the next layer to the previous.'),
    (r"\frac{\partial L}{\partial W_j}=\delta_j\,\mathbf{x}_{j-1}^{T},\qquad \frac{\partial L}{\partial \mathbf{b}_j}=\delta_j", "an OUTER product: it has the same shape as W_j",
     'The gradient of the weights is the outer product of delta j, a column, with the transposed input, a row. The result '
     'has exactly the shape of W j: one gradient entry per weight. The bias gradient is delta j. Check the shapes: if W j is '
     'm by n, then delta j is m by one, x j minus one is n by one, and the outer product is m by n.'),
], legend=[(r"W_j", "m x n weight matrix of layer j"), (r"\delta_j", "m x 1 error signal"), (r"\mathbf{x}_{j-1}", "n x 1 input"), (r"\odot", "entrywise product"), (r"\mathbf{1}(\mathbf{z}>0)", "1 where z > 0, else 0")], size=52)
SCENES += [
    Scene(bullets("Generality, and the recitation's version", [
        "Backprop works for ANY network whose activations are differentiable. We showed it for ReLU; for another activation s replace the indicator by s'(z).",
        "General activation:  delta_L = (x_L - y) * s'(z_L),   delta_j = (W(j+1)^T delta(j+1)) * s'(z_j).",
        "ReLU is not differentiable at 0: by convention its derivative there is 0, matching the indicator I(z > 0).",
        "Recitation 7, slide 22 writes the same algorithm in a-notation (a = the activation, the lecture's x): video 14b uses it on a full numerical example.",
        "Backprop is the cornerstone of deep-learning optimization. In matrix form it is many matrix products: that is why GPUs matter."]),
          'Backpropagation works for any network whose activations are differentiable, since otherwise the chain rule does not '
          "apply. We showed it for ReLU. For another activation, replace the indicator by that activation's derivative, in both "
          'recursions. ReLU is not differentiable exactly at zero; by convention its derivative there is zero, which matches the '
          'indicator. The recitation writes the same algorithm in a slightly different notation, which we meet in the next video. '
          'It is the cornerstone of deep-learning optimization. In matrix form there are many matrix multiplications, which is '
          'why GPUs matter.',),
]


# ---------------- Common mix-ups, summary, recall ----------------
SCENES += [
    Scene(bullets("Common mix-ups", [
        "'More linear layers = more power.' No: without a non-linearity they collapse into one.",
        "No activation after the LAST layer. #hidden = #linear layers - 1; count one bias per output neuron.",
        "'Neural networks work like the brain.' The link is very weak.",
        "Forgetting to STORE the forward values. ReLU derivative: 1 if z > 0 (z BEFORE the ReLU), else 0.",
        "dL/dw = delta times the INPUT; dL/db = delta times 1. Backprop only COMPUTES the gradient; SGD updates.",
        "Naive per-weight chains cost O(L^2); backprop re-uses delta and costs O(L)."]),
          "Common mix-ups. One: more linear layers give no more power without a non-linearity between them. Two: no activation after the last layer; softmax or sigmoid is added only for probabilities. "
          "Three: hidden layers are the linear layers minus one, and count one bias per output neuron. Four: neural networks do not work like the brain. "
          "Five: forgetting to store the forward values. Six: the ReLU derivative is one if z, before the ReLU, is positive, else zero. "
          "Seven: the weight gradient is delta times the input of the layer, the bias gradient is delta times one, and backpropagation only computes the gradient; SGD uses it. "
          "Eight: the naive method costs order L squared, backpropagation order L.",
          chapter="Mix-ups and summary"),
    Scene(bullets("Summary", [
        "Stacked linear layers collapse; a non-linearity (ReLU) between them gives a neural network.",
        "Layer: z = W x + b, x = s(z); no activation on the last layer. #parameters = sum of (rows x columns + rows).",
        "Training: SGD on all parameters; the loss is non-convex.",
        "Backprop: the forward pass stores values; the backward pass = gradient so far x local derivative (loss o - y; ReLU 1(z > 0); linear w, x, 1).",
        "Example gradient (8, 4, 6, 2); a dead ReLU blocks it. delta_j = delta_(j+1) w_(j+1) 1(z_j > 0): cost O(L).",
        "Matrix form: delta_j = (W^T delta) elementwise 1(z > 0); dL/dW_j = delta_j x^T."]),
          "Let's summarize. Stacked linear layers collapse, and a non-linearity like the ReLU between them gives a neural network. "
          "Each layer computes z equal to W x plus b, then the activation; the last layer has none. The parameters are all weights and biases, and depth and width are the hyper-parameters. We train with SGD on a non-convex loss. "
          "Backpropagation computes the gradients. The forward pass stores every value; the backward pass multiplies the gradient so far by the local derivative. In our example the gradient was eight, four, six, two, and a dead ReLU blocks it. "
          "The error signal delta makes the cost order L, and in matrix form we transpose W and use an outer product."),
    Scene(bullets("Answer from memory before video 14b", [
        "1. Why do several linear layers with no activation equal one linear layer? Write a network with two hidden layers and count its parameters when the sizes are 3, 4, 4, 1.",
        "2. Write the four local derivative rules, then compute the full backward pass for z1 = w1 x0 + b1, x1 = ReLU(z1), o = w2 x1 + b2, L = (o - y)^2/2 with x0 = 1, y = 0, w1 = 1, b1 = 0, w2 = 3, b2 = 0.",
        "3. Why does backpropagation cost O(L) and not O(L^2)? What does a dead ReLU do to the gradient? Name two reasons why training a network is harder than training logistic regression."]),
          "Before the next video, close your notes and answer from memory. One: why do several linear layers with no activation equal one linear layer? Write a network with two hidden layers, and count its parameters when the layer sizes are three, four, four, one. "
          "Two: write the four local derivative rules, and compute the full backward pass for this small network with x zero equal one, y zero, w one equal one, b one zero, w two three and b two zero. "
          "Three: why does backpropagation cost order L and not L squared? What does a dead ReLU do to the gradient? And name two reasons why training a network is harder than training logistic regression. "
          "Next: backpropagation in practice, with matrices, the lecturer's exam question, and PyTorch."),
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

# ---------------- exam badges (set after building the list) ----------------
def _badge(match, note):
    for s_ in SCENES:
        if match in s_.say and s_.exam is None:
            s_.exam = note
            return
    raise ValueError("badge target not found: " + match)

_badge("The product of two matrices is one matrix", "Older exams: 'can it be rewritten as one linear layer?'")
_badge("Add them up: twelve plus four", "Parameter counts: Moed B 2024 Q5, 2022")
_badge("Despite this, in practice SGD works", "Older exams: 'backprop finds the global optimum?' (false)")
_badge("Remember these four.", "Backward pass by hand: 2026 Moed A Q4")

QUESTIONS = [{'q': 'A network computes o = W2 (W1 x + b1) + b2 with no activation function. Which single linear model is it equal to?',
  'options': ['W1 W2 x + b1 + b2', '(W2 W1) x + (W2 b1 + b2)', '(W1 + W2) x + (b1 + b2)', 'It is not equal to any linear model'],
  'answer': 1,
  'explain': "Multiply W2 into the bracket: W2 W1 x + W2 b1 + b2. One matrix W' = W2 W1 and one bias b' = W2 b1 + b2.",
  'exam': True},
 {'q': 'Which of these is the ReLU activation?',
  'options': ['1 / (1 + e^(-z))', 'max(0, z)', '(e^z - e^(-z)) / (e^z + e^(-z))', 'z^2'],
  'answer': 1,
  'explain': 'ReLU(z) = max(0, z): negative values become 0, positive values stay. The first is the sigmoid and the third is tanh.'},
 {'q': 'Hidden unit h1 = max(-lon - lat, 0) and h2 = max(lon - lat, 0), output o = 1 - 10 (h1 + h2). What is o at the point (lon, lat) = (1, 0)?',
  'options': ['1', '-9', '-19', '0'],
  'answer': 1,
  'explain': 'h1 = max(-1, 0) = 0, h2 = max(1, 0) = 1, o = 1 - 10 (0 + 1) = -9: negative, so the point is called yellow (outside the V).'},
 {'q': 'A fully connected network has layer sizes 4 (input), 6, 3, 2 (output). How many parameters (weights and biases) does it have?',
  'options': ['24 + 18 + 6 = 48', '(24 + 6) + (18 + 3) + (6 + 2) = 59', '4 + 6 + 3 + 2 = 15', '4 x 6 x 3 x 2 = 144'],
  'answer': 1,
  'explain': 'W1: 6x4 = 24 plus 6 biases; W2: 3x6 = 18 plus 3 biases; W3: 2x3 = 6 plus 2 biases. Total 30 + 21 + 8 = 59.',
  'exam': True},
 {'q': 'Which statement about training a neural network with SGD is correct?',
  'options': ['It is guaranteed to find the global minimum',
              'The loss is usually non-convex, so SGD may stop in a local minimum or saddle point',
              'The loss is convex when the activation is ReLU',
              'SGD is not allowed, only closed-form solutions'],
  'answer': 1,
  'explain': 'Composing linear layers with non-linearities gives a non-convex loss (even two ReLUs give a non-convex hat). There is no global '
             "guarantee. (Like the older exams' 'backpropagation finds the global optimum' statement: false.)",
  'exam': True},
 {'q': 'Name the three challenges of neural networks from the lecture and one remedy or idea for each.',
  'open': True,
  'explain': '(1) Many calculations (huge matrix multiplications): use GPUs. (2) Non-convex loss, hard to optimize: SGD, momentum, and the ideas of '
             'the next weeks. (3) Too expressive, can overfit: more data, regularization, and later techniques such as dropout.'},
 {'q': 'x = max(0, z). What is the local derivative dx/dz when z = -2?',
  'options': ['-2', '0', '1', 'undefined'],
  'answer': 1,
  'explain': 'ReLU has slope 1 for z > 0 and slope 0 for z <= 0. At z = -2 the neuron is off and the local derivative is 0.',
  'exam': True},
 {'q': 'With the same network, what is dL/dw1?',
  'options': ['4', '6', '8', '16'],
  'answer': 2,
  'explain': '(o - y) x w2 x I(z1 > 0) x x0 = 2 x 2 x 1 x 2 = 8. Backward: dL/do = 2, dL/dx1 = 4, dL/dz1 = 4, dL/dw1 = 4 x x0 = 8.',
  'exam': True},
 {'q': 'Change b1 to -5 in the same network (x0 = 2, w1 = 2). What happens to dL/dw1?',
  'options': ['It doubles', 'It becomes 0 because z1 = -1 < 0 and the ReLU is off', 'It becomes negative', 'It stays 8'],
  'answer': 1,
  'explain': "z1 = 2 x 2 - 5 = -1 < 0, so x1 = 0 and the ReLU's local derivative is 0. The product is 0: w1 and b1 are not updated by this example. "
             '(Like the dead ReLU in the 2024 exam, Q5.)',
  'exam': True},
 {'q': 'Naive gradient computation (one separate product per weight) in a network with L = 100 layers computes how many layer-boxes?',
  'options': ['100', '4,950', '9,900', '10,000'],
  'answer': 1,
  'explain': '0 + 1 + ... + 99 = L(L-1)/2 = 100 x 99 / 2 = 4,950. Backpropagation re-uses the products: about L steps.'},
 {'q': 'Why does backpropagation cost O(L) instead of O(L^2)?',
  'options': ['It ignores the first layers',
              'It keeps the product so far (the error signal delta) and passes it back, so each layer factor is computed once',
              'It uses a bigger learning rate',
              'It approximates the gradient'],
  'answer': 1,
  'explain': 'delta_j = delta_(j+1) w_(j+1) I(z_j > 0) re-uses delta_(j+1); the forward pass stores the values; one backward sweep gives every '
             'gradient.',
  'exam': True},
 {'q': 'After one SGD step with gradient (8, 4, 6, 2) and alpha = 0.1 (start w1 = 2, b1 = -1, w2 = 2, b2 = -1, x0 = 2, y = 3) the new loss is 3.92. '
       'What does this show?',
  'options': ['The gradient was wrong',
              'The step was too large and overshot: a gradient step does not always reduce the loss',
              'The ReLU was dead',
              'SGD cannot be used'],
  'answer': 1,
  'explain': 'With alpha = 0.1 the output jumps from 5 to 0.2, past the target 3, and the loss rises from 2 to 3.92. With alpha = 0.01 the loss '
             'falls to about 0.997.'},
 {'q': 'Compute all four gradients for z1 = w1 x0 + b1, x1 = max(0, z1), o = w2 x1 + b2, L = (o - y)^2/2 with x0 = 1, y = 0, w1 = 1, b1 = 0, w2 = 3, '
       'b2 = 0. Show the forward values too.',
  'open': True,
  'explain': 'Forward: z1 = 1, x1 = 1, o = 3, L = 4.5. Backward: dL/do = 3; dL/dw2 = 3 x x1 = 3; dL/db2 = 3; dL/dx1 = 3 x w2 = 9; dL/dz1 = 9 x 1 = 9 '
             '(ReLU on); dL/dw1 = 9 x x0 = 9; dL/db1 = 9. Gradient (9, 9, 3, 3).'},
 {'q': 'Explain in your own words how backpropagation computes all the gradients: what the forward pass stores, what the backward pass multiplies, '
       'and why the cost is O(L).',
  'open': True,
  'explain': 'The forward pass computes the output and stores every intermediate value (z_j, x_j). The backward pass starts from dL/dL = 1, '
             'multiplies by the local derivative of each box, moving from the loss to the inputs: delta_L = o - y, delta_j = delta_(j+1) w_(j+1) '
             'I(z_j > 0), dL/dw_j = delta_j x_(j-1), dL/db_j = delta_j. Each delta re-uses the previous one, so each layer is processed a constant '
             'number of times: O(L), instead of recomputing a product per weight, which is O(L^2).'}]

EXAM_FOCUS = ["Why stacked linear layers collapse into ONE linear layer (W' = W2 W1, b' = W2 b1 + b2), and that a non-linearity between them is what adds power.",
 'Write a fully connected network with ReLU, say what is hidden and what is output (no activation on the output), and COUNT its parameters: rows x '
 'columns + one bias per output neuron.',
 'Know that the loss of a neural network is non-convex, so SGD / backpropagation gives no global-optimum guarantee.',
 'Run a forward pass, storing every value, then a backward pass: gradient so far times the local derivative of each box (loss: o - y; ReLU: 1 if z > '
 '0; linear: dz/dw = x, dz/db = 1, dz/dx = w).',
 'A ReLU that is off (z <= 0) blocks the gradient: the weights before it get a gradient of 0 (dead ReLU, 2024 Q5).',
 "Why backprop costs O(L) and not O(L^2): the error signal delta_j = delta_(j+1) w_(j+1) I(z_j > 0) is re-used (stated on the slide 'what you should "
 "be able to do').",
 'Matrix form: delta_j = (W_(j+1)^T delta_(j+1)) elementwise I(z_j > 0); dL/dW_j = delta_j x_(j-1)^T (same shape as W_j).']

EXAM_PRACTICE = ['Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2024 Moed B, Question 5 (exams/67577_2024_2_2_1.pdf, page 9): '
 'fully connected or not, bias terms, forward pass, parameter count (solved in video 14b).',
 'Secondary (older exam, our answer in notes/exams_older.md): 2022 Moed B, Question 1 (file exams/67577_2022_2_2_1.pdf, page 3; the question is '
 'numbered 1 in the first of the three shuffled columns): a 5-5-5 network with sigmoid(ReLU) activations: outputs positive?, parameter counts (50 '
 "weights, or 60 with biases), 'can it be rewritten as a single linear layer?' (no), 'backpropagation finds the global optimum?' (no).",
 'Secondary (older exam): 2024 Moed B, Question 1 part 4 (exams/67577_2024_2_2_1.pdf, page 4): training a fully connected network with SGD and '
 'worrying about a local minimum; solved in video 14b. Also 2024 Moed B, Question 8 part 3 (page 13): name two hyper-parameters of training neural '
 'networks with GD (learning rate, batch size, number of epochs).',
 "The lecturer's 2026 exams ask about backpropagation (Moed A Question 4); the network itself is the setting. See this video (the backpropagation chapters) and video 14b.",
 '2026 Moed A, Question 4 (exams/IML_2026_Moed_A.pdf, page 6): fill the gradients A-J on a computation graph with *, +, +1 and 1/x nodes; '
 'official answer: exams/IML_2026_Moed_A_Answer.pdf, page 3 (solved step by step in video 14b).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2024 Moed B, Question 5 (exams/67577_2024_2_2_1.pdf, page 9): '
 "forward pass and 'the weight w2 is not updated' (dead ReLU) (video 14b)."]

RECITATION_PRACTICE = ['Recitation 7, slide 13: evaluate f(x) = ReLU(2 ReLU(x) - 4 ReLU(x - 0.5)) at x = 0, 0.25, 0.5, 0.75, 1 (answers 0, 0.5, 1, 0.5, 0) and prove it is '
 'not convex.',
 'Recitation 7, slide 13 (extension): choose weights so that the same two-ReLU construction gives a V-shaped (convex) function.',
 'Lecture 6, slides 21-25: show with your own numbers (W1, b1, W2, b2) that two stacked linear layers equal one, then insert a ReLU and find an '
 'input where the two models differ.',
 'Count the parameters of nn.Sequential(nn.Linear(28*28, 512), nn.ReLU(), nn.Linear(512, 512), nn.ReLU(), nn.Linear(512, 10)) (Recitation 6, slide '
 '44): 669,706.',
 'Lecture 6, slides 35-40: redo the scalar forward and backward pass with x0 = 1, y = 0, w1 = 1, b1 = 0, w2 = 3, b2 = 0 (answer in the open question '
 'above: gradient (9, 9, 3, 3)).',
 'Lecture 6, slide 44: count the layer boxes of the naive method for L = 5 and L = 10 (10 and 45).',
 'Recitation 7, slide 21: write the four gradients dN/dtheta_k for four composed layers and mark the shared factors.',
 'Recitation 7, slides 23-25: backprop by hand with matrices (we do it in video 14b); then try the alternative input x = (2, -1), y = 0 from the '
 'notes.']

CHEATSHEET = ['Linear stack collapses: W2 (W1 x + b1) + b2 = (W2 W1) x + (W2 b1 + b2). Need a non-linearity s between layers.',
 'Layer pair: z1 = W1 x + b1, x1 = s(z1), o = W2 x1 + b2. s is applied entrywise and has no parameters.',
 'ReLU(z) = max(0, z); sigmoid = 1/(1+e^-z); tanh; LeakyReLU = z if z > 0 else alpha z. ReLU: cheap, gradient 1 for z > 0 and 0 for z <= 0, sparse.',
 'Two ReLUs build a V: h1 = max(-lon-lat, 0), h2 = max(lon-lat, 0), o = 1 - 10(h1 + h2). One ReLU per line of the V.',
 'Fully connected net with L linear layers: z_l = W_l x_(l-1) + b_l, x_l = s(z_l), o = W_L x_(L-1) + b_L (no activation at the end). Hidden layers = '
 'L - 1.',
 'Parameters = sum over layers of (rows x columns + rows). Sizes 3-4-4-1: 12+4 + 16+4 + 4+1 = 41. Sequential 784-100-50-10: 84,060.',
 'The loss is NON-convex: local minima and saddle points, no global guarantee. SGD noise and momentum help. Challenges: compute (GPU), '
 'non-convexity, overfitting.',
 'Chain rule: o = f(z), z = g(x) gives do/dx = do/dz x dz/dx. Example o = z^2, z = x^3: 2z x 3x^2 = 6x^5.',
 'Local derivatives: loss L = (o-y)^2/2: dL/do = o - y. ReLU x = max(0,z): dx/dz = 1(z > 0). Linear z = wx + b: dz/dx = w, dz/dw = x, dz/db = 1.',
 'Worked example (x0 = 2, y = 3, w1 = 2, b1 = -1, w2 = 2, b2 = -1): z1 = 3, x1 = 3, o = 5, L = 2. Gradients: dL/dw2 = 6, dL/db2 = 2, dL/dx1 = 4, '
 'dL/dz1 = 4, dL/dw1 = 8, dL/db1 = 4.',
 'A ReLU with z <= 0 gives local derivative 0: nothing flows back, the weights before it get gradient 0 (dead ReLU).',
 'Naive: one chain per weight, L(L-1)/2 boxes = O(L^2) (4,950 for L = 100). Backprop: delta_L = o - y, delta_j = delta_(j+1) w_(j+1) 1(z_j>0), '
 'dL/dw_j = delta_j x_(j-1), dL/db_j = delta_j: O(L).',
 'Matrix form: delta_j = (W_(j+1)^T delta_(j+1)) elementwise 1(z_j > 0); dL/dW_j = delta_j x_(j-1)^T (outer product, shape of W_j); dL/db_j = '
 'delta_j.',
 "Backprop works for any differentiable activation (replace the indicator by s'(z)); it only COMPUTES gradients, SGD then updates: theta <- theta - "
 'alpha grad.']

FLASHCARDS = [{'front': 'Why are two stacked linear layers no more powerful than one?',
  'back': "W2 (W1 x + b1) + b2 = (W2 W1) x + (W2 b1 + b2): one linear layer with W' = W2 W1 and b' = W2 b1 + b2.",
  'exam': True},
 {'front': 'Define ReLU and its gradient.',
  'back': 'ReLU(z) = max(0, z). Gradient 1 if z > 0 and 0 otherwise (the indicator I(z > 0)).',
  'exam': True},
 {'front': 'How can two ReLU units build a V-shaped region?',
  'back': 'One ReLU unit per line of the V: h1 = max(-lon-lat, 0), h2 = max(lon-lat, 0); o = 1 - 10(h1 + h2) is positive only where both are 0 '
          '(inside the V).',
  'exam': False},
 {'front': 'Write a network with two hidden layers.',
  'back': 'f(x) = W3 max(W2 max(W1 x + b1, 0) + b2, 0) + b3, theta = [W1, W2, W3, b1, b2, b3].',
  'exam': False},
 {'front': 'Which layer has no activation, and how many hidden layers are there?',
  'back': 'The last (output) linear layer has no activation. #hidden layers = #linear layers - 1.',
  'exam': True},
 {'front': 'Parameter count of a layer with n_in inputs and n_out outputs?',
  'back': 'n_out x n_in weights + n_out biases. For sizes 3-4-4-1: (12+4) + (16+4) + (4+1) = 41.',
  'exam': True},
 {'front': 'Depth vs width?',
  'back': 'Depth = number of hidden layers. Width = neurons in a hidden layer = number of rows of W. Both are hyper-parameters; more means more '
          'expressive and more overfitting risk.',
  'exam': False},
 {'front': 'How is a neural network trained?',
  'back': 'Loss on the output (1/2||o-y||^2 or softmax cross-entropy) and SGD on all weights and biases: theta <- theta - alpha * grad L(theta).',
  'exam': False},
 {'front': 'Is the loss of a neural network convex?',
  'back': 'Usually not (even two ReLUs give a non-convex hat). SGD may end in a local minimum or saddle point: no global-optimum guarantee.',
  'exam': True},
 {'front': 'Three challenges of neural networks?',
  'back': 'Many calculations (use GPUs), non-convex optimization (hard), too expressive (can overfit).',
  'exam': False},
 {'front': 'State the chain rule.',
  'back': 'o = f(z), z = g(x): do/dx = (do/dz)(dz/dx): the product of the local derivatives. Example o = z^2, z = x^3: 2z x 3x^2 = 6x^5.',
  'exam': False},
 {'front': 'The four local derivative rules of the scalar network?',
  'back': 'Loss (o-y)^2/2: o - y. ReLU: 1(z > 0). Linear z = wx + b: dz/dx = w, dz/dw = x, dz/db = 1.',
  'exam': True},
 {'front': 'What does the forward pass store, and why?',
  'back': 'Every intermediate value (x0, z1, x1, o...). The local derivatives of the backward pass need them (for example x1 for dL/dw2, z1 > 0 for '
          'the ReLU).',
  'exam': True},
 {'front': 'How do you run the backward pass?',
  'back': 'Start with dL/dL = 1. At every box: new gradient = gradient so far x local derivative, moving from the loss back to the inputs and '
          'parameters.',
  'exam': True},
 {'front': 'Backward pass for the lecture example (x0 = 2, y = 3, w1 = 2, b1 = -1, w2 = 2, b2 = -1)?',
  'back': 'z1 = 3, x1 = 3, o = 5, L = 2. dL/do = 2, dL/dw2 = 6, dL/db2 = 2, dL/dx1 = 4, dL/dz1 = 4, dL/dw1 = 8, dL/db1 = 4.',
  'exam': True},
 {'front': 'What does a dead ReLU do to the gradient?',
  'back': 'If z <= 0, dx/dz = 0, so the gradient stops: weights and biases before it get gradient 0 and are not updated for this input.',
  'exam': True},
 {'front': 'Why is the naive gradient computation O(L^2)?',
  'back': 'One chain per weight, and the layer boxes are recomputed in each chain: 0 + 1 + ... + (L-1) = L(L-1)/2 boxes (4,950 for L = 100).',
  'exam': True},
 {'front': 'Write the backprop trick with the error signal delta.',
  'back': 'delta_L = o - y; delta_j = delta_(j+1) w_(j+1) 1(z_j > 0); dL/dw_j = delta_j x_(j-1); dL/db_j = delta_j. Cost O(L).',
  'exam': True},
 {'front': 'Matrix form of backprop?',
  'back': 'delta_j = (W_(j+1)^T delta_(j+1)) elementwise 1(z_j > 0); dL/dW_j = delta_j x_(j-1)^T (outer product, shape of W_j); dL/db_j = delta_j.',
  'exam': False},
 {'front': 'A step with a too-large learning rate: what can happen?',
  'back': 'The update overshoots and the loss goes UP (lecture example: alpha = 0.1 gives loss 3.92 instead of 2; alpha = 0.01 gives about 0.997).',
  'exam': False}]

