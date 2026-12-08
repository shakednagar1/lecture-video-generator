from engine import *
import math
from PIL import Image, ImageDraw

L8 = "Lecturs/iml_2026_27_week08_student.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

VIDEO = {
    "id": "v19a-words-rnn",
    "number": 19,
    "label": "19a",
    "lecture": 8,
    "lecture_title": "RNNs and transformers",
    "title": "From words to vectors, and recurrent neural networks",
    "subtitle": "Tokens, one-hot vectors and embeddings, convolution on text, the recurrent state, the unrolled RNN, backpropagation through time, why gradients vanish or explode, and the lecturer's Moed B Q2",
    "source": "Week 8, slides 1-38",
    "recitation": "none",
}


# ======================================================================
# helpers
# ======================================================================
def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=890, y1=995, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def cell(d, x, y, w, h, text, fill=CARD, outline=CYAN, size=28, color=INK, bold=False, width=3):
    box(d, (x, y, x + w, y + h), str(text), fill=fill, outline=outline, size=size, color=color, bold=bold, radius=10, width=width)

def colvec(d, x, y, vals, w=90, h=52, fill=CARD, outline=CYAN, size=28, color=INK, fills=None):
    """a column vector drawn as stacked cells; returns (x0, y0, x1, y1)"""
    for i, v in enumerate(vals):
        f = fills[i] if fills else fill
        cell(d, x, y + i * h, w, h, str(v), f, outline, size, color)
    return (x, y, x + w, y + h * len(vals))

def rowvec(d, x, y, vals, w=100, h=60, fill=CARD, outline=CYAN, size=30, color=INK, fills=None, outlines=None):
    for i, v in enumerate(vals):
        cell(d, x + i * w, y, w, h, str(v), fills[i] if fills else fill, outlines[i] if outlines else outline, size, color)
    return (x, y, x + w * len(vals), y + h)

def grid(d, x, y, rows, w=120, h=70, fill=CARD, outline=ORANGE, size=30, color=INK):
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            cell(d, x + c * w, y + r * h, w, h, str(v), fill, outline, size, color)
    return (x, y, x + w * len(rows[0]), y + h * len(rows))

def arc_arrow(d, xa, xb, y, height, color, width=5, label=None, size=30):
    """curved arrow from xa to xb (both at height y), bulging upward by height"""
    pts = []
    for k in range(41):
        t = k / 40
        x = xa + (xb - xa) * t
        yy = y - 4 * height * t * (1 - t)
        pts.append((x, yy))
    d.line(pts, fill=color, width=width)
    a = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    tip = pts[-1]
    d.polygon([tip, (tip[0] - 24 * math.cos(a - 0.45), tip[1] - 24 * math.sin(a - 0.45)),
               (tip[0] - 24 * math.cos(a + 0.45), tip[1] - 24 * math.sin(a + 0.45))], fill=color)
    if label:
        center_text(d, (xa + xb) / 2, y - height - 26, label, size, color, True)

def vline_dashed(d, x, y0, y1, color=DIM, width=2, dash=10, gap=8):
    y = y0
    while y < y1:
        d.line([(x, y), (x, min(y + dash, y1))], fill=color, width=width)
        y += dash + gap

# ======================================================================
# painters: chapter 1-2
# ======================================================================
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
        cards = [("Week 7", "Very deep nets, residual blocks, tokens and convolution, trained networks as features.", CYAN),
                 ("Videos 17 and 18", "Exam workshop and calculation practice for weeks one to seven.", PINK),
                 ("This video", "Words become vectors, convolution on text, the recurrent state, and how to train it.", ORANGE)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 550), s, 36, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_recap_power(step):
    def p(d, im):
        formula(im, (960, 240), r"\frac{\partial \mathcal{L}}{\partial w_1}=(o-y)\cdot w^{L-1}\cdot x_0", 76, "mm", maxw=1500)
        text_block(d, (100, 330), "The same weight w in every one of L layers: layer one receives the factor w, multiplied L minus 1 times.", 34, INK, maxw=1700)
        if step >= 1:
            xs = [200, 700, 1200]
            heads = ["layers L", "w = 0.9", "w = 1.1"]
            for i, h_ in enumerate(heads):
                cell(d, xs[i], 440, 460 if i else 440, 70, h_, PALE_PU, PURPLE, 34, PURPLE, True)
            rows = [("3", "0.81", "1.21", INK), ("10", "0.39", "2.36", INK), ("50", "0.006", "107", RED)]
            for r, (a, b, c, col) in enumerate(rows):
                y = 520 + r * 80
                cell(d, 200, y, 440, 72, a, CARD, EDGE, 34, INK)
                cell(d, 700, y, 460, 72, b, CARD, (RED if r == 2 else EDGE), 38, col, r == 2)
                cell(d, 1200, y, 460, 72, c, CARD, (RED if r == 2 else EDGE), 38, col, r == 2)
            d.text((700, 405), "the factor 0.9 to the power L-1", font=font(26), fill=GREY)
            d.text((1200, 405), "the factor 1.1 to the power L-1", font=font(26), fill=GREY)
        if step >= 2:
            box(d, (200, 800, 920, 990), "Exploding: clip the gradient (a cap on every coordinate)", fill=PALE_OR, outline=ORANGE, size=32)
            box(d, (960, 800, 1700, 990), "Vanishing: residual block x + f(x), a skip connection", fill=PALE_TE, outline=TEAL, size=32)
    return p

def p_recap_conv(step):
    def p(d, im):
        xv = [1, 2, 0, 3, 1, 2]
        d.text((100, 180), "input x (6 tokens, one number each)", font=font(32), fill=GREY)
        outl = [CYAN] * 6
        if step >= 1:
            outl = [PINK, PINK, PINK, CYAN, CYAN, CYAN]
        rowvec(d, 360, 235, xv, 150, 80, outlines=outl, size=40)
        if step >= 1:
            d.rounded_rectangle([352, 227, 818, 323], radius=14, outline=PINK, width=6)
            d.text((100, 370), "weights W (the same at every window)", font=font(32), fill=GREY)
            rowvec(d, 360, 420, [1, 0, -1], 150, 80, fill=PALE_OR, outline=ORANGE, size=40)
            arrow(d, (850, 460), (1150, 460), ORANGE, 5, 16, label="then slide right", label_size=30, label_offset=(0, -36))
        if step >= 2:
            d.text((100, 560), "output z (6 - 3 + 1 = 4 numbers)", font=font(32), fill=GREY)
            rowvec(d, 360, 610, ["1", "?", "?", "?"] if step == 2 else [1, -1, -1, 1], 150, 80, outline=GREEN, size=40)
            if step == 2:
                text_block(d, (360, 720), "First window: 1 x 1 + 2 x 0 + 0 x (-1) = 1", 38, PINK, True)
            else:
                text_block(d, (360, 720), "(2,0,3): 2 - 3 = -1     (0,3,1): 0 - 1 = -1     (3,1,2): 3 - 2 = 1", 36, INK)
        if step >= 3:
            caption_box(d, "Few weights (just 3), any input length. Stacking layers and pooling let a token see farther.", 840, 980, 38)
    return p

# ======================================================================
# painters: chapter 3, from words to vectors
# ======================================================================
SENT = ["I", "am", "happy", "with", "my", "computer"]

def sentence_row(d, y, x0=210, w=220, gap=20, outline=CYAN, fills=None, size=36):
    for i, wd in enumerate(SENT):
        cell(d, x0 + i * (w + gap), y, w, 80, wd, (fills[i] if fills else CARD), outline, size, INK, True)

