from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

L4 = "Lecturs/iml_2026_27_week04_student.pdf"
L5 = "Lecturs/iml_2026_27_week05_student.pdf"
R5 = "Recitations/Recitation 5 - Ensembles, Linear regression, GD.pdf"
R6 = "Recitations/Recitation 6.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"
VIDEO = {
    "id": "v10-regression-ridge",
    "number": 10,
    "lecture": "4-5",
    "lecture_title": "Regression, L2 and ridge",
    "title": "Regression, the closed form and ridge regularization",
    "subtitle": "Squared loss, gradient descent by hand, normal equations, polynomial fitting, L2 regularization, bias and variance, and the lecturer's ridge exam questions",
    "source": "Week 4, slides 37-48 and Week 5, slides 5-10 (the same slides, covered once)",
    "recitation": "Recitation 5, slides 15-23; Recitation 6, slides 4-9",
}

PANEL = PANEL2
SHADE = PALE_TE


# ======================================================================
# generic drawing helpers (own copies, in the style of the pilot)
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

def dotp(d, c, r=11, fill=CYAN, outline=None, width=3):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill, outline=outline or fill, width=width)

class Plot:
    """A data plot in a rectangle of the canvas: maps data coordinates to pixels."""
    def __init__(s, rect, xr, yr):
        s.r, s.xr, s.yr = rect, xr, yr
    def X(s, x): return s.r[0] + (x - s.xr[0]) / (s.xr[1] - s.xr[0]) * (s.r[2] - s.r[0])
    def Y(s, y): return s.r[3] - (y - s.yr[0]) / (s.yr[1] - s.yr[0]) * (s.r[3] - s.r[1])
    def P(s, x, y): return (s.X(x), s.Y(y))
    def frame(s, d, xt=(), yt=(), xl="", yl="", tsize=24, xfmt=str, yfmt=str, zero=True):
        d.rounded_rectangle(s.r, radius=10, fill=PANEL, outline=EDGE, width=2)
        for t in xt:
            d.line([(s.X(t), s.r[1]), (s.X(t), s.r[3])], fill=DIM if t != 0 else GREY, width=1 if t != 0 else 2)
            center_text(d, s.X(t), s.r[3] + 24, xfmt(t), tsize, GREY)
        for t in yt:
            d.line([(s.r[0], s.Y(t)), (s.r[2], s.Y(t))], fill=DIM if t != 0 else GREY, width=1 if t != 0 else 2)
            f = font(tsize); txt = yfmt(t)
            d.text((s.r[0] - 12 - d.textlength(txt, font=f), s.Y(t) - tsize * 0.65), txt, font=f, fill=GREY)
        if xl: center_text(d, (s.r[0] + s.r[2]) / 2, s.r[3] + 62, xl, tsize + 2, GREY)
        if yl: d.text((s.r[0], s.r[1] - 36), yl, font=font(tsize + 2), fill=GREY)
    def fn(s, d, f, color=CYAN, width=5, x0=None, x1=None, n=240):
        x0 = s.xr[0] if x0 is None else x0
        x1 = s.xr[1] if x1 is None else x1
        piece = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = f(x)
            if s.yr[0] <= y <= s.yr[1]:
                piece.append(s.P(x, y))
            else:
                if len(piece) > 1: d.line(piece, fill=color, width=width, joint="curve")
                piece = []
        if len(piece) > 1: d.line(piece, fill=color, width=width, joint="curve")
    def pt(s, d, x, y, r=11, fill=CYAN, outline=None):
        dotp(d, s.P(x, y), r, fill, outline)
    def vline(s, d, x, color=ORANGE, width=3):
        dashed(d, (s.X(x), s.r[1]), (s.X(x), s.r[3]), color, width)
    def hline(s, d, y, color=ORANGE, width=3):
        dashed(d, (s.r[0], s.Y(y)), (s.r[2], s.Y(y)), color, width)
    def text(s, d, x, y, t, size=26, color=INK, bold=False):
        d.text((s.X(x), s.Y(y)), t, font=font(size, bold), fill=color)

def matrix(d, x, y, rows, cw=96, rh=56, size=34, color=INK, br=CYAN, colors=None):
    """Draw a matrix of strings with square brackets at top-left (x, y). Returns (x1, y1)."""
    nr, nc = len(rows), len(rows[0])
    w, h = cw * nc, rh * nr
    for sx, dx in ((x, 14), (x + w + 24, -14)):
        d.line([(sx + dx, y), (sx, y), (sx, y + h), (sx + dx, y + h)], fill=br, width=4)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = color if colors is None else colors[i][j]
            center_text(d, x + 12 + cw * (j + 0.5), y + rh * (i + 0.5), v, size, c)
    return (x + w + 24, y + h)

def table(d, x, y, header, rows, cw, rh=56, size=30, hcolor=PURPLE, colors=None):
    d.rounded_rectangle([x - 14, y - 6, x + sum(cw) + 14, y + rh * (len(rows) + 1) + 6], radius=14, fill=CARD, outline=EDGE, width=2)
    xx = x
    for j, hd in enumerate(header):
        center_text(d, xx + cw[j] / 2, y + rh / 2, hd, size, hcolor, True); xx += cw[j]
    d.line([(x, y + rh), (x + sum(cw), y + rh)], fill=EDGE, width=2)
    for i, r in enumerate(rows):
        xx = x
        for j, v in enumerate(r):
            c = INK if colors is None else colors[i][j]
            center_text(d, xx + cw[j] / 2, y + rh * (i + 1.5), v, size, c); xx += cw[j]
    return y + rh * (len(rows) + 1)

def where_painter(names, cur, cards, step):
    def p(d, im):
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        n = len(names)
        for i, nm in enumerate(names):
            x = x0 + (x1 - x0) * i / (n - 1)
            c = i in cur
            pill(d, (x - 105, y - 40, x + 105, y + 40), nm, fill=(PALE_PU if c else CARD), outline=(PURPLE if c else EDGE), color=(PURPLE if c else GREY), size=30, bold=c)
        center_text(d, 200 + (1720 - 200) * (sum(cur) / len(cur)) / (n - 1), 220, "we are here", 28, ORANGE, True)
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 900), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(46, True), fill=c)
            text_block(d, (x + 30, 545), s, 36, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

ROADMAP = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]


# ======================================================================
# diagrams
# ======================================================================
HOUSES = [(40, 190), (55, 215), (70, 300), (85, 310), (100, 395), (120, 430)]

def p_houses(step):
    def p(d, im):
        pl = Plot((170, 230, 1250, 850), (30, 130), (100, 500))
        pl.frame(d, [40, 60, 80, 100, 120], [100, 200, 300, 400, 500], "size of the house (square meters)", "price (thousands)")
        if step >= 1:
            pl.fn(d, lambda x: 40 + 3.4 * x, ORANGE, 6)
        if step >= 2:
            for x, y in HOUSES:
                d.line([pl.P(x, y), pl.P(x, 40 + 3.4 * x)], fill=PINK, width=4)
        for x, y in HOUSES: pl.pt(d, x, y, 12, CYAN)
        box(d, (1320, 230, W - 90, 850), "", fill=CARD, outline=TEAL, width=3)
        if step == 0:
            d.text((1350, 250), "Features x", font=font(36, True), fill=TEAL)
            text_block(d, (1350, 305), "size, rooms, garden, parking spot, year built", 32, INK, maxw=450)
            d.text((1350, 520), "Target y", font=font(36, True), fill=ORANGE)
            text_block(d, (1350, 575), "the price: a NUMBER, not a label", 32, INK, maxw=450)
        elif step == 1:
            d.text((1350, 250), "Our guess", font=font(36, True), fill=ORANGE)
            text_block(d, (1350, 305), "A straight line.\nprice = w0 + w1 times size\n\nw0 is the bias (the price at size 0), w1 is the weight (price per square meter).", 32, INK, maxw=450)
        else:
            d.text((1350, 250), "Residuals", font=font(36, True), fill=PINK)
            text_block(d, (1350, 305), "The pink bars are the mistakes: truth minus prediction.\n\nGood line = short bars. We need ONE number that measures all the bars together.", 32, INK, maxw=450)
    return p

def p_sqloss(step):
    def p(d, im):
        pl = Plot((200, 230, 1200, 850), (-4.5, 4.5), (-0.5, 10))
        pl.frame(d, [-4, -3, -2, -1, 0, 1, 2, 3, 4], [0, 2, 4, 6, 8, 10], "error  e = y minus prediction", "loss")
        pl.fn(d, lambda e: 0.5 * e * e, CYAN, 6)
        if step >= 1:
            for e in (2, -3):
                pl.pt(d, e, 0.5 * e * e, 13, ORANGE)
                d.line([pl.P(e, 0), pl.P(e, 0.5 * e * e)], fill=ORANGE, width=3)
            center_text(d, pl.X(2) + 120, pl.Y(2) - 10, "e = 2: loss 2", 30, ORANGE, True)
            center_text(d, pl.X(-3) - 150, pl.Y(4.5) - 10, "e = -3: loss 4.5", 30, ORANGE, True)
        box(d, (1260, 230, W - 90, 850), "", fill=CARD, outline=CYAN, width=3)
        pts = ["A bowl: zero only when the prediction is perfect.", "Big errors cost much more than small ones: 3 costs 4.5, but 2 costs only 2.", "Smooth everywhere: it has a slope at every point, so gradient descent can use it.",
               "Convex: one global bottom."]
        y = 255
        for t in pts[:2 + step * 1 + (1 if step == 2 else 0)]:
            y = text_block(d, (1290, y), t, 30, INK, maxw=500) + 14
    return p

DATA3 = [(1, 2), (2, 3), (3, 5)]
WS = [(0.0, 0.0), (1 / 3, 0.7667), (0.48, 1.1089), (1 / 3, 1.5)]
RISKS = ["6.33", "1.28", "0.28", "0.028"]
LCOL = [DIM, CYAN, TEAL, GREEN]
GD_PANEL = [
    [("start  w = (0, 0)", INK), ("predictions: 0, 0, 0", GREY), ("errors y - pred: 2, 3, 5", GREY), ("risk = (4 + 9 + 25) / 6 = 6.33", ORANGE)],
    [("gradient g = (-3.33, -7.67)", INK), ("w = (0,0) - 0.1 g", GREY), ("    = (0.33, 0.77)", INK), ("risk = 1.28", ORANGE)],
    [("gradient g = (-1.47, -3.42)", INK), ("w = (0.33,0.77) - 0.1 g", GREY), ("    = (0.48, 1.11)", INK), ("risk = 0.28", ORANGE)],
    [("closed form  w* = (1/3, 3/2)", INK), ("gradient is exactly 0 here", GREY), ("residuals 1/6, -1/3, 1/6", GREY), ("risk = 0.028 (the minimum)", ORANGE)],
]

def p_gd_fit(step):
    def p(d, im):
        pl = Plot((160, 230, 1140, 850), (0, 4), (0, 6))
        pl.frame(d, [0, 1, 2, 3, 4], [0, 1, 2, 3, 4, 5, 6], "x", "y")
        for k in range(step + 1):
            w0, w1 = WS[k]
            col = LCOL[k]
            if k == 0:
                dashed(d, pl.P(0, 0), pl.P(4, 0), GREY, 4)
            else:
                pl.fn(d, lambda x: w0 + w1 * x, col, 5 if k == step else 3)
        for x, y in DATA3: pl.pt(d, x, y, 13, ORANGE)
        box(d, (1200, 230, W - 90, 640), "", fill=CARD, outline=LCOL[step] if step else GREY, width=3)
        y = 250
        for t, c in GD_PANEL[step]:
            y = text_block(d, (1230, y), t, 30, c, maxw=560) + 12
        box(d, (1200, 670, W - 90, 850), "", fill=PANEL2, outline=EDGE, width=2)
        for k in range(step + 1):
            yy = 685 + k * 40
            d.line([(1230, yy + 16), (1280, yy + 16)], fill=LCOL[k], width=6)
            d.text((1295, yy), f"step {k}: risk {RISKS[k]}", font=font(28), fill=INK)
    return p

def p_matrix_setup(step):
    def p(d, im):
        d.text((100, 190), "Stack all N examples into matrices.", font=font(36, True), fill=INK)
        matrix(d, 120, 330, [["1", "1"], ["1", "2"], ["1", "3"]], 100, 80, 54, CYAN)
        center_text(d, 230, 285, "X", 46, CYAN, True)
        text_block(d, (110, 620), "one row per example:\na 1 for the bias, then the feature x", 30, GREY, maxw=380)
        if step >= 1:
            center_text(d, 430, 450, "times", 32, GREY)
            matrix(d, 500, 330, [["w0"], ["w1"]], 120, 80, 54, ORANGE)
            center_text(d, 560, 285, "w", 46, ORANGE, True)
            center_text(d, 740, 450, "=", 56, INK, True)
            matrix(d, 800, 330, [["w0 + w1"], ["w0 + 2 w1"], ["w0 + 3 w1"]], 300, 80, 42, TEAL)
            center_text(d, 960, 285, "Xw  (predictions)", 36, TEAL, True)
            text_block(d, (800, 620), "the prediction for every example, in one product", 30, GREY, maxw=380)
        if step >= 2:
            matrix(d, 1320, 330, [["2"], ["3"], ["5"]], 120, 80, 54, PINK)
            center_text(d, 1380, 285, "y (truth)", 36, PINK, True)
            formula(im, (960, 810), [(r"L(w)=\frac{1}{n}\,\|\,", INK), (r"y", PINK), (r"-", INK), (r"Xw", TEAL), (r"\,\|^{2}", INK)], 80, "mm")
            center_text(d, 960, 920, "one compact formula for the average squared error of all examples", 32, GREY)
    return p

