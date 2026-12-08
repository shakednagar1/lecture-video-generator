from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

L1 = "Lecturs/iml_2026_27_week01_student.pdf"
R1 = "Recitations/Recitation 1 2026-27 (1).pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"

VIDEO = {
    "id": "v02-erm-bias-pac",
    "number": 2,
    "lecture": 1,
    "lecture_title": "ERM, bias, estimation error and PAC",
    "title": "ERM, bias vs estimation error, PAC and how many examples are enough",
    "subtitle": "The formal dictionary, bias, estimation error, overfitting, the bias-variance trade-off, PAC, the sample-size bound with a full proof, and train, validation and test sets",
    "source": "Week 1, slides 15-41 (incl. the appendix derivation); Week 2, slides 3-12 (repeat, covered here once)",
    "recitation": "Recitation 1, slides 14-27; Recitation 2, slides 3-4; Exercise 1, scenarios 3-6 and PAC part",
}

PANEL = PANEL2
C_H1, C_H2 = CYAN, PINK


def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def hbar(d, x0, y, w, parts, h=46, size=26):
    """horizontal stacked bar; parts = [(fraction, fill, outline, text)]"""
    x = x0
    for fr, fill, outl, txt in parts:
        wd = w * fr
        if wd < 1: continue
        d.rectangle([x, y, x + wd, y + h], fill=fill, outline=outl, width=2)
        if txt and wd > 70: center_text(d, x + wd / 2, y + h / 2, txt, size, INK, True)
        x += wd

def tick(d, c, ok, r=20, width=5):
    x, y = c
    if ok:
        d.line([(x - r * .6, y), (x - r * .15, y + r * .5), (x + r * .65, y - r * .5)], fill=GREEN, width=width)
    else:
        d.line([(x - r * .5, y - r * .5), (x + r * .5, y + r * .5)], fill=RED, width=width)
        d.line([(x - r * .5, y + r * .5), (x + r * .5, y - r * .5)], fill=RED, width=width)

def dashed(d, pts, color=ORANGE, width=3, dash=12, gap=8):
    for p0, p1 in zip(pts, pts[1:]):
        L = math.dist(p0, p1)
        if L == 0: continue
        ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        s = 0
        while s < L:
            e = min(s + dash, L)
            d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
            s += dash + gap


# ======================================================================
# the recitation example: five training points, four functions, eight "all data" points
# ======================================================================
PTS = [(-1, -1), (-0.2, -0.4), (0, 0), (0.3, 0.6), (1, 1)]          # samples 1-5 (the training set)
NEW = [(2, 2), (2.5, 2.5), (3, 3)]                                    # samples 6-8 (new data)
_poly = np.polyfit([p[0] for p in PTS], [p[1] for p in PTS], 4)
FUN = {
    "f1": (lambda x: 2 * x, CYAN),
    "f2": (lambda x: x, PINK),
    "f3": (lambda x: 0.8 * math.copysign(abs(x) ** 0.3, x), ORANGE),
    "f4": (lambda x: float(np.polyval(_poly, x)), GREEN),
}
# which of the eight samples each function gets right (read from the recitation figure; matches the slide-18 counts)
RIGHT = {"f1": {2, 3, 4}, "f2": {1, 3, 5, 6, 7, 8}, "f3": {3}, "f4": {1, 2, 3, 4, 5}}
EMP = {k: sum(1 for i in range(1, 6) if i not in v) for k, v in RIGHT.items()}       # errors on samples 1-5
TRUE = {k: sum(1 for i in range(1, 9) if i not in v) for k, v in RIGHT.items()}      # errors on samples 1-8

def plane(d, x0, y0, x1, y1, xr, yr):
    """draw axes; returns mapping function"""
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=PANEL, outline=EDGE, width=2)
    def mp(x, y):
        return (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))
    d.line([mp(xr[0], 0), mp(xr[1], 0)], fill=DIM, width=2)
    d.line([mp(0, yr[0]), mp(0, yr[1])], fill=DIM, width=2)
    return mp

def p_funcs(step):
    """step 0: points; 1: four functions; 2: ERM table of empirical risks (right side); 3: new points (wider window)"""
    def p(d, im):
        wide = step >= 3
        xr = (-3.3, 3.3) if wide else (-2, 2)
        yr = (-3.3, 3.3) if wide else (-2, 2)
        mp = plane(d, 100, 170, 1000, 880, xr, yr)
        d.text((120, 180), "Plot: x (input) across, y (target) up", font=font(26), fill=GREY)
        if step >= 1:
            for k, (f, col) in FUN.items():
                xs = np.linspace(xr[0], xr[1], 400)
                pts = []
                for x in xs:
                    y = f(x)
                    if yr[0] <= y <= yr[1]: pts.append(mp(x, y))
                    elif pts:
                        dashed(d, pts, col, 4); pts = []
                dashed(d, pts, col, 4)
                ex = xr[1] - 0.2
                yy = f(ex) if abs(f(ex)) < yr[1] else (yr[1] - 0.3 if f(ex) > 0 else yr[0] + 0.3)
                d.text((mp(ex, yy)[0] - 20, mp(ex, yy)[1] - 40), k, font=font(32, True), fill=col)
        for i, (x, y) in enumerate(PTS):
            c = mp(x, y)
            d.ellipse([c[0] - 14, c[1] - 14, c[0] + 14, c[1] + 14], fill=INK, outline=GREY, width=3)
            d.text((c[0] + 16, c[1] + 6), f"{i + 1}", font=font(26, True), fill=INK)
        if wide:
            for j, (x, y) in enumerate(NEW):
                c = mp(x, y)
                d.ellipse([c[0] - 14, c[1] - 14, c[0] + 14, c[1] + 14], fill=PALE_RE, outline=RED, width=4)
                d.text((c[0] - 44, c[1] - 6), f"{j + 6}", font=font(26, True), fill=RED)
        # right panel
        if step == 0:
            box(d, (1060, 220, 1820, 820), "", fill=CARD, outline=TEAL, width=3)
            d.text((1090, 240), "The problem setting", font=font(36, True), fill=TEAL)
            text_block(d, (1090, 305), "Input space X, target space Y.\nTraining samples (x_i, y_i), i = 1..n.\nA real distribution D, mostly unknown.\nWe believe some function f: X to Y models the data. How do we find it?", 32, INK, maxw=700)
        else:
            box(d, (1060, 220, 1820, 880), "", fill=CARD, outline=ORANGE, width=3)
            d.text((1090, 240), "Hypothesis class H = {f1, f2, f3, f4}", font=font(34, True), fill=ORANGE)
            y = 310
            for k, (f, col) in FUN.items():
                d.text((1090, y), k, font=font(34, True), fill=col)
                if step >= 2:
                    right = sorted(i for i in RIGHT[k] if i <= 5)
                    d.text((1170, y + 2), "right on " + (",".join(map(str, right))), font=font(28), fill=INK)
                    d.text((1440, y), f"L = {EMP[k]}/5", font=font(34, True), fill=(GREEN if EMP[k] == 0 else INK))
                y += 70
            if step >= 2:
                text_block(d, (1090, y + 20), "Empirical risk (0-1 loss) = fraction of the 5 training points it gets wrong. f4 has the lowest: ERM picks f4.", 30, CYAN, maxw=700)
            if step >= 3:
                text_block(d, (1090, y + 190), "New points 6, 7, 8 lie on f2. f4 (the ERM choice) misses all three.", 30, RED, maxw=700, bold=True)
    return p

def p_table8(step):
    """error table over the 8 samples; step 1 = ticks, 2 = empirical, 3 = true, 4 = answers"""
    def p(d, im):
        x0, y0, cw, rh = 330, 200, 100, 90
        d.text((100, y0 + 14), "sample", font=font(30, True), fill=GREY)
        for i in range(1, 9):
            fill = CARD if i <= 5 else PALE_RE
            d.rounded_rectangle([x0 + (i - 1) * cw + 6, y0, x0 + i * cw - 6, y0 + 60], radius=10, fill=fill, outline=(EDGE if i <= 5 else RED), width=2)
            center_text(d, x0 + (i - 1) * cw + cw / 2, y0 + 30, str(i), 30, INK, True)
        d.text((x0, y0 - 38), "training samples 1-5", font=font(24), fill=GREY)
        d.text((x0 + 5 * cw, y0 - 38), "new data 6-8", font=font(24), fill=RED)
        for r, (k, (f, col)) in enumerate(FUN.items()):
            y = y0 + 80 + r * rh
            d.text((100, y + 14), k, font=font(40, True), fill=col)
            for i in range(1, 9):
                d.rounded_rectangle([x0 + (i - 1) * cw + 6, y, x0 + i * cw - 6, y + 70], radius=10, fill=CARD, outline=EDGE, width=2)
                tick(d, (x0 + (i - 1) * cw + cw / 2, y + 35), i in RIGHT[k], 20, 5)
            if step >= 2:
                d.text((x0 + 8 * cw + 30, y + 14), f"empirical {EMP[k]}/5", font=font(32, True), fill=CYAN)
            if step >= 3:
                d.text((x0 + 8 * cw + 330, y + 14), f"true {TRUE[k]}/8 = {TRUE[k] / 8:.3f}", font=font(32, True), fill=ORANGE)
        if step >= 4:
            box(d, (100, 700, W - 100, 900), "", fill=CARD, outline=GREEN, width=3)
            formula(im, (160, 730), r"f^{*}=f_2:\ \mathrm{bias}=\frac{2}{8}=0.25\qquad f_{\mathrm{ERM}}=f_4:\ \mathrm{estimation\ error}=\frac{3}{8}-\frac{2}{8}=0.125", 54, maxw=1600)
            d.text((160, 830), "Total true risk of the ERM choice: 0.375 = 0.25 + 0.125", font=font(34, True), fill=GREEN)
    return p

def p_ellipse(step):
    def p(d, im):
        d.ellipse([200, 260, 1100, 860], fill=CARD, outline=TEAL, width=5)
        d.text((260, 290), "hypothesis class H", font=font(36, True), fill=TEAL)
        pe, ps, pr = (420, 650), (880, 760), (1400, 880)
        pr = (1380, 820)
        for c, lab, col in [(pe, "f_ERM", GREEN), (ps, "f*", ORANGE)]:
            d.ellipse([c[0] - 18, c[1] - 18, c[0] + 18, c[1] + 18], fill=col)
            d.text((c[0] - 40, c[1] + 26), lab, font=font(34, True), fill=col)
        d.ellipse([pr[0] - 18, pr[1] - 18, pr[0] + 18, pr[1] + 18], fill=PINK)
        d.text((pr[0] - 70, pr[1] + 26), "f_real (the truth)", font=font(34, True), fill=PINK)
        if step >= 1:
            arrow(d, pe, ps, GREEN, 6, 20, "estimation error", 32, (0, -42), both=True)
            text_block(d, (1180, 300), "Estimation error = how much worse our ERM choice is than the best function inside H:\nL(f_ERM) - L(f*)", 34, GREEN, maxw=640)
        if step >= 2:
            arrow(d, ps, pr, ORANGE, 6, 20, "approximation error (bias)", 32, (20, -48), both=True)
            text_block(d, (1180, 520), "Approximation error (bias) = how far the best function we could reach is from perfect:\nL(f*)", 34, ORANGE, maxw=640)
    return p

def p_prophet_bars(step):
    """slide 16 worked example: true errors 0.1,0.2,0.3,0.4; selected 0.2"""
    risks = [0.1, 0.2, 0.3, 0.4]
    def p(d, im):
        x0, base_y, sc = 200, 800, 1300     # bar height = risk * 1300 (0.4 -> 520)
        for i, r in enumerate(risks):
            x = x0 + i * 220
            col = ORANGE if i == 1 else EDGE
            d.rectangle([x, base_y - r * sc, x + 140, base_y], fill=CARD, outline=col, width=4)
            center_text(d, x + 70, base_y + 36, f"h{i + 1}: {r}", 32, INK, True)
        d.line([(160, base_y), (1100, base_y)], fill=DIM, width=2)
        d.text((200, 190), "true risk of each prophet", font=font(30), fill=GREY)
        if step >= 1:
            d.text((200 + 220 - 30, base_y - 0.2 * sc - 46), "selected", font=font(30, True), fill=ORANGE)
        if step >= 2:
            d.rectangle([200 + 4 * 220 - 40, base_y - 0.1 * sc, 200 + 4 * 220 + 90, base_y], fill=PALE_OR, outline=ORANGE, width=3)
            center_text(d, 200 + 4 * 220 + 25, base_y - 0.05 * sc, "bias 0.1", 28, INK, True)
        if step >= 3:
            d.rectangle([200 + 4 * 220 - 40, base_y - 0.2 * sc, 200 + 4 * 220 + 90, base_y - 0.1 * sc], fill=PALE_TE, outline=GREEN, width=3)
            center_text(d, 200 + 4 * 220 + 25, base_y - 0.15 * sc, "est. 0.1", 28, INK, True)
        if step >= 3:
            formula(im, (1380, 380), r"0.2=0.1+0.1", 70)
            text_block(d, (1230, 470), "selected risk = bias + estimation error", 34, CYAN, maxw=570)
        if step >= 1:
            text_block(d, (1230, 220), "Pool: true errors 0.1, 0.2, 0.3, 0.4. ERM happened to select the prophet with true error 0.2.", 32, INK, maxw=570)
        if step >= 2:
            text_block(d, (1230, 600), "Bias: the best prophet in the pool is 0.1.\nEstimation error: the selected one (0.2) minus the best (0.1) = 0.1.", 32, INK, maxw=570)
    return p

