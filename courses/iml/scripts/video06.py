from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

L3 = "Lecturs/iml_2026_27_week03_student.pdf"
R4 = "Recitations/Recitation 4 - Decision trees, VC dimensions.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"



VIDEO = {
    "id": "v06-vc-dimension",
    "number": 6,
    "lecture": 3,
    "lecture_title": "VC dimension and decision trees",
    "title": "Decision stumps, No Free Lunch and the VC dimension",
    "subtitle": "Parametric models, why counting hypotheses fails, No Free Lunch, shattering, VC dimension of stumps, intervals, lines and rectangles, the fundamental theorem, and the lecturer's exam questions solved step by step",
    "source": "Week 3, slides 20-38",
    "recitation": "Recitation 4, slides 10-26",
}

INF = float("inf")
C1, C0 = CYAN, PINK          # label 1 / label 0 colours used in every shattering diagram
PANEL = PANEL2
SHADE = PALE_TE
EDGE = EDGE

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
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def labelled_dot_legend(d, x=100, y=172):
    dot(d, (x + 18, y), 1, 15, 20); d.text((x + 44, y - 16), "label 1", font=font(26), fill=INK)
    dot(d, (x + 210, y), 0, 15, 20); d.text((x + 236, y - 16), "label 0", font=font(26), fill=INK)
    d.rounded_rectangle([x + 380, y - 13, x + 410, y + 13], radius=6, outline=GREEN, width=4)
    d.text((x + 422, y - 16), "some hypothesis makes this labeling", font=font(26), fill=GREEN)
    d.rounded_rectangle([x + 880, y - 13, x + 910, y + 13], radius=6, outline=RED, width=4)
    d.text((x + 922, y - 16), "none does", font=font(26), fill=RED)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def paste_panel(im, rect, inner, ok):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    sub = inner(w, h)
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

# ======================================================================
# witnesses: for a labeling, find a hypothesis of the class that produces it (brute force, so every diagram is correct)
# ======================================================================
def cuts_of(xs):
    s = sorted(xs)
    return [s[0] - 0.08] + [(a + b) / 2 for a, b in zip(s, s[1:])] + [s[-1] + 0.08]

def wit1d(kind, xs, labs):
    labs = tuple(labs)
    cs = cuts_of(xs)
    if kind in ("one", "two"):
        for t in cs:
            if tuple(int(x >= t) for x in xs) == labs: return ([(t, INF)], [t])
            if kind == "two" and tuple(int(x < t) for x in xs) == labs: return ([(-INF, t)], [t])
    elif kind in ("int", "intpol"):
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                a, b = cs[i], cs[j]
                if tuple(int(a <= x <= b) for x in xs) == labs: return ([(a, b)], [a, b])
        if all(l == 0 for l in labs): return ([], [])
        if kind == "intpol":
            for i in range(len(cs)):
                for j in range(i + 1, len(cs)):
                    a, b = cs[i], cs[j]
                    if tuple(int(not (a <= x <= b)) for x in xs) == labs: return ([(-INF, a), (b, INF)], [a, b])
    return None

def wit_line(pts, labs):
    ones = [p for p, l in zip(pts, labs) if l == 1]; zeros = [p for p, l in zip(pts, labs) if l == 0]
    if not zeros: return ("all1",)
    if not ones: return ("all0",)
    best = None
    for k in range(360):
        a = math.radians(k); n = (math.cos(a), math.sin(a))
        mx0 = max(n[0] * p[0] + n[1] * p[1] for p in zeros); mn1 = min(n[0] * p[0] + n[1] * p[1] for p in ones)
        if mn1 > mx0 and (best is None or mn1 - mx0 > best[0]): best = (mn1 - mx0, n, (mn1 + mx0) / 2)
    return None if best is None else ("line", best[1], best[2])

def wit_rect(pts, labs, pad=0.3):
    ones = [p for p, l in zip(pts, labs) if l == 1]
    if not ones: return (1.25, 1.25, 1.6, 1.6)
    r = (min(p[0] for p in ones) - pad, min(p[1] for p in ones) - pad, max(p[0] for p in ones) + pad, max(p[1] for p in ones) + pad)
    for p, l in zip(pts, labs):
        if l == 0 and r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]: return None
    return r

def wit_square(pts, labs):
    best = None
    for a in range(-30, 31):
        for b in range(-30, 31):
            c1, c2 = a / 20, b / 20
            ok = all(((c1 - 1e-9 <= p[0] <= c1 + 1 + 1e-9 and c2 - 1e-9 <= p[1] <= c2 + 1 + 1e-9) == bool(l)) for p, l in zip(pts, labs))
            if ok:
                score = math.hypot(c1 - 0.0, c2 - 0.0)
                if best is None or score < best[0]: best = (score, (c1, c2, c1 + 1, c2 + 1))
    return None if best is None else best[1]

def witness(mode, kind, pts, labs):
    if mode == "1d": return wit1d(kind, pts, labs)
    if kind == "line": return wit_line(pts, labs)
    if kind == "rect": return wit_rect(pts, labs)
    if kind == "square": return wit_square(pts, labs)

def labelings_ok(mode, kind, pts):
    labs_all = list(itertools.product((0, 1), repeat=len(pts)))
    ok = [l for l in labs_all if witness(mode, kind, pts, l) is not None]
    return ok, [l for l in labs_all if l not in ok]

# ======================================================================
# panels
# ======================================================================
def inner1d(xs, labs, wit):
    def f(w, h):
        s = max(0.7, min(h / 230, w / 300, 1.5))
        sub = Image.new("RGB", (w, h), PANEL); sd = ImageDraw.Draw(sub)
        px = lambda v: 30 + v * (w - 60)
        ym = h // 2 + 6
        if wit:
            for lo, hi in wit[0]:
                a = 0 if lo == -INF else px(lo); b = w if hi == INF else px(hi)
                sd.rectangle([a, ym - 34 * s, b, ym + 34 * s], fill=SHADE)
            for t in wit[1]:
                dashed(sd, (px(t), ym - 62 * s), (px(t), ym + 62 * s), ORANGE, 3, 9, 6)
            if not wit[0] and not wit[1]:
                center_text(sd, w / 2, h - 26, "interval placed away", int(22 * s), GREY)
        sd.line([(12, ym), (w - 12, ym)], fill=DIM, width=3)
        for x, l in zip(xs, labs): dot(sd, (px(x), ym), l, 17 * s, int(21 * s))
        if wit is None:
            sd.line([(w / 2 - 38 * s, h - 70 * s), (w / 2 + 38 * s, h - 20 * s)], fill=RED, width=7)
            sd.line([(w / 2 - 38 * s, h - 20 * s), (w / 2 + 38 * s, h - 70 * s)], fill=RED, width=7)
        return sub
    return f

def inner2d(pts, labs, wit, kind, win, extra=None):
    wx0, wy0, wx1, wy1 = win
    def f(w, h):
        m = 26
        mp = lambda p: (m + (p[0] - wx0) / (wx1 - wx0) * (w - 2 * m), h - m - (p[1] - wy0) / (wy1 - wy0) * (h - 2 * m))
        if wit is not None and kind == "line" and wit[0] == "line":
            Xs, Ys = np.meshgrid(np.arange(w), np.arange(h))
            wxs = wx0 + (Xs - m) / (w - 2 * m) * (wx1 - wx0); wys = wy0 + (h - m - Ys) / (h - 2 * m) * (wy1 - wy0)
            cond = wit[1][0] * wxs + wit[1][1] * wys > wit[2]
            arr = np.where(cond[..., None], np.array(SHADE, dtype=np.uint8), np.array(PANEL, dtype=np.uint8)).astype(np.uint8)
            sub = Image.fromarray(arr)
        elif wit is not None and kind == "line" and wit[0] == "all1":
            sub = Image.new("RGB", (w, h), SHADE)
        else:
            sub = Image.new("RGB", (w, h), PANEL)
        sd = ImageDraw.Draw(sub)
        if wit is not None and kind == "line" and wit[0] == "line":
            n, b = wit[1], wit[2]
            c = (n[0] * b, n[1] * b); t = (-n[1], n[0])
            a0 = mp((c[0] - 5 * t[0], c[1] - 5 * t[1])); a1 = mp((c[0] + 5 * t[0], c[1] + 5 * t[1]))
            sd.line([a0, a1], fill=ORANGE, width=4)
        if wit is not None and kind in ("rect", "square"):
            p0 = mp((wit[0], wit[3])); p1 = mp((wit[2], wit[1]))
            sd.rectangle([p0[0], p0[1], p1[0], p1[1]], fill=SHADE, outline=ORANGE, width=4)
        if extra: extra(sd, mp)
        for p, l in zip(pts, labs): dot(sd, mp(p), l, 15, 19)
        if wit is None:
            sd.line([(w - 80, h - 70), (w - 22, h - 22)], fill=RED, width=7); sd.line([(w - 80, h - 22), (w - 22, h - 70)], fill=RED, width=7)
        return sub
    return f

def grid_painter(mode, kind, pts, upto, caption=None, cols=4, ph=300, top=230, win=(-0.25, -0.25, 1.25, 1.25), legend=True, start=0):
    ok, bad = labelings_ok(mode, kind, pts)
    order = (ok + bad)[start:]
    upto = upto - start
    if len(order) <= cols and top == 230: top = 320
    rects = layout(len(order), cols, top=top, ph=ph)
    def p(d, im):
        if legend: labelled_dot_legend(d)
        for i, (lab, r) in enumerate(zip(order, rects)):
            if i >= upto: break
            wit = witness(mode, kind, pts, lab)
            inner = inner1d(pts, lab, wit) if mode == "1d" else inner2d(pts, lab, wit, kind, win)
            paste_panel(im, r, inner, wit is not None)
        if caption: caption_box(d, caption)
    return p

# ======================================================================
# diagrams for the story
# ======================================================================
def p_where(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 2
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 2 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Week 1", "Prophets, risk, ERM, PAC.\nFor a FINITE pool of prophets we need about log(pool size) examples.", CYAN),
                 ("Week 2", "Distance methods: kNN, retrieval, K-means.\nNon-parametric: the data is the model.", TEAL),
                 ("This video", "Parametric models.\nThe pool is now INFINITE. How do we still learn? The VC dimension.", ORANGE)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_param_vs_non(step):
    def p(d, im):
        box(d, (100, 220, 900, 760), "", fill=CARD, outline=TEAL, width=4)
        d.text((140, 245), "Non-parametric (week 2: kNN)", font=font(42, True), fill=TEAL)
        text_block(d, (140, 330), "To predict, look at the training data itself. The data IS the model.\n\nNothing to tune except K and the distance.", 40, INK, maxw=720)
        if step >= 1:
            box(d, (1020, 220, 1820, 760), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1060, 245), "Parametric (from now on)", font=font(42, True), fill=ORANGE)
            text_block(d, (1060, 330), "A model is a formula with knobs, called parameters.\n\nEach setting of the knobs is one hypothesis.\nLearning = choosing the knob values.", 40, INK, maxw=720)
        if step >= 2:
            formula(im, (960, 880), r"\theta\ \longmapsto\ h_\theta\ \ \ \ \ \mathcal{H}=\{h_\theta:\theta\ \mathrm{allowed}\}", 66, "mm", maxw=1500)
    return p

def tline(d, y, x0, x1, lo, hi, ticks, tick_fs=26):
    d.line([(x0, y), (x1, y)], fill=GREY, width=4)
    tx = lambda t: x0 + (t - lo) / (hi - lo) * (x1 - x0)
    for t in ticks:
        d.line([(tx(t), y - 8), (tx(t), y + 8)], fill=GREY, width=3)
        center_text(d, tx(t), y + 32, str(t), tick_fs, GREY)
    return tx

def p_stump(step):
    def p(d, im):
        x0, x1, y = 260, 1660, 740
        tx = tline(d, y, x0, x1, 35, 41, [35, 36, 37, 38, 39, 40, 41])
        center_text(d, 960, 840, "temperature x of a patient (degrees Celsius)", 30, GREY)
        for t, l in [(36, 0), (37, 0), (39, 1), (40, 1)]:
            dot(d, (tx(t), y), (l if step >= 2 else None), 20, 24)
        if step == 0:
            text_block(d, (100, 200), "A patient is described by ONE number x: the body temperature.\nWe want to predict a label: class 0 = healthy, class 1 = sick.", 40, INK, maxw=1700)
        if step >= 2:
            d.rectangle([x0, y - 70, tx(38), y - 32], fill=PALE_TE); d.rectangle([tx(38), y - 70, x1, y - 32], fill=PALE_RE)
            center_text(d, (x0 + tx(38)) / 2, y - 51, "class 0: healthy", 32, TEAL, True)
            center_text(d, (tx(38) + x1) / 2, y - 51, "class 1: sick", 32, PINK, True)
        if step >= 1:
            dashed(d, (tx(38), y - 120), (tx(38), y + 14), ORANGE, 5)
            center_text(d, tx(38), y - 145, "threshold  38", 34, ORANGE, True)
        if step == 1:
            text_block(d, (100, 200), "The rule needs a cut-off value: the threshold, called theta.", 40, INK, maxw=1700)
        if step >= 3:
            box(d, (700, 230, 1220, 330), "x < 38 ?", fill=PALE_PU, outline=PURPLE, size=44, color=PURPLE, bold=True)
            box(d, (360, 450, 760, 540), "Yes: healthy", fill=PALE_TE, outline=TEAL, size=36)
            box(d, (1160, 450, 1560, 540), "No: sick", fill=PALE_RE, outline=PINK, size=36)
            arrow(d, (760, 332), (560, 448), TEAL, 4, 14); arrow(d, (1160, 332), (1360, 448), PINK, 4, 14)
    return p

