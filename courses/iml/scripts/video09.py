from engine import *
import math, random
import numpy as np
from PIL import Image, ImageDraw

L4 = "Lecturs/iml_2026_27_week04_student.pdf"
R2 = "Recitations/Recitation 2 - Convexity, KNN, KMeans.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"
VIDEO = {
    "id": "v09-linear-models-gradient-descent",
    "number": 9,
    "lecture": 4,
    "lecture_title": "Linear models and gradient descent",
    "title": "Linear models, convexity and gradient descent",
    "subtitle": "Linear classifiers and the bias trick, the VC dimension d+1 of lines, convex sets and functions, and gradient descent by hand",
    "source": "Week 4, slides 14-35",
    "recitation": "Recitation 2, slides 5-12 (convexity); Recitation 5 (gradient descent)",
}


C1, C0 = CYAN, PINK          # label 1 (sick) / label 0 (healthy)
PANEL = PANEL2
SHADE = PALE_TE


# ======================================================================
# generic drawing helpers
# ======================================================================
def dot(d, c, lab, r=18, fs=22):
    x, y = c
    if lab == 1:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
        center_text(d, x, y - 1, "1", fs, BG, True)
    elif lab == 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)
        center_text(d, x, y - 1, "0", fs, C0, True)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)


def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0:
        return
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


class Plot:
    """A rectangle on the canvas with a data window; maps data coordinates to pixels."""
    def __init__(s, rect, xr, yr):
        s.r, s.xr, s.yr = rect, xr, yr

    def px(s, x):
        x0, y0, x1, y1 = s.r
        return x0 + (x - s.xr[0]) / (s.xr[1] - s.xr[0]) * (x1 - x0)

    def py(s, y):
        x0, y0, x1, y1 = s.r
        return y1 - (y - s.yr[0]) / (s.yr[1] - s.yr[0]) * (y1 - y0)

    def P(s, x, y):
        return (s.px(x), s.py(y))

    def frame(s, d, xt=(), yt=(), xl=None, yl=None, fs=24, fill=PANEL, tickfmt=None):
        x0, y0, x1, y1 = s.r
        d.rounded_rectangle(s.r, radius=14, fill=fill, outline=EDGE, width=2)
        for t in xt:
            d.line([(s.px(t), y1), (s.px(t), y1 + 8)], fill=GREY, width=2)
            center_text(d, s.px(t), y1 + 28, tickfmt(t) if tickfmt else f"{t:g}", fs, GREY)
        for t in yt:
            d.line([(x0 - 8, s.py(t)), (x0, s.py(t))], fill=GREY, width=2)
            center_text(d, x0 - 34, s.py(t), tickfmt(t) if tickfmt else f"{t:g}", fs, GREY)
        if xl:
            center_text(d, (x0 + x1) / 2, y1 + 62, xl, fs + 2, GREY)
        if yl:
            center_text(d, x0 + 10, y0 - 22, yl, fs + 2, GREY)

    def curve(s, d, f, color=CYAN, width=5, lo=None, hi=None, n=300):
        lo = s.xr[0] if lo is None else lo
        hi = s.xr[1] if hi is None else hi
        run = []
        for i in range(n + 1):
            x = lo + (hi - lo) * i / n
            y = f(x)
            if s.yr[0] - 1e-9 <= y <= s.yr[1] + 1e-9:
                run.append(s.P(x, y))
            else:
                if len(run) > 1:
                    d.line(run, fill=color, width=width, joint="curve")
                run = []
        if len(run) > 1:
            d.line(run, fill=color, width=width, joint="curve")

    def pt(s, d, x, y, color=ORANGE, r=12, ring=False):
        cx, cy = s.P(x, y)
        if ring:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=PANEL, outline=color, width=4)
        else:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=INK, width=2)

    def seg(s, d, p, q, color=ORANGE, width=4, dash=False):
        a, b = s.P(*p), s.P(*q)
        if dash:
            dashed(d, a, b, color, width)
        else:
            d.line([a, b], fill=color, width=width)


def line_ends(a, b, c, xr, yr):
    """End points of the line a*x + b*y = c clipped to the window."""
    pts = []
    if abs(b) > 1e-9:
        for x in xr:
            y = (c - a * x) / b
            if yr[0] - 1e-9 <= y <= yr[1] + 1e-9:
                pts.append((x, y))
    if abs(a) > 1e-9:
        for y in yr:
            x = (c - b * y) / a
            if xr[0] - 1e-9 <= x <= xr[1] + 1e-9:
                pts.append((x, y))
    best = None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dd = math.dist(pts[i], pts[j])
            if best is None or dd > best[0]:
                best = (dd, pts[i], pts[j])
    return None if best is None else (best[1], best[2])


def shade_half(im, plot, a, b, c, pos_col, neg_col):
    """Colour both sides of the line a*x + b*y = c inside the plot rectangle."""
    x0, y0, x1, y1 = [int(v) for v in plot.r]
    w, h = x1 - x0, y1 - y0
    Xs, Ys = np.meshgrid(np.arange(w), np.arange(h))
    wx = plot.xr[0] + (Xs / w) * (plot.xr[1] - plot.xr[0])
    wy = plot.yr[1] - (Ys / h) * (plot.yr[1] - plot.yr[0])
    cond = a * wx + b * wy > c
    arr = np.where(cond[..., None], np.array(pos_col, dtype=np.uint8), np.array(neg_col, dtype=np.uint8)).astype(np.uint8)
    sub = Image.fromarray(arr)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    im.paste(sub, (x0, y0), mask)
    ImageDraw.Draw(im).rounded_rectangle(plot.r, radius=14, outline=EDGE, width=2)


def card(d, xy, title, body, color=CYAN, tsize=38, bsize=32, fill=CARD):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=fill, outline=color, width=3)
    d.text((x0 + 26, y0 + 18), title, font=font(tsize, True), fill=color)
    text_block(d, (x0 + 26, y0 + 18 + int(tsize * 1.5)), body, bsize, INK, maxw=(x1 - x0) - 52)


def mat(im, d, cx, cy, rows, size=60, cw=170, rh=84, col=INK):
    """Draw a matrix with square brackets, entries are LaTeX strings. Centre (cx, cy)."""
    R, C = len(rows), len(rows[0])
    w, h = cw * C, rh * R
    x0, y0 = cx - w / 2, cy - h / 2
    for sgn, bx in ((1, x0 + 8), (-1, x0 + w - 8)):
        d.line([(bx, y0), (bx, y0 + h)], fill=GREY, width=4)
        d.line([(bx, y0), (bx + sgn * 18, y0)], fill=GREY, width=4)
        d.line([(bx, y0 + h), (bx + sgn * 18, y0 + h)], fill=GREY, width=4)
    for i, r in enumerate(rows):
        for j, e in enumerate(r):
            formula(im, (x0 + cw * (j + 0.5), y0 + rh * (i + 0.5)), [(e, col)], size, "mm", maxw=cw - 30)
    return (x0, y0, x0 + w, y0 + h)


def wit_line(pts, labs):
    ones = [p for p, l in zip(pts, labs) if l == 1]
    zeros = [p for p, l in zip(pts, labs) if l == 0]
    if not zeros:
        return ("all1",)
    if not ones:
        return ("all0",)
    best = None
    for k in range(360):
        a = math.radians(k)
        n = (math.cos(a), math.sin(a))
        mx0 = max(n[0] * p[0] + n[1] * p[1] for p in zeros)
        mn1 = min(n[0] * p[0] + n[1] * p[1] for p in ones)
        if mn1 > mx0 and (best is None or mn1 - mx0 > best[0]):
            best = (mn1 - mx0, n, (mn1 + mx0) / 2)
    return None if best is None else ("line", best[1], best[2])


def line_panel(w, h, pts, labs, win=(-0.25, -0.25, 1.25, 1.25)):
    wit = wit_line(pts, labs)
    wx0, wy0, wx1, wy1 = win
    m = 26
    mp = lambda p: (m + (p[0] - wx0) / (wx1 - wx0) * (w - 2 * m), h - m - (p[1] - wy0) / (wy1 - wy0) * (h - 2 * m))
    if wit is not None and wit[0] == "line":
        Xs, Ys = np.meshgrid(np.arange(w), np.arange(h))
        wxs = wx0 + (Xs - m) / (w - 2 * m) * (wx1 - wx0)
        wys = wy0 + (h - m - Ys) / (h - 2 * m) * (wy1 - wy0)
        cond = wit[1][0] * wxs + wit[1][1] * wys > wit[2]
        arr = np.where(cond[..., None], np.array(SHADE, dtype=np.uint8), np.array(PANEL, dtype=np.uint8)).astype(np.uint8)
        sub = Image.fromarray(arr)
    elif wit is not None and wit[0] == "all1":
        sub = Image.new("RGB", (w, h), SHADE)
    else:
        sub = Image.new("RGB", (w, h), PANEL)
    sd = ImageDraw.Draw(sub)
    if wit is not None and wit[0] == "line":
        n, b = wit[1], wit[2]
        c = (n[0] * b, n[1] * b)
        t = (-n[1], n[0])
        sd.line([mp((c[0] - 5 * t[0], c[1] - 5 * t[1])), mp((c[0] + 5 * t[0], c[1] + 5 * t[1]))], fill=ORANGE, width=4)
    for p, l in zip(pts, labs):
        dot(sd, mp(p), l, 15, 19)
    if wit is None:
        sd.line([(w - 80, h - 70), (w - 22, h - 22)], fill=RED, width=7)
        sd.line([(w - 80, h - 22), (w - 22, h - 70)], fill=RED, width=7)
    return sub, wit is not None


def paste_panel(im, rect, sub, ok):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    im.paste(sub, (x0, y0), mask)
    ImageDraw.Draw(im).rounded_rectangle(rect, radius=14, outline=(GREEN if ok else RED), width=4)


def layout(n, cols, x0=100, x1=W - 100, top=230, ph=300, gap=20):
    pw = (x1 - x0 - (cols - 1) * gap) // cols
    rects = []
    for i in range(n):
        r, c = divmod(i, cols)
        rects.append((x0 + c * (pw + gap), top + r * (ph + gap), x0 + c * (pw + gap) + pw, top + r * (ph + gap) + ph))
    return rects


def sdot(d, c, s, r=18, fs=26):
    """Signed point: s = +1 (cyan, filled) or -1 (pink ring)."""
    x, y = c
    if s > 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
        center_text(d, x, y - 1, "+", fs, BG, True)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)
        center_text(d, x, y - 2, "-", fs, C0, True)


def side_text(d, lines, x=1180, y=230, w=660, size=34, color=INK, title=None, tcolor=ORANGE):
    """A card on the right with a title and wrapped lines."""
    if title:
        d.text((x, y), title, font=font(size + 4, True), fill=tcolor)
        y += int((size + 4) * 1.5)
    for ln in lines:
        y = text_block(d, (x, y), ln, size, color, maxw=w) + 12
    return y


# ======================================================================
# diagrams: part a
# ======================================================================
def p_roadmap(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE),
                 color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Video 8 (last time)", "Trees and committees. A tree asks one feature at a time, so its cuts are vertical or horizontal.", CYAN),
                 ("This video", "Linear models: one oblique line. Can we learn them (VC dimension)? And what is a convex function?", ORANGE),
                 ("Part b (next)", "How do we FIND the best line? Gradient descent: take small steps downhill.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1:
                arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p


def diag_points():
    rnd = random.Random(7)
    A, B = [], []
    while len(A) < 14 or len(B) < 14:
        x, y = rnd.uniform(0.3, 9.7), rnd.uniform(0.3, 9.7)
        if y > x + 1.0 and len(A) < 14:
            A.append((x, y))
        elif y < x - 1.0 and len(B) < 14:
            B.append((x, y))
    return A, B


def p_diag(step):
    A, B = diag_points()
    def p(d, im):
        pl = Plot((120, 200, 1020, 930), (0, 10), (0, 10))
        pl.frame(d, xl="feature 1", yl="feature 2")
        for x, y in A:
            dot(d, pl.P(x, y), 1, 14, 17)
        for x, y in B:
            dot(d, pl.P(x, y), 0, 14, 17)
        if step >= 1:
            pts = [(0, 1)]
            for k in range(5):
                pts += [(2 * k + 2, 2 * k + 1), (2 * k + 2, 2 * k + 3)]
            pts = pts[:-1]
            d.line([pl.P(*q) for q in pts], fill=RED, width=6, joint="curve")
        if step >= 2:
            pl.seg(d, (0, 0), (10, 10), GREEN, 7)
        if step == 0:
            side_text(d, ["Two classes with a diagonal gap between them.", "Class 1 (cyan) sits above, class 0 (pink) below."], title="The data")
        if step == 1:
            side_text(d, ["A decision tree cuts along one feature at a time.", "Its boundary is a staircase of vertical and horizontal pieces.",
                          "One diagonal edge costs many small cuts."], title="Axis aligned (a tree)", tcolor=RED)
        if step == 2:
            side_text(d, ["One straight, tilted line does the job.", "It is called oblique: not parallel to an axis.",
                          "That is a linear decision rule."], title="Oblique (a linear rule)", tcolor=GREEN)
    return p


def p_halfplane(step):
    def p(d, im):
        pl = Plot((120, 200, 1020, 930), (0, 10), (0, 10))
        if step >= 1:
            shade_half(im, pl, -1, 1, 0, PALE_TE, PALE_RE)
        else:
            pl.frame(d, xl="feature 1", yl="feature 2")
        pl.seg(d, (0, 0), (10, 10), ORANGE, 6)
        if step >= 1:
            center_text(d, *pl.P(2.6, 7.6), "class 1\nw.x + b > 0", 34, CYAN, True)
            center_text(d, *pl.P(7.2, 2.4), "class 0\nw.x + b < 0", 34, PINK, True)
        center_text(d, *pl.P(5.0, 9.45), "boundary: w.x + b = 0", 30, ORANGE, True)
        if step >= 2:
            arrow(d, pl.P(5, 5), pl.P(3.4, 6.6), GREEN, 7, 26)
            center_text(d, *pl.P(2.9, 5.7), "w", 40, GREEN, True)
        if step >= 3:
            side_text(d, ["In 2D the boundary is a line.", "In 3D it is a plane.", "In d dimensions it is a hyperplane.",
                          "It splits the world into exactly two halves."], title="Any number of features")
        elif step >= 2:
            side_text(d, ["The arrow w is perpendicular to the boundary.", "It points toward the class 1 side.",
                          "The bias b slides the line without turning it."], title="The weight vector w")
        elif step >= 1:
            side_text(d, ["Every point is on one side or the other.", "The sign of w.x + b says which side."], title="Two half-planes")
        else:
            side_text(d, ["All points where w.x + b equals zero form a line."], title="The boundary")
    return p


def p_rules(step):
    def p(d, im):
        pl = Plot((150, 200, 1110, 930), (34, 41), (0, 22))
        pl.frame(d, xt=range(34, 42), yt=range(0, 21, 5), xl="temperature t", yl="coughs per minute c")
        if step >= 1:
            pl.pt(d, 38, 0, ORANGE, 14)
            center_text(d, *pl.P(38.9, 1.8), "rule 1: t = 38", 28, ORANGE, True)
        if step >= 2:
            pl.pt(d, 36, 10, ORANGE, 14)
            center_text(d, *pl.P(38.6, 10.2), "<- rule 2: c = 10 at t = 36", 28, ORANGE, True)
        if step >= 3:
            a, b = line_ends(5, 1, 190, pl.xr, pl.yr)
            pl.seg(d, a, b, GREEN, 6)
            center_text(d, *pl.P(36.2, 17.6), "w0 + w1 t + w2 c = 0", 30, GREEN, True)
        if step == 0:
            side_text(d, ["Predict pneumonia (sick = 1) from two numbers:", "temperature t and coughs per minute c.",
                          "A doctor gives two rules of thumb."], title="The setting", w=640)
        if step == 1:
            side_text(d, ["Rule 1: if t is above 38, the patient is sick, even with no cough (c = 0).",
                          "So the boundary must pass through the point (38, 0)."], title="Rule 1", w=640)
        if step == 2:
            side_text(d, ["Rule 2: if c is above 10, the patient is sick, even with a normal temperature of 36.",
                          "So the boundary must also pass through (36, 10)."], title="Rule 2", w=640)
        if step == 3:
            side_text(d, ["A straight line through both points is a linear rule with w.x = w0 + w1 t + w2 c.",
                          "Next: find the weights."], title="One line for both rules", w=640)
    return p


def p_reading(step):
    def p(d, im):
        pl = Plot((150, 200, 1110, 930), (34, 41), (0, 22))
        shade_half(im, pl, 1, 0.2, 38, PALE_TE, PALE_RE)
        for t in range(34, 42):
            d.line([(pl.px(t), pl.r[3]), (pl.px(t), pl.r[3] + 8)], fill=GREY, width=2)
            center_text(d, pl.px(t), pl.r[3] + 28, str(t), 24, GREY)
        for c in range(0, 21, 5):
            d.line([(pl.r[0] - 8, pl.py(c)), (pl.r[0], pl.py(c))], fill=GREY, width=2)
            center_text(d, pl.r[0] - 34, pl.py(c), str(c), 24, GREY)
        center_text(d, 630, pl.r[3] + 62, "temperature t", 26, GREY)
        a, b = line_ends(1, 0.2, 38, pl.xr, pl.yr)
        pl.seg(d, a, b, ORANGE, 6)
        center_text(d, *pl.P(39.2, 15.5), "sick:  w.x > 0", 34, CYAN, True)
        center_text(d, *pl.P(35.5, 5.2), "healthy:  w.x < 0", 34, PINK, True)
        center_text(d, *pl.P(36.3, 19.8), "-38 + t + 0.2 c = 0", 28, ORANGE, True)
        pl.pt(d, 38, 0, ORANGE, 11, True)
        if step >= 1:
            pl.pt(d, 37, 8, CYAN, 15)
            center_text(d, *pl.P(37.0, 9.9), "(37, 8):  0.6 > 0", 28, CYAN, True)
        if step >= 2:
            pl.pt(d, 37, 0, PINK, 15)
            center_text(d, *pl.P(35.9, 1.6), "(37, 0):  -1 < 0", 28, PINK, True)
        if step >= 3:
            pl.pt(d, 36, 10, ORANGE, 11, True)
            center_text(d, *pl.P(35.0, 8.6), "(36, 10)\nexactly 0", 28, ORANGE, True)
        if step == 0:
            side_text(d, ["The weights w = [-38, 1, 0.2] give the rule", "w.x = -38 + t + 0.2 c.", "Sick side is above the line."], title="Reading the rule", w=640)
        if step == 1:
            side_text(d, ["Patient (37, 8):", "-38 + 37 + 0.2 x 8", "= -38 + 37 + 1.6 = 0.6", "0.6 is above zero: sick."], title="First patient", w=640)
        if step == 2:
            side_text(d, ["Patient (37, 0):", "-38 + 37 + 0.2 x 0", "= -1", "-1 is below zero: healthy."], title="Second patient", w=640, tcolor=PINK)
        if step == 3:
            side_text(d, ["Rule 2's point (36, 10) gives -38 + 36 + 2 = 0 exactly.", "A point on the boundary is not above zero, so with a strict > 0 rule it is called healthy."],
                      title="A point on the line", w=640)
    return p


def p_quadrant(step):
    sick = [(36.5, 10.5), (40.5, 20.5), (38, 14), (39.5, 12), (37.5, 18), (40.5, 11)]
    heal = [(35.9, 20.5), (40.5, 9.5), (34.8, 6), (35.2, 14), (36.5, 3), (38.5, 5), (34.5, 19), (39.5, 2)]
    def p(d, im):
        pl = Plot((150, 200, 1110, 930), (34, 41), (0, 22))
        pl.frame(d, xt=range(34, 42), yt=range(0, 21, 5), xl="temperature t", yl="coughs per minute c")
        for x, y in sick:
            dot(d, pl.P(x, y), 1, 14, 17)
        for x, y in heal:
            dot(d, pl.P(x, y), 0, 14, 17)
        if step >= 1:
            pl.seg(d, (36, 10), (36, 22), RED, 5)
            pl.seg(d, (36, 10), (41, 10), RED, 5)
        if step >= 2:
            pl.seg(d, (36.5, 10.5), (40.5, 20.5), ORANGE, 4, True)
            pl.seg(d, (35.9, 20.5), (40.5, 9.5), ORANGE, 4, True)
        if step == 0:
            side_text(d, ["Suppose a patient is sick only when t is above 36 AND c is above 10.", "Healthy patients form an L-shape around that corner."], title="A different world", w=640)
        if step == 1:
            side_text(d, ["A tree handles it with two cuts: t above 36, then c above 10.", "It is axis aligned, and the data is too."], title="The tree wins", w=640, tcolor=RED)
        if step == 2:
            side_text(d, ["Join two sick points, and join two healthy points: the segments cross.", "A half-plane holding both sick points holds their segment, and the same for the healthy ones. The crossing point would need both labels.",
                          "No line works."], title="The line loses", w=640, tcolor=GREEN)
    return p


def p_shatter3(upto):
    pts = [(0.15, 0.2), (0.85, 0.3), (0.45, 0.85)]
    import itertools
    labs = list(itertools.product((0, 1), repeat=3))
    rects = layout(8, 4, top=240, ph=300)
    def p(d, im):
        dot(d, (118, 190), 1, 15, 20); d.text((144, 174), "label 1", font=font(26), fill=INK)
        dot(d, (300, 190), 0, 15, 20); d.text((326, 174), "label 0", font=font(26), fill=INK)
        d.text((520, 174), "orange line = a line that makes this labeling", font=font(26), fill=ORANGE)
        for i, (lab, r) in enumerate(zip(labs, rects)):
            if i >= upto:
                break
            sub, ok = line_panel(r[2] - r[0], r[3] - r[1], pts, lab)
            assert ok
            paste_panel(im, r, sub, ok)
        caption_box(d, "Three points not on a line: all 2^3 = 8 labelings work. Lines in the plane shatter 3 points.")
    return p


def p_four_fail(step):
    cases = [
        ([(0.2, 0.2), (0.8, 0.8), (0.8, 0.2), (0.2, 0.8)], (1, 1, 0, 0), "Corners of a square, diagonals share a label: the two segments cross."),
        ([(0.1, 0.1), (0.9, 0.15), (0.5, 0.9), (0.5, 0.35)], (1, 1, 1, 0), "One point inside the triangle of the others: the inside point cannot be cut off."),
        ([(0.1, 0.45), (0.5, 0.45), (0.9, 0.45), (0.5, 0.9)], (1, 0, 1, 0), "Three points on one line labeled 1, 0, 1: a line cannot do that."),
    ]
    rects = layout(3, 3, top=250, ph=520, gap=30)
    def p(d, im):
        dot(d, (118, 190), 1, 15, 20); d.text((144, 174), "label 1", font=font(26), fill=INK)
        dot(d, (300, 190), 0, 15, 20); d.text((326, 174), "label 0", font=font(26), fill=INK)
        d.text((520, 174), "red frame = no line produces this labeling", font=font(26), fill=RED)
        for i, ((pts, lab, cap), r) in enumerate(zip(cases, rects)):
            if i >= step:
                break
            sub, ok = line_panel(r[2] - r[0], r[3] - r[1], pts, lab)
            assert not ok
            paste_panel(im, r, sub, ok)
            text_block(d, (r[0], r[3] + 14), cap, 30, INK, maxw=r[2] - r[0])
    return p


def p_lower(step):
    def p(d, im):
        pl = Plot((150, 200, 960, 920), (-1, 2), (-1, 2))
        if step >= 2:
            shade_half(im, pl, -2, 2, -1, PALE_TE, PALE_RE)
        else:
            pl.frame(d, xt=[-1, 0, 1, 2], yt=[-1, 0, 1, 2])
        for t in (-1, 0, 1, 2):
            if step >= 2:
                d.line([(pl.px(t), pl.r[3]), (pl.px(t), pl.r[3] + 8)], fill=GREY, width=2)
                center_text(d, pl.px(t), pl.r[3] + 28, str(t), 24, GREY)
                d.line([(pl.r[0] - 8, pl.py(t)), (pl.r[0], pl.py(t))], fill=GREY, width=2)
                center_text(d, pl.r[0] - 34, pl.py(t), str(t), 24, GREY)
        if step >= 2:
            a, b = line_ends(-2, 2, -1, pl.xr, pl.yr)
            pl.seg(d, a, b, ORANGE, 6)
        pts = [("x0 = (0,0)", (0, 0), 1), ("x1 = (1,0)", (1, 0), -1), ("x2 = (0,1)", (0, 1), 1)]
        for name, (x, y), s in pts:
            c = pl.P(x, y)
            if step >= 1:
                sdot(d, c, s, 20, 30)
            else:
                dot(d, c, None, 16)
            center_text(d, c[0] + 100, c[1] - 36, name, 28, INK)
        if step == 0:
            side_text(d, ["Take d + 1 points: the origin x0 = 0 and the unit vectors x1 = e1, ..., xd = ed.", "Here d = 2: the points (0,0), (1,0), (0,1)."], title="A set to shatter", w=660, x=1040)
        if step == 1:
            side_text(d, ["Pick any labels y0, y1, y2, each +1 or -1.", "Example: y0 = +1, y1 = -1, y2 = +1."], title="Any labeling", w=660, x=1040)
        if step == 2:
            side_text(d, ["Recipe: b = y0 and wi = 2 yi.", "So b = 1, w1 = -2, w2 = 2.", "The line -2 x1 + 2 x2 + 1 = 0 puts +, -, + on the right sides."], title="The line", w=660, x=1040)
    return p


def p_radon(case, step):
    def p(d, im):
        pl = Plot((150, 200, 960, 920), (0, 10), (0, 10))
        pl.frame(d)
        if case == 1:
            A = [(2, 2), (8, 8)]; B = [(8, 2), (2, 8)]; z = (5, 5)
        else:
            A = [(1.5, 1.5), (8.5, 2), (5, 8.5)]; B = [(5, 4)]; z = (5, 4)
        if step >= 1:
            if case == 1:
                pl.seg(d, A[0], A[1], CYAN, 7)
                pl.seg(d, B[0], B[1], PINK, 7)
            else:
                d.polygon([pl.P(*q) for q in A], fill=PALE_TE, outline=CYAN)
                d.line([pl.P(*q) for q in A] + [pl.P(*A[0])], fill=CYAN, width=6)
        for q in A:
            sdot(d, pl.P(*q), 1, 18, 26)
        for q in B:
            sdot(d, pl.P(*q), -1, 18, 26)
        if step >= 2:
            c = pl.P(*z)
            d.ellipse([c[0] - 14, c[1] - 14, c[0] + 14, c[1] + 14], fill=ORANGE, outline=INK, width=3)
            center_text(d, c[0] + 60, c[1] - 30, "z", 40, ORANGE, True)
        if case == 1:
            ttl = "Four corners, A = diagonal 1 (+), B = diagonal 2 (-)"
        else:
            ttl = "Triangle A (+), the inside point is B (-)"
        if step == 0:
            side_text(d, [ttl, "Split the points into two groups A and B."], title="Split the points", w=660, x=1040)
        if step == 1:
            side_text(d, ["The convex hull of a group is everything between its points: a segment for two points, a filled triangle for three.", "Label group A with +1 and group B with -1."],
                      title="Convex hulls", w=660, x=1040)
        if step == 2:
            side_text(d, ["The two hulls share the point z.", "A half-plane with A on its + side contains the whole hull of A, so z is on the + side.",
                          "The same half-plane has B on the - side, so z is also on the - side. Contradiction."], title="The shared point z", w=660, x=1040, tcolor=RED)
    return p


def p_sepfig(step):
    def p(d, im):
        r1, r2 = (120, 230, 900, 830), (1020, 230, 1800, 830)
        p1, p2 = Plot(r1, (0, 10), (0, 10)), Plot(r2, (-5, 5), (-5, 5))
        p1.frame(d); p2.frame(d)
        center_text(d, 510, 190, "A: linearly separable", 36, GREEN, True)
        for q in [(1.5, 6), (3, 8.5), (2, 4.2), (4.5, 7.5), (6, 9), (7, 3), (8.5, 5), (5, 2), (9, 7), (8, 1.5)]:
            dot(d, p1.P(*q), 1 if q[1] > q[0] else 0, 14, 17)
        p1.seg(d, (0, 0), (10, 10), ORANGE, 4, True)
        if step >= 1:
            center_text(d, 1410, 190, "B: not linearly separable", 36, RED, True)
            cx, cy = p2.P(0, 0)
            rr = p2.px(2.4) - p2.px(0)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=ORANGE, width=4)
            for k in range(8):
                a = k * math.pi / 4 + 0.2
                dot(d, p2.P(1.4 * math.cos(a), 1.4 * math.sin(a)), 0, 14, 17)
            dot(d, p2.P(0, 0), 0, 14, 17)
            for k in range(12):
                a = k * math.pi / 6
                dot(d, p2.P(3.7 * math.cos(a), 3.7 * math.sin(a)), 1, 14, 17)
        else:
            center_text(d, 1410, 530, "(figure B next)", 30, DIM)
        caption_box(d, "A line cannot cut a circle out of its surroundings. A simple linear class has limited expressivity." if step >= 1 else
                    "Linearly separable: some line puts every class 1 point on one side and every class 0 point on the other.")
    return p


