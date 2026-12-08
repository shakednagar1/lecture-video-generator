from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

S = Scene
L3 = "Lecturs/iml_2026_27_week03_student.pdf"
L4 = "Lecturs/iml_2026_27_week04_student.pdf"
R2 = "Recitations/Recitation 2 - Convexity, KNN, KMeans.pdf"
R5 = "Recitations/Recitation 5 - Ensembles, Linear regression, GD.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
PANEL = PANEL2
SHADE = PALE_TE

# ---------------- generic helpers ----------------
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

def dotc(d, c, color, r=16, ring=None, fill=True):
    x, y = c
    if fill: d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=color)
    else: d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=color, width=4)
    if ring: d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], outline=ring, width=4)

def mapper(rect, xlim, ylim):
    x0, y0, x1, y1 = rect
    return lambda p: (x0 + (p[0] - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0), y1 - (p[1] - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0))

def axes(d, rect, xlim, ylim, xt=(), yt=(), fs=24, xlab=None, ylab=None, grid=False):
    x0, y0, x1, y1 = rect
    mp = mapper(rect, xlim, ylim)
    d.line([(x0, y1), (x1, y1)], fill=GREY, width=3); d.line([(x0, y0), (x0, y1)], fill=GREY, width=3)
    for t in xt:
        px = mp((t, ylim[0]))[0]
        d.line([(px, y1), (px, y1 + 8)], fill=GREY, width=3)
        center_text(d, px, y1 + 28, f"{t:g}", fs, GREY)
        if grid: d.line([(px, y0), (px, y1)], fill=DIM, width=1)
    for t in yt:
        py = mp((xlim[0], t))[1]
        d.line([(x0 - 8, py), (x0, py)], fill=GREY, width=3)
        f = font(fs); s = f"{t:g}"
        d.text((x0 - 14 - d.textlength(s, font=f), py - fs * 0.65), s, font=f, fill=GREY)
        if grid: d.line([(x0, py), (x1, py)], fill=DIM, width=1)
    if xlab: center_text(d, (x0 + x1) / 2, y1 + 66, xlab, fs, GREY)
    if ylab: d.text((x0 - 10, y0 - 40), ylab, font=font(fs), fill=GREY)
    return mp

def chip(d, xy, text, fill=CARD, outline=EDGE, color=INK, size=28, bold=False):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=14, width=3)

def where_painter(cur, cards, y0=440):
    names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
    def p(d, im):
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            c = i == cur
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if c else CARD), outline=(PURPLE if c else EDGE), color=(PURPLE if c else GREY), size=30, bold=c)
        center_text(d, 200 + (1720 - 200) * cur / 6, 220, "we are here", 28, ORANGE, True)
        n = len(cards)
        cw = (W - 200 - (n - 1) * 40) // n
        for i, (t, s, c) in enumerate(cards):
            x = 100 + i * (cw + 40)
            box(d, (x, y0, x + cw, y0 + 440), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, y0 + 25), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, y0 + 110), s, 34, INK, maxw=cw - 60)
            if i < n - 1: arrow(d, (x + cw + 4, y0 + 220), (x + cw + 36, y0 + 220), c, 5, 14)
    return p


VIDEO = {
    "id": "v08-ensembles",
    "number": 8,
    "lecture": "3-4",
    "lecture_title": "Trees and ensembles",
    "title": "Ensembles: why a crowd of prophets beats one",
    "subtitle": "Committees, voting, correlated versus uncorrelated prophets (10% versus 2.8%), why the best committee is hard to find, bagging, random forests, boosting, and the lecturer's Moed B question on random forests",
    "source": "Week 3, slides 58-64; Week 4, slides 4-14",
    "recitation": "Recitation 5, slides 4-13",
}

# ======================================================================
# painters
# ======================================================================
def p_nodes(step):
    def p(d, im):
        for lv in range(5):
            n = 2 ** lv
            y = 200 + lv * 105
            gap = 880 / n
            for i in range(n):
                cx = 110 + gap * (i + 0.5)
                bw = min(54, gap - 8)
                d.rounded_rectangle([cx - bw / 2, y, cx + bw / 2, y + 56], radius=8, fill=(PALE_PU if lv < 4 else PALE_TE), outline=(PURPLE if lv < 4 else TEAL), width=2)
            d.text((1030, y + 6), f"depth {lv}:  {n} box" + ("es" if n > 1 else ""), font=font(34), fill=INK)
        if step >= 1:
            d.text((1030, 730), "depth 10:  1,024 boxes", font=font(34), fill=CYAN)
            d.text((1030, 780), "depth 20:  1,048,576 boxes", font=font(34), fill=CYAN)
        if step >= 2:
            box(d, (100, 840, W - 100, 990), "", fill=PALE_RE, outline=RED)
            formula(im, (960, 915), r"\mathrm{depth\ 1000:}\ \ 2^{1000}\ \approx\ 10^{301}\ \ \mathrm{boxes}\ \ \ (\mathrm{atoms\ in\ the\ universe:\ about\ }10^{80})", 52, "mm", maxw=1650)
    return p

def p_committee(step):
    def p(d, im):
        votes = [("prophet 1", "+1", CYAN), ("prophet 2", "-1", PINK), ("prophet 3", "+1", CYAN)]
        for i, (n, v, c) in enumerate(votes):
            y = 220 + i * 170
            box(d, (120, y, 520, y + 110), n, fill=CARD, outline=EDGE, size=38)
            if step >= 1:
                arrow(d, (530, y + 55), (690, y + 55), c, 5, 18)
                box(d, (700, y, 850, y + 110), v, fill=PALE_PU, outline=c, size=50, color=c, bold=True)
        if step >= 2:
            arrow(d, (860, 385), (1000, 385), YEL, 5, 18)
            box(d, (1010, 330, 1300, 440), "sum = +1", fill=PALE_TE, outline=TEAL, size=44, color=TEAL, bold=True)
        if step >= 3:
            arrow(d, (1310, 385), (1450, 385), YEL, 5, 18)
            box(d, (1460, 320, 1800, 450), "sign: +1", fill=PALE_GR, outline=GREEN, size=50, color=GREEN, bold=True)
            formula(im, (960, 780), r"\tilde{y}\ =\ \mathrm{sign}\left(\sum_{k=1}^{p}h_k(x)\right)", 76, "mm", maxw=1500)
            text_block(d, (100, 900), "Plus one and minus one are the two classes. The sign of the sum is the majority. With an even number of prophets the sum can be 0 (a tie), so we use an odd p.", 32, GREY, maxw=1700)
    return p
YEL = NAVY

def p_nohelp(step):
    def p(d, im):
        cards = [("1. A perfect prophet", "One prophet never errs. Just use it: a committee cannot beat zero errors.", GREEN),
                 ("2. No predictive power", "Every prophet is a coin flip. A hundred coin flips voting is still a coin flip.", ORANGE),
                 ("3. Perfect copies", "All prophets make the same predictions. The vote just repeats one prophet.", PINK)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 220, x + 560, 800), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 245), t, font=font(40, True), fill=c)
            text_block(d, (x + 30, 330), s, 36, INK, maxw=500)
            if i == 0:
                chip(d, (x + 150, 600, x + 410, 680), "0 errors", PALE_GR, GREEN, GREEN, 40, True)
            if i == 1:
                for k in range(5): dotc(d, (x + 90 + k * 95, 640), ORANGE, 30, fill=False); center_text(d, x + 90 + k * 95, 640, "?", 30, ORANGE, True)
            if i == 2:
                for k in range(3): chip(d, (x + 60 + k * 165, 600, x + 190 + k * 165, 680), "h", PALE_RE, PINK, PINK, 44, True)
        if step >= 3:
            caption_box(d, "Ensembles help only with prophets that are better than chance AND make different mistakes.", 850, 980)
    return p

ROWS8 = [(-1, -1, -1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1), (1, 1, 1)]
UNC = [1, 9, 9, 9, 81, 81, 81, 729]
COR = [100, 0, 0, 0, 0, 0, 0, 900]
UNC_F = ["0.1 x 0.1 x 0.1", "0.1 x 0.1 x 0.9", "0.1 x 0.1 x 0.9", "0.1 x 0.1 x 0.9", "0.1 x 0.9 x 0.9", "0.1 x 0.9 x 0.9", "0.1 x 0.9 x 0.9", "0.9 x 0.9 x 0.9"]