def p_family(k):
    def p(d, im):
        thetas = [36, 38, 40]
        for i, th in enumerate(thetas[:k]):
            y = 330 + i * 190
            tx = tline(d, y, 360, 1560, 35, 41, [], 20)
            d.rectangle([360, y - 28, tx(th), y - 2], fill=PALE_TE); d.rectangle([tx(th), y - 28, 1560, y - 2], fill=PALE_RE)
            dashed(d, (tx(th), y - 60), (tx(th), y + 12), ORANGE, 4)
            d.text((100, y - 36), f"h({th})", font=font(40, True), fill=ORANGE)
            d.text((1600, y - 30), f"theta = {th}", font=font(30), fill=GREY)
        if k >= 4:
            formula(im, (960, 920), r"\mathcal{H}=\{h_\theta:\theta\in\mathbb{R}\}\ \ \ \Rightarrow\ \ \ |\mathcal{H}|=\infty", 64, "mm", maxw=1700)
        else:
            text_block(d, (100, 170), "Every value of theta is a different hypothesis.", 38, INK, True)
    return p

PAT = [("H", 36.0), ("H", 36.5), ("H", 37.0), ("H", 37.5), ("S", 38.0), ("S", 38.5), ("S", 39.0), ("S", 39.5)]
ACC = [sum((x >= PAT[i][1]) == (l == "S") for l, x in PAT) for i in range(8)]   # 4,5,6,7,8,7,6,5

def p_learn(step):
    def p(d, im):
        xs = [260 + i * 200 for i in range(8)]
        yb = 700
        d.line([(180, yb), (1740, yb)], fill=DIM, width=3)
        for i, (l, x) in enumerate(PAT):
            dot(d, (xs[i], yb + 70), 1 if l == "S" else 0, 28, 30)
            center_text(d, xs[i], yb + 135, f"{l}  {x:g}", 28, GREY)
        text_block(d, (100, 160), "8 patients, sorted. Rule: x < t is healthy, x >= t is sick.", 36, INK, True)
        shown = [0, 1, 4, 8, 8, 8][step] if step <= 5 else 8
        for i in range(shown):
            hgt = ACC[i] / 8 * 300
            col = GREEN if (step >= 4 and ACC[i] == 8) else CYAN
            d.rectangle([xs[i] - 40, yb - 20 - hgt, xs[i] + 40, yb - 20], fill=(PALE_TE if col == CYAN else PALE_GR), outline=col, width=3)
            center_text(d, xs[i], yb - 20 - hgt - 26, f"{ACC[i]}/8", 32, col, True)
        if step >= 4:
            center_text(d, xs[4], yb - 20 - 300 - 80, "best", 36, GREEN, True)
        if step >= 1:
            d.text((100, 240), "accuracy when the threshold t sits at each patient:", font=font(30), fill=CYAN)
    return p

def p_margin(step):
    def p(d, im):
        x0, x1, y = 260, 1660, 600
        tx = tline(d, y, x0, x1, 37, 38.5, [37, 37.5, 38, 38.5])
        dot(d, (tx(37.5), y), 0, 26, 28); dot(d, (tx(38.0), y), 1, 26, 28)
        center_text(d, tx(37.5), y - 60, "healthy 37.5", 30, C0); center_text(d, tx(38.0), y - 60, "sick 38", 30, C1)
        if step >= 1:
            d.rectangle([tx(37.5), y + 70, tx(38.0), y + 110], fill=PALE_GR, outline=GREEN, width=3)
            center_text(d, (tx(37.5) + tx(38.0)) / 2, y + 90, "any t here gives 8/8", 28, GREEN, True)
        if step >= 2:
            dashed(d, (tx(37.75), y - 110), (tx(37.75), y + 20), ORANGE, 5)
            center_text(d, tx(37.75), y - 140, "t = 37.75", 36, ORANGE, True)
            arrow(d, (tx(37.75) - 4, y + 190), (tx(37.5), y + 190), ORANGE, 4, 14)
            arrow(d, (tx(37.75) + 4, y + 190), (tx(38.0), y + 190), ORANGE, 4, 14)
            center_text(d, tx(37.75), y + 235, "equal safety margin 0.25 on both sides", 30, ORANGE)
        text_block(d, (100, 160), "Which threshold? All of these are perfect on the training set.", 38, INK, True)
    return p

def p_gaps(step):
    def p(d, im):
        x0, x1, y = 200, 1720, 560
        tx = tline(d, y, x0, x1, 33, 41, list(range(33, 42)))
        for t, l in [(34, 0), (36, 0), (37, 1), (38, 1), (40, 1)]: dot(d, (tx(t), y), l, 22, 26)
        text_block(d, (100, 160), "Board example: patients 34, 36 (healthy) and 37, 38, 40 (sick).", 36, INK, True)
        if step >= 1:
            for t in [34, 36, 37, 38, 40]: d.line([(tx(t), y + 40), (tx(t), y + 60)], fill=DIM, width=2)
            for (a, b) in [(33, 34), (34, 36), (36, 37), (37, 38), (38, 40), (40, 41)]:
                col = GREEN if (a, b) == (36, 37) else DIM
                d.rectangle([tx(a) + 4, y + 70, tx(b) - 4, y + 96], fill=(CARD if col == DIM else PALE_GR), outline=col, width=2)
            center_text(d, 960, y + 150, "5 points cut the line into 6 pieces: inside one piece the number of mistakes cannot change", 32, GREY)
            center_text(d, (tx(36) + tx(37)) / 2, y + 215, "only this gap has 0 mistakes", 30, GREEN, True)
        if step >= 2:
            dashed(d, (tx(36.5), y - 100), (tx(36.5), y + 20), ORANGE, 5)
            center_text(d, tx(36.5), y - 130, "t = 36.5  (safe: 0.5 from each side)", 30, ORANGE, True)
            dashed(d, (tx(36.9), y - 70), (tx(36.9), y + 20), RED, 4)
            center_text(d, tx(36.9) + 150, y - 60, "t = 36.9 (only 0.1 from 37)", 28, RED)
    return p

def p_credit(step):
    def p(d, im):
        x0, x1, y = 200, 1720, 600
        tx = tline(d, y, x0, x1, 400, 1050, [400, 500, 600, 700, 800, 900, 1000], 24)
        for t, l in [(420, 0), (550, 0), (700, 1), (800, 1), (1000, 1)]: dot(d, (tx(t), y), l, 22, 26)
        text_block(d, (100, 160), "Loan approved (1) or not (0) by credit score. Rule: score >= t means approve.", 36, INK, True)
        if step >= 1:
            d.rectangle([x0, y - 120, tx(550), y - 60], fill=PALE_RE); d.rectangle([tx(700), y - 120, x1, y - 60], fill=PALE_TE)
            d.rectangle([tx(550), y - 120, tx(700), y - 60], fill=CARD, outline=GREY, width=2)
            center_text(d, (tx(550) + tx(700)) / 2, y - 90, "t can be here", 28, GREY, True)
            dashed(d, (tx(550), y - 140), (tx(550), y + 10), RED, 4); dashed(d, (tx(700), y - 140), (tx(700), y + 10), CYAN, 4)
            center_text(d, tx(550), y - 170, "t must be above 550", 28, RED, True); center_text(d, tx(700) + 40, y - 170, "at most 700", 28, CYAN, True)
        if step >= 2:
            dashed(d, (tx(625), y - 140), (tx(625), y + 10), ORANGE, 6)
            center_text(d, tx(625), y + 110, "max margin: t = (550 + 700) / 2 = 625", 36, ORANGE, True)
    return p

def p_nonreal(step):
    L = [0] * 10 + [1, 1, 0, 0, 1, 1, 0] + [1] * 13
    errs = [sum(L[i] == 1 for i in range(k)) + sum(L[i] == 0 for i in range(k, 30)) for k in range(31)]
    def p(d, im):
        x0 = 130; dx = 55
        text_block(d, (100, 160), "30 noisy points: no threshold is perfect.", 36, INK, True)
        for i, l in enumerate(L): dot(d, (x0 + i * dx, 300), l, 18, 20)
        if step >= 1:
            base, unit = 850, 22
            d.line([(x0 - 40, base), (x0 + 29 * dx + 40, base)], fill=DIM, width=3)
            for k in range(31):
                best = step >= 2 and errs[k] == 3
                bx = x0 + (k - 0.5) * dx
                d.rectangle([bx - 20, base - errs[k] * unit, bx + 20, base], fill=(GREEN if best else CYAN))
            center_text(d, 960, 400, "bar k = number of mistakes if the first k points are predicted 0 and the rest 1", 30, GREY)
            for k in (0, 10, 14, 30):
                center_text(d, x0 + (k - 0.5) * dx, base + 28, f"k={k}", 22, GREY)
        if step >= 2:
            center_text(d, 960, 945, "Minimum: 3 mistakes out of 30, at k = 10 and at k = 14 (the slide shows k = 14).", 34, GREEN, True)
    return p

def p_count_fail(step):
    def p(d, im):
        text_block(d, (100, 170), "Week 1 told us how many examples a FINITE pool needs:", 40, INK, True)
        formula(im, (960, 330), r"n\ \geq\ \frac{2\,\log(2|\mathcal{H}|/\delta)}{\epsilon^{2}}", 90, "mm", maxw=1500)
        if step >= 1:
            text_block(d, (100, 500), "But the stump has one hypothesis for every real number theta:  x < 1,  x < 1.11111,  x < 1.111111111 ...", 36, GREY, maxw=1700)
        if step >= 2:
            formula(im, (960, 740), r"|\mathcal{H}|=\infty\ \ \Rightarrow\ \ n\ \geq\ \frac{2\,\log(\infty)}{\epsilon^{2}}=\infty", 80, "mm", maxw=1600)
        if step >= 3:
            box(d, (200, 860, 1720, 980), "The bound says we need infinitely many examples to learn a simple threshold. Something is off.", fill=PALE_RE, outline=RED, size=36)
    return p

def p_interval_overfit(step):
    def p(d, im):
        x0, x1, y = 200, 1720, 500
        text_block(d, (100, 160), "Class: ANY number of intervals on the line (class 1 inside the intervals).", 36, INK, True)
        pts = [(300, 0), (520, 1), (760, 0), (1000, 1), (1240, 1)]
        d.line([(x0, y), (x1, y)], fill=DIM, width=3)
        if step >= 1:
            for a, b in [(480, 560), (960, 1280)]:
                d.rectangle([a, y - 40, b, y + 40], fill=SHADE, outline=ORANGE, width=3)
        for x, l in pts: dot(d, (x, y), l, 20, 24)
        if step >= 1:
            center_text(d, 960, y + 110, "One small interval per run of 1s: every training point is right. Training error = 0, always.", 32, GREEN, True)
        if step >= 2:
            y2 = 760
            d.line([(x0, y2), (x1, y2)], fill=DIM, width=3)
            for a, b in [(480, 560), (960, 1280)]: d.rectangle([a, y2 - 40, b, y2 + 40], fill=SHADE, outline=ORANGE, width=3)
            newp = [(250, 1), (400, 1), (520, 0), (640, 1), (700, 1), (820, 1), (1000, 0), (1100, 0), (1180, 0), (1400, 1), (1500, 1)]
            for x, l in newp: dot(d, (x, y2), l, 16, 20)
            center_text(d, 960, y2 + 100, "Fresh points from the real world: many labels are the opposite of what our intervals say.", 32, RED, True)
    return p

def p_table8(step):
    funcs = list(itertools.product("-+", repeat=3))
    def p(d, im):
        text_block(d, (100, 160), "X = {x1, x2, x3}.  H = all 2^3 = 8 functions.  Training: (x1, -) and (x2, +).", 34, INK, True)
        cx = [380, 600, 820]
        x0 = 150
        d.text((x0, 235), "function", font=font(30, True), fill=GREY)
        for i, n in enumerate(["x1", "x2", "x3"]): d.text((cx[i] - 10, 235), n, font=font(30, True), fill=PURPLE)
        if step >= 1:
            d.text((960, 235), "fits both examples?", font=font(30, True), fill=GREY)
        for r, f in enumerate(funcs):
            y = 290 + r * 74
            fit = f[0] == "-" and f[1] == "+"
            hl = step >= 1 and fit
            d.rounded_rectangle([x0 - 20, y - 6, 1250, y + 60], radius=10, fill=(PALE_GR if hl else CARD), outline=(GREEN if hl else EDGE), width=2)
            d.text((x0, y + 8), f"h{r + 1}", font=font(32, True), fill=ORANGE)
            for i, s in enumerate(f):
                d.text((cx[i], y + 6), s, font=font(40, True), fill=(C1 if s == "+" else C0))
            if step >= 1:
                d.text((960, y + 10), "yes" if fit else "no", font=font(32, True), fill=(GREEN if fit else DIM))
        if step >= 2:
            box(d, (1300, 290, 1840, 780), "", fill=PALE_RE, outline=RED, width=3)
            text_block(d, (1325, 310), "Two functions fit perfectly (h3, h4).\nThey disagree on x3.\nERM must pick one.\nThe truth may be the other.\nThe data told us NOTHING about x3.", 34, INK, maxw=480)
    return p

def p_nfl_stump(step):
    def p(d, im):
        text_block(d, (100, 160), "Now restrict H to thresholds: + to the right of theta.  Data: x1 is -, x2 is +.", 36, INK, True)
        x0, x1, y = 300, 1620, 520
        d.line([(x0, y), (x1, y)], fill=DIM, width=3)
        px = {"x1": 560, "x2": 900, "x3": 1300}
        dot(d, (px["x1"], y), 0, 24, 26); dot(d, (px["x2"], y), 1, 24, 26)
        for k, v in px.items(): center_text(d, v, y + 60, k, 32, GREY)
        if step >= 1:
            dot(d, (px["x3"], y), None, 24)
            center_text(d, px["x3"], y, "?", 28, BG, True)
        if step >= 2:
            th = 730
            dashed(d, (th, y - 100), (th, y + 30), ORANGE, 5)
            center_text(d, th, y - 130, "theta is somewhere here", 30, ORANGE, True)
            d.rectangle([th, y - 60, x1, y - 30], fill=SHADE)
            center_text(d, 1130, y - 45, "everything to the right is +", 26, C1)
        if step >= 3:
            dot(d, (px["x3"], y), 1, 24, 26)
            box(d, (300, 760, 1620, 900), "x3 is to the right of x2, so x3 must be +. The restriction turned two examples into a prediction.", fill=PALE_TE, outline=TEAL, size=36)
    return p