def p_convexnon(step):
    g = lambda x: (x * x - 1) ** 2 - 0.5 * x
    xs = [-1.7 + 3.4 * i / 2000 for i in range(2001)]
    lm = min([x for x in xs if x < 0], key=g)
    gm = min([x for x in xs if x > 0], key=g)
    def p(d, im):
        p1 = Plot((120, 230, 900, 830), (-2, 2), (-0.3, 4.6))
        p1.frame(d)
        center_text(d, 510, 190, "Convex", 38, GREEN, True)
        p1.curve(d, lambda x: x * x, CYAN)
        p1.pt(d, 0, 0, GREEN, 14)
        center_text(d, *p1.P(0, 1.0), "one bottom", 30, GREEN, True)
        if step >= 1:
            p2 = Plot((1020, 230, 1800, 830), (-1.7, 1.7), (-1.0, 4.6))
            p2.frame(d)
            center_text(d, 1410, 190, "Not convex", 38, RED, True)
            p2.curve(d, g, CYAN)
            p2.pt(d, lm, g(lm), ORANGE, 14)
            p2.pt(d, gm, g(gm), GREEN, 14)
            center_text(d, *p2.P(lm - 0.15, g(lm) + 1.1), "local\nminimum", 28, ORANGE, True)
            center_text(d, *p2.P(gm + 0.1, g(gm) + 1.5), "global\nminimum", 28, GREEN, True)
        caption_box(d, "A ball rolling downhill ends at the one bottom of a bowl, but with two valleys it can get stuck in the wrong one." if step >= 1
                    else "A convex function is a single bowl: one valley, one bottom.")
    return p


def p_chord(fn, a, b, xr, yr, step, texts, xt, yt, title_note=None, bad=False):
    xm = (a + b) / 2
    def p(d, im):
        pl = Plot((150, 200, 1110, 900), xr, yr)
        pl.frame(d, xt=xt, yt=yt)
        pl.curve(d, fn, CYAN)
        if step >= 1:
            pl.pt(d, a, fn(a), ORANGE, 12)
            pl.pt(d, b, fn(b), ORANGE, 12)
            pl.seg(d, (a, fn(a)), (b, fn(b)), (RED if bad else ORANGE), 5, True)
        if step >= 2:
            ch = (fn(a) + fn(b)) / 2
            pl.seg(d, (xm, fn(xm)), (xm, ch), GREY, 3, True)
            pl.pt(d, xm, fn(xm), CYAN, 13)
            pl.pt(d, xm, ch, (RED if bad else GREEN), 13)
        side_text(d, texts[min(step, len(texts) - 1)], title=title_note, w=640)
    return p


def p_sets(step):
    def p(d, im):
        d.ellipse([170, 300, 830, 740], fill=PALE_TE, outline=CYAN, width=4)
        center_text(d, 500, 230, "Convex set", 40, GREEN, True)
        xa, ya = (360, 480), (650, 600)
        d.line([xa, ya], fill=GREEN, width=6)
        for q, n in ((xa, "x"), (ya, "y")):
            d.ellipse([q[0] - 12, q[1] - 12, q[0] + 12, q[1] + 12], fill=ORANGE, outline=INK, width=2)
            center_text(d, q[0] - 24, q[1] - 26, n, 34, ORANGE, True)
        center_text(d, 500, 800, "the whole segment stays inside", 32, GREEN)
        if step >= 1:
            d.polygon([(1100, 330), (1250, 330), (1450, 560), (1650, 330), (1800, 330), (1520, 800), (1380, 800)], fill=PALE_RE, outline=PINK)
            d.line([(1100, 330), (1250, 330), (1450, 560), (1650, 330), (1800, 330), (1520, 800), (1380, 800), (1100, 330)], fill=PINK, width=4)
            center_text(d, 1450, 230, "Non-convex set", 40, RED, True)
            xa, ya = (1175, 340), (1725, 340)
            d.line([xa, (1257, 340)], fill=GREEN, width=6)
            d.line([(1257, 340), (1641, 340)], fill=RED, width=6)
            d.line([(1641, 340), ya], fill=GREEN, width=6)
            for q, n in ((xa, "x"), (ya, "y")):
                d.ellipse([q[0] - 12, q[1] - 12, q[0] + 12, q[1] + 12], fill=ORANGE, outline=INK, width=2)
                center_text(d, q[0], q[1] - 34, n, 34, ORANGE, True)
            center_text(d, 1450, 870, "part of the segment leaves the set", 32, RED)
    return p


def p_inter(step):
    from PIL import ImageChops
    def p(d, im):
        mA = Image.new("L", (W, H), 0); mB = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mA).ellipse([440, 330, 960, 850], fill=255)
        ImageDraw.Draw(mB).ellipse([860, 330, 1380, 850], fill=255)
        if step >= 1:
            lens = ImageChops.multiply(mA, mB)
            im.paste(Image.new("RGB", (W, H), PALE_OR), (0, 0), lens)
        d.ellipse([440, 330, 960, 850], outline=CYAN, width=5)
        d.ellipse([860, 330, 1380, 850], outline=PINK, width=5)
        center_text(d, 600, 590, "C1", 50, CYAN, True)
        center_text(d, 1240, 590, "C2", 50, PINK, True)
        if step >= 1:
            center_text(d, 910, 590, "C1 and C2", 30, ORANGE, True)
            side_text(d, ["The overlap of two convex sets is convex: a segment between two points of the overlap lies in C1 and in C2."], x=1420, y=380, w=420, size=30, title="Intersection", tcolor=ORANGE)
    return p


def p_commonfn(upto):
    cards = [
        (r"e^{ax}", "for every real number a", "second derivative a squared times e to the ax, never negative", CYAN),
        (r"x^{a}", "on x at least 0, for a at least 1 or a at most 0", "second derivative a(a-1) x^(a-2), never negative. For 0 < a < 1 (like the square root) it is concave, not convex.", TEAL),
        (r"T(x)=Ax+b", "an affine map", "convex, and also concave: a straight line is both.", GREEN),
        (r"\Vert x\Vert_p=\left(\sum_i |x_i|^p\right)^{1/p}", "the L p norm, for every p at least 1", "p = 1 sum of absolute values, p = 2 usual length. The slide forgot the absolute values. For p < 1 it is NOT convex.", PINK),
    ]
    rects = [(100, 200, 940, 540), (980, 200, 1820, 540), (100, 570, 940, 910), (980, 570, 1820, 910)]
    def p(d, im):
        for (f, t1, t2, col), r in list(zip(cards, rects))[:upto]:
            d.rounded_rectangle(r, radius=18, fill=CARD, outline=col, width=3)
            formula(im, (r[0] + 40, r[1] + 30), [(f, col)], 64, "lt", maxw=r[2] - r[0] - 80)
            y = text_block(d, (r[0] + 40, r[1] + 150), t1, 32, INK, True, maxw=r[2] - r[0] - 80)
            text_block(d, (r[0] + 40, y + 6), t2, 28, GREY, maxw=r[2] - r[0] - 80, spacing=1.2)
    return p


def p_closure(upto):
    cards = [
        (r"g=\sum_i \alpha_i f_i,\ \ \alpha_i\geq 0", "A non-negative combination of convex functions", "Example: x squared plus the absolute value of x. Each part is convex, so the sum is.", CYAN),
        (r"g(x)=\sup_i f_i(x)", "The supremum (upper envelope) of convex functions", "Example: the maximum of x1, ..., xd, or the maximum over i of |a_i . x|: each piece is a line.", TEAL),
        (r"h\circ g\ \ \ (h\ \mathrm{convex,\ non\text{-}decreasing})", "Composition with a convex, growing outer function", "Example: e to the power of the norm of x. The norm is convex, exp is convex and non-decreasing.", GREEN),
        (r"h(g_1(x),\dots,g_k(x))", "The same with k inner functions", "h convex and non-decreasing in each argument, every g_i convex.", PINK),
    ]
    rects = [(100, 200, 940, 540), (980, 200, 1820, 540), (100, 570, 940, 910), (980, 570, 1820, 910)]
    def p(d, im):
        for (f, t1, t2, col), r in list(zip(cards, rects))[:upto]:
            d.rounded_rectangle(r, radius=18, fill=CARD, outline=col, width=3)
            formula(im, (r[0] + 40, r[1] + 30), [(f, col)], 60, "lt", maxw=r[2] - r[0] - 80)
            y = text_block(d, (r[0] + 40, r[1] + 140), t1, 32, INK, True, maxw=r[2] - r[0] - 80)
            text_block(d, (r[0] + 40, y + 6), t2, 28, GREY, maxw=r[2] - r[0] - 80, spacing=1.2)
    return p


def p_tangent(step):
    def p(d, im):
        pl = Plot((150, 200, 1050, 900), (-3, 3), (-5, 9))
        pl.frame(d, xt=range(-3, 4), yt=[-4, 0, 4, 8])
        pl.curve(d, lambda x: x * x, CYAN)
        if step >= 1:
            pl.seg(d, (-3, -7), (3, 5), ORANGE, 5, True)
            pl.pt(d, 1, 1, ORANGE, 13)
            center_text(d, *pl.P(1.9, 0.0), "tangent at v = 1:\ny = 2x - 1", 28, ORANGE, True)
        if step >= 2:
            pl.pt(d, -1.5, 2.25, CYAN, 13)
            pl.pt(d, -1.5, -4, ORANGE, 13)
            pl.seg(d, (-1.5, -4), (-1.5, 2.25), GREY, 3, True)
            center_text(d, *pl.P(-2.2, 3.2), "f(u) = 2.25", 28, CYAN, True)
            center_text(d, *pl.P(-2.2, -4.5), "tangent: -4", 28, ORANGE, True)
        if step == 0:
            side_text(d, ["Take the convex function f(x) = x squared."], title="A convex function", w=640, x=1140)
        if step == 1:
            side_text(d, ["At the point v = 1 the tangent line is y = f(1) + f'(1)(x - 1) = 1 + 2(x - 1) = 2x - 1."], title="Its tangent", w=640, x=1140)
        if step == 2:
            side_text(d, ["At u = -1.5 the curve is at 2.25.", "The tangent is at 2(-1.5) - 1 = -4.", "The curve is above its tangent. For a convex function this holds everywhere."], title="Above the tangent", w=640, x=1140, tcolor=GREEN)
    return p


def p_hessian(step):
    def p(d, im):
        if step == 0:
            formula(im, (960, 270), r"f(x,y)=x^{2}+xy+3y^{2}", 80, "mm")
            formula(im, (960, 400), [(r"\nabla f=(\,2x+y,\ \ x+6y\,)", CYAN)], 66, "mm")
            formula(im, (560, 640), [(r"\nabla^{2} f=", INK)], 70, "mm")
            mat(im, d, 960, 640, [[r"2", r"1"], [r"1", r"6"]], 70, 150, 90, ORANGE)
            text_block(d, (1150, 560), "The Hessian holds every second partial derivative. Here it is a constant matrix.", 32, GREY, maxw=640)
            text_block(d, (160, 840), "d2f/dx2 = 2, d2f/dxdy = 1, d2f/dy2 = 6.", 34, INK, maxw=1600)
        if step == 1:
            formula(im, (960, 250), r"\lambda^{2}-8\lambda+11=0\ \ \Rightarrow\ \ \lambda=4\pm\sqrt{5}", 76, "mm", maxw=1600)
            text_block(d, (160, 360), "Eigenvalues: trace 2 + 6 = 8 and determinant 2 x 6 - 1 x 1 = 11, so the eigenvalues are 4 plus and minus the square root of 5.", 34, INK, maxw=1600)
            box(d, (300, 560, 960, 700), "4 + √5 = 6.24", fill=PALE_GR, outline=GREEN, size=42, color=GREEN, bold=True)
            box(d, (1000, 560, 1620, 700), "4 − √5 = 1.76", fill=PALE_GR, outline=GREEN, size=42, color=GREEN, bold=True)
            box(d, (300, 780, 1620, 900), "Both positive: the Hessian is positive definite, so f is convex (a bowl).", fill=PALE_OR, outline=ORANGE, size=40)
        if step == 2:
            formula(im, (560, 250), r"f=xy", 80, "mm")
            mat(im, d, 560, 460, [[r"0", r"1"], [r"1", r"0"]], 70, 150, 90, ORANGE)
            text_block(d, (220, 640), "Eigenvalues +1 and -1. One is negative, so xy is NOT convex. Along the direction (1, -1) the function is -t squared.", 32, INK, maxw=700)
            formula(im, (1400, 250), r"f=x^{2}+6y^{2}", 80, "mm")
            mat(im, d, 1400, 460, [[r"2", r"0"], [r"0", r"12"]], 70, 150, 90, ORANGE)
            text_block(d, (1060, 640), "Eigenvalues 2 and 12, both non-negative: this one IS convex.", 32, INK, maxw=700)
            caption_box(d, "Rule: convex if and only if the Hessian is positive semidefinite everywhere, i.e. all eigenvalues are at least 0.")
    return p


# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture four, video nine: linear models, shattering with lines, convex functions, and gradient descent. The course turns here from trees to the model family that the rest of the course is built on. We go slowly and draw every step. Gradient descent is also one of the most examined topics, and the lecturer recommended solving an example by hand, so we will run several, number by number.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "A decision tree cuts the world with vertical and horizontal lines. Many real boundaries are diagonal.",
        "A linear model uses ONE straight tilted line, plane or hyperplane.",
        "But a line has infinitely many versions. Can we still learn from a finite sample? (VC dimension)",
        "  And how do we find the best line? That needs a new idea: convex functions, and then gradient descent."]),
      "Here is the question for today. A decision tree cuts the space with vertical and horizontal lines, but many real boundaries are diagonal. A linear model uses one straight, tilted line instead. There are infinitely many lines, like the infinitely many thresholds of a stump. So first: can we still learn from a finite sample? The VC dimension will say yes. And second: how do we find the best line? Trying every line is hopeless. Instead we stand at a point, look at the slope, and take a small step downhill. That is gradient descent, and the key question is how big the step should be. First we need convex functions."),
    S(custom("Where we are", p_roadmap(2)),
      "Where are we? Last time, in video eight, we studied trees, which ask about one feature at a time. Now we enter the linear stage of the roadmap. Our running example is still the patient with a temperature, now with a second measurement, the cough rate."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/3): trees and their cuts", [
        "A decision tree asks a yes-or-no question about ONE feature at each node, like 'temperature below 38?'.",
        "So every cut is parallel to an axis: the regions are boxes (axis aligned).",
        "A hypothesis class H is the pool of rules we choose from. ERM picks the rule with the smallest training error.",
        "Trees are great when the data is axis aligned, and have a poor inductive bias when it is not."]),
      "First, trees from video seven. A decision tree asks a yes-or-no question about one feature at each node, such as: is the temperature below thirty-eight? Every cut is parallel to an axis, so the regions are boxes. We call that axis aligned. Recall that a hypothesis class, script H, is the pool of rules we choose from, and empirical risk minimization, ERM, picks the rule with the smallest training error. Trees are excellent when the data is axis aligned, and have a poor inductive bias when it is not.", chapter="What you need first"),
    S(bullets("What you need first (2/3): shattering and VC dimension", [
        "A set of d points is shattered by H if H can produce ALL 2^d labelings of it.",
        "VCdim(H) = the size of the largest set that H shatters.",
        "To prove VCdim = d: (1) some set of d points IS shattered, (2) NO set of d+1 points is.",
        "Fundamental theorem: finite VCdim means PAC learnable, with about (VCdim + log(1/delta)) / epsilon^2 examples."]),
      "Second, the VC dimension from video six. A set of d points is shattered by a class if the class can produce all two to the power of d labelings of it. The VC dimension is the size of the largest set the class can shatter. To prove it equals d, show that some set of d points is shattered, and that no set of d plus one points is. The fundamental theorem says that a finite VC dimension means the class is PAC learnable, with a number of examples that grows like the VC dimension plus the log of one over delta, divided by epsilon squared."),
]
SCENES += derivation_steps("What you need first (3/3): the dot product", [
    (r"\mathbf{w}\cdot\mathbf{x}=\sum_{i=1}^{d} w_i\,x_i=w_1x_1+w_2x_2+\dots+w_dx_d", "multiply matching entries, then add",
     "Third, the dot product, which we use all week. Take a vector of weights w and a vector of features x. Their dot product is the sum over i from one to d of w i times x i: multiply matching entries, then add. It is one number. A weight says how much a feature matters, and its sign says which way it pushes."),
    (r"[2,\,-1]\cdot[4,\,5]=2\cdot 4+(-1)\cdot 5=3", "a tiny example: 8 minus 5",
     "A tiny example. Weights two and minus one, features four and five. Two times four is eight, minus one times five is minus five, and the total is three."),
], legend=[(r"\mathbf{w}", "weights: one per feature"), (r"\mathbf{x}", "features of one example"), (r"d", "number of features"), (r"w_i,\ x_i", "the i-th entries")], size=62)

# ---------------- Chapter 3: Linear models ----------------
SCENES += [
    S(custom("Some decision rules are not axis aligned", p_diag(0)),
      "Now the main idea. Imagine two classes of points with a diagonal gap between them: class one above, class zero below. "
      "This is the picture from slide fourteen. How would a decision tree separate them?", chapter="Linear models"),
    S(custom("Some decision rules are not axis aligned", p_diag(1)),
      "A tree can only cut straight across or straight down. To follow a diagonal edge it must build a staircase of many small cuts."),
    S(custom("Some decision rules are not axis aligned", p_diag(2)),
      "A single tilted line does the job in one cut. This is an oblique decision boundary, and the family of such rules is the linear hypothesis class. Everyday picture: a tree is like cutting a cake with a ruler held straight up and across, while a linear model is a knife you can tilt any way you like."),
    S(custom("Linear hypothesis class", p_halfplane(0)),
      "Here is the precise idea. A linear rule is defined by a vector of weights w and a number b, called the bias. "
      "All the points where w dot x plus b equals zero form the boundary. In two dimensions that is a line."),
    S(custom("Linear hypothesis class", p_halfplane(1)),
      "The boundary cuts the plane into two half-planes. On one side, w dot x plus b is positive, and we predict class one. On the other side it is negative, and we predict class zero."),
    S(custom("Linear hypothesis class", p_halfplane(2)),
      "Geometrically, the weight vector w is an arrow perpendicular to the boundary, pointing toward the class one side. The bias b slides the line parallel to itself without turning it."),
    S(custom("Linear hypothesis class", p_halfplane(3)),
      "With three features the boundary is a plane, and with d features it is a hyperplane. As the lecture stresses, a linear rule splits the world into exactly two halves, never three regions."),
]
SCENES += derivation_steps("The linear rule", [
    (r"h_{\mathbf{w},b}(\mathbf{x})=\mathbf{1}\,[\,\mathbf{w}\cdot\mathbf{x}+b>0\,]", "predict class 1 when the weighted sum plus bias is positive",
     "In symbols, the hypothesis h with weights w and bias b gives one when w dot x plus b is greater than zero, and zero otherwise. The bold one with brackets is an indicator: it is one when the statement inside is true."),
    (r"\mathbf{w}=[2,-1],\ b=3,\ \mathbf{x}=[4,5]:\ \ 2\cdot4-5+3=6>0", "plug in numbers: the rule says class 1",
     "A tiny example. Weights two and minus one, bias three, point x equal to four and five. Eight, minus five, plus three, is six, which is positive, so the rule predicts class one. We kept w and b separate, which is slightly annoying. The next slide removes that."),
], legend=[(r"\mathbf{w}", "weights"), (r"b", "bias (shifts the line)"), (r"\mathbf{x}", "the example"), (r"\mathbf{1}[\cdot]", "1 if true, else 0")], size=60)
SCENES += derivation_steps("The notational trick (bias trick)", [
    (r"\mathbf{x}_{new}=[1,\,x_1,\,x_2,\dots],\ \ \mathbf{w}_{new}=[b,\,w_1,\,w_2,\dots]", "put a constant 1 in front of the features, and the bias in front of the weights",
     "To avoid carrying w and b around separately, we use a trick. Put a constant one in front of the feature vector, and put the bias b in front of the weight vector. That gives new, longer vectors."),
    (r"\mathbf{w}_{new}\cdot\mathbf{x}_{new}=b\cdot 1+w_1x_1+w_2x_2+\dots=\mathbf{w}\cdot\mathbf{x}+b", "the new dot product equals the old expression",
     "Now the dot product of the new vectors is b times one, plus w one x one, and so on. That is exactly w dot x plus b."),
    (r"[3,2,-1]\cdot[1,4,5]=3+8-5=6", "same number as before: 6",
     "Check with the same numbers. The new weights are three, two, minus one, and the new features are one, four, five. Three plus eight minus five is six, the same answer. The lecturer's words: it is just notation, it changes nothing. From now on, w dot x usually means the new vectors, with the bias hidden in the first weight."),
], legend=[(r"\mathbf{x}_{new}", "features with a leading 1"), (r"\mathbf{w}_{new}", "weights with the bias first"), (r"b", "bias, now called w0")], size=60)

SCENES += [
    S(custom("Example: sick or healthy", p_rules(0)),
      "Now our running example, with two features. We want to diagnose pneumonia from the temperature t and the number of coughs per minute c. Sick means class one. "
      "Suppose a doctor gives us two rules of thumb."),
    S(custom("Example: sick or healthy", p_rules(1)),
      "Rule one: if the temperature is above thirty-eight, the patient is sick, even with no cough at all. So the boundary should pass through the point thirty-eight, zero."),
    S(custom("Example: sick or healthy", p_rules(2)),
      "Rule two: if the cough rate is above ten, the patient is sick, even with a normal temperature of thirty-six. So the boundary should also pass through thirty-six, ten."),
    S(custom("Example: sick or healthy", p_rules(3)),
      "A straight line through both points is a linear rule: w zero plus w one times t plus w two times c. Now we find its weights."),
]
SCENES += derivation_steps("Finding weights for the two rules", [
    (r"w_0+38\,w_1+0\cdot w_2=0", "rule 1: the point (t, c) = (38, 0) lies on the boundary",
     "Plug the first point, thirty-eight and zero, into the rule and ask for the result to be zero. The cough weight w two is multiplied by zero and disappears: w zero plus thirty-eight w one equals zero."),
    (r"w_0+36\,w_1+10\,w_2=0", "rule 2: the point (36, 10) lies on the boundary",
     "The second point, thirty-six and ten, gives a second equation: w zero plus thirty-six w one plus ten w two equals zero."),
    (r"w_1=1\ \Rightarrow\ w_0=-38\ \Rightarrow\ -38+36+10\,w_2=0\ \Rightarrow\ w_2=0.2", "two equations, three unknowns: fix w1 = 1 and solve",
     "That is two equations for three unknowns, so there is a whole family of answers. We choose w one equal to one. Then w zero is minus thirty-eight. The second equation becomes minus thirty-eight plus thirty-six plus ten w two equals zero, so ten w two is two, and w two is zero point two."),
    (r"\mathbf{w}=[-38,\ 1,\ 0.2]", "a sensible choice; the slide calls it 'guess work'",
     "So w is minus thirty-eight, one, zero point two. The slide itself says this can yield sensible results, but it is just guess work: we picked a line by hand. Learning will mean finding the weights from data."),
], legend=[(r"w_0", "bias"), (r"w_1", "weight of temperature t"), (r"w_2", "weight of coughs c")], size=58)
SCENES += [
    S(custom("Worked example: reading a linear rule", p_reading(0)),
      "Worked example from the lecture: reading a linear rule. The weights minus thirty-eight, one, zero point two mean: w dot x equals minus thirty-eight plus t plus zero point two times c. "
      "The boundary is where this is zero. The upper right side, with high temperature or many coughs, is the sick side."),
    S(custom("Worked example: reading a linear rule", p_reading(1)),
      "Patient one: temperature thirty-seven, eight coughs. Minus thirty-eight plus thirty-seven plus zero point two times eight is minus one plus one point six, which is zero point six. Positive, so sick. "
      "Notice: the temperature alone is below the threshold of thirty-eight, but the coughs push the patient over the line."),
    S(custom("Worked example: reading a linear rule", p_reading(2)),
      "Patient two: temperature thirty-seven, no cough. Minus thirty-eight plus thirty-seven plus zero is minus one. Negative, so healthy."),
    S(custom("Worked example: reading a linear rule", p_reading(3)),
      "One detail. The point thirty-six, ten from rule two lies exactly on the boundary: the value is minus thirty-eight plus thirty-six plus two, which is zero. Zero is not greater than zero, so under the strict rule that patient is called healthy."),
]
SCENES += derivation_steps("Same rule, different weights", [
    (r"k\,\mathbf{w}=5\cdot[-38,1,0.2]=[-190,\ 5,\ 1]", "multiply every weight by the same positive number k",
     "A last remark from the slide. If we multiply all the weights by any positive number k, we get the same classifier. For example, k equal to five turns the weights into minus one hundred ninety, five, one."),
    (r"-190+5\cdot 37+1\cdot 8=3>0\ \ \Rightarrow\ \ \mathrm{sick}", "patient (37, 8): the value is 5 times larger, the sign is the same",
     "Check with patient one. Minus one hundred ninety plus five times thirty-seven plus eight is three. That is five times the old zero point six, with the same sign, so still sick. Only the sign matters, so the weights are determined only up to a positive scale. This is why two equations were enough for three unknowns."),
], legend=[(r"k", "any positive number"), (r"\mathbf{w}", "the original weights")], size=60)
SCENES += [
    S(custom("Choose the class by what you know about the data", p_quadrant(0)),
      "Linear is not always the right choice, and the lecturer made this point. Suppose a patient is sick only when the temperature is above thirty-six and the cough rate is above ten, both at once. "
      "The healthy patients then form an L-shape around that corner."),
    S(custom("Choose the class by what you know about the data", p_quadrant(1)),
      "A tree solves this with just two cuts, and its axis aligned structure matches the data exactly."),
    S(custom("Choose the class by what you know about the data", p_quadrant(2)),
      "But no straight line works here. Take two sick points and two healthy points whose segments cross. A half-plane containing both sick points contains the whole segment between them, and likewise for the healthy pair, so the crossing point would need both labels. The lesson: choose the hypothesis class by what you know about the data. Diagonal boundaries favour linear models, box-shaped regions favour trees."),
]
SCENES += pause_question(
    "Using w = [-38, 1, 0.2] (bias, temperature, coughs), what is the prediction for a patient with temperature 36 and 12 coughs per minute?",
    ["Healthy: the value is -2", "Sick: the value is 0.4", "Sick: the value is 12.2", "Healthy: the value is 0"], 1,
    "-38 + 36 + 0.2 x 12 = -38 + 36 + 2.4 = 0.4, which is above zero: sick. The high cough rate pushes the patient over the line.",
    "Here is a question. With the weights minus thirty-eight, one, zero point two, what does the rule predict for a patient with temperature thirty-six and twelve coughs per minute?",
    "Compute minus thirty-eight plus thirty-six plus zero point two times twelve. Zero point two times twelve is two point four, so the total is zero point four. That is above zero, so the patient is sick. The answer is B.")


# ---------------- Chapter 4: Can we learn linear models? ----------------
SCENES += [
    S(bullets("How to learn linear models: two challenges", [
        "1. Can we learn from a FINITE sample? There are infinitely many lines, so counting hypotheses is useless (video 6).",
        "2. How do we FIND the ERM line among infinitely many? We cannot try them all.",
        "Challenge 1 is answered by the VC dimension, right now.",
        "Challenge 2 needs a new idea: convex optimization (rest of this video)."]),
      "How do we learn a linear model? There are two challenges. First: can we learn from a finite sample at all? There are infinitely many lines, so the counting argument from week one is useless, as with the stump. Second: how do we find the empirical risk minimizer among infinitely many lines? We cannot try them all. The VC dimension answers the first, and we do it now. The second needs convex optimization.", chapter="Can we learn linear models?"),
    S(custom("Shattering with lines: three points", p_shatter3(4)),
      "Start with the VC dimension of lines in the plane. The short answer to challenge one is yes, we can learn. The question is how many points a line can shatter. Take three points not on one line. Here are the first four of the eight labelings: all zero, one point labeled one, and so on. For each, a line, shown in orange, puts the ones on one side and the zeros on the other."),
    S(custom("Shattering with lines: three points", p_shatter3(8)),
      "Here are all eight labelings. Each has a green frame and an orange line that produces it. So lines shatter these three points, and the VC dimension of lines in the plane is at least three."),
    S(custom("Four points are never shattered", p_four_fail(1)),
      "Now four points. We must show that every set of four points has some labeling that no line can produce. There are three cases. "
      "First, the four points form a convex quadrilateral, say the corners of a square. Label one diagonal with one and the other diagonal with zero. The two diagonals cross, so no line can separate them."),
    S(custom("Four points are never shattered", p_four_fail(2)),
      "Second case: one point lies inside the triangle formed by the other three. Label the three outer points one and the inner point zero. Any half-plane holding the three outer points also holds the whole triangle, including the inner point, so it cannot be cut off."),
    S(custom("Four points are never shattered", p_four_fail(3)),
      "Third case: three of the points lie on one line. Label them one, zero, one along it. A line can cross the middle one only once, so it cannot do that. The lecturer remarked: three collinear points that cannot be labeled plus, minus, plus do NOT contradict a VC dimension of three. To show it is at least three, one shattered set of three points is enough, and we found one."),
    S(bullets("VC dimension of linear models", [
        "In the plane (d = 2): VCdim of lines = 3 = d + 1.",
        "In general: the VC dimension of linear models in d dimensions is d + 1.",
        "A line has infinitely many versions, yet a finite VC dimension: the class is learnable from a finite sample.",
        "We prove d + 1 in general with the two-part recipe: a shattered set of d+1 points EXISTS, and NO set of d+2 points is shattered."],
        ),
      "So in the plane the VC dimension of lines is three. In general, for linear models in d dimensions it is d plus one. The class is infinite, yet its VC dimension is finite, and that makes it learnable. Now we prove d plus one with the two-part recipe from video six: first a shattered set of d plus one points exists, then no set of d plus two points is shattered.",
      exam="Prove VCdim = d+1: exists + no bigger set"),
]
SCENES += [
    S(custom("Lower bound: d+1 points ARE shattered", p_lower(0)),
      "Lower bound first. Take d plus one points: the origin, and the d unit vectors, each with a one in one coordinate and zeros elsewhere. For d equal to two, these are the points zero zero, one zero, and zero one."),
    S(custom("Lower bound: d+1 points ARE shattered", p_lower(1)),
      "Pick any labeling, written with plus one and minus one. For example: plus one at the origin, minus one at the first point, plus one at the second."),
    S(custom("Lower bound: d+1 points ARE shattered", p_lower(2)),
      "The recipe builds the line straight from the labels: the bias b is the label of the origin, and each weight w i is twice the label y i. Here b is one, w one is minus two, and w two is two. The line is minus two x one plus two x two plus one equals zero, and it puts plus, minus, plus on the correct sides.",
      exam="Prove VCdim = d+1: exists + no bigger set"),
]
SCENES += derivation_steps("Lower bound: the proof for any d", [
    (r"x_0=\mathbf{0},\qquad x_i=e_i\quad(i=1,\dots,d)", "d + 1 points: the origin and the unit vectors",
     "In general dimension d, the points are the origin x zero and the unit vectors e one up to e d. There are d plus one of them. Let the labels be y zero up to y d, each plus one or minus one."),
    (r"b=y_0,\qquad w_i=2\,y_i", "choose the line from the labels",
     "Choose the bias b equal to y zero, and each weight w i equal to two times y i."),
    (r"\mathbf{w}\cdot x_0+b=b=y_0", "at the origin the weights do not matter: the sign is y0",
     "At the origin, the dot product with w is zero, so the value is just b, which is y zero. Its sign is y zero. Correct."),
    (r"\mathbf{w}\cdot e_i+b=2y_i+y_0\ \Rightarrow\ \mathrm{sign}=y_i", "2y_i is plus or minus 2, which beats y_0 (plus or minus 1)",
     "At the point e i, the dot product is w i, which is two y i, plus b, which is y zero. Two y i has size two and y zero has size one, so the sum has the sign of y i. Correct again. All two to the power of d plus one labelings are realized, so the set is shattered and the VC dimension is at least d plus one."),
], legend=[(r"y_i", "label of point i: +1 or -1"), (r"e_i", "unit vector, 1 in position i"), (r"\mathbf{w}", "weights"), (r"b", "bias")], size=56)
SCENES += [
    S(bullets("Upper bound: no d+2 points are shattered", [
        "Radon's theorem: any d+2 points in R^d can be split into two groups A and B whose convex hulls share a point z.",
        "Convex hull of a group = everything 'between' its points (segment, triangle, ...).",
        "Label A with +1 and B with -1. A half-space with A on its + side contains hull(A), so z is on the + side.",
        "The same half-space has B on its - side, so z is on the - side too. Contradiction: this labeling is impossible."]),
      "Now the upper bound: no set of d plus two points can be shattered. The key tool is Radon's theorem: any d plus two points in d dimensions split into two groups whose convex hulls share a point. The hull of a group is everything between its points: a segment for two points, a filled triangle for three. Label one group plus and the other minus. A half-space with the first group on its plus side has its whole hull there, so the shared point z is on the plus side. But the same half-space puts the second group, and so z, on the minus side. Contradiction."),
    S(custom("Upper bound in the plane, case 1", p_radon(1, 0)),
      "For d equal to two this is exactly the four-point picture. Case one: four points in convex position, like the corners of a square. Split them into the two diagonals: diagonal one is group A, labeled plus, and diagonal two is group B, labeled minus."),
    S(custom("Upper bound in the plane, case 1", p_radon(1, 2)),
      "The hulls are the two diagonal segments, and they cross at a point z. A line that holds the plus diagonal on its plus side has z on its plus side, and the same line holds the minus diagonal on its minus side, which puts z on its minus side. Impossible."),
    S(custom("Upper bound in the plane, case 2", p_radon(2, 2)),
      "Case two: one point inside the triangle of the other three. Group A is the triangle, labeled plus, and group B is the inside point, labeled minus. The hull of A contains B itself, so z is the inside point. Collinear points are handled the same way. So no four points in the plane can be shattered, and in general no d plus two points. Together: the VC dimension of linear models is exactly d plus one."),
    S(custom("Linear models: strong inductive bias, limited expressivity", p_sepfig(0)),
      "What does this mean in practice? When the classes can be separated by a line, as in figure A, a linear model fits them. We say the data is linearly separable."),
    S(custom("Linear models: strong inductive bias, limited expressivity", p_sepfig(1)),
      "In figure B, one class sits inside a circle of the other, and no line separates them. The lecture's summary: the class is infinite, but gives a very strong inductive bias, and its expressivity is very limited. Still, it is probably the most useful model class there is: simple, fast, and good when features are rich."),
]
SCENES += derivation_steps("What a finite VC dimension buys us", [
    (r"n\ \approx\ \frac{\mathrm{VCdim}+\log(1/\delta)}{\epsilon^{2}}", "the fundamental theorem of PAC learning from video 6 (agnostic case, up to a constant factor)",
     "Challenge one is now settled, with the fundamental theorem from video six. The number of examples needed grows like the VC dimension plus the log of one over delta, divided by epsilon squared, up to a constant factor."),
    (r"\frac{11+\ln 20}{0.01}\approx\frac{11+3}{0.01}=1400", "10 features: VCdim = 11; delta = 0.05 and epsilon = 0.1; ln 20 is about 3",
     "A concrete feel. Ten features give VC dimension eleven. With delta zero point zero five and epsilon zero point one, the log of twenty is about three. Eleven plus three is fourteen, divided by zero point zero one: about fourteen hundred examples, up to a constant. The sample size grows linearly with the number of features, which is very reasonable."),
], legend=[(r"n", "number of training examples"), (r"\mathrm{VCdim}", "d + 1 for linear models"), (r"\epsilon", "accuracy"), (r"\delta", "failure probability")], size=58)
SCENES += pause_question(
    "What is the VC dimension of linear classifiers (planes) in three dimensions, i.e. with 3 features?",
    ["3", "4", "8", "Infinite"], 1,
    "d + 1 with d = 3 gives 4. The proof: the origin and e1, e2, e3 can be shattered (lower bound), and no 5 points can (Radon).",
    "Pause question. What is the VC dimension of linear classifiers in three dimensions, that is, planes in space with three features?",
    "The VC dimension of linear models in d dimensions is d plus one. With d equal to three, that is four. The origin and the three unit vectors are shattered, and no five points are. The answer is B.")


