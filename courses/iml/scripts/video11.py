from engine import *
import math
from PIL import Image, ImageDraw

L5 = "Lecturs/iml_2026_27_week05_student.pdf"
R6 = "Recitations/Recitation 6.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"
VIDEO = {
    "id": "v11-logistic-softmax-sgd",
    "number": 11,
    "lecture": 5,
    "lecture_title": "Logistic regression, softmax and SGD",
    "title": "Logistic regression, softmax and stochastic gradient descent",
    "subtitle": "Why not count mistakes, score and distance, the sigmoid and cross-entropy, many classes, the gradient p minus y, ridge classification, SGD and mini-batches, and the lecturer's exam questions",
    "source": "Week 5",
    "recitation": "Recitation 5 (SGD), Recitation 6 (logistic regression, softmax), Recitation 7 (softmax gradient)",
}

PANEL = PANEL2
S = Scene
C1, C0 = CYAN, PINK        # sick = cyan, healthy = pink in every diagram of this video

# ======================================================================
# generic helpers
# ======================================================================
def sig(s):
    return 1.0 / (1.0 + math.exp(-s))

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

def pt(d, c, color=INK, r=13, ring=False, ringcolor=None):
    x, y = c
    if ring:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=(ringcolor or color), width=4)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=color)

def patient(d, c, sick, r=18):
    """sick = cyan filled disc, healthy = pink ring."""
    x, y = c
    if sick:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)

class Ax:
    """A plot area: maths coordinates -> pixels."""
    def __init__(s, rect, xr, yr):
        s.r, s.xr, s.yr = rect, xr, yr
    def mp(s, x, y):
        r = s.r
        return (r[0] + (x - s.xr[0]) / (s.xr[1] - s.xr[0]) * (r[2] - r[0]),
                r[3] - (y - s.yr[0]) / (s.yr[1] - s.yr[0]) * (r[3] - r[1]))
    def frame(s, d, xticks=(), yticks=(), xlabel="", ylabel="", grid=True, fs=26, xfmt=str, yfmt=str):
        r = s.r
        d.rounded_rectangle(r, radius=14, fill=PANEL, outline=EDGE, width=2)
        for t in xticks:
            x, _ = s.mp(t, s.yr[0])
            if grid: d.line([(x, r[1]), (x, r[3])], fill=EDGE, width=1)
            d.line([(x, r[3]), (x, r[3] + 8)], fill=GREY, width=3)
            center_text(d, x, r[3] + 30, xfmt(t), fs, GREY)
        for t in yticks:
            _, y = s.mp(s.xr[0], t)
            if grid: d.line([(r[0], y), (r[2], y)], fill=EDGE, width=1)
            d.line([(r[0] - 8, y), (r[0], y)], fill=GREY, width=3)
            d.text((r[0] - 14 - d.textlength(yfmt(t), font=font(fs)), y - fs * 0.65), yfmt(t), font=font(fs), fill=GREY)
        if xlabel: center_text(d, (r[0] + r[2]) / 2, r[3] + 68, xlabel, 28, GREY)
        if ylabel: d.text((r[0] + 14, r[1] + 8), ylabel, font=font(26, italic=True), fill=GREY)

def curve(d, ax, f, x0, x1, color=CYAN, width=6, n=260):
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append(ax.mp(x, f(x)))
    d.line(pts, fill=color, width=width, joint="curve")

# ---- a 2-D plane for the hyperplane pictures ----
class Pl:
    def __init__(s, rect=(100, 190, 1060, 950), sc=220, ox=-0.6, oy=-0.7):
        s.r, s.sc, s.ox, s.oy = rect, sc, ox, oy
        s.W = (rect[2] - rect[0]) / sc
        s.H = (rect[3] - rect[1]) / sc
    def mp(s, p):
        return (s.r[0] + (p[0] - s.ox) * s.sc, s.r[3] - (p[1] - s.oy) * s.sc)
    def poly(s):
        return [(s.ox, s.oy), (s.ox + s.W, s.oy), (s.ox + s.W, s.oy + s.H), (s.ox, s.oy + s.H)]
    def panel(s, d):
        d.rounded_rectangle(s.r, radius=16, fill=PANEL, outline=EDGE, width=2)
    def axes(s, d, fs=24):
        for v in (0, 1, 2, 3):
            a = s.mp((v, s.oy)); d.line([(a[0], s.r[3]), (a[0], s.r[3] - 12)], fill=GREY, width=3)
            center_text(d, a[0], s.r[3] - 30, str(v), fs, GREY)
        for v in (0, 1, 2):
            a = s.mp((s.ox, v)); d.line([(s.r[0], a[1]), (s.r[0] + 12, a[1])], fill=GREY, width=3)
            d.text((s.r[0] + 18, a[1] - 16), str(v), font=font(fs), fill=GREY)
        d.text((s.r[2] - 70, s.r[3] - 62), "x1", font=font(28, italic=True), fill=GREY)
        d.text((s.r[0] + 40, s.r[1] + 8), "x2", font=font(28, italic=True), fill=GREY)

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

def region(d, pl, w, b, positive, fill):
    poly = clip_poly(pl.poly(), (lambda p: score(w, b, p)) if positive else (lambda p: -score(w, b, p)))
    if len(poly) >= 3: d.polygon([pl.mp(p) for p in poly], fill=fill)

def hline(d, pl, w, b, color=ORANGE, width=6):
    poly = pl.poly(); pts = []
    for i in range(4):
        P, Q = poly[i], poly[(i + 1) % 4]
        fp, fq = score(w, b, P), score(w, b, Q)
        if fp * fq < 0:
            t = fp / (fp - fq)
            pts.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    if len(pts) >= 2:
        d.line([pl.mp(pts[0]), pl.mp(pts[1])], fill=color, width=width)

def foot(w, b, p):
    n2 = w[0] ** 2 + w[1] ** 2
    t = score(w, b, p) / n2
    return (p[0] - t * w[0], p[1] - t * w[1])

# ======================================================================
# diagrams
# ======================================================================
def p_where(step=0):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 290
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 215, "we are here", 28, ORANGE, True)
        cards = [("Video 9 and 10", "Linear models, gradient descent, ridge regression: predict a NUMBER with the squared loss.", CYAN),
                 ("This video", "Classification: a score, a probability, a loss we CAN train, many classes and SGD.", ORANGE),
                 ("Next: video 12", "The support vector machine.", TEAL)]
        for i, (t, s, c) in enumerate(cards):
            x = 100 + i * 600
            box(d, (x, 430, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 455), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 540), s, 38, INK, maxw=500)
    return p

def p_stairs(step):
    """analogy: a flat staircase has no slope; a smooth bowl does."""
    def p(d, im):
        box(d, (100, 230, 930, 880), "", fill=CARD, outline=PINK, width=4)
        d.text((140, 250), "Counting mistakes: a staircase", font=font(40, True), fill=PINK)
        # staircase
        pts = [(160, 700), (420, 700), (420, 560), (760, 560)]
        d.line([(160, 700), (420, 700)], fill=PINK, width=8)
        d.line([(420, 700), (420, 560)], fill=PINK, width=3)
        d.line([(420, 560), (880, 560)], fill=PINK, width=8)
        pt(d, (320, 672), INK, 26)
        center_text(d, 320, 760, "ball on a flat step", 30, GREY)
        center_text(d, 640, 500, "flat here too", 30, GREY)
        text_block(d, (140, 790), "No slope anywhere: the ball cannot tell which way to roll.", 32, INK, maxw=760)
        if step >= 1:
            box(d, (990, 230, 1820, 880), "", fill=CARD, outline=TEAL, width=4)
            d.text((1030, 250), "A probability-based loss: a bowl", font=font(40, True), fill=TEAL)
            pts = [(1060 + i * 5, 450 + 270 * (1 - ((i - 70) / 70.0) ** 2)) for i in range(141)]
            d.line(pts, fill=TEAL, width=8, joint="curve")
            pt(d, (1160, pts[20][1] - 28), INK, 26)
            arrow(d, (1190, pts[20][1] - 10), (1290, pts[34][1] - 24), TEAL, 6, 20)
            text_block(d, (1030, 790), "Always a slope: the ball knows where downhill is.", 32, INK, maxw=760)
    return p

def p_patient(step):
    def p(d, im):
        ax = Ax((190, 250, 1130, 800), (-2.2, 2.2), (-0.3, 1.45))
        ax.frame(d, [-2, -1, 0, 1, 2], [0, 1], "weight  w", "loss of the patient", fs=28)
        if step >= 1:
            a, b = ax.mp(-2.2, -0.3), ax.mp(0, -0.3)
            d.rectangle([a[0], ax.r[3] - 14, b[0], ax.r[3]], fill=C0)
            a, b = ax.mp(0, -0.3), ax.mp(2.2, -0.3)
            d.rectangle([a[0], ax.r[3] - 14, b[0], ax.r[3]], fill=C1)
            center_text(d, ax.mp(-1.1, 0)[0], ax.r[3] - 60, "predict healthy (wrong)", 28, PINK, True)
            center_text(d, ax.mp(1.1, 0)[0], ax.r[3] - 60, "predict sick (right)", 28, CYAN, True)
        if step >= 2:
            a, b = ax.mp(-2.2, 1), ax.mp(0, 1)
            d.line([a, b], fill=ORANGE, width=8)
            pt(d, b, ORANGE, 11, True)
            a, b = ax.mp(0, 0), ax.mp(2.2, 0)
            d.line([a, b], fill=ORANGE, width=8)
            pt(d, a, ORANGE, 11, True)
        if step >= 3:
            dashed(d, ax.mp(0, 0.05), ax.mp(0, 0.95), GREY, 3)
            center_text(d, ax.mp(0, 0.5)[0] + 130, ax.mp(0, 0.5)[1], "jump: no slope at all", 28, GREY, True)
            center_text(d, ax.mp(-1.2, 1)[0], ax.mp(-1.2, 1)[1] - 40, "slope 0", 30, RED, True)
            center_text(d, ax.mp(1.2, 0)[0], ax.mp(1.2, 0)[1] - 40, "slope 0", 30, RED, True)
        if step >= 4:
            c = ax.mp(-1, 1)
            pt(d, c, INK, 15)
            center_text(d, c[0] - 20, c[1] - 90, "start: w = -1", 30, INK, True)
        if step >= 5:
            c = ax.mp(-1, 1)
            arrow(d, (c[0] + 18, c[1] + 40), (c[0] + 120, c[1] + 40), RED, 6, 20)
            text_block(d, (c[0] - 100, c[1] + 70), "step = alpha x 0 = 0", 32, RED, True, maxw=520)
        # right side text
        x = 1190
        text_block(d, (x, 250), "One patient: temperature feature x = 2.\nTrue label: sick, y = +1.", 36, INK, maxw=640)
        if step >= 1:
            text_block(d, (x, 400), "Rule: predict sick when  w times x  is above 0. Since x = 2, that means w above 0.", 34, GREY, maxw=640)
        if step >= 2:
            text_block(d, (x, 560), "Loss: 1 for a mistake, 0 for a correct answer. A step function of w.", 34, ORANGE, maxw=640)
        if step >= 5:
            box(d, (x, 740, W - 100, 860), "Stuck forever at the wrong answer.", fill=PALE_RE, outline=RED, size=34, color=RED, bold=True)
    return p

def p_border(step):
    def p(d, im):
        pl = Pl((100, 200, 1060, 940), sc=200, ox=-0.6, oy=-0.7)
        pl.panel(d)
        w, b = (3, 4), -5
        region(d, pl, w, b, True, PALE_RE); region(d, pl, w, b, False, PALE_TE)
        hline(d, pl, w, b, ORANGE, 6)
        center_text(d, pl.mp((1.1, 2.3))[0], pl.mp((1.1, 2.3))[1], "sick land", 36, PINK, True)
        center_text(d, pl.mp((0.2, 0.0))[0], pl.mp((0.2, 0.0))[1], "healthy land", 36, TEAL, True)
        near, far = (1.2, 0.95), (2.7, 2.1)
        patient(d, pl.mp(near), True, 18); patient(d, pl.mp(far), True, 18)
        if step >= 1:
            f1 = foot(w, b, near); f2 = foot(w, b, far)
            dashed(d, pl.mp(near), pl.mp(f1), INK, 4); dashed(d, pl.mp(far), pl.mp(f2), INK, 4)
            d.text((pl.mp(near)[0] + 18, pl.mp(near)[1] - 8), "near", font=font(30, True), fill=INK)
            d.text((pl.mp(far)[0] - 70, pl.mp(far)[1] + 26), "far", font=font(30, True), fill=INK)
        x = 1110
        text_block(d, (x, 240), "Think of the plane as a BORDER between two countries.", 34, INK, maxw=720)
        if step >= 1:
            text_block(d, (x, 350), "A patient right next to the border: a tiny measurement error and he is in the other country. We should be unsure.", 32, GREY, maxw=720)
            text_block(d, (x, 590), "A patient deep inside: even a big error does not change the country. We can be confident.", 32, CYAN, maxw=720)
            text_block(d, (x, 780), "Distance from the border = how sure we are.", 34, ORANGE, True, maxw=720)
    return p

def p_plane(step):
    """the lecture example 3 x1 + 4 x2 - 5 = 0 with the point (2,1)."""
    def p(d, im):
        pl = Pl((100, 190, 1060, 950), sc=220, ox=-0.6, oy=-0.7)
        pl.panel(d)
        w, b = (3, 4), -5
        region(d, pl, w, b, True, PALE_RE); region(d, pl, w, b, False, PALE_TE)
        hline(d, pl, w, b, ORANGE, 6)
        pl.axes(d)
        o = pl.mp((0, 0)); pt(d, o, GREY, 7)
        x = (2, 1)
        a = pl.mp((0.9, 0.6)); bb = pl.mp((0.9 + 0.6 * 0.9, 0.6 + 0.8 * 0.9))
        if step >= 1:
            arrow(d, a, bb, CYAN, 6, 22)
            d.text((bb[0] + 12, bb[1] - 30), "w = (3, 4)", font=font(32, True), fill=CYAN)
        center_text(d, pl.mp((2.55, 2.1))[0], pl.mp((2.55, 2.1))[1], "sick side\n(positive score)", 30, PINK, True)
        center_text(d, pl.mp((0.2, 0.2))[0] + 20, pl.mp((0.2, 0.2))[1] - 10, "healthy side\n(negative score)", 30, TEAL, True)
        if step >= 2:
            f = foot(w, b, x)
            dashed(d, pl.mp(x), pl.mp(f), INK, 4)
            patient(d, pl.mp(x), True, 16)
            pt(d, pl.mp(f), INK, 10, True)
            d.text((pl.mp(x)[0] + 22, pl.mp(x)[1] - 14), "x = (2, 1)", font=font(32, True), fill=INK)
            d.text((pl.mp(f)[0] + 26, pl.mp(f)[1] + 10), "nearest point (1.4, 0.2)", font=font(28), fill=INK)
        tx = 1110
        text_block(d, (tx, 230), "The line  3 x1 + 4 x2 - 5 = 0  is the border. Everything is measured against it.", 34, INK, maxw=720)
        if step >= 1:
            text_block(d, (tx, 400), "w = (3, 4) points straight away from the line, toward the sick side. It is perpendicular to the line.", 34, CYAN, maxw=720)
        if step >= 2:
            text_block(d, (tx, 620), "Score of x = (2, 1):  3 times 2 plus 4 times 1 minus 5 = 5.  Positive, so sick side.", 34, INK, maxw=720)
            text_block(d, (tx, 800), "Its true distance to the line is 1, not 5. The score is not the distance yet.", 34, ORANGE, True, maxw=720)
    return p

def p_double(step):
    def p(d, im):
        pl = Pl((100, 190, 1060, 950), sc=220, ox=-0.6, oy=-0.7)
        pl.panel(d)
        region(d, pl, (3, 4), -5, True, PALE_RE); region(d, pl, (3, 4), -5, False, PALE_TE)
        hline(d, pl, (3, 4), -5, ORANGE, 6)
        pl.axes(d)
        x = (2, 1); f = foot((3, 4), -5, x)
        dashed(d, pl.mp(x), pl.mp(f), INK, 4)
        patient(d, pl.mp(x), True, 16); pt(d, pl.mp(f), INK, 10, True)
        a = pl.mp((0.9, 0.6)); bb = pl.mp((0.9 + 0.6 * 0.9, 0.6 + 0.8 * 0.9))
        arrow(d, a, bb, CYAN, 6, 22)
        if step >= 1:
            bb2 = pl.mp((0.9 + 0.6 * 1.8, 0.6 + 0.8 * 1.8))
            arrow(d, a, bb2, PINK, 6, 22)
            d.text((bb2[0] + 10, bb2[1] - 30), "2w", font=font(32, True), fill=PINK)
        x0 = 1110
        box(d, (x0, 230, W - 100, 400), "w = (3, 4), b = -5\nscore 5,  length of w = 5,  distance = 5/5 = 1", fill=CARD, outline=CYAN, size=32)
        if step >= 1:
            box(d, (x0, 440, W - 100, 610), "2w = (6, 8), 2b = -10\nscore 10,  length of 2w = 10,  distance = 10/10 = 1", fill=PALE_RE, outline=PINK, size=32)
            text_block(d, (x0, 660), "Same line. Same distance. The score doubled, so the score is not a distance. The score is PROPORTIONAL to the distance.", 34, INK, maxw=720)
    return p