# ----- recipe, restriction -----
def p_restriction(step):
    def p(d, im):
        text_block(d, (100, 160), "Take C = {x1, x2} with x1 < x2 and the one-sided stump (x >= t means 1).", 36, INK, True)
        labs = list(itertools.product((0, 1), repeat=2))
        okl = [l for l in labs if wit1d("one", [0.3, 0.7], l)]
        for i, l in enumerate(labs):
            x = 100 + i * 440
            rect = (x, 260, x + 400, 480)
            if step >= 1:
                paste_panel(im, rect, inner1d([0.3, 0.7], l, wit1d("one", [0.3, 0.7], l)), l in okl)
        if step >= 2:
            formula(im, (960, 640), r"\mathcal{H}_C=\{(0,0),\ (0,1),\ (1,1)\}", 80, "mm")
            text_block(d, (100, 740), "H restricted to C: only the labelings some hypothesis can produce. At most 2^2 = 4 exist; here we get 3.", 36, INK, maxw=1700)
        if step >= 3:
            box(d, (200, 880, 1720, 990), "|H_C| = 3 is less than 4, so H does NOT shatter C.", fill=PALE_RE, outline=RED, size=40, bold=True)
    return p

def p_shatter_def(step):
    def p(d, im):
        items = [
            ("Restriction", r"\mathcal{H}_C=\{(h(x_1),\dots,h(x_d)) : h\in\mathcal{H}\}", "the list of labelings H can produce on C", CYAN),
            ("Shattering", r"\mathcal{H}\ \mathrm{shatters}\ C\ \Longleftrightarrow\ |\mathcal{H}_C|=2^{d}", "ALL 2 to the d labelings are produced", GREEN),
            ("VC dimension", r"\mathrm{VCdim}(\mathcal{H})=\max\{\,d:\ \mathrm{some\ set\ of\ }d\ \mathrm{points\ is\ shattered}\,\}", "infinity if sets of every size are shattered", ORANGE),
        ]
        for i, (t, f, s, c) in enumerate(items[:step]):
            y = 200 + i * 270
            box(d, (100, y, W - 100, y + 240), "", fill=CARD, outline=c, width=4)
            d.text((140, y + 14), t, font=font(40, True), fill=c)
            formula(im, (960, y + 112), f, 62, "mm", maxw=1600)
            d.text((140, y + 190), s, font=font(30), fill=GREY)
    return p

def p_recipe(step):
    def p(d, im):
        text_block(d, (100, 160), "Two things to prove, with different logic.", 38, INK, True)
        box(d, (100, 250, 930, 780), "", fill=PALE_TE, outline=TEAL, width=4)
        d.text((140, 270), "Part 1: lower bound  (>= d)", font=font(42, True), fill=TEAL)
        text_block(d, (140, 350), "EXISTS a set of d points that H shatters.\n\nYou CHOOSE the set, then show all 2^d labelings, one by one.", 38, INK, maxw=760)
        if step >= 1:
            formula(im, (515, 700), r"\exists\, C,\ |C|=d:\ \ |\mathcal{H}_C|=2^{d}", 56, "mm", maxw=760)
        if step >= 2:
            box(d, (990, 250, 1820, 780), "", fill=PALE_RE, outline=PINK, width=4)
            d.text((1030, 270), "Part 2: upper bound  (<= d)", font=font(42, True), fill=PINK)
            text_block(d, (1030, 350), "For EVERY set of d+1 points, H does NOT shatter it.\n\nYou may NOT choose the set: show, for any set, one labeling that fails.", 38, INK, maxw=760)
        if step >= 3:
            formula(im, (1405, 700), r"\forall\, C,\ |C|=d+1:\ \ |\mathcal{H}_C|<2^{d+1}", 56, "mm", maxw=760)
        if step >= 4:
            box(d, (100, 830, W - 100, 990), "Trap: one failing set of size d+1 proves nothing. And one shattered set of size d+1 would kill VCdim = d.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_subset(step):
    def p(d, im):
        text_block(d, (100, 160), "Why is it enough to check size d+1 only?  Bigger sets contain a (d+1)-subset.", 36, INK, True)
        d.ellipse([300, 280, 1000, 760], outline=PURPLE, width=4)
        center_text(d, 650, 250, "C  (a big set that would be shattered)", 28, PURPLE, True)
        pts = [(450, 450), (560, 400), (690, 470), (800, 420), (520, 580), (650, 620), (770, 580), (880, 540)]
        for i, p_ in enumerate(pts): d.ellipse([p_[0] - 14, p_[1] - 14, p_[0] + 14, p_[1] + 14], fill=(C1 if i < 5 else DIM))
        if step >= 1:
            d.ellipse([400, 360, 740, 640], outline=ORANGE, width=5)
            center_text(d, 570, 665, "C' : any d+1 of them", 28, ORANGE, True)
        if step >= 2:
            text_block(d, (1100, 300), "Give C' any labeling.\nExtend it to the rest of C any way you like.\nSince C is shattered, some h produces the extended labeling.\nRestricted to C', that same h produces the labeling you started with.\n\nSo C' is shattered too.", 34, INK, maxw=720)
        if step >= 3:
            box(d, (200, 860, 1720, 980), "So: no (d+1)-set shattered  implies  no bigger set shattered.", fill=PALE_TE, outline=TEAL, size=38, bold=True)
    return p

# ----- 1D variants table -----
def p_variants(step):
    rows = [("One-sided stump", "x >= t gives 1", "1", "(1,0) impossible", CYAN),
            ("Two-sided stump", "class 1 on the left OR the right of t", "2", "(1,0,1) impossible", TEAL),
            ("Interval, 1 inside", "class 1 inside [a, b]", "2", "(1,0,1) impossible", GREEN),
            ("Interval, either polarity", "class 1 inside OR outside [a, b]", "3", "(0,1,0,1) impossible", ORANGE),
            ("Union of k intervals", "class 1 inside any of k intervals", "2k", "", PINK),
            ("Any number of intervals", "no limit", "infinity", "", RED)]
    def p(d, im):
        x = [100, 560, 1230, 1400]
        for i, h in enumerate(["Class", "Rule", "VCdim", "Why not more"]): d.text((x[i], 170), h, font=font(34, True), fill=PURPLE)
        for i, (n, r, v, w, c) in enumerate(rows[:step]):
            y = 230 + i * 125
            d.rounded_rectangle([90, y - 8, W - 90, y + 100], radius=14, fill=CARD, outline=c, width=3)
            d.text((x[0] + 5, y + 22), n, font=font(32, True), fill=c)
            text_block(d, (x[1], y + 22), r, 30, INK, maxw=640)
            d.text((x[2] + 20, y + 14), v, font=font(52, True), fill=c)
            d.text((x[3], y + 30), w, font=font(32), fill=GREY)
    return p

def p_lines4(case):
    def p(d, im):
        text_block(d, (100, 160), "Lines: why no 4 points are shattered (three cases)", 38, INK, True)
        cx, cy = 560, 560
        if case == 0:
            P = {"A": (-1, -0.8), "B": (1, -0.6), "C": (1.1, 0.9), "D": (-0.9, 1)}
            labs = {"A": 1, "C": 1, "B": 0, "D": 0}
            mp = lambda p: (cx + p[0] * 230, cy - p[1] * 230)
            d.polygon([mp(P[k]) for k in "ABCD"], outline=DIM)
            dashed(d, mp(P["A"]), mp(P["C"]), C1, 4); dashed(d, mp(P["B"]), mp(P["D"]), C0, 4)
            (x1_, y1_), (x2_, y2_), (x3_, y3_), (x4_, y4_) = P["A"], P["C"], P["B"], P["D"]
            den = (x1_ - x2_) * (y3_ - y4_) - (y1_ - y2_) * (x3_ - x4_)
            px_ = ((x1_ * y2_ - y1_ * x2_) * (x3_ - x4_) - (x1_ - x2_) * (x3_ * y4_ - y3_ * x4_)) / den
            py_ = ((x1_ * y2_ - y1_ * x2_) * (y3_ - y4_) - (y1_ - y2_) * (x3_ * y4_ - y3_ * x4_)) / den
            ix = mp((px_, py_))
            d.ellipse([ix[0] - 9, ix[1] - 9, ix[0] + 9, ix[1] + 9], fill=ORANGE)
            for k, v in P.items(): dot(d, mp(v), labs[k], 24, 26)
            text_block(d, (1050, 260), "Case 1: the four points form a quadrilateral, so the two diagonals cross.\n\nLabel the ends of one diagonal 1 and the ends of the other 0.\n\nA half-plane is convex: if it holds both 1s it holds the crossing point. Its complement holds both 0s, so also holds the crossing point. Impossible.", 34, INK, maxw=780)
        elif case == 1:
            P = {"A": (-1, -0.7), "B": (1, -0.7), "C": (0, 1.1), "D": (0.05, 0.1)}
            labs = {"A": 1, "B": 1, "C": 1, "D": 0}
            mp = lambda p: (cx + p[0] * 230, cy - p[1] * 230)
            d.polygon([mp(P[k]) for k in "ABC"], outline=C1)
            for k, v in P.items(): dot(d, mp(v), labs[k], 24, 26)
            text_block(d, (1050, 260), "Case 2: one point lies inside the triangle of the other three.\n\nLabel the three outer points 1 and the inner point 0.\n\nA half-plane that holds the three corners holds the whole triangle, so it holds the inner point too. Impossible.", 34, INK, maxw=780)
        else:
            P = {"A": (-1.1, -0.4), "B": (0, 0), "C": (1.1, 0.4), "D": (0.3, 1.0)}
            labs = {"A": 1, "B": 0, "C": 1, "D": 0}
            mp = lambda p: (cx + p[0] * 230, cy - p[1] * 230)
            d.line([mp(P["A"]), mp(P["C"])], fill=DIM, width=3)
            for k, v in P.items(): dot(d, mp(v), labs[k], 24, 26)
            text_block(d, (1050, 260), "Case 3: three points lie on one line.\n\nLabel the middle one 0 and the two outer ones 1. A half-plane holding both outer points holds everything between them, including the middle point. Impossible.\n\n(The fourth point can be anywhere.)", 34, INK, maxw=780)
        box(d, (1050, 820, 1800, 960), "In every case some labeling fails. VCdim(lines in the plane) = 3.", fill=PALE_RE, outline=RED, size=34, bold=True)
    return p

def p_rect5(step):
    def p(d, im):
        text_block(d, (100, 160), "Rectangles: why no 5 points are shattered", 38, INK, True)
        cx, cy = 560, 580
        pts = [(-1.0, 0.1), (1.0, -0.1), (0.1, 1.0), (-0.1, -1.0), (0.1, 0.05)]
        mp = lambda p: (cx + p[0] * 250, cy - p[1] * 250)
        labs = [None] * 5 if step == 0 else ([1, 1, 1, 1, 0] if step >= 2 else [1, 1, 1, 1, None])
        if step >= 1:
            for t, (a, b) in zip(["leftmost", "rightmost", "topmost", "bottommost"], [(-1.0, 0.1), (1.0, -0.1), (0.1, 1.0), (-0.1, -1.0)]):
                pass
            x0, y0 = mp((-1.0, 1.0)); x1, y1 = mp((1.0, -1.0))
            d.rectangle([x0, y0, x1, y1], fill=SHADE, outline=ORANGE, width=4)
        for p_, l in zip(pts, labs): dot(d, mp(p_), l, 24, 26)
        if step >= 1:
            text_block(d, (1000, 240), "Take any 5 points. Pick the leftmost, the rightmost, the topmost and the bottommost. That is at most 4 points, so at least one point is left over.", 34, INK, maxw=800)
        if step >= 2:
            text_block(d, (1000, 480), "Label the picked points 1 and the left-over point 0.\n\nAny rectangle holding the picked points holds their bounding box, and the bounding box holds every point.\n\nSo the left-over point is forced to 1.", 34, INK, maxw=800)
            box(d, (1000, 860, 1800, 980), "Labeling impossible: VCdim(rectangles) = 4", fill=PALE_RE, outline=RED, size=36, bold=True)
    return p

def p_many_intervals(step):
    def p(d, im):
        text_block(d, (100, 160), "Any number of intervals: every labeling of every set can be produced.", 38, INK, True)
        y = 500
        d.line([(200, y), (1720, y)], fill=DIM, width=3)
        L = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1]
        for i, l in enumerate(L):
            x = 260 + i * 160
            if l == 1 and step >= 1:
                d.rectangle([x - 40, y - 45, x + 40, y + 45], fill=SHADE, outline=ORANGE, width=3)
        for i, l in enumerate(L): dot(d, (260 + i * 160, y), l, 22, 26)
        if step >= 1:
            text_block(d, (200, 640), "Put a tiny interval around each point labeled 1. Nothing else is inside. Works for ANY labeling of ANY number of points.", 36, INK, maxw=1500)
        if step >= 2:
            box(d, (200, 850, 1720, 970), "Sets of every size are shattered, so VCdim = infinity: NOT PAC learnable.", fill=PALE_RE, outline=RED, size=40, bold=True)
    return p

# ----- exam diagrams -----
def p_sq_case1(step):
    def p(d, im):
        text_block(d, (100, 230), "Upper bound, case 1: one point inside the hull of the other three.", 36, INK, True)
        cx, cy = 560, 640
        P = [(-1.0, -0.7), (1.0, -0.6), (0.1, 0.9), (0.05, -0.2)]
        mp = lambda p: (cx + p[0] * 230, cy - p[1] * 230)
        if step >= 1: d.polygon([mp(q) for q in P[:3]], fill=SHADE, outline=C1)
        for i, q in enumerate(P): dot(d, mp(q), (1 if i < 3 else 0), 24, 26)
        if step >= 2:
            text_block(d, (1000, 330), "Label the 3 outer points +1 and the inner point -1.\n\nA square is convex. A square that holds 3 points holds their whole triangle, so it holds the inner point too.\n\nThe labeling is impossible.", 34, INK, maxw=800)
    return p

def p_all_functions(step):
    def p(d, im):
        text_block(d, (100, 230), "H = ALL functions from R^d to {-1, +1}", 40, INK, True)
        y = 520
        d.line([(200, y), (1700, y)], fill=DIM, width=3)
        L = [1, 0, 0, 1, 1, 0, 1]
        for i, l in enumerate(L): dot(d, (300 + i * 200, y), l, 24, 28)
        if step >= 1:
            text_block(d, (200, 640), "Any set of m points, any labeling: some function in H has exactly those labels (it is a function, we can define it point by point).", 36, INK, maxw=1500)
        if step >= 2:
            formula(im, (960, 880), r"\mathrm{VCdim}(\mathcal{H})=\infty", 90, "mm")
    return p