def p_tradeoff(step):
    """class size on x; bias falls, estimation error rises, total is U-shaped"""
    def p(d, im):
        x0, y0, x1, y1 = 200, 220, 1100, 800
        d.line([(x0, y1), (x1, y1)], fill=DIM, width=3); d.line([(x0, y0), (x0, y1)], fill=DIM, width=3)
        d.text((x0 + 240, y1 + 14), "size / flexibility of the class H  ->", font=font(30), fill=GREY)
        d.text((x0 + 10, y0 - 36), "error", font=font(30), fill=GREY)
        xs = np.linspace(0, 1, 60)
        def mp(t, v): return (x0 + 30 + t * (x1 - x0 - 60), y1 - 20 - v * (y1 - y0 - 60))
        bias = [0.9 * math.exp(-3.2 * t) + 0.04 for t in xs]
        est = [0.04 + 0.7 * t ** 1.6 for t in xs]
        tot = [b + e - 0.04 for b, e in zip(bias, est)]
        if step >= 1:
            d.line([mp(t, v) for t, v in zip(xs, bias)], fill=ORANGE, width=6)
            d.text((mp(0.0, 0.9)[0] + 40, mp(0.0, 0.9)[1] - 20), "bias", font=font(34, True), fill=ORANGE)
        if step >= 2:
            d.line([mp(t, v) for t, v in zip(xs, est)], fill=GREEN, width=6)
            d.text((mp(0.9, 0.7)[0] - 220, mp(0.9, 0.7)[1] - 60), "estimation error", font=font(34, True), fill=GREEN)
        if step >= 3:
            d.line([mp(t, v) for t, v in zip(xs, tot)], fill=CYAN, width=6)
            i = int(np.argmin(tot))
            c = mp(xs[i], tot[i])
            d.ellipse([c[0] - 12, c[1] - 12, c[0] + 12, c[1] + 12], fill=INK)
            d.text((c[0] - 70, c[1] - 75), "sweet spot", font=font(32, True), fill=CYAN)
        box(d, (1180, 220, 1820, 460), "Small class: HIGH bias, LOW estimation error (underfitting).", fill=PALE_OR, outline=ORANGE, size=34) if step >= 1 else None
        box(d, (1180, 490, 1820, 730), "Large class: LOW bias, HIGH estimation error (overfitting).", fill=PALE_TE, outline=GREEN, size=34) if step >= 2 else None
        box(d, (1180, 760, 1820, 900), "Total error = bias + estimation error.", fill=PALE_PU, outline=PURPLE, size=34) if step >= 3 else None
    return p

def p_dict(n):
    rows = [("a match: details x, result y", "one example (x, y)", CYAN),
            ("all games of all times", "data distribution D, examples (x, y) ~ D", CYAN),
            ("a prophet", "a hypothesis h; his guess is h(x)", ORANGE),
            ("the set of m prophets", "hypothesis class H", ORANGE),
            ("error rate on all games / on our n matches", "true risk / empirical risk", PINK),
            ("choose the prophet with fewest errors", "ERM", GREEN)]
    def p(d, im):
        d.text((200, 170), "Story word", font=font(34, True), fill=GREY)
        d.text((1030, 170), "Machine learning word", font=font(34, True), fill=GREY)
        for i, (a, b, col) in enumerate(rows[:n]):
            y = 230 + i * 120
            box(d, (100, y, 900, y + 100), a, fill=CARD, outline=EDGE, size=32)
            arrow(d, (915, y + 50), (1015, y + 50), col, 6, 18)
            box(d, (1030, y, 1820, y + 100), b, fill=PALE_PU if i < n - 1 else PALE_OR, outline=col, size=32, bold=(i == n - 1))
    return p

def p_where(step):
    def p(d, im):
        names = [("Intro", "week 0"), ("Foundations", "weeks 1-2"), ("Classical", "weeks 2-4"), ("Linear", "weeks 4-6"),
                 ("Deep", "weeks 6-10"), ("Probabilistic", "weeks 10-12"), ("PCA", "week 12")]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, (n, wk) in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 1
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
            center_text(d, x, y + 68, wk, 26, GREY)
        center_text(d, 200 + (1720 - 200) / 6, 220, "we are here", 30, ORANGE, True)
        cards = [("Last video", "Football prophets: true risk, empirical risk, and why a lucky prophet fools us.", TEAL),
                 ("This video", "Formal names: bias, estimation error, overfitting, PAC. How many examples are enough, and the proof.", ORANGE),
                 ("Next video", "A math toolkit: gradients and the chain rule.", CYAN)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 470, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 495), t, font=font(40, True), fill=c)
            text_block(d, (x + 30, 580), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 680), (x + 595, 680), c, 5, 14)
    return p

def p_pac_line(step):
    """risk axis: best risk L*, the epsilon band, the ERM choice inside/outside"""
    def p(d, im):
        x0, x1, y = 200, 1720, 420
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        d.text((x0, y + 150), "true risk  (0 = never wrong)  ->", font=font(30), fill=GREY)
        xb, xe = 480, 1080
        d.ellipse([xb - 14, y - 14, xb + 14, y + 14], fill=ORANGE)
        center_text(d, xb, y - 90, "best in the class", 30, ORANGE, True)
        center_text(d, xb, y - 55, "L(h*)", 30, ORANGE)
        if step >= 1:
            d.rectangle([xb, y - 26, xe, y + 26], fill=PALE_TE, outline=GREEN, width=3)
            center_text(d, (xb + xe) / 2, y + 90, "'approximately correct': within epsilon", 30, GREEN, True)
            d.line([(xe, y - 70), (xe, y + 70)], fill=GREEN, width=4)
        if step >= 2:
            d.ellipse([760 - 14, y - 70 - 14, 760 + 14, y - 70 + 14], fill=CYAN)
            center_text(d, 760, y - 120, "ERM choice: success", 30, CYAN, True)
            d.ellipse([1450 - 14, y - 70 - 14, 1450 + 14, y - 70 + 14], fill=RED)
            center_text(d, 1450, y - 120, "ERM choice: failure", 30, RED, True)
        if step >= 3:
            box(d, (200, 640, 1720, 780), "'Probably': across many experiments, failures (the red case) happen in at most a fraction delta of them.", fill=PALE_PU, outline=PURPLE, size=36)
            box(d, (200, 810, 1720, 930), "PAC = probably (at most delta failures) approximately (within epsilon) correct.", fill=PALE_OR, outline=ORANGE, size=38, bold=True)
    return p

def p_case(title, lines, bars=None, final=None):
    """worked PAC example card: lines of text, an optional probability bar, a final verdict"""
    def f(upto):
        def p(d, im):
            y = 220
            for i, (t, col) in enumerate(lines[:upto]):
                y = text_block(d, (110, y), t, 42, col, maxw=1700) + 22
            if bars and upto >= len(lines):
                hbar(d, 110, 760, 1700, bars, 70, 30)
            if final and upto >= len(lines):
                caption_box(d, final, 860, 990, 36)
        return p
    return f

S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture one, video two: ERM, bias versus estimation error, PAC learning, how many examples are enough, and a full proof. This lecture is the vocabulary of the whole course: bias, estimation error, overfitting and validation come back in almost every later video and many exam questions. We go slowly, with small numbers, and school algebra is enough.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "Last video: with few matches, a lucky prophet can fool us.",
        "So what exactly can go wrong, and how do we name each piece of the error?",
        "How can we promise, in advance, that learning from examples will work, and how many examples are enough?",
        "  Answer in this video: bias, estimation error, overfitting, PAC, and the sample-size bound with its proof."]),
      "Today's questions. Last video, with few matches, a lucky prophet fooled us. Now we want to be precise. If our chosen prophet errs, where do the mistakes come from? Can we split the error into named parts? Can we promise, before seeing data, that learning works with high probability? And how many examples are enough? The key words: bias, estimation error, overfitting, and PAC."),
    S(custom("Where we are", p_where(3)),
      "Where are we? Stage two, foundations, weeks one and two. Last video we met the prophets. This video gives them formal names, derives how many examples are enough, and ends with training, validation and test sets. The next video is a math toolkit. The week two slides repeat the end of week one, which we cover here once, with the first recitation and exercise.")
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/2): the prophet story", [
        "A prophet predicts the result of a match. We want the one with the fewest mistakes.",
        "True risk: his error rate over ALL matches in the world. We never know it.",
        "Empirical risk: his error rate on the n matches we actually checked. It is only an estimate.",
        "With few matches, a bad prophet can look good by luck: that is overfitting."]),
      "A quick refresh. We want the prophet with the fewest mistakes. His true risk is his error rate over all matches in the world, which we never know. His empirical risk is his error rate on the n matches we checked: an estimate. A prophet with true risk zero point three may err twice in ten matches, empirical risk zero point two, or four times, zero point four. With few matches a bad prophet can look good by luck, and choosing him is overfitting.", chapter="What you need first"),
    S(bullets("What you need first (2/2): numbers to remember", [
        "True prophet vs a prophet with 30% error, one game: we are sure only 30% of the time.",
        "Two false prophets with 10% and 15% error, one game: 13.5% clear win for the better one, 8.5% clear loss, 78% tie.",
        "More matches help: 100 matches make a 30%-error prophet almost never look perfect.",
        "20% vs 21% error: even with 100 matches the better one wins only about 53% of the time."]),
      "Numbers to reuse. A true prophet against a thirty percent prophet, one game: a clear win thirty percent of the time. Two false prophets at ten and fifteen percent, one game: a clear win for the better one thirteen point five percent, a clear loss eight point five, a tie seventy-eight. At twenty versus twenty-one percent, even a hundred matches pick the better one only about fifty-three percent of the time."),
]

# ---------------- Chapter 3: From prophets to formal terms ----------------
SCENES += [
    S(custom("From prophets to formal terms", p_dict(2)),
      "Now the story in machine-learning language. A match, with details x and result y, is one example, x comma y. All the games of all times form the data distribution D, and each example is drawn from it: x comma y drawn from D. Think of D as a giant bag of all possible matches, from which we pull a few at random.",
      chapter="From prophets to formal terms"),
    S(custom("From prophets to formal terms", p_dict(4)),
      "A prophet is a hypothesis, h. Given match details x, his guess is h of x. The set of all prophets we consider is the hypothesis class, a script capital H. A hypothesis is any function from input to prediction: a rule on a temperature, a line, a huge neural network. H is the pool we may choose from."),
    S(custom("From prophets to formal terms", p_dict(6)),
      "The error rate on all games is the true risk; on our n matches, the empirical risk. Choosing the prophet with the fewest errors is ERM, empirical risk minimization. The lecture adds that features x can be anything: for a heart attack problem, pulse, weight and blood pressure, with a label y like zero point two. The label is also called the ground truth. In a game, x is the date, time and teams, and y is win or lose."),
]
SCENES += derivation_steps("The four formulas of the lecture", [
    (r"L_{\mathrm{true}}(h)=\mathbb{E}_{(x,y)\sim D}\,\mathbf{1}\,[\,h(x)\neq y\,]", "true risk: the average mistake over the whole distribution = the probability of a mistake",
     "The four formulas of the lecture. First, the true risk of h. The bold one is the indicator: one when the prophet is wrong, zero when right. The big E is the average, the expectation, over examples drawn from D. The average of a zero-one quantity is the probability of one, so the true risk is exactly the probability that h errs on a fresh example."),
    (r"L_{\mathrm{emp}}(h)=\frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\,[\,h(x_i)\neq y_i\,]", "empirical risk: the fraction of mistakes on our n examples",
     "Second, the empirical risk. The big sigma adds up the indicator of a mistake on example i, for i from one to n. We divide by n, so it is the fraction of mistakes on our sample. Two mistakes among ten give zero point two."),
    (r"h^{*}=\arg\min_{h\in\mathcal{H}}\,L_{\mathrm{true}}(h)", "h star: the best hypothesis in the class (needs D, so we can never compute it)",
     "Third, h star. Arg min means: the argument, here the hypothesis, with the smallest value. So h star is the hypothesis in the class with the smallest true risk, the best prophet in the pool. We can never find it directly, because the true risk needs D."),
    (r"h_{\mathrm{ERM}}=\arg\min_{h\in\mathcal{H}}\,L_{\mathrm{emp}}(h)", "h ERM: the hypothesis with the smallest empirical risk (computable!)",
     "Fourth, h ERM: the hypothesis with the smallest empirical risk. This one we can compute, from our sample alone. The whole lecture is about the gap between the two: h star, the best, and h ERM, the one we get. ERM is the core learning algorithm: evaluate every model on n examples, keep the lowest empirical risk."),
], legend=[(r"h", "hypothesis (a prophet)"), (r"\mathcal{H}", "hypothesis class (the pool)"), (r"D", "distribution of all examples"), (r"\mathbf{1}[\cdot]", "1 if true, 0 if false"), (r"n", "number of training examples")], size=60)
SCENES += [
    S(custom("Recitation: ERM on a toy example", p_funcs(0)),
      "The first recitation runs ERM on a tiny example: five training points rising from lower left to upper right. The input is x, the target is y. There is a real distribution D, mostly unknown, and we believe a function f can model the data. How do we find it?"),
    S(custom("Recitation: ERM on a toy example", p_funcs(1)),
      "We choose from a class of four functions, f one to f four. F one is a steep line, slope two. F two is the line y equals x. F three is steep near zero, then flattens. F four is a wiggly polynomial that goes through all five points, then swings wildly outside them."),
    S(custom("Recitation: ERM on a toy example", p_funcs(2)),
      "We use the zero-one loss: a point costs one if the function is wrong, zero if right. F one is right on points two, three and four: two mistakes, empirical risk two fifths. F two is right on points one, three and five: two fifths. F three fits only point three: four fifths. F four fits all five: zero. ERM picks f four. Notice: the most flexible function wins on the training data."),
    S(custom("Recitation: ERM on a toy example", p_funcs(3)),
      "Now new data: points six, seven and eight, on the line y equals x. F two passes through them, but f four, our ERM choice, is far away. The best function on the training data is not the best on new data. That is why we define the true risk: the error rate over the full distribution D, which we usually cannot compute."),
]

# ---------------- Chapter 4: Bias and estimation error ----------------
SCENES += [
    S(custom("Two kinds of error", p_ellipse(0)),
      "Imagine hiring a doctor from one hospital. That hospital is your hypothesis class H. Even its best doctor is not perfect, and the perfect doctor may not work there. In the picture, the pink point, f real, is the truth, outside the class. The orange point, f star, is the best function inside the class. The green point, f ERM, is what ERM selected from the data.",
      chapter="Bias and estimation error"),
    S(custom("Two kinds of error", p_ellipse(1)),
      "The first kind of error: if ERM did not select the best, it is worse than f star. That gap is the estimation error: the true risk of f ERM minus the true risk of f star. It exists because we judged the candidates from a small, random sample."),
    S(custom("Two kinds of error", p_ellipse(2)),
      "The second kind: even f star may be far from the truth. Its own true risk is the approximation error, or the bias. It measures how good our choice of class was. If the real function is inside H and the labels have no noise, the bias is zero. A small H tends to have larger bias: fewer candidates, and the best may be far from the truth.",
      exam="Define bias and estimation error"),
]
SCENES += derivation_steps("Splitting the error of the ERM choice", [
    (r"\mathrm{bias}=L_{\mathrm{true}}(h^{*})=\min_{h\in\mathcal{H}}L_{\mathrm{true}}(h)", "bias = approximation error: the true risk of the best hypothesis in the class",
     "Both quantities. The bias, or approximation error, is the true risk of h star, the smallest in the class. It depends only on the class, not on the data."),
    (r"\mathrm{estimation\ error}=L_{\mathrm{true}}(h_{\mathrm{ERM}})-L_{\mathrm{true}}(h^{*})", "estimation error: how much worse our selected hypothesis is than the best one in H",
     "The estimation error is the true risk of the ERM choice minus that of h star. Zero if ERM found the best, positive otherwise. It depends on the data we happened to see."),
    ([(r"L_{\mathrm{true}}(h_{\mathrm{ERM}})=", INK), (r"L_{\mathrm{true}}(h^{*})", ORANGE), (r"+\ ", INK), (r"\left[L_{\mathrm{true}}(h_{\mathrm{ERM}})-L_{\mathrm{true}}(h^{*})\right]", GREEN)], "the true risk of what we select = bias (orange) + estimation error (green)",
     "Add a term and subtract it: the true risk of the selected hypothesis equals the true risk of h star, the bias, plus the difference, the estimation error. So the final error splits into a part caused by the class we chose, and a part caused by the randomness of the data."),
], legend=[(r"h^{*}", "best hypothesis in H"), (r"h_{\mathrm{ERM}}", "hypothesis ERM selected"), (r"L_{\mathrm{true}}", "true risk"), (r"\mathcal{H}", "the pool")], size=60,
   exam="Bias + estimation error: asked as numbers")