# ---------------- Chapter 5: Convex functions ----------------
CH = "Convex functions and sets"
SQ_TXT = [["A function is convex if the straight line between any two points of its graph, a chord, is never below the graph."],
          ["Pick two points: w = -1 (height 1) and w = 2 (height 4). The chord joins them."],
          ["Halfway, at w = 0.5, the curve is at 0.25.", "The chord is at the average height (1 + 4) / 2 = 2.5.", "The chord is above the curve: this pair is fine."]]
SCENES += [
    S(custom("How to find the ERM linear model", p_convexnon(0)),
      "Challenge two: how do we find the best line? We need a new idea, convex optimization. The picture on the slide: a convex function is a single bowl, with one valley and one bottom.",
      chapter=CH),
    S(custom("How to find the ERM linear model", p_convexnon(1)),
      "A non-convex function can have several valleys. Imagine a ball rolling downhill. In a bowl it always ends at the one bottom. With two valleys it may get stuck in the local minimum on the left, while the global minimum, the real best, is on the right."),
    S(custom("Convex: the chord test", p_chord(lambda w: w * w, -1, 2, (-2.5, 3), (-0.5, 9.5), 0, SQ_TXT, range(-2, 4), [0, 3, 6, 9], "L(w) = w squared")),
      "Here is the precise definition, from slide twenty-four, using the function w squared as a picture."),
    S(custom("Convex: the chord test", p_chord(lambda w: w * w, -1, 2, (-2.5, 3), (-0.5, 9.5), 1, SQ_TXT, range(-2, 4), [0, 3, 6, 9], "L(w) = w squared")),
      "Pick two points on the graph, here at minus one and two. The straight segment between them is called a chord."),
    S(custom("Convex: the chord test", p_chord(lambda w: w * w, -1, 2, (-2.5, 3), (-0.5, 9.5), 2, SQ_TXT, range(-2, 4), [0, 3, 6, 9], "L(w) = w squared")),
      "Halfway between them, the curve is at zero point two five, while the chord is at the average of the two heights, two point five. The chord is above the curve. A function is convex if this holds for every pair of points."),
]
SCENES += derivation_steps("Convex functions: definition and tests", [
    (r"L(t\,\mathbf{w}_1+(1-t)\,\mathbf{w}_2)\ \leq\ t\,L(\mathbf{w}_1)+(1-t)\,L(\mathbf{w}_2),\qquad 0\leq t\leq 1", "the curve at a mixture of two points is below the same mixture of their heights",
     "In symbols: for every two points w one and w two, and every t between zero and one, L of t w one plus one minus t times w two is at most t times L of w one plus one minus t times L of w two. The left side is the curve at a mixture of the two points. The right side is the chord. With t one half, it is the midpoint."),
    (r"L(0.5)=0.25\ \leq\ \frac{1}{2}\cdot 1+\frac{1}{2}\cdot 4=2.5", "w squared with w1 = -1, w2 = 2 and t = 1/2: the mixture point is 0.5",
     "With w squared, minus one, two, and t one half, the mixture point is zero point five. The left side is zero point two five, and the right side is a half times one plus a half times four, which is two point five. True."),
    (r"L''(w)\geq 0\ \ \mathrm{for\ all}\ w\qquad(\mathrm{one\ variable,\ twice\ differentiable})", "an equivalent test: the curve bends upward everywhere",
     "For a function of one variable that can be differentiated twice, there is a shortcut: it is convex exactly when the second derivative is never negative, meaning the curve always bends upward. For w squared, the second derivative is two. Convex."),
], legend=[(r"L", "loss function of the weights"), (r"t", "mixing fraction between 0 and 1"), (r"L''", "second derivative: how the slope changes")], size=56)
SCENES += [
    S(custom("Worked example: convex or not? w absolute", p_chord(abs, -1, 2, (-2.5, 3), (-0.5, 3.5), 2,
                                                                 [[], [], ["Chord from w = -1 (height 1) to w = 2 (height 2).", "At w = 0.5 the curve is 0.5 and the chord is 1.5.", "Chord above curve for every pair: convex.", "L'' does not exist at 0 (a corner), so use the chord test."]],
                                                                 range(-2, 4), [0, 1, 2, 3], "L(w) = |w|")),
      "Worked example two: the absolute value of w. The graph is a V. At zero it has a corner, so there is no second derivative there and we use the chord test. Between minus one and two the midpoint is at zero point five: the curve is zero point five and the chord is one point five. Every chord sits above the V, so it is convex, though not smooth."),
    S(custom("Worked example: convex or not? w cubed", p_chord(lambda w: w ** 3, -1, 0, (-2, 1.5), (-3, 2), 2,
                                                              [[], [], ["Chord from w = -1 (height -1) to w = 0 (height 0).", "At w = -0.5 the curve is -0.125, the chord is -0.5.", "The chord is BELOW the curve: not convex.", "Also L'' = 6w is negative for w < 0."]],
                                                              [-2, -1, 0, 1], [-2, 0, 2], "L(w) = w cubed", bad=True)),
      "Example three: w cubed. Take minus one and zero, with heights minus one and zero. At the midpoint, minus zero point five, the curve is minus zero point one two five, but the chord is at minus zero point five. The chord is below the curve, so the inequality fails: not convex. The second derivative test agrees: six w is negative whenever w is negative."),
    S(custom("Worked example: convex or not? two valleys", p_chord(lambda w: (w * w - 1) ** 2, -1, 1, (-1.7, 1.7), (-0.3, 4.2), 2,
                                                                  [[], [], ["Chord between the two minima w = -1 and w = 1, both at height 0.", "At w = 0 the curve is 1, the chord is 0.", "Chord below the curve: not convex.", "L'' = 12 w^2 - 4 is negative for |w| < 0.58."]],
                                                                  [-1, 0, 1], [0, 1, 2, 3, 4], "L(w) = (w^2 - 1)^2", bad=True)),
      "Example four: w squared minus one, all squared. It has two valleys, at minus one and one, both at height zero. The chord between them is flat at height zero, but at w equal to zero the curve is at one, above the chord. The chord is below the curve: not convex. The second derivative, twelve w squared minus four, is negative whenever w is within about zero point five eight of zero."),
    S(bullets("Convex or not: the test, and why it matters", [
        "Test 1: no chord ever lies below the graph.",
        "Test 2 (one variable): L'' is at least 0 everywhere.",
        "w^2 and |w| are convex.  w^3 and (w^2 - 1)^2 are not.",
        "In a convex function every local minimum is a global minimum.",
        "So a method that slides downhill cannot get stuck in a wrong valley. That is the setting for gradient descent."]),
      "Let's put the test in one place. A function is convex if no chord lies below its graph, or, in one variable, if the second derivative is never negative. W squared and the absolute value of w are convex. W cubed and w squared minus one, squared, are not. The big payoff: in a convex function every local minimum is a global minimum, so a method that slides downhill cannot get stuck in a wrong valley. Important for the exam: you may be asked whether a function is convex. Older exams ask exactly this, with the second derivative or Hessian test, which we practise next.",
      exam="Is this function convex? chord / L'' test"),
]
SCENES += pause_question(
    "Which of these functions of one variable is convex on the whole real line?",
    ["L(w) = w^3", "L(w) = (w^2 - 1)^2", "L(w) = |w| + w^2", "L(w) = -w^2"], 2,
    "|w| is convex (chord test) and w^2 is convex (L'' = 2), and a sum of convex functions is convex. w^3 and (w^2-1)^2 fail the chord test; -w^2 has L'' = -2 < 0.",
    "Pause question. Which of these functions of one variable is convex on the whole real line?",
    "The absolute value of w is convex, and w squared is convex, and the sum of two convex functions is convex. So the answer is C. W cubed and w squared minus one squared fail the chord test, and minus w squared has a negative second derivative, minus two.")

# ---------------- Chapter 6: Mix-ups and summary ----------------
SCENES += [
]
R5 = "Recitations/Recitation 5 - Ensembles, Linear regression, GD.pdf"


def p_inter_b(step):
    from PIL import ImageChops
    def p(d, im):
        mA = Image.new("L", (W, H), 0); mB = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mA).ellipse([440, 330, 960, 850], fill=255)
        ImageDraw.Draw(mB).ellipse([860, 330, 1380, 850], fill=255)
        if step >= 1:
            lens = ImageChops.multiply(mA, mB)
            im.paste(Image.new("RGB", (W, H), PALE_OR), (0, 0), lens)
        d.ellipse([440, 330, 960, 850], outline=CYAN, width=5)
        d.ellipse([860, 330, 1380, 850], outline=PINK, width=5)
        center_text(d, 600, 590, "C1", 50, CYAN, True)
        center_text(d, 1240, 590, "C2", 50, PINK, True)
        if step >= 1:
            side_text(d, ["The overlap of two convex sets is convex: a segment between two points of the overlap lies in C1 and in C2."], x=1420, y=380, w=420, size=30, title="Intersection", tcolor=ORANGE)
    return p


def p_commonfn_b(upto):
    cards = [
        (r"e^{ax}", "for every real number a", "second derivative a squared times e to the ax, never negative", CYAN),
        (r"x^{a}", "on x at least 0, for a at least 1 or a at most 0", "second derivative a(a-1) x^(a-2), never negative. For 0 < a < 1 (like the square root) it is concave, not convex.", TEAL),
        (r"T(x)=Ax+b", "an affine map", "convex, and also concave: a straight line is both.", GREEN),
        (r"\Vert x\Vert_p=\left(\sum_i |x_i|^p\right)^{1/p}", "the L p norm, for every p at least 1", "p = 1 sum of absolute values, p = 2 usual length. The slide forgot the absolute values. For p < 1 it is NOT convex.", PINK),
    ]
    rects = [(100, 200, 940, 540), (980, 200, 1820, 540), (100, 570, 940, 910), (980, 570, 1820, 910)]
    def p(d, im):
        for (f, t1, t2, col), r in list(zip(cards, rects))[:upto]:
            d.rounded_rectangle(r, radius=18, fill=CARD, outline=col, width=3)
            formula(im, (r[0] + 40, r[1] + 26), [(f, col)], 54, "lt", maxw=r[2] - r[0] - 80)
            y = text_block(d, (r[0] + 40, r[1] + 185), t1, 32, INK, True, maxw=r[2] - r[0] - 80)
            text_block(d, (r[0] + 40, y + 6), t2, 28, GREY, maxw=r[2] - r[0] - 80, spacing=1.2)
    return p


def p_closure_b(upto):
    cards = [
        (r"g=\sum_i \alpha_i f_i,\ \ \alpha_i\geq 0", "A non-negative combination of convex functions", "Example: x squared plus the absolute value of x. Each part is convex, so the sum is.", CYAN),
        (r"g(x)=\sup_i f_i(x)", "The supremum (upper envelope) of convex functions", "Example: the maximum of x1, ..., xd, or the maximum over i of |a_i . x|: each piece is a line.", TEAL),
        (r"h\circ g\ \ \ (h\ \mathrm{convex,\ non\text{-}decreasing})", "Composition with a convex, growing outer function", "Example: e to the power of the norm of x. The norm is convex, exp is convex and non-decreasing.", GREEN),
        (r"h(g_1(x),\dots,g_k(x))", "The same with k inner functions", "h convex and non-decreasing in each argument, every g_i convex.", PINK),
    ]
    rects = [(100, 200, 940, 540), (980, 200, 1820, 540), (100, 570, 940, 910), (980, 570, 1820, 910)]
    def p(d, im):
        for (f, t1, t2, col), r in list(zip(cards, rects))[:upto]:
            d.rounded_rectangle(r, radius=18, fill=CARD, outline=col, width=3)
            formula(im, (r[0] + 40, r[1] + 24), [(f, col)], 56, "lt", maxw=r[2] - r[0] - 80)
            y = text_block(d, (r[0] + 40, r[1] + 160), t1, 32, INK, True, maxw=r[2] - r[0] - 80)
            text_block(d, (r[0] + 40, y + 6), t2, 28, GREY, maxw=r[2] - r[0] - 80, spacing=1.2)
    return p


def p_tangent_b(step):
    def p(d, im):
        pl = Plot((150, 200, 1050, 900), (-3, 3), (-5, 9))
        pl.frame(d, xt=range(-3, 4), yt=[-4, 0, 4, 8])
        pl.curve(d, lambda x: x * x, CYAN)
        if step >= 1:
            pl.seg(d, (-3, -7), (3, 5), ORANGE, 5, True)
            pl.pt(d, 1, 1, ORANGE, 13)
            center_text(d, *pl.P(1.9, 0.0), "tangent at v = 1:\ny = 2x - 1", 28, ORANGE, True)
        if step >= 2:
            pl.pt(d, -1.5, 2.25, CYAN, 13)
            pl.pt(d, -1.5, -4, ORANGE, 13)
            pl.seg(d, (-1.5, -4), (-1.5, 2.25), GREY, 3, True)
            center_text(d, *pl.P(-2.2, 3.2), "f(u) = 2.25", 28, CYAN, True)
            center_text(d, *pl.P(-0.35, -4.0), "tangent: -4", 28, ORANGE, True)
        if step == 0:
            side_text(d, ["Take the convex function f(x) = x squared."], title="A convex function", w=640, x=1140)
        if step == 1:
            side_text(d, ["At the point v = 1 the tangent line is y = f(1) + f'(1)(x - 1) = 1 + 2(x - 1) = 2x - 1."], title="Its tangent", w=640, x=1140)
        if step == 2:
            side_text(d, ["At u = -1.5 the curve is at 2.25.", "The tangent is at 2(-1.5) - 1 = -4.", "The curve is above its tangent. For a convex function this holds everywhere."], title="Above the tangent", w=640, x=1140, tcolor=GREEN)
    return p


def p_hessian_b(step):
    def p(d, im):
        if step == 0:
            formula(im, (960, 270), r"f(x,y)=x^{2}+xy+3y^{2}", 80, "mm")
            formula(im, (960, 400), [(r"\nabla f=(\,2x+y,\ \ x+6y\,)", CYAN)], 66, "mm")
            formula(im, (560, 640), [(r"\nabla^{2} f=", INK)], 70, "mm")
            mat(im, d, 960, 640, [[r"2", r"1"], [r"1", r"6"]], 70, 150, 90, ORANGE)
            text_block(d, (1150, 560), "The Hessian holds every second partial derivative. Here it is a constant matrix.", 32, GREY, maxw=640)
            text_block(d, (160, 840), "d2f/dx2 = 2, d2f/dxdy = 1, d2f/dy2 = 6.", 34, INK, maxw=1600)
        if step == 1:
            formula(im, (960, 250), r"\lambda^{2}-8\lambda+11=0\ \ \Rightarrow\ \ \lambda=4\pm\sqrt{5}", 76, "mm", maxw=1600)
            text_block(d, (160, 360), "Eigenvalues: trace 2 + 6 = 8 and determinant 2 x 6 - 1 x 1 = 11, so the eigenvalues are 4 plus and minus the square root of 5.", 34, INK, maxw=1600)
            box(d, (300, 560, 960, 700), "4 + √5 = 6.24", fill=PALE_GR, outline=GREEN, size=42, color=GREEN, bold=True)
            box(d, (1000, 560, 1620, 700), "4 − √5 = 1.76", fill=PALE_GR, outline=GREEN, size=42, color=GREEN, bold=True)
            box(d, (300, 780, 1620, 900), "Both positive: the Hessian is positive definite, so f is convex (a bowl).", fill=PALE_OR, outline=ORANGE, size=40)
        if step == 2:
            formula(im, (560, 300), r"f=xy", 80, "mm")
            mat(im, d, 560, 500, [[r"0", r"1"], [r"1", r"0"]], 70, 150, 90, ORANGE)
            text_block(d, (220, 680), "Eigenvalues +1 and -1. One is negative, so xy is NOT convex. Along the direction (1, -1) the function is -t squared.", 32, INK, maxw=700)
            formula(im, (1400, 300), r"f=x^{2}+6y^{2}", 80, "mm")
            mat(im, d, 1400, 500, [[r"2", r"0"], [r"0", r"12"]], 70, 150, 90, ORANGE)
            text_block(d, (1060, 680), "Eigenvalues 2 and 12, both non-negative: this one IS convex.", 32, INK, maxw=700)
            caption_box(d, "Rule: convex if and only if the Hessian is positive semidefinite everywhere, i.e. all eigenvalues are at least 0.")
    return p