def p_normal_numbers(step):
    def p(d, im):
        text_block(d, (100, 175), "Same data as before: (1, 2), (2, 3), (3, 5).", 34, INK, True)
        matrix(d, 130, 290, [["3", "6"], ["6", "14"]], 130, 80, 54, CYAN)
        center_text(d, 270, 255, "X^T X", 40, CYAN, True)
        text_block(d, (110, 470), "3 = 1+1+1,  6 = 1+2+3,\n14 = 1+4+9", 30, GREY, maxw=420)
        matrix(d, 640, 290, [["10"], ["23"]], 130, 80, 54, PINK)
        center_text(d, 720, 255, "X^T y", 40, PINK, True)
        text_block(d, (610, 470), "10 = 2+3+5\n23 = 2 + 6 + 15", 30, GREY, maxw=340)
        if step >= 1:
            d.line([(60, 580), (W - 60, 580)], fill=EDGE, width=2)
            center_text(d, 420, 620, "inverse of  X^T X", 38, ORANGE, True)
            center_text(d, 190, 740, "1/6 x", 46, ORANGE, True)
            matrix(d, 290, 690, [["14", "-6"], ["-6", "3"]], 120, 80, 54, ORANGE)
            text_block(d, (110, 870), "determinant = 3 x 14 - 6 x 6 = 6. Swap the diagonal, flip the other two signs, divide by 6.", 30, GREY, maxw=760)
        if step >= 2:
            center_text(d, 900, 740, "x", 46, INK, True)
            matrix(d, 970, 690, [["10"], ["23"]], 120, 80, 54, PINK)
            center_text(d, 1190, 740, "=", 52, INK, True)
            formula(im, (1500, 740), [(r"\frac{1}{6}\binom{140-138}{-60+69}=\binom{1/3}{3/2}", GREEN)], 72, "mm", maxw=640)
            box(d, (900, 870, 1830, 980), "w* = (1/3, 1.5): exactly where gradient descent was heading", fill=PALE_GR, outline=GREEN, size=32)
    return p

def p_closed_vs_gd(step):
    def p(d, im):
        box(d, (100, 210, 930, 900), "", fill=CARD, outline=GREEN, width=4)
        d.text((140, 230), "Closed form", font=font(46, True), fill=GREEN)
        text_block(d, (140, 310), "Solve a formula once.\nExact answer, no learning rate, no repeats.\n\nNeeds X^T X to be invertible.\nCost grows like d cubed (inverting a d by d matrix).\n\nOnly exists for special losses, like the squared loss.", 38, INK, maxw=740)
        if step >= 1:
            box(d, (990, 210, 1820, 900), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1030, 230), "Gradient descent", font=font(46, True), fill=ORANGE)
            text_block(d, (1030, 310), "Many small steps.\nNeeds a learning rate and a stopping rule.\n\nWorks when X^T X is singular and when d is huge.\nWorks for ANY loss that has a gradient.\n\nThe lecturer: we learn it because later there will be losses with no formula.", 38, INK, maxw=740)
    return p

def cubic(x): return x ** 3 - 3 * x ** 2 + 0.5 * x + 2

def p_cubic(step):
    def p(d, im):
        pl = Plot((170, 230, 1150, 850), (-2.3, 4.3), (-24, 24))
        pl.frame(d, [-2, -1, 0, 1, 2, 3, 4], [-20, -10, 0, 10, 20], "x", "y")
        pl.fn(d, cubic, CYAN, 6)
        for x in (-2, 0, 2, 4): pl.pt(d, x, cubic(x), 12, ORANGE)
        for x, t in ((-2, "-19"), (0, "2"), (2, "-1"), (4, "20")):
            d.text((pl.X(x) + 14, pl.Y(cubic(x)) - 40), t, font=font(28, True), fill=ORANGE)
        box(d, (1210, 230, W - 90, 850), "", fill=CARD, outline=CYAN, width=3)
        d.text((1240, 250), "true curve", font=font(34, True), fill=CYAN)
        text_block(d, (1240, 305), "cubic: this is NOT a straight line", 30, INK, maxw=540)
        if step >= 1:
            text_block(d, (1240, 440), "Trick: new features\n(1, x, x squared, x cubed)", 30, ORANGE, True, maxw=540)
        if step >= 2:
            text_block(d, (1240, 590), "Linear regression finds\nw = (2, 1/2, -3, 1):\nthe coefficients, lowest power first.", 30, GREEN, True, maxw=540)
    return p

def _rng_data():
    rng = np.random.RandomState(3)
    xs = np.linspace(0.05, 0.95, 10)
    ys = np.sin(2 * np.pi * xs) + rng.normal(0, 0.25, 10)
    return xs, ys
XS10, YS10 = _rng_data()

def p_overfit_teaser(step):
    def p(d, im):
        pl = Plot((170, 230, 1250, 850), (0, 1), (-1.8, 1.8))
        pl.frame(d, [0, 0.25, 0.5, 0.75, 1], [-1, 0, 1], "x", "y")
        pl.fn(d, lambda x: math.sin(2 * math.pi * x), DIM, 3)
        deg = [1, 3, 9][step]
        co = np.polyfit(XS10, YS10, deg)
        col = [ORANGE, GREEN, RED][step]
        pl.fn(d, lambda x: float(np.polyval(co, x)), col, 6)
        for x, y in zip(XS10, YS10): pl.pt(d, x, y, 11, CYAN)
        err = float(np.mean((np.polyval(co, XS10) - YS10) ** 2))
        box(d, (1320, 230, W - 90, 850), "", fill=CARD, outline=col, width=3)
        d.text((1350, 250), ["degree 1", "degree 3", "degree 9"][step], font=font(40, True), fill=col)
        txt = ["A straight line: too stiff. It misses the wave.", "A cubic: follows the wave and ignores the noise.", "Degree 9 passes through all 10 points: training error zero, but wild swings between them."][step]
        text_block(d, (1350, 320), txt, 32, INK, maxw=450)
        text_block(d, (1350, 650), f"training error {err:.3f}", 32, GREY, maxw=450)
        text_block(d, (1350, 720), "grey: the true curve", 26, DIM, maxw=450)
    return p

def p_cheat_polys(step):
    def p(d, im):
        text_block(d, (100, 190), "The model is linear in w, even when it is not linear in x.", 40, INK, True)
        formula(im, (960, 330), r"y=\psi(x)^{T}w=w_0+w_1x+w_2x^{2}+\dots+w_kx^{k}", 76, "mm", maxw=1700)
        if step >= 1:
            formula(im, (960, 500), r"\psi(x)=\left(1,\ x,\ x^{2},\ \dots,\ x^{k}\right)", 70, "mm", maxw=1500)
            center_text(d, 960, 580, "the feature map: it turns one number x into k+1 features", 30, GREY)
        if step >= 2:
            matrix(d, 340, 660, [["1", "x1", "x1^2", "x1^3"], ["1", "x2", "x2^2", "x2^3"], ["1", "x3", "x3^2", "x3^3"]], 140, 56, 34, CYAN)
            text_block(d, (1000, 670), "The design matrix: row i is psi of x_i. Everything from the normal equations works unchanged: w* = (X^T X)^(-1) X^T y.", 32, INK, maxw=780)
    return p


# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lectures four and five, video ten: regression, the squared loss, the closed form, and L2 regularization with ridge regression, which is where most of the exam points are. We learn to predict a number instead of a label, to find the best line by gradient descent and by a formula, to fit curves with a linear model, and to stop a flexible model from overfitting. You only need gradient descent from video nine.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "So far every prediction was a label: sick or healthy, spam or not.",
        "What if the answer is a number: a house price, a life expectancy?",
        "How do we choose the best line? And can we get it with one formula, not a thousand steps?",
        "  Answer in this video: the squared loss, gradient descent, and the normal equations."]),
      "Here is the question for today. Until now, every prediction was a label: sick or healthy. But the football prophets could also have predicted the number of goals, and a doctor may want to predict a patient's temperature tomorrow. When the target is a number, the task is called regression. How do we choose the best line through the data? Can we get it with one formula instead of many steps of gradient descent? And how do we stop a flexible model from overfitting? We answer all three."),
    S(custom("Where we are", where_painter(ROADMAP, [3], [
        ("Video 9", "Linear classifiers, the bias trick, VC dimension d plus 1, convexity and gradient descent.", CYAN),
        ("This video", "Regression, the closed form, and L2 regularization (ridge).", ORANGE),
        ("Next", "Video 11: logistic regression, softmax and SGD.", TEAL)], 3)),
      "Where are we? We are in the linear stage of the roadmap. In video nine we studied linear classifiers, convex functions and gradient descent. Today we use those tools for regression, and then add regularization, which comes back in logistic regression, in SVM and in deep networks. The running examples are still the sick or healthy patient and the football prophets."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/3): linear models and the bias trick", [
        "A linear model gives each feature a weight: f(x) = w1 x1 + w2 x2 + ... + wd xd.",
        "Add a bias w0, a constant shift. Then f(x) = w0 + w1 x1 + ... + wd xd.",
        "Bias trick: put a constant 1 in front of x. Then the whole model is just the dot product w times x.",
        "Example: x = (1, 38.5) and w = (-38, 1): f = -38 + 38.5 = 0.5."]),
      "First, a linear model gives every feature a weight, and the prediction is the sum of feature times weight. We usually add a bias, w zero, which shifts the prediction. The bias trick puts a constant one in front of the input vector, so the whole model is a single dot product, w dot x. For example, with x equal to one and thirty-eight point five, and w equal to minus thirty-eight and one, the prediction is zero point five.",
      chapter="What you need first"),
    S(bullets("What you need first (2/3): gradient descent", [
        "A loss L(w) says how bad the weights w are. We want the w with the smallest loss.",
        "The gradient is the vector of slopes: it points uphill.",
        "Gradient descent: w <- w - alpha times gradient. Alpha, the learning rate, is the step size.",
        "For a convex loss (a bowl) and a small enough alpha, GD reaches the global minimum."]),
      "Second, gradient descent. A loss function L of w measures how bad the weights are, and learning means finding the weights with the smallest loss. The gradient is the vector of slopes, one per weight, and it points uphill. So gradient descent repeats: new w equals old w minus alpha times the gradient, where alpha is the learning rate. For a convex loss, a bowl with one bottom, and a small enough alpha, this reaches the global minimum."),
    S(bullets("What you need first (3/3): why not train on the 0-1 loss?", [
        "The 0-1 loss counts mistakes. It is piecewise flat, so its gradient is 0 almost everywhere.",
        "GD then never moves. That is why classification needs a smoother loss (video 11).",
        "For regression the target is a number, so we can measure HOW FAR the prediction is, not just whether it is wrong.",
        "That distance gives a smooth loss with a useful slope everywhere."]),
      "Third, a warning from the end of video nine. The zero-one loss, which just counts mistakes, is flat almost everywhere, so its gradient is zero and gradient descent never moves. We study this in video eleven. Regression is different: the target is a number, so we can measure how far the prediction is from the truth. That distance gives a smooth loss with a useful slope everywhere."),
]

# ---------------- Chapter 3: Regression and the squared loss ----------------
SCENES += [
    S(custom("Regression: predict a number", p_houses(0)),
      "Imagine pricing houses. Each house has features: its size in square meters, the number of rooms, a garden or parking spot, and the year it was built. The price is a number, not a label, and predicting a continuous number is called regression. The lecture's example is the same idea: predict a country's life expectancy from its income and the number of doctors.",
      chapter="Regression and gradient descent"),
    S(custom("Regression: predict a number", p_houses(1)),
      "The simplest guess is that the price is roughly a linear combination of the features. With one feature that is a straight line: price equals w zero plus w one times the size. The recitation defines it for d features: f of x equals w zero plus the sum over i from one to d of x i times w i. The w i are the weights, w zero is the bias, and together they are the parameters to learn."),
    S(custom("Regression: predict a number", p_houses(2)),
      "Which line is the best one? Look at the pink bars. Each bar is the gap between a house's real price and the line's prediction, and a good line has short bars. We need one number that measures all the bars together, so we can compare two lines. That number is the loss."),
    S(custom("The squared loss", p_sqloss(0)),
      "For one example, the squared loss is one half times the squared error: the real value y minus the prediction, squared. Look at the graph. It is a bowl. It is zero only when the prediction is perfect, and it grows quickly as the error grows. "
      "It is also smooth everywhere, which is what gradient descent needs."),
    S(custom("The squared loss", p_sqloss(1)),
      "Take two examples. One is off by two, so its loss is one half times four, which is two. The other is off by minus three: one half times nine, which is four point five. An error of three costs more than twice an error of two. Squared loss punishes big mistakes much harder than small ones, and the sign does not matter."),
    S(custom("The squared loss", p_sqloss(2)),
      "A word about the one half. The lecture puts it there to cancel the two from the derivative. Recitation five defines the mean squared error, MSE, without the half. That is only a constant factor, so it never changes which weights are best, but the two sources differ by a factor of two."),
]
SCENES += derivation_steps("Squared loss: the empirical risk and its gradient", [
    (r"\ell(w,x,y)=\frac{1}{2}\,(y-w\cdot x)^{2}", "the loss of ONE example: half the squared error",
     "Let's write it down. For one example with input x and true value y, the model predicts w dot x. The loss is one half times y minus w dot x, squared."),
    (r"L(S,w)=\frac{1}{2N}\sum_{i=1}^{N}\,(y_i-w\cdot x_i)^{2}", "the empirical risk: the average loss over the N training examples",
     "The empirical risk is the average of this loss over all N training examples. The sum over i from one to N, divided by two N. ERM, empirical risk minimization, says: choose the w that makes this as small as possible."),
    (r"\nabla_w\,\ell=\frac{1}{2}\cdot 2\,(w\cdot x-y)\cdot x=(w\cdot x-y)\,x", "chain rule: derivative of the square, times the derivative of the inside, which is x",
     "Now the gradient of one example. By the chain rule, the derivative of something squared is two times that something, times the derivative of the something. Inside the square is w dot x minus y, whose derivative with respect to w is just x. The two cancels the one half. So the gradient is prediction minus truth, times x."),
    (r"\nabla_w L=\frac{1}{N}\sum_{i=1}^{N}\,(w\cdot x_i-y_i)\,x_i", "the gradient of the risk: the average of the per-example gradients",
     "The gradient of the whole risk is the average of these gradients. Each example pushes the weights in the direction of its own x, with strength equal to its error. This formula is on slide thirty-nine of the lecture."),
    (r"x=(1,2),\ y=5,\ w=(0,0):\quad (0-5)\cdot(1,2)=(-5,-10)", "real numbers: prediction 0, error -5, gradient -5 times x",
     "A tiny check. One example with x equal to one and two, y equal to five, and w equal to zero. The prediction is zero, the error is minus five, and the gradient is minus five times x: minus five and minus ten. The gradient is negative, so gradient descent increases the weights, and the prediction grows toward five. Exactly right."),
], legend=[(r"w", "weights (with the bias inside)"), (r"x_i,\ y_i", "i-th input and target"), (r"N", "number of examples"), (r"\nabla_w", "gradient: slopes w.r.t. each weight")], size=40,
   exam="2026 Moed B Q11c: gradient of one example")