SCENES += [
    S(custom("Example from the lecture", p_prophet_bars(0)),
      "The lecture's example. A pool of four prophets has true errors zero point one, zero point two, zero point three and zero point four. Suppose ERM selected the prophet with true error zero point two. What are the bias and the estimation error?"),
    S(custom("Example from the lecture", p_prophet_bars(2)),
      "The bias is the true error of the best prophet in the pool: zero point one. This does not depend on whom ERM selected."),
    S(custom("Example from the lecture", p_prophet_bars(3)),
      "The estimation error is the selected prophet's true error, zero point two, minus the best one, zero point one: zero point one. And the check: the selected prophet's total true error, zero point two, equals bias plus estimation error, zero point one plus zero point one."),
]
SCENES += [
    S(custom("Recitation exercise: the eight samples", p_table8(1)),
      "Now the recitation exercise, the best practice for these ideas. Samples one to eight are the whole distribution, each equally likely, and only samples one to five are the training set. Here are the four functions, with a green tick where each is right and a red cross where wrong. Find the approximation error, f ERM and the estimation error. Then repeat for a smaller class, H prime, with f one, f two and f three."),
    S(custom("Recitation exercise: the eight samples", p_table8(2)),
      "Step one: the empirical risk, counted on samples one to five only. F one: two of five. F two: two of five. F three: four of five. F four: zero of five. So f ERM is f four."),
    S(custom("Recitation exercise: the eight samples", p_table8(3)),
      "Step two: the true risk, counted on all eight samples. F one is wrong on five: five eighths, zero point six two five. F two is wrong on samples two and four: two eighths, zero point two five. F three is wrong on seven: seven eighths. F four is wrong on samples six, seven and eight: three eighths, zero point three seven five."),
    S(custom("Recitation exercise: the eight samples", p_table8(4)),
      "Step three: the best function in the class by true risk is f two, so the bias is two eighths, zero point two five. F ERM is f four, with true risk three eighths. The estimation error is three eighths minus two eighths: one eighth, zero point one two five. The total, zero point three seven five, is bias plus estimation error."),
    S(bullets("The smaller class H' = {f1, f2, f3}", [
        "The bias is still 0.25: f2 is still in the class.",
        "Empirical risks: f1 = 2/5, f2 = 2/5, f3 = 4/5: a TIE between f1 and f2.",
        "If ERM breaks the tie with f2: estimation error 0. If it picks f1: 5/8 - 2/8 = 3/8 = 0.375. A fair coin gives 0.1875 on average.",
        "Lesson: removing the over-flexible f4 keeps the bias and lowers the expected estimation error."]),
      "The smaller class, without f four. The best is still f two, so the bias is still zero point two five. But f one and f two tie at empirical risk two fifths, and the slide does not break the tie. If ERM picks f two, the estimation error is zero. If f one, it is five eighths minus two eighths, zero point three seven five. With a fair coin, the average is zero point one eight seven five. We removed the over-flexible f four: same bias, lower expected estimation error."),
]
SCENES += pause_question(
    "A pool has true risks 0.15, 0.25, 0.40. ERM selects the prophet with true risk 0.40. What are the bias and the estimation error?",
    ["bias 0.40, estimation error 0", "bias 0.15, estimation error 0.25", "bias 0.15, estimation error 0.40", "bias 0.25, estimation error 0.15"], 1,
    "Bias = best in the pool = 0.15. Estimation error = selected minus best = 0.40 - 0.15 = 0.25. Check: 0.15 + 0.25 = 0.40.",
    "Pause and think. A pool of prophets has true risks zero point one five, zero point two five and zero point four. ERM selects the prophet with true risk zero point four. What are the bias and the estimation error?",
    "The answer is B. The bias depends only on the pool: the best true risk, zero point one five. The estimation error is zero point four minus zero point one five, which is zero point two five. Check: zero point one five plus zero point two five is zero point four. A is wrong because the bias is the best prophet, not the selected one.")

# ---------------- Chapter 5: Overfitting and the bias-variance trade-off ----------------
SCENES += derivation_steps("Overfitting: the generalization gap", [
    (r"\mathrm{gap}(h)=L_{\mathrm{true}}(h)-L_{\mathrm{emp}}(h)", "generalization gap: how much worse the hypothesis is on the world than on our sample",
     "Overfitting, made precise. The generalization gap of a hypothesis is its true risk minus its empirical risk: how much worse it is on the world than on our sample. Overfitting means ERM selected a hypothesis with a large gap: great on our data, poor in reality. Like f four in the recitation: empirical risk zero, true risk zero point three seven five."),
    (r"\mathrm{f_4}:\ \ \mathrm{gap}=\frac{3}{8}-0=0.375,\qquad \mathrm{f_2}:\ \ \mathrm{gap}=\frac{2}{8}-\frac{2}{5}=-0.15", "a negative gap is possible: f2 happens to look worse on the sample than in the world",
     "With numbers: f four has gap three eighths minus zero, zero point three seven five. F two has true risk two eighths and empirical risk two fifths, so its gap is minus zero point one five: it looked worse on the sample than it is. Only large positive gaps are dangerous."),
], legend=[(r"L_{\mathrm{true}}", "risk on the whole world"), (r"L_{\mathrm{emp}}", "risk on our n examples"), (r"h", "the hypothesis we selected")], size=60,
   exam="Overfitting = large generalization gap")
SCENES += [
    S(bullets("What makes overfitting worse or better?", [
        "More prophets (a bigger class H): MORE overfitting. With more candidates it is more likely that one looks good just by luck.",
        "More examples n: LESS overfitting. It is harder to do well by luck on many matches.",
        "Fewer prophets: less overfitting, but a higher chance that the truth is not in the pool."]),
      "Two rules of thumb from the lecture. More prophets means more overfitting: more candidates, more chance one did well by luck, like the luckiest of a thousand coin flippers. More examples means less overfitting: it is much harder to be lucky on many matches. Fewer prophets also means less overfitting, but then the best prophet in the pool may be far from the truth."),
    S(slide_image(L1, 26, "Slide 26: small set = high bias, low estimation error. Large set = low bias, high estimation error.", "Lecture slide: number of prophets"),
      "The lecture's picture. On the left, a very small class, a single straight line, cannot follow the points: high bias, low estimation error. It is wrong in the same way on every sample: underfitting. On the right, a very flexible curve goes through every point: low bias, but its shape depends on which points were in the sample, so high estimation error. That is overfitting."),
    S(custom("The trade-off", p_tradeoff(1)),
      "Let's draw the trade-off. On the horizontal axis, the size or flexibility of the class H. As the class grows, the bias, the orange curve, goes down: there are more candidates, so the best of them gets closer to the truth."),
    S(custom("The trade-off", p_tradeoff(2)),
      "But the estimation error, the green curve, goes up. With more candidates and the same number of examples, it is more likely that ERM picks a lucky one. A small class has high bias and low estimation error. A large class has low bias and high estimation error."),
    S(custom("The trade-off", p_tradeoff(3)),
      "The error of the selected model is the sum, the blue curve: high at both ends, lowest in the middle, the sweet spot. Finding it is a central job in machine learning. Small class: high bias, low estimation error. Large class: low bias, high estimation error.",
      exam="Bias vs variance: which model is which"),
    S(slide_image(R1, 25, "Recitation 1, slide 25: variance = how much f_ERM changes when the training set changes.", "Recitation: the bias-variance tradeoff"),
      "The recitation calls this the bias-variance tradeoff. Bias is the approximation error. Variance asks: if we change the training set, how much does f ERM change? Three pictures of house prices against size. A straight line misses the points: high bias, underfitting. A gentle curve is close to all points: low bias, low variance, a good fit. A wiggly degree four curve through every point would change a lot with new data: high variance, overfitting. The lecture says the same: small set, high bias, low variance; large set, low bias, high variance. Here, estimation error and variance are used almost interchangeably."),
    S(bullets("Inductive bias", [
        "We want a SMALL class (low estimation error) that still has LOW bias.",
        "Inductive bias = choosing a good hypothesis class in advance: small, but containing something close to the truth.",
        "Different tasks need different classes: linear functions for roughly linear relations, convolutional networks for images.",
        "Doctor analogy: instead of asking all doctors in the world, ask only back-pain specialists. For the Lakers, ask only Lakers experts."]),
      "How do we get small estimation error and small bias together? By choosing the class cleverly, using knowledge about the problem: inductive bias. We select in advance a class that is small but contains something good. Linear functions for a roughly linear relation, convolutional networks for images. Like the doctor: for a back problem, ask only back-pain specialists. The lecturer said choosing the right class is a big part of what practitioners do, and what makes the field interesting."),
    S(bullets("Exercise 1, scenarios 3 to 6: what the experiments show", [
        "Scenario 3: 500 prophets, only 10 training games. ERM often picks a lucky one: a big generalization gap.",
        "Scenario 4: the same 500 prophets, 1000 games. The gap shrinks: more examples, less overfitting.",
        "Scenario 5: a table over class size k in {2, 5, 10, 50} and games m in {1, 10, 50, 1000}. More games lower the estimation error; a bigger class lowers the bias but raises the estimation error.",
        "Scenario 6: a 5-prophet class vs a 500-prophet class, compared by test error, bias and the histogram of estimation errors over 100 experiments."]),
      "Exercise one lets you see this in simulation. In scenarios three and four, you have five hundred prophets. With ten training games, ERM often picks a lucky prophet, so the generalization gap is big; with a thousand games, it shrinks. In scenario five, you tabulate class sizes against numbers of games: more games lower the estimation error, and a bigger class lowers the bias but raises the estimation error. Scenario six compares a small and a large class in histograms: the large class has the better best prophet, but a more spread out estimation error."),
]
SCENES += pause_question(
    "You enlarge the hypothesis class a lot, keeping the same training set. What most likely happens?",
    ["Bias goes up, estimation error goes down", "Bias goes down, estimation error goes up", "Both go down", "Neither changes"], 1,
    "More candidates: the best one gets better (bias down), but ERM is more likely to pick a lucky one (estimation error, variance up).",
    "Pause and think. You enlarge the hypothesis class a lot, and keep the same training set. What most likely happens to the bias and to the estimation error?",
    "The answer is B. A bigger class contains better candidates, so the bias goes down. But with the same number of examples, ERM is more likely to select a lucky hypothesis, so the estimation error goes up. That is the bias-variance trade-off. To lower the estimation error again, you need more examples.")

