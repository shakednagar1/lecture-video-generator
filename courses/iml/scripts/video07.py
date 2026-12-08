from engine import *
import math
from PIL import Image, ImageDraw

L3 = "Lecturs/iml_2026_27_week03_student.pdf"
R4 = "Recitations/Recitation 4 - Decision trees, VC dimensions.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"


VIDEO = {
    "id": "v07-decision-trees",
    "number": 7,
    "lecture": 3,
    "lecture_title": "VC dimension and decision trees",
    "title": "Decision trees: entropy, Gini and depth",
    "subtitle": "Axis-aligned rules and trees, greedy learning, why accuracy is too greedy, surprise and entropy, growing a tree by hand, the Gini impurity, reading a real tree, depth, Exercise 2, and the lecturer's tree-versus-kNN exam question",
    "source": "Week 3, slides 39-57, plus Gini, class strength and exam practice from Recitation 4, Exercise 2 and the exams",
    "recitation": "Recitation 4, slides 27-42; Exercise 2, Part 6",
}

S = Scene
C1, C0 = CYAN, PINK          # label 1 = sick (cyan filled), label 0 = healthy (pink ring): same as video 6

# ======================================================================
# generic helpers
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

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

KINDS = {"q": (PALE_PU, PURPLE, PURPLE), "h": (PALE_TE, TEAL, TEAL), "s": (PALE_RE, PINK, PINK),
         "n": (CARD, EDGE, INK), "o": (PALE_OR, ORANGE, ORANGE), "g": (PALE_GR, GREEN, GREEN)}

def tnode(d, c, text, w=340, h=84, kind="q", size=34):
    x, y = c
    fill, out, col = KINDS[kind]
    box(d, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), text, fill=fill, outline=out, size=size, color=col, bold=True, radius=16)

def edge(d, a, b, label=None, color=GREY, width=4, dx=0, dy=0, fs=30):
    d.line([a, b], fill=color, width=width)
    if label:
        center_text(d, (a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, label, fs, color, True)

def plane(d, x0, y0, x1, y1, xr, yr, xt, yt, xl=None, yl=None, fs=24):
    """Axes box; returns the mappers (x value -> pixel, y value -> pixel)."""
    d.line([(x0, y1), (x1, y1)], fill=GREY, width=3)
    d.line([(x0, y0), (x0, y1)], fill=GREY, width=3)
    mx = lambda v: x0 + (v - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)
    my = lambda v: y1 - (v - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)
    for t in xt:
        d.line([(mx(t), y1), (mx(t), y1 + 8)], fill=GREY, width=3)
        center_text(d, mx(t), y1 + 28, f"{t:g}", fs, GREY)
    for t in yt:
        d.line([(x0 - 8, my(t)), (x0, my(t))], fill=GREY, width=3)
        center_text(d, x0 - 30, my(t), f"{t:g}", fs, GREY)
    if xl: center_text(d, (x0 + x1) / 2, y1 + 66, xl, fs + 2, GREY)
    if yl: d.text((x0 - 10, y0 - 40), yl, font=font(fs + 2), fill=GREY)
    return mx, my

def counts_row(d, x, y, nh, ns, r=13, gap=31, maxcols=12):
    """Small dots: nh healthy (pink ring) then ns sick (cyan filled), wrapped in rows."""
    items = [0] * nh + [1] * ns
    for i, l in enumerate(items):
        cx = x + (i % maxcols) * gap
        cy = y + (i // maxcols) * gap
        if l == 1: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C1, outline=C1)
        else: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BG, outline=C0, width=3)

def legend_hs(d, x=100, y=172):
    d.ellipse([x, y - 13, x + 26, y + 13], fill=BG, outline=C0, width=4); d.text((x + 38, y - 16), "healthy (class 0)", font=font(26), fill=INK)
    d.ellipse([x + 330, y - 13, x + 356, y + 13], fill=C1, outline=C1); d.text((x + 368, y - 16), "sick (class 1)", font=font(26), fill=INK)

def lines_block(d, x, y, rows, maxw=760, gap=14):
    """rows: list of (text, colour, size, bold)."""
    for t, c, s, b in rows:
        y = text_block(d, (x, y), t, s, c, bold=b, maxw=maxw) + gap
    return y

# the nine patients of the lecture's worked example: (label, temperature, coughs per minute)
PTS9 = [(0, 36.5, 22), (0, 37.0, 14), (0, 37.2, 13), (0, 37.5, 8), (0, 38.5, 3), (0, 39.5, 6),
        (1, 38.2, 15), (1, 39.0, 12), (1, 40.0, 20)]

