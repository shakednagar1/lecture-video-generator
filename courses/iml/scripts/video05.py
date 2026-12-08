from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

C1, C0 = CYAN, PINK          # class 1 / class 0
CL = [CYAN, PINK, GREEN, ORANGE, TEAL]   # cluster colours
CLP = [PALE_TE, PALE_PK, PALE_GR, PALE_OR, PALE_TE]
S = Scene

# ======================================================================
# generic drawing helpers
# ======================================================================
def dot(d, c, lab, r=18, fs=22, col=None):
    x, y = c
    if col is not None:
        d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=col)
        if lab not in (None, ""):
            center_text(d, x, y - 1, str(lab), fs, BG, True)
    elif lab == 1:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
        center_text(d, x, y - 1, "1", fs, BG, True)
    elif lab == 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)
        center_text(d, x, y - 1, "0", fs, C0, True)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)

def tri(d, c, col, r=20, label=None, fs=24):
    x, y = c
    d.polygon([(x, y - r), (x - r * 0.95, y + r * 0.75), (x + r * 0.95, y + r * 0.75)], fill=col, outline=INK)
    if label: center_text(d, x, y + r + 20, label, fs, col, True)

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

def caption_box(d, text, y0=915, y1=1000, size=34, fill=PALE_OR, outline=ORANGE):
    box(d, (100, y0, W - 100, y1), text, fill=fill, outline=outline, size=size)

def tline(d, y, x0, x1, lo, hi, ticks, tick_fs=26, fmt=str):
    d.line([(x0, y), (x1, y)], fill=GREY, width=4)
    tx = lambda t: x0 + (t - lo) / (hi - lo) * (x1 - x0)
    for t in ticks:
        d.line([(tx(t), y - 8), (tx(t), y + 8)], fill=GREY, width=3)
        center_text(d, tx(t), y + 32, fmt(t), tick_fs, GREY)
    return tx

def plane(d, rect, xlim, ylim, xlab="", ylab="", ticks=True, frame=PANEL2, edge=EDGE, tf=22):
    """draw a plot frame; returns mapping (x, y) -> pixel."""
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=10, fill=frame, outline=edge, width=2)
    mp = lambda p: (x0 + (p[0] - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0), y1 - (p[1] - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0))
    if xlab: center_text(d, (x0 + x1) / 2, y1 + 26, xlab, 26, GREY)
    if ylab: d.text((x0, y0 - 34), ylab, font=font(26), fill=GREY)
    return mp

def stext(d, xy, text, size=34, color=INK, bold=False, maxw=1700):
    return text_block(d, xy, text, size, color, bold, maxw=maxw)

def ent(counts):
    n = sum(counts)
    return -sum(c / n * math.log2(c / n) for c in counts if c > 0) if n else 0.0

def gini(counts):
    n = sum(counts)
    return 1 - sum((c / n) ** 2 for c in counts) if n else 0.0

def card(d, xy, title, body, col, tsize=38, bsize=32, fill=CARD):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=fill, outline=col, width=4)
    d.text((x0 + 26, y0 + 18), title, font=font(tsize, True), fill=col)
    text_block(d, (x0 + 26, y0 + 18 + int(tsize * 1.5)), body, bsize, INK, maxw=(x1 - x0) - 52)

def code_card(d, xy, lines, size=30, hl=None):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=14, fill=BG, outline=EDGE, width=3)
    y = y0 + 18
    for i, l in enumerate(lines):
        col = ORANGE if (hl is not None and i in (hl if isinstance(hl, (list, tuple, set)) else [hl])) else INK
        d.text((x0 + 24, y), l, font=font(size, mono=True), fill=col)
        y += int(size * 1.4)

def where_strip(d, cur, y=290):
    names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
    x0, x1 = 200, 1720
    d.line([(x0, y), (x1, y)], fill=DIM, width=4)
    for i, n in enumerate(names):
        x = x0 + (x1 - x0) * i / 6
        c = i == cur
        pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if c else CARD), outline=(PURPLE if c else EDGE), color=(PURPLE if c else GREY), size=30, bold=c)
    center_text(d, 200 + (1720 - 200) * cur / 6, y - 75, "we are here", 28, ORANGE, True)

def mark(scenes, idx, note):
    """set the exam badge on one scene of a list (derivation_steps would put it on all)."""
    scenes[idx].exam = note

def bullets2(title, items, y0=235, size=44, maxw=1650):
    """bullets that start lower (y0), for scenes that carry the exam badge in the top right."""
    def f(ctx):
        im, d = base(ctx, title)
        y = y0
        for it in items:
            sub = it.startswith("  ")
            x = 160 if sub else 100
            sz = size - 6 if sub else size
            d.ellipse([x, y + sz * 0.45, x + 14, y + sz * 0.45 + 14], fill=PURPLE)
            y = text_block(d, (x + 40, y), it.strip(), sz, INK, maxw=maxw - x) + 16
        return im
    return f


L2 = "Lecturs/iml_2026_27_week02_student.pdf"
L3 = "Lecturs/iml_2026_27_week03_student.pdf"
R2 = "Recitations/Recitation 2 - Convexity, KNN, KMeans.pdf"
R4 = "Recitations/Recitation 4 - Decision trees, VC dimensions.pdf"
EXBQ = "exams/IML_2026_Moed_B.pdf"

EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

VIDEO = {
    "id": "v05-retrieval-anomaly-kmeans",
    "number": 5,
    "lecture": "2-3",
    "lecture_title": "Distances: retrieval, anomalies and clustering",
    "title": "Retrieval, anomaly detection and K-means",
    "subtitle": "The same distances as nearest neighbours, used to search, to spot the odd one out, and to group unlabelled data. Then the K-means algorithm, why it works, worked examples, and a complete workshop on the lecturer's 2026 Moed B Question 1.",
    "source": "Week 2, slides 40-54 (identical to Week 3, slides 3-17)",
    "recitation": "Recitation 2, slides 18-29; Recitation 4, slides 4-9; Exercise 2, anomaly detection part",
}

rng = np.random.RandomState(7)