def p_vote_table(mode, lv):
    rows = {"corr": [0, 7], "unc": list(range(8)), "both": list(range(8))}[mode]
    def p(d, im):
        text_block(d, (100, 150), "1 = prophet correct,  -1 = mistake.  Vote = sign of the sum.  (1000 matches)", 30, GREY, maxw=1250)
        big = mode == "corr"
        rh = 120 if big else 78
        y0 = 290 if big else 250
        cols = {"h1": 150, "h2": 300, "h3": 450, "sum": 640, "vote": 860, "c1": 1120, "c2": 1500}
        heads = [("h1", "prophet 1"), ("h2", "prophet 2"), ("h3", "prophet 3"), ("sum", "sum"), ("vote", "vote")]
        for k, t in heads: d.text((cols[k] - 10, y0 - 50), t, font=font(26, True), fill=GREY)
        if lv >= 2:
            if mode == "both":
                d.text((cols["c1"] - 10, y0 - 50), "correlated", font=font(26, True), fill=PINK)
                d.text((cols["c2"] - 90, y0 - 50), "independent", font=font(26, True), fill=CYAN)
            else:
                d.text((cols["c1"] - 10, y0 - 50), "matches", font=font(26, True), fill=GREY)
        for r, ri in enumerate(rows):
            h = ROWS8[ri]; s = sum(h); wrong = s < 0
            y = y0 + r * rh
            fill = PALE_RE if (lv >= 1 and wrong) else CARD
            outl = RED if (lv >= 1 and wrong) else EDGE
            d.rounded_rectangle([110, y, 1060 if mode != "both" else 1060, y + rh - 8], radius=12, fill=fill, outline=outl, width=2)
            for k, v in zip(("h1", "h2", "h3"), h):
                center_text(d, cols[k] + 40, y + (rh - 8) / 2, f"{v:+d}", 38, (GREEN if v > 0 else RED), True)
            center_text(d, cols["sum"] + 30, y + (rh - 8) / 2, f"{s:+d}", 38, INK, True)
            if lv >= 1:
                center_text(d, cols["vote"] + 60, y + (rh - 8) / 2, "wrong" if wrong else "right", 36, (RED if wrong else GREEN), True)
            if lv >= 2:
                cy = y + (rh - 8) / 2
                if mode == "corr":
                    center_text(d, cols["c1"] + 40, cy, f"{COR[ri]}", 44, INK, True)
                elif mode == "unc":
                    center_text(d, cols["c1"] + 40, cy, f"{UNC[ri]}", 40, INK, True)
                    d.text((cols["c1"] + 110, cy - 20), UNC_F[ri], font=font(26), fill=GREY)
                else:
                    center_text(d, cols["c1"] + 40, cy, f"{COR[ri]}", 38, (PINK if COR[ri] else DIM), True)
                    center_text(d, cols["c2"], cy, f"{UNC[ri]}", 38, CYAN, True)
        if lv >= 3:
            bx = 1250
            if mode == "corr":
                box(d, (1300, 300, W - 80, 640), "", fill=PALE_RE, outline=RED, width=3)
                text_block(d, (1330, 320), "Vote wrong on the 100 matches where all three are wrong: 100 / 1000 = 10%. Three copies of one prophet. No gain over a single prophet (also 10%).", 34, INK, maxw=470)
            elif mode == "unc":
                box(d, (100, 888, W - 100, 995), "Vote wrong when at least two are wrong:  1 + 9 + 9 + 9 = 28 of 1000 = 2.8%.   Check: 1 + 27 + 243 + 729 = 1000.", fill=PALE_RE, outline=RED, size=34)

            else:
                box(d, (100, 900, W - 100, 995), "Correlated: 10% wrong.   Independent: 2.8% wrong.   Same prophets, same 10% error each.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_bars_compare(step):
    def p(d, im):
        x0, wtot = 260, 1400
        def bar(y, wrong, label, col):
            d.text((100, y - 100), label, font=font(38, True), fill=col)
            d.rectangle([x0, y, x0 + wtot, y + 90], fill=PALE_GR, outline=GREEN, width=3)
            ww = wtot * wrong / 1000
            d.rectangle([x0, y, x0 + ww, y + 90], fill=PALE_RE, outline=RED, width=3)
            center_text(d, x0 + wtot / 2 + ww / 2, y + 45, f"{wrong / 10:g}% of the votes are wrong", 34, INK)
        bar(330, 100, "Correlated prophets", PINK)
        if step >= 1: bar(610, 28, "Independent prophets", CYAN)
        if step >= 2:
            caption_box(d, "The independent committee makes about 3.6 times fewer mistakes: 100 / 28.", 850, 980)
    return p

def binom_err(p, e):
    return sum(math.comb(p, k) * e ** k * (1 - e) ** (p - k) for k in range(p // 2 + 1, p + 1))

def p_error_curve(step):
    def p(d, im):
        rect = (200, 250, 1700, 740)
        mp = axes(d, rect, (0, 22), (0, 11), xt=[1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21], yt=[0, 2, 4, 6, 8, 10], fs=24, xlab="number of prophets p (odd)", ylab="vote error (%)")
        center_text(d, 960, 215, "Each prophet is wrong 10% of the time, errors independent", 32, INK, True)
        dashed(d, mp((0, 10)), mp((22, 10)), RED, 4)
        d.text((mp((10, 10))[0], mp((10, 10))[1] - 42), "correlated errors: 10%, never improves", font=font(28), fill=RED)
        pts = [(p_, 100 * binom_err(p_, 0.1)) for p_ in range(1, 22, 2)]
        if step >= 1:
            for a, b in zip(pts, pts[1:]): d.line([mp(a), mp(b)], fill=CYAN, width=4)
            for p_, e in pts:
                dotc(d, mp((p_, e)), CYAN, 11)
            for p_, e in pts[:4]:
                x, y = mp((p_, e))
                d.text((x + 16, y - 46), f"{e:.2f}%".rstrip("0").rstrip(".") if e >= 1 else f"{e:.2f}%", font=font(28, True), fill=CYAN)
        if step >= 2:
            caption_box(d, "Needs two things: errors that are independent, AND each prophet better than chance (error below 50%).", 890, 995, 32)
    return p

def p_stump_comm(step):
    reds = [(1, 5), (1, 4), (2, 4), (6, 5), (6, 2), (6, 1)]
    blues = [(1, 2), (2, 2), (4, 2), (5, 1), (6, 3)]
    preds = [lambda x, y: "r", lambda x, y: "b" if x < 5.5 else "r", lambda x, y: "b" if y < 3.5 else "r",
             lambda x, y: "b" if (x < 5.5 and y < 3.5) else "r"]
    names = ["Stump 1: always red", "Stump 2: blue if x1 < 5.5", "Stump 3: blue if x2 < 3.5", "Committee (majority)"]
    def p(d, im):
        n = min(step + 1, 4)
        for i in range(n):
            x0 = 100 + i * 455; rect = (x0, 300, x0 + 410, 700)
            mp = mapper(rect, (0, 7.2), (0, 6.2))
            d.rectangle(rect, fill=PALE_RE)
            if i == 1: d.rectangle([rect[0], rect[1], mp((5.5, 0))[0], rect[3]], fill=PALE_TE)
            if i == 2: d.rectangle([rect[0], mp((0, 3.5))[1], rect[2], rect[3]], fill=PALE_TE)
            if i == 3: d.rectangle([rect[0], mp((0, 3.5))[1], mp((5.5, 0))[0], rect[3]], fill=PALE_TE)
            d.rectangle(rect, outline=EDGE, width=3)
            err = 0
            for (x, y), c in [(q, "r") for q in reds] + [(q, "b") for q in blues]:
                wrong = preds[i](x, y) != c
                err += wrong
                dotc(d, mp((x, y)), RED if c == "r" else CYAN, 13, ring=(INK if wrong else None))
            center_text(d, x0 + 205, 250, names[i], 27, INK, True, maxw=420)
            ok = 11 - err
            center_text(d, x0 + 205, 740, f"{ok} / 11 correct", 38, (GREEN if i == 3 else GREY), True)
        d.text((100, 170), "Red class = red dots, blue class = blue dots. A white ring marks a mistake.", font=font(28), fill=GREY)
        if step >= 4:
            caption_box(d, "Three weak stumps (6/11, 7/11, 9/11) became a box that no single stump can draw: 10/11.", 850, 980)
    return p

def p_erm_hard(step):
    rng = np.random.RandomState(7)
    def p(d, im):
        cx, cy, a, b = 480, 560, 360, 300
        d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=CARD, outline=EDGE, width=4)
        pts = []
        while len(pts) < 45:
            x, y = rng.uniform(-1, 1, 2)
            if x * x + y * y < 0.8: pts.append((cx + x * (a - 40), cy + y * (b - 40)))
        for i, (x, y) in enumerate(pts):
            ch = step >= 1 and i in (4, 17, 30)
            dotc(d, (x, y), (CYAN if ch else DIM), (20 if ch else 12))
        center_text(d, cx, 215, "the pool: m prophets", 34, GREY, True)
        if step >= 1:
            text_block(d, (100, 910), "ERM for the committee: choose the best p prophets (here p = 3).", 32, CYAN, maxw=800)
            formula(im, (1300, 330), r"\min_{h_1,\dots,h_p\in\mathcal{H}}\ \frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\left[\,y_i\sum_{k=1}^{p}h_k(x_i)<0\right]", 64, "mm", maxw=900)
        if step >= 2:
            box(d, (940, 520, W - 100, 900), "", fill=PALE_RE, outline=RED, width=3)
            text_block(d, (970, 540), "Try every group of p out of m prophets:", 34, INK, maxw=800)
            formula(im, (1380, 680), r"\binom{m}{p}\ \approx\ m^{p}\ \mathrm{groups}", 62, "mm", maxw=760)
            text_block(d, (970, 770), "m = 100, p = 5:  75,287,520 groups. Exponential in p, and infinite if the class is infinite.", 32, INK, maxw=830)
    return p

def p_naive(step):
    def tree(d, cx, cy, col):
        box(d, (cx - 90, cy, cx + 90, cy + 60), "x1 < 5?", fill=PALE_PU, outline=col, size=28, color=col)
        d.line([(cx - 40, cy + 60), (cx - 80, cy + 120)], fill=col, width=4); d.line([(cx + 40, cy + 60), (cx + 80, cy + 120)], fill=col, width=4)
        chip(d, (cx - 140, cy + 120, cx - 20, cy + 175), "healthy", PALE_TE, TEAL, TEAL, 26)
        chip(d, (cx + 20, cy + 120, cx + 140, cy + 175), "sick", PALE_RE, PINK, PINK, 26)
    def p(d, im):
        for i in range(3):
            cx = 360 + i * 600
            d.text((cx - 100, 190), f"run {i + 1} on the same data", font=font(30), fill=GREY)
            tree(d, cx, 260, PURPLE)
        if step >= 1:
            box(d, (300, 560, W - 300, 680), "Training is deterministic: the same data gives EXACTLY the same tree, every time.", fill=PALE_RE, outline=RED, size=38)
        if step >= 2:
            box(d, (300, 740, W - 300, 880), "Three identical trees vote like one tree: correlation 1. We need trees that are DIFFERENT.", fill=PALE_OR, outline=ORANGE, size=38)
    return p

BOOT = np.random.RandomState(11)
BOOT_SETS = [sorted(BOOT.randint(1, 11, 10).tolist()) for _ in range(3)]

def p_bootstrap(step):
    def p(d, im):
        def row(y, ids, col, label, miss=None, size=62):
            d.text((100, y + 12), label, font=font(30), fill=GREY)
            for i, v in enumerate(ids):
                x = 470 + i * 120
                cnt = ids.count(v)
                f, o = (PALE_OR, ORANGE) if (cnt > 1 and miss is not None) else (CARD, col)
                box(d, (x, y, x + 100, y + 70), str(v), fill=f, outline=o, size=34, color=(o if cnt > 1 else INK), bold=cnt > 1)
        row(230, list(range(1, 11)), EDGE, "all 10 examples")
        if step >= 1:
            for k in range(3):
                row(390 + k * 140, BOOT_SETS[k], CYAN, f"tree {k + 1}: 10 draws", miss=1)
                if step >= 2:
                    left = [v for v in range(1, 11) if v not in BOOT_SETS[k]]
                    d.text((470, 390 + k * 140 + 78), "never drawn: " + (", ".join(map(str, left)) if left else "none"), font=font(26), fill=RED)
        if step >= 1:
            d.text((100, 190), "Draw 10 times WITH replacement (an example can be picked again). Orange = picked more than once.", font=font(28), fill=CYAN)
        if step >= 3:
            caption_box(d, "Each tree trains on a different data set of the same size. Different data means different trees.", 880, 990)
    return p

def p_never(step):
    def p(d, im):
        rect = (200, 250, 1700, 800)
        mp = axes(d, rect, (0, 31), (0, 0.45), xt=[1, 5, 10, 15, 20, 25, 30], yt=[0, 0.1, 0.2, 0.3, 0.4], fs=24, xlab="N = number of examples (= number of draws)", ylab="chance an example is never drawn")
        dashed(d, mp((0, 1 / math.e)), mp((31, 1 / math.e)), ORANGE, 4)
        d.text((mp((19, 0.37))[0], mp((19, 0.37))[1] - 42), "1/e = 0.368", font=font(30, True), fill=ORANGE)
        pts = [(n, (1 - 1 / n) ** n) for n in range(1, 31)]
        if step >= 1:
            for a, b in zip(pts, pts[1:]): d.line([mp(a), mp(b)], fill=CYAN, width=3)
            for n, v in pts: dotc(d, mp((n, v)), CYAN, 7)
        if step >= 2:
            x, y = mp((10, pts[9][1]))
            dotc(d, (x, y), PINK, 14)
            d.text((x + 24, y + 6), "N = 10:  0.349", font=font(30, True), fill=PINK)
        if step >= 3:
            caption_box(d, "So each tree sees about 63% of the distinct examples, and about 37% are left out.", 870, 990)
    return p

OOBM = np.random.RandomState(5)
OOB_IN = [[bool(OOBM.randint(0, 2)) for _ in range(4)] for _ in range(6)]
OOB_IN[2] = [True, False, True, False]
OOB_IN[4] = [False, False, True, True]
for r in OOB_IN:
    if all(r): r[1] = False

def p_oob(step):
    def p(d, im):
        for t in range(4): center_text(d, 560 + t * 170, 215, f"tree {t + 1}", 30, GREY, True)
        for e in range(6):
            y = 250 + e * 100
            d.text((140, y + 20), f"example {e + 1}", font=font(32), fill=INK)
            hl = step >= 1 and e == 2
            if hl: d.rounded_rectangle([120, y - 6, 1230, y + 76], radius=12, fill=PALE_PU, outline=PURPLE, width=3)
            d.text((140, y + 20), f"example {e + 1}", font=font(32), fill=INK)
            for t in range(4):
                c = (560 + t * 170, y + 35)
                if OOB_IN[e][t]: dotc(d, c, CYAN, 24)
                else:
                    dotc(d, c, PINK, 24, fill=False)
        d.text((1300, 250), "filled = tree trained on it", font=font(30), fill=CYAN)
        d.text((1300, 300), "ring = tree never saw it", font=font(30), fill=PINK)
        if step >= 1:
            text_block(d, (1300, 400), "Example 3: only trees 2 and 4 never saw it. Ask just those two for their vote. Do this for every example and count the mistakes: the out-of-bag error, a free validation score.", 32, INK, maxw=560)
    return p

def p_rf(step):
    feats = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"]
    def p(d, im):
        for i, f in enumerate(feats):
            chip(d, (100 + i * 110, 190, 190 + i * 110, 250), f, CARD, EDGE, GREY, 28)
        d.text((1010, 200), "8 features (a real data set may have hundreds)", font=font(28), fill=GREY)
        if step >= 1:
            for k, (title, offered, best) in enumerate([("root node", [1, 4, 6], 4), ("left child", [0, 2, 7], 2), ("right child", [3, 5, 6], 5)][:(1 if step == 1 else 3)]):
                y = 310 + k * 150
                d.text((100, y + 10), title, font=font(34, True), fill=ORANGE)
                d.text((420, y + 14), "offered at random:", font=font(28), fill=GREY)
                for j, f in enumerate(offered):
                    chip(d, (730 + j * 120, y, 840 + j * 120, y + 60), feats[f], PALE_TE, CYAN, CYAN, 30, True)
                d.text((1170, y + 12), "best of these:", font=font(28), fill=GREY)
                chip(d, (1370, y, 1480, y + 60), feats[best], PALE_GR, GREEN, GREEN, 30, True)
        if step >= 2:
            d.text((100, 770), "A new random subset at EVERY node.", font=font(36, True), fill=CYAN)
        if step >= 3:
            box(d, (100, 840, W - 100, 990), "Plain bagging offers all 8 features at every node: the single strongest feature wins the root in almost every tree, so the trees come out alike. The subset forces variety.", fill=PALE_OR, outline=ORANGE, size=32)
    return p

def p_soft(step):
    def p(d, im):
        rect = (300, 250, 1300, 800)
        mp = axes(d, rect, (0, 4), (0, 1.0), xt=[], yt=[0, 0.25, 0.5, 0.75, 1.0], fs=24, ylab="P(+)")
        vals = [0.9, 0.4, 0.4]
        for i, v in enumerate(vals):
            x0 = mp((0.5 + i, 0))[0]; x1 = mp((1.3 + i, 0))[0]
            y = mp((0, v))[1]
            d.rectangle([x0, y, x1, rect[3]], fill=(PALE_TE if v > 0.5 else PALE_RE), outline=(CYAN if v > 0.5 else PINK), width=3)
            center_text(d, (x0 + x1) / 2, y - 28, f"{v}", 34, INK, True)
            center_text(d, (x0 + x1) / 2, rect[3] + 30, f"tree {i + 1}", 26, GREY)
        dashed(d, mp((0, 0.5)), mp((4, 0.5)), GREY, 3)
        d.text((mp((3.2, 0.5))[0] + 8, mp((3.2, 0.5))[1] + 6), "vote line 0.5", font=font(26), fill=GREY)
        if step >= 1:
            d.text((1340, 270), "Hard vote:", font=font(38, True), fill=ORANGE)
            text_block(d, (1340, 325), "tree 1 says +, trees 2 and 3 say - (0.4 is below 0.5). Two of three: the answer is -.", 32, INK, maxw=520)
        if step >= 2:
            ya = mp((0, 0.5667))[1]
            d.line([mp((0, 0.5667)), mp((4, 0.5667))], fill=PINK, width=5)
            d.text((mp((3.0, 0.57))[0], ya - 40), "average 0.57", font=font(28, True), fill=PINK)
            d.text((1340, 520), "Soft vote:", font=font(38, True), fill=PINK)
            text_block(d, (1340, 575), "(0.9 + 0.4 + 0.4) / 3 = 0.57, above 0.5: the answer is +. The sure tree wins the average, not the vote.", 32, INK, maxw=520)
        if step >= 3:
            caption_box(d, "In practice both give almost the same error (Breiman 1996). scikit-learn averages the probabilities.", 870, 990, 32)
    return p

def p_boost_chain(step):
    def p(d, im):
        names = ["h1*", "h2*", "h3*"]
        for i in range(3):
            if i >= step: break
            x = 140 + i * 560
            box(d, (x, 260, x + 330, 370), f"{names[i]}", fill=PALE_PU, outline=PURPLE, size=50, color=PURPLE, bold=True)
            lbl = ["best single prophet", "best partner for h1*", "best partner for h1*, h2*"][i]
            center_text(d, x + 165, 410, lbl, 28, GREY, maxw=360)
            if i < 2 and step > i + 1: arrow(d, (x + 340, 315), (x + 550, 315), CYAN, 5, 18, label="fix it, add the next", label_size=24, label_offset=(0, -34))
            if i == 0: pass
        if step >= 4:
            formula(im, (960, 640), r"h_p^*\ =\ \arg\min_{h_p\in\mathcal{H}}\ \frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\left[\,y_i\left(\sum_{k=1}^{p-1}h_k^*(x_i)+h_p(x_i)\right)<0\right]", 66, "mm", maxw=1700)
            text_block(d, (100, 760), "The earlier prophets are FIXED (stars). We only search for the one new prophet that makes the whole committee's training error smallest.", 34, INK, maxw=1700)
        if step >= 5:
            box(d, (100, 880, 940, 990), "Boosting: p searches over m prophets:  p x m", fill=PALE_GR, outline=GREEN, size=34)
            box(d, (980, 880, W - 100, 990), "Full ERM: all groups of p:  about m to the p", fill=PALE_RE, outline=RED, size=34)
    return p

BP = [((1, 2), "r"), ((1, 1), "r"), ((2, 2), "b"), ((2, 1), "r")]
BST = [lambda x, y: x > 1.5, lambda x, y: y > 1.5, lambda x, y: x > 2]
BNAMES = ["Stump 1: blue if x1 > 1.5", "Stump 2: blue if x2 > 1.5", "Stump 3: blue if x1 > 2", "Committee: sum of votes"]

def p_boost_ex(step):
    def p(d, im):
        n = min(step + 1, 4)
        for i in range(n):
            x0 = 100 + i * 455; rect = (x0, 220, x0 + 410, 500)
            mp = mapper(rect, (0.5, 2.5), (0.5, 2.5))
            d.rectangle(rect, fill=PALE_RE)
            def blue_region(f):
                # region (x>a) or (y>b) or both
                pass
            if i == 0: d.rectangle([mp((1.5, 2.5))[0], rect[1], rect[2], rect[3]], fill=PALE_TE)
            if i == 1: d.rectangle([rect[0], rect[1], rect[2], mp((0, 1.5))[1]], fill=PALE_TE)
            if i == 3: d.rectangle([mp((1.5, 0))[0], rect[1], rect[2], mp((0, 1.5))[1]], fill=PALE_TE)
            d.rectangle(rect, outline=EDGE, width=3)
            err = 0
            for (x, y), c in BP:
                if i < 3: pred = BST[i](x, y)
                else: pred = sum((1 if f(x, y) else -1) for f in BST) > 0
                wrong = pred != (c == "b"); err += wrong
                dotc(d, mp((x, y)), RED if c == "r" else CYAN, 13, ring=(INK if wrong else None))
            center_text(d, x0 + 205, 190, BNAMES[i], 26, INK, True, maxw=420)
            center_text(d, x0 + 205, 530, f"{4 - err} / 4 correct", 34, (GREEN if i == 3 else GREY), True)
        if step >= 4:
            heads = ["point", "truth", "stump 1", "stump 2", "stump 3", "sum", "committee"]
            xs = [130, 400, 640, 840, 1040, 1240, 1460]
            for h, x in zip(heads, xs): d.text((x, 575), h, font=font(26, True), fill=GREY)
            for r, ((x, y), c) in enumerate(BP):
                yy = 620 + r * 62
                vs = [1 if f(x, y) else -1 for f in BST]
                s = sum(vs)
                d.text((xs[0], yy), f"({x}, {y})", font=font(30), fill=INK)
                d.text((xs[1], yy), "blue" if c == "b" else "red", font=font(30, True), fill=(CYAN if c == "b" else RED))
                for k in range(3): d.text((xs[2 + k] + 10, yy), f"{vs[k]:+d}", font=font(30), fill=(CYAN if vs[k] > 0 else RED))
                d.text((xs[5] + 10, yy), f"{s:+d}", font=font(30, True), fill=INK)
                ok = (s > 0) == (c == "b")
                d.text((xs[6], yy), ("blue" if s > 0 else "red") + ("  correct" if ok else "  WRONG"), font=font(30, True), fill=(GREEN if ok else RED))
        if step >= 5:
            caption_box(d, "Blue = +1, red = -1. Stump 3 (always red) breaks the ties that stumps 1 and 2 leave at (1,2) and (2,1).", 900, 1000, 30)
    return p

def p_axis(step):
    rng = np.random.RandomState(2)
    def p(d, im):
        rect = (300, 230, 1100, 880)
        mp = axes(d, rect, (0, 10), (0, 10), fs=22)
        pts = []
        while len(pts) < 36:
            x, y = rng.uniform(0.4, 9.6, 2)
            if abs(y - x) > 1.2: pts.append((x, y))
        for x, y in pts:
            dotc(d, mp((x, y)), (CYAN if y > x else ORANGE), 9)
        if step >= 1:
            # staircase approximation of the diagonal
            path = [(0, 0)]
            for k in range(1, 6):
                path += [(2 * k - 2 + 0.0, 2 * k), (2 * k, 2 * k)]
            xs = [(0, 1.0), (1.0, 1.0), (1.0, 3.0), (3.0, 3.0), (3.0, 5.0), (5.0, 5.0), (5.0, 7.0), (7.0, 7.0), (7.0, 9.0), (9.0, 9.0)]
            for a, b in zip(xs, xs[1:]): d.line([mp(a), mp(b)], fill=PINK, width=6)
            d.text((1130, 300), "A tree's boundary:", font=font(36, True), fill=PINK)
            text_block(d, (1130, 355), "only vertical and horizontal cuts. To follow a diagonal it needs a staircase of many splits.", 34, INK, maxw=680)
        if step >= 2:
            d.line([mp((0, 0)), mp((10, 10))], fill=GREEN, width=6)
            d.text((1130, 560), "One slanted line:", font=font(36, True), fill=GREEN)
            text_block(d, (1130, 615), "does it with a single rule. That is the next video: linear models.", 34, INK, maxw=680)
    return p

def p_corr_trees(step):
    def p(d, im):
        feats = ["f1", "f2", "f3", "f4", "f5"]
        d.text((120, 200), "ALL features at every split", font=font(36, True), fill=RED)
        d.text((1000, 200), "RANDOM SUBSET at every split", font=font(36, True), fill=GREEN)
        d.line([(960, 190), (960, 760)], fill=DIM, width=2)
        for t in range(3):
            y = 270 + t * 150
            d.text((120, y + 10), f"tree {t + 1}", font=font(30), fill=GREY)
            d.text((1000, y + 10), f"tree {t + 1}", font=font(30), fill=GREY)
            d.text((300, y + 10), "root split on:", font=font(26), fill=GREY)
            chip(d, (560, y, 680, y + 60), "f1", PALE_RE, RED, RED, 32, True)
            if step >= 1:
                d.text((1180, y + 10), "root split on:", font=font(26), fill=GREY)
                pick = ["f3", "f1", "f5"][t]
                chip(d, (1440, y, 1560, y + 60), pick, PALE_GR, GREEN, GREEN, 32, True)
        if step >= 1:
            d.text((120, 730), "f1 is the strongest feature, so every tree picks it first.", font=font(28), fill=RED)
            d.text((1000, 730), "f1 is not always offered, so other features take the root.", font=font(28), fill=GREEN)
        if step >= 2:
            box(d, (100, 820, 940, 990), "Trees look alike: HIGH correlation", fill=PALE_RE, outline=RED, size=38, color=RED, bold=True)
            box(d, (980, 820, W - 100, 990), "Trees differ: LOW correlation", fill=PALE_GR, outline=GREEN, size=38, color=GREEN, bold=True)
    return p


SCENES = []
EXQ6 = "2026 Moed B, Q6 (6 pts)"

# ---------------- Chapter 1: Welcome and recap ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lectures three and four, video eight: ensembles. Last time we grew decision trees. If one prophet is not good enough, what happens when a whole crowd votes, and what must be true about the crowd? Then three recipes for building a good crowd, and the lecturer's Moed B question on random forests.",
      chapter="Welcome and recap", pause=1.0),
    S(bullets("What you need first: trees", [
        "A prophet is any rule h that maps an example x to a label. Its TRUE risk is the chance it is wrong on fresh data.",
        "Empirical risk: the fraction of training examples it gets wrong. We want both small.",
        "A decision tree: each node is a stump on ONE feature (is x1 below a threshold?). Each leaf predicts the majority label of the training examples that land in it.",
        "Trees are grown greedily: scan every feature and threshold, take the best split by accuracy or entropy, then recurse."]),

      "Let's recap. A prophet is any rule mapping an example to a label; its true risk is the chance of being wrong on fresh data, its empirical risk the fraction wrong on the training set. A decision tree is built from stumps: each node asks about one feature, each leaf predicts the majority label of the examples reaching it, and we grow it greedily, one best split at a time."),
    S(bullets("What you need first: overfitting", [
        "A deep tree can reach zero training error, but it overfits: it memorizes noise.",
        "A shallow tree is simple, but may be too weak (high bias).",
        "The depth is a hyperparameter, chosen on a validation set.",
        "Today's escape: do not pick ONE tree. Use many shallow ones and combine them."]),

      "Now overfitting. A very deep tree reaches zero training error but memorizes noise; a very shallow tree is too simple; we pick the depth on a validation set. Today we try something different: instead of searching for one perfect tree, we use many simple trees and combine their answers."),
    S(slide_image(R5, 5, "An unrestricted tree: depth none, one sample per leaf. It cuts the plane into tiny boxes that isolate single points.", "Recap: a deep tree overfits", crop=(0.0, 0.1, 1.0, 0.95)),

      "The picture from the recitation: about twelve hundred points, mostly red, with a diagonal band of blue. An unrestricted tree, one sample per leaf, carves the plane into tiny boxes that isolate individual points. That is overfitting."),
    S(slide_image(R5, 6, "A regularized tree: depth 12, at least 8 samples per leaf: fewer, larger boxes. Can we do even better?", "Recap: a regularized tree", crop=(0.0, 0.1, 1.0, 0.95)),

      "With depth twelve and at least eight samples per leaf, we get fewer, larger boxes that follow the blue band much better. The recitation asks: can we do even better? Yes, with a committee."),
]