# ---------- numeric helpers for the gradient descent diagrams ----------
def fmt(v):
    s = "%.7g" % v
    return "0" if s in ("-0", "0") else s


def gd_run(w0, alpha, n, grad=lambda w: 2 * w):
    ws = [w0]
    for _ in range(n):
        ws.append(ws[-1] - alpha * grad(ws[-1]))
    return ws


def const_run(w0, step, n):
    ws = [w0]
    for _ in range(n):
        g = 2 * ws[-1]
        ws.append(round(ws[-1] - step * (1 if g > 1e-9 else -1 if g < -1e-9 else 0), 8))
    return ws


def table_p(rows, heads, widths, x0=100, y0=190, rh=54, fs=30, hl=(), upto=None):
    """Draw a table. rows: list of lists of strings (or None for an ellipsis row). hl: row indexes to highlight."""
    n = len(rows) if upto is None else upto
    def p(d, im):
        w = sum(widths)
        d.rounded_rectangle([x0 - 14, y0 - 8, x0 + w + 14, y0 + rh * (n + 1) + 14], radius=16, fill=PANEL, outline=EDGE, width=2)
        cx = x0
        for h, cw in zip(heads, widths):
            center_text(d, cx + cw / 2, y0 + rh / 2, h, fs - 2, PURPLE, True)
            cx += cw
        d.line([(x0, y0 + rh), (x0 + w, y0 + rh)], fill=EDGE, width=2)
        for i, r in enumerate(rows[:n]):
            y = y0 + rh * (i + 1)
            if i in hl:
                d.rounded_rectangle([x0 - 6, y + 3, x0 + w + 6, y + rh - 3], radius=8, fill=PALE_PK)
            cx = x0
            for j, (v, cw) in enumerate(zip(r, widths)):
                center_text(d, cx + cw / 2, y + rh / 2, v, fs, (PINK if i in hl else (INK if j else GREY)), i in hl)
                cx += cw
    return p


def trace_plot(d, rect, series, xr, yr, xt, yt, xl="step t", yl="w", fs=22):
    pl = Plot(rect, xr, yr)
    pl.frame(d, xt=xt, yt=yt, xl=xl, yl=yl, fs=fs)
    return pl


def p_const_tab(start, upto, hl=(), note=None):
    ws = const_run(start, 0.1, 12)
    rows = [[str(i + 1), fmt(ws[i]), fmt(ws[i] ** 2), fmt(2 * ws[i]), fmt(ws[i + 1])] for i in range(11 if start == 1 else 12)]
    tab = table_p(rows, ["step", "w", "L = w^2", "L' = 2w", "next w"], [90, 130, 160, 140, 140], x0=110, y0=180, rh=58, fs=30, hl=hl, upto=upto)
    def p(d, im):
        tab(d, im)
        pl = Plot((1180, 260, 1830, 700), (0, 12), (-0.15, 1.05))
        pl.frame(d, xt=[0, 4, 8, 12], yt=[0, 0.5, 1], xl="step t", yl="w", fs=22)
        pl.seg(d, (0, 0), (12, 0), DIM, 2)
        for t in range(0, min(upto, len(rows)) + 1):
            pl.pt(d, t, ws[t], ORANGE, 7)
        pts = [pl.P(t, ws[t]) for t in range(0, min(upto, len(rows)) + 1)]
        if len(pts) > 1:
            d.line(pts, fill=ORANGE, width=3)
        if note:
            y = side_text(d, note, x=1180, y=810, w=650, size=30)
    return p


def p_gd_tab(upto, hl=()):
    ws = gd_run(0.95, 0.1, 18)
    idx = list(range(12)) + [None, 17]
    rows = []
    for i in idx:
        if i is None:
            rows.append(["...", "...", "...", "...", "..."])
        else:
            rows.append([str(i + 1), fmt(ws[i]), fmt(ws[i] ** 2), fmt(2 * ws[i]), fmt(ws[i + 1])])
    tab = table_p(rows, ["step", "w", "L = w^2", "L' = 2w", "next w"], [90, 190, 190, 170, 190], x0=100, y0=180, rh=52, fs=28, hl=hl, upto=upto)
    cs = const_run(0.95, 0.1, 18)
    def p(d, im):
        tab(d, im)
        pl = Plot((1180, 250, 1830, 700), (0, 18), (-0.15, 1.05))
        pl.frame(d, xt=[0, 6, 12, 18], yt=[0, 0.5, 1], xl="step t", yl="w", fs=22)
        pl.seg(d, (0, 0), (18, 0), DIM, 2)
        n = min(len(rows), upto)
        last = 18 if upto >= len(rows) else max(0, [x for x in idx[:n] if x is not None][-1] + 1)
        pl.curve(d, lambda t: 0.95 * 0.8 ** t, CYAN, 4, 0, last, 100)
        for t in range(0, last + 1):
            pl.pt(d, t, ws[t], CYAN, 6)
        if upto >= len(rows):
            pts = [pl.P(t, cs[t]) for t in range(19)]
            d.line(pts, fill=ORANGE, width=3)
            center_text(d, 1500, 830, "orange: constant step (bounces at 0.05)", 26, ORANGE)
            center_text(d, 1500, 870, "cyan: gradient descent (shrinks smoothly)", 26, CYAN)
    return p


def p_alpha_grid(upto):
    cfg = [(0.1, "converges slowly", GREEN, 8), (0.5, "lands on 0 in one step", GREEN, 2), (0.9, "overshoots, still converges", ORANGE, 8), (1.2, "diverges", RED, 3)]
    rects = [(100, 180, 940, 560), (980, 180, 1820, 560), (100, 590, 940, 970), (980, 590, 1820, 970)]
    def p(d, im):
        for (a, verdict, col, n), r in list(zip(cfg, rects))[:upto]:
            d.rounded_rectangle(r, radius=16, fill=CARD, outline=col, width=3)
            f = 1 - 2 * a
            d.text((r[0] + 22, r[1] + 12), f"alpha = {a:g}   factor 1 - 2 alpha = {f:g}", font=font(30, True), fill=col)
            d.text((r[0] + 22, r[1] + 52), verdict, font=font(28), fill=INK)
            pl = Plot((r[0] + 330, r[1] + 100, r[2] - 20, r[3] - 20), (-2.2, 2.2), (0, 4.6))
            d.rounded_rectangle(pl.r, radius=10, fill=PANEL, outline=EDGE, width=2)
            pl.curve(d, lambda w: w * w, CYAN, 3)
            ws = gd_run(1.0, a, n)
            ws = [w for w in ws if abs(w) <= 2.2]
            pts = [pl.P(w, w * w) for w in ws]
            if len(pts) > 1:
                d.line(pts, fill=ORANGE, width=3)
            for w in ws:
                pl.pt(d, w, w * w, ORANGE, 6)
            seq = ", ".join(fmt(round(w, 3)) for w in gd_run(1.0, a, 4))
            text_block(d, (r[0] + 22, r[1] + 100), "w values:", 26, GREY, maxw=300)
            text_block(d, (r[0] + 22, r[1] + 134), seq + " ...", 28, INK, maxw=300)
    return p


def p_alpha_line(k, marks, step, title):
    """Number line of the step size alpha; factor c = 1 - k*alpha; converges iff |c| < 1 i.e. 0 < alpha < 2/k."""
    amax = 2.8 / k
    def p(d, im):
        x0, x1, y = 160, 1760, 520
        ax = lambda a: x0 + a / amax * (x1 - x0)
        lim = 2.0 / k
        if step >= 1:
            d.rectangle([ax(0), y - 80, ax(lim), y - 10], fill=PALE_GR, outline=GREEN, width=2)
            d.rectangle([ax(lim), y - 80, x1, y - 10], fill=PALE_RE, outline=RED, width=2)
            center_text(d, (ax(0) + ax(lim)) / 2, y - 45, "converges", 32, GREEN, True)
            center_text(d, (ax(lim) + x1) / 2, y - 45, "diverges", 32, RED, True)
        d.line([(x0, y), (x1, y)], fill=GREY, width=4)
        for a, lab, col in marks:
            c = 1 - k * a
            d.line([(ax(a), y - 14), (ax(a), y + 14)], fill=col, width=4)
            center_text(d, ax(a), y + 44, f"{a:g}", 30, col, True)
            center_text(d, ax(a), y + 90, f"c = {c:g}", 24, GREY)
            if lab:
                center_text(d, ax(a), y + 150 + (marks.index((a, lab, col)) % 2) * 60, lab, 26, col, False, maxw=300)
        center_text(d, x0 - 10, y + 44, "alpha", 30, GREY)
        center_text(d, x0 - 20, y + 90, "", 26, GREY)
        if step >= 2:
            formula(im, (960, 300), r"|1-%s\alpha|<1\ \Longleftrightarrow\ 0<\alpha<%s" % (("%g" % k) if k != 1 else "", "%g" % lim), 76, "mm")
        else:
            formula(im, (960, 300), r"w_{t+1}-w^{*}=(1-%s\alpha)\,(w_t-w^{*})" % ("%g" % k), 70, "mm")
    return p


def p_bowl(step):
    def p(d, im):
        pl = Plot((140, 200, 1040, 900), (-3, 3), (-0.5, 9.5))
        pl.frame(d, xl="weight w", yl="cost L(w)")
        pl.curve(d, lambda w: w * w, CYAN)
        w0 = 2.5
        pl.pt(d, w0, w0 * w0, INK, 14)
        center_text(d, *pl.P(2.55, 7.4), "initial weight", 28, INK, True)
        if step >= 1:
            pl.seg(d, (1.2, 6.25 - 5 * 1.3), (3, 6.25 + 5 * 0.5), ORANGE, 4, True)
            center_text(d, *pl.P(0.6, 8.9), "gradient = slope of the tangent", 28, ORANGE, True)
        if step >= 2:
            ws = [2.5, 1.75, 1.2, 0.75, 0.35]
            for a, b in zip(ws, ws[1:]):
                arrow(d, pl.P(a, a * a), pl.P(b, b * b), RED, 5, 18)
            pl.pt(d, 0, 0, GREEN, 14)
            center_text(d, *pl.P(0, 1.2), "minimum cost", 28, GREEN, True)
        if step == 0:
            side_text(d, ["We have a loss L(w) and want its lowest point.", "Start somewhere: w_init (it can be random)."], x=1130, w=700, title="The picture")
        if step == 1:
            side_text(d, ["At the start, compute the gradient: the slope of L at that point.", "A positive slope means the curve goes UP to the right, so downhill is to the LEFT."], x=1130, w=700, title="Compute the slope")
        if step == 2:
            side_text(d, ["Move in the direction OPPOSITE to the gradient.", "Repeat from the new point. The steps lead down to the minimum."], x=1130, w=700, title="Step against the slope")
    return p


def p_brute(step):
    def p(d, im):
        pl = Plot((120, 220, 1000, 720), (-0.4, 3.4), (-0.3, 2.9))
        pl.frame(d, xt=[0, 1, 2, 3], yt=[0, 1, 2], xl="w", yl="L(w)", fs=24)
        pl.curve(d, lambda w: (w - 1.5) ** 2, CYAN)
        if step >= 1:
            for w in (0, 1, 2, 3):
                pl.pt(d, w, (w - 1.5) ** 2, ORANGE, 11)
                d.line([pl.P(w, 0), pl.P(w, (w - 1.5) ** 2)], fill=ORANGE, width=2)
            pl.pt(d, 1.5, 0, GREEN, 13)
            center_text(d, *pl.P(1.5, 1.2), "true minimum at 1.5\n(never tested)", 28, GREEN, True)
            center_text(d, *pl.P(1.5, 0.6), "best tested: 1 or 2", 24, ORANGE, True)
        if step == 0:
            side_text(d, ["Idea: quantize each weight to B values and try every combination, then keep the best."], x=1060, w=780, title="Brute force")
        if step >= 1:
            side_text(d, ["With B values per weight and d weights there are B^d candidates.", "The answer is limited by the grid: the best grid point is not the true minimum."], x=1060, w=780, title="Two problems")
        if step >= 2:
            rows = [("d = 1", "100"), ("d = 2", "10,000"), ("d = 10", "100,000,000,000,000,000,000")]
            d.text((140, 805), "B = 100 values per weight:", font=font(30, True), fill=PURPLE)
            for i, (a, b) in enumerate(rows):
                d.text((140, 850 + i * 48), f"{a}:  {b} evaluations", font=font(30), fill=(RED if i == 2 else INK))
            formula(im, (1500, 770), [(r"B^{d}", ORANGE)], 100, "mm")
            center_text(d, 1500, 860, "exponential in the dimension", 30, RED, True)
    return p


def p_contour(step):
    cx, cy = -0.5, 1.5
    path = [(0, 0), (-0.2, 0.6), (-0.32, 0.96)]
    LS = [5, 1.8, 0.648]
    def p(d, im):
        pl = Plot((130, 190, 890, 950), (-1.5, 0.5), (-0.1, 1.9))
        sub = Image.new("RGB", (760, 760), PANEL)
        sd = ImageDraw.Draw(sub)
        sx = 760 / 2.0
        for L in (0.25, 1, 2.25, 3.5, 5):
            r = math.sqrt(L / 2) * sx
            c = ((cx + 1.5) * sx, (1.9 - cy) * sx)
            sd.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=EDGE, width=3)
            sd.text((c[0] + r * 0.72 + 4, c[1] - r * 0.72 - 24), f"L={L:g}", font=font(24), fill=GREY)
        mask = Image.new("L", (760, 760), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, 759, 759], radius=14, fill=255)
        im.paste(sub, (130, 190), mask)
        d.rounded_rectangle(pl.r, radius=14, outline=EDGE, width=2)
        pl.pt(d, cx, cy, GREEN, 13)
        center_text(d, *pl.P(cx + 0.3, cy + 0.1), "w* = (-0.5, 1.5)", 26, GREEN, True)
        pl.pt(d, 0, 0, INK, 13)
        d.text((pl.px(0) - 190, pl.py(0) - 40), "start (0, 0)", font=font(26, True), fill=INK)
        if step >= 1:
            arrow(d, pl.P(*path[0]), pl.P(*path[1]), RED, 5, 18)
            pl.pt(d, *path[1], RED, 11)
            d.text((pl.px(-0.2) + 18, pl.py(0.6) - 14), "step 1 (-0.2, 0.6)", font=font(26, True), fill=RED)
        if step >= 2:
            arrow(d, pl.P(*path[1]), pl.P(*path[2]), RED, 5, 18)
            pl.pt(d, *path[2], RED, 11)
            d.text((pl.px(-0.32) - 290, pl.py(0.96) - 14), "step 2 (-0.32, 0.96)", font=font(26, True), fill=RED)
        txt = [["Each circle is a level set: all the points with the same loss.", "At the start (0, 0) the loss is 5 (u = 0.5, v = -1.5, L = 2(0.25 + 2.25))."],
               ["Step 1 lands at (-0.2, 0.6), where the loss is 1.8.", "The step is perpendicular to the circle: the gradient is always perpendicular to the contour line."],
               ["Step 2 lands at (-0.32, 0.96), where the loss is 0.648.", "Loss: 5, then 1.8, then 0.648. Each loss is 0.36 times the last (0.6 squared), and the steps get shorter."]][min(step, 2)]
        side_text(d, txt, x=960, y=260, w=860, size=34, title="Contours of the loss")
    return p


def p_issues(step):
    def p(d, im):
        r1, r2 = (120, 230, 920, 830), (1000, 230, 1800, 830)
        p1, p2 = Plot(r1, (-2.8, 2.8), (0, 7.8)), Plot(r2, (-2.8, 2.8), (0, 7.8))
        p1.frame(d)
        if step >= 1:
            p2.frame(d)
        center_text(d, 520, 190, "Too small: very slow", 36, ORANGE, True)
        p1.curve(d, lambda w: w * w, CYAN)
        ws = gd_run(-2.5, 0.02, 12)
        pts = [p1.P(w, w * w) for w in ws]
        d.line(pts, fill=RED, width=3)
        for w in ws:
            p1.pt(d, w, w * w, RED, 6)
        if step >= 1:
            center_text(d, 1400, 190, "Too big: overshoot, may diverge", 36, ORANGE, True)
            p2.curve(d, lambda w: w * w, CYAN)
            ws = [w for w in gd_run(1.0, 1.1, 4) if abs(w) < 2.8]
            pts = [p2.P(w, w * w) for w in ws]
            d.line(pts, fill=RED, width=3)
            for w in ws:
                p2.pt(d, w, w * w, RED, 8)
        if step == 0:
            caption_box(d, "Small gradient, small step: 12 steps with alpha = 0.02 barely move. Many iterations are needed.")
        if step == 1:
            caption_box(d, "alpha = 1.1: factor -1.2, so each step lands farther away: 1, -1.2, 1.44, -1.73 ...")
    return p


CODE_GD = ["def linear_regression_gd(X, y, lr, steps):",
           "    w = 0.0                      # initial weight",
           "    for t in range(steps):",
           "        pred = X * w",
           "        grad = 2 * np.mean((pred - y) * X)",
           "        w = w - lr * grad        # the GD update",
           "    return w"]


def p_code(step):
    X = [1, -1, 1]
    Y = [2, -2, 2]
    def run(lr, n=12):
        w, ws = 0.0, [0.0]
        for _ in range(n):
            g = 2 * sum((w * x - y) * x for x, y in zip(X, Y)) / 3
            w = w - lr * g
            ws.append(w)
        return ws
    def p(d, im):
        d.rounded_rectangle([100, 200, 940, 560], radius=16, fill=PANEL, outline=EDGE, width=2)
        d.text((130, 215), "Python sketch (the recitation's notebook does the same)", font=font(22, italic=True), fill=GREY)
        for i, ln in enumerate(CODE_GD):
            d.text((130, 262 + i * 40), ln, font=font(28, mono=True), fill=(ORANGE if "GD update" in ln else INK))
        text_block(d, (100, 600), "Tiny data: points (1,2), (-1,-2), (1,2). The best weight is w* = 2, and the error shrinks by the factor 1 - 2 lr each step.", 30, GREY, maxw=840)
        pl = Plot((1040, 220, 1830, 760), (0, 12), (-0.5, 4.5))
        pl.frame(d, xt=[0, 4, 8, 12], yt=[0, 2, 4], xl="iteration t", yl="w", fs=22)
        pl.seg(d, (0, 2), (12, 2), GREEN, 3, True)
        center_text(d, 1700, pl.py(2) - 22, "w* = 2", 24, GREEN, True)
        cfg = [(0.1, CYAN, "lr 0.1: 0.8^t, converges quickly"), (0.8, ORANGE, "lr 0.8: -0.6^t, overshoots with corrections"), (1.0, RED, "lr 1: bounces 0, 4, 0, 4: misses")]
        for i, (lr, col, lab) in enumerate(cfg[:max(step, 0)]):
            ws = run(lr)
            pts = [pl.P(t, ws[t]) for t in range(13)]
            d.line(pts, fill=col, width=4)
            for t in range(13):
                pl.pt(d, t, ws[t], col, 5)
            d.text((1050, 860 + i * 44), lab, font=font(28), fill=col)
    return p


def p_zeroone(step):
    def p(d, im):
        pl = Plot((140, 220, 1100, 860), (-3, 3), (-0.4, 1.5))
        pl.frame(d, xt=[-3, -2, -1, 0, 1, 2, 3], yt=[0, 1], xl="margin = y (w . x)   (positive = correct side)", yl="0-1 loss", fs=24)
        pl.seg(d, (-3, 1), (0, 1), CYAN, 7)
        pl.seg(d, (0, 0), (3, 0), CYAN, 7)
        pl.pt(d, 0, 1, CYAN, 11, True)
        pl.pt(d, 0, 0, CYAN, 11)
        if step >= 1:
            center_text(d, *pl.P(-1.5, 1.28), "loss 1, slope 0", 30, ORANGE, True)
            center_text(d, *pl.P(1.5, 0.28), "loss 0, slope 0", 30, ORANGE, True)
            center_text(d, *pl.P(0.0, 0.5), "jump:\nno gradient", 26, RED, True)
        if step == 0:
            side_text(d, ["The loss is 1 when y times w.x is negative (a mistake) and 0 when positive (correct).", "Labels y are -1 or +1."], x=1160, w=680, title="0-1 loss")
        if step == 1:
            side_text(d, ["Wrong side: loss 1, gradient 0. Right side: loss 0, gradient 0.", "GD update: w - alpha x 0 = w. It never moves from its start.", "This motivates smooth losses: the squared loss (video 10) and the logistic loss (video 11)."],
                      x=1160, w=680, title="GD gets no signal", tcolor=RED)
    return p