# ======================================================================
# painters for video 5a
# ======================================================================
def p_where(step):
    def p(d, im):
        where_strip(d, 2)
        cards = [("Week 1", "Prophets, risk, ERM, overfitting, PAC.\nThe language we use to talk about learning.", CYAN),
                 ("Video 4", "Nearest neighbours: turn each item into numbers, measure a distance, copy the label of the closest example.", TEAL),
                 ("This video", "Same distances, three new jobs:\nsearch, spot the odd one out, and group unlabelled data (K-means).", ORANGE)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 36, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_distrecap(step):
    def p(d, im):
        text_block(d, (100, 160), "Two vectors: f1 = (1, 2, 3) and f2 = (2, 2, 1)", 40, INK, True)
        rows = [(r"L_2=\sqrt{\sum_s |f_1^s-f_2^s|^2}", r"\sqrt{1+0+4}=\sqrt{5}\approx 2.24", CYAN),
                (r"L_1=\sum_s |f_1^s-f_2^s|", r"1+0+2=3", TEAL),
                (r"L_\infty=\max_s |f_1^s-f_2^s|", r"\max(1,0,2)=2", GREEN),
                (r"L_0=\sum_s \mathbf{1}[f_1^s\neq f_2^s]", r"2\ \ \mathrm{(two\ coordinates\ differ)}", ORANGE),
                (r"1-\frac{f_1\cdot f_2}{\|f_1\|\,\|f_2\|}", r"1-\frac{9}{\sqrt{14}\cdot 3}\approx 0.20", PINK)]
        for i, (a, b, c) in enumerate(rows[:step]):
            y = 250 + i * 138
            d.rounded_rectangle([100, y - 8, W - 100, y + 118], radius=14, fill=CARD, outline=c, width=3)
            formula(im, (140, y + 55), [(a, INK)], 56, "lm", maxw=820)
            formula(im, (1060, y + 55), [(b, c)], 56, "lm", maxw=700)
    return p

def p_bowlintro(step):
    def p(d, im):
        mp = plane(d, (200, 220, 1100, 820), (-0.5, 5.5), (0, 30), "c (candidate centre)", "L(c)")
        xs = np.linspace(0, 5.2, 80)
        pts = [mp((x, 3 * x * x - 14 * x + 21)) for x in xs]
        if step >= 1:
            d.line(pts, fill=CYAN, width=5)
        for c, col in [(2, ORANGE), (3, PINK)][:max(0, step - 1)]:
            v = 3 * c * c - 14 * c + 21
            p0, p1 = mp((c, 0)), mp((c, v))
            dashed(d, p0, p1, col, 3)
            dot(d, p1, None, 10, 10, col)
            center_text(d, mp((c, 0))[0] + (-110 if c == 2 else 110), 770, f"c={c}: L={v}", 28, col, True)
        if step >= 4:
            c = 7 / 3
            p1 = mp((c, 14 / 3))
            dashed(d, mp((c, 0)), p1, GREEN, 4)
            dot(d, p1, None, 13, 10, GREEN)
            d.line([(p1[0] - 110, p1[1]), (p1[0] + 110, p1[1])], fill=GREEN, width=4)
            center_text(d, p1[0], 800, "flat: slope 0", 28, GREEN, True)
            text_block(d, (1160, 790), "best: c = 7/3, L = 4.67", 36, GREEN, True, maxw=660)
        text_block(d, (1160, 230), "Cluster with three points:\n1, 2 and 4", 38, INK, True, maxw=700)
        tx = tline(d, 380, 1180, 1800, 0, 5, [0, 1, 2, 3, 4, 5], 24)
        for v in (1, 2, 4): dot(d, (tx(v), 380), None, 15, 10, CYAN)
        if step >= 2:
            text_block(d, (1160, 470), "L(c) is the sum of squared distances from the centre c to the three points.", 32, GREY, maxw=660)
        if step >= 3:
            text_block(d, (1160, 640), "c = 2 gives 1 + 0 + 4 = 5.\nc = 3 gives 4 + 1 + 1 = 6.\nWhich c is the very best?", 34, INK, maxw=660)
    return p

def blob(n, cx, cy, s, seed):
    r = np.random.RandomState(seed)
    return [(cx + r.randn() * s, cy + r.randn() * s) for _ in range(n)]

RETR_PTS = [(p[0], p[1]) for p in (np.random.RandomState(11).rand(34, 2) * [8, 6])]
RETR_Q = (4.6, 3.3)
RETR_ORD = sorted(range(len(RETR_PTS)), key=lambda i: math.dist(RETR_PTS[i], RETR_Q))

def p_retr(step, K=3):
    def p(d, im):
        mp = plane(d, (140, 200, 1140, 880), (-0.3, 8.3), (-0.3, 6.3))
        near = RETR_ORD[:K]
        for i, q in enumerate(RETR_PTS):
            col = GREY
            if step >= 3 and i in near: col = GREEN
            dot(d, mp(q), None, 13, 10, col)
        if step >= 1:
            qx, qy = mp(RETR_Q)
            d.polygon([(qx, qy - 26), (qx + 22, qy), (qx, qy + 26), (qx - 22, qy)], fill=ORANGE, outline=INK)
            center_text(d, qx, qy - 48, "query", 28, ORANGE, True)
        if step >= 2:
            R = math.dist(mp(RETR_Q), mp(RETR_PTS[RETR_ORD[K - 1]])) + 20
            d.ellipse([mp(RETR_Q)[0] - R, mp(RETR_Q)[1] - R, mp(RETR_Q)[0] + R, mp(RETR_Q)[1] + R], outline=ORANGE, width=3)
        if step >= 3:
            for rank, i in enumerate(near):
                d.line([mp(RETR_Q), mp(RETR_PTS[i])], fill=GREEN, width=4)
                x, y = mp(RETR_PTS[i]); center_text(d, x + 24, y - 26, str(rank + 1), 30, GREEN, True)
        txt = ["The database: every example is a point (a vector of features).",
               "A query arrives: something we want to find similar items to. It is represented in the same way.",
               "Measure the distance from the query to every item and sort. Keep the K closest (here K = 3).",
               "Return them. No labels, no vote: the answer IS the neighbours."][min(step, 3)]
        text_block(d, (1190, 230), txt, 38, INK, maxw=600)
    return p

MOV = [("A", 9, 1), ("B", 8, 3), ("C", 2, 9), ("D", 3, 8), ("E", 5, 5)]
MQ = (7, 2)
def p_movies(step):
    def p(d, im):
        mp = plane(d, (130, 230, 830, 850), (0, 10), (0, 10), "action score", "romance score")
        for n, a, r in MOV:
            hl = step >= 2 and n in ("A", "B")
            dot(d, mp((a, r)), n, 22, 26, GREEN if hl else CYAN)
        qx, qy = mp(MQ)
        d.polygon([(qx, qy - 26), (qx + 22, qy), (qx, qy + 26), (qx - 22, qy)], fill=ORANGE, outline=INK)
        center_text(d, qx + 10, qy + 52, "query", 26, ORANGE, True)
        x = [900, 1090, 1400]
        for i, h in enumerate(["movie", "(action, romance)", "distance to (7, 2)"]):
            d.text((x[i], 240), h, font=font(30, True), fill=PURPLE)
        dist = {n: math.dist((a, r), MQ) for n, a, r in MOV}
        order = sorted(MOV, key=lambda m: dist[m[0]]) if step >= 2 else MOV
        for i, (n, a, r) in enumerate(order):
            y = 300 + i * 110
            top = step >= 2 and i < 2
            d.rounded_rectangle([890, y - 10, 1840, y + 80], radius=12, fill=(PALE_GR if top else CARD), outline=(GREEN if top else EDGE), width=3)
            d.text((910, y + 12), n, font=font(40, True), fill=CYAN)
            d.text((x[1], y + 18), f"({a}, {r})", font=font(34), fill=INK)
            if step >= 1: d.text((x[2], y + 18), f"{dist[n]:.2f}", font=font(34, True), fill=(GREEN if top else INK))
        if step >= 2: center_text(d, 1360, 900, "closest two: B (1.41) and A (2.24)", 34, GREEN, True)
    return p

def p_retr_needs(step):
    def p(d, im):
        box(d, (100, 220, 900, 820), "", fill=CARD, outline=RED, width=4)
        d.text((130, 240), "Pixels as the representation", font=font(38, True), fill=RED)
        text_block(d, (130, 320), "Two photos of the same tiger in different light have very different pixel numbers, so their pixel distance is large.\n\nA tiger on a dark background may be closer in pixels to a black cat.", 34, INK, maxw=740)
        if step >= 1:
            box(d, (1020, 220, 1820, 820), "", fill=CARD, outline=GREEN, width=4)
            d.text((1050, 240), "Better features as the representation", font=font(38, True), fill=GREEN)
            text_block(d, (1050, 320), "Numbers that capture what the picture shows (stripes, shape, animal type).\n\nNow the two tiger photos are close and the cat is far. Same algorithm, better answers.", 34, INK, maxw=740)
        if step >= 2:
            caption_box(d, "The algorithm is trivial. All the intelligence is in the representation and the distance.", 880, 990, 36)
    return p

def p_crowd(step):
    def p(d, im):
        r = np.random.RandomState(5)
        for _ in range(70):
            x, y = 140 + r.rand() * 1000, 240 + r.rand() * 600
            dot(d, (x, y), None, 11, 10, ORANGE)
        if step >= 1:
            dot(d, (1000, 330), None, 40, 10, CYAN)
            center_text(d, 1000, 410, "the adult penguin", 30, CYAN, True)
        text_block(d, (1220, 240), ["A crowd of fluffy chicks. Most items look alike.", "One does not: it is far from everything else."][min(step, 1)] + "\n\nAnomaly detection searches for such rare, interesting items.", 38, INK, maxw=600)
    return p

# anomaly scatter: two groups + 4 outliers
AN_PTS = blob(26, 3.0, 4.2, 0.55, 1) + blob(22, 7.0, 1.8, 0.5, 2)
AN_OUT = [(0.6, 0.8), (9.2, 5.2), (5.2, 6.2), (1.2, 6.6)]
AN_ALL = AN_PTS + AN_OUT
def knn_score(pts, i, K=3):
    ds = sorted(math.dist(pts[i], q) for j, q in enumerate(pts) if j != i)
    return sum(ds[:K]) / K
AN_SC = [knn_score(AN_ALL, i) for i in range(len(AN_ALL))]
AN_T = (max(AN_SC[:len(AN_PTS)]) + min(AN_SC[len(AN_PTS):])) / 2

def p_anom2d(step):
    def p(d, im):
        mp = plane(d, (140, 200, 1240, 900), (-0.3, 10.3), (-0.3, 7.5))
        for i, q in enumerate(AN_ALL):
            col = GREY
            if step >= 3: col = RED if AN_SC[i] > AN_T else GREEN
            dot(d, mp(q), None, 12, 10, col)
        def show(i, col):
            ds = sorted(range(len(AN_ALL)), key=lambda j: math.dist(AN_ALL[i], AN_ALL[j]))
            ds = [j for j in ds if j != i][:3]
            for j in ds:
                d.line([mp(AN_ALL[i]), mp(AN_ALL[j])], fill=col, width=4)
            dot(d, mp(AN_ALL[i]), None, 17, 10, col)
        if step in (1, 2):
            show(5, CYAN)
        if step == 2:
            show(len(AN_PTS) + 1, RED)
        txt = ["Two dense groups of normal items and four points far from everything.",
               "A normal point: its 3 nearest neighbours are all very close. The average of those 3 distances is small.",
               "The far point: even its 3 nearest neighbours are far away. The average is large. That is its anomaly score.",
               "Colour every point by its score against a threshold: small score is normal (green), large is an anomaly (red)."][step]
        text_block(d, (1290, 230), txt, 36, INK, maxw=540)
    return p

def p_anom1d(step):
    def p(d, im):
        data = [1, 2, 4, 5, 7]
        text_block(d, (100, 160), "Data 1, 2, 4, 5, 7;  K = 2;  score = mean of the 2 smallest distances", 34, INK, True)
        tx = tline(d, 420, 200, 1000, 0, 8, list(range(9)), 24)
        tx2 = tline(d, 800, 200, 1720, 0, 21, [0, 5, 10, 15, 20], 24)
        for v in data:
            dot(d, (tx(v), 420), None, 16, 10, GREY); dot(d, (tx2(v), 800), None, 16, 10, GREY)
        if step >= 1:
            qx = tx(4.5)
            d.polygon([(qx, 360), (qx + 20, 390), (qx, 416), (qx - 20, 390)], fill=CYAN, outline=INK)
            for v in (4, 5):
                d.line([(tx(4.5), 350), (tx(v), 350)], fill=GREEN, width=5)
            center_text(d, tx(4.5), 315, "query 4.5", 30, CYAN, True)
            center_text(d, 1400, 400, "distances 3.5, 2.5, 0.5, 0.5, 2.5\ntwo smallest: 0.5 and 0.5\nscore = (0.5 + 0.5) / 2 = 0.5", 32, GREEN, True)
        if step >= 2:
            qx = tx2(20)
            dot(d, (qx, 800), None, 20, 10, RED)
            for v in (5, 7):
                d.line([(tx2(20), 735), (tx2(v), 735)], fill=RED, width=5)
            center_text(d, tx2(20), 700, "query 20", 30, RED, True)
            center_text(d, 960, 930, "distances 19, 18, 16, 15, 13: two smallest are 13 (to 7) and 15 (to 5): score = (13 + 15) / 2 = 14", 32, RED, True)
    return p

def p_thresh(step):
    def p(d, im):
        text_block(d, (100, 160), "Scores of four items (K = 2):", 38, INK, True)
        tx = tline(d, 560, 200, 1720, 0, 15, [0, 3, 5, 10, 15], 28)
        items = [(0.5, "query 4.5", CYAN, -1), (1, "points 3 and 6", CYAN, 1), (14, "query 20", RED, -1)]
        for sc, lab, col, side in items[:2 if step < 2 else 3]:
            dot(d, (tx(sc), 560), None, 18, 10, col)
            center_text(d, tx(sc) + (0 if lab != "points 3 and 6" else 20), 490 if side < 0 else 630, f"{lab}: {sc:g}", 28, col, True)
        if step >= 1:
            dashed(d, (tx(3), 400), (tx(3), 700), ORANGE, 5)
            center_text(d, tx(3), 370, "threshold T = 3", 34, ORANGE, True)
            d.rectangle([tx(0), 700, tx(3), 740], fill=PALE_GR); d.rectangle([tx(3), 700, tx(15), 740], fill=PALE_RE)
            center_text(d, (tx(0) + tx(3)) / 2, 720, "normal", 28, GREEN, True)
            center_text(d, (tx(3) + tx(15)) / 2, 720, "anomaly", 28, RED, True)
        if step >= 2:
            caption_box(d, "Only the query at 20 has a score above 3, so only it is flagged.", 850, 950, 36)
    return p

def p_percentile(step):
    rr = np.random.RandomState(4)
    sc = np.sort(rr.gamma(2.2, 0.6, 100))
    def p(d, im):
        text_block(d, (100, 160), "100 normal items, their scores sorted from small to large", 36, INK, True)
        mp = plane(d, (140, 230, 1700, 800), (0, 100), (0, max(sc) * 1.1), "rank of the item", "score")
        for i, v in enumerate(sc):
            x0, y0 = mp((i + 0.1, 0)); x1, y1 = mp((i + 0.9, v))
            col = CYAN
            if step >= 1 and i >= 99: col = RED
            if step >= 2 and i >= 95: col = RED
            d.rectangle([x0, y1, x1, y0], fill=col)
        if step >= 1:
            t = (sc[98] + sc[99]) / 2
            dashed(d, mp((0, t)), mp((100, t)), ORANGE, 4)
            center_text(d, 1000, mp((0, t))[1] - 26, "99th percentile: 1% of normal scores lie above it", 30, ORANGE, True)
        if step >= 2:
            t = (sc[94] + sc[95]) / 2
            dashed(d, mp((0, t)), mp((100, t)), PINK, 4)
            center_text(d, 600, mp((0, t))[1] - 26, "95th percentile: 5% of CLEAN data is flagged", 30, PINK, True)
        cap = ["The scores of items we know are normal tell us what a normal score looks like.", "Threshold at the 99th percentile: about 1 false alarm per 100 normal items.", "A 95th percentile threshold: about 5 false alarms per 100, even on perfectly clean data."][min(step, 2)]
        caption_box(d, cap, 860, 990, 34)
    return p

def p_mislabel(step):
    r = np.random.RandomState(9)
    blue = [(2.2 + r.randn() * 0.9, 2.2 + r.randn() * 0.9) for _ in range(14)]
    red = [(-2.2 + r.randn() * 0.9, -2.2 + r.randn() * 0.9) for _ in range(14)]
    blue = [p for p in blue if p[0] + p[1] > 0.6] + [(-3.0, -2.5), (-2.5, -2.0)]
    red = [p for p in red if p[0] + p[1] < -0.6] + [(2.5, 2.0), (3.0, 2.5)]
    def p(d, im):
        mp = plane(d, (140, 210, 1100, 890), (-5, 5), (-5, 5), "feature 1", "feature 2")
        if step >= 1:
            dashed(d, mp((-5, 5)), mp((5, -5)), ORANGE, 4)
            center_text(d, mp((-3.2, 3.9))[0], mp((-3.2, 3.9))[1], "y = -x", 28, ORANGE, True)
        for q in blue: dot(d, mp(q), 1, 14, 16)
        for q in red: dot(d, mp(q), 0, 14, 16)
        if step >= 2:
            for q in blue[-2:] + red[-2:]:
                x, y = mp(q)
                d.line([(x - 26, y - 26), (x + 26, y + 26)], fill=RED, width=6); d.line([(x - 26, y + 26), (x + 26, y - 26)], fill=RED, width=6)
        txt = ["Two labelled classes: class 1 (cyan) in the upper right, class 0 (pink) in the lower left. A few look out of place.",
               "A line separates the two groups. Points on the wrong side of it are suspicious.",
               "These four are probably mislabelled: noise or human mistakes. kNN finds them because their neighbours disagree with their label."][step]
        text_block(d, (1150, 230), txt, 36, INK, maxw=680)
    return p

def p_parab(step):
    r = np.random.RandomState(2)
    def p(d, im):
        mp = plane(d, (140, 210, 1100, 890), (-10, 10), (-10, 105), "x", "y")
        xs = np.linspace(-10, 10, 80)
        d.line([mp((x, x * x)) for x in xs], fill=CYAN, width=4)
        for x in np.linspace(-9, 9, 24):
            dot(d, mp((x, x * x + r.randn() * 3)), None, 9, 10, GREEN)
        if step >= 1:
            for q in [(-4, 80), (1, 45), (5, -5)]: dot(d, mp(q), None, 14, 10, RED)
        txt = ["Normal data lies close to a curve (here y = x squared) with a little noise.",
               "Three points are far from every other point. Their average distance to the K nearest neighbours is large: flag them."][min(step, 1)]
        text_block(d, (1150, 230), txt, 36, INK, maxw=680)
    return p

def p_cluster(step):
    def p(d, im):
        g = blob(12, 2.0, 3.5, 0.5, 21) + blob(12, 5.0, 1.8, 0.5, 22) + blob(12, 7.2, 4.4, 0.5, 23)
        mp1 = plane(d, (110, 270, 880, 820), (0, 9), (0, 6), "", "")
        center_text(d, 495, 230, "Before: no labels", 34, GREY, True)
        for q in g: dot(d, mp1(q), None, 11, 10, GREEN)
        if step >= 1:
            arrow(d, (910, 545), (1010, 545), PURPLE, 6, 20)
            center_text(d, 960, 500, "K-means", 28, PURPLE, True)
            mp2 = plane(d, (1040, 270, 1810, 820), (0, 9), (0, 6), "", "")
            center_text(d, 1425, 230, "After: groups found", 34, GREY, True)
            for gi in range(3):
                for q in g[gi * 12:(gi + 1) * 12]: dot(d, mp2(q), None, 11, 10, CL[gi])
                cx = np.mean([q[0] for q in g[gi * 12:(gi + 1) * 12]]); cy = np.mean([q[1] for q in g[gi * 12:(gi + 1) * 12]])
                x, y = mp2((cx, cy)); d.ellipse([x - 120, y - 90, x + 120, y + 90], outline=CL[gi], width=4)
        if step == 0:
            caption_box(d, "Unlabelled data: we only know the points x, there is no label y to learn from.", 860, 960, 34)
        else:
            caption_box(d, "The clusters act as labels we invented from the data. They have no names.", 860, 960, 34)
    return p

CK = [(1.0, 1.0), (1.6, 1.3), (1.2, 2.0), (2.1, 1.7), (5.0, 4.6), (5.8, 5.2), (5.4, 4.0), (6.2, 4.4), (4.6, 5.3)]
def p_obj(step):
    def p(d, im):
        mp = plane(d, (140, 210, 1100, 890), (0, 8), (0, 7))
        cs = [(1.5, 1.5), (5.4, 4.7)]
        for i, q in enumerate(CK):
            k = 0 if i < 4 else 1
            col = CL[k] if step >= 2 else GREY
            if step >= 3: d.line([mp(q), mp(cs[k])], fill=col, width=3)
            dot(d, mp(q), None, 13, 10, col)
        if step >= 1:
            for k, c in enumerate(cs): tri(d, mp(c), CL[k] if step >= 2 else ORANGE, 24)
        txt = ["Unlabelled points. We ask for K = 2 groups.",
               "Each group will be represented by one centre, a vector c_k (the triangles).",
               "Every point is assigned to exactly one group.",
               "The cost: add up the squared length of every line from a point to the centre of its own group. K-means looks for the grouping and the centres that make this total as small as possible."][step]
        text_block(d, (1150, 230), txt, 36, INK, maxw=680)
    return p

def p_partitions(step):
    def p(d, im):
        rows = [("5 points, 2 groups", "2^4 - 1 = 15"), ("10 points, 2 groups", "2^9 - 1 = 511"), ("30 points, 2 groups", "2^29 - 1 = 536,870,911"), ("100 points, 2 groups", "about 6 x 10^29")]
        for i, (a, b) in enumerate(rows[:step]):
            y = 250 + i * 150
            box(d, (150, y, 1000, y + 110), a, fill=CARD, outline=CYAN, size=40, color=INK)
            box(d, (1040, y, 1770, y + 110), b, fill=PALE_OR, outline=ORANGE, size=40, color=ORANGE, bold=True)
        center_text(d, 960, 900, "ways to split n points into 2 non-empty groups: 2^(n-1) - 1.  It explodes.", 34, GREY)
    return p


# ======================================================================
# data and shared computations
# ======================================================================
def lloyd_history(pts, cs, maxit=10):
    """list of (centres, assignment) after every assign step; plus the centres after every update."""
    hist = []
    cs = [tuple(c) for c in cs]
    for _ in range(maxit):
        asg = [min(range(len(cs)), key=lambda k: math.dist(p, cs[k])) for p in pts]
        hist.append((list(cs), asg))
        new = []
        for k in range(len(cs)):
            m = [p for p, a in zip(pts, asg) if a == k]
            new.append((sum(p[0] for p in m) / len(m), sum(p[1] for p in m) / len(m)) if m else cs[k])
        if new == cs: break
        cs = new
    return hist, cs

def cost2(pts, cs, asg):
    return sum(math.dist(p, cs[a]) ** 2 for p, a in zip(pts, asg))

def clip_bisector(mp, c0, c1, xlim, ylim):
    """pixel endpoints of the perpendicular bisector of c0, c1 inside the plot window (data units)."""
    mx, my = (c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2
    dx, dy = c1[0] - c0[0], c1[1] - c0[1]
    px, py = -dy, dx
    n = math.hypot(px, py)
    px, py = px / n, py / n
    ok = []
    for t in np.linspace(-30, 30, 3000):
        x, y = mx + t * px, my + t * py
        if xlim[0] <= x <= xlim[1] and ylim[0] <= y <= ylim[1]:
            ok.append((x, y))
    return (mp(ok[0]), mp(ok[-1])) if len(ok) > 1 else None

def num_dot_line(d, y, tx, vals, cols, r=16, lab_fs=26, labels=True):
    for v, c in zip(vals, cols):
        d.ellipse([tx(v) - r, y - r, tx(v) + r, y + r], fill=c, outline=c)
        if labels: center_text(d, tx(v), y - 40, f"{v:g}", lab_fs, GREY)

def tri_down(d, c, col, r=22, label=None, fs=26):
    x, y = c
    d.polygon([(x, y + r), (x - r, y - r * 0.7), (x + r, y - r * 0.7)], fill=col, outline=INK)
    if label: center_text(d, x, y + r + 26, label, fs, col, True)

# ======================================================================
# painters, part 1: where we are, 2D K-means, the 1D example
# ======================================================================
def p_recapobj(step):
    def p(d, im):
        mp = plane(d, (140, 220, 980, 820), (0, 8), (0, 6.5))
        pts = [(1.0, 1.5), (1.8, 2.8), (2.6, 1.6), (5.8, 4.4), (6.6, 5.4), (7.2, 3.8)]
        cs = [(1.8, 2.0), (6.5, 4.5)]
        for i, q in enumerate(pts):
            k = 0 if i < 3 else 1
            if step >= 1: d.line([mp(q), mp(cs[k])], fill=CL[k], width=3)
            dot(d, mp(q), None, 13, 10, CL[k])
        for k, c in enumerate(cs): tri(d, mp(c), CL[k], 24)
        formula(im, (1030, 300), [(r"J=\sum_{k=1}^{K}\sum_{x\in S_k}\|x-c_k\|^{2}", INK)], 58, "lm", maxw=800)
        text_block(d, (1030, 390), "Two unknowns together: the groups S_k and the centres c_k.", 34, GREY, maxw=760)
        if step >= 2:
            box(d, (1030, 520, 1800, 700), "", fill=PALE_GR, outline=GREEN, width=3)
            text_block(d, (1060, 540), "Fix the groups: the best centre of each group is its MEAN (proved earlier).", 36, GREEN, True, maxw=700)
        if step >= 3:
            box(d, (1030, 730, 1800, 880), "", fill=PALE_RE, outline=RED, width=3)
            text_block(d, (1060, 750), "Trying all groupings: exponentially many. We need a shortcut.", 36, RED, True, maxw=700)
    return p

PTS2D = [(1.0, 1.5), (1.8, 2.8), (2.4, 1.2), (2.9, 3.4), (1.3, 3.6), (3.3, 2.2),
         (6.2, 3.4), (7.1, 4.6), (7.8, 3.0), (6.6, 5.4), (8.2, 5.0), (7.4, 2.2)]
INIT2D = [(2.0, 1.0), (3.2, 4.4)]
H2D, FIN2D = lloyd_history(PTS2D, INIT2D)
# states: points, init, then assign i, update i (no update after the last assign)
ST2D = [("pts", 0), ("init", 0)]
for _i in range(len(H2D)):
    ST2D.append(("assign", _i))
    if _i < len(H2D) - 1: ST2D.append(("update", _i))

def p_km2d(step, texts):
    def p(d, im):
        xl, yl = (0, 9), (0, 6.5)
        mp = plane(d, (140, 210, 1180, 880), xl, yl)
        kind, i = ST2D[step]
        asg = None; cs = None; old = None; line = None
        if kind == "init":
            cs = H2D[0][0]
        elif kind == "assign":
            cs, asg = H2D[i]
            line = clip_bisector(mp, cs[0], cs[1], xl, yl)
        elif kind == "update":
            old = H2D[i][0]; cs = H2D[i + 1][0]; asg = H2D[i][1]
        for j, q in enumerate(PTS2D):
            col = GREY if asg is None else CL[asg[j]]
            if kind == "assign":
                d.line([mp(q), mp(cs[asg[j]])], fill=col, width=2)
            dot(d, mp(q), None, 13, 10, col)
        if line: dashed(d, line[0], line[1], ORANGE, 4)
        if old:
            for k in range(2):
                tri(d, mp(old[k]), DIM, 20)
                arrow(d, mp(old[k]), mp(cs[k]), CL[k], 5, 16)
        if cs:
            for k in range(2): tri(d, mp(cs[k]), CL[k] if (asg is not None or kind == "update") else ORANGE, 24)
        text_block(d, (1230, 230), texts[min(step, len(texts) - 1)], 36, INK, maxw=600)
    return p

def p_pseudo(hl, note=None):
    def p(d, im):
        lines = ["K-Means(X, k):",
                 "  1. initialise centroids c_1 .. c_k",
                 "  2. while not converged:",
                 "  3.     assign: S_j = { x : c_j is the nearest centroid to x }",
                 "  4.     update: c_j = mean of the points in S_j",
                 "  5. end while",
                 "  6. return S_1 .. S_k"]
        code_card(d, (100, 220, 1820, 220 + 36 + int(38 * 1.4) * 7), lines, 38, hl)
        if note: caption_box(d, note, 760, 900, 34)
    return p

# the 1D worked example of the lecture
X1 = [1, 2, 4, 7, 9, 10]
ST1D = [  # (centres, assignment, heading, calc, objective text, J)
    ((1, 2), None, "Start: K = 2, the two means are 1 and 2", "Data: 1, 2, 4, 7, 9, 10", "", None),
    ((1, 2), [0, 1, 1, 1, 1, 1], "Assign (means 1 and 2)",
     "1 goes to c1 (distance 0). 2 goes to c2 (distance 0). For 4: distance 3 to c1, 2 to c2, so c2. 7, 9, 10 go to c2.\nClusters {1} and {2, 4, 7, 9, 10}",
     "J = 0 + (0 + 4 + 25 + 49 + 64) = 142", 142),
    ((1, 6.4), [0, 1, 1, 1, 1, 1], "Update",
     "c1 = 1.   c2 = (2 + 4 + 7 + 9 + 10) / 5 = 32 / 5 = 6.4",
     "J = 0 + 19.36 + 5.76 + 0.36 + 6.76 + 12.96 = 45.2", 45.2),
    ((1, 6.4), [0, 0, 1, 1, 1, 1], "Assign (means 1 and 6.4)",
     "2: distance 1 to c1, 4.4 to c2, so c1.  4: distance 3 to c1, 2.4 to c2, so c2.\nClusters {1, 2} and {4, 7, 9, 10}",
     "J = 0 + 1 + 5.76 + 0.36 + 6.76 + 12.96 = 26.84", 26.84),
    ((1.5, 7.5), [0, 0, 1, 1, 1, 1], "Update",
     "c1 = (1 + 2) / 2 = 1.5.   c2 = (4 + 7 + 9 + 10) / 4 = 30 / 4 = 7.5",
     "J = 0.25 + 0.25 + 12.25 + 0.25 + 2.25 + 6.25 = 21.5", 21.5),
    ((1.5, 7.5), [0, 0, 0, 1, 1, 1], "Assign (means 1.5 and 7.5)",
     "4: distance 2.5 to c1, 3.5 to c2, so c1 now.\nClusters {1, 2, 4} and {7, 9, 10}",
     "J = 0.25 + 0.25 + 6.25 + 0.25 + 2.25 + 6.25 = 15.5", 15.5),
    ((7 / 3, 26 / 3), [0, 0, 0, 1, 1, 1], "Update",
     "c1 = (1 + 2 + 4) / 3 = 7/3 = 2.33.   c2 = (7 + 9 + 10) / 3 = 26/3 = 8.67",
     "J = 4.67 + 4.67 = 9.33", 9.33),
    ((7 / 3, 26 / 3), [0, 0, 0, 1, 1, 1], "Assign again: nothing changes",
     "4 is 1.67 from c1 and 4.67 from c2. 7 is 4.67 from c1 and 1.67 from c2. Same clusters, so we STOP.",
     "Final: {1, 2, 4} and {7, 9, 10}, J = 9.33", 9.33),
]

def cname(k, c):
    return f"c{k + 1} = {c:.2f}" if abs(c - round(c)) > 1e-9 and abs(c * 10 - round(c * 10)) > 1e-9 else f"c{k + 1} = {c:g}"

def p_ex1d(i):
    def p(d, im):
        cs, asg, head, calc, obj, J = ST1D[i]
        tx = tline(d, 380, 160, 1760, 0, 11, list(range(12)), 24)
        for v, a in zip(X1, asg or [None] * 6):
            col = GREY if a is None else CL[a]
            d.ellipse([tx(v) - 20, 380 - 20, tx(v) + 20, 380 + 20], fill=col, outline=INK, width=2)
        for k, c in enumerate(cs):
            col = CL[k] if asg is not None else ORANGE
            tri(d, (tx(c), 452), col, 24)
            center_text(d, tx(c), 505, cname(k, c), 28, col, True)
        box(d, (100, 560, W - 100, 880), "", fill=CARD, outline=PURPLE, width=3)
        d.text((130, 575), head, font=font(42, True), fill=PURPLE)
        text_block(d, (130, 640), calc, 36, INK, maxw=1640)
        if obj: text_block(d, (130, 790), obj, 40, GREEN, True, maxw=1640)
        hist = [s[5] for s in ST1D[:i + 1] if s[5] is not None]
        if hist:
            center_text(d, 960, 950, "cost so far:   " + "   >   ".join(f"{v:g}" for v in hist), 34, GREY)
    return p

def p_objseq(step):
    vals = [("assign", 142), ("update", 45.2), ("assign", 26.84), ("update", 21.5), ("assign", 15.5), ("update", 9.33)]
    def p(d, im):
        x0, base_y, hmax = 180, 840, 560
        d.line([(x0 - 20, base_y), (1800, base_y)], fill=GREY, width=3)
        for i, (lab, v) in enumerate(vals[:step]):
            x = x0 + i * 270
            h = v / 142 * hmax
            col = CYAN if lab == "assign" else ORANGE
            d.rounded_rectangle([x, base_y - h, x + 190, base_y], radius=8, fill=col)
            center_text(d, x + 95, base_y - h - 28, f"{v:g}", 34, INK, True)
            center_text(d, x + 95, base_y + 32, lab, 26, GREY)
        text_block(d, (160, 170), "J after every step: it never goes up", 38, PURPLE, True)
    return p

# ======================================================================
# painters, part 2: initialisation, choosing k, mean versus median, exam
# ======================================================================
X0 = [0, 1, 10, 11, 20, 21]

def p_local(step):
    def p(d, im):
        txl = tline(d, 360, 160, 1500, 0, 22, [0, 5, 10, 15, 20], 24)
        txl2 = tline(d, 700, 160, 1500, 0, 22, [0, 5, 10, 15, 20], 24)
        center_text(d, 960, 200, "Data: 0, 1, 10, 11, 20, 21   with K = 3", 36, INK, True)
        top = ([0, 1, 2, 2, 2, 2], (0, 1, 15.5))
        bot = ([0, 0, 1, 1, 2, 2], (0.5, 10.5, 20.5))
        for v in X0:
            d.ellipse([txl(v) - 16, 360 - 16, txl(v) + 16, 360 + 16], fill=GREY if step < 2 else CL[top[0][X0.index(v)]], outline=INK, width=2)
            d.ellipse([txl2(v) - 16, 700 - 16, txl2(v) + 16, 700 + 16], fill=GREY if step < 3 else CL[bot[0][X0.index(v)]], outline=INK, width=2)
        if step >= 1:
            cs = (0, 1, 10) if step == 1 else top[1]
            for k, c in enumerate(cs): tri(d, (txl(c), 430), CL[k] if step >= 2 else ORANGE, 22)
            center_text(d, 960, 500, "unlucky start: centres on 0, 1 and 10" if step == 1 else "converged: centres 0, 1 and 15.5.  Nothing moves any more.", 32, ORANGE if step == 1 else RED, True)
            if step >= 2: center_text(d, 1700, 360, "J = 101", 54, RED, True)
        if step >= 3:
            for k, c in enumerate(bot[1]): tri(d, (txl2(c), 770), CL[k], 22)
            center_text(d, 960, 840, "a better start: centres end at 0.5, 10.5 and 20.5", 32, GREEN, True)
            center_text(d, 1700, 700, "J = 1.5", 54, GREEN, True)
        if step >= 4:
            caption_box(d, "Same data, same K, same algorithm. Two different answers: K-means found a LOCAL optimum, not the best.", 890, 990, 34)
    return p

def p_kpp(step):
    def p(d, im):
        tx = tline(d, 420, 200, 1720, 0, 11, list(range(12)), 24)
        data = [1, 2, 4, 7, 9, 10]
        d2 = [(v - 2) ** 2 for v in data]
        for v in data: dot(d, (tx(v), 420), None, 18, 10, GREY)
        tri(d, (tx(2), 490), ORANGE, 24, "first centre: 2 (picked at random)")
        if step >= 1:
            for v, q in zip(data, d2):
                center_text(d, tx(v), 340, f"D2 = {q}", 28, CYAN, True)
            center_text(d, 960, 220, "D2 = squared distance from a point to its nearest chosen centre", 32, CYAN, True)
        if step >= 2:
            tot = sum(d2)
            base_y = 940
            for v, q in zip(data, d2):
                h = q / tot * 640
                d.rounded_rectangle([tx(v) - 40, base_y - h, tx(v) + 40, base_y], radius=6, fill=PINK)
                center_text(d, tx(v), base_y - h - 24, f"{100 * q / tot:.1f}%", 30, INK, True)
            center_text(d, 960, 590, "chance of being picked as the NEXT centre (the D2 values add up to 143)", 32, PINK, True)
    return p

def p_restarts(step):
    runs = [("run 1", "start 0, 1, 10", 101, RED), ("run 2", "start 0, 10, 11", 1.5, GREEN), ("run 3", "start 1, 10, 20", 1.5, GREEN)]
    def p(d, im):
        base_y = 800
        d.line([(160, base_y), (1100, base_y)], fill=GREY, width=3)
        for i, (a, b, v, col) in enumerate(runs[:step]):
            x = 220 + i * 300
            h = max(8, v / 101 * 480)
            d.rounded_rectangle([x, base_y - h, x + 200, base_y], radius=8, fill=col)
            center_text(d, x + 100, base_y - h - 28, f"J = {v:g}", 32, INK, True)
            center_text(d, x + 100, base_y + 30, a, 28, INK, True)
            center_text(d, x + 100, base_y + 66, b, 24, GREY)
        text_block(d, (1180, 260), "Same data as before (0, 1, 10, 11, 20, 21 with K = 3), three random starts.", 36, INK, maxw=620)
        if step >= 3:
            box(d, (1180, 520, 1800, 760), "Keep the run with the LOWEST final J. Here: 1.5.", fill=PALE_GR, outline=GREEN, size=38, color=GREEN, bold=True)
    return p

WC = {2: 9300, 3: 4400, 4: 1650, 5: 1600, 6: 1200, 7: 1550, 8: 700, 9: 680, 10: 660, 11: 640, 12: 620, 13: 610, 14: 600}
def p_elbow(step):
    def p(d, im):
        mp = plane(d, (200, 230, 1300, 820), (1, 15), (0, 10000), "", "WCSS = total within-cluster squared distance")
        center_text(d, 750, 905, "number of clusters k", 26, GREY)
        for t in (2000, 4000, 6000, 8000):
            x, y = mp((1, t)); d.line([(x, y), (mp((15, t))[0], y)], fill=DIM, width=1)
            d.text((x - 90, y - 14), str(t), font=font(22), fill=GREY)
        for k in WC: center_text(d, mp((k, 0))[0], mp((k, 0))[1] + 22, str(k), 24, GREY)
        pts = [mp((k, v)) for k, v in WC.items()]
        d.line(pts, fill=CYAN, width=5)
        for q in pts: dot(d, q, None, 8, 10, CYAN)
        if step >= 1:
            x, y = mp((4, WC[4]))
            d.ellipse([x - 28, y - 28, x + 28, y + 28], outline=GREEN, width=5)
            text_block(d, (x + 50, y - 90), "the elbow: k = 4", 34, GREEN, True, maxw=400)
        if step >= 2:
            x, y = mp((7, WC[7]))
            d.ellipse([x - 24, y - 24, x + 24, y + 24], outline=RED, width=5)
            text_block(d, (x - 60, y - 330), "k = 7 goes UP: a bad local optimum", 30, RED, True, maxw=380)
        txt = ["Run K-means for many values of k and plot the final J. J always falls as k grows, so we cannot just take the lowest.",
               "Look for the elbow: the point after which extra clusters buy only a small drop. Here the big drops stop at k = 4.",
               "A real curve can even rise (k = 7): one run landed in a poor local optimum. Use several restarts."][min(step, 2)]
        text_block(d, (1360, 250), txt, 34, INK, maxw=480)
    return p

def p_l1(step):
    def p(d, im):
        mp = plane(d, (160, 220, 1160, 820), (-2, 12), (0, 30), "", "total Manhattan cost L(c)")
        center_text(d, 660, 905, "candidate centre c", 26, GREY)
        for t in range(0, 13, 2): center_text(d, mp((t, 0))[0], mp((t, 0))[1] + 46, str(t), 24, GREY)
        for t in (10, 20, 30): d.text((mp((-2, t))[0] - 60, mp((-2, t))[1] - 14), str(t), font=font(24), fill=GREY)
        f = lambda c: 2 * abs(c) + abs(c - 10)
        xs = np.linspace(-2, 12, 200)
        d.line([mp((x, f(x))) for x in xs], fill=CYAN, width=5)
        for v in (0, 10): dot(d, mp((v, 0)), None, 12, 10, ORANGE)
        dot(d, (mp((0, 0))[0] + 26, mp((0, 0))[1]), None, 12, 10, ORANGE)
        text_block(d, (1220, 230), "Points 0, 0 and 10.\nL(c) = |0 - c| + |0 - c| + |10 - c|", 34, INK, maxw=600)
        if step >= 1:
            x, y = mp((0, f(0))); dot(d, (x, y), None, 14, 10, GREEN)
            center_text(d, x + 150, y + 50, "median 0: L = 10", 30, GREEN, True)
        if step >= 2:
            c = 10 / 3
            x, y = mp((c, f(c))); dot(d, (x, y), None, 14, 10, PINK)
            center_text(d, x - 100, y - 70, "mean 3.33: L = 13.33", 30, PINK, True)
        if step >= 3:
            caption_box(d, "For Manhattan distance the median beats the mean. The mean is only best for SQUARED Euclidean distance.", 890, 990, 32)
    return p

def p_when(step):
    r = np.random.RandomState(12)
    def p(d, im):
        panels = [(100, "Works well", GREEN), (700, "Fails: a ring around a blob", RED), (1300, "Fragile: one outlier", ORANGE)]
        for x0, t, col in panels[:step]:
            box(d, (x0, 230, x0 + 520, 760), "", fill=CARD, outline=col, width=4)
            center_text(d, x0 + 260, 262, t, 30, col, True, maxw=480)
        if step >= 1:
            for gi, (cx, cy) in enumerate([(230, 440), (400, 600), (480, 400)]):
                for _ in range(14):
                    dot(d, (cx + r.randn() * 28, cy + r.randn() * 28), None, 8, 10, CL[gi])
                tri(d, (cx, cy), CL[gi], 14)
        if step >= 2:
            cx, cy = 960, 520
            for a in np.linspace(0, 2 * math.pi, 40, endpoint=False):
                x, y = cx + 190 * math.cos(a), cy + 190 * math.sin(a)
                dot(d, (x, y), None, 8, 10, CYAN if x < cx else PINK)
            for _ in range(14):
                x, y = cx + r.randn() * 25, cy + r.randn() * 25
                dot(d, (x, y), None, 8, 10, CYAN if x < cx else PINK)
            dashed(d, (cx, 330), (cx, 710), ORANGE, 4)
            center_text(d, cx, 735, "K = 2 cuts the picture in half", 24, GREY)
        if step >= 3:
            for gx in (1450, 1620):
                for _ in range(14): dot(d, (gx + r.randn() * 22 - 40 * (gx == 1450), 520 + r.randn() * 30), None, 8, GREY)
            dot(d, (1790, 340), None, 12, 10, RED)
            tri(d, (1594, 520), PINK, 14)
            center_text(d, 1500, 640, "the outlier drags the mean to the side", 24, ORANGE, True, maxw=300)
        cap = ["K-means likes compact, round, well separated groups of similar size.",
               "It always cuts the space with straight lines between centres, so a ring around a blob cannot be separated.",
               "The mean is not robust: one far point shifts a centre and can change the clusters."][min(step - 1, 2)]
        caption_box(d, cap, 820, 980, 34)
    return p

Q1X = [2, 3, 8, 12]
def p_q1(step):
    def p(d, im):
        tx = tline(d, 330, 160, 1760, 0, 14, list(range(15)), 24)
        asg = [0, 0, 1, 1] if step >= 2 else None
        for v, a in zip(Q1X, asg or [None] * 4):
            d.ellipse([tx(v) - 20, 330 - 20, tx(v) + 20, 330 + 20], fill=GREY if a is None else CL[a], outline=INK, width=2)
            center_text(d, tx(v), 270, str(v), 30, INK, True)
        cs = [2, 10]
        for k, c in enumerate(cs):
            tri(d, (tx(c), 405), CL[k] if step >= 2 else ORANGE, 24)
            center_text(d, tx(c) + (0 if c != 2 else -10), 460, f"c{k + 1} = {c}", 28, CL[k] if step >= 2 else ORANGE, True)
        if step >= 3:
            for k, (a, b) in enumerate([(2, 2.5), (10, 10)]):
                if a != b: arrow(d, (tx(a) + 30, 405), (tx(b) - 30, 405), CL[k], 5, 16)
            tri(d, (tx(2.5), 405), GREEN, 24)
            center_text(d, tx(2.5) + 20, 510, "new c1 = 2.5", 28, GREEN, True)
        box(d, (100, 540, W - 100, 900), "", fill=CARD, outline=PURPLE, width=3)
        lines = {0: "Data X = {2, 3, 8, 12}, k = 2, L2 distance. Initial centroids c1 = 2 and c2 = 10.",
                 1: "(a) Distance of each point to each centroid:\nPoint 2:  |2 - 2| = 0 versus |2 - 10| = 8, so c1\nPoint 3:  |3 - 2| = 1 versus |3 - 10| = 7, so c1\nPoint 8:  |8 - 2| = 6 versus |8 - 10| = 2, so c2\nPoint 12:  |12 - 2| = 10 versus |12 - 10| = 2, so c2",
                 2: "(a) Answer: cluster 1 = {2, 3} and cluster 2 = {8, 12}.\nIn 1D the Euclidean distance is just the absolute difference.",
                 3: "(b) Update = the mean of each cluster (L2 distance).\nc1 = (2 + 3) / 2 = 2.5\nc2 = (8 + 12) / 2 = 10  (it did not move)",
                 4: "Bonus: assign again with 2.5 and 10. Point 3 is 0.5 from c1; point 8 is 5.5 from c1 but 2 from c2. Same clusters, so the algorithm has converged.\nCost: (0.25 + 0.25) + (4 + 4) = 8.5, down from 9 at the start."}[step]
        text_block(d, (130, 565), lines, 38, INK, maxw=1640, spacing=1.25)
    return p

def p_q1alt(step):
    X = Q1X
    st = [((8, 12), None, "Another start: c1 = 8 and c2 = 12", ""),
          ((8, 12), [0, 0, 0, 1], "Assign", "2, 3 and 8 are closer to c1 = 8 (8 is distance 0); 12 is at c2. Clusters {2, 3, 8} and {12}."),
          ((13 / 3, 12), [0, 0, 0, 1], "Update", "c1 = (2 + 3 + 8) / 3 = 4.33, c2 = 12.\nAssign again: 8 is 3.67 from c1 but 4 from c2, so it stays. Converged!"),
          ((13 / 3, 12), [0, 0, 0, 1], "Result: J = 20.67 (not 8.5)", "5.44 + 1.78 + 13.44 + 0 = 20.67. A local optimum: the good answer {2, 3}, {8, 12} was never reached.")]
    def p(d, im):
        cs, asg, head, calc = st[step]
        tx = tline(d, 330, 160, 1760, 0, 14, list(range(15)), 24)
        for v, a in zip(X, asg or [None] * 4):
            d.ellipse([tx(v) - 20, 330 - 20, tx(v) + 20, 330 + 20], fill=GREY if a is None else CL[a], outline=INK, width=2)
        for k, c in enumerate(cs):
            col = CL[k] if asg is not None else ORANGE
            tri(d, (tx(c), 405), col, 24)
            center_text(d, tx(c), 460, f"c{k + 1} = {c:.2f}".rstrip("0").rstrip("."), 28, col, True)
        box(d, (100, 560, W - 100, 900), "", fill=CARD, outline=PURPLE, width=3)
        d.text((130, 580), head, font=font(42, True), fill=PURPLE)
        text_block(d, (130, 650), calc, 38, INK, maxw=1640)
    return p


# ======================================================================
# SCENES
# ======================================================================
SCENES = []
T2D = ["Twelve unlabelled points in the plane. We want K = 2 groups.",
       "Step 1: choose starting centres. Here both start on the left, on purpose: a poor start (orange triangles).",
       "Assign: every point joins its nearest centre. The dashed line is exactly halfway between the two centres. One side belongs to c1, the other to c2. The cost J is about 122.",
       "Update: each centre jumps to the mean of its group (arrows). The right centre travels far. With the new centres J drops to about 56.",
       "Assign again. The halfway line moved, and two points changed group: now the line separates the two real blobs. J is about 31.",
       "Update again: the centres move to the middle of each blob. J is about 19.6.",
       "Assign once more: no point changes group, so the centres will not move either. STOP. J is about 19.6."]

# ---------------- Chapter 1: Welcome and recap ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lectures two and three, video five: retrieval, anomaly detection, and K-means with its exam questions. In video four you met nearest neighbours: find the most similar example and copy its label. Here we reuse the same distances for three new jobs, and end by solving the lecturer's own K-means exam question. You need only video four and a little calculus, recalled first.",
      chapter="Welcome and recap", pause=1.0),
    S(bullets("Today's question", [
        "Streaming sites find films similar to the one you just watched. How, with no labels at all?",
        "A bank must spot a strange transaction it has never seen before. How can a computer know what strange means?",
        "A shop has thousands of customers but nobody has sorted them into types. Can the computer sort them?",
        "  Answer: all three use the same tool, distances between vectors. This video builds that tool up."]),
      "Three questions for today. How does a streaming site find films similar to the one you just watched, when nobody labelled them? How can a bank spot a strange transaction it has never seen? Can a computer sort customers into types nobody defined? All three use one tool: a distance between vectors, as in nearest neighbours. The jobs are called retrieval, anomaly detection, and clustering."),
    S(bullets("What you need first: representations and distances", [
        "A representation F(x) turns any item into a vector of numbers: temperature, rank, pixel values.",
        "A distance D compares two vectors. Small distance means similar. distance(x1, x2) = D(F(x1), F(x2)).",
        "Features on very different scales must be rescaled first, or the biggest numbers dominate.",
        "The right distance depends on the task. A coach and a hooligan would measure the distance between two football games differently."]),

      "From video four: a representation, F of x, turns any item into a vector of numbers, like a temperature, a team rank or pixel values. A distance D compares two vectors, and a small distance means similar. Features on very different scales must be rescaled first, or the biggest numbers decide everything. And the right distance depends on the task."),
    S(custom("Distances recap: one worked example", p_distrecap(5)),
      "Take f one equal to one, two, three, and f two equal to two, two, one: the differences are one, zero, minus two. Euclidean, L two: root five, about two point two four. Manhattan, L one: three. L infinity, the largest absolute difference: two. L zero, the number of differing coordinates: two. Cosine distance is one minus the cosine of the angle: dot product nine, lengths root fourteen and three, about zero point two. Here we mostly use Euclidean, and its square for K-means."),
    S(bullets("What you need first: kNN, labels and K", [
        "kNN: find the K nearest training examples, predict the majority label (or the average label for regression).",
        "Small K is sensitive to wrong labels. Large K is smoother but needs more data. K = N always predicts the most common label.",
        "Choose K on a validation set. Each K is one prophet.",
        "Cost: one distance to every training example per query, so O(N). FAISS is a fast library for this.",
        "Supervised learning has labels y. Unsupervised learning has only the points x."]),

      "Nearest neighbours: find the K nearest training examples and take a majority vote, or average their labels for regression. Small K reacts to wrong labels, large K smooths but needs more data, and K equal to N returns the most common label. We choose K on a validation set. Each query costs a distance to every training example; FAISS makes it fast. All this needs labels: that is supervised learning. Learning from points alone is unsupervised."),
    S(bullets("What you need first: the lowest point of a bowl", [
        "A smooth bowl-shaped function has its lowest point exactly where its slope is zero.",
        "The slope is the derivative. For (x - c) squared, taken with respect to c, the derivative is 2 (c - x).",
        "A sum of functions has the sum of their derivatives.",
        "A sum of bowls is a bowl: if the second derivative is positive, the zero-slope point is a minimum."]),

      "A little calculus from video three. A smooth bowl is lowest where its slope, the derivative, is zero. The derivative of x minus c, squared, with respect to c, is two times c minus x. The derivative of a sum is the sum of derivatives. A positive second derivative means the zero-slope point is a minimum. We use this to find the best cluster centre."),
]