SCENES += pause_question(
    "One example: x = (1, 3), y = 2, current weights w = (1, 0). What is the gradient (w.x - y) x of its squared loss?",
    ["(-1, -3)", "(1, 3)", "(-2, -6)", "(1, -3)"], 0,
    "Prediction w.x = 1, error w.x - y = -1, gradient = -1 times (1, 3) = (-1, -3).",
    "Pause and think. One example with x equal to one and three, and y equal to two. The weights are one and zero. What is the gradient of its squared loss? Options: minus one and minus three; one and three; minus two and minus six; or one and minus three.",
    "The answer is A. The prediction w dot x is one times one plus zero times three, which is one. The error, prediction minus truth, is one minus two, which is minus one. The gradient is that error times x: minus one and minus three. The most common mistake is to forget to multiply by x, or to flip the sign of the error.")

# ---------------- Chapter 4: Gradient descent by hand ----------------
SCENES += [
    S(custom("Worked example: regression by gradient descent", p_gd_fit(0)),
      "The lecture's worked example, slide forty, repeated on slide five of week five. Three points: one, two; two, three; and three, five. The model is w zero plus w one times x, with the bias trick. We start from w equal to zero and zero, the flat line at height zero, with learning rate zero point one. The slide does not write the learning rate, but zero point one reproduces its numbers. The predictions are all zero, so the errors are two, three and five. The risk is four plus nine plus twenty-five, over six, which is six point three three."),
    S(custom("Worked example: regression by gradient descent", p_gd_fit(1)),
      "Step one. The gradient is the average of error times x. For the bias coordinate, x is one, so it is minus two, minus three, minus five, over three: minus three point three three. For the second coordinate, each error times x gives minus two, minus six, minus fifteen, which is minus twenty-three, over three: minus seven point six seven. The new weights, zero minus zero point one times the gradient, are zero point three three and zero point seven seven. The risk dropped from six point three three to one point two eight."),
    S(custom("Worked example: regression by gradient descent", p_gd_fit(2)),
      "Step two. The new gradient is smaller: minus one point four seven and minus three point four two. The weights become zero point four eight and one point one one, and the risk is now zero point two eight. The gradient shrinks near the bottom of the bowl, so the steps shrink too, even with a fixed learning rate."),
    S(custom("Worked example: regression by gradient descent", p_gd_fit(3)),
      "After many more steps, gradient descent arrives at w equal to one third and one and a half: the line y equals one third plus one and a half x. The risk there is zero point zero two eight, and the gradient is exactly zero. The three points are not exactly on a line, so the risk cannot reach zero. The remaining residuals, truth minus prediction, are plus one sixth, minus one third, and plus one sixth, and they add up to zero. Next we get this same answer without any steps. The lecturer recommended doing a gradient descent example like this by hand in the exercises."),
]
SCENES += pause_question(
    "Same three points, but the weights are w = (1, 1), the line y = 1 + x. What is its empirical risk (1/6) sum of (y - pred)^2?",
    ["0", "1/6", "1/3", "1"], 1,
    "Predictions 2, 3, 4. Errors 0, 0, 1 (the truth is 5, the prediction is 4). Risk = (0 + 0 + 1) / 6 = 1/6.",
    "Pause and think. Take the same three points, one two, two three, three five. The weights are w equal to one and one, so the line is y equals one plus x. What is its empirical risk, with the one over six in front? Zero, one sixth, one third, or one?",
    "The answer is B, one sixth. The line predicts two, three and four. The first two points are perfect, and for the third the truth is five and the prediction is four, an error of one. The sum of squares is one, so the risk is one over six, bigger than the optimum zero point zero two eight, as it must be.")

# ---------------- Chapter 5: The closed form ----------------
SCENES += [
    S(custom("Why a formula?", p_closed_vs_gd(0)),
      "Gradient descent needed many steps. But the loss is a bowl, and at the bottom of a bowl the slope is zero. So instead of rolling a ball down, we ask directly: where is the slope zero? You did this in school for a parabola. Here we do it for all weights at once, and we get a formula. A formula for the best weights is called a closed form, or an analytical solution.",
      chapter="The closed form"),
    S(custom("Why a formula?", p_closed_vs_gd(1)),
      "Both approaches have a place. The closed form is exact and needs no learning rate, but it needs an invertible matrix, is expensive with very many features, and exists only for special losses such as the squared loss. Gradient descent works for any loss with a gradient, and we learn it because in neural networks there will be no formula. When a closed form exists, we prefer it."),
    S(custom("Matrix notation", p_matrix_setup(0)),
      "To get the formula we use matrices. Put the examples in the rows of a matrix X: each row is a one for the bias, then the features. For our three points, X has the rows one one, one two, and one three. In general X has n rows, one per example, and d plus one columns."),
    S(custom("Matrix notation", p_matrix_setup(1)),
      "Multiply X by the weight vector w. Each row of X dotted with w gives the prediction for that example. So the single product X w holds all the predictions at once: w zero plus w one for the first example, then w zero plus two w one, and so on."),
    S(custom("Matrix notation", p_matrix_setup(2)),
      "Put the true values in a vector y. Then y minus X w is the vector of all errors, and the average squared error is one over n times its squared length. This is Recitation five, slide nineteen. Be careful: the slide writes that y lives in R to the d plus one, but it should be R to the n, one number per example. Also a warning about constants: the lecture's risk has one over two N, the recitation's has one over n. With the lecture's version the gradient below is minus one over n, times X transposed, times y minus X w. The factor changes nothing after we set it to zero."),
]
SCENES += derivation_steps("Deriving the normal equations", [
    (r"L(w)=\frac{1}{n}\,(y-Xw)^{T}(y-Xw)", "the squared length of a vector v is v transposed times v",
     "Start from the risk. The squared length of any vector v equals v transposed times v. So the loss is one over n, times y minus X w, transposed, times y minus X w."),
    (r"\nabla_w L=-\frac{2}{n}\,X^{T}(y-Xw)", "differentiate: the same chain rule, 2 times the error vector, times the inner derivative (-X)",
     "Take the gradient. It is the same chain rule: two times the error vector, times the derivative of the inside, which is minus X. In matrix form that is minus two over n, times X transposed, times y minus X w. This is the earlier formula, average of error times x, for all examples at once."),
    (r"X^{T}(y-Xw)=0", "set the gradient to zero (the bottom of the bowl); the constant -2/n disappears",
     "At the bottom of the bowl, the slope is zero. So we set the gradient to zero. The constant minus two over n does not matter, so what remains is X transposed times y minus X w equals zero."),
    (r"X^{T}X\,w=X^{T}y", "expand and move X^T y to the other side: the NORMAL EQUATIONS",
     "Multiply it out and move X transposed y to the right. We get X transposed X, times w, equals X transposed y. These are called the normal equations. They are just d plus one linear equations in d plus one unknowns."),
    (r"w^{*}=(X^{T}X)^{-1}X^{T}y", "multiply both sides by the inverse of X^T X (if it exists)",
     "Finally, multiply both sides by the inverse of X transposed X, assuming it exists. The best weights are X transposed X, inverse, times X transposed y. This is Recitation five, slide twenty. Important for the exam: the same four moves, gradient, set to zero, collect w, invert, are what the lecturer asked for ridge regression in Moed B, Question eleven. We repeat them shortly with one extra term."),
], legend=[(r"X", "n by (d+1) matrix: one row per example"), (r"y", "vector of the n true values"), (r"w^{*}", "the best weights"), (r"X^{T}", "X with rows and columns swapped")], size=56,
   exam="Same steps as 2026 Moed B Q11a (ridge)")
SCENES += [
    S(custom("Normal equations with real numbers", p_normal_numbers(0)),
      "Let's use the same three points. X transposed X is a two by two matrix of sums: three, because there are three ones; six, because one plus two plus three is six; and fourteen, because one plus four plus nine is fourteen. X transposed y has two entries: ten, the sum of the y values, and twenty-three, the sum of x times y, which is two plus six plus fifteen."),
    S(custom("Normal equations with real numbers", p_normal_numbers(1)),
      "To invert a two by two matrix, compute the determinant: three times fourteen minus six times six, which is six. The inverse swaps the diagonal entries, flips the signs of the other two, and divides by the determinant. "
      "So the inverse is one sixth times the matrix fourteen, minus six, minus six, three."),
    S(custom("Normal equations with real numbers", p_normal_numbers(2)),
      "Multiply. First entry: fourteen times ten, minus six times twenty-three, is one hundred forty minus one hundred thirty-eight, which is two. Second entry: minus six times ten plus three times twenty-three is minus sixty plus sixty-nine, which is nine. Divide by six: one third, and one and a half. "
      "It is exactly the line gradient descent was heading to. One formula replaces all the steps."),
    S(bullets("Why this is the global minimum, and when it fails", [
        "The loss is convex: its second derivative (Hessian) is (2/n) X^T X.",
        "For any vector v, v^T X^T X v = (length of Xv) squared, which is at least 0. So the Hessian is never negative: a bowl, never a saddle.",
        "A convex function has no other local minimum, so the zero-gradient point is the global minimum.",
        "If X^T X is not invertible (two features that carry the same information), the formula breaks. Regularization, below, fixes it."]),
      "Why is the point where the gradient vanishes really the lowest point? Because the loss is convex. The Hessian is two over n times X transposed X, and for any vector v, v transposed X transposed X v is the squared length of X v, never negative. So the loss is a bowl, never a saddle, with no other local minima. The only catch: the formula needs X transposed X to be invertible. If two features are copies of each other, it is not. Regularization, below, fixes that."),
]

# ---------------- Chapter 6: Polynomial fitting and summary ----------------
_SUM_A = bullets("Part a: summary", [
        "Regression: predict a number. Linear model f(x) = w.x with the bias trick.",
        "Squared loss: (1/2)(y - w.x)^2. Gradient of the risk: average of (w.x - y) x.",
        "GD by hand on (1,2), (2,3), (3,5), alpha = 0.1: risks 6.33, 1.28, 0.28 toward the optimum 0.028 at w = (1/3, 3/2).",
        "Closed form: gradient = 0 gives X^T X w = X^T y, so w* = (X^T X)^(-1) X^T y. Convex, so it is the global minimum.",
        "Polynomial fitting: new features 1, x, x^2, ...; still linear in w. Too many features overfit: next, regularization."])

SCENES += [
    S(custom("Polynomial fitting: curves from a linear model", p_cubic(0)),
      "What if the data is not along a line? Imagine bending a ruler into a hill. This curve, from Recitation five, is the cubic x cubed minus three x squared plus one half x plus two. At minus two it is minus nineteen; at zero, two; at two, minus one; at four, twenty. A straight line cannot follow this. Is linear regression useless here?",
      chapter="Polynomial fitting"),
    S(custom("Polynomial fitting: curves from a linear model", p_cubic(1)),
      "No. Replace the single input x by four features: one, x, x squared and x cubed. Now the prediction is w zero plus w one x plus w two x squared plus w three x cubed. This is still linear in the weights w: we never multiply two weights together. Linear regression only needs the model to be linear in w, not in x."),
    S(custom("Polynomial fitting: curves from a linear model", p_cubic(2)),
      "So we build the matrix X with these four columns and run the same normal equations. The weights come out as two, one half, minus three, and one: exactly the coefficients of the cubic, lowest power first. Warning: the next recitation slide lists them highest power first. Always check the order."),
    S(custom("Polynomial fitting: the general recipe", p_cheat_polys(0)),
      "In general, pick any feature maps psi one to psi k. The prediction is the sum of psi i of x, times w i. Write it as psi of x transposed times w. For a polynomial of degree k, the features are the powers of x.",
      ),
    S(custom("Polynomial fitting: the general recipe", p_cheat_polys(1)),
      "The feature map psi turns one number x into k plus one numbers: one, x, x squared, up to x to the power k."),
    S(custom("Polynomial fitting: the general recipe", p_cheat_polys(2)),
      "The matrix whose rows are psi of each example is called the design matrix. For polynomials it is a Vandermonde matrix: row i is one, x i, x i squared, and so on. Then w star is again X transposed X, inverse, times X transposed y."),
    S(slide_image(R5, 23, "Recitation 5, slide 23: no noise, the fit recovers the cubic exactly; with noise it is close but not exact.", "Polynomial fitting on noisy data"),
      "The recitation's experiment with a cubic. On the left, the points lie exactly on the cubic, and the fit recovers the coefficients three, minus seven, minus twelve and one, highest power first. On the right, noise was added. The detected coefficients are three point three seven, minus seven point eight seven, minus twelve point six six and minus one point five nine: close, but the constant term is quite far off."),
    S(custom("The danger: too many features", p_overfit_teaser(0)),
      "But there is a danger. Here are ten noisy points from a sine wave, drawn as a grey curve. A straight line is too stiff. Its training error is large because it cannot bend."),
    S(custom("The danger: too many features", p_overfit_teaser(1)),
      "A cubic follows the wave and ignores most of the noise. This is about right."),
    S(custom("The danger: too many features", p_overfit_teaser(2)),
      "Now degree nine. With ten points and ten coefficients, the curve goes exactly through every point: training error zero. But between the points it swings wildly, and a new point would be predicted badly. This is overfitting, from video one. The cure is to punish large weights: regularization, which we meet next."),
]
SCENES += pause_question(
    "The model y = w0 + w1 x + w2 x^2 is fitted to data. Is this linear regression?",
    ["No, because x squared is not linear", "Yes: it is linear in the weights w, with features 1, x, x^2", "Only if w2 = 0", "No, it needs a neural network"], 1,
    "Linear regression means linear in the parameters w. The features 1, x, x^2 are computed first, then multiplied by weights.",
    "Pause and think. The model is y equals w zero plus w one x plus w two x squared. Is this linear regression? A: no, because x squared is not linear. B: yes, it is linear in the weights. C: only if w two is zero. D: no, it needs a neural network.",
    "The answer is B. The word linear refers to the weights. The features one, x and x squared are computed first, and then each is multiplied by a weight and added. "
    "So the normal equations apply directly. Exams like to ask exactly this: linear in w, not in x.")
