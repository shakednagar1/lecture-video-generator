from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

L5 = "Lecturs/iml_2026_27_week05_student.pdf"
L6 = "Lecturs/iml_2026_27_week06_student.pdf"
R6 = "Recitations/Recitation 6.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
VIDEO = {
    "id": "v12-svm-margin-hinge",
    "number": 12,
    "lecture": "5-6",
    "lecture_title": "Support vector machines",
    "title": "Support vector machines: the margin, hard SVM, soft SVM and the hinge loss",
    "subtitle": "The widest safety band, the margin 2 over the norm of w, hard SVM and support vectors, soft SVM, the hinge loss and its gradient, and the lecturer's exam question on hard SVM versus logistic regression",
    "source": "Week 5, slides 24-29; Week 6, slide 4 (repeat); Recitation 6, slides 22-32",
    "recitation": "Recitation 6, slides 22-32",
}

C1, C0 = CYAN, PINK          # +1 = cyan filled, -1 = pink ring in every SVM diagram
PANEL = PANEL2
SHADE = PALE_TE
S = Scene

# ======================================================================
# generic helpers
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

def card(d, rect, title, body, col=CYAN, fill=CARD, tsize=36, bsize=32):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=18, fill=fill, outline=col, width=3)
    d.text((x0 + 24, y0 + 14), title, font=font(tsize, True), fill=col)
    text_block(d, (x0 + 24, y0 + 14 + int(tsize * 1.45)), body, bsize, INK, maxw=(x1 - x0) - 48, spacing=1.25)

def table(d, x, y, colw, rows, size=30, rowh=60, head=True, hl=None, colors=None):
    """rows: list of lists of strings; first row is a header if head. hl: set of row indexes to highlight."""
    for r, row in enumerate(rows):
        cx = x
        for c, cell in enumerate(row):
            ishead = head and r == 0
            fill = PALE_PU if ishead else (PALE_GR if hl and r in hl else CARD)
            outl = PURPLE if ishead else (GREEN if hl and r in hl else EDGE)
            d.rectangle([cx, y + r * rowh, cx + colw[c], y + (r + 1) * rowh], fill=fill, outline=outl, width=2)
            col = PURPLE if ishead else (colors[c] if colors else INK)
            center_text(d, cx + colw[c] / 2, y + r * rowh + rowh / 2, cell, size, col, ishead, maxw=colw[c] - 12)
            cx += colw[c]

def pt(d, c, y, r=15, fs=24):
    x, yy = c
    if y > 0:
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=C1, outline=C1)
        center_text(d, x, yy - 1, "+", fs, BG, True)
    else:
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=BG, outline=C0, width=4)
        center_text(d, x, yy - 2, "-", fs, C0, True)

def ring(d, c, r=25, col=GREEN, width=4):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=col, width=width)

# ---------- 2-D plot with a mapping from maths coordinates to pixels ----------
class Pl:
    def __init__(s, rect=(100, 190, 1060, 950), sc=152, ox=0.0, oy=0.0):
        s.r, s.sc, s.ox, s.oy = rect, sc, ox, oy
        s.W = (rect[2] - rect[0]) / sc
        s.H = (rect[3] - rect[1]) / sc
    def mp(s, p):
        return (s.r[0] + (p[0] - s.ox) * s.sc, s.r[3] - (p[1] - s.oy) * s.sc)
    def poly(s):
        return [(s.ox, s.oy), (s.ox + s.W, s.oy), (s.ox + s.W, s.oy + s.H), (s.ox, s.oy + s.H)]
    def panel(s, d):
        d.rounded_rectangle(s.r, radius=16, fill=PANEL, outline=EDGE, width=2)

def score(w, b, p):
    return w[0] * p[0] + w[1] * p[1] + b

def clip_poly(poly, f):
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        fp, fq = f(P), f(Q)
        if fp >= 0: out.append(P)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def band(d, pl, w, b, lo=-1.0, hi=1.0, fill=SHADE):
    poly = clip_poly(pl.poly(), lambda p: score(w, b, p) - lo)
    if poly: poly = clip_poly(poly, lambda p: hi - score(w, b, p))
    if len(poly) >= 3: d.polygon([pl.mp(p) for p in poly], fill=fill)

def region(d, pl, w, b, positive, fill):
    poly = clip_poly(pl.poly(), (lambda p: score(w, b, p)) if positive else (lambda p: -score(w, b, p)))
    if len(poly) >= 3: d.polygon([pl.mp(p) for p in poly], fill=fill)

def line_pts(pl, w, b, c=0.0):
    poly = pl.poly()
    pts = []
    for i in range(4):
        P, Q = poly[i], poly[(i + 1) % 4]
        fp, fq = score(w, b, P) - c, score(w, b, Q) - c
        if fp * fq < 0:
            t = fp / (fp - fq)
            pts.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return pts

def hline(d, pl, w, b, c=0.0, color=ORANGE, width=4, dash=False):
    pts = line_pts(pl, w, b, c)
    if len(pts) >= 2:
        a, bb = pl.mp(pts[0]), pl.mp(pts[1])
        if dash: dashed(d, a, bb, color, width, 14, 9)
        else: d.line([a, bb], fill=color, width=width)
        return a, bb
    return None

def foot(w, b, p, c=0.0):
    n2 = w[0] ** 2 + w[1] ** 2
    t = (score(w, b, p) - c) / n2
    return (p[0] - t * w[0], p[1] - t * w[1])

def data_pts(d, pl, P, N, ptsize=15):
    for p in P: pt(d, pl.mp(p), 1, ptsize)
    for q in N: pt(d, pl.mp(q), -1, ptsize)

# ======================================================================
# data and numerical helpers (so every diagram is computed, not guessed)
# ======================================================================
P = [(0.7, 3.7), (1.3, 4.5), (2.0, 3.8), (2.6, 4.6), (1.0, 2.8), (3.2, 4.2), (1.8, 3.1)]
N = [(3.4, 1.9), (4.2, 1.1), (4.9, 2.3), (3.8, 0.5), (5.4, 1.4), (2.8, 1.0), (5.6, 0.6)]

def dirmargin(Pp, Nn, n):
    a = min(n[0] * p[0] + n[1] * p[1] for p in Pp)
    b = max(n[0] * q[0] + n[1] * q[1] for q in Nn)
    return (a - b) / 2, (a + b) / 2          # half width, centre offset along n

def svm_hard(Pp, Nn):
    """Exact hard-SVM in 2-D: the optimal normal is along a (positive, negative) pair or perpendicular to a same-class pair."""
    cands = []
    for p in Pp:
        for q in Nn:
            v = (p[0] - q[0], p[1] - q[1]); L = math.hypot(*v); cands.append((v[0] / L, v[1] / L))
    for Sset in (Pp, Nn):
        for a, b in itertools.combinations(Sset, 2):
            v = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*v)
            for sg in (1, -1): cands.append((-sg * v[1] / L, sg * v[0] / L))
    best = None
    for n in cands:
        h, c = dirmargin(Pp, Nn, n)
        if h > 1e-9 and (best is None or h > best[0]): best = (h, n, c)
    if best is None: return None
    h, n, c = best
    return (n[0] / h, n[1] / h), -c / h, h

def soft_fit(Pp, Nn, lam, it=30000):
    X = np.array(Pp + Nn); y = np.array([1] * len(Pp) + [-1] * len(Nn)); w = np.zeros(2); b = 0.0
    for t in range(it):
        lr = 0.05 / (1 + t / 3000)
        s = y * (X @ w + b); m = s < 1
        gw = lam * w - (y[m, None] * X[m]).sum(0) / len(y)
        gb = -(y[m]).sum() / len(y)
        w -= lr * gw; b -= lr * gb
    return (float(w[0]), float(w[1])), float(b)

def logreg(Pp, Nn, lam=0.02, it=40000, lr=0.3):
    X = np.array(Pp + Nn); y = np.array([1] * len(Pp) + [-1] * len(Nn)); w = np.zeros(2); b = 0.0
    for _ in range(it):
        s = y * (X @ w + b); g = -1 / (1 + np.exp(s))
        w -= lr * (lam * w + (g * y) @ X / len(y)); b -= lr * (g * y).mean()
    return (float(w[0]), float(w[1])), float(b)

W0, B0, H0 = svm_hard(P, N)                       # hard-SVM on the clean data
NW0 = math.hypot(*W0)
SVS = [(p, 1) for p in P if abs(score(W0, B0, p) - 1) < 1e-6] + [(q, -1) for q in N if abs(score(W0, B0, q) + 1) < 1e-6]
assert len(SVS) == 3

# stability: points added OUTSIDE the band do not change the solution
EXTRA_OUT = [(0.3, 4.8), (1.0, 4.9), (2.0, 4.9), (0.4, 3.9), (5.9, 0.3), (5.0, 0.3), (4.6, 0.4), (6.0, 1.6)]
for p in EXTRA_OUT[:4]: assert score(W0, B0, p) > 1.0
for p in EXTRA_OUT[4:]: assert score(W0, B0, p) < -1.0
W1, B1, H1 = svm_hard(P + EXTRA_OUT[:4], N + EXTRA_OUT[4:])
assert abs(W1[0] - W0[0]) < 1e-9 and abs(B1 - B0) < 1e-9
# ... but a new point near the line changes it
NEWP = (2.9, 2.5)
W2, B2, H2 = svm_hard(P + [NEWP], N)
assert H2 < H0 - 0.05

# three separating directions for the "which line" diagram
def rot(n, deg):
    a = math.radians(deg); return (n[0] * math.cos(a) - n[1] * math.sin(a), n[0] * math.sin(a) + n[1] * math.cos(a))
N0 = (W0[0] / NW0, W0[1] / NW0)
feas = [a for a in range(-90, 91) if dirmargin(P, N, rot(N0, a))[0] > 0.02]
A_LO, A_HI = min(feas), max(feas)
def three_lines():
    out = []
    for a in (0.8 * A_HI, 0, 0.8 * A_LO):
        n = rot(N0, a); h, c = dirmargin(P, N, n)
        out.append(((n[0], n[1]), -c, h))        # unit normal, offset, half width
    return out
THREE = three_lines()

# ======================================================================
# diagram painters
# ======================================================================
def p_where(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Last video (11)", "Logistic regression: score, sigmoid, probability, cross-entropy loss, softmax and SGD.", CYAN),
                 ("This video", "Support vector machines: the line with the widest empty band, the margin, hard SVM.", ORANGE),
                 ("Next: week six", "Metrics: precision, recall, ROC and AUC.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_two_lines(step):
    """Opening hook: two separating lines, which one to trust?"""
    def p(d, im):
        pl = Pl(); pl.panel(d)
        n1, c1, h1 = THREE[0]; n2, c2, h2 = THREE[1]
        data_pts(d, pl, P, N)
        hline(d, pl, n1, c1, 0, ORANGE, 5)
        hline(d, pl, n2, c2, 0, GREEN, 5)
        if step >= 1:
            center_text(d, 1440, 330, "Both lines make zero mistakes on the training patients.", 36, INK, True, maxw=640)
        if step >= 2:
            center_text(d, 1440, 560, "Which one would you trust with a NEW patient?", 40, NAVY, True, maxw=640)
    return p

def p_plane(step):
    def p(d, im):
        pl = Pl((100, 190, 1060, 950), sc=250)
        pl.panel(d)
        w, b = (3, 4), -5
        if step >= 1:
            region(d, pl, w, b, True, PALE_TE); region(d, pl, w, b, False, PALE_RE)
        hline(d, pl, w, b, 0, ORANGE, 5)
        o = pl.mp((0, 0)); d.ellipse([o[0] - 7, o[1] - 7, o[0] + 7, o[1] + 7], fill=GREY)
        d.text((o[0] + 12, o[1] - 34), "origin", font=font(24), fill=GREY)
        if step >= 1:
            center_text(d, pl.mp((1.1, 2.55))[0], pl.mp((1.1, 2.55))[1], "score above 0\nclass +1 side", 28, TEAL, True)
            center_text(d, pl.mp((2.6, 0.45))[0], pl.mp((2.6, 0.45))[1], "score below 0\nclass -1 side", 28, PINK, True)
        if step >= 2:
            a = pl.mp((0.6, 0.8)); bb = pl.mp((0.6 + 0.6 * 1.0, 0.8 + 0.8 * 1.0))
            arrow(d, a, bb, CYAN, 6, 22)
            d.text((bb[0] + 12, bb[1] - 16), "w = (3, 4)", font=font(32, True), fill=CYAN)
        if step >= 3:
            x = (2, 1); f = foot(w, b, x)
            a, c = pl.mp(x), pl.mp(f)
            dashed(d, a, c, RED, 4)
            pt(d, a, 1, 14)
            d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], outline=RED, width=3)
            d.text((a[0] + 20, a[1] - 10), "x = (2, 1)", font=font(30, True), fill=INK)
            d.text((c[0] + 16, c[1] + 4), "nearest point on the line", font=font(26), fill=RED)
        x0 = 1110
        lines = [("The hyperplane (here a line) is all the points with score zero:", INK, 32)]
        text_block(d, (x0, 230), "The hyperplane (a line in 2-D) is the set of points where the score  w . x + b  is exactly zero.", 33, INK, maxw=720)
        if step >= 1: text_block(d, (x0, 450), "Positive score: one side. Negative score: the other. The sign of the score is the prediction.", 33, GREY, maxw=720)
        if step >= 2: text_block(d, (x0, 650), "The vector w is perpendicular to the line and points toward the positive side.", 33, CYAN, maxw=720)
        if step >= 3: text_block(d, (x0, 820), "Distance from x to the line = score divided by the length of w.", 33, RED, maxw=720)
    return p