# ---------------- Chapter 2: Retrieval ----------------
SCENES += [
    S(custom("Retrieval", p_retr(1)),
      "Job number one: retrieval. Think of a librarian: you describe a book you liked, and she brings you the few most similar books. Each grey dot is an item in the database, a vector of features; we show two features so that we can see it. A query arrives, represented with the same features.",
      chapter="Retrieval"),
    S(custom("Retrieval", p_retr(3)),
      "Measure the distance from the query to every item, sort by distance, and keep the K closest: the circle shows the three closest, with K equal to three. This is the lecture's definition: retrieval returns the K nearest items. Compare with kNN classification: the search is the same, but there is no vote and no label. The answer is the neighbours themselves."),
    S(bullets("Where retrieval is used", [
        "Search engines: find the pages closest to what you typed.",
        "Recommendations: other products or films close to the one you looked at.",
        "Chatbots with RAG (retrieval-augmented generation): first retrieve the most relevant documents, then let the language model write an answer using them.",
        "The algorithm is always: represent, measure the distance, sort, return the K nearest."]),

      "Famous uses. Search engines retrieve the pages closest to your query. Shops recommend items close to ones you looked at. Chatbots use RAG, retrieval-augmented generation: first retrieve the most relevant documents, then the language model writes its answer using them. Always the same four steps: represent, measure the distance, sort, and return the K nearest."),
    S(custom("Tiny example: five films", p_movies(0)),
      "A tiny example with real numbers. Five films, each described by two scores: how much action and how much romance, from zero to ten. "
      "Film A is nine and one, B is eight and three, C is two and nine, D is three and eight, and E is five and five. You just watched a film with scores seven and two, and want two similar films."),
    S(custom("Tiny example: five films", p_movies(2)),
      "Compute the Euclidean distance from seven, two to each film. A: differences two and one, root five, two point two four. B: one and one, root two, one point four one. C: five and seven, root seventy-four, eight point six. D: four and six, root fifty-two, seven point two one. E: two and three, root thirteen, three point six one. Sorted, B is first at one point four one, then A at two point two four: the answer is B and A, two action-heavy films, which makes sense. Nobody told the computer what an action film is: two numbers and a distance were enough."),
    S(custom("Retrieval depends on the representation", p_retr_needs(2)),
      "A warning the lecture repeats for every distance method: representation and distance are critical. With raw pixels, two photos of the same tiger in different light can be far apart, while a tiger on a dark background may be closer to a black cat. With features that capture stripes, shape and animal type, the tigers are close and the cat is far, with the same algorithm. Neural networks will later learn such features. The search is trivial; the intelligence lives in the representation and the distance."),
]
SCENES += pause_question(
    "What is the main difference between retrieval and kNN classification?",
    ["Retrieval uses a different distance", "It returns the K nearest items; no labels, no vote",
     "Retrieval needs a validation set", "Retrieval only works with K = 1"], 1,
    "Both sort the database by distance and keep the K nearest. Classification then takes a majority vote of their labels; retrieval just returns the neighbours.",
    "Pause and think. What is the main difference between retrieval and kNN classification? Option A: retrieval uses a different distance. B: retrieval returns the K nearest items themselves, with no labels and no vote. C: retrieval needs a validation set. D: retrieval only works with K equal to one.",
    "The answer is B. Both methods sort by distance and keep the K nearest. Classification then votes on their labels. Retrieval just hands you the neighbours. The distance, and the use of a validation set, can be the same in both.")