# ---------------- Chapter 2: Committees and correlation ----------------
SCENES += [
    S(definition("Ensemble = committee", "Instead of asking ONE prophet, ask p prophets and let them vote. A committee of people with diverse opinions decides better than most of them alone.",
                 "Three doctors look at the same X-ray. Two say sick, one says healthy. The committee says sick.", title="Idea: ask a crowd"),

      "The everyday analogy: a committee. People with different opinions usually decide better together than alone. In machine learning this is an ensemble: instead of one prophet we collect the predictions of p prophets and vote. Three doctors look at the same X-ray: two say sick, one says healthy, so the committee says sick. Slide four motivates it: what if no prophet has a low enough true error, or several share the joint best? Then we combine them.",
      chapter="Committees and correlation"),
    S(custom("Why one tree may not be enough", p_nodes(2)),
      "But why not just grow one very good tree? Slide fifty-eight: a binary tree doubles at every level: one box, two, four, eight, sixteen; over a thousand at depth ten, over a million at depth twenty. With one thousand features, a tree that can use every feature needs depth at least one thousand: two to the power of one thousand boxes, about ten to the three hundred and one, far more than the atoms in the universe. Infeasible. The fix on slide fifty-nine: many shallow trees, say depth six, combined."),
    S(custom("The vote", p_committee(3)),
      "Now the precise definition. We have p prophets, h one up to h p, each seeing the same example x. In the binary case each answers plus one or minus one: say plus one, minus one, plus one, with sum plus one. The committee's answer is the sign of the sum, a majority vote: y tilde equals the sign of the sum over k from one to p of h k of x. If p is even the sum can be zero, a tie, so we use an odd p. For more classes, count votes per class and pick the winner."),
    S(bullets("Committee, general form (recitation 5, slide 9)", [
        "Committee C = {h1, ..., hk}, all from our hypothesis class.",
        "Prediction: the label that gets the most votes:  y = argmax over labels of  (number of prophets that say this label).",
        "Example: three prophets say cat, dog, cat. Cat gets 2 votes, dog 1: the committee says cat.",
        "Works best with (1) GOOD prophets: binary accuracy above 0.5. A foolish committee amplifies foolishness.",
        "and (2) UNCORRELATED prophets: they must not all make the same mistakes."]),

      "The recitation's general form: a committee is a set of k prophets, and the prediction is the label with the most votes, the arg max over labels of the number of prophets saying it. With cat, dog, cat, cat wins. Committees work best when the prophets are good, with binary accuracy above one half, since a foolish committee amplifies foolishness, and uncorrelated. Those two words decide everything today."),
    S(custom("When will an ensemble NOT help?", p_nohelp(3)),
      "Slide five lists three cases where a committee does not help. One: you already have a prophet with no errors, so use it. Two: all prophets have no predictive power; a hundred coin flips voting is still a coin flip. Three, the subtle one: the prophets are perfectly correlated, all making the same predictions, so you just have copies of one prophet. We now see this with numbers."),
    S(custom("A committee in action (recitation 5, slide 8)", p_stump_comm(2)),
      "A small committee that helps. Eleven points, six red and five blue, and decision stumps. Stump one says red everywhere: six of eleven. Stump two says blue if x one is below five and a half: wrong on three red points on the left and one blue on the right: seven of eleven. Stump three says blue if x two is below three and a half: wrong on two red points at the bottom right: nine of eleven."),
    S(custom("A committee in action (recitation 5, slide 8)", p_stump_comm(3)),
      "Now take the majority of the three. Stump one always votes red, so the committee says blue only when both stump two and stump three say blue: that is the box where x one is below five and a half and x two is below three and a half."),
    S(custom("A committee in action (recitation 5, slide 8)", p_stump_comm(4)),
      "Only one point, the blue one at six, three, is wrong. Ten out of eleven, better than every member. And notice the shape: a box. No single stump can draw a box, but a vote of three stumps can."),
    S(custom("Correlated prophets (slide 6)", p_vote_table("corr", 1)),
      "Now the central experiment, slides six to nine. Three prophets predict a thousand football matches, each wrong on one hundred. We write one when a prophet is correct and minus one when it errs. Suppose they are perfectly correlated: every match is either all plus one or all minus one. The vote is the sign of the sum: for all minus one the sum is minus three, the vote is wrong; for all plus one the sum is three, the vote is right."),
    S(custom("Correlated prophets (slide 6)", p_vote_table("corr", 3)),
      "How many matches in each row? All three are wrong on the same one hundred matches, and all three are right on the other nine hundred. So the committee is wrong on one hundred of a thousand: ten percent. "
      "Exactly as bad as one prophet alone. Three copies of one prophet give no gain.", exam="2026 Moed B, Q6: correlation"),
    S(custom("Uncorrelated prophets (slide 7)", p_vote_table("unc", 0)),
      "Now the opposite case. Each prophet is still wrong ten percent of the time, but the errors are independent: what one prophet gets wrong tells you nothing about the others. "
      "There are now eight possible rows, one for each combination of right and wrong. Look at the sums: minus three, then minus one three times, then plus one three times, then plus three."),
    S(custom("Uncorrelated prophets (slide 7)", p_vote_table("unc", 1)),
      "The vote is wrong whenever the sum is negative: that is the first four rows. In words, the committee is wrong exactly when at least two of the three prophets are wrong."),
    S(custom("Uncorrelated prophets (slide 7)", p_vote_table("unc", 2)),
      "How many matches per row? Independence means we multiply probabilities. All three wrong: zero point one cubed, times a thousand: one match. Two wrong, one right: zero point one squared times zero point nine, times a thousand: nine matches, in three rows. One wrong, two right: zero point one times zero point nine squared, times a thousand: eighty-one, three rows. None wrong: zero point nine cubed times a thousand: seven hundred and twenty-nine."),
    S(custom("Uncorrelated prophets (slide 7)", p_vote_table("unc", 3)),
      "Add the wrong rows: one plus nine plus nine plus nine is twenty-eight. Twenty-eight of a thousand is two point eight percent. As a check, the counts add up: one, twenty-seven, two hundred forty-three, seven hundred twenty-nine, a thousand. "
      "Same prophets, each wrong ten percent, but with independent errors the committee is wrong only two point eight percent of the time.",
      exam="2026 Moed B, Q6: correlation"),
    S(custom("Effective ensembles are uncorrelated (slide 8)", p_vote_table("both", 3)),
      "Slide eight puts the two cases side by side. Correlated: ten percent wrong. Independent: two point eight percent wrong. The lesson of the slide: good ensembles are made of prophets that make mistakes on DIFFERENT examples."),
    S(custom("Effective ensembles are uncorrelated (slide 8)", p_bars_compare(2)),
      "As bars: the independent committee makes about three and a half times fewer mistakes. Important for the exam: The lecturer's Moed B question six asks exactly why decorrelating the trees helps a random forest. Keep this picture in mind: the prophets' accuracy did not change; only their correlation did."
      , exam="2026 Moed B, Q6"),
]
SCENES += derivation_steps("From counting to a formula (slide 9)", [
    (r"P(\mathrm{vote\ wrong})\ =\ P(\geq 2\ \mathrm{of\ 3\ wrong})", "the committee is wrong when at least two prophets are wrong",
     "Counting rows is slow. Slide nine turns it into a formula. The committee is wrong when at least two of the three prophets are wrong."),
    (r"=\ \binom{3}{2}(0.1)^{2}(0.9)^{1}\ +\ \binom{3}{3}(0.1)^{3}", "exactly 2 wrong, or exactly 3 wrong",
     "Either exactly two are wrong, or exactly three. The symbol 3 choose 2 means the number of ways to choose which two of the three prophets are wrong: it equals three. For all three wrong there is one way. "
     "Each way has probability zero point one for every wrong prophet, times zero point nine for every right one."),
    (r"=\ 3\times 0.01\times 0.9\ +\ 0.001\ =\ 0.027+0.001\ =\ 0.028", "plug in the numbers",
     "Plugging in: three times zero point zero one times zero point nine is zero point zero two seven, plus zero point zero zero one, gives zero point zero two eight. That is two point eight percent, the same as counting."),
    (r"p=5:\ \ 10(0.1)^{3}(0.9)^{2}+5(0.1)^{4}(0.9)+(0.1)^{5}\ \approx\ 0.0086", "five prophets: wrong when 3, 4 or 5 are wrong",
     "With five prophets, the committee is wrong when three, four or five are wrong. Five choose three is ten, five choose four is five. "
     "Ten times zero point zero zero one times zero point eight one, plus five times zero point zero zero zero one times zero point nine, plus zero point zero zero zero zero one, is about zero point zero zero eight six: under one percent."),
], legend=[(r"\binom{n}{k}", "ways to choose k items out of n"), (r"0.1", "chance a prophet is wrong"), (r"0.9", "chance a prophet is right"), (r"p", "number of prophets")], size=54)
SCENES += [
    S(custom("More independent prophets, less error (slide 9)", p_error_curve(2)),
      "The plot from slide nine: horizontally the number of odd prophets, vertically the vote error in percent. The correlated case, the red dashed line, stays at ten percent. For independent prophets the error falls fast: ten percent for one, two point eight for three, zero point eight six for five, zero point two seven for seven, toward zero. The general formula for odd p and error epsilon: the sum over k above p over two of p choose k, epsilon to the k, one minus epsilon to the p minus k. But the curve needs independent errors and prophets better than chance."),
]
SCENES += derivation_steps("Why 'better than chance' matters (recitation 5, slide 9)", [
    (r"\mathrm{accuracy\ 0.6:}\ \ 3(0.6)^{2}(0.4)+(0.6)^{3}\ =\ 0.432+0.216\ =\ 0.648", "3 voters, each right with probability 0.6: the majority is right with 0.648",
     "Suppose independent voters are each right with probability zero point six. For three voters, the majority is right when exactly two are right, or all three: three times zero point three six times zero point four, plus zero point two one six. That is zero point six four eight: better than a single voter."),
    (r"5\ \mathrm{voters:}\ \ 10(0.6)^{3}(0.4)^{2}+5(0.6)^{4}(0.4)+(0.6)^{5}\ =\ 0.6826", "five voters: right when 3, 4 or 5 are right",
     "Five voters give zero point six eight two six. More voters, more accuracy. Now flip it: voters that are right only forty percent of the time."),
    (r"\mathrm{accuracy\ 0.4:}\ \ 3(0.4)^{2}(0.6)+(0.4)^{3}\ =\ 0.288+0.064\ =\ 0.352", "worse than a single voter (0.4)",
     "With accuracy zero point four, three voters are right only zero point three five two of the time, worse than one voter. A committee of foolish voters amplifies foolishness. The two conditions are real: better than chance, and not correlated."),
], legend=[(r"0.6", "chance one voter is right"), (r"0.4", "chance one voter is wrong")], size=54)
SCENES += pause_question(
    "Three independent prophets, each wrong 20% of the time. What is the chance their majority vote is wrong?",
    ["0.2", "0.104", "0.008", "0.4"], 1,
    "Wrong when at least two are wrong: 3 x 0.2^2 x 0.8 + 0.2^3 = 0.096 + 0.008 = 0.104. Better than 0.2, but not the miracle of 0.008 (that is only all three wrong).",
    "Pause and think. Three independent prophets, each wrong twenty percent of the time. What is the chance their majority vote is wrong? Zero point two, zero point one zero four, zero point zero zero eight, or zero point four?",
    "The vote is wrong when at least two prophets are wrong. Three times zero point two squared times zero point eight is zero point zero nine six. Add zero point two cubed, zero point zero zero eight. Total zero point one zero four. "
    "Better than zero point two, but not as good as zero point zero zero eight, which is only the chance that all three are wrong.")