def p_sigmoid(step):
    def p(d, im):
        ax = Ax((190, 230, 1180, 800), (-6.5, 6.5), (-0.05, 1.08))
        ax.frame(d, [-6, -4, -2, 0, 2, 4, 6], [0, 0.5, 1], "score  s  (any number)", "probability", fs=26, yfmt=lambda v: ("%g" % v))
        curve(d, ax, sig, -6.5, 6.5, CYAN, 7)
        if step >= 1:
            c = ax.mp(0, 0.5)
            pt(d, c, ORANGE, 13)
            dashed(d, (ax.r[0], c[1]), c, ORANGE, 3); dashed(d, ax.mp(0, -0.05), c, ORANGE, 3)
            d.text((c[0] + 24, c[1] + 18), "s = 0: exactly 0.5", font=font(30, True), fill=ORANGE)
        if step >= 2:
            d.text((ax.mp(1.6, 0.66)[0], ax.mp(1.6, 0.66)[1]), "toward 1, never reaches", font=font(28), fill=GREEN)
            d.text((ax.mp(-6.3, 0.05)[0] + 10, ax.mp(-6.3, 0.05)[1] - 62), "toward 0, never reaches", font=font(28), fill=GREEN)
        if step >= 3:
            for s_ in (-2, 2):
                c = ax.mp(s_, sig(s_)); pt(d, c, INK, 11)
            d.text((ax.mp(2, sig(2))[0] + 20, ax.mp(2, sig(2))[1] + 12), "s = 2: 0.88", font=font(28, True), fill=INK)
            d.text((ax.mp(-2, sig(-2))[0] + 22, ax.mp(-2, sig(-2))[1] + 6), "s = -2: 0.12", font=font(28, True), fill=INK)
        x = 1250
        text_block(d, (x, 240), "Input: any number, from minus infinity to plus infinity.", 34, INK, maxw=580)
        text_block(d, (x, 400), "Output: always between 0 and 1, so it can be read as a probability.", 34, CYAN, maxw=580)
        if step >= 1:
            text_block(d, (x, 600), "Smooth S shape: no jumps, so there is a slope everywhere.", 34, ORANGE, maxw=580)
    return p

def p_fever(step):
    def p(d, im):
        ax = Ax((190, 230, 1180, 800), (34, 42), (-0.02, 1.05))
        ax.frame(d, [34, 36, 38, 40, 42], [0, 0.5, 1], "temperature  t  (degrees Celsius)", "p(sick)", fs=26, yfmt=lambda v: ("%g" % v))
        dashed(d, ax.mp(38, 0), ax.mp(38, 1.0), GREY, 3)
        dashed(d, ax.mp(34, 0.5), ax.mp(42, 0.5), GREY, 3)
        if step >= 1:
            curve(d, ax, lambda t: sig(t - 38), 34, 42, CYAN, 7)
        if step >= 2:
            for t in (37, 38, 39, 41):
                c = ax.mp(t, sig(t - 38)); pt(d, c, RED, 12)
            for t, dx, dy in ((37, -140, -20), (38, 18, 18), (39, 18, 16), (41, -50, -62)):
                c = ax.mp(t, sig(t - 38))
                d.text((c[0] + dx, c[1] + dy), f"{sig(t - 38):.2f}", font=font(30, True), fill=INK)
        if step >= 3:
            curve(d, ax, lambda t: sig(2 * (t - 38)), 34, 42, GREEN, 6)
            c = ax.mp(39, sig(2)); pt(d, c, GREEN, 12)
            d.text((c[0] - 110, c[1] - 50), "0.88", font=font(30, True), fill=GREEN)
        x = 1250
        text_block(d, (x, 240), "Score:  z = t - 38.\nThat is  w = 1,  b = -38.", 36, INK, maxw=580)
        if step >= 1:
            text_block(d, (x, 420), "Blue: probability of sick, p = sigmoid of z.", 34, CYAN, maxw=580)
        if step >= 3:
            text_block(d, (x, 600), "Green: w = 2, so z = 2(t - 38). Steeper and more confident, but the 50 percent point is still at 38.", 34, GREEN, maxw=580)
    return p

def p_bce(step):
    def p(d, im):
        ax = Ax((190, 230, 1180, 810), (0, 1.0), (0, 3.4))
        ax.frame(d, [0, 0.25, 0.5, 0.75, 1], [0, 1, 2, 3], "probability the model gave to the TRUE class", "", fs=26, xfmt=lambda v: ("%g" % v))
        d.text((ax.r[0] + 130, ax.r[1] + 10), "loss", font=font(26, italic=True), fill=GREY)
        curve(d, ax, lambda p_: -math.log(p_), 0.037, 1.0, ORANGE, 7)
        if step >= 1:
            for p_, lab, dx, dy in ((0.95, "0.05", -20, -60), (0.5, "0.69", 20, -50), (0.05, "3.0", 24, -10)):
                c = ax.mp(p_, -math.log(p_)); pt(d, c, INK, 12)
                d.text((c[0] + dx, c[1] + dy), lab, font=font(30, True), fill=INK)
        if step >= 2:
            for p_, lab, col, dx, dy in ((0.73, "sick: 0.31", C1, 20, -70), (0.27, "healthy: 1.31", C0, 26, -20)):
                c = ax.mp(p_, -math.log(p_)); pt(d, c, col, 14)
                d.text((c[0] + dx, c[1] + dy), lab, font=font(30, True), fill=col)
        x = 1250
        text_block(d, (x, 240), "Loss  =  minus the natural log of the probability given to the TRUE class.", 34, INK, maxw=580)
        if step >= 1:
            text_block(d, (x, 470), "High probability on the truth: loss near 0. Low probability: the loss shoots up toward infinity.", 34, ORANGE, maxw=580)
        if step >= 2:
            text_block(d, (x, 720), "Same patient score 0.73 for sick: loss 0.31 if he is sick, 1.31 if he is healthy.", 32, GREY, maxw=580)
    return p

SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is lecture five, video eleven: logistic regression, softmax, and stochastic gradient descent. Until now, linear models predicted a number. Today they answer a yes or no question, is this patient sick or healthy, and, better, they say how sure they are. We also handle many classes, derive the wonderfully simple gradient of the cross-entropy loss, learn mini-batches, and solve the lecturer's Moed B questions seven and twelve, sixteen points on one exam.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "Our patient has a temperature. Is he sick or healthy?",
        "A rule 'above 38 means sick' answers yes or no. But a patient at 38.1 and one at 41 are not equally clear cases.",
        "Can the model say: 'I am 73 percent sure he is sick'?",
        "  Yes. That is logistic regression: a score, turned into a probability, trained with a loss we can run gradient descent on."]),
      "Here is the question for today. A rule like above thirty-eight means sick answers yes or no, but a patient at thirty-eight point one is very different from one at forty-one. We want the model to say how sure it is: seventy-three percent sick, for example. That is logistic regression: a score, turned into a probability, trained with a loss that gradient descent can use. With three diagnoses, can a model output three probabilities that add up to one? And with a million patients, must every step read all of them? The answers: softmax, and stochastic gradient descent."),
    S(custom("Where we are", p_where()),
      "Where are we? In the linear block of the course. In videos nine and ten we predicted numbers with the squared loss. Now we go back to classification. Video twelve is the support vector machine. Our running example is still the patient with a temperature."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/4): the linear score", [
        "A patient is a vector x of features, for example the temperature and the blood pressure.",
        "A linear model has weights w, one per feature, and a bias b.",
        "Score:  w . x + b  = w1 x1 + w2 x2 + ... + b. Just a weighted sum, one number.",
        "The bias trick: add a constant feature 1 to x, and the bias becomes one more weight."],
        note="The score is any real number: negative, zero, or positive."),
      "Four ideas before we start. First, the linear score. A patient is a vector x of features. A linear model has one weight per feature, w, and a bias, b. The score is the weighted sum plus b: a single number. Add a constant feature one to x, and the bias becomes one more weight. That is the bias trick.",
      chapter="What you need first"),
    S(bullets("What you need first (2/4): loss, risk and gradient descent", [
        "A loss measures how wrong one prediction is. The risk is the average loss over the training set.",
        "Learning = choosing the weights w with the smallest risk.",
        "Gradient descent: take a small step against the slope, w <- w - alpha x gradient.",
        "The learning rate alpha says how big the step is. The gradient says which way is uphill.",
        "For regression we used the squared loss. Today: a loss for classification."]),
      "Second, losses. A loss measures how wrong one prediction is, and the risk is the average loss over the training set. We minimize the risk by gradient descent: w becomes w minus alpha times the gradient. The gradient is the slope, and alpha is the step size."),
]
SCENES += derivation_steps("Gradient descent in numbers", [
    (r"L(w)=(w-3)^2,\qquad \frac{dL}{dw}=2\,(w-3)", "a toy loss with its minimum at w = 3, and its slope",
     "A tiny example. The loss is w minus three, squared, with its minimum at three. Its slope is two times w minus three."),
    (r"w_0=0:\qquad \frac{dL}{dw}=2(0-3)=-6", "negative slope: the loss goes down when w goes UP",
     "At w equal to zero the slope is minus six. A negative slope means the loss goes down when w goes up."),
    (r"w_1=w_0-\alpha\cdot(-6)=0-0.1\cdot(-6)=0.6", "with learning rate alpha = 0.1: a step in the right direction",
     "With alpha zero point one, the new w is zero point six. We moved toward three. Remember: no slope, no step. That is what goes wrong next."),
], legend=[(r"L", "the loss"), (r"w", "the weight we tune"), (r"\alpha", "learning rate (step size)"), (r"\frac{dL}{dw}", "slope of the loss")], size=64)
SCENES += [
    S(bullets("What you need first (3/4): the natural logarithm", [
        "e is about 2.718. The function e^x grows fast and is always positive.",
        "ln is its inverse: ln(e^x) = x. So ln(1) = 0 and ln(e) = 1.",
        "For numbers between 0 and 1, ln is NEGATIVE: ln(0.5) = -0.69, ln(0.1) = -2.30, ln(0.01) = -4.6.",
        "So minus ln of a probability is a positive number: 0 for probability 1, and bigger and bigger as the probability goes to 0.",
        "In the lecture 'log' means the natural log, ln. Python's np.log is also ln."]),
      "Third, the natural logarithm. The number e is about two point seven one eight. The natural log, ln, is the inverse of e to the power x, so ln of one is zero. For numbers between zero and one the log is negative: ln of zero point five is minus zero point six nine, and ln of zero point one is minus two point three. So minus ln of a probability is positive: zero for probability one, growing as the probability falls to zero. In the lecture, log means this natural log."),
    S(bullets("What you need first (4/4): probabilities and label conventions", [
        "A probability is a number between 0 and 1. For two classes, p(sick) + p(healthy) = 1.",
        "Careful, the lecture changes the labels: y in {-1, +1} for the 0-1 loss and for SVM (video 12).",
        "  y in {0, 1} for logistic regression: 1 = sick (or spam), 0 = healthy (or ham).",
        "Always check which convention a formula uses."]),
      "Fourth, labels. The lecture uses two conventions: minus one and plus one for the zero-one loss and the support vector machine, and zero and one for logistic regression. One means sick. Always check which convention a formula uses. And for two classes, the two probabilities add up to one."),
]

# ---------------- Chapter 3: Why not count mistakes? ----------------
EXQ_01 = "Old exams: which loss can gradient methods train?"
SCENES += [
    S(custom("Why not just count mistakes?", p_stairs(0)),
      "Let's start with a question. For classification, the most natural loss is to count mistakes: one for a mistake, zero for a correct answer. Why not train on that? "
      "Picture a ball on a staircase. On a flat step, there is no slope. The ball cannot tell which way to roll. Counting mistakes gives exactly such a staircase.",
      chapter="Why not count mistakes?"),
    S(custom("Why not just count mistakes?", p_stairs(1)),
      "What we want instead is a bowl: a loss that changes smoothly, so that at every point there is a slope, and gradient descent knows where downhill is. Today's goal is to build such a loss for classification."),
]
SCENES += derivation_steps("The 0-1 loss", [
    (r"\ell_{01}(w,x,y)=\mathbf{1}\,[\,y\,(w\cdot x)<0\,]", "labels y = -1 or +1; the loss is 1 for a mistake and 0 for a correct answer",
     "Here is the zero-one loss for one example, with labels minus one and plus one. The bold one is an indicator: one when the statement inside is true, zero otherwise. The model predicts the sign of w dot x, so a mistake means the sign differs from y, which is exactly when y times w dot x is negative."),
    (r"y=+1,\ w\cdot x=2:\quad y\,(w\cdot x)=2>0\ \Rightarrow\ \ell_{01}=0", "a sick patient with a positive score: correct, loss 0",
     "A number. A sick patient, y equal to plus one, and a positive score of two. The product is two, positive, so no mistake and the loss is zero."),
    (r"y=+1,\ w\cdot x=-1:\quad y\,(w\cdot x)=-1<0\ \Rightarrow\ \ell_{01}=1", "the same patient with a negative score: a mistake, loss 1",
     "The same patient with a negative score of minus one. The product is minus one, negative, so it is a mistake, and the loss is one. Notice that the loss does not care how big the mistake is: minus one and minus one hundred both cost one."),
], legend=[(r"\ell_{01}", "the zero-one loss"), (r"w", "weights of the linear model"), (r"x", "the patient's features"), (r"y", "true label, -1 or +1"), (r"\mathbf{1}[\cdot]", "1 if true, else 0")], size=60)
SCENES += [
    S(custom("The lecture's one-patient example", p_patient(0)),
      "The lecture shows the problem with the smallest example possible: one patient. His feature is x equal to two, and he is sick, so y is plus one. The model has just one weight, w, and the score is w times x.",
      pause=0.8),
    S(custom("The lecture's one-patient example", p_patient(1)),
      "The rule is: predict sick when w times x is above zero. Since x is two, that means w above zero. So for negative w the model predicts healthy, which is wrong. For positive w it predicts sick, which is right."),
    S(custom("The lecture's one-patient example", p_patient(2)),
      "Now plot the loss as a function of the weight w. For every negative w, the patient is misclassified, so the loss is one. For every positive w, the loss is zero. The picture is a step. "
      "The little open circles say the value exactly at w equal to zero is a jump."),
    S(custom("The lecture's one-patient example", p_patient(3)),
      "Look at the slope. On the left flat piece, the slope is zero. On the right flat piece, the slope is zero. There is nowhere that the slope tells us to go."),
    S(custom("The lecture's one-patient example", p_patient(4)),
      "Now run gradient descent. Start from a bad weight: w zero equals minus one. The loss is one. The patient is wrongly called healthy."),
    S(custom("The lecture's one-patient example", p_patient(5)),
      "The gradient step is alpha times the slope, and the slope is zero, so the weight never moves. Gradient descent is stuck forever at the wrong answer. The zero-one loss tells us we are wrong, but gives no hint how to improve."),
]
SCENES += derivation_steps("Gradient of the 0-1 loss", [
    (r"y\,(w\cdot x)>0:\qquad \ell_{01}=0,\qquad \nabla_w\,\ell_{01}=0", "correct side: the loss is a flat 0, so the slope is 0",
     "Here is the general statement, for any number of features. If y times w dot x is positive, the loss is flat at zero around here, so the gradient is zero."),
    (r"y\,(w\cdot x)<0:\qquad \ell_{01}=1,\qquad \nabla_w\,\ell_{01}=0", "wrong side: the loss is a flat 1, so the slope is also 0",
     "If it is negative, the loss is flat at one, and the gradient is also zero. A small change in w does not change a flat loss."),
    (r"y\,(w\cdot x)=0:\qquad \mathrm{jump:\ the\ gradient\ is\ not\ defined}", "exactly on the boundary the loss jumps",
     "Exactly on the boundary the loss jumps, and the gradient is not defined."),
    (r"w_{t+1}=w_t-\alpha\cdot 0=w_t", "gradient descent never moves away from where it started",
     "So the gradient descent update is w minus alpha times zero, which is w. It never moves. "
     "Important for the exam: this is the reason classification losses must be smooth. Older exams ask which of several losses can be used with gradient or subgradient descent, and the answer is never the zero-one loss, or a loss built from sign outputs."),
], legend=[(r"\nabla_w", "gradient with respect to w"), (r"\alpha", "learning rate"), (r"w_t", "weights at step t")], size=60, exam=EXQ_01)
SCENES += [
    S(bullets("Many patients: the same problem", [
        "With many patients the loss is a SUM of such steps: still flat, or jumping.",
        "Regression predicts a continuous number (a height): a small change in w changes the loss a little.",
        "Classification has finitely many outcomes (which class): a small change in w changes nothing, until one patient flips.",
        "We need a loss that measures HOW wrong, not only whether wrong."],
        note="The lecturer repeated this in class because it confused people."),
      "With many patients the loss is a sum of such steps, still flat or jumping. The lecturer repeated this in class because it confused people. In regression the output is a continuous number, so a small change in w changes the loss a little. In classification the outputs are finitely many, so a small change changes nothing until some patient flips. We need a loss that measures how wrong we are."),
]
SCENES += derivation_steps("The squared loss does have a slope", [
    (r"\ell(w)=\frac{1}{2}\,(w\cdot x-y)^2,\qquad \nabla_w\,\ell=(w\cdot x-y)\,x", "the regression loss of video 9: it measures how far the score is from the target",
     "Compare with the squared loss from video nine. It measures how far the score is from the target, and its gradient is w dot x minus y, times x."),
    (r"x=2,\ y=1,\ w=-1:\qquad \nabla_w\,\ell=(-2-1)\cdot 2=-6", "the same stuck patient now gets a clear signal: increase w",
     "Take our patient again, x equal to two, target one, w equal to minus one. The gradient is minus two minus one, times two, which is minus six. A clear signal: increase w."),
    (r"w_1=-1-0.1\cdot(-6)=-0.4", "one gradient step moves w up, in the right direction",
     "With learning rate zero point one, the new w is minus one minus zero point one times minus six, which is minus zero point four. The weight moved up, toward the correct side. The squared loss works for numbers, but for classification we want a loss built on probabilities."),
], legend=[(r"\ell", "squared loss of one example"), (r"w\cdot x", "the score"), (r"y", "target number"), (r"\alpha", "learning rate = 0.1")], size=60)
SCENES += pause_question(
    "One sick patient, x = 2, y = +1. We run gradient descent on the 0-1 loss from w = -1 with learning rate 0.5. What happens?",
    ["w moves to 0 in one step", "w stays at -1 forever", "w jumps to +1", "w diverges to minus infinity"], 1,
    "The slope of the 0-1 loss is 0 on both flat parts, so every step is 0.5 x 0 = 0.",
    "Pause and think. One sick patient with x equal to two. We run gradient descent on the zero-one loss, starting at w equal to minus one, with learning rate zero point five. What happens to w?",
    "The answer is B. The slope of the zero-one loss is zero, so each step is zero point five times zero, which is zero. The weight stays at minus one forever.")