# ---------------- Chapter 3: Anomaly detection ----------------
SCENES += [
    S(custom("Anomaly detection", p_crowd(1)),
      "Job number two: anomaly detection. In a penguin colony almost everyone is a fluffy brown chick, and then one adult stands among them: the anomaly, a rare, interesting item. The lecture's objective is exactly this: discover rare, interesting phenomena. The difficulty: we rarely have examples of the strange case, so we cannot train a classifier for it. Instead we learn what normal looks like, and flag whatever is far from it.",
      chapter="Anomaly detection"),
    S(bullets("Uses of anomaly detection", [
        "Industry: defect detection on an assembly line, video surveillance.",
        "Medicine: unusual retina scans or lab images that a doctor should look at.",
        "Science: discovering the rare event hidden in a huge data set.",
        "Finance: a suspicious transaction. Healthcare: unusual vital signs of a patient in the ICU."]),

      "Uses: in industry, a defective part on an assembly line or something unusual in surveillance video. In medicine, a retina scan or lab image a doctor should check. In science, the rare event hidden in a huge data set. In finance, a suspicious transaction. And in hospitals, unusual vital signs of a patient, which we return to."),
    S(custom("Anomaly detection by kNN", p_anom2d(0)),
      "Now the algorithm, using nothing but kNN distances. Here is a data set of normal items: two dense groups. Four points sit far from both groups. We want the computer to discover them."),
    S(custom("Anomaly detection by kNN", p_anom2d(2)),
      "Take a normal point in the left group: its three nearest neighbours are all very close, so the average of the three distances is small. Now take a point far from everything: even its three nearest neighbours are far, so the average is large. This average distance to the K nearest neighbours is called the anomaly score. A big score means that nothing resembles this point."),
    S(custom("Anomaly detection by kNN", p_anom2d(3)),
      "Finally, choose a threshold. A score above the threshold is flagged as an anomaly, shown red. Everything else is normal, shown green. "
      "The four far points are flagged and the dense groups are not. The method depends completely on the representation: if the features do not capture what makes an item strange, the score will not find it."),
]
SCENES += derivation_steps("Anomaly score: the formulas", [
    (r"N_K(x)=\{\mathrm{the\ }K\ \mathrm{nearest\ data\ points\ to\ }x\}", "the K nearest neighbours of the query x, among the normal data",
     "Let's write it precisely. First, N K of x denotes the set of the K data points nearest to the query x, among the normal data."),
    (r"\mathrm{score}(x)=\frac{1}{K}\sum_{j\in N_K(x)} D(x,x_j)", "average distance to those K neighbours",
     "The anomaly score of x is the average distance to those neighbours: one over K, times the sum over the neighbours of the distance between x and each of them. A normal point has close neighbours and a small score."),
    (r"\mathrm{score}(x)>T\ \ \Longrightarrow\ \ x\ \mathrm{is\ an\ anomaly}", "T is the threshold we must choose",
     "And the decision rule: if the score is larger than a threshold T, flag x as an anomaly. T is a number we must choose, and we will see how in a moment. The lecture says it directly: you need a threshold, but how?"),
], legend=[(r"x", "the item we test"), (r"K", "number of neighbours used"), (r"D", "the distance function"), (r"T", "the threshold")], size=62)
SCENES += [
    S(custom("Worked example: anomaly score", p_anom1d(0)),
      "Now the lecture's worked example, with numbers. The normal data is just five numbers on a line: one, two, four, five, seven. We use K equal to two. "
      "The score of a query is the average of its two smallest distances to the data."),
    S(custom("Worked example: anomaly score", p_anom1d(1)),
      "First query: four point five. Its distances to the five data points are three point five, two point five, zero point five, zero point five, and two point five. "
      "The two smallest are both zero point five, so the score is zero point five plus zero point five, over two, which is zero point five. A tiny score: normal.",
      exam="kNN anomaly score by hand (lecture goal, week 2 slide 56)"),
    S(custom("Worked example: anomaly score", p_anom1d(2)),
      "Second query: twenty. The distances are nineteen, eighteen, sixteen, fifteen, thirteen. The two smallest are thirteen, to the point seven, and fifteen, to the point five. "
      "The score is thirteen plus fifteen over two, which is fourteen. A huge score. Important for the exam: you must be able to compute this by hand. List the distances, pick the K smallest, and average them.",
      exam="kNN anomaly score by hand (lecture goal, week 2 slide 56)"),
    S(bullets("Two details that are easy to miss", [
        "Scoring a point that is already in the data set: leave it out of its own neighbours, otherwise its nearest neighbour is itself at distance 0.",
        "The normal data must be clean. If it already contains anomalies, they become 'neighbours' and hide each other.",
        "Add the K distances or average them: the ranking of the points is the same when K is fixed.",
        "Alternative score: the distance to the K-th neighbour only."]),

      "Four details. Scoring a point already in the data set: leave it out of its own neighbours, or its nearest neighbour is itself at distance zero. The normal data must be clean, or anomalies become each other's neighbours and hide. Summing or averaging the K distances gives the same ranking when K is fixed; the exercise uses the sum. An alternative is the distance to the K-th neighbour only."),
]

# ---------------- Chapter 4: Choosing the threshold ----------------
EX2_ITEMS = [
    "Data: longitude and latitude of about 30,000 US cities. Train set = normal; AD_test.csv = the points to score.",
    "For each test point, find its 5 nearest training points with FAISS (L2).",
    "Anomaly score = the SUM of the 5 distances (the lecture averages: same ranking).",
    "The 50 highest scores are the anomalies; plot them in red, normal in blue, training points in black.",
    "Question 5.4: what do the anomalies have in common? Answer: they lie far from dense regions of training cities (low density)."]
