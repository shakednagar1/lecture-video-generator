from engine import *
import math
from PIL import Image, ImageDraw

S = Scene

VIDEO = {'id': 'v16a-conv-1d-2d',
 'number': 16,
 'label': '16a',
 'lecture': 7,
 'lecture_title': 'Deep networks and CNNs',
 'title': 'Convolutional networks, part a: tokens, convolutions and images',
 'subtitle': 'Why fully connected layers do not scale, tokens, local context, the 1D convolution, padding, stride, output-size and parameter '
             "formulas, the lecturer's Moed A question 5, then 2D images, filters, activation maps and stacked layers",
 'source': 'Week 7, slides 20-54',
 'recitation': 'none (Recitation 8 is in part b)'}

# ======================================================================
# helpers
# ======================================================================
L7 = "Lecturs/iml_2026_27_week07_student.pdf"

EXA = "exams/IML_2026_Moed_A.pdf"

# ======================================================================
# helpers
# ======================================================================
def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

def p_where(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 4
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 4 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Video 15", "Very deep networks: gradients vanish or explode; residual connections fix it.", CYAN),
                 ("This video (16a)", "Huge inputs: tokens, the 1D convolution, then 2D images, filters and stacked layers.", ORANGE),
                 ("Video 16b", "Receptive fields, pooling, VGG, depthwise convolution, trained networks.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

# ---- FC layer too big ----
def p_fc_big(step):
    def p(d, im):
        text_block(d, (100, 160), "Task: map a time series of 10^6 numbers (e.g. prices) to another series of the same length.", 36, INK, True, maxw=1700)
        for i in range(6):
            circle(d, (300, 330 + i * 60), 22, fill=CARD, outline=CYAN, width=3)
            circle(d, (700, 330 + i * 60), 22, fill=CARD, outline=PINK, width=3)
            for j in range(6):
                d.line([(322, 330 + i * 60), (678, 330 + j * 60)], fill=DIM, width=1)
        center_text(d, 300, 700, "10^6 inputs", 32, CYAN, True); center_text(d, 700, 700, "10^6 outputs", 32, PINK, True)
        center_text(d, 500, 280, "one fully connected layer", 30, GREY)
        if step >= 1:
            formula(im, (1330, 380), r"W:\ 10^{6}\times 10^{6}=10^{12}\ \mathrm{weights}", 62, "mm", maxw=900)
        if step >= 2:
            formula(im, (1330, 500), r"10^{12}\times 4\ \mathrm{bytes}=4\ \mathrm{TB}", 58, "mm", maxw=900)
        if step >= 3:
            box(d, (1000, 580, 1820, 760), "One layer = 4 terabytes. A good laptop has 16 gigabytes. Very slow and extreme memory.", fill=PALE_RE, outline=RED, size=34)
        if step >= 4:
            caption_box(d, "Option 1 (keep the dimension): impossible. Also far too many weights to learn without overfitting.", 850, 990, 34)
    return p

def p_compress(step):
    def p(d, im):
        text_block(d, (100, 160), "Option 2: compress hard, so the first layer maps 10^6 numbers to 10^3.", 36, INK, True, maxw=1700)
        d.polygon([(250, 330), (250, 770), (900, 500), (900, 600)], fill=PALE_PU, outline=PURPLE)
        center_text(d, 420, 550, "10^6 numbers", 36, CYAN, True)
        center_text(d, 780, 550, "10^3", 36, PINK, True)
        if step >= 1:
            formula(im, (1400, 400), r"10^{6}\times 10^{3}=10^{9}\ \mathrm{weights}", 62, "mm", maxw=800)
            d.text((1030, 470), "feasible", font=font(40, True), fill=GREEN)
        if step >= 2:
            box(d, (1000, 560, 1820, 800), "But 1000 numbers cannot describe 10^6 numbers: many different inputs get the SAME output. Information is lost (underfitting).", fill=PALE_RE, outline=RED, size=32)
        if step >= 3:
            caption_box(d, "Neither option works. We need few weights WITHOUT throwing information away.", 850, 990, 34)
    return p

# ---- tokens ----
def p_tokens(step):
    def p(d, im):
        text_block(d, (100, 160), "Split the input into tokens, e.g. one token per minute. A token = a small piece of the input.", 36, INK, True, maxw=1700)
        x0, x1, ytop, ybot = 160, 1760, 280, 560
        n = 6
        tw = (x1 - x0) / n
        pts = []
        for k in range(0, 1601, 8):
            t = k / 1600
            pts.append((x0 + t * (x1 - x0), 420 + 60 * math.sin(7 * t) + 35 * math.sin(19 * t + 1)))
        d.rectangle([x0, ytop, x1, ybot], fill=PANEL2, outline=EDGE, width=2)
        d.line(pts, fill=CYAN, width=4)
        if step >= 1:
            for i in range(1, n):
                dashed(d, (x0 + i * tw, ytop), (x0 + i * tw, ybot), ORANGE, 3)
            for i in range(n):
                center_text(d, x0 + (i + 0.5) * tw, ybot + 30, f"token {i + 1}", 28, ORANGE, True)
        if step >= 2:
            for i in range(n):
                cx = x0 + (i + 0.5) * tw
                box(d, (cx - 60, ybot + 80, cx + 60, ybot + 150), f"x{i + 1}", fill=PALE_TE, outline=CYAN, size=34, color=CYAN, bold=True)
                arrow(d, (cx, ybot + 55), (cx, ybot + 78), GREY, 3, 10)
        if step >= 3:
            caption_box(d, "10^6 values = 1000 tokens x 1000 values per token. Each token vector x_i has 1000 numbers.", 800, 900, 36)
    return p

def p_pertoken(step):
    def p(d, im):
        text_block(d, (100, 160), "Run the SAME small fully connected layer on every token:  z_i = W x_i", 36, INK, True)
        n = 5
        for i in range(n):
            cx = 280 + i * 340
            box(d, (cx - 80, 280, cx + 80, 350), f"x{i + 1}", fill=PALE_TE, outline=CYAN, size=34, color=CYAN, bold=True)
            arrow(d, (cx, 352), (cx, 440), GREY, 4, 14)
            box(d, (cx - 80, 445, cx + 80, 525), "W", fill=CARD, outline=ORANGE, size=40, color=ORANGE, bold=True)
            arrow(d, (cx, 527), (cx, 610), GREY, 4, 14)
            box(d, (cx - 80, 615, cx + 80, 685), f"z{i + 1}", fill=PALE_PU, outline=PURPLE, size=34, color=PURPLE, bold=True)
        center_text(d, 960, 740, "the same W for every token", 34, ORANGE, True)
        if step >= 1:
            formula(im, (560, 850), r"\mathrm{weights}:\ 1000\times 1000=10^{6}", 58, "mm", maxw=900)
            formula(im, (1400, 850), r"\mathrm{multiplications}:\ 1000\times 10^{6}=10^{9}", 58, "mm", maxw=900)
    return p

def p_window(step):
    def p(d, im):
        text_block(d, (100, 160), "Local context: token i together with g tokens on each side. Window size M = 2g + 1.", 36, INK, True, maxw=1700)
        n = 7
        for i in range(n):
            cx = 260 + i * 230
            inside = 2 <= i <= 4
            box(d, (cx - 80, 300, cx + 80, 370), f"x{i + 1}", fill=(PALE_TE if inside and step >= 1 else CARD), outline=(CYAN if inside and step >= 1 else EDGE), size=34, color=(CYAN if inside and step >= 1 else GREY), bold=True)
        if step >= 1:
            d.rounded_rectangle([260 + 2 * 230 - 100, 280, 260 + 4 * 230 + 100, 390], radius=20, outline=ORANGE, width=5)
            center_text(d, 260 + 3 * 230, 250, "token 4 and its context (g = 1, M = 3)", 30, ORANGE, True)
        if step >= 2:
            cx = 260 + 3 * 230
            arrow(d, (cx, 395), (cx, 470), GREY, 4, 14)
            box(d, (cx - 300, 475, cx + 300, 545), "concatenate: [x3, x4, x5]", fill=PALE_PU, outline=PURPLE, size=34)
            arrow(d, (cx, 547), (cx, 620), GREY, 4, 14)
            box(d, (cx - 100, 625, cx + 100, 700), "W", fill=CARD, outline=ORANGE, size=40, color=ORANGE, bold=True)
            arrow(d, (cx, 702), (cx, 770), GREY, 4, 14)
            box(d, (cx - 80, 775, cx + 80, 845), "z4", fill=PALE_PU, outline=PURPLE, size=34, color=PURPLE, bold=True)
        if step >= 3:
            formula(im, (420, 740), r"\hat{\mathbf{x}}_i=[\mathbf{x}_{i-g},\dots,\mathbf{x}_i,\dots,\mathbf{x}_{i+g}]", 52, "mm", maxw=640)
            formula(im, (420, 850), r"\mathbf{z}_i=W\,\hat{\mathbf{x}}_i", 60, "mm")
    return p

# ---- generic numeric 1D convolution painter ----
def conv_out(x, w, pad, stride):
    xs = [0] * pad + list(x) + [0] * pad
    M = len(w)
    outs, wins = [], []
    for s in range(0, len(xs) - M + 1, stride):
        win = xs[s:s + M]
        wins.append(s)
        outs.append(sum(a * b for a, b in zip(win, w)))
    return xs, outs, wins

def p_conv_numbers(x, w, pad=0, stride=1, k=0, note=None):
    """k = how many windows have been computed (0..n_out). The k-th window is highlighted."""
    xs, outs, wins = conv_out(x, w, pad, stride)
    M = len(w)
    cw = 120
    def p(d, im):
        x0 = int((W - len(xs) * cw) / 2)
        y = 330
        d.text((x0 - 10, y - 60), "input x" + (" (with zero padding)" if pad else ""), font=font(30, True), fill=CYAN)
        for i, v in enumerate(xs):
            padded = pad and (i < pad or i >= len(xs) - pad)
            box(d, (x0 + i * cw + 6, y, x0 + (i + 1) * cw - 6, y + 80), str(v), fill=(BG if padded else CARD), outline=(DIM if padded else CYAN), size=40, color=(DIM if padded else INK), bold=True, radius=12)
        if k >= 1:
            s = wins[k - 1]
            d.rounded_rectangle([x0 + s * cw, y - 12, x0 + (s + M) * cw, y + 92], radius=16, outline=ORANGE, width=6)
            for j, wv in enumerate(w):
                box(d, (x0 + (s + j) * cw + 6, y + 130, x0 + (s + j + 1) * cw - 6, y + 210), str(wv), fill=PALE_OR, outline=ORANGE, size=40, color=ORANGE, bold=True, radius=12)
            d.text((x0 + s * cw, y + 215), "filter w (same weights at every position)", font=font(26), fill=ORANGE)
            win = xs[s:s + M]
            terms = " + ".join(f"({a})x({b})" for a, b in zip(win, w))
            text_block(d, (110, 600), f"window {k}:  {terms}  =  {outs[k - 1]}", 40, INK, True, maxw=1700)
        yo = 740
        d.text((x0 - 10, yo - 50), f"output y  ({len(outs)} values)", font=font(30, True), fill=PINK)
        for i, v in enumerate(outs):
            shown = i < k
            box(d, (x0 + i * cw + 6, yo, x0 + (i + 1) * cw - 6, yo + 80), (str(v) if shown else "?"), fill=(PALE_RE if shown else BG), outline=(PINK if shown else DIM), size=40, color=(PINK if shown else DIM), bold=True, radius=12)
        if note:
            caption_box(d, note, 860, 990, 30)
    return p

# ---- channels and filters ----
def p_channels(step):
    def p(d, im):
        text_block(d, (100, 160), "Tokens as a matrix: one row per token, one column per channel (here 5 channels).", 34, INK, True, maxw=1700)
        cell = 62
        mx, my = 220, 270
        win = {1: 0, 2: 1}.get(step, 2) if step >= 1 else 0
        d.text((mx, my - 40), "5 channels", font=font(28, True), fill=GREY)
        for r in range(6):
            for c in range(5):
                inw = step >= 1 and win <= r < win + 3
                d.rectangle([mx + c * cell, my + r * cell, mx + (c + 1) * cell, my + (r + 1) * cell], fill=(PALE_TE if inw else CARD), outline=(CYAN if inw else EDGE), width=(3 if inw else 1))
            d.text((mx - 120, my + r * cell + 16), f"token {r + 1}", font=font(24), fill=GREY)
        fx, ox = 650, 1040
        if step >= 1:
            d.rounded_rectangle([mx - 6, my + win * cell - 6, mx + 5 * cell + 6, my + (win + 3) * cell + 6], radius=10, outline=ORANGE, width=5)
            box(d, (fx, 290, fx + 270, 380), "filter w1\n3 x 5 = 15 weights", fill=PALE_OR, outline=ORANGE, size=26)
            arrow(d, (mx + 5 * cell + 14, my + (win + 1.5) * cell), (fx - 5, 335), ORANGE, 4, 14)
            d.text((ox - 10, my - 40), "out ch. 1", font=font(28, True), fill=PINK)
            for r in range(4):
                shown = (r < step) if step <= 2 else True
                d.rectangle([ox, my + r * cell, ox + cell, my + (r + 1) * cell], fill=(PALE_RE if shown else CARD), outline=(PINK if shown else EDGE), width=2)
                if shown: center_text(d, ox + cell / 2, my + r * cell + cell / 2, f"y{r + 1}", 24, PINK, True)
            cur = min(step, 4) - 1 if step <= 2 else 0
            arrow(d, (fx + 270, 335), (ox - 5, my + (win + 0.5) * cell), ORANGE, 4, 14)
        if step >= 4:
            ox2 = ox + 130
            d.text((ox2 - 10, my - 40), "out ch. 2", font=font(28, True), fill=GREEN)
            for r in range(4):
                d.rectangle([ox2, my + r * cell, ox2 + cell, my + (r + 1) * cell], fill=PALE_GR, outline=GREEN, width=2)
                center_text(d, ox2 + cell / 2, my + r * cell + cell / 2, f"y{r + 1}", 24, GREEN, True)
            box(d, (fx, 410, fx + 270, 480), "filter w2: another 15", fill=PALE_OR, outline=GREEN, size=26)
        if step >= 5:
            d.text((ox + 250, my + 100), "... K channels", font=font(30, True), fill=GREY)
        msgs = {0: "A window is a few neighbouring tokens. Here: 3 tokens, with all their channels.",
                1: "Window 1 = tokens 1 to 3 = 15 numbers. One filter = 15 weights. The dot product gives ONE number.",
                2: "Slide the window by one token: tokens 2 to 4. SAME 15 weights, a second number.",
                3: "All windows together: one output channel (4 numbers for 6 tokens).",
                4: "A second filter w2 (another 15 weights) gives a second output channel.",
                5: "K filters = K output channels. Stack the filters as rows: a matrix W with K rows and 15 columns."}
        caption_box(d, msgs[step], 860, 990, 32)
        if step >= 5:
            formula(im, (1560, 520), r"W:\ K\times 15", 70, "mm")
            text_block(d, (1330, 600), "a fully connected layer from 15 numbers to K numbers, applied on every window", 28, INK, maxw=520)
    return p

def p_outlen(step):
    def p(d, im):
        text_block(d, (100, 160), "N = 6 tokens, window M = 3. Where can the window start?", 36, INK, True)
        cw = 150
        x0 = 330
        y = 300
        for i in range(6):
            box(d, (x0 + i * cw + 6, y, x0 + (i + 1) * cw - 6, y + 80), str(i + 1), fill=CARD, outline=CYAN, size=40, bold=True, radius=12)
        for s in range(4):
            col = [CYAN, TEAL, GREEN, ORANGE][s]
            if step >= s + 1:
                yy = 430 + s * 70
                d.rounded_rectangle([x0 + s * cw + 6, yy, x0 + (s + 3) * cw - 6, yy + 50], radius=12, outline=col, width=5)
                d.text((x0 + 6 * cw + 20, yy + 5), f"window {s + 1}: tokens {s + 1} to {s + 3}", font=font(30), fill=col)
        if step >= 5:
            d.text((x0 + 6 * cw + 20, 430 + 4 * 70 + 5), "window 5 would need token 7: it does not exist", font=font(28), fill=RED)
            caption_box(d, "Windows 1, 2, 3, 4: 4 outputs = N - M + 1 = 6 - 3 + 1. Tokens 1 and 6 are never in the middle of a window.", 860, 990, 32)
    return p

def p_padding(step):
    def p(d, im):
        text_block(d, (100, 160), "Padding: add a zero token on each side, so edge tokens also get a full window.", 36, INK, True, maxw=1700)
        cw = 150
        n = 8 if step >= 1 else 6
        x0 = int((W - n * cw) / 2)
        y = 340
        vals = ["0", "1", "2", "0", "3", "1", "2", "0"] if step >= 1 else ["1", "2", "0", "3", "1", "2"]
        for i, v in enumerate(vals):
            pad = step >= 1 and i in (0, 7)
            box(d, (x0 + i * cw + 6, y, x0 + (i + 1) * cw - 6, y + 80), v, fill=(BG if pad else CARD), outline=(ORANGE if pad else CYAN), size=40, color=(ORANGE if pad else INK), bold=True, radius=12)
        if step >= 1:
            center_text(d, x0 + cw / 2, y - 40, "zero token", 26, ORANGE, True); center_text(d, x0 + 7.5 * cw, y - 40, "zero token", 26, ORANGE, True)
        if step >= 2:
            formula(im, (960, 560), r"(N+2)-M+1=N\ \mathrm{outputs}\ \ \ (M=3)", 60, "mm", maxw=1500)
            caption_box(d, "One zero token on each side and a window of 3: the output is as long as the input. 6 in, 6 out.", 760, 860, 32)
    return p

def p_stride(step):
    def p(d, im):
        text_block(d, (100, 160), "Stride S = how many tokens the window moves each time (until now S = 1).", 36, INK, True, maxw=1700)
        cw = 150
        x0 = 330
        y = 330
        for i in range(6):
            box(d, (x0 + i * cw + 6, y, x0 + (i + 1) * cw - 6, y + 80), str(i + 1), fill=CARD, outline=CYAN, size=40, bold=True, radius=12)
        starts = [0, 2]
        cols = [CYAN, GREEN]
        for k, s in enumerate(starts):
            if step >= k + 1:
                yy = 450 + k * 80
                d.rounded_rectangle([x0 + s * cw + 6, yy, x0 + (s + 3) * cw - 6, yy + 56], radius=12, outline=cols[k], width=5)
                d.text((x0 + 6 * cw + 20, yy + 8), f"window {k + 1}: starts at token {s + 1}", font=font(28), fill=cols[k])
        if step >= 3:
            d.text((x0 + 6 * cw + 20, 450 + 2 * 80 + 8), "next start: token 5, needs 5, 6, 7: no", font=font(28), fill=RED)
            caption_box(d, "Stride 2, no padding: windows start at tokens 1 and 3. Only 2 outputs, about half as many as with stride 1.", 800, 920, 32)
    return p

def p_bigsave(step):
    def p(d, im):
        text_block(d, (100, 160), "Our series: 1000 numbers per token, K = 1000 filters, window of 3 tokens.", 36, INK, True, maxw=1700)
        formula(im, (960, 330), r"\mathrm{one\ filter}:\ 3\times 1000=3000\ \mathrm{weights}", 62, "mm", maxw=1500)
        if step >= 1:
            formula(im, (960, 470), r"3000\times 1000=3\times 10^{6}\ \mathrm{weights}\ \ (+\,1000\ \mathrm{biases})", 62, "mm", maxw=1600)
        if step >= 2:
            box(d, (150, 590, 900, 760), "Fully connected layer on the whole series:\n10^12 weights (4 TB)", fill=PALE_RE, outline=RED, size=36)
            box(d, (1020, 590, 1770, 760), "Convolution layer:\n3 x 10^6 weights (12 MB), whatever the number of tokens", fill=PALE_GR, outline=GREEN, size=32)
        if step >= 3:
            caption_box(d, "300,000 times fewer weights, AND every window sees its neighbours. That is the convolution layer.", 840, 960, 34)
    return p

EX1 = [1, 2, 0, 3, 1, 2]

# ---------------- Exam workshop ----------------
EXQ = "2026 Moed A, Q5 (6 pts)"

def caption_box2(d, text, y0=880, y1=990, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def slab(d, x, y, w, h, depth, fill=PALE_TE, outline=CYAN, width=3):
    """A 3D block: front face (x, y, w, h) and a back face shifted up and right by the depth."""
    dx, dy = depth, depth * 0.6
    d.rectangle([x + dx, y - dy, x + w + dx, y + h - dy], fill=fill, outline=outline, width=width)
    d.line([(x, y), (x + dx, y - dy)], fill=outline, width=width)
    d.line([(x + w, y), (x + w + dx, y - dy)], fill=outline, width=width)
    d.line([(x + w, y + h), (x + w + dx, y + h - dy)], fill=outline, width=width)
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=width)

def stack(d, x, y, w, h, n, gap, fill=PALE_RE, outline=PINK):
    """n separate maps stacked one behind the other."""
    for i in reversed(range(n)):
        d.rectangle([x + i * gap, y - i * gap * 0.6, x + w + i * gap, y + h - i * gap * 0.6], fill=fill, outline=outline, width=3)

def grid(d, x0, y0, rows, cols, cell, fills=None, outline=EDGE, vals=None, size=34, colors=None, width=2):
    for r in range(rows):
        for c in range(cols):
            f = CARD
            if fills and (r, c) in fills: f = fills[(r, c)]
            d.rectangle([x0 + c * cell, y0 + r * cell, x0 + (c + 1) * cell, y0 + (r + 1) * cell], fill=f, outline=outline, width=width)
            if vals is not None:
                col = INK
                if colors and (r, c) in colors: col = colors[(r, c)]
                center_text(d, x0 + (c + 0.5) * cell, y0 + (r + 0.5) * cell, str(vals[r][c]), size, col, True)

# ---- images as tokens ----
IMG_COLORS = [PALE_TE, PALE_PU, PALE_OR, PALE_GR, PALE_RE]

def p_patches(step):
    def p(d, im):
        text_block(d, (100, 160), "An image is 2D: split it into patches, and each patch is a token.", 36, INK, True, maxw=1500)
        x0, y0, cell = 150, 280, 120
        fills = {}
        for r in range(4):
            for c in range(4):
                fills[(r, c)] = IMG_COLORS[(r * 3 + c * 2) % 5]
        grid(d, x0, y0, 4, 4, cell, fills, outline=EDGE)
        center_text(d, x0 + 2 * cell, y0 + 4 * cell + 35, "input image, cut into a 4 x 4 grid of patches", 28, GREY)
        if step >= 1:
            d.rounded_rectangle([x0 + 1 * cell, y0 + 1 * cell, x0 + 2 * cell, y0 + 2 * cell], radius=6, outline=ORANGE, width=7)
            arrow(d, (x0 + 4 * cell + 20, y0 + 1.5 * cell), (900, y0 + 1.5 * cell), ORANGE, 5, 16)
            box(d, (920, y0 + 20, 1800, y0 + 130), "one patch = one token\nfeatures = the colours of its pixels", fill=PALE_OR, outline=ORANGE, size=32)
        if step >= 2:
            center_text(d, 1360, y0 + 200, "the smallest patch is one pixel:", 34, INK, True)
            for i, (n, col, fc) in enumerate([("R", RED, PALE_RE), ("G", GREEN, PALE_GR), ("B", CYAN, PALE_TE)]):
                box(d, (1060 + i * 150, y0 + 250, 1190 + i * 150, y0 + 350), n, fill=fc, outline=col, size=48, color=col, bold=True)
            text_block(d, (980, y0 + 380), "a pixel = a token with 3 numbers = 3 channels (red, green, blue)", 34, INK, maxw=800)
        if step >= 3:
            caption_box2(d, "A token is a vector of channels, exactly as in the 1D case. Only the neighbours now sit left, right, above and below.", 880, 990, 32)
    return p

def p_ctx9(step):
    def p(d, im):
        text_block(d, (100, 160), "Context of token (i, j) = its 3 x 3 neighbours (M = 3): 9 tokens, centre included.", 36, INK, True, maxw=1700)
        x0, y0, cell = 160, 290, 150
        for r in range(3):
            for c in range(3):
                k = r * 3 + c + 1
                centre = (r == 1 and c == 1)
                fill = PALE_TE if centre else (PALE_PU if step >= 1 else CARD)
                d.rectangle([x0 + c * cell, y0 + r * cell, x0 + (c + 1) * cell, y0 + (r + 1) * cell], fill=fill, outline=(CYAN if centre else EDGE), width=(5 if centre else 2))
                if step >= 1:
                    d.text((x0 + c * cell + 10, y0 + r * cell + 8), str(k), font=font(30, True), fill=ORANGE)
                if centre:
                    center_text(d, x0 + (c + 0.5) * cell, y0 + (r + 0.5) * cell + 10, "f(i,j)", 34, CYAN, True)
        center_text(d, x0 + 1.5 * cell, y0 + 3 * cell + 40, "numbers show the order of concatenation", 26, GREY)
        if step >= 1:
            formula(im, (1230, 340), [(r"\mathbf{t}(i,j)=[\,f_{i-1,j-1},\,f_{i,j-1},\,f_{i+1,j-1},", INK)], 46, "mm", maxw=1300)
            formula(im, (1230, 420), [(r"f_{i-1,j},\,f_{i,j},\,f_{i+1,j},\,f_{i-1,j+1},\,f_{i,j+1},\,f_{i+1,j+1}\,]", INK)], 46, "mm", maxw=1300)
            text_block(d, (760, 470), "f = the C channels of one token. t has 9 x C numbers.", 32, GREY, maxw=1000)
        if step >= 2:
            formula(im, (1230, 600), r"f_{i,j}\leftarrow\max\left(0,\,W\,\mathbf{t}(i,j)+\mathbf{b}\right)", 54, "mm", maxw=1300)
            box(d, (760, 680, 1800, 800), "W has K rows and 9C columns: the new token has K channels. Same W at every (i, j).", fill=PALE_PU, outline=PURPLE, size=32)
        if step >= 3:
            caption_box2(d, "RGB image (C = 3): t has 27 numbers. With K = 16, W is 16 x 27 = 432 weights, plus 16 biases.", 880, 990, 34)
    return p

# ---- volumes: image, filter, activation maps ----
def p_vol(step):
    def p(d, im):
        text_block(d, (100, 160), "An image is a block: height 32, width 32, depth 3 (the 3 colour channels).", 34, INK, True, maxw=1500)
        ix, iy, iw = 130, 420, 340
        slab(d, ix, iy, iw, iw, 60, PALE_TE, CYAN)
        center_text(d, ix + iw / 2, iy + iw + 40, "32 x 32 x 3", 36, CYAN, True)
        if step >= 1:
            slab(d, ix + 10, iy + 10, 54, 54, 14, PALE_OR, ORANGE, 4)
            arrow(d, (ix + 100, iy - 40), (ix + 50, iy + 15), ORANGE, 4, 14)
            box(d, (ix + 110, 270, ix + 560, 350), "5 x 5 x 3 filter", fill=PALE_OR, outline=ORANGE, size=32, color=ORANGE, bold=True)
        if step >= 2:
            arrow(d, (ix + iw + 100, iy + 170), (760, iy + 150), ORANGE, 5, 16)
            slab(d, 800, iy + 20, 300, 300, 14, PALE_RE, PINK)
            center_text(d, 950, iy + 320 + 40, "28 x 28 x 1", 36, PINK, True)
            center_text(d, 950, iy + 320 + 80, "activation map", 28, GREY)
        if step >= 3:
            slab(d, ix + 90, iy + 120, 54, 54, 14, PALE_GR, GREEN, 4)
            box(d, (ix + 600, 270, ix + 1000, 350), "2nd filter", fill=PALE_GR, outline=GREEN, size=32, color=GREEN, bold=True)
            slab(d, 840, iy + 40, 300, 300, 14, PALE_GR, GREEN)
        if step >= 4:
            stack(d, 1360, iy + 40, 250, 250, 6, 22, PALE_RE, PINK)
            center_text(d, 1520, iy + 320 + 30, "28 x 28 x 6", 36, PINK, True)
            center_text(d, 1520, iy + 320 + 70, "a new 'image': 6 channels", 28, GREY)
            arrow(d, (1190, iy + 160), (1330, iy + 160), GREY, 4, 14)
        msgs = {0: "Each pixel is a token with 3 channels. The lecture (from the CS231n course) says depth where we say channels.",
                1: "A filter is a small block: 5 x 5 pixels wide, and it ALWAYS extends the full depth of its input (all 3 channels).",
                2: "Slide the filter over the image: at every position take one dot product. The result is a 28 x 28 map of numbers.",
                3: "A second filter (its own weights) gives a second activation map.",
                4: "K filters give K maps. Stack them: the output is a new image with K channels. Here K = 6."}
        caption_box2(d, msgs[step], 880, 990, 30)
    return p

def p_positions(step):
    def p(d, im):
        text_block(d, (100, 160), "How many positions? Look along ONE row of the image (32 pixels) and a filter 5 wide.", 36, INK, True, maxw=1700)
        n = 32
        cw = 50
        x0 = int((W - n * cw) / 2)
        y = 360
        for i in range(n):
            d.rectangle([x0 + i * cw, y, x0 + (i + 1) * cw, y + 60], fill=CARD, outline=EDGE, width=2)
        center_text(d, x0 + 16 * cw, y - 30, "32 pixels in the row", 28, GREY)
        if step >= 1:
            d.rounded_rectangle([x0, y - 10, x0 + 5 * cw, y + 70], radius=8, outline=ORANGE, width=6)
            center_text(d, x0 + 2.5 * cw, y + 120, "first position:\npixels 1 to 5", 28, ORANGE, True)
        if step >= 2:
            s = 27
            d.rounded_rectangle([x0 + s * cw, y - 10, x0 + (s + 5) * cw, y + 70], radius=8, outline=GREEN, width=6)
            center_text(d, x0 + (s + 2.5) * cw, y + 120, "last position:\npixels 28 to 32", 28, GREEN, True)
        if step >= 3:
            formula(im, (960, 640), r"\mathrm{positions\ per\ row}=32-5+1=28", 62, "mm", maxw=1400)
            formula(im, (960, 740), r"28\ \mathrm{per\ row}\times 28\ \mathrm{per\ column}=28\times 28\ \mathrm{map}", 56, "mm", maxw=1500)
            caption_box2(d, "No padding, stride 1: the map is a little smaller than the image, in each direction.", 860, 980, 34)
    return p

def p_stack(step):
    def p(d, im):
        text_block(d, (100, 160), "A ConvNet = conv layers, each followed by ReLU, one after another.", 36, INK, True, maxw=1700)
        slab(d, 120, 420, 300, 300, 40, PALE_TE, CYAN)
        center_text(d, 270, 780, "32 x 32 x 3", 34, CYAN, True)
        if step >= 1:
            arrow(d, (520, 570), (760, 570), ORANGE, 5, 16)
            center_text(d, 640, 490, "CONV + ReLU", 30, ORANGE, True)
            center_text(d, 640, 530, "6 filters 5x5x3", 28, GREY)
            slab(d, 800, 440, 262, 262, 80, PALE_RE, PINK)
            center_text(d, 931, 780, "28 x 28 x 6", 34, PINK, True)
        if step >= 2:
            box(d, (160, 840, 880, 930), "layer 1: 6 x (5x5x3 + 1) = 6 x 76 = 456", fill=PALE_OR, outline=ORANGE, size=34)
        if step >= 3:
            arrow(d, (1190, 570), (1360, 570), GREEN, 5, 16)
            center_text(d, 1275, 460, "CONV + ReLU", 30, GREEN, True)
            center_text(d, 1275, 500, "10 filters 5x5x6", 28, GREY)
            slab(d, 1400, 460, 225, 225, 130, PALE_GR, GREEN)
            center_text(d, 1540, 780, "24 x 24 x 10", 34, GREEN, True)
        if step >= 4:
            box(d, (940, 840, 1780, 930), "layer 2: 10 x (5x5x6 + 1) = 10 x 151 = 1510", fill=PALE_GR, outline=GREEN, size=34)
    return p

# ---- a tiny 2D convolution with numbers ----
X2 = [[1, 2, 0, 1], [3, 1, 2, 0], [0, 2, 1, 3], [1, 0, 2, 1]]

W2 = [[1, 0, -1], [1, 0, -1], [1, 0, -1]]

def conv2_out(x, w):
    n, m = len(x), len(w)
    o = n - m + 1
    return [[sum(x[r + i][c + j] * w[i][j] for i in range(m) for j in range(m)) for c in range(o)] for r in range(o)]

def p_conv2d(k, note=None):
    out = conv2_out(X2, W2)
    def p(d, im):
        text_block(d, (100, 160), "Tiny 2D convolution: a 4 x 4 image, one channel, a 3 x 3 filter, no padding, stride 1.", 34, INK, True, maxw=1700)
        x0, y0, cell = 120, 270, 100
        d.text((x0, y0 - 45), "input x (4 x 4)", font=font(30, True), fill=CYAN)
        grid(d, x0, y0, 4, 4, cell, None, CYAN, X2, 40)
        fx, fy, fc = 640, 270, 90
        d.text((fx, fy - 45), "filter w (3 x 3)", font=font(30, True), fill=ORANGE)
        grid(d, fx, fy, 3, 3, fc, {(r, c): PALE_OR for r in range(3) for c in range(3)}, ORANGE, W2, 38, None, 2)
        ox, oy, oc = 1060, 270, 120
        d.text((ox, oy - 45), "output y (2 x 2)", font=font(30, True), fill=PINK)
        fills = {}
        vals = [["?", "?"], ["?", "?"]]
        for idx in range(min(k, 4)):
            r, c = divmod(idx, 2)
            vals[r][c] = out[r][c]
            fills[(r, c)] = PALE_RE
        grid(d, ox, oy, 2, 2, oc, fills, PINK, vals, 40)
        if k >= 1:
            idx = min(k, 4) - 1
            r, c = divmod(idx, 2)
            d.rounded_rectangle([x0 + c * cell - 4, y0 + r * cell - 4, x0 + (c + 3) * cell + 4, y0 + (r + 3) * cell + 4], radius=8, outline=ORANGE, width=6)
            win = [X2[r + i][c + j] for i in range(3) for j in range(3)]
            wf = [W2[i][j] for i in range(3) for j in range(3)]
            terms = " + ".join(f"({a})({b})" for a, b in zip(win, wf))
            text_block(d, (100, 700), f"window {k}:  {terms}  =  {out[r][c]}", 32, INK, True, maxw=1700)
            d.rounded_rectangle([ox + c * oc, oy + r * oc, ox + (c + 1) * oc, oy + (r + 1) * oc], radius=6, outline=ORANGE, width=5)
        if note:
            caption_box2(d, note, 840, 980, 32)
    return p

# ======================================================================
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      "Welcome back to Introduction to Machine Learning. This is lecture seven, video sixteen, part a: convolutional networks. We see why fully connected layers break on large inputs, how tokens and a shared matrix fix it, the one-dimensional convolution, and then images. Along the way we solve the lecturer's Moed A question five. Part b covers pooling, receptive fields, VGG and trained networks.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "A neural network from week 6 takes an input vector. What if the input has a million numbers (a long recording, a big image)?",
        "A fully connected layer on a million numbers needs a million million weights.",
        "  Answer in this video: cut the input into tokens, look only at a token and its neighbours, and reuse the SAME weights everywhere. That is a convolution."]),
      "Here is today's question. A neural network from week six takes an input vector. What if the input has a million numbers, like a long recording or a big picture? A fully connected layer needs a million times a million weights. The answer: cut the input into tokens, look only at a token and its neighbours, and reuse the same weights everywhere. That is a convolution."),
    S(custom("Where we are", p_where(3)),
      "Where are we? Still deep learning, week seven. Video fifteen showed why very deep networks are hard to train and how residual connections help. This video is about huge inputs: handling them with few weights, first in one dimension, then for images. Our patient gets a break: we use price series and pictures."),
    S(bullets("What you need first (1/2): a fully connected layer", [
        "A layer maps a vector x with n numbers to a vector z with m numbers: z = W x + b.",
        "W is a matrix with m rows and n columns: m x n weights. b has m biases.",
        "Each output number is a dot product: multiply the weights of one row with x, entry by entry, and add.",
        "Example: row (1, 0, -1) and x = (4, 7, 2): 1x4 + 0x7 + (-1)x2 = 2."]),
      "What you need first. A fully connected layer maps a vector x with n numbers to a vector z with m numbers: z equals W x plus b. W has m rows and n columns, so m times n weights, and b has m biases. Each output is a dot product of one row of W with x. For example, the row one, zero, minus one, on x equals four, seven, two, gives four, plus zero, minus two: two.",
      chapter="What you need first"),
    S(bullets("What you need first (2/2): counting parameters and ReLU", [
        "Parameters = the numbers the network learns: all weights and biases.",
        "A layer from n to m numbers has m x n + m parameters.  Example: 3 to 2: 6 + 2 = 8.",
        "After the linear step we apply ReLU: max(0, z).",
        "The lecturer's exams ask you to COUNT parameters by hand, so this habit matters."]),
      "Second, counting parameters: the numbers the network learns, all weights and biases. A layer from n to m numbers has m times n plus m of them. From three numbers to two: six plus two, eight. After the linear step we apply the ReLU, the maximum of zero and z. The lecturer's exams ask you to count parameters by hand, so keep this habit."),
    S(custom("Fully connected layers do not scale", p_fc_big(0)),
      "Let's try the straightforward approach. Take a time series, say a stock price every second: ten to the six numbers, a million. We want a network that maps it to another series of the same length. Think of a library with a million books where every reader must talk to every book. Option one: keep the dimension, so every layer maps a million numbers to a million numbers.",
      chapter="Why FC fails"),
    S(custom("Fully connected layers do not scale", p_fc_big(1)),
      "The weight matrix W has a million rows and a million columns. That is ten to the twelve weights, a million million."),
    S(custom("Fully connected layers do not scale", p_fc_big(2)),
      "Each weight is a number stored in four bytes. So one layer takes four times ten to the twelve bytes, which is four terabytes."),
    S(custom("Fully connected layers do not scale", p_fc_big(3)),
      "Four terabytes for a single layer, when a good laptop has sixteen gigabytes. Very slow, and extreme memory."),
    S(custom("Fully connected layers do not scale", p_fc_big(4)),
      "On top of that, so many weights need an enormous number of training examples, otherwise the network overfits. Option one is out. What about the opposite?"),
    S(custom("Option 2: compress the dimension", p_compress(0)),
      "Option two: make the output much smaller than the input. For example, the first layer compresses by a factor of one thousand, from a million numbers to a thousand."),
    S(custom("Option 2: compress the dimension", p_compress(1)),
      "That needs a million times a thousand, ten to the nine weights. Large, but feasible."),
    S(custom("Option 2: compress the dimension", p_compress(2)),
      "But a linear layer with so much compression loses too much information. A thousand numbers cannot describe a million, so many different inputs get the same output and the network cannot separate them. That is underfitting: the network is not expressive enough."),
    S(custom("Option 2: compress the dimension", p_compress(3)),
      "Option one has too many weights, option two loses information. We need something smarter."),
]