def p_idea_road(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        data_pts(d, pl, P, N)
        if step >= 1:
            band(d, pl, W0, B0, -1, 1, PALE_GR)
            data_pts(d, pl, P, N)
            hline(d, pl, W0, B0, 0, ORANGE, 5)
            hline(d, pl, W0, B0, 1, GREEN, 3, True); hline(d, pl, W0, B0, -1, GREEN, 3, True)
        x0 = 1110
        if step == 0:
            text_block(d, (x0, 250), "Two villages. Cyan houses on the upper left, pink houses on the lower right.", 36, INK, maxw=720)
        if step >= 1:
            text_block(d, (x0, 250), "Build the road in the middle, as wide as it can be without touching a single house.", 36, INK, maxw=720)
            text_block(d, (x0, 480), "The centre line of the road is the decision boundary. The widest road is the safest: nobody's house is close to it.", 34, GREY, maxw=720)
    return p

def p_three(step):
    """Recitation 6 slides 24 and 29: three lines with equal training error, then the widest band wins."""
    def p(d, im):
        rects = [(100, 250, 680, 720), (700, 250, 1280, 720), (1300, 250, 1880, 720)]
        names = ["f1", "f2", "f3"]
        best = max(range(3), key=lambda i: THREE[i][2])
        for i, (r, (n, c, h)) in enumerate(zip(rects, THREE)):
            pl = Pl(r, sc=580 / 6.3)
            pl.panel(d)
            if step >= 1: band(d, pl, n, c, -h, h, PALE_GR if (step >= 2 and i == best) else SHADE)
            if step >= 1:
                hline(d, pl, n, c, 0, ORANGE, 4)
                hline(d, pl, n, c, h, GREEN if step >= 2 and i == best else DIM, 2, True); hline(d, pl, n, c, -h, GREEN if step >= 2 and i == best else DIM, 2, True)
            else:
                hline(d, pl, n, c, 0, ORANGE, 4)
            data_pts(d, pl, P, N, 11)
            d.text((r[0] + 14, r[1] + 8), names[i], font=font(36, True), fill=ORANGE)
            if step >= 1:
                center_text(d, (r[0] + r[2]) / 2, r[3] + 40, f"empty band width = {2 * h:.2f}", 32, GREEN if (step >= 2 and i == best) else GREY, step >= 2 and i == best)
        if step == 0:
            caption_box(d, "All three have 0 training errors, so ERM sees no difference between them. Are they really equal?", 800, 940, 36)
        if step == 1:
            caption_box(d, "For each direction, slide the line to the middle of the gap and measure the widest empty band.", 800, 940, 36)
        if step >= 2:
            caption_box(d, f"Hard SVM chooses f2: the widest band, {2 * THREE[best][2]:.2f} wide. The others are about {2 * min(h for _, _, h in THREE):.2f} to {2 * sorted(h for _, _, h in THREE)[1]:.2f}.", 800, 940, 36)
    return p

def p_margin_def(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        data_pts(d, pl, P, N)
        hline(d, pl, W0, B0, 0, ORANGE, 5)
        # distances from every point, thin lines
        if step >= 1:
            for p_, y in [(p, 1) for p in P] + [(q, -1) for q in N]:
                f = foot(W0, B0, p_)
                dashed(d, pl.mp(p_), pl.mp(f), DIM, 2, 8, 6)
        if step >= 2:
            for p_, y in SVS:
                f = foot(W0, B0, p_)
                d.line([pl.mp(p_), pl.mp(f)], fill=GREEN, width=5)
                ring(d, pl.mp(p_), 26, GREEN)
        x0 = 1110
        text_block(d, (x0, 230), "Distance of a point x to the hyperplane:", 34, GREY, maxw=720)
        formula(im, (x0 + 10, 290), [(r"d(x)=\frac{|w\cdot x+b|}{\|w\|}", INK)], 64, maxw=700)
        if step >= 1:
            text_block(d, (x0, 450), "Each dashed segment is the distance of one point to the line.", 34, INK, maxw=720)
        if step >= 2:
            text_block(d, (x0, 580), "The margin of the hyperplane on the data = the SMALLEST of these distances.", 34, GREEN, True, maxw=720)
            formula(im, (x0 + 10, 760), [(r"M=\min_{i}\ d(x_i)", GREEN)], 66, maxw=700)
            text_block(d, (x0, 870), "The points that achieve it (circled) are the support vectors.", 32, GREEN, maxw=720)
    return p

def p_robust(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        n1, c1, h1 = THREE[0]
        data_pts(d, pl, P, N)
        # find a new positive point between the lines: positive for the SVM line, negative for f1
        T = None
        best = -1
        for gx in np.arange(0.5, 6.0, 0.1):
            for gy in np.arange(0.4, 4.8, 0.1):
                q = (float(gx), float(gy))
                sv = score(W0, B0, q); sf = n1[0] * q[0] + n1[1] * q[1] + c1
                dm = min(math.dist(q, z) for z in P + N)
                if sv > 0.15 and sf < -0.15 and 0.5 < dm < 0.9:
                    if min(sv, -sf) > best: best, T = min(sv, -sf), q
        if T is None:
            T = (2.9, 2.5)
        if step >= 1:
            hline(d, pl, n1, c1, 0, RED, 5)
            d.text((pl.r[2] - 24 - d.textlength("narrow-margin line", font=font(30, True)), pl.r[1] + 14), "narrow-margin line", font=font(30, True), fill=RED)
        if step >= 2:
            hline(d, pl, W0, B0, 0, GREEN, 5)
            d.text((pl.r[2] - 24 - d.textlength("widest-margin line", font=font(30, True)), pl.r[1] + 52), "widest-margin line", font=font(30, True), fill=GREEN)
        if step >= 3:
            c = pl.mp(T)
            d.ellipse([c[0] - 17, c[1] - 17, c[0] + 17, c[1] + 17], outline=C1, width=4)
            center_text(d, c[0], c[1] - 1, "?", 26, C1, True)
            d.text((c[0] - 250, c[1] + 28), "new patient (really class +1)", font=font(28), fill=INK)
        x0 = 1110
        if step >= 1: text_block(d, (x0, 250), "A line that hugs the training points is very close to some of them.", 34, INK, maxw=720)
        if step >= 3:
            text_block(d, (x0, 480), "The new patient is a little different from the training patients, like every new patient.", 34, GREY, maxw=720)
            text_block(d, (x0, 700), "Narrow line: calls the new patient class -1, wrong. Widest line: class +1, right.", 36, GREEN, True, maxw=720)
    return p

def p_contrast(step):
    def p(d, im):
        box(d, (100, 220, 940, 800), "", fill=CARD, outline=CYAN, width=4)
        d.text((140, 245), "Logistic regression", font=font(44, True), fill=CYAN)
        text_block(d, (140, 330), "Every example pulls on the line, even an example that is already far on the right side: it just wants a probability closer to 1.\n\nIt may prefer five very far points and one very near point.", 36, INK, maxw=760)
        if step >= 1:
            box(d, (980, 220, 1820, 800), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1020, 245), "SVM", font=font(44, True), fill=ORANGE)
            text_block(d, (1020, 330), "Cares only about the CLOSEST examples. Far examples are not penalised at all.\n\nIt wants the closest one to be as far as possible: a large margin.", 36, INK, maxw=760)
        if step >= 2:
            caption_box(d, "So the two methods do not necessarily choose the same line.", 850, 970, 40)
    return p

def p_bands(step):
    """The two parallel hyperplanes P1 and P2 and the middle line, with equations."""
    def p(d, im):
        pl = Pl(); pl.panel(d)
        band(d, pl, W0, B0, -1, 1, SHADE)
        data_pts(d, pl, P, N)
        a = hline(d, pl, W0, B0, 0, ORANGE, 5)
        b1 = hline(d, pl, W0, B0, 1, CYAN, 4, True); b2 = hline(d, pl, W0, B0, -1, PINK, 4, True)
        if step >= 1:
            for p_, y in SVS: ring(d, pl.mp(p_), 26, GREEN)
        if step >= 3:
            n = (W0[0] / NW0, W0[1] / NW0)
            p0 = (1.6, 4.9);
            c = pl.mp((3.6, 3.0)); e = pl.mp((3.6 + n[0] * 0.9, 3.0 + n[1] * 0.9))
            arrow(d, c, e, CYAN, 6, 20); d.text((e[0] + 10, e[1] - 30), "w", font=font(40, True), fill=CYAN)
        x0 = 1110
        if step >= 0: text_block(d, (x0, 230), "P1, the upper dashed line: w.x + b = +1. Nothing from class +1 may be below it.", 33, CYAN, maxw=720)
        if step >= 0: text_block(d, (x0, 370), "P2, the lower dashed line: w.x + b = -1. Nothing from class -1 may be above it.", 33, PINK, maxw=720)
        if step >= 1: text_block(d, (x0, 520), "No point at all is inside the band. The closest points sit exactly ON a dashed line: the circled support vectors.", 33, INK, maxw=720)
        if step >= 2: text_block(d, (x0, 650), "The orange middle line, w.x + b = 0, is the decision boundary.", 33, ORANGE, maxw=720)
        if step >= 3: text_block(d, (x0, 800), "The vector w is perpendicular to all three lines and points toward the +1 class.", 33, GREY, maxw=720)
    return p

def p_scale(step):
    def p(d, im):
        text_block(d, (100, 190), "The same plane can be written with many different (w, b):", 38, INK, True)
        rows = [["(w, b)", "score of x = 39", "score at the plane", "||w||", "dashed lines at"],
                ["(1, -38)", "1", "x = 38", "1", "x = 37 and 39"],
                ["(2, -76)", "2", "x = 38", "2", "x = 37.5 and 38.5"],
                ["(0.5, -19)", "0.5", "x = 38", "0.5", "x = 36 and 40"]]
        table(d, 100, 290, [340, 330, 340, 240, 470], rows[:2 + min(step, 2)], 32, 70)
        if step >= 0:
            text_block(d, (100, 640), "Multiplying w and b by the same positive number never moves the plane (score zero stays zero), but it moves the lines where the score is plus or minus one.", 36, GREY, maxw=1700)
        if step >= 2:
            box(d, (100, 800, W - 100, 950), "So the number 1 in the band equations is just a choice of scale. We scale (w, b) until the closest points have score exactly plus or minus 1.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_halfband(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        band(d, pl, W0, B0, -1, 1, SHADE)
        data_pts(d, pl, P, N)
        hline(d, pl, W0, B0, 0, ORANGE, 5)
        hline(d, pl, W0, B0, 1, CYAN, 3, True); hline(d, pl, W0, B0, -1, PINK, 3, True)
        n = (W0[0] / NW0, W0[1] / NW0)
        h = 1 / NW0
        cpt = (3.0, 3.2)
        f0 = foot(W0, B0, cpt)                   # on the middle line
        up = (f0[0] + n[0] * h, f0[1] + n[1] * h); dn = (f0[0] - n[0] * h, f0[1] - n[1] * h)
        if step >= 1:
            arrow(d, pl.mp(f0), pl.mp(up), CYAN, 6, 18)
            mx = pl.mp(((f0[0] + up[0]) / 2, (f0[1] + up[1]) / 2))
            d.text((mx[0] + 12, mx[1] - 42), "1/||w||", font=font(30, True), fill=CYAN)
            arrow(d, pl.mp(f0), pl.mp(dn), PINK, 6, 18)
            mx = pl.mp(((f0[0] + dn[0]) / 2, (f0[1] + dn[1]) / 2))
            d.text((mx[0] - 135, mx[1] - 8), "1/||w||", font=font(30, True), fill=PINK)
        if step >= 2:
            a = (up[0] + (-n[1]) * 1.3, up[1] + (n[0]) * 1.3)
            a2 = (dn[0] + (-n[1]) * 1.3, dn[1] + n[0] * 1.3)
            arrow(d, pl.mp(a2), pl.mp(a), GREEN, 6, 18, both=True)
            mx = pl.mp(((a[0] + a2[0]) / 2, (a[1] + a2[1]) / 2))
            d.text((mx[0] + 16, mx[1] - 14), "2/||w||", font=font(34, True), fill=GREEN)
        x0 = 1110
        text_block(d, (x0, 230), "Two words, one picture.", 38, NAVY, True, maxw=720)
        if step >= 1: text_block(d, (x0, 310), "Half band = 1/||w||: from the middle line to the closest points. Recitation 6 calls THIS the margin.", 33, CYAN, maxw=720)
        if step >= 2: text_block(d, (x0, 560), "Full band = 2/||w||: the whole empty street. Lecture 5 calls this the margin.", 33, GREEN, maxw=720)
        if step >= 3: text_block(d, (x0, 780), "No conflict: full = 2 x half. On an exam, say which one you mean.", 34, ORANGE, True, maxw=720)
    return p

def p_signb(step):
    def p(d, im):
        pl = Pl((100, 190, 1060, 950), sc=250)
        pl.panel(d)
        w, b = (3, 4), -5
        hline(d, pl, w, b, 0, ORANGE, 5)
        o = pl.mp((0, 0)); d.ellipse([o[0] - 8, o[1] - 8, o[0] + 8, o[1] + 8], fill=INK)
        d.text((o[0] + 14, o[1] - 36), "origin", font=font(26), fill=INK)
        n = (0.6, 0.8)
        a = pl.mp((0.6, 0.8))
        arrow(d, o, a, GREEN, 6, 20)
        d.text(((o[0] + a[0]) / 2 + 22, (o[1] + a[1]) / 2 - 14), "distance 1", font=font(30, True), fill=GREEN)
        arrow(d, a, pl.mp((1.2, 1.6)), CYAN, 6, 20); d.text((pl.mp((1.2, 1.6))[0] + 10, pl.mp((1.2, 1.6))[1] - 20), "w", font=font(38, True), fill=CYAN)
        x0 = 1110
        text_block(d, (x0, 230), "Where does the line sit relative to the origin?", 36, NAVY, True, maxw=720)
        if step >= 1:
            text_block(d, (x0, 350), "With the score w . x + b (the lecture text and this video): score at the origin is b. Here b = -5, so the origin is on the negative side, and the line is -b/||w|| = 5/5 = 1 away along w.", 31, INK, maxw=720)
        if step >= 2:
            text_block(d, (x0, 640), "With the score w . x - b (the figure on the slide, and Wikipedia): the offset is +b/||w||. Same picture, b has the opposite sign.", 31, GREY, maxw=720)
            text_block(d, (x0, 830), "The slide text and figure disagree: just keep one convention.", 32, ORANGE, True, maxw=720)
    return p

def p_widesmall(step):
    def p(d, im):
        text_block(d, (100, 190), "A wide band means a SMALL w. A long w means a narrow band.", 40, INK, True)
        rows = [["w", "length ||w||", "full band 2/||w||", "half band 1/||w||"],
                ["(1.5, 2)", "2.5", "0.8", "0.4"],
                ["(3, 4)", "5", "0.4", "0.2"],
                ["(6, 8)", "10", "0.2", "0.1"]]
        table(d, 150, 300, [330, 390, 480, 480], rows[:1 + min(step + 1, 3)], 34, 74)
        if step >= 2:
            box(d, (150, 700, 1830, 830), "Smaller ||w||  =  wider band  =  larger margin. That is why \"maximise the margin\" becomes \"minimise ||w||\".", fill=PALE_OR, outline=ORANGE, size=38)
    return p

def p_scale1d(step):
    def p(d, im):
        x0, x1, y = 200, 1720, 520
        lo, hi = 33, 43
        tx = lambda t: x0 + (t - lo) / (hi - lo) * (x1 - x0)
        d.line([(x0, y), (x1, y)], fill=GREY, width=4)
        for t in range(33, 44):
            d.line([(tx(t), y - 8), (tx(t), y + 8)], fill=GREY, width=3); center_text(d, tx(t), y + 34, str(t), 24, GREY)
        for t, l in [(35, -1), (37, -1), (39, 1), (41, 1)]:
            pt(d, (tx(t), y), l, 22, 28)
        text_block(d, (100, 190), "Four patients: temperature 35 and 37 healthy (-1), 39 and 41 sick (+1).", 36, INK, True)
        dashed(d, (tx(38), y - 130), (tx(38), y + 14), ORANGE, 5)
        center_text(d, tx(38), y - 160, "decision point 38", 30, ORANGE, True)
        if step >= 1:
            dashed(d, (tx(37), y - 90), (tx(37), y + 14), PINK, 4); dashed(d, (tx(39), y - 90), (tx(39), y + 14), CYAN, 4)
            d.rectangle([tx(37), y - 70, tx(39), y - 50], fill=PALE_GR)
            center_text(d, tx(38), y - 62, "band, width 2", 22, GREEN, True)
        if step >= 2:
            for t in (37, 39): ring(d, (tx(t), y), 30, GREEN)
            center_text(d, tx(38), y + 130, "support vectors: 37 and 39", 34, GREEN, True)
    return p

def p_stable(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        Pp, Nn, w, b = P, N, W0, B0
        if step >= 1:
            Pp = P + EXTRA_OUT[:4]; Nn = N + EXTRA_OUT[4:]
        if step >= 3:
            Pp = P + [NEWP]; Nn = N; w, b = W2, B2
        band(d, pl, w, b, -1, 1, SHADE)
        data_pts(d, pl, Pp, Nn)
        hline(d, pl, w, b, 0, ORANGE, 5); hline(d, pl, w, b, 1, CYAN, 3, True); hline(d, pl, w, b, -1, PINK, 3, True)
        for q in Pp + Nn:
            if abs(abs(score(w, b, q)) - 1) < 1e-6: ring(d, pl.mp(q), 26, GREEN)
        if step >= 1 and step < 3:
            for q in EXTRA_OUT: ring(d, pl.mp(q), 22, DIM, 2)
        x0 = 1110
        if step == 0:
            text_block(d, (x0, 250), "The solution: line, band, and three support vectors.", 36, INK, maxw=720)
        if step in (1, 2):
            text_block(d, (x0, 250), f"We add {len(EXTRA_OUT)} new points (grey rings), all OUTSIDE the band.", 36, INK, maxw=720)
            text_block(d, (x0, 450), "Result: exactly the same line, the same band, the same three support vectors.", 36, GREEN, True, maxw=720)
        if step == 2:
            text_block(d, (x0, 690), f"w = ({W0[0]:.3f}, {W0[1]:.3f}),  b = {B0:.3f}  before and after.", 33, GREY, maxw=720)
        if step >= 3:
            c = pl.mp(NEWP)
            d.ellipse([c[0] - 24, c[1] - 24, c[0] + 24, c[1] + 24], outline=ORANGE, width=4)
            text_block(d, (x0, 250), "Now add ONE new +1 point near the line (orange ring).", 36, INK, maxw=720)
            text_block(d, (x0, 450), f"The solution moves, and the band shrinks from {2 * H0:.2f} to {2 * H2:.2f} wide. The new point became a support vector.", 36, ORANGE, True, maxw=720)
    return p

def p_infeasible(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        out = (4.3, 1.5)
        data_pts(d, pl, P + ([out] if step >= 1 else []), N)
        c = pl.mp(out)
        if step >= 1:
            ring(d, c, 26, RED)
        if step >= 2:
            for a in (0.3, 0.6, 0.9, 1.2, 1.5, 1.8):
                nn = (-math.sin(a), math.cos(a))
                hline(d, pl, nn, -(nn[0] * 3.3 + nn[1] * 2.4), 0, RED, 3, True)
        x0 = 1110
        text_block(d, (x0, 240), "Hard SVM needs a line with no mistakes and an empty band.", 36, INK, maxw=720)
        if step >= 1: text_block(d, (x0, 420), "One noisy sick patient, a +1 point (red ring), lands inside the -1 cloud, and no line can separate the two classes.", 36, RED, True, maxw=720)
        if step >= 2:
            text_block(d, (x0, 650), "No (w, b) satisfies every constraint: the problem has NO solution. One bad example ruins everything.", 36, INK, maxw=720)
    return p

# ======================================================================
# SCENES
# ======================================================================
SCENES = []
EXQ8 = "2026 Moed A, Q8a (6 pts, with 8b)"

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is lectures five and six, video twelve: support vector machines. You will learn how to choose the best line among many, how to compute the width of the safety band between the classes, why only a few points decide the answer, how hard SVM works, what to do when the data cannot be separated, the hinge loss and its gradient, and how to answer the lecturer's question on hard SVM against logistic regression.",
      chapter="Welcome", pause=1.0),
    S(custom("Two lines, same training error", p_two_lines(2)),
      "Here is the hook. Two lines both separate healthy from sick patients with zero mistakes on the training set. They are different lines. Which would you trust with a brand new patient? Last time logistic regression measured the quality of a line with a probability. Today the best line is the one that stays as far as possible from the patients on both sides.",
      pause=1.0),
    S(custom("Where we are", p_where(3)),
      "Where are we? In the linear block. Last video was logistic regression: a score, a sigmoid, cross-entropy, softmax and SGD. This video is the second linear classifier, the support vector machine, SVM, from week five with a short repeat in week six, plus recitation six. After it comes week six: precision, recall, ROC and AUC."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first", [
        "Score: z = w . x + b. The hyperplane is where z = 0. The sign of z is the predicted side.",
        "Distance of a point to the hyperplane = |z| / ||w||.",
        "Scaling (w, b) by any number lambda not zero gives the same hyperplane.",
        "SVM labels are y = +1 and y = -1 (logistic regression used 1 and 0).",
        "A loss per example, a risk = average loss, gradient descent, and L2 regularization lambda/2 times ||w||^2 (video 9, video 10)."],
        note="You already know everything here. We just need it fast."),
      "Five things from earlier videos. One: the linear score z equals w dot x plus b; the hyperplane is where z is zero, and the sign of z says which side we are on. Two: the distance of a point to the hyperplane is the absolute score divided by the length of w. Three: multiplying w and b by the same number gives the same hyperplane. Four: for SVM the labels are plus one and minus one, not one and zero. Five: a loss per example, the risk as an average, gradient descent, and L2 regularization from video ten.",
      chapter="What you need first"),
    S(custom("The hyperplane and its score", p_plane(0)),
      "A line in the plane is the set where the score w dot x plus b is zero. The score is positive on one side, class plus one, and negative on the other, class minus one. The vector w is perpendicular to the line and points toward the positive side. The score is not yet a distance: to get the true distance we divide by the length of w. Check with numbers."),
    S(custom("The hyperplane and its score", p_plane(1)),
      "On one side the score is positive, and on the other it is negative. The predicted class is the sign of the score. In SVM we call the positive side class plus one and the negative side class minus one."),
    S(custom("The hyperplane and its score", p_plane(2)),
      "The vector w is perpendicular to the line. It points toward the positive side. Remember this arrow, it will show up again and again."),
]
SCENES += derivation_steps("Score and distance: real numbers", [
    (r"w=(3,4),\quad b=-5,\quad x=(2,1)", "the lecture example: the line 3 x1 + 4 x2 - 5 = 0",
     "Take the line three x one plus four x two minus five equals zero. So w is three, four, and b is minus five. The point x is two, one."),
    (r"\mathrm{distance}=\frac{|z|}{\|w\|}=\frac{5}{5}=1", "the real distance from x to the line",
     "The score is three times two, plus four times one, minus five, which is five. The length of w is the square root of twenty-five, which is five. So the true distance is five over five, which is one, and the nearest point on the line is x minus one times the unit vector zero point six, zero point eight: one point four, zero point two. Its score is zero. Doubling w and b leaves the line and the distance unchanged, while the score doubles."),
], legend=[(r"w", "weights, perpendicular to the line"), (r"b", "bias (offset)"), (r"z", "score = w . x + b"), (r"\|w\|", "length of w")], size=54)

# ---------------- Chapter 3: The margin idea ----------------
SCENES += [
    S(custom("The widest road", p_idea_road(0)),
      "Now the analogy. Two villages, cyan houses on one side and pink houses on the other. You want to build a road between them. A sensible planner builds the road in the middle and makes it as wide as possible, without touching any house.",
      chapter="The margin idea"),
    S(custom("The widest road", p_idea_road(1)),
      "That is the support vector machine. The centre line of the road is our decision boundary. The wider the empty road, the farther every house is from the boundary, so even if the map is a little wrong, nobody ends up on the wrong side."),
    S(custom("Equal under ERM, but are they equal?", p_three(0)),
      "Recitation six makes the same point with three lines. Each one separates the two classes perfectly. Under empirical risk minimization, they are all equally good: zero training error. But are they really equal? Who would you choose? We need a new criterion."),
    S(custom("Equal under ERM, but are they equal?", p_three(1)),
      "The new criterion is the empty band. For each line, we move it to the middle of the gap in its own direction and measure how wide the empty band around it can be. Look at the three widths."),
    S(custom("Hard SVM picks the widest band", p_three(2)),
      "The middle line has by far the widest band. That is the one the hard SVM chooses. The lines tilted to either side have narrower bands, because they come close to one of the clouds.",
      exam="Pick the line with the largest margin"),
    S(custom("Margin of a hyperplane", p_margin_def(0)),
      "Now the precise definitions, from recitation six. The distance between a hyperplane and a point x is the length of the shortest path from x to the plane. Computed with the score, it is the absolute value of w dot x plus b, divided by the length of w. That is the formula we just checked with numbers."),
    S(custom("Margin of a hyperplane", p_margin_def(1)),
      "Every training point has its own distance to the line. These are the dashed segments."),
    S(custom("Margin and support vectors", p_margin_def(2)),
      "The margin of the hyperplane on the data set is the smallest of all these distances: the distance to the closest point. The points that achieve this minimum, here the three circled ones, are called the support vectors. "
      "Important for the exam: the SVM solution is determined only by its support vectors. We will use that fact in the lecturer's question.",
      exam="Only support vectors matter (Q8a)"),
    S(custom("Why a large margin is safer", p_robust(0)),
      "Why is a large margin a good idea? Think about noise. We have this training set."),
    S(custom("Why a large margin is safer", p_robust(1)),
      "A narrow-margin line hugs the training points. It is very close to some of them."),
    S(custom("Why a large margin is safer", p_robust(2)),
      "The widest-margin line stays as far as possible from every training point."),
    S(custom("Why a large margin is safer", p_robust(3)),
      "A new patient arrives, similar to the training patients but not identical, so he can lie a little closer to the line than any of them. The narrow line gets him wrong; the wide line gets him right. The closest example has to move the most to change sides, so the separator is furthest from making an error."),
    S(custom("Logistic regression versus SVM", p_contrast(0)),
      "Compare with logistic regression. It is never satisfied: it keeps pushing every example further to the right side, because its loss is never exactly zero. A point that is already far gets a probability near one, and pushing it farther changes the loss only a tiny bit, but it still counts. It may even prefer five very far points and one very near point."),
    S(custom("Logistic regression versus SVM", p_contrast(2)),
      "The SVM does not care how far the far points are. It cares that the closest ones are as far as possible. The other examples are not penalised at all. That means the two methods do not necessarily end up with the same plane."),
]

# ---------------- Chapter 4: Deriving the margin ----------------
SCENES += [
    S(custom("The two parallel hyperplanes", p_bands(0)),
      "Let us put the idea into formulas. For labels plus one and minus one, we ask for two parallel hyperplanes. P one: every point of class plus one has w dot x plus b at least one. P two: every point of class minus one has w dot x plus b at most minus one.",
      chapter="Deriving the margin"),
    S(custom("The two parallel hyperplanes", p_bands(1)),
      "The dashed lines are where the score equals plus one and minus one. Nothing may be strictly inside the band between them. The closest points sit exactly on a dashed line: they are the support vectors."),
    S(custom("The two parallel hyperplanes", p_bands(2)),
      "In the middle, the score is zero. That is the decision boundary. Important note from the lecture: the two outer hyperplanes are used only in training, to find the best separation. To classify a new example, we use only the middle plane: the sign of w dot x plus b."),
    S(custom("The two parallel hyperplanes", p_bands(3)),
      "All three lines are perpendicular to w, and w points toward class plus one. Our goal: find the pair of hyperplanes with the largest separation. So the first job is: how wide is this band, in terms of w?"),
    S(custom("Why plus or minus one?", p_scale(0)),
      "Why plus and minus one, and not plus and minus five? Scale. Take this temperature example with a single feature, w one and b minus thirty-eight. The plane is at temperature thirty-eight, and the dashed lines, where the score is plus or minus one, are at thirty-seven and thirty-nine."),
    S(custom("Why plus or minus one?", p_scale(1)),
      "Now double w and b. The decision point is still thirty-eight, but the dashed lines move in, to thirty-seven and a half and thirty-eight and a half. Halve them, and the dashed lines move out, to thirty-six and forty."),
    S(custom("Why plus or minus one?", p_scale(2)),
      "So the number one is just a choice of scale. Since w is not normalized, we are free to scale w and b until the closest points have a score of exactly plus or minus one. That is the convention."),
]
SCENES += derivation_steps("Deriving the margin: 2 over the length of w", [
    (r"P_1:\ w\cdot x+b=1,\qquad P_2:\ w\cdot x+b=-1", "the two outer hyperplanes",
     "Start with the two outer hyperplanes. P one is where the score is one, and P two is where the score is minus one. We want the distance between them."),
    (r"z=\lambda\,\hat w,\qquad \hat w=\frac{w}{\|w\|},\qquad w\cdot\hat w=\|w\|", "walk along the direction of w: the shortest path between parallel planes",
     "The shortest path between two parallel planes runs along their common perpendicular, the direction of w. So we walk along w hat, the unit vector w divided by its length. A point on this line is lambda times w hat, and w dotted with w hat equals the length of w."),
    (r"P_1:\ \lambda_1\|w\|+b=1,\qquad P_2:\ \lambda_2\|w\|+b=-1", "the line crosses P1 at lambda_1 and P2 at lambda_2",
     "Where does this line cross P one? Plug lambda one times w hat into the equation of P one. The score becomes lambda one times the length of w, plus b, and it must equal one. Same for P two with lambda two, and it equals minus one."),
    (r"(\lambda_1-\lambda_2)\,\|w\|=2", "subtract the second equation from the first: b cancels",
     "Subtract the second equation from the first. The b terms cancel, and on the right one minus minus one is two. So lambda one minus lambda two, times the length of w, equals two."),
    (r"\mathrm{distance}=|\lambda_1-\lambda_2|=\frac{2}{\|w\|}", "w hat has length 1, so the distance between the two points is |lambda_1 - lambda_2|",
     "The crossing points are lambda one w hat and lambda two w hat. Since w hat has length one, the distance between them is the absolute value of lambda one minus lambda two. Dividing the previous line by the length of w gives lambda one minus lambda two equal to two over the length of w. So the distance between the planes, the width of the band, is two over the length of w."),
], legend=[(r"w", "normal vector of the planes"), (r"\hat w", "unit vector, w / ||w||"), (r"\lambda", "how far we walk along w hat"), (r"P_1,P_2", "the planes where the score is +1 and -1")], size=54,
   exam="Derive the margin 2/||w|| (slide 29 checklist)")
SCENES += [
    S(custom("Half band and full band", p_halfband(0)),
      "Before the numbers, one source of confusion that you must settle now. There are two margins in our course. Look at the band."),
    S(custom("Half band and full band", p_halfband(1)),
      "From the middle line to a dashed line is one over the length of w. You can check it with the distance formula: a point on P one has score one, so its distance is one over the length of w. Recitation six calls this one over the length of w the margin."),
    S(custom("Half band and full band", p_halfband(2)),
      "The whole empty street, from one dashed line to the other, is two over the length of w. This is the width that lecture five calls the margin. It is just twice the half band."),
    S(custom("Half band and full band", p_halfband(3)),
      "So there is no conflict. Full band equals two times half band. Either way, maximizing it means minimizing the length of w. On an exam, write which of the two you mean, and you are safe."),
    S(custom("Wide band means small w", p_widesmall(0)),
      "Numbers. For the line three x one plus four x two minus five, the length of w is five, so the full band is two fifths, zero point four, and the half band is zero point two. If we halve w, to one and a half, two, the length is two and a half and the band doubles to zero point eight."),
    S(custom("Wide band means small w", p_widesmall(2)),
      "If we double w, the band is cut in half. So a wide band means a small w, and a long w means a narrow band. That is the key link between geometry and the algorithm: to get the widest band, we minimize the length of w.",
      exam="Margin = 2/||w||: compute it from w"),
    S(custom("Where is the line? The sign of b", p_signb(0)),
      "A small but real source of mistakes: the sign of b. Look at the line three x one plus four x two minus five, with b equal to minus five."),
    S(custom("Where is the line? The sign of b", p_signb(1)),
      "With the score w dot x plus b, which this video uses, the score at the origin is b, minus five, so the origin is on the negative side, and the line is at distance minus b over the length of w from the origin: five over five, which is one."),
    S(custom("Where is the line? The sign of b", p_signb(2)),
      "The figure on the lecture slide uses w dot x minus b, the Wikipedia convention: then the offset is plus b over the length of w, the same picture with the opposite sign of b. The slide text and its own figure disagree. Just pick one convention and keep it."),
]
SCENES += pause_question(
    "Two SVMs separate the same data, and in both the closest points have score exactly plus or minus 1. SVM one has w = (3, 4). SVM two has w = (6, 8). Which statement is right?",
    ["w = (6, 8) gives the wider band", "Both bands are equally wide", "w = (3, 4) gives the wider band, 0.4 against 0.2", "The band width does not depend on w"],
    2,
    "Full band = 2 / ||w||. ||(3,4)|| = 5 gives 0.4. ||(6,8)|| = 10 gives 0.2.",
    "Pause and think. Two SVMs on the same data, in both the closest points have score exactly plus or minus one. W is three, four for the first and six, eight for the second. Which band is wider? Use two over the length of w.",
    "The length of three, four is five, so the full band is two fifths, zero point four. The length of six, eight is ten, so the band is zero point two. The smaller w gives the wider band. Answer C.")

# ---------------- Chapter 5: Hard SVM ----------------
SCENES += derivation_steps("Hard SVM: the optimisation problem", [
    (r"\max_{w,b}\ \frac{2}{\|w\|}\quad\mathrm{such\ that\ every\ point\ is\ correctly\ classified}", "the wish: the widest band",
     "Now we can state the problem. We want the widest band, with every training point correctly classified and outside the band. Recitation six writes the same wish as: maximize the margin, subject to y times the score being positive for every point. That is hard to solve directly, so we turn it into an equivalent, easier problem.",
     ),
    (r"\arg\min_{w,b}\ \|w\|^{2}\quad\mathrm{such\ that}\quad y_i\,(w\cdot x_i+b)\ \geq\ 1\ \ \ \forall i", "this is hard SVM: minimise ||w||^2, subject to one inequality per point",
     "Maximizing two over the length of w is the same as minimizing the length of w. We use the squared length because it is smoother and easier to work with. And all the conditions are written with one inequality per training point. This is hard SVM."),
    (r"y_i=+1:\ w\cdot x_i+b\ \geq\ 1\qquad y_i=-1:\ -(w\cdot x_i+b)\ \geq\ 1", "multiplying by y_i flips the inequality for negative points, so one formula covers both classes",
     "Why one formula for both classes? For a positive point, y is one, and the condition says the score is at least one. For a negative point, y is minus one, so multiplying by y flips the inequality: minus the score is at least one, meaning the score is at most minus one. Exactly P one and P two."),
], legend=[(r"\|w\|^{2}", "squared length of w"), (r"y_i", "label, +1 or -1"), (r"w\cdot x_i+b", "score of point i"), (r"\forall i", "for every training point")], size=56,
   exam="Write the hard-SVM problem")
SCENES[-3].chapter = "Hard SVM"
SCENES += [
    S(bullets("Hard SVM: what to remember", [
        "Objective: minimise ||w||^2. Equivalent to maximising the margin 2/||w||.",
        "Constraints: y_i (w . x_i + b) >= 1 for every training point, so nothing is inside the band.",
        "Solved by quadratic programming: NOT part of this course.",
        "Prediction: sign(w . x + b). Only the middle plane is used.",
        "Works only if the data is linearly separable."]),
      "What to remember about hard SVM. The objective is the squared length of w, the same as maximizing the margin. The constraints say every point has y times its score at least one, so nothing is inside the band. It is solved by quadratic programming, which the lecturer said explicitly is not part of this course. To predict, use the sign of w dot x plus b. It works only if the data is linearly separable."),
    S(custom("Why the two problems are equivalent", p_scale1d(0)),
      "Recitation six asks: how is minimizing the length of w the same as maximizing the margin? Let us see with four patients. Temperatures thirty-five and thirty-seven are healthy, minus one. Thirty-nine and forty-one are sick, plus one. The best decision point is thirty-eight, the middle of the gap."),
    S(custom("Why the two problems are equivalent", p_scale1d(1)),
      "If we choose w equal one and b equal minus thirty-eight, the score is plus one at thirty-nine and minus one at thirty-seven. The band, between thirty-seven and thirty-nine, is two wide, which is two over the length of w. And all four constraints hold."),
    S(custom("Why the two problems are equivalent", p_scale1d(2)),
      "The closest points, thirty-seven and thirty-nine, touch the dashed lines. They are the support vectors. The points at thirty-five and forty-one are far out and have no influence."),
]
SCENES += derivation_steps("Hard SVM solved by hand: four patients", [
    (r"39w+b\geq1,\quad 41w+b\geq1,\quad -(37w+b)\geq1,\quad -(35w+b)\geq1", "four constraints: two for the sick, two for the healthy",
     "Let us solve it by hand. Write the four constraints. For the sick patients at thirty-nine and forty-one: thirty-nine w plus b is at least one, and forty-one w plus b is at least one. For the healthy patients at thirty-seven and thirty-five: minus thirty-seven w minus b is at least one, and minus thirty-five w minus b is at least one."),
    (r"39w+b\geq1\ \ \mathrm{and}\ \ -37w-b\geq1\ \ \Rightarrow\ \ 2w\geq2\ \Rightarrow\ w\geq1", "add the two constraints of the closest points: b cancels",
     "The other two follow from these two, so look at the closest points. Add thirty-nine w plus b at least one, and minus thirty-seven w minus b at least one. The b cancels, and we get two w is at least two, so w is at least one."),
    (r"\min w^{2}\ \ \mathrm{with}\ \ w\geq1\ \Rightarrow\ w=1", "the smallest allowed w",
     "We want w squared as small as possible. The smallest allowed w is one."),
    (r"39\cdot1+b=1\ \Rightarrow\ b=-38", "both closest constraints are tight (equal to 1)",
     "With w equal one, thirty-nine plus b is one, so b is minus thirty-eight. Check the others: at thirty-seven the score is minus one, at thirty-five minus three, at forty-one three. All constraints hold, and two of them are tight."),
    (r"\mathrm{band}=\frac{2}{\|w\|}=2,\qquad \mathrm{support\ vectors:\ }37,\ 39", "the final answer",
     "The answer: w is one, b is minus thirty-eight, the band is two wide, and the support vectors are thirty-seven and thirty-nine. Notice that this is the same w and b that the lecture used for the fever example: temperature minus thirty-eight."),
], legend=[(r"w", "weight on the temperature"), (r"b", "bias"), (r"x_i", "temperature of patient i"), (r"y_i", "+1 sick, -1 healthy")], size=50)
SCENES += [
    S(custom("Too small, just right, too big", lambda d, im: (
        text_block(d, (100, 190), "Same four patients: which scale of w is allowed, and which is best?", 38, INK, True),
        table(d, 100, 290, [260, 230, 440, 300, 440],
              [["(w, b)", "||w||^2", "y(wx+b) at 37, 39", "all >= 1?", "verdict"],
               ["(0.5, -19)", "0.25", "0.5 and 0.5", "NO", "too small, violates"],
               ["(1, -38)", "1", "1 and 1", "yes, tight", "the optimum"],
               ["(2, -76)", "4", "2 and 2", "yes, loose", "allowed but wasteful"]], 32, 80, hl={2}),
        text_block(d, (100, 700), "All allowed pairs have w at least 1. Among them, minimising ||w||^2 picks the smallest: the one where the closest points have score exactly 1. That is why the two problems agree: rescale until the closest points touch, then the margin is 1/||w||, and minimising ||w|| maximises it.", 34, GREY, maxw=1700))),
      "The equivalence in one table. If w is too small, like zero point five, the closest points get a score of only zero point five and the constraints fail. If w is two, everything is allowed but the band is needlessly narrow. Only w equal one touches the closest points with a score of exactly one. In general, any separating w and b can be rescaled so that the smallest y times score equals one; then the geometric margin is one over the length of w, so maximizing it means minimizing the length of w, or its square."),
    S(custom("Which function is chosen?", p_three(2)),
      "Back to recitation six, slide twenty-nine: which function will hard SVM choose? Of the three candidate lines, the one with the widest empty band, the middle one. A quadratic program computes this for a general data set; in the exam you only need to explain the principle and read the band off the picture."),
    S(custom("Hard SVM is stable", p_stable(0)),
      "Now the most testable property of hard SVM: it is stable. Here is the solution on our data: the line, the band, and three support vectors.",
      exam="Far points do not change the SVM (Q8a)"),
    S(custom("Hard SVM is stable", p_stable(1)),
      "We add eight more points, all outside the band, on the correct sides. Look closely. The line, the band, and the three support vectors are exactly the same. The new points satisfy their constraints with room to spare, so they do not change the optimum. Important for the exam: adding points outside the margin does not change the hard SVM solution.",
      exam="Far points do not change the SVM (Q8a)"),
    S(custom("Hard SVM is stable", p_stable(2)),
      "We can check it with numbers. Before and after, w and b are identical. The solution depends only on the support vectors, the points on the dashed lines. Recitation six shows the same with sixty and one hundred and twenty points: same line, same three circled points."),
    S(custom("Hard SVM is stable", p_stable(3)),
      "But if we add a new point close to the line, inside or near the band, things do change. The line moves, the band gets narrower, and the new point becomes a support vector. So stable does not mean untouchable: only points near the boundary matter."),
    S(custom("Hard SVM needs separable data", p_infeasible(0)),
      "One limit. Hard SVM assumes the classes can be separated by a line. Here is our data again."),
    S(custom("Hard SVM needs separable data", p_infeasible(2)),
      "Now one sick patient lands inside the healthy cloud, a measurement error, say. No line can separate the classes. No w and b satisfy all the constraints, so the problem has no solution at all. One bad example ruins the whole problem. We need a more forgiving version."),
]
SCENES += pause_question(
    "Hard SVM is trained on a data set. Which of these new training points could change the learned boundary?",
    ["A correct point far outside the band", "A correct point lying exactly on a dashed margin line", "A correct point with huge feature values, deep in its class", "None, the boundary never changes"],
    1,
    "Only a point on or inside the band can become a support vector and move the solution. Far points have a lot of slack in their constraint.",
    "Pause and think. We add one new correctly classified point to a hard SVM training set. Which kind of point could change the learned boundary?",
    "Only the point that lies on the margin line, or inside the band, can matter, because it can become a support vector. A point far from the boundary has slack in its constraint and does nothing. Answer B.")

SCENES += [
]

# Q8a experiment: a positive point very far from the boundary
FAR = (0.3, 4.85)
WF, BF, HF = svm_hard(P + [FAR], N)
assert abs(WF[0] - W0[0]) < 1e-9
LW0, LB0 = logreg(P, N)
LW1, LB1 = logreg(P + [FAR], N)

# soft-SVM data: one cyan point inside the pink region, one pink point inside the band
P2 = P + [(4.3, 1.5)]
N2 = N + [(3.0, 2.2)]
SOFT = {lam: soft_fit(P2, N2, lam) for lam in (0.01, 0.1, 0.5)}

def hinge(s): return max(0.0, 1 - s)

# ======================================================================
# diagram painters
# ======================================================================
def p_where_b(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Part a (12a)", "The widest band, the margin 2/||w||, hard SVM, support vectors.", CYAN),
                 ("This part (12b)", "Soft SVM, the hinge loss, its gradient, lambda, and the lecturer's exam question.", ORANGE),
                 ("Next video (13a)", "Performance metrics: precision, recall, ROC and AUC.", TEAL)]
        for i, (t, s_, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s_, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_recap_a(step):
    """30-second recap of part a: three small pictures in one row."""
    def p(d, im):
        cards = [("The band", CYAN), ("Hard SVM", ORANGE), ("Support vectors", GREEN)]
        for i, (t, c) in enumerate(cards):
            x = 100 + i * 600
            if i >= step: break
            box(d, (x, 220, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 245), t, font=font(48, True), fill=c)
        if step >= 1:
            formula(im, (130, 360), [(r"\frac{2}{\|w\|}", CYAN)], 90, maxw=500)
            text_block(d, (130, 560), "Width of the empty band between w.x + b = +1 and w.x + b = -1. A wide band means a small w. The half band is 1/||w||.", 32, INK, maxw=500)
        if step >= 2:
            formula(im, (730, 340), [(r"\min\|w\|^{2}", ORANGE)], 64, maxw=480)
            formula(im, (730, 440), [(r"y_i(w\cdot x_i+b)\geq1", ORANGE)], 46, maxw=480)
            text_block(d, (730, 560), "Every point on its correct side and outside the band. Needs separable data.", 32, INK, maxw=500)
        if step >= 3:
            text_block(d, (1330, 340), "The points exactly on the dashed lines.", 34, INK, True, maxw=500)
            text_block(d, (1330, 470), "Only they decide the solution. A far, correct point changes nothing.", 32, INK, maxw=500)
            text_block(d, (1330, 640), "Problem: one noisy point and there is NO solution.", 32, RED, True, maxw=500)
    return p

def p_hinge(step):
    def p(d, im):
        x0, x1 = 150, 1100
        y0, y1 = 880, 280
        sx = lambda s: x0 + (s + 2) / 5 * (x1 - x0)
        ly = lambda l: y0 - l / 3 * (y0 - y1)
        d.rounded_rectangle([x0 - 20, y1 - 30, x1 + 20, y0 + 70], radius=14, fill=PANEL, outline=EDGE, width=2)
        d.line([(x0, y0), (x1, y0)], fill=GREY, width=3); d.line([(sx(0), y1 - 10), (sx(0), y0 + 10)], fill=GREY, width=3)
        for s in (-2, -1, 0, 1, 2, 3):
            d.line([(sx(s), y0 - 6), (sx(s), y0 + 6)], fill=GREY, width=2); center_text(d, sx(s), y0 + 32, str(s), 26, GREY)
        for l in (1, 2, 3):
            d.line([(sx(0) - 6, ly(l)), (sx(0) + 6, ly(l))], fill=GREY, width=2); d.text((sx(0) + 14, ly(l) - 16), str(l), font=font(26), fill=GREY)
        center_text(d, (x0 + x1) / 2, y0 + 62, "s = y (w . x + b)", 28, GREY)
        d.text((x0 - 10, y1 - 70), "hinge loss", font=font(30, True), fill=ORANGE)
        if step >= 1:
            cols = [(PALE_RE, -2, -1), (PALE_PK, -1, 0), (PALE_OR, 0, 1), (PALE_GR, 1, 3)]
            for fill, a, b_ in cols:
                d.rectangle([sx(a), y1 - 20, sx(b_), y0 - 2], fill=fill)
            d.line([(sx(0), y1 - 20), (sx(0), y0 - 2)], fill=GREY, width=3)
        pts = [(sx(s), ly(hinge(s))) for s in np.linspace(-2, 3, 80)]
        d.line(pts, fill=ORANGE, width=7)
        if step >= 2:
            for s in (0.4, -0.5):
                c = (sx(s), ly(hinge(s)))
                d.ellipse([c[0] - 11, c[1] - 11, c[0] + 11, c[1] + 11], fill=INK, outline=ORANGE, width=3)
                d.text((c[0] + 16, c[1] - 40), f"s={s}: loss {hinge(s):.1f}", font=font(28, True), fill=INK)
        x2 = 1160
        d.text((x2, 220), "Four cases", font=font(40, True), fill=NAVY)
        rows = [["case", "s", "loss"],
                ["correct, outside the margin", "s >= 1", "0"],
                ["correct, inside the margin", "0 < s < 1", "between 0 and 1"],
                ["wrong, inside the margin", "-1 < s < 0", "between 1 and 2"],
                ["wrong, beyond the margin", "s <= -1", "2 or more"]]
        if step >= 1:
            table(d, x2, 290, [310, 190, 190], rows, 26, 118)
    return p

def p_losses(step):
    def p(d, im):
        x0, x1 = 150, 1180
        y0, y1 = 880, 270
        sx = lambda s: x0 + (s + 3) / 8 * (x1 - x0)
        ly = lambda l: y0 - l / 3.5 * (y0 - y1)
        d.rounded_rectangle([x0 - 20, y1 - 30, x1 + 20, y0 + 70], radius=14, fill=PANEL, outline=EDGE, width=2)
        d.line([(x0, y0), (x1, y0)], fill=GREY, width=3); d.line([(sx(0), y1 - 10), (sx(0), y0 + 10)], fill=GREY, width=3)
        for s in range(-3, 6):
            d.line([(sx(s), y0 - 6), (sx(s), y0 + 6)], fill=GREY, width=2); center_text(d, sx(s), y0 + 32, str(s), 24, GREY)
        center_text(d, (x0 + x1) / 2, y0 + 62, "s = y (w . x + b)", 28, GREY)
        # 0-1 loss
        if step >= 0:
            d.line([(sx(-3), ly(1)), (sx(0), ly(1))], fill=GREY, width=5); d.line([(sx(0), ly(0)), (sx(5), ly(0))], fill=GREY, width=5)
            d.text((sx(-2.9), ly(1) - 44), "0-1 loss", font=font(28, True), fill=GREY)
        if step >= 1:
            d.line([(sx(s), ly(hinge(s))) for s in np.linspace(-3, 5, 100)][:1] + [(sx(s), ly(hinge(s))) for s in np.linspace(-3, 5, 100)], fill=ORANGE, width=6)
            d.text((sx(-2.9), ly(hinge(-2.9)) - 40), "hinge", font=font(30, True), fill=ORANGE)
        if step >= 2:
            d.line([(sx(s), ly(math.log(1 + math.exp(-s)))) for s in np.linspace(-3, 5, 100)], fill=CYAN, width=6)
            d.text((sx(1.2), ly(0.9) - 10), "logistic", font=font(30, True), fill=CYAN)
        x2 = 1230
        if step >= 1: text_block(d, (x2, 250), "Hinge: exactly 0 once s is at least 1. A far-away point costs nothing and has zero gradient.", 32, ORANGE, maxw=600)
        if step >= 2:
            text_block(d, (x2, 520), "Logistic: shrinks toward 0 but never reaches it. A far point keeps a tiny pull.", 32, CYAN, maxw=600)
        if step >= 3:
            rows = [["s", "logistic loss", "pull on w"], ["1", "0.313", "0.269"], ["3", "0.0486", "0.0474"], ["5", "0.0067", "0.0067"], ["10", "0.0000454", "0.0000454"]]
            table(d, x2, 740, [90, 280, 230], rows, 24, 46)
    return p

def p_slack(step):
    def p(d, im):
        w, b = SOFT[0.1]
        nw = math.hypot(*w)
        pl = Pl(); pl.panel(d)
        band(d, pl, w, b, -1, 1, SHADE)
        data_pts(d, pl, P2, N2)
        hline(d, pl, w, b, 0, ORANGE, 5)
        hline(d, pl, w, b, 1, CYAN, 3, True); hline(d, pl, w, b, -1, PINK, 3, True)
        viol = [(q, 1) for q in P2 if score(w, b, q) < 1] + [(q, -1) for q in N2 if -score(w, b, q) < 1]
        if step >= 1:
            for q, y in viol:
                s = y * score(w, b, q)
                edge = foot(w, b, q, y)      # nearest point on the +1 or -1 line (own side)
                d.line([pl.mp(q), pl.mp(edge)], fill=RED, width=4)
                ring(d, pl.mp(q), 25, RED)
        x0 = 1110
        text_block(d, (x0, 230), "Soft SVM on data that is NOT separable (a possible solution found by gradient descent).", 33, INK, maxw=720)
        if step >= 1:
            rows = [["point", "s", "hinge loss"]]
            for q, y in viol:
                s = y * score(w, b, q)
                rows.append([f"({q[0]:.1f}, {q[1]:.1f}) y={'+1' if y > 0 else '-1'}", f"{s:.2f}", f"{hinge(s):.2f}"])
            table(d, x0, 440, [330, 150, 220], rows[:6], 28, 60)
            text_block(d, (x0, 440 + 60 * min(len(rows), 6) + 20), "Red segments = the violation (shown here as geometric distance).", 28, RED, maxw=720)
        if step >= 2:
            text_block(d, (x0, 860), "The line is allowed to make mistakes. Each violation costs.", 33, GREEN, True, maxw=720)
    return p

def p_lambda(step):
    def p(d, im):
        rects = [(100, 250, 940, 790), (980, 250, 1820, 790)]
        sc = 105
        for (r, lam, ttl, col) in [(rects[0], 0.01, "small lambda", CYAN), (rects[1], 0.5, "large lambda", ORANGE)]:
            pl = Pl(r, sc=sc)
            pl.panel(d)
            w, b = SOFT[lam]
            band(d, pl, w, b, -1, 1, SHADE)
            data_pts(d, pl, P2, N2, 11)
            hline(d, pl, w, b, 0, ORANGE, 4); hline(d, pl, w, b, 1, CYAN, 2, True); hline(d, pl, w, b, -1, PINK, 2, True)
            d.text((r[0] + 14, r[1] + 8), f"{ttl}  (lambda = {lam})", font=font(32, True), fill=col)
            X = list(zip(P2 + N2, [1] * len(P2) + [-1] * len(N2)))
            nv = sum(1 for q, y in X if y * score(w, b, q) < 1)
            mis = sum(1 for q, y in X if y * score(w, b, q) < 0)
            if step >= 1:
                center_text(d, (r[0] + r[2]) / 2, r[3] + 40, f"band width {2 / math.hypot(*w):.2f}   points inside or wrong: {nv}   misclassified: {mis}", 28, INK, True, maxw=820)
        if step == 0: caption_box(d, "Same data, two settings of lambda. Look at the band and at the points that violate it.", 860, 980, 34)
        if step >= 1: caption_box(d, "Large lambda: wide band, many violations tolerated.   Small lambda: narrow band, violations punished harder.", 860, 980, 34)
    return p

def p_pegasos(step):
    def p(d, im):
        text_block(d, (100, 190), "Gradient descent on the soft SVM loss:", 40, NAVY, True)
        lines = [("1.  Start from some w and b (for example zero).", INK),
                 ("2.  Find the violators: points with  y (w . x + b)  below 1.", ORANGE),
                 ("3.  Gradient = lambda w  plus the average of  -y x  over the violators.", CYAN),
                 ("4.  Step:  w <- w - alpha (gradient),  b <- b - alpha (average of -y over violators).", GREEN),
                 ("5.  Repeat until the change is small (or use a mini-batch / SGD, as in video 11).", GREY)]
        y = 290
        for i, (t, c) in enumerate(lines[:step + 1]):
            y = text_block(d, (140, y), t, 38, c, maxw=1650) + 26
        if step >= 4:
            text_block(d, (140, y + 20), "The term lambda w shrinks w a little each step: weight decay again, exactly as in ridge (video 10).", 36, INK, True, maxw=1650)
    return p

def p_far(step):
    def p(d, im):
        pl = Pl(); pl.panel(d)
        Pp = P + [FAR] if step >= 1 else P
        band(d, pl, W0, B0, -1, 1, SHADE)
        data_pts(d, pl, Pp, N)
        hline(d, pl, W0, B0, 0, GREEN, 5)
        if step >= 2:
            hline(d, pl, LW0, LB0, 0, DIM, 3, True)
            hline(d, pl, LW1, LB1, 0, CYAN, 3)
        if step >= 1:
            c = pl.mp(FAR); ring(d, c, 26, ORANGE, 4)
            d.text((c[0] + 32, c[1] - 14), "new far-away patient", font=font(28, True), fill=ORANGE)
        x0 = 1110
        if step == 0: text_block(d, (x0, 240), "Before: both models trained on the original data.", 34, INK, maxw=720)
        if step >= 1:
            text_block(d, (x0, 240), "After: one extra patient, deep inside class +1, far from the boundary. Both models are retrained.", 34, INK, maxw=720)
        if step >= 2:
            rows = [["model", "w before", "w after"],
                    ["hard SVM", f"({W0[0]:.3f}, {W0[1]:.3f})", f"({WF[0]:.3f}, {WF[1]:.3f})"],
                    ["logistic", f"({LW0[0]:.3f}, {LW0[1]:.3f})", f"({LW1[0]:.3f}, {LW1[1]:.3f})"]]
            table(d, x0, 520, [170, 280, 280], rows, 28, 66, hl={1})
            text_block(d, (x0, 740), "Our own numerical test (logistic regression with a small L2 penalty). The SVM numbers are identical. The logistic ones move a little (about 0.02 to 0.03): a slight shift.", 30, GREY, maxw=720)
    return p

def p_hinge_numbers(step):
    def p(d, im):
        text_block(d, (100, 190), "w = (3, 4), b = -5, so ||w|| = 5. Four hinge examples (s = y times the score):", 36, INK, True)
        rows = [["point / label", "score", "s = y x score", "hinge max(0, 1 - s)", "meaning"],
                ["(2, 1), y = +1", "5", "5", "0", "correct, outside margin"],
                ["(2, 1), y = -1", "5", "-5", "6", "badly wrong"],
                ["score 0.4, y = +1", "0.4", "0.4", "0.6", "correct but inside margin"],
                ["score -0.5, y = +1", "-0.5", "-0.5", "1.5", "wrong, inside margin"]]
        table(d, 100, 290, [420, 200, 330, 380, 450], rows[:2 + step], 30, 80, hl={step + 0} if step else None)
        if step >= 4:
            box(d, (100, 800, W - 100, 940), "Hinge cost is in SCORE units. The geometric distance to the margin edge would be this divided by ||w|| = 5.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
]


# ---------------- Chapter 2: Soft SVM and hinge ----------------
SCENES += [
    S(custom("Soft SVM: the idea", p_slack(0)),
      "Soft SVM is the forgiving version. Think of the road again, but now some houses are allowed to stand on the road, as long as they pay a fine. The fine grows the deeper into the road, or the farther across the centre line, the house stands.",
      chapter="Soft SVM and hinge loss"),
]
SCENES += derivation_steps("Soft SVM: the loss", [
    (r"L(w,b)=\frac{\lambda}{2}\,\|w\|^{2}", "first part: keep the band wide (small w), exactly like L2 regularisation",
     "The soft SVM loss has two parts. The first is lambda over two times the squared length of w. It is a regularizer: it keeps w small, which means a wide band."),
    (r"L(w,b)=\frac{\lambda}{2}\,\|w\|^{2}+\frac{1}{n}\sum_{i=1}^{n}\max(0,\ 1-y_i\,(w\cdot x_i+b))", "second part: the hinge loss, averaged over the n points",
     "The second part is the average over the n training points of the hinge loss: the maximum of zero and one minus y times the score. A point on the correct side, outside the band, has y times score at least one, so it costs zero. A point inside the band, or on the wrong side, pays a cost that grows with the violation."),
    (r"L(w,b)=\ \mathrm{wide\ band}\ +\ \mathrm{small\ total\ violation}", "the two parts compete, and lambda decides the balance",
     "The two parts compete: the first wants a wide band, the second few and small violations. Lambda sets the balance, and we choose it on a validation set, as for ridge. Soft SVM also works when the data is perfectly separable."),
], legend=[(r"\lambda", "how much we care about a wide band"), (r"n", "number of training points"), (r"y_i", "label +1 or -1"), (r"\max(0,\cdot)", "keeps only positive violations")], size=56,
   exam="Write the soft-SVM loss")
SCENES += [
    S(custom("Soft SVM: violators pay", p_slack(1)),
      "Here is soft SVM on data that is not separable. We got this line by running gradient descent on the loss. The red points are the violators. Some are inside the band on the correct side, and one is on the wrong side of the line altogether. The table shows how much each one pays."),
    S(custom("Soft SVM: violators pay", p_slack(2)),
      "The line is now allowed to make mistakes, but each mistake has a price. Recitation six draws this violation as an arrow called xi, the slack. In the slide's words, the cost is proportional to the violation. We will see exactly how much in a moment."),
    S(custom("The hinge loss", p_hinge(0)),
      "The second term has a name: the hinge loss. Let s be y times the score. The hinge loss is the maximum of zero and one minus s. Here it is as a curve. It is flat at zero from s equal one onward, and then it grows as a straight line to the left, like a door hinge."),
    S(custom("The hinge loss: four cases", p_hinge(1)),
      "Four cases, from recitation six. One: the point is correct and outside the margin, s at least one, loss zero. Two: correct but inside the margin, s between zero and one, loss between zero and one. Three: wrong side but inside the margin, s between minus one and zero, loss between one and two. Four: wrong and beyond the margin, s at most minus one, loss at least two.",
      exam="Hinge loss: four cases"),
    S(custom("The hinge loss: two points marked", p_hinge(2)),
      "Two examples on the curve. A correct point inside the margin, with s equal zero point four, pays zero point six. A wrong point with s equal minus zero point five pays one point five. The loss is smooth to understand: the deeper the violation, the more it costs."),
    S(custom("Hinge loss with numbers", p_hinge_numbers(1)),
      "Now with the numbers of our running example: w equals three, four, and b minus five. The point two, one has score five. If its label is plus one, then s is five, and the hinge is max of zero and one minus five, which is zero. No cost: it is correct and far outside the margin."),
    S(custom("Hinge loss with numbers", p_hinge_numbers(2)),
      "The same point with the label minus one: s is minus five, and the hinge is one plus five, which is six. Very costly, it is badly wrong.", pause=0.5),
    S(custom("Hinge loss with numbers", p_hinge_numbers(3)),
      "A point with score zero point four and label plus one is on the correct side, but inside the margin. Its cost is one minus zero point four, which is zero point six."),
    S(custom("Hinge loss with numbers", p_hinge_numbers(4)),
      "A point with score minus zero point five and label plus one is wrong, inside the margin, cost one point five. The hinge cost is measured in score units; the slide says the violating distance, but the geometric distance would be this divided by the length of w, five here."),
    S(custom("Effect of lambda", p_lambda(0)),
      "What does lambda do? Here is the same data with a small and a large lambda.",
      chapter="Lambda and the gradient"),
    S(custom("Effect of lambda", p_lambda(1)),
      "With a large lambda the penalty on the length of w dominates, so w is small and the band is wide, tolerating many points inside it. With a small lambda the violations dominate, so the band is narrow and the model tries hard to place every point correctly. Large lambda: simple model, risk of underfitting. Small lambda: flexible, risk of overfitting. The same story as ridge in video ten.",
      exam="Role of lambda (underfit vs overfit)"),
]
SCENES += derivation_steps("Gradient of the soft-SVM loss", [
    (r"L(w)=\frac{\lambda}{2}\|w\|^{2}+\frac{1}{n}\sum_{i}\max(0,1-y_i(w\cdot x_i+b))", "we want to run gradient descent on this",
     "How do we minimize this loss? With gradient descent, from video nine. We need the gradient with respect to w. Take the two parts one at a time."),
    (r"\nabla_w\left(\frac{\lambda}{2}\|w\|^{2}\right)=\lambda\,w", "derivative of a squared length, as in ridge",
     "The gradient of lambda over two, times the squared length of w, is lambda times w. That is the same weight-decay term as in ridge."),
    (r"\nabla_w\max(0,1-s_i)=-y_i\,x_i\ \ \mathrm{if}\ s_i<1,\qquad 0\ \ \mathrm{if}\ s_i>1", "violator: the hinge is the straight line 1 - y (w.x + b); otherwise the flat zero",
     "For one point there are two cases. If s is below one, the point violates the margin: the hinge is one minus y times w dot x plus b, a straight line in w, with gradient minus y times x. If s is above one, the hinge is zero and so is the gradient. At exactly s equal one there is a kink, so we pick one of the two sides: a subgradient. The lecture slide writes less than or equal to one."),
    (r"\nabla_w L=\lambda\,w+\frac{1}{n}\sum_{i=1}^{n}(-y_i\,x_i)\,\mathbf{1}\left[y_i(w\cdot x_i+b)\leq 1\right]", "the indicator keeps only the margin violators in the sum",
     "Put it together: lambda w plus the average of minus y x, where the indicator is one only for the margin-violating points. Only violators contribute to the data part of the gradient. The correct points outside the band do nothing, exactly like for the support vector idea."),
], legend=[(r"s_i", "y_i times the score"), (r"\mathbf{1}[\cdot]", "1 if true, else 0"), (r"\lambda w", "weight decay"), (r"-y_i x_i", "pushes w toward correct side")], size=46,
   exam="Hinge subgradient: only violators (older exams too)")
SCENES += derivation_steps("Gradient of the soft-SVM loss: the bias", [
    (r"\nabla_b L=\frac{1}{n}\sum_{i=1}^{n}(-y_i)\,\mathbf{1}\left[y_i(w\cdot x_i+b)\leq 1\right]", "the bias has no regulariser; the slide gives only the gradient for w",
     "For the bias the same idea works, and there is no regularizer on b. The slide gives only the gradient for w, but this one follows in the same way."),
], legend=[(r"b", "bias, not regularised"), (r"\mathbf{1}[\cdot]", "1 if true, else 0"), (r"-y_i", "gradient of the hinge wrt b")], size=56,
   exam="Hinge subgradient: only violators (older exams too)")
SCENES += derivation_steps("A gradient step by hand", [
    (r"w=(3,4),\ b=-5,\ \lambda=0.1,\ \alpha=0.1", "three training points (x1, x2, y):  (2, 1, +1),  (1, 1, -1),  (1.5, 0.5, +1)",
     "Let us do one gradient step by hand. Take w equal three, four, b minus five, lambda zero point one, and learning rate zero point one. Three training points: two, one with label plus one; one, one with label minus one; and one point five, zero point five with label plus one."),
    (r"\mathrm{scores}=(5,\ 2,\ 1.5),\qquad y_i\cdot\mathrm{score}=(5,\ -2,\ 1.5)", "score = 3x1 + 4x2 - 5; the second point has y = -1 so y times score is -2",
     "Scores: for the first, six plus four minus five is five. For the second, three plus four minus five is two. For the third, four point five plus two minus five is one point five. Multiply by the labels: five, minus two, one point five."),
    (r"\mathrm{hinge}=(0,\ 3,\ 0)", "only the second point has y times score below 1: it is the only violator",
     "The hinge losses: zero, because five is at least one; one minus minus two, which is three; and zero, because one point five is at least one. Only the second point violates the margin, and it is on the wrong side."),
    (r"\nabla_wL=\lambda w+\frac{1}{3}(-y_2x_2)=(0.3,0.4)+\frac{1}{3}(1,1)=(0.633,\ 0.733)", "lambda w is (0.3, 0.4); the violator gives -y x = -(-1)(1,1) = (1,1), divided by n = 3",
     "The gradient with respect to w. The regularizer part is lambda times w: zero point three, zero point four. The violator contributes minus y times x, which is minus minus one times one, one, so it is one, one, divided by n equals three. Add: zero point six three three, zero point seven three three."),
    (r"w_{new}=w-\alpha\nabla_wL=(3,4)-0.1\,(0.633,0.733)=(2.937,\ 3.927)", "one step downhill",
     "The update: w minus learning rate times the gradient: three minus zero point zero six three, and four minus zero point zero seven three, giving two point nine three seven, three point nine two seven. The bias gradient is one third, so b moves from minus five to minus five point zero three three. The violator's score falls from two to about one point eight three, so its y times score moves from minus two to about minus one point eight three: a slightly smaller violation. The first and third points did nothing."),
], legend=[(r"\lambda", "regularisation strength"), (r"\alpha", "learning rate"), (r"x_i,\ y_i", "point and label"), (r"\nabla_w L", "gradient of the loss")], size=44)
SCENES += [
    S(custom("The gradient-descent recipe", p_pegasos(0)),
      "Putting it into an algorithm. Step one: start from some w and b.", pause=0.3),
    S(custom("The gradient-descent recipe", p_pegasos(1)),
      "Step two: find the violators, the points whose y times score is below one.", pause=0.3),
    S(custom("The gradient-descent recipe", p_pegasos(2)),
      "Step three: the gradient is lambda w plus the average of minus y x over the violators.", pause=0.3),
    S(custom("The gradient-descent recipe", p_pegasos(3)),
      "Step four: take the step, subtracting the learning rate times the gradient.", pause=0.3),
    S(custom("The gradient-descent recipe", p_pegasos(4)),
      "Step five: repeat. As in video eleven, you can use a mini-batch or a single random example instead of the full data. Notice the term lambda w. It shrinks w a little at every step: this is weight decay, the same effect as in ridge regression."),
    S(custom("Hinge versus logistic versus 0-1", p_losses(0)),
      "Let us compare the losses. The 0-1 loss is the real error: one for a mistake and zero otherwise. It is flat almost everywhere, so its gradient is zero: gradient descent cannot learn from it. That is why we use surrogate losses.",
      chapter="Hinge versus logistic"),
    S(custom("Hinge versus logistic versus 0-1", p_losses(1)),
      "The hinge loss is a convex upper bound of the 0-1 loss. It is exactly zero when s is at least one, and a straight line otherwise."),
    S(custom("Hinge versus logistic versus 0-1", p_losses(2)),
      "The logistic loss, minus the log of the probability of the true class, is also a smooth upper bound, but it decreases forever: it gets close to zero but never reaches it."),
    S(custom("Hinge versus logistic versus 0-1", p_losses(3)),
      "In numbers, with the natural logarithm. At s equal one, logistic loss is zero point three one three; at s equal five, zero point zero zero six seven; at s equal ten, about four times ten to the minus five. Its pull on w, sigma of minus s, is tiny but never zero, while the hinge gives exactly zero from s equal one. This difference is the story behind the next question, from the lecturer's exam.",
      exam="Hinge vs logistic: far points (Q8a)"),
]

# ---------------- Chapter 7: Exam workshop and wrap-up ----------------
SCENES += [
    S(slide_image(EXA, 12, "2026 Moed A, Question 8 (6 points).", "Exam workshop: Moed A, Question 8", crop=(0.08, 0.355, 0.92, 0.62), zoom_box=(120, 220, W - 120, 1010)),
      "Important for the exam: The lecturer's 2026 Moed A, question eight, six points. A doctor trained two linear classifiers, logistic regression and hard SVM, on temperature and blood pressure. Part a, three points: a new patient with extreme measurements, very far from the decision boundary and deep inside one class, is added and both models are retrained. Which model does not change at all, or negligibly, and which probably shifts its boundary slightly? Part b is about accuracy on rare diseases, solved in video thirteen.",
      chapter="Exam workshop", exam=EXQ8),
    S(custom("Q8a: before and after", p_far(0)),
      "Let us solve part a with our own experiment. Before: both models trained on the original data. The green line is the SVM, with its band."),
    S(custom("Q8a: before and after", p_far(1)),
      "Now the new patient: far from the boundary, deep inside class plus one. He has a very large positive score and is on the correct side."),
    S(custom("Q8a: before and after", p_far(2)),
      "We retrain both. The SVM is unchanged: same w, same b, down to every digit. The logistic regression moved only slightly, by about two hundredths: so little that the two lines almost overlap on the picture. That matches the official answer.",
      exam=EXQ8),
]
SCENES += derivation_steps("Q8a: the model answer", [
    (r"\mathrm{Hard\ SVM:\ unchanged}", "the new point is outside the margin and correctly classified",
     "Here is the model answer, in four lines. Hard SVM does not change. Its boundary is determined only by the support vectors, the points nearest the line, on the margin."),
    (r"y\,(w\cdot x+b)\ \gg\ 1\ \Rightarrow\ \mathrm{constraint\ slack},\ \mathrm{hinge}=0", "a far, correctly classified point has hinge loss 0 and zero gradient",
     "A far point, correctly classified, has y times its score far above one. Its constraint has slack, its hinge loss is zero, and it never enters the optimization."),
    (r"\mathrm{Logistic:\ slight\ shift}", "its loss involves every point",
     "Logistic regression maximizes the likelihood over all the data. Even a far point contributes to the gradient: a little, but never exactly zero."),
    (r"\mathrm{weight\ of\ the\ point}=\sigma(-s)\ \approx\ \mathrm{tiny,\ but}\ >0", "so the boundary may move slightly to increase the confidence on that point",
     "The weight of that point is sigma of minus s. It is tiny, but not zero. So the logistic boundary may be pulled slightly toward the point, to increase its confidence. That is the official wording: may shift slightly."),
], legend=[(r"s", "y times the score of the new point"), (r"\sigma", "sigmoid"), (r"\mathrm{hinge}", "max(0, 1 - s)")], size=56, exam=EXQ8)
SCENES += [
    S(bullets("How to write the answer (about 3 points)", [
        "Hard SVM does not change: only the support vectors matter, and the new point is not one.",
        "Reason: far and correct means hinge loss 0 and a slack constraint.",
        "Logistic regression shifts slightly: every point has a (tiny) nonzero gradient weight sigma(-s).",
        "Caveat: this holds for a point outside the margin on the correct side. A far point on the WRONG side would change both."]),
      "How to write the answer. State the result: hard SVM does not change, logistic regression shifts slightly. Give the reason: for the SVM only the support vectors matter, and a far, correctly classified point has hinge loss zero; for logistic regression every point has a tiny but nonzero weight. For full marks add the caveat: this holds for a point outside the margin on the correct side, since a far point on the wrong side would change both models."),
    S(OLDLOSS := bullets("Older exams: which loss for subgradient descent?", [
        "Same question in three older exams:",
        "2018 Moed A, Q4: option (A) is minus the average of min(0, y<w,x>/2 - 5), i.e. the average of max(0, 5 - y<w,x>/2): a hinge with margin 10. Answer A.",
        "(B) the 0-1 loss and (D) squared error of the sign are piecewise constant: zero gradient. (C) has the wrong sign.",
        "2019 Moed A, Q10 (d): exp(1 - y<w,x>) is convex, decreasing in the margin and upper-bounds the 0-1 loss.",
        "Rule: a good surrogate DECREASES as the margin y(w.x) grows, is convex, and has useful subgradients."],
        note="Older exams, no official solutions: these are our answers (notes/exams_older.md)."),
      "The hinge loss also appears in older exams as a loss choice question. 2018 Moed A, question four: Yossi trains a linear classifier with subgradient descent. Option A is, after a sign change, the average of max of zero and five minus y times w dot x over two: a hinge loss. The 0-1 loss and the squared error of the sign are flat almost everywhere, so their gradient is zero, and option C has the wrong sign.",
      exam="Which loss for subgradient descent (older exams)"),
    S(OLDLOSS,
      "In 2019 Moed A, question ten, the exponential of one minus y times w dot x is a convex upper bound of the 0-1 loss that decreases with the margin, so it is the right choice. "
      "The rule is: pick the loss that decreases as the margin increases, is convex, and has useful subgradients. These are our solutions, not official ones.",
      exam="Which loss for subgradient descent (older exams)"),
]

# ---------------- Chapter: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "Margin: 2/||w|| full band, 1/||w|| half band: say which. Score 1 is NOT distance 1.",
        "Support vectors: only the points on the dashed lines. Big w = narrow band.",
        "SVM and logistic regression need not agree. SVM labels +1/-1; sign of b.",
        "Hinge loss is in score units; non-zero for correct points inside the margin.",
        "Only violators enter the data gradient; lambda w is always there.",
        "Large lambda: wide band, underfit. A far correct point costs SVM exactly 0."]),
      "Common mix-ups. One: the margin is two over the length of w for the full band and one over the length of w for the half band, so say which; a score of one on the dashed line is not distance one. "
      "Two: support vectors are only the points on the dashed lines, and a big w means a narrow band. Three: SVM and logistic regression do not necessarily agree. "
      "Four: the hinge loss is in score units, and non-zero for correct points inside the margin. Five: only violators enter the data part of the gradient, and lambda w is always there. "
      "Six: a large lambda means a wide band and underfitting, and a far correct point costs the SVM exactly zero.", chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Hard SVM: widest empty band, 2/||w||; minimize ||w||^2 subject to y_i (w.x_i + b) >= 1. Needs separable data; only the support vectors decide.",
        "Soft SVM: lambda/2 ||w||^2 + average hinge max(0, 1 - y s). Gradient lambda w + average of -y x over the violators.",
        "Lambda balances a wide band against violations.",
        "2026 Moed A Q8a: a far correct point leaves hard SVM unchanged and moves logistic regression a little."]),
      "Summary. The support vector machine picks the line with the widest empty band, two over the length of w wide, so we minimize the squared length of w with every point outside the band. That is hard SVM, it needs separable data, and only the support vectors decide the answer. "
      "Soft SVM adds the hinge loss, so a point may enter the band or even cross the line, but it pays. The loss is lambda over two times the squared length of w, plus the average hinge, and its gradient is lambda w plus the average of minus y x over the violating points, solved by gradient descent. Lambda balances a wide band against violations. "
      "And in the lecturer's question, a far correct point leaves hard SVM exactly unchanged but moves logistic regression a little."),
    S(bullets("Answer from memory before video 13", [
        "1. Derive the band width 2/||w|| in four lines. Write the hard SVM problem and explain why a far point does not change it.",
        "2. Temperatures 35, 37 healthy; 39, 41 sick: solve hard SVM by hand. Write the soft SVM loss and say what a large lambda does.",
        "3. w = (3, 4), b = -5, point (1, 1) with label -1: hinge loss and gradient contribution. Why does a far point not change hard SVM but slightly change logistic regression?"]),
      "Before video thirteen, answer from memory. One: derive the band width two over the length of w in four lines, write the hard SVM problem, and explain why a far point does not change it. "
      "Two: with healthy temperatures thirty-five and thirty-seven and sick ones thirty-nine and forty-one, solve hard SVM by hand, with the answer w one, b minus thirty-eight. Then write the soft SVM loss and say what a large lambda does. "
      "Three: with w equal three, four, b minus five, the point one, one and label minus one, the score is two, s is minus two, the loss is three, and the gradient contribution is one, one. And why does a far point not change hard SVM but slightly change logistic regression? Next video: how to judge a classifier, with precision, recall and ROC curves."),
]