SCENES += [
    S(slide_image(R6, 12, "Recitation 6, slide 12: healthy (red) or diabetic (blue) by average glucose. In the middle the classes overlap.", "Back to classification: real data"),
      "The recitation shows real data. Each point is a person, with average glucose on the horizontal axis. Red dots at height zero are healthy, blue dots at height one are diabetic. Around one twenty to one forty the classes overlap, with a question mark: we cannot predict with certainty."),
    S(slide_image(R6, 13, "Recitation 6, slide 13: a straight line fitted to the labels 0 and 1. It goes below 0 and above 1.", "A line is not a probability"),
      "So instead of the label, we predict the probability of the class. The recitation first tries a plain regression line through the zero-one labels, but it goes below zero and above one, and a probability of one point four makes no sense. We need to squash the line into the range zero to one: the sigmoid, soon."),
]

# ---------------- Chapter 4: The score and the distance ----------------
SCENES += [
    S(custom("The score: how deep inside a country?", p_border(0)),
      "Now the first ingredient: the score. Think of the decision boundary as a border between two countries, the healthy country and the sick country.",
      chapter="Score, distance and probability"),
    S(custom("The score: how deep inside a country?", p_border(1)),
      "A patient right next to the border: a tiny measurement error and he is in the other country, so we should be unsure. A patient deep inside: even a big error does not change the country, so we can be confident. How sure we are depends on the distance from the border, and that is what the score will measure."),
]
SCENES += derivation_steps("Hyperplane and score", [
    (r"w\cdot z+b=0", "the hyperplane: all points z where the weighted sum plus b is exactly zero",
     "A linear classifier is described by a hyperplane. In two dimensions that is a line, in three dimensions a plane. It is the set of all points z that satisfy w dot z plus b equal to zero."),
    (r"s_{w,b}(x)=w\cdot x+b", "the score, also called the logit, of a patient x",
     "For a patient x, the number w dot x plus b is called the score. The lecture also calls it the logit. It is zero on the hyperplane, positive on one side, and negative on the other."),
    (r"s>0:\ \mathrm{sick\ side}\qquad s<0:\ \mathrm{healthy\ side}\qquad s=0:\ \mathrm{on\ the\ border}", "the sign of the score is the side; the size of the score is how far inside",
     "The sign of the score tells us which side of the border the patient is on, and its size tells us how far inside. The lecture states it exactly: the score is proportional to the signed distance from the hyperplane. Let's see it on a picture, then derive it."),
], legend=[(r"w", "weights, perpendicular to the plane"), (r"b", "bias (offset)"), (r"x", "a patient"), (r"s", "score, or logit")], size=62)
SCENES += [
    S(slide_image(L5, 12, "Lecture 5, slide 12: hyperplane, vector w, and distances (d = 1 near, d = 50 far).", "The lecture's figure: the score and the distance"),
      "The lecture's figure: the hyperplane, the arrow w perpendicular to it, and dotted perpendicular distances, one for a close point and fifty for a far one. The far pink point on the w side looks like an outlier this line gets wrong; the slide does not comment on it."),
    S(custom("A line in the plane", p_plane(0)),
      "Take the line three x one plus four x two minus five equals zero. The weights are w equal to three, four, and the bias is minus five. The plane splits into two half-planes, the sick side, and the healthy side."),
    S(custom("A line in the plane", p_plane(1)),
      "The vector w, three four, is perpendicular to the line. It points toward the sick side. Compare this arrow to a compass: it says which way is sick."),
    S(custom("A line in the plane", p_plane(2)),
      "Now a patient at x equal to two, one. His score is three times two, plus four times one, minus five, which is five. Positive, so the sick side. But in the picture the nearest point on the line is very close: his true distance is one, not five. How do we get from the score to the true distance?"),
]
SCENES += derivation_steps("Minimum distance between a plane and a point", [
    (r"\hat{w}=\frac{w}{\|w\|},\qquad x+k\,\hat{w}\ \ \mathrm{is\ the\ nearest\ point\ on\ the\ plane}", "the unit vector along w; the nearest point is straight along w (Pythagoras)",
     "The lecture's derivation. By Pythagoras, the shortest way from x to the plane is perpendicular to it, along w. So walk from x along the unit vector w hat, which is w divided by its length: direction without extra length. The nearest point is x plus k times w hat, where k is a step length, nothing to do with the regularization lambda."),
    (r"w\cdot(x+k\,\hat{w})+b=0", "that point is on the plane, so it must satisfy the plane equation",
     "That nearest point lies on the plane, so it must satisfy the equation of the plane. We substitute it in: w dot the point, plus b, equals zero."),
    (r"w\cdot x+k\,(w\cdot\hat{w})+b=0,\qquad w\cdot\hat{w}=\|w\|", "w dotted with its own unit vector is just the length of w",
     "Open the brackets. We get w dot x, plus k times w dot w hat, plus b. And w dot w hat is w dot w, divided by the length, which is the length squared over the length: just the length of w."),
    (r"k=-\frac{w\cdot x+b}{\|w\|}", "solve for the step length k",
     "Now solve for k. Move w dot x plus b to the other side, and divide by the length of w. We get k equal to minus, w dot x plus b, over the length of w."),
    (r"\mathrm{distance}=|k|,\qquad \mathrm{signed\ distance}=\frac{w\cdot x+b}{\|w\|}=\frac{\mathrm{score}}{\|w\|}", "the distance is the size of k; the sign says the side",
     "The distance from x to the plane is the size of k. And the signed distance, with the sign saying which side, is the score divided by the length of w. "
     "So the score is proportional to the signed distance, with the constant of proportionality equal to the length of w."),
], legend=[(r"w", "weights, perpendicular to the plane"), (r"\|w\|", "length of w"), (r"\hat{w}", "unit vector along w"), (r"k", "step length along the normal"), (r"b", "bias")], size=58)
SCENES += derivation_steps("Worked example: distance to a line", [
    (r"w=(3,4),\quad b=-5,\quad x=(2,1)", "the line 3 x1 + 4 x2 - 5 = 0 and the patient at (2, 1)",
     "Back to our line, three x one plus four x two minus five. So w is three, four, b is minus five, and the patient is at two, one."),
    (r"s=3\cdot2+4\cdot1-5=5", "the score: positive, so he is on the sick side",
     "The score is three times two, plus four times one, minus five, which is five."),
    (r"\|w\|=\sqrt{3^2+4^2}=\sqrt{25}=5", "the length of w, from Pythagoras",
     "The length of w is the square root of three squared plus four squared, which is the square root of twenty-five, which is five."),
    (r"\mathrm{distance}=\frac{5}{5}=1", "score divided by the length of w",
     "So the signed distance is five divided by five, which is one. The patient is one unit away from the line, on the sick side."),
    (r"x-1\cdot(0.6,\ 0.8)=(1.4,\ 0.2),\qquad 3(1.4)+4(0.2)-5=0", "the nearest point on the line, and a check: its score is 0",
     "We can even find the nearest point. Walk back from x by one unit, along the unit vector zero point six, zero point eight, which is w divided by five. We get one point four, zero point two. Check: three times one point four is four point two, plus four times zero point two is zero point eight, minus five, gives zero. It is on the line."),
], legend=[(r"w", "weights (3, 4)"), (r"b", "bias -5"), (r"s", "score = w . x + b"), (r"\|w\|", "length of w")], size=58)
SCENES += [
    S(custom("Doubling the weights", p_double(0)),
      "Here is our line with w equal to three, four, and b minus five. The score of the patient is five, the length of w is five, and the distance is one."),
    S(custom("Doubling the weights", p_double(1)),
      "Double both w and b. The line is the same. The score doubles to ten, but the length of w doubles too, so the distance is ten over ten, still one. The score scales with w; the distance does not. A bigger w means bigger scores for the same patient and, as we will see, a more confident model."),
    S(bullets("Score and distance: what to remember", [
        "Score = w . x + b. The sign says the side, the size says how deep inside.",
        "Distance = |score| / length of w. Score = distance times length of w.",
        "Scaling w and b by a number does not change the line or the distance, but it scales the scores.",
        "Near the border: unsure, probability about 0.5. Far away: confident.",
        "Next: turn a score, which can be any real number, into a probability between 0 and 1."]),
      "To summarize. The score is w dot x plus b: its sign is the side, its size is how deep inside. Distance is the absolute score over the length of w. Scaling w and b changes the scores but not the line or the distances. Near the border we want probability near one half, far away we want confidence. How do we turn a score into a probability?"),
]
SCENES += pause_question(
    "The line is 3 x1 + 4 x2 - 5 = 0 and the patient is at x = (1, 2). What is his distance from the line?",
    ["6", "1.2", "1", "0.6"], 1,
    "Score = 3 + 8 - 5 = 6. Length of w = 5. Distance = 6/5 = 1.2.",
    "Pause and think. Same line, three x one plus four x two minus five, and a new patient at x equal to one, two. What is his distance from the line?",
    "The answer is B, one point two. The score is three times one, plus four times two, minus five, which is six. The length of w is five. The distance is six divided by five, one point two. "
    "Answer A, six, is the score, not the distance. That is the mistake the lecture is warning about.")

# ---------------- Chapter 5: From score to probability ----------------
EXQ_SIG = "2026 Moed B Q7.3: probability from a score (4 pts)"
SCENES += [
    S(bullets("Analogy: a light switch and a dimmer", [
        "A light SWITCH is on or off: a hard decision, like the 0-1 loss and a hard yes/no label.",
        "A DIMMER goes smoothly from fully dark to fully bright.",
        "The sigmoid is a dimmer for the score: very negative score = dark (probability 0), very positive score = bright (probability 1), zero = half bright.",
        "Weather forecasts work like this: 'rain: 70 percent', not just 'rain: yes'."]),
      "Think of a light switch and a dimmer. A switch is on or off: a hard decision. A dimmer goes smoothly. The sigmoid is a dimmer for the score: very negative gives probability near zero, very positive near one, and zero gives exactly one half, like a forecast of seventy percent chance of rain."),
]
SCENES += derivation_steps("The sigmoid", [
    (r"\sigma(s)=\frac{1}{1+e^{-s}}", "the sigmoid, or logistic function: any real number goes in, a number between 0 and 1 comes out",
     "The sigmoid of s is one over one plus e to the power minus s. It takes any real number s and returns a number strictly between zero and one. It is also called the logistic function, which gives logistic regression its name. Important for the exam: The lecturer's Moed B question seven gives you this formula and asks you to compute a probability from a score."),
    (r"\sigma(0)=\frac{1}{1+1}=0.5,\qquad \sigma(2)=\frac{1}{1+e^{-2}}=\frac{1}{1+0.135}=0.88", "plug in numbers: score 0 gives exactly one half; score 2 gives 0.88",
     "Numbers. When s is zero, e to the zero is one, so the sigmoid is one over two, exactly one half. When s is two, e to the minus two is zero point one three five, so the sigmoid is one over one point one three five, which is zero point eight eight."),
    (r"\sigma(-s)=1-\sigma(s),\qquad \sigma(-2)=0.12=1-0.88", "negative scores mirror positive ones",
     "And negative scores mirror positive ones. The sigmoid of minus two is zero point one two, which is one minus zero point eight eight. A big negative score means probability near zero."),
], legend=[(r"s", "a score (any real number)"), (r"\sigma", "sigmoid function"), (r"e", "about 2.718"), (r"e^{-s}", "always positive")], size=64, exam=EXQ_SIG)
SCENES += [
    S(custom("The sigmoid curve", p_sigmoid(0)),
      "Here is the curve. The horizontal axis is the score, any number from minus six to plus six and beyond. The vertical axis is the output, between zero and one. It has an S shape, which is why it is called a sigmoid."),
    S(custom("The sigmoid curve", p_sigmoid(1)),
      "At a score of zero, we are exactly on the border, and the probability is exactly zero point five. The model says: I have no idea. Notice also that the curve is smooth and has a slope everywhere, unlike the staircase of the zero-one loss."),
    S(custom("The sigmoid curve", p_sigmoid(2)),
      "For large positive scores the curve flattens toward one but never reaches it; for large negative scores, toward zero. So the output is always a valid probability."),
    S(custom("The sigmoid curve", p_sigmoid(3)),
      "A score of two gives zero point eight eight, and minus two gives zero point one two. The lecture adds that a temperature parameter could squeeze or stretch the curve, but we use the basic version."),
]
SCENES += derivation_steps("The logistic regression model", [
    (r"p(1\,|\,x)=\sigma(w\cdot x+b)", "the probability that patient x is sick (label 1): the sigmoid of the score",
     "Now the model. The probability that patient x has label one, sick, is the sigmoid of the score, w dot x plus b. The slide writes just w dot x, because the bias is folded into x by the bias trick, but the meaning is the same."),
    (r"p(0\,|\,x)=1-p(1\,|\,x)=\sigma(-s)", "the probability of healthy is what is left",
     "The probability of label zero, healthy, is what is left over: one minus the probability of sick. By the mirror property, it is the sigmoid of minus the score."),
    (r"p(1\,|\,x)>0.5\ \Longleftrightarrow\ s>0\ \Longleftrightarrow\ x\ \mathrm{is\ on\ the\ sick\ side}", "the decision boundary is still the hyperplane",
     "To make a hard decision, predict sick when the probability is above one half. That happens exactly when the score is positive, so the decision boundary is still the same hyperplane. Logistic regression is a linear classifier. It just adds a confidence on top."),
], legend=[(r"p(1|x)", "probability of sick"), (r"w\cdot x+b", "the score s"), (r"\sigma", "sigmoid"), (r"0.5", "the usual cut-off")], size=60)
SCENES += [
    S(slide_image(R6, 15, "Recitation 6, slide 15: from the straight line (left) to the S-shaped sigmoid (right) on the same glucose data.", "Line to sigmoid"),
      "The recitation shows it on the glucose data. On the left, the straight line. On the right, the sigmoid: flat near zero below about one hundred, steep in the overlap zone, flat near one above about one sixty. It is steep exactly where the classes overlap, where the model is unsure."),
]
SCENES += derivation_steps("Worked example: from a score to a probability", [
    (r"z=t-38\qquad (w=1,\ b=-38)", "the lecture's fever model: the score is the temperature minus 38",
     "The lecture's worked example. The feature is the temperature t, and the score is z equal to t minus thirty-eight. So w is one, and the bias is minus thirty-eight. The border is at thirty-eight degrees."),
    (r"t=38:\ z=0,\ p=0.50\qquad t=39:\ z=1,\ p=\sigma(1)=0.73", "on the border: one half. One degree above: 0.73",
     "At thirty-eight degrees the score is zero and the probability of sick is exactly zero point five. At thirty-nine degrees the score is one, and the sigmoid of one is zero point seven three. One degree hotter, and we are seventy-three percent sure."),
    (r"t=37:\ z=-1,\ p=0.27\qquad t=41:\ z=3,\ p=\sigma(3)=0.95", "one degree below: 0.27. Three degrees above: 0.95",
     "At thirty-seven degrees the score is minus one, and the probability is zero point two seven. At forty-one degrees, the score is three and the probability is zero point nine five. Seventy-three, twenty-seven, ninety-five."),
    (r"w=2:\quad z=2(t-38),\quad t=39:\ z=2,\ p=\sigma(2)=0.88", "double the weight: the border does not move, but the model is more confident",
     "Now double the weight, so the score is two times t minus thirty-eight. The border is still at thirty-eight, but at thirty-nine degrees the score is two, and the probability is zero point eight eight instead of zero point seven three."),
], legend=[(r"t", "temperature in degrees"), (r"z", "the score"), (r"p", "probability of sick"), (r"\sigma", "sigmoid")], size=58)
SCENES += [
    S(custom("The fever model, drawn", p_fever(2)),
      "Here are the numbers as a picture. The blue curve is the probability of sick for weight one, crossing one half at thirty-eight. The red dots are our four points: zero point two seven, zero point five, zero point seven three, and zero point nine five.",
      ),
    S(custom("The fever model, drawn", p_fever(3)),
      "The green curve has weight two. It is steeper: more confident far from the border, but it still crosses one half at thirty-eight. So a larger weight means a steeper sigmoid and a more confident model, with the same decision boundary."),
    S(bullets("What does the size of w do?", [
        "The direction of w and the bias b decide WHERE the border is: the hyperplane w . x + b = 0.",
        "The length of w decides HOW SHARP the transition is: large w = steep sigmoid, confident; small w = gentle.",
        "Same border, different confidence: (w, b) and (2w, 2b) draw the same line, but 2w is more confident.",
        "Careful: very large w makes the model very sure, including when it is wrong. That is why we may add L2 regularization, as in video 10."]),
      "The direction of w, with b, decides where the border is. The length of w decides how sharp the transition is. Doubling w and b gives the same line but a more confident model. Very large weights make the model extremely sure, even when wrong, which is one reason to add L2 regularization, as in video ten."),
]
SCENES += pause_question(
    "The fever model has the score z = t - 38. What is p(sick) at t = 40?",
    ["0.50", "0.73", "0.88", "0.95"], 2,
    "z = 40 - 38 = 2, and the sigmoid of 2 is 1/(1 + e^-2) = 0.88.",
    "Pause and think. The score is t minus thirty-eight. What is the probability of sick at forty degrees?",
    "The answer is C, zero point eight eight. The score is forty minus thirty-eight, which is two. The sigmoid of two is zero point eight eight.")