SCENES += [
    S(custom("Choosing the threshold", p_thresh(0)),
      "How do we choose the threshold? Set it using normal data: score normal points and see what normal looks like. The normal point three has distances two, one, one, two, four, so its two smallest are one and one: score one. The normal point six has distances five, four, two, one, one: score one too. The query four point five scored zero point five.",
      pause=0.7),
    S(custom("Choosing the threshold", p_thresh(2)),
      "Normal scores are all around one, so a threshold of three sits comfortably above them. With T equal to three, the query at twenty scores fourteen and is flagged; the other three queries pass. A practical rule: look at the sorted normal scores and choose a high percentile."),
    S(custom("A percentile as the threshold", p_percentile(0)),
      "Here are the scores of one hundred normal items, sorted. A percentile threshold means the score below which a given share of normal items fall."),
    S(custom("A percentile as the threshold", p_percentile(1)),
      "The lecture suggests the ninety-ninth percentile for about one percent false alarms. By definition exactly one percent of the normal scores lie above it, so about one normal item in a hundred is flagged by mistake."),
    S(custom("A percentile as the threshold", p_percentile(2)),
      "The recitation uses the ninety-fifth percentile in a Gaussian example with K equal to ten: by definition that flags about five percent of points even when the data is perfectly clean. So the threshold decides how many alarms you get. It is a choice, a hyperparameter, set by what number of false alarms suits the application."),
    S(custom("Recitation: mislabelled data", p_mislabel(2)),
      "Recitation two gives two use cases for kNN anomaly detection. The first: labelled data where some labels look wrong, from noise or human mistakes. Class one is the upper right and class zero the lower left, but a few points sit in the wrong place. A line separates the groups, and the points on the wrong side, the red crosses, are probably mislabelled: their nearest neighbours all carry the other label. With labelled data, run the anomaly test inside each class separately."),
    S(custom("Recitation: far from everyone", p_parab(1)),
      "The second use case: points very far from all others. The normal data lies near the curve y equal x squared, with noise, and three points lie far from it. Choose K and a threshold T: if the average distance to the K nearest neighbours exceeds T, flag the point. The recitation also mentions using only the distance to the K-th neighbour."),
    S(bullets("Recitation: anomaly detection in a hospital", [
        "Vital signs (heart rate, oxygen level, blood pressure) usually fall in a range for healthy people.",
        "Compare a patient's current vitals with their own history and with similar patients.",
        "An unusual deviation can mean a critical condition: early intervention.",
        "Often applied in intensive care units, in real time."]),

      "The recitation's real-life example is healthcare. Vital signs like heart rate, oxygen level and blood pressure usually fall in a range for healthy people. Comparing a patient's current vitals with their own history, and with similar patients, kNN can flag an unusual deviation in real time. That can mean a critical condition and allows early intervention, which is common in intensive care units."),
    S(bullets2("Exercise 2: anomalous US cities", EX2_ITEMS),
      "Exercise two applies this. The data is the longitude and latitude of about thirty thousand American cities, and the training set is one normal class, ignoring labels. For every test point, find the five nearest training points with FAISS and Euclidean distance. The anomaly score is the sum of the five distances; the lecture averages, which gives the same ranking. The fifty highest scores are the anomalies.",
      exam="Exercise 2, anomaly part: sections 5.3 and 5.4"),
    S(bullets2("Exercise 2: anomalous US cities", EX2_ITEMS),
      "Then the report asks what the anomalies look like. A good answer: they are cities far from dense regions of training cities, for example in sparsely populated areas, so they have a low density in this representation. "
      "Important for the exam: this is the homework, so be ready to explain how the score is computed and why a high score means an anomaly.",
      exam="Exercise 2, anomaly part: sections 5.3 and 5.4"),
]
SCENES += pause_question(
    "Normal data: 1, 2, 4, 5, 7 and K = 2. What is the anomaly score of the query 10?",
    ["3", "4", "5", "9"], 1,
    "Distances from 10: 9, 8, 6, 5, 3. The two smallest are 3 and 5, so the score is (3 + 5) / 2 = 4.",
    "Pause and compute. Normal data is one, two, four, five, seven, and K is two. What is the anomaly score of the query ten? Options: three, four, five, nine.",
    "The answer is four. The distances from ten are nine, eight, six, five, and three. The two smallest are three, to the point seven, and five, to the point five. Their average is four. "
    "If your threshold was three, as before, this query would be flagged.")

# ---------------- Chapter 5: Clustering and the K-means objective ----------------
SCENES += [
    S(custom("Clustering: no labels", p_cluster(0)),
      "Job number three: clustering. Imagine tipping a bag of thousands of photographs onto the floor, with no captions, and sorting them into piles of similar ones. "
      "That is clustering. We have points, but no labels. So kNN has a problem: its neighbours carry no labels to vote on.",
      chapter="Clustering and K-means objective"),
    S(custom("Clustering: no labels", p_cluster(1)),
      "The idea: group the data into clusters, and let the cluster act as a label we invented. On the left, unlabelled points; after clustering, each belongs to a group. kNN is supervised, with labelled pairs x and y; clustering is unsupervised, with only the points x. We want points inside a cluster more related to each other than to other clusters."),
    S(bullets("Clustering: examples and a warning", [
        "MNIST handwritten digits: we hope for 10 clusters, one per digit, found without ever seeing the digit names.",
        "Marketing: customer segments from purchase history. Images: group pixels by colour to find regions.",
        "Warning: clusters have no names. In the GPS example the clusters need not be countries.",
        "There are many clustering methods. We learn the most used one: K-means."]),
      "Examples. The recitation shows MNIST handwritten digits: with ten clusters we hope for one group per digit, without being told what a digit is. In marketing, clusters are customer segments; in images, clusters of pixels by colour find regions. A warning: clusters have no names, and in the GPS example from video four they may not be countries. There are many clustering methods; we learn K-means."),
    S(custom("K-means: what we want", p_obj(2)),
      "K-means in words. We have unlabelled points and choose a number K, say two. The lecture states three requirements. One: each cluster k has a mean vector, called its centre or centroid, c k, that represents it: these are the triangles. Two: every sample is assigned to one and only one cluster."),
    S(custom("K-means: what we want", p_obj(3)),
      "Three: the best grouping is the one that minimises the sum of squared distances within clusters, where each distance is between a sample and the centre of its own cluster. "
      "Think of K delivery depots: you want the depots, and the assignment of customers to depots, that keep everybody's squared travel distance as small as possible."),
]
SCENES += derivation_steps("The K-means objective, built piece by piece", [
    (r"\|x-c_k\|^{2}=\sum_{s}\left(x^{s}-c_k^{s}\right)^{2}", "squared Euclidean distance between a point x and the centre c_k, summing over the coordinates s",
     "Let's build the formula. Start with one point x and one centre c k. The squared Euclidean distance is the sum, over the coordinates s, of the squared difference between x and c k in that coordinate."),
    (r"\sum_{x\in S_k}\|x-c_k\|^{2}", "the cost of one cluster S_k: add this over every point assigned to it",
     "Cluster k is the set of points S k. Its cost is the sum, over every point x in S k, of that squared distance to its centre c k."),
    (r"J=\sum_{k=1}^{K}\ \sum_{x\in S_k}\|x-c_k\|^{2}", "the total cost: add up all K clusters",
     "The total cost, which I call J, adds the cost of all K clusters. This measures how spread out the clusters are. Small means compact clusters."),
], legend=[(r"x", "a data point (a vector)"), (r"c_k", "centre of cluster k"), (r"S_k", "the set of points in cluster k"), (r"K", "number of clusters"), (r"s", "coordinate index")], size=58)
SCENES += derivation_steps("The K-means objective: the full statement", [
    (r"\min_{S_1,\dots,S_K,\;c_1,\dots,c_K}\ \ \sum_{k=1}^{K}\sum_{x\in S_k}\|x-c_k\|^{2}", "choose BOTH the partition into clusters and the centres to make J as small as possible",
     "And K-means asks us to minimise J, over two kinds of unknowns together: the partition into the sets S one to S K, and the K centres. "
     "Important for the exam: you must be able to write this objective and say what each part means. The slide uses exactly this squared Euclidean form, while the recitation writes a generic distance."),
    (r"\{1,2,4\},\ c=2:\ \ (1-2)^2+(2-2)^2+(4-2)^2=1+0+4=5", "a tiny check: one cluster with three points and the centre at 2",
     "A tiny check with numbers. One cluster containing the points one, two and four, with the centre at two. The squared distances are one, zero and four, so the cost of this cluster is five. "
     "Is two the best centre? Hold on, we will answer that very soon."),
], legend=[(r"S_k", "the set of points in cluster k"), (r"c_k", "centre of cluster k"), (r"K", "number of clusters")], size=62)
mark(SCENES[-2:], 0, "K-means objective (2026 Moed B Q1, older exams)")

SCENES += [
    S(custom("Why not just try every grouping?", p_partitions(1)),
      "Why not find the best grouping by trying all of them? Because there are far too many. "
      "Splitting n points into two non-empty groups can be done in two to the power of n minus one, minus one ways. For five points, that is fifteen.",
      ),
    S(custom("Why not just try every grouping?", p_partitions(4)),
      "For ten points, five hundred and eleven. For thirty points, over half a billion. For a hundred, about six times ten to the power of twenty-nine. And that is only two groups. The slide says the exact solution is exponential, and the problem is NP-hard in general. So we need a clever shortcut: the K-means algorithm, next. First we solve the easiest case: one cluster."),
]
SCENES += [
    S(custom("One cluster: where is the best centre?", p_bowlintro(1)),
      "The single-cluster case. We have N points and one centre c. The cost L of c is the sum of the squared distances from c to the points. Take the three points one, two and four. If we slide c along the line and plot the cost, we get a bowl, a parabola, because each term is a square and a sum of squares is a bowl."),
    S(custom("One cluster: where is the best centre?", p_bowlintro(3)),
      "At c equal to two, the cost is one plus zero plus four, which is five. At c equal to three, it is four plus one plus one, which is six: worse. Can we do even better than two? Where is the very bottom of the bowl?"),
]
SCENES += derivation_steps("One cluster: finding the best centre (1/2)", [
    (r"L(c)=\sum_{i=1}^{N}\|x_i-c\|^{2}", "cost of the single centre c over N points",
     "Here is the derivation from the lecture. The cost of a single centre c over N points is L of c, the sum over i from one to N of the squared distance between x i and c."),
    (r"\frac{dL}{dc}=\sum_{i=1}^{N}2\,(c-x_i)", "derivative of a sum = sum of derivatives; d/dc of (x_i - c)^2 is 2(c - x_i)",
     "To find the lowest point, differentiate. The derivative of a sum is the sum of derivatives, and the derivative of x i minus c, squared, with respect to c, is two times c minus x i. For vectors, this is the gradient, as in video three."),
    (r"0=2Nc^{*}-2\sum_{i=1}^{N}x_i", "set the derivative to zero at the best centre c*; the term 2c appears N times",
     "Set the derivative to zero at the best centre, c star. The term two c appears once for each of the N points, so the sum is two N times c star, minus two times the sum of all the points."),
], legend=[(r"c", "the centre (a vector)"), (r"x_i", "the i-th data point"), (r"N", "number of points in the cluster"), (r"c^{*}", "the best centre")], size=60)
SCENES += derivation_steps("One cluster: finding the best centre (2/2)", [
    (r"2Nc^{*}=2\sum_{i=1}^{N}x_i\ \ \Longrightarrow\ \ c^{*}=\frac{1}{N}\sum_{i=1}^{N}x_i", "divide both sides by 2N: the best centre is the average of the points",
     "Move the second term across, and divide both sides by two N. The best centre is the sum of the points divided by N: the average of the points, their mean. This is why the method is called K-means. "
     "Important for the exam: for squared Euclidean distance, the best centre of a cluster is its mean."),
    (r"\frac{d^{2}L}{dc^{2}}=2N>0", "positive second derivative: the zero-slope point is the bottom of the bowl, a minimum",
     "One more check. The second derivative is two N, which is positive, so the bowl opens upward and the point we found is the minimum, not a maximum."),
    (r"c^{*}=\frac{1+2+4}{3}=\frac{7}{3},\quad L(c^{*})=\frac{16+1+25}{9}=\frac{14}{3}\approx 4.67", "numbers: the best centre of 1, 2, 4",
     "Now our numbers. The mean of one, two and four is seven thirds, about two point three three. The cost there is sixteen ninths, plus one ninth, plus twenty-five ninths, which is fourteen thirds, about four point six seven. "
     "That beats five at c equal to two, and six at c equal to three, exactly as the bowl predicted."),
], legend=[(r"c^{*}", "the best centre"), (r"L(c)", "cost of the centre c"), (r"N", "number of points")], size=60)
mark(SCENES[-3:], 0, "Best centre = mean (2026 Moed B Q1)")
SCENES += [
    S(custom("One cluster: where is the best centre?", p_bowlintro(4)),
      "On the picture, the bottom of the bowl is at seven thirds, where the slope is zero, and the cost is four point six seven. "
      "This single-cluster result is the building block of K-means. Once the points are assigned to clusters, each cluster's centre should be moved to its mean. Next we alternate that with re-assigning the points."),
]
SCENES += pause_question(
    "A cluster has the points 2, 4 and 9. Which centre c gives the smallest sum of squared distances?",
    ["c = 4 (the middle point)", "c = 5 (the mean)", "c = 6", "c = 9 (the largest point)"], 1,
    "The best centre for squared distance is the mean: (2 + 4 + 9) / 3 = 5. Cost at 5: 9 + 1 + 16 = 26. At 4: 4 + 0 + 25 = 29.",
    "Pause and compute. A cluster has the points two, four and nine. Which centre gives the smallest sum of squared distances? A: four, the middle point. B: five, the mean. C: six. D: nine, the largest point.",
    "The answer is B. For squared distances the best centre is the mean: two plus four plus nine, over three, is five. The cost at five is nine plus one plus sixteen, twenty-six. At four, the middle point, it is four plus zero plus twenty-five, twenty-nine: worse. Later we will see that for Manhattan distance the median takes the role of the mean.")

# ---------------- Chapter 6: The K-means algorithm ----------------
SCENES += [
    S(bullets("Analogy: delivery depots", [
        "You open K depots in a city, but you do not know the best places.",
        "Every customer walks to the nearest depot. (Assign.)",
        "Then each depot moves to the middle of its own customers. (Update.)",
        "Customers re-choose, depots re-centre, and so on until nobody changes depot."]),
      "An everyday picture. You open K depots in a city, at any places. Every customer walks to the nearest depot: that is the assign step. Then each depot moves to the middle of its own customers: the update step. Now some customers find another depot closer, so they re-choose, the depots re-centre, and we repeat until nobody changes depot.",
      chapter="The K-means algorithm"),
]
SCENES += derivation_steps("K-means: the two steps", [
    (r"x\in S_k\ \Longleftrightarrow\ k=\mathrm{arg\,min}_{k'=1,\dots,K}\|x-c_{k'}\|^{2}", "ASSIGN: each point joins the group of its nearest centre (1-nearest-neighbour against the centres)",
     "Here are the two steps as the lecture writes them. Assign: a point x belongs to the group S k exactly when k is the arg min, that is, the index that gives the smallest value, of the squared distance from x to the centres. "
     "In words: each point joins its nearest centre. This is nothing but one-nearest-neighbour classification, where the training examples are the K centres."),
    (r"c_k=\frac{1}{|S_k|}\sum_{x\in S_k}x", "UPDATE: each centre becomes the mean of the points now in its group",
     "Update: the new centre c k is the sum of the points in S k, divided by the number of points in S k. This is the mean we derived earlier, which is the best centre for the groups we just built."),
    (r"S_k^{\mathrm{new}}=S_k^{\mathrm{old}}\ \ \mathrm{for\ every\ }k\ \Longrightarrow\ \mathrm{stop}", "repeat both steps until the assignment no longer changes",
     "And we repeat the two steps until the assignment no longer changes. Important for the exam: you must be able to run assign and update by hand, and say what each one computes."),
], legend=[(r"S_k", "the group of points of cluster k"), (r"c_k", "centre of cluster k"), (r"|S_k|", "number of points in S_k"), (r"\mathrm{arg\,min}", "the k that makes it smallest")], size=50)
mark(SCENES[-3:], 1, "assign = nearest centre, update = mean (2026 Moed B Q1)")
SCENES += [S(custom("K-means on a 2D picture", p_km2d(i, T2D)), say) for i, say in enumerate([
    "Now let's watch it on a picture. Twelve unlabelled points in the plane, and we ask for two groups.",
    "Step one: choose starting centres. I put both on the left, on purpose: this is a poor start, so you can see that the algorithm recovers.",
    "Assign. Every point goes to its nearest centre. The dashed line is exactly halfway between the two centres: everything on one side is nearer to c one, everything on the other side is nearer to c two. The cost J is about 122.",
    "Update. Each centre jumps to the mean of its group, shown by the arrows. The right centre travels far, because its group is spread out. With the new centres, J drops to about 56.",
    "Assign again. The halfway line has moved, and two points have changed group. Now the line runs between the two real blobs. J is about 31.",
    "Update again. The centres move to the middle of each blob, and J is about 19.6.",
    "Assign once more. No point changes group, so the centres cannot move either. We stop. Notice: J went 122, 56, 31, 19.6, and it never went up. We will prove that in a moment."])]