SCENES += pause_question(
    "A fully connected layer maps 10^4 inputs to 10^4 outputs, with biases. How many parameters?",
    ["2 x 10^4", "10^8", "10^8 + 10^4", "10^12"], 2,
    "Weights: 10^4 x 10^4 = 10^8. Biases: 10^4. Total 10^8 + 10^4.",
    "Pause and think. A fully connected layer maps ten to the four inputs to ten to the four outputs, with biases. How many parameters? Two times ten to the four; ten to the eight; ten to the eight plus ten to the four; or ten to the twelve?",
    "The answer is C. The weight matrix has ten to the four times ten to the four, which is ten to the eight weights, plus ten to the four biases. Notice how fast it grows: ten thousand numbers already give a hundred million weights. A million numbers gives ten to the twelve.")

SCENES += [
    S(custom("A better approach: tokenize the input", p_tokens(0)),
      "The fix starts with a simple observation: do not treat the whole input as one vector. You read a book word by word, not all at once. Here is our time series, say prices over time.",
      chapter="Tokens and context"),
    S(custom("A better approach: tokenize the input", p_tokens(1)),
      "Split it into pieces, called tokens. For example, one token for each minute. A token is a small piece of the input."),
    S(custom("A better approach: tokenize the input", p_tokens(2)),
      "The features of a token are, for example, the list of prices in that minute. We call this vector x one, x two, and so on."),
    S(custom("A better approach: tokenize the input", p_tokens(3)),
      "In our example, ten to the six values are one thousand tokens, with one thousand values per token. The size of a token is our choice."),
    S(custom("Run a small FC network on each token", p_pertoken(0)),
      "Now, instead of one gigantic layer, apply the same small fully connected layer to every token separately: z i equals W times x i. The matrix W is the same for every token."),
    S(custom("Run a small FC network on each token", p_pertoken(1)),
      "W maps one thousand numbers to one thousand numbers: ten to the six weights. And we do it for one thousand tokens, which means ten to the nine multiplications. Ten to the six weights instead of ten to the twelve. That is a huge saving, and fewer parameters also means less overfitting."),
    S(bullets("The problem with independent tokens", [
        "Each output z_i depends ONLY on its own token x_i.",
        "But the minute before and the minute after may matter (a trend, a sound that continues).",
        "The network cannot model any correlation across tokens.",
        "Not every problem has this structure: for a house (rooms, area, ...) there is no order, so look at all features together. For audio or images, parts make sense if you also look at their surroundings."]),
      "But there is a problem. Each output z i depends only on its own token. The minute before and after may matter, like a trend in the prices, or a sound that continues across the boundary. With independent tokens, the network cannot model relations between neighbours. This idea does not fit every problem: for a house, with rooms, area and so on, there is no order, so you look at all the features together. For audio or images, we can process parts, if we also look at their surroundings."),
    S(bullets("Adding context: the recipe", [
        "For each token i:",
        "  1. retrieve the other tokens relevant to token i (its context),",
        "  2. aggregate the context information,",
        "  3. add the information of the original token i,",
        "  4. run a fully connected network on the joint feature.",
        "Today: context = the neighbours, combine = concatenate (write one after the other)."]),
      "So we add context. For each token i, we do four things. One: retrieve the other tokens relevant to token i, its context. Two: aggregate the context information. Three: add the information of the original token. Four: run a fully connected network on this joint feature. In this lecture, the context is the neighbours, combined by concatenation: writing the vectors one after the other. Other choices come in later lectures."),
    S(custom("Local context", p_window(0)),
      "Here is the picture. Seven tokens. Why neighbours? The nearest tokens are the most relevant, like the sentences just before and after the one you are reading."),
    S(custom("Local context", p_window(1)),
      "To process token four, we take it together with g tokens on each side. With g equal to one, that is token three, token four and token five. The window has M equals two g plus one tokens: here three."),
    S(custom("Local context", p_window(2)),
      "We concatenate the three vectors into one longer vector, and apply the matrix W. If each token has one thousand numbers, the concatenation has three thousand numbers, and W maps three thousand numbers to one thousand."),
    S(custom("Local context", p_window(3)),
      "In general, the hat on x i is the concatenation of x i minus g up to x i plus g, and z i equals W times x hat i. The same W is used for every i. This is already a convolution layer."),
    S(custom("Worked example: three neighbours, one W", p_conv_numbers(EX1, [1, 0, -1], 0, 1, 0)),
      "Let's compute a tiny example from the lecture. Six tokens, each just one number: x equals one, two, zero, three, one, two. The shared weights are W equals one, zero, minus one: three weights, one for each token in the window. "
      "We slide the window along, and at each position compute a dot product."),
    S(custom("Worked example: three neighbours, one W", p_conv_numbers(EX1, [1, 0, -1], 0, 1, 1)),
      "Window one is centred on token two: it holds one, two, zero. One times one, plus zero times two, plus minus one times zero, equals one. So z two is one."),
    S(custom("Worked example: three neighbours, one W", p_conv_numbers(EX1, [1, 0, -1], 0, 1, 2)),
      "Slide by one token. The window holds two, zero, three. Two times one, plus zero, plus minus three, is minus one."),
    S(custom("Worked example: three neighbours, one W", p_conv_numbers(EX1, [1, 0, -1], 0, 1, 3)),
      "Next: zero, three, one. Zero plus zero minus one is minus one."),
    S(custom("Worked example: three neighbours, one W", p_conv_numbers(EX1, [1, 0, -1], 0, 1, 4, "Output: 1, -1, -1, 1. Tokens 1 and 6 have a missing neighbour (no output). Same W at every position.")),
      "And the last window: three, one, two. Three times one, minus two, is one. The output is one, minus one, minus one, one. Tokens one and six miss a neighbour, so they get no output for now. The weights one, zero, minus one compute the left neighbour minus the right neighbour: a difference detector. Strictly, this operation is cross-correlation, because the filter is not flipped; deep learning calls it convolution anyway. We follow the lecture and the exam: no flip."),
    S(slide_image(L7, 28, "Rows = tokens. Columns = channels: the 5 numbers of one token.", "Tokens as a matrix"),
      "Now the fully general version. A token usually has several numbers, called channels. In the lecture, each token has five channels, for example five measurements at one moment. We arrange the input as a matrix: a row for every token, a column for every channel. The first five numbers are token one, the next five are token two, and so on.",
      chapter="The convolution layer"),
    S(custom("A convolution layer: one filter", p_channels(0)),
      "Here is the matrix, with six tokens and five channels. Remember: channels are the numbers inside one token. The window will contain several tokens, with all their channels."),
    S(custom("A convolution layer: one filter", p_channels(1)),
      "Window one is tokens one to three. That is three tokens times five channels, fifteen numbers. A filter is a vector of fifteen weights, one for each of these numbers. "
      "The dot product of the filter with the window gives one number, the first cell of the output."),
    S(custom("A convolution layer: one filter", p_channels(2)),
      "Move the window by one token: tokens two to four. The filter is the same, with the same fifteen weights. It gives the second output number."),
    S(custom("A convolution layer: one filter", p_channels(3)),
      "Do this for all windows: one number per window, here four numbers. Together they form one output channel."),
    S(custom("A convolution layer: one filter", p_channels(4)),
      "A second filter, with its own fifteen weights, gives a second output channel. Each filter can detect a different pattern."),
    S(custom("A convolution layer: one filter", p_channels(5)),
      "With K filters, we get K output channels, and stacking the K filters as rows gives a matrix W with K rows and fifteen columns. This is exactly a fully connected layer from fifteen numbers to K numbers, applied on every window. "
      "The same W on every window means fifteen K weights, whatever the number of tokens."),
]