SCENES += [
]


# ======================================================================
# data for the polynomial-ridge plots (computed here, so every picture is real)
# ======================================================================
def _make():
    rng = np.random.RandomState(5)
    n = 12
    xs = np.sort(rng.uniform(0.02, 0.98, n))
    ys = np.sin(2 * np.pi * xs) + rng.normal(0, 0.25, n)
    xv = rng.uniform(0, 1, 60)
    yv = np.sin(2 * np.pi * xv) + rng.normal(0, 0.25, 60)
    return xs, ys, xv, yv
XS, YS, XV, YV = _make()

def feat(x, k=9):
    t = 2 * np.asarray(x, dtype=float) - 1
    return np.vander(np.atleast_1d(t), k + 1, increasing=True)

def ridge_fit(lam):
    X = feat(XS)
    return np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ YS)

def mse(w, x, y):
    return float(np.mean((feat(x) @ w - y) ** 2))

FITS = [(1e-6, "lambda = 0.000001", RED, "high variance"), (0.1, "lambda = 0.1", GREEN, "just right"), (100.0, "lambda = 100", ORANGE, "high bias")]

# ======================================================================
# diagrams
# ======================================================================
def p_decay(step):
    def p(d, im):
        pl = Plot((170, 230, 1250, 850), (0, 50), (0, 1.6))
        pl.frame(d, [0, 10, 20, 30, 40, 50], [0, 0.5, 1.0, 1.5], "gradient descent step t", "weight of feature j")
        pl.fn(d, lambda t: 0.9 ** t, RED, 6)
        for t in (10, 50):
            pl.pt(d, t, 0.9 ** t, 12, RED)
        d.text((pl.X(10) + 14, pl.Y(0.9 ** 10) - 46), "0.35", font=font(30, True), fill=RED)
        d.text((pl.X(50) - 120, pl.Y(0.9 ** 50) - 60), "0.005", font=font(30, True), fill=RED)
        if step >= 1:
            pl.hline(d, 1.5, GREEN, 3)
            pl.fn(d, lambda t: 1.5 - 0.5 * 0.8 ** t, CYAN, 6)
            d.text((pl.X(30), pl.Y(1.5) - 44), "settles at 1.5", font=font(30, True), fill=GREEN)
        box(d, (1320, 230, W - 90, 850), "", fill=CARD, outline=RED if step == 0 else CYAN, width=3)
        if step == 0:
            d.text((1350, 250), "Needless feature", font=font(36, True), fill=RED)
            text_block(d, (1350, 310), "Its data gradient is 0, so only the decay acts.\n\nalpha = 0.1, lambda = 1:\nw <- 0.9 w\n\nAfter 10 steps: 0.35\nAfter 50 steps: 0.005", 32, INK, maxw=450)
        else:
            d.text((1350, 250), "Useful feature", font=font(36, True), fill=CYAN)
            text_block(d, (1350, 310), "The data pulls toward 3 and the decay pulls toward 0.\n\nw <- w - 0.1 [(w - 3) + w] = 0.8 w + 0.3\n\n1, 1.1, 1.18, 1.24, ... 1.5", 32, INK, maxw=450)
    return p

def p_ridge_lambda(step):
    def p(d, im):
        pl = Plot((170, 230, 1250, 850), (0, 50), (0, 1.8))
        pl.frame(d, [0, 10, 20, 30, 40, 50], [0, 0.5, 1.0, 1.5], "lambda", "ridge weight w")
        pl.fn(d, lambda l: 23 / (14 + l), CYAN, 6)
        pts = [(0, "1.643"), (1, "1.533"), (14, "0.821")]
        for l, t in pts[:step + 1]:
            pl.pt(d, l, 23 / (14 + l), 13, ORANGE)
        table(d, 1330, 250, ["lambda", "w = 23/(14+lambda)"], [["0", "1.643"], ["1", "1.533"], ["14", "0.821"], ["1000", "0.023"]][:step + 2], [140, 300], 62, 30)
        text_block(d, (1330, 640), "Exam form: (x.x + lambda) w = x.y, with x.x = 14 and x.y = 23.", 28, ORANGE, maxw=500)
        if step >= 2:
            text_block(d, (1330, 760), "The weight slides smoothly toward 0 as lambda grows. It reaches 0 only in the limit.", 30, GREY, maxw=470)
    return p

def p_dup(step):
    def p(d, im):
        pl = Plot((170, 230, 1010, 920), (0, 2.4), (0, 2.4))
        pl.frame(d, [0, 0.5, 1, 1.5, 2], [0, 0.5, 1, 1.5, 2], "w1", "w2")
        d.line([pl.P(0, 2), pl.P(2, 0)], fill=CYAN, width=6)
        for a, b in ((2, 0), (0, 2), (1, 1)): pl.pt(d, a, b, 12, CYAN)
        d.text((pl.X(1.15), pl.Y(1.0) - 70), "(1, 1)", font=font(28, True), fill=CYAN)
        if step >= 1:
            cx, cy = pl.P(0, 0); r = pl.X(math.sqrt(2)) - pl.X(0)
            d.arc([cx - r, cy - r, cx + r, cy + r], 270, 360, fill=ORANGE, width=4)
        if step >= 2:
            for lam, w in ((0.1, 0.989), (1, 0.903), (10, 0.483)):
                pl.pt(d, w, w, 11, PINK)
            d.text((pl.X(0.5) - 150, pl.Y(0.48) + 14), "lambda=10", font=font(26), fill=PINK)
            d.text((pl.X(1.0) + 14, pl.Y(0.9) + 6), "1, 0.1", font=font(26), fill=PINK)
        box(d, (1070, 230, W - 90, 920), "", fill=CARD, outline=CYAN, width=3)
        if step == 0:
            text_block(d, (1100, 250), "Two identical features a = b = x, targets y = 2x (x = 1, 2, 3).\n\nEvery (w1, w2) with w1 + w2 = 2 predicts 2x exactly: zero training error.\n\nThe blue line is a whole line of perfect solutions: (2,0), (0,2), (1,1)... Which one to pick?", 32, INK, maxw=690)
        elif step == 1:
            text_block(d, (1100, 250), "L2 prefers the smallest ||w||^2.\n\nThe circle of radius square root of 2 touches the line at exactly one point: (1, 1).\n\nRidge shares the weight equally between identical features and gives ONE answer.", 32, INK, maxw=690)
        else:
            text_block(d, (1100, 250), "Ridge solution (lecture convention):\n\nw1 = w2 = 2s / (2s + lambda), s = 14/3\n\nlambda = 0.1:  0.99\nlambda = 1:  0.90\nlambda = 10:  0.48\nlambda -> 0:  (1, 1)\n\nAs lambda grows, both weights shrink toward 0.\n\nExam form (no averages): w1 = w2 = 28 / (28 + lambda).", 32, INK, maxw=690)
    return p

def p_fits(k):
    def p(d, im):
        lam, name, col, tag = FITS[k]
        w = ridge_fit(lam)
        pl = Plot((170, 230, 1250, 850), (0, 1), (-1.8, 1.8))
        pl.frame(d, [0, 0.25, 0.5, 0.75, 1], [-1, 0, 1], "x", "y")
        pl.fn(d, lambda x: math.sin(2 * math.pi * x), DIM, 3)
        pl.fn(d, lambda x: float((feat(x) @ w)[0]), col, 6)
        for x, y in zip(XS, YS): pl.pt(d, x, y, 11, CYAN)
        box(d, (1320, 230, W - 90, 850), "", fill=CARD, outline=col, width=3)
        d.text((1350, 250), name, font=font(36, True), fill=col)
        d.text((1350, 310), tag.upper(), font=font(36, True), fill=INK)
        txt = ["Penalty almost off: huge weights are allowed, the curve chases every noisy point and swings between them.",
               "Penalty moderate: the curve follows the wave and ignores the noise.",
               "Penalty heavy: weights are forced near 0, the curve is almost flat and misses the wave."][k]
        text_block(d, (1350, 380), txt, 30, INK, maxw=450)
        tr, va = mse(w, XS, YS), mse(w, XV, YV)
        text_block(d, (1350, 650), f"training error {tr:.3f}\nvalidation error {va:.3f}", 32, GREY, maxw=450)
        text_block(d, (1350, 760), "grey: the true curve", 26, DIM, maxw=450)
    return p

LGRID = np.linspace(-6, 2, 33)
TRAIN_ERR = [mse(ridge_fit(10 ** l), XS, YS) for l in LGRID]
VAL_ERR = [mse(ridge_fit(10 ** l), XV, YV) for l in LGRID]
BEST_I = int(np.argmin(VAL_ERR))

def p_ulambda(step):
    def p(d, im):
        pl = Plot((170, 230, 1250, 850), (-6, 2), (-2.2, 1.8))
        pl.frame(d, [-6, -4, -2, 0, 2], [-2, -1, 0, 1], "log10 of lambda  (left: tiny penalty, right: huge penalty)", "log10 of the error", tsize=24)
        tr = [pl.P(l, math.log10(e)) for l, e in zip(LGRID, TRAIN_ERR)]
        d.line(tr, fill=CYAN, width=6, joint="curve")
        d.text((pl.X(-5.5), pl.Y(-1.6)), "training error", font=font(30, True), fill=CYAN)
        if step >= 1:
            va = [pl.P(l, min(1.75, math.log10(e))) for l, e in zip(LGRID, VAL_ERR)]
            d.line(va, fill=ORANGE, width=6, joint="curve")
            d.text((pl.X(-4.2), pl.Y(1.45)), "validation error", font=font(30, True), fill=ORANGE)
        if step >= 2:
            lb = LGRID[BEST_I]
            pl.vline(d, lb, GREEN, 4)
            pl.pt(d, lb, math.log10(VAL_ERR[BEST_I]), 14, GREEN)
            d.text((pl.X(lb) - 80, pl.Y(-2.0) - 5), f"best lambda about {10 ** lb:.2f}", font=font(28, True), fill=GREEN)
        box(d, (1320, 230, W - 90, 850), "", fill=CARD, outline=ORANGE, width=3)
        lines = ["Training error only goes up as lambda grows: the model is more restricted.",
                 "Validation error is U-shaped. Left: overfit (high variance). Right: underfit (high bias).",
                 "Pick the lambda at the bottom of the validation curve. Not the training curve!"]
        y = 255
        for t in lines[:step + 1]:
            y = text_block(d, (1350, y), t, 30, INK, maxw=450) + 16
    return p

def p_split(step):
    def p(d, im):
        text_block(d, (100, 180), "All the labeled data, split into three disjoint parts:", 36, INK, True)
        parts = [(100, 700, "Train", CYAN), (700, 1050, "Validation", ORANGE), (1050, 1420, "Test", PINK)]
        for a, b, t, c in parts:
            box(d, (a + 4, 240, b - 4, 340), t, fill=CARD, outline=c, size=40, color=c, bold=True)
        steps = [
            ("1", "For each candidate lambda, train a model ONLY on Train.", CYAN),
            ("2", "Measure each model's error (for example MSE) on Validation.", ORANGE),
            ("3", "Choose the lambda with the lowest validation error.", GREEN),
            ("4", "Retrain with that lambda (Train, or Train + Validation).", CYAN),
            ("5", "Evaluate ONCE on Test: an honest estimate of real-world error.", PINK)]
        for i, (n, t, c) in enumerate(steps[:step]):
            y = 400 + i * 100
            d.ellipse([140, y, 200, y + 60], fill=c); center_text(d, 170, y + 30, n, 34, BG, True)
            text_block(d, (230, y + 8), t, 36, INK, maxw=1500)
    return p

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
]

# ---------------- Chapter 2: Why regularize? ----------------
_WHY_SMALL = bullets("Why prefer small weights? Questions from class", [
        "Small weight: a small change in the input moves the prediction only a little (less sensitive to noise). An outlier can drag the line a lot; a penalty on big weights makes that pull expensive.",
        "It is an inductive bias: our PREFERENCE over functions, not something the data tells us.",
        "A feature that is not needed gets weight about 0 instead of being used in a complicated way.",
        "'Why not just delete the useless features?' We often do not know which ones they are. Regularization: among equally good fits, use fewer features.",
        "L2 shrinks weights but never makes them exactly 0. (L1, Lasso, does. Others: early stopping, dropout, batch normalization.)"])