def p_roadmap_b(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE),
                 color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Video 9a", "The linear rule w.x + b > 0, VC dimension d + 1, and the chord definition of convexity.", CYAN),
                 ("This video, part b", "A convexity toolbox, then gradient descent: how to find the best weights, with step sizes worked by hand.", ORANGE),
                 ("Video 10", "Regression: a smooth loss for predicting numbers, and the closed form.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1:
                arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += derivation_steps("What you need first (1/2): the gradient", [
    (r"\nabla f(\mathbf{x})=\left(\frac{\partial f}{\partial x_1},\ \dots,\ \frac{\partial f}{\partial x_d}\right)", "the gradient: the vector of all partial derivatives (slopes along each axis)",
     "Let's refresh what we need. For a function f of several variables, the gradient is the vector of partial derivatives, one slope for each variable. "
     "A partial derivative is the slope when you change one variable and keep the others fixed. The gradient points in the direction of steepest ascent, uphill. We prove that shortly."),
    (r"f(x,y)=x^{2}+xy+3y^{2}:\qquad \nabla f=(2x+y,\ \ x+6y)", "recitation 1's example: differentiate in x (treat y as a constant), then in y",
     "A tiny example from recitation one. For x squared plus x y plus three y squared, the partial derivative in x is two x plus y, and in y it is x plus six y."),
    (r"\nabla f(1,2)=(2\cdot 1+2,\ \ 1+6\cdot 2)=(4,\ 13)", "plug in the point (1, 2)",
     "At the point one, two, the gradient is four and thirteen. Moving in y changes f much faster than moving in x, so the steepest uphill direction leans toward y."),
], legend=[(r"\nabla f", "gradient (vector of slopes)"), (r"\partial f/\partial x_i", "slope along variable i"), (r"d", "number of variables")], size=56)
SCENES += [
]

# ---------------- Chapter 3: A convexity toolbox ----------------
CH3 = "A convexity toolbox"
SCENES += [
    S(custom("Convex sets (Recitation 2)", p_sets(0)),
      "Recitation two builds a small toolbox for recognizing convex functions. First, convex sets. A set S is convex if for any two points x and y in S, the whole segment between them stays inside S. The left blob is convex. Sets matter because a function can only be convex if its domain, where it is defined, is a convex set."),
    S(custom("Convex sets (Recitation 2)", p_sets(1)),
      "The right shape is not convex. Take x and y at the two tips: the segment between them leaves the set, through the gap."),
]
SCENES += derivation_steps("Example: the unit ball of a norm is convex", [
    (r"\alpha x+(1-\alpha)\,y\in S\qquad\forall\,x,y\in S,\ \ \alpha\in[0,1]", "definition of a convex set: every point on the segment is in S",
     "In symbols: for every x and y in S, and every alpha between zero and one, the mixture alpha x plus one minus alpha times y is in S. As alpha goes from one to zero, it slides from x to y along the segment."),
    (r"\Vert\alpha u+(1-\alpha)v\Vert\ \leq\ \Vert\alpha u\Vert+\Vert(1-\alpha)v\Vert", "triangle inequality: the norm of a sum is at most the sum of the norms",
     "Example: the unit ball, all vectors whose norm is at most one, is convex. Take u and v in the ball. The norm of the mixture is at most the sum of the norms of the two pieces, by the triangle inequality."),
    (r"=\ \alpha\Vert u\Vert+(1-\alpha)\Vert v\Vert\ \leq\ \alpha\cdot 1+(1-\alpha)\cdot 1=1", "pull the non-negative scalars out; both norms are at most 1",
     "Pull the non-negative scalars out. Both norms are at most one, so the total is at most alpha plus one minus alpha, which is one. The mixture is inside the ball. So the ball is convex."),
], legend=[(r"S", "a set"), (r"\alpha", "mixing weight in [0, 1]"), (r"\Vert\cdot\Vert", "a norm (length)")], size=56)
SCENES += [
    S(custom("Convex sets: closure properties", p_inter_b(1)),
      "Theorem: convexity survives three operations. One: the intersection of convex sets, shown as the orange overlap. A segment between two points of the overlap lies in both sets, so it lies in the overlap. Two: the vector sum of two convex sets, C one plus C two, all sums c one plus c two. Three: scaling a convex set by any number lambda."),
]
SCENES += derivation_steps("Proof: the sum of two convex sets is convex", [
    (r"v=v_1+v_2,\quad u=u_1+u_2,\qquad v_1,u_1\in C_1,\ \ v_2,u_2\in C_2", "two points of the sum set, split into their two parts",
     "A proof for the sum. Take two points of the sum set, v and u. Each splits into a part from C one and a part from C two."),
    (r"\alpha v+(1-\alpha)u=(\alpha v_1+(1-\alpha)u_1)+(\alpha v_2+(1-\alpha)u_2)\ \in\ C_1+C_2", "each bracket is a mixture inside a convex set",
     "Mixing v and u mixes the parts separately. The first bracket is a mixture of two points of C one, so it is in C one. The second is in C two. Their sum is in C one plus C two. Done."),
], legend=[(r"C_1,\ C_2", "convex sets"), (r"C_1+C_2", "all sums c1 + c2"), (r"\alpha", "mixing weight")], size=56)
SCENES += [
    S(custom("Commonly used convex functions", p_commonfn_b(2)),
      "Now convex functions. Recitation two lists the common ones. First, e to the a x, for every real a. Its second derivative is a squared times e to the a x, never negative. Second, x to the power a on x at least zero, for a at least one or a at most zero. Its second derivative, a times a minus one times x to the a minus two, is never negative. For a between zero and one, like the square root, the function is concave, not convex."),
    S(custom("Commonly used convex functions", p_commonfn_b(4)),
      "Third, an affine map, A x plus b, is both convex and concave: a straight line. Fourth, the L p norm, for every p at least one. For p equal to one it is the sum of absolute values, for p equal to two the usual length. A slide error to note: the formula must contain absolute values of the entries. For p below one the norm is not convex."),
    S(custom("Convex functions: closure properties", p_closure_b(2)),
      "These rules combine convex functions into new convex functions. One: a non-negative combination of convex functions, such as x squared plus the absolute value of x. "
      "Two: the supremum, the upper envelope, of convex functions. For example, the maximum of x one up to x d is convex, because each x i is linear."),
    S(custom("Convex functions: closure properties", p_closure_b(4)),
      "Three: if h is convex and non-decreasing and g is convex, then h of g is convex. For example, e to the norm of x. Four: the same with k inner functions, h non-decreasing in each argument. A caveat: x squared as the outer function is not non-decreasing on all the reals, so the rule does not directly cover the norm squared. It still holds, because the norm is never negative, and x squared is non-decreasing there."),
]
SCENES += derivation_steps("Why the squared loss is convex", [
    (r"\ell(\mathbf{w})=(\mathbf{w}\cdot\mathbf{x}-y)^{2}\ \ \Rightarrow\ \ \nabla^{2}\ell=2\,\mathbf{x}\,\mathbf{x}^{\top}", "the Hessian of the squared error of one example",
     "A useful application, needed in video ten. The squared error of one example is w dot x minus y, squared. Its matrix of second derivatives, the Hessian, is two times x times x transpose. The recitation's example is similar: the Hessian of the norm of A x minus y, squared, is two A transpose A."),
    (r"\mathbf{v}^{\top}\left(2\mathbf{x}\mathbf{x}^{\top}\right)\mathbf{v}=2\,(\mathbf{x}\cdot\mathbf{v})^{2}\geq 0\ \ \Rightarrow\ \ \mathrm{convex}", "positive semidefinite for every direction v; averages of convex functions are convex",
     "For any direction v, v transpose times that matrix times v equals two times x dot v, squared, never negative. So the matrix is positive semidefinite and the loss is convex. The mean squared error is an average of such terms, a non-negative combination, so it is convex too. A linear model with squared loss has one bottom, and gradient descent will find it."),
], legend=[(r"\ell", "loss of one example"), (r"\nabla^{2}\ell", "Hessian: second derivatives"), (r"\mathbf{x}^{\top}", "x written as a row")], size=54)
SCENES += derivation_steps("Theorem: a local minimum of a convex function is global", [
    (r"x\ \mathrm{local\ minimum},\qquad f(y)<f(x)\ \ \mathrm{for\ some}\ y", "assume the opposite: there is a better point y somewhere",
     "Now the theorem we used all along: in a convex function, every local minimum is a global minimum. The proof is by contradiction. Suppose x is a local minimum, but some other point y has a smaller value."),
    (r"f(\alpha y+(1-\alpha)x)\ \leq\ \alpha f(y)+(1-\alpha)f(x)\ <\ f(x)\qquad(0<\alpha\leq 1)", "convexity (chord above), then f(y) < f(x)",
     "By convexity, the value at the mixture is at most the same mixture of the values. And because f of y is smaller than f of x, that mixture is strictly smaller than f of x. This holds for every alpha above zero."),
    (r"\alpha\to 0:\qquad \alpha y+(1-\alpha)x\ \to\ x\ \ \mathrm{but\ always\ has\ a\ smaller\ value}", "points arbitrarily close to x are strictly better",
     "Now let alpha shrink to zero. The mixture gets arbitrarily close to x, and it always has a strictly smaller value. So x cannot be a local minimum. Contradiction. "
     "Important for the exam: this is exactly why gradient descent on a convex function cannot get stuck in a wrong valley."),
], legend=[(r"f", "a convex function"), (r"x", "a supposed local minimum"), (r"y", "a supposed better point")], size=54)
SCENES += [
    S(custom("First-order condition: above the tangent", p_tangent_b(1)),
      "Two more characterizations. First, with derivatives. Take f of x equals x squared and its tangent line at v equals one: the tangent is y equals f of one plus f prime of one times x minus one, which is two x minus one."),
    S(custom("First-order condition: above the tangent", p_tangent_b(2)),
      "For a convex function the curve always lies above each of its tangent lines. At u equal to minus one point five, the curve is at two point two five, and the tangent is at minus four."),
]
SCENES += derivation_steps("First-order condition", [
    (r"f(u)\ \geq\ f(v)+f'(v)\,(u-v)\qquad\mathrm{for\ all}\ u,\,v", "one variable: the function lies above its tangent line at v",
     "In symbols, for a differentiable function of one variable: f is convex exactly when f of u is at least f of v plus f prime of v times u minus v, for all u and v."),
    (r"f(u)\ \geq\ f(v)+\langle\nabla f(v),\ u-v\rangle", "several variables: the gradient replaces the slope, the dot product replaces the product",
     "For several variables, the gradient replaces the slope, and the dot product replaces the multiplication."),
    (r"\nabla f(v)=0\ \ \Rightarrow\ \ f(u)\geq f(v)\ \ \mathrm{for\ all}\ u", "a flat point of a convex function is a global minimum",
     "A consequence. If the gradient at v is zero, the extra term vanishes, so f of u is at least f of v for every u. A stationary point of a convex differentiable function is a global minimizer. Setting the gradient to zero finds the answer."),
], legend=[(r"f'(v)", "slope at v"), (r"\langle a,b\rangle", "dot product"), (r"\nabla f(v)", "gradient at v")], size=56)
SCENES += [
    S(custom("Second-order condition: the Hessian", p_hessian_b(0)),
      "Second, with second derivatives. For one variable, a twice differentiable f is convex exactly when f double prime is at least zero everywhere. For several variables, the Hessian, the matrix of all second derivatives, must be positive semidefinite: all its eigenvalues at least zero. Example: x squared plus x y plus three y squared. The Hessian is the constant matrix two, one, one, six."),
    S(custom("Second-order condition: the Hessian", p_hessian_b(1)),
      "Its trace is eight and its determinant is two times six minus one, which is eleven. So the eigenvalues solve lambda squared minus eight lambda plus eleven, which gives four plus or minus the square root of five: about six point two four and one point seven six. "
      "Both are positive, so the function is convex, a bowl."),
    S(custom("Second-order condition: the Hessian", p_hessian_b(2)),
      "Now two examples that older exams ask. The function x times y has the Hessian zero, one, one, zero, with eigenvalues plus one and minus one. One is negative, so x y is not convex; along the direction one, minus one it equals minus t squared. "
      "The function x squared plus six y squared has the Hessian two, zero, zero, twelve. Both eigenvalues are non-negative, so it is convex. Important for the exam: this exact pair appeared in an older exam.",
      exam="Is f(x,y) convex? Hessian eigenvalues"),
]


def p_gdcode(step):
    def p(d, im):
        d.rounded_rectangle([100, 200, 960, 600], radius=16, fill=PANEL, outline=EDGE, width=2)
        d.text((130, 215), "Lecture slide 31: the code", font=font(28, True), fill=PURPLE)
        lines = ["def GD(w, L, grad, n_steps, alpha):", "    for i in range(n_steps):", "        w = w - alpha * grad(w)", "    return w, L(w)"]
        for i, ln in enumerate(lines):
            d.text((130, 275 + i * 50), ln, font=font(30, mono=True), fill=(ORANGE if "alpha * grad" in ln else INK))
        text_block(d, (130, 500), "grad(w) returns the gradient of L at w. alpha is the step size.", 28, GREY, maxw=800)
        if step >= 1:
            d.rounded_rectangle([1000, 200, 1820, 600], radius=16, fill=CARD, outline=CYAN, width=3)
            d.text((1030, 215), "Recitation 5 slide 27: the algorithm", font=font(28, True), fill=CYAN)
            steps = ["1. Initialize a random weight vector w(0).", "2. While not converged:", "     compute the gradient of L at w(t)", "     update  w(t+1) = w(t) - eta * gradient", "3. Return w(T)."]
            for i, ln in enumerate(steps):
                d.text((1030, 275 + i * 50), ln, font=font(30), fill=INK)
        if step >= 2:
            box(d, (100, 660, 1820, 780), "alpha (lecture) = eta (recitation) = learning rate = step size.  All the same thing.", fill=PALE_OR, outline=ORANGE, size=36)
            text_block(d, (100, 830), "Stop when the gradient is (almost) 0, or when w stops changing by more than a small threshold, or after a fixed number of steps.", 34, INK, maxw=1700)
    return p


# ---------------- Chapter 4: Optimization and the gradient idea ----------------
CH4 = "Optimization and the gradient idea"
_opt0 = len(SCENES)
SCENES += derivation_steps("Optimization", [
    (r"w^{*}=\arg\min_{\mathbf{w}}\,L(\mathbf{w})", "find the input that gives the smallest output",
     "Now the real topic. Optimization means finding the input with the best output: w star is the argument that minimizes the loss L. Recitation five motivates it: the loss measures how bad a model is on the training set, and we want the smallest risk. Sometimes that is easy, as in linear regression next video, but often it is not."),
    (r"\min_{w}(w-1)^{2}:\qquad L'(w)=2(w-1)=0\ \Rightarrow\ w^{*}=1", "tiny problems: set the derivative to zero",
     "For a tiny problem like minimizing w minus one, squared, calculus is enough: differentiate, set to zero, and get w star equal to one. "
     "But the lecturer stressed that we look for a general method, because later we meet functions that cannot be solved analytically."),
], legend=[(r"w^{*}", "the best weights"), (r"\arg\min", "the input that minimizes"), (r"L", "loss function")], size=60)
SCENES[_opt0].chapter = CH4
SCENES += [
    S(custom("Simplest approach: brute force", p_brute(0)),
      "The simplest approach is brute force. Quantize each weight to a grid of B values, try every combination, and keep the best."),
    S(custom("Simplest approach: brute force", p_brute(1)),
      "Two problems. First, the answer is limited by the grid. Here the true minimum is at one point five, but we only test whole numbers, so we never see it. The lecturer's remark: maybe one point five is the minimum and we did not test it. Second, the cost: with d weights and B values each, there are B to the power d combinations."),
    S(custom("Simplest approach: brute force", p_brute(2)),
      "With a hundred values per weight, one weight costs a hundred evaluations, two weights ten thousand, and ten weights ten to the power twenty. Modern models have millions of weights. Brute force is hopeless: exponential in the dimension."),
    S(custom("The gradient-based idea", p_bowl(0)),
      "The better idea, from slide twenty-eight: use the slope. Picture a bowl: the horizontal axis is the weight, the vertical axis is the cost. Start at some initial weight, which can be random. "
      "The everyday picture is a hiker in fog who cannot see the valley but can feel the slope under their feet."),
    S(custom("The gradient-based idea", p_bowl(1)),
      "At the current point, compute the gradient, the slope of the tangent line. Here the slope is positive: the cost rises to the right, so downhill is to the left."),
    S(custom("The gradient-based idea", p_bowl(2)),
      "So move in the direction opposite to the gradient, a small step, and repeat from the new point. The steps lead down to the minimum cost. That is the whole idea. The details are the size of each step."),
]
SCENES += derivation_steps("Why minus the gradient? The steepest direction", [
    (r"\nabla f\cdot u=\Vert\nabla f\Vert\cos\theta", "rate of change of f along a unit direction u = dot product of the gradient with u; theta is the angle between them",
     "Why does the gradient point uphill? Take any unit direction u. The rate at which f changes when we move along u equals the dot product of the gradient with u, which is the length of the gradient times the cosine of the angle theta between them."),
    (r"\theta=0:\ \mathrm{up\ fastest},\qquad \theta=180^{\circ}:\ \mathrm{down\ fastest}\ (u=-\nabla f/\Vert\nabla f\Vert)", "the cosine is largest at 0 and smallest at 180 degrees",
     "The cosine is largest when theta is zero, so moving along the gradient goes up fastest. It is smallest, minus one, when theta is one hundred eighty degrees, so moving against the gradient goes down fastest. That is why gradient descent subtracts the gradient. Geometrically, the gradient holds the d slopes of the tangent, one per axis, as the recitation's picture of the tangent at x equals one shows."),
    (r"\nabla f(1,2)=(4,13):\ \ u=(1,0)\to 4,\ \ u=(0,1)\to 13,\ \ u\parallel\nabla f\to 13.6", "the earlier example: along the gradient the rate is its length, the square root of 185",
     "Check with the earlier example, where the gradient at one, two is four, thirteen. Moving along x gives rate four, along y gives thirteen, and along the gradient direction gives the length of the gradient, the square root of one hundred eighty-five, about thirteen point six. The largest."),
], legend=[(r"u", "a unit direction (length 1)"), (r"\theta", "angle between u and the gradient"), (r"\Vert\nabla f\Vert", "length of the gradient")], size=54)

# ---------------- Chapter 5: Gradient descent in one variable ----------------
CH5 = "Gradient descent in one variable"
_cs = derivation_steps("First attempt: a constant step size", [
    (r"w\ \leftarrow\ w-\alpha\,\mathrm{sign}\left(L'(w)\right)", "move a fixed distance alpha against the sign of the slope",
     "First attempt, slide twenty-nine: always move the same distance in the downhill direction. The new w is the old w minus alpha times the sign of the gradient, which is plus or minus one. Slide twenty-nine says plainly: not a good idea."),
    (r"L(w)=w^{2},\quad L'(w)=2w,\quad \alpha=0.1", "the slide's example; the step size 0.1 is read off its table",
     "The example is L of w equals w squared, with gradient two w. The slide does not write the step size, but its table shows it is zero point one."),
], legend=[(r"\alpha", "constant step size"), (r"\mathrm{sign}", "+1, 0 or -1"), (r"L'(w)", "slope = gradient in 1D")], size=60)
_cs[0].chapter = CH5
SCENES += _cs
SCENES += [
    S(custom("First attempt: a constant step size", p_const_tab(1, 4, note=["Rule: w becomes w minus 0.1 times the sign of 2w.", "Start at w = 1."])),
      "Start at w equal to one: the loss is one, the gradient is two, so we move to zero point nine. Then zero point eight, zero point seven, and so on, one tenth at a time."),
    S(custom("First attempt: a constant step size", p_const_tab(1, 11, hl=(10,))),
      "After ten steps we land exactly on zero, where the gradient is zero and we stop. It worked, but only because the start, one, is an exact multiple of the step, zero point one. As the lecturer said, this is the lucky case. Now a different start."),
    S(custom("Constant step size fails", p_const_tab(0.95, 9)),
      "Slide thirty: start at zero point nine five. The same rule gives zero point eight five, zero point seven five, and so on, in steps of zero point one."),
    S(custom("Constant step size fails", p_const_tab(0.95, 12, hl=(9, 10, 11), note=["It bounces forever between 0.05 and -0.05 and never reaches 0."])),
      "At step ten we are at zero point zero five, and the next step jumps to minus zero point zero five, past the minimum. Then back to plus zero point zero five, forever. We never reach zero, even though the gradient is tiny. The moral: a constant step cannot settle down. The step must shrink near the minimum."),
]
SCENES += derivation_steps("Gradient descent", [
    (r"\mathbf{w}_{t+1}=\mathbf{w}_t-\alpha\,\nabla_{\mathbf{w}}L(\mathbf{w}_t)", "the step is PROPORTIONAL to the gradient",
     "The fix, slide thirty-one: make the step proportional to the gradient. The new weights equal the old weights minus alpha times the gradient at the old weights. Far from the minimum the slope is steep, so the step is big. Near the minimum the slope is gentle, so the step is small. The step shrinks by itself. Alpha is the step size, or learning rate, a hyperparameter we choose."),
], legend=[(r"\mathbf{w}_t", "weights at step t"), (r"\alpha", "step size (learning rate)"), (r"\nabla L", "gradient of the loss")], size=64)
SCENES += [
    S(custom("Gradient descent: the code", p_gdcode(0)),
      "Here is the lecture's code. The function GD takes the starting weights, the loss, a function that returns the gradient, the number of steps, and alpha. In a loop, it updates w equals w minus alpha times the gradient, and returns the final weights and loss."),
    S(custom("Gradient descent: the code", p_gdcode(1)),
      "Recitation five writes the same algorithm in words: initialize a random weight vector, then while not converged, compute the gradient and update, and return the last weights."),
    S(custom("Gradient descent: the code", p_gdcode(2)),
      "Note the names: alpha in the lecture and eta in the recitation are the same learning rate. In the version we learn, it is fixed for all steps. Stopping rules: the gradient is almost zero, the weights barely change, or a fixed number of steps."),
]
SCENES += derivation_steps("Example of GD for w squared", [
    (r"L=w^{2}:\qquad w\ \leftarrow\ w-\alpha\cdot 2w=(1-2\alpha)\,w", "the gradient is 2w, so every step multiplies w by the same factor",
     "Let's run gradient descent on w squared. The gradient is two w, so the update is w minus alpha times two w, which equals one minus two alpha, times w. Every step multiplies w by the same factor, one minus two alpha."),
    (r"w_t=(1-2\alpha)^{t}\,w_0", "after t steps: the factor to the power t",
     "After t steps, w equals w zero times that factor to the power t. If the factor has size less than one, w shrinks to zero."),
    (r"\alpha=0.1,\ w_0=0.95:\ \ w_1=0.8\cdot 0.95=0.76,\ \ w_2=0.8\cdot 0.76=0.608", "factor 1 - 0.2 = 0.8",
     "With alpha equal to zero point one the factor is zero point eight. Starting from zero point nine five, as in the failing example: zero point seven six, then zero point six zero eight, then zero point four eight six four. Compare with the constant step: the same start now converges."),
], legend=[(r"\alpha", "step size"), (r"w_t", "weight after t steps"), (r"1-2\alpha", "shrink factor per step")], size=60)
SCENES += [
    S(custom("Example of GD for w squared", p_gd_tab(6)),
      "Here is the table from slide thirty-two. Each row shows w, the loss w squared, the gradient two w, and the next w. The first row: zero point nine five, loss zero point nine zero two five, gradient one point nine, next w zero point seven six."),
    S(custom("Example of GD for w squared", p_gd_tab(14)),
      "After eighteen steps w is about zero point zero two one four. Check: zero point nine five times zero point eight to the power seventeen. In the graph, cyan is gradient descent, shrinking smoothly. Orange is the constant step, which bounces at zero point zero five. Gradient descent gets closer and closer."),
]
SCENES += [
    S(custom("Worked example: which step size?", p_alpha_grid(2)),
      "Worked example from slide thirty-three: which step size? Loss w squared, start at w equal to one, so w times one minus two alpha at each step. Alpha zero point one: factor zero point eight. W goes one, point eight, point six four, sliding down slowly. Alpha zero point five: factor zero, and w lands exactly on zero in one step. The lecturer said he was very lucky."),
    S(custom("Worked example: which step size?", p_alpha_grid(4)),
      "Alpha zero point nine: factor minus zero point eight. W goes one, minus zero point eight, zero point six four: it overshoots to the other side each time, but the distance shrinks, so it still converges. The check mark on the slide means converges, not ideal. Alpha one point two: factor minus one point four. W goes one, minus one point four, one point nine six: each step lands farther away. It diverges."),
    S(custom("Which step sizes converge?", p_alpha_line(2, [(0.1, "slides down", GREEN), (0.5, "one step", GREEN), (0.9, "overshoots, converges", ORANGE), (1.0, "bounces forever", ORANGE), (1.2, "diverges", RED)], 1, "")),
      "Let's collect the pattern. The error is multiplied by one minus two alpha each step. It shrinks if the size of that factor is less than one, which means alpha strictly between zero and one. Alpha equal to one gives factor minus one: w bounces between plus and minus its start forever. Above one, it diverges. Important for the exam: you may be asked which step sizes converge, or to compute the first steps. Both the initialization and alpha matter.",
      exam="GD step size: converge, bounce or diverge"),
    S(custom("Which step sizes converge?", p_alpha_line(2, [(0.1, "slides down", GREEN), (0.5, "one step", GREEN), (0.9, "overshoots, converges", ORANGE), (1.0, "bounces forever", ORANGE), (1.2, "diverges", RED)], 2, "")),
      "In symbols: converges exactly when the size of one minus two alpha is less than one, which is when alpha is between zero and one. For a different loss the border moves: it depends on the curvature, how sharply the bowl bends. The lecturer's Moed B asks the practical version: a loss that falls and then fluctuates wildly means the learning rate is too high, so you decrease it.",
      exam="GD step size: converge, bounce or diverge"),
]
SCENES += pause_question(
    "Gradient descent on f(x) = x^2 with fixed step eta = 0.75, starting at x0 = -2. What are x1, x2, x3?",
    ["1, -0.5, 0.25", "-0.5, 0.25, -0.125", "1, 0.5, 0.25", "-2, -2, -2"], 0,
    "f'(x) = 2x, so x_{t+1} = x_t - 0.75 * 2 x_t = -0.5 x_t. From -2: 1, -0.5, 0.25. The factor is -0.5: it flips sign and shrinks. (Like 2022 Moed B, Q13.)",
    "Pause question, from an older exam. Gradient descent on f of x equals x squared, with a fixed step eta of zero point seven five, starting at x zero equal to minus two. What are x one, x two and x three?",
    "The derivative is two x, so the update is x minus zero point seven five times two x, which is minus zero point five times x. From minus two: x one is one, x two is minus zero point five, x three is zero point two five. The answer is A. The factor is minus zero point five, so it flips sign and shrinks.")


# ---------------- Chapter 6: Gradient descent in two variables ----------------
CH6 = "Two variables and pitfalls"
_m = derivation_steps("Example of multivariate GD", [
    (r"L(\mathbf{w})=(w_1+w_2-1)^{2}+(w_1-w_2+2)^{2}", "a loss with two weights: a sum of two squares",
     "Now two weights. The loss on slide thirty-four is a sum of two squares: w one plus w two minus one, squared, plus w one minus w two plus two, squared. The gradient now has two components, one partial derivative per weight."),
    (r"\frac{\partial L}{\partial w_1}=2(w_1+w_2-1)+2(w_1-w_2+2)=4w_1+2", "chain rule on each square: 2 x bracket x derivative of the bracket (1 for w1 in both)",
     "For the first partial derivative, differentiate each square with the chain rule: two times the bracket times the derivative of the bracket, which is one for w one in both. We get four w one plus two."),
    (r"\frac{\partial L}{\partial w_2}=2(w_1+w_2-1)-2(w_1-w_2+2)=4w_2-6", "the bracket derivatives for w2 are +1 and -1, so the terms subtract",
     "For the second, the derivative of the first bracket is plus one and of the second is minus one, so the two terms subtract, and we get four w two minus six."),
    (r"\nabla L=[\,4w_1+2,\ \ 4w_2-6\,]=\mathbf{0}\ \Rightarrow\ \mathbf{w}^{*}=(-0.5,\ 1.5)", "set both partial derivatives to zero",
     "The gradient is the vector four w one plus two, four w two minus six. Setting both to zero gives the minimizer, w one equal to minus zero point five and w two equal to one point five."),
    (r"u=w_1+0.5,\ v=w_2-1.5:\qquad L=2u^{2}+2v^{2}", "shifting the origin to w*: a perfectly round bowl",
     "A nice insight: shift the coordinates, u equal to w one plus a half and v equal to w two minus one and a half. Then the loss is two u squared plus two v squared, a perfectly round bowl centered at w star. Its contour lines are circles."),
], legend=[(r"w_1,\ w_2", "the two weights"), (r"\partial L/\partial w_i", "partial derivative"), (r"\mathbf{w}^{*}", "the minimizer")], size=52)
_m[0].chapter = CH6
SCENES += _m
SCENES += derivation_steps("Worked example: two steps of GD in 2D", [
    (r"\mathbf{w}_0=(0,0):\qquad \nabla L(0,0)=(4\cdot 0+2,\ \ 4\cdot 0-6)=(2,\ -6)", "the gradient at the start",
     "Worked example, slide thirty-five. Start at the origin, with alpha equal to zero point one. The gradient there is two, minus six."),
    (r"\mathbf{w}_1=(0,0)-0.1\,(2,-6)=(-0.2,\ 0.6)", "step 1: subtract alpha times the gradient, coordinate by coordinate",
     "Step one: subtract zero point one times the gradient, coordinate by coordinate. Zero minus zero point two is minus zero point two. Zero minus zero point one times minus six is plus zero point six. So w one is minus zero point two, zero point six."),
    (r"\nabla L(-0.2,0.6)=(4\cdot(-0.2)+2,\ \ 4\cdot 0.6-6)=(1.2,\ -3.6)", "recompute the gradient at the NEW point",
     "Now recompute the gradient at the new point. Four times minus zero point two, plus two, is one point two. Four times zero point six, minus six, is minus three point six. The gradient got smaller: we are closer to the bottom."),
    (r"\mathbf{w}_2=(-0.2,0.6)-0.1\,(1.2,-3.6)=(-0.32,\ 0.96)", "step 2",
     "Step two: minus zero point two minus zero point one two is minus zero point three two. Zero point six plus zero point three six is zero point nine six. So w two is minus zero point three two, zero point nine six, moving toward the minimizer at minus zero point five, one point five. Important for the exam: running two or three steps by hand with exact arithmetic is a typical question. Always recompute the gradient at the new point."),
], legend=[(r"\mathbf{w}_t", "weights at step t"), (r"\nabla L", "gradient: [4w1 + 2, 4w2 - 6]"), (r"\alpha=0.1", "step size")], size=54, exam="Run GD by hand: 2-3 steps")
SCENES += [
    S(custom("Two steps of GD: the contours", p_contour(0)),
      "Here is the picture from the slide. The circles are the level sets of the loss, with values zero point two five, one, two point two five, three point five, and five. The star in the middle is the minimizer. We start at the origin, where the loss is five."),
    S(custom("Two steps of GD: the contours", p_contour(1)),
      "Step one moves to minus zero point two, zero point six, where the loss is one point eight. The step is perpendicular to the circle, because the gradient is always perpendicular to the contour line."),
    S(custom("Two steps of GD: the contours", p_contour(2)),
      "Step two moves to minus zero point three two, zero point nine six. The steps get shorter, because the gradient shrinks."),
]
SCENES += derivation_steps("How fast do we converge, and for which alpha?", [
    (r"\mathbf{w}_{t+1}-\mathbf{w}^{*}=(1-4\alpha)\,(\mathbf{w}_t-\mathbf{w}^{*})", "each step multiplies the distance to w* by the same factor",
     "Because the loss is a round bowl, each step multiplies the distance to the minimizer by the same factor, one minus four alpha. With alpha zero point one, that factor is zero point six."),
], legend=[(r"\alpha", "step size"), (r"1-4\alpha", "shrink factor per step"), (r"\mathbf{w}^{*}", "the minimizer")], size=56)
SCENES += [
    S(custom("Which alpha converges in 2D?", p_alpha_line(4, [(0.1, "factor 0.6", GREEN), (0.25, "one step", GREEN), (0.4, "overshoots, converges", ORANGE), (0.5, "bounces forever", ORANGE), (0.6, "diverges", RED)], 2, "")),
      "For which alpha does it converge? The factor one minus four alpha must have size less than one, so alpha is between zero and zero point five. Alpha equal to zero point two five gives factor zero, and we land on w star in one step. A note on the slide: it says alpha above zero point five diverges. At exactly zero point five the factor is minus one and the iterates bounce forever, so that does not converge either. Compared with the one-variable bowl, whose limit was one, the curvature here is twice as large, so the limit is half."),
    S(slide_image(R5, 28, "Recitation 5, slide 28: a non-convex surface and its field of negative gradients: downhill, but to different valleys.", "3D illustration of gradient descent"),
      "Recitation five shows the same idea in three dimensions. On the left, a bumpy, non-convex surface. On the right, the field of negative gradients: at every point an arrow points downhill, and arrows are short where the surface is flat. Following the arrows leads downhill, but with several valleys, different starting points end in different minima."),
    S(slide_image(R5, 29, "Recitation 5, slide 29: a convex bowl. All arrows point to the single minimum and get longer with the distance.", "Gradient vector field: a convex function"),
      "For a convex bowl, every arrow points to the single minimum, and the arrows are longer farther away. From any start, with a suitable learning rate, gradient descent goes to the global minimum. That is the payoff of convexity."),
]

# ---------------- Chapter 7: When GD struggles, code and the 0-1 loss ----------------
CH7 = "When GD struggles"
SCENES += [
    S(custom("Gradient descent issues", p_issues(0)),
      "Recitation five lists three issues with gradient descent. First, small gradients give small steps and many iterations: near a flat region the steps shrink, and convergence takes a long time."),
    S(custom("Gradient descent issues", p_issues(1)),
      "Second, a high learning rate may speed things up but can overshoot and even diverge, as with alpha one point one here: the factor is minus one point two, so each step lands farther away. Third, with large datasets, computing the gradient over all training samples is expensive. That motivates stochastic gradient descent, in video eleven."),
    S(custom("GD in linear regression: code", p_code(1)),
      "The recitation's code example runs gradient descent for linear regression, with three interesting parameters: the learning rate, the initial weight and bias, and the number of iterations. A tiny version: data one, two; minus one, minus two; one, two; the best weight is two. With learning rate zero point one, the error shrinks by zero point eight each step, so it converges quite quickly."),
    S(custom("GD in linear regression: code", p_code(3)),
      "Learning rate zero point eight: factor minus zero point six. The weight overshoots, then corrects, with the error shrinking. Learning rate one: factor minus one, so w bounces between zero and four forever and completely misses. Exactly the three behaviors the recitation describes. On the recitation's data the exact limits depend on the curvature, but the pattern is the same."),
    S(custom("Gradient of the 0-1 loss (slide 36)", p_zeroone(0)),
      "One last slide, which belongs to video eleven, so only briefly. So far we measured risk by the number of mistakes. The zero-one loss is one when y times w dot x is negative, a mistake, with labels plus or minus one, and zero when it is positive."),
    S(custom("Gradient of the 0-1 loss (slide 36)", p_zeroone(1)),
      "On the wrong side, the loss is one and the gradient is zero. On the right side, the loss is zero and the gradient is zero. At the boundary the gradient is undefined. So gradient descent never moves from its starting weights. Important for the exam: gradient descent cannot move where the gradient is zero. This is why we need smooth losses, like the squared loss next video and the logistic loss after that.",
      exam="GD cannot move where the gradient is 0"),
]

# ---------------- Chapter 8: Mix-ups and summary ----------------
SCENES += [
]

# ---------------- Chapter: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "w.x + b = 0 is the boundary. Multiplying w and b by a positive k gives the SAME classifier.",
        "VCdim of linear models is d + 1, not d. Collinear 1, 0, 1 does not lower it. Infinite class, finite VCdim.",
        "Convex means the chord is ABOVE the graph. |w| is convex despite its corner; w^3 is not.",
        "Gradient descent SUBTRACTS the gradient, and recomputes it at every new point.",
        "Constant step bounces. For w^2: factor 1 - 2 alpha, converges for 0 < alpha < 1 (2D example: 0 to 0.5).",
        "The zero-one loss has gradient zero: gradient descent never moves."]),
      "Common mix-ups. One: multiplying w and b by a positive number gives the same classifier. "
      "Two: the VC dimension of linear models is d plus one, not d, and collinear points labeled one, zero, one do not lower it. "
      "Three: an infinite class can have a finite VC dimension. Four: convex means the chord is above the graph, so the absolute value is convex and w cubed is not. "
      "Five: gradient descent subtracts the gradient, recomputed at every new point. For w squared it converges for alpha between zero and one, and in our two-variable example between zero and a half. "
      "Six: the zero-one loss has gradient zero, so gradient descent never moves.", chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Linear model: sign of w.x + b, bias trick x = [1, x1, ...], w = [b, w1, ...]. Example w = [-38, 1, 0.2]: (37, 8) gives 0.6, sick.",
        "VCdim of linear models in R^d = d + 1: origin and e1..ed shattered (b = y0, wi = 2 yi); Radon rules out d + 2 points.",
        "Convex: chord above graph, L'' >= 0 or Hessian PSD. Local minimum = global minimum.",
        "Gradient descent: w <- w - alpha * gradient. For w^2 converges iff 0 < alpha < 1.",
        "2D example: (0,0) -> (-0.2, 0.6) -> (-0.32, 0.96), minimizer (-0.5, 1.5)."]),
      "Summary. A linear model predicts with the sign of w dot x plus b, with the bias hidden in the first weight. "
      "Its VC dimension is d plus one: the origin and the unit vectors are shattered, and Radon's theorem rules out d plus two points. "
      "A convex function has chords above its graph, or a positive semidefinite Hessian, and its local minima are global. "
      "Gradient descent subtracts alpha times the gradient. For w squared it converges exactly when alpha is between zero and one, and our two-variable example went from the origin to minus zero point two, zero point six, then minus zero point three two, zero point nine six."),
    S(bullets("Answer from memory before video 10", [
        "1. Write the linear rule with the bias trick. What is the VC dimension of linear models in d dimensions, and how do the lower and upper bounds go?",
        "2. State the chord definition of convexity. Is w^3 convex? Is |w|? Why does convexity help?",
        "3. Write the gradient descent update. For w^2, what is the factor per step, and for which alpha does it converge? Why does the zero-one loss defeat it?"]),
      "Before video ten, answer from memory. One: write the linear rule with the bias trick, give the VC dimension of linear models, and sketch the lower and upper bounds. "
      "Two: state the chord definition of convexity, and say whether w cubed and the absolute value of w are convex. "
      "Three: write the gradient descent update; for w squared, what is the factor per step, and for which alpha does it converge? Why does the zero-one loss defeat it? Next video: gradient descent for regression."),
]