SCENES += derivation_steps("Output length: how many windows?", [
    (r"N\ \mathrm{tokens},\ \mathrm{window}\ M", "N tokens in a row; the window covers M tokens; no padding, stride 1",
     "How many output positions are there? Let's derive it. We have N tokens, and a window of M tokens, with no padding and stride one."),
    (r"\mathrm{first\ window\ starts\ at\ token\ }1,\ \mathrm{last\ at\ token\ }N-M+1", "the last window must still fit: it covers tokens N-M+1 up to N",
     "The first window starts at token one. The last window must still fit inside the input: it covers tokens N minus M plus one, up to N. So the start positions are one, two, up to N minus M plus one."),
    (r"\#\mathrm{outputs}=N-M+1", "count the start positions 1, 2, ..., N-M+1",
     "There are N minus M plus one start positions, so N minus M plus one outputs. Check with the example: six minus three plus one is four outputs, as we found. With a window of three, that is N minus two."),
], legend=[(r"N", "number of input tokens"), (r"M", "window size (tokens)"), (r"K", "number of filters (output channels)")], size=60)

SCENES += [
    S(custom("Counting the windows", p_outlen(1)),
      "Here it is as a picture. Six tokens, window of three. Window one covers tokens one to three."),
    S(custom("Counting the windows", p_outlen(2)), "Window two: tokens two to four."),
    S(custom("Counting the windows", p_outlen(3)), "Window three: tokens three to five."),
    S(custom("Counting the windows", p_outlen(4)), "Window four: tokens four to six."),
    S(custom("Counting the windows", p_outlen(5)),
      "A fifth window would need token seven, which does not exist. So four outputs: N minus M plus one. Notice that we lost two tokens: the output is shorter than the input. Can we avoid that?"),
    S(custom("Padding", p_padding(0)),
      "Yes, with padding. Without it, the first and last tokens never sit in the middle of a window. Our example input is again one, two, zero, three, one, two."),
    S(custom("Padding", p_padding(1)),
      "Padding means adding a zero token on each side. Think of a frame around a picture. On the lecture slide, the five zeros you see for five channels are one zero token, not five tokens."),
    S(custom("Padding", p_padding(2)),
      "Now the input has N plus two tokens, and the output has N plus two minus M plus one, which for M equals three is N. The output is as long as the input."),
    S(slide_image(L7, 40, "Stride: how many tokens the window moves (until now: 1).", "Lecture slide: stride 2"),
      "Another setting is the stride: how many tokens the window moves each time. Until now it was one. Think of walking in steps: a stride of two means taking two tiles at a time. Here is the lecture's slide."),
    S(custom("Stride 2", p_stride(1)),
      "With stride two, the first window starts at token one."),
    S(custom("Stride 2", p_stride(2)),
      "The next starts at token three, because we moved two tokens."),
    S(custom("Stride 2", p_stride(3)),
      "Then token five, but a window starting there needs tokens five, six and seven, and there is no seventh token. So only two outputs, about half as many as with stride one. Stride is used to shrink the output."),
]