# ---------------- Chapter 3: Finding the best committee ----------------
SCENES += [
    S(custom("Finding the best committee is hard (slide 10)", p_erm_hard(1)),
      "So we want a committee of good, different prophets. How do we find one? The ERM idea from week one: pick the committee with the smallest training error, from a pool of m prophets. It chooses the p prophets that minimize the average, over the n training examples, of an indicator that the vote is wrong: one when the label times the sum of the votes is negative, exactly when the majority disagrees with the true label.",
      chapter="Finding the best committee"),
    S(custom("Finding the best committee is hard (slide 10)", p_erm_hard(2)),
      "The catch: we must try every group of p prophets out of m. That is m choose p groups, which grows like m to the power p. With a hundred prophets and a committee of five, seventy-five million groups. "
      "And if the pool is infinite, it is impossible. So we need clever approximations. Slides eleven and twelve give two: bagging and boosting."),
]

# ---------------- Chapter 4: Bagging and random forests ----------------
SCENES += [
    S(custom("The naive way fails", p_naive(2)),
      "Idea one, many trees from one data set. The naive way is to run the training algorithm many times. That is useless: tree training is deterministic, so the same data gives exactly the same tree every time. Three identical trees vote like one tree, with correlation one. We must make the trees different, and the simplest way is to give each tree different data.",
      chapter="Bagging and random forests"),
    S(bullets("Idea 1: Bagging (slide 11, recitation 5 slide 10)", [
        "Analogy: three gift bags of different sweets. Each bag is its own small class of prophets, with its own expertise.",
        "Train one prophet on each bag by ERM, then let all the prophets vote.",
        "Option 1: cut the n rows into k batches of n/k rows. Different data, but small, and the trees still look alike.",
        "Option 2, the standard one: draw the training set randomly WITH REPLACEMENT. This is bootstrapping, and it gives the method its name: bagging.",
        "Make sure the learning algorithm can handle duplicate examples."]),
      "Idea one is bagging. The analogy on slide eleven: three gift bags of different sweets, each its own small collection with its own expertise. We train one prophet per bag, then vote. Recitation five gives two ways to make the bags. Option one: cut the data into k batches; each tree sees little data. Option two, the standard one: draw examples randomly with replacement. That is bootstrapping, and bagging means ERM on bootstrap samples; the learning algorithm just has to cope with duplicates.",
      exam="Bagging: bootstrap = N draws with replacement"),
    S(custom("Bootstrap: N draws with replacement", p_bootstrap(1)),
      "A bootstrap: ten training examples, numbered one to ten. For each tree we draw ten times with replacement: pick a random example, write it down, put it back. So the same example can come up twice or more, the orange ones. Each tree gets a different training set of the same size."),
    S(custom("Bootstrap: N draws with replacement", p_bootstrap(3)),
      "Some examples are never drawn for a given tree, shown in red: each tree is blind to a few. How many? That is slide sixty-three. The trees are trained on different data, so they are different trees, so their mistakes are less correlated. That is the whole point."),
]
SCENES += derivation_steps("Bagging draws: how many examples are never drawn? (slide 63)", [
    (r"P(\mathrm{example\ missed\ in\ one\ draw})\ =\ 1-\frac{1}{N}", "one draw picks this example with chance 1 over N",
     "Fix one example. In a single draw, we pick it with probability one over N, so we miss it with probability one minus one over N."),
    (r"P(\mathrm{never\ drawn\ in\ N\ draws})\ =\ \left(1-\frac{1}{N}\right)^{N}", "the N draws are independent: multiply",
     "We draw N times, each draw independent, so we multiply: one minus one over N, to the power N."),
    (r"N=10:\ \ 0.9^{10}\ \approx\ 0.349\qquad N=100:\ \ 0.99^{100}\ \approx\ 0.366", "plug in N = 10 and N = 100",
     "For ten examples, zero point nine to the power ten is about zero point three four nine: thirty-five percent. For a hundred examples, zero point nine nine to the power one hundred is about zero point three six six."),
    (r"\lim_{N\to\infty}\left(1-\frac{1}{N}\right)^{N}\ =\ \frac{1}{e}\ \approx\ 0.368", "the famous limit",
     "As N grows, this converges to one over e, about zero point three six eight. So each tree misses about thirty-seven percent of the examples, and sees about sixty-three percent of the distinct ones, some of them twice or more."),
], legend=[(r"N", "number of training examples = number of draws"), (r"e", "Euler's number, about 2.718")], size=54)
SCENES += [
    S(custom("Bagging draws: the plot (slide 63)", p_never(3)),
      "The plot from the slide: the chance of never being drawn rises from zero at N equals one, since with one example you always draw it, passes zero point three four nine at N equals ten, and levels off at one over e, zero point three six eight, the dashed line."),
    S(custom("Free validation: out-of-bag error", p_oob(0)),
      "The left-out examples are a gift. Here are four trees and six examples. A filled circle means the tree trained on that example; a ring means the tree never saw it."),
    S(custom("Free validation: out-of-bag error", p_oob(1)),
      "Take example three. Only trees two and four never saw it. So we predict example three using only those two trees, and compare with its true label. Do that for every example and count the mistakes. "
      "This is the out-of-bag error: a validation score that costs no extra data."),
    S(custom("Idea 2: Random forest (slide 60)", p_rf(1)),
      "Idea two, from slide sixty: the random forest. Bagging gives each tree different examples; a random forest also randomizes the features. With eight features, at the root the tree is offered only a random subset, here three, instead of scanning all eight, and picks the best split among those three only."),
    S(custom("Idea 2: Random forest (slide 60)", p_rf(2)),
      "At the next node, a NEW random subset is drawn, and so on at every node of every tree. A common choice is about the square root of the number of features."),
    S(custom("Idea 2: Random forest (slide 60)", p_rf(3)),
      "Why does this help? Without the subset, a dominant feature would win the root in almost every tree and the trees would come out alike. The subset forces variety, and variety means low correlation. "
      "Important for the exam: bagging and the random feature subset are the two sources of tree diversity. The lecturer asked about both in Moed B question six.",
      exam="2026 Moed B, Q6: RF feature subsets"),
    S(bullets("Per node or per tree? (a note about the lecture)", [
        "Slides (and Breiman's original forest): the random feature subset is drawn at EVERY NODE.",
        "In the spoken lecture it was also described per tree: each tree gets its own random set of features.",
        "For the exam, follow the slides and the lecturer's Moed B Q6: 'at each split a random subset of the d features is chosen'.",
        "Both ideas aim at the same thing: make the trees less correlated.",
        "With very few features (say 2) there is not enough room to randomize."]),
      "A small warning about the lecture. The slides, and Breiman's original forest, draw the random feature subset at every node; the spoken lecture also described it per tree, each tree getting its own random set of features. For the exam, follow the slides and the lecturer's wording: at each split, a random subset of the features. Both aim at less correlated trees, and with only two features there is little room to randomize."),
    S(custom("Combining the trees (slide 61 and 62)", p_soft(0)),
      "Now we have many trees. How do we combine them? Slide sixty-one gives two ways. Idea one: majority label among the trees, the hard vote. Idea two: average the probabilistic predictions, then take the arg max, the soft vote. Here is the worked example: three trees say the probability of plus is zero point nine, zero point four, and zero point four."),
    S(custom("Combining the trees (slide 61 and 62)", p_soft(2)),
      "Hard vote: tree one says plus; trees two and three say minus, since zero point four is below one half. Two of three: minus. Soft vote: the average is zero point nine plus zero point four plus zero point four, one point seven, over three: zero point five seven, above one half, so plus. The confident tree wins the average, not the vote."),
    S(custom("Combining the trees (slide 61 and 62)", p_soft(3)),
      "Two methods, two different answers on this example. In practice they give almost the same error rate, a result by Breiman in nineteen ninety-six, and scikit-learn averages the probabilities."),
]
SCENES += pause_question(
    "A tree is trained on a bootstrap sample of N = 100 examples. About how many DISTINCT training examples does it see?",
    ["All 100", "About 63", "About 37", "About 50"], 1,
    "Each example is missed with probability (1 - 1/100)^100 = 0.366, so about 37 are never drawn and about 63 distinct ones appear (some more than once).",
    "Pause and think. A tree is trained on a bootstrap sample of a hundred examples. About how many distinct training examples does it see? All hundred, about sixty-three, about thirty-seven, or about fifty?",
    "About sixty-three. Each example is missed with probability zero point three six six, so about thirty-seven are never drawn, and the rest appear at least once, some of them twice or more.")