def p_monotone(step):
    def p(d, im):
        text_block(d, (100, 230), "H1 is contained in H2.  VCdim(H1) = d.", 38, INK, True)
        d.ellipse([200, 330, 1000, 850], outline=PURPLE, width=5)
        d.ellipse([430, 450, 880, 780], outline=CYAN, width=5)
        center_text(d, 600, 380, "H2 (the bigger class)", 32, PURPLE, True)
        center_text(d, 655, 500, "H1", 36, CYAN, True)
        if step >= 1:
            text_block(d, (1060, 300), "1.  H1 shatters some set C with |C| = d.\n    (that is what VCdim(H1) = d means)", 36, INK, maxw=760)
        if step >= 2:
            text_block(d, (1060, 430), "2.  For every labeling y of C there is an h in H1 with h(C) = y.", 36, INK, maxw=760)
        if step >= 3:
            text_block(d, (1060, 560), "3.  H1 is inside H2, so that same h is in H2.", 36, INK, maxw=760)
        if step >= 4:
            text_block(d, (1060, 650), "4.  So H2 shatters C as well, and VCdim(H2) is at least d.   True!", 36, GREEN, maxw=760, bold=True)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome and recap ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture three, video six: decision stumps, No Free Lunch, shattering and the VC dimension. It is the most theoretical topic of the first half, and it appeared in both of the lecturer's exams. We go slowly, draw every argument, and finish with the exam questions solved step by step.",
      chapter="Welcome and recap", pause=1.0),
    S(bullets("Today's question", [
        "In week 1 we learned from a pool of football prophets. The pool was finite, so we could count it.",
        "Now the pool is infinite: one prophet for every possible threshold on a temperature.",
        "How can anyone learn from infinitely many hypotheses?",
        "  Answer in this video: stop counting hypotheses, start measuring their flexibility. That is the VC dimension."]),

      "Here is today's question. In week one, we chose among a finite pool of football prophets, and the pool size set how many matches we needed. But a temperature can be any real number, so the rule sick above some threshold has infinitely many versions. Can we still learn? Yes, but not by counting. The tool that replaces counting is the VC dimension."),
    S(bullets("What you need first: the week 1 vocabulary", [
        "Hypothesis h: a predictor, a function from input x to a label. In week 1: a prophet.",
        "Hypothesis class H: the pool we choose from.",
        "Binary labels (0 or 1) and the 0-1 loss: a mistake costs 1, a correct answer costs 0.",
        "True risk: the average loss on fresh data. Empirical risk: the average loss on our n training examples.",
        "ERM (empirical risk minimization): pick the hypothesis with the smallest training error."]),

      "A refresher from weeks one and two. A hypothesis h is a predictor from an input x to a label, and the class script H is the pool we choose from. With binary labels and the zero-one loss, a mistake costs one. True risk is the average loss on fresh data, empirical risk is the average loss on our training examples, and ERM picks the hypothesis with the smallest empirical risk. Nearest neighbors was non-parametric: the data was the model. From now on models are parametric, and the pool becomes infinite."),
]
SCENES += derivation_steps("Week 1 recap: how many examples? (finite pool)", [
    (r"n\ \geq\ \frac{2\,\log(2|\mathcal{H}|/\delta)}{\epsilon^{2}}", "enough examples so that, with probability at least 1 minus delta, ERM is within epsilon of the best in H",
     "PAC means probably approximately correct: with probability at least one minus delta, the hypothesis we return has true risk at most epsilon worse than the best one in the class. "
     "For a finite class, week one proved that n at least two times the log of two times the size of H over delta, all divided by epsilon squared, examples are enough."),
    (r"|\mathcal{H}|=10,\ \epsilon=0.1,\ \delta=0.05:\ \ n\geq\frac{2\log 400}{0.01}\approx 1199", "plug in numbers: 2 times 10 over 0.05 is 400; log 400 is about 5.99",
     "Ten prophets, epsilon zero point one, delta zero point zero five. Two times ten, divided by zero point zero five, is four hundred. The natural log of four hundred is about five point nine nine. Two times that, over zero point zero one, gives about one thousand one hundred and ninety-nine matches."),
    (r"|\mathcal{H}|=1000:\ \ n\geq\frac{2\log 40000}{0.01}\approx 2120", "100 times more prophets, only 1.77 times more data",
     "With a thousand prophets we need about two thousand one hundred and twenty. A hundred times more prophets cost less than twice the data, because only the logarithm of the pool size matters. "
     "So log of the size of H is a complexity price. Keep that idea: the VC dimension will replace it for infinite classes."),
], legend=[(r"n", "number of training examples"), (r"\epsilon", "allowed extra error (approximately)"), (r"\delta", "allowed failure chance (probably)"), (r"|\mathcal{H}|", "number of hypotheses in the pool")], size=64)
SCENES += [
    S(bullets("What you need first: realizable or not", [
        "Realizable: the true prophet f_real is inside H. Some hypothesis has true risk 0.",
        "Non-realizable (agnostic): the truth is outside H. We can only get close, to the best h* in H.",
        "Agnostic PAC: true risk of our output is at most (best risk in H) + epsilon.",
        "Realizable needs fewer examples (about 1/epsilon instead of 1/epsilon squared)."]),

      "A distinction from recitation four. Realizable: the true prophet is inside our class, so some hypothesis never errs. Non-realizable, or agnostic: the truth is outside, and we can only get close to the best hypothesis inside. Agnostic PAC asks for true risk at most the best risk in H plus epsilon. The realizable case needs fewer examples: about one over epsilon, instead of one over epsilon squared."),

    S(custom("What you need first: parametric models", p_param_vs_non(1)),
      "The new word of this video is parametric. Nearest neighbors was non-parametric: to predict, you look at the data, and the data is the model. "
      "From now on, a model is a formula with knobs, called parameters. Think of a radio dial: every position is a different station. The model is the radio, the parameters are the dial positions, and learning means finding the best position."),
    S(custom("What you need first: parametric models", p_param_vs_non(2)),
      "In math: a parameter value, called theta, defines one hypothesis h sub theta. The hypothesis class is the set of all of them, and learning means choosing theta, usually by ERM. We start with the simplest parametric model there is."),
]

# ---------------- Chapter 3: Parametric models: the decision stump ----------------
SCENES += [
    S(custom("The decision stump", p_stump(0)),
      "Imagine a doctor with one thermometer and one rule. Above some temperature, the patient is sick. Below it, healthy. That is a decision stump: a tree with a single question. "
      "Let's build it. A patient is described by one number x, the body temperature.",
      chapter="Parametric models"),
    S(custom("The decision stump", p_stump(1)),
      "The rule needs a cut-off, called the threshold, written theta. Say theta equals thirty-eight degrees.", ),
    S(custom("The decision stump", p_stump(2)),
      "The lecture's definition: if x is less than theta, predict class zero, healthy. Otherwise, predict class one, sick. "
      "So thirty-seven point five is healthy, and thirty-eight exactly is sick. Notice the equality goes to the right side. The recitation writes the same rule the other way around: x greater than or equal to theta means one. It is the same thing."),
    S(custom("The decision stump", p_stump(3)),
      "Drawn as a tree, it is one question: is x less than thirty-eight? Yes, healthy. No, sick. That is why it is called a stump: a decision tree with only the trunk. "
      "Next video, we will stack many of them to make full trees. The recitation also calls it a weak learner: a rule only slightly better than guessing, usually."),
    S(custom("Each theta is a hypothesis", p_family(3)),
      "Here is the key point. Every value of theta is a different hypothesis. With theta equal to thirty-six, a patient at thirty-seven is already sick. With theta thirty-eight, that same patient is healthy. With theta forty, even a patient at thirty-nine point five is healthy."),
    S(custom("Each theta is a hypothesis", p_family(4)),
      "The class H is all of these: one hypothesis for every real number theta. That is infinitely many hypotheses, so the size of H is infinite. "
      "Remember this fact: infinite class, but only one parameter. It will matter a lot."),
]
SCENES += [
    S(custom("Learning the stump: just try the thresholds", p_learn(0)),
      "How do we learn the best threshold? Forget theory for a moment and think like an engineer. Here are eight training patients, sorted by temperature: four healthy, from thirty-six to thirty-seven point five, and four sick, from thirty-eight to thirty-nine point five. "
      "The idea from the lecture: sort the values, and try the threshold at each value."),
    S(custom("Learning the stump: just try the thresholds", p_learn(3)),
      "Put the threshold at thirty-six, the first patient: everyone is predicted sick, and four of eight are right. Move it to thirty-six point five: five of eight. At thirty-seven, six; at thirty-seven point five, seven. At thirty-eight, all eight patients are correct. Then accuracy falls as we start calling sick patients healthy: seven, six, five."),
    S(custom("Learning the stump: just try the thresholds", p_learn(4)),
      "The ERM stump is therefore at thirty-eight, with perfect training accuracy. We tried only eight thresholds, plus one above the largest value, out of infinitely many. Why is that enough? Between two neighboring patients, moving the threshold changes no prediction, so the mistakes are constant. The n patients cut the line into n plus one pieces: n minus one gaps and two open ends. So only n plus one candidates matter."),
    S(custom("Which threshold in the gap?", p_margin(2)),
      "Back to the eight patients. Every theta above thirty-seven point five, up to thirty-eight, scores eight out of eight: all are ERM hypotheses. Which to output? The lecture's idea is the maximal margin: the middle of the gap, thirty-seven point seven five. Future patients are noisy, and a threshold hugging the healthy patient at thirty-seven point five would misclassify the next one just above him."),
    S(custom("Learning the stump: the board example", p_gaps(2)),
      "Another example, from the lecture board: patients at thirty-four and thirty-six are healthy, at thirty-seven, thirty-eight and forty sick. Five patients cut the line into six pieces, and only the gap between thirty-six and thirty-seven has zero mistakes: thirty-five point five would wrongly call the patient at thirty-six sick. The midpoint, thirty-six point five, leaves a margin of point five. Thirty-six point nine is also perfect, but only point one from thirty-seven, so noise breaks it."),
    S(custom("Recitation: credit scores", p_credit(2)),
      "The recitation uses a bank: approve a loan if the credit score is at least a threshold. Its first picture uses six fifty. Past applicants at four twenty and five fifty were rejected, at seven hundred, eight hundred and a thousand approved. So the threshold is above five fifty and at most seven hundred: infinitely many prophets, as the recitation says. The slide writes the endpoints the other way around. Max margin again: the midpoint, six twenty-five."),
    S(custom("Recitation: the non-realizable case", p_nonreal(2)),
      "What if no threshold is perfect? The recitation shows thirty noisy points, and we minimize the zero-one loss. For each cut k, the mistakes are the ones among the first k points plus the zeros among the rest; the bars show each count. The minimum is three mistakes out of thirty, ten percent, reached by two thresholds, so the ERM stump is not always unique. We can still learn here: by the theorem at the end of this video, we just need more examples."),
]
SCENES += pause_question(
    "Patients: 35 (healthy), 36 (healthy), 38 (sick), 40 (sick). Rule: x >= t means sick. Which max-margin threshold would you output?",
    ["t = 36", "t = 37", "t = 38", "t = 39"], 1,
    "Perfect thresholds satisfy 36 < t <= 38. The middle of that gap is 37.",
    "Pause and think. Four patients: thirty-five and thirty-six are healthy, thirty-eight and forty are sick. The rule is x at least t means sick. Which max-margin threshold do you output: thirty-six, thirty-seven, thirty-eight, or thirty-nine?",
    "The answer is B, thirty-seven. The perfect thresholds are above thirty-six and at most thirty-eight, and the middle of that gap is thirty-seven. Thirty-six is not allowed, since that patient would be called sick, and thirty-eight sits right on a patient.")