# ---------------- Chapter 6: Probably approximately correct ----------------
SCENES += [
    S(custom("Approximately correct", p_pac_line(0)),
      "Two racehorses neck and neck: does it matter which you bet on, if their speeds differ by a hair? No. In learning too, finding exactly the best prophet is not so important. Here is a line of true risk, zero on the left. The orange point is the best hypothesis in the class, with true risk L of h star.",
      chapter="Probably approximately correct"),
    S(custom("Approximately correct", p_pac_line(1)),
      "We accept any hypothesis whose true risk is within epsilon of the best. Epsilon is a small number, like zero point one, a fraction and not a percentage. That is the 'approximately correct' part: the estimation error is at most epsilon."),
    S(custom("Approximately correct", p_pac_line(2)),
      "ERM fails when it selects a hypothesis outside that band, more than epsilon above the best, like the red point. But ERM is random, because the sample is random: sometimes it lands inside the band, sometimes outside. We cannot demand that it never fails, so we demand that failures are rare."),
    S(custom("Approximately correct", p_pac_line(3)),
      "That is the 'probably' part. We repeat the experiment, drawing a new sample each time, and require failures in at most a fraction delta of the experiments, delta another small number like zero point zero five. So: a learning algorithm is PAC, probably approximately correct, if with probability at least one minus delta, the selected hypothesis has true risk at most epsilon above the best in the class.",
      exam="State the PAC definition"),
    S(bullets("PAC, in words and symbols", [
        "Success (approximately correct): the estimation error is at most epsilon.",
        "The algorithm is PAC if it fails in at most delta of the experiments.",
        "Convention in the worked examples: if two prophets tie, ERM flips a fair coin.",
        "Use fractions (0.1, 0.05), not percentages. The slides say 'less than delta' in one place and 'no higher than delta' in another: both mean at most delta."]),
      "To summarize: an experiment succeeds if the estimation error is at most epsilon. The algorithm is PAC if it fails in at most delta of the experiments. In the examples we use one convention: when two prophets have the same number of errors, ERM breaks the tie with a fair coin. Epsilon and delta are fractions, like zero point one, not percentages."),
]
SCENES += [
    S(custom("PAC example 1: true prophet vs 30% error", p_case("", [
        ("h1 never errs. h2 errs on 30% of matches. One training game, epsilon = 0.1.", INK),
        ("The gap between them is 0.3, bigger than 0.1, so choosing h2 is a FAILURE.", CYAN),
        ("h2 is chosen only if it is right on the game (0.7: a tie) and the coin picks it (0.5).", GREEN),
        ("P(fail) = 0.7 x 0.5 = 0.35", ORANGE)],
        bars=[(0.30, PALE_TE, GREEN, "h1 clear: 30%"), (0.35, PALE_TE, GREEN, "tie, coin to h1: 35%"), (0.35, PALE_RE, RED, "tie, coin to h2: FAIL 35%")],
        final="35% < 50%, so PAC for delta = 0.5. But 35% > 30%, so NOT PAC for delta = 0.3.")(4)),
      "PAC on the examples from video one. Example one: a true prophet h one against h two, who errs thirty percent. One training game, epsilon zero point one. The gap, zero point three, is bigger than epsilon, so choosing h two is a failure. That happens only if h two is right on the game, probability zero point seven, a tie, and the coin picks h two, probability zero point five. Failure: zero point seven times zero point five, thirty-five percent. That is PAC for delta fifty percent, but not for thirty. Any delta of at least thirty-five percent works.",
      exam="PAC failure probability, with a coin on ties"),
    S(custom("PAC example 2: the same, 100 games", p_case("", [
        ("Same prophets, epsilon = 0.1, but now 100 training games.", INK),
        ("h2 can only tie with h1 if it makes NO error in 100 games: 0.7^100, about 3.2 x 10^-16.", CYAN),
        ("Then the coin must pick it: P(fail) = 0.5 x 0.7^100, about 1.6 x 10^-16.", ORANGE)],
        final="More games: the failure rate is astronomically small. We can ask for a tiny delta.")(3)),
      "Example two: the same prophets, a hundred training games. Now h two ties with the true prophet only if it makes no error in a hundred games: zero point seven to the power of one hundred, about three times ten to the minus sixteen. Then the coin must also pick it. Failure probability about one point six times ten to the minus sixteen. With more games, we can demand an extremely small delta."),
    S(custom("PAC example 3: 10% vs 15%, one game", p_case("", [
        ("h1 errs 10%, h2 errs 15%. One game. Case epsilon = 0.02: the gap 0.05 is bigger, so choosing h2 is a FAILURE.", INK),
        ("h2 clearly wins (h1 wrong, h2 right): 0.1 x 0.85 = 0.085. Tie (both right 0.765 or both wrong 0.015): 0.78, coin gives 0.39 to h2.", CYAN),
        ("P(fail) = 0.085 + 0.39 = 0.475.   Case epsilon = 0.1: the gap 0.05 is smaller: NO failure at all.", ORANGE)],
        bars=[(0.135, PALE_TE, GREEN, "13.5%"), (0.39, PALE_TE, GREEN, "tie, h1: 39%"), (0.39, PALE_RE, RED, "tie, h2: 39%"), (0.085, PALE_RE, RED, "8.5%")],
        final="Failure 47.5% for epsilon = 0.02 (correct choice 52.5%). For epsilon = 0.1 both prophets are acceptable.")(3)),
      "Example three: ten percent against fifteen percent, one game. With epsilon zero point zero two, the gap of zero point zero five is bigger, so choosing h two fails. The clear loss, h one wrong and h two right, is zero point one times zero point eight five: eight point five percent. A tie, seventy-eight percent, gives half to h two: thirty-nine percent. Failure: forty-seven point five percent. With epsilon zero point one, the gap is below epsilon, both prophets are acceptable, and there is no failure."),
    S(custom("PAC example 4: 20% vs 21%", p_case("", [
        ("h1 errs 20%, h2 errs 21%. epsilon = 0.005, so the gap 0.01 is bigger: choosing h2 is a failure.", INK),
        ("100 games: h2 chosen 39.6% + half of the 6.9% ties = about 43%.", CYAN),
        ("10,000 games: 3.92% + half of 0.15% = about 4%.", GREEN),
        ("If epsilon were 0.02, the gap 0.01 is smaller: no failure, whatever n is.", ORANGE)],
        bars=[(0.57, PALE_TE, GREEN, "n = 100: success 57%"), (0.43, PALE_RE, RED, "fail 43%")],
        final="PAC is about being close ENOUGH. Close true risks need many examples, unless epsilon is generous.")(4)),
      "Example four: twenty against twenty-one percent, epsilon zero point zero zero five. The gap, zero point zero one, is bigger, so choosing h two fails. With a hundred games, h two is chosen about thirty-nine point six percent of the time, plus half of the six point nine percent ties: about forty-three percent failure. With ten thousand games, about four percent. With epsilon zero point zero two, no failure at all. PAC is about being close enough."),
]
SCENES += [
    None,
    None,
    None,
]




from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

L1 = "Lecturs/iml_2026_27_week01_student.pdf"
R1 = "Recitations/Recitation 1 2026-27 (1).pdf"
R2 = "Recitations/Recitation 2 - Convexity, KNN, KMeans.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"


PANEL = PANEL2


def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def n_bound(m, eps, delta):
    return 2 * math.log(2 * m / delta) / eps ** 2


def p_bound(step):
    def p(d, im):
        formula(im, (960, 280), [(r"n\ \geq\ \frac{2\,\log\!\left(2m/\delta\right)}{\epsilon^{2}}", INK)], 120, "mm", maxw=1500)
        cards = [("m: number of prophets", "Only inside the log: 100 times more prophets costs less than twice the data.", ORANGE),
                 ("epsilon: how close", "Squared in the denominator: half the epsilon needs 4 times the data.", CYAN),
                 ("delta: how often we may fail", "Inside the log: asking for much more confidence is cheap.", PINK)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 480, x + 560, 880), "", fill=CARD, outline=c, width=4)
            text_block(d, (x + 25, 505), t, 36, c, bold=True, maxw=510)
            text_block(d, (x + 25, 640), s, 36, INK, maxw=510)
        if step >= 4:
            caption_box(d, "More prophets, higher accuracy, less failure: all need MORE examples.", 915, 1000)
    return p

def p_numbers(step):
    rows = [(10, 0.1, 0.05, "baseline"), (1000, 0.1, 0.05, "100 times more prophets"),
            (10, 0.05, 0.05, "twice the accuracy"), (10, 0.1, 0.01, "5 times less failure")]
    def p(d, im):
        xs = [110, 380, 650, 960, 1300]
        heads = ["m", "epsilon", "delta", "n needed", "what changed"]
        for x, h in zip(xs, heads):
            d.text((x, 200), h, font=font(34, True), fill=GREY)
        for i, (m, e, dl, lab) in enumerate(rows[:step]):
            y = 270 + i * 130
            box(d, (90, y - 10, W - 90, y + 100), "", fill=CARD, outline=(ORANGE if i == step - 1 else EDGE), width=3)
            n = n_bound(m, e, dl)
            for x, v in zip(xs[:3], [str(m), str(e), str(dl)]):
                d.text((x, y + 22), v, font=font(40, True), fill=INK)
            d.text((xs[3], y + 22), f"{n:.1f} -> {math.ceil(n)}", font=font(40, True), fill=CYAN)
            d.text((xs[4], y + 28), lab, font=font(32), fill=ORANGE)
        fx = {1: r'\frac{2\log(2m/\delta)}{\epsilon^{2}}=\frac{2\log 400}{0.01}=\frac{2\cdot 5.9915}{0.01}=1198.3\ \Rightarrow\ 1199',
              2: r'\log 40000=10.5966:\ \ \frac{2\cdot 10.5966}{0.01}=2119.3\ \Rightarrow\ 2120',
              3: r'\log 400=5.9915:\ \ \frac{2\cdot 5.9915}{0.0025}=4793.2\ \Rightarrow\ 4794',
              4: r'\log 2000=7.6009:\ \ \frac{2\cdot 7.6009}{0.01}=1520.2\ \Rightarrow\ 1521'}
        if step >= 1:
            formula(im, (960, 850), fx[step], 60, 'mm', maxw=1700)
    return p

def p_curves(step):
    def p(d, im):
        # left: n vs epsilon;  right: n vs delta (log axis)
        for (x0, x1, title) in [(120, 900, "n against epsilon (m = 100, delta = 0.01)"), (1020, 1800, "n against delta (m = 100, epsilon = 0.05)")]:
            d.rounded_rectangle([x0, 230, x1, 780], radius=14, fill=PANEL, outline=EDGE, width=2)
            d.text((x0 + 20, 190), title, font=font(28, True), fill=GREY)
        # epsilon curve
        es = np.linspace(0.04, 0.4, 80)
        ns = [n_bound(100, e, 0.01) for e in es]
        top = max(ns)
        pts = [(140 + (e - 0.04) / 0.36 * 740, 760 - n / top * 510) for e, n in zip(es, ns)]
        if step >= 1:
            d.line(pts, fill=CYAN, width=6)
            d.text((300, 250), "falls like 1/epsilon^2", font=font(30, True), fill=CYAN)
            for e, lab in [(0.2, "0.2: 496"), (0.05, "0.05: 7923")]:
                n = n_bound(100, e, 0.01); c = (140 + (e - 0.04) / 0.36 * 740, 760 - n / top * 510)
                d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=INK)
                d.text((c[0] + 14, c[1] - (14 if e < 0.1 else 50)), lab, font=font(26), fill=INK)
            d.text((140, 740 - 0), "", font=font(20))
            text_block(d, (420, 330), "(epsilon 0.01 would need 198,070, off the chart)", 26, ORANGE, maxw=420)
        if step >= 2:
            ls = np.linspace(-4, -1, 80)      # log10 delta
            ns2 = [n_bound(100, 0.05, 10 ** l) for l in ls]
            lo, hi = min(ns2), max(ns2)
            pts2 = [(1040 + (l + 4) / 3 * 740, 760 - (n - 5000) / (hi - 5000) * 480) for l, n in zip(ls, ns2)]
            d.line(pts2, fill=GREEN, width=6)
            d.text((1290, 300), "a straight line on a log axis", font=font(30, True), fill=GREEN)
            for l, lab in [(-1, "0.1: 6081"), (-4, "0.0001: 11607")]:
                n = n_bound(100, 0.05, 10 ** l); c = (1040 + (l + 4) / 3 * 740, 760 - (n - 5000) / (hi - 5000) * 480)
                d.ellipse([c[0] - 9, c[1] - 9, c[0] + 9, c[1] + 9], fill=INK)
                d.text((c[0] - (230 if l == -1 else -25), c[1] - 50 if l == -1 else c[1] - 45), lab, font=font(26), fill=INK)
            d.text((1060, 790), "delta from 0.0001 (left) to 0.1 (right), log scale", font=font(24), fill=GREY)
        if step >= 3:
            caption_box(d, "Accuracy is expensive (1/epsilon squared). Confidence is cheap (log of 1/delta).", 915, 1000)
    return p

def band(d, y, lo, hi, col, X):
    d.rectangle([X(lo), y - 24, X(hi), y + 24], fill=PALE_TE if col == GREEN else PALE_RE, outline=col, width=3)

def p_failure(step):
    """eps = 0.2. h* true 0.2, h_bad true 0.45. bands of half-width eps/2 = 0.1 around the true risks"""
    def p(d, im):
        x0, x1 = 200, 1700
        X = lambda v: x0 + (v - 0.05) / 0.6 * (x1 - x0)
        d.line([(x0, 700), (x1, 700)], fill=DIM, width=4)
        for v in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]:
            d.line([(X(v), 690), (X(v), 710)], fill=DIM, width=3)
            center_text(d, X(v), 740, f"{v}", 26, GREY)
        d.text((x0, 770), "risk (error rate)", font=font(28), fill=GREY)
        yb, ys = 360, 520       # rows: h_bad, h*
        d.text((120, 170), "epsilon = 0.2. Best prophet h*: true risk 0.20. A bad prophet: true risk 0.45 (more than 0.20 + 0.2).", font=font(32), fill=INK)
        for y, lab, tv, col in [(ys, "h*", 0.20, ORANGE), (yb, "h_bad", 0.45, PINK)]:
            d.ellipse([X(tv) - 16, y - 16, X(tv) + 16, y + 16], fill=col)
            d.text((X(tv) - 30, y - 70), f"{lab}: true {tv}", font=font(30, True), fill=col)
        if step >= 1:
            band(d, ys, 0.1, 0.3, GREEN, X); band(d, yb, 0.35, 0.55, GREEN, X)
            d.text((X(0.1), ys + 100), "luck window: true risk plus or minus epsilon/2 = 0.1", font=font(24), fill=GREEN)
            d.text((X(0.35), yb + 100), "plus or minus 0.1", font=font(24), fill=GREEN)
            for y, tv in [(ys, 0.20), (yb, 0.45)]:   # redraw the true dots on top of the bands
                d.ellipse([X(tv) - 16, y - 16, X(tv) + 16, y + 16], fill=(ORANGE if y == ys else PINK))
        if step >= 2:
            for y, ev, lab, col in [(ys, 0.26, "emp(h*)", ORANGE), (yb, 0.40, "emp(h_bad)", PINK)]:
                d.polygon([(X(ev), y + 18), (X(ev) - 14, y + 46), (X(ev) + 14, y + 46)], fill=INK)
                d.text((X(ev) + 22, y + 30), lab + f" = {ev}", font=font(26, True), fill=INK)
            center_text(d, 960, 860, "Both empirical risks inside their windows: emp(h_bad) = 0.40 is still bigger than emp(h*) = 0.26.", 30, GREEN)
            center_text(d, 960, 905, "So ERM prefers h*. For ERM to pick h_bad, one of the two must have escaped its window.", 30, GREEN, True)
    return p

def p_hoeff(step):
    def p(d, im):
        x0, y0, x1, y1 = 200, 220, 1100, 800
        d.line([(x0, y1), (x1, y1)], fill=DIM, width=3); d.line([(x0, y0), (x0, y1)], fill=DIM, width=3)
        d.text((x0 + 250, y1 + 14), "number of matches n  ->", font=font(30), fill=GREY)
        d.text((x0 + 10, y0 - 70), "bound on P(sample misleads by more than 0.05)", font=font(28), fill=GREY)
        ns = np.linspace(0, 2000, 100)
        vals = [min(1.0, 2 * math.exp(-2 * n * 0.05 ** 2)) for n in ns]
        mp = lambda n, v: (x0 + n / 2000 * (x1 - x0 - 40), y1 - v * (y1 - y0 - 40))
        d.line([mp(n, v) for n, v in zip(ns, vals)], fill=CYAN, width=6)
        for n, lab in [(100, "n = 100: bound 1.21, useless (above 1)"), (1000, "n = 1000: bound 0.0135")]:
            v = min(1, 2 * math.exp(-2 * n * 0.05 ** 2)); c = mp(n, v)
            if step >= 1:
                d.ellipse([c[0] - 10, c[1] - 10, c[0] + 10, c[1] + 10], fill=ORANGE)
                d.text((c[0] + 20, c[1] - 60 if n == 100 else c[1] - 90), lab, font=font(28, True), fill=ORANGE)
        if step >= 2:
            text_block(d, (1180, 260), "Exponential decay: every extra 220 matches or so cuts the bound to a third.\n\nThat is why a bit more data makes bad luck MUCH rarer.", 36, INK, maxw=640)
    return p