# ---------------- Chapter 5: Boosting and its limits ----------------
SCENES += [
    S(bullets("Idea 2 of ERM ensembles: Boosting (slide 12)", [
        "Analogy: a team of tutors. The first tutor does their best. The second one is chosen to fix what the first left wrong, and so on.",
        "Greedy ERM: find the best single prophet h1*. FIX it.",
        "Then find the prophet that, together with h1*, gives the smallest error of the committee. Fix it. Repeat until p prophets.",
        "Prophets are weak learners: stumps or small trees. Simple models resist overfitting.",
        "Keep the committee size modest: otherwise we start adding poor or highly correlated prophets."]),
      "Now boosting. Bagging trained the trees independently, in parallel; boosting builds the committee step by step. Analogy: a team of tutors. The first does their best, the second is chosen to fix what the first left wrong, and so on. Technically it is greedy ERM: find the single best prophet and fix it; then find the prophet that, with the first, gives the smallest committee error; fix that, and repeat until the committee has p members. The prophets are typically weak learners, like stumps or small trees, which resist overfitting, and the committee size stays modest.", chapter="Boosting and its limits"),
    S(custom("Boosting: build the committee greedily", p_boost_chain(3)),
      "Step one: search the whole pool of m prophets and keep the single best one, h one star. Step two: keep it fixed and search again for the partner that gives the best committee of two. Step three: keep both fixed and search for the third. And so on, up to p."),
    S(custom("Boosting: the formula", p_boost_chain(4)),
      "The formula says: h p star is the arg min, over the one new prophet h p, of the average training error of the committee made from the old fixed prophets, h one star up to h p minus one star, plus the new h p. "
      "The indicator is one when the label times the sum of votes is negative. Only the new prophet is searched."),
    S(custom("Boosting: the cost", p_boost_chain(5)),
      "The cost: we do p searches, each over m prophets, so p times m evaluations. Full committee ERM needed about m to the power p. With m equals a hundred and p equals five, that is about five hundred against seventy-five million. "
      "The price: greedy is not guaranteed to find the best committee."),
    S(custom("Boosting example (recitation 5, slide 13)", p_boost_ex(2)),
      "A worked example from recitation five. Four points: red at (1,2), (1,1), (2,1); blue at (2,2); on a tie, predict blue. Stump one says blue if x one is above one and a half: right on (2,2) but it calls (2,1) blue: three of four. Stump two says blue if x two is above one and a half: wrong on (1,2): three of four. Stump three says blue if x one is above two: red everywhere, wrong only on (2,2): three of four."),
    S(custom("Boosting example (recitation 5, slide 13)", p_boost_ex(3)),
      "Now the committee. A point is blue only if at least two stumps say blue. Stump three never does, so both stump one and stump two must say blue: x one above one and a half, AND x two above one and a half. That is the small blue box at the top right."),
    S(custom("Boosting example (recitation 5, slide 13)", p_boost_ex(4)),
      "Check with votes. Blue is plus one, red is minus one. Point one-two: minus one, plus one, minus one, sum minus one, red, correct. Point one-one: minus three, red, correct. Point two-two: plus one, plus one, minus one, sum plus one, blue, correct. Point two-one: plus one, minus one, minus one, minus one, red, correct. Four of four."),
    S(custom("Boosting example (recitation 5, slide 13)", p_boost_ex(5)),
      "Why does the slide mention ties? Stumps one and two alone disagree at (1,2) and (2,1), giving sums of zero; with blue on ties both would be called blue, two mistakes. The third stump breaks the ties and fixes both. Two caveats: the slide's three stumps are illustrative, not exactly the greedy path, and the boosting formula counts a tie as not an error while the example says blue on ties, so state your tie rule."),
    S(bullets("Bagging versus boosting", [
        "Bagging: trees trained INDEPENDENTLY on different bootstrap samples, then all vote. Goal: lower correlation.",
        "Random forest: bagging PLUS a random feature subset at every node. Even lower correlation.",
        "Boosting: prophets added ONE BY ONE, each chosen to fix the committee's current mistakes. Goal: a strong committee from weak learners.",
        "Cost: full ERM over committees about m^p; boosting about p x m.",
        "Slide 13 summary: a deep tree overfits, so use shallow trees; combine by vote or by averaging proportions."]),
      "Let's compare. Bagging trains trees independently on different bootstrap samples, then all vote. A random forest adds a random feature subset at every node, lowering the correlation further. Boosting adds prophets one by one, each fixing the committee's current mistakes. Cost: exhaustive committee ERM is about m to the p, boosting about p times m. Slide thirteen: a deep tree overfits, so use shallow trees and combine them by a vote or by averaging proportions."),
    S(custom("Some decision rules are not axis aligned (slide 14)", p_axis(2)),
      "One last slide, fourteen. Trees cut the space with vertical and horizontal lines only: axis-aligned rules. When the true boundary is diagonal, a tree, or even a forest, must approximate it with a staircase of many splits. Trees work very well on axis aligned data and have a poor inductive bias otherwise. A single slanted line would do the job. That is the next video: linear models, their VC dimension, and gradient descent."),
]