# ---------------- Chapter 6: The loss ----------------
EXQ_BCE = "2026 Moed B Q7.1: name the loss (3 pts)"
SCENES += [
    S(bullets("Analogy: how surprised are we?", [
        "A forecaster says '99 percent sunny'. It rains. You are VERY surprised: he was confidently wrong.",
        "He says '60 percent sunny' and it rains. Only mildly surprised.",
        "He says '99 percent sunny' and it is sunny. Not surprised at all.",
        "The loss measures surprise: how surprised the model should be by the TRUE label."]),
      "Now the loss. We have a probability for each patient and the true label. Think of a weather forecaster. He says ninety-nine percent sunny and it rains: very surprised. Sixty percent and it rains: mildly surprised. Ninety-nine percent and it is sunny: not surprised. The loss measures this surprise at the true label.",
      chapter="The cross-entropy loss"),
]
SCENES += derivation_steps("The logistic regression loss (BCE)", [
    (r"y=1:\qquad \ell(w,x,y)=-\ln p_w(x)", "sick patient: minus the log of the probability we gave to sick",
     "The lecture's loss. Write p sub w of x for the probability the model gives to label one, sick. If the patient really is sick, y equals one, and the loss is minus the natural log of that probability. Probability near one gives a loss near zero; probability near zero gives a huge loss."),
    (r"y=0:\qquad \ell(w,x,y)=-\ln\,(1-p_w(x))", "healthy patient: minus the log of the probability we gave to healthy",
     "If the patient is healthy, y equals zero, the probability that the model gave to the truth is one minus p. So the loss is minus the log of one minus p. In both cases: minus the log of the probability given to the true class."),
    (r"\ell(w,x,y)=-\left[\,y\,\ln p_w(x)+(1-y)\,\ln\left(1-p_w(x)\right)\right]", "one formula for both cases, valid for y = 0 or 1",
     "Both cases in one formula: minus, in brackets, y times log p, plus one minus y times log of one minus p. When y is one the second term disappears; when y is zero the first one does. This is the binary cross-entropy, BCE. Important for the exam: in the lecturer's Moed B, question seven, part one, the question is which loss trains logistic regression and what it measures: cross-entropy, the negative log probability of the true class."),
], legend=[(r"p_w(x)", "model's probability of sick"), (r"y", "true label, 0 or 1"), (r"\ln", "natural logarithm"), (r"\ell", "loss of one patient")], size=58, exam=EXQ_BCE)
SCENES += [
    S(custom("The loss as a curve", p_bce(0)),
      "Here is the loss as a curve. Horizontal: the probability the model gave to the true class. Vertical: the loss. Small loss when the true class gets high probability."),
]
SCENES += derivation_steps("Worked example: the loss of one patient", [
    (r"\mathrm{sick},\ p(\mathrm{sick})=0.73:\qquad \ell=-\ln 0.73=0.31", "he is sick and the model gave 0.73 to sick: a small loss",
     "Take the patient from the fever model at thirty-nine degrees, where the probability of sick is zero point seven three. If he really is sick, the loss is minus the log of zero point seven three, which is zero point three one. A small loss."),
    (r"\mathrm{healthy},\ p(\mathrm{sick})=0.73:\qquad \ell=-\ln(1-0.73)=-\ln 0.27=1.31", "he is healthy but the model gave 0.27 to healthy: a big loss",
     "Now suppose another patient with the very same score turns out to be healthy. The model gave him only zero point two seven for healthy, so the loss is minus the log of zero point two seven, which is one point three one. The same prediction costs four times more when it is wrong."),
    (r"p=0.5:\ 0.69\qquad p=0.95:\ 0.05\qquad p=0.05:\ 3.0", "more points on the curve: probability given to the true class, and the loss",
     "More points on the curve. If the model gave the true class one half, the loss is zero point six nine. At ninety-five percent, only zero point zero five. At five percent, about three. These are the black dots in the picture on the next slide."),
], legend=[(r"p", "probability given to the TRUE class"), (r"\ell", "loss = minus ln of that"), (r"\ln", "natural logarithm")], size=60)
SCENES += [
    S(custom("The loss of one patient, on the curve", p_bce(2)),
      "Here are all those points. The black dots: zero point zero five, zero point six nine, and three. The cyan dot is the sick patient, zero point three one, and the pink dot is the healthy patient with the same score, one point three one."),
]
SCENES += derivation_steps("From one patient to the whole training set", [
    (r"L(w)=\frac{1}{N}\sum_{i=1}^{N}\ell(w,x_i,y_i)", "the risk: the average loss over the N training patients",
     "As always, the risk is the average of the loss over the N training patients. The big symbol means: sum over i from one to N."),
    (r"\frac{0.31+0.31+1.31}{3}=0.64", "three patients: sick at 39 (0.31), healthy at 37 (0.31), healthy at 39 (1.31)",
     "A tiny example with the fever model. A sick patient at thirty-nine degrees: loss zero point three one. A healthy patient at thirty-seven: the model gave sick zero point two seven, so healthy zero point seven three, loss zero point three one again. A healthy patient at thirty-nine: loss one point three one. The average is zero point six four. The one bad prediction dominates."),
    (r"w\leftarrow w-\alpha\,\nabla_w L(w)", "no closed form exists, so we minimize with gradient descent",
     "Unlike ridge regression, this risk has no closed-form solution, as the recitation points out. We minimize it with gradient descent. The loss is smooth, so there is a slope everywhere, and convex, so gradient descent finds the global minimum. Next we compute this gradient, and it is beautifully simple."),
], legend=[(r"N", "number of training patients"), (r"\ell", "loss of one patient"), (r"L(w)", "the risk"), (r"\alpha", "learning rate")], size=60)
SCENES += [
    S(bullets("Why a log? Some questions students asked", [
        "Does the log punish too hard? One wrong, very confident example gives a huge loss. Yes, and it is intended: the model was truly very wrong there.",
        "A far example on the RIGHT side costs almost nothing, so the loss concentrates on wrong or near-border examples.",
        "Near the border (0.49 against 0.51) the loss is similar for both labels but not zero: those points keep teaching the model which way to move.",
        "Worried about an outlier? Add L2 regularization, as in regression (video 10)."]),
      "Questions from class. Does the log punish too hard? One wrong, confident example costs a lot, and that is intended. A far example on the right side costs almost nothing, so the loss concentrates on wrong or near-border examples, which keep teaching the model. Worried about an outlier? Add L2 regularization, as in video ten."),
]
SCENES += pause_question(
    "A sick patient gets p(sick) = 0.5 from the model. What is his loss?",
    ["0", "0.31", "0.69", "1.0"], 2,
    "Loss = -ln(0.5) = 0.69. A model that says 'I don't know' pays 0.69 on every patient.",
    "Pause and think. A sick patient gets probability zero point five of being sick. What is his loss?",
    "The answer is C, zero point six nine. The loss is minus the natural log of the probability given to the truth: minus ln of zero point five, which is zero point six nine. This is the loss of a model that says I don't know. Any model that does better than zero point six nine on average has learned something.")

# ---------------- Chapter 7: Mix-ups and summary ----------------
SCENES += [
]
import math, random
R5 = "Recitations/Recitation 5 - Ensembles, Linear regression, GD.pdf"
R7 = "Recitations/Recitation 7.pdf"

def patient_b(d, c, sick, r=18):
    x, y = c
    if sick:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)

class Ax_b:
    def __init__(s, rect, xr, yr):
        s.r, s.xr, s.yr = rect, xr, yr
    def mp(s, x, y):
        r = s.r
        return (r[0] + (x - s.xr[0]) / (s.xr[1] - s.xr[0]) * (r[2] - r[0]),
                r[3] - (y - s.yr[0]) / (s.yr[1] - s.yr[0]) * (r[3] - r[1]))
    def frame(s, d, xticks=(), yticks=(), xlabel="", ylabel="", grid=True, fs=26, xfmt=str, yfmt=str):
        r = s.r
        d.rounded_rectangle(r, radius=14, fill=PANEL, outline=EDGE, width=2)
        for t in xticks:
            x, _ = s.mp(t, s.yr[0])
            if grid: d.line([(x, r[1]), (x, r[3])], fill=EDGE, width=1)
            d.line([(x, r[3]), (x, r[3] + 8)], fill=GREY, width=3)
            center_text(d, x, r[3] + 30, xfmt(t), fs, GREY)
        for t in yticks:
            _, y = s.mp(s.xr[0], t)
            if grid: d.line([(r[0], y), (r[2], y)], fill=EDGE, width=1)
            d.line([(r[0] - 8, y), (r[0], y)], fill=GREY, width=3)
            d.text((r[0] - 14 - d.textlength(yfmt(t), font=font(fs)), y - fs * 0.65), yfmt(t), font=font(fs), fill=GREY)
        if xlabel: center_text(d, (r[0] + r[2]) / 2, r[3] + 68, xlabel, 28, GREY)
        if ylabel: d.text((r[0] + 14, r[1] + 8), ylabel, font=font(26, italic=True), fill=GREY)

def curve_b(d, ax, f, x0, x1, color=CYAN, width=6, n=260):
    pts = [ax.mp(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
    d.line(pts, fill=color, width=width, joint="curve")

def softmax(z):
    m = max(z)
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]

# ======================================================================
# diagrams
# ======================================================================
def p_where_b(step=0):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 290
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 3
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 3 / 6, 215, "we are here", 28, ORANGE, True)
        cards = [("Part a", "Score, sigmoid, cross-entropy: logistic regression for TWO classes.", CYAN),
                 ("This video, part b", "K classes: softmax. The gradient p minus y. Ridge classification. SGD and mini-batches. The lecturer's exam questions.", ORANGE),
                 ("Next: video 12", "The support vector machine: the widest safety band between the classes.", TEAL)]
        for i, (t, s, c) in enumerate(cards):
            x = 100 + i * 600
            box(d, (x, 430, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 455), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 540), s, 38, INK, maxw=500)
    return p

def p_bars(step):
    """z = (2, 1, 0) -> exp -> normalise (the lecture's three-class example)."""
    z = [2, 1, 0]
    e = [math.exp(v) for v in z]
    s = sum(e)
    pr = [v / s for v in e]
    def p(d, im):
        panels = [("1. scores z", z, 2.5, "%g", CYAN, ""),
                  ("2. exp of each: e^z", e, 8.0, "%.2f", ORANGE, "sum = %.2f" % s),
                  ("3. divide by the sum", pr, 0.8, "%.3f", GREEN, "sum = 1")]
        for k, (title, vals, top, fmt, col, note) in enumerate(panels):
            if k > step: break
            x0 = 100 + k * 610
            box(d, (x0, 210, x0 + 580, 760), "", fill=CARD, outline=col, width=3)
            d.text((x0 + 24, 226), title, font=font(34, True), fill=col)
            base_y, h = 690, 360
            d.line([(x0 + 40, base_y), (x0 + 540, base_y)], fill=GREY, width=3)
            for i, v in enumerate(vals):
                bx = x0 + 80 + i * 150
                bh = max(4, v / top * h)
                d.rectangle([bx, base_y - bh, bx + 100, base_y], fill=col)
                center_text(d, bx + 50, base_y - bh - 26, fmt % v, 30, INK, True)
                center_text(d, bx + 50, base_y + 28, "class %d" % (i + 1), 26, GREY)
            if note: center_text(d, x0 + 290, 300, note, 30, INK, True)
        msgs = ["Scores can be negative, zero or any size: not probabilities yet.",
                "Step 1 of softmax: e^z makes every number positive, and keeps the order.",
                "Step 2: divide by the sum, so the numbers add up to 1. Now they are probabilities."]
        box(d, (100, 800, W - 100, 910), msgs[step], fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_pipeline(step):
    """Recitation 6, slide 20: x -> W x -> logits -> softmax -> probabilities -> loss."""
    z = [10, 7, 1, 12]
    pr = softmax(z)
    def p(d, im):
        cols = [(100, "data point x", "(x1, x2, x3, x4)", CYAN),
                (560, "logits  W x", "(10, 7, 1, 12)", ORANGE),
                (1020, "probabilities", "(0.118, 0.006, 0.000015, 0.875)", GREEN),
                (1480, "loss", "-ln p(true class)", PINK)]
        for k, (x0, t, v, c) in enumerate(cols):
            if k > step: break
            box(d, (x0, 260, x0 + 340, 520), "", fill=CARD, outline=c, width=4)
            center_text(d, x0 + 170, 310, t, 32, c, True)
            center_text(d, x0 + 170, 420, v, 30, INK, maxw=300)
            if k > 0:
                arrow(d, (x0 - 100, 390), (x0 - 12, 390), c, 6, 20)
        labels = ["", "times W", "softmax", "true class"]
        for k in range(1, step + 1):
            center_text(d, cols[k][0] - 56, 350, labels[k], 24, GREY)
        if step >= 2:
            for i, v in enumerate(pr):
                bx = 1070 + i * 70
                bh = max(3, v * 220)
                d.rectangle([bx, 900 - bh, bx + 50, 900], fill=GREEN)
                center_text(d, bx + 25, 925, "c%d" % (i + 1), 24, GREY)
            d.line([(1050, 900), (1330, 900)], fill=GREY, width=3)
            text_block(d, (1020, 570), "The largest logit (12, class 4) gets the largest probability.", 30, INK, maxw=420)
        if step >= 3:
            text_block(d, (1480, 570), "True class 4: loss 0.133\nTrue class 1: loss 2.133", 32, PINK, True, maxw=380)
    return p

def p_ridgecls(step):
    def p(d, im):
        ax = Ax_b((190, 230, 1180, 800), (-3.5, 4.5), (-1.8, 1.8))
        ax.frame(d, [-3, -2, -1, 0, 1, 2, 3, 4], [-1, 0, 1], "x = temperature minus 38", "label y", fs=26)
        pts = [(-2, -1), (-1, -1), (1, 1), (3, 1)]
        for x, y in pts:
            patient_b(d, ax.mp(x, y), y > 0, 18)
        if step >= 1:
            w = 7.0 / 15
            d.line([ax.mp(-3.5, w * -3.5), ax.mp(4.5, w * 4.5)], fill=ORANGE, width=6)
            d.text((ax.mp(1.9, 0.3)[0], ax.mp(1.9, 0.3)[1]), "score = 0.467 x", font=font(30, True), fill=ORANGE)
        if step >= 2:
            dashed(d, ax.mp(0, -1.8), ax.mp(0, 1.8), GREY, 3)
            center_text(d, ax.mp(-1.75, -1.5)[0], ax.mp(-1.75, -1.5)[1], "score below 0: predict -1", 26, PINK, True)
            center_text(d, ax.mp(2.3, -1.5)[0], ax.mp(2.3, -1.5)[1], "score above 0: predict +1", 26, CYAN, True)
        x = 1250
        text_block(d, (x, 240), "Four patients. Labels are -1 (healthy) and +1 (sick).", 34, INK, maxw=580)
        if step >= 1:
            text_block(d, (x, 400), "Ridge regression fits a line through the labels, as if they were numbers.", 34, ORANGE, maxw=580)
        if step >= 2:
            text_block(d, (x, 600), "Classify by the sign of the score: the same hyperplane idea.", 34, GREEN, maxw=580)
    return p

def p_gradW(step):
    """gradient of the loss with respect to W: (p - y) x^T, example of Recitation 7."""
    g = [0.665, -0.755, 0.090]
    x = [1, 3, -2]
    def p(d, im):
        # the two vectors
        box(d, (100, 230, 560, 420), "", fill=CARD, outline=ORANGE, width=3)
        d.text((126, 244), "p - y  (one per class)", font=font(30, True), fill=ORANGE)
        for i, v in enumerate(g):
            center_text(d, 190 + i * 130, 350, "%+.3f" % v, 34, INK, True)
        box(d, (620, 230, 1020, 420), "", fill=CARD, outline=CYAN, width=3)
        d.text((646, 244), "x  (bias 1 first)", font=font(30, True), fill=CYAN)
        for j, v in enumerate(x):
            center_text(d, 700 + j * 110, 350, "%g" % v, 34, INK, True)
        d.text((1080, 300), "z = (2, 1, 0),  true class 2", font=font(30), fill=GREY)
        if step >= 1:
            x0, y0, cw, rh = 380, 480, 250, 100
            for j in range(3):
                center_text(d, x0 + cw * (j + 0.5) + 160, y0 - 24, "x%d = %g" % (j, x[j]), 28, CYAN, True)
            for i in range(3):
                center_text(d, 200, y0 + rh * (i + 0.5), "class %d:  %+.3f" % (i + 1, g[i]), 28, ORANGE, True)
                for j in range(3):
                    cx = x0 + 160 + cw * j
                    box(d, (cx, y0 + rh * i + 8, cx + cw - 20, y0 + rh * (i + 1) - 8), "%+.3f" % (g[i] * x[j]), fill=PANEL, outline=EDGE, size=34, color=INK, bold=True)
        if step >= 2:
            for j in range(3):
                cx = x0 + 160 + cw * j
                tot = sum(g[i] * x[j] for i in range(3))
                center_text(d, cx + (cw - 20) / 2, y0 + 3 * rh + 34, "column sum = %.1f" % abs(tot), 28, GREEN, True)
            text_block(d, (1480, 480), "Every column adds up to 0, because p - y adds up to 0.", 32, GREEN, True, maxw=380)
        if step >= 1:
            text_block(d, (1480, 640), "Entry (i, j) = (p_i - y_i) times x_j: the outer product (p - y) x^T.", 30, INK, maxw=380)
    return p

def contour(d, ctr, sx, sy, radii):
    for r in radii:
        d.ellipse([ctr[0] - 2 * r * sx, ctr[1] - r * sy, ctr[0] + 2 * r * sx, ctr[1] + r * sy], outline=EDGE, width=2)
    d.line([(ctr[0] - 12, ctr[1]), (ctr[0] + 12, ctr[1])], fill=INK, width=4)
    d.line([(ctr[0], ctr[1] - 12), (ctr[0], ctr[1] + 12)], fill=INK, width=4)

def descend(seed, start, alpha, steps, noise):
    """gradient descent on f = 0.25 x^2 + y^2, with gradient noise."""
    rnd = random.Random(seed)
    x, y = start
    path = [(x, y)]
    for _ in range(steps):
        gx, gy = 0.5 * x + rnd.gauss(0, noise), 2.0 * y + rnd.gauss(0, noise)
        x, y = x - alpha * gx, y - alpha * gy
        path.append((x, y))
    return path

def p_paths(step):
    def p(d, im):
        specs = [("Full-batch GD", "all N examples per step", 0.0, 24, CYAN, 1),
                 ("Stochastic GD", "ONE example per step", 1.6, 55, PINK, 4),
                 ("Mini-batch GD", "a small batch per step", 0.6, 32, GREEN, 3)]
        for k, (t_, sub, noise, steps, col, seed) in enumerate(specs):
            if k > step: break
            x0 = 100 + k * 610
            box(d, (x0, 220, x0 + 580, 800), "", fill=PANEL, outline=col, width=3)
            d.text((x0 + 24, 236), t_, font=font(36, True), fill=col)
            d.text((x0 + 24, 284), sub, font=font(26), fill=GREY)
            ctr = (x0 + 330, 560)
            sx, sy = 48, 100
            contour(d, ctr, sx, sy, [0.5, 1.0, 1.5, 2.0, 2.5])
            path = descend(seed, (-3.9, 1.5), 0.15, steps, noise)
            pts = [(ctr[0] + px * sx, ctr[1] - py * sy) for px, py in path]
            pts = [(min(max(a, x0 + 20), x0 + 560), min(max(b, 330), 780)) for a, b in pts]
            d.line(pts, fill=col, width=4, joint="curve")
            for q in pts[::2]:
                pt(d, q, col, 5)
            pt(d, pts[0], INK, 9)
            d.text((pts[0][0] - 10, pts[0][1] + 14), "start", font=font(24), fill=INK)
        msgs = ["Smooth, straight path to the minimum (the plus sign), but every step costs a pass over ALL the data.",
                "Cheap steps, but noisy: a zig-zag. One strange example can pull the weights a bit the wrong way.",
                "A compromise: less noisy than one example, much cheaper than all the data."]
        box(d, (100, 840, W - 100, 960), msgs[step], fill=PALE_OR, outline=ORANGE, size=32)
    return p

def p_compare(step):
    def p(d, im):
        N = 1000
        cols = [("Full-batch GD", "all N", "1", "none: exact gradient", "N gradients per step", CYAN),
                ("Mini-batch GD", "B (say 10 or 32)", "N / B", "some", "B gradients per step", GREEN),
                ("Stochastic GD", "1", "N", "a lot", "1 gradient per step", PINK)]
        rows = ["examples per step", "steps in one pass (epoch), N = 1000, B = 10", "noise in the step", "cost per step"]
        d.text((100, 230), "", font=font(26))
        for i, rtxt in enumerate(rows):
            center_text(d, 270, 360 + i * 130, rtxt, 28, GREY, True, maxw=300)
        for k, (t, ex, st, no, co, c) in enumerate(cols):
            if k > step: break
            x0 = 470 + k * 450
            box(d, (x0, 240, x0 + 420, 300), t, fill=CARD, outline=c, size=34, color=c, bold=True)
            vals = [ex, {"1": "1 step", "N / B": "100 steps", "N": "1000 steps"}[st], no, co]
            for i, v in enumerate(vals):
                box(d, (x0, 320 + i * 130, x0 + 420, 320 + i * 130 + 100), v, fill=PANEL, outline=EDGE, size=30, color=INK)
    return p

def p_overshoot(step):
    """f(w) = w^2 with learning rate eta: w <- (1 - 2 eta) w."""
    def p(d, im):
        ax = Ax_b((190, 230, 1180, 800), (-2.6, 2.6), (-0.3, 7.0))
        ax.frame(d, [-2, -1, 0, 1, 2], [0, 2, 4, 6], "weight  w", "loss  f(w) = w^2", fs=26)
        curve_b(d, ax, lambda w: w * w, -2.6, 2.6, GREY, 5)
        def walk(eta, w0, n, col):
            w = w0; pts = []
            for _ in range(n):
                pts.append(ax.mp(w, w * w)); w = (1 - 2 * eta) * w
            pts.append(ax.mp(w, w * w))
            d.line(pts, fill=col, width=4)
            for q in pts: pt(d, q, col, 9)
        if step == 1:
            walk(0.1, 2.0, 12, GREEN)
        if step >= 2:
            walk(1.0, 2.0, 7, RED)
        x = 1250
        text_block(d, (x, 240), "Loss f(w) = w squared.\nGD update: w <- (1 - 2 eta) w.", 34, INK, maxw=580)
        if step == 1:
            text_block(d, (x, 420), "eta = 0.1: factor 0.8. From w = 2: 1.6, 1.28, 1.02 ... slowly down to 0.", 34, GREEN, maxw=580)
        if step >= 2:
            text_block(d, (x, 420), "eta = 1: factor -1. From w = 2: 2, -2, 2, -2 ... the loss jumps between two values forever.", 34, RED, maxw=580)
        if step >= 3:
            box(d, (x, 640, W - 100, 860), "Fix: a learning-rate scheduler. Big steps at the start, then smaller: 0.1, then 0.01, then 0.001 as epochs pass.", fill=PALE_OR, outline=ORANGE, size=32)
    return p

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
]