def p_union(step):
    def p(d, im):
        cs = [((620, 450), CYAN), ((860, 450), PINK), ((740, 620), ORANGE)]
        for (c, col) in cs:
            d.ellipse([c[0] - 190, c[1] - 190, c[0] + 190, c[1] + 190], outline=col, width=6)
        for (c, col), lab in zip(cs, ["bad luck for h1", "bad luck for h2", "bad luck for h3"]):
            pass
        center_text(d, 520, 400, "h1", 38, CYAN, True); center_text(d, 960, 400, "h2", 38, PINK, True); center_text(d, 740, 740, "h3", 38, ORANGE, True)
        center_text(d, 740, 450, "overlap", 28, GREY)
        if step >= 1:
            box(d, (1200, 230, 1830, 450), "Area of the union (some prophet is misled) is at most the SUM of the areas: overlaps get counted twice, so the sum can only be too big.", fill=PALE_PU, outline=PURPLE, size=32, color=INK)
        if step >= 2:
            box(d, (1200, 490, 1830, 730), "Numbers: if each bad event has probability 0.02, then for m = 3 prophets the chance that at least one is misled is at most 0.06.", fill=PALE_TE, outline=GREEN, size=32, color=INK)
    return p

S = Scene

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    None,
    None,
    None,
]

# ---------------- Chapter 2: How many examples? ----------------
SCENES += [
    S(custom("How many examples do we need?", p_bound(0)),
      "Like a cake recipe that says how much of each ingredient, the PAC bound is a recipe for data. For a pool of m prophets, n matches are enough, where n is at least two times the log of two m over delta, divided by epsilon squared. The log is the natural logarithm. The matches are drawn independently from the distribution, and ERM selects the prophet with the fewest errors. What does each ingredient do?",
      chapter="How many examples?"),
    S(custom("How many examples do we need?", p_bound(1)),
      "First, m, the number of prophets. It sits inside a logarithm, so a big pool costs little. A hundred times more prophets costs less than twice the data, as we will see. This is the formal version of: more prophets, more overfitting, more data."),
    S(custom("How many examples do we need?", p_bound(2)),
      "Second, epsilon, the accuracy we ask for. It appears squared in the denominator. Half the epsilon means four times the data. Asking for more accuracy is expensive."),
    S(custom("How many examples do we need?", p_bound(3)),
      "Third, delta, the failure rate we allow. It is also inside the logarithm. Asking for much more confidence is cheap: it costs a few more examples, not many more."),
    S(custom("How many examples do we need?", p_bound(4)),
      "All three go the same direction: more prophets, higher accuracy, and less failure all need more examples. And since the formula only says 'at least', it also says that a finite class is always PAC learnable: for any epsilon and delta, some n works.",
      exam="Compute n from m, epsilon, delta"),
    S(custom("Plugging in numbers", p_numbers(1)),
      "Plug in numbers. Ten prophets, epsilon zero point one, delta zero point zero five, both fractions, not percentages. Two m over delta is twenty over zero point zero five: four hundred. The natural log of four hundred is five point nine nine one five. Two times that, divided by epsilon squared, zero point zero one, is one thousand one hundred ninety-eight point three. We always round up: one thousand one hundred and ninety-nine matches."),
    S(custom("Plugging in numbers", p_numbers(2)),
      "A hundred times more prophets: m equals one thousand. Two m over delta is forty thousand, whose log is ten point five nine six six. We get two thousand one hundred and twenty: a hundred times more prophets, only about one point seven seven times more data. The logarithm at work."),
    S(custom("Plugging in numbers", p_numbers(3)),
      "Twice the accuracy: epsilon zero point zero five, ten prophets. The numerator is unchanged, five point nine nine one five times two, but the denominator is zero point zero zero two five, so n is four thousand seven hundred and ninety-four. Four times more, because of epsilon squared."),
    S(custom("Plugging in numbers", p_numbers(4)),
      "Less failure: delta zero point zero one, ten prophets, epsilon zero point one. Two m over delta is two thousand, the log is seven point six zero zero nine, and n is one thousand five hundred and twenty-one. Five times smaller delta, only about a quarter more data."),
    S(bullets("'Enough', not 'necessary'", [
        "The bound says how many examples are SUFFICIENT, not how many are necessary.",
        "It must work for every distribution D, so for a friendly D fewer examples may do. It is correct and general, but not the tightest.",
        "If one prophet never errs (the realizable case): n at least log(m / delta) / epsilon. Only 1/epsilon, not 1/epsilon squared.",
        "Example: m = 10, epsilon = 0.1, delta = 0.05 gives log(200) / 0.1 = 53 examples instead of 1199."]),
      "A remark from the lecture: the formula gives a sufficient number of examples, not a necessary one. It must work for every distribution, so for a friendly one, fewer may do. The lecture also states, without proof, a better bound for the realizable case, where one prophet never errs: n at least log of m over delta, divided by epsilon, to the first power. For our ten prophets, that is about fifty-three examples, instead of one thousand one hundred and ninety-nine."),
    S(bullets("Exercise 1, PAC analysis: the numbers", [
        "|H| = 100, epsilon = 0.05, delta = 0.01: n = 2 log(20000) / 0.0025 = 7922.8, so 7923.",
        "|H| = 200, same epsilon and delta: n = 2 log(40000) / 0.0025 = 8477.3, so 8478.",
        "Doubling the class added only 555 examples (about 2 log 2 / epsilon squared = 554.5): |H| is inside the log.",
        "Plots to make: n against epsilon, and n against delta on a log axis."]),
      "Exercise one has a PAC analysis part using this formula. With a hundred prophets, epsilon zero point zero five and delta zero point zero one, two m over delta is twenty thousand. Two times its log, divided by zero point zero zero two five, gives seven thousand nine hundred and twenty-two point eight: seven thousand nine hundred and twenty-three examples. With two hundred prophets, eight thousand four hundred and seventy-eight. Doubling the class added only five hundred and fifty-five examples: the class size is inside the logarithm."),
    S(custom("Exercise 1: shape of the bound", p_curves(1)),
      "The exercise asks for two plots. First, n against epsilon, for a hundred prophets and delta zero point zero one. It falls like one over epsilon squared: epsilon zero point two needs four hundred and ninety-six examples, zero point zero five about eight thousand, zero point zero one almost two hundred thousand. Relaxing epsilon beyond about zero point one saves little; tightening it is very expensive."),
    S(custom("Exercise 1: shape of the bound", p_curves(2)),
      "Second, n against delta on a logarithmic axis: a straight line, since n depends on the log of one over delta. Making delta a thousand times smaller, from zero point one to zero point zero zero zero one, raises n only from six thousand and eighty-one to eleven thousand six hundred and seven: less than double."),
    S(custom("Exercise 1: shape of the bound", p_curves(3)),
      "So accuracy is expensive, and confidence is cheap. Also, the thousands of examples the bound asks for are far more than the simulations in scenarios three and four needed. That is the 'enough, not necessary' remark again."),
]
SCENES += pause_question(
    "A class has m = 100 prophets. How many examples guarantee epsilon = 0.1 and delta = 0.05 with the PAC bound n >= 2 log(2m/delta) / epsilon^2?",
    ["166", "830", "1659", "3318"], 2,
    "2m/delta = 200/0.05 = 4000. log(4000) = 8.294. n >= 2 x 8.294 / 0.01 = 1658.8, so 1659.",
    "Pause and think. A class has one hundred prophets. Using the PAC bound, how many examples do we need for epsilon zero point one and delta zero point zero five? The options are one sixty-six, eight thirty, sixteen fifty-nine and thirty-three eighteen.",
    "The answer is C, sixteen fifty-nine. Two m over delta is two hundred over zero point zero five, which is four thousand. The natural log of four thousand is eight point two nine four. Two times that, sixteen point five eight eight, divided by epsilon squared, zero point zero one, is one thousand six hundred fifty-eight point eight. Round up: one thousand six hundred and fifty-nine. Forgetting the square on epsilon gives one sixty-six, far too small.")

# ---------------- Chapter 3: Why the bound holds ----------------
SCENES += [
    S(bullets("The proof in five parts (lecture appendix, slides 36-41)", [
        "Part 1: when does ERM fail? Only if some prophet's empirical risk is far from its true risk.",
        "Part 2: Hoeffding's inequality: how likely is ONE prophet to be misleading?",
        "Part 3: the union bound: from one prophet to all m.",
        "Part 4: put them together: a bound on P(failure).",
        "Part 5: demand P(failure) at most delta and solve for n."]),
      "Now the proof. The lecture put it in an appendix, but its own summary slide lists it among the things you should be able to do. Five parts. One: when can ERM fail? Two: Hoeffding's inequality, how likely a single prophet is to mislead us. Three: the union bound, from one prophet to all m. Four: put the pieces together. Five: require the failure probability to be at most delta, and solve for n.",
      chapter="Why the bound holds"),
    S(custom("Part 1: when does ERM fail?", p_failure(0)),
      "Part one. Fix epsilon, say zero point two. The best prophet, h star, has true risk zero point two. A bad prophet, h bad, has true risk zero point four five: more than epsilon worse. ERM fails only if it selects such a bad prophet, which happens only if h bad looks at least as good as h star on our sample: its empirical risk is smaller than or equal to that of h star. That is the overfitting scenario: pure luck.",
      exam=None),
    S(custom("Part 1: when does ERM fail?", p_failure(1)),
      "The key idea: give each prophet a luck window, its true risk plus or minus epsilon over two, here plus or minus zero point one. The windows of h star and h bad do not touch, because the true risks are more than epsilon apart. Can both empirical risks stay inside their windows, and still h bad look better?"),
    S(custom("Part 1: when does ERM fail?", p_failure(2)),
      "No. If both are inside their windows, the order is preserved. In the picture, h star measures zero point two six and h bad zero point four, and h bad still looks worse. So ERM could pick h bad only if at least one of the two was misled by more than epsilon over two. Let's write this as a short proof."),
]
SCENES += derivation_steps("Part 1: failure forces a deviation above epsilon/2", [
    (r"L_{\mathrm{true}}(h_{\mathrm{bad}})>L_{\mathrm{true}}(h^{*})+\epsilon\qquad\mathrm{and}\qquad L_{\mathrm{emp}}(h_{\mathrm{bad}})\leq L_{\mathrm{emp}}(h^{*})", "failure: h_bad is truly much worse, but looks at least as good on the sample",
     "The claim in symbols. Failure means two things at once: h bad is truly worse than h star by more than epsilon, and ERM may select it because its empirical risk is smaller than or equal to h star's. We prove that then at least one of the two has an empirical risk differing from its true risk by more than epsilon over two. By contradiction: suppose both are within epsilon over two."),
    (r"L_{\mathrm{emp}}(h_{\mathrm{bad}})\ \geq\ L_{\mathrm{true}}(h_{\mathrm{bad}})-\frac{\epsilon}{2}", "assumption: h_bad is within epsilon/2, so its empirical risk is at least its true risk minus epsilon/2",
     "Step one. Suppose h bad is within epsilon over two of its true risk. Then its empirical risk is at least its true risk minus epsilon over two."),
    (r"L_{\mathrm{true}}(h_{\mathrm{bad}})-\frac{\epsilon}{2}\ >\ L_{\mathrm{true}}(h^{*})+\epsilon-\frac{\epsilon}{2}=L_{\mathrm{true}}(h^{*})+\frac{\epsilon}{2}", "we used L_true(h_bad) > L_true(h*) + epsilon, then simplified epsilon - epsilon/2",
     "Step two. We use that h bad is truly worse by more than epsilon: its true risk is greater than the true risk of h star plus epsilon. Subtract epsilon over two on both sides: we get the true risk of h star plus epsilon over two."),
    (r"L_{\mathrm{true}}(h^{*})+\frac{\epsilon}{2}\ \geq\ L_{\mathrm{emp}}(h^{*})", "assumption: h* is within epsilon/2, so its empirical risk is at most its true risk plus epsilon/2",
     "Step three. Suppose also that h star is within epsilon over two of its true risk. Then its empirical risk is at most its true risk plus epsilon over two."),
    (r"\Rightarrow\ \ L_{\mathrm{emp}}(h_{\mathrm{bad}})\ >\ L_{\mathrm{emp}}(h^{*})\ \ \mathrm{contradicts}\ \ L_{\mathrm{emp}}(h_{\mathrm{bad}})\leq L_{\mathrm{emp}}(h^{*})", "so at least one of them is off by MORE than epsilon/2",
     "Chain the three lines: the empirical risk of h bad is strictly bigger than that of h star. That contradicts the failure condition. So at least one prophet is off by more than epsilon over two. That is the reason for the epsilon over two: each of the two prophets can be off by epsilon over two, and together that makes epsilon."),
], legend=[(r"h^{*}", "best prophet in H"), (r"h_{\mathrm{bad}}", "prophet worse by more than epsilon"), (r"\epsilon", "allowed extra error"), (r"L_{\mathrm{emp}}", "risk on our sample")], size=52,
   exam="Derivation asked in the lecture goals")