SCENES += derivation_steps("The output-size formula, step by step", [
    (r"N+2P", "P zero tokens on each side: the padded input has N + 2P tokens",
     "Now let's put padding and stride together, and derive the general formula. We pad with P zero tokens on each side, so the padded input has N plus two P tokens."),
    (r"\mathrm{last\ possible\ start}:\ (N+2P)-M+1", "the last window must fit in the padded input; the first start is token 1",
     "The windows can start at token one, up to the last place where the window still fits: N plus two P minus M plus one."),
    (r"\mathrm{starts}:\ 1,\ 1+S,\ 1+2S,\ \dots,\ 1+kS", "with stride S we jump S tokens each time; the k-th jump starts at 1 + kS",
     "With stride S, we do not use every start, only one, one plus S, one plus two S, and so on, one plus k S for k equals zero, one, two."),
    (r"1+kS\ \leq\ N+2P-M+1\ \Longleftrightarrow\ k\ \leq\ \frac{N+2P-M}{S}", "subtract 1 from both sides and divide by S: the largest allowed k is the floor",
     "We need one plus k S to be at most N plus two P minus M plus one. Subtract one from both sides, divide by S, and we get k at most N plus two P minus M, over S. Since k is a whole number, the largest allowed k is the integer part, the floor, of that fraction."),
    (r"\#\mathrm{outputs}=\left\lfloor\frac{N+2P-M}{S}\right\rfloor+1", "k runs from 0 to the floor, so we add 1 to count k = 0",
     "The values of k run from zero up to that floor, so there are floor plus one windows. This is the formula from the slide. "
     "Important for the exam: The lecturer uses this formula in Moed A and in Moed B, in the form n plus two P minus K, over S, plus one, where K is the kernel size."),
], legend=[(r"N", "input tokens"), (r"M", "window (kernel) size"), (r"P", "zero tokens on each side"), (r"S", "stride"), (r"\lfloor\cdot\rfloor", "round down")], size=58,
   exam="2026 Moed A Q5 and Moed B Q8: output size")