# ---------------- Chapter 4: Counting fails; No Free Lunch ----------------
SCENES += [
    S(custom("Counting hypotheses fails", p_count_fail(1)),
      "Learning a stump is easy in practice. Does the theory agree? Week one said the number of examples depends on the size of the class. For the stump there is one hypothesis for every real theta: between one and two there are already infinitely many numbers.",
      chapter="No Free Lunch"),
    S(custom("Counting hypotheses fails", p_count_fail(3)),
      "Plug the infinite size into the bound: the log of infinity is infinity, so we would need infinitely many examples. Absurd: we just learned a perfect stump from eight patients. The lecture calls this the elephant in the room: counting hypotheses is not good enough for continuous parametric models. Some infinite classes are easy and some impossible, so we need a finer measure of richness."),
    S(slide_image(L3, 27, "Not all hypothesis classes are equal: some are easier to learn than others.", "The elephant in the room"),
      "The lecture slide says it in one line: not all hypothesis classes are equal. A threshold has one knob. Next, a class that is truly too rich, to see what going wrong looks like."),
    S(custom("A class that is too rich (recitation)", p_interval_overfit(0)),
      "The recitation's example: the class of any number of intervals on a line, where class one is inside the intervals. Take five training points with labels zero, one, zero, one, one."),
    S(custom("A class that is too rich (recitation)", p_interval_overfit(2)),
      "Draw a small interval around each run of ones: every training point is correct. This works for any data set whatsoever, so the training error is always zero, whether or not the labels mean anything. Now draw fresh points from the real world: many are labeled opposite to what our intervals say. Zero training error told us nothing. This is overfitting in its purest form, and the idea behind No Free Lunch."),
    S(slide_image(L3, 28, "A very rich class can fit any labels: here a wiggly function of x.", "No Free Lunch: the idea"),
      "The lecture states the idea like this. Take a very rich class, any d minus one training examples, and one more target point, x sub d. Some hypotheses fit all the training examples and give every possible label to x sub d, so ERM did not help determine that label. A function that wiggles fast enough passes through any labels, as the sine wave on the slide shows. If this holds for every d, the class is not learnable. The next slide makes that precise."),
    S(custom("No Free Lunch on three points", p_table8(0)),
      "Let's see it with the lecture's worked example. There are only three possible inputs, x one, x two, x three. The class H is all functions on them. "
      "Each of the three points can be plus or minus, so there are two to the power of three, eight, functions. Here they are in a table."),
    S(custom("No Free Lunch on three points", p_table8(1)),
      "Our training set has two examples: x one is minus, and x two is plus. Which functions agree with both? Only those whose first entry is minus and whose second is plus. Exactly two rows, highlighted."),
    S(custom("No Free Lunch on three points", p_table8(2)),
      "These two functions differ only on x three: one says plus, one says minus. ERM sees zero training error for both and must pick one. The true labeling may be the other. We learned nothing about x three. That is No Free Lunch in miniature."),
    S(custom("No Free Lunch with a restricted class", p_nfl_stump(1)),
      "Now restrict the class to thresholds, with plus to the right of theta. Same data: x one is minus, x two is plus, and x one is to the left of x two. What about x three, to the right of x two?"),
    S(custom("No Free Lunch with a restricted class", p_nfl_stump(3)),
      "Since x two is plus, theta lies between x one and x two, and everything right of theta is plus. So x three is forced to be plus: by restricting the class, two examples became a prediction. "
      "That restriction is called an inductive bias, the assumption you build into the class, from week one. It is not a flaw: without some bias, learning is impossible."),
    S(bullets("No Free Lunch: the theorem", [
        "Setting: binary labels, 0-1 loss, n training examples drawn from D.",
        "Theorem: for EVERY learning algorithm and every n < |X| / 2, there is a distribution D and a perfect labeling f (true risk 0) such that, with probability at least 1/7 over the training set, the output has true risk at least 1/8.",
        "In words: no algorithm is good for every task.",
        "Corollary: H = all functions on an infinite X is not PAC learnable.",
        "So we must restrict H: that is the inductive bias."],
        ),
      "The formal theorem, for binary labels and the zero-one loss. For every learning algorithm, and every n smaller than half the size of X, there is a distribution D with a perfect labeling f, such that with probability at least one seventh over the training set, the output has true risk at least one eighth. Intuition: seeing fewer than half the points, the algorithm cannot know the rest. Corollary: all functions on an infinite space is not PAC learnable, so we must restrict the class."),
]
SCENES += pause_question(
    "Which statement best describes the No Free Lunch theorem?",
    ["Learning is free if the data set is large enough", "For every algorithm there is some task where it fails", "ERM always has a free lunch on finite classes", "Only linear models can be learned"], 1,
    "No algorithm works for all tasks: we need an inductive bias, i.e. a restricted H.",
    "Pause and think. Which statement best describes the No Free Lunch theorem? Learning is free with enough data; for every algorithm there is some task where it fails; ERM always succeeds on finite classes; or only linear models can be learned?",
    "The answer is B. For every learning algorithm there is some distribution on which it fails, so a learner that is allowed to output any function learns nothing about unseen points. Restricting the class, with an inductive bias, is the way out.")