SCENES += [
    S(custom("The algorithm as pseudocode", p_pseudo(None, "Recitation 2, slide 25 and Recitation 4, slide 6: the same two steps in pseudocode.")),
      "The recitation's pseudocode: one, initialise the centroids; two, while not converged, three, assign each point to its closest centroid, four, update each centroid to the mean of its group; five, end; six, return the groups. It has converged when the centroids stop changing, exactly when the assignment stops changing. In practice we also cap the iterations, and a centre that gets no points keeps its old value, since the mean of nothing is undefined.",
      exam="K-means pseudocode and one step by hand (2026 Moed B Q1)"),
]
SCENES += pause_question(
    "Points 0, 2, 10, 12 and K = 2, starting centres c1 = 0 and c2 = 2. After ONE assign and ONE update, what are the new centres?",
    ["c1 = 1, c2 = 11", "c1 = 0, c2 = 8", "c1 = 0, c2 = 2", "c1 = 2, c2 = 8"], 1,
    "Assign: 0 goes to c1 (distance 0); 2, 10 and 12 are closer to c2 = 2 (distances 0, 8, 10 versus 2, 10, 12 from c1 = 0). Update: c1 = 0, c2 = (2 + 10 + 12) / 3 = 8.",
    "Pause and compute. The points are 0, 2, 10 and 12, K is two, and the centres start at zero and two. After one assign and one update, what are the new centres? "
    "A: one and eleven. B: zero and eight. C: zero and two. D: two and eight.",
    "The answer is B. Zero stays with c one. Two is at distance zero from c two, and ten and twelve are closer to c two as well. So the groups are zero alone, and two, ten, twelve. Update: c one stays at zero, c two is two plus ten plus twelve, over three, which is eight. Option A is what you get if you forget to assign first.")

# ---------------- Chapter 7: Why it works and a 1D example ----------------
SCENES += derivation_steps("Why the cost never goes up", [
    (r"J(S,c)=\sum_{k=1}^{K}\sum_{x\in S_k}\|x-c_k\|^{2}", "the cost, written as a function of the groups S and the centres c",
     "Now the question: why is this shortcut safe? Write the cost as J of S and c, since it depends on the groups S and the centres c together.",),
    (r"J(S^{t+1},c^{t})\ \leq\ J(S^{t},c^{t})", "ASSIGN step: centres fixed, every point moves to its NEAREST centre, so each of its terms can only shrink",
     "Step one, the assign step. The centres stay fixed and only the groups change. Every point moves to its nearest centre, so its squared distance can only get smaller or stay the same. "
     "Adding up terms that only shrink gives a cost that does not go up."),
    (r"J(S^{t+1},c^{t+1})\ \leq\ J(S^{t+1},c^{t})", "UPDATE step: groups fixed, each centre becomes the MEAN, the best centre for squared distance (proved earlier)",
     "Step two, the update step. Now the groups stay fixed and only the centres change. Each new centre is the mean of its group. Earlier we proved that the mean is the best possible centre for the sum of squared distances. "
     "So no other choice of centre could do better, and the cost does not go up."),
    (r"J_{t+1}\leq J_{t},\qquad J\geq 0,\qquad \#\ \mathrm{partitions}\leq K^{N}", "a cost that never rises, bounded below by zero, with finitely many groupings, must stop",
     "Chain the two steps: after a full round the cost is no larger than before. The cost is a sum of squares, so never below zero. And there are only finitely many ways to split N points into K groups, at most K to the power N. A number that never rises and cannot go below zero settles, so with finitely many groupings the algorithm must stop."),
], legend=[(r"S^{t}", "the groups after round t"), (r"c^{t}", "the centres after round t"), (r"J", "the K-means cost"), (r"K^{N}", "ways to give N points one of K labels")], size=58)
SCENES[-4].chapter = "Why it works, and a 1D example"
mark(SCENES[-4:], 3, "K-means cost never increases (2022 Moed B Q9)")
SCENES += [
    S(bullets2("Consequences, and what is NOT promised", [
        "Before it stops, every full round changes the groups, and then the cost strictly decreases. So a configuration of centres can never repeat.",
        "The algorithm always terminates (finitely many groupings).",
        "NOT promised: that the answer is the best possible. It stops at a LOCAL optimum, which depends on where you started.",
        "Past exams ask exactly this: true or false, and why (2022 Moed B Q9)."]),
      "Three consequences. First, before the algorithm stops, every round changes the groups and strictly decreases the cost, so a configuration of centres can never appear twice. Important for the exam: a past exam asked exactly this, true or false; the answer is false, with this reasoning. Second, the algorithm always terminates. Third, the catch: nothing says the final answer is the best. It stops at a local optimum that depends on the starting centres.",
      exam="K-means never revisits a configuration (2022 Moed B Q9)"),
]
SCENES += [S(custom("Lecture example in 1D: K-means by hand", p_ex1d(i)), say, **kw) for i, (say, kw) in enumerate([
    ("Now the lecture's worked example, which we run completely by hand. The data is six numbers on a line: 1, 2, 4, 7, 9, 10. We ask for K equal to two, and start with the means at 1 and 2. "
     "I will track the cost J after every step.", dict(exam="Run K-means by hand (lecture goal; 2026 Moed B Q1)")),
    ("Assign. The number 1 is at distance zero from c one, and 2 is at distance zero from c two. The number 4 is 3 from c one but 2 from c two, so it joins c two. So do 7, 9 and 10. "
     "The clusters are 1 alone, and 2, 4, 7, 9, 10. The cost is 0 plus 0 plus 4 plus 25 plus 49 plus 64, which is 142.", {}),
    ("Update. c one is just 1. c two is the mean of 2, 4, 7, 9 and 10: the sum is 32, divided by 5, so 6.4. The cost with these centres is 19.36 plus 5.76 plus 0.36 plus 6.76 plus 12.96, which is 45.2. A big drop from 142.", {}),
    ("Assign again, with the means at 1 and 6.4. The number 2 is 1 from c one but 4.4 from c two, so it switches to c one. The number 4 is 3 from c one and 2.4 from c two, so it stays with c two. "
     "The clusters are 1, 2 and 4, 7, 9, 10, and the cost is 26.84. The slide rounds this to 26.8.", {}),
    ("Update. c one is the mean of 1 and 2, which is 1.5. c two is the mean of 4, 7, 9, 10, which is 30 over 4, so 7.5. The cost is 21.5.", {}),
    ("Assign. The number 4 is now 2.5 away from c one and 3.5 away from c two, so it moves to c one. The clusters are 1, 2, 4 and 7, 9, 10. The cost is 15.5.", {}),
    ("Update. c one is 1 plus 2 plus 4, over 3, which is seven thirds, 2.33. c two is 7 plus 9 plus 10, over 3, which is twenty-six thirds, 8.67. The cost is 4.67 plus 4.67, which is 9.33.", {}),
    ("One more assign to check. The number 4 is 1.67 from c one and 4.67 from c two. The number 7 is 4.67 from c one and 1.67 from c two. Nobody moves, so we stop. "
     "The final clusters are 1, 2, 4 and 7, 9, 10, with cost 9.33. Here this is the best possible answer, though K-means does not promise that in general.", {})])]
SCENES += [
    S(custom("The cost only goes down", p_objseq(6)),
      "Look at the costs as a picture: 142 after the first assign, 45.2 after the first update, then 26.84, 21.5, 15.5 and 9.33. Every step goes down, exactly as the proof says: assign steps in blue, update steps in orange. In an exam, if your cost goes up, you made an arithmetic mistake. This is a very good self-check."),
]
SCENES += pause_question(
    "In the 1D example, why did the number 4 first join c2 (mean 2) and later switch to c1?",
    ["K-means picks points at random", "The centres moved, so the nearest centre changed", "Because the cost went up", "Because 4 is an outlier"], 1,
    "At the start 4 was 3 from c1 = 1 and 2 from c2 = 2. After the updates the means were c1 = 1.5 and c2 = 7.5, so 4 became closer to c1 (2.5 versus 3.5).",
    "Pause and think. In the one-dimensional example, why did the number 4 first join the second cluster, and later switch to the first? "
    "A: K-means picks points at random. B: the centres moved, so the nearest centre changed. C: because the cost went up. D: because four is an outlier.",
    "The answer is B. At the start, 4 was 3 from c one and 2 from c two. After the updates the centres were at 1.5 and 7.5, so 4 is 2.5 from c one but 3.5 from c two. The centres move, so the nearest centre can change. And the cost never goes up, so C is wrong.")

# ---------------- Chapter 8: Initialisation and limits ----------------
SCENES += [
    S(bullets("How to choose the starting centres", [
        "Worst: all zeros. Every centre is identical, so every point ties and all go to one centre.",
        "Naive: random values. A centre that lands far from all the data never gets a point.",
        "Better: pick K of the data points at random as the starting centres (the recitation: this usually works well).",
        "Even better: k-means++, which favours points far from the centres already chosen.",
        "In practice: run K-means several times and keep the run with the lowest cost."]),

      "Where do the starting centres come from? The slide gives a ladder. Worst: all zeros, so every centre is identical and all points go to one. Naive: random values, where a centre far from all the data never gets a point. Better: K random data points, which the recitation says usually works well. Even better: k-means plus plus, favouring points far from the centres already chosen. In practice, run K-means several times and keep the lowest cost.",
      chapter="Initialisation and limits"),
    S(custom("k-means++: spread the starting centres out", p_kpp(0)),
      "Let's see k-means plus plus on our six numbers. You would not open the second depot next door to the first. Pick the first centre at random from the data, say 2. The next centre should tend to be far from it."),
    S(custom("k-means++: spread the starting centres out", p_kpp(1)),
      "For every point, compute D squared: its squared distance to the nearest centre chosen so far. For the point 1 it is 1, for 4 it is 4, for 7 it is 25, for 9 it is 49, and for 10 it is 64. The point 2 itself has zero."),
    S(custom("k-means++: spread the starting centres out", p_kpp(2)),
      "Now pick the next centre at random, with probability proportional to D squared. The total is 143, so the point 10 has a 44.8 percent chance, 9 has 34.3 percent, and the close point 1 less than one percent. The slide only says it favours far points; proportional to the squared distance is the standard rule, so a far point is likely, not certain."),
    S(custom("Different starts, different answers", p_local(0)),
      "Why does the start matter so much? Take a new data set: 0, 1, 10, 11, 20, 21, with K equal to three. By eye, the best groups are the three neighbouring pairs."),
    S(custom("Different starts, different answers", p_local(1)),
      "Suppose we start unluckily, with the centres on 0, 1 and 10. Assign: 0 goes to the first centre, 1 to the second, and 10, 11, 20 and 21 all go to the third."),
    S(custom("Different starts, different answers", p_local(2)),
      "Update: the first two centres stay at 0 and 1, the third moves to the mean of 10, 11, 20, 21, which is 15.5. Assign again: 10 is 5.5 from 15.5 but 9 from 1, so nobody moves. The algorithm has converged, with cost 101."),
    S(custom("Different starts, different answers", p_local(4)),
      "Now start at 0, 10 and 11, a better start. It ends with the centres at 0.5, 10.5 and 20.5, and the cost is only 1.5. Same data, same K, same algorithm, two answers: 101 and 1.5. The first run is a local optimum: no single assign or update step improves it, but a much better solution exists. This is why K-means is not guaranteed to find the optimal clustering."),
    S(custom("Restarts: run it several times", p_restarts(3)),
      "The cure is restarts: run K-means from different random starts. Starting at 0, 1 and 10 gives cost 101. Starting at 0, 10 and 11 gives 1.5. Starting at 1, 10 and 20 also gives 1.5. We keep the run with the lowest final cost: the lecture's rule is to use multiple initialisations and pick the lowest objective. The price is only extra computing time."),
    S(bullets2("Limitations of K-means", [
        "It finds only a local optimum, and the result depends on the initialisation.",
        "The result depends on the distance and the representation. Rescale the features first!",
        "It is not clear how to choose K (next section).",
        "The clusters have no names. In the GPS example they need not be countries.",
        "It makes compact, round clusters: points are cut by straight lines between centres.",
        "  Yet K-means is one of the most used algorithms in machine learning."]),
      "The limitations, from the slide. It finds only a local optimum and depends on the initialisation. It depends on the distance and the representation, so rescale the features. It is not clear how to choose K. The clusters have no names. And clusters are compact, cut by straight lines. Important for the exam: an older exam showed two noisy waves, one above the other, and asked if K-means can separate top from bottom. It cannot: it cuts left from right. Even so, K-means is one of the most used algorithms in machine learning.",
      exam="K-means gives compact clusters (2022 Moed A Q13)"),
]
SCENES += pause_question(
    "You run K-means 3 times with different random starts. The final costs are 12.4, 9.1 and 9.1. What do you do?",
    ["Keep the first run", "Average the three results", "Keep a run with cost 9.1, the lowest", "Throw them all away: K-means failed"], 2,
    "Different starts reach different local optima. We keep the run with the lowest final cost J. Here that is 9.1 (two runs agree).",
    "Pause and think. You run K-means three times with different random starts, and the final costs are 12.4, 9.1 and 9.1. What do you do? "
    "A: keep the first run. B: average the three results. C: keep a run with cost 9.1, the lowest. D: throw them all away.",
    "The answer is C. Different starts can end in different local optima, so we compare final costs and keep the lowest. Averaging clusterings makes no sense, because cluster number one in one run need not match cluster number one in another.")