SCENES += derivation_steps("Plug in numbers: all three examples", [
    (r"N=6,\ M=3,\ P=0,\ S=1:\ \ \lfloor 3/1\rfloor+1=4", "no padding, stride 1: 4 outputs (1, -1, -1, 1)",
     "Check the formula on the lecture's examples, with N equal six and M equal three. No padding, stride one: floor of three over one is three, plus one is four outputs. That matches."),
    (r"N=6,\ M=3,\ P=1,\ S=1:\ \ \lfloor 5/1\rfloor+1=6", "a zero on each side: 6 outputs (-2, 1, -1, -1, 1, 1)",
     "One zero on each side: six plus two minus three is five, plus one is six outputs. The first window is zero, one, two: one times zero, plus zero times one, plus minus one times two, is minus two. The outputs are minus two, one, minus one, minus one, one, one."),
    (r"N=6,\ M=3,\ P=0,\ S=2:\ \ \lfloor 3/2\rfloor+1=2", "stride 2: floor(1.5) = 1, so 2 outputs (1, -1)",
     "Stride two, no padding: three over two is one and a half, rounded down to one, plus one is two outputs. They are the windows starting at tokens one and three: one, and minus one."),
], legend=[(r"N", "input tokens"), (r"M", "window size"), (r"P", "zeros per side"), (r"S", "stride")], size=60)

SCENES += [
    S(slide_image(L7, 43, "The three variants on the same input and filter (1, 0, -1).", "Lecture slide: padding and stride"),
      "Here is the lecture's own slide with exactly these three variants of the example. Compare it with what we computed."),
]

SCENES += derivation_steps("Counting conv-layer parameters", [
    (r"\mathrm{one\ filter}:\ M\cdot C\ \mathrm{weights}", "a filter covers M tokens with C channels each, so M x C weights",
     "Now the parameter count. A filter covers M tokens, each with C channels. So one filter has M times C weights. In the lecture example, three tokens times five channels, fifteen weights."),
    (r"\mathrm{plus\ one\ bias:}\ M\cdot C+1", "each filter also has a bias b added to its output",
     "Add one bias for each filter, because the output of a window is W x hat plus b, followed by a ReLU like in any fully connected layer. So M C plus one per filter."),
    (r"\#\mathrm{parameters}=K\,(M\,C+1)", "K filters; the number does NOT depend on the number of tokens N",
     "With K filters, the total is K times M C plus one. In the lecture example, fifteen K plus K. Notice what is missing: the number of tokens N. We reuse the same weights on every window, so the layer works on any input length. This is called weight sharing."),
    (r"M=3,\ C=1000,\ K=1000:\ \ 3\cdot1000\cdot1000=3\times10^{6}\ (+1000)", "the lecture's series: 3 million weights, not 10^12",
     "For the lecture's series: window of three tokens, one thousand channels, one thousand filters. Three times one thousand times one thousand is three million weights, plus one thousand biases. Compare with ten to the twelve for the fully connected layer."),
], legend=[(r"M", "window size (tokens)"), (r"C", "input channels per token"), (r"K", "number of filters = output channels"), (r"+1", "one bias per filter")], size=58,
   exam="2026 Moed A Q5(b) and Moed B Q8(b): count parameters")

SCENES += [
    S(custom("From 10^12 to 3 million", p_bigsave(2)),
      "Compare with our huge series. A filter has three tokens times one thousand channels, three thousand weights, and one thousand filters give three million weights, plus one thousand biases. Instead of ten to the twelve weights, four terabytes, that is about twelve megabytes, and it does not depend on how many tokens we feed in."),
    S(custom("From 10^12 to 3 million", p_bigsave(3)),
      "That is three hundred thousand times fewer weights, and every output still sees its neighbours. Any linear layer in a network can be replaced by a convolution layer like this one."),
]

SCENES += pause_question(
    "A conv layer has input channels C = 5, window M = 3 tokens, K = 10 filters, with biases. How many parameters?",
    ["150", "160", "50", "165"], 1,
    "Per filter: 3 x 5 = 15 weights + 1 bias = 16. Times 10 filters = 160.",
    "Pause and think. A convolution layer has C equals five input channels, a window of M equals three tokens, and K equals ten filters, with biases. How many parameters? A hundred and fifty; a hundred and sixty; fifty; or a hundred and sixty-five?",
    "The answer is B. Each filter has three times five, fifteen weights, plus one bias, sixteen. Ten filters give a hundred and sixty. Choice A forgot the biases. And the number of tokens in the input does not matter.")

SCENES += [
    S(slide_image(EXA, 8, "2026 Moed A, Question 5 (6 points): 1D convolution and parameter count.", "Exam workshop: Moed A, Question 5", crop=(0.03, 0.35, 0.97, 0.76), zoom_box=(120, 200, W - 120, 1010)),
      "Time for the exam workshop: The lecturer's twenty twenty-six Moed A, question five, six points. Important for the exam: it is exactly what we just learned. Part a: the input is x equals two, zero, three, one, four. The filter is w equals one, minus one: kernel size two, stride one, padding zero, no bias. Compute the output, showing the steps for each element. Part b: a one-dimensional layer with D equals sixty-four input channels, M equals twenty filters, kernel size K equals five, and a single bias per filter. How many parameters in total?",
      chapter="Exam workshop: Moed A Q5", exam=EXQ),
    S(bullets("Exam workshop: plan before you write", [
        "Careful with the letters: in the lecture M = window and K = filters. In THIS exam K = kernel size, M = number of filters, D = input channels.",
        "(a) Output length first: floor((5 + 0 - 2) / 1) + 1 = 4. Then four dot products.",
        "(b) One filter: kernel size x input channels = 5 x 64 weights, plus 1 bias. Multiply by the number of filters.",
        "State your assumptions (padding, bias): the graders accept a clearly stated convention."]),
      "First, the plan. Careful with the letters: in the lecture, M is the window and K the number of filters, but in this exam K is the kernel size, M the number of filters, and D the input channels. Always read the definition. For part a, find the output length first: five plus zero minus two, over one, plus one, equals four, then four dot products. For part b, a filter has kernel size times input channels weights plus one bias, times the number of filters. State your assumptions: the official answer accepts other clearly stated conventions."),
    S(custom("Exam A-Q5(a): window 1", p_conv_numbers([2, 0, 3, 1, 4], [1, -1], 0, 1, 1)),
      "Part a, window one: the input entries two and zero. Two times one, plus zero times minus one, equals two. So y one is two."),
    S(custom("Exam A-Q5(a): window 2", p_conv_numbers([2, 0, 3, 1, 4], [1, -1], 0, 1, 2)),
      "Window two: zero and three. Zero times one, plus three times minus one, equals minus three."),
    S(custom("Exam A-Q5(a): window 3", p_conv_numbers([2, 0, 3, 1, 4], [1, -1], 0, 1, 3)),
      "Window three: three and one. Three minus one equals two."),
    S(custom("Exam A-Q5(a): window 4", p_conv_numbers([2, 0, 3, 1, 4], [1, -1], 0, 1, 4, "Official answer: y = [2, -3, 2, -3]. Also accepted: zero padding on both sides, length 6: [-2, 2, -3, 2, -3, 4].")),
      "Window four: one and four. One minus four equals minus three. The answer is y equals two, minus three, two, minus three. "
      "The official solution also accepts the padded version: with zero padding on both sides the length is six, and the output is minus two, two, minus three, two, minus three, four. Check: the first window is zero, two, so zero times one minus two is minus two, and the last is four, zero, giving four."),
]