# ---------------- Chapter 6: Exam workshop and wrap-up ----------------
SCENES += [
    S(slide_image(EXB, 8, "2026 Moed B, Question 6 (6 points): random forest, feature subsets and correlation.", "Exam workshop: Moed B, Question 6", crop=(0.08, 0.08, 0.92, 0.47), zoom_box=(120, 240, W - 120, 1010)),
      "Important for the exam. A real question from the lecturer's Moed B exam: question six, six points. In a random forest, at each split a random subset of the d features is chosen, and the best split is selected only from it. Suppose we remove this restriction and consider all d features at every split. Part one, two points: how does this affect the correlation between the trees? Part two, two points: how does it affect the generalization error? Part three, two points: what other factor in the training process influences the correlation between trees? Explain how.",
      chapter="Exam workshop and wrap-up", exam="2026 Moed B, Q6 (6 pts)"),
    S(custom("Moed B Q6.1: correlation", p_corr_trees(1)),
      "Part one. Without the restriction, every tree looks at all the features at every split. Say f one is the strongest feature, with the biggest entropy reduction. Then f one is chosen at the top node of nearly every tree. On the right, with a random subset, f one is only sometimes on offer, so other features reach the root.",
      exam=EXQ6),
    S(custom("Moed B Q6.1: correlation", p_corr_trees(2)),
      "Answer: the correlation increases. The dominant features win the top nodes in the vast majority of trees, which makes the trees very similar. Two points.", exam=EXQ6),
]
SCENES += derivation_steps("Moed B Q6.2: why correlation hurts (extra intuition)", [
    (r"\mathrm{Var}(\mathrm{average\ of\ }B\ \mathrm{trees})\ =\ \rho\,\sigma^{2}\ +\ \frac{(1-\rho)\,\sigma^{2}}{B}", "variance of an average of B equally noisy trees with pairwise correlation rho",
     "Part two. First, an intuition that goes slightly beyond the slides, but explains the official answer. Averaging B trees, each with variance sigma squared and pairwise correlation rho, gives variance rho sigma squared plus, one minus rho, sigma squared over B. This is a known fact, not something you must derive."),
    (r"\rho=1:\ \ \sigma^{2}\qquad \rho=0.5,\ B=100:\ \ 0.505\,\sigma^{2}", "fully correlated: averaging does nothing; half correlated: only halves the variance",
     "If the correlation is one, the variance stays sigma squared: averaging does nothing. If the correlation is one half, even with a hundred trees the variance is only zero point five zero five sigma squared, about half."),
    (r"\rho=0:\ \ \frac{\sigma^{2}}{B}\qquad \rho=0,\ B=100:\ \ 0.01\,\sigma^{2}", "uncorrelated: the variance falls like 1/B",
     "If the correlation is zero, the variance is sigma squared over B: a hundred times smaller with a hundred trees. Lower correlation is what makes averaging work."),
], legend=[(r"\rho", "correlation between two trees"), (r"\sigma^{2}", "variance of one tree"), (r"B", "number of trees")], size=54, exam=EXQ6)
SCENES += [
    S(bullets("Moed B Q6.2 and Q6.3: write the answer", [
        "2. Generalization error INCREASES (worse). Ensembles work by REDUCING VARIANCE: averaging low-correlation models cancels their individual errors (overfitting).",
        "With high correlation the averaging is less effective, so the ensemble cancels fewer errors.",
        "3. Bagging (bootstrap aggregation: sampling the training examples with replacement). Each tree trains on a different subset of the samples, creating diversity and REDUCING correlation.",
        "Format: state the direction, then the mechanism in two to four sentences."],
        ),
      "How to write the answers. Part two: the generalization error increases. The power of a random forest, and of ensembles, comes from reducing variance by averaging low-correlation models; the higher the correlation, the less the averaging cancels the trees' individual errors, so the ensemble overfits more. Part three: bagging, bootstrap aggregation. Each tree trains on a different bootstrap sample, which creates diversity and reduces correlation. State the direction, then the mechanism, in two to four sentences.", exam=EXQ6),
    S(bullets("Where older exams went further (1/2): AdaBoost", [
        "AdaBoost (not on this year's slides): a boosting method that reweights the EXAMPLES. After each round, the weight of examples the new prophet got wrong goes UP, so the next weak learner is forced to be different.",
        "Final prediction: sign of the weighted sum of the weak learners. Training error bound: exp(-2 gamma^2 T), where each learner has error at most 0.5 - gamma. Example: gamma 0.1, T = 100 rounds: exp(-2) = 0.135.",
        "Asked in 2018 Moed A Q7, 2018 Moed B Q1, 2019 Moed A Q9, 2019 Moed B Q3, 2022 Moed A Q9 (modified update: favour the easy examples, so the rules become MORE correlated)."]),
      "A word about older exams, which went further than this year's slides. They ask about AdaBoost, a boosting method that reweights the examples: after each round the weight of the examples the new prophet got wrong goes up, so the next weak learner is forced to be different. The final answer is the sign of a weighted sum. If every weak learner has error at most one half minus gamma, the training error after T rounds is at most e to the minus two gamma squared T: with gamma zero point one and a hundred rounds, about zero point one three five. It appeared in 2018 and 2019 on both dates, and in 2022 with a modified update.",
      exam="Older exams: AdaBoost recurs (5 of 7 exams)"),
    S(bullets("Where older exams went further (2/2): trees", [
        "Bagging and variance: 2019 Moed B Q8 (average of 100 trees versus the best-on-training tree: averaging has lower variance, the single best-on-training tree has lower training error but larger optimism).",
        "2022 Moed A Q4: majority of identical trees = one tree; random rotations make different trees; positive rescaling of features changes nothing for trees.",
        "Both rest on this video's ideas: diversity, correlation and variance."]),
      "Other older questions ask why averaging many trees lowers variance, and why identical trees vote like one tree. In 2019, the single tree that is best on the training set has a lower training error but a larger gap to its test error. In 2022, a majority of identical trees is just one tree, random rotations make the trees different, and positive rescaling of features changes nothing. You do not need these for this year's slides, but they rest on this video's ideas: diversity, correlation and variance."),
]
SCENES += [
    S(bullets("Common mix-ups", [
        "In the tables, +1 and -1 mean correct and mistake, NOT the class labels. Use an odd number of prophets (ties).",
        "Same individual error (10%) does not mean same committee error: correlated 10%, independent 2.8%. Prophets must be better than chance AND uncorrelated. Majority wrong = at least two of three wrong.",
        "Bagging = bootstrap (WITH replacement), not disjoint pieces. The same algorithm on the same data gives the same tree. 37% is a limit: N = 10 gives 35%.",
        "A random forest = bagging + a random feature subset at EACH SPLIT.",
        "Hard and soft votes can disagree (0.9, 0.4, 0.4): hard says -, soft says +.",
        "Boosting is greedy and goes one prophet at a time. Bagging trees are independent (parallel)."]),
      "Common mix-ups. Plus one and minus one in the tables mean correct and mistake, not class labels; use an odd number of prophets. The same individual error does not mean the same committee error: it depends on correlation, and prophets must be better than chance and uncorrelated. Bagging is bootstrap sampling with replacement, not cutting the data into pieces, and thirty-seven percent is a limit: thirty-five for N equals ten. A random forest is bagging plus a random feature subset at each split. Hard and soft votes can disagree. Boosting is greedy and sequential; bagging trees are independent.",
      chapter=None),
    S(bullets("Summary", [
        "One deep tree overfits (1000 features: 2^1000 boxes): use many shallow trees, y = sign(sum of h_k(x)). Helps only if prophets are better than chance AND different: same 10% each, correlated 10%, independent 2.8%.",
        "ERM over committees: all C(m,p) groups, about m^p, infeasible. Bagging: N draws with replacement, 37% left out (out-of-bag = free validation). Random forest adds a random feature subset at each split. Vote or average probabilities.",
        "Boosting: greedy, one prophet at a time, earlier ones fixed: about p x m searches. Trees are axis aligned: poor on diagonals.",
        "2026 Moed B Q6: all features at every split means HIGHER correlation and HIGHER generalization error; bagging is the other factor. Older exams: AdaBoost, error at most exp(-2 gamma^2 T)."]),
      "Let's summarize. One deep tree overfits, so we vote with many shallow trees. A committee helps only if the prophets are better than chance and make different mistakes: with ten percent error each, correlated prophets give ten percent, independent ones two point eight. Exhaustive committee ERM is about m to the p, so we use bagging, with about thirty-seven percent of examples left out and the out-of-bag error as free validation; random forests, with a random feature subset at each split; and boosting, about p times m searches. On the lecturer's Moed B question, removing the feature subset raises the correlation and the generalization error, and bagging is the other factor."),
    S(bullets("Answer from memory before video 9", [
        "1. Three prophets are each wrong 10% of the time: why is the majority wrong 10% if correlated but only 2.8% if independent (show the calculation)? Name the three cases where an ensemble does not help.",
        "2. How does a bootstrap sample differ from the training set, and why add a random feature subset? How does boosting choose its next prophet, and why is it cheaper than full committee ERM?",
        "3. Moed B Q6: what happens to correlation and generalization error if every split may use all d features? Which other factor controls correlation?",
        "Then try the questions under this video, and the lecturer's 2026 Moed B Q6 on your own."]),
      "Before video nine, answer from memory. One: three prophets are each wrong ten percent of the time; why is the majority wrong ten percent if correlated but two point eight if independent? Show the calculation, and name the three cases where an ensemble does not help. Two: how does a bootstrap sample differ from the training set, why add a random feature subset, and how does boosting choose its next prophet? Three: on Moed B question six, what happens if every split may use all features, and which other factor controls the correlation? Next: linear models."),
]