# ---------------- Chapter 9: Recitation ----------------
SCENES += [
    S(custom("Recitation: the code", lambda d, im: code_card(d, (100, 200, 1820, 200 + 40 + int(28 * 1.4) * 14), [
        "import numpy as np",
        "def kmeans(X, k, iters=100):",
        "    c = X[np.random.choice(len(X), k, replace=False)]   # init: k random samples",
        "    for _ in range(iters):",
        "        d = ((X[:, None, :] - c[None]) ** 2).sum(axis=2)  # squared distances",
        "        a = d.argmin(axis=1)                               # ASSIGN: nearest centre",
        "        new = np.array([X[a == j].mean(axis=0) if (a == j).any() else c[j]",
        "                        for j in range(k)])                # UPDATE: means",
        "        if np.allclose(new, c): break                      # converged",
        "        c = new",
        "    return a, c",
        "",
        "# with a library (scikit-learn):",
        "km = KMeans(n_clusters=4, init='k-means++', n_init=10).fit(X)   # km.inertia_ is J"], 28, [5, 6, 7])),
      "The recitation has a code section, so here is such code in numpy. Initialise with K random samples. Loop: the arg min of the squared distances is the assign step, the mean of each group is the update step, keeping the old centre if a group is empty. Stop when the centres stop moving. Scikit-learn does it in one line, with k-means plus plus starts and restarts, and reports the final cost as inertia.",
      chapter="Recitation: code, k, when to use"),
    S(bullets("Recitation 2 slide 25: a 2D check (our own numbers)", [
        "Points (0,0), (0,2), (4,0), (4,2), k = 2, starting centroids (0,0) and (4,0).",
        "Assign: (0,0) and (0,2) go to the first centroid ((0,2) is at distance 2, versus the square root of 20 for the other). (4,0) and (4,2) go to the second.",
        "Update: new centroids (0,1) and (4,1).",
        "Assign again: nothing changes. Converged, with cost 4 points times 1 squared = 4."]),
      "Check the pseudocode on four points: zero zero, zero two, four zero, four two, with starting centroids zero zero and four zero. Zero two is 2 from the first centroid and about 4.47 from the second, so it goes to the first; the right-hand pair goes to the second. The new centroids are zero one and four one, the pairs' means taken coordinate by coordinate. Assigning again changes nothing, and the cost is four."),
    S(custom("Choosing k: the elbow", p_elbow(0)),
      "Now the hyper-parameters, from recitation slide 27. Starting centroids: K random samples usually work well. Distance: Euclidean or Manhattan. And k: if you have a guess, use it. Otherwise run K-means for several k and plot the final total loss, W C S S, the within-cluster sum of squares. It falls as k grows, so we cannot just take the smallest."),
    S(custom("Choosing k: the elbow", p_elbow(1)),
      "Look for the elbow, the beginning of convergence, where the curve stops falling steeply. In the recitation plot the values are roughly 9,300 for two clusters, 4,400 for three, 1,650 for four, then only small drops. So k equal to four is a good choice, as the slide says. These values are read from the plot, so they are approximate."),
    S(custom("Choosing k: the elbow", p_elbow(2)),
      "A good point the slides only hint at: the curve goes up at k equal to seven. The best possible cost never rises when you add a cluster, so this run landed in a bad local optimum. Another reason for restarts. And cost zero is reached at k equal to the number of points, so the smallest cost alone must never choose k."),
    S(bullets("Mean or median? Manhattan distance", [
        "The update step uses the MEAN because the mean is the best centre for SQUARED Euclidean distance.",
        "Recitation 2 slide 27 allows Manhattan distance, the sum of absolute differences.",
        "For Manhattan distance the best centre is the MEDIAN (coordinate by coordinate). The algorithm is then called k-medians.",
        "With a generic distance, using the mean in the update is no longer optimal."]),
      "A subtle point. The update step uses the mean because the mean is best for squared Euclidean distance. The recitation also allows Manhattan distance, the sum of absolute differences. For that, the best centre is the median, coordinate by coordinate, and the algorithm is called k-medians. With another distance, the mean in the update is no longer optimal."),
]
SCENES += derivation_steps("Why the median for Manhattan distance", [
    (r"L(c)=\sum_{i=1}^{N}|x_i-c|", "the total Manhattan cost of one centre c, in one dimension",
     "Let's see why, in one dimension. The cost of a centre c is L of c, the sum of the absolute differences between c and each point."),
    (r"\frac{d}{dc}|x_i-c|=+1\ \ \mathrm{if}\ c>x_i,\qquad -1\ \ \mathrm{if}\ c<x_i", "each point pulls the slope by plus one if it is to the left of c, minus one if it is to the right",
     "The slope of one absolute value is plus one when c is to the right of the point, and minus one when c is to the left. So each point contributes plus or minus one to the slope, and no squares are involved."),
    (r"\frac{dL}{dc}=\#\{x_i<c\}-\#\{x_i>c\}", "slope = (number of points below c) minus (number above c)",
     "Add them up: the slope is the number of points below c, minus the number of points above c. It is zero when as many points are below as above. That is the definition of the median."),
], legend=[(r"c", "the candidate centre"), (r"x_i", "the i-th point"), (r"\#\{\cdot\}", "the number of points that satisfy it")], size=58)
SCENES += [
    S(custom("Mean versus median: an example", p_l1(3)),
      "From the recitation notes: the points 0, 0 and 10, with a Manhattan cost curve made of straight pieces. At the median, 0, the cost is 0 plus 0 plus 10, which is 10. At the mean, 3.33, it is 3.33 plus 3.33 plus 6.67, which is 13.33: worse. So pair squared Euclidean distance with the mean, and Manhattan distance with the median. Bonus: the median is not pulled by an outlier, one reason k-medians is more robust."),
    S(custom("K-means: when to use it", p_when(3)),
      "When should you use K-means? The recitation lists clusters that are well separated, compact and round, like Gaussians, with low overlap. A ring around a blob breaks it: with two clusters, K-means draws a straight line through the middle and cuts the ring in half. And outliers hurt: the mean is not robust, so one far point drags a centre away, which is why the recitation says to remove outliers first."),
    S(bullets("When to use K-means: the checklist", [
        "Well separated, compact, round clusters with low overlap.",
        "The number of clusters is known beforehand (or you can read an elbow).",
        "Low dimension: in high dimension, distances between points become nearly equal and mean little.",
        "Few outliers, or remove them first.",
        "Interpretability matters: a centroid is the average sample of its cluster."]),
      "The checklist, from recitation slide 28 and recitation four slide 9. Well separated, compact, round clusters; the number of clusters known; low dimension, since in very high dimension all points become almost equally far apart; few outliers; and interpretability, since a centroid is the average sample of its cluster."),
    S(bullets("Real-world uses (Recitation 2, slide 29)", [
        "Image processing: cluster pixels by colour, intensity or texture to find objects and regions (tumours in medical images, robots recognising objects).",
        "Marketing and retail: customer segments from purchase history, demographics and behaviour.",
        "Social networks: communities of people with similar interests or interactions.",
        "Remember the MNIST digits from earlier: we hoped for ten clusters."]),

      "Real uses. In image processing, clustering pixels by colour or texture finds regions and objects: tumours in medical images, or objects a robot must track. In marketing, customer segments. In social networks, communities. And the MNIST digits, where we hoped for ten clusters."),
]

# ---------------- Chapter 10: Exam workshop and older exams ----------------
SCENES += [
    S(slide_image(EXBQ, 2, "2026 Moed B, Question 1 (6 points): K-means on a 1D dataset with given initial centroids.", "Exam workshop: 2026 Moed B, Question 1", crop=(0.04, 0.07, 0.96, 0.45)),
      "The main event: The lecturer's own exam, 2026, Moed B, question one, 6 points. This is the K-means question of his exams, so we solve it slowly and completely. The data is the one-dimensional set 2, 3, 8, 12, with k equal to two, Euclidean distance, and initial centroids c one equal to 2 and c two equal to 10.",
      chapter="Exam workshop and wrap-up"),
    S(custom("Q1: the setting", p_q1(0)),
      "Part a, 3 points: which points are assigned to which cluster before running the algorithm, and explain. Part b, 3 points: what are the updated centroids after one step, and explain the computation. "
      "Important for the exam: both parts say explain, so half of the marks are for showing the rule you used.",
      exam="2026 Moed B Q1: K-means, 1D, given initial centroids"),
    S(custom("Q1 (a): distance to each centroid", p_q1(1)),
      "Part a. The rule: each point goes to the centroid that is nearest in Euclidean distance. In one dimension, that is just the absolute difference. "
      "The point 2: distance 0 from c one, 8 from c two, so c one. The point 3: 1 and 7, so c one. The point 8: 6 and 2, so c two. The point 12: 10 and 2, so c two."),
    S(custom("Q1 (a): the answer", p_q1(2)),
      "So the answer to part a: cluster one is 2 and 3, and cluster two is 8 and 12. Write the rule, the four comparisons, and the final clusters."),
    S(custom("Q1 (b): the update", p_q1(3)),
      "Part b. With L2 distance, the update is the mean of the points in each cluster. c one is 2 plus 3, over 2, which is 2.5. c two is 8 plus 12, over 2, which is 10. So the centroids are 2.5 and 10: c two did not move, which is fine. Say why you use the mean: it minimises the sum of squared distances, as we proved earlier.",
      exam="update = mean for L2 (2026 Moed B Q1b)"),
    S(custom("Q1: bonus checks", p_q1(4)),
      "Two extra checks that are not asked but keep you safe. Assign again with 2.5 and 10: nothing changes, so it has converged after one step. The cost at the start was 0 plus 1 plus 4 plus 4, which is 9; after the update it is 0.25 plus 0.25 plus 4 plus 4, which is 8.5. It went down, as the proof says."),
    S(bullets("How to write the answer for full marks", [
        "State the rule: each point joins the nearest centroid; in 1D the distance is |x - c|.",
        "Show the distances for every point to both centroids (a small table).",
        "Write the clusters clearly: {2, 3} and {8, 12}.",
        "For the update, say: for L2 distance the new centroid is the MEAN of the cluster, then compute it: 2.5 and 10.",
        "Do not forget: the question says 'explain'."]),
      "How to write this for full marks. State the rule: each point joins the nearest centroid, and in 1D the distance is the absolute difference. Show the distances, write the clusters, say that for L2 the new centroid is the mean, and compute it. And remember: it says explain."),
    S(slide_image(EXBA, 1, "The official answer (in Hebrew): clusters {2, 3} and {8, 12}, new centroids 2.5 and 10.", "Official answer to Q1", crop=(0.12, 0.06, 0.88, 0.82)),
      "Here is the official solution, in Hebrew. It says the same: assign by Euclidean distance, giving 2, 3 and 8, 12, then take the mean of each cluster, giving 2.5 and 10."),
]
SCENES += [S(custom("What if the start were different?", p_q1alt(i)), say, **kw) for i, (say, kw) in enumerate([
    ("Now let's go beyond the exam, to be ready for variations. What if the initial centroids had been 8 and 12? Same data, same algorithm.", dict(chapter=None)),
    ("Assign: 2 is 6 from c one and 10 from c two, so c one. 3 is 5 and 9, so c one. 8 is 0 and 4, so c one. 12 is 4 and 0, so c two. The clusters are 2, 3, 8 and 12 alone.", {}),
    ("Update: c one is 2 plus 3 plus 8, over 3, which is 4.33, and c two is 12. Assign again: 8 is 3.67 from c one and 4 from c two, so it stays. Nothing changes, so the algorithm stops.", {}),
    ("The cost is 20.67, much worse than 8.5. This is the same lesson as before: with a different start, K-means ends in a local optimum. "
     "The lecturer's start at 2 and 10 happens to lead to the best answer. Starting at 2 and 3 would also reach it, after two updates.", {})])]
SCENES += [
    S(bullets("Variations the examiner could ask", [
        "Same data, other starting centroids: redo assign and update. Different starts can give different final clusters.",
        "How many iterations until convergence? Here: assign, update, assign with no change.",
        "The cost J after each step (9 at the start, 8.5 after the update).",
        "Manhattan distance instead of L2: the assignment uses |x - c| again, but the update is the MEDIAN. For {2, 3} any centre between 2 and 3 is equally good.",
        "A 2D version: same method, with coordinates handled one at a time for the mean."]),
      "Variations the examiner could ask. Other starting centroids, how many iterations to convergence, or the cost after each step. Or Manhattan distance: the assignment looks the same in one dimension, but the update becomes the median, and for a cluster of two points any centre between them is equally good. Or a two-dimensional version, with each coordinate of the mean taken separately."),
]
SCENES += [
    S(bullets("Older exams (1/2): 2022 Moed B, Q8 and Q9", [
        "Q9: 'Standard K-means on m different points might revisit the same configuration of centroids on different iterations before convergence.' True or false?",
        "  FALSE. Each round does not increase J, and strictly decreases it unless the groups stay the same (then it stops). A strictly decreasing cost can never repeat.",
        "Q8, leader clustering (a K-means variant: if a point is farther than t from its nearest centroid, it starts a NEW cluster):",
        "  1 True: the number of clusters starts at k and only grows.  2 False: small t makes every point its own cluster.",
        "  3 True: an outlier gets its own cluster instead of dragging a centroid.  4 False: more clusters means more flexibility, more overfitting."]),
      "Older questions, as secondary practice. 2022 Moed B, question nine: might standard K-means revisit the same configuration of centroids? False: each round does not increase the cost and strictly decreases it unless the groups stay the same, then we stop, so a strictly decreasing cost never repeats. Question eight is leader clustering, where a point farther than t from its nearest centroid starts a new cluster. One: at least as many clusters as K-means, true. Two: equals K-means for small t, false, every point becomes its own cluster. Three: better with outliers, true. Four: less overfitting, false, more clusters means more flexibility.",
      pause=0.7),
    S(bullets("Older exams (2/2): 2024 Moed B, Q10", [
        "Pseudo-code: for every t from 1 to m, run an assign-and-update loop with t random centres, then keep the t with the smallest total distance G.",
        "1. Which learner is it similar to? K-means (Lloyd's algorithm).",
        "2. The major difference: it chooses the number of clusters itself, by trying every t.",
        "3. Same t* for all inputs of size m? True (intended): G only falls as t grows, so t* = m (each point its own cluster, G = 0).",
        "4. Is it ERM? Yes: it minimises the training cost G. 5. Regularised? NO: add a penalty, e.g. G + lambda times t."]),
      "The second is from 2024, Moed B, question ten, the Crazy-Algorithm: K-means with t centres for every t from one to m, keeping the t with the smallest total distance. The major difference from K-means is that it chooses the number of clusters itself. Since the cost only falls as t grows, it always picks t equal to m, with cost zero: the elbow lesson again. It follows ERM but is not regularised; to regularise, add a penalty such as G plus lambda times t. This is our solution; the exam has no official one."),
    S(bullets("Common mix-ups", [
        "Retrieval is not classification: no labels, no vote. A larger anomaly score means MORE anomalous, and the threshold is a choice.",
        "Clustering has no labels: no 'accuracy', and clusters have no names. K in K-means = clusters; K in kNN = neighbours.",
        "Assign uses distances to the centres; update uses means. Do the assign FIRST, then the update.",
        "The mean is the best centre only for SQUARED Euclidean distance. Manhattan distance gives the median.",
        "K-means converges to a LOCAL optimum, so restart. J never goes up in a correct run.",
        "J always falls when k grows, so choose k with the elbow, not the minimum."]),
      "Common mix-ups. Retrieval is not classification: no labels, no vote. A larger anomaly score means more anomalous, and the threshold is a choice. Clustering has no labels, so no accuracy and no cluster names. K is neighbours in kNN, clusters in K-means. In K-means, assign first, then update. The mean is best only for squared Euclidean distance; Manhattan gives the median. It converges to a local optimum, so restart. The cost never goes up, but always falls when k grows, so choose k by the elbow."),
    S(bullets("Summary", [
        "Retrieval: sort by distance to the query, return the K nearest. Representation matters.",
        "Anomaly score = average distance to the K nearest normal points; above threshold T means anomaly. Set T on normal data (99th percentile).",
        "K-means objective: sum of squared distances to the centres. All groupings: exponential. Best single centre: the mean.",
        "Assign, update, repeat. J never increases (142, 45.2, 26.84, 21.5, 15.5, 9.33), but only a local optimum.",
        "Random data points or k-means++, restarts, elbow for k. Manhattan distance: median."]),
      "Let's summarize. Retrieval returns the K nearest items to a query. Anomaly detection scores a point by its average distance to the K nearest normal points, and flags it above a threshold set from normal data, for example the ninety-ninth percentile. The K-means objective is the sum of squared distances to the cluster centres; trying every grouping is hopeless, and for one cluster the best centre is the mean. K-means repeats assign and update until nothing changes: the cost never goes up, so it stops, but at a local optimum. We use random data points or k-means plus plus, restarts, and the elbow. For Manhattan distance the update is the median."),
    S(bullets("Answer from memory before video 6", [
        "1. How do you compute the anomaly score of a point, and how do you choose the threshold?",
        "2. Write the K-means objective, and its two steps. Run them on 2, 3, 8, 12 with starting centres 2 and 10.",
        "3. Derive why the best single centre is the mean (which distance?). Why can the cost never go up, and why is the answer still not the best one? How do you choose k?"]),
      "Before the next video, answer from memory. One: how do you compute the anomaly score, and how do you choose the threshold? Two: write the K-means objective and its two steps, and run them on 2, 3, 8, 12 with starting centres 2 and 10. Three: derive why the best single centre is the mean, and for which distance; explain why the cost never goes up yet the answer is not guaranteed best, and how to choose k. In video six we ask a deeper question: how rich can a family of prophets be before it overfits?"),
]