SCENES += derivation_steps("Exam A-Q5(b): count the parameters", [
    (r"\mathrm{weights\ per\ filter}=K\times D=5\times 64=320", "a filter has a separate kernel of size 5 for each of the 64 input channels",
     "Part b. Each filter looks at all the input channels, and learns a separate kernel for each channel. So one filter has kernel size five, times sixty-four channels, equal to three hundred and twenty weights."),
    (r"\mathrm{plus\ one\ bias}:\ 320+1=321", "the exam says each filter has a single bias",
     "Add the single bias of the filter: three hundred and twenty-one parameters per filter."),
    (r"321\times M=321\times 20=6420", "multiply by the number of filters M = 20",
     "Multiply by the twenty filters: three hundred and twenty-one times twenty is six thousand four hundred and twenty. That is the official answer. "
     "Check it another way: five times sixty-four times twenty is six thousand four hundred weights, plus twenty biases, gives six thousand four hundred and twenty."),
    (r"\mathrm{alternative}:\ (320+64)\times 20=7680", "also accepted: one bias per input channel inside each filter (64 biases)",
     "The official answer also accepts a bias for every input channel inside each filter: three hundred and twenty plus sixty-four is three hundred and eighty-four, times twenty is seven thousand six hundred and eighty. "
     "Either way, the number of parameters does not depend on the length of the input. That is weight sharing."),
], legend=[(r"K", "kernel size (exam: 5)"), (r"D", "input channels (exam: 64)"), (r"M", "number of filters (exam: 20)")], size=58,
   exam="2026 Moed A, Q5(b): 6420 parameters")

SCENES += [
    S(slide_image(L7, 44, "Slide 44: tokenize an image into patches. The smallest patch is one pixel.", "Dealing with 2D data"),
      "Here is the lecture's slide. Images are two-dimensional, but the idea is the same as before. We tokenize the image: we split it into patches. "
      "On the slide, an apple picture is cut into a four by four grid of patches. The smallest possible patch is a single pixel, and a pixel has three colours, which are three channels.",
      chapter="From lines to images"),
    S(custom("Images as tokens", p_patches(0)),
      "Think of a picture as a mosaic of small tiles. Here an image is cut into a four by four grid of patches. Earlier, our tokens sat in a row, so each token had a left and a right neighbour."),
    S(custom("Images as tokens", p_patches(1)),
      "Each patch is one token, and its features are the colours of its pixels. For example, if you cut a four hundred by four hundred image into patches of one hundred by one hundred pixels, you get sixteen tokens."),
    S(custom("Images as tokens", p_patches(2)),
      "The smallest patch is a single pixel. It has three numbers: how much red, green and blue. So a pixel is a token with three channels. Convolutional networks usually work with pixels as tokens."),
    S(custom("Images as tokens", p_patches(3)),
      "Same as before, a token is a vector of channels. What is new: in an image, a token has neighbours on four sides, left, right, above and below. So the context becomes two-dimensional."),
    S(custom("2D context: a 3 x 3 window", p_ctx9(0)),
      "So what is the context of a token? The nearest tokens: its neighbours in all directions. With a window size M equal to three, we take the three by three block around the token. That is nine tokens, including the token itself.",
      ),
    S(custom("2D context: a 3 x 3 window", p_ctx9(1)),
      "Just like in one dimension, we concatenate them, writing the vectors one after the other. The lecture uses the order of the numbers one to nine in the picture. Here f is the C channels of one token, and t of i, j is the long vector of all nine. Note the lecture's index i runs horizontally and j vertically, the opposite of the matrix convention."),
    S(custom("2D context: a 3 x 3 window", p_ctx9(2)),
      "Then, for each token, we run a fully connected layer on this long vector: the new token is the maximum of zero and W times t plus b. W has K rows and nine C columns, and the new token has K channels. The same W is used at every position. This is a two-dimensional convolution layer."),
    S(custom("2D context: a 3 x 3 window", p_ctx9(3)),
      "Plug in numbers. For a colour image, C is three, so t has twenty-seven numbers. With K equal to sixteen new channels, W is sixteen by twenty-seven, which is four hundred and thirty-two weights, plus sixteen biases. Remember the number twenty-seven: it comes back in the exam."),
    S(slide_image(L7, 45, "Slide 45: the 2D convolution layer. W is K x 9C; each new token has K channels.", "Lecture slide: 2D convolutional layers"),
      "Here is the lecture's slide: the same formula. Concatenate the nine neighbours, multiply by W, add the bias, apply the ReLU. Splitting the image into separate, non-overlapping patches is a special case: a convolution whose stride equals the patch size. The stride can be one, or anything else."),
    S(slide_image(L7, 46, "Slide 46 (CS231n): 32 x 32 x 3 image, to preserve spatial structure.", "Lecture slide: a 32 x 32 x 3 image"),
      "Now the same layer from a second point of view: a filter sliding over the image. This slide comes from the Stanford course CS231n. A colour image is thirty-two pixels high, thirty-two wide, and three deep. CS231n says depth; we say channels: the three colour numbers of a pixel. Each pixel is a token with three channels.",
      chapter="Filters and activation maps"),
    S(custom("A 5 x 5 x 3 filter", p_vol(0)),
      "Here is the image as a block. Height thirty-two, width thirty-two, depth three. Imagine a stack of three coloured sheets, one for red, one for green, one for blue."),
    S(custom("A 5 x 5 x 3 filter", p_vol(1)),
      "Now take a small filter. It is five pixels high, five wide, and as deep as the image: three. Filters always extend the full depth of the input. Same as in one dimension, where the window took all the channels of its tokens."),
    S(bullets("How many weights in this filter?", [
        "The filter covers 5 x 5 = 25 pixels (tokens).",
        "Every pixel has 3 channels, and the filter has a weight for each.",
        "5 x 5 x 3 = 75 weights: ONE row of the matrix W.",
        "In 1D: 3 tokens x 5 channels = 15 weights. In 2D the window is a square."]),
      "How many weights does this filter have? It covers five by five, twenty-five pixels, and each pixel has three channels with a weight each. So five times five times three is seventy-five weights: one row of the matrix W. In one dimension, a window of three tokens with five channels had fifteen weights. Now the window is a square."),
    S(bullets("One number per window", [
        "Put the filter on a 5 x 5 x 3 chunk of the image.",
        "Multiply entry by entry and add: a 75-dimensional dot product.",
        "Add the bias b. The result is ONE number:  w^T x + b.",
        "Then slide the filter to the next position, with the SAME 75 weights."]),
      "Put the filter on a chunk of the image of size five by five by three. Multiply entry by entry, and add everything: that is a seventy-five dimensional dot product. Add the bias b. "
      "The result is one single number, w transpose x plus b. Then slide the filter to the next position, with the same seventy-five weights."),
    S(custom("Tiny 2D convolution with numbers", p_conv2d(0)),
      "Let's do this with small numbers. This example is not on the slide: I added it to show the mechanics. A four by four image with one channel, and a three by three filter with ones, zeros and minus ones in columns. It compares the left column of a window with the right column, so it detects a vertical edge. No padding, stride one."),
    S(custom("Tiny 2D convolution with numbers", p_conv2d(1)),
      "Window one is the top-left three by three block. Multiply each pixel by the weight above it, and add. The left column is one, three, zero, which adds to four. The right column is zero, two, one, which adds to three, with a minus sign. Four minus three is one."),
    S(custom("Tiny 2D convolution with numbers", p_conv2d(2)),
      "Slide one step to the right. The block now holds two, zero, one; one, two, zero; two, one, three. The left column adds to five, the right column to four. Five minus four is one."),
    S(custom("Tiny 2D convolution with numbers", p_conv2d(3)),
      "Now go down one row and back to the left. Left column three, zero, one gives four. Right column two, one, two gives five. Four minus five is minus one."),
    S(custom("Tiny 2D convolution with numbers", p_conv2d(4, "Output 2 x 2 = [[1, 1], [-1, -1]]. 4 - 3 + 1 = 2 positions per direction.")),
      "And the last window, one step to the right again. Left column one, two, zero gives three. Right column zero, three, one gives four. Three minus four is minus one. The output is a two by two matrix: one, one, minus one, minus one. Four minus three plus one is two positions in each direction. Same filter at every position, no flip."),
    S(slide_image(L7, 50, "Slide 50: slide the filter over all spatial locations: a 28 x 28 x 1 activation map.", "Lecture slide: the activation map"),
      "Now back to the colour image. We slide the five by five by three filter over all spatial locations, and compute one dot product at each. The result, on the slide, is a twenty-eight by twenty-eight map of numbers, called an activation map. "
      "An activation map is one output channel. Where does twenty-eight come from?"),
    S(custom("Where does 28 come from?", p_positions(0)),
      "Look along one row of the image: thirty-two pixels. A filter five pixels wide slides along it."),
    S(custom("Where does 28 come from?", p_positions(1)),
      "The first position covers pixels one to five."),
    S(custom("Where does 28 come from?", p_positions(2)),
      "The last position that still fits covers pixels twenty-eight to thirty-two. So the filter starts at pixels one, two, up to twenty-eight."),
    S(custom("Where does 28 come from?", p_positions(3)),
      "That is thirty-two minus five plus one, twenty-eight positions per row. The same holds for the columns, so the map is twenty-eight by twenty-eight. This is exactly the one-dimensional formula from before, applied to each direction separately."),
]

SCENES += derivation_steps("2D output size, step by step", [
    (r"\mathrm{height}:\ \left\lfloor\frac{H+2P-K}{S}\right\rfloor+1", "the 1D formula from before, applied to the rows: H pixels high, kernel K, padding P per side, stride S",
     "Let's write the output size for images. The rows behave exactly like the one-dimensional case. With H pixels of height, a kernel of size K, P zeros on each side, and stride S, the number of positions is the floor of H plus two P minus K, over S, plus one. "
     "Note the letters: in this video I use the letters of the lecturer's exam, K for the kernel size."),
    (r"\mathrm{width}:\ \left\lfloor\frac{W+2P-K}{S}\right\rfloor+1", "the columns follow the same rule independently",
     "The columns follow the same rule, independently: the same formula with the width W. With a square image and a square kernel, the two numbers are equal."),
    (r"H=W=32,\ K=5,\ P=0,\ S=1:\ \ \lfloor 27/1\rfloor+1=28", "no padding, stride 1: the lecture's 28 x 28 map",
     "Check with the lecture. Thirty-two plus zero minus five is twenty-seven, over one, plus one: twenty-eight. The map is twenty-eight by twenty-eight."),
    (r"H=W=32,\ K=5,\ P=2,\ S=1:\ \ \lfloor 31/1\rfloor+1=32", "padding 2 keeps the size: with K = 5, P = 2 on each side; in general P = (K - 1)/2",
     "And if we pad with two zeros on each side: thirty-two plus four minus five is thirty-one, plus one is thirty-two. The size is kept. In general, for an odd kernel size K and stride one, padding K minus one over two keeps the size: one for a three by three kernel, two for five by five."),
], legend=[(r"H,\ W", "image height and width (pixels)"), (r"K", "kernel size (K x K)"), (r"P", "zero pixels added on each side"), (r"S", "stride"), (r"\lfloor\cdot\rfloor", "round down")], size=56,
   exam="2026 Moed B Q8(a): output size")

SCENES += [
    S(slide_image(L7, 51, "Slide 51: a second 5 x 5 x 3 filter gives a second 28 x 28 activation map.", "Lecture slide: a second filter"),
      "A second filter, drawn in green on the slide, has its own seventy-five weights. It gives a second twenty-eight by twenty-eight activation map. "
      "Using a second filter means using a second row of W. Each filter can detect a different pattern: one an edge, another a colour, and so on."),
    S(custom("Six filters, six maps", p_vol(3)),
      "Here are our two filters and their two maps, stacked one behind the other."),
    S(custom("Six filters, six maps", p_vol(4)),
      "With six filters, we get six activation maps. Stack them, and we obtain a new image of size twenty-eight by twenty-eight by six. Six channels. This new image is the input to the next layer."),
    S(slide_image(L7, 52, "Slide 52: 6 filters of size 5 x 5 give a 28 x 28 x 6 'image'.", "Lecture slide: six filters"),
      "Here is the lecture's slide. Six filters of size five by five give six activation maps, which we stack into a new image of twenty-eight by twenty-eight by six."),
]