# ======================================================================
# diagrams: where we are, recap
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
        center_text(d, 200 + (1720 - 200) * 2 / 6, 220, "we are here: week 3", 28, ORANGE, True)
        cards = [("Weeks 1-2", "Prophets, risk, ERM, PAC. Distance methods: kNN and K-means.", CYAN),
                 ("Video 6", "One threshold: the decision stump. Shattering and the VC dimension.", TEAL),
                 ("This video", "Stack many stumps into a decision tree. Which question first? Entropy and Gini decide.", ORANGE)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_stump_recap(step):
    def p(d, im):
        legend_hs(d)
        xs = lambda t: 260 + (t - 35.5) / 4.5 * 1400
        y = 560
        d.line([(200, y), (1720, y)], fill=DIM, width=3)
        for t, l in [(36, 0), (36.5, 0), (37, 0), (37.5, 0), (38, 1), (38.5, 1), (39, 1), (39.5, 1)]:
            dot(d, (xs(t), y), l, 20, 24)
            center_text(d, xs(t), y + 50, f"{t:g}", 26, GREY)
        center_text(d, 960, y + 110, "temperature of 8 patients (degrees Celsius)", 28, GREY)
        if step >= 1:
            dashed(d, (xs(37.75), y - 150), (xs(37.75), y + 20), ORANGE, 5)
            center_text(d, xs(37.75), y - 180, "threshold 37.75", 32, ORANGE, True)
            tnode(d, (960, 290), "temperature < 37.75 ?", 520, 84, "q", 36)
            tnode(d, (620, 400), "yes: healthy", 300, 70, "h", 32); tnode(d, (1300, 400), "no: sick", 300, 70, "s", 32)
            edge(d, (860, 332), (700, 365), None, TEAL); edge(d, (1060, 332), (1230, 365), None, PINK)
        if step >= 2:
            caption_box(d, "A stump is a tree with ONE question. A decision tree stacks many questions.")
    return p

def p_logs(step):
    def p(d, im):
        rows = [(r"\log_2 8 = 3", "log base 2 asks: how many times must I double 1 to reach 8?  2 x 2 x 2 = 8, so 3."),
                (r"\log_2 1 = 0", "no doubling is needed to reach 1."),
                (r"\log_2\frac{1}{p} = -\log_2 p", "a minus sign flips a fraction inside the log."),
                (r"\log_2\frac{4}{3} = \log_2 4 - \log_2 3 = 2 - 1.585 = 0.415", "the log of a ratio is a difference of logs.")]
        y = 200
        for i, (fx, cm) in enumerate(rows[:step]):
            b = formula(im, (140, y), fx, 64, maxw=1500)
            text_block(d, (140, b[3] + 8), cm, 32, CYAN, maxw=1600)
            y = b[3] + 100
    return p

def p_twenty(step):
    def p(d, im):
        qs = [("Fever above 38?", "q"), ("Coughing a lot?", "q"), ("Short of breath?", "q")]
        n = min(step, 3)
        for i, (t, k) in enumerate(qs[:n]):
            x = 120 + i * 560
            tnode(d, (x + 220, 400), t, 440, 110, k, 38)
            if i < n - 1: arrow(d, (x + 445, 400), (x + 555, 400), ORANGE, 5, 16, label="yes / no", label_size=26, label_offset=(0, -50))
        if step >= 4:
            tnode(d, (1340, 640), "Diagnosis: sick", 520, 100, "s", 44)
            arrow(d, (1340, 458), (1340, 585), PINK, 5, 16)
    return p

# ======================================================================
# diagrams: rectangles and trees
# ======================================================================
def p_tp(step):
    """Plane + tree of lecture slide 41 on the 9 patients. step 1: first cut, 2: second cut, 3: labels, 4: a new patient."""
    def p(d, im):
        legend_hs(d)
        mx, my = plane(d, 130, 240, 830, 860, (35, 41), (0, 25), [36, 37, 38, 39, 40], [0, 10, 20], "temperature (C)", "coughs per minute")
        if step >= 3:
            d.rectangle([mx(35), my(25), mx(38), my(0)], fill=PALE_TE)
            d.rectangle([mx(38), my(25), mx(41), my(10)], fill=PALE_RE)
            d.rectangle([mx(38), my(10), mx(41), my(0)], fill=PALE_TE)
            center_text(d, (mx(35) + mx(38)) / 2, my(12), "healthy", 30, TEAL, True)
            center_text(d, (mx(38) + mx(41)) / 2, my(17.5), "sick", 30, PINK, True)
            center_text(d, (mx(38) + mx(41)) / 2, my(4.5), "healthy", 30, TEAL, True)
        if step >= 1: d.line([(mx(38), my(25)), (mx(38), my(0))], fill=ORANGE, width=5)
        if step >= 2: d.line([(mx(38), my(10)), (mx(41), my(10))], fill=ORANGE, width=5)
        for l, t, c in PTS9: dot(d, (mx(t), my(c)), l, 15, 18)
        pc = ORANGE
        if step >= 1:
            tnode(d, (1340, 290), "Temperature < 38 ?", 400, 84, "q", 34)
            edge(d, (1260, 332), (1150, 460), "yes", GREY, dx=-40)
            edge(d, (1420, 332), (1540, 460), "no", ORANGE if step >= 4 else GREY, dx=40)
            tnode(d, (1130, 500), "left part" if step < 3 else "Healthy", 240, 76, "n" if step < 3 else "h", 34)
            tnode(d, (1560, 500), "right part" if step < 2 else "Coughs < 10 ?", 340, 84, "n" if step < 2 else "q", 34)
        if step >= 3:
            edge(d, (1500, 542), (1420, 687), "yes", GREY, dx=-40); edge(d, (1620, 542), (1700, 687), "no", ORANGE if step >= 4 else GREY, dx=40)
            tnode(d, (1400, 725), "Healthy", 240, 76, "h", 36); tnode(d, (1720, 725), "Sick", 240, 76, "s", 36)
        if step >= 4:
            sx, sy = mx(39.2), my(14)
            d.polygon([(sx, sy - 24), (sx + 20, sy), (sx, sy + 24), (sx - 20, sy)], fill=ORANGE, outline=INK)
            d.text((sx + 26, sy - 14), "new", font=font(26, True), fill=ORANGE)
            center_text(d, 1340, 830, "new patient: 39.2 C, 14 coughs: no, then no: SICK", 30, ORANGE, True, maxw=900)
            d.rounded_rectangle([1590, 692, 1850, 758], radius=14, outline=ORANGE, width=5)
    return p

def p_bias(step):
    def p(d, im):
        # left: good bias
        d.text((100, 190), "Good fit for boxes", font=font(40, True), fill=GREEN)
        mx, my = plane(d, 140, 270, 860, 840, (35, 41), (0, 30), [36, 38, 40], [0, 10, 20, 30], "temperature", None, 22)
        d.rectangle([mx(35), my(30), mx(41), my(0)], fill=PALE_TE)
        d.rectangle([mx(38.5), my(30), mx(41), my(12)], fill=PALE_RE, outline=ORANGE, width=4)
        center_text(d, mx(39.75), my(21), "sick", 32, PINK, True)
        center_text(d, mx(37), my(15), "healthy", 32, TEAL, True)
        caption = "the boundary IS a rectangle"
        center_text(d, 500, 958, caption, 30, GREEN)
        if step >= 1:
            d.text((1010, 190), "Poor fit for boxes", font=font(40, True), fill=RED)
            mx2, my2 = plane(d, 1050, 270, 1770, 840, (35, 41), (0, 30), [36, 38, 40], [0, 10, 20, 30], "temperature", None, 22)
            d.rectangle([mx2(35), my2(30), mx2(41), my2(0)], fill=PALE_TE)
            d.polygon([(mx2(35), my2(30)), (mx2(41), my2(30)), (mx2(41), my2(0))], fill=PALE_RE)
            d.line([(mx2(35), my2(30)), (mx2(41), my2(0))], fill=PINK, width=4)
            center_text(d, mx2(36.4), my2(8), "healthy", 32, TEAL, True)
            center_text(d, mx2(39.6), my2(22), "sick", 32, PINK, True)
        if step >= 2:
            n = 6
            for k in range(n):
                xa = 35 + k * 6 / n; xb = 35 + (k + 1) * 6 / n
                ytop = 30 - (k) * 30 / n
                ytop2 = 30 - (k + 1) * 30 / n
                d.rectangle([mx2(xa), my2(30), mx2(xb), my2(ytop2)], outline=ORANGE, width=3)
            center_text(d, 1410, 958, "a diagonal needs a staircase of many boxes", 30, ORANGE)
    return p

def p_vocab(step):
    def p(d, im):
        xs = lambda lev, i: 120 + (i + 0.5) * (1680 / 2 ** lev)
        ys = [250, 430, 610, 790]
        for lev in range(3):
            for i in range(2 ** lev):
                for j in (0, 1):
                    c = 2 * i + j
                    d.line([(xs(lev, i), ys[lev] + 28), (xs(lev + 1, c), ys[lev + 1] - 28)], fill=GREY, width=3)
        for lev in range(4):
            for i in range(2 ** lev):
                leaf = lev == 3
                r = 26 if lev < 3 else 22
                if step >= 1 and leaf:
                    circle(d, (xs(lev, i), ys[lev]), r, PALE_GR, GREEN, 3)
                elif step >= 1 and lev == 0:
                    circle(d, (xs(lev, i), ys[lev]), r, PALE_OR, ORANGE, 4)
                else:
                    circle(d, (xs(lev, i), ys[lev]), r, PALE_PU, PURPLE, 3)
        if step >= 1:
            d.text((260, 232), "root: where every sample starts", font=font(30, True), fill=ORANGE)
            text_block(d, (150, 372), "internal node: one stump (a question)", 30, PURPLE, True, maxw=330)
            d.text((120, 855), "leaf: a final label for the box", font=font(30, True), fill=GREEN)
        if step >= 2:
            for lev in range(4):
                d.text((20, ys[lev] - 16), f"depth {lev}", font=font(26), fill=GREY)
            box(d, (900, 880, 1800, 990), "depth D, 2 children each: at most 2^D leaves", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_invalid(step):
    X0, Y0, S = 640, 200, 700
    px = lambda a: X0 + a * S
    py = lambda b: Y0 + (1 - b) * S
    def p(d, im):
        d.rectangle([px(0), py(1), px(1), py(0)], outline=GREY, width=4)
        if step >= 2:
            d.polygon([(px(.5), py(.4)), (px(1), py(.4)), (px(1), py(1)), (px(.7), py(1)), (px(.7), py(.6)), (px(.5), py(.6))], fill=PALE_RE)
        segs = [((0, .4), (1, .4)), ((0, .6), (.7, .6)), ((.7, .6), (.7, 1)), ((.5, .4), (.5, .6)), ((.3, 0), (.3, .4))]
        cols = [GREEN, ORANGE, ORANGE, ORANGE, GREEN] if step >= 1 else [GREY] * 5
        shown = segs
        for (a, b), c in zip(shown, cols):
            d.line([(px(a[0]), py(a[1])), (px(b[0]), py(b[1]))], fill=c, width=6)
        if step >= 2:
            d.line([(px(.5), py(.4)), (px(1), py(.4)), (px(1), py(1)), (px(.7), py(1)), (px(.7), py(.6)), (px(.5), py(.6)), (px(.5), py(.4))], fill=RED, width=6)
            center_text(d, px(.84), py(.5), "L-shape", 32, RED, True)
        if step >= 1:
            text_block(d, (100, 280), "green: cuts that go all the way across their box", 30, GREEN, maxw=480)
            text_block(d, (100, 400), "orange: cuts that stop halfway, no single cut spans the whole upper box", 30, ORANGE, maxw=480)
        if step >= 2:
            text_block(d, (100, 520), "one region is L-shaped: a tree can only make rectangles", 32, RED, True, maxw=480)
        if step == 0:
            text_block(d, (100, 280), "A partition that the recitation calls INVALID.", 34, INK, maxw=480)
    return p

# ======================================================================
# diagrams: greedy learning
# ======================================================================
def p_proc(step):
    def p(d, im):
        legend_hs(d)
        box(d, (560, 230, 1360, 400), "", fill=CARD, outline=PURPLE, width=4)
        d.text((590, 245), "samples that reached this node", font=font(30, True), fill=PURPLE)
        counts_row(d, 600, 320, 4, 4, 15, 34, 8)
        counts_row(d, 600, 354, 0, 0)
        if step >= 1:
            tnode(d, (960, 480), "pick a (feature, threshold) rule", 600, 80, "o", 32)
            arrow(d, (960, 405), (960, 438), ORANGE, 4, 14)
            box(d, (260, 600, 900, 760), "", fill=CARD, outline=TEAL, width=3)
            counts_row(d, 300, 700, 4, 0, 15, 34, 8)
            box(d, (1020, 600, 1660, 760), "", fill=CARD, outline=CYAN, width=3)
            counts_row(d, 1060, 700, 0, 4, 15, 34, 8)
            d.text((300, 615), "left child", font=font(28, True), fill=TEAL); d.text((1060, 615), "right child", font=font(28, True), fill=CYAN)
            arrow(d, (860, 522), (600, 596), GREY, 4, 14); arrow(d, (1060, 522), (1320, 596), GREY, 4, 14)
        if step >= 2:
            tnode(d, (580, 850), "leaf: predict healthy (majority)", 560, 80, "h", 30)
            tnode(d, (1340, 850), "leaf: predict sick (majority)", 560, 80, "s", 30)
            arrow(d, (580, 764), (580, 808), TEAL, 4, 14); arrow(d, (1340, 764), (1340, 808), PINK, 4, 14)
    return p

ACC_ROWS = [(36, "0/0", "4/8", 4), (36.5, "1/1", "4/7", 5), (37, "2/2", "4/6", 6), (37.5, "3/3", "4/5", 7),
            (38, "4/4", "4/4", 8), (38.5, "4/5", "3/3", 7), (39, "4/6", "2/2", 6), (39.5, "4/7", "1/1", 5)]

def p_acc(nrows, intro=False):
    def p(d, im):
        xs = lambda i: 240 + i * 205
        for i, (t, l) in enumerate([(36, 0), (36.5, 0), (37, 0), (37.5, 0), (38, 1), (38.5, 1), (39, 1), (39.5, 1)]):
            dot(d, (xs(i), 215), l, 20, 24)
            center_text(d, xs(i), 258, f"{t:g}", 24, GREY)
        cx = [250, 720, 1190, 1560]
        hdr = ["threshold t", "left child (x < t)", "right child (x >= t)", "correct / 8"]
        for x, h in zip(cx, hdr): center_text(d, x, 320, h, 30, CYAN, True)
        d.line([(100, 346), (W - 100, 346)], fill=DIM, width=2)
        for i, (t, a1, a2, tot) in enumerate(ACC_ROWS[:nrows]):
            y = 388 + i * 66
            best = tot == 8
            if best: d.rounded_rectangle([100, y - 28, W - 100, y + 30], radius=12, fill=PALE_GR, outline=GREEN, width=3)
            col = GREEN if best else INK
            for x, s in zip(cx, [f"{t:g}", a1, a2, f"{tot}/8"]): center_text(d, x, y, s, 34, col, best)
        if nrows == 0:
            center_text(d, 960, 600, "each patient: temperature, label (0 healthy, 1 sick)", 34, GREY)
    return p

FACES = {"top_pos": [(.12, .12), (.45, .07), (.82, .14), (.88, .42), (.12, .45), (.17, .62), (.8, .62)],
         "neg": [(.42, .36), (.56, .42), (.48, .53)],
         "mid_pos": [(.13, .78), (.4, .80), (.62, .82), (.87, .77)], "low_pos": [(.5, .95)]}
A_Y, B_Y = .70, .88

def p_faces(showA=False, showB=False, right=None, band=None):
    X0, Y0, S = 140, 215, 700
    px = lambda a: X0 + a * S
    py = lambda b: Y0 + b * S
    def p(d, im):
        box(d, (X0, Y0, X0 + S, Y0 + S), "", fill=PALE_TE, outline=EDGE, width=3)
        if band == "A":
            d.rectangle([X0 + 3, py(A_Y), X0 + S - 3, Y0 + S - 3], fill=PALE_GR)
        if band == "B":
            d.rectangle([X0 + 3, py(B_Y), X0 + S - 3, Y0 + S - 3], fill=PALE_GR)
        d.rounded_rectangle([px(.3), py(.27), px(.68), py(.62)], radius=18, fill=CARD, outline=EDGE, width=2)
        for q in FACES["top_pos"] + FACES["mid_pos"] + FACES["low_pos"]:
            circle(d, (px(q[0]), py(q[1])), 24, PALE_GR, GREEN, 3); center_text(d, px(q[0]), py(q[1]) - 1, "+", 34, GREEN, True)
        for q in FACES["neg"]:
            circle(d, (px(q[0]), py(q[1])), 24, PALE_OR, ORANGE, 3); center_text(d, px(q[0]), py(q[1]) - 2, "-", 38, ORANGE, True)
        if showA:
            d.line([(X0, py(A_Y)), (X0 + S, py(A_Y))], fill=INK, width=6); d.text((X0 - 44, py(A_Y) - 20), "A", font=font(38, True), fill=INK)
        if showB:
            d.line([(X0, py(B_Y)), (X0 + S, py(B_Y))], fill=INK, width=6); d.text((X0 - 44, py(B_Y) - 20), "B", font=font(38, True), fill=INK)
        if right: lines_block(d, 930, 230, right, maxw=900)
    return p

# ======================================================================
# diagrams: surprise and entropy
# ======================================================================
def H2(ps):
    return -sum(p * math.log2(p) for p in ps if p > 0)

def p_surprise(nrows):
    rows = [("the sun rises", "p = 1", 1.0, "0 bits: no surprise"),
            ("a fair coin lands heads", "p = 1/2", .5, "1 bit"),
            ("rolling a 3 on a four-sided die", "p = 1/4", .25, "2 bits"),
            ("one particular card from 8", "p = 1/8", .125, "3 bits"),
            ("a very rare event", "p near 0", 0.001, "huge")]
    def p(d, im):
        center_text(d, 420, 215, "event", 30, CYAN, True); center_text(d, 1020, 215, "probability", 30, CYAN, True)
        center_text(d, 1500, 215, "surprise = log2 of 1/p", 30, CYAN, True)
        d.line([(100, 245), (W - 100, 245)], fill=DIM, width=2)
        for i, (ev, ps, pv, sp) in enumerate(rows[:nrows]):
            y = 320 + i * 120
            text_block(d, (110, y - 22), ev, 32, INK, maxw=620)
            center_text(d, 1020, y, ps, 34, ORANGE, True)
            s = math.log2(1 / pv)
            w = min(s, 6) * 70
            d.rectangle([1260, y - 20, 1260 + max(w, 3), y + 20], fill=(PALE_GR if s == 0 else PALE_PU), outline=(GREEN if s == 0 else PURPLE), width=3)
            d.text((1260 + max(w, 3) + 14, y - 20), sp, font=font(30, True), fill=INK)
    return p

def p_curve(step):
    def p(d, im):
        mx, my = plane(d, 200, 240, 1180, 860, (0, 1), (0, 1.05), [0, .25, .5, .75, 1], [0, .5, 1], "p = fraction of positive samples in the node", "entropy H (bits)")
        pts = [(i / 200, H2([i / 200, 1 - i / 200])) for i in range(0, 201)]
        d.line([(mx(a), my(b)) for a, b in pts], fill=CYAN, width=6)
        marks = [(.5, "p = 1/2: 1 bit", ORANGE, (0, -40)), (.75, "p = 3/4: 0.811", GREEN, (150, -30)), (.8, "p = 12/15: 0.722", PINK, (180, 20)),
                 (1, "p = 1: 0", TEAL, (-80, -40)), (0, "p = 0: 0", TEAL, (80, -40))]
        for i, (pv, lab, col, off) in enumerate(marks):
            if i < step:
                v = H2([pv, 1 - pv])
                d.ellipse([mx(pv) - 11, my(v) - 11, mx(pv) + 11, my(v) + 11], fill=col, outline=INK, width=2)
                center_text(d, mx(pv) + off[0], my(v) + off[1], lab, 28, col, True)
        if step >= 5:
            text_block(d, (1250, 640), "An arch: zero at both ends (pure nodes), highest in the middle (a 50-50 mix).", 36, INK, maxw=580)
    return p

def p_nodes(step):
    cases = [(0, 8, "pure: 8 sick", "H = 0 bits", GREEN), (2, 6, "6 sick, 2 healthy", "H = 0.811 bits", ORANGE), (4, 4, "4 sick, 4 healthy", "H = 1 bit", RED)]
    def p(d, im):
        legend_hs(d)
        for i, (nh, ns, t, h, c) in enumerate(cases[:step]):
            x = 110 + i * 600
            box(d, (x, 260, x + 560, 700), "", fill=CARD, outline=c, width=4)
            d.text((x + 28, 280), t, font=font(36, True), fill=INK)
            counts_row(d, x + 50, 400, nh, ns, 17, 46, 8)
            center_text(d, x + 280, 600, h, 44, c, True)
        if step >= 3:
            center_text(d, 960, 800, "the more mixed the node, the higher the entropy", 40, GREY)
    return p

def p_xor(step):
    def p(d, im):
        legend_hs(d)
        mx, my = plane(d, 200, 260, 800, 800, (-.2, 1.2), (-.2, 1.2), [0, 1], [0, 1], "x1", "x2")
        for (a, b, l) in [(0, 0, 0), (1, 1, 0), (0, 1, 1), (1, 0, 1)]: dot(d, (mx(a), my(b)), l, 24, 26)
        if step >= 1:
            dashed(d, (mx(.5), my(1.2)), (mx(.5), my(-.2)), ORANGE, 5)
            center_text(d, mx(.5), my(1.2) - 20, "split x1 < 0.5", 28, ORANGE, True)
        rows = [("Parent: 2 healthy, 2 sick", INK, 38, True), ("H = 1 bit", ORANGE, 40, True)]
        if step >= 1:
            rows += [("Left child {(0,0),(0,1)}: one of each, H = 1", GREY, 34, False),
                     ("Right child {(1,1),(1,0)}: one of each, H = 1", GREY, 34, False),
                     ("Weighted: 2/4 x 1 + 2/4 x 1 = 1 bit", INK, 36, True)]
        if step >= 2:
            rows += [("1 is not less than 1: no split lowers the entropy, and the algorithm refuses to split.", RED, 36, True)]
        lines_block(d, 900, 280, rows, maxw=900)
    return p

# ======================================================================
# ======================================================================
# painters specific to part b
# ======================================================================
def plane9(d, im, lines=(), shade=False):
    mx, my = plane(d, 130, 240, 830, 860, (35, 41), (0, 25), [36, 37, 38, 39, 40], [0, 10, 20], "temperature (C)", "coughs per minute")
    for ln in lines:
        if ln == "T": d.line([(mx(38), my(25)), (mx(38), my(0))], fill=ORANGE, width=5)
        if ln == "C": d.line([(mx(38), my(10)), (mx(41), my(10))], fill=ORANGE, width=5)
        if ln == "C_all": d.line([(mx(35), my(10)), (mx(41), my(10))], fill=ORANGE, width=5)
    if shade:
        d.rectangle([mx(35), my(25), mx(38), my(0)], fill=PALE_TE)
        d.rectangle([mx(38), my(25), mx(41), my(10)], fill=PALE_RE)
        d.rectangle([mx(38), my(10), mx(41), my(0)], fill=PALE_TE)
        for ln in lines: pass
        d.line([(mx(38), my(25)), (mx(38), my(0))], fill=ORANGE, width=5)
        d.line([(mx(38), my(10)), (mx(41), my(10))], fill=ORANGE, width=5)
    for l, t, c in PTS9: dot(d, (mx(t), my(c)), l, 15, 18)
    return mx, my

def p_data9(step):
    def p(d, im):
        legend_hs(d)
        plane9(d, im)
        rows = [("healthy", PTS9[:6]), ("sick", PTS9[6:])]
        d.text((930, 210), "temperature, coughs per minute", font=font(30, True), fill=CYAN)
        y = 262
        for name, lst in rows:
            col = TEAL if name == "healthy" else PINK
            d.text((930, y), f"{len(lst)} {name}:", font=font(32, True), fill=col); y += 48
            for l, t, c in lst:
                d.text((960, y), f"({t:g}, {c})", font=font(32), fill=INK); y += 44
            y += 14
        if step >= 1:
            center_text(d, 1560, 470, "6 healthy + 3 sick = 9", 40, ORANGE, True, maxw=500)
    return p

def p_split9(which, step):
    """which 1: temperature < 38; which 2: coughs < 10. step 1: counts, 2: entropies, 3: weighted score."""
    def p(d, im):
        legend_hs(d)
        plane9(d, im, ["T"] if which == 1 else ["C_all"])
        if which == 1:
            q, lt, rt = "Temperature < 38 ?", ("left: x < 38", 4, 0, "0", "4/9"), ("right: x >= 38", 2, 3, "0.971", "5/9")
            score = "4/9 x 0 + 5/9 x 0.971 = 0.539"
        else:
            q, lt, rt = "Coughs < 10 ?", ("below 10 coughs", 3, 0, "0", "3/9"), ("10 or more", 3, 3, "1", "6/9")
            score = "3/9 x 0 + 6/9 x 1 = 0.667"
        tnode(d, (1340, 290), q, 420, 84, "q", 34)
        for (lab, nh, ns, h, w), cx in [(lt, 1110), (rt, 1570)]:
            if step >= 0:
                edge(d, (1340 + (cx - 1340) * 0.3, 334), (cx, 440), None, GREY)
                box(d, (cx - 210, 440, cx + 210, 700), "", fill=CARD, outline=EDGE, width=3)
                d.text((cx - 190, 452), lab, font=font(30, True), fill=INK)
                counts_row(d, cx - 170, 520, nh, ns, 15, 34, 10)
                d.text((cx - 190, 580), f"{nh} healthy, {ns} sick", font=font(28), fill=GREY)
                if step >= 2:
                    d.text((cx - 190, 620), f"H = {h} bits", font=font(34, True), fill=ORANGE)
                if step >= 3:
                    d.text((cx - 190, 660), f"weight = {w}", font=font(30), fill=CYAN)
        if step >= 3:
            box(d, (900, 760, 1800, 860), "weighted entropy = " + score, fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_drop(step):
    bars = [("root node (all 9 patients)", 0.918, CYAN), ("first split: coughs < 10", 0.667, DIM),
            ("first split: temperature < 38", 0.539, GREEN), ("then coughs < 10 on the right", 0.0, GREEN)]
    def p(d, im):
        text_block(d, (100, 170), "Weighted entropy of the tree so far (bits). Lower is better.", 36, INK, True)
        for i, (lab, v, c) in enumerate(bars[:step]):
            y = 300 + i * 150
            text_block(d, (100, y + 14), lab, 34, INK, maxw=620)
            w = v / 0.918 * 800
            d.rectangle([760, y, 760 + max(w, 4), y + 80], fill=(PALE_GR if c == GREEN else CARD), outline=c, width=4)
            d.text((760 + max(w, 4) + 20, y + 14), f"{v:.3f}" if v else "0", font=font(40, True), fill=c)
        if step >= 4:
            caption_box(d, "Every split lowered the weighted entropy: 0.918, then 0.539, then 0. All leaves are pure.", 900, 990)
    return p

def p_tree9(step):
    def p(d, im):
        legend_hs(d)
        mx, my = plane9(d, im, [], shade=False)
        if step >= 4:
            d.rectangle([mx(35), my(25), mx(38), my(0)], fill=PALE_TE); d.rectangle([mx(38), my(25), mx(41), my(10)], fill=PALE_RE); d.rectangle([mx(38), my(10), mx(41), my(0)], fill=PALE_TE)
        if step >= 1: d.line([(mx(38), my(25)), (mx(38), my(0))], fill=ORANGE, width=5)
        if step >= 3: d.line([(mx(38), my(10)), (mx(41), my(10))], fill=ORANGE, width=5)
        for l, t, c in PTS9: dot(d, (mx(t), my(c)), l, 15, 18)
        tnode(d, (1340, 270), "Temperature < 38 ?\n6 healthy, 3 sick", 440, 110, "q", 32)
        if step >= 1:
            edge(d, (1250, 326), (1120, 460), "yes", GREY, dx=-45); edge(d, (1430, 326), (1560, 460), "no", GREY, dx=45)
            if step < 2: tnode(d, (1110, 510), "4 healthy\n(pure)", 260, 100, "n", 30)
            else: tnode(d, (1110, 510), "LEAF: healthy\n4 healthy", 280, 100, "h", 30)
            if step < 3: tnode(d, (1570, 510), "2 healthy, 3 sick\n(mixed)", 330, 100, "n", 30)
            else: tnode(d, (1570, 510), "Coughs < 10 ?\n2 healthy, 3 sick", 360, 100, "q", 30)
        if step >= 3:
            edge(d, (1500, 566), (1380, 698), "yes", GREY, dx=-45); edge(d, (1640, 566), (1720, 698), "no", GREY, dx=45)
            if step < 4:
                tnode(d, (1360, 740), "2 healthy", 250, 80, "n", 30); tnode(d, (1730, 740), "3 sick", 250, 80, "n", 30)
            else:
                tnode(d, (1360, 740), "LEAF: healthy", 270, 80, "h", 30); tnode(d, (1730, 740), "LEAF: sick", 270, 80, "s", 30)
    return p

CODE = [("def train_node(S_train, depth):", 0), ("    node = Node()", 0),
        ("    if depth == depth_max or pure(S_train):", 1), ("        node.prediction = majority(S_train)", 1), ("        return node", 1),
        ("    dim, threshold, child_sets = decision_function(S_train)", 2), ("    node.dim = dim", 2), ("    node.threshold = threshold", 2),
        ("    node.children = [train_node(S, depth + 1) for S in child_sets]", 3), ("    return node", 3)]

def p_code(step):
    notes = {0: "A recursive function: it builds ONE node, and calls itself for the children.",
             1: "Stop here if the node is pure, or the maximum depth is reached: make a LEAF with the majority label.",
             2: "Otherwise find the best (dimension, threshold) with the criterion, and split the samples into child sets. Remember the rule in the node.",
             3: "Build each child the same way, one level deeper. The recursion ends when every branch reaches a leaf."}
    def p(d, im):
        f = font(34, mono=True)
        y = 205
        for line, g in CODE:
            col = INK if step == 0 else (ORANGE if g == step else DIM)
            if step and g == step:
                d.rounded_rectangle([90, y - 4, 1450, y + 46], radius=8, fill=PALE_OR)
            d.text((110, y), line, font=f, fill=col)
            y += 56
        box(d, (100, 800, W - 100, 960), "", fill=CARD, outline=CYAN, width=3)
        text_block(d, (140, 825), notes[step], 36, INK, maxw=W - 280)
    return p

# ======================================================================
# painters specific to part c
# ======================================================================
def p_tab(headers, rows, nshow, centers, y0=230, rowh=84, size=32, hl=None, note=None, cw=None):
    def p(d, im):
        for x, h in zip(centers, headers): center_text(d, x, y0, h, size - 2, CYAN, True, maxw=cw)
        d.line([(100, y0 + 36), (W - 100, y0 + 36)], fill=DIM, width=2)
        for i, r in enumerate(rows[:nshow]):
            y = y0 + 90 + i * rowh
            if hl is not None and i == hl:
                d.rounded_rectangle([100, y - rowh / 2 + 6, W - 100, y + rowh / 2 - 6], radius=12, fill=PALE_GR, outline=GREEN, width=3)
            for j, (x, s) in enumerate(zip(centers, r)):
                center_text(d, x, y, s, size, (GREEN if hl is not None and i == hl else (ORANGE if j == 0 else INK)), j == 0, maxw=cw)
        if note: caption_box(d, note)
    return p

def p_gini_curve(step):
    def p(d, im):
        mx, my = plane(d, 200, 240, 1180, 860, (0, 1), (0, 1.05), [0, .25, .5, .75, 1], [0, .5, 1], "p = fraction of positive samples in the node", "impurity")
        gi = lambda q: 1 - q * q - (1 - q) ** 2
        d.line([(mx(i / 200), my(gi(i / 200))) for i in range(201)], fill=ORANGE, width=6)
        d.ellipse([mx(.5) - 10, my(.5) - 10, mx(.5) + 10, my(.5) + 10], fill=ORANGE, outline=INK)
        center_text(d, mx(.5) - 150, my(.5) - 10, "Gini at 1/2: 0.5", 28, ORANGE, True)
        if step >= 1:
            d.line([(mx(i / 200), my(H2([i / 200, 1 - i / 200]))) for i in range(201)], fill=CYAN, width=6)
            d.ellipse([mx(.5) - 10, my(1) - 10, mx(.5) + 10, my(1) + 10], fill=CYAN, outline=INK)
            center_text(d, mx(.5) + 190, my(1) - 4, "entropy at 1/2: 1 bit", 28, CYAN, True)
            text_block(d, (1240, 330), "Same shape: zero for pure nodes, highest for a 50-50 mix. Gini is smaller by a factor of about two and needs no logarithm.", 36, INK, maxw=600)
    return p

def p_sktree(step):
    nodes = [  # (cx, cy, text, kind, min step)
        (960, 240, "x1 <= 0.41 ?\ngini 0.46\nn = 400\n[253, 147]", "q", 0),
        (440, 450, "LEAF: class 0\ngini 0\nn = 182\n[182, 0]", "h", 1),
        (1280, 450, "x2 <= 0.6 ?\ngini 0.44\nn = 218\n[71, 147]", "q", 1),
        (960, 660, "x2 <= 0.4 ?\ngini 0.49\nn = 126\n[71, 55]", "q", 2),
        (1600, 660, "LEAF: class 1\ngini 0\nn = 92\n[0, 92]", "s", 2),
        (700, 870, "LEAF: class 1\ngini 0.44\nn = 82\n[27, 55]", "o", 3),
        (1220, 870, "LEAF: class 0\ngini 0\nn = 44\n[44, 0]", "h", 3)]
    links = [(0, 1, "yes"), (0, 2, "no"), (2, 3, "yes"), (2, 4, "no"), (3, 5, "yes"), (3, 6, "no")]
    def p(d, im):
        for a, b, lab in links:
            na, nb = nodes[a], nodes[b]
            if nb[4] <= step:
                edge(d, (na[0], na[1] + 78), (nb[0], nb[1] - 78), lab, GREY, dx=(-40 if nb[0] < na[0] else 40), dy=0)
        for cx, cy, text, kind, st in nodes:
            if st <= step: tnode(d, (cx, cy), text, 370, 156, kind, 30)
        d.text((100, 170), "value = [class 0, class 1]", font=font(28), fill=GREY)
        if step >= 4:
            d.text((100, 960), "orange leaf: impure, the depth limit stopped the tree", font=font(28, True), fill=ORANGE)
    return p

def p_skplane(step):
    """step 0: depth 3 regions; step 1: the impure leaf [27,55] is split by x1 <= 0.6 (depth 4)."""
    def p(d, im):
        mx, my = plane(d, 200, 230, 900, 850, (0, 1), (0, 1), [0, .5, 1], [0, .5, 1], "x1", "x2")
        zones = [((0, 1), (0, 1), PALE_PK, None)]
        d.rectangle([mx(0), my(1), mx(1), my(0)], fill=PALE_PK)
        d.rectangle([mx(.41), my(1), mx(1), my(.6)], fill=PALE_TE)
        d.rectangle([mx(.41), my(.4), mx(1), my(0)], fill=PALE_TE if step == 0 else PALE_PK)
        if step >= 1: d.rectangle([mx(.6), my(.4), mx(1), my(0)], fill=PALE_TE)
        d.rectangle([mx(.41), my(.6), mx(1), my(.4)], fill=PALE_PK)
        d.line([(mx(.41), my(1)), (mx(.41), my(0))], fill=INK, width=5)
        d.line([(mx(.41), my(.6)), (mx(1), my(.6))], fill=INK, width=5)
        d.line([(mx(.41), my(.4)), (mx(1), my(.4))], fill=INK, width=5)
        if step >= 1: d.line([(mx(.6), my(.4)), (mx(.6), my(0))], fill=ORANGE, width=6)
        center_text(d, mx(.2), my(.5), "class 0\n(182)", 30, PINK, True)
        center_text(d, mx(.7), my(.8), "class 1\n(92)", 30, CYAN, True)
        center_text(d, mx(.7), my(.5), "class 0\n(44)", 30, PINK, True)
        if step == 0:
            center_text(d, mx(.7), my(.2), "class 1 (82: 27 + 55)", 28, CYAN, True)
        else:
            center_text(d, mx(.5), my(.2), "0", 34, PINK, True); center_text(d, mx(.8), my(.2), "class 1", 30, CYAN, True)
        rows = [("Depth 3 tree: 4 boxes.", INK, 40, True), ("x1 = 0.41 first, then x2 = 0.6 and x2 = 0.4 on the right.", GREY, 34, False)]
        if step >= 1:
            rows = [("Depth 4 tree: 5 boxes", ORANGE, 40, True), ("The impure leaf [27, 55] is cut by x1 <= 0.6 into [27, 0] and [0, 55].", INK, 36, False),
                    ("All leaves are pure: zero training error.", GREEN, 38, True)]
        lines_block(d, 1000, 300, rows, maxw=780)
    return p

PTS_NOISY = [(.10, .30, 0), (.20, .75, 0), (.30, .50, 0), (.38, .20, 0), (.62, .80, 1), (.70, .62, 1), (.80, .85, 1), (.88, .45, 1),
             (.55, .38, 0), (.74, .22, 1), (.45, .66, 1), (.28, .90, 1), (.92, .15, 0), (.66, .50, 0), (.15, .55, 0), (.85, .68, 1)]

def p_overfit_boxes(step):
    def p(d, im):
        legend_hs(d)
        for k, (x0, title) in enumerate([(100, "Unlimited depth"), (1010, "Limited depth (2 cuts)")]):
            if k == 1 and step < 2: continue
            d.text((x0, 205), title, font=font(36, True), fill=(RED if k == 0 else GREEN))
            mx = lambda v: x0 + v * 760
            my = lambda v: 860 - v * 590
            d.rectangle([mx(0), my(1), mx(1), my(0)], fill=PANEL2, outline=EDGE, width=3)
            if k == 0 and step >= 1:
                for (a, b, l) in PTS_NOISY:
                    r = 0.045
                    d.rectangle([mx(a - r), my(b + r * 1.4), mx(a + r), my(b - r * 1.4)], outline=(CYAN if l else PINK), width=3)
            if k == 1:
                d.rectangle([mx(0), my(1), mx(.47), my(0)], fill=PALE_PK); d.rectangle([mx(.47), my(1), mx(1), my(0)], fill=PALE_TE)
                d.line([(mx(.47), my(1)), (mx(.47), my(0))], fill=ORANGE, width=5); d.line([(mx(.47), my(.30)), (mx(1), my(.30))], fill=ORANGE, width=5)
                d.rectangle([mx(.47), my(.30), mx(1), my(0)], fill=PALE_PK)
                d.line([(mx(.47), my(.30)), (mx(1), my(.30))], fill=ORANGE, width=5)
            for (a, b, l) in PTS_NOISY: dot(d, (mx(a), my(b)), l, 12, 14)
        if step >= 1: center_text(d, 480, 930, "a tiny box around every point: all training points right, but the boundary follows the noise", 30, RED, maxw=800)
        if step >= 2: center_text(d, 1390, 930, "a few mistakes on the training set, but the shape matches the true distribution", 30, GREEN, maxw=800)
    return p

def p_depth_curve(step):
    def p(d, im):
        mx, my = plane(d, 200, 240, 1300, 850, (1, 10), (0, 0.4), [2, 4, 6, 8, 10], [0, .1, .2, .3, .4], "maximum depth of the tree", "error (schematic)")
        tr = lambda x: 0.36 * math.exp(-0.55 * (x - 1))
        va = lambda x: 0.12 + 0.24 * math.exp(-0.9 * (x - 1)) + 0.0045 * (x - 1) ** 1.5
        xs = [1 + i * 9 / 90 for i in range(91)]
        d.line([(mx(x), my(tr(x))) for x in xs], fill=CYAN, width=6); d.text((mx(8.4), my(tr(8.4)) - 50), "training error", font=font(30, True), fill=CYAN)
        if step >= 1:
            d.line([(mx(x), my(va(x))) for x in xs], fill=ORANGE, width=6); d.text((mx(6.2), my(va(6.2)) - 50), "validation error", font=font(30, True), fill=ORANGE)
        if step >= 2:
            d.line([(mx(4), my(0.4)), (mx(4), my(0))], fill=GREEN, width=4)
            center_text(d, mx(4), my(0.4) - 24, "pick the depth here", 30, GREEN, True)
        if step >= 1:
            text_block(d, (1360, 330), "Too shallow: underfits (both errors high).", 34, CYAN, maxw=480)
            text_block(d, (1360, 470), "Too deep: overfits (training error near 0, validation error rising).", 34, RED, maxw=480)
        if step >= 2:
            text_block(d, (1360, 650), "The depth is a hyperparameter, chosen on the validation set.", 34, GREEN, True, maxw=480)
    return p

def p_states(step):
    def p(d, im):
        # a diagonal, non-rectangular 'state' and its rectangle approximation
        x0, y0, s = 140, 240, 560
        d.rectangle([x0, y0, x0 + s, y0 + s], fill=PANEL2, outline=EDGE, width=3)
        poly = [(x0 + .1 * s, y0 + .9 * s), (x0 + .35 * s, y0 + .2 * s), (x0 + .55 * s, y0 + .15 * s), (x0 + .9 * s, y0 + .85 * s)]
        d.polygon(poly, fill=PALE_PU, outline=PURPLE)
        center_text(d, x0 + s / 2, y0 + s + 36, "a state: slanted borders", 30, PURPLE, True)
        if step >= 1:
            x1 = 1000
            d.rectangle([x1, y0, x1 + s, y0 + s], fill=PANEL2, outline=EDGE, width=3)
            for k in range(7):
                ya = y0 + .9 * s - k * .105 * s - .105 * s
                xa = x0 + .1 * s + k * .06 * s
                xl = x1 + (.1 + k * .04) * s; xr = x1 + (.9 - k * .05) * s
                d.rectangle([xl, ya, xr, ya + .105 * s], fill=PALE_OR, outline=ORANGE, width=2)
            center_text(d, x1 + s / 2, y0 + s + 36, "a tree: a stack of rectangles", 30, ORANGE, True)
            text_block(d, (140, 880), "Each leaf is ONE rectangle, so a slanted or non-convex state needs several leaves: 50 leaves are not enough for 50 states.", 32, INK, maxw=1600)
    return p

EXQ = "2026 Moed A, Q2: tree vs kNN"
EXS = "2026 A, Q2: split by entropy"
EXN = "2026 Moed A, Q2 (6 pts)"
TVK_H = ["", "Decision tree (max depth k)", "kNN (parameter k, brute force)"]
TVK_R = [["(a) Lower TRAINING time?", "Builds many nodes: at each node, loop over all features of every x and compute the entropy (or accuracy) of each split.", "WINNER: training is only storing the data. No computation."],
         ["(b) Lower PREDICTION time?", "WINNER: the sample passes through at most k nodes, one feature comparison each, and reaches a leaf.", "Distance to all N points, about N x d operations, then pick the k smallest and vote."],
         ["(c) Bigger k: overfitting?", "Higher risk. A deeper tree is much more expressive and fits the training set easily.", "Lower risk. More neighbours: less expressive and less sensitive. Higher bias, lower variance."]]
# ======================================================================
# SCENES
# ======================================================================
SCENES = []

# ---------------- Chapter 1: Welcome and recap ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture three, video seven: decision trees. How does a doctor decide whether a patient is sick? She does not run a formula. She asks a few simple questions, one after another: is there a fever? Is the patient coughing a lot? "
      "Can a computer learn that chain of questions from examples, and how does it choose which question to ask first? In this video we build the whole answer: trees, entropy, Gini, depth, and the lecturer's exam question.",
      chapter="Welcome and recap", pause=1.0),
    S(custom("What you need first: the stump", p_stump_recap(2)),
      "Three quick reminders. First, the patients: each has a body temperature and a label, zero for healthy, one for sick. A decision stump is one question about one feature with one threshold: is the temperature below thirty seven point seven five? Yes means healthy, no means sick. We chose the threshold by accuracy, the fraction labeled correctly. That is ERM: pick the rule with the smallest training loss. Today we ask whether accuracy is always the best score. Spoiler: it is not."),
    S(bullets("What you need first: proportions", [
        "A node holds a group of training samples, for example 6 sick and 2 healthy.",
        "Its class proportions are the counts divided by the total: 6/8 = 3/4 sick, 2/8 = 1/4 healthy.",
        "The proportion vector (3/4, 1/4) is also called the empirical label distribution of the node.",
        "Majority label = the class with the biggest proportion: here sick."]),

      "Second, proportions. A group of eight training samples, six sick and two healthy, has proportions three quarters and one quarter. That pair is the empirical label distribution of the group, the distribution we see in the data. The majority label is the class with the larger proportion."),
    S(custom("What you need first: logarithms", p_logs(4)),
      "Third, logarithms, because entropy uses them. Log base two of a number asks how many times I double one to reach it: for eight, three; for one, zero. Two rules: minus log of p is log of one over p, and the log of a ratio is a difference. So log of four over three is two minus one point five eight five, about zero point four one five. We will meet this number again."),
]

# ---------------- Chapter 2: Rectangles and trees ----------------
SCENES += [
    S(custom("An everyday analogy: twenty questions", p_twenty(4)),
      "The core idea, with an everyday analogy: twenty questions. Each yes or no answer cuts the possibilities. A doctor asks: is there a fever? If yes, coughing, then breathing, until she reaches a decision. A decision tree is a written down game of twenty questions, each about one feature and one threshold. The computer will learn both the questions and their order from labeled examples.",
      chapter="Rectangles and trees"),
    S(definition("Axis-aligned (AA) decision rule",
                 "Split the feature space into M non-overlapping boxes (rectangles in 2D, boxes in d dimensions) whose sides are parallel to the axes. Every sample falls in exactly one box, and each box has a label. The boxes form a partition of the space.",
                 "two features, temperature and coughs per minute: the plane is cut into rectangles, each one healthy or sick.",
                 "The hypothesis class"),
      "Now the precise definition. The hypothesis class of this lecture is axis-aligned decision rules. We cut the feature space into M non overlapping boxes with sides parallel to the axes, which is why they are called axis aligned. Every sample falls in exactly one box, so the boxes form a partition of the space, and each box carries a label. To classify a new sample, find its box and output its label."),
    S(slide_image(L3, 39, "Lecture slide 39: each of the eight points a to h gets its own box, and a tree describes how the boxes were cut.", "Boxes and a tree: the lecture's picture", crop=(0.38, 0.497, 0.98, 1.0)),
      "Here is the lecture's picture. Dashed lines cut a plane into boxes, and a tree on the right describes the cuts: the root asks about x, the next nodes about y. Here each of the eight points has its own box. The slide is a little messy, so keep the message: a tree carves the plane into boxes, and every sample lands in one box."),
    S(custom("From boxes to a tree: the data", p_tp(0)),
      "Let's build one on real numbers. These are nine patients, the very same ones we use again later. Horizontally the temperature, vertically the number of coughs per minute. Cyan dots are sick, pink rings are healthy."),
    S(custom("From boxes to a tree: the first cut", p_tp(1)),
      "The first question: is the temperature below thirty eight? It is a vertical line. Everything on the left goes to the yes branch, everything on the right to the no branch. That is a decision stump, and it is the root of the tree."),
    S(custom("From boxes to a tree: the second cut", p_tp(2)),
      "On the right side, we ask a second question: are there fewer than ten coughs per minute? It is a horizontal line, but only inside the right half. This second question lives on the no branch only. That is the difference from a plain list of stumps: the questions depend on earlier answers."),
    S(custom("From boxes to a tree: the labels", p_tp(3)),
      "Finally, each box gets a label. Left of thirty eight: healthy. Right of thirty eight with few coughs: healthy. Right of thirty eight with many coughs: sick. Three boxes, three leaves. This is the tree of lecture slide forty one, and it classifies all nine patients correctly."),
    S(custom("Using the tree on a new patient", p_tp(4)),
      "To use the tree on a new patient, start at the root and follow the answers. A patient with thirty nine point two degrees and fourteen coughs: temperature below thirty eight? No. Coughs below ten? No. The leaf says sick. "
      "Important for the exam: prediction follows ONE path from the root to a leaf, with one comparison per node, so it takes at most as many steps as the depth of the tree. This is why trees predict fast.",
      exam=EXQ),
    S(bullets("The partition view (recitation)", [
        "A tree partitions the whole space R^d into axis-parallel boxes, each with a label.",
        "Training: start with one box, the whole space. Pick an axis i and a value t.",
        "Cut the box into two: B1 = {x : x_i > t} and B2 = {x : x_i <= t}.",
        "Repeat inside each new box. A box that stops being cut becomes a leaf: predict its majority label."]),
      "The recitation describes the same thing as a partition story. Start with one big box: the whole space. Pick an axis i and a value t, and cut the box into two: the points where feature i is above t, and the points where it is at most t. "
      "Then repeat inside each new box. A box we stop cutting becomes a leaf, and predicts the majority label of its training points."),
    S(custom("Which partitions are valid trees?", p_invalid(1)),
      "Which partitions can a tree produce? The recitation calls this partition of the unit square invalid. Look at the top half after the first full cut: we need a first cut that spans the entire top box. The horizontal line at point six stops at point seven, and the vertical line at point seven stops at point six. No cut goes all the way across."),
    S(custom("Which partitions are valid trees?", p_invalid(2)),
      "The tell tale sign is this region: the area to the right of the vertical line, between point four and point six, joins with the area to the right of point seven above point six. It is L shaped. A tree only makes rectangles, because every cut splits a whole box in two. "
      "Whenever you see lines that stop halfway, or a pinwheel pattern, the partition cannot come from a tree."),
    S(custom("Why boxes? The inductive bias", p_bias(0)),
      "Why boxes? Every hypothesis class has an inductive bias: an assumption about what a good rule looks like. Without one, as No Free Lunch told us, we learn nothing. Axis aligned rules assume that a sensible decision is a sequence of thresholds on single features, like a doctor looking at fever and coughing. When the truth looks like that, a tree fits beautifully."),
    S(custom("Why boxes? The inductive bias", p_bias(2)),
      "But when the true boundary is a diagonal, say sick whenever the temperature plus the coughs is large, the bias is poor: a diagonal can only be approximated by a staircase of many small boxes, a deep tree that may overfit. Trees are great when features act on their own, and weaker for slanted boundaries."),
    S(custom("Tree vocabulary", p_vocab(1)),
      "A bit of vocabulary. A tree is built from nodes connected by edges, and here every node has two children, so it is binary. The top node is the root, where every sample starts. A node that asks a question is an internal node, and it is just one stump. A node with no children is a leaf: it holds a label for its box."),
    S(custom("Tree vocabulary", p_vocab(2)),
      "The depth D of the tree is the number of questions on the longest path from root to leaf. With two children per node, a tree of depth D has at most two to the power of D leaves: depth three, at most eight boxes. Every axis aligned rule can be implemented as such a tree, so trees and AA rules are the same class."),
]

SCENES += pause_question(
    "A tree has depth 4 and every internal node has two children. At most how many leaves (boxes) can it have?",
    ["4", "8", "16", "32"], 2,
    "Each extra level doubles the number of boxes: 1, 2, 4, 8, 16. Depth D gives at most 2^D leaves, so depth 4 gives 16.",
    "Pause and think. A tree has depth four, and every internal node has two children. At most how many leaves can it have?",
    "The answer is C, sixteen. Each new level doubles the number of boxes: one, two, four, eight, sixteen. In general at most two to the power of D leaves. "
    "A tree can also have fewer leaves, if some branches stop early.")

# ---------------- Chapter 3: Learning a tree greedily ----------------
SCENES += [
    S(bullets("How do we learn a tree?", [
        "We want an efficient ERM method: choose the tree with the smallest training loss.",
        "We cannot try every tree: there are infinitely many.",
        "Finding the best tree exactly is infeasible.",
        "Good greedy methods exist. Idea: learn ONE stump at a time."]),
      "How do we learn a tree? We would love ERM: look at all trees and pick the smallest training loss. But there are infinitely many trees, and finding the exact best is computationally infeasible. So we use a greedy method: like driving to a new city without a map, always taking the turn that looks best right now. It is fast and usually good, but not guaranteed best. The greedy idea here: learn one stump at a time.",
      chapter="Learning a tree greedily"),
    S(custom("The learning procedure", p_proc(2)),
      "Here is the learning procedure. We start at a node with a group of training samples; at the root, that is the whole training set. Step one: choose a decision rule, a feature and a threshold, and split the samples between the two children. Step two: if we stop, the child becomes a leaf and predicts the majority label; otherwise it gets the same treatment. The whole question is: how do we choose the rule at a node?"),
    S(custom("Decision rule by accuracy: the idea", p_acc(0)),
      "First idea: choose the rule by accuracy. Loop over all features, and over all thresholds, and keep the rule with the best accuracy, where each child predicts its own majority label. "
      "Let's try it on the eight patients of video six, sorted by temperature: four healthy, four sick. For now, temperature is our only feature, but the same loop would also run over coughs, age, height, and so on."),
    S(custom("Decision rule by accuracy: more rows", p_acc(5)),
      "Threshold thirty six: the left child is empty and the right child holds all eight patients, four and four, so four of eight. Thirty six point five: the left child has one healthy patient, one out of one, and the right child seven patients with four sick, four of seven: total five of eight. Keep going: at thirty seven, six; at thirty seven point five, seven. At thirty eight, the left child is four healthy, four of four, and the right is four sick, four of four: eight of eight, a perfect split."),
    S(custom("Decision rule by accuracy: the winner", p_acc(8)),
      "Past thirty eight the accuracy drops again. At thirty eight point five, the left child has four healthy and one sick, so four out of five, the right child is three out of three: seven in total. The table is a hill with its peak at thirty eight. We check only thresholds at training values, because a threshold between two neighbours gives the same split."),
    S(bullets("The cost of learning a tree", [
        "At each node: for every feature j (d of them) and every threshold (about n values), score the split. Total about d x n x (number of leaves) if the data is sorted once per feature.",
        "Then recurse into both children, with the samples that reached them.",
        "Training is expensive: lots of looping. Prediction is cheap: one path from the root to a leaf, one comparison per node.",
        "The tree is greedy: not guaranteed to be the best tree. kNN does no work in training and all the work at prediction."]),
      "Important for the exam: the cost of the learning loop. At every node we go over all the features, and for each feature over all candidate thresholds, and score each split: with the data sorted once per feature, about d times n times the number of leaves. Training a tree is expensive. Prediction follows one path from the root to a leaf, one comparison per node. kNN is the opposite: training just stores the data, and all the work is at prediction. The lecturer asked exactly this in his twenty twenty six Moed A, question two, which we solve at the end.",
      exam=EXQ),
]
SCENES += [
    S(custom("Accuracy can be too greedy: the example", p_faces(right=[
        ("15 samples: 12 happy faces (+) and 3 frowns (-).", INK, 38, True),
        ("The frowns sit together in the middle.", GREY, 34, False),
        ("We want a horizontal split. Two candidates: line A and line B.", INK, 36, False)])),
      "But accuracy is sometimes too greedy. Here is the lecture's example. Fifteen samples: twelve happy faces, which are the positive class, and three frowns, the negative class, sitting together in the middle. "
      "We are looking for a horizontal split, and there are two candidates, line A and line B. Which is better?"),
    S(custom("Accuracy can be too greedy: split A", p_faces(True, False, [
        ("Split A", INK, 40, True),
        ("above A: 10 faces = 7 (+) and 3 (-)", CYAN, 36, False),
        ("below A: 5 faces, all (+)", GREEN, 36, False)], band="A")),
      "Line A is high. Above it, ten faces: seven positive and three negative. Below it, five faces, all positive."),
    S(custom("Accuracy can be too greedy: split B", p_faces(True, True, [
        ("Split A: above 7(+) 3(-), below 5(+)", GREY, 32, False),
        ("Split B", INK, 40, True),
        ("above B: 14 faces = 11 (+) and 3 (-)", CYAN, 36, False),
        ("below B: 1 face, (+)", GREEN, 36, False)], band="B")),
      "Line B is lower. Above it fourteen faces: eleven positive and three negative. Below it just one positive face."),
    S(custom("Accuracy cannot tell A and B apart", p_faces(True, True, [
        ("Accuracy of A: each side predicts (+)", INK, 36, True),
        ("above: 7 right, 3 wrong; below: 5 right: 12 / 15", ORANGE, 36, False),
        ("Accuracy of B: each side predicts (+)", INK, 36, True),
        ("above: 11 right, 3 wrong; below: 1 right: 12 / 15", ORANGE, 36, False),
        ("A tie: 12/15 = 80% for both. In every possible split the majority is (+), so accuracy is always the same.", RED, 36, True)])),
      "Now measure accuracy. Both sides of A predict positive, which is the majority on each side. That gives seven plus five, twelve right out of fifteen. For B: eleven plus one, again twelve right out of fifteen. "
      "A tie. In fact, in every split of this picture the majority on both sides is positive, so accuracy gives twelve fifteenths every time and cannot tell any split from any other."),
    S(custom("But A is clearly better", p_faces(True, False, [
        ("A made a perfect region", GREEN, 40, True),
        ("5 faces, all (+): we are done with them forever.", INK, 36, False),
        ("The node left above A is (7/10, 3/10): much easier to split again than the original (12/15, 3/15).", INK, 36, False),
        ("B only peeled off ONE face.", ORANGE, 36, True)], band="A")),
      "And yet, A is clearly better. It carved out a large pure region: five faces that are all positive and need no more work. The other node, seven tenths positive, is still mixed and needs more splits, but the pure part is finished. "
      "B only peeled off a single face. Accuracy is blind to this progress, because it only looks at the majority, never at how mixed the node is. We need a score that sees purity."),
    S(custom("Probabilistic outputs are more informative", p_faces(True, False, [
        ("Let each node output a probability vector", INK, 40, True),
        ("(proportion of +, proportion of -)", GREY, 34, False),
        ("above A: (7/10, 3/10)", CYAN, 38, True),
        ("below A: (1, 0)", GREEN, 38, True),
        ("This is the empirical label distribution in the node.", INK, 34, False)])),
      "The fix starts with a change of viewpoint. Instead of returning one label, let each node return the probability of each class: simply count the training examples of each class and report the proportions. "
      "Above A the node says: seven tenths positive, three tenths negative. Below A it says: one, zero, a hundred percent positive. This vector is more informative than a bare majority vote."),
    S(custom("Minimizing surprise", p_faces(True, False, [
        ("We want a decision with NO surprises.", INK, 40, True),
        ("Below A: (1, 0). A positive face there? Not surprising at all.", GREEN, 36, False),
        ("Above A: (7/10, 3/10). A positive face? A bit more surprising: only some are positive.", ORANGE, 36, False),
        ("How do we measure surprise with a number?", PINK, 40, True)])),
      "Think of what we want from a good split: no surprises. If a node says one, zero, and we meet a positive face, we are not surprised at all. If a node says seven tenths, three tenths, a positive face is a little surprising, and a negative face is more surprising. "
      "So the question is: how do we measure surprise with a number? That is information theory."),
]
SCENES += pause_question(
    "Using the 8-patient table: what is the accuracy of the rule 'x < 38.5 is healthy, otherwise sick', where each child predicts its own majority label?",
    ["5/8", "6/8", "7/8", "8/8"], 2,
    "Left child (x < 38.5): 4 healthy + 1 sick, majority healthy: 4 correct. Right child: 3 sick, 3 correct. Total 7/8.",
    "Pause and think. Take the eight patient table, and the rule: temperature below thirty eight point five. Each child predicts its own majority label. What is the accuracy?",
    "The answer is C, seven eighths. The left child holds the five patients below thirty eight point five: four healthy and one sick, majority healthy, so four correct. "
    "The right child holds three sick patients, all correct. Four plus three is seven out of eight. The best threshold is thirty eight with eight out of eight.")

# ---------------- Chapter 4: Surprise and entropy ----------------
SCENES += [
    S(custom("An analogy: how surprised are you?", p_surprise(1)),
      "Let's measure surprise. An everyday analogy: a weather report. If it says the sun will rise tomorrow, you learn nothing, you are not surprised at all. "
      "If it says it will snow in the desert, you are very surprised, and it is big news. The rarer the event, the bigger the surprise. Surprise should be zero for a certain event.",
      chapter="Surprise and entropy"),
    S(custom("An analogy: how surprised are you?", p_surprise(5)),
      "Some events. A fair coin lands heads, probability one half: one bit of surprise. A face of a four sided die, one quarter: two bits. One card out of eight: three bits. Each time the probability halves, the surprise grows by one bit, the unit when we use log base two. A very rare event has a huge surprise: as the probability goes to zero, the surprise goes to infinity. Now let's write this as a formula."),
]
SCENES += derivation_steps("Surprise of one event", [
    (r"\mathrm{surprise}(p)=\log_2\frac{1}{p}", "an event with probability p",
     "The surprise, or information, of an event with probability p is the log of one over p. Base two gives the answer in bits. Any other base would just rescale the numbers, and rank splits the same way."),
    (r"p=\frac{1}{2}:\ \ \log_2 2 = 1\ \mathrm{bit}", "a fair coin",
     "For a fair coin, p equals one half, one over p is two, and the log of two is one bit."),
    (r"p=\frac{1}{8}:\ \ \log_2 8 = 3\ \mathrm{bits}\qquad p=1:\ \ \log_2 1 = 0", "a card from eight; a sure thing",
     "For p equal one eighth, the log of eight is three bits. For a sure event, p equals one, the log of one is zero: no surprise. And as p shrinks to zero, one over p grows without limit, so the surprise is infinite."),
], legend=[(r"p", "probability of the event"), (r"\log_2", "log base 2: halvings needed"), (r"\mathrm{bit}", "unit of surprise in base 2")], size=60)
SCENES += derivation_steps("Entropy = average surprise (1/2)", [
    (r"H(p)=\sum_{c=1}^{C}p_c\,\log_2\frac{1}{p_c}", "each class c happens with probability p_c and brings surprise log(1/p_c)",
     "A node has C classes with proportions p one up to p C. Each class brings its own surprise, log of one over p c, and it happens with probability p c. "
     "The average surprise is the sum over c from one to C of p c times log of one over p c. This average is called the entropy of the node."),
    (r"H(p)=-\sum_{c=1}^{C}p_c\,\log_2 p_c", "log(1/p) = -log p: the usual way to write it",
     "Using the rule that log of one over p is minus log of p, we get the usual form: minus the sum of p c times log of p c. That is the entropy, written H of p. It was introduced by Claude Shannon in nineteen forty eight to measure uncertainty."),
], legend=[(r"H", "entropy of the node, in bits"), (r"p_c", "proportion of class c in the node"), (r"C", "number of classes")], size=56)
SCENES += derivation_steps("Entropy = average surprise (2/2): a worked example", [
    (r"p=(\frac{3}{4},\frac{1}{4}):\ \ H=\frac{3}{4}\log_2\frac{4}{3}+\frac{1}{4}\log_2 4", "a node with 6 sick and 2 healthy",
     "Now numbers. The node with six sick and two healthy has proportions three quarters and one quarter. Plug in: three quarters times log of four thirds, plus one quarter times log of four."),
    (r"H=0.75\times 0.415+0.25\times 2", "log2(4/3) = 2 - 1.585 = 0.415 and log2 4 = 2",
     "The log of four thirds is the number we computed earlier, zero point four one five, and the log of four is exactly two. So: zero point seven five times zero point four one five, plus zero point two five times two."),
    (r"H=0.311+0.5=0.811\ \mathrm{bits}", "the lecture's worked example (slide 50)",
     "That is zero point three one one, plus zero point five, equals zero point eight one one bits. This is the entropy of the node with six sick and two healthy."),
], legend=[(r"H", "entropy of the node, in bits"), (r"p_c", "proportion of class c in the node")], size=56)
SCENES += [
    S(custom("Entropy of three nodes", p_nodes(3)),
      "Entropy as a measure of how mixed a node is. A pure node, eight sick and nobody else: one class with probability one, entropy zero bits, nothing is surprising. Six sick and two healthy: zero point eight one one bits. Four sick and four healthy, a perfect fifty fifty mix: one bit, the most surprising a two class node can be. Pure means entropy zero, a fifty fifty mix the highest. We want splits whose children are as pure as possible: low entropy."),
]
SCENES += derivation_steps("Smallest and largest entropy", [
    (r"p_c=\frac{1}{C}\ \Rightarrow\ H=-\sum_{c=1}^{C}\frac{1}{C}\log_2\frac{1}{C}", "all C classes equally likely",
     "Where is the entropy largest? When all classes are equally likely: every proportion is one over C. Plug that into the formula."),
    (r"H=-C\cdot\frac{1}{C}\log_2\frac{1}{C}=\log_2 C", "C equal terms; C times 1/C is 1; minus log(1/C) is log C",
     "There are C identical terms, and C times one over C is one. Then minus log of one over C is log of C. So the largest possible entropy is log of C: one bit for two classes, two bits for four. The recitation states that equal proportions give the maximum."),
    (r"C=2:\ \log_2 2=1\ \mathrm{bit}\qquad C=4:\ \log_2 4=2\ \mathrm{bits}", "the worst case grows slowly with the number of classes",
     "With two classes the worst case is one bit, with four classes two bits: the more classes, the more there can be to be surprised about."),
    (r"p_j=1\ \Rightarrow\ H=-1\cdot\log_2 1=0", "a pure node; by convention 0 log 0 = 0 for the other classes",
     "And the smallest entropy? A pure node, where one class j has probability one: minus one times log of one is zero. The other classes have probability zero, and by convention zero times log of zero is zero. So the entropy always lies between zero and log C."),
], legend=[(r"C", "number of classes"), (r"p_c", "proportion of class c"), (r"p_j=1", "all samples in class j (pure)")], size=56)
SCENES += [
    S(custom("The entropy curve for two classes", p_curve(5)),
      "The entropy of a two class node as a function of p, the fraction of positive samples. At one half it is one bit; at three quarters, zero point eight one one, our worked example; at twelve fifteenths, the fifteen faces, zero point seven two two, computed next. At p zero or one the node is pure and the entropy is zero. The curve is an arch, symmetric, since swapping the two classes does not change how mixed the node is."),
]
SCENES += derivation_steps("Entropy of the 15 faces", [
    (r"p=(\frac{12}{15},\frac{3}{15})=(0.8,\ 0.2)", "12 happy faces, 3 frowns",
     "A numerical check on the fifteen faces of the failure example. Twelve positive and three negative: the proportions are zero point eight and zero point two."),
    (r"H=0.8\log_2 1.25+0.2\log_2 5=0.258+0.464=0.722\ \mathrm{bits}", "0.8 x 0.322 = 0.258 and 0.2 x 2.322 = 0.464",
     "The entropy is zero point eight times log of one point two five, plus zero point two times log of five. That is zero point two five eight, plus zero point four six four, so zero point seven two two bits. Remember this: it is the value on the entropy curve, and it is the same number the slide shows in base ten as zero point two one seven."),
], legend=[(r"H", "entropy in bits"), (r"\log_2 1.25", "= 0.322"), (r"\log_2 5", "= 2.322")], size=56)
SCENES += pause_question(
    "A node has 1 sick and 3 healthy samples. What is its entropy in bits? (log2 4 = 2, log2(4/3) = 0.415)",
    ["0", "0.811", "1", "2"], 1,
    "p = (1/4, 3/4). H = 1/4 x log2 4 + 3/4 x log2(4/3) = 0.25 x 2 + 0.75 x 0.415 = 0.5 + 0.311 = 0.811 bits. Same value as the 6 sick, 2 healthy node: only the proportions matter.",
    "Pause and think. A node has one sick and three healthy samples. What is its entropy in bits? You may use: log base two of four is two, and log base two of four thirds is zero point four one five.",
    "The answer is B, zero point eight one one. The proportions are one quarter and three quarters. One quarter times log of four is a half, and three quarters times log of four thirds is zero point three one one. Together zero point eight one one bits, the same as the six sick, two healthy node: entropy depends only on the proportions.")

# ---------------- Chapter 5: The entropy split score ----------------
SCENES += [
    S(bullets("Why entropy is the right split score", [
        "Accuracy only looks at the majority, so it cannot see purity.",
        "Better: let each leaf predict its class proportions, and measure how surprised we are by the TRUE labels of the training samples.",
        "The total surprise is a loss we can minimize: the log loss (maximum likelihood).",
        "We will show that this loss equals the weighted average entropy of the leaves."]),
      "Now we connect entropy to learning. Accuracy only sees the majority, so we want a score that sees purity. The idea: let every leaf predict its class proportions, and ask how surprised the model is by the true labels of the training samples. The total surprise is a loss we can minimize, and it is exactly the weighted average entropy of the leaves. That is why entropy appears in trees.",
      chapter="The entropy split score"),
]
SCENES += derivation_steps("Two ways to score a hypothesis", [
    (r"L_{\mathrm{err}}(h)=\frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\left[h(x_i)\neq y_i\right]", "error rate = 1 - accuracy: count the mistakes",
     "Now we connect surprise to a loss we can minimize. A hypothesis h can be scored on N training points in two ways. First, the error rate: the fraction of points where the prediction differs from the label. That is one minus the accuracy, the score we have used so far."),
    (r"L_{\mathrm{log}}(h)=\frac{1}{N}\sum_{i=1}^{N}\log\frac{1}{p_h(y_i\mid x_i)}", "log loss = maximum likelihood: the average surprise at the true label",
     "Second, the log loss, also called maximum likelihood. The model gives a probability p h to each label. For every training point, take the surprise of the true label: log of one over the probability the model gave to it. Then average over the points. "
     "A model that gave probability one to every true label has no surprise at all."),
    (r"\sum_{i\in\mathrm{leaf}}\log\frac{1}{p_{\mathrm{leaf}}(y_i)}=n_{\mathrm{leaf}}\sum_{c}p_c\log\frac{1}{p_c}", "a fraction p_c of the leaf's samples has label c",
     "Now let every leaf of the tree predict its own empirical label distribution, its class proportions. Look at the samples of one leaf. A fraction p c of them have label c, and each of those samples contributes the same surprise, log of one over p c. "
     "So the leaf's total surprise is the number of samples in the leaf, n leaf, times the sum over classes of p c times log one over p c."),
], legend=[(r"N", "number of training points"), (r"p_h(y|x)", "probability the model gives to the true label"), (r"n_{\mathrm{leaf}}", "samples in the leaf"), (r"H", "entropy of the leaf")], size=50)
SCENES += derivation_steps("The link to entropy", [
    (r"\sum_{c}p_c\log\frac{1}{p_c}=H(\mathrm{leaf})\ \Rightarrow\ \mathrm{total}=n_{\mathrm{leaf}}\,H(\mathrm{leaf})", "the sum is exactly the entropy of the leaf",
     "And that sum is exactly the entropy of the leaf. So the surprise of one leaf equals n leaf times the entropy of the leaf."),
    (r"L_{\mathrm{log}}=\sum_{\mathrm{leaf}}\frac{n_{\mathrm{leaf}}}{N}\,H(\mathrm{leaf})", "the weighted average of the leaf entropies",
     "Add up all the leaves and divide by N: the log loss of the tree is the weighted average of the leaf entropies, each leaf weighted by the fraction of samples it holds. "
     "That is the split criterion of the next slide: minimizing the log loss means making the weighted entropy small."),
], legend=[(r"N", "number of training points"), (r"p_h(y|x)", "probability the model gives to the true label"), (r"n_{\mathrm{leaf}}", "samples in the leaf"), (r"H", "entropy of the leaf")], size=50)

def p_criterion(step):
    def p(d, im):
        formula(im, (960, 270), [(r"\mathrm{score}(\mathrm{split})=", INK), (r"\frac{n_L}{n}", CYAN), (r"H(L)", ORANGE), (r"+", INK), (r"\frac{n_R}{n}", PINK), (r"H(R)", ORANGE)], 84, "mm", maxw=1700)
        rows = [("n = samples at the node, n_L and n_R = samples sent to the left and right child", GREY, 32, False),
                ("H(L), H(R) = entropy of the left and right child", ORANGE, 34, False)]
        if step >= 1:
            rows += [("Loop over all features and all thresholds. Keep the split with the LOWEST weighted entropy.", INK, 38, True)]
        if step >= 2:
            rows += [("Why weighted? A child with 1 sample should count less than a child with 100. Pure children give score 0.", CYAN, 34, False)]
        lines_block(d, 140, 400, rows, maxw=1640, gap=22)
    return p

SCENES += [
    S(custom("The entropy-based decision rule", p_criterion(0)),
      "Here is the entropy based decision rule in a single line. For a split of n samples into a left child with n L samples and a right child with n R samples, the score is the weighted average entropy: "
      "n L over n times the entropy of the left child, plus n R over n times the entropy of the right child.", exam="2026 A, Q2: split by entropy"),
    S(custom("The entropy-based decision rule", p_criterion(1)),
      "Important for the exam: the criterion is a recipe. Loop over all dimensions and all thresholds, compute this weighted entropy for each, and pick the lowest one. In the lecturer's Moed A question two, the official answer describes tree training as going over all features of every sample and computing the entropy, or the accuracy, of each split. "
      "Lower is better: zero means both children are perfectly pure.", exam="2026 A, Q2: split by entropy"),
    S(custom("The entropy-based decision rule", p_criterion(2)),
      "Why weighted? Because a child with one sample should not count as much as a child with a hundred samples. A pure child of one sample is easy to get, but it says little. The weights are exactly the fractions that came out of the derivation we just did.", exam="2026 A, Q2: split by entropy"),
]
SCENES += [
    S(custom("The criterion on the 15 faces", p_faces(True, True, right=[
        ("Accuracy: a tie, 12/15 for both A and B.", GREY, 36, False),
        ("Entropy: let's see.", INK, 40, True),
        ("We score three things:", INK, 36, False),
        ("1. no split at all", CYAN, 36, False), ("2. split A", CYAN, 36, False), ("3. split B", CYAN, 36, False),
        ("Lowest weighted entropy wins.", ORANGE, 38, True)])),
      "Time to try the new score on the example that defeated accuracy. Remember: accuracy gave a tie, twelve fifteenths, to splits A and B. We will score three things: not splitting at all, split A, and split B. The lowest weighted entropy wins.",
      pause=0.7),
]
SCENES += derivation_steps("Back to the 15 faces: entropy picks A", [
    (r"L_{\mathrm{before}}=\frac{1}{15}\left(3\log\frac{15}{3}+12\log\frac{15}{12}\right)=0.217", "no split yet: one node with 3 frowns and 12 happy faces",
     "Back to the fifteen faces, with base ten logs, as the slide does. Before any split: three frowns and twelve happy faces. The score is one fifteenth times three log of fifteen over three, plus twelve log of fifteen over twelve, which is zero point two one seven: the entropy we computed, zero point seven two two bits, in base ten units."),
    (r"L_{A}=\frac{1}{15}\left(3\log\frac{10}{3}+7\log\frac{10}{7}+5\log 1\right)=0.177", "above A: 10 faces (3 -, 7 +); below A: 5 faces, all +, log 1 = 0",
     "Split A. Above A, ten faces: three frowns, seven happy. Below A, five happy faces: a pure region, and log of one is zero. One fifteenth times three log of ten thirds, plus seven log of ten sevenths: zero point one seven seven."),
    (r"L_{B}=\frac{1}{15}\left(3\log\frac{14}{3}+11\log\frac{14}{11}+1\cdot\log 1\right)=0.211", "above B: 14 faces (3 -, 11 +); below B: 1 face",
     "Split B. Above B, fourteen faces: three frowns, eleven happy. Below B, one happy face. That gives zero point two one one."),
    (r"0.177\ <\ 0.211\ <\ 0.217\ \Rightarrow\ \mathrm{choose\ A}", "A lowers the score a lot, B barely moves it; accuracy said 12/15 for both",
     "Lower is better. A gives zero point one seven seven, B zero point two one one, and doing nothing zero point two one seven. Entropy picks A, as our eyes said, while accuracy saw a tie. In bits the numbers are zero point five eight eight, zero point seven zero zero and zero point seven two two: multiply by log base two of ten, about three point three two."),
], legend=[(r"L", "weighted entropy of the split (base 10)"), (r"\log", "log base 10"), (r"\log 1", "= 0: a pure region is free")], size=52)
SCENES += [
    S(bullets("The entropy criterion as an algorithm (recitation)", [
        "Input: data X, labels Y. Start with best_entropy = infinity.",
        "For each feature j, and for each sample x: split axis j at value x into two boxes B1, B2.",
        "Compute H(B1), H(B2), and the weighted average H_split = |B1|/|B| x H(B1) + |B2|/|B| x H(B2).",
        "If H_split < best_entropy AND H_split < H(parent): remember (j, x) as the best split.",
        "Return the best feature and threshold."]),
      "The recitation writes the same criterion as an algorithm. Loop over each feature j and each sample x, using its value as the threshold, and split the box in two. Compute the entropy of each box and their weighted average. Keep the split if it beats the best so far and is strictly lower than the entropy of the parent box. Why that last condition?"),
    S(custom("Why a split must beat its parent", p_xor(0)),
      "Look at four points with the classic XOR pattern: the points at zero zero and one one are healthy, the points at zero one and one zero are sick. The parent has two of each, so one bit of entropy."),
    S(custom("Why a split must beat its parent", p_xor(1)),
      "Try the split on the first feature at one half. Each child holds one healthy and one sick patient: one bit each. The weighted score is half times one plus half times one, which is one bit. The same happens for every other single split."),
    S(custom("Why a split must beat its parent", p_xor(2)),
      "One is not smaller than one, so no split improves the parent, and the algorithm stops. The extra condition prevents useless splits. It also shows a weakness of greedy learning: a depth two tree would solve XOR perfectly, but the greedy criterion cannot see it, because no single question helps on its own."),
    S(bullets("Entropy or accuracy? (recitation, rules of thumb)", [
        "Entropy trees: tend to generalize better, handle noisy data, and model the label distribution.",
        "Accuracy: can be more effective on small, clean datasets.",
        "The solid argument is the lecture's: entropy sees purity, accuracy only sees the majority (the 15 faces).",
        "Both criteria are options: the choice is a hyperparameter, selected on a validation set."]),
      "The recitation adds rules of thumb. Entropy based trees often generalize better, especially on noisy data, while accuracy can work well on small clean datasets. These are rules of thumb, not theorems. "
      "The solid argument is the lecture's fifteen faces: entropy sees purity, accuracy only sees the majority. And the criterion is a hyperparameter, to be chosen on a validation set."),
]
SCENES += pause_question(
    "A node with 10 samples is split into a left child with 4 healthy samples (pure) and a right child with 3 healthy and 3 sick. What is the weighted entropy of the split, in bits?",
    ["0.3", "0.6", "0.5", "1.0"], 1,
    "Left: pure, H = 0, weight 4/10. Right: 3 + 3, H = 1 bit, weight 6/10. Score = 0.4 x 0 + 0.6 x 1 = 0.6 bits.",
    "Pause and think. A node with ten samples is split. The left child has four healthy samples, all the same class. The right child has three healthy and three sick. What is the weighted entropy in bits?",
    "The answer is B, zero point six. The left child is pure, entropy zero, weight four tenths. The right child is a fifty fifty mix, entropy one bit, weight six tenths. "
    "Zero point four times zero, plus zero point six times one, is zero point six. The pure child contributes nothing, and the mixed child counts in proportion to its size.")

# ---------------- Chapter 6: Growing a tree by hand ----------------
SCENES += [
    S(custom("Growing a tree: the nine patients", p_data9(0)),
      "Now the lecture's big worked example: growing a tree by hand. Nine patients, described by temperature and coughs per minute. Six are healthy and three are sick. "
      "The coordinates are read off the lecture's plot, so treat them as accurate to the plot's precision. We will split greedily with the entropy criterion, exactly as the pseudo-code will say.",
      chapter="Growing a tree by hand"),
]
SCENES += derivation_steps("Step 0: entropy of the root", [
    (r"p=(\frac{6}{9},\frac{3}{9})=(\frac{2}{3},\frac{1}{3})", "6 healthy and 3 sick",
     "Step zero: how mixed is the whole group? Six healthy and three sick, so the proportions are two thirds and one third."),
    (r"H=\frac{2}{3}\log_2\frac{3}{2}+\frac{1}{3}\log_2 3", "average surprise: each class's proportion times log(1/proportion)",
     "The entropy is two thirds times log of three halves, plus one third times log of three."),
    (r"H=0.667\times0.585+0.333\times1.585", "log2(3/2) = log2 3 - log2 2 = 1.585 - 1 = 0.585",
     "The log of three halves is the log of three minus the log of two, which is one point five eight five minus one, so zero point five eight five. The log of three is one point five eight five."),
    (r"H=0.390+0.528=0.918\ \mathrm{bits}", "the root of the 9-patient tree (slide 53)",
     "So the entropy of the root is zero point three nine zero plus zero point five two eight, equals zero point nine one eight bits. That is the number to beat: we want a split whose weighted entropy is lower."),
], legend=[(r"H", "entropy of the node"), (r"\log_2 3", "= 1.585"), (r"\log_2\frac{3}{2}", "= 0.585")], size=54)
SCENES += [
    S(custom("Candidate 1: temperature < 38", p_split9(1, 1)),
      "Now try candidates. Candidate one: temperature below thirty eight. The left child gets the patients at thirty six point five, thirty seven, thirty seven point two and thirty seven point five: four patients, all healthy, a pure node. "
      "The right child gets the other five: two healthy, at thirty eight point five and thirty nine point five, and three sick."),
]
SCENES += derivation_steps("Entropy of the right child", [
    (r"p=(\frac{2}{5},\frac{3}{5})\ \Rightarrow\ H=\frac{2}{5}\log_2\frac{5}{2}+\frac{3}{5}\log_2\frac{5}{3}", "2 healthy and 3 sick out of 5",
     "The right child has two healthy and three sick, so the proportions are two fifths and three fifths. Its entropy is two fifths times log of five halves, plus three fifths times log of five thirds."),
    (r"H=0.4\times1.322+0.6\times0.737=0.529+0.442=0.971", "log2 2.5 = 1.322 and log2(5/3) = 0.737",
     "The log of five halves is one point three two two, and the log of five thirds is zero point seven three seven. Zero point four times one point three two two is zero point five two nine, and zero point six times zero point seven three seven is zero point four four two. "
     "Together: zero point nine seven one bits. Nearly a fifty fifty mix, so nearly one bit."),
], legend=[(r"H", "entropy of the right child"), (r"\log_2 2.5", "= 1.322"), (r"\log_2\frac{5}{3}", "= 0.737")], size=56)
SCENES += [
    S(custom("Candidate 1: weighted entropy", p_split9(1, 3)),
      "The left child is pure: entropy zero, and it holds four of the nine patients. The right child has entropy zero point nine seven one, and holds five of nine. The weighted entropy is four ninths times zero, plus five ninths times zero point nine seven one, which is zero point five three nine. "
      "It dropped from zero point nine one eight."),
    S(custom("Candidate 2: coughs < 10", p_split9(2, 1)),
      "Candidate two: coughs per minute below ten. The left child holds three patients, with eight, three and six coughs: all healthy, pure. "
      "The right child holds the other six: three healthy, with fourteen, thirteen and twenty two coughs, and three sick. A perfect fifty fifty mix."),
    S(custom("Candidate 2: weighted entropy", p_split9(2, 3)),
      "The left child has entropy zero, the right child has entropy one bit. Weights: three ninths and six ninths. The weighted entropy is three ninths times zero plus six ninths times one, which is zero point six six seven."),
    S(custom("Comparing the two candidates", p_drop(3)),
      "Compare. The root has zero point nine one eight. Coughs below ten gives zero point six six seven, temperature below thirty eight gives zero point five three nine. Lower is better, so we choose temperature below thirty eight. The lecture only shows these two candidates, but I checked every threshold on both features, and zero point five three nine really is the smallest available."),
    S(custom("Growing the tree: a pure child becomes a leaf", p_tree9(2)),
      "Let's draw it. The root asks: is the temperature below thirty eight? The left child holds four healthy patients, so it is pure: we stop, and it becomes a leaf that predicts healthy. Nothing more to learn there."),
    S(custom("Growing the tree: the second split", p_tree9(3)),
      "The right child is still mixed: two healthy, three sick. We repeat the procedure on just these five patients. Try coughs below ten: the left side gets the two healthy patients, with three and six coughs, and the right side gets the three sick patients, with fifteen, twelve and twenty coughs. "
      "Both children are pure, so the weighted entropy is zero. Nothing can beat zero, so this is the best split."),
    S(custom("Growing the tree: the final tree", p_tree9(4)),
      "Now every leaf is pure. The final tree: temperature below thirty eight, healthy. Otherwise coughs below ten, healthy, else sick. It is the same tree as the lecture's slide forty one, and it classifies all nine patients correctly."),
    S(custom("Entropy along the way", p_drop(4)),
      "Watch the weighted entropy along the way: zero point nine one eight at the root, zero point five three nine after the first split, and zero after the second. Each greedy step makes the leaves purer, which is exactly what the criterion asks for."),
    S(bullets("When do we stop growing a branch?", [
        "The node is pure: all samples have the same label (recitation step 1). Make a leaf with that label.",
        "The maximum depth D is reached (a limit). Make a leaf with the majority label.",
        "Too few samples are left in the node (another limit).",
        "No split lowers the entropy below the parent's (the XOR case): stop and make a leaf."]),
      "When do we stop growing a branch? The lecture gives three reasons: the node is pure, the maximum depth is reached, or too few samples are left; the recitation's algorithm has the first two as its steps one and two. And a fourth: when no split beats the entropy of the parent, as in the XOR example. In all cases the node becomes a leaf with the majority label."),
]
SCENES += pause_question(
    "In the nine-patient example, suppose a node contains 1 healthy and 4 sick patients. What is its entropy in bits? (log2 5 = 2.322, log2(5/4) = 0.322)",
    ["0.5", "0.722", "0.971", "1"], 1,
    "p = (1/5, 4/5). H = 1/5 x log2 5 + 4/5 x log2(5/4) = 0.2 x 2.322 + 0.8 x 0.322 = 0.464 + 0.258 = 0.722 bits (the same number as for the 15 faces: 12 vs 3 is also 4 to 1).",
    "Pause and think. A node contains one healthy and four sick patients. What is its entropy in bits? You may use: log base two of five is two point three two two, and log base two of five fourths is zero point three two two.",
    "The answer is B, zero point seven two two. The proportions are one fifth and four fifths: one fifth times two point three two two is zero point four six four, and four fifths times zero point three two two is zero point two five eight. Together zero point seven two two, the same as the fifteen faces, because twelve against three is also four to one.")

# ---------------- Chapter 7: Leaves and the algorithm ----------------
SCENES += [
    S(bullets("Leaf node", [
        "A sample that reaches a leaf gets the leaf's prediction.",
        "Hard version: the MAJORITY label of the training samples in the leaf.",
        "Probabilistic version: the VECTOR of class proportions (the empirical label distribution).",
        "A pure leaf predicts with certainty: (1, 0). An impure leaf with 2 healthy and 1 sick predicts healthy, or (2/3, 1/3)."]),
      "Now the details, starting with leaves. A sample that reaches a leaf gets the leaf's prediction. In the hard version, it is the majority label of the training samples in the leaf. "
      "In the probabilistic version, it is the vector of class proportions. A pure leaf predicts with certainty, one and zero. A leaf with two healthy and one sick predicts healthy, or two thirds, one third.",
      chapter="Leaves and the algorithm"),
    S(bullets("Practical details", [
        "Choose the depth D (or the number of leaves) and the number of children per node.",
        "Choose the selection criterion: accuracy or entropy.",
        "Do NOT check all possible thresholds: only values seen in the training data. One cut per sample, per feature.",
        "So at a node with n samples and d features: about n x d candidate splits."]),
      "Practical details from slide fifty six. We must choose the depth, or the number of leaves, and the number of children per node. We choose the criterion: accuracy or entropy. We do not check every real threshold, only the values in the training data, one cut per sample for each feature, since a threshold between two neighbours gives the same split. So a node with n samples and d features has about n times d candidate splits."),
    S(custom("The pseudo-code: one node", p_code(1)),
      "Slide fifty seven gives the pseudo-code for training one node: a recursive function that builds a node and calls itself for the children. Its inputs are the training samples that reached the node and the current depth. First the base case: if we reached the maximum depth, or the samples are pure, this node is a leaf, with the majority label, and we return it."),
    S(custom("The pseudo-code: the split and the recursion", p_code(3)),
      "Otherwise, the decision function loops over all dimensions and thresholds and returns the best split under our criterion, accuracy or entropy: the dimension, the threshold, and the samples of the children. We store the rule in the node. Then the recursion: build each child by calling the same function on its own samples, with the depth increased by one. Since the depth grows and is capped, it always ends."),
    S(bullets("The recitation's version", [
        "Input: dataset S, a criterion, and limits.",
        "1) All samples agree: return a leaf with the shared value. 2) A limit was reached: return a leaf with the majority vote.",
        "3) Otherwise (j, theta) = criterion(X, Y).",
        "4) T1 = tree on the samples with x_j > theta. 5) T2 = tree on the samples with x_j <= theta.",
        "6) Return a node 'x_j > theta' with children T1 and T2. (The figure draws T2 on the left: the left branch is the 'no' branch.)"]),
      "The recitation writes the same algorithm in six steps. One: if all samples agree, return a leaf. Two: if a limit was reached, return a leaf with the majority vote. Three: otherwise ask the criterion for the feature j and threshold theta. Four and five: build one tree on the samples with x j above theta, and one on those with x j at most theta. Six: return the node with both subtrees. Careful: the left branch in the drawing is the no branch."),
    S(custom("Tracing the code on the nine patients", p_tree9(4)),
      "Let's trace the code on our patients. First call, depth zero: nine patients, not pure, so the decision function picks temperature below thirty eight, giving four and five patient sets. The first child call: four patients, pure, so a healthy leaf. The second child call, depth one: five patients, mixed, so it splits on coughs below ten. Two more calls, both pure: two leaves. Done: three leaves."),
    S(bullets("Edge cases the slide's code ignores", [
        "A child with NO samples (a threshold at the extreme): there is nothing to take the majority of. Skip such splits.",
        "No split improves the entropy: the recitation's condition H_split < H(parent) stops the recursion here.",
        "Training is expensive (every node loops over features x thresholds); prediction is one root-to-leaf path.",
        "The result is greedy, not necessarily the best tree."]),
      "Edge cases the slide's code does not handle. A split that sends no samples to one child is useless, so skip it. If no split improves on the parent's entropy, the recitation's extra condition stops the recursion. And remember the cost: every node loops over all features and thresholds, so training is expensive, while prediction follows a single path. The result is greedy, not necessarily the best tree."),
]

# ---------------- Chapter 8: Gini and reading a tree ----------------
SCENES += [
    S(custom("Gini impurity: a cheaper cousin of entropy", p_gini_curve(0)),
      "Entropy needs logarithms, and logarithms are slowish to compute. The recitation presents a second criterion, the Gini impurity, which does the same job with only multiplication. Here is its curve for two classes, as a function of the fraction p of positive samples. "
      "It is zero at both ends, where the node is pure, and highest in the middle: zero point five at a fifty fifty mix.",
      chapter="Gini and reading a tree"),
    S(custom("Gini impurity: a cheaper cousin of entropy", p_gini_curve(1)),
      "And here, in cyan, is the entropy. The shapes are nearly the same arch. Gini is about half as tall, and needs no logarithm. So in practice both pick very similar splits, and Gini is usually faster. "
      "The recitation says exactly this: often similar to entropy, usually faster because there are no logs."),
]
SCENES += derivation_steps("Gini impurity of a node", [
    (r"\mathrm{Gini}(B)=1-\sum_{k\in\mathrm{classes}}p_B(k)^2", "p_B(k) = fraction of the samples in box B that have class k",
     "The recitation's definition. For a box B, take the proportion of each class k, square it, add the squares, and subtract the total from one. Meaning: pick two samples from the box at random; the Gini impurity is the chance that their labels differ."),
    (r"\mathrm{pure}:\ 1-1^2=0\qquad \mathrm{half\ and\ half}:\ 1-\left(\frac{1}{4}+\frac{1}{4}\right)=0.5", "two classes: the smallest and the largest value",
     "A pure node: one class has proportion one, so the Gini is one minus one, zero. A fifty fifty mix: one half squared is one quarter, two of them make one half, so the Gini is one half. For two classes, the Gini ranges from zero to one half."),
    (r"6\ \mathrm{sick},\ 2\ \mathrm{healthy}:\ 1-\left(\frac{9}{16}+\frac{1}{16}\right)=1-\frac{10}{16}=0.375", "the same node as in the entropy example (0.811 bits)",
     "Our familiar node, six sick and two healthy: proportions three quarters and one quarter, squares nine sixteenths and one sixteenth, adding to ten sixteenths. One minus ten sixteenths is zero point three seven five. The entropy was zero point eight one one bits: different numbers, same ordering."),
    (r"C\ \mathrm{equal\ classes}:\ 1-C\cdot\frac{1}{C^{2}}=1-\frac{1}{C}", "the maximum for C classes: 0.5 for C=2, 0.75 for C=4",
     "With C equally likely classes, each proportion is one over C, and C squares of one over C squared add up to one over C. So the largest Gini is one minus one over C: a half for two classes, three quarters for four. Like entropy, it is largest when everything is mixed equally."),
], legend=[(r"B", "a box (a node's samples)"), (r"p_B(k)", "proportion of class k in B"), (r"C", "number of classes")], size=50)
SCENES += [
    S(custom("Entropy versus Gini on the nodes we know", p_tab(["node", "entropy (bits)", "Gini"], [["pure (8 + 0)", "0", "0"], ["6 vs 2", "0.811", "0.375"], ["4 vs 4", "1", "0.5"], ["12 vs 3 (the 15 faces)", "0.722", "0.32"], ["7 vs 3 (above split A)", "0.881", "0.42"]], 5, [560, 1150, 1500], cw=760, note="Same ordering everywhere: pure is lowest, a 50-50 mix is highest. Only the scale differs.")),
      "Compare the two on nodes we know. Pure: zero for both. Six against two: entropy zero point eight one one, Gini zero point three seven five. Four against four: one bit, and a half. The fifteen faces, twelve against three: zero point seven two two, and zero point three two. The node above split A, seven against three: zero point eight eight one, and zero point four two. Same ordering: pure lowest, fifty fifty highest. Only the scale differs."),
]
SCENES += derivation_steps("Split score with Gini: the 15 faces", [
    (r"\mathrm{score}=\frac{|B_1|}{|B|}\mathrm{Gini}(B_1)+\frac{|B_2|}{|B|}\mathrm{Gini}(B_2)", "same recipe as entropy: weighted average of the children, lowest wins",
     "For splitting, we use the same recipe as for entropy: the weighted average of the two children's impurities, and the lowest wins. Let's rerun the fifteen faces."),
    (r"\mathrm{before}:\ 1-(0.8^2+0.2^2)=0.32", "12 happy and 3 frowns",
     "Before any split: proportions zero point eight and zero point two. One minus zero point six four minus zero point zero four is zero point three two."),
    (r"A:\ \frac{10}{15}\cdot 0.42+\frac{5}{15}\cdot 0=0.28", "above A: (0.7, 0.3) gives 1 - 0.49 - 0.09 = 0.42; below A is pure",
     "Split A. Above A the proportions are zero point seven and zero point three, so the Gini is one minus zero point four nine minus zero point zero nine, which is zero point four two. Below A is pure. Weighted: ten fifteenths times zero point four two, which is zero point two eight."),
    (r"B:\ \frac{14}{15}\cdot 0.337+\frac{1}{15}\cdot 0=0.314\ \Rightarrow\ \mathrm{choose\ A}", "above B: (11/14, 3/14) gives 1 - 0.617 - 0.046 = 0.337",
     "Split B. Above B: eleven fourteenths and three fourteenths. The squares are zero point six one seven and zero point zero four six, so the Gini is zero point three three seven. Weighted by fourteen fifteenths: zero point three one four. Zero point two eight is lower, so Gini also picks A, just as entropy did."),
], legend=[(r"B_1,B_2", "the two children"), (r"|B|", "number of samples in the box"), (r"\mathrm{Gini}", "1 minus the sum of squared proportions")], size=50)
SCENES += derivation_steps("Split score with Gini: the 9 patients", [
    (r"\mathrm{root}:\ 1-\left(\frac{4}{9}+\frac{1}{9}\right)=\frac{4}{9}=0.444", "6 healthy, 3 sick: proportions 2/3 and 1/3",
     "On the nine patients. The root has proportions two thirds and one third. The squares are four ninths and one ninth, so the Gini is one minus five ninths, which is four ninths, zero point four four four."),
    (r"\mathrm{temp}<38:\ \frac{4}{9}\cdot0+\frac{5}{9}\cdot0.48=0.267", "right child (2 healthy, 3 sick): 1 - (0.16 + 0.36) = 0.48",
     "Temperature below thirty eight: the left child is pure, Gini zero. The right child has proportions two fifths and three fifths, so one minus zero point one six minus zero point three six is zero point four eight. Weighted by five ninths: zero point two six seven."),
    (r"\mathrm{coughs}<10:\ \frac{3}{9}\cdot0+\frac{6}{9}\cdot0.5=0.333\ \Rightarrow\ \mathrm{temp}<38\ \mathrm{wins}", "the 3+3 child has Gini 0.5",
     "Coughs below ten: the left child is pure. The right child is three against three, Gini zero point five. Weighted by six ninths: zero point three three three. "
     "Temperature below thirty eight wins again, with zero point two six seven, the same choice as with entropy."),
], legend=[(r"\mathrm{Gini}", "impurity of a node"), (r"\frac{5}{9}", "share of the samples in the right child"), (r"0.48", "Gini of a 2 vs 3 node")], size=50)
SCENES += pause_question(
    "What is the Gini impurity of a node with 3 healthy and 1 sick sample?",
    ["0", "0.25", "0.375", "0.5"], 2,
    "p = (3/4, 1/4): Gini = 1 - (9/16 + 1/16) = 1 - 10/16 = 0.375. Same as the 6 vs 2 node: only the proportions matter.",
    "Pause and think. What is the Gini impurity of a node with three healthy and one sick sample? Gini is one minus the sum of the squared proportions.",
    "The answer is C, zero point three seven five. The proportions are three quarters and one quarter. The squares are nine sixteenths and one sixteenth, which add up to ten sixteenths. One minus ten sixteenths is zero point three seven five. "
    "It is the same as the six against two node, because Gini, like entropy, depends only on the proportions.")
SCENES += [
    S(custom("Reading a real tree: the root", p_sktree(0)),
      "Now let's read a real tree. The recitation trains a tree with scikit-learn on four hundred points in the unit square: two hundred fifty three of class zero and one hundred forty seven of class one. The library prints for each node the question, the gini value, the number of samples, and the class counts, class zero first. The root asks: is x one at most zero point four one? Gini zero point four six, samples four hundred, counts two fifty three and one forty seven.",
      pause=0.7),
    S(custom("Reading a real tree: the first split", p_sktree(1)),
      "The true branch, x one at most zero point four one, leads to a leaf with one hundred eighty two samples, all class zero: counts one eighty two and zero, gini zero. A pure leaf. "
      "The other branch has two hundred eighteen samples: seventy one of class zero and one forty seven of class one, gini zero point four four, so it is still mixed."),
    S(custom("Reading a real tree: the second split", p_sktree(2)),
      "That node asks: is x two at most zero point six? The answer false leads to a pure leaf of ninety two samples, all class one. The answer true leads to a node with one hundred twenty six samples: seventy one against fifty five, gini zero point four nine, almost a fifty fifty mix."),
    S(custom("Reading a real tree: the impure leaf", p_sktree(4)),
      "That node asks: is x two at most zero point four? The no branch is a pure leaf of forty four samples of class zero. The yes branch is a leaf of eighty two samples: twenty seven of class zero and fifty five of class one, gini zero point four four. It is impure because the tree reached its depth limit of three, so it predicts the majority, class one, and misclassifies the twenty seven class zero samples. That does not mean the tree is wrong: it means we stopped. Pure leaves, with gini zero, make no mistakes on the training set."),
]
SCENES += derivation_steps("Check the printed numbers", [
    (r"\mathrm{Gini}(\mathrm{root})=1-\left(\frac{253}{400}\right)^{2}-\left(\frac{147}{400}\right)^{2}", "253/400 = 0.6325 and 147/400 = 0.3675",
     "We can check the printed gini. The root has two hundred fifty three of class zero and one forty seven of class one, out of four hundred: proportions zero point six three two five and zero point three six seven five."),
    (r"=1-(0.400+0.135)=0.465", "the slide prints 0.46",
     "The squares are zero point four zero zero and zero point one three five. One minus zero point five three five is zero point four six five: the slide's zero point four six."),
    (r"\mathrm{Gini}(218)=1-(0.326^{2}+0.674^{2})=1-(0.106+0.454)=0.439", "71/218 = 0.326 and 147/218 = 0.674",
     "The node with two hundred eighteen samples: seventy one over two eighteen is zero point three two six, one forty seven over two eighteen is zero point six seven four, and the gini is zero point four three nine, printed as zero point four four. The counts add up too: one eighty two plus two eighteen is four hundred."),
], legend=[(r"\mathrm{Gini}", "impurity printed as gini"), (r"253,147", "counts of class 0 and class 1"), (r"400", "samples at the root")], size=48)
SCENES += [
    S(custom("The same tree as a partition", p_skplane(0)),
      "Here is the same tree as a picture. The first cut is the vertical line at zero point four one: everything to its left is class zero, one hundred eighty two samples. To its right, two horizontal cuts, at zero point six and at zero point four. "
      "Above zero point six: class one. Between zero point four and zero point six: class zero. Below zero point four: the impure box, predicted class one. Four boxes, one for each leaf."),
    S(custom("Depth 4: one more cut", p_skplane(1)),
      "Now let the tree grow one more level. The impure leaf with twenty seven and fifty five is cut by x one at most zero point six into two pure leaves: twenty seven of class zero, fifty five of class one. "
      "All leaves are pure, and the training error is zero. Remember this: a deep enough tree can always reach zero training error. Is that good news? Not necessarily."),
]

# ---------------- Chapter 9: Depth and Exercise 2 ----------------
SCENES += [
    S(bullets("Class strength: how powerful are trees?", [
        "Decision trees are an extremely strong hypothesis class.",
        "If we do not limit the class, each sample can sit in its own box and is always labelled correctly.",
        "That is the 'M boxes' class of the lecture: infinite VC dimension, so NOT PAC learnable (fundamental theorem).",
        "A tree with at most L leaves can shatter any L distinct points: VCdim grows with the number of leaves."]),
      "Now the question of strength. Decision trees are an extremely strong hypothesis class. Unlimited, each training sample can sit in its own box and be labeled correctly. That is the class of M boxes from the lecture: infinite VC dimension, so by the fundamental theorem not PAC learnable. In general a tree with at most L leaves can shatter any L distinct points, so the VC dimension grows with the number of leaves. Power without limits is overfitting.",
      chapter="Depth and Exercise 2"),
    S(custom("Class strength: an unlimited tree", p_overfit_boxes(1)),
      "The recitation shows it on the same data with noise added. An unlimited tree carves a tiny box around every single point. Every training point is correct, but the boundary is wildly complicated, and it follows the noise, not the truth. That is overfitting."),
    S(custom("Class strength: a depth-limited tree", p_overfit_boxes(2)),
      "Now limit the depth. The tree makes just a few cuts. A few training points are misclassified, but the shape matches the real distribution much better, so it will do better on new data. "
      "We control the strength of the class with hyperparameters, and the depth is the main one."),
    S(custom("Choosing the depth", p_depth_curve(2)),
      "The typical picture, schematic. As the maximum depth grows, the training error keeps falling to zero; the validation error falls at first, then rises as the tree fits noise. Too shallow underfits, too deep overfits. So we choose the depth on a validation set: train a tree for each depth and compare by validation accuracy. Even if the tree was built with entropy, validation just measures accuracy. The depth is a hyperparameter, not learned by the training procedure."),
    S(bullets("Hyperparameters of a decision tree (recitation)", [
        "criterion: entropy, Gini, or accuracy.",
        "max depth: the longest path from root to leaf.",
        "max leaf nodes, and min leaf size (samples per leaf).",
        "min split size (samples needed to split a node), and max features (features tried per node).",
        "All of them restrict the class: a smaller class overfits less. Choose them on a validation set."]),
      "The recitation lists the hyperparameters that control the hypothesis class. The criterion. The maximum depth. The maximum number of leaf nodes. The minimum leaf size, and the minimum number of samples needed to split a node. And the maximum number of features tried at each node. "
      "Every one of these restricts the class, making the tree less able to overfit. They are all chosen on a validation set."),
]
SCENES += pause_question(
    "A decision tree reaches 0% training error with a very deep tree, but its validation error is high. What is the best fix?",
    ["Limit the depth (or the number of leaves) and choose it on the validation set", "Make the tree even deeper", "Use only the training set to choose the depth", "Remove the validation set"], 0,
    "A deep tree overfits. Limiting depth or leaves shrinks the class. Choose the limit on validation data: training error only falls with depth.",
    "Pause and think. A decision tree reaches zero percent training error with a very deep tree, but its validation error is high. What is the best fix?",
    "The answer is A. A very deep tree overfits. Limit the depth, or the number of leaves, and choose the limit on the validation set. Never choose it with the training error, because the training error only goes down as the tree grows. "
    "Careful: this is the opposite direction from kNN, where a larger k means a smoother, less flexible model.")

# ---------------- Exercise 2, trees part ----------------
SCENES += [
    S(bullets("Exercise 2, Part 6: decision trees", [
        "Data: about 30K US cities, features longitude and latitude, label = the state (about 50 classes).",
        "Task: train 24 trees: max_depth in {1, 2, 4, 6, 10, 20, 50, 100} x max_leaf_nodes in {50, 100, 1000}.",
        "Save every model with its training, validation and test accuracy.",
        "Q1: best validation tree and its test accuracy. Q2: does it generalize? Is the validation set enough to choose?"]),
      "Exercise two has a trees part. The data are about thirty thousand US cities, with longitude and latitude as features and the state as the label, about fifty classes. You train twenty four trees, eight maximum depths times three maximum leaf counts, and keep each one's training, validation and test accuracy. Question one asks for the tree with the best validation accuracy and its test accuracy. Question two asks whether it generalizes, and whether the validation set is enough to choose when several trees are nearly tied: validation accuracy is noisy."),
    S(custom("Exercise 2, Q3: are 50 leaves enough?", p_states(0)),
      "Question three: there are fifty states, and each leaf predicts one state. Can fifty leaf nodes reach perfect accuracy? A state is rarely a rectangle. Here is a state with slanted borders."),
    S(custom("Exercise 2, Q3: are 50 leaves enough?", p_states(1)),
      "A tree can only cover it with a stack of axis aligned rectangles, so one state needs several leaves. States with slanted borders, holes or enclaves need even more. So fifty leaves are not enough: you need more leaves than classes. "
      "This is the poor inductive bias for diagonals that we met earlier."),
    S(bullets("Exercise 2, Q4-Q8", [
        "Q4: colour the map with the predictions of the best tree. Each class is a union of axis-aligned rectangles.",
        "Q5: best tree with only 50 leaf nodes: fewer rectangles, a coarser map (underfitting).",
        "Q6: best tree with max_depth <= 6: at most 2^6 = 64 leaves; compare how the space is divided.",
        "Q7: a random forest of 300 trees, depth 6. Q8 (bonus): XGBoost. Both belong to the next video (ensembles)."]),
      "Questions four to six: how trees see the world. Colour the map with the predictions: each class is a union of axis aligned rectangles. With only fifty leaves you get fewer rectangles and a coarser map: underfitting. With depth limited to six, the tree has at most two to the sixth, sixty four leaves. Question seven, the random forest, and question eight, the XGBoost bonus, belong to the next video on ensembles."),
]

# ---------------- Chapter 10: Exam workshop and wrap-up ----------------
SCENES += [
    S(slide_image(EXA, 3, "2026 Moed A, Question 2 (6 points): tree versus kNN (English version).", "Exam workshop: Moed A, Question 2", crop=(0.10, 0.325, 0.90, 0.63), zoom_box=(120, 230, W - 120, 1010)),
      "Now the exam workshop. Important for the exam: The lecturer's twenty twenty six Moed A, question two, six points. A dataset of N examples of dimension d. For a natural number k, choose between a decision tree with maximum depth k and kNN with parameter k, using naive brute force search. For parts a and b, N and d are much larger than k. Part a: which has the lower training time? Part b: which has the lower prediction time for a new point? Part c: if we increase k significantly, how does the risk of overfitting change in each? Justify.",
      exam=EXN, chapter="Exam workshop and wrap-up"),
    S(custom("Moed A Q2: the answers", p_tab(TVK_H, TVK_R, 1, [300, 880, 1500], y0=215, rowh=215, size=31, cw=560)),
      "Part a, two points. Which has the lower training time? kNN. Its training is just storing the data: no computation. The tree must build many nodes, and at every node go over all the features of every sample, and compute the entropy, or the accuracy, of each possible split. "
      "That is exactly the loop from this video.", exam=EXN),
    S(custom("Moed A Q2: the answers", p_tab(TVK_H, TVK_R, 2, [300, 880, 1500], y0=215, rowh=215, size=31, cw=560)),
      "Part b, two points. Which predicts faster? The tree. A new sample passes through at most k nodes, one feature comparison in each, and ends at a leaf. kNN must compute the distance to all N data points, which costs order N times d, then pick the k smallest and vote. "
      "The official answer says: in any implementation, much more than k operations.", exam=EXN),
    S(custom("Moed A Q2: the answers", p_tab(TVK_H, TVK_R, 3, [300, 880, 1500], y0=215, rowh=215, size=31, cw=560)),
      "Part c, two points, and this is the trap: the same letter k means opposite things. For the tree, k is the depth: a bigger k is a more expressive tree that fits the training set easily, so a high risk of overfitting. For kNN, k is the number of neighbours: a bigger k means a less expressive, less sensitive model, higher bias and lower variance, so a lower risk of overfitting.", exam=EXN),
    S(slide_image(EXAA, 2, "The official answer (in Hebrew): kNN trains faster, the tree predicts faster, a deeper tree overfits more, a larger k overfits less.", "The official answer to Question 2", crop=(0.04, 0.07, 0.96, 0.345), zoom_box=(120, 230, W - 120, 1010)),
      "Here is the official answer, in Hebrew, matching what we just said. The grading is two points per part, so one decisive sentence plus the reason is enough: kNN, because it only stores the data; the tree, because it needs at most k comparisons; and for part c, opposite directions with the justification.",
      exam=EXN),
    S(bullets("How to write the Question 2 answer", [
        "(a) kNN. Training = storing the data; the tree loops over features x samples x thresholds at every node.",
        "(b) Tree. At most k comparisons. kNN: N x d distances, then k smallest.",
        "(c) Tree: overfitting risk goes UP with depth. kNN: risk goes DOWN with k.",
        "Name the trap: the same k, opposite effect. State bias and variance for kNN."]),
      "How to write it. One decisive sentence for each part, then the reason. A: kNN, since training is just storing. B: the tree, at most k comparisons versus N times d distances. "
      "C: the tree overfits more with a bigger k, kNN overfits less, and mention bias and variance for kNN. A clear sentence on why the two k's act in opposite ways shows you understood the trap.",
      exam=EXN),
]
SCENES += [
    S(bullets("Older exam: 2022 Moed A, Q1 (CART complexity)", [
        "Question: worst-case time to TRAIN a CART tree on m points in R^d with maximum depth D, and to PREDICT one sample.",
        "At a node with n samples: for every feature, sort the n values and scan the thresholds: O(d n log n) for the best split.",
        "One level of the tree partitions the m samples, so a level costs O(d m log m); D levels give O(D d m log m).",
        "Prediction: one root-to-leaf path, one comparison per node: O(D). (Our solution: there is no official one.)"]),
      "A secondary exam, to practise: twenty twenty two Moed A, question one, the worst case time to train a tree on m points in d dimensions with maximum depth D, and to predict. At one node with n samples, for every feature, sort the values, n log n, and scan the thresholds: the best split costs d n log n. A level partitions the m samples, so it costs d m log m, and D levels give order D d m log m. Prediction is one path, one comparison per node: order D. This is our solution; there is no official one."),
    S(bullets("Older exam: 2022 Moed A, Q4 (rotated vs rescaled trees)", [
        "Three learners: q trees trained on X; trees trained on randomly ROTATED data X U_j; trees trained on randomly RESCALED data X D_j (positive diagonal).",
        "A tree is deterministic given the data: q trees on the same X are identical, so the vote is just one tree.",
        "Rescaling each feature by a positive constant does not change the best splits (x_j <= theta becomes c x_j <= c theta): same tree.",
        "Rotations change the axes, so the trees differ and the vote helps: G2 < G1 = G3 (answer 3, our solution)."]),
      "Another secondary one: twenty twenty two Moed A, question four. A tree is deterministic given the data, so q trees on the same data are one tree. Rescaling each feature by a positive number does not change the best splits, because a threshold just moves with the scale, so the rescaled trees equal the original. Rotating the data changes the axes, so those trees differ and voting helps. So the rotated version is better and the other two are equal: trees are invariant to positive rescaling of single features."),
    S(bullets("Older exams: pruning (2019 A, Q8), capacity (2018 A, Q5)", [
        "2019 A Q8: full tree T_k of depth k, pruning E(k, alpha) = min over subtrees of training error + alpha x (number of leaves). Which statement is sometimes false?",
        "alpha = 0 gives the full tree and deeper trees fit better: E(k+1, 0) <= E(k, 0) always; 'E(k+1, 0) >= E(k, 0)' holds only with equality, so it is the one that is sometimes false (answer a).",
        "2018 A Q5: a tree with at most 10 leaves can isolate each of 8 distinct points, so it shatters any 8 distinct points: 'L(HS,T) is inside DT_10' is the false statement (answer A).",
        "Both are our solutions: no official answers."]),
      "And two more. Twenty nineteen Moed A, question eight, on cost complexity pruning: the objective is the training error plus alpha times the number of leaves. With alpha zero we keep the full tree, and a deeper tree can only fit the training data better, so the statement that holds only with equality is the one that is sometimes false. Twenty eighteen Moed A, question five: a tree with ten leaves can isolate each of eight distinct points, so it shatters any eight points, while a boosted vote of oblique half spaces is not such a tree. Our solutions; no official ones."),
]
SCENES += [
    S(bullets("Common mix-ups", [
        "Accuracy ties do NOT mean equal quality: entropy and Gini see purity. LOWER weighted impurity is better. Entropy ranges 0 to 1 bit, Gini 0 to 1/2.",
        "Entropy is 0 for a PURE node, maximal for a 50-50 mix, and depends only on proportions. Weight each child by its share, never a plain average.",
        "A tree makes only RECTANGLES. Depth D means at most 2^D leaves. Greedy means best question NOW, not the best tree.",
        "A leaf predicts the MAJORITY label. A printed leaf [27, 55] is impure: it predicts class 1 and the 27 are training mistakes.",
        "The same letter k: tree depth, bigger = MORE overfitting; kNN neighbours, bigger = LESS. Tree: slow to train, fast to predict. kNN: the opposite.",
        "Choose depth and criterion on a VALIDATION set, never on training error."]),
      "Common mix-ups. A tie in accuracy does not mean equal quality: for entropy and Gini, lower weighted impurity is better. Entropy is zero for a pure node, highest for a fifty fifty mix, and each child is weighted by its share. A tree makes only rectangles, depth D means at most two to the power of D leaves, and greedy is not optimal. A leaf predicts its majority label: a printed leaf with counts twenty seven and fifty five predicts class one. The same letter k acts in opposite ways: a deeper tree overfits more, more neighbours overfit less. Choose depth on validation, never on training error.",
      chapter=None),
    S(bullets("Summary", [
        "Axis-aligned rules = boxes; a tree = nested stumps. Greedy: best (feature, threshold) at each node, leaf = majority. Poor bias for diagonals.",
        "Accuracy ties the 15 faces. Surprise = log(1/p); entropy = average surprise; split score = weighted entropy of the children, lowest wins (9 patients: 0.918, 0.539, 0).",
        "Gini = 1 - sum p^2 picks the same splits, without logs. A leaf is pure or predicts its majority.",
        "Unlimited trees overfit (infinite VC): limit depth and leaves, choose on validation.",
        "2026 Moed A Q2: kNN trains faster, the tree predicts faster; bigger k: the tree overfits more, kNN less."]),
      "Let's summarize. Axis aligned rules are boxes, and a tree is nested stumps trained greedily, with the majority label at the leaves; the bias is poor for diagonals. Accuracy can tie splits of different purity. Surprise is log of one over p, entropy is the average surprise, and the split score is the weighted entropy of the children: on the nine patients, zero point nine one eight, then zero point five three nine, then zero. Gini picks the same splits without logarithms. Unlimited trees overfit, so we limit depth and choose it on validation. And the lecturer's question: kNN trains faster, the tree predicts faster, and a bigger k overfits more for the tree, less for kNN."),
    S(bullets("Answer from memory before video 8", [
        "1. Why does accuracy tie A and B in the 15 faces, and which does entropy choose? Write the entropy and the weighted split score, and compute them for 6 sick and 2 healthy.",
        "2. Write the training function from memory (base case, decision function, recursion). Write the Gini impurity.",
        "3. 2026 Moed A Q2: answer parts a, b and c, and name the trap. Why does an unlimited tree overfit, and how do we choose the depth?",
        "Then try the questions under this video, and the exam practice list."]),
      "Before video eight, answer from memory. One: why does accuracy tie A and B in the fifteen faces, which does entropy choose, and what are the entropy and the weighted split score for six sick and two healthy? Two: write the training function and the Gini impurity. Three: solve the lecturer's question two, name the trap, and say why an unlimited tree overfits. Next: bagging, boosting and random forests."),
]

QUESTIONS = [{'q': 'Which model has the lower TRAINING time: a decision tree with maximum depth k, or kNN with parameter k (brute force)?',
  'options': ['kNN: training is just storing the data',
              'The tree: it only needs to store k thresholds',
              'They are equal',
              'It depends on k only'],
  'answer': 0,
  'exam': True,
  'explain': 'kNN does no work at training time. A tree must, at every node, loop over all features and all candidate thresholds and score '
             'each split. (Like 2026 Moed A, Q2a.)'},
 {'q': "In the lecture's 15 faces example (12 happy, 3 frowns), why does accuracy give the same score, 12/15, to split A and split B?",
  'options': ['The majority label is happy on both sides of both splits',
              'Both splits have the same number of faces below the line',
              'Accuracy ignores the frowns',
              'Both splits are perfectly pure'],
  'answer': 0,
  'explain': "Every child predicts its majority, which is 'happy', so each split gets exactly the 12 happy faces right. Accuracy cannot "
             'see that A isolated a pure region of 5 faces.'},
 {'q': 'What is the entropy, in bits, of a node with 1 sick and 3 healthy samples? (log2 4 = 2, log2(4/3) = 0.415)',
  'options': ['0', '0.811', '1', '2'],
  'answer': 1,
  'exam': True,
  'explain': 'p = (1/4, 3/4): H = 1/4 x 2 + 3/4 x 0.415 = 0.5 + 0.311 = 0.811 bits.'},
 {'q': 'Open question: explain why greedy learning does not guarantee the best tree, and why we use it anyway.',
  'open': True,
  'explain': 'The best tree overall would require trying all trees (infinitely many): infeasible. The greedy method picks the best single '
             'stump at the current node and never revisits it, so an early choice can be suboptimal (for example XOR-like data, where no '
             'single question helps, but two together would). We use it because it is fast and works well in practice.'},
 {'q': 'A node with 8 samples is split into a left child with 2 samples (1 healthy, 1 sick) and a right child with 6 samples (all sick). '
       'What is the weighted entropy of the split, in bits?',
  'options': ['0', '0.25', '0.5', '1'],
  'answer': 1,
  'exam': True,
  'explain': 'Left: a 50-50 mix, H = 1 bit, weight 2/8. Right: pure, H = 0, weight 6/8. Score = 2/8 x 1 + 6/8 x 0 = 0.25 bits.'},
 {'q': "In the lecture's nine-patient example (6 healthy, 3 sick), which first split does the entropy criterion choose, and why?",
  'options': ['Temperature < 38: weighted entropy 0.539, lower than 0.667 for coughs < 10',
              'Coughs < 10: weighted entropy 0.667, lower than 0.539',
              'Either: they tie',
              'None: the root is already the best'],
  'answer': 0,
  'exam': True,
  'explain': 'Temperature < 38 gives 4/9 x 0 + 5/9 x 0.971 = 0.539; coughs < 10 gives 3/9 x 0 + 6/9 x 1 = 0.667. Lower is better.'},
 {'q': 'On the 15 faces (12 happy, 3 frowns), the entropy criterion gives (base 10) 0.217 before, 0.177 after A, 0.211 after B. Which '
       'split does it choose?',
  'options': ['A, the lowest weighted entropy', 'B, the highest', 'Neither: no split helps', 'It ties them, like accuracy'],
  'answer': 0,
  'exam': True,
  'explain': 'A lowers the score the most because it isolates a pure region of 5 faces; B only peels off one face. Accuracy tied them at '
             '12/15.'},
 {'q': 'Open question: four patients have temperatures 36 (healthy), 37 (healthy), 38 (sick), 39 (sick). Run the first greedy step with '
       'the entropy criterion on the threshold between 37 and 38, and say what the tree looks like.',
  'open': True,
  'explain': 'Root: 2 healthy, 2 sick, H = 1 bit. Threshold 37.5: left = {36, 37}, both healthy, H = 0; right = {38, 39}, both sick, H = '
             "0. Weighted score = 2/4 x 0 + 2/4 x 0 = 0 < 1, the best possible. The tree is the stump 'temperature < 37.5: healthy, else "
             "sick', and both children are pure leaves."},
 {'q': 'What is the Gini impurity of a node with 3 healthy and 1 sick sample?',
  'options': ['0', '0.25', '0.375', '0.5'],
  'answer': 2,
  'explain': 'p = (3/4, 1/4): Gini = 1 - (9/16 + 1/16) = 0.375. The 6 vs 2 node gives the same value.'},
 {'q': 'In a printed tree, a leaf shows gini = 0.44, samples = 82, value = [27, 55]. What does it predict, and how many of its training '
       'samples does it misclassify?',
  'options': ['Class 1; 27 mistakes', 'Class 0; 55 mistakes', 'Class 1; 0 mistakes', 'Class 0; 27 mistakes'],
  'answer': 0,
  'explain': 'value = [class 0 count, class 1 count]. The majority is class 1 (55), so the 27 class-0 samples are misclassified.'},
 {'q': 'A very deep tree has 0% training error but a high validation error. What should you do?',
  'options': ['Limit the depth or the number of leaves, and choose the limit on the validation set',
              'Make the tree deeper',
              'Choose the depth with the lowest training error',
              'Use the test set to choose the depth'],
  'answer': 0,
  'explain': 'A deep tree overfits. Limit the class (depth, leaves, min leaf size). Choose on validation data: training error only falls '
             'with depth, and the test set must stay untouched.'},
 {'q': 'N examples in R^d, N much larger than k and d much larger than k. Which has lower PREDICTION time: a decision tree of maximum '
       'depth k or brute-force kNN with parameter k?',
  'options': ['The tree: at most k comparisons, versus about N x d operations for kNN',
              'kNN: it needs only k operations',
              'They are equal',
              'kNN, because it needs no training'],
  'answer': 0,
  'exam': True,
  'explain': 'A tree sample follows one path of at most k nodes. kNN computes distances to all N points (order N x d), then selects the k '
             'smallest. (2026 Moed A, Q2b.)'},
 {'q': 'You increase k a lot. How does the risk of overfitting change for a decision tree of max depth k, and for kNN with k neighbours?',
  'options': ['Tree: up (more expressive). kNN: down (smoother, higher bias, lower variance)',
              'Both go up',
              'Both go down',
              'Tree: down. kNN: up'],
  'answer': 0,
  'exam': True,
  'explain': 'The same letter k has opposite effects: a deeper tree fits the training set more easily; more neighbours smooth the '
             'prediction. (2026 Moed A, Q2c.)'},
 {'q': 'Open question: solve 2026 Moed A, Question 2 in your own words: training time, prediction time, and what happens to '
       'overfitting when k grows, for a depth-k tree and for kNN.',
  'open': True,
  'exam': True,
  'explain': '(a) kNN trains faster: it only stores the data; the tree must at every node loop over all features of every sample and '
             'compute the entropy (or accuracy) of each split. (b) The tree predicts faster: at most k comparisons, versus about N x d '
             "operations for kNN's distances plus selecting the k smallest. (c) Tree: overfitting risk rises with k (more expressive, fits "
             'the training set). kNN: it falls with k (more neighbours, less expressive, higher bias, lower variance). (2026 Moed A, '
             'Q2.)'}]

EXAM_FOCUS = ['Entropy: compute it for a node from counts (0.811 for 6 vs 2, 1 for 50-50, 0 for pure) and say what it measures.',
 'Why accuracy is too greedy (15 faces) and what the tree-growing loop does at a node (features x thresholds, pick the best, recurse).',
 'What a tree can and cannot represent: unions of axis-aligned boxes, at most 2^D leaves, poor fit for diagonals.',
 'Compute the weighted entropy of a split from counts (children weighted by size), compare two splits, and pick the lower score.',
 'Run the greedy procedure on a tiny dataset: root entropy, score candidate splits, split, stop at pure leaves, draw the final tree.',
 'Explain why entropy beats accuracy (the 15 faces) and why the tree is greedy and costly to train but cheap to evaluate.',
 'Tree vs kNN: training time (kNN faster), prediction time (tree faster), and the opposite effect of k on overfitting. Know the reasons, '
 'not just the verdicts.',
 'Impurity computations: Gini and entropy of a node from counts, weighted score of a split, choosing the lower one.',
 'Why deep trees overfit, how depth and leaves are chosen (validation), and what a tree can and cannot represent (rectangles, 2^d leaves, '
 'shattering L points with L leaves).']

EXAM_PRACTICE = ['2026 Moed A, Question 2: decision tree of depth k vs kNN with parameter k: training time, prediction time, overfitting '
 '(exams/IML_2026_Moed_A.pdf, page 3); official answer: exams/IML_2026_Moed_A_Answer.pdf, page 2 (top). All three parts are solved '
 'in this video.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed A, Question 1 (Column 1): training and '
 'prediction complexity of CART (exams/67577_2022_2_1_1.pdf).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed A, Question 6 (Column 1): does the order '
 'of the training examples matter? CART gives the same tree for any order, since it only depends on the set of samples '
 '(exams/67577_2022_2_1_1.pdf).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2022 Moed A, Question 4 (Column 1): majority vote '
 'of trees on rotated or rescaled features (exams/67577_2022_2_1_1.pdf). Answer 3.',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 8: cost-complexity pruning '
 '(exams/67577_2019_2_1_1.pdf). Answer (a).',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2018 Moed A, Question 5: boosted stumps, halfspaces '
 'and trees with at most 10 leaves (exams/67577_2018_2_1_1.pdf). Answer A.']

RECITATION_PRACTICE = ['Recitation 4, slide 32: explain why the partition shown is NOT a valid decision tree partition (find the L-shaped region).',
 'Lecture 3, slide 44: redo the accuracy table for the 8 patients and check that the best threshold gives 8/8.',
 'Lecture 3, slides 45-50: for the 15 faces, compute the entropy of the whole node (0.722 bits) and of a node with 7 positives and 3 '
 'negatives (0.881 bits).',
 'Recitation 4, slide 34: show that equal proportions give entropy log n and a pure node gives 0.',
 'Lecture 3, slides 52-54 (the worked examples): redo the 15-face entropy numbers and the nine-patient tree from scratch.',
 'Recitation 4, slide 37: trace the entropy criterion algorithm on the XOR points and show it refuses to split.',
 'Recitation 4, slide 36: write the training algorithm of a tree from memory (steps 1 to 6).',
 'Recitation 4, slide 33: for the 10 points on the slide (3 blue, 7 red), list the candidate splits (one per sample, per axis) and compute '
 'the weighted entropy of one of them.',
 'Recitation 4, slides 30-31: read the printed depth-3 and depth-4 trees, and verify two of the gini values by hand (root 0.46, node of '
 '218 samples 0.44).',
 'Recitation 4, slide 38: compute the Gini impurity and the Gini split score for the 9-patient example and the 15 faces, and compare with '
 'entropy.',
 'Recitation 4, slides 39-42: explain with a picture why an unlimited tree overfits noisy data and how the hyperparameters fix it.',
 'Exercise 2, Section 6.2, Q3-Q6: why 50 leaves are not enough for 50 states, what the colouring of a tree looks like (unions of '
 'rectangles), and what limiting leaves or depth does.',
 'Exercise 3, 6.4 Q3-Q4: decision tree depth 2 vs depth 10, capacity, underfitting vs overfitting compared with logistic regression']

CHEATSHEET = ['Axis-aligned (AA) rule: M non-overlapping boxes with sides parallel to the axes, each with a label. A decision tree = a sequence of '
 'stumps; every AA rule is a tree.',
 'Tree: root, internal nodes (one stump each), leaves (a label). Depth D with 2 children each: at most 2^D leaves. Predict = follow ONE '
 'path, at most D comparisons.',
 'Greedy learning: at each node, loop over all features and all thresholds (values seen in training), pick the best stump, split, recurse. '
 'Leaf = majority label (or the class-proportion vector). Not guaranteed optimal.',
 'Accuracy rule: each child predicts its own majority. Too greedy: the 15 faces (12 +, 3 -) give 12/15 for both splits A and B.',
 'Surprise of an event with probability p: log2(1/p) bits. p = 1 gives 0, p = 1/2 gives 1, p = 1/8 gives 3, p -> 0 gives infinity.',
 'Entropy H(p) = sum_c p_c log2(1/p_c) = -sum_c p_c log2 p_c = average surprise. Pure node 0, equal proportions log2 C (1 bit for 2 '
 'classes). 6 vs 2: 0.811. 12 vs 3: 0.722.',
 'Split score = (n_L/n) H(L) + (n_R/n) H(R). Loop over all features and all thresholds (values seen in training); take the LOWEST. Pure '
 'child: 0.',
 '9 patients (6 healthy, 3 sick): root H = 0.918. temperature < 38: 4/9 x 0 + 5/9 x 0.971 = 0.539. coughs < 10: 3/9 x 0 + 6/9 x 1 = 0.667. '
 'Choose temperature < 38.',
 'Stop and make a leaf when: node pure, max depth D, too few samples, no split beats the parent. Leaf = majority label (or the vector of '
 'proportions).',
 'train_node(S, depth): if depth == depth_max or pure(S): leaf = majority(S). Else (dim, thr, children) = decision_function(S); recurse on '
 'each child with depth + 1.',
 'Gini(B) = 1 - sum_k p_k^2. Pure 0; 50-50 (two classes) 0.5; C equal classes 1 - 1/C. 6 vs 2: 0.375. 12 vs 3: 0.32. Interpretation: '
 'chance that two random samples from the node have different labels.',
 'Gini vs entropy: same arch shape, usually the same splits; Gini has no logarithm so it is faster. Entropy max = log2 C, Gini max = 1 - '
 '1/C.',
 'Class strength: an unlimited tree puts every sample in its own box (0 training error, infinite VC, not PAC learnable). A tree with at '
 'most L leaves shatters any L distinct points.',
 'Tree vs kNN (2026 Moed A Q2): kNN trains faster (just stores); the tree predicts faster (at most k comparisons vs N x d); bigger '
 'k: tree overfits MORE, kNN overfits LESS.']

FLASHCARDS = [{'front': 'What is an axis-aligned decision rule?',
  'back': 'A partition of the feature space into M non-overlapping boxes with sides parallel to the axes, each with a label. Every such '
          'rule can be written as a decision tree.',
  'exam': False},
 {'front': 'For which boundaries do axis-aligned rules have a good / poor inductive bias?',
  'back': 'Good for boxy boundaries (thresholds on single features). Poor for diagonal boundaries: a staircase of many boxes is needed.',
  'exam': False},
 {'front': 'Why can no decision tree produce an L-shaped region or a pinwheel partition?',
  'back': 'Each cut splits a whole current box in two, along one axis and across the entire box. Cuts that stop halfway are not allowed.',
  'exam': False},
 {'front': 'What does greedy tree learning do at a node?',
  'back': 'Loop over all features and all thresholds (values seen in training), score each split, take the best one, split, and recurse on '
          'the children. Leaf = majority label.',
  'exam': True},
 {'front': "Why is accuracy 'too greedy' as a split criterion?",
  'back': 'It only counts the majority in each child, so it ties splits of very different purity (15 faces: 12/15 for both A and B). It '
          'cannot see progress towards pure nodes.',
  'exam': False},
 {'front': 'What does a node output in the probabilistic version?',
  'back': 'The empirical label distribution: the vector of class proportions, e.g. (7/10, 3/10) above A and (1, 0) below A.',
  'exam': False},
 {'front': 'Surprise of an event with probability p?',
  'back': 'log2(1/p) bits. p = 1 gives 0, p = 1/2 gives 1 bit, p = 1/8 gives 3 bits, p near 0 gives a huge surprise (infinite at 0).',
  'exam': False},
 {'front': 'Entropy formula and its range?',
  'back': 'H(p) = -sum_c p_c log2 p_c = average surprise. 0 for a pure node, log2 C for equal proportions (1 bit for two classes).',
  'exam': True},
 {'front': 'Entropy of a node with 6 sick and 2 healthy?',
  'back': '3/4 x log2(4/3) + 1/4 x log2 4 = 0.311 + 0.5 = 0.811 bits.',
  'exam': True},
 {'front': 'Does the base of the logarithm matter for choosing a split?',
  'back': 'No: it only rescales the entropy (bits for base 2, base 10 on slide 52); the ranking of splits is unchanged.',
  'exam': False},
 {'front': 'Why does the log loss of a tree equal the weighted average entropy of its leaves?',
  'back': "A leaf with n samples predicting its proportions p_c gives each sample of class c surprise log(1/p_c), so the leaf's total is n "
          'x sum_c p_c log(1/p_c) = n x H(leaf). Sum over leaves, divide by N.',
  'exam': False},
 {'front': 'The entropy-based split score?',
  'back': '(n_L/n) H(L) + (n_R/n) H(R): the weighted average entropy of the two children. Loop over all features and thresholds, take the '
          'lowest.',
  'exam': True},
 {'front': '15 faces: before / after A / after B (base 10)?',
  'back': '0.217 / 0.177 / 0.211. Entropy picks A. Accuracy gave 12/15 to both.',
  'exam': False},
 {'front': 'Entropy of the root of the 9-patient example (6 healthy, 3 sick)?',
  'back': '0.918 bits = 2/3 x 0.585 + 1/3 x 1.585 = 0.390 + 0.528.',
  'exam': False},
 {'front': "9 patients: weighted entropy of 'temperature < 38' and of 'coughs < 10'?",
  'back': 'Temperature < 38: 4/9 x 0 + 5/9 x 0.971 = 0.539. Coughs < 10: 3/9 x 0 + 6/9 x 1 = 0.667. Lower wins: temperature < 38.',
  'exam': True},
 {'front': 'Final tree of the 9-patient example?',
  'back': 'Temperature < 38: healthy. Else coughs < 10: healthy, else sick. 3 pure leaves, weighted entropy 0.918 -> 0.539 -> 0.',
  'exam': False},
 {'front': 'Entropy of the right child (2 healthy, 3 sick)?',
  'back': '0.4 x log2 2.5 + 0.6 x log2(5/3) = 0.4 x 1.322 + 0.6 x 0.737 = 0.971 bits.',
  'exam': False},
 {'front': 'When do we stop splitting a node?',
  'back': "The node is pure, the max depth is reached, too few samples remain, or no split beats the parent's entropy. Then make a leaf "
          'with the majority label.',
  'exam': False},
 {'front': "Why must a split have H_split < H(parent) in the recitation's algorithm?",
  'back': 'A useless split (like XOR: 1 bit versus 1 bit) must not be taken. The condition makes the algorithm stop when no single '
          'question helps.',
  'exam': False},
 {'front': 'What does a leaf predict?',
  'back': 'The majority label of its training samples, or the vector of class proportions (the empirical label distribution).',
  'exam': False},
 {'front': 'Write train_node(S, depth) in words.',
  'back': 'If depth == depth_max or S is pure: leaf with majority(S). Else: (dim, threshold, child sets) = decision_function(S); store '
          'them; children = train_node(child set, depth + 1).',
  'exam': False},
 {'front': 'Does the order of the training examples change a CART tree? (2022 Moed A Q6)',
  'back': 'No. CART depends only on the set of samples (ties between equal splits are broken by feature or threshold order). SGD-trained '
          'networks do depend on the order.',
  'exam': False},
 {'front': 'Gini impurity of a node?',
  'back': 'Gini(B) = 1 - sum_k p_k^2. Pure 0, 50-50 two classes 0.5, C equal classes 1 - 1/C. The chance that two random samples from the '
          'node have different labels.',
  'exam': True},
 {'front': 'Gini of 6 sick and 2 healthy? Of 12 vs 3?',
  'back': '6 vs 2: 1 - (9/16 + 1/16) = 0.375. 12 vs 3: 1 - (0.64 + 0.04) = 0.32.',
  'exam': False},
 {'front': 'Gini versus entropy: how do they compare?',
  'back': 'Same arch shape (0 for pure, max for equal mixes) and usually the same splits. Gini has no logs, so it is faster. Entropy max '
          'log2 C, Gini max 1 - 1/C.',
  'exam': False},
 {'front': 'Gini split score on the 9 patients?',
  'back': 'Root 0.444. Temperature < 38: 5/9 x 0.48 = 0.267. Coughs < 10: 6/9 x 0.5 = 0.333. Same winner as entropy: temperature < 38.',
  'exam': False},
 {'front': "How do you read 'gini = 0.44, samples = 82, value = [27, 55]' in a printed tree?",
  'back': '82 samples reach the node: 27 of class 0 and 55 of class 1. The impurity is 0.44. It predicts the majority, class 1; the 27 are '
          'training mistakes.',
  'exam': False},
 {'front': "Why is an unlimited decision tree 'too strong'?",
  'back': 'Each sample can sit in its own box: 0 training error, infinite VC dimension, not PAC learnable; it follows the noise '
          '(overfitting).',
  'exam': False},
 {'front': 'Name the hyperparameters that restrict a decision tree.',
  'back': 'criterion, max depth, max leaf nodes, min leaf size, min split size, max features. Chosen on a validation set.',
  'exam': False},
 {'front': '2026 Moed A Q2a/b: training and prediction time, tree vs kNN?',
  'back': 'Training: kNN is faster (just stores data); the tree loops over features x samples x thresholds at every node. Prediction: the '
          'tree is faster (at most k comparisons vs about N x d).',
  'exam': True},
 {'front': '2026 Moed A Q2c: bigger k, overfitting?',
  'back': 'Tree (depth k): risk UP, more expressive. kNN (k neighbours): risk DOWN, higher bias and lower variance. Same letter, opposite '
          'effects.',
  'exam': True},
 {'front': 'Why can 50 leaves not classify 50 US states (Exercise 2, Q3)?',
  'back': 'Each leaf is one axis-aligned rectangle; slanted or non-convex states, and enclaves, need several rectangles each.',
  'exam': False},
 {'front': 'Is a tree invariant to rescaling a single feature by a positive constant? (2022 Moed A Q4)',
  'back': 'Yes: x_j <= theta becomes c x_j <= c theta, so the same tree results. Rotations change the axes and the tree.',
  'exam': False}]