QUESTIONS = [{'q': 'A linear classifier has w = [-38, 1, 0.2] (bias, temperature, coughs). A patient has temperature 37 and 8 coughs per minute. What '
       'does it predict?',
  'options': ['Healthy, the value is -1', 'Sick, the value is 0.6', 'Sick, the value is 7.6', 'Healthy, the value is 0'],
  'answer': 1,
  'explain': '-38 + 37 + 0.2 x 8 = -1 + 1.6 = 0.6 > 0, so the rule says sick.'},
 {'q': 'After the bias trick, which pair of vectors satisfies w_new . x_new = w . x + b?',
  'options': ['x_new = [x1, x2, 1], w_new = [b, w1, w2]',
              'x_new = [1, x1, x2], w_new = [b, w1, w2]',
              'x_new = [1, x1, x2], w_new = [w1, w2, b]',
              'x_new = [b, x1, x2], w_new = [1, w1, w2]'],
  'answer': 1,
  'explain': 'The constant 1 in x_new must sit in the same position as b in w_new, so that b x 1 + w1 x1 + w2 x2 = w.x + b. The lecture '
             'puts both first.'},
 {'q': 'What is the VC dimension of linear classifiers in R^5 (5 features, with a bias)?',
  'options': ['5', '6', '10', 'Infinite'],
  'answer': 1,
  'explain': 'd + 1 = 6. The origin and the 5 unit vectors are shattered; no 7 points are (Radon). (Like the VC questions of 2026 '
             'Moed A Q1 and Moed B Q5.)',
  'exam': True},
 {'q': 'In the lower-bound proof for linear models, how are the weights chosen for the labels y0, ..., yd in {-1, +1}?',
  'options': ['b = y0 and w_i = 2 y_i', 'b = 0 and w_i = y_i', 'b = 2 y0 and w_i = y_i', 'w_i = b = 1'],
  'answer': 0,
  'explain': 'At the origin the value is b = y0. At e_i the value is 2 y_i + y0, which has the sign of y_i because |2 y_i| = 2 > |y0| = 1.',
  'exam': True},
 {'q': 'Why can no 4 points in the plane be shattered by lines? Which statement is the heart of the argument?',
  'options': ['Four points always lie on one line',
              'Any 4 points split into two groups whose convex hulls share a point; labeling the groups + and - is impossible',
              'Lines have only 3 parameters, so they can make only 3 labelings',
              'A line can only separate 3 points at a time because it has 3 sides'],
  'answer': 1,
  'explain': 'This is Radon: a half-plane with group A on its + side contains hull(A), and the same for B on the - side, but the shared '
             'point z is in both hulls.',
  'exam': True},
 {'q': 'Which function is NOT convex?',
  'options': ['L(w) = w^2', 'L(w) = |w|', 'L(w) = (w^2 - 1)^2', 'L(w) = e^w'],
  'answer': 2,
  'explain': "The chord between its two minima w = -1 and w = 1 is at height 0, below the curve at w = 0 (height 1). Also L'' = 12 w^2 - 4 "
             '< 0 for |w| < 0.58. (Like 2019 Moed B, Q2 and 2019 Moed A, Q4 in the older exams.)',
  'exam': True},
 {'q': 'Prove that the VC dimension of linear classifiers in the plane is at least 3 and at most 3. Use the two-part recipe.',
  'open': True,
  'explain': 'At least 3: take the points (0,0), (1,0), (0,1). For labels y0, y1, y2 in {-1,+1} use b = y0 and w = (2 y1, 2 y2). The value '
             'at the origin is y0; at (1,0) it is 2 y1 + y0, sign y1; at (0,1) it is 2 y2 + y0, sign y2. All 8 labelings. At most 3: for '
             'any 4 points either one lies in the triangle of the other three (label the three outer + and the inner -, a half-plane '
             'holding the three holds the inner point) or they are in convex position (label one diagonal + and the other -, the diagonals '
             'cross). Collinear cases are similar. So no 4 points are shattered.',
  'exam': True},
 {'q': 'Gradient descent on L(w) = w^2 with step size alpha = 0.25, starting at w0 = 1. What is w2?',
  'options': ['0.5', '0.25', '0', '-0.5'],
  'answer': 1,
  'explain': "L'(w) = 2w, so the factor is 1 - 2 x 0.25 = 0.5. w1 = 0.5, w2 = 0.25.",
  'exam': True},
 {'q': 'For L(w) = w^2, which step sizes alpha > 0 make gradient descent converge to 0 from any start?',
  'options': ['0 < alpha < 0.5', '0 < alpha < 1', '0 < alpha < 2', 'any alpha > 0'],
  'answer': 1,
  'explain': 'w(t+1) = (1 - 2 alpha) w(t) converges iff |1 - 2 alpha| < 1, i.e. 0 < alpha < 1. At alpha = 1 the factor is -1 and w bounces '
             'between +w0 and -w0 forever. (Like 2022 Moed B Q13 and the idea of 2026 Moed B Q12.)',
  'exam': True},
 {'q': 'Gradient descent on the 2D loss L = (w1 + w2 - 1)^2 + (w1 - w2 + 2)^2 starts at (0, 0) with alpha = 0.1. Where is w after one '
       'step?',
  'options': ['(0.2, -0.6)', '(-0.2, 0.6)', '(-0.5, 1.5)', '(2, -6)'],
  'answer': 1,
  'explain': 'The gradient is [4 w1 + 2, 4 w2 - 6] = (2, -6) at the origin. w1 = (0,0) - 0.1 (2, -6) = (-0.2, 0.6). Option A forgets the '
             'minus sign (it climbs uphill).',
  'exam': True},
 {'q': 'The loss on a network training run falls in the first epochs and then jumps up and down without settling. The most likely cause?',
  'options': ['The learning rate is too high', 'The learning rate is too low', 'The loss is convex', 'The weights were initialized at 0'],
  'answer': 0,
  'explain': 'Large steps overshoot the bottom of the valley from wall to wall. The fix is a smaller learning rate. (Like 2026 Moed '
             'B, Q12b.)',
  'exam': True},
 {'q': 'Which function of (x, y) is convex?',
  'options': ['x y', 'x^2 + 6 y^2', '-x^2 - y^2', 'x^2 - y^2'],
  'answer': 1,
  'explain': 'The Hessian of x^2 + 6y^2 is diag(2, 12), both eigenvalues non-negative: convex. The Hessian of xy is [[0,1],[1,0]] with '
             'eigenvalues +1 and -1: not convex. (Like 2019 Moed A Q4 in the older exams.)',
  'exam': True},
 {'q': 'Explain why a constant step size fails and how gradient descent fixes it. Use L = w^2 started at 0.95 with alpha = 0.1 as the '
       'example, and state the convergence condition on alpha.',
  'open': True,
  'explain': 'A constant step moves 0.1 against the sign of the slope regardless of how close we are. From 0.95 it reaches 0.05, then '
             'jumps to -0.05 and back, forever: it can never settle. Gradient descent makes the step proportional to the gradient, w <- w '
             "- alpha L'(w) = (1 - 2 alpha) w, so the steps shrink as we approach the minimum: 0.95, 0.76, 0.608, ... It converges iff |1 "
             '- 2 alpha| < 1, i.e. 0 < alpha < 1; alpha = 0.5 lands on 0 in one step, alpha = 0.9 overshoots but converges, alpha = 1 '
             'bounces forever, alpha = 1.2 diverges.'},
 {'q': 'Run two steps of gradient descent by hand on L(w1, w2) = (w1 + w2 - 1)^2 + (w1 - w2 + 2)^2 from (0, 0) with alpha = 0.1. Then give '
       'the range of alpha that converges.',
  'open': True,
  'explain': 'Gradient = [4 w1 + 2, 4 w2 - 6]. At (0,0): (2, -6), so w1 = (-0.2, 0.6). Gradient at (-0.2, 0.6): (1.2, -3.6), so w2 = '
             '(-0.2, 0.6) - 0.1 (1.2, -3.6) = (-0.32, 0.96). The minimizer is (-0.5, 1.5). Each step multiplies the distance to it by 1 - '
             '4 alpha = 0.6; convergence needs |1 - 4 alpha| < 1, i.e. 0 < alpha < 0.5 (alpha = 0.25 reaches the minimizer in one step; at '
             '0.5 it bounces forever).',
  'exam': True}]

