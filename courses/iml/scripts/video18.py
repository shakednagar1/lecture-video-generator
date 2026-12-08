from engine import *
import math
from math import comb, exp, log
from PIL import Image, ImageDraw

S = Scene

VIDEO = {'id': 'v18-calculations-practice',
 'number': 18,
 'lecture': '1-7',
 'lecture_title': 'Weeks 1-7: calculation practice',
 'title': 'Calculations practice: new exam-style problems',
 'subtitle': 'Fourteen problems: ERM and bias, PAC sample size, VC dimension of a new class, kNN, anomaly score, one K-means step, entropy of a '
             'split, ensemble vote error, gradient descent, ridge closed form, sigmoid and BCE, precision and recall, a small backprop graph, '
             'convolution shapes and parameters',
 'source': 'Weeks 1-7, recitations, past exams (new problems written for this course)',
 'recitation': 'Recitations 1-7 (calculation problems)'}

# ======================================================================
# helpers
# ======================================================================
C1, C0 = CYAN, PINK

# ======================================================================
# helpers
# ======================================================================
def open_card(num, title, lines, size=46):
    """A 'pause and try' card: the problem statement, nothing solved."""
    def f(ctx):
        im, d = base(ctx, f"Problem {num}: {title}")
        box(d, (100, 160, W - 100, 860), "", fill=PALE_PU, outline=PURPLE)
        y = 190
        for ln in lines:
            y = text_block(d, (150, y), ln, size, INK, maxw=W - 300) + 16
        box(d, (100, 890, W - 100, 990), "Pause the video and try it on paper first. A calculator is allowed.",
            fill=PALE_OR, outline=ORANGE, size=34)
        return im
    return f

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def dot(d, c, lab, r=18, fs=22):
    x, y = c
    if lab == 1:
        d.ellipse([x - r, y - r, x + r, y + r], fill=C1, outline=C1)
        center_text(d, x, y - 1, "+", fs, BG, True)
    elif lab == 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=C0, width=4)
        center_text(d, x, y - 1, "-", fs, C0, True)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)

def S2(x, y, rect, xr, yr):
    """map data coordinates to pixels inside rect"""
    x0, y0, x1, y1 = rect
    return (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))

def axes(d, rect, xr, yr, xt, yt):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=12, fill=PANEL2, outline=EDGE, width=2)
    for t in xt:
        p = S2(t, yr[0], rect, xr, yr)
        d.line([(p[0], y0), (p[0], y1)], fill=EDGE, width=1)
        center_text(d, p[0], y1 + 22, str(t), 24, GREY)
    for t in yt:
        p = S2(xr[0], t, rect, xr, yr)
        d.line([(x0, p[1]), (x1, p[1])], fill=EDGE, width=1)
        center_text(d, x0 - 22, p[1], str(t), 24, GREY)

# ======================================================================
# Problem 3: |x| <= t
# ======================================================================
def p_absclass(step):
    def paint(d, im):
        # number line from -4 to 4
        x0, x1, y = 200, 1100, 560
        def px(v): return x0 + (v + 4) / 8 * (x1 - x0)
        d.line([(x0, y), (x1, y)], fill=GREY, width=4)
        for v in range(-4, 5):
            d.line([(px(v), y - 10), (px(v), y + 10)], fill=GREY, width=3)
            center_text(d, px(v), y + 36, str(v), 26, GREY)
        t = 2.0
        d.rectangle([px(-t), y - 40, px(t), y + 40], fill=PALE_GR, outline=GREEN, width=3)
        center_text(d, px(0), y - 70, "class +1 inside [-t, t]  (here t = 2)", 28, GREEN)
        # points
        if step == 0:
            for v in [1.0]: dot(d, (px(v), y), 1, 22, 26)
        elif step == 1:
            dot(d, (px(1.0), y), 1, 22, 26)
            center_text(d, 1480, 400, "t >= 1 gives +1\nt < 1 gives -1", 36, CYAN)
            center_text(d, 1480, 520, "both labels possible:\none point shattered", 34, GREEN)
        elif step == 2:
            dot(d, (px(1.0), y), 1, 22, 26); dot(d, (px(3.0), y), 0, 22, 26)
            center_text(d, 1480, 420, "near = +1, far = -1\nt = 2 works", 34, GREEN)
        else:
            dot(d, (px(1.0), y), 0, 22, 26); dot(d, (px(3.0), y), 1, 22, 26)
            center_text(d, 1480, 420, "near = -1, far = +1\nNO t works", 36, RED)
            d.line([(px(1.0) - 40, y + 90), (px(3.0) + 40, y + 90)], fill=RED, width=4)
        if step == 3:
            caption_box(d, "If |x1| < |x2| and x2 is inside [-t, t], then x1 is inside too. The pattern (-1, +1) is impossible.")
        elif step == 2:
            caption_box(d, "Two points with different |x|: (near +1, far -1) is fine.")
    return custom("Problem 3: shattering with |x| <= t", paint)

# ======================================================================
# Problem 4: kNN scatter
# ======================================================================
KP = [("A", (1, 1), 1), ("B", (2, 4), 0), ("C", (4, 1), 1), ("D", (5, 6), 0), ("E", (3, 6), 0), ("F", (7, 1), 1)]

KQ = (3, 3)

def p_knn(step):
    def paint(d, im):
        rect = (200, 200, 1000, 880)
        xr, yr = (0, 8), (0, 7)
        axes(d, rect, xr, yr, range(0, 9), range(0, 8))
        order = sorted(KP, key=lambda t: (t[1][0] - KQ[0]) ** 2 + (t[1][1] - KQ[1]) ** 2)
        q = S2(*KQ, rect, xr, yr)
        k = {0: 0, 1: 1, 2: 1, 3: 3, 4: 5}[step] if step <= 4 else 5
        if step >= 3:
            rad = math.sqrt((order[k - 1][1][0] - KQ[0]) ** 2 + (order[k - 1][1][1] - KQ[1]) ** 2)
            rr = rad / (xr[1] - xr[0]) * (rect[2] - rect[0])
            d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], outline=ORANGE, width=4)
        elif step in (1, 2):
            rad = math.sqrt(2)
            rr = rad / 8 * 800
            d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], outline=ORANGE, width=4)
        for n, p, l in KP:
            c = S2(*p, rect, xr, yr)
            dot(d, c, l, 18, 24)
            d.text((c[0] + 22, c[1] - 34), n, font=font(28, True), fill=INK)
        d.polygon([(q[0], q[1] - 24), (q[0] + 24, q[1]), (q[0], q[1] + 24), (q[0] - 24, q[1])], fill=ORANGE)
        d.text((q[0] + 26, q[1] - 8), "query (3,3)", font=font(26, True), fill=ORANGE)
        # table on the right (squared L2 distances, in order)
        tx, ty = 1080, 190
        d.rounded_rectangle([tx, ty, W - 90, ty + 80 + 82 * 6], radius=16, fill=CARD, outline=EDGE, width=2)
        d.text((tx + 30, ty + 18), "point   squared distance   label", font=font(28, True), fill=PURPLE)
        for i, (n, p, l) in enumerate(order):
            sq = (p[0] - KQ[0]) ** 2 + (p[1] - KQ[1]) ** 2
            shown = step >= 1
            hl = (step >= 3 and i < k)
            col = ORANGE if hl else INK
            yy = ty + 80 + 82 * i
            if hl:
                d.rounded_rectangle([tx + 12, yy - 6, W - 102, yy + 64], radius=10, fill=PALE_OR, outline=ORANGE, width=2)
            d.text((tx + 30, yy + 10), f"{n}  {p}", font=font(34, True), fill=col)
            d.text((tx + 400, yy + 10), (str(sq) if shown else "?"), font=font(34, True), fill=col)
            d.text((tx + 690, yy + 10), "+" if l else "-", font=font(38, True), fill=(C1 if l else C0))
        if step == 5:
            caption_box(d, "k = 1: minus.  k = 3: plus.  k = 5: minus.  The prediction flips with k.", 940, 1000, 32)
    return custom("Problem 4: k nearest neighbours", paint)

# ======================================================================
# Problem 5: anomaly number line
# ======================================================================
AD = [2, 3, 5, 9, 10, 11]

def p_anom(step):
    def paint(d, im):
        x0, x1, y = 160, 1760, 520
        def px(v): return x0 + v / 22 * (x1 - x0)
        d.line([(x0, y), (x1, y)], fill=GREY, width=4)
        for v in range(0, 23, 2):
            d.line([(px(v), y - 8), (px(v), y + 8)], fill=GREY, width=3)
            center_text(d, px(v), y + 34, str(v), 26, GREY)
        for v in AD:
            d.ellipse([px(v) - 16, y - 16, px(v) + 16, y + 16], fill=GREY, outline=GREY)
        qs = [(6, TEAL), (14, ORANGE), (20, RED)]
        for i, (v, col) in enumerate(qs):
            if step > i:
                dist = sorted(AD, key=lambda a: abs(a - v))[:2]
                for a in dist:
                    d.line([(px(v), y - 60 - 40 * i), (px(a), y - 8)], fill=col, width=3)
                sc = sum(abs(a - v) for a in dist) / 2
                d.polygon([(px(v), y - 90 - 40 * i), (px(v) + 22, y - 60 - 40 * i), (px(v), y - 30 - 40 * i), (px(v) - 22, y - 60 - 40 * i)], fill=col)
                lab = f"query {v}: score {sc:g}"
                lw = d.textlength(lab, font=font(32, True))
                d.text((px(v) - 30 - lw, y - 105 - 40 * i), lab, font=font(32, True), fill=col)
        if step >= 4:
            d.line([(x0, 880), (x1, 880)], fill=DIM, width=2)
            center_text(d, 960, 840, "threshold 4: flag only scores above 4  ->  only query 20", 36, GREEN)
    return custom("Problem 5: kNN anomaly score (K = 2)", paint)

# ======================================================================
# Problem 6: K-means
# ======================================================================
KMP = [(1, 1), (2, 1), (4, 3), (5, 4), (1, 2), (6, 5)]

def p_kmeans(step):
    def paint(d, im):
        rect = (160, 200, 1000, 880)
        xr, yr = (0, 7), (0, 6)
        axes(d, rect, xr, yr, range(0, 8), range(0, 7))
        asg = [0, 0, 1, 1, 0, 1]
        cents0 = [(1, 1), (5, 4)]
        cents1 = [(4 / 3, 4 / 3), (5, 4)]
        cents = cents1 if step >= 3 else cents0
        for p, a in zip(KMP, asg):
            c = S2(*p, rect, xr, yr)
            if step >= 1:
                col = CYAN if a == 0 else PINK
                d.ellipse([c[0] - 18, c[1] - 18, c[0] + 18, c[1] + 18], fill=col, outline=col)
            else:
                d.ellipse([c[0] - 18, c[1] - 18, c[0] + 18, c[1] + 18], fill=GREY, outline=GREY)
        for k, ck in enumerate(cents):
            c = S2(*ck, rect, xr, yr)
            col = CYAN if k == 0 else PINK
            d.polygon([(c[0], c[1] - 30), (c[0] + 30, c[1]), (c[0], c[1] + 30), (c[0] - 30, c[1])], fill=BG, outline=col, width=5)
            d.text((c[0] + 34, c[1] - 14), f"c{k + 1}", font=font(30, True), fill=col)
        if step == 3:
            for k in range(2):
                a = S2(*cents0[k], rect, xr, yr); b = S2(*cents1[k], rect, xr, yr)
                if math.dist(a, b) > 4:
                    arrow(d, a, b, ORANGE, 4, 16)
        # table
        tx, ty = 1060, 190
        d.rounded_rectangle([tx, ty, W - 90, ty + 80 + 74 * 6], radius=16, fill=CARD, outline=EDGE, width=2)
        d.text((tx + 30, ty + 16), "point    dist^2 to c1    dist^2 to c2", font=font(28, True), fill=PURPLE)
        d1 = [(p[0] - 1) ** 2 + (p[1] - 1) ** 2 for p in KMP]
        d2 = [(p[0] - 5) ** 2 + (p[1] - 4) ** 2 for p in KMP]
        for i, p in enumerate(KMP):
            yy = ty + 76 + 74 * i
            d.text((tx + 30, yy + 10), str(p), font=font(32, True), fill=INK)
            if step >= 1:
                win1 = d1[i] <= d2[i]
                d.text((tx + 290, yy + 10), str(d1[i]), font=font(34, True), fill=(CYAN if win1 else DIM))
                d.text((tx + 570, yy + 10), str(d2[i]), font=font(34, True), fill=(PINK if not win1 else DIM))
        if step == 4:
            caption_box(d, "Objective: 6 before the update, 5.33 after. Next assignment is unchanged: converged.")
    return custom("Problem 6: one K-means iteration", paint)