# ---------------- Chapter 3: Many classes ----------------
SCENES += [
    S(bullets("Analogy: a talent show with K judges", [
        "K classes = K judges. Judge k looks at the patient x and gives a score z_k = w_k . x for class k.",
        "Scores can be negative or huge. We want shares of the vote that add up to 1.",
        "Step 1: e^z turns every score into a positive number, and a higher score stays higher.",
        "Step 2: divide by the total, so the shares add up to 1. That is softmax.",
        "Geometrically: K hyperplanes, one per class, all looking at the same x (like a collection of stumps)."]),
      "How do we go from two classes to K classes? Think of a talent show with K judges. Each class has its own judge, who scores the patient for that class. Scores can be negative or huge, but we want shares of the vote that add up to one. Step one: e to the power of each score, which makes it positive and keeps the order. Step two: divide by the total. That is softmax.",
      chapter="Many classes: softmax"),
]
SCENES += derivation_steps("Softmax regression with K classes", [
    (r"z_k=w_k\cdot x,\qquad k=1,\dots,K,\qquad W=[\,w_1,\dots,w_K\,]", "one weight vector, and so one score, for each class",
     "Here is the lecture's model. Each class has its own weight vector w k, and the score of class k is z k, equal to w k dot x. The bias trick removes the separate bias. All the weight vectors form the matrix W, one row per class. The vector of scores z is called the logits."),
    (r"\mathrm{Soft}(k\,|\,z)=\frac{e^{z_k}}{\sum_{j=1}^{K}e^{z_j}}", "softmax: the probability of class k",
     "Softmax: the probability of class k is e to the z k, over the sum, over all classes j, of e to the z j."),
    (r"\mathrm{Soft}(k\,|\,z)\in(0,1),\qquad \sum_{k=1}^{K}\mathrm{Soft}(k\,|\,z)=1", "every probability is positive and they sum to exactly 1",
     "Every probability is strictly between zero and one, because the exponential is positive. And they add up to exactly one."),
    (r"\ell(W,x,y)=-\ln \mathrm{Soft}(y\,|\,z)", "the loss: minus ln of the probability of the true class y",
     "The loss: minus the natural log of the probability of the true class y, as before. We optimize all the weights, the whole matrix W, together."),
], legend=[(r"z_k", "score (logit) of class k"), (r"w_k", "weights of class k"), (r"W", "matrix: one row per class"), (r"K", "number of classes"), (r"y", "the true class")], size=58)
SCENES += [
    S(custom("Worked example: three classes", p_bars(0)),
      "The lecture's worked example: three classes, with scores two, one, zero. They can be anything, they are not probabilities yet.",
      ),
    S(custom("Worked example: three classes", p_bars(1)),
      "Step one: e to the power of each score: seven point three nine, two point seven two, and exactly one. All positive, order kept. The sum is eleven point one one."),
    S(custom("Worked example: three classes", p_bars(2)),
      "Step two: divide each by the sum: zero point six six five, zero point two four five, and zero point zero nine. They add up to one. The model is sixty-six percent sure of class one."),
]
SCENES += derivation_steps("The loss in the three-class example", [
    (r"p=(0.665,\ 0.245,\ 0.090)", "the three probabilities from the last picture",
     "Now the loss, using the probabilities we just computed."),
    (r"\mathrm{true\ class\ }1:\quad -\ln 0.665=0.41", "the model gave the truth its biggest probability: a small loss",
     "If the true class is one, the loss is minus ln of zero point six six five, zero point four one: small, because the truth got the biggest probability."),
    (r"\mathrm{true\ class\ }2:\quad -\ln 0.245=1.41\qquad \mathrm{true\ class\ }3:\quad -\ln 0.090=2.41", "less probability on the truth, a bigger loss",
     "True class two: minus ln of zero point two four five, one point four one. True class three: two point four one. Less probability on the truth, bigger loss."),
], legend=[(r"p", "probabilities from softmax"), (r"\ell", "loss = minus ln p(true class)")], size=62)
SCENES += derivation_steps("Two classes: softmax is the sigmoid", [
    (r"K=2:\qquad \mathrm{Soft}(1\,|\,z)=\frac{e^{z_1}}{e^{z_1}+e^{z_2}}", "softmax with only two classes",
     "A sanity check: softmax with two classes. The probability of class one is e to the z one over e to the z one plus e to the z two."),
    (r"=\frac{1}{1+e^{-(z_1-z_2)}}", "divide the top and the bottom by e to the z one",
     "Divide top and bottom by e to the z one: one over one plus e to the minus, z one minus z two."),
    (r"=\sigma(z_1-z_2)", "that is the sigmoid of the DIFFERENCE of the scores",
     "That is the sigmoid of the difference of the scores. So the two-class model is a special case of softmax."),
], legend=[(r"z_1,z_2", "the two scores"), (r"\sigma", "sigmoid"), (r"e^{z}", "exponential of a score")], size=62)
SCENES += [
    S(custom("Recitation 6: the whole pipeline", p_pipeline(0)),
      "Recitation six shows the whole pipeline with four classes: a data point x with four features.",
      ),
    S(custom("Recitation 6: the whole pipeline", p_pipeline(1)),
      "Multiplying by the weight matrix W gives the logits: ten, seven, one, and twelve. Big gaps are normal."),
    S(custom("Recitation 6: the whole pipeline", p_pipeline(2)),
      "Softmax gives probabilities: about zero point one one eight, zero point zero zero six, almost zero, and zero point eight seven five. The largest logit, class four, gets the largest probability."),
    S(custom("Recitation 6: the whole pipeline", p_pipeline(3)),
      "If the true class is four, the loss is zero point one three three. If it were class one, two point one three three. The training loss is the average over all examples."),
]
SCENES += derivation_steps("How to compute it without a calculator", [
    (r"z=(10,\,7,\,1,\,12)\ \longrightarrow\ z-12=(-2,\,-5,\,-11,\,0)", "subtract the largest logit from all of them: the probabilities do not change",
     "A trick for the exam and for real programs: subtracting the same number from all logits does not change the softmax, because it cancels. Subtract the largest, twelve: minus two, minus five, minus eleven, zero."),
    (r"e^{z-12}=(0.135,\ 0.0067,\ 0.000017,\ 1)", "small numbers: no huge e to the 12",
     "Now the exponentials are easy: zero point one three five, zero point zero zero six seven, a tiny number, and one."),
    (r"\frac{1}{1.142}=0.876,\qquad \frac{0.135}{1.142}=0.118", "divide by the sum 1.142: probabilities 0.876 for class 4, 0.118 for class 1",
     "The sum is one point one four two. Class four gets one over that, zero point eight seven six, class one gets zero point one one eight. Without the trick you would need e to the twelve, about one hundred sixty-three thousand."),
], legend=[(r"z", "logits"), (r"e^{z}", "exponentials"), (r"\mathrm{sum}", "denominator of softmax")], size=58)
EXQ72 = "2026 Moed B Q7.2: accuracy from logits (3 pts)"
SCENES += derivation_steps("Softmax keeps the order", [
    (r"z_a<z_b\ \Longrightarrow\ e^{z_a}<e^{z_b}\ \Longrightarrow\ \mathrm{Soft}(a\,|\,z)<\mathrm{Soft}(b\,|\,z)", "the exponential is increasing, and the denominator is the same for every class",
     "One more fact, an exam question. A bigger logit has a bigger exponential, and every class is divided by the same denominator. So softmax never changes the order of the classes."),
    (r"z=(2.1,\ 5.3,\ -1.0,\ 0.4):\quad \arg\max z=2\quad \Longrightarrow\quad \arg\max \mathrm{Soft}(z)=2", "the largest logit is always the most probable class",
     "In numbers: logits two point one, five point three, minus one, zero point four. The largest is class two, before and after softmax. Important for the exam: The lecturer's Moed B question seven, part two, asks whether accuracy can be computed from the logits without softmax. Yes, because softmax is increasing. We redo it at the end."),
], legend=[(r"z", "logits"), (r"\arg\max", "the index of the largest entry"), (r"\mathrm{Soft}", "softmax")], size=60, exam=EXQ72)
SCENES += pause_question(
    "A 4-class model gives equal scores z = (5, 5, 5, 5) to a patient. What are the softmax probabilities?",
    ["(1, 0, 0, 0)", "(0.25, 0.25, 0.25, 0.25)", "(0.5, 0.5, 0, 0)", "It depends on the number 5"], 1,
    "All e^5 are equal, so each probability is e^5 / (4 e^5) = 1/4. Softmax only cares about differences between scores.",
    "Pause and think. A four-class model gives equal scores, five, five, five, five, to a patient. What are the softmax probabilities?",
    "The answer is B, one quarter each. All four exponentials are equal, so each probability is e to the five over four e to the five, one quarter. Softmax only cares about differences between scores. Softmax of equal scores also appeared in the lecturer's Moed A, question nine b.")