def p_task(step):
    def p(d, im):
        text_block(d, (100, 170), "Task: read a review and decide whether it is positive or negative.", 38, INK, True)
        sentence_row(d, 320)
        if step >= 1:
            arrow(d, (960, 420), (960, 560), PINK, 6, 24)
            box(d, (620, 570, 1300, 690), "classifier", fill=PALE_PU, outline=PURPLE, size=42, color=PURPLE, bold=True)
            arrow(d, (960, 690), (960, 790), PINK, 6, 24)
            cell(d, 720, 800, 200, 80, "y = 1", PALE_GR, GREEN, 38, GREEN, True)
            d.text((940, 818), "positive", font=font(32), fill=GREEN)
            cell(d, 1180, 800, 200, 80, "y = 0", PALE_RE, RED, 38, RED, True)
            d.text((1400, 818), "negative", font=font(32), fill=RED)
        if step >= 2:
            box(d, (100, 920, W - 100, 1000), "But a network multiplies numbers. A word is not a number. First step: turn words into numbers.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_tokenize(step):
    def p(d, im):
        # dictionary card
        box(d, (100, 170, 760, 500), "", fill=CARD, outline=EDGE)
        d.text((130, 182), "Dictionary: one unique id per word", font=font(32, True), fill=PURPLE)
        for i, (k, v) in enumerate([("1", "a"), ("2", "apple"), ("3", "bob"), ("4", "cat"), ("...", "...")]):
            d.text((160, 240 + i * 48), f"{k}:", font=font(34, True), fill=ORANGE)
            d.text((260, 240 + i * 48), v, font=font(34), fill=INK)
        d.text((410, 270), "(a long list: d words)", font=font(30), fill=GREY)
        if step >= 1:
            text_block(d, (840, 200), "Simplest tokenizer: split the text on the space character. Each piece is a token.", 36, INK, maxw=980)
        sentence_row(d, 560, 210, 220, 20)
        if step >= 2:
            ids = ["34", "5", "56", "78", "12", "91"]
            for i, t in enumerate(ids):
                x = 210 + i * 240
                arrow(d, (x + 110, 650), (x + 110, 705), PINK, 5, 16)
                cell(d, x, 710, 220, 80, t, PALE_PK, PINK, 40, PINK, True)
        if step >= 3:
            caption_box(d, "Case matters ('I' is not 'i'). These ids come from an imaginary big dictionary; the next slides use a tiny one.", 880, 995, 32)
    return p

def p_onehot(step):
    names = [("happy", 1), ("glad", 2), ("computer", 3)]
    def p(d, im):
        text_block(d, (100, 170), "Dictionary of d = 3 words. A word with id i becomes a vector with a 1 in position i and zeros elsewhere.", 36, INK, maxw=1700)
        for k, (nm, i) in enumerate(names):
            cx = 330 + k * 630
            center_text(d, cx, 310, f"{nm} (id {i})", 38, CYAN, True)
            vec = [1 if j == i - 1 else 0 for j in range(3)]
            colvec(d, cx - 70, 360, vec, 140, 84, fills=[PALE_GR if v else CARD for v in vec], outline=GREEN, size=44)
        if step >= 1:
            text_block(d, (100, 650), "A real dictionary has d = 50,000 words: a vector of 50,000 numbers, only one of them is 1.", 36, INK, maxw=1700)
        if step >= 2:
            box(d, (100, 760, 940, 960), "Any two different words differ in exactly two places: the distance is the square root of 2 = 1.41, for EVERY pair.", fill=PALE_RE, outline=RED, size=34)
            box(d, (980, 760, 1820, 960), "happy and glad look as unrelated as happy and computer. A one-hot vector cannot say 'similar'.", fill=PALE_RE, outline=RED, size=34)
    return p

E = [[0.9, 0.8, -0.7], [0.2, 0.3, 0.9]]
def p_embed(step):
    def p(d, im):
        cols = [("happy", "e1", CYAN), ("glad", "e2", GREEN), ("computer", "e3", ORANGE)]
        cw, ch = 170, 100
        d.text((120, 300), "E", font=font(60, True), fill=ORANGE)
        for c, (nm, e, col) in enumerate(cols):
            center_text(d, 230 + c * cw + cw / 2, 205, nm, 30, col, True)
            center_text(d, 230 + c * cw + cw / 2, 245, e, 32, col, True)
            for r in range(2):
                cell(d, 230 + c * cw, 280 + r * ch, cw, ch, E[r][c], CARD, col, 40, INK)
        d.text((230, 490), "2 rows (embedding size) x 3 columns (words)", font=font(26), fill=GREY)
        if step >= 1:
            center_text(d, 810, 380, "x", 52, GREY)
            d.text((850, 205), "x = 1-hot of 'glad'", font=font(30), fill=GREEN)
            colvec(d, 880, 280, [0, 1, 0], 120, 67, fills=[CARD, PALE_GR, CARD], outline=GREEN, size=40)
            d.rounded_rectangle([230 + cw - 4, 274, 230 + 2 * cw + 4, 486], radius=12, outline=RED, width=6)
        if step >= 2:
            center_text(d, 1070, 380, "=", 52, GREY)
            colvec(d, 1130, 280, [0.8, 0.3], 160, 100, fills=[PALE_GR, PALE_GR], outline=GREEN, size=42)
            d.text((1320, 310), "= column 2 of E", font=font(38, True), fill=GREEN)
            text_block(d, (140, 560), "first row:  0.9 x 0 + 0.8 x 1 + (-0.7) x 0 = 0.8", 40, INK)
            text_block(d, (140, 625), "second row: 0.2 x 0 + 0.3 x 1 + 0.9 x 0 = 0.3", 40, INK)
        if step >= 3:
            box(d, (140, 730, W - 140, 850), "So we never need to multiply: the product with a 1-hot vector just picks out a column. Embedding = table lookup.", fill=PALE_TE, outline=TEAL, size=38)
            caption_box(d, "E is learned by backprop like any weights: one embedding column per dictionary word.", 880, 995, 36)
    return p

def p_embed_plot(step):
    def p(d, im):
        ox, oy, sc = 520, 740, 450
        d.line([(120, oy), (960, oy)], fill=DIM, width=3)
        d.line([(ox, 960), (ox, 170)], fill=DIM, width=3)
        pt = lambda v: (ox + v[0] * sc, oy - v[1] * sc)
        vs = {"happy": ((0.9, 0.2), CYAN), "glad": ((0.8, 0.3), GREEN), "computer": ((-0.7, 0.9), ORANGE)}
        for nm, (v, col) in vs.items():
            arrow(d, (ox, oy), pt(v), col, 7, 24)
        center_text(d, pt((0.9, 0.2))[0] - 40, pt((0.9, 0.2))[1] + 62, "happy (0.9, 0.2)", 30, CYAN, True)
        center_text(d, pt((0.8, 0.3))[0] - 20, pt((0.8, 0.3))[1] - 44, "glad (0.8, 0.3)", 30, GREEN, True)
        center_text(d, pt((-0.7, 0.9))[0] + 60, pt((-0.7, 0.9))[1] - 36, "computer (-0.7, 0.9)", 30, ORANGE, True)
        if step >= 1:
            box(d, (1010, 190, 1820, 410), "", fill=PALE_RE, outline=RED)
            d.text((1040, 205), "One-hot vectors", font=font(36, True), fill=RED)
            text_block(d, (1040, 265), "happy-glad: 1.414\nhappy-computer: 1.414\nglad-computer: 1.414", 34, INK)
        if step >= 2:
            box(d, (1010, 440, 1820, 700), "", fill=PALE_GR, outline=GREEN)
            d.text((1040, 455), "Embeddings (2 numbers each)", font=font(36, True), fill=GREEN)
            text_block(d, (1040, 515), "happy-glad: 0.14  (very close)\nhappy-computer: 1.75\nglad-computer: 1.62", 34, INK)
        if step >= 3:
            box(d, (1010, 740, 1820, 960), "After training, words with similar meaning end up close. The distance now measures meaning, which a 1-hot vector cannot give.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

# ======================================================================
# painters: chapter 4, convolution on text
# ======================================================================
TOKCOL = [CYAN, PINK, GREEN, ORANGE, TEAL, PURPLE, RED]

def emb_cells(d, cx, y, col, n=3, w=70, h=34):
    """a small embedding vector (n cells) centred on cx"""
    for k in range(n):
        d.rounded_rectangle([cx - w / 2, y + k * h, cx + w / 2, y + (k + 1) * h], radius=6, fill=CARD, outline=col, width=3)

def p_ctx_conv(step):
    def p(d, im):
        d.text((100, 170), "Sentence as a row of embeddings (drawn with 3 numbers each)", font=font(30), fill=GREY)
        words = ["I", "am", "happy", "with", "my", "new", "laptop"]
        xs = [200 + i * 245 for i in range(7)]
        for i, (x, wd) in enumerate(zip(xs, words)):
            emb_cells(d, x, 230, TOKCOL[i])
            center_text(d, x, 355, wd, 28, GREY)
        if step >= 1:
            d.rounded_rectangle([xs[2] - 60, 218, xs[4] + 60, 388], radius=14, outline=PINK, width=6)
            center_text(d, xs[3], 420, "window of 2g+1 = 3 tokens (g = 1), centred on 'with'", 28, PINK, True)
            cx = 360
            for k, i in enumerate((2, 3, 4)):
                for j in range(3):
                    d.rounded_rectangle([cx - 35, 460 + (k * 3 + j) * 36, cx + 35, 460 + (k * 3 + j + 1) * 36], radius=6, fill=CARD, outline=TOKCOL[i], width=3)
            arrow(d, (xs[3], 445), (cx + 60, 540), PINK, 5, 18)
            d.text((cx - 100, 800), "c_i: the 3 embeddings stacked", font=font(26), fill=PINK)
            d.text((cx - 100, 832), "into one tall column of 9 numbers", font=font(26), fill=PINK)
        if step >= 2:
            box(d, (700, 520, 1100, 740), "shared weight\nmatrix W", fill=PALE_GR, outline=GREEN, size=36, bold=True)
            arrow(d, (460, 630), (690, 630), PINK, 5, 18)
            arrow(d, (1110, 630), (1290, 630), GREEN, 5, 18)
            colvec(d, 1310, 560, ["", "", ""], 70, 36, outline=GREEN)
            d.text((1400, 590), "z_i: output features", font=font(30, True), fill=GREEN)
            d.text((1400, 630), "for token i", font=font(30), fill=GREEN)
        if step >= 3:
            box(d, (1180, 760, 1820, 990), "Embedding size m, output size n: W has n x (2g+1) x m numbers. n = m = 100, g = 2: 50,000 weights.", fill=PALE_OR, outline=ORANGE, size=30)
    return p

def blk(d, x, y, w, h, text, col, fill=CARD, size=32):
    box(d, (x, y, x + w, y + h), text, fill=fill, outline=col, size=size, color=col, bold=True, radius=16)

def p_skip(step):
    def p(d, im):
        y, h = 500, 110
        blk(d, 120, y, 160, h, "x", GREEN, PALE_GR, 44)
        arrow(d, (280, y + 55), (370, y + 55), GREY, 5, 16)
        blk(d, 380, y, 270, h, "conv W1", CYAN, PALE_TE)
        arrow(d, (650, y + 55), (740, y + 55), GREY, 5, 16)
        blk(d, 750, y, 220, h, "ReLU", PINK, PALE_PK)
        if step >= 1:
            arrow(d, (970, y + 55), (1060, y + 55), GREY, 5, 16)
            blk(d, 1070, y, 270, h, "conv W2", CYAN, PALE_TE)
            arrow(d, (1340, y + 55), (1450, y + 55), GREY, 5, 16)
        if step >= 2:
            circle(d, (1500, y + 55), 50, CARD, ORANGE, 4)
            center_text(d, 1500, y + 53, "+", 60, ORANGE, True)
            arrow(d, (1550, y + 55), (1660, y + 55), GREY, 5, 16)
            blk(d, 1670, y, 160, h, "out", GREEN, PALE_GR, 40)
            d.line([(200, y), (200, 380), (1500, 380), (1500, y - 50)], fill=ORANGE, width=6)
            d.polygon([(1500, y - 50), (1480, y - 80), (1520, y - 80)], fill=ORANGE)
            center_text(d, 850, 330, "skip connection: carry x over unchanged", 32, ORANGE, True)
        if step >= 3:
            formula(im, (960, 780), r"f(x)=\mathrm{Conv}_{W_2}\!\left(\mathrm{ReLU}\!\left(\mathrm{Conv}_{W_1}(x)\right)\right)+x", 66, "mm", maxw=1600)
            text_block(d, (160, 880), "Same residual block as video 15. Careful: on this slide t is the layer number, later t will be time.", 32, GREY, maxw=1600)
    return p

VEC3 = [(2, 6), (4, 3), (9, 0)]
def p_avg(step):
    def p(d, im):
        text_block(d, (100, 170), "Three neighbouring tokens, each with 2 numbers:", 36, INK, True)
        for k, v in enumerate(VEC3):
            cx = 260 + k * 380
            colvec(d, cx, 250, list(v), 150, 76, outline=TOKCOL[k], size=42)
            center_text(d, cx + 75, 430, ["x(i-1)", "x(i)", "x(i+1)"][k], 32, TOKCOL[k], True)
        if step >= 1:
            arrow(d, (1230, 326), (1440, 326), PINK, 6, 20, label="average", label_size=32, label_offset=(0, -38))
            colvec(d, 1470, 250, [5, 3], 150, 76, fills=[PALE_PK, PALE_PK], outline=PINK, size=42)
            d.text((1640, 300), "c_i", font=font(44, True), fill=PINK)
            text_block(d, (100, 490), "first number: (2 + 4 + 9) / 3 = 5      second number: (6 + 3 + 0) / 3 = 3", 36, INK, maxw=1700)
        if step >= 2:
            box(d, (100, 580, 920, 800), "", fill=CARD, outline=EDGE)
            text_block(d, (130, 595), "Plain conv: W sees the stacked window.\nn = m = 100, g = 2:\n100 x 5 x 100 = 50,000 weights", 36, INK, maxw=760)
            box(d, (980, 580, 1820, 800), "", fill=PALE_GR, outline=GREEN)
            text_block(d, (1010, 595), "Average first, then W:\nW only sees one averaged embedding.\n100 x 100 = 10,000 weights, whatever g is", 36, INK, maxw=780)
        if step >= 3:
            box(d, (100, 840, 1820, 990), "Price: every token in the window counts equally, so the order inside it is lost. Reverse the three tokens, (9,0), (4,3), (2,6), and the average is still (5, 3).", fill=PALE_RE, outline=RED, size=36)
    return p

def p_wavg(step):
    alphas = [0.2, 0.5, 0.3]
    def p(d, im):
        text_block(d, (100, 170), "Learn one weight per position instead of 1/3 each. Example: alpha = (0.2, 0.5, 0.3).", 36, INK, True, maxw=1700)
        for k, v in enumerate(VEC3):
            cx = 260 + k * 380
            colvec(d, cx, 270, list(v), 150, 76, outline=TOKCOL[k], size=42)
            center_text(d, cx + 75, 450, ["x(i-1)", "x(i)", "x(i+1)"][k], 32, TOKCOL[k], True)
            center_text(d, cx + 75, 515, f"x {alphas[k]}", 44, ORANGE, True)
        if step >= 1:
            arrow(d, (1230, 346), (1440, 346), PINK, 6, 20)
            colvec(d, 1470, 270, [5.1, 2.7], 160, 76, fills=[PALE_PK, PALE_PK], outline=PINK, size=40)
            text_block(d, (100, 600), "first number: 0.2 x 2 + 0.5 x 4 + 0.3 x 9 = 0.4 + 2 + 2.7 = 5.1", 38, INK)
            text_block(d, (100, 665), "second number: 0.2 x 6 + 0.5 x 3 + 0.3 x 0 = 1.2 + 1.5 + 0 = 2.7", 38, INK)
        if step >= 2:
            caption_box(d, "The weights are learned, but then fixed: the same three numbers for every sentence. (Slide typo: the last weight is alpha sub g, not alpha sub d.)", 790, 960, 36)
    return p

def word_row(d, words, x0, y, w, gap, hl=None, size=24):
    xs = []
    for i, wd in enumerate(words):
        col, fill = (hl or {}).get(i, (EDGE, CARD))
        cell(d, x0 + i * (w + gap), y, w, 64, wd, fill, col, size, INK, bool(hl and i in hl))
        xs.append(x0 + i * (w + gap) + w / 2)
    return xs

def p_notenough(step):
    s1 = ["Jack", "has", "a", "ball", "he", "gave", "it", "to", "Bob"]
    s2 = ["Jack", "has", "a", "ball", "on", "a", "cloudy", "day", "he", "gave", "it", "to", "Bob"]
    def p(d, im):
        d.text((100, 170), "Sentence 1", font=font(30, True), fill=CYAN)
        xs1 = word_row(d, s1, 150, 400, 170, 12, {3: (GREEN, PALE_GR), 6: (CYAN, PALE_TE)}, 30)
        arc_arrow(d, xs1[6], xs1[3], 395, 140, GREEN, 6, "alpha at -3", 30)
        center_text(d, 960, 500, "the weight lands on 'ball': good", 30, GREEN)
        if step >= 1:
            d.text((100, 560), "Sentence 2", font=font(30, True), fill=PINK)
            hl = {7: (RED, PALE_RE), 10: (CYAN, PALE_TE), 3: (GREEN, CARD)}
            xs2 = word_row(d, s2, 95, 800, 128, 8, hl, 24)
            arc_arrow(d, xs2[10], xs2[7], 795, 110, RED, 6, "same alpha at -3", 30)
            center_text(d, 960, 890, "the same weight now lands on 'day': wrong", 30, RED)
        if step >= 2:
            arc_arrow(d, xs2[10], xs2[3], 795, 190, GREEN, 4, "'ball' is now at -7", 32)
            caption_box(d, "No fixed weights fit both sentences. The context has to depend on the sentence itself.", 925, 1000, 32)
    return p

# ======================================================================
# painters: chapter 5, the recurrent idea
# ======================================================================
def p_ema(step):
    def p(d, im):
        words = ["x(t-4)", "x(t-3)", "x(t-2)", "x(t-1)", "x(t)"]
        wts = ["w^4", "w^3", "w^2", "w", "w'"]
        vals = [0.0625, 0.125, 0.25, 0.5, 0.7]
        for i, wd in enumerate(words):
            x = 200 + i * 340
            cell(d, x, 200, 260, 70, wd, CARD, (GREEN if i == 4 else CYAN), 34, INK, True)
            if step >= 1:
                h = int(vals[i] * 360)
                d.rounded_rectangle([x + 60, 700 - h, x + 200, 700], radius=8, fill=(PALE_GR if i == 4 else PALE_TE), outline=(GREEN if i == 4 else CYAN), width=3)
                center_text(d, x + 130, 725, wts[i], 36, ORANGE, True)
                if step >= 2:
                    center_text(d, x + 130, 700 - h - 26, str(vals[i]), 28, GREY)
        if step == 0:
            arrow(d, (1700, 420), (260, 420), ORANGE, 6, 24)
            center_text(d, 980, 380, "older tokens: fainter memory", 36, ORANGE, True)
            center_text(d, 1500, 470, "newest: clearest", 32, GREEN)
        if step >= 1:
            d.line([(150, 700), (1850, 700)], fill=DIM, width=3)
            d.text((100, 770), "weight on each token in the context z(t)", font=font(30), fill=GREY)
        if step >= 3:
            box(d, (1180, 780, 1820, 990), "", fill=CARD, outline=EDGE)
            text_block(d, (1210, 795), "Whole past counts.\nNearer tokens weigh more (|w| < 1).\nCausal: no future tokens.", 32, INK, maxw=580)
        if step >= 2:
            d.text((100, 820), "example: w = 0.5, w' = 0.7", font=font(30), fill=ORANGE)
    return p

def chain_state_boxes(d, upto, expl):
    pass

def p_chain(step):
    xs_s = [170, 640, 1110, 1580]
    def p(d, im):
        eqs = [
            [(r"\mathbf{s}_1=\mathbf{x}_1+w\,\mathbf{s}_0=", INK), (r"\mathbf{x}_1", PINK)],
            [(r"\mathbf{s}_2=\mathbf{x}_2+w\,\mathbf{s}_1=", INK), (r"\mathbf{x}_2+w\,\mathbf{x}_1", PINK)],
            [(r"\mathbf{s}_3=\mathbf{x}_3+w\,\mathbf{s}_2=", INK), (r"\mathbf{x}_3+w\,\mathbf{x}_2+w^2\,\mathbf{x}_1", PINK)],
        ]
        for k in range(min(step, 3)):
            formula(im, (110, 175 + k * 85), eqs[k], 58, maxw=1500)
        y = 560
        bw = 170
        blk(d, xs_s[0], y, bw, 100, "s0 = 0", CYAN, PALE_TE, 36)
        words = [("x1", "I"), ("x2", "am"), ("x3", "happy")]
        for k in range(1, 4):
            if step >= k:
                xa, xb = xs_s[k - 1] + bw, xs_s[k]
                xm = (xa + xb) / 2
                arrow(d, (xa, y + 50), (xm - 40, y + 50), GREY, 5, 16)
                center_text(d, xa + 62, y + 10, "x w", 32, ORANGE, True)
                circle(d, (xm, y + 50), 38, CARD, ORANGE, 4)
                center_text(d, xm, y + 48, "+", 50, ORANGE, True)
                arrow(d, (xm + 38, y + 50), (xb - 4, y + 50), GREY, 5, 16)
                blk(d, xb, y, bw, 100, f"s{k}", CYAN, PALE_TE, 38)
                cell(d, xm - 100, 790, 200, 84, f"{words[k - 1][0]}: {words[k - 1][1]}", PALE_GR, GREEN, 34, INK, True)
                arrow(d, (xm, 788), (xm, y + 90), GREEN, 5, 16)
        if step >= 4:
            caption_box(d, "w = 0.5, x = (1, 2, 4): s1 = 1, s2 = 2 + 0.5 = 2.5, s3 = 4 + 1.25 = 5.25. Newest word weight 1, older words faded by w, w squared.", 895, 1000, 31)
    return p

def p_lin_ex(step):
    def p(d, im):
        text_block(d, (100, 165), "Two numbers per vector. W_C = identity; W_D lets the two numbers affect each other.", 36, INK, True, maxw=1700)
        d.text((100, 270), "W_D", font=font(38, True), fill=ORANGE)
        grid(d, 100, 330, [[0.5, 0.1], [0.0, 0.5]], 130, 90, fill=PALE_OR, outline=ORANGE, size=38)
        d.text((395, 385), "x", font=font(44), fill=GREY)
        d.text((460, 270), "s1", font=font(38, True), fill=CYAN)
        colvec(d, 460, 330, [1, 1], 110, 90, outline=CYAN, size=38)
        d.text((600, 385), "=", font=font(44), fill=GREY)
        d.text((680, 270), "W_D s1", font=font(38, True), fill=PINK)
        colvec(d, 680, 330, [0.6, 0.5], 150, 90, fills=[PALE_PK, PALE_PK], outline=PINK, size=38)
        d.text((870, 385), "+", font=font(44), fill=GREY)
        d.text((950, 270), "W_C x2", font=font(38, True), fill=GREEN)
        colvec(d, 950, 330, [0, 2], 150, 90, fills=[PALE_GR, PALE_GR], outline=GREEN, size=38)
        d.text((1140, 385), "=", font=font(44), fill=GREY)
        d.text((1220, 270), "s2", font=font(38, True), fill=CYAN)
        colvec(d, 1220, 330, [0.6, 2.5], 150, 90, fills=[PALE_TE, PALE_TE], outline=CYAN, size=38)
        text_block(d, (100, 560), "W_D s1: 0.5 x 1 + 0.1 x 1 = 0.6  and  0.0 x 1 + 0.5 x 1 = 0.5.   Then add x2 = (0, 2):  (0.6, 2.5).", 36, INK, maxw=1700)
        if step >= 1:
            box(d, (100, 680, 1820, 810), "The off-diagonal 0.1 means: the second number of the old state leaks into the first number of the new state. Full matrices let dimensions depend on each other.", fill=PALE_TE, outline=TEAL, size=36)
            caption_box(d, "Scalar special case: W_A = w', W_B = w, W_C = 1, W_D = w gives exactly the exponential moving average.", 860, 990, 36)
    return p

def p_tanh(step):
    def p(d, im):
        hdr = ["t", "x(t)", "W_C x + W_D s(t-1)", "s(t) = tanh(...)"]
        xs = [100, 190, 380, 790]
        ws = [90, 190, 410, 330]
        for i, h_ in enumerate(hdr):
            cell(d, xs[i], 190, ws[i], 80, h_, PALE_PU, PURPLE, 26, PURPLE, True)
        rows = [("1", "1", "1 + 0.5 x 0 = 1.0", "0.7616"), ("2", "-1", "-1 + 0.5 x 0.7616 = -0.6192", "-0.5506"), ("3", "2", "2 + 0.5 x (-0.5506) = 1.7247", "0.9384")]
        for r, row in enumerate(rows[:min(step + 1, 3)]):
            for i, v in enumerate(row):
                cell(d, xs[i], 280 + r * 90, ws[i], 80, v, CARD, (GREEN if i == 3 else EDGE), 28, (GREEN if i == 3 else INK), i == 3)
        d.text((100, 570), "scalars, W_C = 1, W_D = 0.5, s0 = 0", font=font(30), fill=GREY)
        ox, oy, sx, sy = 1480, 400, 100, 160
        d.line([(1180, oy), (1800, oy)], fill=DIM, width=2)
        d.line([(ox, 230), (ox, 570)], fill=DIM, width=2)
        d.line([(ox + (t_ / 10) * sx, oy - math.tanh(t_ / 10) * sy) for t_ in range(-30, 31)], fill=PINK, width=5)
        d.text((1200, 190), "tanh: squashes into -1 ... 1", font=font(30, True), fill=PINK)
        d.line([(1180, oy - sy), (1800, oy - sy)], fill=DIM, width=1)
        d.text((1810, oy - sy - 16), "1", font=font(26), fill=GREY)
        d.text((1810, oy + sy - 16), "-1", font=font(26), fill=GREY)
        if step >= 3:
            box(d, (100, 650, 1820, 800), "Big input, x = 5: tanh(5 + 0.5 x old state) is about 0.9998 if the old state is -0.55, and 0.99996 if it is +0.9. The old memory is almost erased.", fill=PALE_OR, outline=ORANGE, size=34)
            caption_box(d, "Small inputs keep a long memory, large ones overwrite it: the effective context length depends on the data (the slide's intuition).", 850, 995, 34)
    return p

def bullets_low(title, items, y0=270):
    """like engine bullets, but starts lower so the exam badge in the top-right corner stays clear"""
    def f(ctx):
        im, d = base(ctx, title)
        y = y0
        for it in items:
            d.ellipse([100, y + 22, 116, y + 38], fill=PURPLE)
            y = text_block(d, (140, y), it, 48, INK, maxw=W - 340) + 18
        return im
    return f

# ======================================================================
# painters: the unrolled RNN (slides 21-32)
# ======================================================================
SX = [110, 500, 890, 1280]          # left edge of s0 .. s3
SW = 150                            # width of a state box
SN_X = 1700                         # left edge of s_N
Y_S = 560                           # state row
def mid(k):                         # x of the plus node between s_(k-1) and s_k
    return (SX[k - 1] + SW + SX[k]) / 2

def plus_node(d, x, y, r=36):
    circle(d, (x, y), r, CARD, ORANGE, 4)
    center_text(d, x, y - 2, "+", 48, ORANGE, True)

def p_unroll(step):
    def p(d, im):
        blk(d, SX[0], Y_S, SW, 100, "s0", CYAN, PALE_TE, 38)
        words = ["x1", "x2", "x3"]
        for k in range(1, min(step, 3) + 1):
            xm = mid(k)
            xa = SX[k - 1] + SW
            arrow(d, (xa, Y_S + 50), (xm - 38, Y_S + 50), GREY, 5, 16)
            center_text(d, (xa + xm - 38) / 2, Y_S + 10, "W_D", 24, PINK, True)
            plus_node(d, xm, Y_S + 50)
            arrow(d, (xm + 38, Y_S + 50), (SX[k] - 4, Y_S + 50), GREY, 5, 16)
            center_text(d, (xm + 38 + SX[k]) / 2 - 4, Y_S + 10, "sigma", 22, ORANGE, True)
            blk(d, SX[k], Y_S, SW, 100, f"s{k}", CYAN, PALE_TE, 38)
            cell(d, xm - 70, 780, 140, 80, words[k - 1], PALE_GR, GREEN, 36, INK, True)
            arrow(d, (xm, 778), (xm, Y_S + 90), GREEN, 5, 16)
            center_text(d, xm + 46, 720, "W_C", 30, GREEN, True)
        if step >= 4:
            arrow(d, (SX[3] + SW, Y_S + 50), (SN_X - 4, Y_S + 50), GREY, 5, 16)
            center_text(d, (SX[3] + SW + SN_X) / 2, Y_S + 8, "...", 40, GREY, True)
            blk(d, SN_X, Y_S, SW, 100, "sN", CYAN, PALE_TE, 38)
            box(d, (110, 190, 1810, 330), "", fill=CARD, outline=EDGE)
            text_block(d, (150, 210), "The same cell is copied once per token. The SAME W_C, W_D and sigma are used in every copy: weight sharing across time.", 36, INK, maxw=1620)
        formula(im, (960, 940), r"\mathbf{s}_t=\sigma\!\left(W_C\,\mathbf{x}_t+W_D\,\mathbf{s}_{t-1}\right)", 62, "mm", maxw=1400)
    return p

def p_rnn(mode, nz=3, loss=False, sizes=False):
    """mode: 'full' (input and output at every step), 'm2one', 'one2m'"""
    ys, yz, yl, yx = 570, 340, 170, 800
    def p(d, im):
        blk(d, SX[0], ys, SW, 100, "s0", CYAN, PALE_TE, 38)
        steps = [1, 2, 3]
        for k in steps:
            xm = mid(k); xa = SX[k - 1] + SW
            arrow(d, (xa, ys + 50), (xm - 38, ys + 50), GREY, 5, 16)
            plus_node(d, xm, ys + 50)
            arrow(d, (xm + 38, ys + 50), (SX[k] - 4, ys + 50), GREY, 5, 16)
            blk(d, SX[k], ys, SW, 100, f"s{k}", CYAN, PALE_TE, 38)
            has_x = (mode != "one2m") or k == 1
            if has_x:
                cell(d, xm - 70, yx, 140, 80, f"x{k}", PALE_GR, GREEN, 36, INK, True)
                arrow(d, (xm, yx - 2), (xm, ys + 90), GREEN, 5, 16)
        arrow(d, (SX[3] + SW, ys + 50), (SN_X - 4, ys + 50), GREY, 5, 16)
        center_text(d, (SX[3] + SW + SN_X) / 2, ys + 8, "...", 40, GREY, True)
        blk(d, SN_X, ys, SW, 100, "sN", CYAN, PALE_TE, 38)
        if mode == "full":
            idx = [1, 2, 3, 4]
        elif mode == "m2one":
            idx = [4]
        else:
            idx = [1, 2, 3, 4]
        for j in idx:
            if mode == "full" and j > nz: continue
            if j <= 3:
                xm = mid(j)
                if mode == "one2m" and j == 1:
                    pass
                blk(d, xm - 70, yz, 140, 80, f"z{j}" if j < 4 else "zN", ORANGE, PALE_OR, 38)
                arrow(d, (SX[j - 1] + SW // 2, ys - 2), (xm - 40, yz + 82), PINK, 4, 14)
                if mode != "m2one":
                    center_text(d, SX[j - 1] + SW // 2 + 10, 480, "W_B", 26, PINK, True)
                if mode == "full" or (mode == "one2m" and j == 1):
                    arrow(d, (xm + 62, yx - 2), (xm + 40, yz + 82), CYAN, 4, 14)
                    center_text(d, xm + 98, 700, "W_A", 26, CYAN, True)
                if loss:
                    blk(d, xm - 60, yl, 120, 70, "L", NAVY, PALE_PU, 36)
                    arrow(d, (xm, yz - 2), (xm, yl + 72), NAVY, 4, 14)
            else:
                blk(d, SN_X + 5, yz, 140, 80, "zN", ORANGE, PALE_OR, 38)
                arrow(d, (SN_X + SW // 2, ys - 2), (SN_X + SW // 2, yz + 82), PINK, 4, 14)
                if loss:
                    blk(d, SN_X + 15, yl, 120, 70, "L", NAVY, PALE_PU, 36)
                    arrow(d, (SN_X + SW // 2, yz - 2), (SN_X + SW // 2, yl + 72), NAVY, 4, 14)
        if mode == "m2one":
            d.text((110, 340), "only the LAST output counts", font=font(34, True), fill=ORANGE)
        if sizes:
            pass
        formula(im, (700, 930), r"\mathbf{s}_t=\sigma(W_C\mathbf{x}_t+W_D\mathbf{s}_{t-1})", 52, "mm", maxw=900)
        formula(im, (1500, 930), r"\mathbf{z}_t=W_A\mathbf{x}_t+W_B\mathbf{s}_{t-1}", 52, "mm", maxw=800)
    return p

# ======================================================================
# painters: power of W and challenges
# ======================================================================
def p_pow(step):
    def p(d, im):
        text_block(d, (100, 170), "Same numbers as week 7: a weight multiplied L - 1 times (L tokens = L layers sharing W).", 34, INK, True, maxw=1700)
        heads = ["L", "w = 0.9", "w = 1.1", "w = 0.5", "w = 2"]
        xs = [100, 400, 780, 1160, 1480]
        ws = [270, 350, 350, 290, 290]
        for i, h_ in enumerate(heads):
            cell(d, xs[i], 260, ws[i], 70, h_, PALE_PU, PURPLE, 34, PURPLE, True)
        rows = [("3", "0.81", "1.21", "0.25", "4"), ("10", "0.39", "2.36", "0.002", "512"), ("50", "0.006", "107", "~0", "huge")]
        for r, row in enumerate(rows if step >= 2 else rows[:1]):
            for i, v in enumerate(row):
                bad = r == 2 and i in (1, 2, 3, 4)
                cell(d, xs[i], 340 + r * 80, ws[i], 70, v, CARD, (RED if bad else EDGE), 36, (RED if bad else INK), bad)
        if step >= 3:
            box(d, (100, 640, 920, 830), "Vanishing: the gradient at the first tokens is about 0, so the network cannot learn from the start of the sentence.", fill=PALE_TE, outline=TEAL, size=32)
            box(d, (980, 640, 1820, 830), "Exploding: huge gradients, huge weight updates, the loss jumps or becomes NaN.", fill=PALE_RE, outline=RED, size=32)
        if step >= 4:
            caption_box(d, "L = 50 tokens is a short paragraph. Real texts have hundreds of tokens, so the effect is worse.", 870, 990, 34)
    return p

def p_seq(step):
    def p(d, im):
        d.text((100, 180), "RNN: one step after the other", font=font(40, True), fill=PINK)
        for k in range(4):
            x = 200 + k * 420
            blk(d, x, 260, 200, 90, f"s{k + 1}", CYAN, PALE_TE, 38)
            center_text(d, x + 100, 385, f"time {k + 1}", 28, GREY)
            if k < 3:
                arrow(d, (x + 200, 305), (x + 420, 305), PINK, 5, 18)
        if step >= 1:
            center_text(d, 960, 450, "s(t) needs s(t-1): step 4 must WAIT for step 3, which waits for step 2 ...", 34, PINK, True)
            d.text((100, 530), "Convolution (week 7): every token independent of the others", font=font(40, True), fill=GREEN)
            for k in range(4):
                x = 200 + k * 420
                blk(d, x, 610, 200, 90, f"z{k + 1}", GREEN, PALE_GR, 38)
            center_text(d, 960, 740, "all outputs can be computed at the same time on parallel hardware (GPU)", 34, GREEN, True)
        if step >= 2:
            caption_box(d, "RNN training is sequential: no parallelism over time. New state-space models (for example Mamba) were designed to fix this.", 800, 960, 34)
    return p

def p_modes(step):
    cards = [("Many to many", "an input and an output (and loss) at every step", "tag every word; predict the next word", CYAN),
             ("Many to one", "read the whole sequence, one output at the end", "sentiment of a review (our task)", GREEN),
             ("One to many", "one input at the start, an output at every step", "generate a sequence from one starting item", PINK)]
    def p(d, im):
        for i, (t, s, e, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 200, x + 560, 800), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 225), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 320), s, 36, INK, maxw=500)
            text_block(d, (x + 30, 560), "Example: " + e, 34, c, maxw=500)
    return p

# ---------------- Chapter 6: Exam workshop ----------------
def p_ans_a(step):
    def p(d, im):
        box(d, (100, 230, 930, 620), "", fill=PALE_TE, outline=TEAL, width=4)
        d.text((130, 245), "Vanishing gradients", font=font(42, True), fill=TEAL)
        text_block(d, (130, 320), "The gradients become very small, tending to 0, as we go backward in time.\n\nResult: the network stops learning the early parts of the sequence (long-term dependencies are lost).", 34, INK, maxw=770)
        if step >= 1:
            box(d, (990, 230, 1820, 620), "", fill=PALE_RE, outline=RED, width=4)
            d.text((1020, 245), "Exploding gradients", font=font(42, True), fill=RED)
            text_block(d, (1020, 320), "The gradients become huge, tending to infinity or NaN.\n\nResult: aggressive weight updates, instability, the optimization collapses.", 34, INK, maxw=770)
        if step >= 2:
            caption_box(d, "3 points. Say: what happens to the gradient value, and where (backward in time), and the consequence for training.", 680, 820, 34)
    return p

def p_model(step):
    items = [("1", "Same W_D at every time step (parameter sharing).", CYAN),
             ("2", "BPTT over L steps: s_t depends on s_(t-L) through W_D (times sigma-prime) multiplied L times: a power of W_D.", GREEN),
             ("3", "Eigenvalues of W_D smaller than 1: the power goes to 0 (vanishing). Larger than 1: the power goes to infinity (exploding).", ORANGE)]
    def p(d, im):
        for i, (n, t, c) in enumerate(items[:step]):
            y = 230 + i * 190
            box(d, (100, y, W - 100, y + 165), "", fill=CARD, outline=c, width=4)
            d.text((130, y + 45), n, font=font(70, True), fill=c)
            text_block(d, (220, y + 25), t, 38, INK, maxw=1520)
        if step >= 4:
            caption_box(d, "Write it in 3 short sentences like this. Convoluted answers lose points.", 830, 960, 36)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      ("Welcome back. This is lecture eight, video nineteen a. "
      "We turn words into numbers, see why a plain convolution is not enough for language, and meet the recurrent network: "
      "how it is drawn, how it is trained, and why its gradients vanish or explode. At the end we solve a full question from the lecturer's Moed B exam. "
      "Video nineteen b covers attention and the Transformer."),
      chapter="Welcome", pause=1.0),
]

SCENES += [
    S(bullets("Today's question", [
        "A review says: \"I am happy with my computer\". Is it positive or negative?",
        "A network only multiplies numbers. How do we feed it words?",
        "And how can it use a word that appeared far earlier, such as \"ball\" when it reads \"it\"?",
        "  This video: tokens, one-hot vectors, embeddings, then the recurrent state, a memory that is updated one word at a time."]),
      ("Today's question. A customer writes: I am happy with my computer. Positive or negative? "
      "A network only multiplies and adds numbers, so problem one is how to feed it words. Problem two is memory: "
      "in Jack has a ball, he gave it to Bob, the word it refers to ball, several words back. How can a network look back that far, cheaply? "
      "With a small piece of memory called the state.")),
]

SCENES += [
    S(custom("Where we are", p_where(3)),
      ("We are in the deep learning stage, week eight, after very deep networks, residual blocks and convolution in week seven, up to video sixteen b. "
      "Videos seventeen and eighteen were exam practice for weeks one to seven. Our running example now: the review I am happy with my computer.")),
]

SCENES += [
    S(custom("What you need first (1/2): very deep networks", p_recap_power(0)),
      ("Two ideas from week seven come back. First, the gradient in a very deep network. "
      "If every layer uses the same weight w, the gradient reaching the first weight contains w multiplied by itself L minus one times, where L is the number of layers. "
      "Remember this power: it is the recurrent network's trouble later in this video.")),
]

SCENES += [
    S(custom("What you need first (1/2): very deep networks", p_recap_power(1)),
      ("Numbers. "
      "With w equal to zero point nine, the factor is zero point eight one after three layers, zero point three nine after ten, and zero point zero zero six after fifty: "
      "almost gone. With w equal to one point one: one point two one, two point three six, and about one hundred and seven after fifty layers. "
      "That is the exploding gradient. Important for the exam: The lecturer's Moed B question asks why this repeated power appears in recurrent networks."), exam="Moed B Q2(b): the repeated power"),
]

SCENES += [
    S(custom("What you need first (1/2): very deep networks", p_recap_power(2)),
      ("Week seven gave two fixes. Exploding gradients: clip the gradient, capping every coordinate. Vanishing gradients: "
      "use a residual block, which adds the input back, x plus f of x. That was video fifteen.")),
]

SCENES += [
    S(custom("What you need first (2/2): convolution on tokens", p_recap_conv(0)),
      ("The second idea: convolution. Cut the input into tokens: six tokens, one number each: one, two, zero, three, one, two. "
      "A convolution looks at a small window of neighbouring tokens at a time.")),
]

SCENES += [
    S(custom("What you need first (2/2): convolution on tokens", p_recap_conv(1)),
      ("Take a window of three tokens, the first is one, two, zero. Multiply place by place with a small list of weights, here one, zero, minus one, and add. "
      "The same weights are used at every window position: we slide them along.")),
]

SCENES += [
    S(custom("What you need first (2/2): convolution on tokens", p_recap_conv(2)),
      "First window: one times one, plus two times zero, plus zero times minus one, equals one. Six tokens and a window of three give four outputs."),
]

SCENES += [
    S(custom("What you need first (2/2): convolution on tokens", p_recap_conv(3)),
      ("The other windows give minus one, minus one, one. The output: one, minus one, minus one, one. The big win: "
      "only three weights, whatever the input length. We now apply this to words.")),
]

SCENES += [
    S(custom("The task: sentiment of a sentence", p_task(0)),
      "Here is the task that runs through the whole lecture. The review is a sentence, six words long: I, am, happy, with, my, computer.",
      chapter="Words to vectors"),
]

SCENES += [
    S(custom("The task: sentiment of a sentence", p_task(1)),
      "We want a classifier that reads it and outputs a label y: one for a positive review, zero for a negative one. Like the sick or healthy patient, but the input is a sentence, not a temperature."),
]

SCENES += [
    S(custom("The task: sentiment of a sentence", p_task(2)),
      "And that is the difficulty. A temperature is a number, but a word is not. A neural network multiplies and adds numbers. So we turn each word into a vector, in three steps: ids, one-hot vectors, embeddings."),
]

SCENES += [
    S(custom("Step 1: tokenization", p_tokenize(0)),
      ("Think of a library. Every book has a unique catalogue number. We do the same for words: a dictionary with one unique id for every possible word. "
      "One for a, two for apple, three for bob, four for cat, and so on, up to d words.")),
]

SCENES += [
    S(custom("Step 1: tokenization", p_tokenize(1)),
      "Next, we cut the sentence into pieces called tokens. For text, the simplest tokenizer just splits the sentence on the space character. Our review becomes six tokens: I, am, happy, with, my, computer."),
]

SCENES += [
    S(custom("Step 1: tokenization", p_tokenize(2)),
      "Now we replace every token by its dictionary id. On the slide, the sentence becomes thirty-four, five, fifty-six, seventy-eight, twelve, ninety-one: six words, six ids, in the same order."),
]

SCENES += [
    S(custom("Step 1: tokenization", p_tokenize(3)),
      "Two warnings. This tokenizer is case sensitive: a capital I and a small i are different words. And these ids come from an imaginary big dictionary; the next slides use a tiny one, so the numbers will not match."),
]

SCENES += [
    S(custom("Step 2: the one-hot representation", p_onehot(0)),
      ("An id is just a label: word fifty-six is not bigger than word five, so we cannot feed it into a network. "
      "Think of a hotel with d rooms and exactly one light on. The one-hot vector of the word with id i has d numbers: a one in position i, zeros elsewhere. "
      "With three words: happy is one, zero, zero; glad is zero, one, zero; computer is zero, zero, one."),
      ),
]

SCENES += [
    S(custom("Step 2: the one-hot representation", p_onehot(1)),
      "With a real dictionary of fifty thousand words, each word becomes a vector of fifty thousand numbers, and only one of them is a one. That is long and mostly empty."),
]

SCENES += [
    S(custom("Step 2: the one-hot representation", p_onehot(2)),
      ("A deeper problem: "
      "any two different one-hot vectors differ in exactly two places, so the distance between any two words is the square root of two, about one point four one. "
      "Happy and glad, nearly the same in meaning, look exactly as different as happy and computer. A one-hot vector cannot express similarity.")),
]

SCENES += [
    S(custom("Step 3: the embedding layer", p_embed(0)),
      ("The fix is a linear layer applied to the one-hot vector. Its weight matrix E is a table with one column for every word. "
      "Each column is the embedding of that word: short, here only two numbers, and dense, with no empty slots. Here the dictionary is: "
      "one happy, two glad, three computer.")),
]

SCENES += [
    S(custom("Step 3: the embedding layer", p_embed(1)),
      ("The layer computes e equals E times x, where x is the one-hot vector and e is the embedding. "
      "Take the word glad, whose one-hot vector is zero, one, zero, and multiply E by it.")),
]

SCENES += [
    S(custom("Step 3: the embedding layer", p_embed(2)),
      ("Row by row: point nine times zero, plus point eight times one, plus minus point seven times zero, is point eight. "
      "Point two times zero, plus point three times one, plus point nine times zero, is point three. "
      "The result, point eight, point three, is exactly column two of E.")),
]

SCENES += [
    S(custom("Step 3: the embedding layer", p_embed(3)),
      ("So we never need to multiply. Multiplying by a one-hot vector just picks out one column. The embedding layer is a table lookup: "
      "for word i, read column e sub i. The entries of E are weights, learned by backpropagation like all weights.")),
]

SCENES += [
    S(custom("Worked example: embedding lookup", p_embed_plot(0)),
      ("This is the lecture's worked example: the same dictionary and matrix E. Draw each embedding as an arrow in the plane. "
      "Happy points to the right, at point nine, point two. Glad is almost the same direction, at point eight, point three. "
      "Computer points up and to the left, at minus point seven, point nine.")),
]

SCENES += [
    S(custom("Worked example: embedding lookup", p_embed_plot(1)),
      "Compare with the one-hot vectors. There, every pair of words is at distance the square root of two, which is one point four one four. Happy and glad, happy and computer, glad and computer: all the same."),
]

SCENES += [
    S(custom("Worked example: embedding lookup", p_embed_plot(2)),
      ("Now the embeddings. Happy and glad are only point one four apart: the difference is point one and minus point one. "
      "Happy and computer are one point seven five apart, and glad and computer one point six two. "
      "The two sentiment words sit close together, and computer is far.")),
]

SCENES += [
    S(custom("Worked example: embedding lookup", p_embed_plot(3)),
      "These numbers pretend that training has already happened: in real training E starts random, and backpropagation moves the columns until similar words are close."),
]

SCENES += pause_question(
    "A dictionary has 10,000 words and every word gets a 50-dimensional embedding. How many numbers does the embedding matrix E contain?",
    ["10,000", "500,000", "50", "10,050"], 1,
    "E has one column of 50 numbers for each of the 10,000 words: 50 x 10,000 = 500,000 weights.",
    "Pause and think. A dictionary of ten thousand words, and each word gets an embedding with fifty numbers. How many numbers are in the matrix E?",
    "The answer is B, five hundred thousand. E has one column per word, ten thousand columns, and each column has fifty numbers. Fifty times ten thousand is five hundred thousand weights.")

SCENES += [
    S(custom("1D convolution on a sentence", p_ctx_conv(0)),
      ("Now every word has a vector, so we can build a network. "
      "Last week's convolution works on tokens, and a sentence is a row of tokens, each the embedding of a word. Here each embedding has just three numbers. "
      "Think of reading through a small window that shows a few neighbouring words at a time."),
      chapter="Convolution on text"),
]

SCENES += [
    S(custom("1D convolution on a sentence", p_ctx_conv(1)),
      ("Pick the token with, and a window of three tokens centred on it. The number g is the half window, so the window has two g plus one tokens: "
      "here g is one. The context of token i is the three embeddings stacked into one tall column, nine numbers.")),
]

SCENES += [
    S(custom("1D convolution on a sentence", p_ctx_conv(2)),
      ("A weight matrix W maps this tall column to the output features of token i. As in week seven, the same W is used for every token i: "
      "the shared weight matrix.")),
]

SCENES += derivation_steps("1D convolution on text", [
    (r"\mathbf{c}_i=[\,\mathbf{x}_{i-g},\ \dots,\ \mathbf{x}_i,\ \dots,\ \mathbf{x}_{i+g}\,]^{T}", "the context of token i: the 2g+1 embeddings around it, stacked into one column",
     ("In symbols. The context of token i, c sub i, is x sub i minus g, up to x sub i, up to x sub i plus g, stacked into one tall column. "
      "Here x sub i is the embedding of token i, and g is the half window.")),
    (r"\mathbf{z}_i=W\,\mathbf{c}_i", "the output features of token i: the SAME matrix W for every i",
     ("And the output for token i is z sub i equals W times c sub i, the same W for all i. The price: "
      "if the embedding has m numbers and the output has n, then W is n by two g plus one times m. It grows with the window. "
      "For n and m equal to one hundred and g equal to two, that is fifty thousand weights.")),
], legend=[(r"\mathbf{x}_i", "embedding of token i"), (r"g", "half window (2g+1 tokens)"), (r"\mathbf{c}_i", "context: stacked window"), (r"W", "shared weight matrix"), (r"\mathbf{z}_i", "output of token i")], size=62)

SCENES += [
    S(custom("Non-linearity and skip connection", p_skip(0)),
      "As in week seven, we add a non-linearity after a convolution: the ReLU, which turns negative numbers to zero. Here x is the input, first a convolution with weights W one, then the ReLU."),
]

SCENES += [
    S(custom("Non-linearity and skip connection", p_skip(1)),
      "Then a second convolution with its own weights, W two."),
]

SCENES += [
    S(custom("Non-linearity and skip connection", p_skip(2)),
      ("And a skip connection: we carry the input x around the block unchanged, and add it to the result. Think of a motorway bypass beside a winding road: "
      "the input can always travel on the bypass untouched.")),
]

SCENES += [
    S(custom("Non-linearity and skip connection", p_skip(3)),
      ("The block is f of x equals conv W two of ReLU of conv W one of x, plus x: the residual block from video fifteen. One trap: "
      "on this slide t counts layers, but from the next chapter t means time.")),
]

SCENES += [
    S(custom("Averaging the window", p_avg(0)),
      "Big windows are expensive, because W grows with the window. A cheaper idea: take three neighbours with two numbers each: two, six; four, three; and nine, zero."),
]

SCENES += [
    S(custom("Averaging the window", p_avg(1)),
      ("Before using W, average the window. Think of mixing three paints. First number: two plus four plus nine, divided by three, is five. Second: "
      "six plus three plus zero, divided by three, is three. The context is the single vector five, three, as short as one embedding.")),
]

SCENES += derivation_steps("Averaging the context", [
    (r"\mathbf{c}_i=\frac{1}{2g+1}\sum_{j=-g}^{g}\mathbf{x}_{i+j}", "the average of the 2g+1 embeddings in the window",
     "In symbols: c sub i equals one over two g plus one, times the sum over j from minus g to g of x sub i plus j. That is exactly the average we just computed."),
    (r"\mathbf{z}_i=W\,\mathbf{c}_i", "W now acts on ONE averaged embedding, so its size does not depend on g",
     "And then the output is again W times c sub i. But now W only sees one averaged embedding, so it is n by m, whatever the window."),
], legend=[(r"j", "offset from token i"), (r"g", "half window"), (r"\mathbf{x}_{i+j}", "embedding at offset j"), (r"W", "n x m weight matrix")], size=62)

SCENES += [
    S(custom("Averaging the window", p_avg(2)),
      ("Compare sizes. A plain convolution with n and m equal to one hundred and g equal to two needs one hundred times five times one hundred: "
      "fifty thousand weights. Averaging first needs one hundred times one hundred: ten thousand, even for a huge window. "
      "This is the lecture's way to scale to a large context. The slide calls it a separable convolution, not the usual meaning of that name: "
      "remember, average first, then a linear layer.")),
]

SCENES += [
    S(custom("Averaging the window", p_avg(3)),
      "But there is a price. Every token in the window counts exactly the same, so the order inside the window is lost. Reverse the three tokens, and the average is still five, three. "),
]

SCENES += [
    S(custom("Weighted average context", p_wavg(0)),
      ("A natural improvement: instead of one third each, learn one weight alpha for each position in the window, alpha minus g up to alpha g. "
      "Say alpha is point two, point five, point three: the middle token counts most.")),
]

SCENES += [
    S(custom("Weighted average context", p_wavg(1)),
      ("The context becomes the sum over j of alpha sub j times x sub i plus j. First number: "
      "point two times two, plus point five times four, plus point three times nine, is point four plus two plus two point seven, equals five point one. "
      "Second number: one point two plus one point five plus zero, equals two point seven. The output is again W times this context.")),
]

SCENES += [
    S(custom("Weighted average context", p_wavg(2)),
      "Different positions now have different weights, so some order survives. But the weights are learned once, then fixed for every sentence. A slide typo: the last weight is written alpha sub d, but it should be alpha sub g."),
]

SCENES += [
    S(custom("Why averaging is not enough", p_notenough(0)),
      ("Here is why that is not good enough. Sentence one: Jack has a ball, he gave it to Bob. Reading it, the word it refers to ball, three places back. "
      "So the weight alpha at minus three should be large: it should land on ball."),
      exam=None),
]

SCENES += [
    S(custom("Why averaging is not enough", p_notenough(1)),
      ("Sentence two: Jack has a ball, on a cloudy day, he gave it to Bob. It still refers to ball. "
      "But the learned weight is the same fixed alpha at minus three, and three places back from it is now the word day. The weight lands on the wrong word.")),
]

SCENES += [
    S(custom("Why averaging is not enough", p_notenough(2)),
      ("To be right here we would need the weight at minus seven. "
      "But one fixed set of weights cannot be alpha minus three in one sentence and alpha minus seven in another. The conclusion of the lecture: "
      "the context should depend on the sentence itself. Two answers follow: the recurrent network now, and attention in video nineteen b.")),
]

SCENES += [
    S(custom("Recurrent networks: infinite context, cheaply", p_ema(0)),
      ("How can a network use the whole past of a sentence, without a fixed window and without paying for it? Think of your memory of a conversation: "
      "the last sentence is clear, and what was said ten minutes ago is faint. Memory fades smoothly with age. Let's copy that. "
      "Here are the tokens up to time t: x sub t is the newest."),
      chapter="The recurrent idea"),
]

SCENES += derivation_steps("The exponential moving average", [
    (r"\mathbf{z}_t=w'\,\mathbf{x}_t+\sum_{i=1}^{t-1}w^{i}\,\mathbf{x}_{t-i}", "the context at time t: the newest token with weight w', the token i steps back with weight w to the power i",
     ("The context at time t is z sub t equals w prime times x sub t, plus the sum over i from one to t minus one of w to the power i, times x sub t minus i. "
      "The newest token has weight w prime, one step back w, two steps back w squared, and so on. This is an exponential moving average.")),
], legend=[(r"t", "time: position of the token"), (r"\mathbf{x}_t", "the token (embedding) at time t"), (r"w", "decay: fade per step"), (r"w'", "weight of the newest token"), (r"\mathbf{z}_t", "the context at time t")], size=62)

SCENES += [
    S(custom("Recurrent networks: infinite context, cheaply", p_ema(1)),
      ("Here are the weights as bars. The newest token gets w prime, the one before gets w, then w squared, w cubed, w to the fourth, and so on. "
      "If the absolute value of w is below one, the bars shrink as we go back.")),
]

SCENES += [
    S(custom("Recurrent networks: infinite context, cheaply", p_ema(2)),
      "A number example. Take w equal to point five, and w prime equal to point seven. The weights from newest to oldest are point seven, point five, point two five, point one two five, point zero six two five. "),
]

SCENES += [
    S(custom("Recurrent networks: infinite context, cheaply", p_ema(3)),
      ("Two properties from the slide. One: the context is the entire sequence, with nearer tokens weighing more. Two: it is causal. "
      "Only the past and the present affect z sub t, never the future. It sounds expensive, since the sum grows with t. A trick makes it cheap.")),
]

SCENES += derivation_steps("Fast update: keep the past in a state", [
    (r"\mathbf{s}_t=\sum_{i=0}^{t-1}w^{i}\,\mathbf{x}_{t-i}", "define the state: the same sum, but starting at i = 0, so the newest token has weight 1",
     "Define a new quantity called the state, s sub t. It is the same kind of sum, but starting from i equals zero, so the newest token has weight one. The state stores the past."),
    (r"w\,\mathbf{s}_{t-1}=\sum_{i=0}^{t-2}w^{i+1}\,\mathbf{x}_{t-1-i}=\sum_{j=1}^{t-1}w^{j}\,\mathbf{x}_{t-j}", "multiply the old state by w, then rename j = i + 1",
     ("Now take the old state, s sub t minus one, and multiply by w: every weight gets one more factor of w. "
      "Rename j equal to i plus one, and the sum becomes the sum over j from one to t minus one of w to the j times x sub t minus j. "
      "That is exactly the long sum in the context formula.")),
], legend=[(r"\mathbf{s}_t", "state: summary of the past up to t"), (r"\mathbf{x}_t", "token at time t"), (r"w", "decay"), (r"w'", "weight of newest token in z"), (r"\mathbf{z}_t", "the context / prediction")], size=60)

SCENES += derivation_steps("Fast update: the state update", [
    (r"\mathbf{z}_t=w'\,\mathbf{x}_t+w\,\mathbf{s}_{t-1}", "so the context needs only the newest token and the old state",
     "So the context is z sub t equals w prime times x sub t, plus w times the old state. Just two terms. We never go back through the sequence."),
    (r"\mathbf{s}_t=\mathbf{x}_t+w\,\mathbf{s}_{t-1}", "the state update: new state = new token + w times old state",
     ("The state itself is updated the same way: s sub t equals x sub t plus w times s sub t minus one. "
      "The newest token enters with weight one, and everything older gets one more factor of w. This is the state update. "
      "Each step costs a constant number of operations, however long the past is.")),
    (r"z_3=0.7\cdot4+0.5\cdot2.5=4.05", "w' = 0.7, w = 0.5, tokens 1, 2, 4: s_2 = 2 + 0.5 x 1 = 2.5. The direct sum 0.7 x 4 + 0.5 x 2 + 0.25 x 1 is also 4.05",
     ("Check with numbers: tokens one, two, four, w prime point seven, w point five. "
      "The state after two tokens is two plus point five times one, equals two point five. "
      "Then z three is point seven times four plus point five times two point five: two point eight plus one point two five, equals four point oh five. "
      "The long way, point seven times four, plus point five times two, plus point two five times one, is also four point oh five.")),
], legend=[(r"\mathbf{s}_t", "state: summary of the past up to t"), (r"\mathbf{x}_t", "token at time t"), (r"w", "decay"), (r"w'", "weight of newest token in z"), (r"\mathbf{z}_t", "the context / prediction")], size=60)

SCENES += [
    S(custom("The state, one word at a time", p_chain(0)),
      ("Now we can watch the state work on our review. The rule: new state equals new word plus w times old state. Before reading anything, the state is empty: "
      "s zero equals zero. Think of a rolling snowball: it picks up each new word, and the older snow melts.")),
]

SCENES += [
    S(custom("The state, one word at a time", p_chain(1)),
      "Read the first word, I. The old state is multiplied by w, and added to x one. Since the old state is zero, s one is just x one."),
]

SCENES += [
    S(custom("The state, one word at a time", p_chain(2)),
      "Read am. Now s two equals x two plus w times s one, which is x two plus w times x one. The older word I has been multiplied by w once."),
]

SCENES += [
    S(custom("The state, one word at a time", p_chain(3)),
      "Read happy. s three is x three plus w s two, which expands to x three, plus w times x two, plus w squared times x one. Older words fade: the word I was multiplied twice."),
]

SCENES += [
    S(custom("The state, one word at a time", p_chain(4)),
      ("A number check with w equal to point five. With one-number tokens one, two, four: "
      "s one is one, s two is two plus point five, equal to two point five, and s three is four plus one point two five, equal to five point two five.")),
]

SCENES += derivation_steps("The linear recurrent layer", [
    (r"\mathbf{s}_t=W_C\,\mathbf{x}_t+W_D\,\mathbf{s}_{t-1}", "state update with full matrices",
     ("The lecture now generalizes. Instead of single numbers, use full matrices. "
      "The state update is s sub t equals W C times x sub t, plus W D times s sub t minus one. W C says how the new token enters the state. "
      "W D says how the old state is carried over.")),
    (r"\mathbf{z}_t=W_A\,\mathbf{x}_t+W_B\,\mathbf{s}_{t-1}", "output (prediction) at time t",
     ("The output at time t is z sub t equals W A times x sub t, plus W B times s sub t minus one. "
      "The scalar case is W A equal w prime, W B equal w, W C equal one, W D equal w. Important: these four matrices are the same at every time step.")),
], legend=[(r"W_A", "token -> output"), (r"W_B", "old state -> output"), (r"W_C", "token -> new state"), (r"W_D", "old state -> new state"), (r"\mathbf{s}_t", "state vector at time t")], size=62)

SCENES += [
    S(custom("The linear recurrent layer: a tiny example", p_lin_ex(0)),
      ("A tiny example, my own. Two numbers in the state. W C is the identity, W D is point five, point one, zero, point five. "
      "After the first token the state is one, one. Carry the old state: W D times s one is point six, point five. Add the new token, say zero, two: "
      "the new state s two is point six, two point five.")),
]

SCENES += [
    S(custom("The linear recurrent layer: a tiny example", p_lin_ex(1)),
      ("Notice the point one outside the diagonal: part of the second number of the old state leaked into the first number of the new one. "
      "That is what the slide means by letting dimensions depend on each other. With the scalar choices, this layer is exactly the exponential moving average.")),
]

SCENES += derivation_steps("The non-linear RNN", [
    (r"\mathbf{s}_t=\sigma\!\left(W_C\,\mathbf{x}_t+W_D\,\mathbf{s}_{t-1}\right)", "the recurrent neural network (RNN): a non-linearity sigma applied to the state update",
     ("Important for the exam: this is the non-linear recurrent neural network, or RNN, word for word in the lecturer's Moed B exam. "
      "Wrap the linear update in a non-linearity sigma, such as a ReLU or a tanh. The state s sub t is the memory of the past. "
      "Because of sigma, the memory no longer fades by a fixed rule: how much the past matters depends on the data. "
      "The same W C, W D and sigma are used at every time step.")),
], legend=[(r"\sigma", "non-linearity (ReLU, tanh, ...)"), (r"W_C", "token -> new state"), (r"W_D", "old state -> new state"), (r"\mathbf{s}_{t-1}", "the previous state"), (r"\mathbf{x}_t", "token at time t")], size=64, exam="Moed B Q2 uses exactly this update")

SCENES += [
    S(custom("The non-linear RNN: a tanh example", p_tanh(0)),
      ("A number example, my own. Scalars, tanh as the non-linearity, W C equal to one, W D equal to point five, empty start state, tokens one, minus one, two. "
      "The tanh squashes any number into the range minus one to one. First token: "
      "one plus point five times zero is one, and tanh of one is point seven six one six.")),
]

SCENES += [
    S(custom("The non-linear RNN: a tanh example", p_tanh(1)),
      ("Second token, minus one. "
      "We add point five times the old state point seven six one six, which is point three eight zero eight, so the input to tanh is minus point six one nine two. "
      "Its tanh is minus point five five zero six.")),
]

SCENES += [
    S(custom("The non-linear RNN: a tanh example", p_tanh(2)),
      "Third token, two. Two plus point five times minus point five five zero six is one point seven two four seven, and tanh of that is point nine three eight four. The state is now close to one."),
]

SCENES += [
    S(custom("The non-linear RNN: a tanh example", p_tanh(3)),
      ("Why is this adaptive? For large inputs, tanh is flat near one. "
      "A strong token, say x equal to five, gives about point nine nine nine eight whatever the old state was (the exact number differs a little, but it is always about one): "
      "the old memory is almost erased. Small inputs keep it. The slide gives this as intuition, not a theorem.")),
]

SCENES += pause_question(
    "Scalar state update s_t = x_t + w s_(t-1), with w = 0.5, s_0 = 0 and tokens x = (2, 4). What is s_2?",
    ["3", "5", "6", "8"], 1,
    "s_1 = 2 + 0.5 x 0 = 2. Then s_2 = 4 + 0.5 x 2 = 5.",
    "Pause and think. The state update is: new state equals new token plus w times the old state. With w equal to point five, an empty start state, and tokens two, four. What is the state after two tokens?",
    "The answer is B, five. After the first token, s one is two plus point five times zero, which is two. After the second token, s two is four plus point five times two, which is five. ")

SCENES += [
    S(custom("The RNN unrolled in time", p_unroll(0)),
      ("Let's draw the network one piece at a time, as the lecture does. Think of a factory with one machine and a conveyor belt of words: "
      "the machine reads a word and passes a note to itself for the next round. Start with the initial state, s zero, a vector of zeros. "
      "Below it we place the tokens."),
      chapter="Unrolling the RNN"),
]

SCENES += [
    S(custom("The RNN unrolled in time", p_unroll(1)),
      ("Step one. The old state s zero goes through the matrix W D into a plus node. The first token x one goes up through W C into the same node. "
      "The sum goes through the non-linearity sigma, and the result is the new state s one.")),
]

SCENES += [
    S(custom("The RNN unrolled in time", p_unroll(2)),
      "Step two is the same machine again: s one goes through W D, token x two goes through W C, add, apply sigma, and out comes s two."),
]

SCENES += [
    S(custom("The RNN unrolled in time", p_unroll(3)),
      "And a third copy for token x three, giving s three. Every copy follows the same formula at the bottom: s sub t equals sigma of W C x sub t plus W D s sub t minus one."),
]

SCENES += [
    S(custom("The RNN unrolled in time", p_unroll(4)),
      ("Continue for all N tokens, up to the final state s N. This picture is the network unrolled in time. The crucial point: "
      "the copies are not different layers. They are the same weights W C, W D and the same sigma, reused at every position. "
      "That is parameter sharing across time, and we will see its price soon.")),
]

SCENES += [
    S(custom("Adding the outputs", p_rnn("full", 1)),
      ("Now add the outputs. At step one, the output z one comes from a second plus node: "
      "the old state s zero goes up through W B, and the token x one through W A. So x one has two arrows leaving it: W C to the state, W A to the output. "
      "On the slides the output uses the previous state, s sub t minus one.")),
]

SCENES += [
    S(custom("Adding the outputs", p_rnn("full", 4)),
      ("The same repeats for z two, z three, up to z N. The two formulas now: "
      "s sub t equals sigma of W C x sub t plus W D s sub t minus one, and z sub t equals W A x sub t plus W B s sub t minus one. "
      "The same four matrices at every step.")),
]

SCENES += [
    S(custom("Adding losses", p_rnn("full", 4, True)),
      ("To train, we need a loss. Put a loss box L above every output. "
      "Each loss compares z sub t with the correct answer at time t, for example the right label for that word. The total loss is the sum. "
      "This picture, with an input, an output and a loss at every step, is called many to many.")),
]

SCENES += [
    S(custom("Many to one", p_rnn("m2one", 4, True)),
      ("Many to one: we read the whole sequence, but keep only the last output, with one loss. This is our sentiment task: "
      "read I am happy with my computer word by word, and at the end output one label. "
      "The slide drops the labels W A and W B in this drawing, but the output is still computed from the state.")),
]

SCENES += [
    S(custom("One to many", p_rnn("one2m", 4, True)),
      ("One to many: only the first input x one is given. "
      "Later steps have no input; the state keeps evolving through W D and sigma, and every step produces an output from the previous state through W B. "
      "A use, my own example: generating a caption from an image. Every output has its own loss.")),
]

SCENES += pause_question(
    "You want an RNN that reads a whole movie review and outputs one number: positive or negative. Which layout is this?",
    ["Many to many", "Many to one", "One to many", "One to one"], 1,
    "All words are inputs, and only the last output (with a single loss) is used: many to one.",
    "Pause and think. An RNN reads a whole movie review, word by word, and outputs a single number, positive or negative. Which layout is it?",
    "The answer is B, many to one. Every word is an input, but only the last output, with one loss, is used. Many to many would give an output for every word, for example a tag for each word. One to many would start from a single input and generate a sequence.")

SCENES += [
    S(slide_image(L8, 33, "Slide 33: forward through the entire sequence, then backward through the entire sequence", "Backpropagation through time"),
      ("How do we train the unrolled network? It is a deep network, so we use backpropagation, here called backpropagation through time. "
      "The figure is from Stanford's CS231n. Pink boxes are inputs, green boxes hidden states, blue boxes outputs, all feeding one loss. Forward: "
      "run through the entire sequence, left to right, and compute the loss. Backward: "
      "go through it right to left, along the red arrow, to compute the gradients."),
      chapter="Backprop through time"),
]

SCENES += [
    S(slide_image(L8, 34, "Slide 34: run forward and backward through chunks of the sequence instead of the whole sequence", "Truncated backpropagation through time (1)"),
      "For a very long sequence, that is expensive in time and memory. The fix is truncated backpropagation through time. Cut the sequence into chunks, and run forward and backward through one chunk at a time, instead of the whole sequence."),
]

SCENES += [
    S(slide_image(L8, 35, "Slide 35: carry hidden states forward in time forever, but only backpropagate for a smaller number of steps", "Truncated backpropagation through time (2)"),
      ("The important detail: when we move on to the second chunk, the hidden state is still carried forward from the first chunk. The memory is never reset. "
      "But the gradient only goes back through the steps of the current chunk. "
      "The gray arrow covers everything going forward, and the red backward arrow covers only the chunk.")),
]

SCENES += [
    S(slide_image(L8, 36, "Slide 36: the same idea again: forward through everything, backward (red arrow) only through the last chunk", "Truncated backpropagation through time (3)"),
      ("And it repeats for later chunks. The lecture only shows this in pictures: forward through everything, backward through a window. "
      "This limits the cost, and cuts the long chain of multiplications that we study next, but it does not remove the problem for dependencies longer than the window.")),
]

SCENES += [
    S(bullets("Why does the gradient contain a power of W?", [
        "Backprop through the unrolled RNN = backprop through a deep network with L layers.",
        "Those L layers all share the SAME matrix W_D.",
        "Week 7: the same weight in every layer gives w to the power L - 1.",
        "Now the same thing with a matrix: W_D to the power L - 1."]),
      ("The main question of this video: why does the gradient of a recurrent network contain a power of W D? "
      "An unrolled recurrent network is a deep network with L layers, one per token, all sharing the same matrix W D. "
      "In week seven, the same weight w in every layer gave w to the power L minus one in the gradient. Now the same happens, with a matrix. "
      "Let's see it in symbols."),
      chapter="Power of W and challenges"),
]

SCENES += derivation_steps("Unrolling the state by hand (linear layer, 3 tokens)", [
    (r"\mathbf{s}_3=W_C\,\mathbf{x}_3+W_D\,\mathbf{s}_2", "the state update at t = 3 (linear layer, to keep the algebra simple)",
     "We take the linear recurrent layer, and three tokens. The state update at time three is s three equals W C x three plus W D times s two."),
    (r"\mathbf{s}_3=W_C\,\mathbf{x}_3+W_D W_C\,\mathbf{x}_2+W_D^{2}\,\mathbf{s}_1", "we substituted s_2 = W_C x_2 + W_D s_1 and multiplied out the brackets",
     ("Now replace s two by its own update, W C x two plus W D s one, and multiply out. We get W C x three, plus W D W C x two, plus W D squared times s one. "
      "The first state s one has been multiplied by W D twice.")),
    (r"\mathbf{s}_L=\dots+W_D^{\,L-1}\,\mathbf{s}_1", "with L tokens, the first state is multiplied L - 1 times by the SAME matrix",
     ("With L tokens, the same pattern gives s L equals some terms, plus W D to the power L minus one, times s one. "
      "The first state is multiplied L minus one times by the same matrix. The very first words of a review sit at the far end of this product.")),
], legend=[(r"\mathbf{s}_t", "state at time t"), (r"W_C", "token -> state matrix"), (r"W_D", "state -> state matrix (shared)"), (r"L", "number of tokens")], size=58)

SCENES += derivation_steps("From the state to the gradient", [
    (r"\frac{\partial \mathbf{s}_t}{\partial \mathbf{s}_{t-1}}=W_D", "in the linear layer, s_t depends on s_(t-1) only through W_D s_(t-1)",
     ("Now the gradient. The derivative of s sub t with respect to s sub t minus one: "
      "in the linear layer, s sub t is W C x sub t plus W D times s sub t minus one, so the derivative is just the matrix W D.")),
    (r"\frac{\partial \mathcal{L}}{\partial \mathbf{s}_{t-1}}=W_D^{T}\,\frac{\partial \mathcal{L}}{\partial \mathbf{s}_{t}}", "chain rule: the gradient is multiplied by the transpose of the Jacobian, one step back in time",
     ("By the chain rule from video three, the gradient of the loss with respect to s sub t minus one is the transposed Jacobian, W D transposed, times the gradient with respect to s sub t. "
      "The transpose appears because the gradient is a column. One step back in time multiplies the gradient by W D transposed.")),
    (r"\frac{\partial \mathcal{L}}{\partial \mathbf{s}_{1}}=\left(W_D^{T}\right)^{L-1}\frac{\partial \mathcal{L}}{\partial \mathbf{s}_{L}}", "apply the previous line L - 1 times, from time L back to time 1",
     ("Apply this L minus one times, from time L back to time one. "
      "The gradient reaching the first state is W D transposed to the power L minus one, times the gradient at the end. That is the lecture's formula. "
      "It follows the path through the states; a loss attached to a middle step adds a shorter path.")),
    (r"W_D=\lambda\ \Rightarrow\ \left(W_D^{T}\right)^{L-1}\ \mathrm{scales\ by}\ \lambda^{L-1}", "week 7 rule: largest |lambda| > 1 explodes; all |lambda| < 1 vanishes",
     ("Last week's rule for powers of a matrix applies. "
      "Along each eigen-direction of W D, with eigenvalue lambda, the gradient is multiplied by lambda to the power L minus one. "
      "Largest absolute eigenvalue above one: it explodes. All below one: it vanishes. A precision: "
      "this is exact for a symmetric matrix; in general the singular values play the role of eigenvalues.")),
], legend=[(r"\mathcal{L}", "the loss"), (r"\mathbf{s}_t", "state at time t"), (r"W_D^{T}", "transpose of W_D"), (r"\lambda", "an eigenvalue of W_D"), (r"L", "number of tokens")], size=58,
   exam="Moed B Q2(b): the power of W_D")

SCENES += [
    S(custom("Check with numbers", p_pow(1)),
      ("Check with numbers, my own example. Scalars: W C equals one, W D equals point nine, tokens one, two, three. The states: "
      "s one is one, s two is two point nine, s three is five point six one. The formula agrees: "
      "three plus point nine times two, plus point nine squared times one, is three plus one point eight plus point eight one, which is five point six one. "
      "Now the powers, with the week seven numbers."),
      exam=None),
]

SCENES += [
    S(custom("Check with numbers", p_pow(2)),
      ("A weight of point nine gives point eight one after three steps, point three nine after ten, point zero zero six after fifty. "
      "A weight of one point one gives one point two one, two point three six, one hundred and seven. "
      "Point five to the ninth is about two thousandths, and two to the ninth is five hundred twelve. "
      "A weight shared across time acts like the same weight in every layer.")),
]

SCENES += [
    S(custom("Check with numbers", p_pow(3)),
      ("Small factors give vanishing gradients: the first words get almost no learning signal, so the network cannot learn long links like it and ball. "
      "Large factors give exploding gradients: huge updates, a loss that jumps or becomes not-a-number.")),
]

SCENES += [
    S(custom("Check with numbers", p_pow(4)),
      "And fifty tokens is a short paragraph. Real documents are longer, so the problem is worse in practice."),
]

SCENES += derivation_steps("With the non-linearity (beyond the slide)", [
    (r"\frac{\partial \mathbf{s}_t}{\partial \mathbf{s}_{t-1}}=\mathrm{diag}\!\left(\sigma'(\mathbf{a}_t)\right)W_D,\quad \mathbf{a}_t=W_C\mathbf{x}_t+W_D\mathbf{s}_{t-1}", "chain rule through sigma: each factor gets a diagonal matrix of sigma-prime values",
     ("My own addition, not on the slide, but the exam answer mentions it. "
      "In the real RNN the state is sigma of a sub t, where a sub t is W C x sub t plus W D s sub t minus one. "
      "By the chain rule, one step back multiplies by a diagonal matrix of sigma prime values, times W D.")),
    (r"\frac{\partial \mathbf{s}_L}{\partial \mathbf{s}_1}=\prod_{t=2}^{L}\mathrm{diag}\!\left(\sigma'(\mathbf{a}_t)\right)W_D", "a product of L - 1 Jacobians: W_D appears L - 1 times, with the sigma-prime factors in between",
     ("Over L minus one steps we get a product of L minus one such factors, so W D still appears L minus one times, with sigma prime factors between. "
      "For tanh, sigma prime is at most one, and for a ReLU zero or one, so the factors can only shrink the product.")),
    (r"\sigma'=0.5,\ W_D=1.5:\ \ (0.5\cdot 1.5)^{49}=0.75^{49}\approx 7.6\cdot 10^{-7}", "scalar example (mine): even with W_D > 1, a small sigma' makes the gradient vanish",
     ("A number example, mine. "
      "A scalar W D of one point five looks explosive, but if sigma prime is about point five, each step multiplies by point seven five, and after forty-nine steps we get about seven point six times ten to the minus seven. "
      "The non-linearity can make the gradient vanish even when W D alone would explode.")),
], legend=[(r"\sigma'", "derivative of the non-linearity"), (r"\mathbf{a}_t", "pre-activation W_C x_t + W_D s_(t-1)"), (r"\mathrm{diag}(\cdot)", "diagonal matrix"), (r"\prod", "product over the steps")], size=54)

SCENES += [
    S(bullets_low("Challenges with RNN training", [
        "Backprop through one RNN layer with L tokens = backprop through L layers (that all share weights).",
        "So: bad vanishing and exploding gradients. Better variants (GRU, LSTM) improve this.",
        "Training only allows sequential computation: state t needs state t-1.",
        "New state-space models (e.g. Mamba) solve the sequential problem."]),
      ("Slide thirty-eight sums up the challenges. One: "
      "backpropagation through one recurrent layer with L tokens is backpropagation through L layers that share weights: vanishing and exploding gradients. "
      "Two: better variants, GRU and LSTM, add gates (my own explanation, not on the slide). Three: training allows only sequential computation. Four: "
      "new state-space models, such as Mamba, aim to solve that."),
      exam="Moed B Q2 and Moed A Q9a"),
]

SCENES += [
    S(custom("Why RNN training is sequential", p_seq(0)),
      "The sequential problem: the state at time t needs the state at time t minus one, so we compute s one, then s two, then s three, one after the other."),
]

SCENES += [
    S(custom("Why RNN training is sequential", p_seq(1)),
      ("A convolution is different: each output depends only on its own window, so all outputs are computed at once on a GPU. "
      "For the recurrent network, step four waits for step three, which waits for step two. No parallelism over time.")),
]

SCENES += [
    S(custom("Why RNN training is sequential", p_seq(2)),
      ("That is why attention replaced recurrent networks in many tasks, the topic of video nineteen b. The same fact appears in the lecturer's Moed A, question nine: "
      "step t cannot start before step t minus one finishes.")),
]

SCENES += [
    S(bullets("How do we fight the two gradient problems?", [
        "Exploding: gradient clipping (cap every coordinate of the gradient), video 15.",
        "Vanishing: skip (residual) connections x + f(x), video 15; gates in LSTM and GRU.",
        "Truncated backprop through time shortens the backward chain, but does not fix long dependencies.",
        "Clipping does not cure vanishing, and gates add parameters. These are fixes, not guarantees."]),
      ("How do we fight these problems? Exploding gradients: gradient clipping from video fifteen, capping every coordinate. Vanishing gradients: "
      "skip connections, the residual idea of video fifteen, or the gates of an LSTM or a GRU. "
      "Truncated backpropagation through time shortens the backward chain, but does not fix dependencies longer than the window. "
      "Clipping does not cure vanishing.")),
]

SCENES += pause_question(
    "A scalar RNN with W_D = 0.9 (no non-linearity) is run on 50 tokens. Roughly what factor multiplies the gradient going back to the first token?",
    ["0.9", "0.45", "0.006", "107"], 2,
    "0.9 to the power 49 is about 0.006: the gradient almost vanishes.",
    "Pause and think. A scalar RNN has W D equal to point nine, and no non-linearity. It runs on fifty tokens. About what factor multiplies the gradient on its way back to the first token?",
    "The answer is C, about point zero zero six. Fifty tokens means forty-nine multiplications, and point nine to the forty-ninth is about point zero zero six. With one point one, you would get about one hundred and seven: exploding.")

SCENES += [
    S(slide_image(EXB, 3, "2026 Moed B, Question 2 (6 points): the English copy (it labels parts a, b as b, c)", "Exam workshop: Moed B Question 2", crop=(0.05, 0.40, 0.95, 0.70)),
      ("Now the exam question: The lecturer's Moed B, question two, six points. The non-linear RNN as presented in class. "
      "For input x sub t, the state update is s sub t equals sigma of W C x sub t plus W D s sub t minus one, where sigma is a non-linearity such as a ReLU. "
      "The output is z sub t equals W A s sub t. Part a, three points: what are the vanishing and exploding gradient phenomena? "
      "Briefly describe what happens to the gradient in each. Part b, three points: "
      "with reference to the state update equation, explain why exploding and vanishing gradients occur in RNNs."),
      chapter="Moed B Q2 workshop"),
]

SCENES += [
    S(custom("Moed B Q2(a): the two phenomena", p_ans_a(0)),
      ("Part a. The output uses W A times s sub t, the new state; our slides used the old state, but this changes nothing below. Vanishing gradients: "
      "going backward in time, the gradients become very small, tending to zero. The network stops learning the early parts of the sequence: "
      "it struggles with long-term dependencies."),
      exam="2026 Moed B Q2(a)"),
]

SCENES += [
    S(custom("Moed B Q2(a): the two phenomena", p_ans_a(1)),
      ("Exploding gradients: the gradients become huge, tending to infinity or to not-a-number. The result: "
      "aggressive weight updates, instability, collapse of the optimization. Important for the exam: "
      "say what happens to the gradient and what it does to training. That is what the three points reward."),
      exam="2026 Moed B Q2(a)"),
]

SCENES += [
    S(custom("Moed B Q2(a): the two phenomena", p_ans_a(2)),
      "A tip: use the words backward in time, and give both the value of the gradient and the consequence. Now part b, the harder one."),
]

SCENES += derivation_steps("Moed B Q2(b): why it happens", [
    (r"\mathbf{s}_t=\sigma\!\left(W_C\,\mathbf{x}_t+W_D\,\mathbf{s}_{t-1}\right)", "the update given in the question: s_t depends on s_(t-1) through W_D",
     ("Part b: with reference to the state update equation. So we start from it. The state s sub t depends on the previous state only through the matrix W D: "
      "the only link between time steps.")),
    (r"\frac{\partial \mathbf{s}_t}{\partial \mathbf{s}_{t-1}}=\mathrm{diag}\!\left(\sigma'(\cdot)\right)W_D", "one step back in time: sigma-prime and W_D",
     "To train, we differentiate. One step back in time multiplies by a diagonal matrix of the derivative of sigma, times W D: the same chain rule as before."),
    (r"\frac{\partial \mathbf{s}_t}{\partial \mathbf{s}_{t-L}}=\prod_{k=0}^{L-1}\mathrm{diag}\!\left(\sigma'(\cdot)\right)W_D\ \approx\ \left(\mathrm{diag}\,\sigma'\cdot W_D\right)^{L}", "parameter sharing: the SAME W_D at every step, so L steps back gives a power of W_D",
     ("Going L steps back in time, which is backpropagation through time, we multiply L such factors. "
      "Because of parameter sharing, the same W D is in every factor: "
      "the derivative contains W D multiplied by itself L times, a power of W D, with the sigma prime terms.")),
    (r"|\lambda|<1:\ \lambda^{L}\to 0\ \ (\mathrm{vanishing}),\qquad |\lambda|>1:\ \lambda^{L}\to\infty\ \ (\mathrm{exploding})", "eigenvalues of W_D decide: smaller than 1 shrink, larger than 1 grow",
     ("Finally, the eigenvalues of W D decide the size of that power. Smaller than one in absolute value: it goes to zero, vanishing gradients. "
      "Larger than one: it goes to infinity, exploding gradients. That is the official reasoning; the output equation W A s sub t is irrelevant here.")),
], legend=[(r"\lambda", "eigenvalue of W_D"), (r"L", "number of steps back in time"), (r"\sigma'", "derivative of sigma"), (r"W_D", "shared state matrix")], size=54,
   exam="2026 Moed B Q2(b)")

SCENES += [
    S(custom("How to write the 3-point answer", p_model(1)),
      ("Now an answer that fits the exam's limit: clear and concise, justify each answer. Three ideas, one sentence each. First: "
      "the same matrix W D is used at every time step, that is parameter sharing."),
      exam="2026 Moed B Q2(b)"),
]

SCENES += [
    S(custom("How to write the 3-point answer", p_model(2)),
      ("Second: "
      "in backpropagation through time over L steps, the derivative of s sub t with respect to s sub t minus L multiplies W D, with the derivative of sigma, L times: "
      "a power of W D."),
      exam="2026 Moed B Q2(b)"),
]

SCENES += [
    S(custom("How to write the 3-point answer", p_model(3)),
      "Third: eigenvalues of W D smaller than one: the power goes to zero, vanishing. Larger than one: it goes to infinity, exploding.",
      exam="2026 Moed B Q2(b)"),
]

SCENES += [
    S(custom("How to write the 3-point answer", p_model(4)),
      ("This matches the official answer. If the question asked for a remedy, add: "
      "gradient clipping against exploding, skip connections or gated cells such as the LSTM against vanishing, as in video fifteen. Nothing much more: "
      "convoluted answers lose points.")),
]

SCENES += [
    S(slide_image(EXBA, 2, "Official answer to Moed B Question 2 (the same two parts)", "The official solution", crop=(0.05, 0.07, 0.95, 0.41)),
      ("Here is the official solution page, to compare. "
      "Part a describes vanishing and exploding gradients; part b explains the power of W D through parameter sharing and backpropagation through time, with the eigenvalue condition. "
      "Check that you can write all of it in your own words, with the equation in front of you.")),
]

SCENES += [
    S(bullets("Common mix-ups", [
        "A token id is a label, not a quantity. E times a one-hot vector just picks a column; E is learned.",
        "Averaging a window loses order. The state s_t is memory, not the answer; the same W_C, W_D, sigma at EVERY step; |w| < 1.",
        "The unrolled RNN is one cell copied, not L layers. Many to one: one loss at the end. Truncated BPTT carries the state but cuts the gradient.",
        "The gradient has (W_D^T)^(L-1) with sigma' factors between. Clipping fixes exploding only.",
        "Output: slides z_t = W_A x_t + W_B s_(t-1); the lecturer's exam z_t = W_A s_t. Follow the question."]),
      "Common mix-ups. A token id is a label, and E times a one-hot vector picks a column. "
      "The state is memory, not the answer, and the same W C, W D and sigma are used at every step. "
      "The unrolled network is one cell copied, not L layers, and truncated backpropagation cuts the gradient, not the state. "
      "The gradient has W D transposed to the power L minus one, and clipping fixes exploding only. "
      "And the output uses the old state on the slides, the new state in the lecturer's exam.",
      chapter="Summary"),
    S(bullets("Video 19a: summary", [
        "Words to vectors: ids, one-hot (every pair at distance sqrt 2), embedding e = E x = a column lookup, learned so similar words are close.",
        "Conv on text: z = W c on the stacked window. Averaging first needs fewer weights but loses order; a fixed weighting cannot follow 'it' to 'ball'.",
        "Moving average z_t = w' x_t + sum w^i x_(t-i); fast update s_t = x_t + w s_(t-1). Non-linear RNN: s_t = sigma(W_C x_t + W_D s_(t-1)).",
        "Unrolled RNN: many to many, many to one, one to many; BPTT and truncated BPTT; training is sequential.",
        "dL/ds_1 = (W_D^T)^(L-1) dL/ds_L: eigenvalues below 1 vanish, above 1 explode (0.9^49 = 0.006, 1.1^49 = 107)."]),
      "Let's summarize. Words become numbers: ids, one-hot vectors, then an embedding, a column lookup in a learned matrix. "
      "Averaging a window loses order, and a fixed average cannot follow it back to ball. "
      "The recurrent state, s t equals x t plus w times s t minus one, fixes the memory. With matrices and a non-linearity it is the recurrent network, one cell copied per token, trained by backpropagation through time. "
      "The gradient to the first state is W D transposed to the power L minus one: eigenvalues below one vanish, above one explode. You have solved Moed B question two."),
    S(bullets("Answer from memory before video 19b", [
        "1. Write the state update of the non-linear RNN and say which weights are shared. Run s_t = x_t + w s_(t-1) for w = 0.5, tokens 1, 2, 4.",
        "2. Draw the unrolled network for three tokens, label W_C, W_D, sigma. Derive why the gradient contains a power of W_D, in three short sentences, like Moed B Q2.",
        "3. The state squeezes the whole past into one vector. What would you want instead, so that 'it' looks directly at 'ball', whatever the distance?"]),
      "Before video nineteen b, answer from memory. "
      "One: write the state update of the non-linear recurrent network, say which weights are shared, and run it for w equal to point five and tokens one, two, four: one, two point five, five point two five. "
      "Two: draw the unrolled network, derive why the gradient has a power of W D, and explain vanishing and exploding in three sentences. "
      "Three: the state squeezes the whole past into one vector. What would let the word it look directly at ball? That is self-attention, the next video."),
]

QUESTIONS = [{'q': 'E = [[0.9, 0.8, -0.7], [0.2, 0.3, 0.9]] (columns: happy, glad, computer). What is the embedding of "computer", and how is it '
       'computed?',
  'options': ['(0.8, 0.3), by multiplying E with [0, 1, 0]',
              '(-0.7, 0.9): column 3, the same as E times [0, 0, 1]',
              '(0.9, 0.2), the first column',
              '(-0.7, 0.8), the first row'],
  'answer': 1,
  'explain': 'E times the one-hot vector [0, 0, 1] picks column 3 = (-0.7, 0.9). No multiplication is needed: it is a lookup.'},
 {'q': 'Window of 3 tokens, embedding size m = 100, output size n = 100. How many weights does W have for (a) plain conv on the stacked '
       'window, (b) averaging first and then W?',
  'options': ['(a) 30,000, (b) 10,000', '(a) 10,000, (b) 30,000', '(a) 30,000, (b) 30,000', '(a) 300, (b) 100'],
  'answer': 0,
  'explain': '(a) W is n x (3m) = 100 x 300 = 30,000. (b) After averaging, W is n x m = 100 x 100 = 10,000, independent of the window '
             'size.'},
 {'q': 'Why is a fixed weighted average of the window not enough for "Jack has a ball, on a cloudy day, he gave it to Bob"?',
  'options': ['The window is too small to hold the embeddings',
              'The weight alpha at offset -3 points to "ball" in a shorter sentence but to "day" here: the weights are fixed, the context '
              'should depend on the sentence',
              'Averages cannot be computed for text',
              'There are too many weights'],
  'answer': 1,
  'explain': 'The needed position of "ball" changes with the sentence (-3 in one, -7 in the other), but alpha is the same for every '
             'sentence.',
  'exam': False},
 {'q': 'In the non-linear RNN s_t = sigma(W_C x_t + W_D s_(t-1)), which of these changes from one time step to the next?',
  'options': ['W_C', 'W_D', 'sigma', 'The state s_t (the weights W_C, W_D and sigma stay the same)'],
  'answer': 3,
  'explain': 'The weights are shared across time (parameter sharing); only the state and the token change. This sharing is what produces a '
             'power of W_D in the gradient (derived in this video). (Like 2026 Moed B, Q2: the RNN update.)',
  'exam': True},
 {'q': 'Scalar tanh RNN with W_C = 1, W_D = 0.5, s_0 = 0 and tokens x = (1, -1). What is s_2 (rounded to 2 decimals)?',
  'options': ['-0.55', '0.76', '-0.62', '0.38'],
  'answer': 0,
  'explain': 's_1 = tanh(1) = 0.7616. s_2 = tanh(-1 + 0.5 x 0.7616) = tanh(-0.6192) = -0.55. (-0.62 is the input of tanh, before '
             'squashing.)'},
 {'q': 'In the unrolled RNN, which of these weights differ between time step 1 and time step 5?',
  'options': ['W_C', 'W_D', 'sigma', 'None of the weights: only the state and the token change'],
  'answer': 3,
  'explain': 'Parameter sharing: W_C, W_D, sigma (and W_A, W_B) are the same at every step. (Like 2026 Moed B Q2: the shared W_D is '
             'the reason for the power.)',
  'exam': True},
 {'q': 'The gradient of the loss with respect to the first state, linear layer, is:',
  'options': ['W_D times the gradient at the end', '(W_D^T)^(L-1) times dL/ds_L', 'W_D^T once', 'dL/ds_L divided by L'],
  'answer': 1,
  'explain': 'Each step back multiplies by W_D^T (chain rule), L - 1 times.'},
 {'q': 'A scalar weight 0.9 is used at each of 50 steps. About what factor multiplies the gradient to the first token (0.9^49)? And for '
       '1.1?',
  'options': ['0.006 and 107', '0.45 and 55', '107 and 0.006', '0.9 and 1.1'],
  'answer': 0,
  'explain': '0.9^49 is about 0.006 (vanishing) and 1.1^49 is about 107 (exploding).',
  'exam': True},
 {'q': 'Which statement about truncated backpropagation through time is correct?',
  'options': ['The state is reset to zero at each chunk',
              'The state is carried forward, but gradients are only propagated back through the current chunk',
              'The whole sequence is back-propagated but in chunks of random words',
              'It removes the vanishing gradient problem completely'],
  'answer': 1,
  'explain': 'The hidden state continues across chunks; only the backward pass is limited. Long dependencies beyond the chunk are still '
             'not learned.'},
 {'q': 'Which problem of RNN training is NOT solved by gradient clipping?',
  'options': ['Exploding gradients', 'Vanishing gradients', 'Huge weight updates', 'NaN losses'],
  'answer': 1,
  'explain': 'Clipping caps the gradient size, so it only helps with exploding gradients. Vanishing needs skip connections or gated cells '
             '(LSTM, GRU).'},
 {'q': 'Why can an RNN not be trained in parallel over the time steps?',
  'options': ['It has too many weights',
              'State t needs state t - 1, so the steps must be computed one after another',
              'Its loss is not differentiable',
              'The weights are shared'],
  'answer': 1,
  'explain': 'The recurrence s_t = sigma(W_C x_t + W_D s_(t-1)) makes step t wait for step t - 1. (Also part of 2026 Moed A Q9a.)',
  'exam': True},
 {'q': 'Explain why a recurrent state gives a cheap, adaptive context, using the update s_t = sigma(W_C x_t + W_D s_(t-1)). Why can the '
       'state be updated in constant time per token?',
  'open': True,
  'explain': 'The state s_(t-1) already summarises the whole past, so to read token t we only combine the token x_t with the old state '
             'through two matrices (and sigma): a constant number of operations whatever the length of the past. The context is the whole '
             'sequence, with older tokens fading through repeated multiplication by W_D, and the non-linearity makes the effective memory '
             'depend on the data (a large input can overwrite the old state). The same weights are used at every step, so the number of '
             'weights does not depend on the sentence length.',
  'exam': True},
 {'q': '2026 Moed B Q2: for s_t = sigma(W_C x_t + W_D s_(t-1)), define vanishing and exploding gradients briefly (a), and explain '
       'why they occur in RNNs with reference to the state update (b).',
  'open': True,
  'explain': '(a) Vanishing: the gradient becomes very small (towards 0) as we go backward in time, so the early parts of the sequence are '
             'not learned. Exploding: the gradient becomes huge (infinity or NaN): aggressive weight updates, instability, collapse of the '
             'optimization. (b) s_t depends on s_(t-1) through W_D, and by parameter sharing the same W_D is used at all steps. In '
             'backpropagation through time over L steps, the derivative of s_t with respect to s_(t-L) multiplies W_D (and the derivative '
             'of sigma) L times: a power of W_D. If the eigenvalues of W_D are smaller than 1 the power goes to 0 (vanishing); if larger '
             'than 1 it goes to infinity (exploding). (2026 Moed B, Q2.)',
  'exam': True},
 {'q': 'Derive, step by step, why the gradient of the loss with respect to s_1 contains (W_D^T)^(L-1) in the linear RNN, and say what '
       'changes when sigma is added.',
  'open': True,
  'explain': 'Unroll: s_3 = W_C x_3 + W_D s_2 = W_C x_3 + W_D W_C x_2 + W_D^2 s_1, so s_L contains W_D^(L-1) s_1. Chain rule: '
             'ds_t/ds_(t-1) = W_D, so dL/ds_(t-1) = W_D^T dL/ds_t. Applying it L - 1 times gives dL/ds_1 = (W_D^T)^(L-1) dL/ds_L. With '
             'sigma each factor becomes diag(sigma-prime(a_t)) W_D, a product of L - 1 Jacobians: the same argument, with extra '
             'sigma-prime factors (at most 1 for tanh) that can only shrink the product further.'}]

CHEATSHEET = ['Tokenize: dictionary with a unique id per word; split on spaces; the sentence becomes a list of ids. A token id is a label, not a '
 'quantity.',
 'One-hot: length-d vector with a 1 at position id. Any two words are at distance sqrt(2). Embedding: e = E x, E has one column per word '
 '(embedding size x d); with one-hot x it is the lookup of column i; E is learned.',
 '1D conv on text: c_i = [x_(i-g), ..., x_i, ..., x_(i+g)] stacked, z_i = W c_i, same W for all i. W is n x (2g+1) m. Non-linearity ReLU, '
 'skip connection f(x) = conv_W2(ReLU(conv_W1(x))) + x.',
 'Average the window: c_i = (1/(2g+1)) sum_(j=-g..g) x_(i+j), z_i = W c_i; W is n x m, independent of g, but the order inside the window '
 'is lost. Weighted average: c_i = sum_j alpha_j x_(i+j) (alpha fixed after training).',
 "A fixed weighting cannot follow the sentence: 'it' to 'ball' is offset -3 in one sentence and -7 in another. The context must depend on "
 'the sentence.',
 "Exponential moving average: z_t = w' x_t + sum_(i=1..t-1) w^i x_(t-i). Causal, nearer tokens weigh more (|w| < 1). Fast update: state "
 "s_t = sum_(i=0..t-1) w^i x_(t-i); z_t = w' x_t + w s_(t-1); s_t = x_t + w s_(t-1). Constant work per token. Example w = 0.5, x = "
 '(1,2,4): s = 1, 2.5, 5.25.',
 "Linear recurrent layer: z_t = W_A x_t + W_B s_(t-1), s_t = W_C x_t + W_D s_(t-1) (scalar case: W_A = w', W_B = w, W_C = 1, W_D = w).",
 'Non-linear RNN: s_t = sigma(W_C x_t + W_D s_(t-1)), same weights at every step; tanh example W_C = 1, W_D = 0.5, x = (1,-1,2): s = '
 '0.7616, -0.5506, 0.9384.',
 'Unrolled RNN: s_t = sigma(W_C x_t + W_D s_(t-1)), z_t = W_A x_t + W_B s_(t-1) (exam: z_t = W_A s_t); one copy per token, the SAME '
 'W_A..W_D and sigma at every step; s_0 = 0.',
 'Many to many: input, output, loss at each step. Many to one: only the last output and loss (sentiment). One to many: one input at the '
 'start, outputs at every step (generation). BPTT: forward through the whole sequence, then backward. Truncated BPTT: run forward/backward '
 'in chunks, carry the hidden state forward forever, backpropagate only through the last chunk.',
 'Linear RNN: s_3 = W_C x_3 + W_D W_C x_2 + W_D^2 s_1; s_L = ... + W_D^(L-1) s_1. Gradient: ds_t/ds_(t-1) = W_D, dL/ds_(t-1) = W_D^T '
 "dL/ds_t, so dL/ds_1 = (W_D^T)^(L-1) dL/ds_L. With sigma: each factor diag(sigma'(a_t)) W_D.",
 'Eigenvalue rule: a largest |lambda| > 1 explodes, all |lambda| < 1 vanishes (symmetric W_D; in general singular values). 0.9^49 = 0.006, '
 '1.1^49 = 107. Vanishing: the gradient tends to 0 going back in time, early tokens are not learned. Exploding: huge/NaN gradients, '
 'unstable updates.',
 'Remedies: gradient clipping (exploding only), residual/skip connections, gates (GRU, LSTM), truncated BPTT (shorter chain).',
 'RNN training is sequential: s_t needs s_(t-1), so no parallelism over time (Moed A Q9a); state-space models such as Mamba address this.']

EXAM_FOCUS = ['Know the non-linear RNN update s_t = sigma(W_C x_t + W_D s_(t-1)) cold: what each matrix does and that W_C, W_D, sigma are shared at '
 "every time step. The lecturer's Moed B Q2 states exactly this update.",
 'Moed B Q2: define vanishing and exploding gradients (what happens to the gradient value and the effect on training), and explain with '
 'the update: parameter sharing, BPTT over L steps, a power of W_D, eigenvalues smaller or larger than 1.',
 'Be able to unroll s_3 by hand and show W_D^2 s_1, then state dL/ds_1 = (W_D^T)^(L-1) dL/ds_L and the numbers 0.9^49 = 0.006 versus '
 '1.1^49 = 107.',
 'Run the state update for a few tokens with real numbers (scalar s_t = x_t + w s_(t-1); tanh version), and write the output both as W_A '
 'x_t + W_B s_(t-1) (slides) and W_A s_t (exam).',
 'Know why RNN training is sequential (state t needs state t - 1; also Moed A Q9a) and the remedies: gradient clipping (exploding only), '
 'skip connections, gates (LSTM, GRU).',
 'Know many to many, many to one (sentiment), one to many, truncated BPTT (carry the state, backpropagate only through a chunk); embedding '
 '= column lookup E x; one-hot vectors are all at distance sqrt(2).']

EXAM_PRACTICE = ['2026 Moed B, Question 2 (exams/IML_2026_Moed_B.pdf, page 3): vanishing and exploding gradients in the non-linear RNN; official '
 'answer: exams/IML_2026_Moed_B_Answer.pdf (page 2). Solved at the end of this video.',
 '2026 Moed A, Question 9a (exams/IML_2026_Moed_A.pdf): why RNNs train sequentially, compared with masked transformers (the RNN '
 'half is in this video, the transformer half in video 19b); official answer: exams/IML_2026_Moed_A_Answer.pdf',
 'No older exam asks about embeddings or RNNs (checked in notes/exams_older.md), so the self-check problems below are the practice for the '
 'first half.']

RECITATION_PRACTICE = ['Lecture 8, slide 10: write E for a dictionary of your own with 3 words and 2-dimensional embeddings, and compute the embedding of each '
 'word as E times its one-hot vector.',
 'Lecture 8, slide 18: run s_t = x_t + w s_(t-1) for w = 0.8 and x = (1, 0, 0, 0); watch the weight of the first token fade (1, 0.8, 0.64, '
 '0.512).',
 'Lecture 8, slide 20: run the tanh RNN with W_C = 1, W_D = 0.5 on x = (2, 2, -2) and compare with a ReLU version.',
 'Self-check: three neighbouring tokens (1, 1), (3, 5), (8, 0). Compute the plain average and the weighted average with alpha = (0.5, '
 '0.25, 0.25).',
 'Lecture 8, slide 37: run the linear RNN with W_C = 1, W_D = 0.5 on x = (4, 2, 1) and check s_3 against the formula x_3 + 0.5 x_2 + 0.25 '
 'x_1 (answer: 1 + 1 + 1 = 3).',
 'Lecture 8, slides 21-32: draw the unrolled RNN for 4 tokens in the many-to-one layout, labelling every matrix.',
 'Lecture 8, slide 37: compute 0.5^9 and 2^9, and say which problem each causes.',
 'Self-check: write the Moed B Q2(b) answer in three sentences without looking at the notes, then compare with the official answer.']

FLASHCARDS = [{'front': 'What is tokenization (for text)?',
  'back': 'Cut the text into tokens (simplest: split on spaces) and replace each token by its unique dictionary id. A token id is only a '
          'label.',
  'exam': False},
 {'front': 'What is a one-hot vector? What is wrong with it?',
  'back': 'A length-d vector, a single 1 at the position of the word id. All pairs of different words are at distance sqrt(2), so it '
          'cannot express that words are similar.',
  'exam': False},
 {'front': 'What is the embedding layer?',
  'back': 'e = E x, a linear layer on the one-hot vector. E has one learned column per dictionary word, so E x is just the lookup of '
          'column i.',
  'exam': False},
 {'front': 'Why is E times a one-hot vector a lookup?',
  'back': 'Every entry of x is 0 except one entry that is 1, so the product keeps only the matching column of E.',
  'exam': False},
 {'front': 'Context of a token in a 1D conv on text?',
  'back': 'c_i = [x_(i-g), ..., x_i, ..., x_(i+g)] stacked into one column (kernel size 2g+1); z_i = W c_i with the same W for every i.',
  'exam': False},
 {'front': 'Average the window and then apply W: gain and price?',
  'back': 'W is n x m, independent of the window size (10,000 instead of 50,000 weights for n = m = 100, g = 2), but every token counts '
          'equally, so the order inside the window is lost.',
  'exam': False},
 {'front': 'Why is a (fixed) weighted average of the window not enough?',
  'back': 'The weights alpha are the same for every sentence, but the useful token (e.g. "ball" for "it") can sit at different offsets. '
          'The context must depend on the sentence.',
  'exam': False},
 {'front': 'Exponential moving average context?',
  'back': "z_t = w' x_t + sum_(i=1..t-1) w^i x_(t-i): whole past, nearer tokens weigh more (|w| < 1), causal (no future).",
  'exam': False},
 {'front': 'What is the fast update with a state?',
  'back': "s_t = x_t + w s_(t-1) (state = running summary of the past) and z_t = w' x_t + w s_(t-1). Constant work per token.",
  'exam': False},
 {'front': 'Linear recurrent layer: the four matrices?',
  'back': 'z_t = W_A x_t + W_B s_(t-1) and s_t = W_C x_t + W_D s_(t-1). Full matrices let dimensions depend on each other; same matrices '
          'at every step.',
  'exam': False},
 {'front': 'Write the non-linear RNN update (2026 Moed B Q2).',
  'back': 's_t = sigma(W_C x_t + W_D s_(t-1)); exam output z_t = W_A s_t. W_C, W_D, sigma shared across all time steps.',
  'exam': True},
 {'front': 'Why does the non-linearity make the context adaptive?',
  'back': 'A large input saturates sigma (e.g. tanh near 1) and overwrites the old state, a small input keeps the memory: the effective '
          'context length depends on the data.',
  'exam': False},
 {'front': 'Run s_t = x_t + w s_(t-1), w = 0.5, x = (1,2,4).',
  'back': 's_1 = 1, s_2 = 2.5, s_3 = 5.25 (= 4 + 0.5 x 2 + 0.25 x 1).',
  'exam': False},
 {'front': 'Powers from week 7: 0.9^49 and 1.1^49?',
  'back': '0.9^49 is about 0.006 (vanishing), 1.1^49 is about 107 (exploding). The same weight multiplied L - 1 times.',
  'exam': True},
 {'front': 'What is the unrolled RNN?',
  'back': 'The same cell copied once per token (s_t = sigma(W_C x_t + W_D s_(t-1))), with the same weights in every copy: parameter '
          'sharing across time.',
  'exam': True},
 {'front': 'Many to many / many to one / one to many?',
  'back': 'Input+output+loss at every step / only the last output and loss (e.g. sentiment) / one input at the start, an output at every '
          'step (generation).',
  'exam': False},
 {'front': 'What is backpropagation through time (BPTT)?',
  'back': 'Forward through the entire sequence to compute the loss, then backward through the entire sequence to compute the gradients of '
          'the unrolled network.',
  'exam': False},
 {'front': 'What is truncated BPTT?',
  'back': 'Run forward and backward through chunks. The hidden state is carried forward forever, but the gradient is only propagated back '
          'through the current chunk.',
  'exam': False},
 {'front': 'Unroll s_3 in the linear RNN.',
  'back': 's_3 = W_C x_3 + W_D W_C x_2 + W_D^2 s_1. In general s_L = ... + W_D^(L-1) s_1.',
  'exam': True},
 {'front': 'Gradient of the loss w.r.t. s_1 in the linear RNN?',
  'back': '(W_D^T)^(L-1) dL/ds_L: each step back multiplies by W_D^T.',
  'exam': True},
 {'front': 'What changes with a non-linearity sigma?',
  'back': "Each factor becomes diag(sigma'(a_t)) W_D (a Jacobian), so the product has extra sigma-prime factors; same argument.",
  'exam': False},
 {'front': 'When do gradients vanish or explode in an RNN?',
  'back': 'Eigenvalues (singular values) of W_D smaller than 1: the power W_D^(L-1) goes to 0 (vanishing). Larger than 1: it goes to '
          'infinity (exploding).',
  'exam': True},
 {'front': 'Define vanishing gradients (Moed B Q2a).',
  'back': 'The gradients become very small (tend to 0) as we go backward in time: the network stops learning the early parts of the '
          'sequence (long-term dependencies).',
  'exam': True},
 {'front': 'Define exploding gradients (Moed B Q2a).',
  'back': 'The gradients become huge (infinity or NaN): aggressive weight updates, instability, collapse of the optimization.',
  'exam': True},
 {'front': 'Why is RNN training sequential?',
  'back': 'State t needs state t - 1, so step t cannot start before step t - 1 finishes: no parallelism over time (unlike convolution).',
  'exam': True},
 {'front': 'Remedies for exploding and vanishing gradients in RNNs?',
  'back': 'Exploding: gradient clipping. Vanishing: skip/residual connections, gated cells (LSTM, GRU). Truncated BPTT shortens the chain. '
          'Clipping does not fix vanishing.',
  'exam': False}]