QUESTIONS = [{'q': 'Data 1, 2, 4, 5, 7 and K = 2. What is the kNN anomaly score of the query 20?',
  'options': ['13', '14', '15', '19'],
  'answer': 1,
  'explain': 'Distances: 19, 18, 16, 15, 13. The two smallest are 13 and 15; their average is 14. (Lecture 2, slide 45.)',
  'exam': True},
 {'q': 'You set the anomaly threshold at the 95th percentile of the scores of perfectly clean data. Roughly what fraction of clean points '
       'will be flagged?',
  'options': ['0%', '5%', '50%', '95%'],
  'answer': 1,
  'explain': 'By definition 5% of the clean scores lie above their own 95th percentile. The threshold decides the false alarm rate '
             '(Recitation 2, slide 20).'},
 {'q': 'What exactly does the K-means objective minimise?',
  'options': ['The number of clusters',
              'The sum, over all clusters, of the squared distances from each point to the centre of its own cluster',
              'The distance between the two closest centres',
              'The number of misclassified points'],
  'answer': 1,
  'explain': 'J = sum over k of sum over x in S_k of ||x - c_k||^2, minimised over the partition and the centres together. (Lecture 2, '
             'slides 47-48.)',
  'exam': True},
 {'q': 'A single cluster contains the points 1, 3 and 8. With squared Euclidean distance, what is the best centre and its cost?',
  'options': ['c = 3, cost 29', 'c = 4, cost 26', 'c = 4, cost 14', 'c = 8, cost 58'],
  'answer': 1,
  'explain': 'The best centre is the mean: (1 + 3 + 8) / 3 = 4. Cost = 9 + 1 + 16 = 26. At c = 3 the cost is 4 + 0 + 25 = 29. (Mean '
             'derivation, slide 50.)',
  'exam': True},
 {'q': 'In the anomaly-detection exercise (Exercise 2, section 5.3) the score is the SUM of the 5 nearest distances, while the lecture '
       'uses the average. Does this change which points are the top 50 anomalies?',
  'options': ['Yes, the ranking changes',
              'No, the average is the sum divided by 5, so the ranking is identical',
              'Only for L1',
              'Only if some points tie'],
  'answer': 1,
  'explain': 'Dividing every score by the same fixed K = 5 keeps the order, so the top 50 are the same.',
  'exam': True},
 {'q': 'Explain in your own words how kNN anomaly detection works and how you would choose the threshold in practice. Mention what can go '
       'wrong with the normal data.',
  'open': True,
  'explain': 'Score(x) = average distance from x to its K nearest normal points (leave x itself out). If the score exceeds a threshold T, '
             'flag x as an anomaly. Choose T from scores of normal data, for example the 99th percentile for about 1% false alarms; it is '
             "a hyperparameter. The normal data must be clean: anomalies inside it become each other's neighbours and hide. The method "
             'also depends strongly on the representation and distance.'},
 {'q': 'Derive that the best centre of a single cluster under squared Euclidean distance is the mean. Then say what changes if the '
       'distance is Manhattan.',
  'open': True,
  'explain': 'L(c) = sum_i ||x_i - c||^2. Its derivative is sum_i 2(c - x_i). Setting it to zero gives 2Nc - 2 sum_i x_i = 0, so c = (1/N) '
             'sum_i x_i, the mean. The second derivative 2N is positive, so it is a minimum. (For Manhattan distance the best centre is '
             'the coordinate-wise median instead: see the mean versus median section.)'},
 {'q': 'In ONE iteration of K-means, what do the two steps do?',
  'options': ['Assign: move each point to the nearest centre. Update: move each centre to the mean of its points.',
              'Assign: pick K random points. Update: sort them by distance.',
              'Assign: compute the cost J. Update: add one more cluster.',
              'Assign: move each centre to the median. Update: label the clusters.'],
  'answer': 0,
  'explain': 'Assign = every point joins its nearest centre (1-nearest-neighbour against the centres). Update = every centre becomes the '
             'mean of its group (best centre for squared L2). Repeat until the assignment stops changing. (Lecture 2, slide 51.)',
  'exam': True},
 {'q': 'X = {1, 4, 5, 10}, k = 2, L2 distance, initial centroids c1 = 1 and c2 = 10. What are the updated centroids after one step?',
  'options': ['c1 = 3.33, c2 = 10', 'c1 = 4, c2 = 10', 'c1 = 2.5, c2 = 7.5', 'c1 = 1, c2 = 10'],
  'answer': 0,
  'explain': '4 is 3 from c1 and 6 from c2; 5 is 4 from c1 and 5 from c2; so the clusters are {1, 4, 5} and {10}. Means: (1 + 4 + 5) / 3 = '
             '3.33 and 10. (Like 2026 Moed B, Q1.)',
  'exam': True},
 {'q': 'Why can the K-means cost J never increase from one round to the next?',
  'options': ['Assign moves each point to a nearer centre, and the mean is the best centre for fixed groups',
              'Because the algorithm picks the best of all groupings',
              'Because J is always zero at the end',
              'Because K never changes'],
  'answer': 0,
  'explain': "Assign (centres fixed) can only shrink each point's squared distance; update (groups fixed) uses the mean, the minimiser of "
             'the sum of squared distances. So J(new) <= J(old). With J >= 0 and finitely many groupings the algorithm stops.',
  'exam': True},
 {'q': 'True or false: standard K-means might visit the same configuration of centroids twice before it stops. Which reasoning is right?',
  'options': ['False: before stopping, every round strictly decreases J, so a configuration cannot repeat',
              'True: the centres move at random',
              'True: J goes up and down',
              'False: K-means stops after exactly one round'],
  'answer': 0,
  'explain': 'A strictly decreasing cost never returns to an earlier value. (2022 Moed B, Q9; our solution.)',
  'exam': True},
 {'q': 'K-means finishes with cost 101 on one run and 1.5 on another run, same data and same K. What explains this and what do you do?',
  'options': ['Different starts end in different local optima; keep the run with the lowest cost',
              'One run has a bug; rerun until both are 101',
              'The cost depends on the order of the points; sort the data',
              'K-means is random at every step'],
  'answer': 0,
  'explain': 'K-means only reaches a local optimum that depends on the initial centres. Use restarts (or k-means++) and keep the lowest J. '
             '(Lecture 2, slides 53-54.)'},
 {'q': 'The cluster {0, 0, 10} with MANHATTAN distance. Which centre is best and what is its cost?',
  'options': ['The median 0, cost 10', 'The mean 3.33, cost 13.33', 'c = 5, cost 15', 'c = 10, cost 20'],
  'answer': 0,
  'explain': 'For Manhattan distance the slope of the cost is (number of points below c) minus (number above c); it is zero at the median. '
             'Cost at 0 is 10; at the mean 3.33 it is 13.33. (Recitation 2, slide 25.)',
  'exam': True},
 {'q': 'Run K-means on 1, 2, 4, 7, 9, 10 with K = 2 and starting centres 1 and 2. Give the clusters and centres after the FIRST assign and '
       'update, and the cost after the first assign.',
  'open': True,
  'explain': 'Assign: 1 to c1; 2 to c2 (distance 0); 4 is 3 from c1 and 2 from c2, so c2; 7, 9, 10 to c2. Clusters {1} and {2, 4, 7, 9, '
             '10}, cost 0 + (0 + 4 + 25 + 49 + 64) = 142. Update: c1 = 1, c2 = 32/5 = 6.4 (cost 45.2). The run later ends with {1, 2, 4}, '
             '{7, 9, 10}, centres 2.33 and 8.67 and cost 9.33.',
  'exam': True}]

EXAM_FOCUS = ['Compute a kNN anomaly score by hand (list distances, take the K smallest, average) and apply a threshold; know how a percentile sets the '
 'false alarm rate.',
 'Write the K-means objective and explain it: a sum of squared distances to the cluster centre, minimised over partition AND centres.',
 'Derive (or at least state with the reason) that the best centre under squared Euclidean distance is the mean.',
 'Know the homework: Exercise 2 anomaly score = sum of 5 nearest distances, top 50 flagged, and what the anomalies look like.',
 'Run K-means by hand on a small 1D (or 2D) set with given initial centroids: write the nearest-centroid rule, a distance table, the '
 'clusters, and the updated means (2026 Moed B Q1).',
 'Explain why the cost never increases (assign = nearer centre, update = mean is the best centre) and why that gives termination but only '
 'a local optimum; a configuration never repeats (2022 Moed B Q9).',
 'Know which centre goes with which distance: squared Euclidean gives the mean, Manhattan gives the median.',
 'Know initialisation (random samples, k-means++, restarts) and how to choose k (elbow), and when K-means is a poor choice.']

EXAM_PRACTICE = ['2026 Moed B, Question 1 (exams/IML_2026_Moed_B.pdf): K-means on X = {2, 3, 8, 12}, initial centroids 2 and 10; official '
 'answer: exams/IML_2026_Moed_B_Answer.pdf (solved in the workshop above)',
 '2022 Moed B, Question 9 (exams/67577_2022_2_2_1.pdf): K-means never revisits a configuration (our solution; no official one)',
 '2022 Moed B, Question 8 (exams/67577_2022_2_2_1.pdf): leader clustering, a K-means variant with a threshold t (our solution; no official '
 'one)',
 "2024 Moed B, Question 10 (exams/67577_2024_2_2_1.pdf): the 'Crazy-Algorithm' = K-means with model selection (our solution; no official "
 'one)',
 '2022 Moed A, Question 13 (exams/67577_2022_2_1_1.pdf): spectral clustering of two sine waves; only the K-means statements belong to this '
 'video (our solution; no official one)']

RECITATION_PRACTICE = ['Recitation 2, slide 19-20: for the data 1, 2, 4, 5, 7 compute the anomaly scores with K = 1 and K = 3 and see how the ranking changes.',
 'Recitation 2, slide 24 and Lecture 2 slide 50: re-derive the best single centre for the points 0, 4, 8 and check the cost at c = 3, 4 '
 'and 5.',
 'Exercise 2, section 5.3: implement the sum of the 5 nearest distances with FAISS and describe the anomalies you find (section 5.4).',
 'Self-check: list 6 numbers of your own, pick K = 2 and a query far from them, and compute its score by hand.',
 'Recitation 2, slide 25: run K-means on (0,0), (0,2), (4,0), (4,2) from the centroids (0,0) and (4,0), then try the starting centroids '
 '(0,0) and (0,2) and compare the final cost.',
 'Lecture 2, slide 52: redo the 1D example 1, 2, 4, 7, 9, 10 from the starting means 4 and 7, and write the cost after every step.',
 'Recitation 2, slide 27 (and Recitation 4, slide 8): read k from the elbow plot and explain the bump at k = 7.',
 'Recitation 2, slide 25 note: for the points {0, 0, 10}, compute the Manhattan cost at the mean and at the median.',
 '2026 Moed B, Question 1 again, with initial centroids 3 and 12, then with Manhattan distance.']

CHEATSHEET = ['Retrieval: sort the database by distance to the query, return the K nearest. No labels, no vote. The representation and distance decide '
 'quality.',
 'Anomaly score(x) = (1/K) * sum of the distances from x to its K nearest normal points (exclude x itself). Flag if score > T.',
 'Threshold T: set from normal data, e.g. the 99th percentile of normal scores gives about 1% false alarms (95th percentile: about 5%).',
 'Worked example: data 1, 2, 4, 5, 7, K = 2: query 4.5 scores 0.5, query 20 scores (13 + 15)/2 = 14, normal 3 and 6 score 1, T = 3 flags '
 'only 20.',
 'Exercise 2: score = SUM of the 5 nearest distances (same ranking as the average); top 50 = anomalies.',
 'K-means objective: min over S_1..S_K and c_1..c_K of sum_k sum_{x in S_k} ||x - c_k||^2.',
 "One cluster: L(c) = sum ||x_i - c||^2; dL/dc = sum 2(c - x_i) = 0 gives c* = (1/N) sum x_i, the mean (L'' = 2N > 0).",
 'K-means loop: ASSIGN x to S_k with k = argmin_k ||x - c_k||^2 (1-NN against the centres); UPDATE c_k = (1/|S_k|) sum_{x in S_k} x; '
 'repeat until the assignment does not change.',
 'Objective J = sum_k sum_{x in S_k} ||x - c_k||^2 never increases: assign moves points to a nearer centre, update uses the mean (the best '
 'centre for squared L2). J >= 0 and finitely many partitions, so it stops. A configuration can never repeat.',
 'It stops at a LOCAL optimum that depends on the initial centres: data 0, 1, 10, 11, 20, 21 with K = 3 gives J = 101 or J = 1.5.',
 'Initialisation: all zeros is terrible; random values are poor; K random data points are good; k-means++ favours far points (probability '
 'proportional to D^2); run several restarts and keep the lowest J.',
 'Choosing k: plot the final cost against k and take the elbow (the cost always falls as k grows; zero at k = N). A rise (e.g. k = 7 in '
 'the recitation plot) means a bad local optimum.',
 'Mean goes with squared Euclidean distance; the median goes with Manhattan distance (k-medians): dL/dc = #{x_i < c} - #{x_i > c}. Example '
 '{0, 0, 10}: median cost 10, mean cost 13.33.',
 '2026 Moed B Q1: X = {2, 3, 8, 12}, k = 2, c = (2, 10): clusters {2, 3}, {8, 12}; after one step c = (2.5, 10); converged; J goes 9 '
 'to 8.5. Start (8, 12) would end at {2, 3, 8}, {12}, J = 20.67.']

FLASHCARDS = [{'front': 'What does retrieval do?',
  'back': 'Sort the database by distance to the query and return the K nearest items. No labels, no vote. Used in search engines, '
          'recommendations and RAG chatbots.',
  'exam': False},
 {'front': 'What is RAG?',
  'back': 'Retrieval-augmented generation: a chatbot first retrieves the most relevant documents, then the language model writes the '
          'answer using them.',
  'exam': False},
 {'front': 'How is the kNN anomaly score defined?',
  'back': 'The average distance from the point to its K nearest (normal) neighbours. If it is above a threshold T the point is flagged as '
          'an anomaly.',
  'exam': True},
 {'front': 'Anomaly scores for data 1, 2, 4, 5, 7 with K = 2: queries 4.5 and 20?',
  'back': 'Query 4.5: (0.5 + 0.5)/2 = 0.5, normal. Query 20: (13 + 15)/2 = 14, anomaly. Normal points 3 and 6 score 1, so T = 3 flags only '
          '20.',
  'exam': True},
 {'front': 'How do you choose the anomaly threshold?',
  'back': 'From the scores of normal data. For about 1% false alarms take the 99th percentile of the normal scores. A 95th percentile '
          'flags about 5% of even clean data.',
  'exam': False},
 {'front': 'Two details when scoring a point that is already in the data?',
  'back': 'Exclude the point from its own neighbours (its nearest neighbour would be itself at distance 0), and make sure the normal data '
          'is clean of anomalies.',
  'exam': False},
 {'front': 'Sum or average of the K distances for the anomaly score?',
  'back': 'Same ranking for a fixed K (average = sum / K). The lecture averages, Exercise 2 sums the 5 nearest distances.',
  'exam': True},
 {'front': 'Supervised versus unsupervised learning?',
  'back': 'Supervised: data (x_i, y_i) with labels. Unsupervised: only points x_i, no labels; clustering is the example.',
  'exam': False},
 {'front': 'K-means objective?',
  'back': 'min over S_1..S_K and c_1..c_K of the sum over k of the sum over x in S_k of ||x - c_k||^2: total squared distance of every '
          'point to the centre of its own cluster.',
  'exam': True},
 {'front': 'Why not try all possible clusterings?',
  'back': 'Exponentially many: 2 groups of n points can be formed in 2^(n-1) - 1 ways (more than half a billion for n = 30). The problem '
          'is NP-hard, so K-means is an iterative approximation.',
  'exam': False},
 {'front': 'Derive the best single centre for squared distance.',
  'back': "L(c) = sum ||x_i - c||^2, dL/dc = sum 2(c - x_i) = 0, so c* = (1/N) sum x_i = the mean. L'' = 2N > 0 so it is a minimum.",
  'exam': True},
 {'front': 'Best centre of the cluster {1, 2, 4} and its cost?',
  'back': 'The mean 7/3 = 2.33; the cost is 16/9 + 1/9 + 25/9 = 14/3 = 4.67 (cost at c = 2 is 5, at c = 3 it is 6).',
  'exam': False},
 {'front': 'K in kNN versus K in K-means?',
  'back': 'kNN: number of nearest neighbours that vote. K-means: number of clusters.',
  'exam': False},
 {'front': 'The two steps of K-means?',
  'back': 'ASSIGN: each point joins the nearest centre (argmin of the squared distance). UPDATE: each centre becomes the mean of its '
          'group. Repeat until the assignment does not change.',
  'exam': True},
 {'front': 'Which classifier is the assign step?',
  'back': '1-nearest-neighbour classification, where the training examples are the K centres.',
  'exam': False},
 {'front': 'Why does the K-means cost never increase?',
  'back': 'Assign moves each point to a nearer (or equal) centre, so each term shrinks; update uses the mean, the best centre for fixed '
          'groups. J >= 0 and finitely many partitions, so it stops.',
  'exam': True},
 {'front': 'Can K-means revisit the same configuration of centroids before it stops?',
  'back': 'No. Before stopping, every round strictly decreases J, so a configuration cannot repeat (2022 Moed B Q9).',
  'exam': True},
 {'front': 'Does K-means find the globally best clustering?',
  'back': 'No, only a local optimum that depends on the starting centres. Example 0, 1, 10, 11, 20, 21 with K = 3: J = 101 or J = 1.5.',
  'exam': True},
 {'front': 'Cost sequence of the lecture example (1, 2, 4, 7, 9, 10; K = 2; start 1 and 2)?',
  'back': '142, 45.2, 26.84, 21.5, 15.5, 9.33. Final clusters {1, 2, 4} and {7, 9, 10}.',
  'exam': False},
 {'front': '2026 Moed B Q1: X = {2, 3, 8, 12}, c = (2, 10)?',
  'back': 'Clusters {2, 3} and {8, 12}; after one step c1 = 2.5, c2 = 10 (mean of each cluster, L2). Converged; J falls from 9 to 8.5.',
  'exam': True},
 {'front': 'Ladder of initialisations?',
  'back': 'All zeros: terrible. Random values: poor. K random data points: good. k-means++: favours far points. In practice: several '
          'restarts, keep the lowest J.',
  'exam': False},
 {'front': 'How does k-means++ pick centres?',
  'back': 'First centre random; each next one is drawn with probability proportional to D^2 (the squared distance to the nearest centre '
          'already chosen).',
  'exam': False},
 {'front': 'How do you choose k?',
  'back': 'Run K-means for many k, plot the final cost (WCSS), take the elbow where the drops stop. The cost always falls with k, so the '
          'minimum is useless.',
  'exam': True},
 {'front': 'Best centre for Manhattan distance?',
  'back': 'The coordinate-wise median (k-medians). For {0, 0, 10}: median 0 costs 10, mean 3.33 costs 13.33. The mean is best only for '
          'squared Euclidean distance.',
  'exam': True},
 {'front': 'When is K-means a good choice?',
  'back': 'Compact, round, well separated clusters, known k, low dimension, few outliers, interpretable centroids.',
  'exam': False},
 {'front': 'Two ways K-means can fail?',
  'back': 'A ring around a blob (straight-line boundaries cannot separate it); an outlier drags a mean. Also bad local optima and wrongly '
          'scaled features.',
  'exam': False},
 {'front': 'What does the stopping rule and an empty cluster do?',
  'back': 'Stop when the assignment (or the centroids) no longer changes, or after a maximum number of iterations. An empty cluster has no '
          'mean: keep the old centre.',
  'exam': False},
 {'front': 'Crazy-Algorithm (2024 Moed B Q10)?',
  'back': 'K-means run for every t = 1..m, keeping the t with the smallest total distance G: picks t = m (G = 0). ERM yes, regularised no; '
          'add a penalty such as G + lambda t.',
  'exam': False}]