SCENES += derivation_steps("Part 2: Hoeffding's inequality (one prophet)", [
    (r"P\left(\,\left|L_{\mathrm{emp}}(h)-L_{\mathrm{true}}(h)\right|>t\,\right)\ \leq\ 2\,e^{-2nt^{2}}", "for ONE prophet h fixed before seeing the data: the chance that n matches mislead us by more than t",
     "Part two, Hoeffding's inequality. Take one prophet, chosen before we see the data. The empirical risk is the average of n numbers, each zero or one, drawn independently, and its average value is exactly the true risk. Hoeffding says: the probability that this average is off from the true risk by more than t is at most two times e to the power of minus two n t squared. We take this tool without proof."),
    (r"n=1000,\ t=0.05:\ \ 2e^{-2\cdot 1000\cdot 0.0025}=2e^{-5}\approx 0.0135", "plug in: 1000 matches, misled by more than 0.05: at most 1.35 percent",
     "A numeric check. With a thousand matches and t equal to zero point zero five, the exponent is minus two times one thousand times zero point zero zero two five, which is minus five. Two times e to the minus five is about zero point zero one three five. So a thousand matches mislead us by more than five percentage points with chance at most one point three five percent."),
], legend=[(r"t", "how far off we call 'misleading'"), (r"n", "number of independent matches"), (r"e^{-x}", "shrinks very fast as x grows")], size=60)
SCENES += [
    S(custom("Hoeffding: bad luck gets exponentially rare", p_hoeff(1)),
      "The picture shows the bound against n, for t equal to zero point zero five. With a hundred matches the bound is one point two one: above one, so it says nothing. With a thousand matches it is zero point zero one three five. The conditions: the matches are independent and from the same distribution, each term between zero and one. The 0-1 loss always is."),
    S(custom("Hoeffding: bad luck gets exponentially rare", p_hoeff(2)),
      "The curve is exponential: every extra two hundred twenty matches or so cuts the bound to a third. That is why a bit more data makes bad luck so much rarer."),
]
SCENES += [
    S(custom("Part 3: from one prophet to m prophets", p_union(0)),
      "Part three. Hoeffding handles one prophet, but ERM chooses among m, so any of them might mislead us. Think of m fire alarms, each with a small chance of a false alarm. What is the chance that at least one goes off? Each circle in the picture is the set of samples where one prophet is misled. We want the area of the union."),
    S(custom("Part 3: from one prophet to m prophets", p_union(1)),
      "The union bound: the area of the union is at most the sum of the areas. Overlaps are counted twice in the sum, so the sum can only be too big, never too small. That is safe, because we want an upper bound on the chance of trouble."),
    S(custom("Part 3: from one prophet to m prophets", p_union(2)),
      "A quick number: three alarms, each with a two percent chance of misfiring, give at most a six percent chance that at least one misfires. The union bound does not need independence, which is exactly why it is useful."),
]
SCENES += derivation_steps("Part 3: the union bound over m prophets", [
    (r"P(\mathrm{some\ }h\mathrm{\ is\ off\ by}>t)\ \leq\ \sum_{i=1}^{m}P(h_i\mathrm{\ is\ off\ by}>t)", "union bound: the probability of 'any' is at most the sum of the probabilities",
     "In symbols: the probability that some prophet is off by more than t is at most the sum, over the m prophets, of the probability that prophet number i is off by more than t. The big sigma is a sum from i equals one to m."),
    (r"\leq\ \sum_{i=1}^{m}2e^{-2nt^{2}}\ =\ 2m\,e^{-2nt^{2}}", "Hoeffding for each term; m identical terms add up to m times one term",
     "Apply Hoeffding to each term: each is at most two e to the minus two n t squared. Adding m identical terms gives two m times e to the minus two n t squared: the chance that any of our m prophets misleads us, just m times bigger than for one."),
], legend=[(r"m", "number of prophets"), (r"t", "size of the deviation"), (r"\sum", "add up the m terms")], size=58)
SCENES += derivation_steps("Part 4: putting it together", [
    (r"P(\mathrm{failure})\ \leq\ P(\mathrm{some\ }h\ \mathrm{is\ off\ by}>\epsilon/2)", "Part 1: failure forces some prophet to be off by more than epsilon/2",
     "Part four. From part one, failure forces some prophet to be off by more than epsilon over two. So the probability of failure is at most the probability that some prophet is off by more than epsilon over two."),
    (r"\leq\ 2m\,e^{-2n(\epsilon/2)^{2}}", "Part 3, with t = epsilon/2",
     "From part three, with t equal to epsilon over two, this is at most two m times e to the minus two n times epsilon over two, squared."),
    (r"2n\left(\frac{\epsilon}{2}\right)^{2}=\frac{2n\epsilon^{2}}{4}=\frac{n\epsilon^{2}}{2}\ \ \Rightarrow\ \ P(\mathrm{failure})\ \leq\ 2m\,e^{-n\epsilon^{2}/2}", "square the fraction, then cancel 2 over 4",
     "Simplify the exponent: epsilon over two, squared, is epsilon squared over four. Times two n gives n epsilon squared over two. So the failure probability is at most two m times e to the minus n epsilon squared over two."),
    (r"m=10,\ \epsilon=0.1,\ n=1199:\ \ 20\,e^{-1199\cdot 0.01/2}=20\,e^{-5.995}\approx 0.0498", "check with the numbers of slide 23: just under delta = 0.05",
     "Check with our numbers. Ten prophets, epsilon zero point one, n equal to one thousand one hundred ninety-nine: twenty times e to the minus five point nine nine five, which is about zero point zero four nine eight. Just under zero point zero five, exactly the delta we wanted."),
], legend=[(r"\epsilon/2", "luck window of each prophet"), (r"2m", "from Hoeffding's 2 and the m prophets"), (r"n", "number of matches")], size=54)
SCENES += derivation_steps("Part 5: solving for n", [
    (r"2m\,e^{-n\epsilon^{2}/2}\ \leq\ \delta", "demand: the failure probability bound is at most the budget delta",
     "Part five. We want the failure probability to be at most delta, our budget: two m times e to the minus n epsilon squared over two is at most delta. Now solve for n, one small step at a time."),
    (r"e^{-n\epsilon^{2}/2}\ \leq\ \frac{\delta}{2m}", "divide both sides by 2m (positive, so the direction stays)",
     "Step one: divide both sides by two m. It is a positive number, so the inequality does not change direction."),
    (r"-\frac{n\epsilon^{2}}{2}\ \leq\ \log\frac{\delta}{2m}", "take the log of both sides (log is increasing, so the direction stays)",
     "Step two: take the natural log of both sides. The log of e to the something is just that something. The log is an increasing function, so the direction stays."),
    (r"\frac{n\epsilon^{2}}{2}\ \geq\ -\log\frac{\delta}{2m}=\log\frac{2m}{\delta}", "multiply by minus one: the direction FLIPS; and -log(a) = log(1/a)",
     "Step three: multiply both sides by minus one. Multiplying by a negative number flips the inequality. And minus the log of delta over two m is the log of two m over delta."),
    (r"n\ \geq\ \frac{2\log(2m/\delta)}{\epsilon^{2}}", "multiply by 2 / epsilon squared (positive, so no flip)",
     "Step four: multiply both sides by two over epsilon squared. That is positive, so no flip. And here is the formula of the lecture: n at least two times the log of two m over delta, divided by epsilon squared. Proved."),
], legend=[(r"\delta", "failure budget"), (r"\log", "natural logarithm, increasing"), (r"m", "number of prophets"), (r"\epsilon", "allowed extra error")], size=56,
   exam="Hoeffding + union bound, solve for n")
SCENES += [
    S(bullets("The proof in one picture", [
        "ERM fails only if some prophet's empirical risk is off by more than epsilon/2 (Part 1).",
        "One prophet: Hoeffding gives at most 2 e^(-2 n t^2) (Part 2). All m prophets: the union bound multiplies by m (Part 3).",
        "With t = epsilon/2: P(failure) <= 2m e^(-n epsilon^2 / 2) (Part 4).",
        "Demand it is at most delta and solve: n >= 2 log(2m/delta) / epsilon^2 (Part 5).",
        "Numeric check: n = 1199 gives 0.04982 <= 0.05; n = 1198 gives 0.05007 > 0.05. So 1199 is the smallest integer."]),
      "The proof in one picture. ERM fails only if some prophet is off by more than epsilon over two. Hoeffding bounds one prophet; the union bound multiplies by m. Demand at most delta and solve for n. Check: n equal to one thousand one hundred ninety-nine gives zero point zero four nine eight, below delta; one thousand one hundred ninety-eight gives zero point zero five zero zero seven, just above. So one thousand one hundred ninety-nine is the smallest integer."),
]
SCENES += pause_question(
    "In the proof, why do we need the UNION bound?",
    ["Because Hoeffding only works for n = 1", "Because ERM picks among m prophets: ANY might mislead us", "Because the prophets must be independent", "Because it removes the factor 2 in Hoeffding"], 1,
    "Hoeffding bounds the chance that ONE fixed prophet misleads us. The union bound adds these chances over all m prophets (no independence needed), giving the factor m.",
    "Pause and think. In the proof of the PAC bound, why do we need the union bound? Is it because Hoeffding only works for n equal to one? Because ERM picks from m prophets, so any of them might mislead us? Because the prophets must be independent? Or because it removes the factor two?",
    "The answer is B. Hoeffding bounds the chance that one fixed prophet misleads us. But ERM chooses among m prophets, so we must control the chance that any of them misleads us. The union bound adds the m chances, even without independence. That is where the factor m comes from, and it ends up inside the logarithm.")

# ---------------- Chapter 4: PAC learnability and agnostic PAC ----------------
SCENES += [
    S(bullets("PAC learnability", [
        "A class H is PAC learnable if for EVERY epsilon > 0 and EVERY delta > 0 there is a number of matches n that guarantees PAC learning with (epsilon, delta), for ANY data distribution.",
        "We just proved: every FINITE class is PAC learnable: take n = 2 log(2m/delta) / epsilon^2.",
        "Infinite classes (like thresholds on a temperature) are the next topic: counting prophets will fail, and we will need the VC dimension."]),
      "A definition from the lecture. A class H is PAC learnable if, for every epsilon and every delta greater than zero, some number of matches n guarantees PAC learning, for any data distribution. What we just proved shows that every finite class is PAC learnable: take n from the formula. What about infinite classes, like a threshold on a temperature, with one prophet for every real number? Counting prophets fails there; in a few videos the VC dimension solves it.",
      chapter="PAC learnability"),
]
SCENES += derivation_steps("Recitation: agnostic PAC learnability", [
    (r"L_{D}(h)\ \leq\ \min_{h'\in\mathcal{H}}L_{D}(h')+\epsilon", "with probability at least 1 - delta over the sample, for every epsilon, delta and distribution D, once n >= m_H(epsilon, delta)",
     "The recitation writes this formally, as agnostic PAC learnability. For every epsilon and delta, and every distribution D over inputs and labels, when the algorithm runs on at least m H of epsilon and delta independent examples, it returns a hypothesis h such that, with probability at least one minus delta over the sample, the true risk of h is at most the best true risk in the class, plus epsilon. The best function becomes approximately, and one hundred percent becomes probably. Exactly our earlier definition, in symbols."),
], legend=[(r"L_{D}", "true risk under the distribution D"), (r"\min_{h'\in\mathcal{H}}L_{D}(h')", "bias: the best risk in H"), (r"m_{\mathcal{H}}", "sample complexity (needed n)")], size=52,
   exam="Agnostic PAC definition (true/false)")
SCENES += [
    S(bullets("Realizable vs agnostic, and the recitation theorem", [
        "Realizable: the truth is inside H, so some h has true risk 0. Needs about 1/epsilon examples.",
        "Agnostic: we assume nothing about the truth, labels may even be noisy. Needs about 1/epsilon squared. More examples!",
        "Theorem (Recitation 1, slide 27 = Recitation 2, slides 3-4): a finite H is agnostic PAC learnable with ERM, with n at most 2 log(2|H|/delta) / epsilon^2, for any loss with values in [0, 1], not only the 0-1 loss.",
        "Larger epsilon or larger delta: FEWER examples needed."]),
      "Two cases. Realizable: the true prophet is inside the class, some hypothesis never errs, and about one over epsilon examples are enough. Agnostic: we assume nothing; the truth may be outside the class, and labels may be noisy. That needs about one over epsilon squared. The recitation's theorem is the bound we proved, written with the size of H, for any loss with values between zero and one. Recitation two, slides three and four, repeat it. A larger epsilon or delta asks for less, so fewer examples are needed."),
]

# ---------------- Chapter 5: Train, validation, test ----------------
SCENES += [
    S(slide_image(L1, 32, "Train: choose the best hypothesis. Validation: choose between classes. Test: estimate the risk, once.", "How learning works in practice"),
      "The practical side. We split data into training, validation and test sets. Training is for ERM: choose the best hypothesis of the class. The test set estimates the true risk of the chosen hypothesis. The validation set matters with several hypothesis classes, say doctors from Israel, France and the USA: training picks each class's champion, validation picks among the champions, and the test is the final touch. The sets must not overlap. Typical splits: eighty, ten, ten, or seventy, fifteen, fifteen.",
      chapter="Train, validation, test"),
    S(bullets("Why the test set is honest, and how it breaks", [
        "On the training set we deliberately picked whoever did best, so luck helped. On new data that luck does not repeat: the test error is a fair estimate of the true risk.",
        "Use the test set ONCE, at the end. Choosing anything by the test result brings overfitting back.",
        "With only one hypothesis class, no validation set is needed. Hyperparameters (values that decide the class, like lambda or k) are chosen on the validation set.",
        "Test-set contamination: fitting normalisation or imputation on all data, tuning on the test set, duplicate examples shared between train and test."]),
      "Why is the test set honest? On the training set we picked the best performer, so luck was on our side. On new matches that luck need not repeat, so the test error is close to the true risk, but only if we use the test set once, at the end. Tuning on it overfits to it. With a single class, no validation set is needed; hyperparameters like lambda or k are chosen on the validation set. Important for the exam: The lecturer's Moed A, question three c, asks for the train, validation and test procedure for choosing lambda. An older exam asks for two causes of test-set contamination.",
      exam="Train/validation/test procedure"),
    S(slide_image(L1, 33, "Test on enough cases, ask who is not much worse than the best, choose a good pool in the first place.", "How to choose your doctor"),
      "The lecture ends with the doctor analogy. Test candidates on enough cases: being right once or twice proves nothing. The more doctors you consider, the more likely one looks best by chance. Ask who is not much worse than the best: that is epsilon. The guarantee holds only with some probability: that is delta. And better still, choose a good set of professionals in the first place: the inductive bias. Every idea of this lecture is in this one slide."),
]

SCENES += [
    S(bullets("What you should be able to do (the lecture's own checklist)", [
        "Define true and empirical risk, ERM, the generalization gap and overfitting.",
        "Compute the chance that ERM picks the better of two prophets; compute the bias and the estimation error of a pool.",
        "State PAC with epsilon and delta, and compute n from 2 log(2m / delta) / epsilon squared. Derive it with Hoeffding and the union bound.",
        "Explain inductive bias, and use train, validation and test sets.",
        "What comes next: (1) how to design computerised prophets (models); (2) how to compute ERM efficiently among infinitely many prophets (optimization)."]),
      "The lecture's checklist. Define true and empirical risk, ERM, the generalization gap and overfitting. Compute the chance that ERM picks the better of two prophets, and the bias and estimation error of a pool. State PAC, compute n from the formula, and derive it with Hoeffding and the union bound. Explain inductive bias, and use training, validation and test sets. The last slide asks what comes next: how to design models, and how to compute ERM efficiently with infinitely many prophets. That second one is optimization."),
]