QUESTIONS = [{'q': 'For a hard SVM with the score w.x + b, what is the width of the empty band between the two dashed lines w.x + b = +1 and w.x + b = '
       '-1?',
  'options': ['1 / ||w||', '2 / ||w||', '2 ||w||', '||w||^2'],
  'answer': 1,
  'explain': 'Walk along w/||w|| from one plane to the other: (lambda1 - lambda2)||w|| = 2, so the distance is 2/||w||. The distance from '
             'the middle line to one dashed line (the half band, "margin" in Recitation 6) is 1/||w||.',
  'exam': True},
 {'q': 'w = (6, 8) and b = 2 define the hyperplane of a hard SVM whose closest points have score exactly +1 and -1. What is the full width '
       'of the band?',
  'options': ['0.2', '0.4', '5', '10'],
  'answer': 0,
  'explain': '||w|| = sqrt(36 + 64) = 10, so 2/||w|| = 0.2. (The half band is 0.1.)'},
 {'q': 'In hard SVM, which training points can change the solution if you delete them?',
  'options': ['All points equally',
              'Only the support vectors (points on the dashed lines)',
              'Only points on the wrong side',
              'Only the closest point to the origin'],
  'answer': 1,
  'explain': 'Only support vectors determine the solution. Removing or adding points outside the margin leaves it unchanged (Recitation 6, '
             'slide 30). (Like 2022 Moed B, Q5 item 7: removing all non-support vectors from a hard SVM changes neither bias nor '
             'variance.)',
  'exam': True},
 {'q': 'Temperatures 35 and 37 are healthy (y = -1), 39 and 41 are sick (y = +1). What does hard SVM give?',
  'options': ['w = 1, b = -38, band width 2, support vectors 37 and 39',
              'w = 0.5, b = -19, band width 4, support vectors 35 and 41',
              'w = 2, b = -76, band width 1, support vectors 37 and 39',
              'w = 1, b = -36, band width 2, support vectors 35 and 37'],
  'answer': 0,
  'explain': 'The closest points 37 and 39 must satisfy 39w + b >= 1 and -(37w + b) >= 1. Adding gives 2w >= 2, so the smallest w is 1, '
             'then b = -38. Band = 2/||w|| = 2. w = 0.5 violates the constraints, w = 2 is allowed but not minimal.'},
 {'q': 'Which statement about SVM and logistic regression is correct?',
  'options': ['They always return exactly the same line',
              'Logistic regression keeps pulling on far, correctly classified points a little; hard SVM ignores them',
              'Hard SVM uses every point equally in its solution',
              'Logistic regression needs separable data, hard SVM does not'],
  'answer': 1,
  'explain': 'The logistic loss is never exactly 0, so every point has a small weight. Hard SVM depends only on the support vectors. They '
             'do not necessarily agree. (Like 2026 Moed A, Q8a.)',
  'exam': True},
 {'q': 'A far-away, correctly classified patient is added to the training set and a hard SVM is retrained. What happens to its line?',
  'options': ['It changes a lot',
              'It is unchanged: the point is not a support vector',
              'It always rotates slightly',
              'The SVM can no longer be trained'],
  'answer': 1,
  'explain': 'The new point has plenty of slack in its constraint y(w.x + b) >= 1, so the same (w, b) is still optimal. (Part of the lecturer '
             '2026 Moed A, Q8a.)',
  'exam': True},
 {'q': 'w = (3, 4), b = -5. The point (2, 1) has label y = -1. What is its hinge loss?',
  'options': ['0', '1', '4', '6'],
  'answer': 3,
  'explain': 'Score = 3*2 + 4*1 - 5 = 5, s = y * score = -5, hinge = max(0, 1 - (-5)) = 6. With label +1 the same point would have s = 5 '
             'and loss 0.'},
 {'q': 'A point has s = y(w.x + b) = -1.5. Which case is it, and what can you say about its hinge loss?',
  'options': ['Correct, outside the margin: loss 0',
              'Correct, inside the margin: loss between 0 and 1',
              'Wrong, inside the margin: loss between 1 and 2',
              'Wrong, beyond the margin: loss at least 2 (here 2.5)'],
  'answer': 3,
  'explain': 's <= -1 means wrong side and beyond the margin edge. The loss is 1 - s = 2.5, which is at least 2. (Recitation 6, slide 32.)',
  'exam': True},
 {'q': 'Which training points contribute to the data part of the soft-SVM gradient (not the lambda w term)?',
  'options': ['All points',
              'Only the points with y(w.x+b) below 1 (margin violators)',
              'Only misclassified points',
              'Only points with y(w.x+b) above 1'],
  'answer': 1,
  'explain': 'The hinge is flat (zero gradient) when s > 1, and a straight line with gradient -y x when s < 1. At s = 1 there is a kink: '
             'we pick a subgradient. Correct points inside the margin also contribute, not only misclassified ones.',
  'exam': True},
 {'q': 'What happens to the soft-SVM solution as lambda grows large?',
  'options': ['The band gets narrower and fewer violations are tolerated',
              'The band gets wider and more violations are tolerated (simpler model, underfitting risk)',
              'Nothing, lambda only affects the bias',
              'The loss becomes the 0-1 loss'],
  'answer': 1,
  'explain': 'lambda/2 ||w||^2 dominates, so ||w|| shrinks and the band 2/||w|| widens; violations become cheaper. Same bias-variance '
             'story as ridge.',
  'exam': True},
 {'q': 'Which loss is suitable for subgradient descent on a linear classifier? (a) average of max(0, 5 - y<w,x>/2) (b) average 0-1 loss '
       '(c) average of max(0, 5 + y<w,x>/2).',
  'options': ['(a) only', '(b) only', '(c) only', '(a) and (c)'],
  'answer': 0,
  'explain': '(Like 2018 Moed A, Q4, our solution.) (a) is a hinge: convex, decreasing in the margin. (b) is piecewise constant (zero '
             'gradient). (c) has the wrong sign: it penalises a large positive margin.',
  'exam': True},
 {'q': 'Derive the width of the band between w.x + b = 1 and w.x + b = -1, and state which of 1/||w|| and 2/||w|| is the margin.',
  'open': True,
  'explain': 'Take z = lambda w/||w||. On P1: lambda1||w|| + b = 1. On P2: lambda2||w|| + b = -1. Subtract: (lambda1 - lambda2)||w|| = 2, '
             'so the distance is |lambda1 - lambda2| = 2/||w||. The full band is 2/||w||; the distance from the middle line to a support '
             'vector is 1/||w|| (Recitation 6 calls that the margin). Always say which you mean.',
  'exam': True},
 {'q': 'In three or four sentences: why does adding a correctly classified point far outside the band not change the hard-SVM solution, '
       'and why is hard SVM not always usable?',
  'open': True,
  'explain': 'The hard-SVM problem is: minimise ||w||^2 subject to y_i(w.x_i + b) >= 1. A far, correct point already satisfies its '
             'constraint with slack, so the old optimum is still feasible and still optimal: only the support vectors (constraints with '
             'equality) decide. But hard SVM requires linearly separable data: if one noisy example lies inside the other class, no (w, b) '
             'satisfies all the constraints and there is no solution at all.',
  'exam': True},
 {'q': 'Write the soft-SVM loss, say what each of its two terms does, and what changing lambda does.',
  'open': True,
  'explain': 'L(w,b) = lambda/2 ||w||^2 + (1/n) sum_i max(0, 1 - y_i(w.x_i + b)). The first term (like ridge) keeps w small, which means a '
             'wide band 2/||w||. The second is the average hinge loss: 0 for points correctly classified outside the band, growing with '
             'the violation otherwise. Large lambda: wide band, many violations tolerated, simpler model (underfit). Small lambda: narrow '
             'band, few violations, flexible model (overfit risk). Soft SVM also works on separable data.',
  'exam': True}]