# ---------------- Chapter 5: Shattering and VC dimension ----------------
X1 = [0.5]
X2 = [0.3, 0.7]
X3 = [0.2, 0.5, 0.8]
X4 = [0.15, 0.38, 0.62, 0.85]
TRI = [(0.15, 0.15), (0.85, 0.2), (0.5, 0.9)]
DIAMOND = [(-1.0, 0.0), (1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]
SQ3 = [(0.0, 0.5), (0.5, 0.0), (1.0, 0.5)]
WIN_P = (-0.45, -0.2, 1.45, 1.2)        # window for the 4-per-row plane panels
WIN_R = (-2.6, -1.85, 2.6, 1.85)          # window for rectangle panels
WIN_S = (-0.9, -0.5, 1.9, 1.5)        # window for unit squares

SCENES += [
    S(bullets("The VC dimension: an everyday picture", [
        "Imagine a box of stencils and a few dots on a wall.",
        "Someone colours each dot red or blue in some pattern, and you must pick ONE stencil that reproduces the pattern exactly.",
        "If you can do it for EVERY possible pattern, the stencils are flexible enough for these dots.",
        "The VC dimension = the biggest number of dots for which that works (for some placement of the dots)."]),
      "Now the main idea. Imagine a box of stencils and a few dots on a wall. Someone colors each dot red or blue, and you must pick one stencil that reproduces the pattern. If you can do it for every possible pattern, your box is flexible enough for those dots. The VC dimension is the largest number of dots for which this works, with the dots placed wherever you like. It measures flexibility, which counting hypotheses failed to measure.",
      chapter="Shattering and VC"),
    S(custom("Definitions: restriction, shattering, VC dimension", p_shatter_def(1)),
      "Now the precise definitions, from the lecture. Take a set C of d points, x one to x d. The restriction of H to C, written H sub C, is the set of labelings that H can produce on these points: for each hypothesis h, write down the vector of its labels on the d points."),
    S(custom("Definitions: restriction, shattering, VC dimension", p_shatter_def(2)),
      "Each labeling is a vector of zeros and ones, so there are at most two to the power of d labelings. We say H shatters C if H sub C has exactly two to the d elements: every labeling is produced by some hypothesis."),
    S(custom("Definitions: restriction, shattering, VC dimension", p_shatter_def(3)),
      "The VC dimension is the largest d for which some set of d points is shattered. If sets of every size are shattered, the VC dimension is infinity. This is the Vapnik-Chervonenkis dimension, from the names of the two researchers. "
      "One subtlety: the definition says there exists a set that is shattered. The set may be chosen cleverly."),
    S(custom("Restriction: a small example", p_restriction(3)),
      "Let's practice with the simplest class, the one-sided stump, on two points x one smaller than x two. Zero zero: put t right of both. Zero one: t between them. One one: t left of both. One zero is impossible: the left point must be one, so t is at or left of it, and then the right point is also one. "
      "So the restriction has only three labelings, fewer than four, and this class does not shatter this pair. H is infinite, but its restriction to two points has three elements. That is the whole trick: an infinite class can look small on a finite set of points."),
    S(custom("The two-part recipe", p_recipe(1)),
      "Now the most important method of the video: how to prove that the VC dimension equals d. It needs two parts. Part one, the lower bound: exhibit one set of d points that the class shatters. You choose the set, then show that all two to the d labelings are achievable. In logic: there exists a set C of size d such that H sub C has two to the d elements."),
    S(custom("The two-part recipe", p_recipe(3)),
      "Part two, the upper bound: show that no set of d plus one points is shattered. You do not choose the set: the opponent picks any d plus one points, and you must find one labeling that no hypothesis produces. In logic: for every set C of size d plus one, the restriction has fewer than two to the d plus one labelings. Part one says exists, part two says for every, and that is where students lose points."),
    S(custom("The two-part recipe", p_recipe(4)),
      "Important for the exam: both of the lecturer's exams ask for exactly this reasoning. Remember the traps. Showing one failing set of size d plus one proves nothing, because another set might work. "
      "And exhibiting one shattered set of size d plus one would show that the VC dimension is bigger than d. Always check both parts.",
      exam="Moed A Q1 and Moed B Q5: shatter + 'no set of d+1'"),
    S(custom("Why d+1 is enough", p_subset(3)),
      "One more detail. Part two only asks about sets of size d plus one. Why is that enough? Suppose a bigger set C were shattered, and pick any d plus one of its points, C prime. Give C prime any labeling and extend it to the rest of C any way you like. Since C is shattered, some hypothesis produces the extended labeling, and cut down to C prime it produces your original labeling. So C prime is shattered. Hence if no set of d plus one points is shattered, no larger set can be."),
]
SCENES += derivation_steps("A finite class has a small VC dimension", [
    (r"|\mathcal{H}_C|\ \leq\ |\mathcal{H}|", "each hypothesis contributes only one labeling of C, so there are at most |H| labelings",
     "A fact from the lecture: if H is finite, its VC dimension is at most log base two of the size of H. Why? Every hypothesis produces exactly one labeling of the points in C. So the number of labelings H sub C cannot be larger than the number of hypotheses."),
    (r"2^{d}=|\mathcal{H}_C|\ \leq\ |\mathcal{H}|", "if C (with d points) is shattered, H_C has all 2 to the d labelings",
     "Now suppose C has d points and is shattered. Then H sub C has all two to the d labelings. So two to the d is at most the size of H."),
    (r"d\ \leq\ \log_2 |\mathcal{H}|", "take log base 2 of both sides",
     "Take log base two of both sides: d is at most log base two of the size of H. For example, a class with eight hypotheses can shatter at most three points, because four points need sixteen labelings. So finite classes always have a finite VC dimension. The VC dimension generalizes that quantity to infinite classes."),
], legend=[(r"C", "a set of d points"), (r"\mathcal{H}_C", "labelings H produces on C"), (r"|\mathcal{H}|", "number of hypotheses"), (r"d", "number of points shattered")], size=56)

# ---------------- Chapter 6: VC examples ----------------
def GS(title, mode, kind, pts, upto, caption=None, **kw):
    return custom(title, grid_painter(mode, kind, pts, upto, caption, **kw))

T1 = "Worked example 1: the one-sided stump"
T2 = "Worked example 2: the two-sided stump"
T3 = "Worked example 3: one interval"
T4 = "Worked example 4: interval, either polarity"
T5 = "Worked example 5: lines in the plane"
T6 = "Worked example 6: axis-aligned rectangles"

SCENES += [
    S(bullets("Worked examples: the plan", [
        "Each example answers two questions: a set that IS shattered, and why no bigger set is.",
        "Diagram code: cyan filled = label 1, pink ring = label 0.",
        "Green frame = some hypothesis in the class makes this labeling. Red frame = none does.",
        "Examples: one-sided stump, two-sided stump, intervals, lines, rectangles."]),
      "Now the recipe in action. Each example shows a set that is shattered, then a reason why no larger set can be. A cyan filled dot means label one, and a pink ring means label zero. A green frame means some hypothesis produces that labeling, and a red frame means none does. The red frames are the proofs of the upper bounds.",
      chapter="VC examples"),
    # ---- one-sided stump
    S(GS(T1, "1d", "one", X1, 2, "One point: theta right of it gives 0, theta left of it gives 1. Both labelings work.", cols=2, ph=330),
      "Example one, the one-sided stump: x at least theta means one. Start with a single point. If theta is to the right of the point, the point is labeled zero. If theta is to the left, it is labeled one. Both labelings are achievable, so one point is shattered, and the VC dimension is at least one.",
      ),
    S(GS(T1, "1d", "one", X2, 3, "Two points x_a < x_b: (0,0), (0,1), (1,1) are fine.", cols=4, ph=330),
      "Now two points, with x a to the left of x b. Zero zero: theta right of both. Zero one: theta between them. One one: theta left of both. All three work."),
    S(GS(T1, "1d", "one", X2, 4, "(1,0) is impossible: if the left point is 1, then theta <= x_a, so the right point is also 1.", cols=4, ph=330),
      "But one, zero is impossible. If the left point is one, then theta is at most x a, so the right point is also at least theta, and is also one. This works for any two points, so no pair is shattered and the VC dimension of the one-sided stump is exactly one. Infinitely many hypotheses, but VC dimension one."),
    # ---- two-sided stump
    S(GS(T2, "1d", "two", X2, 4, "Two-sided: we also choose which side is class 1. All 4 labelings work: two points are shattered.", cols=4, ph=330),
      "Example two, the two-sided stump: we also choose which side of theta is class one. Zero zero and one one work as before, and zero one is theta between them with one on the right. The new one is one zero: theta between them, with class one on the left. All four labelings work, so two points are shattered and the VC dimension is at least two."),
    S(GS(T2, "1d", "two", X3, 6, "Three points: 6 of the 8 labelings work.", cols=4, ph=300),
      "Now three points. Six labelings work, shown in green: along the sorted points, they change label at most once."),
    S(GS(T2, "1d", "two", X3, 8, "(1,0,1) and (0,1,0) change label twice: one threshold flips the label only once.", cols=4, ph=300),
      "The two red ones are one zero one, and zero one zero. Every two-sided stump gives label c before theta, and label one minus c from theta on, so along the sorted points the label changes at most once. "
      "One zero one changes twice: impossible. No three points are shattered, so the VC dimension of the two-sided stump is exactly two, the recitation's stump."),
    # ---- one interval
    S(GS(T3, "1d", "int", X2, 4, "One interval [a, b], class 1 inside. Two points: all 4 labelings work.", cols=4, ph=330),
      "Example three: a single interval, with class one inside and class zero outside. Two points: zero zero, put the interval away from them. Zero one and one zero: cover one point. One one: cover both. All four work."),
    S(GS(T3, "1d", "int", X3, 8, "Three points: (1,0,1) is impossible, the two 1s would need two separate intervals.", cols=4, ph=300),
      "Three points: only one, zero, one fails, because the two ones need two separate intervals. So the VC dimension of one interval is two. A single interval has two parameters, a and b, and VC dimension two. And a union of k intervals has VC dimension two k."),
    # ---- the polarity variant
    S(custom("Mix-up alert: two different interval classes", p_variants(4)),
      "Now an important mix-up. If we also allow reverse polarity, class zero inside the interval and class one outside, the VC dimension becomes three. The lecturer showed this on the board. So the exact class matters: class one inside only, two; either polarity, three. Let's see why."),
    S(GS(T4, "1d", "intpol", X3, 8, "Either polarity: all 8 labelings of 3 points work. (1,0,1) = interval around the middle point, class 0 inside.", cols=4, ph=300),
      "With either polarity, three points are shattered. The labeling one zero one, which was the problem, now works: put an interval around only the middle point, and say that inside is class zero. All eight labelings are green, so the VC dimension is at least three."),
    S(GS(T4, "1d", "intpol", X4, 8, "Four points: 14 of 16 labelings work. Impossible: (0,1,0,1) and (1,0,1,0).", cols=6, ph=190, top=250),
      "Four points: sixteen labelings. The first eight shown here are all green, and the full list has fourteen green and two red. The two failing ones are zero one zero one and one zero one zero."),
    S(GS(T4, "1d", "intpol", X4, 16, "Four points: 14 of 16 labelings work. Impossible: (0,1,0,1) and (1,0,1,0).", cols=6, ph=190, top=250),
      "Why does zero one zero one fail? With class one inside, the ones at positions two and four force the interval to contain position three, which is zero. With class zero inside, the zeros at positions one and three force the interval to contain position two, which is one. Both polarities fail. By symmetry one zero one zero fails too. So the VC dimension is exactly three."),
    # ---- lines
    S(GS(T5, "2d", "line", TRI, 4, "Three points not on a line.", cols=4, ph=300, win=WIN_P),
      "Example five, lines in the plane. The hypothesis is a line, with class one on one side of it and class zero on the other, so a half-plane with any direction. Take three points that are not on one line, a triangle. All eight labelings: here are the first four, and the lecture shows a few of them in its figure."),
    S(GS(T5, "2d", "line", TRI, 8, "All 8 labelings of a triangle are separable by a line: VCdim >= 3.", cols=4, ph=300, win=WIN_P),
      "The other four. Every labeling of the three points can be separated by a line, so three points are shattered and the VC dimension is at least three. The lecturer stressed that the three points must not be collinear: plus, minus, plus on one line cannot be separated. That is fine, since the definition only needs one shattered set to exist."),
    S(custom("Lines: why no 4 points are shattered", p_lines4(0)),
      "Now the upper bound: any four points fail, in three cases. Case one: the four points form a quadrilateral, so the diagonals cross. Label the ends of one diagonal one and the ends of the other zero. "
      "A half-plane is convex, so if it holds both ones it holds the crossing point, and its complement, holding both zeros, holds it too. Impossible."),
    S(custom("Lines: why no 4 points are shattered", p_lines4(1)),
      "Case two: one point inside the triangle formed by the other three. Label the outer three one, and the inner one zero. A half-plane holding the three corners holds the whole triangle, including the inner point. Impossible."),
    S(custom("Lines: why no 4 points are shattered", p_lines4(2)),
      "Case three: three points lie on one line. Label the middle one zero and the outer two one. A half-plane holding the outer points holds the middle one. Impossible. "
      "So the VC dimension of lines in the plane is exactly three; in d dimensions it is d plus one. The lecturer left more of the lines example to the homework, so try it yourself."),
    # ---- rectangles
    S(GS(T6, "2d", "rect", DIAMOND, 8, "Four points in a diamond: each is the unique extreme point in one direction. First 8 labelings.", cols=4, ph=300, win=WIN_R),
      "Example six, axis-aligned rectangles: class one inside the rectangle, borders included. Take four points in a diamond: left, right, top and bottom. For each labeling, take the bounding box of the points labeled one. Here are the first eight labelings."),
    S(GS(T6, "2d", "rect", DIAMOND, 16, "For each subset of 1s, use its bounding box: it never contains a 0-point. The other 8 labelings: all 16 work.", cols=4, ph=300, win=WIN_R, start=8),
      "And all sixteen. Why does the bounding box never catch a zero point? Each diamond point is the only extreme one in its direction: if the left point is not one, the box starts further right and excludes it, and the same for right, top and bottom. For all zeros, use a tiny rectangle far away. So four points are shattered, and the VC dimension is at least four."),
    S(custom("Rectangles: why no 5 points are shattered", p_rect5(0)),
      "Now the upper bound. Take any five points. Here, a diamond with one point in the middle, but the argument works for any five."),
    S(custom("Rectangles: why no 5 points are shattered", p_rect5(1)),
      "Pick the leftmost, the rightmost, the topmost and the bottommost. That is at most four distinct points, so at least one point is left over. Their bounding box is drawn here."),
    S(custom("Rectangles: why no 5 points are shattered", p_rect5(2)),
      "Label the picked points one and the left-over point zero. Any rectangle containing the picked points contains their bounding box, which contains all five points, so the left-over point is forced to one. That labeling is impossible, so the VC dimension of rectangles is exactly four, equal to the number of parameters. But parameters do not always equal VC dimension."),
    # ---- infinite
    S(custom("Any number of intervals: infinite VC dimension", p_many_intervals(0)),
      "Last example, from the recitation: intervals, with no limit on how many. Take any number of points on a line, with any labels you like."),
    S(custom("Any number of intervals: infinite VC dimension", p_many_intervals(1)),
      "Put a tiny interval around each point labeled one. Nothing else is inside. So every labeling of every set is achievable."),
    S(custom("Any number of intervals: infinite VC dimension", p_many_intervals(2)),
      "Sets of every size are shattered, so the VC dimension is infinity. By the theorem in a minute, this class is not PAC learnable. That matches what we saw earlier: it can fit anything, so it learns nothing."),
    S(custom("Summary of the examples", p_variants(6)),
      "Here is the table. One-sided stump: one. Two-sided stump: two. One interval, class one inside: two. One interval with either polarity: three. A union of k intervals: two k. Any number of intervals: infinity. With lines, three, and rectangles, four, that is the lecture's whole list. One-sided versus two-sided differ only by polarity, and that moved the VC dimension from one to two. Always check the exact class."),
]
SCENES += pause_question(
    "A class H of hypotheses h(x) = 1 if x is outside [a, b], else 0 (the interval has class 0 inside). What is its VC dimension?",
    ["1", "2", "3", "infinity"], 1,
    "Mirror image of the one-interval class: any 2 points can be shattered, but with 3 points the labeling (0,1,0) is impossible. VCdim = 2.",
    "Pause and think. Take the class where class zero is inside an interval a to b and class one outside, with the polarity fixed. What is its VC dimension?",
    "The answer is B, two. With the polarity fixed, the class is the mirror image of the one-interval class: zero one zero is impossible for three points, while all four labelings of two points work. Only when both polarities are allowed together do we get three. Be careful which class the question means.")

# ---------------- Chapter 7: The fundamental theorem ----------------
def p_ft(step):
    def p(d, im):
        text_block(d, (100, 215), "For binary labels and the 0-1 loss, these three statements are equivalent:", 36, INK, True)
        items = [("1", "H is PAC learnable", CYAN), ("2", "ERM is a successful PAC learner for H", TEAL), ("3", "VCdim(H) = d is finite", ORANGE)]
        for i, (n, t, c) in enumerate(items[:step]):
            y = 300 + i * 190
            box(d, (200, y, 1720, y + 130), "", fill=CARD, outline=c, width=4)
            d.ellipse([230, y + 30, 300, y + 100], fill=c); center_text(d, 265, y + 65, n, 40, BG, True)
            d.text((340, y + 40), t, font=font(48, True), fill=INK)
            if i < 2 and step > i + 1:
                center_text(d, 960, y + 160, "if and only if", 28, GREY, True)
    return p

SCENES += [
    S(bullets("The fundamental theorem: the idea", [
        "Week 1: examples needed ~ log |H|  (works for finite pools).",
        "Now: examples needed ~ d = VCdim(H)  (works for infinite classes too).",
        "VC dimension is the 'effective number of knobs' of the class, measured by how many dots it can label in every way."]),
      "Now the payoff. Why did we define the VC dimension? Because it replaces the log of the class size in the sample size formula. In week one, the number of examples grew with the log of the size of H. Now it grows with d, the effective number of knobs of the class, measured by how many dots it can label in every possible way.",
      chapter="Fundamental theorem"),
    S(custom("The fundamental theorem of PAC learning", p_ft(1)),
      "Here is the theorem, as stated on the slide. For binary labels and the zero-one loss, three statements are equivalent. First, H is PAC learnable."),
    S(custom("The fundamental theorem of PAC learning", p_ft(2)),
      "Second, ERM is a successful PAC learner for H. So the simple recipe, pick the hypothesis with smallest training error, is enough."),
    S(custom("The fundamental theorem of PAC learning", p_ft(3)),
      "Third, the VC dimension of H, call it d, is finite. "
      "Important for the exam: you should know this statement. The proof is in the Shalev-Shwartz book, and the lecturer said explicitly that it is not part of the course material. You are not asked to prove it.",
      exam="State it: PAC learnable iff VCdim finite. No proof needed"),
]
SCENES += derivation_steps("How many examples? The VC version", [
    (r"n\ \geq\ \frac{2\,\log(2|\mathcal{H}|/\delta)}{\epsilon^{2}}", "week 1: a finite class",
     "Here is how the sample size formula changes, starting from week one's formula for a finite class."),
    (r"n\ \geq\ \frac{2\,\left(\log|\mathcal{H}|+\log(2/\delta)\right)}{\epsilon^{2}}", "split the log of a product into a sum of two logs",
     "Split the logarithm of a product into a sum: the log of the size of H, the price of the class, plus the log of two over delta, the price of confidence."),
    (r"n\ \geq\ \frac{c\,\left(d+\log(1/\delta)\right)}{\epsilon^{2}}", "agnostic case: log|H| is replaced by d; c is an absolute constant",
     "The fundamental theorem says: for an infinite class, replace log of H by d, the VC dimension. The constants get absorbed into one constant c, the same for every class. So in the agnostic case, about c times d plus log one over delta, over epsilon squared, examples suffice, and that is also needed up to a constant."),
    (r"n\ \geq\ \frac{c\,\left(d\,\log(1/\epsilon)+\log(1/\delta)\right)}{\epsilon}", "realizable case: only 1/epsilon, plus a log(1/epsilon) factor on d",
     "In the realizable case, when some hypothesis has zero true risk, we need fewer: c times d times the log of one over epsilon, plus the log of one over delta, all divided by epsilon, to the first power, not squared."),
], legend=[(r"n", "number of training examples"), (r"d", "VC dimension of H"), (r"\epsilon", "allowed extra error"), (r"\delta", "allowed failure chance"), (r"c", "an absolute constant (same for all classes)")], size=54)
SCENES += derivation_steps("How many examples? Plugging in numbers", [
    (r"\mathrm{agnostic:}\ \frac{3+\ln 20}{0.01}\approx 600", "plug in d=3, epsilon=0.1, delta=0.05 and c=1 (illustration only): ln 20 is about 3",
     "Let's plug in numbers, pretending c equals one, just to feel the size. Lines in the plane: d equals three, epsilon zero point one, delta zero point zero five. The natural log of twenty is about three, so three plus three, over zero point zero one, gives about six hundred examples. A threshold, d equal one, needs about four hundred; rectangles, d equal four, about seven hundred."),
    (r"\mathrm{realizable:}\ \frac{3\ln 10+\ln 20}{0.1}\approx 99", "same d, epsilon, delta, c=1: 3 ln 10 is about 6.9, ln 20 about 3.0, total 9.9, divided by 0.1",
     "For the realizable case, three times the natural log of ten, about seven, plus the natural log of twenty, about three, gives about ten. Divided by zero point one, that is only about ninety-nine. The cost grows slowly with d, not with the infinite size of the class. The unknown constant c means: use these numbers for scaling, never as exact answers."),
], legend=[(r"n", "number of training examples"), (r"d", "VC dimension of H"), (r"\epsilon", "allowed extra error"), (r"\delta", "allowed failure chance"), (r"c", "an absolute constant (same for all classes)")], size=60)
SCENES += [
    S(bullets("What the theorem tells us", [
        "The sample size depends on d, NOT on the (possibly infinite) size of H.",
        "Larger d means more examples: a more flexible class needs more data.",
        "d infinite: not PAC learnable. This is exactly the No Free Lunch corollary for 'all functions'.",
        "d finite: ERM works, and the stump we learned from 8 patients is consistent with this.",
        "The non-realizable (agnostic) case is covered too: just more examples."]),
      "What does this tell us? One: the sample size depends on d, not on how many hypotheses there are. Two: larger d means a more flexible class that needs more data. Three: infinite d means not PAC learnable, the No Free Lunch corollary, which covers any number of intervals too. Four: finite d means plain ERM works, even in the noisy case. So thresholds, intervals, lines and rectangles are learnable. Decision trees will turn out to be such a strong class, unless we limit them."),
]
SCENES += pause_question(
    "A class has infinitely many hypotheses but VC dimension 4. Is it PAC learnable?",
    ["No, infinite classes are never learnable", "Yes, finite VC dimension is enough", "Only if the data is realizable", "Only with nearest neighbors"], 1,
    "The fundamental theorem: PAC learnable iff VCdim is finite. The size of H does not matter.",
    "Pause and think. A class has infinitely many hypotheses but VC dimension four, like axis-aligned rectangles. Is it PAC learnable? No, infinite classes never are; yes, finite VC dimension is enough; only if realizable; or only with nearest neighbors?",
    "The answer is B. The fundamental theorem says that learnability is exactly finite VC dimension. The number of hypotheses does not matter. It works in the agnostic case too, not only in the realizable case.")

# ---------------- Chapter 8: Exam workshop ----------------
def p_sq_case2(step):
    def p(d, im):
        text_block(d, (100, 215), "Upper bound, case 2: the 4 points form a convex quadrilateral.", 34, INK, True)
        mp = lambda q: (220 + q[0] * 400, 900 - q[1] * 400)
        P = {"L": (0.05, 0.45), "R": (0.95, 0.55), "T": (0.5, 0.95), "B": (0.55, 0.05)}
        labs = {"L": 1, "R": 1, "T": 1, "B": 1} if step == 1 else {"L": 1, "R": 1, "T": 0, "B": 0}
        if step == 1:
            x0, y0 = mp((0, 1)); x1, y1 = mp((1, 0))
            d.rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], fill=SHADE, outline=ORANGE, width=4)
        if step >= 3:
            for k in "TB":
                yy = mp(P[k])[1]
                dashed(d, (150, yy), (700, yy), RED, 3)
            ytop, ybot = mp(P["T"])[1], mp(P["B"])[1]
            arrow(d, (740, ybot - 4), (740, ytop + 4), RED, 4, 14, both=True)
            text_block(d, (780, (ytop + ybot) / 2 - 40), "distance T to B:\nat most 1 (from the\nall-plus labeling)", 30, RED, True, maxw=400)
        for k, v in P.items():
            dot(d, mp(v), labs[k], 24, 26)
            dx, dy = {"L": (-52, 0), "R": (52, 0), "T": (0, -44), "B": (0, 44)}[k]
            center_text(d, mp(v)[0] + dx, mp(v)[1] + dy, k, 28, GREY)
        if step == 1:
            text_block(d, (860, 300), "All-plus must be possible, so all four points fit in ONE unit square.\n\nThat means the vertical distance from the bottom point B to the top point T is at most 1.", 34, INK, maxw=900)
        if step == 2:
            text_block(d, (860, 300), "Now ask for L and R as +1 (inside), T and B as -1 (outside).", 34, INK, maxw=900)
        if step >= 3:
            text_block(d, (860, 300), "The square must hold L and R, so its x-range covers the x of T and B as well (they lie between L and R).\n\nThe ONLY way to keep T and B out is by height: B must be below the square and T above it.", 34, INK, maxw=900)
    return p