# ---------------- Chapter 4: The gradient of the cross-entropy ----------------
SCENES += [
    S(bullets("Analogy: steering by the error", [
        "A driver steers by the ERROR: how far the car is from where it should be.",
        "Training steers by the same kind of signal: prediction minus truth.",
        "The model gave the true class 0.7 but it should be 1.0: error -0.3. Push that score UP.",
        "A wrong class got 0.2 but should be 0: error +0.2. Push that score DOWN.",
        "We will now PROVE that the gradient of softmax plus cross-entropy is exactly this: p minus y."]),
      "Now we derive the gradient for training. We need three tools: the derivative of ln u is one over u, and of e to the u is e to the u; the quotient rule, f prime g minus f g prime, over g squared; and the chain rule from video three. A one-hot label has a one at the true class and zeros elsewhere. Think of a driver who steers by the error: training steers by prediction minus truth. If the model gave the true class zero point seven but it should be one, push that score up; if a wrong class got zero point two but should be zero, push it down. This is Recitation seven's exercise: the gradient of softmax plus cross-entropy is exactly p minus y.",
      chapter="The gradient: p minus y"),
]
SCENES += derivation_steps("Cross-entropy gradient (1/2): the softmax Jacobian", [
    (r"\ell(z)=-\ln\hat{p}_c,\qquad \hat{p}_i=\frac{e^{z_i}}{S},\qquad S=\sum_{l=1}^{K}e^{z_l}", "c is the true class; the loss only looks at the probability of class c",
     "Let c be the true class. The loss is minus the log of p hat c; with a one-hot label y it is minus the sum of y j log p hat j, and only the true-class term survives. Write S for the sum of exponentials, so p hat i is e to the z i over S. We need the derivative of the loss with respect to each logit, in two steps: first the probabilities, then the chain rule through the log."),
    (r"i\neq j:\qquad \frac{\partial\hat{p}_i}{\partial z_j}=\frac{0\cdot S-e^{z_i}e^{z_j}}{S^2}=-\hat{p}_i\,\hat{p}_j", "the numerator e^{z_i} does not depend on z_j; only S does",
     "Step one, the quotient rule. When i differs from j, the numerator e to the z i does not depend on z j, so its derivative is zero, while S has derivative e to the z j. We get minus e to the z i times e to the z j over S squared: minus p hat i times p hat j."),
    (r"i=j:\qquad \frac{\partial\hat{p}_i}{\partial z_i}=\frac{e^{z_i}S-e^{z_i}e^{z_i}}{S^2}=\hat{p}_i\,(1-\hat{p}_i)", "now the numerator also depends on z_i",
     "When i equals j, the numerator also depends on z i. The quotient rule gives e to the z i times S minus e to the z i squared, over S squared, which is p hat i times one minus p hat i."),
], legend=[(r"\hat{p}_i", "softmax probability of class i"), (r"z_j", "logit of class j"), (r"c", "the true class"), (r"S", "sum of all e^{z_l}"), (r"y", "one-hot label")], size=54)
SCENES += derivation_steps("Cross-entropy gradient (2/2): the chain rule", [
    (r"\frac{\partial\ell}{\partial z_j}=-\frac{1}{\hat{p}_c}\cdot\frac{\partial\hat{p}_c}{\partial z_j}", "step two: the chain rule through minus ln (derivative of ln u is 1/u)",
     "Step two: the chain rule through the log. The derivative of minus ln p hat c is minus one over p hat c, times how p hat c depends on z j."),
    (r"j\neq c:\quad -\frac{1}{\hat{p}_c}\cdot\left(-\hat{p}_c\hat{p}_j\right)=\hat{p}_j", "a wrong class: the derivative is just its probability",
     "For a wrong class, j different from c: minus one over p hat c, times minus p hat c p hat j. Everything cancels except p hat j."),
    (r"j=c:\quad -\frac{1}{\hat{p}_c}\cdot\hat{p}_c\left(1-\hat{p}_c\right)=\hat{p}_c-1", "the true class: the derivative is its probability minus 1",
     "For the true class, j equal to c: minus one over p hat c, times p hat c times one minus p hat c, which is p hat c minus one."),
    (r"\nabla_z\,\ell=(\hat{p}_1,\ \dots,\ \hat{p}_c-1,\ \dots,\ \hat{p}_K)=\hat{p}-y", "with the one-hot label y: the gradient is prediction minus target",
     "Put them together: p hat j everywhere, except p hat c minus one at the true class. That is the vector of probabilities minus the one-hot label y: prediction minus target. The messy softmax collapses into something simple, which is why softmax with cross-entropy is the standard choice."),
], legend=[(r"\hat{p}_i", "softmax probability of class i"), (r"z_j", "logit of class j"), (r"c", "the true class"), (r"S", "sum of all e^{z_l}"), (r"y", "one-hot label")], size=54)
SCENES += derivation_steps("The gradient in numbers", [
    (r"z=(2,1,0),\ \ \mathrm{true\ class\ }2:\qquad \hat{p}=(0.665,\ 0.245,\ 0.090),\quad y=(0,\ 1,\ 0)", "the three-class example again, with the true class 2",
     "Our three-class example, with true class two. The probabilities are zero point six six five, zero point two four five, and zero point zero nine, and the one-hot label is zero, one, zero."),
    (r"\nabla_z\,\ell=\hat{p}-y=(0.665,\ \ -0.755,\ \ 0.090)", "the components add up to 0",
     "The gradient p minus y is zero point six six five, minus zero point seven five five, and zero point zero nine. The components add up to zero, always, because p and y both add up to one."),
    (r"z\leftarrow z-\alpha\,\nabla_z\,\ell:\qquad z_2\ \mathrm{goes\ UP},\quad z_1,\,z_3\ \mathrm{go\ DOWN}", "a gradient step raises the true class and lowers the others",
     "A step subtracts alpha times the gradient. The true class has a negative gradient, so its logit goes up; the wrong classes have positive gradients, so their logits go down. The loss, minus ln of zero point two four five, one point four one, shrinks."),
], legend=[(r"\hat{p}", "predicted probabilities"), (r"y", "one-hot true label"), (r"\alpha", "learning rate")], size=58)
SCENES += derivation_steps("The gradient with respect to the weights W", [
    (r"z_i=\sum_{j}W_{i,j}\,x_j\ \Longrightarrow\ \frac{\partial z_i}{\partial W_{i,j}}=x_j", "row i of W only affects the logit z_i",
     "Recitation seven's second exercise: the gradient with respect to the weights. The logit z i is the sum over j of W i j times x j, so its derivative with respect to W i j is x j, and z i does not depend on the other rows."),
    (r"\frac{\partial L}{\partial W_{i,j}}=\frac{\partial L}{\partial z_i}\cdot\frac{\partial z_i}{\partial W_{i,j}}=(\hat{p}_i-y_i)\,x_j", "chain rule: the result of the last derivation times x_j",
     "By the chain rule, the derivative of the loss with respect to W i j is p hat i minus y i, times x j."),
    (r"\frac{\partial L}{\partial W}=(\hat{p}-y)\,x^{T}\qquad (K\times(d+1)\ \mathrm{matrix})", "the outer product: a column of errors times a row of features",
     "In matrix form: the column p minus y times the row x transposed, an outer product of size K by d plus one. For the bias column, where x zero is one, it is just p i minus y i. Let's fill in numbers."),
], legend=[(r"W_{i,j}", "weight of class i on feature j"), (r"x_j", "feature j of the patient"), (r"\hat{p}-y", "error vector from the last derivation"), (r"L", "loss of one example")], size=58)
SCENES += [
    S(custom("The gradient matrix in numbers", p_gradW(0)),
      "Same example: error vector zero point six six five, minus zero point seven five five, zero point zero nine. A patient with the constant one for the bias, then three, and minus two.",
      ),
    S(custom("The gradient matrix in numbers", p_gradW(1)),
      "Each entry is the error of that class times the value of that feature. Class one: zero point six six five, one point nine nine five, minus one point three three. Class two: minus zero point seven five five, minus two point two six five, one point five one. Class three: zero point zero nine, zero point two seven, minus zero point one eight."),
    S(custom("The gradient matrix in numbers", p_gradW(2)),
      "Check: every column adds up to zero, because each column is x j times the sum of p minus y, and that sum is zero."),
]
SCENES += derivation_steps("Two classes: the same gradient, and one training step", [
    (r"\frac{\partial\ell}{\partial z}=\left(-\frac{y}{p}+\frac{1-y}{1-p}\right)p(1-p)=p-y", "binary cross-entropy through the sigmoid, where the derivative of sigma(z) is p(1-p)",
     "For two classes we get the same result. The derivative of the loss with respect to p is minus y over p plus one minus y over one minus p; the derivative of the sigmoid is p times one minus p. The denominators cancel: p minus y again."),
    (r"\nabla_w\,\ell=(p-y)\,x,\qquad \frac{\partial\ell}{\partial b}=p-y", "for the score z = w x + b",
     "With score w x plus b: the gradient for w is p minus y times x, and for the bias just p minus y."),
    (r"w=0,\ b=0,\ x=2,\ y=1:\quad p=0.5,\quad \nabla_w=(0.5-1)\cdot 2=-1,\quad \partial_b=-0.5", "a sick patient with x = 2, and the model knows nothing yet",
     "A tiny step. A sick patient, x equals two, with w and b equal to zero, so p is one half. The gradient for w is minus one, and for b minus zero point five."),
    (r"\alpha=0.5:\quad w=0+0.5=0.5,\ \ b=0.25\ \Rightarrow\ s=1.25,\ p=0.78,\ \ell=0.69\to0.25", "one step: the probability of sick goes from 0.5 to 0.78 and the loss drops",
     "With learning rate zero point five, w is zero point five and b is zero point two five. The score is one point two five, the probability of sick rises from zero point five to zero point seven eight, and the loss drops from zero point six nine to zero point two five."),
], legend=[(r"p", "probability of sick, sigma(z)"), (r"y", "label 0 or 1"), (r"w,b", "weight and bias"), (r"\alpha", "learning rate")], size=56)
SCENES += pause_question(
    "Three classes, logits z = (2, 1, 0), true class 3. What is the gradient of the loss with respect to the logits?",
    ["(0.665, 0.245, 0.090)", "(0.665, 0.245, -0.910)", "(-0.335, 0.245, 0.090)", "(0, 0, 1)"], 1,
    "p - y with y = (0, 0, 1): (0.665, 0.245, 0.090 - 1) = (0.665, 0.245, -0.910). The entries add up to 0.",
    "Pause and think. Same logits, two, one, zero, but now the true class is three. What is the gradient of the loss with respect to the logits?",
    "The answer is B. The probabilities are zero point six six five, zero point two four five, zero point zero nine; the label is zero, zero, one. Subtracting gives zero point six six five, zero point two four five, and minus zero point nine one. The entries add up to zero, and the true class gets a big push up.")

# ---------------- Chapter 5: Ridge classification ----------------
SCENES += [
    S(bullets("Analogy: use the thermometer you already have", [
        "We already own a good tool for NUMBERS: ridge regression (video 10).",
        "Cheap trick: pretend the labels are numbers, -1 for healthy and +1 for sick, and fit them.",
        "To classify a new patient: is the predicted number closer to -1 or to +1? That is the sign of the score.",
        "Closed form, one matrix inverse, a convex loss, no gradient loop needed."]),
      "A simpler alternative, from slide twenty-one. We own a good tool for numbers: ridge regression. Pretend the labels are numbers, minus one for healthy and plus one for sick, and fit. To classify a new patient, take the sign of the score: closer to minus one or plus one. We get a closed form and a convex loss.",
      chapter="Ridge classification and SGD"),
    S(custom("Ridge classification: an example", p_ridgecls(0)),
      "One feature, the temperature minus thirty-eight. Two healthy patients at minus two and minus one, labelled minus one. Two sick patients at one and three, labelled plus one."),
    S(custom("Ridge classification: an example", p_ridgecls(1)),
      "Ridge regression fits a line through the labels. With no regularization, w is the sum of x y, seven, over the sum of x squared, fifteen: about zero point four six seven."),
    S(custom("Ridge classification: an example", p_ridgecls(2)),
      "Classify by the sign of the score. A patient at two gets zero point nine three, so sick; a patient at minus three gets minus one point four, so healthy. The border is where the score is zero, the same hyperplane idea."),
]
SCENES += derivation_steps("Ridge classification: the formulas", [
    (r"L(w)=\frac{1}{2N}\sum_{i}\left(y_i-w\cdot x_i\right)^2+\frac{\lambda}{2}\|w\|^2,\qquad y_i\in\{-1,+1\}", "the ridge regression loss of video 10, applied to the labels -1 and +1",
     "It is the ridge loss of video ten, applied to labels minus one and plus one."),
    (r"w^{*}=\left(X^{T}X+\lambda I\right)^{-1}\widehat{yx},\qquad \hat{y}(x)=\mathrm{sign}\,(w^{*}\cdot x)", "closed form as in video 10, then predict the sign",
     "The closed form is the inverse of X transposed X plus lambda I, times the average of y x. Predict the sign of w star dot x. Lambda is chosen on a validation set."),
    (r"\lambda=1:\quad \widehat{yx}=\frac{7}{4},\ \ X^{T}X=\frac{15}{4}\ \Rightarrow\ w^{*}=\frac{7/4}{15/4+1}=0.37", "the lecture's convention divides both by N; regularization shrinks w, the signs of the predictions stay the same here",
     "With lambda one, and the lecture's convention that both quantities are averages over N, w is seven quarters over fifteen quarters plus one: zero point three seven. The weight shrinks, but every sign stays the same."),
], legend=[(r"\widehat{yx}", "average of y times x"), (r"X^{T}X", "average of x x^T"), (r"\lambda", "regularization strength"), (r"I", "identity matrix")], size=54)
SCENES += [
    S(bullets("Ridge classification or logistic regression?", [
        "Ridge classification: a regression loss on labels -1/+1. Closed form, convex, simple.",
        "Logistic regression: the well-grounded linear classifier. It outputs probabilities, and the cross-entropy is designed for labels.",
        "In practice the two give comparable results; ridge is simpler, logistic is better justified.",
        "Both need lambda (for ridge) chosen on a validation set.",
        "A remark beyond the slide: squared loss also punishes a sick patient with a very large score (score 5, label +1, loss 16), which logistic loss does not."]),
      "How do they compare? Ridge classification: a regression loss on the labels, closed form, convex, simple. Logistic regression: the well-grounded linear classifier, with probabilities and a loss designed for labels. In practice the results are comparable. One remark beyond the slide: the squared loss also punishes a sick patient with a very large score, score five against label one costs sixteen, which the logistic loss does not."),
]

# ---------------- Chapter 6: SGD and mini-batches ----------------
SCENES += [
    S(bullets("Analogy: an opinion poll", [
        "You want to know what the whole country thinks.",
        "Ask EVERYONE: exact, but it takes forever. That is full gradient descent.",
        "Ask ONE random person: very cheap, but noisy. That is stochastic gradient descent (SGD).",
        "Ask a random GROUP of 32: cheap and much less noisy. That is mini-batch gradient descent.",
        "The country does not change its mind between questions, so many cheap noisy answers point the right way on average."]),
      "Now speeding up gradient descent. An opinion poll: ask everyone, exact but slow, full gradient descent. Ask one random person: cheap but noisy, stochastic gradient descent. Ask a random group of thirty-two: cheap and much less noisy, mini-batch gradient descent."),
]
SCENES += derivation_steps("Why full gradient descent is expensive", [
    (r"\nabla L(w)=\frac{1}{N}\sum_{i=1}^{N}\nabla\ell_i(w),\qquad w\leftarrow w-\alpha\,\nabla L(w)", "the risk gradient is the average of N per-example gradients",
     "Full gradient descent: the gradient of the risk is the average of N per-example gradients, so one step needs all N."),
    (r"N=1{,}000{,}000\ \Longrightarrow\ \mathrm{one\ million\ gradients\ for\ ONE\ step}", "very expensive for big data sets",
     "With a million examples, one step costs a million gradient computations. Slide twenty-two says it plainly: too expensive."),
    (r"\mathrm{SGD:\ pick\ one\ example\ }i\ \mathrm{at\ random},\qquad w\leftarrow w-\alpha\,\nabla\ell_i(w)", "one random example, one cheap step, repeat",
     "Stochastic gradient descent: sample ONE example at random, compute the gradient of its loss, and take one step, not minimize that loss to the end. Then sample again. Many more steps for the same cost."),
], legend=[(r"N", "number of training examples"), (r"\ell_i", "loss of example i"), (r"\alpha", "learning rate"), (r"\nabla", "gradient")], size=58)
SCENES += derivation_steps("SGD on three patients", [
    (r"u=t-38\in\{-1,\ 1,\ 3\},\quad y\in\{0,\ 1,\ 1\},\quad w=0:\ p=0.5\ \mathrm{for\ all}", "the fever data; model p = sigma(w u), w starts at 0",
     "Three patients at thirty-seven, thirty-nine, and forty-one degrees, so u, the temperature minus thirty-eight, is minus one, one, and three. Labels: healthy, sick, sick. The model is the sigmoid of w u, with w zero, so every probability is one half."),
    (r"\nabla\ell_i=(p-y_i)\,u_i:\qquad -0.5,\quad -0.5,\quad -1.5", "the per-example gradients, using p - y",
     "The per-example gradients are p minus y times u: minus zero point five, minus zero point five, and minus one point five."),
    (r"\mathrm{full\ GD:}\quad \mathrm{mean}=-0.83,\qquad w=0-0.1\cdot(-0.83)=0.083", "average of all three, learning rate 0.1",
     "Full gradient descent averages them: minus zero point eight three. With learning rate zero point one, w becomes zero point zero eight three."),
    (r"\mathrm{SGD:}\quad \mathrm{patient\ 3:}\ w=0.15\qquad \mathrm{patient\ 1:}\ w=0.05", "a single example gives a noisier step, but the right direction",
     "SGD with patient three: w is zero point one five. With patient one: zero point zero five. Noisy, but all in the same direction, and on average the full-gradient step, since the three gradients average to minus zero point eight three."),
    (r"\mathrm{mini\ batch}\ \{1,2\}:\ \mathrm{mean}=-0.5,\ w=0.05\qquad \{2,3\}:\ \mathrm{mean}=-1.0,\ w=0.10", "a batch of 2: in between the single-example and the full steps",
     "A mini-batch of two averages their gradients: patients one and two give w zero point zero five, patients two and three give zero point one. Closer to the full step than single examples."),
], legend=[(r"u", "temperature minus 38"), (r"y", "label: 0 healthy, 1 sick"), (r"p-y", "error of one patient"), (r"w", "the single weight")], size=52)
SCENES += [
    S(custom("Three ways to walk downhill", p_paths(0)),
      "The same as a picture. The ellipses are contour lines of the loss, the plus is the minimum. Full-batch gradient descent walks a smooth, straight path, but every step reads all the data.",
      ),
    S(custom("Three ways to walk downhill", p_paths(1)),
      "SGD makes many cheap steps but zig-zags, because each step sees one example. One strange example can throw the weights off, but with small enough steps it recovers, and over many steps follows the average. The order of the examples matters, but it works well."),
    S(custom("Three ways to walk downhill", p_paths(2)),
      "Mini-batch is the compromise: a small random batch, less noisy than one example, much cheaper than all the data."),
    S(slide_image(R5, 34, "Recitation 5, slide 34: batch GD (straight), stochastic GD (jagged zig-zag), mini-batch GD (gently wavering).", "The recitation's picture"),
      "The recitation's version: batch GD straight, SGD jagged, mini-batch wavering. It lists SGD's problems: noisy convergence, learning-rate tuning, more iterations. It should still work, since the examples come from the same distribution. Slide thirty-two adds that adaptive methods such as AdaGrad help with the learning rate, while SGD addresses the expensive gradient."),
    S(custom("Full batch, mini-batch, stochastic", p_compare(0)),
      "With one thousand examples: full batch uses all examples per step, so one pass over the data, an epoch, is a single exact but expensive step.",
      ),
    S(custom("Full batch, mini-batch, stochastic", p_compare(1)),
      "Mini-batch of ten: one epoch is one hundred steps, some noise, ten gradients per step. In practice batch sizes are thirty-two or sixty-four, computed in parallel on a graphics card."),
    S(custom("Full batch, mini-batch, stochastic", p_compare(2)),
      "SGD, batch size one: a thousand cheap, noisy steps per epoch. Stopping is the same for all: when the change is small, or after a fixed number of epochs."),
]
SCENES += pause_question(
    "You have 1000 training examples and use mini-batches of size 10. How many gradient steps are in one epoch?",
    ["1", "10", "100", "1000"], 2,
    "1000 / 10 = 100 steps per epoch. Full batch would be 1 step, SGD (batch size 1) would be 1000 steps.",
    "Pause and think. You have one thousand training examples, and you use mini-batches of size ten. How many gradient steps does one epoch have?",
    "The answer is C, one hundred. An epoch is one pass over all the data: one thousand divided by ten is one hundred batches, one step each. Full batch would be one step per epoch, and plain SGD would be one thousand.")