EXAM_FOCUS = ['Hard SVM: only the support vectors determine the solution. A far, correctly classified point does not change it (slack constraint, hinge '
 'loss 0), while logistic regression shifts slightly (2026 Moed A, Q8a).',
 'Margin: full band 2/||w|| (lecture 5), half band 1/||w|| (recitation 6). Derive 2/||w|| from the two planes w.x+b = +1 and -1, and know '
 'that a wide band means a small ||w||.',
 'Write hard SVM: min ||w||^2 subject to y_i(w.x_i+b) >= 1 for all i, say what each part means, and say when it has no solution (data not '
 'separable).',
 'Write soft SVM (lambda/2 ||w||^2 + average hinge), compute a hinge loss from a score and a label, know the four cases and the role of '
 'lambda (large: wide band, underfit; small: narrow band, overfit).',
 'Gradient of soft SVM: lambda w plus the average of -y x over the margin violators (subgradient at the kink). Older exams ask which loss '
 'suits subgradient descent: hinge or exponential, never the 0-1 loss.']

EXAM_PRACTICE = ['2026 Moed A, Question 8a: logistic regression versus hard SVM when a far-away patient is added (exams/IML_2026_Moed_A.pdf, '
 'page 12); official answer: exams/IML_2026_Moed_A_Answer.pdf, page 7. It is solved in this video.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed B, Question 5, item 7: effect on bias and '
 'variance of removing all non-support vectors in hard SVM; our answer: no change in both (exams/67577_2022_2_2_1.pdf, page 6).',
 'Secondary (older exam, no official solution; the key is ambiguous, see notes/exams_older.md): 2018 Moed B, Question 8: hard SVM needs '
 'separable data, so it fits only if the data is realizable by the feature map (exams/67577_2018_2_2_1.pdf, page 3).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2018 Moed A, Question 4: which loss to use for '
 'subgradient descent, answer A, a hinge with margin 10 (exams/67577_2018_2_1_1.pdf, page 2).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2018 Moed B, Question 4: loss for the Perceptron '
 'via subgradient descent with batch size 1, answer (a) max(0, -y<w,x>); the hinge (c) is the distractor (exams/67577_2018_2_2_1.pdf, page '
 '2).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 10: loss for subgradient '
 'descent, answer (d) exp(1 - y<w,x>) (exams/67577_2019_2_1_1.pdf, page 3).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed A, Question 6, items 5 and 6: can '
 'soft-SVM give a different rule after the training examples are permuted (we say no, if run to convergence; exams/67577_2022_2_1_1.pdf, '
 'page 5).']