EXQ = "2026 Moed A, Q1 (7 pts)"
SCENES += [
    S(slide_image(EXA, 2, "2026 Moed A, Question 1 (7 points). 'Briefly explain why' still needs both directions.", "Exam workshop: unit squares", crop=(0.05, 0.24, 0.95, 0.42), zoom_box=(120, 240, W - 120, 1010)),
      "Time for the exam workshop. This is the lecturer's twenty twenty-six Moed A, question one, seven points. Important for the exam: it is exactly the recipe from this video. The input space is the plane, and the labels are minus one and plus one. Each hypothesis is a square from c one to c one plus one, times c two to c two plus one: plus one inside, minus one outside. What is the VC dimension of H? Briefly explain why.",
      chapter="Exam workshop", exam=EXQ),
    S(bullets("Exam workshop: plan before you write", [
        "H = all axis-parallel squares of side exactly 1 (position c1, c2 free; size fixed).",
        "Two parameters, but parameters do not decide VC dimension. Answer: 3 (not 2, and not 4 as for free rectangles).",
        "Part 1 (lower bound): choose 3 points and show all 2^3 = 8 labelings.",
        "Part 2 (upper bound): for ANY 4 points, find one labeling that fails. Two cases."],
        ),
      "First, read the class: axis-parallel squares of side exactly one. You can slide them, but not resize them. Two parameters might tempt you to answer two, and free rectangles might tempt you to answer four. The official answer is three. Plan: part one, choose three points and show all eight labelings. Part two, take any four points and find a labeling that fails, in two cases, using the convex hull.",
      exam=EXQ),
    S(GS("Exam workshop: three points ARE shattered", "2d", "square", SQ3, 4, "Points (0, 0.5), (0.5, 0), (1, 0.5). Squares of side 1, drawn for 4 of the 8 labelings.", cols=4, ph=300, win=WIN_S),
      "Part one. The official answer takes the points zero comma point five, point five comma zero, and one comma point five. Here are four of the eight labelings, each with a unit square. "
      "For example, the two extreme points plus and the bottom one minus: c one equal to zero, c two equal to point one. That square holds the first two points and misses the one at height zero.",
      exam=EXQ),
    S(GS("Exam workshop: three points ARE shattered", "2d", "square", SQ3, 8, "All 8 labelings have a unit square: VCdim >= 3.", cols=4, ph=300, win=WIN_S),
      "The remaining four. All eight labelings have a square, in green; for all minus, the square is simply placed away from the points. So three points are shattered and the VC dimension is at least three. In an exam you write one example in detail and say similarly for the rest, as the official answer does, but make sure it is true!",
      exam=EXQ),
    S(custom("Exam workshop: no 4 points, case 1", p_sq_case1(0)),
      "Part two: no four points can be shattered. Take any four points and look at their convex hull, the smallest convex shape containing them. There are two cases. Case one: one point lies inside the triangle of the other three, or on its border.",
      exam=EXQ),
    S(custom("Exam workshop: no 4 points, case 1", p_sq_case1(2)),
      "Label the three outer points plus one, and the inner point minus one. A square is convex. A square that holds the three outer points holds their whole triangle, so it holds the inner point as well. That labeling is impossible.", exam=EXQ),
    S(custom("Exam workshop: no 4 points, case 2", p_sq_case2(1)),
      "Case two: the four points form a convex quadrilateral. Call the extreme points left, right, top and bottom. To be shattered, the all plus one labeling must be possible. So all four points fit in one unit square, and the vertical distance from the bottom to the top is at most one.", exam=EXQ),
    S(custom("Exam workshop: no 4 points, case 2", p_sq_case2(2)),
      "Now ask for a different labeling: left and right plus one, top and bottom minus one.", exam=EXQ),
    S(custom("Exam workshop: no 4 points, case 2", p_sq_case2(3)),
      "The square has to hold left and right. So its horizontal range covers the x position of top and bottom, which lie between them. The only way to leave top and bottom out is vertically: the bottom point has to be below the square, and the top point above it. Let's write that down.", exam=EXQ),
]
SCENES += derivation_steps("Exam workshop: the contradiction", [
    (r"c_2\ >\ y_{\mathrm{bot}}", "the square must avoid the bottom point: it starts above it",
     "Call the square's bottom edge c two. To exclude the bottom point, the square has to start above it: c two is greater than the y coordinate of the bottom point."),
    (r"c_2+1\ <\ y_{\mathrm{top}}", "the square must avoid the top point: it ends below it",
     "To exclude the top point, the square has to end below it: c two plus one is less than the y coordinate of the top point."),
    (r"y_{\mathrm{bot}}+1\ <\ c_2+1\ <\ y_{\mathrm{top}}", "add 1 to the first inequality, then chain with the second",
     "Add one to the first inequality, and chain it with the second: y bottom plus one is less than c two plus one, which is less than y top."),
    (r"y_{\mathrm{top}}-y_{\mathrm{bot}}\ >\ 1", "but all-plus forced the opposite: y_top - y_bot is at most 1. Contradiction!",
     "So the top is more than one above the bottom. But the all-plus labeling forced the gap to be at most one. Contradiction. This labeling is impossible. "
     "Geometrically, you cannot slide a square of height one between two points that are less than one apart without touching them."),
], legend=[(r"c_2", "bottom edge of the square"), (r"y_{\mathrm{top}}", "y coordinate of the top point"), (r"y_{\mathrm{bot}}", "y coordinate of the bottom point")], size=60, exam=EXQ)
SCENES += [
    S(bullets("Exam workshop: how to write the answer", [
        "Answer: VCdim(H) = 3.",
        "Lower bound: points (0, 0.5), (0.5, 0), (1, 0.5). Give one labeling in detail (c1 = 0, c2 = 0.1), say 'similarly for the rest'.",
        "Upper bound: any 4 points. Case 1 (a point in the hull of the others): convexity. Case 2 (convex quadrilateral): the inequality chain.",
        "Why not 4 as for free rectangles? Fixing the side length kills the 4th point.",
        "Without both directions, '3' alone earns little."],
        ),
      "How to write the answer: state the result, three. Lower bound: the three points, one labeling in detail, and a note for the rest. Upper bound: any four points, case one by convexity, case two by the inequality chain. Free rectangles reach four because the diamond needs a thin flat rectangle, which a square of fixed side cannot be. Both directions are needed: briefly means short, not incomplete.",
      exam=EXQ),
    # ---- Moed B
    S(slide_image(EXB, 7, "2026 Moed B, Question 5 (10 points).", "Exam workshop: Moed B, Question 5", crop=(0.1, 0.225, 0.9, 0.39), zoom_box=(120, 240, W - 120, 1010)),
      "Important for the exam: The lecturer's other exam also asks about the VC dimension, Moed B question five, ten points. Part one, three points: for the class H of all functions from d-dimensional real space to minus one and plus one, what is the VC dimension? Part two, seven points: prove or disprove. If H one is contained in H two, and the VC dimension of H one is d, then necessarily the VC dimension of H two is at least d.",
      exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.1: all functions", p_all_functions(2)),
      "Part one. H contains every function. Take any finite set of m points: any labeling of them is realized by some function in H, because a function may assign any label to any point independently. So every finite set is shattered, and the VC dimension is infinity. The dimension d of the input space is irrelevant. "
      "By the fundamental theorem this class is not PAC learnable, which is exactly the No Free Lunch corollary: this three point question is the theorem and the corollary in disguise.", exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.2: prove or disprove", p_monotone(0)),
      "Part two. Prove or disprove. First the setup: H one is inside H two, and the VC dimension of H one is d. Is the claim that H two has VC dimension at least d true or false? Think of the bigger pool: more hypotheses should never hurt flexibility. The statement is true, so do not hunt for a counterexample.",
      exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.2: prove or disprove", p_monotone(1)),
      "Step one: since the VC dimension of H one is d, there is a set C of d points that H one shatters.", exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.2: prove or disprove", p_monotone(2)),
      "Step two: that means every label vector y on C is produced by some hypothesis h in H one.", exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.2: prove or disprove", p_monotone(3)),
      "Step three: H one is contained in H two, so each such h is also in H two.", exam="2026 Moed B, Q5 (10 pts)"),
    S(custom("Moed B Q5.2: prove or disprove", p_monotone(4)),
      "Step four: so H two produces every label vector on C. It shatters C, a set of d points, so the VC dimension of H two is at least d. The claim is true. Marks come for these four steps: pick the shattered set, every labeling is realized in H one, use the inclusion, conclude. If H one has infinite VC dimension, so does H two. Only at least d is claimed: the one-sided stump has one, and sits inside the two-sided stump, which has two.",
      exam="2026 Moed B, Q5 (10 pts)"),
]

# ---------------- Chapter 9: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "VC dimension is NOT the number of parameters: unit squares 2 and 3, free rectangles 4 and 4, one-sided stump 1 and 1.",
        "An infinite class can have a finite VC dimension (stump, lines, rectangles).",
        "Lower bound: ONE shattered set, you choose it. Upper bound: EVERY set of size d+1 fails. Never mix these.",
        "Read the class: one-sided stump 1, two-sided 2, interval (1 inside) 2, either polarity 3.",
        "Recitation: x >= theta is 1; lecture: x < theta is 0. Same class. Credit slide: 550 < theta <= 700.",
        "Finite VCdim means learnable, not low error. The constant c is unknown: use it for scaling."],
        ),
      "Common mix-ups. One: the VC dimension is not the number of parameters. Unit squares have two parameters and VC dimension three; rectangles have four and four. Two: an infinite class can have a finite VC dimension. Three: the lower bound needs one shattered set that you choose; the upper bound needs every set of size d plus one to fail. Four: read the exact class, since the stump, interval and polarity variants differ. The recitation's stump, x at least theta means one, is the lecture's stump, and its credit slide has the endpoints swapped. Five: a finite VC dimension means learnable, not low error, and the constant c is unknown.",
      chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Parametric model: each parameter value is one hypothesis. Decision stump: one threshold, learn by trying thresholds between points, max margin.",
        "Counting hypotheses fails for infinite classes. No Free Lunch: with H = all functions, data tells nothing about unseen points. We need an inductive bias.",
        "Shatter: all 2^d labelings. VCdim = largest shattered set. Prove: exists a shattered d-set AND no (d+1)-set shattered. Finite H: VCdim <= log2|H|.",
        "Examples: one-sided stump 1, two-sided stump 2, intervals 2, lines 3, rectangles 4, unit squares 3, any number of intervals infinity.",
        "Fundamental theorem: PAC learnable iff VCdim finite; sample size ~ d instead of log|H|. Proof not required."],
        ),
      "Let's summarize. A parametric model gives one hypothesis per parameter value; the decision stump is the simplest. Counting hypotheses fails for infinite classes, and No Free Lunch shows that all functions learn nothing, so we need an inductive bias. The VC dimension is the largest set a class can label in every way. To prove it equals d, show one shattered set of size d, and that no set of size d plus one is shattered. A finite class has VC dimension at most log base two of its size. By the fundamental theorem, a class is learnable if and only if its VC dimension is finite."),
    S(bullets("Answer from memory before video 7", [
        "1. Why does counting hypotheses fail for the stump, and what does it mean that a class shatters d points?",
        "2. State the two-part recipe for VCdim(H) = d (which part says 'exists', which 'for every'). Why is the one-sided stump 1 and the two-sided stump 2?",
        "3. State the fundamental theorem in one sentence, and say how No Free Lunch relates to 'all functions'.",
        "Then try the questions under this video on the course website, and the lecturer's 2026 Moed A Q1 and Moed B Q5 on your own."]),
      "Before video seven, answer from memory. One: why does counting hypotheses fail for the stump, and what does it mean to shatter d points? Two: state the two-part recipe for a VC dimension, and say why the one-sided stump has VC dimension one and the two-sided stump two. Three: state the fundamental theorem in one sentence and connect it to No Free Lunch. Next: decision trees, built from stumps."),
]