# ---------------- Chapter 7: Exam workshop ----------------
EXQ7 = "2026 Moed B Q7 (10 pts)"
EXQ12 = "2026 Moed B Q12 (6 pts)"
SCENES += [
    S(slide_image(EXB, 9, "2026 Moed B, Question 7 (10 points): the loss, accuracy from logits, and a spam probability.", "Exam workshop: Moed B, Question 7", crop=(0.08, 0.52, 0.92, 0.90)),
      "Exam workshop. The lecturer's Moed B, question seven, ten points. Part one, three points: which loss function trains logistic regression, and what does it measure? Part two, three points: a ten-class model, logits computed but the computer crashed before the softmax. Can he compute the accuracy from the logits alone? Part three, four points: a spam model with weights zero point five and one point two, bias minus three; a message with four links and two spelling errors. What is the probability of spam?",
      chapter="Exam workshop"),
    S(bullets("Q7 part 1: the loss (3 points)", [
        "Answer: cross-entropy loss (BCE).",
        "BCE = -[ y ln p + (1 - y) ln(1 - p) ] = minus ln of the probability the model gave to the true label.",
        "What it measures: how far the predicted distribution is from the true label (how surprised the model is).",
        "It penalizes logarithmically: a confident wrong prediction, e.g. p near 0 when y = 1, costs a huge amount; a confident right one costs about 0."],
        note="Write the formula AND the sentence about what it measures: that is what earns the 3 points."),
      "Part one: cross-entropy, binary cross-entropy for two classes. Write the formula, and say what it measures: how far the predicted distribution is from the truth, how surprised the model is. It penalizes logarithmically: a confident wrong prediction costs a lot, a confident right one almost nothing.",
      exam=EXQ7),
    S(bullets("Q7 part 2: accuracy from the logits (3 points)", [
        "Answer: YES.",
        "Softmax is monotonically increasing: a larger logit always gives a larger probability (same denominator for every class).",
        "So the class with the highest logit is the class with the highest probability: argmax of logits = argmax of softmax.",
        "Accuracy only asks 'is the most probable class the correct class?', so the argmax of the logits is enough.",
        "He could NOT compute the loss or the confidence without softmax: those need the probabilities."]),
      "Part two: yes. Softmax is monotonically increasing, the classes share one denominator, so the class with the highest logit has the highest probability. Accuracy only asks whether the most probable class is correct, so the argmax of the logits is enough. Extra point: the loss or the confidence would need the probabilities.",
      exam=EXQ7),
]
SCENES += derivation_steps("Q7 part 3: the spam probability (4 points)", [
    (r"z=w_1x_1+w_2x_2+b=0.5\cdot4+1.2\cdot2-3", "x1 = 4 links, x2 = 2 spelling errors, w1 = 0.5, w2 = 1.2, b = -3",
     "Part three. The score: w one times x one plus w two times x two plus b: zero point five times four, plus one point two times two, minus three."),
    (r"z=2+2.4-3=1.4", "two plus two point four minus three",
     "Two plus two point four minus three is one point four: positive, the spam side."),
    (r"P(y=1\,|\,x)=\sigma(1.4)=\frac{1}{1+e^{-1.4}}", "the sigmoid given in the exam, reminder: sigma(x) = 1 / (1 + e^-x)",
     "The probability of spam is the sigmoid of the score, one over one plus e to the minus the score, as the exam reminds you."),
    (r"e^{-1.4}=0.247,\qquad \frac{1}{1.247}=0.802\ \approx\ 80\%", "the official answer: about 80.2 percent spam",
     "e to the minus one point four is about zero point two four seven; one over one point two four seven is zero point eight zero two. Spam with probability about eighty percent, matching the official answer."),
], legend=[(r"x_1,x_2", "links, spelling errors"), (r"w_1,w_2", "weights 0.5, 1.2"), (r"b", "bias -3"), (r"z", "the score (logit)"), (r"\sigma", "sigmoid")], size=58, exam=EXQ7)
SCENES += [
    S(slide_image(EXBA, 5, "Official answer to Question 7: cross-entropy; argmax of logits; z = 1.4, P = 0.802.", "The official answer to Question 7", crop=(0.06, 0.04, 0.94, 0.46)),
      "The official answer: cross-entropy with the logarithmic penalty; yes, accuracy from the logits because softmax is monotonic; and z equals one point four, probability zero point eight zero two. We matched all three parts."),
    S(slide_image(EXB, 14, "2026 Moed B, Question 12 (6 points): why mini-batches, and a loss that starts falling and then fluctuates.", "Exam workshop: Moed B, Question 12", crop=(0.08, 0.255, 0.92, 0.45)),
      "Question twelve, six points. Part a: state two advantages of mini-batch SGD over full-batch for deep networks. Part b: the training loss falls during the first epochs, then fluctuates wildly and fails to converge. What is the likely learning-rate problem, and how do you fix it, for example with a scheduler?"),
    S(bullets("Q12 part a: two advantages of mini-batches (3 points)", [
        "Any two of these three:",
        "Memory efficiency: deep nets and big data do not fit in GPU memory at once; a mini-batch does.",
        "Faster updates and convergence: many small updates within an epoch, instead of ONE update per pass over all the data.",
        "Noise helps generalization: a noisy gradient can escape bad local minima and saddle points and tends to find solutions that generalize better.",
        ]),
      "Part a, any two of three. Memory: big data and deep networks do not fit in graphics memory at once, a mini-batch does. Speed: many small updates per epoch instead of one per full pass, so faster convergence. Noise: the partial gradient's noise helps escape bad local minima and saddle points and tends to generalize better.",
      exam=EXQ12),
    S(custom("Q12 part b: the learning rate", p_overshoot(0)),
      "Part b. A simple loss, w squared, with the update w becomes one minus two eta times w. The minimum is at zero.",
      ),
    S(custom("Q12 part b: the learning rate", p_overshoot(1)),
      "Small learning rate, eta zero point one: factor zero point eight. From two: one point six, one point two eight, a slow smooth descent.",
      ),
    S(custom("Q12 part b: the learning rate", p_overshoot(2)),
      "Large learning rate, eta equal to one: factor minus one. From two to minus two to two, forever. At the bottom of the valley the step overshoots from wall to wall, so the loss jumps up and down. Big steps were fine at the start, so the loss fell in the first epochs."),
    S(custom("Q12 part b: the learning rate", p_overshoot(3)),
      "So the learning rate is too high. Fix: decrease it, usually with a learning-rate scheduler: big steps first, then reduce the rate as epochs pass, for example by ten every few epochs or when the loss plateaus.",
      exam=EXQ12),
    S(slide_image(EXBA, 9, "Official answer to Question 12: three advantages; learning rate too high, use a scheduler.", "The official answer to Question 12", crop=(0.05, 0.07, 0.95, 0.62)),
      "The official answer: memory efficiency, update speed and convergence, and noise that helps generalization; and the learning rate is too high, so decrease it with a scheduler, for example gradually over epochs or on a plateau."),
]
EXQ_OLD = "Older exams: 2019 Moed A Q3 (logistic regression)"
SCENES += derivation_steps("Older exam: 2019 Moed A, Question 3", [
    (r"\beta=(-5,\,2,\,1,\,0),\quad s(x)=-5+2x_1+x_2+0\cdot x_3,\quad s(2,2,3)=1", "the test sample (2,2,3) was classified + when p(x) > c",
     "An older exam with the same sign reasoning. Weights minus five for the intercept, then two, one, zero. A point is classified plus when its probability exceeds an unknown cutoff c. The sample two, two, three was classified plus: its score is minus five plus four plus two, one."),
    (r"x_1=(2,2,0):\ s=1\ \Rightarrow\ \mathrm{same\ probability\ as\ the\ known\ }+\ \Rightarrow\ +", "the third feature has weight 0, so x1 has the same score",
     "Point two, two, zero: the third weight is zero, so the score is also one, the same probability: plus."),
    (r"x_2=(1,0,0):\ s=-3<1\ \Rightarrow\ \mathrm{cannot\ say}", "lower probability, but the cutoff c is unknown",
     "Point one, zero, zero: score minus three, a lower probability, but the cutoff is unknown: cannot say."),
    (r"x_3=(4,4,6):\ s=7>1\ \Rightarrow\ +\qquad \Rightarrow\ \mathrm{answer\ (b)}", "a higher score means a higher probability: still above the cutoff",
     "Point four, four, six: score seven, higher than one, so plus. Answer b. It is the same monotonic idea as the lecturer's question seven part two."),
], legend=[(r"\beta", "weights, first one = intercept"), (r"s", "score"), (r"c", "unknown probability cut-off")], size=54, exam=EXQ_OLD)
SCENES += [
    S(bullets("More older exams on this video", [
        "2022 Moed A Q6: does the order of the training examples matter? Logistic regression and soft-SVM run to convergence: NO (same minimizer, convex). A network trained by SGD with a fixed seed, batch size 1 or 4: YES, the visited batches change.",
        "2022 Moed B Q11: code that fits norm.cdf(X w) by gradient ascent on y log p + (1 - y) log(1 - p): a logistic-regression-type classifier (answer: logistic regression).",
        "2019 Moed B Q6: training loss far below validation loss: add regularization. It may raise the approximation error but is likely to lower the estimation error.",
        "2022 Moed B Q5: regularizing the weights of logistic regression: bias up, variance down."]),
      "More older exams. 2022 Moed A question six: does the order of the training examples matter? Not for convex logistic regression run to convergence, but yes for a network trained by SGD with a fixed seed. 2022 Moed B question eleven: code doing gradient ascent on the log-likelihood of a probability is a logistic-regression-type classifier. 2019 Moed B question six: train loss far below validation loss, add regularization: approximation error may rise, estimation error falls. 2022 Moed B question five: regularizing logistic regression raises bias and lowers variance."),
    S(bullets("Optimization questions that use SGD and step sizes", [
        "2024 Moed B Q1: worried you are stuck near a local minimum while training with SGD: increase the learning rate and run more steps (might help), restart from a different random initialization (might help).",
        "2022 Moed B Q13: f = x squared, fixed step 0.75, x0 = -2: x1 = 1, x2 = -0.5, x3 = 0.25. A fixed step can diverge or loop even for a convex f (eta = 1 bounces forever).",
        "2024 Moed B Q8: name two hyperparameters of GD training: the learning rate, and the batch size (also the number of epochs).",
        "Gradient descent only moves if the gradient is not 0: at a stationary point no step size helps."]),
      "Optimization questions. 2024 Moed B question one: stuck near a local minimum with SGD, increasing the learning rate and restarting from another random initialization might both help. 2022 Moed B question thirteen: f equal to x squared, fixed step zero point seven five, from minus two: one, minus zero point five, zero point two five; a fixed step can diverge or loop even for a convex function. 2024 Moed B question eight: two hyperparameters are the learning rate and the batch size."),
]

# ---------------- Chapter 8: Mix-ups and summary ----------------
SCENES += [
]

# ---------------- Chapter: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "The zero-one loss cannot be trained; cross-entropy can. The score is neither a distance nor a probability: distance = |score| / ||w||.",
        "Labels are -1/+1 for the zero-one loss, SVM and ridge classification, 0/1 for cross-entropy.",
        "Probability 1/2 means score 0. A larger w gives a steeper sigmoid, not a different border.",
        "Gradient w.r.t. the logits is p - y; w.r.t. the weights it is (p - y) x^T: do not forget x.",
        "With two classes, softmax is the sigmoid of the difference.",
        "An epoch is one pass over the data: N / B steps with batch size B."]),
      "Common mix-ups. One: the zero-one loss cannot be trained, cross-entropy can, and the score is neither a distance nor a probability: distance is the absolute score over the length of w. "
      "Two: labels are minus one and plus one for the zero-one loss, SVM and ridge classification, and zero and one for cross-entropy. "
      "Three: probability one half means score zero, and a larger w gives a steeper sigmoid, not a different border. "
      "Four: the gradient with respect to the logits is p minus y, and with respect to the weights it is p minus y times x transposed, so do not forget the x. "
      "Five: with two classes, softmax is the sigmoid of the difference. Six: an epoch is one pass over the data, N over B steps.", chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "0-1 loss: staircase, gradient 0. Score s = w.x + b, signed distance s / ||w|| (example: score 5, distance 1).",
        "Sigmoid: fever example 0.27, 0.5, 0.73, 0.95. Loss -ln(probability of the true class): 0.31 (sick at 0.73), 1.31 (healthy).",
        "Softmax e^zk / sum: (2, 1, 0) gives 0.665, 0.245, 0.090. Gradient w.r.t. logits p - y, w.r.t. W (p - y) x^T.",
        "Ridge classification: sign of a ridge fit to -1/+1.",
        "GD uses N gradients per step; SGD one random example; mini-batch is the compromise.",
        "Exam: 2026 Moed B Q7 (loss, argmax of logits, spam sigmoid) and Q12 (mini-batch, learning rate too high)."]),
      "Summary. The zero-one loss is a staircase, so gradient descent never moves. The score is w dot x plus b, and the signed distance is the score over the length of w: score five, distance one. "
      "The sigmoid turns a score into a probability, zero point two seven, zero point five, zero point seven three, zero point nine five in the fever example, and the loss is minus the log of the probability of the true class. "
      "Softmax extends this to many classes, and the gradient of the loss with respect to the logits is p minus y. Ridge classification takes the sign of a ridge fit to minus one and plus one. "
      "Full gradient descent needs N gradients per step, SGD uses one random example, and mini-batches are the compromise. In the exam: Moed B questions seven and twelve."),
    S(bullets("Answer from memory before video 12", [
        "1. Why can gradient descent not minimize the zero-one loss? For the line 3x1 + 4x2 - 5 and the patient (2, 1): score, length of w, distance, nearest point.",
        "2. Fever model: probability of sick at 39 degrees, the loss if he is healthy, and the cross-entropy formula. Softmax of (2, 1, 0) and the gradient p - y when the true class is 3.",
        "3. Explain SGD, mini-batch and epoch for 1000 examples and batch size 10; why a too-high learning rate makes the loss fluctuate, and the fix."]),
      "Before video twelve, answer from memory. One: why can gradient descent not minimize the zero-one loss? For the line three x one plus four x two minus five and the patient at two, one, give the score, the length of w, the distance and the nearest point. "
      "Two: for the fever model, the probability of sick at thirty-nine degrees, the loss if he is healthy, and the cross-entropy formula; and the softmax of two, one, zero with the gradient p minus y when the true class is three. "
      "Three: explain SGD, mini-batch and epoch for a thousand examples and batch size ten, and why a too-high learning rate makes the loss fluctuate, and the fix. Next video: the support vector machine."),
]