RECITATION_PRACTICE = ['Recitation 6, slides 22-23: properties of a hyperplane. Show that (w, b) and (lambda w, lambda b) give the same plane, and compute the '
 'signed distance of a point.',
 'Recitation 6, slides 24-29: for three separating lines, read the band widths and say which one hard SVM picks (slide 29 asks the '
 'question without writing the answer).',
 'Recitation 6, slide 28 (hidden-slide proof): prove that the distance from H+ to H is 1/||w||, and reconcile it with 2/||w|| of lecture '
 '5, slide 25.',
 'Recitation 6, slide 30: explain with the support vectors why the solution for N = 60 and N = 120 points is the same line.',
 'Recitation 6, slide 31: soft SVM. Explain in words what the slack arrows xi_i and xi_j measure.',
 'Recitation 6, slide 32: fill in the four hinge cases (correct/wrong, inside/outside the margin) with a numeric example for w = (3, 4), b '
 '= -5.',
 'Lecture 5, slides 27-28: for w = (3,4), b = -5, lambda = 0.1 and points (2,1,+1), (1,1,-1), (1.5,0.5,+1) compute scores, hinge losses '
 'and the full gradient. Answer: (0.633, 0.733).',
 'Lecture 5, slide 29 checklist: say why gradient descent cannot run on the 0-1 loss, and compare the hinge and logistic losses for s = 1, '
 '5, 10.']