# ======================================================================
# Problem 7: entropy of two splits
# ======================================================================
def p_split(step):
    def paint(d, im):
        def node(cx, cy, label, pos, neg, col=INK, w=300):
            box(d, (cx - w // 2, cy - 50, cx + w // 2, cy + 50), "", fill=CARD, outline=EDGE, width=3)
            center_text(d, cx, cy - 20, label, 28, GREY)
            center_text(d, cx, cy + 16, f"{pos} plus, {neg} minus", 32, col, True)
        node(960, 250, "root", 6, 4)
        for sx, name in ((500, "Split A"), (1420, "Split B")):
            d.text((sx - 70, 340), name, font=font(40, True), fill=PURPLE)
            arrow(d, (960, 300), (sx, 420), DIM, 4, 16)
        A = [(300, "left (5)", 4, 1), (700, "right (5)", 2, 3)]
        B = [(1220, "left (3)", 3, 0), (1620, "right (7)", 3, 4)]
        for lst in (A, B):
            for cx, lab, p, n in lst:
                node(cx, 480, lab, p, n, w=330)
        if step >= 1:
            vals = {"A": ["0.722", "0.971"], "B": ["0", "0.985"]}
            for (cx, *_), v in zip(A, vals["A"]): center_text(d, cx, 580, f"H = {v} bits", 32, CYAN, True)
            for (cx, *_), v in zip(B, vals["B"]): center_text(d, cx, 580, f"H = {v} bits", 32, CYAN, True)
        if step >= 2:
            center_text(d, 500, 680, "0.5 x 0.722 + 0.5 x 0.971 = 0.846", 34, ORANGE, True)
            center_text(d, 1420, 680, "0.3 x 0 + 0.7 x 0.985 = 0.690", 34, ORANGE, True)
        if step >= 3:
            center_text(d, 500, 760, "gain = 0.971 - 0.846 = 0.125", 34, GREEN, True)
            center_text(d, 1420, 760, "gain = 0.971 - 0.690 = 0.281", 34, GREEN, True)
            center_text(d, 500, 820, "accuracy 7/10", 32, GREY)
            center_text(d, 1420, 820, "accuracy 7/10", 32, GREY)
        if step >= 4:
            caption_box(d, "Same accuracy, different entropy: split B is better (lower weighted entropy, higher gain).")
    return custom("Problem 7: scoring two splits", paint)

def S2b(x, y, rect, xr, yr):
    x0, y0, x1, y1 = rect
    return (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))

def matrix(d, x, y, rows, size=40, color=INK, cell=90):
    """draw a matrix with brackets; returns (x1, y1)"""
    n, m = len(rows), len(rows[0])
    h = n * (size + 14)
    w = m * cell
    d.line([(x + 8, y), (x, y), (x, y + h), (x + 8, y + h)], fill=GREY, width=3)
    d.line([(x + w - 8, y), (x + w, y), (x + w, y + h), (x + w - 8, y + h)], fill=GREY, width=3)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            center_text(d, x + cell * (j + 0.5), y + (size + 14) * (i + 0.5), str(v), size, color)
    return x + w, y + h

# ======================================================================
# Problem 8: ensemble bars
# ======================================================================
def vote_err(p, e):
    return sum(comb(p, k) * e ** k * (1 - e) ** (p - k) for k in range(p // 2 + 1, p + 1))

def p_ens(step):
    def paint(d, im):
        x0, y0, x1, y1 = 200, 220, 1500, 840
        d.rounded_rectangle([x0 - 60, y0 - 30, x1 + 60, y1 + 70], radius=14, fill=PANEL2, outline=EDGE, width=2)
        ymax = 0.35
        def py(v): return y1 - v / ymax * (y1 - y0)
        for t in (0, 0.1, 0.2, 0.3):
            d.line([(x0, py(t)), (x1, py(t))], fill=EDGE, width=1)
            d.text((x0 - 55, py(t) - 14), f"{t:.1f}", font=font(24), fill=GREY)
        ps = [1, 3, 5, 7]
        for i, p in enumerate(ps):
            if step >= 1 or p == 1:
                v = vote_err(p, 0.3) if step >= 1 else 0.3
                cx = x0 + 150 + i * 300
                d.rounded_rectangle([cx - 70, py(v), cx + 70, y1], radius=8, fill=CYAN if p > 1 else GREY, outline=CYAN)
                center_text(d, cx, py(v) - 28, f"{v:.3f}", 30, INK, True)
                center_text(d, cx, y1 + 30, f"p = {p}", 28, GREY)
        if step >= 2:
            d.line([(x0, py(0.3)), (x1, py(0.3))], fill=RED, width=4)
            d.text((x0 + 700, py(0.3) - 44), "identical (fully correlated) voters: stay at 0.3", font=font(28, True), fill=RED)
    return custom("Problem 8: vote error, each voter wrong 30% of the time", paint)

# ======================================================================
# Problem 9: GD contour
# ======================================================================
def p_gd(step):
    def paint(d, im):
        rect = (160, 200, 1100, 880)
        xr, yr = (-1, 6), (-2.6, 1.6)
        d.rounded_rectangle(rect, radius=12, fill=PANEL2, outline=EDGE, width=2)
        for t in range(-1, 7):
            p = S2b(t, yr[0], rect, xr, yr); d.line([(p[0], rect[1]), (p[0], rect[3])], fill=EDGE, width=1)
            center_text(d, p[0], rect[3] + 22, str(t), 24, GREY)
        for t in (-2, -1, 0, 1):
            p = S2b(xr[0], t, rect, xr, yr); d.line([(rect[0], p[1]), (rect[2], p[1])], fill=EDGE, width=1)
            center_text(d, rect[0] - 20, p[1], str(t), 24, GREY)
        # contours of (w1-3)^2 + 2 (w2+1)^2 = c, clipped to the panel
        sub = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sub)
        cen = S2b(3, -1, rect, xr, yr)
        cx_, cy_ = cen[0] - rect[0], cen[1] - rect[1]
        sx = (rect[2] - rect[0]) / (xr[1] - xr[0]); sy = (rect[3] - rect[1]) / (yr[1] - yr[0])
        for c in (1, 3, 6.48, 11):
            a = math.sqrt(c); b = math.sqrt(c / 2)
            sd.ellipse([cx_ - a * sx, cy_ - b * sy, cx_ + a * sx, cy_ + b * sy], outline=(ORANGE if c in (6.48, 11) else DIM), width=3)
        im.paste(sub, (rect[0], rect[1]), sub)
        pts = [(0, 0), (0.6, -0.4), (1.08, -0.64)]
        n = min(step + 1, 3)
        for i in range(n - 1):
            arrow(d, S2b(*pts[i], rect, xr, yr), S2b(*pts[i + 1], rect, xr, yr), CYAN, 5, 16)
        for i in range(n):
            c = S2b(*pts[i], rect, xr, yr)
            d.ellipse([c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10], fill=CYAN)
            d.text((c[0] + 14, c[1] - 36), f"w{i} = ({pts[i][0]:g}, {pts[i][1]:g})", font=font(26, True), fill=INK)
        d.polygon([(cen[0], cen[1] - 16), (cen[0] + 16, cen[1]), (cen[0], cen[1] + 16), (cen[0] - 16, cen[1])], fill=GREEN)
        d.text((cen[0] + 20, cen[1] - 10), "minimum (3, -1)", font=font(26, True), fill=GREEN)
        # table
        tx, ty = 1160, 200
        d.rounded_rectangle([tx, ty, W - 90, ty + 360], radius=16, fill=CARD, outline=EDGE, width=2)
        d.text((tx + 26, ty + 16), "step    L(w)      gradient", font=font(28, True), fill=PURPLE)
        rows = [("0", "11", "(-6, 4)"), ("1", "6.48", "(-4.8, 2.4)"), ("2", "3.946", "(-3.84, 1.44)")]
        for i, r in enumerate(rows[:n]):
            yy = ty + 80 + 90 * i
            d.text((tx + 26, yy), r[0], font=font(34, True), fill=INK)
            d.text((tx + 150, yy), r[1], font=font(34, True), fill=ORANGE)
            d.text((tx + 330, yy), r[2], font=font(34, True), fill=CYAN)
    return custom("Problem 9: gradient descent on a bowl", paint)

# ======================================================================
# Problem 10: ridge matrices
# ======================================================================
def p_ridge(step):
    def paint(d, im):
        d.text((120, 180), "X", font=font(30, True), fill=PURPLE)
        matrix(d, 120, 230, [[1, 0], [0, 1], [1, 1]], 44, INK, 80)
        d.text((380, 180), "y", font=font(30, True), fill=PURPLE)
        matrix(d, 380, 230, [[1], [2], [4]], 44, INK, 80)
        d.text((560, 180), "Objective ||Xw - y||^2 + lambda ||w||^2", font=font(30, True), fill=PURPLE)
        if step >= 1:
            d.text((120, 450), "X^T X", font=font(30, True), fill=CYAN)
            matrix(d, 120, 500, [[2, 1], [1, 2]], 44, CYAN, 80)
            d.text((380, 450), "X^T y", font=font(30, True), fill=CYAN)
            matrix(d, 380, 500, [[5], [6]], 44, CYAN, 80)
            d.text((560, 300), "X^T X: rows (1,0,1) and (0,1,1) times the columns of X:\n1+0+1 = 2, 0+0+1 = 1, ... ; X^T y = (1+0+4, 0+2+4) = (5, 6)", font=font(28), fill=GREY)
        if step >= 2:
            d.text((120, 680), "lambda = 0", font=font(32, True), fill=ORANGE)
            d.text((120, 740), "inverse = (1/3) x", font=font(30), fill=GREY)
            matrix(d, 420, 700, [[2, -1], [-1, 2]], 40, ORANGE, 80)
            d.text((620, 740), "->  w = (1/3)(10 - 6,  -5 + 12) = (4/3, 7/3)", font=font(32, True), fill=ORANGE)
        if step >= 3:
            d.text((120, 830), "lambda = 1", font=font(32, True), fill=GREEN)
            matrix(d, 360, 810, [[3, 1], [1, 3]], 40, GREEN, 80)
            d.text((560, 835), "det = 8, inverse = (1/8)(3, -1; -1, 3)  ->  w = (9/8, 13/8)", font=font(32, True), fill=GREEN)
    return custom("Problem 10: ridge closed form on tiny data", paint)

def p_ridge_table(step):
    def paint(d, im):
        rows = [("lambda", "w", "||w||", "train error ||Xw-y||^2"),
                ("0", "(1.333, 2.333)", "2.687", "0.333"),
                ("1", "(1.125, 1.625)", "1.976", "1.719"),
                ("5", "(0.604, 0.771)", "0.979", "8.558"),
                ("infinity", "(0, 0)", "0", "||y||^2 = 21")]
        xs = [160, 420, 900, 1180]
        y = 240
        for i, r in enumerate(rows):
            if i > step + 1 and i != 0:
                break
            for x, v in zip(xs, r):
                d.text((x, y), v, font=font(36, True if i == 0 else False), fill=(PURPLE if i == 0 else INK))
            y += 100
            d.line([(140, y - 22), (W - 140, y - 22)], fill=EDGE, width=2)
        if step >= 3:
            caption_box(d, "More lambda: smaller weights, larger training error (high bias if too large).")
    return custom("Problem 10: the effect of lambda", paint)

# ======================================================================
# Problem 11: sigmoid
# ======================================================================
def p_sigmoid(step):
    def paint(d, im):
        rect = (160, 200, 1100, 840)
        xr, yr = (-6, 6), (0, 1)
        d.rounded_rectangle(rect, radius=12, fill=PANEL2, outline=EDGE, width=2)
        for t in range(-6, 7, 2):
            p = S2b(t, 0, rect, xr, yr); d.line([(p[0], rect[1]), (p[0], rect[3])], fill=EDGE, width=1)
            center_text(d, p[0], rect[3] + 22, str(t), 24, GREY)
        for t in (0, 0.5, 1):
            p = S2b(-6, t, rect, xr, yr); d.line([(rect[0], p[1]), (rect[2], p[1])], fill=EDGE, width=1)
            center_text(d, rect[0] - 28, p[1], f"{t:g}", 24, GREY)
        pts = [S2b(z / 10, 1 / (1 + exp(-z / 10)), rect, xr, yr) for z in range(-60, 61)]
        d.line(pts, fill=CYAN, width=5)
        if step >= 1:
            z = 0.6; p = 1 / (1 + exp(-z))
            c = S2b(z, p, rect, xr, yr)
            d.line([(c[0], rect[3]), c], fill=ORANGE, width=3); d.line([(rect[0], c[1]), c], fill=ORANGE, width=3)
            d.ellipse([c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 12], fill=ORANGE)
            d.text((c[0] + 20, c[1] + 10), "z = 0.6  ->  p = 0.646", font=font(30, True), fill=ORANGE)
        tx = 1200
        if step >= 2:
            d.rounded_rectangle([tx, 200, W - 90, 560], radius=16, fill=CARD, outline=EDGE, width=2)
            d.text((tx + 26, 216), "loss of one example", font=font(30, True), fill=PURPLE)
            d.text((tx + 26, 280), "label y = 1:   0.437", font=font(36, True), fill=GREEN)
            d.text((tx + 26, 350), "label y = 0:   1.037", font=font(36, True), fill=RED)
            d.text((tx + 26, 430), "wrong and confident costs\nmore: -ln(0.354)", font=font(28), fill=GREY)
    return custom("Problem 11: score to probability to loss", paint)

def p_softmax(step):
    def paint(d, im):
        logits = [2.0, 0.5, -1.0]
        e = [exp(v) for v in logits]; s = sum(e); pr = [v / s for v in e]
        cols = [CYAN, ORANGE, PINK]
        heads = ["logits z", "exp(z)", "probability"]
        data = [logits, e, pr]
        for r in range(3):
            if step < r:
                continue
            cx0 = 300 + r * 500
            d.text((cx0 - 100, 220), heads[r], font=font(34, True), fill=PURPLE)
            for i in range(3):
                v = data[r][i]
                top = 800
                scale = {0: 90, 1: 55, 2: 400}[r]
                base_y = 740
                if r == 0:
                    h = abs(v) * scale; y0 = base_y - 260
                    if v >= 0: d.rectangle([cx0 + i * 120 - 40, y0 - h, cx0 + i * 120 + 40, y0], fill=cols[i])
                    else: d.rectangle([cx0 + i * 120 - 40, y0, cx0 + i * 120 + 40, y0 + h], fill=cols[i])
                    d.text((cx0 + i * 120 - 40, y0 + 150), f"{v:g}", font=font(32, True), fill=INK)
                else:
                    h = v * scale
                    d.rectangle([cx0 + i * 120 - 40, base_y - h, cx0 + i * 120 + 40, base_y], fill=cols[i])
                    d.text((cx0 + i * 120 - 44, base_y + 10), f"{v:.3f}" if r == 2 else f"{v:.2f}", font=font(30, True), fill=INK)
                center_text(d, cx0 + i * 120, 810, f"class {i + 1}", 24, GREY)
        if step >= 2:
            caption_box(d, "sum of exp = 9.406. If the true class is 2: loss = -ln(0.175) = 1.741. The largest logit is the largest probability.")
    return custom("Problem 11(c): softmax of three logits", paint)

# ======================================================================
# Problem 12: confusion matrices
# ======================================================================
def conf(d, x, y, TP, FN, FP, TN, title, col):
    d.text((x, y - 54), title, font=font(34, True), fill=col)
    cw, ch = 220, 130
    d.text((x + cw + 20, y - 18), "predicted +", font=font(24), fill=GREY)
    d.text((x + 2 * cw + 60, y - 18), "predicted -", font=font(24), fill=GREY)
    d.text((x - 6, y + 40), "actual +", font=font(24), fill=GREY) if False else None
    cells = [("TP", TP, GREEN, 0, 0), ("FN", FN, RED, 1, 0), ("FP", FP, RED, 0, 1), ("TN", TN, GREEN, 1, 1)]
    for name, val, c, cx, cy in cells:
        x0 = x + cw * (cx + 1) + cx * 20 - cw + 0
        x0 = x + 180 + cx * (cw + 14); y0 = y + 20 + cy * (ch + 14)
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=14, fill=(PALE_GR if c == GREEN else PALE_RE), outline=c, width=3)
        center_text(d, x0 + cw / 2, y0 + 38, name, 28, c, True)
        center_text(d, x0 + cw / 2, y0 + 86, str(val), 42, INK, True)
    d.text((x, y + 70), "actual +", font=font(26), fill=GREY)
    d.text((x, y + 214), "actual -", font=font(26), fill=GREY)

def p_conf(step):
    def paint(d, im):
        conf(d, 100, 300, 40, 20, 10, 930, "Threshold 0.5", CYAN)
        if step >= 1:
            vals = [("precision = 40/50", "0.800", ORANGE), ("recall = 40/60", "0.667", GREEN), ("F1 = 2PR/(P+R)", "0.727", PINK), ("accuracy = 970/1000", "0.970", GREY)]
            for i, (a, b, c) in enumerate(vals):
                d.text((120 + (i % 2) * 400, 640 + (i // 2) * 70), f"{a} = {b}", font=font(28, True), fill=c)
        if step >= 2:
            conf(d, 1000, 300, 50, 10, 40, 900, "Threshold 0.1", ORANGE)
            vals = [("precision = 50/90", "0.556", ORANGE), ("recall = 50/60", "0.833", GREEN), ("F1", "0.667", PINK), ("accuracy", "0.950", GREY)]
            for i, (a, b, c) in enumerate(vals):
                d.text((1020 + (i % 2) * 400, 640 + (i // 2) * 70), f"{a} = {b}", font=font(28, True), fill=c)
        if step >= 3:
            caption_box(d, "Lower threshold: recall up, precision down, accuracy down. Always-healthy: accuracy 0.94, recall 0.")
    return custom("Problem 12: confusion matrix, 1000 patients, 60 sick", paint)

# ======================================================================
# Problem 13: backprop graph
# ======================================================================
def p_bp(step):
    def paint(d, im):
        # nodes: (name, x, y, forward value)
        N = {"m1": (330, 340, "w1*x1", "2"), "m2": (330, 640, "w2*x2", "-2"), "s": (640, 490, "+", "0"),
             "z": (940, 490, "+ b", "1"), "h": (1200, 490, "ReLU", "1"), "o": (1460, 490, "* v", "3"), "L": (1710, 490, "loss", "2")}
        def nd(k, back=None):
            x, y, lab, val = N[k]
            d.rounded_rectangle([x - 90, y - 60, x + 90, y + 60], radius=16, fill=CARD, outline=EDGE, width=3)
            center_text(d, x, y - 20, lab, 28, INK, True)
            if step >= 0: center_text(d, x, y + 22, val, 38, GREEN, True)
            if back is not None and step >= back[0]:
                center_text(d, x, y + 98, back[1], 32, RED, True)
        edges = [("m1", "s"), ("m2", "s"), ("s", "z"), ("z", "h"), ("h", "o"), ("o", "L")]
        for a, b in edges:
            arrow(d, (N[a][0] + 92, N[a][1]), (N[b][0] - 94, N[b][1]), DIM, 4, 14)
        nd("m1", (4, "6")); nd("m2", (4, "6")); nd("s", (3, "6")); nd("z", (2, "6")); nd("h", (1, "6")); nd("o", (1, "2")); nd("L", (1, "1"))
        # inputs
        d.text((90, 230), "x1 = 2", font=font(30, True), fill=INK); d.text((90, 270), "w1 = 1", font=font(30, True), fill=INK)
        d.text((90, 640), "x2 = -1", font=font(30, True), fill=INK); d.text((90, 680), "w2 = 2", font=font(30, True), fill=INK)
        d.text((880, 350), "b = 1", font=font(30, True), fill=INK); d.text((1400, 350), "v = 3, y = 1", font=font(30, True), fill=INK)
        if step >= 1:
            d.text((1400, 640), "dL/dv = 2 x h = 2", font=font(30, True), fill=RED)
        if step >= 2:
            d.text((850, 640), "dL/db = 6", font=font(30, True), fill=RED)
        if step >= 4:
            d.text((40, 325), "dL/dw1 = 12\ndL/dx1 = 6", font=font(26, True), fill=RED)
            d.text((40, 745), "dL/dw2 = -6\ndL/dx2 = 12", font=font(26, True), fill=RED)
        d.text((100, 900), "green = forward value, red = dL/d(that node), computed right to left", font=font(28), fill=GREY)
    return custom("Problem 13: forward and backward pass", paint)

# ======================================================================
# Problem 14: conv pipeline
# ======================================================================
def p_conv(step):
    def paint(d, im):
        blocks = [("input", "64 x 64 x 3", ""), ("conv1\n32 filters, K=5\nP=2, S=1", "64 x 64 x 32", "5x5x3x32 + 32 = 2432"),
                  ("max-pool\n2x2, S=2", "32 x 32 x 32", "0 parameters"), ("conv2\n64 filters, K=3\nP=0, S=2", "15 x 15 x 64", "3x3x32x64 + 64 = 18496")]
        x = 120
        for i, (lab, shape, par) in enumerate(blocks):
            if i > step: break
            col = [GREY, CYAN, ORANGE, PINK][i]
            box(d, (x, 300, x + 380, 460), "", fill=CARD, outline=col, width=4)
            center_text(d, x + 190, 380, lab, 30, INK, True)
            center_text(d, x + 190, 520, shape, 40, col, True)
            if par: center_text(d, x + 190, 600, par, 28, GREY, False, maxw=370)
            if i < len(blocks) - 1 and i < step:
                arrow(d, (x + 384, 380), (x + 440, 380), DIM, 5, 16)
            x += 440
        if step >= 3:
            caption_box(d, "Total parameters: 2432 + 0 + 18496 = 20928. Parameters do not depend on the image size.")
    return custom("Problem 14: output shapes and parameters", paint)

# ======================================================================
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is video eighteen: calculation practice. A calculator is allowed in the lecturer's exams, and the numbers are small, so a lot of marks come from calculating cleanly and writing the steps. Here are fourteen new problems in the style of the lecturer's exams and the older ones, in two sittings: problems one to seven, then eight to fourteen.",
      chapter="Welcome", pause=1.0),
    S(bullets("How to use this video, and habits that earn marks", [
        "Each problem: first the statement, then a pause. Try it on paper. Then the full solution, one line at a time.",
        "Problems 1-7: ERM and bias, PAC sample size, VC dimension, kNN, anomaly score, K-means, entropy of a split. Problems 8-14: ensembles, gradient descent, ridge, sigmoid and BCE, metrics, backprop, convolution.",
        "Habit 1: write the formula first, then plug in numbers, then the result. Partial credit survives an arithmetic slip.",
        "Habit 2: state your assumptions (natural log, rounding up, which distance). Round only at the end. Finish with one sentence: what the number means.",
        "All numbers were computed twice with a computer, so you can trust the answers."]),
      "How to use this video. For each problem, I show the statement and pause. Please try it on paper: exams are won by practice, not by watching. Then I show the full solution, one line at a time. Every number was computed twice by a computer. Habits that earn marks: write the formula first, then plug in the numbers, then the result, so a small slip costs only a little. State your assumptions, for example that the logarithm is natural, or that you round the sample size up. Round only at the end. And finish with one sentence saying what the number means. Let's begin."),
    S(open_card(1, "Risk, ERM, bias and estimation error", [
        "A class has three prophets with TRUE risks 0.12, 0.25 and 0.40 (unknown to us).",
        "On n = 10 training games they made 3, 2 and 5 mistakes.",
        "(a) Which prophet does ERM choose? (b) Bias (approximation error), estimation error and generalization gap of the chosen prophet. (c) Does ERM fail for epsilon = 0.1? For epsilon = 0.15? (d) What would more training games change?"]),
      "Problem one, risk, ERM, bias and estimation error. Three prophets with true risks zero point one two, zero point two five and zero point four, unknown to us. On ten training games they made three, two and five mistakes. Which prophet does ERM choose? What are the bias, the estimation error and the generalization gap of the chosen prophet? Does ERM fail for epsilon zero point one, or zero point one five? What would more training games change?",
      chapter="Problems 1-3: learning theory", pause=8),
]

SCENES += derivation_steps("Problem 1: ERM, bias, estimation error", [
    (r"L_{emp}=(0.3,\ 0.2,\ 0.5)\ \Rightarrow\ h_{ERM}=h_{2}", "empirical risk = mistakes / n; ERM = the smallest, here 2/10",
     "Part a. The empirical risk is mistakes over n: zero point three, zero point two and zero point five. ERM chooses the smallest, the second prophet. Notice that it is not the truly best prophet, which is the first one, with true risk zero point one two."),
    (r"\mathrm{bias}=\min_{h}L_{true}(h)=0.12", "bias (approximation error) = the true risk of the BEST prophet in the class",
     "Part b. The bias, also called the approximation error, is the true risk of the best prophet in the class: zero point one two. It depends only on the class, not on the data."),
    (r"\mathrm{estimation\ error}=L_{true}(h_{2})-0.12=0.25-0.12=0.13", "how much worse the CHOSEN prophet is than the best one",
     "The estimation error is how much worse the chosen prophet is than the best one: zero point two five minus zero point one two, which is zero point one three. It comes from choosing with limited data. Total true risk equals bias plus estimation error: zero point two five."),
    (r"\mathrm{gap}=L_{true}(h_{2})-L_{emp}(h_{2})=0.25-0.20=0.05", "generalization gap = true risk - empirical risk of the chosen prophet",
     "The generalization gap is the true risk minus the empirical risk of the chosen prophet: zero point two five minus zero point two, which is zero point zero five. We look better on the training games than in reality. That is what overfitting is."),
    (r"0.13>0.1\ \Rightarrow\ \mathrm{fail};\qquad 0.13\leq 0.15\ \Rightarrow\ \mathrm{success}", "ERM fails if the estimation error is larger than epsilon",
     "Part c. ERM fails if the estimation error is larger than epsilon. For epsilon zero point one, zero point one three is larger, so this run fails. For epsilon zero point one five it succeeds. "
     "Part d: with many more games, the empirical risks would be close to the true risks, so ERM would pick the first prophet and the estimation error would be zero. More data means less overfitting; more prophets means more overfitting. "
     "Important for the exam: The lecturer's Moed A question three is the same idea, with a regularization strength instead of prophets: too much freedom gives high variance, too little gives high bias."),
], size=52, exam="Bias, estimation error (week 1)")

SCENES += [
    S(open_card(2, "How many examples? (PAC)", [
        "A finite hypothesis class has m = 500 hypotheses.",
        "(a) We want estimation error at most epsilon = 0.05 with failure probability at most delta = 0.01. How many examples does the bound n >= 2 ln(2m / delta) / epsilon^2 require?",
        "(b) What happens to n if epsilon is halved? What if m grows tenfold to 5000?",
        "(c) In the realizable case, when one hypothesis makes no errors, the bound is n >= ln(m / delta) / epsilon. Compute it."]),
      "Problem two, a PAC sample size. A finite class has five hundred hypotheses. How many examples does the bound two times the natural log of two m over delta, over epsilon squared, need, for epsilon zero point zero five and delta zero point zero one? What if epsilon is halved, or m grows tenfold? And what does the realizable bound, log of m over delta, over epsilon, give?",
      pause=8),
]

SCENES += derivation_steps("Problem 2(a): plug into the bound", [
    (r"n\ \geq\ \frac{2\,\ln(2m/\delta)}{\epsilon^{2}}", "the course bound for a finite class of m hypotheses (natural log)",
     "The bound is n at least two times the natural log of two m over delta, all over epsilon squared. This is the formula from lecture one. The log is natural."),
    (r"2m/\delta\ =\ \frac{2\cdot 500}{0.01}\ =\ 100000", "first the quantity inside the log",
     "First the part inside the log. Two m is one thousand, and dividing by zero point zero one gives one hundred thousand."),
    (r"\ln(100000)\ =\ 11.513", "natural log: ln(10^5) = 5 ln 10",
     "The natural log of one hundred thousand is five times the natural log of ten, which is eleven point five one three."),
    (r"n\ \geq\ \frac{2\cdot 11.513}{0.05^{2}}\ =\ \frac{23.026}{0.0025}\ =\ 9210.3", "epsilon squared is 0.0025",
     "Epsilon squared is zero point zero zero two five. So n is at least twenty three point oh two six, divided by zero point zero zero two five, which is nine thousand two hundred and ten point three."),
    (r"n\ =\ 9211", "always round UP: n is a count of examples",
     "Examples come in whole numbers, and the bound is a minimum, so we round up: nine thousand two hundred and eleven examples."),
], legend=[(r"m", "number of hypotheses (500)"), (r"\epsilon", "allowed estimation error (0.05)"), (r"\delta", "allowed failure probability (0.01)")], size=54,
    exam=None)

SCENES += derivation_steps("Problem 2(b) and (c): what changes", [
    (r"\epsilon\to\epsilon/2:\quad n\ \propto\ \frac{1}{\epsilon^{2}}\ \Rightarrow\ \times 4", "halving epsilon quadruples n: 4 x 9210.3 = 36841.4, so n = 36842",
     "Part b. The bound has epsilon squared in the denominator, so halving epsilon multiplies n by four. Nine thousand two hundred and ten times four is about thirty six thousand eight hundred and forty one, so thirty six thousand eight hundred and forty two examples."),
    (r"m=5000:\quad \frac{2\ln(2\cdot 5000/0.01)}{0.0025}\ =\ \frac{2\cdot 13.816}{0.0025}\ =\ 11053", "ten times more hypotheses: only +2.3 inside the log",
     "Now ten times more hypotheses. The log term grows from eleven point five to thirteen point eight, so n grows from nine thousand two hundred to eleven thousand and fifty three. Only a little: m sits inside a logarithm, so a huge class costs few extra examples."),
    (r"n\ \geq\ \frac{\ln(m/\delta)}{\epsilon}\ =\ \frac{\ln(50000)}{0.05}\ =\ \frac{10.820}{0.05}\ =\ 216.4\ \Rightarrow\ 217", "the realizable bound: only 1/epsilon, no square",
     "Part c, the realizable case. M over delta is fifty thousand, its natural log is ten point eight two, divided by zero point zero five gives two hundred and sixteen point four, so two hundred and seventeen examples. "
     "Compare with nine thousand: knowing that a perfect hypothesis exists saves a factor of about forty. Important for the exam: the dependence is log m, one over epsilon squared, and log of one over delta. Write that sentence if a question asks how n scales."),
], size=52, exam="The lecturer style: how n scales")

SCENES += [
    S(open_card(3, "VC dimension of a new class", [
        "X = R, Y = {-1, +1}. For every t >= 0 let h_t(x) = +1 if |x| <= t, and -1 otherwise.",
        "H = { h_t : t >= 0 }.",
        "What is VCdim(H)? Briefly explain why. Write both directions: a shattered set, and why no larger set is shattered."]),
      "Problem three, a new VC dimension. The domain is the real line. For every t at least zero, the hypothesis h t says plus one if the absolute value of x is at most t, and minus one otherwise. "
      "What is the VC dimension of this class? Explain both directions: a set that is shattered, and why no larger set is."),
    S(p_absclass(0),
      "First a picture. The class is a symmetric interval around zero, with one free parameter, the half width t. Take one point, x equals one. We want to know if we can produce both labels.", chapter=None),
    S(p_absclass(1),
      "If t is at least one, the point is inside the interval and gets plus one. If t is below one, it is outside and gets minus one. Both labels work, so the set with one point is shattered, and the VC dimension is at least one."),
    S(p_absclass(2),
      "Now any two points. Say their absolute values satisfy the absolute value of x one is less than the absolute value of x two. If the points have the same absolute value, they always get the same label, so two such points are not even a candidate. "
      "With different absolute values, the pattern near point plus one, far point minus one is fine: choose t between the two absolute values."),
    S(p_absclass(3),
      "But the pattern near point minus one, far point plus one is impossible. If the far point is inside the interval from minus t to t, the nearer point is inside too. So that labeling is never produced. "
      "This works for every pair of points, so no set of two points is shattered. The VC dimension is exactly one."),
    S(bullets("Problem 3: how to write the answer", [
        "VCdim(H) = 1.",
        "Lower bound: the single point x = 1. t = 2 gives +1, t = 0.5 gives -1.",
        "Upper bound: for any two points with |x1| <= |x2|, the labeling (x1 = -1, x2 = +1) is impossible: |x2| <= t implies |x1| <= t.",
        "Contrast: the interval [a, b] has VCdim 2. Here the interval is pinned to the origin, so one parameter and VCdim 1.",
        "Careful: two points with equal |x| also fail (they always share a label)."]),
      "How to write it. The answer is one. Lower bound: one point, with t equal two giving plus one, and t equal one half giving minus one. Upper bound: for any two points, label the one with the larger absolute value plus one and the nearer one minus one. This is impossible, because the larger absolute value being inside forces the smaller one inside. Compare with a free interval a to b, which has VC dimension two: pinning the interval to the origin removes one degree of freedom. This is the style of the lecturer's unit squares question, with a shorter proof.",
      exam="2026 A Q1 and B Q5 style"),
    S(open_card(4, "k nearest neighbours with a small table", [
        "Training set (2 features): A(1,1) +, B(2,4) -, C(4,1) +, D(5,6) -, E(3,6) -, F(7,1) +.",
        "Query point q = (3, 3), Euclidean distance.",
        "(a) Compute the distance of q to every training point. (b) Classify q with k = 1, k = 3 and k = 5 (majority vote).",
        "(c) Which k would you pick on a real problem, and how? (d) What breaks if feature 2 is measured in millimetres instead of metres?"]),
      "Problem four, k nearest neighbours with a small table. Six training points: A at one one plus, B at two four minus, C at four one plus, D at five six minus, E at three six minus, F at seven one plus. The query is at three three. Find the distance to every point, and the class for k equal one, three and five. How would you choose k? And what if the second feature is in millimetres instead of metres?",
      chapter="Problems 4-6: kNN, anomaly, K-means", pause=9),
    S(p_knn(0),
      "Here is the picture. Cyan plus signs are class plus, pink minus signs are class minus, and the orange diamond is the query."),
]

SCENES += derivation_steps("Problem 4(a): squared distances", [
    (r"d^{2}(q,A)=(1-3)^{2}+(1-3)^{2}=8,\qquad d^{2}(q,B)=(2-3)^{2}+(4-3)^{2}=2", "squared Euclidean distance: sum of squared coordinate differences",
     "Part a. We use squared distances, because the order of the distances does not change when we square them, and we avoid square roots. For A: two squared plus two squared is eight. For B: one squared plus one squared is two."),
    (r"d^{2}(q,C)=(4-3)^{2}+(1-3)^{2}=5,\qquad d^{2}(q,E)=0^{2}+3^{2}=9", "C and E",
     "For C: one squared plus two squared is five. For E: zero plus three squared is nine."),
    (r"d^{2}(q,D)=2^{2}+3^{2}=13,\qquad d^{2}(q,F)=4^{2}+2^{2}=20", "D and F",
     "For D: four plus nine is thirteen. For F: sixteen plus four is twenty."),
    (r"\mathrm{order:}\ B(2),\ C(5),\ A(8),\ E(9),\ D(13),\ F(20)", "sort ascending; the nearest is B",
     "Sorted from nearest: B with two, C with five, A with eight, E with nine, D with thirteen, F with twenty. The real distances are the square roots, but we only need the order."),
], size=50)

SCENES += [
    S(p_knn(1),
      "Part b, k equal one: the nearest point is B, which is minus. So one nearest neighbour says minus."),
    S(p_knn(3),
      "k equal three: the three nearest are B minus, C plus and A plus. Two plus against one minus, so the vote says plus."),
    S(p_knn(4),
      "k equal five: add E minus and D minus. Now we have two plus and three minus, so the vote says minus."),
    S(p_knn(5),
      "So k equal one gives minus, k equal three gives plus, and k equal five gives minus. The prediction flips with k. This is exactly why k is a hyperparameter."),
    S(bullets("Problem 4(c) and (d)", [
        "(c) Treat k as a hyperparameter: try k = 1, 3, 5, ... on a VALIDATION set, pick the k with the lowest validation error, report the test error once at the end.",
        "Small k: sensitive to noise and overfits (k = 1 has training error 0). Large k: smoother; k = N always predicts the global majority.",
        "(d) Millimetres multiply the feature by 1000: it dominates the distance, the other feature is ignored. Fix: rescale features to comparable ranges before kNN.",
        "Odd k avoids ties in a two-class vote."]),
      "Part c. Treat k as a hyperparameter: try several values on a validation set, keep the one with the lowest validation error, and touch the test set once. Small k is sensitive to noise and overfits: with k equal one the training error is zero. Large k is smoother, and k equal to N always predicts the global majority. Part d. Millimetres multiply that feature by one thousand, so it dominates the distance and the other feature is practically ignored. The fix is to rescale the features first. Important for the exam: The lecturer's Moed A question two asks how the overfitting risk moves with k, and the answer is the opposite direction from tree depth.",
      exam="2026 Moed A, Q2 (k and overfitting)"),
    S(open_card(5, "Anomaly score", [
        "Clean (normal) data on a line: 2, 3, 5, 9, 10, 11.",
        "Anomaly score of a query = average distance to its K = 2 nearest training points. A query is an anomaly if the score exceeds the threshold 4.",
        "Score the queries 6, 14 and 20. Which are anomalies?",
        "Then: what changes if K = 1? Why must the training data be clean?"]),
      "Problem five, anomaly detection by nearest neighbours. Clean data on a line: two, three, five, nine, ten, eleven. The score of a query is its average distance to the two nearest points, and it is flagged above four. Score the queries six, fourteen and twenty. Then: what changes with K equal one, and why must the training data be clean?",
      pause=8),
    S(p_anom(1),
      "Query six. Its distances to the data are four, three, one, three, four and five. The two smallest are one, to the point five, and three, tied between the points three and nine. "
      "The average of one and three is two. The score is two, below the threshold: normal."),
    S(p_anom(2),
      "Query fourteen. The distances are twelve, eleven, nine, five, four and three. The two smallest are three, to eleven, and four, to ten. The average is three and a half. That is below four: still normal, but close to the threshold."),
    S(p_anom(3),
      "Query twenty. The nearest are eleven and ten, at distances nine and ten. The average is nine and a half. That is far above four: an anomaly."),
    S(p_anom(4),
      "So only query twenty is flagged. Notice that the threshold is a choice. In practice you take the scores of normal data, and put the threshold at a high percentile, for example the ninety ninth, to allow about one percent false alarms."),
    S(bullets("Problem 5: answers to the follow-ups", [
        "Scores: query 6 -> 2, query 14 -> 3.5, query 20 -> 9.5. Only 20 is above the threshold 4.",
        "K = 1: use only the nearest distance: scores 1, 3, 9. Same decision here; but one close anomaly in the training data would hide all its neighbours.",
        "Clean data: if an anomaly is inside the training set, points near it look normal. The method also depends heavily on the representation (features and distance).",
        "To score a point that is IN the data, exclude its own zero distance."]),
      "Follow-ups. With K equal one, we use only the nearest distance: the scores are one, three and nine, and the decision is the same here. The training data must be clean: if an anomaly sits inside it, points near it look normal, because their nearest neighbour is the anomaly. The method depends heavily on the representation, meaning the features and the distance. And when you score a point that already belongs to the data, exclude its own zero distance."),
    S(open_card(6, "One K-means iteration", [
        "Six points in the plane: (1,1), (2,1), (4,3), (5,4), (1,2), (6,5). K = 2, squared Euclidean distance.",
        "Initial centroids c1 = (1,1) and c2 = (5,4).",
        "(a) Assign every point to the nearest centroid. (b) Compute the new centroids. (c) Compute the objective (sum of squared distances to the assigned centroid) before and after the update. (d) Has the algorithm converged?"]),
      "Problem six, one K-means iteration in two dimensions. Six points: one one, two one, four three, five four, one two, six five. K equals two, with initial centroids one one and five four. Assign each point, compute the new centroids, compute the objective before and after, and decide whether the algorithm has converged.",
      pause=9),
    S(p_kmeans(0),
      "Here are the points, in grey, and the two initial centroids as diamonds."),
    S(p_kmeans(1),
      "Part a. For every point, the squared distance to each centroid. Point one one: zero and twenty five, so cluster one. Two one: one and eighteen, cluster one. Four three: thirteen and two, cluster two. Five four: twenty five and zero, cluster two. One two: one and twenty, cluster one. Six five: forty one and two, cluster two. So cluster one is one one, two one and one two, and cluster two is four three, five four and six five."),
    S(p_kmeans(3),
      "Part b, in the picture. The two clusters are cyan and pink. The update moves each centroid to the mean of its points: the cyan centroid moves from one one to four thirds, four thirds, and the pink one stays at five four."),
]

SCENES += derivation_steps("Problem 6(b) and (c): update and objective", [
    (r"c_{1}^{new}=\frac{(1,1)+(2,1)+(1,2)}{3}=\left(\frac{4}{3},\frac{4}{3}\right)", "the new centroid is the MEAN of the points in the cluster",
     "Part b. The update step sets each centroid to the mean of its points. Cluster one: the x coordinates are one, two and one, which sum to four; the y coordinates are one, one and two, which also sum to four. Divide by three: four thirds, four thirds, about one point three three."),
    (r"c_{2}^{new}=\frac{(4,3)+(5,4)+(6,5)}{3}=(5,4)", "x: 15/3 = 5, y: 12/3 = 4",
     "Cluster two: the x coordinates sum to fifteen and the y coordinates sum to twelve. Divided by three, the new centroid is five four. It did not move."),
    (r"J_{\mathrm{before}}=(0+1+1)+(2+0+2)=6", "squared distances to the OLD centroids: cluster 1: 0, 1, 1; cluster 2: 2, 0, 2",
     "Part c. The objective before the update is the sum of the squared distances to the old centroids. Cluster one contributes zero, one and one. Cluster two contributes two, zero and two. The total is six."),
    (r"J_{\mathrm{after}}=\left(\frac{2}{9}+\frac{5}{9}+\frac{5}{9}\right)+(2+0+2)=\frac{4}{3}+4=5.33", "distances to (4/3, 4/3): 2/9, 5/9, 5/9",
     "After the update, the cluster one distances to four thirds, four thirds are two ninths, five ninths and five ninths, which sum to four thirds. Add four for cluster two: five point three three. The objective went down, as it always does."),
    (r"\mathrm{same\ clusters\ again}\ \Rightarrow\ \mathrm{converged}", "assignments did not change, so the means do not change either",
     "Part d. If we repeat the assignment with the new centroids, every point stays in its cluster. Then the means would not change either, so the algorithm has converged after this one step. "
     "Remember: K-means never increases the objective, but it can stop at a local minimum that depends on the start. Important for the exam: The lecturer's Moed B question one is exactly this, in one dimension."),
], size=48, exam="2026 Moed B, Q1 (K-means step)")

SCENES += [
    S(open_card(7, "Entropy of a split", [
        "A node has 10 training examples: 6 positive and 4 negative.",
        "Split A sends 5 examples left (4 plus, 1 minus) and 5 right (2 plus, 3 minus).",
        "Split B sends 3 left (3 plus, 0 minus) and 7 right (3 plus, 4 minus).",
        "(a) Entropy of the node, in bits. (b) Weighted entropy of each split and its information gain. (c) Accuracy of each split with majority leaves. Which split does each criterion prefer?"]),
      "Problem seven, the entropy of a split. A node has six positive and four negative examples. Split A: left four plus and one minus, right two plus and three minus. Split B: left three plus, right three plus and four minus. Compute the entropy of the node, the weighted entropy and information gain of each split, and the accuracy with majority leaves. Which split does each criterion prefer?",
      chapter="Problem 7: entropy of a split", pause=9),
]

SCENES += derivation_steps("Problem 7(a): entropy of the node", [
    (r"H(p)\ =\ -\sum_{c}p_{c}\log_{2}p_{c}", "average surprise in bits: p_c is the fraction of class c",
     "Entropy is minus the sum, over classes, of the fraction of the class times the log base two of that fraction. It measures average surprise in bits: zero for a pure node, one bit for a fifty fifty node."),
    (r"H(0.6,0.4)=-0.6\log_{2}0.6-0.4\log_{2}0.4", "plug in 6/10 and 4/10",
     "The node has six out of ten positive and four out of ten negative. We plug in zero point six and zero point four."),
    (r"=0.6(0.737)+0.4(1.322)=0.442+0.529=0.971", "log2(0.6) = -0.737, log2(0.4) = -1.322",
     "The log base two of zero point six is minus zero point seven three seven, and for zero point four it is minus one point three two two. So the entropy is zero point four four two plus zero point five two nine, which is zero point nine seven one bits. Close to the maximum of one."),
], size=54)

SCENES += [
    S(p_split(0),
      "Part b. Here are the two splits. We compute the entropy of each child."),
    S(p_split(1),
      "Split A: the left child has four plus out of five, entropy zero point seven two two. The right child has two out of five, entropy zero point nine seven one. "
      "Split B: the left child is pure, entropy zero. The right child has three plus and four minus, entropy zero point nine eight five."),
    S(p_split(2),
      "Now weight each child by its share of the examples. Split A: a half times zero point seven two two, plus a half times zero point nine seven one, equals zero point eight four six. "
      "Split B: three tenths times zero, plus seven tenths times zero point nine eight five, equals zero point six nine zero."),
    S(p_split(3),
      "The information gain is the node entropy minus the weighted entropy. Split A: zero point one two five bits. Split B: zero point two eight one bits. Part c, accuracy: split A gets four plus three, which is seven correct out of ten. "
      "Split B gets three plus four, also seven out of ten. The accuracies are equal."),
    S(p_split(4),
      "So accuracy cannot tell the splits apart, but entropy can: it rewards the pure left child of split B, and the tree picks split B. Important for the exam: the criterion is the lowest weighted entropy, equivalently the highest gain. A common slip is to average the child entropies without weighting by size: that would give B a wrong score of zero point four nine, and make the pure child look more important than it is.",
      exam="Entropy / weighted entropy of a split"),
    S(open_card(8, "Majority vote of independent classifiers", [
        "p = 5 binary classifiers, each wrong with probability 0.3 on any example, and their mistakes are independent.",
        "(a) What is the probability that the majority vote is wrong?",
        "(b) Compare with p = 3 and p = 7. What if all five classifiers always make the SAME mistakes?",
        "(c) What happens if each classifier is wrong with probability 0.6?"]),
      "Problem eight, a majority vote. Five binary classifiers are each wrong with probability zero point three on any example, and their mistakes are independent. "
      "Part a: what is the probability that the majority vote is wrong? Part b: compare with three and seven classifiers, and with five classifiers that always make the same mistakes. Part c: what happens if each is wrong with probability zero point six?",
      chapter="Problems 8-10: ensembles, GD, ridge", pause=8),
]

SCENES += derivation_steps("Problem 8(a): when is the vote wrong?", [
    (r"\mathrm{vote\ wrong}\ \Leftrightarrow\ \mathrm{at\ least\ 3\ of\ the\ 5\ are\ wrong}", "five voters: the majority needs 3",
     "The vote is wrong exactly when at least three of the five classifiers are wrong. So we add the probabilities of exactly three, exactly four and exactly five mistakes. With independence, this is a binomial calculation."),
    (r"P(3\ \mathrm{wrong})=\binom{5}{3}\,0.3^{3}\,0.7^{2}=10\cdot 0.027\cdot 0.49=0.1323", "choose which 3 are wrong: C(5,3) = 10 ways",
     "Exactly three wrong: ten ways to choose which three, times zero point three cubed, times zero point seven squared. That is ten times zero point zero two seven times zero point four nine, which is zero point one three two three."),
    (r"P(4)=5\cdot 0.3^{4}\cdot 0.7=0.02835,\qquad P(5)=0.3^{5}=0.00243", "four wrong and five wrong",
     "Exactly four wrong: five ways, times zero point three to the fourth, times zero point seven, which is zero point zero two eight three five. All five wrong: zero point three to the fifth, which is zero point zero zero two four three."),
    (r"P(\mathrm{vote\ wrong})=0.1323+0.02835+0.00243=0.1631", "add them: about 16.3%, versus 30% for a single classifier",
     "Adding them gives zero point one six three one, about sixteen percent, compared with thirty percent for one classifier. The vote halves the error."),
], size=52, exam="Majority vote error (like lecture week 4)")

SCENES += [
    S(p_ens(1),
      "Part b. Do the same sum for three and seven classifiers. Three give zero point two one six, five give zero point one six three, and seven give zero point one two six. More independent voters, lower error."),
    S(p_ens(2),
      "But if all five always make the same mistakes, the votes are copies. Then the vote is wrong whenever one is wrong: error zero point three, no gain at all. This is the lecture's point: an ensemble helps only if the errors are uncorrelated. "
      "That is why random forests use bootstrap samples and random feature subsets, as in the lecturer's Moed B question six."),
    S(bullets("Problem 8(c): weak voters", [
        "Each voter wrong with probability 0.6 (worse than guessing).",
        "P(vote wrong) for p = 5 is 0.683: MORE voters make it WORSE.",
        "Voting amplifies the majority tendency: it only helps if each voter is better than chance and the errors are not perfectly correlated.",
        "Three cases where ensembles do not help: a perfect prophet exists, no predictive power, perfectly correlated prophets."]),
      "Part c. With error zero point six, the same sum gives zero point six eight three: the vote is worse than a single voter, because voting amplifies the majority tendency. So an ensemble helps only if each voter is better than chance and the errors are not perfectly correlated. The lecture lists three cases where an ensemble does not help: a perfect prophet already exists, the prophets have no predictive power, or they are perfectly correlated."),
    S(open_card(9, "Two steps of gradient descent", [
        "L(w1, w2) = (w1 - 3)^2 + 2 (w2 + 1)^2. Start at w = (0, 0), learning rate alpha = 0.1.",
        "(a) Compute the gradient and perform two GD steps. Give L at w0, w1 and w2.",
        "(b) Where is the minimum? (c) For which learning rates does GD converge on this function?"]),
      "Problem nine, two steps of gradient descent. The function is w one minus three, squared, plus two times w two plus one, squared. Start at zero zero with learning rate zero point one. Compute the gradient, do two steps, and give the loss each time. Where is the minimum? For which learning rates does gradient descent converge?",
      pause=8),
    S(p_gd(0),
      "Here is the loss as a set of ellipses around the minimum. We start at the origin, where the loss is three squared plus two times one, which is eleven."),
]

SCENES += derivation_steps("Problem 9(a): the gradient and two steps", [
    (r"\nabla L(w)=(2(w_{1}-3),\ 4(w_{2}+1))", "differentiate each term separately: the 2 in front of the second square doubles its derivative",
     "First the gradient. The derivative with respect to w one is two times w one minus three. For w two the square has a factor two in front, so the derivative is four times w two plus one."),
    (r"\nabla L(0,0)=(-6,\ 4)\ \Rightarrow\ w_{1}=(0,0)-0.1\,(-6,4)=(0.6,\ -0.4)", "step 1: w_new = w - alpha x gradient",
     "At the origin the gradient is minus six, four. The update is w minus alpha times the gradient: zero minus zero point one times minus six is plus zero point six, and zero minus zero point one times four is minus zero point four. The new point is zero point six, minus zero point four."),
    (r"L(w_{1})=2.4^{2}+2\cdot 0.6^{2}=5.76+0.72=6.48", "loss went down from 11 to 6.48",
     "The loss at the new point is two point four squared plus two times zero point six squared, which is six point four eight. It went down from eleven."),
    (r"\nabla L(w_{1})=(-4.8,\ 2.4)\ \Rightarrow\ w_{2}=(0.6+0.48,\ -0.4-0.24)=(1.08,\ -0.64)", "step 2",
     "Step two. The gradient at the new point is minus four point eight, two point four. The update gives zero point six plus zero point four eight, which is one point oh eight, and minus zero point four minus zero point two four, which is minus zero point six four."),
    (r"L(w_{2})=1.92^{2}+2\cdot 0.36^{2}=3.6864+0.2592=3.9456", "11 -> 6.48 -> 3.946: decreasing",
     "The loss is now one point nine two squared plus two times zero point three six squared, which is three point nine four five six. The loss goes eleven, six point four eight, three point nine four five six: decreasing, as it should for a small enough step."),
], size=50, exam="The lecturer recommended solving a GD example by hand")

SCENES += derivation_steps("Problem 9(b) and (c): the minimum and the learning rate", [
    (r"\nabla L=0\ \Rightarrow\ w_{1}=3,\ \ w_{2}=-1,\qquad L_{\min}=0", "each square is zero exactly there",
     "Part b. The gradient is zero when w one equals three and w two equals minus one. Both squares are zero there, so the minimum value is zero. The function is convex, so this is the global minimum."),
    (r"w_{1}-3\ \to\ (1-2\alpha)(w_{1}-3),\qquad w_{2}+1\ \to\ (1-4\alpha)(w_{2}+1)", "each coordinate's distance to the minimum is multiplied by a constant factor",
     "Part c. Look at the update for each coordinate. The distance of w one to three is multiplied by one minus two alpha at every step, and the distance of w two to minus one by one minus four alpha. "
     "Check with alpha equal zero point one: the factors are zero point eight and zero point six, and indeed w one minus three went from minus three to minus two point four to minus one point nine two."),
    (r"|1-4\alpha|<1\ \Leftrightarrow\ 0<\alpha<0.5", "the steeper direction decides; at alpha = 0.6 the factor is -1.4: diverges",
     "Gradient descent converges when both factors are smaller than one in absolute value. The steeper direction is the stricter one: one minus four alpha between minus one and one means alpha between zero and zero point five. "
     "With alpha equal zero point six, the factor is minus one point four and the iterates blow up. Alpha equal zero point five makes the w two factor minus one: it bounces forever."),
], size=50)

SCENES += [
    S(open_card(10, "Ridge closed form on tiny data", [
        "X = [[1, 0], [0, 1], [1, 1]] (3 examples, 2 features), y = (1, 2, 4).",
        "Ridge objective: ||Xw - y||^2 + lambda ||w||^2, closed form w = (X^T X + lambda I)^(-1) X^T y.",
        "(a) Compute w for lambda = 0 and lambda = 1. (b) What happens to w and to the training error as lambda grows? (c) Why can the matrix X^T X + lambda I be inverted even when X^T X cannot?"]),
      "Problem ten, ridge regression with the closed form on tiny data. X has rows one zero, zero one and one one, and the labels are one, two, four. The objective is the squared norm of X w minus y, plus lambda times the squared norm of w. Compute w for lambda zero and one. What happens as lambda grows? Why can X transpose X plus lambda I be inverted even when X transpose X cannot?",
      pause=9),
    S(p_ridge(0),
      "Here are X and y. The closed form needs two products: X transpose X, and X transpose y."),
    S(p_ridge(1),
      "X transpose X multiplies each column of X by each column. The first column is one zero one, with squared length two. The dot product of the two columns is one. So X transpose X is two one, one two. X transpose y is one plus zero plus four, which is five, and zero plus two plus four, which is six."),
    S(p_ridge(2),
      "Lambda equal zero is ordinary least squares. The inverse of a two by two matrix with entries a b, c d is one over the determinant, times d, minus b, minus c, a. The determinant is four minus one, three. So w is one third times two times five minus six, and minus five plus twelve: four thirds, seven thirds."),
    S(p_ridge(3),
      "Lambda equal one: add one to the diagonal, giving three one, one three. The determinant is nine minus one, which is eight. So w is one eighth times three times five minus six, and minus five plus three times six, which is nine eighths, thirteen eighths. "
      "Both weights are smaller than before."),
]

SCENES += derivation_steps("Problem 10: deriving the closed form", [
    (r"L(w)=(Xw-y)^{T}(Xw-y)+\lambda w^{T}w", "expand the squared norms as dot products",
     "Where does the closed form come from? In the lecturer's Moed B question eleven, this derivation is worth six points. Write the squared norms as dot products."),
    (r"\nabla_{w}L=2X^{T}(Xw-y)+2\lambda w=0", "derivative of ||Xw - y||^2 is 2 X^T (Xw - y); of lambda ||w||^2 is 2 lambda w",
     "Take the gradient. The derivative of the first term is two X transpose times X w minus y, and of the second term two lambda w. Set it to zero."),
    (r"X^{T}Xw+\lambda w=X^{T}y\ \Rightarrow\ (X^{T}X+\lambda I)\,w=X^{T}y", "do not forget the identity: lambda w = lambda I w",
     "Divide by two and move X transpose y to the right. Now factor w out. Do not forget the identity matrix I: lambda w is lambda I times w, and you cannot add a number to a matrix. A missing I is the typical lost mark."),
    (r"w^{*}=(X^{T}X+\lambda I)^{-1}X^{T}y", "multiply both sides by the inverse",
     "Multiply both sides by the inverse of the matrix in brackets. This is the closed form. Part c: X transpose X is positive semidefinite, so adding lambda I with lambda above zero makes every eigenvalue at least lambda, hence positive, so the matrix is always invertible, even if there are more features than examples."),
], size=54, exam="2026 Moed B, Q11a (6 pts)")

SCENES += [
    S(p_ridge_table(0),
      "Part b. Here are the results for several values of lambda. At lambda equal zero, the weights are four thirds and seven thirds, and the training error is zero point three three."),
    S(p_ridge_table(1),
      "At lambda equal one, the weights shrink to one point one two five and one point six two five, and the training error rises to one point seven two."),
    S(p_ridge_table(2),
      "At lambda equal five, the weights are about zero point six and zero point seven seven, and the training error is eight point five six. As lambda goes to infinity, w goes to zero."),
    S(p_ridge_table(3),
      "So more regularization means smaller weights and a larger training error, never exactly zero weights with L two. This is Moed A question three: a large lambda gives a smooth, simple function with high bias, a tiny lambda a wiggly one with high variance. Choose lambda on a validation set. Important for the exam: Moed B also asks why the closed form is a problem with millions of features: inverting a d by d matrix costs d cubed time and d squared memory, so SGD with cost d per step is the practical alternative.",
      exam="2026 A Q3 and B Q11"),
    S(open_card(11, "Probability and loss from a score", [
        "Logistic regression: w = (0.8, -1.5), bias b = 0.5. A patient has x = (2, 1).",
        "(a) Compute the score z and the probability p = sigma(z) of class 1, with sigma(z) = 1 / (1 + e^(-z)).",
        "(b) The binary cross-entropy loss if the true label is 1, and if it is 0.",
        "(c) Three classes with logits (2, 0.5, -1): softmax probabilities, and the loss if the true class is 2. Can accuracy be computed from the logits alone?"]),
      "Problem eleven, a probability and a loss from a score. Logistic regression with weights zero point eight and minus one point five, bias zero point five; a patient with x equal two, one. Compute the score and the probability of class one, with sigma of z equal one over one plus e to the minus z. Give the binary cross-entropy if the label is one, and if it is zero. Then three logits, two, zero point five and minus one: the softmax probabilities, and the loss if the true class is two. Can accuracy be computed from the logits alone?",
      chapter="Problems 11-12: probabilities, metrics", pause=9),
]

SCENES += derivation_steps("Problem 11(a) and (b): sigmoid and BCE", [
    (r"z=w\cdot x+b=0.8\cdot 2+(-1.5)\cdot 1+0.5=0.6", "score = dot product plus bias",
     "Part a. The score is the dot product plus the bias: zero point eight times two is one point six, minus one point five, plus zero point five, equals zero point six."),
    (r"p=\sigma(0.6)=\frac{1}{1+e^{-0.6}}=\frac{1}{1+0.5488}=0.646", "e^(-0.6) = 0.5488",
     "The probability is one over one plus e to the minus zero point six. E to the minus zero point six is zero point five four eight eight, so p is one over one point five four eight eight, which is zero point six four six. About sixty five percent. As the score is positive, the predicted class is one."),
    (r"\ell(y{=}1)=-\ln p=-\ln 0.646=0.437", "BCE for y = 1: -ln(p)",
     "Part b. The binary cross entropy is minus the log of the probability given to the true class. If the true label is one, that is minus the log of zero point six four six, which is zero point four three seven."),
    (r"\ell(y{=}0)=-\ln(1-p)=-\ln 0.354=1.037", "BCE for y = 0: -ln(1 - p); wrong and fairly confident costs more",
     "If the true label is zero, the probability given to the true class is one minus p, which is zero point three five four, and the loss is minus its log, one point oh three seven. The same prediction costs more when it is wrong. "
     "Check against the formula minus y log p minus one minus y times log of one minus p."),
], size=54, legend=[(r"z", "score (logit)"), (r"p", "probability of class 1"), (r"\ell", "loss of one example")], exam="2026 Moed B, Q7 (sigmoid)")

SCENES += [
    S(p_sigmoid(2),
      "In the picture: the score zero point six sits to the right of zero, so the probability is above one half. The loss table on the right shows the two possible costs."),
    S(p_softmax(0),
      "Part c. Softmax turns the three logits into probabilities. First the logits: two, zero point five, minus one."),
    S(p_softmax(1),
      "Exponentiate each: e squared is seven point three eight nine, e to the half is one point six four nine, and e to the minus one is zero point three six eight. The sum is nine point four oh six."),
    S(p_softmax(2),
      "Divide by the sum: zero point seven eight six, zero point one seven five and zero point zero three nine. They add up to one. If the true class is two, the loss is minus the log of zero point one seven five, which is one point seven four one. Can we compute accuracy from the logits alone? Yes: softmax is monotonic, so the largest logit gives the largest probability, and accuracy only needs the argmax. This is the lecturer's Moed B question seven, part two.",
      exam="2026 Moed B, Q7.2 (argmax of logits)"),
    S(open_card(12, "Precision, recall and F1", [
        "1000 patients, 60 are sick. A classifier flags 50 patients; 40 of them are really sick.",
        "(a) Fill the confusion matrix and compute accuracy, precision, recall and F1.",
        "(b) Lowering the decision threshold flags 90 patients, 50 of them really sick. Recompute. How did precision and recall move?",
        "(c) A model that predicts 'healthy' for everyone: accuracy and recall?"]),
      "Problem twelve, precision, recall and F one. One thousand patients, sixty sick. The classifier flags fifty, forty of them really sick. Fill the confusion matrix, and compute accuracy, precision, recall and F one. Then lower the threshold: ninety flagged, fifty really sick. Recompute, and say how precision and recall moved. And a model that says healthy for everyone: its accuracy and recall?",
      pause=9),
    S(p_conf(0),
      "Part a. Forty true positives. Flagged fifty, so ten false positives. Sixty sick, so twenty missed: false negatives. The rest, nine hundred and thirty, are true negatives."),
]

SCENES += derivation_steps("Problem 12(a): the four numbers", [
    (r"\mathrm{precision}=\frac{TP}{TP+FP}=\frac{40}{50}=0.8", "of those flagged, the fraction truly sick",
     "Precision is true positives over everything flagged: forty over fifty, zero point eight. Of the patients we flagged, eighty percent are really sick."),
    (r"\mathrm{recall}=\frac{TP}{TP+FN}=\frac{40}{60}=0.667", "of those truly sick, the fraction we found",
     "Recall is true positives over everything sick: forty over sixty, zero point six six seven. We found two thirds of the sick patients."),
    (r"F_{1}=\frac{2PR}{P+R}=\frac{2\cdot 0.8\cdot 0.667}{0.8+0.667}=0.727", "harmonic mean of precision and recall",
     "F one is the harmonic mean: two times zero point eight times zero point six six seven, over the sum, which is zero point seven two seven. It is pulled towards the smaller of the two."),
    (r"\mathrm{accuracy}=\frac{TP+TN}{1000}=\frac{40+930}{1000}=0.97", "high, but accuracy hides the 20 missed patients",
     "Accuracy is true positives plus true negatives over everything: nine hundred and seventy over one thousand, ninety seven percent. It looks great, but twenty sick patients were missed."),
], size=54)

SCENES += [
    S(p_conf(2),
      "Part b. With the lower threshold: fifty true positives, forty false positives, ten false negatives, nine hundred true negatives. Precision drops to fifty over ninety, zero point five five six. Recall rises to fifty over sixty, zero point eight three three. "
      "F one is zero point six six seven, and accuracy drops to ninety five percent."),
    S(p_conf(3),
      "So a lower threshold moves recall up and precision down, as in the lecturer's Moed B question ten. Part c: the model that always says healthy has nine hundred and forty correct out of one thousand, ninety four percent accuracy, but zero true positives, so recall zero and F one zero. Important for the exam: this is why accuracy fails with a rare disease, and why for a fatal and contagious disease we maximize recall at the expense of precision.",
      exam="2026 Moed B, Q10 and Moed A, Q8b"),
    S(open_card(13, "A small backprop graph", [
        "x1 = 2, x2 = -1, w1 = 1, w2 = 2, b = 1, v = 3, y = 1.",
        "z = w1 x1 + w2 x2 + b,  h = ReLU(z) = max(0, z),  o = v h,  L = (1/2)(o - y)^2.",
        "(a) Forward pass: z, h, o, L. (b) Backward pass: dL/do, dL/dv, dL/dh, dL/dz, dL/db, dL/dw1, dL/dw2, dL/dx1, dL/dx2. (c) What if z were negative?"]),
      "Problem thirteen, a small backpropagation graph. Inputs x one equals two, x two equals minus one; weights w one equals one, w two equals two; bias b equals one; v equals three; label y equals one. The score z is w one x one plus w two x two plus b, h is ReLU of z, o is v times h, and the loss is one half times o minus y, squared. Do the forward pass and all the gradients, and say what happens if z were negative.",
      chapter="Problems 13-14: backprop, conv", pause=10),
    S(p_bp(0),
      "Forward pass, in green. The products are w one times x one, which is two, and w two times x two, which is minus two. Their sum is zero. Adding the bias gives z equal one. ReLU keeps it: h equals one. Then o is three times one, which is three, and the loss is one half times three minus one, squared, which is two."),
    S(p_bp(1),
      "Backward pass, starting from the loss, in red. The derivative of one half times o minus y squared with respect to o is o minus y, which is two. Then o equals v times h, a multiply gate: the gradient for v is the upstream two times the other input h, which is two. "
      "The gradient for h is the upstream two times the other input v, which is three, giving six."),
    S(p_bp(2),
      "Now through the ReLU. Its local derivative is one when z is positive, so the six passes through: dL by dz is six. The plus nodes copy the upstream gradient to both inputs. So the gradient for the bias b is six, and the gradient of the sum is six."),
    S(p_bp(3),
      "The sum node copies again: six goes to each of the two products. Here a plus gate sends the same gradient to both of its inputs, as in the lecturer's Moed A question four."),
    S(p_bp(4),
      "Finally the multiply gates, which swap the inputs. For w one times x one: the gradient for w one is six times x one, which is twelve, and for x one it is six times w one, which is six. For w two times x two: the gradient for w two is six times minus one, which is minus six, and for x two it is six times two, which is twelve. A numeric check with a tiny nudge of each input gives the same values. Important for the exam: plus gates copy, multiply gates swap inputs, and the ReLU passes the gradient or blocks it.",
      exam="2026 Moed A, Q4 (backprop gates)"),
    S(bullets("Problem 13(c) and the rules", [
        "If z < 0: ReLU(z) = 0, its derivative is 0, so dL/dz = 0 and w1, w2, b and x1, x2 get NO gradient on this example (a 'dead' ReLU for this input). Only v gets one, and here h = 0 so even dL/dv = 0.",
        "Plus gate: copies the upstream gradient to every input.",
        "Multiply gate: each input gets upstream x the OTHER input.",
        "ReLU: passes the gradient if z > 0, blocks it if z < 0.",
        "1/x gate: local derivative -1/x^2."]),
      "Part c. If z were negative, the ReLU outputs zero and its derivative is zero, so the gradient is blocked: dL by dz is zero, and w one, w two, b, x one and x two all get zero gradient on this example. Even the gradient for v is zero, since h is zero. The rules: a plus gate copies the upstream gradient to every input, a multiply gate gives each input the upstream gradient times the other input, a ReLU passes the gradient when its input is positive and blocks it otherwise, and a one over x gate has local derivative minus one over x squared."),
    S(open_card(14, "Convolution shapes and parameters", [
        "Input: an RGB image 64 x 64 x 3.",
        "Layer 1: convolution, 32 filters, kernel 5 x 5, padding 2, stride 1, one bias per filter. Layer 2: max-pooling 2 x 2, stride 2. Layer 3: convolution, 64 filters, kernel 3 x 3, padding 0, stride 2, one bias per filter.",
        "(a) Output shape after each layer. (b) Learned parameters per layer and in total. (c) Receptive field of one output neuron of two stacked stride-1 convolutions with kernels 5 and 3, ignoring pooling."], size=44),
      "Problem fourteen, convolution shapes and parameters. The input is an RGB image, sixty four by sixty four by three. Layer one: thirty two filters, kernel five by five, padding two, stride one, one bias per filter. Layer two: max pooling, two by two, stride two. Layer three: sixty four filters, kernel three by three, padding zero, stride two, one bias per filter. Give the output shape after each layer, the learned parameters, and the receptive field of two stacked stride one convolutions with kernels five and three, ignoring the pooling.",
      pause=10),
]

SCENES += derivation_steps("Problem 14(a): output shapes", [
    (r"\mathrm{out}=\left\lfloor\frac{n+2P-K}{S}\right\rfloor+1", "n = input size, P = padding, K = kernel, S = stride; the channels become the number of filters",
     "Part a. The output size of a convolution is the floor of n plus two P minus K, over S, plus one. N is the input size, P the padding, K the kernel size and S the stride. The number of channels becomes the number of filters."),
    (r"\mathrm{conv1:}\ \frac{64+4-5}{1}+1=64\ \Rightarrow\ 64\times 64\times 32", "padding 2 with kernel 5 keeps the size",
     "Layer one: sixty four plus four minus five is sixty three, plus one is sixty four. Padding two with kernel five keeps the size, and the thirty two filters give thirty two channels: sixty four by sixty four by thirty two."),
    (r"\mathrm{pool:}\ \frac{64-2}{2}+1=32\ \Rightarrow\ 32\times 32\times 32", "pooling halves height and width, keeps the channels",
     "Layer two, the pooling: sixty four minus two, over two, plus one is thirty two. Height and width are halved and the channels stay: thirty two by thirty two by thirty two."),
    (r"\mathrm{conv2:}\ \left\lfloor\frac{32-3}{2}\right\rfloor+1=\lfloor 14.5\rfloor+1=15\ \Rightarrow\ 15\times 15\times 64", "round DOWN: 14.5 -> 14",
     "Layer three: thirty two minus three is twenty nine, divided by two is fourteen point five, rounded down to fourteen, plus one is fifteen. The shape is fifteen by fifteen by sixty four. Notice the floor: the last column of the input is never used."),
], size=50, exam="2026 Moed A Q5 and B Q8")

SCENES += [
    S(p_conv(3),
      "Here is the whole pipeline with its shapes."),
]

SCENES += derivation_steps("Problem 14(b) and (c): parameters and receptive field", [
    (r"\mathrm{conv1:}\ (5\cdot 5\cdot 3+1)\cdot 32=76\cdot 32=2432", "each filter spans ALL 3 input channels (5 x 5 x 3 weights) plus 1 bias",
     "Part b. Each filter spans all the input channels. So one filter of layer one has five times five times three weights, which is seventy five, plus one bias, seventy six. Times thirty two filters: two thousand four hundred and thirty two."),
    (r"\mathrm{pool:}\ 0\ \mathrm{parameters}", "max-pooling is a fixed operation, nothing to learn",
     "Max pooling has no learned parameters. It is a fixed operation. Say so explicitly; it is worth a mark."),
    (r"\mathrm{conv2:}\ (3\cdot 3\cdot 32+1)\cdot 64=289\cdot 64=18496", "now the input has 32 channels",
     "Layer three: now the input has thirty two channels, so one filter has three times three times thirty two weights, which is two hundred and eighty eight, plus one bias, two hundred and eighty nine. Times sixty four filters: eighteen thousand four hundred and ninety six."),
    (r"\mathrm{total}=2432+0+18496=20928", "independent of the image size: weight sharing",
     "The total is twenty thousand nine hundred and twenty eight. It does not depend on the image size, because the same filters slide over the whole image."),
    (r"\mathrm{RF}=1+(5-1)+(3-1)=7", "stride-1 layers: each layer adds K - 1 pixels",
     "Part c. For stacked stride one convolutions, each layer adds its kernel size minus one to the receptive field. One plus four plus two is seven: one neuron at the output sees seven by seven pixels of the input. The lecturer's Moed B asks this with two kernels of size three, which gives five."),
], size=52, exam="2026 Moed B, Q8 (10 pts)")

SCENES += [
    S(bullets("What to remember", [
        "ERM = lowest EMPIRICAL risk; bias = best true risk; est. error = chosen minus best. PAC: n >= 2 ln(2m/delta)/eps^2; round up.",
        "VC dimension: one shattered set; every bigger set fails. kNN: squared distances, sort, vote. Anomaly: mean of K smallest.",
        "K-means: assign to nearest, update by MEAN. Split: WEIGHTED entropy.",
        "Vote error: binomial sum; helps only with better-than-chance, uncorrelated voters. GD: w <- w - alpha x gradient. Ridge: (X^T X + lambda I)^(-1) X^T y.",
        "p = sigma(z); BCE = -ln(prob of the true class); softmax keeps the argmax. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = harmonic mean.",
        "Backprop: + copies, * swaps, ReLU passes/blocks. Conv: floor((n+2P-K)/S)+1; (K*K*C_in+1)*M."]),
      "What to remember. Learning theory: ERM picks the lowest empirical risk; the PAC bounds with epsilon squared and epsilon, always round up; the VC dimension needs one shattered set and a failing labeling for every bigger set. Distance methods: kNN with squared distances, the anomaly score as the mean of the K smallest distances, K-means assigns to the nearest and updates by the mean, and a split is scored by the weighted entropy. Then the vote error as a binomial sum, gradient descent, and the ridge closed form with its identity matrix. The probability is the sigmoid of the score, BCE is minus the log of the probability of the true class, and softmax keeps the argmax; then precision, recall and F one. In backprop, plus copies, multiply swaps, the ReLU passes or blocks. And the convolution size formula and the parameter count.",
      chapter="Summary"),
    S(bullets("Answer from memory before the next video", [
        "1. Write the two PAC bounds and say what happens to n when epsilon is halved. State the VC dimension of |x| <= t and the impossible labeling.",
        "2. Write the ridge closed form and derive it in four lines. In the K-means update, what do you compute, and why does the objective not increase?",
        "3. Invent a convolution layer, compute its output size and parameters. Make up a 2 x 2 confusion matrix, compute precision, recall and F1, then lower the threshold and predict which way each moves."]),
      "Before you move on, close your notes and answer from memory. One: write the two PAC bounds and say what happens to n when epsilon is halved; then state the VC dimension of the class absolute value of x at most t, and the impossible labeling. Two: write the ridge closed form and derive it in four lines; and in the K-means update, say what you compute and why the objective does not increase. Three: invent a convolution layer and compute its output size and parameter count; then make up a two by two confusion matrix, compute precision, recall and F one, lower the threshold, and predict which way each moves. After that, try the real exam questions listed with this video, starting with the lecturer's two exams. Good luck."),
]

# ======================================================================
QUESTIONS = [{'q': 'True risks of three prophets: 0.12, 0.25, 0.40. On 10 games they made 3, 2, 5 mistakes. ERM picks the second prophet. Its estimation error '
       'is',
  'options': ['0.05', '0.13', '0.25', '0.12'],
  'answer': 1,
  'explain': 'Estimation error = true risk of the chosen prophet minus the best true risk = 0.25 - 0.12 = 0.13. Bias = 0.12, generalization gap = '
             '0.25 - 0.20 = 0.05.',
  'exam': True},
 {'q': 'A finite class has m = 500 hypotheses. With epsilon = 0.05 and delta = 0.01, the agnostic bound n >= 2 ln(2m/delta)/epsilon^2 gives about:',
  'options': ['216', '9,211', '36,842', '92,104'],
  'answer': 1,
  'explain': '2m/delta = 100000, ln = 11.513, 2 x 11.513 / 0.0025 = 9210.3, rounded up: 9211.',
  'exam': True},
 {'q': 'X = R, h_t(x) = +1 if |x| <= t else -1, t >= 0. What is the VC dimension?',
  'options': ['0', '1', '2', '3'],
  'answer': 1,
  'explain': 'One point is shattered (t big or small). For two points with |x1| <= |x2|, the labeling (-1, +1) is impossible. (Like 2026 Moed '
             'A Q1, shorter.)',
  'exam': True},
 {'q': 'In the K-means update step, the new centroid of a cluster is:',
  'options': ['the median of its points', 'the mean of its points', 'the point nearest to the old centroid', 'the farthest point'],
  'answer': 1,
  'explain': 'With squared Euclidean distance the mean minimizes the sum of squared distances. (2026 Moed B Q1: c1 = 2.5, c2 = 10.)',
  'exam': True},
 {'q': 'Two splits have the same accuracy. Which criterion can still separate them?',
  'options': ['Training time', 'Weighted entropy', 'Number of features', 'The k of kNN'],
  'answer': 1,
  'explain': 'The split with the lower weighted entropy (higher gain) is preferred, even if accuracy ties.',
  'exam': True},
 {'q': 'L(w) = (w1 - 3)^2 + 2 (w2 + 1)^2, w0 = (0,0), alpha = 0.1. After one GD step w1 equals',
  'options': ['(0.6, -0.4)', '(-0.6, 0.4)', '(0.6, 0.4)', '(3, -1)'],
  'answer': 0,
  'explain': 'Gradient (-6, 4); w1 = (0, 0) - 0.1 (-6, 4) = (0.6, -0.4); L = 6.48.',
  'exam': True},
 {'q': 'X = [[1,0],[0,1],[1,1]], y = (1,2,4), lambda = 1. The ridge solution w = (X^T X + I)^(-1) X^T y is',
  'options': ['(4/3, 7/3)', '(9/8, 13/8)', '(1, 2)', '(0.6, 0.77)'],
  'answer': 1,
  'explain': 'X^T X + I = [[3,1],[1,3]], det 8; X^T y = (5,6); w = (1/8)(15-6, -5+18) = (9/8, 13/8). (lambda = 0 gives (4/3, 7/3).)',
  'exam': True},
 {'q': 'w = (0.8, -1.5), b = 0.5, x = (2, 1). The probability of class 1 under logistic regression is about',
  'options': ['0.35', '0.50', '0.65', '0.85'],
  'answer': 2,
  'explain': 'z = 1.6 - 1.5 + 0.5 = 0.6, sigma(0.6) = 0.646. (Like 2026 Moed B, Q7.3.)',
  'exam': True},
 {'q': 'TP = 40, FP = 10, FN = 20, TN = 930. Recall is',
  'options': ['0.80', '0.67', '0.97', '0.73'],
  'answer': 1,
  'explain': 'Recall = 40/(40+20) = 0.667. Precision is 0.8, F1 0.727, accuracy 0.97. (Like 2026 Moed B, Q10.)',
  'exam': True},
 {'q': 'In the graph z = w1 x1 + w2 x2 + b, h = ReLU(z), o = v h, L = (o - y)^2 / 2 with x1=2, x2=-1, w1=1, w2=2, b=1, v=3, y=1, dL/dw1 equals',
  'options': ['6', '12', '-6', '2'],
  'answer': 1,
  'explain': 'o = 3, dL/do = 2, dL/dh = 6, ReLU passes (z = 1), dL/dz = 6, dL/dw1 = 6 x x1 = 12. (Like 2026 Moed A, Q4.)',
  'exam': True},
 {'q': 'Input 64x64x3, conv with 32 filters, K = 5, P = 2, S = 1, one bias per filter. How many learned parameters does this layer have?',
  'options': ['800', '2400', '2432', '2560'],
  'answer': 2,
  'explain': '(5 x 5 x 3 + 1) x 32 = 76 x 32 = 2432. (Like 2026 Moed A Q5b and Moed B Q8b.)',
  'exam': True},
 {'q': 'Derive the ridge closed form from L(w) = ||Xw - y||^2 + lambda ||w||^2.',
  'open': True,
  'explain': '(Like 2026 Moed B, Q11a, 6 points.) grad L = 2 X^T (Xw - y) + 2 lambda w = 0, so X^T X w + lambda w = X^T y, so (X^T X + lambda '
             'I) w = X^T y, so w = (X^T X + lambda I)^(-1) X^T y. The matrix is invertible for lambda > 0 because its eigenvalues are at least '
             'lambda.'},
 {'q': 'A conv layer maps 64 x 64 x 3 to 15 x 15 x 64 through the chain conv(K=5,P=2,S=1), max-pool(2,2), conv(K=3,P=0,S=2). Write the size formula '
       'and apply it to the last layer.',
  'open': True,
  'explain': 'out = floor((n + 2P - K)/S) + 1. Last layer: n = 32, so floor((32 - 3)/2) + 1 = floor(14.5) + 1 = 15. Round down.'},
 {'q': 'Compute the K-means objective before and after the update in problem 6 (points (1,1),(2,1),(4,3),(5,4),(1,2),(6,5); c1=(1,1), c2=(5,4)).',
  'open': True,
  'explain': 'Clusters {(1,1),(2,1),(1,2)} and {(4,3),(5,4),(6,5)}. Before: (0+1+1)+(2+0+2) = 6. New centroids (4/3,4/3) and (5,4): (2/9+5/9+5/9)+4 '
             '= 5.33. The next assignment is unchanged: converged.'}]

EXAM_FOCUS = ['PAC sample size: n >= 2 ln(2m/delta)/epsilon^2 (agnostic) and ln(m/delta)/epsilon (realizable): plug in, round up, say how n scales.',
 'VC dimension of a new simple class: one shattered set, then show every bigger set has an impossible labeling (The lecturer asks this in Moed A and B).',
 'kNN, anomaly score, K-means: small tables computed by hand; 2026 Moed B Q1 is a one-dimensional K-means step.',
 'Splitting by weighted entropy when accuracy ties.',
 'Hand calculations with small numbers: vote error, two GD steps, ridge closed form on a 3 x 2 matrix, sigmoid and BCE, precision/recall/F1, a small '
 'backprop graph, conv output size and parameters.',
 'Derivations the lecturer asked: ridge closed form (Moed B Q11a, 6 points) and the single-example SGD gradient (Q11c).',
 'Backprop rules: plus copies, multiply swaps, ReLU passes or blocks; conv: floor((n+2P-K)/S)+1, parameters (K*K*C_in+1)*M, pooling has none.',
 'Accuracy fails under imbalance; lower threshold raises recall and lowers precision; softmax keeps the argmax.']

EXAM_PRACTICE = ['2026 Moed B, Question 1: K-means step, 1D (exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed A, Question 1: VC dimension of unit squares (exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed A, Question 2: decision tree versus kNN, and k as a hyperparameter (exams/IML_2026_Moed_A.pdf)',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2024 Moed B, Question 4: kNN (exams/67577_2024_2_2_1.pdf)',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 1: VC dimension of arcs on the unit '
 'circle (exams/67577_2019_2_1_1.pdf)',
 '2026 Moed A, Question 4: backprop on a graph (exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed A, Question 5: 1D convolution and parameter count (exams/IML_2026_Moed_A.pdf); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed B, Question 7 (loss, argmax of logits, sigmoid), Question 8 (CNN shapes and parameters), Question 10 (precision, recall, F1) and '
 'Question 11 (ridge closed form) (exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed B, Question 13: gradient descent steps and '
 'true/false (exams/67577_2022_2_2_1.pdf)',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 2: ROC arithmetic with counted mistakes '
 '(exams/67577_2019_2_1_1.pdf)']

RECITATION_PRACTICE = ['Recitation 4, slides 18-26: VC dimension of stumps, intervals and rectangles, both directions.',
 'Recitations 4-5 (see the course notes): the K-means objective and update step, and the VC examples.',
 'Lecture 3 (week 3), slides 48-52: the entropy worked examples, redo them without looking.',
 'Lecture 1 (week 1): the worked PAC example with m = 10, epsilon = 0.1, delta = 0.05 (n = 1199); redo it, then change epsilon.',
 'Recitation 1 (math toolkit): gradients and the chain rule, redo the small examples before the backprop problem.',
 'Lecture 4 (week 4), the worked gradient-descent examples: two steps of GD in 2D, and the weight decay example.',
 'Lecture 5 (week 5): score to probability worked example (fever example), and the three-score softmax example.',
 'Lecture 7 (week 7): conv layer shape and parameter-count examples; invent your own and check.']

CHEATSHEET = ['PAC (finite class, m hypotheses): n >= 2 ln(2m/δ)/ε² ; realizable: n >= ln(m/δ)/ε ; round UP.',
 'Halve ε: n x 4 (agnostic). m x 10: only + 2 ln 10 / ε² (it sits in a log).',
 'VC dimension: exists a shattered set of size d, and for every set of d+1 some labeling fails.',
 '|x| <= t on R: VCdim 1 (pattern near -1, far +1 is impossible).',
 'kNN: squared distances, sort, majority vote; k = 1, 3, 5 can disagree; rescale features; pick k on validation.',
 'Anomaly score = mean distance to K nearest clean points; flag if above threshold (e.g. 99th percentile of normal scores).',
 'K-means: assign to nearest centroid, update = mean; objective never increases.',
 'Entropy H = -Σ p log2 p ; weighted entropy = Σ (n_child/n) H(child); gain = H(parent) - weighted.',
 'Majority vote of p independent voters with error e: P(wrong) = Σ_{k>p/2} C(p,k) e^k (1-e)^(p-k). p=5, e=0.3: 0.163.',
 'GD: w ← w − α ∇L(w). For a quadratic, each coordinate shrinks by (1 − α·curvature); converges iff |1 − α·curvature| < 1.',
 'Ridge: w = (XᵀX + λI)⁻¹ Xᵀy (from ∇ = 2Xᵀ(Xw−y) + 2λw = 0). Larger λ: smaller w, larger training error.',
 'Sigmoid σ(z) = 1/(1+e^−z); BCE = −[y ln p + (1−y) ln(1−p)]; softmax e^{z_k}/Σ e^{z_j}; argmax logits = argmax probabilities.',
 'Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 = 2PR/(P+R); lower threshold: recall ↑, precision usually ↓.',
 'Backprop: + copies the gradient; × gives each input upstream × the other input; ReLU passes if z>0 else 0; 1/x: −1/x².',
 'Conv output: floor((n + 2P − K)/S) + 1; parameters (K·K·C_in + 1)·M; pooling: 0 parameters; receptive field of stacked stride-1 convs: 1 + Σ(K−1).']

FLASHCARDS = [{'front': 'Agnostic PAC bound for a finite class with m hypotheses?', 'back': 'n >= 2 ln(2m/δ)/ε². With m=500, ε=0.05, δ=0.01: 9211.', 'exam': True},
 {'front': 'Bias, estimation error, generalization gap of the ERM prophet?',
  'back': 'Bias = best true risk in the class; estimation error = chosen true risk - best true risk; gap = chosen true risk - chosen empirical risk.',
  'exam': True},
 {'front': 'Realizable PAC bound?', 'back': 'n >= ln(m/δ)/ε: only 1/ε, not 1/ε². Same example: 217.', 'exam': False},
 {'front': 'What happens to n when ε is halved? When m grows tenfold?',
  'back': 'ε halved: n x 4. m x 10: only a small increase (m is inside the log).',
  'exam': False},
 {'front': 'VC dimension of h_t(x) = +1 iff |x| <= t on R?', 'back': '1. Any two points with |x1| <= |x2|: (-1, +1) is impossible.', 'exam': True},
 {'front': 'How do you prove VCdim = d?',
  'back': 'Exhibit one shattered set of size d; show that every set of size d+1 has a labeling no hypothesis produces.',
  'exam': True},
 {'front': 'Why can the kNN prediction change with k?',
  'back': 'Different neighbours enter the vote: k=1 uses the nearest only, bigger k smooths. Choose k on a validation set.',
  'exam': True},
 {'front': 'Why rescale features for kNN?',
  'back': 'A feature with huge numbers (e.g. mm) dominates the distance and the others are ignored.',
  'exam': False},
 {'front': 'Anomaly score by kNN?',
  'back': 'Mean distance to the K nearest clean data points; anomaly if above a threshold (e.g. 99th percentile of normal scores).',
  'exam': False},
 {'front': 'K-means update and objective?',
  'back': 'New centroid = mean of the cluster. Objective = sum of squared distances to the assigned centroid; it never increases.',
  'exam': True},
 {'front': 'Entropy of a 6 plus / 4 minus node?', 'back': '0.971 bits.', 'exam': False},
 {'front': 'Weighted entropy of a split?',
  'back': 'Σ (n_child/n) H(child). Choose the split with the lowest value (highest gain). It can differ from accuracy.',
  'exam': True},
 {'front': 'Majority vote of 5 independent classifiers, each wrong w.p. 0.3: error?',
  'back': 'P(at least 3 wrong) = 0.1323 + 0.02835 + 0.00243 = 0.163. Identical voters: stay at 0.3.',
  'exam': False},
 {'front': 'When does an ensemble NOT help?',
  'back': 'A perfect prophet exists, voters have no predictive power (or are worse than chance), or they are perfectly correlated.',
  'exam': True},
 {'front': 'GD step on L = (w1-3)^2 + 2(w2+1)^2 from (0,0), alpha = 0.1?',
  'back': 'Gradient (-6, 4); w1 = (0.6, -0.4); L: 11 -> 6.48 -> 3.946. Converges iff 0 < alpha < 0.5.',
  'exam': False},
 {'front': 'Derive the ridge closed form (2026 Moed B Q11a).',
  'back': 'grad = 2X^T(Xw-y) + 2 lambda w = 0 -> (X^T X + lambda I) w = X^T y -> w = (X^T X + lambda I)^-1 X^T y. Do not forget I.',
  'exam': True},
 {'front': 'Why is X^T X + lambda I always invertible (lambda > 0)?',
  'back': 'X^T X is positive semidefinite; adding lambda I makes every eigenvalue >= lambda > 0.',
  'exam': True},
 {'front': 'Why is the ridge closed form a problem with millions of features, and what is the alternative?',
  'back': 'Inverting a d x d matrix costs O(d^3) time and O(d^2) memory. SGD costs O(d) per step.',
  'exam': True},
 {'front': 'w = (0.8, -1.5), b = 0.5, x = (2, 1): probability and BCE?',
  'back': 'z = 0.6, p = 0.646; loss 0.437 if y = 1, 1.037 if y = 0.',
  'exam': False},
 {'front': 'Can you compute accuracy from the logits without the softmax?',
  'back': 'Yes: softmax is monotonic, so the largest logit is the largest probability. (2026 Moed B Q7.2.)',
  'exam': True},
 {'front': 'TP=40, FP=10, FN=20, TN=930: precision, recall, F1, accuracy?',
  'back': '0.8, 0.667, 0.727, 0.97. Always-healthy: accuracy 0.94, recall 0.',
  'exam': True},
 {'front': 'Effect of lowering the classification threshold?',
  'back': 'More positives: recall up (or equal), precision generally down. (2026 Moed B Q10c.)',
  'exam': True},
 {'front': 'Backprop gate rules?',
  'back': 'Plus copies the upstream gradient to both inputs; multiply gives each input upstream x the other input; ReLU passes if z>0 else blocks; '
          '1/x gives -1/x^2.',
  'exam': True},
 {'front': 'Conv output size and parameter count?',
  'back': 'out = floor((n+2P-K)/S)+1; params = (K*K*C_in + 1) * M; pooling has 0 parameters; receptive field of stride-1 stack = 1 + sum(K-1).',
  'exam': True}]