QUESTIONS = [{'q': 'One sick patient, x = 2, y = +1. We run gradient descent on the 0-1 loss starting at w = -1. What happens?',
  'options': ['w moves up to 0 in one step', 'w stays at -1 forever', 'w jumps to +1', 'w oscillates between -1 and +1'],
  'answer': 1,
  'explain': 'The 0-1 loss is a step function of w: flat (slope 0) on both sides and not differentiable at the jump. Each update is alpha '
             'x 0 = 0, so w never moves. (Lecture 5, slides 3-4.)',
  'exam': True},
 {'q': 'Which loss can be minimized with gradient (or subgradient) descent for a linear classifier h(x) = sign(w . x)?',
  'options': ['The average of 1[h(x_i) != y_i]',
              'The average of (h(x_i) - y_i)^2',
              'The average cross-entropy of sigma(w . x_i) against y_i',
              'The number of misclassified training examples'],
  'answer': 2,
  'explain': 'The first, second and fourth are piecewise constant in w (they only see the sign of w . x), so their gradient is 0 or '
             'undefined. Cross-entropy of the sigmoid output is smooth. (Like the "which loss for subgradient descent" questions in 2018 '
             'Moed A Q4 and 2019 Moed A Q10; 2018 Moed B Q4 is the perceptron-loss version. See notes/exams_older.md.)',
  'exam': True},
 {'q': 'For w = (6, 8), b = -10 and the point x = (2, 1): what is the score and what is the distance from x to the line?',
  'options': ['score 10, distance 10', 'score 10, distance 1', 'score 5, distance 1', 'score 10, distance 0.1'],
  'answer': 1,
  'explain': 'Score = 6*2 + 8*1 - 10 = 10. Length of w = sqrt(36 + 64) = 10. Distance = score / length = 1. This is the lecture line 3x1 + '
             '4x2 - 5 = 0 with w and b doubled: the same line, so the distance is the same, 1, while the score doubled.'},
 {'q': 'Which of these is the loss used to train logistic regression, and what does it measure?',
  'options': ['Squared error; the distance between the score and the label',
              'Cross-entropy (BCE); minus the log of the probability the model gave to the true class',
              '0-1 loss; the number of mistakes',
              'Hinge loss; the distance to the margin'],
  'answer': 1,
  'explain': 'Binary cross-entropy: l = -[y ln p + (1 - y) ln(1 - p)]. It penalizes logarithmically when the model gives a low probability '
             'to the true label. (Like 2026 Moed B, Q7.1.)',
  'exam': True},
 {'q': 'Softmax of the scores z = (2, 1, 0). Which probabilities do we get?',
  'options': ['(0.665, 0.245, 0.090)', '(0.5, 0.33, 0.17)', '(0.67, 0.33, 0.0)', '(0.8, 0.15, 0.05)'],
  'answer': 0,
  'explain': 'e^z = (7.389, 2.718, 1.000), sum 11.107, so p = (0.665, 0.245, 0.090). They add up to 1. (Lecture 5, slide 20.)'},
 {'q': 'A researcher has the logits of a 10-class logistic regression on a test set but not the softmax outputs. Can he compute the '
       'accuracy?',
  'options': ['No, accuracy needs the probabilities',
              'Yes, because softmax is monotonically increasing so the largest logit is the most probable class',
              'Yes, but only if the logits are all positive',
              'Only for two classes'],
  'answer': 1,
  'explain': 'All classes share the same softmax denominator and e^z is increasing, so argmax of logits = argmax of probabilities. (The lecturer '
             '2026 Moed B, Q7.2.) He could not compute the loss without softmax.',
  'exam': True},
 {'q': 'Spam model: w1 = 0.5, w2 = 1.2, b = -3. A message has 4 links and 2 spelling errors. P(spam) = sigma(z) with sigma(x) = 1/(1 + '
       'e^-x). Which is right?',
  'options': ['z = 1.4, P about 0.80', 'z = 1.4, P about 0.20', 'z = -1.4, P about 0.80', 'z = 5, P about 0.99'],
  'answer': 0,
  'explain': 'z = 0.5*4 + 1.2*2 - 3 = 1.4, and sigma(1.4) = 1/(1 + 0.247) = 0.802. (2026 Moed B, Q7.3.)',
  'exam': True},
 {'q': 'For softmax followed by cross-entropy with true class c, what is the gradient of the loss with respect to the logit z_j?',
  'options': ['p_j for j different from c, and p_c - 1 for j = c',
              'p_j - 1 for every j',
              '-1 / p_c for every j',
              'p_j (1 - p_j) for every j'],
  'answer': 0,
  'explain': 'Softmax Jacobian dp_i/dz_j = p_i (delta_ij - p_j), then chain rule through -ln p_c: the gradient is p - y with y one-hot. '
             '(Recitation 7, slide 3.)'},
 {'q': 'z = (2, 1, 0) and the true class is 3. What is the gradient with respect to the logits?',
  'options': ['(0.665, 0.245, -0.910)', '(0.665, 0.245, 0.090)', '(-0.335, 0.245, 0.090)', '(0, 0, -1)'],
  'answer': 0,
  'explain': 'p - y = (0.665, 0.245, 0.090) - (0, 0, 1) = (0.665, 0.245, -0.910). The entries add up to 0.'},
 {'q': 'You have N = 1000 training examples and use mini-batches of size B = 10. How many gradient steps does one epoch have, and what is '
       'plain SGD?',
  'options': ['100 steps; SGD is batch size 1 (1000 steps per epoch)',
              '10 steps; SGD is batch size 10',
              '1000 steps; SGD is batch size 1000',
              '100 steps; SGD uses all the data'],
  'answer': 0,
  'explain': 'An epoch is one pass over the data: N / B = 100 steps. SGD is B = 1 (1000 steps per epoch), full-batch GD is B = N (1 step '
             'per epoch).'},
 {'q': 'Training loss falls during the first epochs, then fluctuates wildly and does not converge. What is the most likely problem and the '
       'fix?',
  'options': ['Learning rate too high: reduce it, for example with a learning-rate scheduler',
              'Learning rate too low: increase it',
              'The model is too small: add layers',
              'Full batch is used: increase the batch size to 1'],
  'answer': 0,
  'explain': 'Big steps are fine at the start but overshoot from wall to wall at the bottom of the valley. Decrease the learning rate over '
             'the epochs (scheduler). (Like 2026 Moed B, Q12b.)',
  'exam': True},
 {'q': 'Why can gradient descent not train on the 0-1 loss, and what do we do instead? Use the one-patient example.',
  'open': True,
  'explain': 'One sick patient, x = 2: the loss of w is 1 for w < 0 and 0 for w > 0, a step. The slope is 0 on both flat parts and '
             'undefined at the jump, so from w0 = -1 every gradient step is alpha x 0 = 0 and w never moves. With many patients the loss '
             'is a sum of steps, still flat. Instead we predict a probability, p = sigma(w . x + b), and train on the smooth cross-entropy '
             'loss -ln(p of the true class), which has a slope everywhere. (Lecture 5, slides 3-4 and 17.)'},
 {'q': 'Name two advantages of mini-batch SGD over full-batch gradient descent when training deep networks.',
  'open': True,
  'explain': 'Any two of: (1) memory efficiency, a mini-batch fits in GPU memory while the whole data set does not; (2) faster updates and '
             'convergence: many small updates per epoch instead of one per pass over all the data; (3) the noise of the partial gradient '
             'helps escape bad local minima and saddle points and tends to generalize better. (2026 Moed B, Q12a.)'},
 {'q': 'Derive the gradient of the softmax cross-entropy loss with respect to the logits, and compute it for z = (2, 1, 0) with true class '
       '2.',
  'open': True,
  'explain': 'Let p_i = e^z_i / S. For i different from j, dp_i/dz_j = -p_i p_j; for i = j, dp_i/dz_i = p_i (1 - p_i). The loss is -ln '
             'p_c, so dl/dz_j = -(1/p_c) dp_c/dz_j: for j different from c this is p_j, for j = c it is p_c - 1. Hence the gradient is p - '
             'y. For z = (2,1,0), c = 2: p = (0.665, 0.245, 0.090), gradient (0.665, -0.755, 0.090), which adds up to 0. (Recitation 7, '
             'slide 3.)'}]

EXAM_FOCUS = ['Compute a probability from a score by hand: z = w . x + b, then sigma(z) = 1 / (1 + e^-z). The lecturer asked exactly this in Moed B Q7.3 '
 '(spam, z = 1.4, probability 0.80).',
 'Explain why the 0-1 loss cannot be trained with gradient descent (flat, gradient 0 or undefined), and be able to say which given loss is '
 "trainable (older exams, 'which loss for subgradient descent').",
 'Score versus distance: distance = |score| / ||w||, the score scales with w but the line and the distance do not. Needed again for the '
 'SVM margin in video 12.',
 '2026 Moed B Q7 in full: name the loss (cross-entropy: minus log of the probability of the true class); accuracy from the logits '
 '(softmax is increasing, so argmax of logits = argmax of probabilities); and the sigmoid calculation (z = 1.4, P = 0.80).',
 '2026 Moed B Q12: two advantages of mini-batches (memory, faster updates, noise that helps generalization), and diagnosing a learning '
 'rate that is too high (loss falls then fluctuates; decrease it, use a scheduler).',
 'Softmax by hand: exponentials, sum, divide. Example z = (2,1,0) gives 0.665, 0.245, 0.090; the loss is minus ln of the true-class '
 'probability. K = 2 is the sigmoid of the difference.',
 'Be able to derive the gradient p - y of softmax plus cross-entropy (Recitation 7) and to explain SGD versus mini-batch versus full-batch '
 '(steps per epoch, noise, cost).']

EXAM_PRACTICE = ['2026 Moed B, Question 7 (10 pts): exams/IML_2026_Moed_B.pdf, page 9; official answer: exams/IML_2026_Moed_B_Answer.pdf, '
 'page 5.',
 '2026 Moed B, Question 12 (6 pts): exams/IML_2026_Moed_B.pdf, page 14; official answer: exams/IML_2026_Moed_B_Answer.pdf, '
 'page 9 (the learning-rate scheduler idea is also in video 14).',
 '2026 Moed A, Question 8 (logistic regression vs hard SVM, a far point; accuracy under imbalance): exams/IML_2026_Moed_A.pdf; '
 'official answer: exams/IML_2026_Moed_A_Answer.pdf (solved in video 12).',
 '2026 Moed B, Question 11b and 11c (SGD for ridge, the single-example update): exams/IML_2026_Moed_B.pdf; official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf (solved in video 10).',
 'Older exams, no official solutions (our answers in notes/exams_older.md): 2019 Moed A Q3 (sign reasoning), 2019 Moed B Q6, 2022 Moed A '
 'Q6 (does the order of the training examples matter?), 2022 Moed B Q5, Q11 and Q13, 2024 Moed B Q1.',
 "Older exams, no official solutions (our answers in notes/exams_older.md): 2018 Moed A Q4 and 2019 Moed A Q10 ('which loss is suitable "
 "for subgradient descent') and 2018 Moed B Q4 (the perceptron-loss version), 2019 Moed A Q3 (logistic regression, sign reasoning with "
 'beta = (-5, 2, 1, 0)).']

RECITATION_PRACTICE = ['Lecture 5, slide 3: redo the one-patient 0-1 loss example for a healthy patient (y = -1, x = 2) and find where the loss is 0 and where '
 'it is 1.',
 'Lecture 5, slide 14: for the line 3x1 + 4x2 - 5 = 0, compute score, distance and nearest point for the patients (1, 2) and (0, 0). '
 '(Answers: score 6, distance 1.2; score -5, distance -1.)',
 'Lecture 5, slide 16: with z = t - 38, compute p(sick) for t = 36, 38, 40, 42 and the loss of each patient if he is sick.',
 'Recitation 6, slide 17: write the BCE for three patients of your own and compute the average loss.',
 'Exercise 3, 6.3 Q1/Q3: logistic regression (score to probability, log loss) and why it beats ridge-as-classifier',
 'Recitation 7, slide 3: derive the gradient p - y yourself, then check with z = (3, 0, -1) and true class 1: p = (0.936, 0.047, 0.017), '
 'gradient (-0.064, 0.047, 0.017), loss 0.066; with true class 3 the loss is 4.07.',
 'Recitation 7, slide 4: build the 3 x 3 gradient matrix for x = (1, 3, -2), logits (2, 1, 0), true class 2, and check that every column '
 'adds up to 0.',
 'Recitation 6, slide 20: compute the softmax of the logits (10, 7, 1, 12) by hand (subtract 12 first) and the loss for each possible true '
 'class (about 2.13, 5.13, 11.1, 0.13).',
 'Recitation 5, slides 32-34: write the SGD and mini-batch update rules, and say how many steps one epoch has for N = 1000 and batch sizes '
 '1, 10 and 1000.',
 'Exercise 3, Sec 6: softmax + cross-entropy, SGD with mini-batches of 32, learning rate choice and step decay in the multiclass '
 'experiment (6.4 Q1-Q2)']

CHEATSHEET = ['0-1 loss: l = 1[y (w . x) < 0], y in {-1, +1}. Piecewise constant: gradient 0 (or undefined at the jump), so GD never moves. Cannot be '
 'trained.',
 'Score (logit): s = w . x + b. Sign = side of the hyperplane, size = depth. Signed distance = s / ||w||.',
 'Nearest point on the plane: x - (s / ||w||) (w / ||w||). Example 3x1 + 4x2 - 5 = 0, x = (2,1): s = 5, ||w|| = 5, distance 1, nearest '
 'point (1.4, 0.2).',
 'Sigmoid: sigma(s) = 1 / (1 + e^-s), values in (0, 1), sigma(0) = 0.5, sigma(-s) = 1 - sigma(s). Logistic regression: p(1 | x) = sigma(w '
 '. x + b).',
 'Fever example z = t - 38: p(sick) = 0.27 (t=37), 0.50 (38), 0.73 (39), 0.95 (41). With w = 2: 0.88 at t = 39.',
 'BCE: l = -[y ln p + (1 - y) ln(1 - p)] = -ln(probability of the true class), y in {0, 1}.',
 'Loss values: p = 0.95: 0.05; 0.73: 0.31; 0.5: 0.69; 0.27: 1.31; 0.05: 3.0. The same prediction p(sick) = 0.73 costs 0.31 if sick, 1.31 '
 'if healthy.',
 'Softmax: Soft(k | z) = e^z_k / sum_j e^z_j, with z_k = w_k . x. Positive, sums to 1, keeps the order (argmax of logits = argmax of '
 'probabilities).',
 'Example z = (2,1,0): e^z = (7.39, 2.72, 1.00), sum 11.11, p = (0.665, 0.245, 0.090). Losses -ln p: 0.41, 1.41, 2.41.',
 'K = 2: Soft(1 | z) = sigmoid(z1 - z2). Equal scores: probability 1/K each. Subtract max(z) before exponentiating (same result, no huge '
 'numbers).',
 'Gradient w.r.t. logits: p - y (j != c: p_j; j = c: p_c - 1). W.r.t. W: (p - y) x^T (K x (d+1)). Binary: (p - y) x and p - y.',
 'Ridge classification: ridge regression on y in {-1,+1}, closed form w = (X^T X + lambda I)^(-1) yx, predict sign(w . x).',
 'GD: N gradients per step. SGD: w <- w - alpha grad l_i (one random example). Mini-batch: average over B examples; steps per epoch = N / '
 'B.',
 'Mini-batch advantages (The lecturer B Q12a): memory, faster updates, helpful noise. Loss falls then fluctuates: learning rate too high, '
 'decrease it (scheduler).']

FLASHCARDS = [{'front': 'Why can gradient descent not minimize the 0-1 loss?',
  'back': 'It is piecewise constant in w: the gradient is 0 where it is defined (loss 0 or 1) and undefined at the jump. So each GD step '
          'is alpha x 0 and w never moves.',
  'exam': True},
 {'front': 'What is the score (logit) of a patient x?',
  'back': 's = w . x + b. Sign = which side of the hyperplane, size proportional to the distance from it.',
  'exam': False},
 {'front': 'Signed distance of x from the hyperplane w . z + b = 0?',
  'back': '(w . x + b) / ||w|| = score / ||w||. Derivation: nearest point x + k w/||w||, plug into the plane, k = -(w . x + b)/||w||.',
  'exam': False},
 {'front': 'Line 3x1 + 4x2 - 5 = 0, point (2, 1): score, distance, nearest point?',
  'back': 'Score 5, ||w|| = 5, distance 1, nearest point (2,1) - (0.6, 0.8) = (1.4, 0.2). Doubling (w, b): score 10, ||2w|| = 10, distance '
          'still 1.',
  'exam': False},
 {'front': 'Define the sigmoid and its range.',
  'back': 'sigma(s) = 1 / (1 + e^-s). Any real s in, a number in (0, 1) out. sigma(0) = 0.5, sigma(-s) = 1 - sigma(s).',
  'exam': True},
 {'front': 'Logistic regression model for two classes?',
  'back': 'p(y = 1 | x) = sigma(w . x + b), p(y = 0 | x) = 1 - p(1 | x). Predict 1 iff p > 0.5 iff score > 0: the boundary is still the '
          'hyperplane.',
  'exam': False},
 {'front': 'Fever model z = t - 38: p(sick) at t = 37, 38, 39, 41?',
  'back': '0.27, 0.50, 0.73, 0.95. With w = 2 (z = 2(t - 38)), t = 39 gives 0.88: steeper, more confident, the same 50 percent point at '
          '38.',
  'exam': False},
 {'front': 'Loss of a sick patient with p(sick) = 0.73, and of a healthy one with the same p?',
  'back': '-ln 0.73 = 0.31 if sick; -ln 0.27 = 1.31 if healthy. Other values: p = 0.5 gives 0.69, p = 0.95 gives 0.05, p = 0.05 gives 3.0.',
  'exam': False},
 {'front': 'What does doubling (w, b) do?',
  'back': 'Same hyperplane and same distances, but the scores double: the sigmoid is steeper, the model more confident.',
  'exam': False},
 {'front': 'Write softmax and its two key properties.',
  'back': 'Soft(k | z) = e^z_k / sum_j e^z_j. Every value is in (0,1) and they sum to 1. It also keeps the order of the scores.',
  'exam': False},
 {'front': 'Softmax of z = (2, 1, 0), and the losses?',
  'back': 'p = (0.665, 0.245, 0.090). Loss = -ln p of the true class: 0.41, 1.41, 2.41 for true class 1, 2, 3.',
  'exam': True},
 {'front': 'Softmax with only 2 classes?',
  'back': 'The sigmoid of the difference: Soft(1 | z) = 1 / (1 + e^-(z1 - z2)) = sigma(z1 - z2).',
  'exam': False},
 {'front': 'Can accuracy be computed from the logits alone (no softmax)?',
  'back': 'Yes. Softmax is monotonically increasing, so the largest logit is the most probable class: argmax of logits = argmax of '
          'probabilities. (2026 Moed B Q7.2.) The loss, however, needs the probabilities.',
  'exam': True},
 {'front': 'Spam probability with w1 = 0.5, w2 = 1.2, b = -3, 4 links, 2 errors?',
  'back': 'z = 0.5*4 + 1.2*2 - 3 = 1.4, P = sigma(1.4) = 0.802 (2026 Moed B Q7.3).',
  'exam': True},
 {'front': 'Which loss trains logistic regression and what does it measure?',
  'back': 'Cross-entropy (BCE for two classes): minus the log of the probability given to the true label. It penalizes confident wrong '
          'predictions logarithmically. (2026 Moed B Q7.1.)',
  'exam': True},
 {'front': 'Gradient of softmax + cross-entropy w.r.t. the logits?',
  'back': 'p - y (prediction minus one-hot label): p_j for j != c and p_c - 1 for the true class. Its entries add up to 0.',
  'exam': False},
 {'front': 'Gradient of the loss w.r.t. the weight matrix W?',
  'back': '(p - y) x^T, a K x (d+1) outer product. Entry (i,j) = (p_i - y_i) x_j. Each column adds up to 0. The bias column is p - y.',
  'exam': False},
 {'front': 'What is ridge classification?',
  'back': 'Ridge regression on labels y in {-1,+1}; classify by the sign of the score. Closed form w = (X^T X + lambda I)^(-1) yx; similar '
          'to logistic regression but less well grounded; choose lambda on a validation set.',
  'exam': False},
 {'front': 'GD vs SGD vs mini-batch?',
  'back': 'GD: gradient over all N examples per step (exact, expensive). SGD: one random example per step (cheap, noisy). Mini-batch: B '
          'examples per step (compromise). Steps per epoch: 1, N, N / B.',
  'exam': False},
 {'front': 'Mini-batch advantages over full batch (2026 Moed B Q12a)?',
  'back': 'Any two: memory efficiency (fits in GPU memory), faster updates and convergence (many steps per epoch), noise that helps escape '
          'bad minima and generalize better.',
  'exam': True},
 {'front': 'Loss falls then fluctuates wildly: why, and what to do? (2026 Moed B Q12b)',
  'back': 'Learning rate too high: it overshoots from wall to wall near the minimum. Decrease it, e.g. a learning-rate scheduler (reduce '
          'over epochs or on a plateau).',
  'exam': True},
 {'front': 'How many steps in one epoch with N = 1000 and batch size 10?',
  'back': '100 (N / B). Full batch: 1 step. SGD (B = 1): 1000 steps.',
  'exam': False}]