QUESTIONS = [{'q': 'Three prophets are each wrong on 10% of the matches, and they are PERFECTLY correlated (always the same answer). How often is '
       'their majority vote wrong?',
  'options': ['0%', '2.8%', '10%', '30%'],
  'answer': 2,
  'explain': 'All three are wrong on the same 100 of 1000 matches, so the vote is wrong on exactly those 100: 10%. Three copies of one '
             'prophet give no gain.',
  'exam': True},
 {'q': 'Three INDEPENDENT prophets are each wrong 10% of the time. What is the chance the majority vote is wrong?',
  'options': ['0.1%', '2.8%', '10%', '27%'],
  'answer': 1,
  'explain': 'Wrong when at least two are wrong: 3 x 0.1^2 x 0.9 + 0.1^3 = 0.027 + 0.001 = 0.028 (28 of 1000).',
  'exam': True},
 {'q': 'Independent voters are each right only 40% of the time. What happens to the accuracy of the majority vote of 3 voters?',
  'options': ['It rises above 40%', 'It stays 40%', 'It drops to 35.2%', 'It becomes 100%'],
  'answer': 2,
  'explain': '3 x 0.4^2 x 0.6 + 0.4^3 = 0.288 + 0.064 = 0.352: worse than one voter. A committee must be better than chance (recitation 5, '
             'slide 9).'},
 {'q': 'In which situation does an ensemble NOT help?',
  'options': ['The prophets make mistakes on different examples',
              'All prophets are perfectly correlated (copies of each other)',
              'Each prophet is right 90% of the time',
              'The number of prophets is odd'],
  'answer': 1,
  'explain': 'Slide 5: an ensemble does not help when one prophet is already perfect, when all prophets have no predictive power, or when '
             'they are perfectly correlated: voting just repeats one prophet.',
  'exam': True},
 {'q': 'ERM over committees: you choose the best group of p = 3 out of m prophets. How many groups must be tried?',
  'options': ['3m', 'm + 3', 'C(m, 3), about m^3 / 6', '2^m'],
  'answer': 2,
  'explain': 'Slide 10: all subsets of p out of m prophets, C(m, p), which grows like m^p. For m = 100 and p = 5 that is 75,287,520 '
             'groups. Exponential in p.'},
 {'q': 'Why is it not enough to simply grow ONE very deep tree for a data set with 1000 features? What do we do instead?',
  'open': True,
  'explain': 'Using every feature needs depth at least 1000, so about 2^1000 boxes: infeasible, and a deep tree overfits. Instead use many '
             'shallow trees (say depth 6) and combine their predictions by a vote (slides 58-59).'},
 {'q': 'A bootstrap sample of N examples is drawn how, and about what fraction of the distinct examples does a tree see when N is large?',
  'options': ['Without replacement; 100%', 'With replacement; about 63%', 'With replacement; about 37%', 'Without replacement; 63%'],
  'answer': 1,
  'explain': 'N draws with replacement. Each example is missed with probability (1 - 1/N)^N, which tends to 1/e = 0.368, so about 63% of '
             'the distinct examples are seen (some more than once).',
  'exam': True},
 {'q': 'What does a random forest add on top of bagging?',
  'options': ['More trees', 'Boosting weights', 'A random subset of the features considered at each split', 'Deeper trees'],
  'answer': 2,
  'explain': 'Slide 60: a random forest is bagging plus a random subset of the features at each node. This reduces the correlation between '
             'trees.',
  'exam': True},
 {'q': 'Three trees give P(+) = 0.9, 0.4, 0.4. What do the hard (majority) vote and the soft (average) vote say?',
  'options': ['Both +', 'Both -', 'Hard -, soft +', 'Hard +, soft -'],
  'answer': 2,
  'explain': 'Hard: two of three trees say - (0.4 < 0.5). Soft: (0.9+0.4+0.4)/3 = 0.57 > 0.5, so +. The confident tree wins the average, '
             'not the vote.'},
 {'q': 'In a random forest we REMOVE the random feature subset and let every split consider all d features. What happens to the '
       'correlation between the trees and to the generalization error?',
  'options': ['Correlation decreases, error decreases',
              'Correlation increases, error increases',
              'Correlation increases, error decreases',
              'Neither changes'],
  'answer': 1,
  'explain': '(Like 2026 Moed B, Q6.1-6.2.) The dominant features win the top nodes of almost every tree, so the trees look alike '
             '(higher correlation). Averaging highly correlated trees reduces variance less, so the generalization error increases.',
  'exam': True},
 {'q': 'In AdaBoost (older exams), after a round, which training examples get a HIGHER weight?',
  'options': ['The ones the new weak learner classified correctly',
              'The ones it misclassified',
              'All examples equally',
              'Only the examples left out of the bootstrap'],
  'answer': 1,
  'explain': 'The original update raises the weight of misclassified examples, forcing the next weak learner to be different. A modified '
             'update that favours correct examples (2022 Moed A Q9) gives more correlated rules.',
  'exam': True},
 {'q': 'In a random forest, besides the random feature subset, which other factor influences the correlation between trees? Explain how.',
  'open': True,
  'explain': '(Like 2026 Moed B, Q6.3.) Bagging (bootstrap aggregation): each tree is trained on a different bootstrap sample (draws '
             'with replacement) of the training examples. This creates diversity between the trees and reduces their correlation, so '
             'averaging cancels more of their individual errors.',
  'exam': True},
 {'q': 'Derive why a bootstrap sample of N examples leaves out about 37% of them, and say what the out-of-bag error is.',
  'open': True,
  'explain': 'One example is missed in one draw with probability 1 - 1/N; the N draws are independent, so it is never drawn with '
             'probability (1 - 1/N)^N, which tends to 1/e = 0.368 (N = 10: 0.349). Out-of-bag error: predict each example only with the '
             'trees that never saw it and count the mistakes: a free validation error.',
  'exam': True}]