SCENES += [
    S(bullets("The problem: many models fit equally well", [
        "Analogy: a student can memorize last year's exam, or understand the subject. Both score 100 on last year's exam.",
        "Many weight vectors w give nearly the same training error. Which one do we trust?",
        "Occam's razor: among equally good explanations, prefer the SIMPLER one.",
        "Idea: add a price tag on complexity, measured by the size of the weights: ||w||^2 = w1^2 + w2^2 + ...",
        "Then the learner must pay for every large weight, so it uses one only when the data really needs it."]),
      "Here is the problem. Imagine two students. One memorized last year's exam, the other understood the subject. Both score a hundred on last year's exam, so the training set cannot tell them apart, but on a new exam the second wins. In regression it is the same: many weight vectors give almost the same training error. Which one do we trust? Occam's razor: among equally good explanations, prefer the simpler one. So we put a price tag on complexity, measured by the size of the weights. A large weight costs something, so the learner uses one only when the data really needs it.",
      chapter="Regularization and weight decay"),
    S(slide_image(R6, 5, "Recitation 6, slide 5: three lines separate the data perfectly (the same training error). Which one will generalize best?", "Model selection"),
      "The recitation shows the same problem for classification. Three lines all separate the two classes perfectly, so all three have training error zero. A tiny change in the data could make one of them wrong. "
      "We need a rule for choosing among them. For regression, that rule is regularization."),
    S(slide_image(R6, 8, "Recitation 6, slide 8: degree-10 polynomial, without L2 (orange, wild) and with L2, lambda = 0.01 (green, smooth).", "Ridge on a polynomial"),
      "And here is what it buys us, from the recitation. About fifteen noisy points from a sine wave. Orange: a degree ten polynomial with no regularization. It passes close to every point and swings wildly in between. Green: the same degree ten polynomial with an L2 penalty of lambda equal to zero point zero one. "
      "It is smooth and close to the true curve. Same model class, same data, and the only difference is the penalty."),
    S(custom("L2 regularization: the definition", lambda d, im: (
        formula(im, (960, 330), [(r"L(S,w)=", INK), (r"\frac{1}{N}\sum_{i=1}^{N}\ell(w,x_i,y_i)", CYAN), (r"+", INK), (r"\frac{\lambda}{2}\,\|w\|_2^{2}", ORANGE)], 84, "mm", maxw=1700),
        text_block(d, (120, 480), "data term: how well we fit the examples", 36, CYAN, True, maxw=800),
        text_block(d, (1000, 480), "penalty: how big the weights are", 36, ORANGE, True, maxw=800),
        formula(im, (960, 660), r"\|w\|_2^{2}=w_1^{2}+w_2^{2}+\dots+w_d^{2}", 66, "mm"),
        text_block(d, (120, 790), "w = (3, 4):  ||w||^2 = 9 + 16 = 25      w = (1, 1):  ||w||^2 = 2", 36, INK, maxw=1700),
        text_block(d, (120, 870), "lambda = 0: no regularization.      lambda very large: w is forced to about 0, the model ignores the data.", 36, GREY, maxw=1700))),
      "The definition, from slide forty-two. The new loss has two parts. The first, in blue, is the usual average loss on the training examples. The second, in orange, is the penalty: lambda over two, times the squared L2 norm of w, the sum of the squares of all the weights. The vector three, four has squared norm twenty-five, while one, one has only two. Lambda is a knob. Lambda zero means no regularization. A huge lambda forces w to about zero, and the model ignores the data and predicts a constant. In between, we trade fit against simplicity."),
    S(_WHY_SMALL,
      "Why are small weights good? Recitation six answers: with a small weight, a small change in the input changes the prediction only a little, so the model is less sensitive to noise. In the lecturer's picture, one mistaken measurement, an outlier, can drag the line a lot; a penalty on big weights makes such a pull expensive. The lecturer stressed that this is an inductive bias, a preference over types of functions, and it does not come from the data."),
    S(_WHY_SMALL,
      "It is our belief that simpler functions generalize better. "
      "A student asked: why not just delete the useless features? Because often we do not know which ones are useless. Regularization lets the data decide. Finally, L2 shrinks weights but does not set them exactly to zero. L1 regularization, called Lasso, does. We only name it here."),
]

# ---------------- Chapter 3: Weight decay ----------------
SCENES += derivation_steps("Why L2 is called weight decay", [
    (r"\frac{\partial}{\partial w_j}\ \frac{\lambda}{2}\,(w_1^2+\dots+w_d^2)=\lambda\,w_j", "only the j-th square depends on w_j: its derivative is 2 w_j, and the one half cancels the 2",
     "Inside gradient descent, we need the penalty's gradient. Take the derivative with respect to one weight, w j. Only the term w j squared depends on w j, and its derivative is two w j. The one half cancels the two, leaving lambda times w j. So the gradient of the penalty is lambda times the whole vector w. That is why the lecture writes a half."),
    (r"w\ \leftarrow\ w-\alpha\,(g+\lambda w)", "g = gradient of the data term, alpha = learning rate; the penalty adds lambda w",
     "Now the gradient descent update. The new w equals the old w, minus alpha times the full gradient. The full gradient is g, the gradient of the data term, plus lambda w from the penalty."),
    (r"w\ \leftarrow\ (1-\alpha\lambda)\,w\ -\ \alpha\,g", "regroup: first SHRINK w by the factor (1 - alpha lambda), then take the usual data step",
     "Regroup the terms. The new w equals one minus alpha lambda, times the old w, minus alpha times g. Read it as two moves. First, shrink every weight by the factor one minus alpha lambda. Then take the usual step from the data. "
     "Because every iteration multiplies the weights by a number below one, this is called weight decay."),
    (r"\alpha=0.1,\ \lambda=1:\quad 1-\alpha\lambda=0.9", "a concrete factor: every step keeps 90 percent of each weight",
     "With alpha zero point one and lambda one, the shrink factor is zero point nine. Every step keeps ninety percent of each weight. Think of a rubber band pulling each weight toward zero, while the data gradient pulls back only on the weights it actually needs."),
], legend=[(r"w", "weight vector"), (r"g", "gradient of the data loss"), (r"\alpha", "learning rate"), (r"\lambda", "regularization strength")], size=62,
   exam=None)
SCENES += [
    S(custom("Worked example: weight decay", p_decay(0)),
      "Slide forty-four shows two features. First a needless feature, one the data does not use, so its data gradient is zero. Each step only multiplies the weight by zero point nine. Starting from one, after ten steps the weight is zero point nine to the ten, which is zero point three five, and after fifty steps zero point zero zero five. The penalty alone has almost switched the useless feature off."),
    S(custom("Worked example: weight decay", p_decay(1)),
      "Now a useful feature. The data pulls the weight toward three: its data gradient is w minus three. With the decay, the update is w minus zero point one times w minus three plus w, which simplifies to zero point eight w plus zero point three. From one we get one point one, then one point one eight, and so on. It settles where the two pulls balance: w minus three plus lambda w equals zero, so w equals three over one plus lambda, which is one and a half. The data wanted three, the penalty shrank it to one and a half. L2 shrinks weights, it never zeroes them."),
]
SCENES += pause_question(
    "Gradient descent with L2: alpha = 0.05 and lambda = 2. A needless feature has weight 1.0 and zero data gradient. What is its weight after ONE step?",
    ["0.9", "0.95", "0.1", "0.8"], 0,
    "w <- (1 - alpha lambda) w = (1 - 0.05 x 2) x 1.0 = 0.9.",
    "Pause and think. Alpha is zero point zero five and lambda is two. A needless feature has weight one and zero data gradient. What is its weight after one step? Options: zero point nine, zero point nine five, zero point one, or zero point eight.",
    "The answer is A, zero point nine. The shrink factor is one minus alpha times lambda, which is one minus zero point zero five times two, so zero point nine. The weight becomes zero point nine times one. "
    "The common mistake is to use only lambda, or only alpha, instead of their product.")


# ---------------- Chapter 4: Ridge closed form ----------------
def p_conventions(d, im):
    rows = [["Lecture 4-5 slides", "(1/2N) sum (y - w.x)^2 + (lambda/2) ||w||^2", "(X^T X/N + lambda I)^(-1) X^T y / N"],
            ["Exam Moed B Q11", "||Xw - y||^2 + lambda ||w||^2", "(X^T X + lambda I)^(-1) X^T y"],
            ["Recitation 6, slides 6-7", "(1/2n) sum (y - w.x)^2 + lambda ||w||^2", "slide 7: the exam form; strictly 2 n lambda"]]
    table(d, 110, 230, ["Source", "Loss as written", "Closed form"], rows, [330, 700, 650], 110, 28, colors=[[ORANGE, INK, INK], [GREEN, INK, GREEN], [PINK, INK, PINK]])
    box(d, (110, 790, W - 110, 990), "All three are the SAME family. They differ only by a constant that rescales lambda: lambda_exam = N x lambda_lecture = 2n x lambda_recitation. The shape (X^T X + lambda I) and the behaviour are identical. (With the recitation's lambda, weight decay would use the factor 1 - 2 alpha lambda.) This video derives the exam form, because it is what you will be asked.", fill=PALE_OR, outline=ORANGE, size=30)

SCENES += [
    S(bullets("Ridge regression = squared loss + L2 penalty", [
        "Linear regression with the L2 penalty is called ridge regression.",
        "Loss: (1/2N) sum (y_i - w.x_i)^2 + (lambda/2) ||w||^2.",
        "Gradient: (1/N) sum x_i (w.x_i - y_i) + lambda w.",
        "Still a bowl (convex), so gradient descent works. But it also has a closed form."]),
      "Ridge regression is linear regression with the L2 penalty. On slide forty-five the loss is one over two N times the sum of squared errors, plus lambda over two times the squared norm of w. Its gradient is the average of x times prediction minus truth, plus lambda w. A sum of convex functions is convex, so it is still a bowl, and as before we can find its bottom with a formula.",
      chapter="Ridge closed form"),
    S(custom("Warning: three conventions for the constants", p_conventions),
      "A warning about constants. The lecture, the exam and the recitation write the loss with different factors. The lecture uses one over two N and lambda over two. The lecturer's exam uses the plain sum of squares plus lambda times the squared norm. Recitation six, slides six and seven, writes one over two n with plain lambda, so its closed form is strictly off by a constant: it would need two n lambda. All are the same family, and only the scale of lambda changes. We derive the exam form, with no averages to carry."),
]
SCENES += derivation_steps("Deriving the ridge closed form (exam form)", [
    (r"L(w)=\|Xw-y\|^{2}+\lambda\|w\|^{2}", "the objective: squared errors plus lambda times the squared norm",
     "Start from the objective, exactly as the lecturer wrote it: the squared length of X w minus y, plus lambda times the squared length of w. Here X has one row per example, and y is the vector of targets."),
    (r"L(w)=w^{T}X^{T}Xw-2\,y^{T}Xw+y^{T}y+\lambda\,w^{T}w", "expand (Xw - y)^T (Xw - y) by multiplying out",
     "Expand the first term. Xw minus y, transposed, times Xw minus y, gives w transposed X transposed X w, minus two y transposed X w, plus y transposed y. The penalty is lambda w transposed w."),
    (r"\nabla_w L=2\,X^{T}Xw-2\,X^{T}y+2\lambda\,w", "differentiate each term: the y^T y term has no w, so it disappears",
     "Take the gradient term by term. The first gives two X transposed X w. The second gives minus two X transposed y. The y transposed y term does not contain w, so it disappears. The penalty gives two lambda w."),
    (r"X^{T}Xw+\lambda\,w=X^{T}y", "set the gradient to 0 and divide by 2",
     "At the minimum, the gradient is zero. Divide everything by two and move X transposed y to the right: X transposed X w plus lambda w equals X transposed y."),
    (r"(X^{T}X+\lambda I)\,w=X^{T}y", "write lambda w as lambda I w, then factor w out. Do not forget the identity I!",
     "Now factor w out. But careful: lambda is a number, and X transposed X is a matrix, so you cannot add them. Write lambda w as lambda times the identity matrix I, times w. Then X transposed X plus lambda I, times w, equals X transposed y. Forgetting the I loses points."),
    (r"w^{*}=(X^{T}X+\lambda I)^{-1}X^{T}y", "multiply both sides by the inverse (it exists for lambda > 0, see next scene)",
     "Finally, multiply both sides by the inverse. The ridge solution is X transposed X plus lambda I, inverse, times X transposed y. Important for the exam: this is exactly Moed B, question eleven, part a, six points. Gradient, set to zero, factor with the identity, invert."),
], legend=[(r"X", "n by d data matrix"), (r"y", "vector of n targets"), (r"\lambda", "regularization strength"), (r"I", "identity matrix (ones on the diagonal)")], size=46,
   exam="2026 Moed B Q11a: show this closed form (6 pts)")
SCENES += [
    S(bullets("Same result in the lecture's notation", [
        "Slide 46 sets the gradient to 0: (1/N) sum x (w.x - y) + lambda w = 0.",
        "It defines two AVERAGES: the matrix A = (1/N) sum x x^T (the slide calls it X^T X) and the vector b = (1/N) sum y x.",
        "Then 0 = -b + (A + lambda I) w, so w* = (A + lambda I)^(-1) b.",
        "With the ordinary unnormalized X^T X, the same thing reads w* = (X^T X + N lambda I)^(-1) X^T y: the exam's lambda is N times the lecture's."]),
      "The lecture reaches the same result with averages. Slide forty-six sets the gradient to zero. It defines a matrix A as the average of x times x transposed, the slide's X transposed X with a one over N built in, and a vector b as the average of y times x. Then zero equals minus b plus A plus lambda I, times w, so w star is A plus lambda I, inverse, times b. With the ordinary unnormalized matrix this reads X transposed X plus N lambda I, so lambda in the exam equals N times lambda in the lecture."),
    S(custom("Ridge with real numbers", p_ridge_lambda(0)),
      "Let's compute with the one feature data from before, without bias: the points one two, two three, three five. X transposed X is one plus four plus nine, which is fourteen, and X transposed y is two plus six plus fifteen, which is twenty-three. With lambda zero, the weight is twenty-three over fourteen, which is one point six four three: ordinary least squares. This uses the exam form, X transposed X plus lambda, times w, equals X transposed y."),
    S(custom("Ridge with real numbers", p_ridge_lambda(1)),
      "With lambda equal to one, the weight is twenty-three over fifteen, which is one point five three three. A little smaller."),
    S(custom("Ridge with real numbers", p_ridge_lambda(2)),
      "With lambda fourteen, twenty-three over twenty-eight, which is zero point eight two one: half. With lambda one thousand, twenty-three over one thousand and fourteen, about zero point zero two three. As lambda grows, the weights shrink smoothly toward zero. For huge lambda the inverse behaves like one over lambda, so w star is about X transposed y over lambda, which goes to zero. For lambda zero we get ordinary least squares back."),
    S(bullets("Why the matrix is always invertible", [
        "X^T X is positive semidefinite: v^T X^T X v = (length of Xv)^2 >= 0. Its eigenvalues are >= 0, possibly 0.",
        "Adding lambda I adds lambda to every eigenvalue: all eigenvalues are >= lambda > 0.",
        "A matrix with no zero eigenvalue is invertible. So (X^T X + lambda I) is invertible for every lambda > 0, even if X^T X is not (duplicate features, or more features than examples, d > N).",
        "For lambda = 0 ridge reduces to ordinary least squares."]),
      "Why does the inverse always exist? X transposed X is positive semidefinite: v transposed X transposed X v is the squared length of X v, never negative. So its eigenvalues are zero or positive, and an eigenvalue of exactly zero makes it singular. Adding lambda times the identity adds lambda to every eigenvalue, so all are at least lambda, which is positive. The matrix is invertible, even when there are more features than examples."),
    S(custom("Worked example: duplicated features", p_dup(0)),
      "Slide forty-seven makes this concrete. Two features are identical copies: a equals b equals x. The targets are two x for x equal to one, two, three. Any weights with w one plus w two equal to two predict perfectly: a whole line of equally perfect solutions. Here X transposed X is singular, so the normal equations have no unique answer."),
    S(custom("Worked example: duplicated features", p_dup(1)),
      "Ridge picks exactly one. Among all perfect solutions, L2 prefers the smallest squared norm, which is the point of the line closest to the origin: one, one. The dashed circle touches the line there. "
      "Ridge shares the weight equally between identical features."),
    S(custom("Worked example: duplicated features", p_dup(2)),
      "With lambda positive, the solution is w one equals w two equals two s over two s plus lambda, where s is fourteen thirds, the average of x squared. For lambda zero point one it is zero point nine nine, for lambda one it is zero point nine zero, and for lambda ten it is zero point four eight. "
      "As lambda goes to zero we approach one, one, and as lambda grows both weights shrink toward the origin. In the exam form, without averages, the same weights are twenty-eight over twenty-eight plus lambda, because the exam's lambda is N, here three, times the lecture's lambda."),
    S(bullets("The cost of the closed form", [
        "Forming X^T X costs about N d^2 operations. Inverting the d by d matrix costs about d^3, and storing it costs d^2 memory.",
        "d = 1,000,000 features: the matrix has 10^12 entries, about 8 terabytes in 64-bit numbers. Impossible.",
        "Gradient descent and SGD need only O(d) memory and about O(d) work per example.",
        "We use SGD for huge models, which is the topic of video 11. It is also the lecturer's Moed B Q11 b and c."]),
      "One more point, which the lecturer also asked. The closed form needs X transposed X, costing about N times d squared, and a d by d inversion, costing about d cubed, with d squared memory. With a million features that matrix has a million million entries, around eight terabytes: impossible. Gradient methods only keep vectors of length d, so for very large d we use stochastic gradient descent, which we meet in video eleven."),
]