# ---------------- Chapter 6: Exam practice ----------------
SCENES += [
    S(bullets("Exam practice: 2022 Moed B, Q2", [
        "1. The definition assumes the target function is realizable.  FALSE: agnostic drops realizability.",
        "2. The needed sample size m_H increases as epsilon increases.  FALSE: a larger epsilon is easier, fewer samples.",
        "3. m_H decreases as delta increases.  TRUE: a larger failure budget needs fewer samples.",
        "4. Agnostic PAC needs fewer samples than PAC for the same (epsilon, delta).  FALSE: it needs more (1/epsilon squared versus 1/epsilon).",
        "5. The definition can model noise in the data.  TRUE: any joint distribution over inputs and labels is allowed."]),
      "Practice with an older exam, 2022 Moed B, question two: the agnostic PAC definition and five true or false claims. One: it assumes a realizable target. False. Two: the needed sample size increases as epsilon increases. False; a larger epsilon is easier. Three: it decreases as delta increases. True. Four: agnostic PAC needs fewer samples than PAC. False; more. Five: it can model noise. True. Also, 2024 Moed B asks for an assumption of agnostic PAC that rarely holds in practice: independent samples from one fixed distribution.",
      exam="Agnostic PAC true/false", chapter="Exam practice and wrap-up"),
    S(bullets("Common mix-ups", [
        "Bias is NOT the error of the selected model: it is the best true risk in the class. Estimation error = selected minus best.",
        "Low empirical risk does not mean low true risk. Small class: high bias, low estimation error; large class: the opposite.",
        "PAC: epsilon is the 'approximately', delta is the 'probably'.",
        "The bound is SUFFICIENT, not necessary. epsilon, delta are fractions; natural log; round n UP.",
        "m is inside the log (cheap); epsilon is squared (expensive). Hoeffding is for ONE fixed prophet; the union bound lifts it to all m (factor 2, epsilon/2).",
        "Test set: use once. Validation: choose among classes or hyperparameters. Training: ERM inside a class."]),
      "Common mix-ups. Bias is not the error of the selected model: it is the best true risk in the class. Low empirical risk does not mean low true risk. A small class has high bias and low estimation error; a large class the opposite. Epsilon is the approximately, delta the probably. The bound is sufficient, not necessary; fractions, natural log, round n up. Class size sits inside the log, cheap; epsilon is squared, expensive. Hoeffding is for one fixed prophet; the union bound lifts it to all."),
    S(bullets("Summary", [
        "True risk of the ERM choice = bias + estimation error. Gap = true minus empirical risk; overfitting = large gap.",
        "PAC: with probability >= 1 - delta, the chosen hypothesis is within epsilon of the best in the class.",
        "Finite class of m prophets: n >= 2 log(2m / delta) / epsilon^2. Proof: failure needs a deviation > epsilon/2; Hoeffding; union bound; solve for n.",
        "Every finite class is PAC learnable. Train picks the hypothesis, validation the class, test estimates the risk once."]),
      "Summary. The true risk of the ERM choice is the bias plus the estimation error. The generalization gap is true minus empirical risk, and overfitting is a large gap. Inductive bias is choosing a good small class. PAC: with probability at least one minus delta, the selected hypothesis is within epsilon of the best. For m prophets, n at least two log of two m over delta, divided by epsilon squared, is enough, proved with Hoeffding and the union bound. Training picks the hypothesis, validation the class, and the test estimates the risk once. Next: a math toolkit."),
    S(bullets("Answer from memory before video 3", [
        "1. Define bias and estimation error. Which gets larger when the class H grows? A pool has true risks 0.2, 0.3, 0.5 and ERM selects 0.5: what are they?",
        "2. Write the PAC sample-size bound. Which of m, epsilon, delta is squared and which sit inside the log? Where do the factor m and the epsilon/2 come from?",
        "3. What are the jobs of the training, validation and test sets, and what goes wrong if you tune on the test set?"]),
      "Answer from memory before video three. One: define bias and estimation error. Which gets larger when H grows? A pool has true risks zero point two, zero point three and zero point five, and ERM selects zero point five: what are they? Two: write the PAC bound, say which of m, epsilon and delta is squared, and where the factor m and epsilon over two come from. Three: what are the jobs of the training, validation and test sets? See you next video."),
]





SCENES = [s for s in SCENES if s is not None]

# ---- tails of the old parts (selected below) ----
_QUESTIONS_A = [
 {'q': 'A pool of prophets has true risks 0.1, 0.2, 0.3 and 0.4. ERM selects the prophet with true risk 0.3. What are the bias and the estimation error?',
  'options': ['bias 0.3, estimation error 0', 'bias 0.1, estimation error 0.2', 'bias 0.1, estimation error 0.3', 'bias 0.2, estimation error 0.1'],
  'answer': 1, 'exam': True,
  'explain': 'Bias = the best true risk in the pool = 0.1. Estimation error = selected minus best = 0.3 - 0.1 = 0.2. Check: 0.1 + 0.2 = 0.3.'},
 {'q': 'What is the generalization gap of a hypothesis h?',
  'options': ['empirical risk minus true risk', 'true risk minus empirical risk', 'true risk of h minus true risk of h*', 'the size of H divided by n'],
  'answer': 1, 'exam': True,
  'explain': 'Gap = true risk - empirical risk. Overfitting means ERM selected a hypothesis with a large gap. (Option C is the estimation error.)'},
 {'q': 'Which statement about the hypothesis class H is correct?',
  'options': ['A small H has low bias and high estimation error', 'A large H has low bias and high estimation error', 'A large H has high bias and low estimation error', 'The size of H does not affect either'],
  'answer': 1, 'exam': True,
  'explain': 'A large class contains better candidates (low bias) but ERM is more likely to pick a lucky one (high estimation error). A small class is the opposite: high bias, low estimation error.'},
 {'q': 'What happens to overfitting when you keep the class H fixed and increase the number of training examples n?',
  'options': ['It increases', 'It decreases: it is harder to look good by luck on many examples', 'It does not change', 'It becomes zero'],
  'answer': 1,
  'explain': 'More examples make the empirical risk a better estimate of the true risk, so the generalization gap shrinks. It does not become exactly zero.'},
 {'q': 'Two prophets: h1 errs 10% of the time and h2 errs 15%. One game, ties broken by a fair coin, epsilon = 0.02. What is the probability that ERM fails (chooses h2)?',
  'options': ['8.5%', '39%', '47.5%', '78%'],
  'answer': 2, 'exam': True,
  'explain': 'h2 is chosen when h2 is clearly better (0.1 x 0.85 = 0.085) or on a tied game (0.78) with the coin choosing h2 (half = 0.39). Total 0.085 + 0.39 = 0.475. (The lecture slide 21.)'},
 {'q': 'In the recitation example, the true risks over the 8 samples are f1: 5/8, f2: 2/8, f3: 7/8, f4: 3/8, and ERM picked f4. What is the estimation error?',
  'options': ['2/8', '1/8', '3/8', '0'],
  'answer': 1,
  'explain': 'Estimation error = true risk of f_ERM - true risk of f* = 3/8 - 2/8 = 1/8 = 0.125. (Recitation 1, slide 23.)'},
 {'q': 'In "probably approximately correct", which parameter controls "approximately" and which controls "probably"?',
  'options': ['delta is approximately, epsilon is probably', 'epsilon is approximately, delta is probably', 'both are approximately', 'n controls both'],
  'answer': 1, 'exam': True,
  'explain': 'Epsilon: how close the true risk must be to the best in the class. Delta: the allowed probability of failing. Success with probability at least 1 - delta.'},
 {'q': 'True or false: if the real function is inside the hypothesis class (and the labels have no noise), the approximation error is zero.',
  'options': ['True', 'False'],
  'answer': 0,
  'explain': 'The best hypothesis in H then equals the real function, which has true risk 0. With label noise, the bias would equal the noise level. (Recitation 1, slide 21.)'},
 {'q': 'ERM breaks ties between f1 and f2 (both with empirical risk 2/5) where true risks are 5/8 and 2/8. With a fair coin, what is the expected estimation error?',
  'options': ['0', '0.1875', '0.375', '0.25'],
  'answer': 1,
  'explain': 'Half the time f2 (estimation error 0), half the time f1 (5/8 - 2/8 = 0.375): the average is 0.1875.'},
 {'open': True, 'exam': True,
  'q': 'Explain the bias-variance trade-off in terms of the size of the hypothesis class, and say what happens to each part when we add more training data.',
  'explain': 'A small class has high bias (the best hypothesis is far from the truth) but low estimation error (variance): underfitting. A large class has low bias but high estimation error: ERM may pick a hypothesis that is lucky on the sample, overfitting. The error of the selected model is bias + estimation error, so we look for a class in between (inductive bias). More training data reduces the estimation error (less luck), and does not change the bias, which depends only on the class. (Like 2026 Moed A, Q3b, and the older 2022 Moed B bias-variance questions.)'},
 {'open': True,
  'q': 'Define PAC in your own words, say what "fail" means in one experiment, and compute the probability of failure for a true prophet against a prophet with 30% error, one game, epsilon = 0.1, ties broken by a fair coin.',
  'explain': 'PAC: with probability at least 1 - delta over the random sample, the selected hypothesis has true risk at most epsilon above the best in the class. Fail = the selected hypothesis is more than epsilon worse than the best. Here the gap 0.3 is larger than 0.1, so choosing h2 is a failure. h2 is chosen only if it is right on the game (0.7, a tie) and the coin picks it (0.5): P(fail) = 0.35. So it is PAC for delta = 0.5 but not for delta = 0.3.'},
]

_CHEATSHEET_A = [
 'Example (x, y) ~ D. Hypothesis h, class H. True risk L_true(h) = P[h(x) != y] over D (unknown). Empirical risk L_emp(h) = (1/n) sum 1[h(x_i) != y_i].',
 'h* = argmin_H L_true (best in the class, not computable). h_ERM = argmin_H L_emp (what we compute).',
 'Bias (approximation error) = L_true(h*). Estimation error = L_true(h_ERM) - L_true(h*). So L_true(h_ERM) = bias + estimation error.',
 'Generalization gap = L_true - L_emp. Overfitting = large gap. More prophets or fewer examples: more overfitting.',
 'Small H: high bias, low estimation error (underfitting). Large H: low bias, high estimation error (overfitting). Variance ~ estimation error.',
 'Inductive bias = choosing a small class that still has low bias (linear for linear problems, CNN for images).',
 'PAC: with probability at least 1 - delta, L_true(h_ERM) <= L_true(h*) + epsilon. Epsilon = approximately, delta = probably. Use fractions.',
 'Ties in ERM: fair coin. 1 game, true prophet vs 30% error, epsilon 0.1: failure = 0.7 x 0.5 = 0.35.',
 'Recitation 1 slide 23: bias 0.25, estimation error 0.125 for H; for H\' = {f1, f2, f3}: tie, estimation error 0 or 0.375 (average 0.1875).',
]

_EXAM_FOCUS_A = [
 'Bias (approximation error) and estimation error: define both, compute them from a list of true risks, and know that selected risk = bias + estimation error.',
 'The bias-variance trade-off with the size of the class: which side underfits, which overfits, and what more data changes (estimation error only).',
 'PAC in words and as a probability statement (epsilon = how close, delta = how often we fail); computing a failure probability with a coin on ties.',
 'Generalization gap and overfitting: how they depend on the number of prophets and examples.',
]

_EXAM_PRACTICE_A = [
 "2026 Moed A, Question 3b-c (exams/IML_2026_Moed_A.pdf): which model has high bias and which high variance, and the train/validation/test procedure; official answer: exams/IML_2026_Moed_A_Answer.pdf",
 "2026 Moed A, Question 2c (same file): overfitting when K or the depth changes; official answer in the Answer file.",
 "Older exam (no official solution; our answers are in notes/exams_older.md): 2022 Moed B, Question 4 (bulls-eye diagrams of bias and variance) and Question 5 (effect of regularisation, k, pruning on bias and variance), file exams/67577_2022_2_2_1.pdf.",
 "Older exam: 2019 Moed B, Question 6 (training loss much lower than validation loss: which statement about approximation and estimation error is true; answer b), file exams/67577_2019_2_2_1.pdf.",
]

_RECITATION_PRACTICE_A = [
 "Recitation 1, slide 23: compute the true-risk table, the bias, f_ERM and the estimation error for H and for H' = {f1, f2, f3}; discuss the tie (answers: bias 0.25, estimation error 0.125; for H' either 0 or 0.375).",
 "Exercise 1, scenarios 3 and 4: run 500 prophets with 10 and with 1000 training games, and explain the change in the generalization gap.",
 "Exercise 1, scenarios 5 and 6: the class-size by number-of-games table and the two-class histograms of estimation error.",
 "Lecture 1, slide 16: true risks 0.1, 0.2, 0.3, 0.4, selected 0.2: find the bias and the estimation error (answer 0.1 and 0.1).",
]

_FLASHCARDS_A = [
 {'front': 'True risk L_true(h)?', 'back': 'The probability of a mistake on a fresh example from D (the average loss over the whole distribution). Usually unknown.', 'exam': False},
 {'front': 'Empirical risk L_emp(h)?', 'back': 'The fraction of mistakes on our n training examples: (1/n) sum of 1[h(x_i) != y_i]. An estimate of the true risk.', 'exam': False},
 {'front': 'h* versus h_ERM?', 'back': 'h* = best in H by TRUE risk (not computable). h_ERM = best in H by EMPIRICAL risk (what ERM returns).', 'exam': True},
 {'front': 'Bias (approximation error)?', 'back': 'The true risk of the best hypothesis in H: L_true(h*). Depends only on the class.', 'exam': True},
 {'front': 'Estimation error?', 'back': 'L_true(h_ERM) - L_true(h*): how much worse the ERM choice is than the best in H. Depends on the sample.', 'exam': True},
 {'front': 'Decompose the true risk of the ERM choice.', 'back': 'L_true(h_ERM) = bias + estimation error.', 'exam': True},
 {'front': 'Generalization gap and overfitting?', 'back': 'Gap = true risk - empirical risk. Overfitting = ERM chose a hypothesis with a large gap (looks good on the sample, poor in reality).', 'exam': True},
 {'front': 'How do the number of prophets and the number of examples affect overfitting?', 'back': 'More prophets: more overfitting (more chances of a lucky one). More examples: less overfitting.', 'exam': False},
 {'front': 'Small class H versus large class H?', 'back': 'Small: high bias, low estimation error (underfit). Large: low bias, high estimation error (overfit).', 'exam': True},
 {'front': 'What is inductive bias?', 'back': 'Choosing in advance a good hypothesis class: small, yet containing something close to the truth (e.g. linear for linear data, CNN for images).', 'exam': False},
 {'front': 'When does ERM fail (in PAC terms)?', 'back': 'When it selects a hypothesis with true risk more than epsilon above the best in H.', 'exam': True},
 {'front': 'What does PAC mean?', 'back': 'With probability at least 1 - delta (probably), the true risk of the output is at most epsilon above the best in H (approximately correct).', 'exam': True},
 {'front': 'True prophet vs 30% error prophet, 1 game, epsilon 0.1: failure probability?', 'back': '0.7 (tie) x 0.5 (coin) = 0.35.', 'exam': False},
 {'front': 'Approximation error when the real function is in H?', 'back': 'Zero (with noise-free labels). Small H tends to raise it.', 'exam': False},
]