EXAM_FOCUS = ['Why ensembles work: prophets must be better than chance and DECORRELATED. Compute the vote error for independent prophets (3 x 0.1^2 x '
 '0.9 + 0.1^3 = 2.8%) versus 10% for correlated ones.',
 'The vote formula y = sign(sum of h_k(x)), the three cases where an ensemble does not help, and why voters worse than chance make the '
 'committee worse.',
 'Random forest = bagging (bootstrap samples, draws with replacement, about 37% left out, out-of-bag error) + a random feature subset at '
 'each split. Both reduce correlation between trees. 2026 Moed B Q6 asks exactly this: explain the direction and the mechanism in 2 '
 'to 4 sentences.',
 'Why correlation matters: averaging low-correlation models reduces variance; high correlation means the averaging cancels less. All '
 'features at every split means higher correlation and higher generalization error.',
 'Boosting = greedy, one prophet at a time with earlier ones fixed (about p x m instead of m^p). Hard vote versus soft vote (0.9, 0.4, '
 '0.4).',
 'Older exams went further: AdaBoost (reweighting examples, training error at most exp(-2 gamma^2 T)), averaging trees lowers variance, '
 'identical trees vote like one tree.']

EXAM_PRACTICE = ['2026 Moed B, Question 6: random forest, feature subsets and correlation between trees (exams/IML_2026_Moed_B.pdf, page 8); '
 'official answer: exams/IML_2026_Moed_B_Answer.pdf',
 'Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed B, Question 8: the average of 100 trees '
 'versus the tree with the lowest training error, variance and optimism (exams/67577_2019_2_2_1.pdf).',
 'Secondary (older exam, our answer in notes/exams_older.md): 2018 Moed A, Question 7 and 2019 Moed A, Question 9: AdaBoost training bound '
 'exp(-2 gamma^2 T) and generalization (exams/67577_2018_2_1_1.pdf, exams/67577_2019_2_1_1.pdf).',
 'Secondary (older exam, our answer in notes/exams_older.md): 2022 Moed A, Question 4 (majority of trees on rotated or rescaled features) '
 'and Question 9 (modified AdaBoost update) (exams/67577_2022_2_1_1.pdf).']

RECITATION_PRACTICE = ['Recitation 5, slide 8: recompute the accuracy of each of the three stumps and of the majority committee on the eleven points.',
 'Recitation 5, slide 9: compute the majority-vote accuracy of 3 and of 5 independent voters with accuracy 0.6, then with accuracy 0.4.',
 'Lecture 4, slides 6-9: recompute the 28 of 1000 count row by row, then the vote error of 7 independent prophets with error 0.1 (answer '
 '0.27%).',
 'Recitation 5, slide 13: redo the boosting example with the greedy rule. Step 2 should prefer the always-red stump. Count the errors, '
 'with ties counted as blue.',
 'Lecture 3 slide 63 and recitation 5 slide 10: compute (1 - 1/N)^N for N = 5, 10, 100 and explain the out-of-bag error.',
 'Lecture 3 slide 62: soft-vote three trees with P(+) = 0.7, 0.2, 0.2 and compare with the hard vote.',
 'Lecture 4 slide 12: write the boosting objective for p = 2 and explain why only the new prophet is searched.']

CHEATSHEET = ['Committee vote (binary): y = sign(sum_k h_k(x)), h_k in {-1, +1}; use an odd p (ties otherwise). Multiclass: arg max of the number of '
 'votes.',
 'Ensembles help only if prophets are better than chance AND uncorrelated. Three prophets, 10% error each: correlated 10%, independent '
 '2.8%.',
 'Vote error, independent, p odd, error e: sum over k > p/2 of C(p,k) e^k (1-e)^(p-k). p=3: 0.028, p=5: 0.0086, p=7: 0.0027.',
 'Voters with accuracy 0.6: majority of 3 gives 0.648, of 5 gives 0.683. With accuracy 0.4 the majority of 3 gives 0.352 (worse).',
 'Does not help: a perfect prophet exists, all prophets are coin flips, or the prophets are perfect copies.',
 'ERM over committees: C(m,p), about m^p, infeasible (m=100, p=5: 75,287,520). Next: bagging, random forests, boosting.',
 'Bagging: N draws with replacement; P(never drawn) = (1 - 1/N)^N -> 1/e = 0.368 (N=10: 0.349); out-of-bag examples give a free validation '
 'error.',
 'Random forest = bagging + random feature subset at each split (about sqrt(d)); lower correlation between trees, lower variance of the '
 'average.',
 'Naive (same data, same algorithm) gives the same tree: correlation 1. Diversity must come from different data or features.',
 'Hard vote (majority label) vs soft vote (average probabilities): 0.9, 0.4, 0.4 -> hard -, soft + (0.57).',
 'Boosting: greedy, fix h1*..h(p-1)*, search one new h_p to minimize the committee error: about p x m vs m^p. Weak learners (stumps).',
 'Moed B Q6: all features at each split -> correlation up, generalization error up (variance reduced less). Other factor: bagging.',
 'Older exams: AdaBoost raises weights of misclassified examples; training error at most exp(-2 gamma^2 T).']

FLASHCARDS = [{'front': 'Majority vote of p prophets with labels +-1: formula?',
  'back': 'y = sign(sum over k of h_k(x)). Use odd p to avoid ties (sum 0).',
  'exam': False},
 {'front': 'When does an ensemble NOT help?',
  'back': 'A perfect prophet already exists; prophets have no predictive power (no better than chance); prophets are perfectly correlated '
          '(copies).',
  'exam': True},
 {'front': 'Three prophets, each wrong 10%: vote error if correlated vs independent?',
  'back': 'Correlated: 10% (100/1000). Independent: 2.8% (28/1000) = 3 x 0.1^2 x 0.9 + 0.1^3.',
  'exam': True},
 {'front': 'Five independent prophets, error 0.1 each: vote error?',
  'back': '10 x 0.1^3 x 0.9^2 + 5 x 0.1^4 x 0.9 + 0.1^5 = 0.0086 (about 0.86%).',
  'exam': False},
 {'front': 'Why must voters be better than chance?',
  'back': 'If each is right only 0.4, the majority of 3 is right 0.352: worse. A foolish committee amplifies foolishness.',
  'exam': False},
 {'front': 'Why is ERM over committees hard?',
  'back': 'Trying all groups of p out of m prophets costs C(m,p), about m^p (m=100, p=5: 75 million). Exponential; impossible for an '
          'infinite class.',
  'exam': False},
 {'front': 'In the 1/-1 tables of slides 6-7, what do +1 and -1 mean?',
  'back': '+1 = the prophet is correct on this match, -1 = it makes a mistake (not class labels). The majority is right iff most prophets '
          'are right.',
  'exam': False},
 {'front': 'Why not one very deep tree for 1000 features?',
  'back': 'Using every feature needs depth at least 1000: 2^1000 boxes. Use many shallow trees (depth about 6) as a committee.',
  'exam': False},
 {'front': 'Recitation 5 slide 8: three stumps 6/11, 7/11, 9/11, committee?',
  'back': '10/11: stump 1 always red, so the vote is blue only when stumps 2 and 3 both say blue: the box x1 < 5.5 and x2 < 3.5.',
  'exam': False},
 {'front': 'What does the vote error curve look like for independent prophets with error 0.1?',
  'back': '10% (p=1), 2.8% (3), 0.86% (5), 0.27% (7), falling toward 0. Correlated prophets stay at 10%.',
  'exam': False},
 {'front': 'What is bagging? Fraction of examples a tree does not see?',
  'back': 'ERM on bootstrap samples: N draws with replacement. (1 - 1/N)^N -> 1/e = 0.37 are never drawn (out-of-bag); the tree sees about '
          '63% of the distinct examples.',
  'exam': True},
 {'front': 'What is the out-of-bag error?',
  'back': 'Predict each example using only the trees that never saw it, and count mistakes: a free validation error from the 37% left out.',
  'exam': False},
 {'front': 'What is a random forest?',
  'back': 'Bagging plus a random subset of the features offered at EACH split (Breiman). Reduces correlation between trees and improves '
          'generalization.',
  'exam': True},
 {'front': '2026 Moed B Q6: all features at every split, what happens?',
  'back': 'Correlation increases (dominant features win the top nodes of most trees) and generalization error increases (averaging cancels '
          'less variance). The other factor reducing correlation is bagging (bootstrap).',
  'exam': True},
 {'front': 'Why does the naive approach (train the same tree many times) fail?',
  'back': 'Training is deterministic: same data gives the same tree. Ten identical trees vote like one (correlation 1).',
  'exam': False},
 {'front': 'Hard vote versus soft vote?',
  'back': 'Hard: majority label. Soft: average the predicted probabilities, then arg max. Example 0.9, 0.4, 0.4: hard -, soft + (0.57).',
  'exam': False},
 {'front': 'Boosting: how is the next prophet chosen?',
  'back': 'Fix the earlier prophets; choose the one new prophet that minimizes the training error of the whole committee (greedy ERM). '
          'Uses weak learners.',
  'exam': False},
 {'front': 'Boosting versus full committee ERM: cost?',
  'back': 'Boosting: p searches over m prophets, about p x m. Full committee ERM: C(m,p), about m^p.',
  'exam': False},
 {'front': 'AdaBoost (older exams): what changes each round, and the training bound?',
  'back': 'The weights of misclassified examples increase. Training error is at most exp(-2 gamma^2 T) when each weak learner has error at '
          'most 0.5 - gamma.',
  'exam': True},
 {'front': 'Why are trees poor on diagonal boundaries?',
  'back': 'They only cut with axis-aligned splits, so a diagonal needs a staircase of many splits. A linear model needs one rule.',
  'exam': False},
 {'front': 'Bagging versus boosting?',
  'back': 'Bagging: independent trees on bootstrap samples, all vote (lower correlation). Boosting: prophets added one by one to fix the '
          'committee, greedy.',
  'exam': False}]