QUESTIONS = [{'q': 'Patients: 36.5 and 37 are healthy, 38.5 and 39 are sick. Rule: x >= t means sick. Which perfect threshold has the maximal margin?',
  'options': ['t = 37', 't = 37.75', 't = 38', 't = 38.5'],
  'answer': 1,
  'explain': 'Perfect thresholds satisfy 37 < t <= 38.5. The middle of the gap between 37 and 38.5 is 37.75.'},
 {'q': 'You have 6 training points on a line. How many different thresholds (one per gap, including both ends) must a decision stump try, '
       'up to the labelings it produces?',
  'options': ['5', '6', '7', 'infinitely many'],
  'answer': 2,
  'explain': 'Sorting n points gives n+1 gaps (before the first, between neighbours, after the last), so n+1 = 7 candidate thresholds. '
             'Each gives a different labeling of the training set.'},
 {'q': 'A finite class H has 32 hypotheses. What is the largest possible VC dimension?',
  'options': ['3', '4', '5', '32'],
  'answer': 2,
  'explain': 'Shattering d points needs 2^d hypotheses, so d <= log2|H| = log2 32 = 5.'},
 {'q': 'What does No Free Lunch tell us about learning with H = all functions on an infinite domain?',
  'options': ['It is learnable with enough data',
              'It is learnable only with a threshold',
              'It is not PAC learnable: we need an inductive bias',
              'It always overfits less'],
  'answer': 2,
  'explain': 'For every algorithm there is a distribution with a perfect labeling on which it fails (true risk at least 1/8 with '
             'probability at least 1/7). Restricting H is the inductive bias.',
  'exam': True},
 {'q': 'To prove VCdim(H) = d you must show:',
  'options': ['Some set of size d+1 is not shattered',
              'Every set of size d is shattered',
              'Some set of size d is shattered, and no set of size d+1 is shattered',
              'H has d parameters'],
  'answer': 2,
  'explain': 'Lower bound: there EXISTS a shattered set of size d. Upper bound: NO set of size d+1 is shattered, i.e. every such set '
             'fails. (Exam style: 2026 Moed A Q1 and Moed B Q5.)',
  'exam': True},
 {'q': 'Explain in your own words what it means for a class H to shatter a set C of 3 points, and how many labelings you must check.',
  'open': True,
  'explain': 'H shatters C if for EVERY way of labeling the 3 points with 0 or 1 there is a hypothesis in H that produces exactly that '
             'labeling. There are 2^3 = 8 labelings to check. If even one labeling cannot be produced, C is not shattered.'},
 {'q': 'Explain No Free Lunch in your own words, using the 3-point example, and say what an inductive bias does.',
  'open': True,
  'explain': 'With H = all 8 functions on x1, x2, x3 and training examples (x1,-), (x2,+), exactly two functions fit and they differ on '
             'x3, so ERM cannot tell the label of x3. In general, for every algorithm there is a task where it fails. An inductive bias '
             'restricts H: with thresholds, x3 must be +, so two examples become a prediction.'},
 {'q': 'What is the VC dimension of the one-sided stump h(x) = 1 if x >= theta, else 0?',
  'options': ['0', '1', '2', 'infinity'],
  'answer': 1,
  'explain': 'One point is shattered (theta left or right of it). For two points x_a < x_b the labeling (1,0) is impossible. The class is '
             'infinite but its VC dimension is 1.'},
 {'q': 'What is the VC dimension of lines in the plane (class 1 on one side of a line)?',
  'options': ['2', '3', '4', 'infinity'],
  'answer': 1,
  'explain': 'Three non-collinear points are shattered (all 8 labelings). Any 4 points fail: crossing diagonals, a point inside a '
             'triangle, or 3 collinear points. In d dimensions it is d+1.'},
 {'q': "Which statement is equivalent to 'H is PAC learnable' (binary labels, 0-1 loss)?",
  'options': ['H is finite', 'VCdim(H) is finite', 'H contains all functions', 'H has few parameters'],
  'answer': 1,
  'explain': 'Fundamental theorem of PAC learning: PAC learnable <=> ERM is a PAC learner <=> VCdim(H) is finite. The proof is not part of '
             'the course.',
  'exam': True},
 {'q': 'X = R^2, H = axis-parallel squares of side exactly 1 (+1 inside, -1 outside). What is VCdim(H)?',
  'options': ['2', '3', '4', 'infinity'],
  'answer': 1,
  'explain': '(Like 2026 Moed A, Q1.) Three points such as (0,0.5), (0.5,0), (1,0.5) are shattered. For any 4 points: either one '
             'lies in the hull of the others (a square is convex), or they form a convex quadrilateral and the labeling (left, right = +1; '
             'top, bottom = -1) forces the height to exceed 1.',
  'exam': True},
 {'q': 'X = R^2, H = axis-aligned rectangles (class 1 inside). What is VCdim(H)?',
  'options': ['2', '3', '4', '5'],
  'answer': 2,
  'explain': 'Four points in a diamond are shattered. For any 5 points, take the leftmost, rightmost, top and bottom points: their '
             'bounding box contains the fifth point, so labeling those four 1 and the fifth 0 is impossible.'},
 {'q': 'H is the class of ALL functions from R^d to {-1, +1}. What is VCdim(H)?',
  'options': ['d', 'd + 1', '2^d', 'infinity'],
  'answer': 3,
  'explain': '(Like 2026 Moed B, Q5.1.) Every labeling of every finite set is realized by some function, so sets of every size are '
             'shattered. This class is not PAC learnable (No Free Lunch).',
  'exam': True},
 {'q': 'Prove or disprove: if H1 is a subset of H2 and VCdim(H1) = d, then VCdim(H2) >= d.',
  'open': True,
  'explain': '(Like 2026 Moed B, Q5.2.) True. H1 shatters some set C of d points, so every label vector on C is produced by some h '
             'in H1. Since H1 is a subset of H2, the same h is in H2. So H2 shatters C and VCdim(H2) >= d. (If VCdim(H1) is infinite, so '
             'is VCdim(H2).)',
  'exam': True}]

EXAM_FOCUS = ["The definition of shattering: H produces ALL 2^d labelings of the d points. Know the restriction H_C and what 'largest shattered set' "
 'means.',
 'No Free Lunch: all functions on an infinite domain are not PAC learnable, so we need an inductive bias. A finite class has VCdim at most '
 'log2|H|.',
 'VC dimension of the standard classes with their impossible labelings: one-sided stump 1, two-sided stump 2, intervals 2, lines 3 (= '
 'd+1), rectangles 4, unit squares 3, all functions infinity.',
 'Short proofs: shattering for lower bounds, convexity and extreme-point arguments for upper bounds, and monotonicity (H1 subset of H2 '
 'implies VCdim(H1) <= VCdim(H2)).',
 'State the fundamental theorem (PAC learnable iff VCdim finite) and the No Free Lunch idea. The proof of the theorem is not required.',
 'The two-part recipe for VCdim = d: EXISTS a shattered set of size d, and NO set of size d+1 is shattered (every set fails). The lecturer asked '
 'it in both Moed A (unit squares) and Moed B (all functions, monotonicity).']

EXAM_PRACTICE = ['2026 Moed A, Question 1: VC dimension of axis-parallel unit squares (exams/IML_2026_Moed_A.pdf); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed B, Question 5: VC dimension of all functions, and prove-or-disprove on H1 contained in H2 '
 '(exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed B, Question 3 (version-1 file '
 "exams/67577_2022_2_2_1.pdf, page 4): three true/false claims about VC dimension, including 'H1 inside H2 implies VC(H1) is at most "
 "VC(H2)' (the idea of 2026 Moed B Q5.2). Answers: false, true, false.",
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2018 Moed A, Question 10: VC dimension of h(x) = b '
 'if the squared norm of x is in [r1, r2], else -b, for x in R^100 (exams/67577_2018_2_1_1.pdf, page 4). Hint: only the squared norm '
 'matters, so it is the interval-with-either-polarity class of this video. Answer 3.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 1: VC dimension of arcs on '
 'the unit circle (exams/67577_2019_2_1_1.pdf, page 1). Answer 3: any 3 points work, and the labeling +,-,+,- on 4 points needs two arcs.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed B, Question 1: VC dimension of signs of '
 'degree-d polynomials on the real line (exams/67577_2019_2_2_1.pdf, page 1). Answer d+1.']

RECITATION_PRACTICE = ['Recitation 4, slide 26: find the ERM threshold in the non-realizable stump example and count the mistakes (answer: 3 of 30).',
 'Self-check: take 5 points of your own on a line, label them healthy or sick, and run the stump learning procedure by hand: list the '
 'candidate thresholds and the mistakes of each.',
 'Recitation 4, slides 18-19 and 25: shatter 1 and 2 points with the one-sided stump, and prove its VC dimension is 1 and the two-sided '
 "stump's is 2.",
 'Recitation 4, slide 22: interval with both polarities, shatter 3 points and show (0,1,0,1) fails (state the class clearly).',
 'Recitation 4, slide 23: VC dimension of axis-aligned rectangles, both directions.',
 'Lecture 3, slide 36 (homework): VC dimension of lines in the plane, all three failing cases for 4 points.']

CHEATSHEET = ['Parametric model: parameters theta, each value gives one hypothesis h_theta. Decision stump: h(x) = 0 if x < theta, else 1.',
 'Learn a stump: sort the points, try one threshold per gap (n+1 candidates), take ERM; among ties choose the middle of the gap (max '
 'margin).',
 'Counting fails: |H| = infinite makes n >= 2 log(2|H|/delta) / eps^2 infinite. Not all infinite classes are equally hard.',
 'No Free Lunch: for every algorithm and n < |X|/2 there is D with perfect f such that, w.p. >= 1/7, true risk >= 1/8. All functions on '
 'infinite X: not PAC learnable. Need an inductive bias.',
 'Restriction H_C = labelings H produces on C. H shatters C iff |H_C| = 2^d. VCdim(H) = largest d with a shattered set (infinity if sets '
 'of every size are shattered).',
 'Finite H: VCdim <= log2|H| (shattering d points needs 2^d hypotheses).',
 'Examples: one-sided stump 1 ((1,0) impossible), two-sided stump 2 ((1,0,1) impossible), interval class 1 inside 2, interval both '
 'polarities 3 ((0,1,0,1) fails), union of k intervals 2k, any number infinite.',
 'Lines in the plane 3 (= d+1 in d dims); axis-parallel rectangles 4 (leftmost, rightmost, top, bottom points); unit squares 3 (The lecturer 26 A '
 'Q1); all functions infinity (The lecturer 26 B Q5).',
 'Fundamental theorem (binary, 0-1 loss): PAC learnable <=> ERM is a PAC learner <=> VCdim finite. Agnostic n ~ c(d + log(1/delta))/eps^2; '
 'realizable n ~ c(d log(1/eps) + log(1/delta))/eps. Proof not required.',
 'Lower bound = EXISTS one shattered set (you choose it). Upper bound = EVERY (d+1)-set fails. Never mix the two quantifiers.',
 'Monotone: H1 subset of H2 implies VCdim(H1) <= VCdim(H2). VCdim is not the number of parameters (unit squares: 2 parameters, VCdim 3).']

FLASHCARDS = [{'front': 'What is a parametric model?',
  'back': 'A formula with parameters theta; each parameter value is one hypothesis h_theta. Learning = choosing theta (usually by ERM).',
  'exam': False},
 {'front': 'Decision stump (lecture definition)?',
  'back': 'h_theta(x) = 0 if x < theta, 1 otherwise. One threshold; the class has one hypothesis per real theta, so it is infinite.',
  'exam': False},
 {'front': 'How do you learn a stump and which threshold do you output?',
  'back': 'Sort the points, test one threshold per gap (n+1 candidates), take the ERM. Among equal ones take the middle of the gap (max '
          'margin).',
  'exam': False},
 {'front': 'Why does counting hypotheses fail for the stump?',
  'back': '|H| = infinity makes the week 1 bound 2 log(2|H|/delta)/eps^2 infinite, yet a threshold is easy to learn. We need a finer '
          'measure: the VC dimension.',
  'exam': False},
 {'front': 'State No Free Lunch.',
  'back': 'For every learning algorithm and n < |X|/2 there is a distribution D with a perfect labeling such that, w.p. at least 1/7, the '
          'output has true risk at least 1/8. All functions on infinite X is not PAC learnable. We need an inductive bias.',
  'exam': False},
 {'front': 'Define restriction, shattering, VC dimension.',
  'back': 'H_C = labelings H produces on C. H shatters C if |H_C| = 2^d. VCdim = the largest d for which some set of d points is '
          'shattered.',
  'exam': True},
 {'front': 'Why is it enough to check sets of size d+1?',
  'back': 'A shattered bigger set contains a shattered (d+1)-subset: extend any labeling of the subset arbitrarily, use the hypothesis for '
          'it, restrict.',
  'exam': False},
 {'front': 'VC dimension of a finite class?',
  'back': 'At most log2|H|, because shattering d points needs 2^d different hypotheses.',
  'exam': False},
 {'front': "What does 'shatter 3 points' mean concretely?",
  'back': 'All 2^3 = 8 labelings of those 3 points are produced by some hypothesis of H. One missing labeling means the set is not '
          'shattered.',
  'exam': True},
 {'front': 'VC dimension of the one-sided and two-sided stump?',
  'back': 'One-sided: 1 ((1,0) impossible). Two-sided: 2 ((1,0,1) impossible, labels change only once).',
  'exam': False},
 {'front': 'VC dimension of an interval (class 1 inside)? With either polarity?',
  'back': 'Inside only: 2 ((1,0,1) fails). Either polarity: 3 ((0,1,0,1) fails). Union of k intervals: 2k. Any number: infinity.',
  'exam': True},
 {'front': 'VC dimension of lines in the plane and of axis-parallel rectangles?',
  'back': 'Lines: 3 (d+1; 4 points fail: crossing diagonals, point in triangle, 3 collinear). Rectangles: 4 (for 5 points, the leftmost, '
          'rightmost, top, bottom bounding box contains the fifth).',
  'exam': False},
 {'front': '2026 Moed A Q1: VC dimension of unit squares [c1,c1+1]x[c2,c2+1]?',
  'back': '3. Shatter (0,0.5), (0.5,0), (1,0.5). Any 4 points: a point in the hull of the others (convexity), or a convex quadrilateral '
          'where left, right = +1 and top, bottom = -1 forces height > 1.',
  'exam': True},
 {'front': '2026 Moed B Q5: VC dimension of all functions; H1 subset of H2 implies?',
  'back': 'All functions: infinity. If VCdim(H1) = d then VCdim(H2) >= d (true): the d-set shattered by H1 is shattered by H2.',
  'exam': True},
 {'front': 'Fundamental theorem of PAC learning?',
  'back': 'Binary labels, 0-1 loss: H is PAC learnable iff ERM is a PAC learner iff VCdim(H) is finite. Agnostic n ~ '
          'c(d+log(1/delta))/eps^2, realizable n ~ c(d log(1/eps)+log(1/delta))/eps. Proof not required.',
  'exam': True},
 {'front': 'Lower bound versus upper bound in a VC proof: which quantifier?',
  'back': 'Lower bound (VCdim >= d): EXISTS one set of d points you choose and shatter. Upper bound (VCdim < d+1): FOR EVERY set of d+1 '
          'points some labeling is impossible.',
  'exam': True},
 {'front': 'Is the VC dimension the number of parameters?',
  'back': 'No. Unit squares: 2 parameters, VCdim 3. Free rectangles: 4 and 4. One-sided stump: 1 and 1. Prove it with the recipe.',
  'exam': False},
 {'front': 'H1 subset of H2: relation between their VC dimensions?',
  'back': "VCdim(H1) <= VCdim(H2): a set shattered by H1 is shattered by H2, because H2 contains all of H1's hypotheses.",
  'exam': True}]