# ---------------- Chapter 5: Bias, variance, choosing lambda ----------------
SCENES += [
    S(bullets("Bias and variance", [
        "Bias: the model is too simple or too rigid. Even with infinite data it misses the true pattern. High bias = UNDERFITTING (training error is also high). Approximation error.",
        "Variance: the model is too flexible. It changes a lot when the training sample changes. High variance = OVERFITTING (tiny training error, large test error). Estimation error.",
        "Analogy: bias is a stubborn student with one rule of thumb; variance is a student who memorizes this year's exam.",
        "Regularization trades them: more lambda = more bias, less variance."]),
      "The two words we promised. Bias means the model is too simple or too rigid: even with endless data it would miss the true pattern, so it underfits, and training error is high too. Variance means the model is too flexible: it changes a lot when the training sample changes, so it overfits, with tiny training error and large test error. Think of a stubborn student with one rule of thumb, against a student who memorizes this year's exam. In the language of video two, bias is approximation error and variance is estimation error. A larger lambda means more bias and less variance.",
      chapter="Bias, variance and lambda"),
    S(custom("Same model, three values of lambda", p_fits(0)),
      "Here is the same degree nine polynomial on twelve noisy points from a sine wave, in three versions. First, lambda almost zero. The weights can be huge, the curve chases every noisy point and swings between them. Training error is tiny, but validation error is large. This is high variance."),
    S(custom("Same model, three values of lambda", p_fits(1)),
      "Second, lambda zero point one. The curve follows the wave and ignores the noise. Training error is a bit higher than before, but validation error is by far the lowest. This is the sweet spot."),
    S(custom("Same model, three values of lambda", p_fits(2)),
      "Third, lambda one hundred. The weights are forced near zero, and the curve is almost flat. It misses the wave: both training and validation error are high. This is high bias, underfitting."),
    S(custom("Choosing lambda: the error curves", p_ulambda(0)),
      "Let's plot the error against lambda, on a logarithmic axis. The training error, in blue, only goes up as lambda grows, because a stronger penalty restricts the model more.",
      ),
    S(custom("Choosing lambda: the error curves", p_ulambda(1)),
      "The validation error, in orange, is a U. On the left, the penalty is too weak, and the model overfits. On the right, the penalty is too strong, and the model underfits."),
    S(custom("Choosing lambda: the error curves", p_ulambda(2)),
      "We choose the lambda at the bottom of the validation curve, here about zero point two, to the right of the bump. Never the lambda that minimizes training error: that would always be the smallest lambda, which overfits."),
    S(custom("A structured procedure to choose lambda", p_split(1)),
      "Now the procedure, which is part c of the lecturer's Moed A question three. Lambda is a hyperparameter: unlike w, we cannot learn it by minimizing the training loss. We split the data into three disjoint parts: train, validation and test. "
      "Step one: for each candidate lambda, train a model only on the train set.", exam="2026 Moed A Q3c: train / validation / test"),
    S(custom("A structured procedure to choose lambda", p_split(3)),
      "Step two: measure each model's error, for example the mean squared error, on the validation set. Step three: choose the lambda with the lowest validation error.", exam="2026 Moed A Q3c: train / validation / test"),
    S(custom("A structured procedure to choose lambda", p_split(5)),
      "Step four: retrain with that lambda, on the train set, or on train plus validation. Step five: evaluate once on the test set. The test set was never used for any choice, so it gives an honest estimate of real-world performance. "
      "If data is scarce, use K-fold cross validation: the validation fold rotates and the errors are averaged.", exam="2026 Moed A Q3c: train / validation / test"),
    S(bullets("Rules for lambda", [
        "Tune lambda on the VALIDATION set: never on train (always picks the smallest lambda), never on test (it would no longer be honest).",
        "Typical values are small, like 10^-4 or 10^-5, searched on a logarithmic grid.",
        "Ridge is NOT scale invariant: dividing a feature by 1000 changes its coefficient 1000 times and its penalty a lot, so results change for lambda > 0 (2022 Moed B, Q7). Standardize features first.",
        "Ridge classification: run ridge on labels -1/+1 and use the sign (video 11); choose lambda the same way."]),
      "Some rules. Tune lambda on the validation set: never on the training set, which always picks the smallest lambda, and never on the test set, which would spoil it. Typical values are small, like ten to the minus four, searched on a logarithmic grid. Ridge is not scale invariant: if you divide a feature by a thousand, its coefficient becomes a thousand times larger, and so does its penalty, so the fitted function changes. An older exam asks exactly this. So standardize your features. Ridge also works for classification, as we see next video."),
]

# ---------------- Chapter 6: Exam workshop ----------------
EXQ_A = "2026 Moed A, Q3 (7 pts)"
EXQ_B = "2026 Moed B, Q11 (12 pts)"
SCENES += [
    S(slide_image(EXA, 4, "2026 Moed A, Q3 (7 points), Hebrew copy: top plot A, bottom plot B.", "Exam workshop: Moed A Question 3", crop=(0.15, 0.20, 0.85, 0.73), zoom_box=(120, 200, W - 120, 1010)),
      "Exam workshop one: The lecturer's Moed A, question three, seven points. A researcher trains linear regression with high degree polynomial features and an L2 penalty. He tried lambda equal to zero point zero zero zero five and lambda equal to ten, plotted both fits with the training points, and forgot which was which. The top plot, A, is a smooth, nearly flat red curve that misses most points. The bottom plot, B, is a wavy green curve that hugs the points.",
      chapter="Exam workshop", exam=EXQ_A),
    S(bullets("Question 3: what is asked", [
        "(a) Which lambda value goes with each graph? Justify.",
        "(b) Which model has HIGH BIAS and which has HIGH VARIANCE? Explain.",
        "(c) Propose a structured procedure to find the best lambda from a candidate set. Say which datasets are used at each step."]),
      "Three parts. A: which lambda goes with which graph, with justification. B: which model has high bias and which high variance, with explanation. C: propose a structured procedure to choose the best lambda, and say which dataset is used at each step. Note: the English copy prints three points for part a and the Hebrew copy two; the total of seven only works with two.",
      exam=EXQ_A),
    S(bullets("Model answer, part (a): 2 points", [
        "Graph A (smooth, flat): lambda = 10.",
        "Graph B (wavy, hugs the points): lambda = 0.0005.",
        "Why: lambda is the strength of the penalty on the size of the weights. A large lambda forces small weights, so the model is simple and smooth and cannot pass through every point (A).",
        "A tiny lambda is almost no penalty, so large weights are allowed and the polynomial fits the training points tightly and wiggly (B)."]),
      "Part a. Graph A, the smooth one, is lambda equal to ten. Graph B, the wavy one, is lambda equal to zero point zero zero zero five. The justification earns most of the points: lambda sets the strength of the penalty on the size of the weights. A big lambda forces small weights, giving a simple, smooth curve that cannot pass through every point. A tiny lambda barely penalizes anything, so the polynomial can use large weights and wiggle through the points. A trap: the English copy of the exam prints the plots in the opposite order, so follow the labels.",
      exam=EXQ_A),
    S(bullets("Model answer, part (b): 2 points", [
        "A (lambda = 10) has HIGH BIAS: underfitting. Too simple to capture the trend, so even the training error is high.",
        "B (lambda = 0.0005) has HIGH VARIANCE: overfitting. It fits the noise of these particular points. A small change in the training sample would change the curve a lot, so the error on new data is high."]),
      "Part b. Model A has high bias. It is too simple and smooth to capture the trend, so it underfits, and its training error is high. Model B has high variance. It is too complex and fits the noise of these specific points. A small change in the training sample would change the function drastically, so its error on new data is high.",
      exam=EXQ_A),
    S(bullets("Model answer, part (c): 3 points", [
        "1. Split the data into disjoint Train, Validation and Test sets.",
        "2. For each candidate lambda, train the model ONLY on the train set.",
        "3. Evaluate each trained model (e.g. MSE) on the VALIDATION set.",
        "4. Choose the lambda with the lowest validation error.",
        "5. Retrain with it (train, or train + validation) and measure ONCE on the TEST set for an unbiased estimate. (K-fold cross validation is an acceptable alternative.)"]),
      "Part c, three points. One: split the data into disjoint train, validation and test sets. Two: for each candidate lambda, train only on the train set. Three: evaluate each model on the validation set. Four: pick the lambda with the lowest validation error. Five: train the final model with that lambda and measure it once on the test set, for an unbiased estimate. Graders look for: tune on validation, never on train or test, and touch the test set only once.",
      exam=EXQ_A),
    S(slide_image(EXB, 13, "2026 Moed B, Question 11 (12 points): ridge closed form, the cost with huge d, and the SGD update.", "Exam workshop: Moed B Question 11", crop=(0.08, 0.36, 0.92, 0.66), zoom_box=(120, 200, W - 120, 1010)),
      "Exam workshop two: Moed B, question eleven, twelve points, the biggest question in this video. Linear regression with ridge. The matrix X has N rows and d columns, y is the target vector, and the objective is the squared length of X w minus y, plus lambda times the squared length of w. Part a, six points: show the closed form is X transposed X plus lambda I, inverse, times X transposed y. Part b, three points: what is the computational problem when d is huge, and why is SGD better? Part c, three points: write the SGD update with one example.",
      exam=EXQ_B),
    S(bullets("Model answer, part (a): 6 points", [
        "L(w) = (Xw - y)^T (Xw - y) + lambda w^T w.",
        "Gradient: 2 X^T (Xw - y) + 2 lambda w = 0.",
        "So X^T X w - X^T y + lambda w = 0, i.e. (X^T X + lambda I) w = X^T y.",
        "w* = (X^T X + lambda I)^(-1) X^T y.  Do not forget the identity I (lambda w = lambda I w)."]),
      "Part a is the derivation we did, so here is what to write. L of w equals X w minus y, transposed, times itself, plus lambda w transposed w. The gradient is two X transposed times X w minus y, plus two lambda w, set to zero. That gives X transposed X w minus X transposed y plus lambda w equals zero, then X transposed X plus lambda I, times w, equals X transposed y, and finally the inverse. Four lines, and do not forget the I.",
      exam=EXQ_B),
    S(bullets("Model answer, part (b): 3 points", [
        "The closed form needs to form and invert the d by d matrix X^T X + lambda I.",
        "Inversion costs O(d^3) time and O(d^2) memory: infeasible for millions of features.",
        "SGD updates the weights using the gradient of ONE example (or a mini-batch): O(d) work per step and no matrix to store or invert."]),
      "Part b. For a huge number of features, the closed form needs to form and invert a d by d matrix. Inversion takes order d cubed time and order d squared memory, which is infeasible for millions of features. "
      "SGD updates the weights using the gradient of a single example or a mini-batch. Each step costs about order d, and no big matrix is ever stored or inverted.",
      exam=EXQ_B),
]
SCENES += derivation_steps("Model answer (c): SGD update for one example", [
    (r"L_i(w)=(x_i^{T}w-y_i)^{2}+\lambda\,w^{T}w", "the loss of ONE example (x_i, y_i), with the penalty",
     "Part c. Take one training example, x i and y i. Its loss is the squared error, x i transposed w minus y i, squared, plus lambda w transposed w."),
    (r"\nabla_w L_i=2\,(x_i^{T}w-y_i)\,x_i+2\lambda\,w", "chain rule on the square gives 2 times the error times x_i; the penalty gives 2 lambda w",
     "Show the gradient, because the question says so. By the chain rule, the square gives two times the error, times x i. The penalty gives two lambda w."),
    (r"w^{(t)}\leftarrow w^{(t-1)}-\eta\, [\,2\,(x_i^{T}w^{(t-1)}-y_i)\,x_i+2\lambda\,w^{(t-1)} ]", "the update: step against the gradient, with learning rate eta",
     "The update subtracts eta times that gradient. The new w equals the old w, minus eta times two times error times x i, plus two lambda w. That is the exact rule the official answer expects."),
    (r"x_i=(1,2),\ y_i=5,\ w=(0.5,0.5),\ \lambda=0.1,\ \eta=0.1\ \Rightarrow\ w^{\mathrm{new}}=(1.19,\,1.89)", "numbers: error 1.5 - 5 = -3.5, gradient (-7,-14) + (0.1, 0.1) = (-6.9, -13.9)",
     "A numeric check. Take x i equal to one, two, y i equal to five, w equal to zero point five, zero point five, lambda zero point one and eta zero point one. The prediction is one point five, so the error is minus three point five. The gradient is minus seven, minus fourteen, plus zero point one, zero point one: minus six point nine and minus thirteen point nine. Subtracting zero point one times it, the new weights are one point one nine and one point eight nine: they grow toward the target, with a little pull toward zero."),
], legend=[(r"x_i,\ y_i", "the chosen training example"), (r"\eta", "learning rate"), (r"w^{(t)}", "weights after step t"), (r"\lambda", "regularization strength")], size=50,
   exam="2026 Moed B Q11c: show the gradient (3 pts)")