CHEATSHEET = ['Score z = w.x + b; distance of x to the plane = |z|/||w||; (w, b) and (cw, cb) give the same plane. Labels y = +1 or -1.',
 'Hard SVM: min ||w||^2 subject to y_i (w.x_i + b) >= 1 for all i. Needs separable data. Quadratic programming: not in the course.',
 'Outer planes w.x + b = +1 and -1: band width (full margin) = 2/||w||; centre-to-edge (half margin, recitation 6) = 1/||w||. Wide band = '
 'small ||w||.',
 'Derivation: z = lambda w/||w||; lambda1||w|| + b = 1, lambda2||w|| + b = -1; subtract: (lambda1 - lambda2)||w|| = 2.',
 'Support vectors = points exactly on the dashed lines (score +1 or -1). Only they determine hard SVM; add/remove far points: no change. '
 'Predict with sign(w.x + b) only.',
 'Why +-1: scaling (w, b) moves the dashed lines but not the plane; we scale until the closest points have score exactly +-1.',
 'SVM vs logistic regression: SVM cares only about the closest points; logistic regression is pulled a little by every point.',
 'Soft SVM: L = lambda/2 ||w||^2 + (1/n) sum max(0, 1 - y_i (w.x_i + b)). First term: wide band. Second: hinge loss for violations. Labels '
 '+1/-1.',
 'Hinge in score units, s = y(w.x+b): s >= 1 -> 0; 0<s<1 -> (0,1); -1<s<0 -> (1,2); s <= -1 -> >= 2. (Geometric distance = divide by '
 '||w||.)',
 'Gradient: grad_w L = lambda w + (1/n) sum -y_i x_i 1[y_i(w.x_i+b) <= 1]; grad_b = (1/n) sum -y_i 1[...]. Hinge kink at s = 1: '
 'subgradient. Update w <- w - alpha grad.',
 'Large lambda: wide band, more violations, underfit. Small lambda: narrow band, few violations, overfit risk.',
 '0-1 loss: flat, zero gradient. Hinge and logistic are convex surrogates (upper bounds). Good surrogate: convex, decreasing in the '
 'margin.',
 'Older exams (2018A Q4, 2018B Q4, 2019A Q10): which loss for subgradient descent: hinge-like or exp(1 - y<w,x>); not 0-1, not wrong sign.',
 'Solved by GD or SGD (as video 11). Quadratic programming for hard SVM: not in the course.']