SCENES += derivation_steps("Counting parameters of a 2D conv layer", [
    (r"\mathrm{one\ filter}:\ K\times K\times C\ \mathrm{weights}", "it covers K x K pixels and ALL C input channels",
     "Now the parameter count, which the lecturer asks in both exams. One filter covers K by K pixels, and all C input channels. So it has K times K times C weights. For the lecture's filter: five times five times three is seventy-five."),
    (r"\mathrm{plus\ one\ bias:}\ K^2C+1", "each filter has a single bias, added to its output",
     "Each filter also has one bias, added to its dot product. So K squared C plus one per filter: seventy-six for the lecture's filter."),
    (r"\#\mathrm{parameters}=M\,(K^2C+1)", "M filters = M output channels; independent of the image size",
     "With M filters, the total is M times K squared C plus one. Notice that the image height and width are not in the formula. The same filters are used at every position: weight sharing, as in one dimension."),
    (r"M=6,\ K=5,\ C=3:\ \ 6\times(75+1)=456", "the lecture's layer: 450 weights + 6 biases = 456",
     "For the lecture: six filters, kernel five, three input channels. Six times seventy-five plus one, is six times seventy-six, four hundred and fifty-six parameters: four hundred and fifty weights and six biases."),
], legend=[(r"K", "kernel size (K x K pixels)"), (r"C", "input channels"), (r"M", "number of filters = output channels"), (r"+1", "one bias per filter")], size=58,
   exam="2026 Moed B Q8(b) and Moed A Q5(b): count the parameters")

SCENES += pause_question(
    "A conv layer on a 32 x 32 x 3 image: 10 filters, kernel 3 x 3, no padding, stride 1, one bias per filter. Output size and number of parameters?",
    ["30 x 30 x 10, 280 parameters", "30 x 30 x 10, 270 parameters", "32 x 32 x 10, 280 parameters", "28 x 28 x 10, 90 parameters"], 0,
    "(32 - 3)/1 + 1 = 30. Parameters: 10 x (3 x 3 x 3 + 1) = 10 x 28 = 280.",
    "Pause and think. A convolution layer on a thirty-two by thirty-two by three image has ten filters of size three by three, no padding, stride one, and one bias per filter. What are the output size and the number of parameters?",
    "The answer is A. Height and width: thirty-two minus three, plus one, is thirty. The depth is the number of filters, ten. Parameters: each filter has three times three times three, twenty-seven weights, plus one bias, twenty-eight. Times ten is two hundred and eighty. "
    "Answer B forgot the biases, and answer C ignored the missing border without padding.")

SCENES += [
    S(slide_image(L7, 53, "Slide 53: ConvNet = conv layers interspersed with activation functions. 32x32x3 -> 28x28x6.", "Lecture slide: ReLU after every conv"),
      "A convolutional network, a ConvNet, is a sequence of convolution layers interspersed with activation functions. After each convolution, we apply the ReLU, the maximum of zero and the number, to every output entry. On the slide, a thirty-two by thirty-two by three image goes through six five by five by three filters and a ReLU, and becomes twenty-eight by twenty-eight by six. A fully connected network needs a non-linearity between layers, and so does this one."),
    S(custom("A second conv layer", p_stack(0)),
      "Let's stack a second layer. We start from our image."),
    S(custom("A second conv layer", p_stack(1)),
      "Layer one: six filters of size five by five by three, then ReLU, gives twenty-eight by twenty-eight by six."),
    S(custom("A second conv layer", p_stack(2)),
      "Its parameters, as we counted: six times seventy-six, four hundred and fifty-six."),
    S(custom("A second conv layer", p_stack(3)),
      "Layer two takes this new image, which has six channels, and applies, say, ten filters of size five by five. Careful: its filters must extend the full depth of the input, which is now six, not three. So a filter has five times five times six, a hundred and fifty weights. "
      "No padding, so the size shrinks again: twenty-eight minus five plus one is twenty-four. The output is twenty-four by twenty-four by ten."),
    S(custom("A second conv layer", p_stack(4)),
      "Parameters of layer two: ten filters, each with a hundred and fifty weights and one bias, so ten times a hundred and fifty-one, fifteen hundred and ten. The total for both layers is one thousand nine hundred and sixty-six. The number of input channels of each layer is the number of output channels of the previous one: that rule makes the shapes fit."),
    S(bullets("Common mix-ups", [
        "Letters change between sources: lecture M = window, K = filters; the lecturer's exam K = kernel size, M = filters, D or C = input channels. Read the question.",
        "Parameters do NOT depend on the input length or the image size (weight sharing).",
        "A filter spans ALL input channels: window x channels (1D), K x K x C (2D). One bias per filter.",
        "Output size per direction: floor((N + 2P - M)/S) + 1. Without padding it shrinks (32, 28, 24 with 5 x 5 kernels).",
        "Deep-learning convolution does not flip the filter: plain sliding dot product."]),
      "Common mix-ups. One: the letters change between sources. In the lecture, M is the window and K the number of filters. In the lecturer's exam, K is the kernel size, M the number of filters, and D or C the input channels. Read the question. Two: parameters do not depend on the input length or the image size. Three: a filter spans all the input channels, and has one bias. Four: without padding the output shrinks. Five: no flipping of the filter.",
      chapter="Summary"),
    S(bullets("Summary", [
        "FC layer on 10^6 inputs: 10^12 weights (4 TB). Fix: tokens, the SAME W on every window of 2g + 1 neighbours.",
        "Conv layer: a filter (M x C weights) slides; K filters = K output channels; output length floor((N + 2P - M)/S) + 1; parameters K (M C + 1).",
        "2026 Moed A Q5: y = [2, -3, 2, -3] and 6420 parameters.",
        "Images: pixels are tokens with C channels; a K x K x C filter gives one activation map; M filters give M channels.",
        "2D: parameters M (K^2 C + 1) (lecture: 456); stack conv + ReLU; the next layer's filters span all the previous channels."]),
      "Let's summarize. A fully connected layer on a million inputs has ten to the twelve weights. So we split the input into tokens and use the same matrix W on every window of neighbours. A filter has window times channels weights, the output length is the floor of N plus two P minus M, over S, plus one, and the parameters are K times M C plus one, independent of N. In the lecturer's Moed A question five: two, minus three, two, minus three, and six thousand four hundred and twenty parameters. For images, a pixel is a token with C channels, a K by K by C filter gives one activation map, and the parameters are M times K squared C plus one: four hundred and fifty-six in the lecture."),
    S(bullets("Answer from memory before video 16b", [
        "1. Why does a fully connected layer on 10^6 inputs not work, and what do tokens plus the shared W fix?",
        "2. Output length for N = 10, M = 3, P = 1, S = 2. Parameters of a 1D conv: 16 input channels, window 5, 32 filters, biases.",
        "3. Why does a 5 x 5 x 3 filter have 75 weights? A 64 x 64 x 3 image, conv with 8 filters, 3 x 3, padding 1, stride 1, biases: shape and parameters?",
        "Then do the questions under this video, and redo 2026 Moed A Q5 on your own."]),
      "Before video sixteen b, close your notes and answer these from memory. One: why does a fully connected layer on a million inputs not work, and what do tokens and the shared matrix W fix? Two: the output length for N equal ten, M equal three, P equal one, S equal two, which is five; and the parameters of a one-dimensional layer with sixteen input channels, a window of five, and thirty-two filters with biases: two thousand five hundred and ninety-two. Three: why does a five by five by three filter have seventy-five weights? And a sixty-four by sixty-four by three image through eight filters, three by three, padding one, stride one, with biases: shape and parameters? Sixty-four, sixty-four, eight, and two hundred and twenty-four parameters."),
]

# ======================================================================
QUESTIONS = [{'q': 'A fully connected layer maps 10^6 numbers to 10^6 numbers. Roughly how many weights, and how much memory at 4 bytes each?',
  'options': ['10^6 weights, 4 MB', '10^9 weights, 4 GB', '10^12 weights, 4 TB', '10^18 weights, 4 EB'],
  'answer': 2,
  'explain': 'W is 10^6 x 10^6 = 10^12 weights; times 4 bytes = 4 x 10^12 bytes = 4 TB.'},
 {'q': 'Why does compressing 10^6 inputs to 10^3 in the first layer not solve the problem?',
  'options': ['It needs more weights than before',
              'A linear layer with that much compression loses too much information (different inputs map to the same output)',
              'ReLU cannot be applied',
              'The loss becomes convex'],
  'answer': 1,
  'explain': '10^6 x 10^3 = 10^9 weights is feasible, but 1000 numbers cannot describe 10^6 numbers, so information is lost (underfitting).'},
 {'q': 'We run the same W on every token independently (no context). What is the main limitation?',
  'options': ['Too many weights',
              'It cannot model relations between neighbouring tokens',
              'W must be different for every token',
              'It cannot use ReLU'],
  'answer': 1,
  'explain': 'Each output depends only on its own token, so correlations across tokens are invisible. Fix: add local context (neighbours).'},
 {'q': 'x = (1, 2, 0, 3, 1, 2), filter (1, 0, -1), no padding, stride 1. What is the output?',
  'options': ['(1, -1, -1, 1)', '(-2, 1, -1, -1, 1, 1)', '(1, -1)', '(3, 3, 4, 6)'],
  'answer': 0,
  'explain': 'Windows (1,2,0), (2,0,3), (0,3,1), (3,1,2): 1-0=1, 2-3=-1, 0-1=-1, 3-2=1. Output length 6-3+1 = 4.'},
 {'q': 'Input length N = 10, window M = 3, padding P = 1 on each side, stride S = 2. How many outputs?',
  'options': ['4', '5', '6', '10'],
  'answer': 1,
  'explain': 'floor((10 + 2 - 3)/2) + 1 = floor(4.5) + 1 = 4 + 1 = 5.',
  'exam': True},
 {'q': 'A conv layer: C = 5 input channels, window of 3 tokens, K = 10 filters, with biases. How many parameters?',
  'options': ['150', '160', '50', '1500'],
  'answer': 1,
  'explain': 'Per filter 3 x 5 = 15 weights + 1 bias = 16; times 10 filters = 160. (Like 2026 Moed A, Q5(b).)',
  'exam': True},
 {'q': 'The number of tokens in the input is doubled. What happens to the number of parameters of a conv layer?',
  'options': ['It doubles', 'It stays the same', 'It is halved', 'It squares'],
  'answer': 1,
  'explain': 'Weight sharing: the same filters are used on every window, so parameters depend on window, channels and filters only. The number of '
             'outputs doubles.'},
 {'q': '2026 Moed A Q5(a): x = [2, 0, 3, 1, 4], w = [1, -1], stride 1, no padding, no bias. What is y?',
  'options': ['[2, -3, 2, -3]', '[2, 3, 4, 5]', '[-2, 3, -2, 3]', '[2, -3, 2]'],
  'answer': 0,
  'explain': 'Output length (5-2)/1+1 = 4: 2*1+0*(-1)=2, 0-3=-3, 3-1=2, 1-4=-3. (Like 2026 Moed A, Q5(a).)',
  'exam': True},
 {'q': 'Derive the output length of a 1D convolution with N tokens, window M, padding P on each side and stride S. Check it on N = 6, M = 3, P = 0, '
       'S = 2.',
  'open': True,
  'explain': 'The padded input has N + 2P tokens; the last window starts at N + 2P - M + 1. Starts are 1, 1+S, ..., 1+kS and need 1 + kS <= N + 2P - '
             'M + 1, i.e. k <= (N + 2P - M)/S, so k = 0..floor(...) and the count is floor((N + 2P - M)/S) + 1. Check: floor(3/2) + 1 = 2 (windows '
             'starting at tokens 1 and 3).',
  'exam': True},
 {'q': 'A 1D conv layer has D = 64 input channels, M = 20 filters, kernel size K = 5, one bias per filter. Count the parameters and explain each '
       'step. What changes if the input is twice as long?',
  'open': True,
  'explain': 'Each filter has a separate kernel for each input channel: K x D = 5 x 64 = 320 weights, plus 1 bias = 321. Times 20 filters = 6420 '
             'parameters (accepted alternative: a bias per input channel inside each filter, (320 + 64) x 20 = 7680). Nothing changes if the input '
             'is twice as long: weight sharing. (2026 Moed A, Q5(b).)',
  'exam': True},
 {'q': 'In a 2D conv layer on an RGB image, how many weights does one 5 x 5 filter have (without the bias)?',
  'options': ['25', '75', '15', '125'],
  'answer': 1,
  'explain': 'A filter always extends the full depth of its input: 5 x 5 x 3 = 75. It is one row of the matrix W.'},
 {'q': 'A 32 x 32 x 3 image, one filter 5 x 5 x 3, no padding, stride 1. What is the size of the activation map?',
  'options': ['32 x 32', '28 x 28', '27 x 27', '30 x 30'],
  'answer': 1,
  'explain': '(32 + 0 - 5)/1 + 1 = 28 in each direction: a 28 x 28 x 1 activation map.'},
 {'q': 'The lecture layer: 6 filters of size 5 x 5 on a 32 x 32 x 3 image, with biases. How many parameters?',
  'options': ['450', '456', '76', '6 x 28 x 28 x 76'],
  'answer': 1,
  'explain': '6 x (5 x 5 x 3 + 1) = 6 x 76 = 456 (450 weights + 6 biases). The image size does not matter.',
  'exam': True},
 {'q': 'A second conv layer takes the 28 x 28 x 6 output and applies 10 filters of size 5 x 5. How many weights does ONE filter have, and what is '
       'the output size (no padding)?',
  'options': ['75 weights, 24 x 24 x 10', '150 weights, 24 x 24 x 10', '150 weights, 28 x 28 x 10', '25 weights, 24 x 24 x 6'],
  'answer': 1,
  'explain': 'The filter spans all 6 input channels: 5 x 5 x 6 = 150. Output: 28 - 5 + 1 = 24 per direction, with 10 channels (one per filter). '
             'Layer-2 parameters 10 x 151 = 1510.'}]