_QUESTIONS_B = [
 {'q': 'Using n >= 2 log(2m/delta) / epsilon^2, how many examples for m = 10, epsilon = 0.1, delta = 0.05?',
  'options': ['120', '600', '1199', '4794'], 'answer': 2, 'exam': True,
  'explain': '2m/delta = 20/0.05 = 400, natural log 5.9915, times 2 = 11.983, divided by 0.01 = 1198.3. Round UP: 1199. (4794 is what you get for epsilon = 0.05.)'},
 {'q': 'With everything else fixed, you halve epsilon. By what factor does the PAC bound on n grow?',
  'options': ['2', '4', '2 log 2', 'it does not change'], 'answer': 1, 'exam': True,
  'explain': 'epsilon appears squared in the denominator, so halving it multiplies n by 2 squared = 4. (Slide 23: epsilon 0.1 to 0.05 gives 1199 to 4794.)'},
 {'q': 'You multiply the number of prophets m by 100 (all else fixed). Roughly what happens to n?',
  'options': ['n is multiplied by 100', 'n is multiplied by 10', 'n grows by less than a factor of 2', 'n does not change'], 'answer': 2,
  'explain': 'm is inside the logarithm. From m = 10 to m = 1000 (epsilon 0.1, delta 0.05) n goes from 1199 to 2120, a factor of about 1.77.'},
 {'q': 'In the proof, why do we use epsilon/2 as the deviation t?',
  'options': ['Hoeffding only works for t = epsilon/2', 'ERM can fail when the chosen prophet and the best prophet are each off by more than epsilon/2 in opposite directions; together they make epsilon', 'To make the bound smaller', 'Because delta = epsilon/2'],
  'answer': 1, 'exam': True,
  'explain': 'If both h_bad and h* are within epsilon/2 of their true risks, then L_emp(h_bad) > L_emp(h*) and ERM cannot choose h_bad. So failure needs at least one prophet off by more than epsilon/2.'},
 {'q': 'What does Hoeffding\'s inequality bound?',
  'options': ['The probability that ANY of m prophets misleads us', 'The probability that ONE fixed prophet\'s empirical risk is off by more than t from its true risk', 'The number of prophets', 'The estimation error directly'],
  'answer': 1, 'exam': True,
  'explain': 'For one prophet fixed before seeing the data and n independent matches: P(|L_emp - L_true| > t) <= 2 e^(-2 n t^2). The union bound then handles all m prophets.'},
 {'q': 'In the step "-n epsilon^2 / 2 <= log(delta / 2m)  ->  n epsilon^2 / 2 >= log(2m / delta)", what happened?',
  'options': ['We multiplied by -1, which flips the inequality', 'We divided by 2m', 'We squared both sides', 'We used the union bound'],
  'answer': 0,
  'explain': 'Multiplying by -1 flips the direction, and -log(delta/2m) = log(2m/delta).'},
 {'q': 'True or false: the PAC bound says that fewer than 2 log(2m/delta)/epsilon^2 examples can never be enough.',
  'options': ['True', 'False'], 'answer': 1,
  'explain': 'False. The bound gives a SUFFICIENT number of examples for every distribution; for a particular distribution fewer examples may work. For the realizable case one needs only about log(m/delta)/epsilon.'},
 {'q': 'Agnostic PAC compared with realizable PAC, for the same epsilon and delta:',
  'options': ['needs fewer samples', 'needs more samples (about 1/epsilon squared instead of 1/epsilon)', 'needs the same number', 'cannot be defined for finite classes'], 'answer': 1, 'exam': True,
  'explain': '(Like the 2022 Moed B Q2 true/false list.) Agnostic PAC makes no assumption that the truth is in H, and the needed sample size is larger.'},
 {'q': 'Which data set may be used to choose the hyperparameter lambda?',
  'options': ['The training set only', 'The validation set', 'The test set', 'Any of them, it does not matter'], 'answer': 1, 'exam': True,
  'explain': 'Train models for each lambda on the training set, choose lambda by the validation error, and look at the test set once at the end. (Like 2026 Moed A, Q3c.)'},
 {'open': True, 'exam': True,
  'q': 'Derive the PAC sample-size bound for a finite class: write the failure probability bound from Hoeffding and the union bound, and solve for n.',
  'explain': 'ERM fails only if some prophet has |L_emp - L_true| > epsilon/2 (if h_bad and h* are both within epsilon/2, then L_emp(h_bad) >= L_true(h_bad) - epsilon/2 > L_true(h*) + epsilon/2 >= L_emp(h*), so h_bad is not chosen). Hoeffding for one prophet: P <= 2 e^(-2 n t^2); with t = epsilon/2 this is 2 e^(-n epsilon^2 / 2). Union bound over the m prophets: P(failure) <= 2m e^(-n epsilon^2 / 2). Demand <= delta: e^(-n epsilon^2/2) <= delta/(2m); take the log: -n epsilon^2/2 <= log(delta/2m); multiply by -1 (flip): n epsilon^2/2 >= log(2m/delta); so n >= 2 log(2m/delta)/epsilon^2. (Lecture 1 appendix, slides 36-41; listed in the "what you should be able to do" slide.)'},
 {'open': True, 'exam': True,
  'q': 'Describe a procedure for choosing the best of several hypothesis classes (or the best lambda) and estimating its true risk, saying which data set is used at each step and why the test set is used only once.',
  'explain': 'Split the data into disjoint train, validation and test sets. For each candidate class or lambda, run ERM on the training set to get a champion. Evaluate all champions on the validation set and pick the best one. (Optionally retrain on train + validation.) Finally evaluate the chosen model once on the test set to estimate its true risk. The test set is used once because every choice made by looking at it would add overfitting to the test set, and the estimate would no longer be honest. (Like 2026 Moed A, Q3c, and the 2024 Moed B Q2 test-set contamination question.)'},
]

_CHEATSHEET_B = [
 'PAC bound, finite H with m hypotheses: n >= 2 log(2m/delta) / epsilon^2 (natural log, fractions, round UP). Realizable: n >= log(m/delta) / epsilon.',
 'm and delta sit inside the log (cheap). epsilon is squared (expensive): half the epsilon = 4 times the data.',
 'Numbers: m=10, eps=0.1, delta=0.05 -> 1199; m=1000 -> 2120; eps=0.05 -> 4794; delta=0.01 -> 1521. Exercise: |H|=100, eps=0.05, delta=0.01 -> 7923; |H|=200 -> 8478.',
 'The bound is sufficient, not necessary: it works for every distribution D, so it is not the tightest.',
 'Proof 1: if h_bad (true risk > L(h*) + eps) is chosen, some prophet is off by more than eps/2 (else L_emp(h_bad) > L_emp(h*)).',
 'Proof 2: Hoeffding, ONE prophet: P(|L_emp - L_true| > t) <= 2 e^(-2 n t^2). Union bound, m prophets: <= 2m e^(-2 n t^2). With t = eps/2: P(fail) <= 2m e^(-n eps^2 / 2).',
 'Proof 3: 2m e^(-n eps^2/2) <= delta -> e^(...) <= delta/2m -> -n eps^2/2 <= log(delta/2m) -> n eps^2/2 >= log(2m/delta) (multiply by -1 flips) -> n >= 2 log(2m/delta)/eps^2.',
 'PAC learnable: for every eps, delta there is n for any D. Every finite class is. Agnostic PAC: L_D(h) <= min L_D(h\') + eps w.p. >= 1 - delta, no assumption on the truth; larger eps or delta need fewer samples.',
 'Train: ERM inside a class. Validation: choose among classes / hyperparameters. Test: estimate the risk ONCE at the end. Never tune on the test set. Splits like 80-10-10.',
 'Doctor analogy: enough cases, ask who is not much worse than the best (epsilon), selection holds with probability (delta), choose a good pool first (inductive bias).',
]

_EXAM_FOCUS_B = [
 'Compute n from the PAC bound for given m, epsilon, delta (natural log, fractions, round up), and say how n changes when each of them changes.',
 'Derive the bound: failure forces a deviation above epsilon/2, Hoeffding for one prophet, union bound over m, then solve for n (watch the sign flip).',
 'The agnostic PAC definition and true/false statements about it (realizable vs agnostic, effect of epsilon and delta, noise, i.i.d. assumption).',
 'Train, validation and test: the procedure for choosing a hyperparameter, and what test-set contamination is.',
]

_EXAM_PRACTICE_B = [
 "2026 Moed A, Question 3c (exams/IML_2026_Moed_A.pdf): propose a structured train/validation/test procedure for choosing lambda; official answer: exams/IML_2026_Moed_A_Answer.pdf",
 "Older exam (no official solution; our answers are in notes/exams_older.md): 2022 Moed B, Question 2 (agnostic PAC definition, five true/false claims; answer F, F, T, F, T), file exams/67577_2022_2_2_1.pdf.",
 "Older exam: 2024 Moed B, Question 2 (ML in practice: test-set contamination, normalisation fitted on the training set, tuning on validation) and Question 3 (an assumption of agnostic PAC that rarely holds), file exams/67577_2024_2_2_1.pdf.",
 "Older exam: 2018 Moed A, Question 3 (PAC learning from averaged distributions, answer C) and Question 9 (existence of a class with an always-optimal algorithm, answer D), file exams/67577_2018_2_1_1.pdf.",
]

_RECITATION_PRACTICE_B = [
 "Lecture 1 appendix (slides 36-41): rewrite the five-part derivation of the PAC bound from memory, including the epsilon/2 argument of Part 1.",
 "Exercise 1, PAC analysis: compute n for |H| = 100 and |H| = 200 (epsilon 0.05, delta 0.01: 7923 and 8478) and plot n against epsilon and against delta (log axis).",
 "Recitation 1, slides 26-27 (and Recitation 2, slides 3-4): state agnostic PAC learnability and Theorem 2.1, and say what changes in the realizable case.",
 "Lecture 1, slide 23: recompute n for m = 1000, then epsilon = 0.05, then delta = 0.01 (2120, 4794, 1521).",
]

_FLASHCARDS_B = [
 {'front': 'PAC sample-size bound for a finite class of m prophets?', 'back': 'n >= 2 log(2m/delta) / epsilon^2 (natural log; epsilon and delta as fractions; round up).', 'exam': True},
 {'front': 'Which of m, epsilon, delta are inside the log, which is squared?', 'back': 'm and delta are inside the log (cheap). epsilon is squared in the denominator (expensive: half epsilon = 4 times n).', 'exam': True},
 {'front': 'Plug in: m = 10, epsilon = 0.1, delta = 0.05.', 'back': '2 log(400) / 0.01 = 1198.3, so n = 1199.', 'exam': False},
 {'front': 'Realizable PAC bound?', 'back': 'n >= log(m/delta) / epsilon: only 1/epsilon, not 1/epsilon squared (stated without proof in the lecture).', 'exam': False},
 {'front': 'Is the PAC bound necessary?', 'back': 'No: it is sufficient for EVERY distribution. For a given D fewer examples may do.', 'exam': False},
 {'front': 'Proof Part 1: when does ERM fail?', 'back': 'Only if some prophet has |L_emp - L_true| > epsilon/2. Otherwise L_emp(h_bad) > L_emp(h*) and h_bad is not chosen.', 'exam': True},
 {'front': 'Hoeffding\'s inequality (one prophet)?', 'back': 'P(|L_emp(h) - L_true(h)| > t) <= 2 e^(-2 n t^2) for one fixed h and n i.i.d. examples with loss in [0, 1].', 'exam': True},
 {'front': 'Union bound?', 'back': 'P(any of m events) <= sum of their probabilities. Gives P(some prophet misleads) <= 2m e^(-2 n t^2).', 'exam': True},
 {'front': 'P(failure) bound after substituting t = epsilon/2?', 'back': '2m e^(-n epsilon^2 / 2). Set it <= delta and solve for n.', 'exam': False},
 {'front': 'Which step flips the inequality when solving for n?', 'back': 'Multiplying by -1: -n eps^2/2 <= log(delta/2m) becomes n eps^2/2 >= log(2m/delta).', 'exam': False},
 {'front': 'PAC learnable?', 'back': 'For every epsilon, delta > 0 there is an n that gives PAC learning for any distribution. Every finite class is PAC learnable.', 'exam': True},
 {'front': 'Agnostic PAC definition?', 'back': 'With probability >= 1 - delta over n >= m_H(eps, delta) examples: L_D(h) <= min over H of L_D + epsilon. No assumption that the truth is in H.', 'exam': True},
 {'front': 'Agnostic vs realizable sample size?', 'back': 'Agnostic needs more: about 1/epsilon squared versus 1/epsilon. Larger epsilon or delta need fewer samples.', 'exam': True},
 {'front': 'Roles of train, validation, test?', 'back': 'Train: ERM inside a class. Validation: choose among classes or hyperparameters. Test: estimate the true risk once at the end; never tune on it.', 'exam': True},
 {'front': 'Name two causes of test-set contamination.', 'back': 'Fitting preprocessing (normalisation, imputation) on all data including test; tuning or choosing models by test performance; duplicates shared between train and test.', 'exam': True},
]


QUESTIONS = [_QUESTIONS_A[i] for i in (0, 1, 2, 4, 6, 9)] + [_QUESTIONS_B[i] for i in (0, 1, 3, 4, 7, 8, 9, 10)]

CHEATSHEET = [_CHEATSHEET_A[i] for i in (0, 1, 2, 3, 4, 6)] + [
    'PAC bound, finite H with m hypotheses: n >= 2 log(2m/delta) / epsilon^2 (natural log, fractions, round UP). m and delta sit inside the log (cheap); epsilon is squared (half the epsilon = 4 times the data). Sufficient, not necessary. Realizable: n >= log(m/delta) / epsilon.',
] + [_CHEATSHEET_B[i] for i in (2, 4, 5, 6, 7, 8)] + [_CHEATSHEET_A[7]]

EXAM_FOCUS = [
    'Bias (approximation error) and estimation error: define both, compute them from a list of true risks, and know that selected risk = bias + estimation error.',
    'The bias-variance trade-off with the size of the class: which side underfits, which overfits, and what more data changes (estimation error only). Generalization gap and overfitting: how they depend on the number of prophets and examples.',
    'PAC in words and as a probability statement (epsilon = how close, delta = how often we fail); computing a failure probability with a coin on ties.',
    'Compute n from the PAC bound for given m, epsilon, delta (natural log, fractions, round up), and say how n changes when each of them changes.',
    'Derive the bound: failure forces a deviation above epsilon/2, Hoeffding for one prophet, union bound over m, then solve for n (watch the sign flip).',
    'The agnostic PAC definition and true/false statements about it; train, validation and test: the procedure for choosing a hyperparameter, and what test-set contamination is.',
]

EXAM_PRACTICE = _EXAM_PRACTICE_A + _EXAM_PRACTICE_B
RECITATION_PRACTICE = _RECITATION_PRACTICE_A + _RECITATION_PRACTICE_B
FLASHCARDS = [c for i, c in enumerate(_FLASHCARDS_A) if i not in (7, 12, 13)] + [c for i, c in enumerate(_FLASHCARDS_B) if i not in (2, 3, 9)]