SCENES += [
    S(bullets("Grading hints and a subtle point for Q11", [
        "(a) is 6 points: gradient, set to zero, factor with the identity I, invert. Missing the I is the typical loss.",
        "(c) requires SHOWING the single-example gradient, not only the final update.",
        "Subtle: if the full objective is the SUM of per-example losses, the penalty would be counted N times; strictly each L_i should carry lambda/N. The official answer uses lambda in each L_i, an accepted simplification.",
        "Per full gradient step: O(N d). Forming X^T X once: O(N d^2)."]),
      "Grading hints. Part a is six points, and the usual loss is forgetting the identity matrix. Part c needs the single-example gradient shown, not just the update. A subtle point: if the full objective is the sum of per-example losses, the penalty would be counted N times, so strictly each example's loss should carry lambda over N. The official answer uses lambda in each loss, an accepted simplification, and you may state your convention clearly.",
      exam=EXQ_B),
]
SCENES += derivation_steps("Older exam: ridge, orthogonal design (2019 B, Q7)", [
    (r"X^{T}X=I\quad(\text{rows have length 1 and are perpendicular})", "check: row 1 has 1/4 + 3/4 = 1, rows 1 and 3 have dot product -sqrt3/4 + sqrt3/4 = 0",
     "An older exam. A four by four matrix X with a special structure, lambda equal to two, and the question: what can we say about c, the length of beta divided by the length of y? First check the matrix. Each row has length one, for example one quarter plus three quarters. And the first and third rows are perpendicular. So X is orthogonal: X transposed X equals the identity."),
    (r"\beta=(I+2I)^{-1}X^{T}y=\frac{1}{3}\,X^{T}y", "plug into the ridge closed form with lambda = 2",
     "Now plug into the ridge formula. X transposed X plus two I is I plus two I, which is three I, whose inverse is one third. So beta equals one third times X transposed y."),
    (r"\|\beta\|=\frac{1}{3}\,\|X^{T}y\|=\frac{1}{3}\,\|y\|\ \Rightarrow\ c=\frac{1}{3}", "an orthogonal matrix does not change lengths",
     "An orthogonal matrix preserves lengths, so the length of X transposed y equals the length of y. Therefore c equals one third. Answer b. In general, ridge with an orthogonal design just divides the least squares weights by one plus lambda."),
], legend=[(r"\beta", "the ridge weights"), (r"\lambda", "equals 2 here"), (r"c", "length of beta over length of y")], size=58)
SCENES += [
    S(bullets("Older exams on this video (1/2)", [
        "2019 Moed A, Q6 (which is FALSE?): the number of zero entries of the ridge solution grows with lambda is FALSE. Ridge shrinks but does not zero (that is Lasso). X = identity gives beta_i = y_i / (1 + lambda): true.",
        "2018 Moed B, Q10: two coefficient paths. The one where coefficients hit exactly 0 at finite lambda is Lasso (L1); the smooth one that only approaches 0 is Ridge.",
        "2019 Moed B, Q6: train loss far below validation loss: regularization may raise approximation error but is likely to lower estimation error."]),
      "The older exams that touch this video. 2019 Moed A: the false statement is that the number of zero weights grows with lambda; ridge shrinks weights but never makes them exactly zero. With X equal to the identity, each weight is y i over one plus lambda. 2018 Moed B: the path where coefficients hit exactly zero is the Lasso, the smooth path is ridge. 2019 Moed B: a gap between train and validation loss means overfitting; regularization may raise approximation error but lowers estimation error."),
    S(bullets("Older exams on this video (2/2)", [
        "2022 Moed B, Q5: regularizing the weights in linear regression: bias goes UP, variance goes DOWN.",
        "2022 Moed B, Q4: ridge with lambda to infinity is a tight cluster far from the target (all bias, no variance).",
        "2022 Moed B, Q7: rescaling a feature (grams to kilograms) changes ridge for lambda > 0, so none of the 'always equal' statements holds; with lambda = 0 the predictions would be the same."]),
      "In 2022 Moed B, regularizing raises bias and lowers variance, and ridge with huge lambda is all bias, a tight cluster far from the target. And rescaling a feature changes ridge when lambda is positive, because the penalty treats the rescaled coefficient differently. With lambda zero, the predictions would be the same."),
]

# ---------------- Chapter 7: Summary ----------------
SCENES += [
]

# ---------------- Chapter: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "Regression predicts a number, classification a label: different losses.",
        "The half in the lecture's loss does not change the best weights. Constants differ between sources: state your convention.",
        "Linear means linear in the WEIGHTS, so polynomial fitting is still linear regression. Zero training error is not the goal.",
        "The closed form needs X^T X invertible; ridge uses X^T X + lambda I, always invertible for lambda > 0.",
        "Large lambda: simple, high bias. Small lambda: flexible, high variance. Decay factor 1 - alpha lambda. L2 never gives exact zeros.",
        "Tune lambda on validation. Ridge is sensitive to feature scale."]),
      "Common mix-ups. One: regression predicts a number, classification a label, and they use different losses. Two: the half in the lecture's loss changes nothing about the best weights, and the constants differ between sources, so state your convention. "
      "Three: linear means linear in the weights, so polynomial fitting is still linear regression, and zero training error is not the goal. "
      "Four: the closed form breaks when X transposed X cannot be inverted, while the ridge matrix X transposed X plus lambda I always can. "
      "Five: a large lambda gives a simple, high bias model, a small lambda a flexible, high variance one, the decay factor is one minus alpha times lambda, and L2 never makes weights exactly zero. "
      "Six: tune lambda on the validation set, and remember ridge is sensitive to feature scale.", chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Squared loss (1/2)(y - w.x)^2, gradient (w.x - y) x. GD by hand: risks 6.33, 1.28, 0.28 toward the optimum 0.028 at w = (1/3, 3/2).",
        "Normal equations X^T X w = X^T y, w* = (X^T X)^(-1) X^T y; global minimum since the loss is convex.",
        "Polynomial features: linear in w. Degree 9 on 10 points overfits.",
        "Ridge: L + (lambda/2)||w||^2. GD: weights times (1 - alpha lambda) each step. Closed form (X^T X + lambda I)^(-1) X^T y.",
        "Lambda trades bias against variance; choose it on a validation set."]),
      "Summary. Regression predicts a number with a linear model. The squared loss has gradient prediction minus truth, times x, and gradient descent by hand took the risk from six point three three to one point two eight to zero point two eight, heading for the optimum of zero point zero two eight. "
      "Setting the gradient to zero gives the normal equations, and w star equals X transposed X inverse times X transposed y. Polynomial fitting is linear regression on new features, and a high degree overfits. "
      "L2 regularization adds lambda over two times the squared norm of w. In gradient descent it is weight decay, with factor one minus alpha lambda, and the closed form is X transposed X plus lambda I, inverse, times X transposed y, which always exists. For huge d we use SGD. Lambda trades bias against variance, and we choose it on a validation set."),
    S(bullets("Answer from memory before video 11", [
        "1. Write the squared loss of one example and its gradient. Derive the normal equations and state the shapes of X, w and y.",
        "2. Derive the ridge closed form from the objective, and say why the inverse always exists.",
        "3. Write the gradient descent update with L2 and explain weight decay with numbers. Given two plots of the same polynomial model, which lambda is larger, which has high bias, and how do you choose lambda?"]),
      "Before video eleven, answer from memory. One: write the squared loss of one example and its gradient, and derive the normal equations. "
      "Two: derive the ridge closed form, and say why the inverse always exists. "
      "Three: write the gradient descent update with L2 and explain weight decay with numbers. Given two plots of the same polynomial model, one smooth and one wiggly, which lambda is larger, which has high bias, and how would you choose lambda? Next video: classification with logistic regression."),
]

QUESTIONS = [{'q': 'Squared loss of one example: l = (1/2)(y - w.x)^2. What is its gradient with respect to w?',
  'options': ['(w.x - y) x', '2 (w.x - y)', '(y - w.x)^2 x', '(w.x - y) / x'],
  'answer': 0,
  'explain': 'Chain rule: the derivative of (1/2) u^2 is u times du/dw, with u = w.x - y and du/dw = x. The 2 cancels the 1/2. The '
             'gradient points in the direction of x scaled by the error.',
  'exam': True},
 {'q': 'Data (1,2), (2,3), (3,5), model w0 + w1 x, w = (0,0), learning rate 0.1. What is the first gradient component (for the bias w0)?',
  'options': ['-10/3 = -3.33', '-23/3 = -7.67', '10/3', '0'],
  'answer': 0,
  'explain': 'g0 = (1/3)(1*(0-2) + 1*(0-3) + 1*(0-5)) = -10/3. The other component is -23/3. The step moves w to (0.33, 0.77).'},
 {'q': 'For the data (1,2), (2,3), (3,5), X^T X = [[3,6],[6,14]] and X^T y = (10,23). What is w*?',
  'options': ['(1/3, 3/2)', '(3/2, 1/3)', '(2, 3)', '(10/3, 23/14)'],
  'answer': 0,
  'explain': 'The inverse is (1/6)[[14,-6],[-6,3]]. Multiply: (140-138, -60+69)/6 = (2/6, 9/6) = (1/3, 3/2). The risk there is 0.028.'},
 {'q': 'Fitting y = w0 + w1 x + w2 x^2 + w3 x^3 by the normal equations is:',
  'options': ['Still linear regression: linear in the weights, with features 1, x, x^2, x^3',
              'Not possible, it is not linear',
              'A neural network',
              'Only possible with gradient descent'],
  'answer': 0,
  'explain': 'Linear refers to the parameters w. The design matrix has rows (1, x_i, x_i^2, x_i^3). The same formula w* = (X^T X)^(-1) X^T '
             'y gives the coefficients.',
  'exam': True},
 {'q': 'When does the closed form w* = (X^T X)^(-1) X^T y fail?',
  'options': ['When X^T X is not invertible, e.g. two features are identical',
              'When the loss is squared',
              'When n is large',
              'When there is a bias'],
  'answer': 0,
  'explain': 'Duplicated or redundant features make X^T X singular. Ridge regression (part b) adds lambda I to make it invertible. For '
             'very large d, inverting is also too expensive.'},
 {'q': 'In L = (1/N) sum loss + (lambda/2)||w||^2, what happens as lambda grows very large?',
  'options': ['w is forced toward 0: the model ignores the data (high bias)',
              'The model fits the training data perfectly',
              'The loss becomes non-convex',
              'Nothing, lambda only changes the learning rate'],
  'answer': 0,
  'explain': 'The penalty dominates, so the minimizer has w near 0 and the model predicts almost a constant. That is underfitting: high '
             'bias, low variance.',
  'exam': True},
 {'q': 'A useful feature has data gradient (w - 3). With alpha = 0.1 and lambda = 1, where does the weight settle?',
  'options': ['3/(1+lambda) = 1.5', '3', '0', '1'],
  'answer': 0,
  'explain': 'Fixed point of w <- w - 0.1[(w-3) + w]: (w - 3) + w = 0, so w = 1.5. L2 shrinks but does not zero.'},
 {'q': 'Which is the ridge closed form for the objective ||Xw - y||^2 + lambda ||w||^2?',
  'options': ['(X^T X + lambda I)^(-1) X^T y',
              '(X^T X + lambda)^(-1) X^T y',
              '(X^T X)^(-1) X^T y + lambda',
              '(X^T X - lambda I)^(-1) X^T y'],
  'answer': 0,
  'explain': '(Like 2026 Moed B, Q11a.) Gradient 2X^T(Xw - y) + 2 lambda w = 0 gives (X^T X + lambda I) w = X^T y. The identity I is '
             'needed because lambda is a number and X^T X is a matrix.',
  'exam': True},
 {'q': 'For a huge number of features d (millions), why is SGD preferred to the ridge closed form?',
  'options': ['The closed form inverts a d x d matrix: O(d^3) time, O(d^2) memory; SGD costs O(d) per step',
              'SGD gives a more exact answer',
              'The closed form needs a learning rate',
              'SGD has no hyperparameters'],
  'answer': 0,
  'explain': '(Like 2026 Moed B, Q11b.) 10^6 features means a 10^12-entry matrix, terabytes of memory. SGD only keeps vectors of '
             'length d.',
  'exam': True},
 {'q': 'Two plots of the same polynomial model: A is a smooth, nearly flat curve missing most points; B is wavy and hugs the points. Which '
       'statement is right?',
  'options': ['A has larger lambda and high bias; B has smaller lambda and high variance',
              'A has smaller lambda and high variance; B has larger lambda and high bias',
              'Both have the same lambda',
              'A is overfitting'],
  'answer': 0,
  'explain': '(Like 2026 Moed A, Q3a and b: lambda = 10 for A, 0.0005 for B.) Large lambda forces small weights, a simple smooth '
             'model that underfits.',
  'exam': True},
 {'q': 'Which dataset is used to choose lambda?',
  'options': ['The validation set', 'The training set', 'The test set', 'Any, they are equivalent'],
  'answer': 0,
  'explain': '(Like 2026 Moed A, Q3c.) Train each candidate on the train set, compare on validation, pick the best, and measure once '
             'on the test set. Training error always prefers the smallest lambda; test would no longer be honest.',
  'exam': True},
 {'q': 'Derive the normal equations for the loss L(w) = (1/n) ||y - Xw||^2, and state the closed form. What must be true for the closed '
       'form to exist?',
  'open': True,
  'explain': '(Prepares 2026 Moed B, Q11a.) L = (1/n)(y-Xw)^T(y-Xw). Gradient: -(2/n) X^T (y - Xw). Set to 0: X^T X w = X^T y. If '
             'X^T X is invertible, w* = (X^T X)^(-1) X^T y. The loss is convex (Hessian (2/n) X^T X is positive semidefinite), so this is '
             'the global minimum. It needs X^T X invertible: the columns of X must be linearly independent (no redundant features, n at '
             'least d+1).',
  'exam': True},
 {'q': 'Derive the ridge closed form w* = (X^T X + lambda I)^(-1) X^T y from L(w) = ||Xw - y||^2 + lambda ||w||^2. Then write the SGD '
       'update for one example (x_i, y_i), showing the gradient.',
  'open': True,
  'explain': '(Like 2026 Moed B, Q11a and c.) L = w^T X^T X w - 2 y^T X w + y^T y + lambda w^T w. Gradient 2 X^T X w - 2 X^T y + 2 '
             'lambda w = 0, so (X^T X + lambda I) w = X^T y and w* = (X^T X + lambda I)^(-1) X^T y. For one example L_i = (x_i^T w - '
             'y_i)^2 + lambda w^T w, gradient 2 (x_i^T w - y_i) x_i + 2 lambda w, update w <- w - eta [2 (x_i^T w - y_i) x_i + 2 lambda '
             'w].',
  'exam': True},
 {'q': 'A researcher fitted a high-degree polynomial with two values of lambda (0.0005 and 10) and forgot which is which. Which lambda '
       'goes with the smooth flat curve, which model has high bias, and how should he choose the best lambda from a candidate set?',
  'open': True,
  'explain': '(Like 2026 Moed A, Q3.) Smooth flat curve: lambda = 10 (strong penalty, small weights, high bias, underfit). Wavy '
             'curve: lambda = 0.0005 (high variance, overfit). Procedure: split into disjoint train, validation and test; train one model '
             'per candidate lambda on the train set; evaluate each on the validation set; choose the lowest validation error; retrain '
             '(train or train + validation) and measure once on the test set. K-fold cross validation is acceptable.',
  'exam': True}]