EXAM_FOCUS = ["Prove a VC dimension with the two-part recipe, as in the lecturer's Moed A Q1 and Moed B Q5. For linear models: lower bound with the origin and "
 'the unit vectors (b = y0, w_i = 2 y_i), upper bound by a convex-hull argument (Radon): VCdim = d + 1.',
 "Decide whether a function is convex: chord test (no chord below the graph) or L'' >= 0, and know the standard examples w^2, |w| "
 '(convex), w^3, (w^2 - 1)^2 (not convex). Older exams ask this directly.',
 'Read a linear rule: compute w.x + b (or w_new . x_new), check the sign, know that a positive multiple of w is the same classifier, and '
 'know the bias trick.',
 'Gradient descent by hand: w(t+1) = w(t) - alpha grad L(w(t)). Compute two or three steps exactly (1D: x1, x2, x3; 2D: recompute the '
 'gradient at each new point), as in 2022 Moed B Q13.',
 'Step size: for L = w^2 the factor is 1 - 2 alpha, so it converges iff 0 < alpha < 1; alpha = 1 bounces, alpha > 1 diverges. A loss that '
 'falls then fluctuates wildly means the learning rate is too high (2026 Moed B Q12b).',
 "Convexity: chord test, L'' >= 0, Hessian positive semidefinite (xy is not convex, x^2 + 6y^2 is). A local minimum of a convex function "
 'is global.',
 'Why GD fails: a zero gradient at a non-global stationary point (2024 Moed B Q8) and the 0-1 loss (gradient 0 almost everywhere); '
 'non-convex losses make the start matter.']

EXAM_PRACTICE = ['2026 Moed A, Question 1: VC dimension of unit squares, with a two-case convex-hull proof for the upper bound '
 '(exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf. It uses the same argument style as the linear '
 'upper bound.',
 '2026 Moed B, Question 5: VC dimension of all functions and monotonicity (exams/IML_2026_Moed_B.pdf); official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf.',
 '2026 Moed B, Question 12 (part b: learning rate too high; part a on mini-batches belongs to video 11) '
 '(exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf.',
 '2026 Moed B, Question 11 (ridge closed form and the single-example SGD update): its gradient step uses this video; practise it '
 'after video 10 (exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed B, Question 13: GD on x^2 with eta = 0.75 '
 'and true/false on step sizes (exams/67577_2022_2_2_1.pdf); answers x1 = 1, x2 = -0.5, x3 = 0.25, then False, True, True (under '
 'smoothness).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2024 Moed B, Question 8 (GD with a stationary '
 'point) and Question 1 (analytic versus numerical optimization, W-shaped loss) (exams/67577_2024_2_2_1.pdf).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 4 and 2019 Moed B, Question 2 '
 '(convexity), and 2019 Moed B, Question 4 (local minima of the 0-1 loss) (exams/67577_2019_2_1_1.pdf, exams/67577_2019_2_2_1.pdf).']

RECITATION_PRACTICE = ['Lecture 4, slide 25: decide convex or not for w^2, |w|, w^3 and (w^2 - 1)^2 using both the chord test and the second derivative, and '
 'check one chord numerically for each.',
 'Lecture 4, slides 17-18: choose your own two boundary points, solve for w, and classify three new patients (compute w.x for each).',
 'Lecture 4, slide 21: draw 4 points of your own and find a labeling that no line produces; say which of the three cases it is.',
 'Exercise 3, Q1: definition of convexity and proving it directly for a linear function ax+b',
 'Exercise 3, Q2: when is a quadratic convex (sign of a)',
 'Lecture 4, slide 33 (hand exercise recommended by the lecturer): run GD on w^2 from w0 = 1 for alpha = 0.1, 0.5, 0.9, 1.2 and write the '
 'first four values for each.',
 'Lecture 4, slide 35: redo the two steps of GD in 2D, then try alpha = 0.25 (one step) and alpha = 0.5 (bounce) and check the factor 1 - '
 '4 alpha.',
 'Recitation 5, slides 27-31: run GD for f(w) = w^2 with eta = 0.1, 0.8 and 1 and explain the three behaviors on slide 31.',
 'Recitation 2, slides 11-12: decide convexity of f(x, y) = x^2 + x y + 3 y^2 and of x y with the Hessian; check one chord numerically.',
 'Exercise 3, Q2-Q5: convexity tools: second-derivative test for ax^2+bx+c, e^x, cos(x) (not convex), and max(x,c) as a max of convex '
 'functions',
 'Exercise 3, Sec 4: gradient descent on (x-3)^2+(y-5)^2 with lr 0.1, trajectory converges to (3,5)']

CHEATSHEET = ['Linear rule: h(x) = 1 if w.x + b > 0, else 0. Boundary w.x + b = 0 (line / plane / hyperplane); w is perpendicular to it, pointing to '
 'class 1.',
 'Bias trick: x = [1, x1, ..., xd], w = [b, w1, ..., wd], so w.x (new) = w.x + b (old). k w with k > 0 is the same classifier.',
 'Example: w = [-38, 1, 0.2]: (37, 8) gives 0.6 > 0 sick; (37, 0) gives -1 healthy; (36, 10) gives 0 (boundary, called healthy under > 0).',
 'VCdim of linear models in R^d = d + 1. Lower bound: points 0, e1..ed, b = y0, w_i = 2 y_i. Upper bound: Radon, any d + 2 points split '
 'into A, B with intersecting convex hulls.',
 "Convex: L(t w1 + (1-t) w2) <= t L(w1) + (1-t) L(w2) for 0 <= t <= 1 (chord above graph). 1D twice differentiable: L'' >= 0.",
 'w^2, |w|, e^w convex. w^3 (chord below for w < 0) and (w^2 - 1)^2 (chord between minima below at 0) are not.',
 'Convex set: x, y in S, alpha in [0,1] => alpha x + (1 - alpha) y in S. Preserved by intersection, vector sum, scaling. Unit ball of a '
 'norm is convex (triangle inequality).',
 'Convex functions: e^(ax); x^a for a >= 1 or a <= 0 (x > 0); affine maps; L_p norm (sum |x_i|^p)^(1/p), p >= 1. Closed under non-negative '
 'sums, sup, convex non-decreasing composition.',
 "Convex tests: chord above graph; L'' >= 0 (1D); Hessian PSD (R^d). xy: eigenvalues +-1, not convex. x^2 + 6y^2: diag(2, 12), convex. "
 '||Ax - y||^2 has Hessian 2 A^T A.',
 'Convex f: local min = global min; f(u) >= f(v) + grad f(v).(u - v); grad f(v) = 0 => global minimizer.',
 'Brute force: B^d evaluations (exponential). Gradient descent: w(t+1) = w(t) - alpha grad L(w(t)); the gradient is the steepest-ascent '
 'direction (grad f . u = |grad f| cos theta).',
 'L = w^2: w <- (1 - 2 alpha) w, w_t = w0 (1 - 2 alpha)^t. Converges iff 0 < alpha < 1: alpha = 0.5 one step, 0.9 overshoots, 1 bounces '
 'forever, 1.2 diverges. From 0.95, alpha = 0.1: 0.95, 0.76, 0.608.',
 '2D: L = (w1 + w2 - 1)^2 + (w1 - w2 + 2)^2, grad = [4 w1 + 2, 4 w2 - 6], w* = (-0.5, 1.5). From (0,0), alpha = 0.1: (-0.2, 0.6) then '
 '(-0.32, 0.96). Factor 1 - 4 alpha: converges iff 0 < alpha < 0.5 (0.5 bounces).',
 '0-1 loss: 1[y w.x < 0] has gradient 0 (or undefined) everywhere, so GD never moves. Smooth losses (squared, logistic) fix this.']

FLASHCARDS = [{'front': 'Write the linear decision rule and say what the boundary is.',
  'back': 'h(x) = 1 if w.x + b > 0 else 0. The boundary w.x + b = 0 is a line (2D), plane (3D) or hyperplane (d dimensions); w is '
          'perpendicular to it and points to class 1.',
  'exam': False},
 {'front': 'What is the bias trick?',
  'back': 'x_new = [1, x1, ..., xd] and w_new = [b, w1, ..., wd], so that w_new . x_new = w . x + b. It is just notation.',
  'exam': False},
 {'front': 'If you multiply w by a positive number k, what changes?',
  'back': 'Nothing: the sign of w.x is the same, so the classifier is the same. w is determined only up to a positive scale.',
  'exam': False},
 {'front': 'Why do trees fit diagonal data badly?',
  'back': 'Every tree cut is along one feature (axis aligned), so a diagonal boundary needs a staircase of many cuts. Poor inductive bias '
          'for non-axis-aligned data.',
  'exam': False},
 {'front': 'VC dimension of linear classifiers in R^d?',
  'back': 'd + 1 (3 for lines in the plane). Finite, so linear models are learnable from a finite sample even though the class is '
          'infinite.',
  'exam': True},
 {'front': 'Lower bound proof for VCdim = d + 1 of linear models.',
  'back': 'Points: the origin and e1..ed. For labels y0..yd in {-1,+1}: b = y0, w_i = 2 y_i. At the origin the value is y0; at e_i it is 2 '
          'y_i + y0, whose sign is y_i.',
  'exam': True},
 {'front': 'Upper bound proof: why are no d + 2 points shattered?',
  'back': 'Radon: d + 2 points in R^d split into groups A, B with a common point z in both convex hulls. Label A with +, B with -: a '
          'half-space with A on its + side has z on its + side, but B on the - side puts z on the - side. Contradiction.',
  'exam': True},
 {'front': 'Do 3 collinear points labeled +, -, + show VCdim < 3?',
  'back': 'No. The VC dimension needs only ONE shattered set of that size; the lecturer stressed this.',
  'exam': False},
 {'front': 'Chord definition of a convex function.',
  'back': 'L(t w1 + (1-t) w2) <= t L(w1) + (1-t) L(w2) for all w1, w2 and 0 <= t <= 1: the chord is never below the graph. In 1D (twice '
          "differentiable): L'' >= 0.",
  'exam': True},
 {'front': 'Convex or not: w^2, |w|, w^3, (w^2 - 1)^2?',
  'back': "w^2 yes (L'' = 2), |w| yes (chords above, corner at 0), w^3 no (L'' = 6w < 0 for w < 0), (w^2 - 1)^2 no (chord between the "
          'minima lies below the curve at 0).',
  'exam': True},
 {'front': 'Sample size for linear models (fundamental theorem)?',
  'back': 'About (d + 1 + log(1/delta)) / epsilon^2 examples (agnostic, up to a constant): it grows linearly with the number of features.',
  'exam': False},
 {'front': 'Gradient descent update?',
  'back': 'w(t+1) = w(t) - alpha grad L(w(t)). alpha (eta in the recitation) is the step size = learning rate. The step is proportional to '
          'the gradient.',
  'exam': True},
 {'front': 'GD on L = w^2: update and condition for convergence?',
  'back': 'w <- (1 - 2 alpha) w, so w_t = w0 (1 - 2 alpha)^t. Converges iff |1 - 2 alpha| < 1, i.e. 0 < alpha < 1. alpha = 0.5: one step. '
          'alpha = 1: bounces forever. alpha > 1: diverges.',
  'exam': True},
 {'front': 'Run GD on x^2 with eta = 0.75 from x0 = -2: x1, x2, x3?',
  'back': 'x(t+1) = x(t) (1 - 1.5) = -0.5 x(t): x1 = 1, x2 = -0.5, x3 = 0.25 (flips sign and shrinks). (2022 Moed B Q13.)',
  'exam': True},
 {'front': 'Why does a constant step size fail?',
  'back': 'It moves the same distance however close it is, so near the minimum it jumps over it and bounces forever (0.05, -0.05, 0.05, '
          '... from 0.95 with step 0.1).',
  'exam': False},
 {'front': 'Why is minus the gradient the steepest descent direction?',
  'back': 'The rate of change along a unit direction u is grad f . u = |grad f| cos(theta), largest at theta = 0 (ascent) and smallest at '
          'theta = 180 degrees (descent: -grad f).',
  'exam': False},
 {'front': 'Gradient of L = (w1 + w2 - 1)^2 + (w1 - w2 + 2)^2 and its minimizer?',
  'back': '[4 w1 + 2, 4 w2 - 6]; setting both to 0 gives w* = (-0.5, 1.5). With u = w1 + 0.5 and v = w2 - 1.5: L = 2 u^2 + 2 v^2, a round '
          'bowl.',
  'exam': False},
 {'front': 'Two GD steps from (0,0) with alpha = 0.1 on that loss?',
  'back': 'Gradient (2, -6): w1 = (-0.2, 0.6). Gradient (1.2, -3.6): w2 = (-0.32, 0.96). The distance to w* shrinks by 1 - 4 alpha = 0.6 '
          'each step; converges iff 0 < alpha < 0.5.',
  'exam': True},
 {'front': 'How do you test convexity?',
  'back': "Chord above the graph; L'' >= 0 in 1D; Hessian positive semidefinite in R^d (all eigenvalues >= 0). Examples: xy is not convex "
          '(eigenvalues +-1), x^2 + 6y^2 is.',
  'exam': True},
 {'front': 'Which operations preserve convexity?',
  'back': 'Sets: intersection, vector sum, scaling (not union). Functions: non-negative combinations, supremum, convex non-decreasing '
          'function of convex functions.',
  'exam': False},
 {'front': 'Why can GD not minimize the 0-1 loss?',
  'back': 'The loss 1[y w.x < 0] is piecewise constant: gradient 0 where it is defined (undefined at the boundary), so GD never moves from '
          'its start. Use smooth losses (squared, logistic).',
  'exam': True},
 {'front': 'What does it mean if the training loss falls and then fluctuates wildly?',
  'back': 'The learning rate is too high: steps overshoot the valley from wall to wall. Decrease it (2026 Moed B Q12b).',
  'exam': True}]