EXAM_FOCUS = ['Compute a 1D convolution by hand: slide the filter, multiply entrywise, add. No flip. Output length = floor((N + 2P - M)/S) + 1 (state your '
 'padding assumption).',
 'Count the parameters: filters x (kernel size x input channels + 1 bias). They do not depend on the input length (weight sharing). Watch the '
 'letters in the question (K, M, D).',
 'Explain why a fully connected layer does not scale (10^6 x 10^6 = 10^12 weights) and how tokens plus the shared W plus local context fix it.',
 '2D output shapes: floor((n + 2P - K)/S) + 1 per direction; channels after a conv = number of filters; pooling 2x2 stride 2 halves height and width '
 'and keeps the channels.',
 'Why a filter spans all input channels (layer 2 of the lecture: 5 x 5 x 6 = 150 weights) and why parameters do not depend on the image size.']

EXAM_PRACTICE = ['2026 Moed A, Question 5 (exams/IML_2026_Moed_A.pdf): 1D convolution of x = [2, 0, 3, 1, 4] with w = [1, -1], and the parameter count for '
 'D = 64, M = 20, K = 5 (answer 6420); official answer: exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed B, Question 8 (exams/IML_2026_Moed_B.pdf) uses the same output-size and parameter formulas in 2D: solved in video 16b; '
 'official answer: exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed A, Question 5 (exams/IML_2026_Moed_A.pdf), the parameter count in part b, in its 2D version: redo it with a K x K kernel ; '
 'official answer: exams/IML_2026_Moed_A_Answer.pdf']

RECITATION_PRACTICE = ['Lecture 7, slide 43: redo the three variants (no padding, padding 1, stride 2) with the filter (1, 0, -1) on x = (3, 1, 4, 1, 5, 9) and check the '
 'output lengths with the formula.',
 'Lecture 7, slide 42: count the parameters of a conv layer with window 3, 8 input channels, 16 filters, with biases (answer: 16 x (24 + 1) = 400).',
 'Self-check: design a conv layer for a signal with 1000 time steps and 4 channels with output length 500: choose M, P, S (for example M = 3, P = 1, '
 'S = 2) and verify with the formula.',
 'Lecture 7, slide 52: recompute the 6-filter layer: 6 x (5 x 5 x 3 + 1) = 456, and say what changes if the input is 64 x 64 x 3 (nothing).',
 'Lecture 7, slide 54: recompute layer 2 (10 filters 5 x 5 x 6): weights per filter 150, parameters 1510, output 24 x 24 x 10.']

CHEATSHEET = ['Fully connected layer n -> m: m x n weights + m biases. On 10^6 inputs: 10^12 weights (4 TB). Compressing to 10^3 loses information.',
 'Tokens: split the input into tokens (10^6 = 1000 tokens x 1000). Same W on every token: 10^6 weights, 10^9 multiplications, but no context.',
 'Local context: window of M = 2g + 1 tokens, x_hat_i = [x_(i-g), ..., x_(i+g)] concatenated, z_i = W x_hat_i.',
 'Convolution layer: a filter has M x C weights (all channels), slides over the windows; K filters = K output channels; W is K x (M C); output = '
 'ReLU(W x_hat + b).',
 'Output length = floor((N + 2P - M)/S) + 1. No padding, stride 1: N - M + 1. P zeros per side, S = stride.',
 'Parameters = K (M C + 1), independent of N (weight sharing). Lecture series: 3 x 1000 x 1000 = 3 x 10^6 (+1000) vs 10^12.',
 'Example x = (1,2,0,3,1,2), w = (1,0,-1): no pad (1,-1,-1,1); pad 1 (-2,1,-1,-1,1,1); stride 2 (1,-1). It is cross-correlation: no flip.',
 '2026 Moed A Q5: x = [2,0,3,1,4], w = [1,-1] -> y = [2,-3,2,-3]; D = 64, M = 20, K = 5 -> (5 x 64 + 1) x 20 = 6420.',
 "Image tokens: a pixel = a token with C channels (RGB: C = 3). 2D context = K x K neighbours concatenated; f' = ReLU(W t + b), W is (filters) x (K "
 'K C).',
 'A filter is K x K x C (it spans ALL input channels): lecture 5 x 5 x 3 = 75 weights. One filter = one activation map; M filters = M output '
 'channels.',
 'Output size per direction = floor((n + 2P - K)/S) + 1. 32 with K = 5: 28. K = 3, P = 1, S = 1 keeps the size.',
 'Parameters = M (K x K x C + 1), independent of the image size. Lecture: 6 (75 + 1) = 456; layer 2 with 10 filters 5x5x6: 10 (150 + 1) = 1510.',
 "ConvNet = conv + ReLU, conv + ReLU, ...: 32x32x3 -> 28x28x6 -> 24x24x10 (no padding). Each filter spans the previous layer's channels."]

FLASHCARDS = [{'front': 'Why does a fully connected layer not scale to inputs of 10^6 numbers?',
  'back': '10^6 x 10^6 = 10^12 weights = 4 TB (4 bytes each): slow, huge memory, overfitting. Compressing to 10^3 loses information.',
  'exam': False},
 {'front': 'What is a token?',
  'back': 'A small piece of the input (e.g. one minute of a time series, one patch of an image) described by a vector of channels. 10^6 numbers = '
          '1000 tokens x 1000.',
  'exam': False},
 {'front': 'Why run the SAME W on every token?',
  'back': 'Few parameters (10^6 instead of 10^12), less overfitting. Drawback alone: no context across tokens.',
  'exam': False},
 {'front': 'What is local context?',
  'back': 'Use token i with g neighbours on each side (M = 2g + 1): x_hat_i = [x_(i-g), ..., x_(i+g)], z_i = W x_hat_i.',
  'exam': False},
 {'front': 'Describe a filter in a conv layer.',
  'back': 'A vector of M x C weights (window of M tokens times all C channels). Its dot product with a window gives one number. K filters = K output '
          'channels = the K rows of W.',
  'exam': False},
 {'front': 'Output length of a 1D conv?',
  'back': 'floor((N + 2P - M)/S) + 1. No padding, stride 1: N - M + 1. With P = 1 and M = 3: N.',
  'exam': True},
 {'front': 'Parameter count of a conv layer?',
  'back': 'K (M C + 1): K filters, each M x C weights plus 1 bias. Independent of the number of tokens (weight sharing).',
  'exam': True},
 {'front': 'What are padding and stride?',
  'back': 'Padding: zero tokens added on each side so the output keeps the length. Stride: how many tokens the window moves; stride 2 halves the '
          'output.',
  'exam': False},
 {'front': 'x = (1,2,0,3,1,2), filter (1,0,-1): outputs with no padding, padding 1, stride 2?',
  'back': '(1,-1,-1,1); (-2,1,-1,-1,1,1); (1,-1).',
  'exam': False},
 {'front': '2026 Moed A Q5(a): x = [2,0,3,1,4], w = [1,-1]?',
  'back': 'y = [2, -3, 2, -3] (length (5-2)/1+1 = 4). Accepted with padding both sides: [-2,2,-3,2,-3,4].',
  'exam': True},
 {'front': '2026 Moed A Q5(b): D = 64, M = 20 filters, K = 5, one bias per filter?',
  'back': '(5 x 64 + 1) x 20 = 6420. Accepted alternative with a bias per input channel: (320 + 64) x 20 = 7680.',
  'exam': True},
 {'front': 'Does a deep-learning convolution flip the filter?',
  'back': "No: it is cross-correlation (plain sliding dot product), as in the lecture and the lecturer's exam answer.",
  'exam': False},
 {'front': 'How do we make 2D context for a pixel token?',
  'back': 'Concatenate its K x K neighbours (K = 3: 9 tokens, centre included), multiply by W, add b, apply ReLU. W is (new channels) x (9 C).',
  'exam': False},
 {'front': 'How many weights does a 5 x 5 filter on an RGB image have?',
  'back': '5 x 5 x 3 = 75 (it spans all channels). One row of W. Plus 1 bias.',
  'exam': True},
 {'front': 'What is an activation map?',
  'back': 'The map of dot products of one filter at all positions = one output channel. 32 x 32 image, 5 x 5 filter: 28 x 28 x 1. K filters give a '
          '28 x 28 x K "image".',
  'exam': False},
 {'front': 'Output size of a conv, per direction?',
  'back': 'floor((n + 2P - K)/S) + 1. Example: n = 32, K = 5, P = 0, S = 1: 28. K = 3, P = 1, S = 1: 32.',
  'exam': True},
 {'front': 'Parameter count of a 2D conv layer?',
  'back': 'M (K x K x C_in + 1): filters x (kernel area x input channels + bias). Independent of the image size.',
  'exam': True},
 {'front': 'Lecture: 6 filters 5 x 5 on a 32 x 32 x 3 image: parameters?', 'back': '6 (75 + 1) = 456. Output 28 x 28 x 6.', 'exam': False},
 {'front': 'Second layer: 10 filters 5 x 5 on 28 x 28 x 6, no padding?',
  'back': 'Each filter 5 x 5 x 6 = 150 weights; 10 x 151 = 1510 parameters; output 24 x 24 x 10.',
  'exam': False},
 {'front': 'Why a ReLU after every conv layer?',
  'back': 'Conv is linear; without a non-linearity, stacked layers collapse into one linear map.',
  'exam': False}]