FLASHCARDS = [{'front': 'Width of the SVM band between w.x+b = +1 and w.x+b = -1?',
  'back': '2/||w||. Derivation: z = lambda w/||w||, lambda1||w||+b = 1, lambda2||w||+b = -1, subtract: (lambda1-lambda2)||w|| = 2. Half '
          'band (centre to edge) = 1/||w|| (Recitation 6 calls it the margin).',
  'exam': True},
 {'front': 'State the hard-SVM optimisation problem.',
  'back': 'min over w,b of ||w||^2 subject to y_i (w.x_i + b) >= 1 for all i. Equivalent to maximising the margin. Needs linearly '
          'separable data. Solved by quadratic programming (not in the course).',
  'exam': True},
 {'front': 'What are support vectors?',
  'back': 'The training points exactly on the band edges (y(w.x+b) = 1). Only they determine the hard-SVM solution; points outside the '
          'band can be added or removed with no change.',
  'exam': True},
 {'front': '2026 Moed A Q8a: a far-away point is added. Which of hard SVM and logistic regression changes?',
  'back': 'Hard SVM: no change (the point is not a support vector, hinge loss 0). Logistic regression: shifts slightly (loss never exactly '
          '0, gradient weight sigma(-s) tiny but positive).',
  'exam': True},
 {'front': 'Distance of a point to the hyperplane, and why divide by ||w||?',
  'back': '|w.x + b| / ||w||. The score grows if you scale w; dividing by ||w|| removes the scale. Example: w = (3,4), b = -5, x = (2,1): '
          'score 5, distance 1.',
  'exam': False},
 {'front': 'A wide band means a ... w?', 'back': 'Small ||w||. Band = 2/||w||: w = (3,4) gives 0.4, w = (6,8) gives 0.2.', 'exam': True},
 {'front': 'Why plus and minus 1 in w.x+b = +-1?',
  'back': 'Only a choice of scale: multiplying (w, b) by c leaves the plane fixed but moves the lines where the score is +-1. We scale '
          'until the closest points have score +-1.',
  'exam': False},
 {'front': 'Hard SVM on temperatures 35, 37 (healthy) and 39, 41 (sick)?',
  'back': 'Constraints 39w+b >= 1 and -(37w+b) >= 1 give w >= 1, so w = 1, b = -38, band 2, support vectors 37 and 39.',
  'exam': False},
 {'front': 'Which points does a hard SVM use to classify a new example?',
  'back': 'Only the middle plane: sign(w.x + b). The outer planes w.x+b = +-1 are used only in training.',
  'exam': False},
 {'front': 'When does hard SVM have no solution?',
  'back': 'When the data is not linearly separable: no (w, b) satisfies y_i(w.x_i + b) >= 1 for every i; one bad example ruins it. Soft '
          'SVM fixes this.',
  'exam': False},
 {'front': 'Soft-SVM loss?',
  'back': 'L(w,b) = lambda/2 ||w||^2 + (1/n) sum max(0, 1 - y_i(w.x_i + b)). First term: wide band. Second: hinge loss for violations. '
          'lambda balances them.',
  'exam': True},
 {'front': 'Hinge loss: four cases in terms of s = y(w.x+b)?',
  'back': 's >= 1: 0. 0 < s < 1: between 0 and 1 (correct, inside margin). -1 < s < 0: between 1 and 2 (wrong, inside margin). s <= -1: at '
          'least 2.',
  'exam': True},
 {'front': 'Gradient of the soft-SVM loss wrt w?',
  'back': 'lambda w + (1/n) sum over i of (-y_i x_i) times the indicator 1[y_i(w.x_i+b) <= 1]. Only margin violators contribute. '
          'Subgradient at the kink s = 1. grad_b = (1/n) sum -y_i 1[...].',
  'exam': True},
 {'front': 'Effect of a large lambda in soft SVM?',
  'back': 'Small ||w||, wide band, more violations tolerated: simpler model, risk of underfitting. Small lambda: narrow band, few '
          'violations, risk of overfitting.',
  'exam': True},
 {'front': 'Worked hinge numbers for w = (3,4), b = -5?',
  'back': '||w|| = 5, band 2/5 = 0.4. Point (2,1), score 5: y=+1 gives hinge 0; y=-1 gives 6. Score 0.4 with y=+1 gives 0.6. Score -0.5 '
          'with y=+1 gives 1.5.',
  'exam': False},
 {'front': 'One gradient step, w = (3,4), b = -5, lambda = alpha = 0.1, points (2,1,+1), (1,1,-1), (1.5,0.5,+1)?',
  'back': 'Scores 5, 2, 1.5; y*score 5, -2, 1.5; only point 2 violates. grad_w = (0.3,0.4) + (1/3)(1,1) = (0.633, 0.733); w = (2.937, '
          '3.927); b = -5.033.',
  'exam': False},
 {'front': 'Hinge versus logistic loss for a far correct point?',
  'back': 'Hinge: exactly 0 from s = 1 on (no gradient). Logistic: ln(1 + e^-s) shrinks but never reaches 0 (s = 10: 4.5e-5), so it keeps '
          'a tiny pull.',
  'exam': True},
 {'front': 'Why can gradient descent not use the 0-1 loss?',
  'back': 'It is flat almost everywhere: the gradient is zero, so no step is possible. Use a surrogate: hinge or logistic.',
  'exam': False},
 {'front': 'Which of these is a good loss for subgradient descent: 0-1, hinge, exp(1 - y<w,x>)?',
  'back': 'Hinge and exp(1 - y<w,x>): convex, decrease with the margin, useful subgradients. The 0-1 loss is flat almost everywhere (zero '
          'gradient). (Older exams: 2018A Q4, 2019A Q10.)',
  'exam': True},
 {'front': 'Is soft SVM only for non-separable data?',
  'back': 'No. It also works when the data is separable; lambda then trades a wider band for a few tolerated violations.',
  'exam': False}]