EXAM_FOCUS = ['Derive the normal equations (and later ridge) from the loss: gradient, set to zero, collect w, invert. The lecturer asked exactly this for '
 'ridge in Moed B Q11a (6 points).',
 "Write the gradient of the squared loss for ONE example: (w.x - y) x. The lecturer's Moed B Q11c needs it for the SGD update.",
 'Know that polynomial regression is still linear regression (linear in w), and that a very high degree overfits.',
 'Why SGD beats the closed form for huge d (O(d^3) time and O(d^2) memory against O(d) per step) and the single-example update with its '
 'gradient. 2026 Moed B Q11b and c, 6 points.',
 'Reading plots: large lambda = smooth = high bias, small lambda = wiggly = high variance; and the train / validation / test procedure to '
 'choose lambda. 2026 Moed A Q3, 7 points.',
 'Weight decay: w <- (1 - alpha lambda) w - alpha g, and the facts that L2 shrinks but never zeroes, and that ridge is not scale invariant '
 '(older exams).']

EXAM_PRACTICE = ['2026 Moed B, Question 11, parts a, b, c (exams/IML_2026_Moed_B.pdf, page 13); official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed A, Question 3, parts a, b, c (exams/IML_2026_Moed_A.pdf, pages 4-5); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf (page 2)',
 'Secondary (older exams, no official solutions; our answers are in notes/exams_older.md): 2019 Moed B Q7 (exams/67577_2019_2_2_1.pdf) '
 'ridge with an orthogonal 4 by 4 design, c = 1/3; 2019 Moed A Q6 (exams/67577_2019_2_1_1.pdf) which ridge statement is false (answer c); '
 '2018 Moed B Q10 (exams/67577_2018_2_2_1.pdf) ridge vs Lasso paths (answer a).',
 'Secondary: 2022 Moed B Q4, Q5 and Q7 (exams/67577_2022_2_2_1.pdf): bias-variance bulls-eye, effects of regularization on bias and '
 'variance, and rescaling a feature under ridge.',
 'Secondary: 2018 Moed A, Question 8 (exams/67577_2018_2_1_1.pdf, page 3): linear regression with an orthogonal X, which statement is '
 'FALSE (answer B: X^T X = I, so its singular values are all 1; the solution w = X^T y is unique and the training error is 0).']

RECITATION_PRACTICE = ['Recitation 5, slide 20 (the normal equations; the slide has no numbers, so this is our own exercise): fit the line through (1,1), (2,2), '
 '(3,2) (answer: w = (2/3, 1/2), residuals -1/6, 1/3, -1/6, and they add up to 0).',
 'Lecture 4, slide 40 (same as Lecture 5, slide 5): continue gradient descent for one more step from w = (0.48, 1.109) with alpha = 0.1 '
 '(the gradient is (-0.636, -1.532), so w becomes about (0.54, 1.26)).',
 'Recitation 5, slide 21: expand x to (1, x, x^2, x^3) and check that the cubic x^3 - 3x^2 + x/2 + 2 has weights (2, 1/2, -3, 1).',
 'Recitation 5, slide 23: in the noisy plot, which coefficient is furthest from the truth, and why is the constant term hard?',
 'Exercise 3, Sec 3: closed-form least-squares solution with bias column; why squared loss is a weaker choice than logistic loss in 6.3 Q3',
 'Recitation 6, slide 7: take the data (1,2), (2,3), (3,5) with one feature and no bias and compute the ridge weight for lambda = 0, 1, 14 '
 'with w = 23/(14 + lambda): 1.643, 1.533, 0.821.',
 'Recitation 6, slide 8: for the degree-10 polynomial, say which curve (orange or green) has high variance and which lambda you would '
 'pick; explain with a validation set.',
 'Lecture 4, slide 47 (Lecture 5, slide 10 context): redo the duplicated-features example with lambda = 1 and check w = 2s/(2s + lambda) = '
 '0.903 with s = 14/3.',
 'Recitation 6, slide 7 (constants): check that the closed form on the slide needs 2 n lambda for its loss, and explain why the shape (X^T '
 'X + c I) stays the same.',
 'Exercise 3, Sec 3 Q1-Q2: ridge regression, effect of lambda in {0..10}, choosing lambda on validation, plotting the decision regions']

CHEATSHEET = ['Squared loss for one example: (1/2)(y - w.x)^2. Risk: (1/2N) sum (y_i - w.x_i)^2. MSE in the recitation has no 1/2 (same best w).',
 'Gradient of the risk: (1/N) sum (w.x_i - y_i) x_i. GD: w <- w - alpha * gradient.',
 'Worked GD: points (1,2), (2,3), (3,5), alpha = 0.1, start (0,0): risks 6.33, 1.28, 0.28, optimum w = (1/3, 3/2) with risk 0.028.',
 'Normal equations: gradient = -(2/n) X^T (y - Xw) = 0 gives X^T X w = X^T y, so w* = (X^T X)^(-1) X^T y.',
 'Convex: Hessian (2/n) X^T X is positive semidefinite. Fails if X^T X is singular (redundant features).',
 'Polynomial fitting: features psi(x) = (1, x, ..., x^k). Linear in w, not in x. Design matrix = Vandermonde.',
 'L2 regularization: L = (1/N) sum loss + (lambda/2) ||w||^2. lambda = 0 none; lambda huge gives w near 0 (high bias). Inductive bias: '
 'prefer small weights.',
 'Gradient of the penalty: lambda w. GD update (weight decay): w <- (1 - alpha lambda) w - alpha g. Example alpha 0.1, lambda 1: factor '
 '0.9, 0.9^10 = 0.35, 0.9^50 = 0.005.',
 'Ridge closed form (exam form L = ||Xw - y||^2 + lambda ||w||^2): w* = (X^T X + lambda I)^(-1) X^T y. Derivation: gradient 2 X^T(Xw - y) '
 '+ 2 lambda w = 0.',
 'Lecture form (1/2N, lambda/2): w* = (A + lambda I)^(-1) b with A = (1/N) sum x x^T, b = (1/N) sum y x; same as (X^T X + N lambda I)^(-1) '
 'X^T y. Constants differ between sources; shape is the same.',
 'X^T X + lambda I is invertible for lambda > 0 (eigenvalues >= lambda). Duplicated features: ridge gives w1 = w2 = 2s/(2s + lambda), s = '
 '14/3.',
 'Closed form costs O(d^3) time, O(d^2) memory; SGD costs O(d) per step. SGD for one example: w <- w - eta [2 (x_i.w - y_i) x_i + 2 lambda '
 'w].',
 'Large lambda: simple, smooth, high bias (underfit). Small lambda: wiggly, high variance (overfit). Regularization raises approximation '
 'error, lowers estimation error.',
 'Choose lambda: train one model per candidate on TRAIN, compare on VALIDATION, pick best, report ONCE on TEST (or K-fold). Ridge is not '
 'scale invariant.']

FLASHCARDS = [{'front': 'What is regression?',
  'back': 'Predicting a continuous number (house price, life expectancy). Linear regression: f(x) = w0 + w1 x1 + ... + wd xd = w.x with '
          'the bias trick.',
  'exam': False},
 {'front': 'Squared loss for one example and its gradient?',
  'back': 'l = (1/2)(y - w.x)^2, gradient (w.x - y) x. The 1/2 cancels the 2 from the derivative.',
  'exam': True},
 {'front': 'Gradient of the empirical risk for linear regression?',
  'back': '(1/N) sum_i (w.x_i - y_i) x_i. Each example pulls the weights along its own x, scaled by its error.',
  'exam': False},
 {'front': 'Worked example risks: points (1,2), (2,3), (3,5), alpha 0.1?',
  'back': 'Start w = (0,0): risk 6.33. After step 1: w = (0.33, 0.77), risk 1.28. Step 2: (0.48, 1.11), risk 0.28. Optimum (1/3, 3/2), '
          'risk 0.028.',
  'exam': False},
 {'front': 'Derive the normal equations.',
  'back': 'L = (1/n)(y-Xw)^T(y-Xw). Gradient -(2/n) X^T(y-Xw) = 0, so X^T X w = X^T y.',
  'exam': True},
 {'front': 'Closed form for linear regression?',
  'back': 'w* = (X^T X)^(-1) X^T y, if X^T X is invertible. Check with (1,2), (2,3), (3,5): w* = (1/3, 3/2).',
  'exam': True},
 {'front': 'Why is the zero-gradient point the global minimum?',
  'back': 'The Hessian (2/n) X^T X is positive semidefinite because v^T X^T X v = ||Xv||^2 >= 0: the loss is convex.',
  'exam': False},
 {'front': 'When does the closed form fail?',
  'back': 'When X^T X is singular: redundant or duplicated features (or fewer examples than parameters). Ridge fixes it. Also too costly '
          'for huge d.',
  'exam': False},
 {'front': 'Why is polynomial fitting linear regression?',
  'back': 'Features (1, x, x^2, ..., x^k) are computed first; the model is linear in the weights w. Same normal equations, design matrix = '
          'Vandermonde.',
  'exam': True},
 {'front': 'Define L2 regularization.',
  'back': 'Add (lambda/2)||w||^2 to the loss: L = (1/N) sum loss + (lambda/2)||w||^2. It measures complexity by the size of the weights '
          'and prefers small ones.',
  'exam': False},
 {'front': 'What does lambda do?',
  'back': 'Strength of the penalty. lambda = 0: none. lambda very large: w near 0, the model ignores the data (high bias). Too small: '
          'overfitting (high variance).',
  'exam': True},
 {'front': 'Weight decay numbers (alpha 0.1, lambda 1)?',
  'back': 'Factor 0.9 per step. Needless weight 1: 0.35 after 10 steps, 0.005 after 50. Useful feature pulled to 3 settles at 3/(1+lambda) '
          '= 1.5.',
  'exam': False},
 {'front': 'Derive the ridge closed form (exam form).',
  'back': 'L = ||Xw-y||^2 + lambda||w||^2. Gradient 2X^T(Xw-y) + 2 lambda w = 0, so (X^T X + lambda I) w = X^T y, w* = (X^T X + lambda '
          'I)^(-1) X^T y. Do not forget I.',
  'exam': True},
 {'front': 'Why is X^T X + lambda I always invertible?',
  'back': 'X^T X is positive semidefinite (eigenvalues >= 0). Adding lambda I adds lambda to every eigenvalue, so all are >= lambda > 0.',
  'exam': True},
 {'front': 'Closed-form cost and the alternative?',
  'back': 'Inverting the d x d matrix: O(d^3) time, O(d^2) memory, infeasible for millions of features. SGD: O(d) per step on one example '
          'or mini-batch.',
  'exam': True},
 {'front': 'SGD update for ridge, one example?',
  'back': 'L_i = (x_i^T w - y_i)^2 + lambda w^T w. Gradient 2(x_i^T w - y_i) x_i + 2 lambda w. Update w <- w - eta [that gradient].',
  'exam': True},
 {'front': 'Large lambda vs small lambda in plots?',
  'back': 'Large lambda: smooth, flat, high bias (underfit). Small lambda: wiggly through the points, high variance (overfit). 2026 Moed '
          'A Q3: lambda 10 is smooth, 0.0005 is wiggly.',
  'exam': True},
 {'front': 'How do you choose lambda?',
  'back': 'Split train / validation / test. Train each candidate on train, evaluate on validation, pick the lowest error, retrain, and '
          'measure once on test (K-fold CV is an alternative).',
  'exam': True},
 {'front': 'Does L2 give exact zeros?',
  'back': 'No: it shrinks smoothly. L1 (Lasso) can set weights exactly to 0. Older exams ask to tell the two coefficient paths apart.',
  'exam': False},
 {'front': 'Are the constants in ridge formulas consistent across sources?',
  'back': 'No: lecture (1/2N, lambda/2), exam (plain sum, lambda), recitation (1/2n, lambda). lambda_exam = N lambda_lecture. The shape '
          '(X^T X + lambda I) is the same.',
  'exam': False},
 {'front': 'Effect of regularization on bias and variance?',
  'back': 'Bias up (approximation error up), variance down (estimation error down).',
  'exam': True}]
