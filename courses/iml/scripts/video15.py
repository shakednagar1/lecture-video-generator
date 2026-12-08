from engine import *
import math
from PIL import Image, ImageDraw

L7 = "Lecturs/iml_2026_27_week07_student.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

VIDEO = {
    "id": "v15-deep-nets-residuals",
    "number": 15,
    "label": "15",
    "lecture": 7,
    "lecture_title": "Deep networks and CNNs",
    "title": "Very deep networks: vanishing gradients and residual connections",
    "subtitle": "Why a 56-layer network can train worse than a 20-layer one, exploding and vanishing gradients, gradient clipping, and the residual connection that fixes it",
    "source": "Week 7, slides 1-19; Recitation 8, slides 7-13",
    "recitation": "Recitation 8, slides 2-13: backprop recap, exploding and vanishing gradients, clipping by value and by norm, residual connections (easy identity, small corrections); Recitation 7 backprop is revisited in the recap",
}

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
        cards = [("Week 6", "Neural networks: layers of weights and ReLU, trained by backpropagation.", CYAN),
                 ("This video", "What goes wrong when the network gets VERY deep, and the one-line fix: the residual connection.", ORANGE),
                 ("Next video", "Huge inputs (long signals, images): tokens and convolutions.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

# ---- the chain of one-neuron layers ----
NODE_X = [170, 470, 770, 1070, 1370, 1670]
NODE_LABELS = ["x0", "z1", "x1", "z2", "x2", "z3 = o"]
LINK_LABELS = ["w1", "ReLU", "w2", "ReLU", "w3"]

def p_chain(step, upto_formula=0):
    """step 0: forward chain. 1..3: backward error arrows delta3, delta2, delta1."""
    def p(d, im):
        y = 380
        text_block(d, (100, 160), "One neuron per layer, no bias. Forward pass, left to right:", 36, INK, True)
        for i, x in enumerate(NODE_X):
            circle(d, (x, y), 56, fill=CARD, outline=CYAN, width=4)
            center_text(d, x, y, NODE_LABELS[i], 26 if i < 5 else 24, INK, True)
        for i, lab in enumerate(LINK_LABELS):
            arrow(d, (NODE_X[i] + 62, y), (NODE_X[i + 1] - 62, y), (ORANGE if lab.startswith("w") else TEAL), 5, 16)
            center_text(d, (NODE_X[i] + NODE_X[i + 1]) / 2, y - 42, lab, 30, (ORANGE if lab.startswith("w") else TEAL), True)
        if step >= 1:
            yb = 520
            center_text(d, 960, 470, "Backward pass: the error signal (delta) travels right to left", 30, PINK, True)
            center_text(d, NODE_X[5], yb + 60, "delta3 = o - y", 30, PINK, True)
            center_text(d, NODE_X[5], yb + 100, "the error itself", 26, GREY)
        if step >= 2:
            arrow(d, (NODE_X[5] - 40, yb + 40), (NODE_X[3] + 60, yb + 40), PINK, 5, 16)
            center_text(d, NODE_X[3], yb + 60, "delta2", 30, PINK, True)
            center_text(d, NODE_X[3], yb + 100, "one factor w3 (ReLU on)", 26, GREY)
        if step >= 3:
            arrow(d, (NODE_X[3] - 40, yb + 40), (NODE_X[1] + 60, yb + 40), PINK, 5, 16)
            center_text(d, NODE_X[1], yb + 60, "delta1", 30, PINK, True)
            center_text(d, NODE_X[1], yb + 100, "another factor w2", 26, GREY)
        if step >= 4:
            box(d, (100, 700, W - 100, 900), "", fill=CARD, outline=ORANGE, width=3)
            formula(im, (960, 800), [(r"\frac{\partial \mathcal{L}}{\partial w_1}=", INK), (r"(o-y)", PINK), (r"\cdot w_3", ORANGE), (r"\cdot w_2", ORANGE), (r"\cdot x_0", CYAN)], 78, "mm", maxw=1600)
    return p

def p_logplot(k):
    """Plot of log10 of w^(L-1) against depth L for several w. k lines are shown."""
    def p(d, im):
        X0, X1, YM, HH = 220, 1250, 560, 330
        tx = lambda L: X0 + (L - 1) / 199 * (X1 - X0)
        ty = lambda v: YM - v / 10 * HH
        d.rectangle([X0, YM - HH, X1, YM + HH], fill=PANEL2, outline=EDGE, width=2)
        for v, lab in [(10, "10^10"), (5, "10^5"), (0, "1"), (-5, "10^-5"), (-10, "10^-10")]:
            d.line([(X0, ty(v)), (X1, ty(v))], fill=(GREY if v == 0 else DIM), width=(3 if v == 0 else 1))
            d.text((X0 - 120, ty(v) - 16), lab, font=font(26), fill=GREY)
        for L in (1, 50, 100, 150, 200):
            center_text(d, tx(L), YM + HH + 30, str(L), 26, GREY)
        center_text(d, (X0 + X1) / 2, YM + HH + 70, "number of layers L", 28, GREY)
        center_text(d, 250, YM - HH - 30, "size of the factor w^(L-1)", 28, GREY)
        specs = [(1.1, "w = 1.1", RED), (0.9, "w = 0.9", CYAN), (1.0, "w = 1.0", GREEN), (1.01, "w = 1.01", ORANGE), (0.99, "w = 0.99", PINK)]
        for i, (w, lab, col) in enumerate(specs[:k]):
            pts = [(tx(L), ty((L - 1) * math.log10(w))) for L in range(1, 201)]
            d.line(pts, fill=col, width=5)
            d.rounded_rectangle([1330, 300 + i * 70, 1360, 330 + i * 70], radius=6, fill=col)
            d.text((1380, 297 + i * 70), lab, font=font(34, True), fill=col)
        if k >= 1:
            d.text((1330, 660), "L = 50:", font=font(32, True), fill=INK)
            rows = [(1.1, "107"), (0.9, "0.006"), (1.0, "1"), (1.01, "1.6"), (0.99, "0.6")][:k]
            for i, (w, v) in enumerate(rows):
                d.text((1330, 705 + i * 42), f"{w}^49 = {v}", font=font(30), fill=GREY)
    return p

def p_table_w(step):
    def p(d, im):
        text_block(d, (100, 160), "Same weight w in every layer, all ReLUs on. The factor that multiplies (o - y) x0 is w to the power L - 1.", 34, INK, True, maxw=1700)
        heads = ["layers L", "w = 0.9:  0.9^(L-1)", "w = 1.1:  1.1^(L-1)"]
        xs = [160, 640, 1230]
        for i, h in enumerate(heads): d.text((xs[i], 300), h, font=font(36, True), fill=PURPLE)
        rows = [("3", "0.81", "1.21", False), ("10", "0.39", "2.36", False), ("50", "0.006", "107", True)]
        for r, (L, a, b, bad) in enumerate(rows[:step]):
            y = 370 + r * 150
            d.rounded_rectangle([110, y, W - 110, y + 120], radius=16, fill=(PALE_RE if bad else CARD), outline=(RED if bad else EDGE), width=3)
            d.text((xs[0] + 30, y + 30), L, font=font(54, True), fill=INK)
            d.text((xs[1] + 30, y + 22), a, font=font(60, True), fill=(RED if bad else CYAN))
            d.text((xs[2] + 30, y + 22), b, font=font(60, True), fill=(RED if bad else CYAN))
            if bad: d.text((1520, y + 40), "gradient breaks", font=font(34, True), fill=RED)
            elif r == 0: d.text((1560, y + 40), "fine", font=font(34, True), fill=GREEN)
            else: d.text((1560, y + 40), "still OK", font=font(34, True), fill=GREEN)
        if step >= 3:
            caption_box(d, "Layer 1 gets a tiny step (vanishing, w < 1) or a giant step (exploding, w > 1). Only w = 1 keeps the size.", 860, 980, 34)
    return p

def p_clip(step):
    def p(d, im):
        text_block(d, (100, 160), "Gradient clipping: cut every coordinate of the gradient to the range -beta to +beta.", 36, INK, True, maxw=1700)
        formula(im, (960, 330), r"\mathbf{g}[i]=\mathrm{CLIP}\left(\nabla_{\theta_i}L(\theta),\,-\beta,\,\beta\right)", 70, "mm", maxw=1600)
        if step >= 1:
            box(d, (140, 450, 900, 680), "", fill=CARD, outline=ORANGE, width=3)
            d.text((170, 465), "Slide example, beta = 1", font=font(34, True), fill=ORANGE)
            formula(im, (520, 585), r"(107,\ 0.006)\ \longrightarrow\ (1,\ 0.006)", 62, "mm", maxw=700)
            d.text((170, 630), "107 is cut to 1; 0.006 is already small, so it stays", font=font(26), fill=GREY)
        if step >= 2:
            # direction change drawing (own example)
            ox, oy = 1300, 760
            d.line([(ox, oy), (ox + 520, oy)], fill=DIM, width=3); d.line([(ox, oy), (ox, oy - 260)], fill=DIM, width=3)
            arrow(d, (ox, oy), (ox + 500, oy - 100), PINK, 6, 20)
            d.text((ox + 300, oy - 175), "true: (10, 2)", font=font(30, True), fill=PINK)
            arrow(d, (ox, oy), (ox + 100, oy - 100), CYAN, 6, 20)
            d.text((ox + 110, oy - 150), "clipped: (1, 1)", font=font(30, True), fill=CYAN)
            center_text(d, 1560, 460, "My own example: clipping can turn the direction", 28, GREY, False, maxw=560)
        if step >= 3:
            caption_box(d, "Fixes exploding gradients only. The clipped direction is not exact, beta is found by trial and error, vanishing is NOT fixed.", 830, 990, 34)
    return p

def p_factory(step):
    def p(d, im):
        text_block(d, (100, 160), "Credit assignment: how does one weight (you) learn how much it contributed to the final result?", 36, INK, True, maxw=1700)
        # left factory
        box(d, (100, 300, 920, 800), "", fill=CARD, outline=GREEN, width=4)
        d.text((140, 320), "Factory of superheroes", font=font(40, True), fill=GREEN)
        # right factory
        if step >= 1:
            box(d, (1000, 300, 1820, 800), "", fill=CARD, outline=RED, width=4)
            d.text((1040, 320), "Factory of muppets", font=font(40, True), fill=RED)
        for k, (cx0, col, r, show) in enumerate([(160, GREEN, 46, True), (1060, RED, 30, step >= 1)]):
            if not show: continue
            for i in range(5):
                cx, cy = cx0 + 70 + i * 140, 520
                you = i == 2
                circle(d, (cx, cy), r, fill=(PALE_GR if k == 0 else PALE_RE) if not you else PALE_OR, outline=(ORANGE if you else col), width=(6 if you else 3))
                if you: center_text(d, cx, cy, "you", 26, ORANGE, True)
                if i < 4: arrow(d, (cx + r + 6, cy), (cx + 140 - r - 6, cy), col, 4 if k == 0 else 2, 12)
            center_text(d, cx0 + 400, 640, ("A mistake you make is loud: it changes the output a lot, so the feedback is clear." if k == 0 else
                                             "Your mistake is lost in the noise of everyone else: the feedback is tiny."), 28, INK, False, maxw=700)
        if step >= 2:
            caption_box(d, "A good initialisation (a good starting point for the other layers) is what lets the gradient single out a bad weight.", 840, 990, 32)
    return p

def p_resblock(step):
    def p(d, im):
        y = 560
        text_block(d, (100, 160), "A block of the network:  W2 max(W1 x, 0)", 36, INK, True)
        xs = [150, 420, 700, 980, 1260]
        pill(d, (xs[0] - 40, y - 40, xs[0] + 40, y + 40), "x", fill=PALE_TE, outline=CYAN, color=CYAN, size=36)
        blocks = [("W1", "linear", ORANGE), ("ReLU", "max(., 0)", TEAL), ("W2", "linear", ORANGE)]
        bx = [330, 620, 910]
        for (t, s, c), x in zip(blocks, bx):
            box(d, (x, y - 60, x + 200, y + 60), t, fill=CARD, outline=c, size=38, color=c, bold=True)
            d.text((x + 100 - d.textlength(s, font=font(24)) / 2, y + 70), s, font=font(24), fill=GREY)
        arrow(d, (xs[0] + 44, y), (bx[0] - 6, y), GREY, 4, 14)
        arrow(d, (bx[0] + 204, y), (bx[1] - 6, y), GREY, 4, 14)
        arrow(d, (bx[1] + 204, y), (bx[2] - 6, y), GREY, 4, 14)
        out_x = 1330
        if step < 1:
            arrow(d, (bx[2] + 204, y), (out_x, y), GREY, 4, 14)
            center_text(d, out_x + 140, y, "f_orig(x)", 34, INK, True)
        if step >= 1:
            # plus node
            circle(d, (1260, y), 36, fill=PALE_PU, outline=PURPLE, width=4, text="+", size=46)
            arrow(d, (bx[2] + 204, y), (1220, y), GREY, 4, 14)
            arrow(d, (1300, y), (1450, y), GREY, 4, 14)
            center_text(d, 1610, y, "f_res(x)", 36, INK, True)
            # skip arc
            d.line([(xs[0], y - 50), (xs[0], y - 200), (1260, y - 200), (1260, y - 40)], fill=PURPLE, width=6)
            arrow(d, (1260, y - 90), (1260, y - 42), PURPLE, 6, 18)
            center_text(d, 700, y - 235, "skip connection: x goes straight to the output", 32, PURPLE, True)
        if step >= 2:
            box(d, (960, y + 110, 1500, y + 180), "x alpha: layer scale (a small number)", fill=PALE_PU, outline=PURPLE, size=26)
            d.line([(1150, y + 108), (1150, y + 18)], fill=PURPLE, width=3)
        if step >= 3:
            formula(im, (960, 880), r"f_{\mathrm{res}}(\mathbf{x})=W_2\max(W_1\mathbf{x},0)+\mathbf{x}", 72, "mm", maxw=1500)
        if step == 4:
            pass
    return p

def p_code(step):
    def p(d, im):
        box(d, (150, 200, 1180, 600), "", fill=PANEL2, outline=EDGE, width=3)
        lines = [("def forward(self, x):", INK),
                 ("    out = self.lin2(self.relu(self.lin1(x)))", INK if step < 1 else GREY),
                 ("    return out + x", GREEN if step >= 1 else DIM)]
        lines = [("class ResBlock(nn.Module):", GREY), ("", GREY)] + lines
        y = 230
        f = font(34, mono=True)
        for t, c in lines:
            d.text((190, y), t, font=f, fill=c); y += 56
        if step >= 0:
            labels = [("lin1  =  W1", 3), ("relu  =  max(., 0)", 3), ("lin2  =  W2", 3)]
        box(d, (1240, 200, 1800, 600), "", fill=CARD, outline=CYAN, width=3)
        text_block(d, (1270, 220), "lin1 = W1\nrelu = max(., 0)\nlin2 = W2\nout = f_orig(x)\nout + x = f_res(x)", 34, INK, maxw=500)
        if step >= 2:
            caption_box(d, "One extra '+ x'. The output of the block must have the same size as its input, otherwise the addition is impossible.", 700, 830, 34)
    return p

def p_paths(k):
    def p(d, im):
        text_block(d, (100, 160), "Gradient travelling backwards through 5 blocks, w1 = w2 = 0.1", 36, INK, True)
        n = 5
        rows = [("No skip: each block multiplies by 0.01", RED, [1, 0.01, 0.0001, 0.000001, 1e-8], "0.01^4 = 10^-8 left at block 1"),
                ("With skip: each block multiplies by 1.01", GREEN, [1, 1.01, 1.02, 1.03, 1.04], "1.01^4 = 1.04 left at block 1")]
        for row, (lab, col, vals, res) in enumerate(rows):
            y = 440 + row * 300
            d.text((120, y - 130), lab, font=font(38, True), fill=col)
            for i in range(n):
                x = 1650 - i * 340
                box(d, (x - 90, y - 45, x + 90, y + 45), f"block {n - i}", fill=CARD, outline=col, size=30)
                if i < n - 1:
                    wd = 12 if row else max(2, 12 - 3 * i)
                    arrow(d, (x - 96, y), (x - 244, y), col, wd, 16)
                    center_text(d, x - 170, y - 50, "x0.01" if row == 0 else "x1.01", 26, col)
            if k >= 1 + row:
                d.text((120, y + 80), res, font=font(36, True), fill=col)
    return p

def p_two_paths(step):
    def p(d, im):
        text_block(d, (100, 160), "Why the +1: with a skip, the gradient has two routes back through the block.", 36, INK, True, maxw=1700)
        y = 520
        pill(d, (200, y - 40, 320, y + 40), "x", fill=PALE_TE, outline=CYAN, color=CYAN, size=36)
        box(d, (560, y - 60, 960, y + 60), "W2 max(W1 x, 0)", fill=CARD, outline=ORANGE, size=36, color=ORANGE, bold=True)
        circle(d, (1260, y), 40, fill=PALE_PU, outline=PURPLE, width=4, text="+", size=48)
        d.text((1360, y - 20), "f", font=font(44, True), fill=INK)
        arrow(d, (322, y), (556, y), GREY, 4, 14)
        arrow(d, (964, y), (1216, y), GREY, 4, 14)
        if step >= 1:
            d.line([(260, y - 44), (260, y - 190), (1260, y - 190), (1260, y - 44)], fill=PURPLE, width=6)
            arrow(d, (1260, y - 120), (1260, y - 46), PURPLE, 6, 18)
        if step >= 2:
            arrow(d, (1210, y + 100), (350, y + 100), ORANGE, 6, 20)
            center_text(d, 780, y + 140, "route 1: through the layers, multiplied by w2 w1  (may be tiny)", 30, ORANGE, True)
        if step >= 3:
            arrow(d, (1210, y - 250), (350, y - 250), GREEN, 8, 22)
            center_text(d, 780, y - 290, "route 2: the skip, multiplied by 1  (never shrinks)", 30, GREEN, True)
        if step >= 4:
            formula(im, (960, 850), r"\frac{\partial f}{\partial x}=w_2w_1+1", 80, "mm")
    return p

def p_slope(step):
    def p(d, im):
        text_block(d, (100, 160), "One block, one neuron, ReLU on:  max(w1 x, 0) = w1 x", 36, INK, True)
        box(d, (100, 260, 920, 620), "", fill=CARD, outline=RED, width=4)
        d.text((140, 280), "No skip", font=font(44, True), fill=RED)
        formula(im, (510, 400), r"f_{\mathrm{orig}}(x)=w_2w_1x", 66, "mm", maxw=740)
        if step >= 1:
            formula(im, (510, 520), [(r"\mathrm{slope}=", INK), (r"w_2w_1", RED)], 66, "mm", maxw=740)
        if step >= 2:
            box(d, (1000, 260, 1820, 620), "", fill=CARD, outline=GREEN, width=4)
            d.text((1040, 280), "With skip", font=font(44, True), fill=GREEN)
            formula(im, (1410, 400), r"f_{\mathrm{res}}(x)=w_2w_1x+x", 66, "mm", maxw=740)
            formula(im, (1410, 520), [(r"\mathrm{slope}=", INK), (r"w_2w_1+1", GREEN)], 66, "mm", maxw=740)
        if step >= 3:
            formula(im, (960, 760), r"\frac{\partial\mathcal{L}}{\partial x}=\frac{\partial\mathcal{L}}{\partial f}\cdot\frac{\partial f}{\partial x}", 72, "mm", maxw=1200)
            caption_box(d, "Going back through the block, the gradient is multiplied by the slope: w2 w1 (no skip) or w2 w1 + 1 (skip).", 850, 990, 34)
    return p

def p_table_res(step):
    def p(d, im):
        text_block(d, (100, 160), "n equal blocks, w1 = w2 = 0.1: the slopes multiply.", 36, INK, True)
        heads = ["blocks n", "no skip: 0.01^n", "with skip: 1.01^n"]
        xs = [160, 640, 1230]
        for i, h in enumerate(heads): d.text((xs[i], 280), h, font=font(36, True), fill=PURPLE)
        rows = [("1", "0.01", "1.01"), ("10", "10^-20", "1.10"), ("50", "10^-100", "1.64")]
        for r, (n, a, b) in enumerate(rows[:step]):
            y = 350 + r * 150
            d.rounded_rectangle([110, y, W - 110, y + 120], radius=16, fill=CARD, outline=EDGE, width=3)
            d.text((xs[0] + 30, y + 30), n, font=font(54, True), fill=INK)
            d.text((xs[1] + 30, y + 22), a, font=font(60, True), fill=RED)
            d.text((xs[2] + 30, y + 22), b, font=font(60, True), fill=GREEN)
        if step >= 3:
            caption_box(d, "Without a skip the gradient is gone. With a skip it is still about 1.6 after fifty blocks. The slide shows 1.10 and 1.64 (truncated from 1.105 and 1.645).", 830, 990, 32)
    return p

def p_deep_results(step):
    def p(d, im):
        text_block(d, (100, 160), "CIFAR-10 test error (He et al. 2015)", 40, INK, True)
        groups = [("Plain network (week 7 slide 6, read off the plot, approximate)", [("20 layers", 9.5), ("56 layers", 13.0)], RED),
                  ("With residual connections (slide 18)", [("20 layers", 8.75), ("56 layers", 6.97), ("110 layers", 6.43)], GREEN)]
        base, unit = 760, 30
        x = 200
        for gi, (gt, bars, col) in enumerate(groups):
            if gi == 1 and step < 1: break
            for lab, v in bars:
                d.rectangle([x, base - v * unit, x + 150, base], fill=(PALE_RE if col == RED else PALE_GR), outline=col, width=3)
                center_text(d, x + 75, base - v * unit - 28, f"{v:g}%", 32, col, True)
                center_text(d, x + 75, base + 30, lab, 26, GREY)
                x += 240
            center_text(d, x - 120 * len(bars) - 20, base + 85, gt, 26, col, False, maxw=240 * len(bars))
            x += 160
        if step >= 2:
            caption_box(d, "With skips, deeper is now better. ResNets with more than 1000 layers can be trained.", 900, 990, 36)
    return p

# ---- From Recitation 8: clipping by value and by norm ----
R8_G = ["0.9", "3.8", "150", "-4.6", "0.2"]
R8_V = ["0.9", "1", "1", "-1", "0.2"]
R8_N = ["0.006", "0.025", "0.999", "-0.031", "0.001"]

def p_rclip(step):
    def p(d, im):
        text_block(d, (100, 160), "Recitation 8 gradient, five coordinates, threshold beta = 1.", 36, INK, True, maxw=1700)
        cols = [(250, "gradient g", R8_G, CYAN, PALE_TE, True),
                (800, "clip by value", R8_V, ORANGE, PALE_OR, step >= 1),
                (1350, "clip by norm", R8_N, GREEN, PALE_GR, step >= 2)]
        for x, head, vals, col, pale, show in cols:
            if not show: continue
            center_text(d, x + 100, 270, head, 34, col, True)
            for i, v in enumerate(vals):
                changed = (col == ORANGE and v != R8_G[i])
                box(d, (x, 310 + i * 90, x + 200, 310 + i * 90 + 76), v, fill=pale, outline=(PINK if changed else col), size=38, color=INK, bold=True, radius=12, width=(5 if changed else 3))
        if step >= 1:
            arrow(d, (470, 520), (780, 520), ORANGE, 5, 16)
        if step >= 2:
            center_text(d, 1450, 778, "length 150.1: every entry divided by 150.1", 28, GREEN, True, maxw=560)
        if step == 1:
            center_text(d, 1500, 420, "pink border: the coordinates that were cut", 30, PINK, True, maxw=500)
        if step >= 3:
            box(d, (100, 830, 940, 990), "value clipping: cosine with the original 0.54. The direction changed.", fill=PALE_OR, outline=ORANGE, size=32)
            box(d, (980, 830, W - 100, 990), "norm clipping: cosine 1.00. Same direction, length exactly 1. Needs the norm over ALL weights.", fill=PALE_GR, outline=GREEN, size=32)
    return p

def p_resfix(step):
    def p(d, im):
        text_block(d, (100, 160), "A block deep in the network: x is already good, the block only needs a small fix delta.", 34, INK, True, maxw=1700)
        formula(im, (960, 300), [(r"H(\mathbf{x})\approx\mathbf{x}+\delta", INK), (r"\qquad\Longrightarrow\qquad", GREY), (r"F(\mathbf{x})=H(\mathbf{x})-\mathbf{x}\approx\delta", GREEN)], 56, "mm", maxw=1700)
        center_text(d, 960, 390, "example: x = (2, -1),  delta = (0.1, 0.05),  so  H(x) = (2.1, -0.95)", 32, GREY)
        if step >= 2:
            box(d, (100, 450, 920, 800), "", fill=CARD, outline=RED, width=4)
            d.text((140, 470), "Plain block: learn all of H", font=font(40, True), fill=RED)
            text_block(d, (140, 540), "Starts near 0 (small weights).\nTarget (2.1, -0.95): far away.\nMust first rebuild x itself, then add delta.\nError at the start: 2.31", 34, INK, maxw=740, spacing=1.25)
        if step >= 3:
            box(d, (1000, 450, W - 100, 800), "", fill=CARD, outline=GREEN, width=4)
            d.text((1040, 470), "Residual block: learn only F", font=font(40, True), fill=GREEN)
            text_block(d, (1040, 540), "Output = F + x. With F near 0 it starts AT x.\nTarget F = (0.1, 0.05): tiny.\nOnly the small fix is left to learn.\nError at the start: 0.11", 34, INK, maxw=740, spacing=1.25)
            caption_box(d, "About 20 times closer. Analogy: editing a draft (F) beats rewriting it from scratch (H).", 850, 990, 34)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      'Welcome back. This is lecture seven, video fifteen: very deep networks, vanishing gradients, and residual connections. '
      'In video fourteen we built neural networks and trained them with backpropagation. Now we ask what happens when we '
      'stack many, many layers: one of the most famous problems of deep learning, and its surprisingly simple fix. It also '
      'prepares you for an exam question about vanishing and exploding gradients.',
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "More layers means a more expressive network, and backprop costs only a little more per layer.",
        "So why not make every network a thousand layers deep?",
        "Surprise: a deeper network can do WORSE, even on the training data.",
        "  This video: why (vanishing and exploding gradients), and how a skip connection fixes it."]),
      "Today's question. More layers give a more expressive network, and backpropagation costs only a little extra per layer. "
      'So why not make every network a thousand layers deep? Surprise: a deeper network can do worse, even on the training '
      'data. We find out why, and meet the skip connection, one extra plus sign that rescued deep learning.'),
    S(custom("Where we are", p_where(1)),
      'Where are we? In the deep learning stage. In week six we built layers of weights and ReLU and trained them by '
      'backpropagation.'),
    S(custom("Where we are", p_where(2)),
      "This video asks what goes wrong when the network becomes very deep, and shows the one line of code that fixes it."),
    S(custom("Where we are", p_where(3)),
      'Next video: huge inputs, like long signals and images, with tokens and convolutions.'),
]

# ---------------- What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/3): a layer", [
        "Input x0, then layers j = 1, 2, ..., L.",
        "Pre-activation: z_j = W_j x_(j-1) + b_j.  A linear step.",
        "Activation: x_j = max(0, z_j).  ReLU keeps positive numbers and turns negative ones into zero.",
        "The last layer has no ReLU: output o = z_L.",
        "Wider and deeper means more expressive."]),
      "Let's recall the network from week six. The input is x zero. Layer j first computes z j, which is W j times the "
      'previous output, plus a bias b j: a linear step. Then the ReLU turns it into x j, the maximum of zero and z j: '
      'positive numbers stay, negative numbers become zero. The last layer has no ReLU, and its output o is just z L. Wider '
      'and deeper networks can represent more functions. A naming note: we count layers without the input, so a network with '
      'one hidden layer is a two-layer network.',
      chapter="What you need first"),
    S(bullets("What you need first (2/3): training", [
        "Loss: how wrong is the output o compared with the true label y.  For squared loss: 1/2 (o - y)^2.",
        "Training: gradient descent on every weight and bias, using gradients from backpropagation.",
        "Backprop = the chain rule, organised so that one backward sweep gives all gradients.",
        "Cost of one forward plus backward pass: proportional to the number of layers L."]),
      'Second, training. The loss measures how wrong the output o is compared with the label y; for the squared loss, one '
      'half times o minus y, squared. We train by gradient descent on every weight and bias, with gradients from '
      'backpropagation: the chain rule from video three, organised so that one backward sweep gives all the gradients. Its '
      'cost grows only linearly with the number of layers.'),
]
SCENES += derivation_steps("What you need first (3/3): the error signal", [
    (r"\delta_j=\frac{\partial\mathcal{L}}{\partial z_j}", "the error signal at layer j: how much the loss changes when z_j changes",
     'Third, the backprop recipe, for one neuron per layer. The error signal delta j is the derivative of the loss with '
     'respect to z j: how much the loss changes when z j changes a little.'),
    (r"\delta_L=o-y", "at the output, the error signal is just the error",
     "At the last layer, with squared loss, delta L is simply the error, o minus y."),
    (r"\delta_j=\delta_{j+1}\cdot w_{j+1}\cdot\mathbb{I}(z_j>0)", "going one layer back: multiply by the next weight, and by 1 if the ReLU was on, 0 if it was off",
     'One layer back: delta j equals delta j plus one, times the weight w j plus one, times an indicator. The indicator is '
     'one when the ReLU of layer j was on, meaning z j was positive, and zero when it was off. An off ReLU blocks the '
     'gradient completely. Remember: every step backward is one more multiplication.'),
    (r"\frac{\partial\mathcal{L}}{\partial w_j}=\delta_j\cdot x_{j-1}", "the gradient of a weight: its error signal times the input it was multiplied with",
     'Finally, the gradient of the weight w j is delta j times x j minus one, the input that weight multiplied. We will '
     'follow the error signal back to the first layer.'),
], legend=[(r"\mathcal{L}", "loss"), (r"o,\ y", "output and label"), (r"\delta_j", "error signal at layer j"), (r"\mathbb{I}(z_j>0)", "1 if ReLU on, else 0"), (r"w_j", "weight of layer j")], size=62)

# ---------------- Weird things in deep nets ----------------
SCENES += [
    S(bullets("Can we now solve everything?", [
        "Depth gives expressivity. Backprop makes depth cheap (linear in L). So make networks very deep?",
        "For image networks, deeper helped up to about 19 layers.",
        "Beyond that, weird things start to happen.",
        "  Evidence: CIFAR-10 images, He et al. 2015, a 20-layer network against a 56-layer network."]),
      'Can we solve everything just by going deeper? For image networks deeper did help, up to about nineteen layers. Beyond '
      'that, weird things happen. The evidence is a famous experiment by He and colleagues in twenty fifteen on CIFAR ten, '
      'small images from ten classes: a twenty layer network against a fifty-six layer network.',
      chapter="Weird things in deep nets"),
    S(slide_image(L7, 6, "The 56-layer network is worse than the 20-layer one on the TRAINING error (left) and on the test error (right).", "A deeper network does worse"),
      'The two plots from the lecture: training error on the left, test error on the right, over the training iterations. In '
      'both, the fifty-six layer curve sits above the twenty layer curve. Look at the left plot: the deeper network is worse '
      'on the training data itself. The sudden drops around iteration three point two times ten to the fourth are the '
      'learning rate being decreased. The numbers on the plot are approximate.'),
    S(bullets("This is NOT overfitting", [
        "Overfitting: low TRAINING error, high TEST error.",
        "Here the training error is already worse. The deeper network is not even fitting the training set.",
        "The 56-layer family contains the 20-layer network: set the extra 36 layers to the identity (output = input).",
        "So its best possible training error is at least as low. ERM should find something at least as good."]),
      'Important: this is not overfitting, which means low training error but high test error. Here the training error itself '
      'is worse. That is strange, because the fifty-six layer family contains the twenty layer network: just let the extra '
      'thirty-six layers copy their input, the identity function. So its best possible training error is at least as low. Our '
      'optimizer simply failed to find it.'),
    S(bullets("Conclusion: an optimization problem", [
        "More expressive networks did not lower the empirical risk.",
        "So the optimizer (gradient descent with backprop) is not finding the ERM.",
        "Optimization is broken for very deep networks.",
        "  Where to look: follow the gradient backwards, from the output all the way to the first layer."],
        note="Not too many parameters, not too little data: the training procedure itself fails."),
      'The conclusion: the more expressive network did not lower the empirical risk, so the optimizer is not finding the '
      "empirical risk minimizer. Optimization is broken for very deep networks. To see a classic cause, let's follow the "
      'gradient backwards from the output to the first layer.'),
]
SCENES += pause_question(
    "A 56-layer network has higher TRAINING error than a 20-layer network. What is the right diagnosis?",
    ["Overfitting: the network is too expressive", "Underfitting caused by too little expressivity", "An optimization problem: training fails to find a good network", "The test set was too small"], 2,
    "The deeper class contains the shallower one, so its best training error cannot be worse. If training error is worse, the optimizer failed.",
    "Pause and think. A fifty-six layer network has higher training error than a twenty layer network. What is the right diagnosis? Overfitting; too little expressivity; an optimization problem; or a test set that was too small?",
    'The answer is C. The deeper class contains the shallower one, because extra layers can be the identity, so its best '
    'training error cannot be worse. When the achieved training error is worse, the optimizer failed. It is not '
    'overfitting, which would show as a gap between training and test, with low training error.')

# ---------------- Vanishing and exploding gradients ----------------
SCENES += [
    S(custom("Worked example: three layers", p_chain(0)),
      "Now the lecture's worked example: three layers, one neuron each. The input x zero is multiplied by w one to give z "
      'one. A ReLU gives x one. Then w two, another ReLU, then w three, and the output o equals z three.',
      chapter="Vanishing and exploding gradients"),
    S(custom("Worked example: three layers", p_chain(1)),
      "Now the backward pass. At the output the error signal is delta three, equal to o minus y, the error itself."),
    S(custom("Worked example: three layers", p_chain(2)),
      "One layer back, we multiply by w three, times the indicator that the ReLU of layer two was on. Assume every ReLU is on, so the indicators are all one."),
    S(custom("Worked example: three layers", p_chain(3)),
      "Another layer back, we multiply by w two, times the indicator for layer one. Every step back multiplies by one more weight."),
    S(custom("Worked example: three layers", p_chain(4)),
      'Finally, the gradient of w one is delta one times the input x zero. Read it as four parts: the error, the factor back '
      'to layer two, the factor back to layer one, and the input. Every extra layer adds one more factor. With fifty layers '
      'we would multiply forty-nine weights.'),
]
SCENES += derivation_steps("Worked example: fifty layers", [
    (r"\frac{\partial\mathcal{L}}{\partial w_1}=(o-y)\,w_L\,w_{L-1}\cdots w_2\;x_0", "all ReLUs on: one factor for every later layer, L minus 1 of them",
     'With L layers and every ReLU on, the gradient of the first weight is the error, times w L, times w L minus one, and so '
     'on down to w two, times the input x zero: L minus one weights multiplied.'),
    (r"\frac{\partial\mathcal{L}}{\partial w_1}=(o-y)\,w^{L-1}\,x_0", "suppose all weights equal the same number w",
     'Suppose all the weights have the same value w. The product collapses to w to the power L minus one. What does that do '
     'when L is large?'),
], legend=[(r"L", "number of layers"), (r"w", "the common weight"), (r"o-y", "output error"), (r"x_0", "network input")], size=64)
SCENES += [
    S(custom("Worked example: fifty layers", p_table_w(1)),
      'Take w equal to zero point nine, and w equal to one point one: only ten percent away from one. With three layers the '
      'factor is w squared: zero point eight one, and one point two one. Perfectly reasonable.'),
    S(custom("Worked example: fifty layers", p_table_w(2)),
      "With ten layers, w to the ninth: zero point three nine, and two point three six. Still reasonable. Three and ten layers are fine."),
    S(custom("Worked example: fifty layers", p_table_w(3)),
      'With fifty layers the exponent is forty-nine. Zero point nine to the forty-ninth is about zero point zero zero six, '
      'and one point one to the forty-ninth is about one hundred and seven. Note: the exponent is L minus one, forty-nine, '
      'not fifty; one point one to the fiftieth would be about one hundred and seventeen. The gradient of the first layer is '
      'almost nothing or a hundred times too big. A ten percent deviation per layer already breaks a fifty layer network.'),
    S(custom("The size of w to the power L minus one", p_logplot(2)),
      'The whole curve. The horizontal axis is the number of layers, the vertical axis the factor on a logarithmic scale: '
      'each gridline is a factor of one hundred thousand. The red line, w equal one point one, climbs without limit. The cyan '
      'line, zero point nine, sinks toward zero.'),
    S(custom("The size of w to the power L minus one", p_logplot(3)),
      "The green line is w exactly one: the factor stays at one forever. Only exactly one preserves the size of the gradient."),
    S(custom("The size of w to the power L minus one", p_logplot(5)),
      'Even weights extremely close to one fail. The lecture remarked that w equal to one point zero one or zero point nine '
      'nine will, after enough layers, explode or vanish. At two hundred layers one point zero one gives about seven; at a '
      'thousand layers about twenty thousand, while zero point nine nine gives about four times ten to the minus five. '
      'Everything is very sensitive to the starting weights.'),
    S(bullets("Exploding and vanishing gradients: definitions", [
        "Exploding gradient: large weights make the gradient huge. One giant update throws the network far away (even NaN).",
        "Vanishing gradient: small weights make the gradient tiny. The first layers barely learn.",
        "Both come from the same cause: the gradient is a PRODUCT of one factor per layer.",
        "Another vanishing cause: a ReLU that is off gives gradient exactly 0 to everything before it."],
        note="Exam answer: the gradient shrinks to 0 (vanishing) or blows up (exploding) as it travels back through many layers."),
      "Let's name these. Exploding gradient: large weights make the gradient huge, so one giant update throws the network far "
      'off, even to not-a-number. Vanishing gradient: small weights make the gradient tiny, so the first layers barely learn. '
      "Same cause: the gradient is a product with one factor per layer. Important for the exam: The lecturer's Moed B asks exactly "
      'for these two definitions, in a recurrent network. A third cause: a ReLU that is off gives gradient zero to everything '
      'before it.',
      exam="2026 Moed B, Q2(a): define vanishing and exploding"),
]
SCENES += [
    S(bullets("Many neurons: the same story with matrices", [
        "One neuron per layer: the gradient multiplies by a number w at each layer.",
        "Many neurons: it multiplies by a matrix W^T at each layer (the transpose).",
        "The indicator becomes a diagonal 0/1 matrix, the ReLU mask: it keeps the entries whose ReLU was on.",
        "General formula: one mask and one W^T for each later layer, then the error, then the input."]),
      'Now the real case, many neurons per layer. Same idea, but the number w becomes a matrix. Going backward through a '
      'layer multiplies by the transpose of its weight matrix, and the indicator becomes a diagonal matrix of zeros and ones, '
      'the ReLU mask, which keeps the entries whose ReLU was on. The gradient of W j has one mask and one transposed matrix '
      'for every later layer, then the error vector o minus y, then the input transposed.'),
]
SCENES += derivation_steps("Why eigenvalues?", [
    (r"\frac{\partial\mathcal{L}}{\partial W_1}=(W^{T})^{L-1}\,(\mathbf{o}-\mathbf{y})\,\mathbf{x}_0^{T}", "same W in every layer, all ReLUs on: the same matrix is multiplied by itself L minus 1 times",
     "To understand what a power of a matrix does, take the same matrix W in every layer, and all ReLUs on. The gradient contains W transposed, to the power L minus one."),
    (r"W^{T}\mathbf{v}=\lambda\mathbf{v}\ \Longrightarrow\ (W^{T})^{L-1}\mathbf{v}=\lambda^{L-1}\mathbf{v}", "an eigenvector v is only stretched, by its eigenvalue lambda: applying W^T again and again multiplies by lambda again and again",
     'Matrices have special directions, called eigenvectors. Multiply an eigenvector v by the matrix and you get the same '
     'vector stretched by a number lambda, its eigenvalue. Repeat: lambda to the power L minus one. So lambda plays the role '
     'of the number w.'),
    (r"\mathbf{o}-\mathbf{y}=a_1\mathbf{v}_1+\cdots+a_n\mathbf{v}_n", "any error vector can be written as a mix of eigenvectors (assuming W can be diagonalized)",
     'Any error vector is a mix of eigenvectors with coefficients a one up to a n. This assumes the matrix can be '
     'diagonalized, which is not always true, but gives the right intuition.'),
    (r"(W^{T})^{L-1}(\mathbf{o}-\mathbf{y})=a_1\lambda_1^{L-1}\mathbf{v}_1+\cdots+a_n\lambda_n^{L-1}\mathbf{v}_n", "each eigen-direction is multiplied by its own lambda to the power L minus 1",
     'Applying the matrix power to the mix, each direction is multiplied by its eigenvalue to the power L minus one. If even '
     'one eigenvalue has absolute value above one, that direction explodes. If all are below one, everything vanishes. For '
     'example, lambda one equal to one point one and lambda two equal to zero point five, at fifty layers: one direction is '
     'multiplied by about one hundred and seven, the other by almost zero.'),
], legend=[(r"W", "weight matrix"), (r"\mathbf{v}", "eigenvector"), (r"\lambda", "eigenvalue (not regularization!)"), (r"a_i", "coefficient of the error along v_i"), (r"L-1", "number of layers behind")], size=54,
   exam="2026 Moed B, Q2(b): eigenvalues below 1 vanish, above 1 explode")
SCENES += [
    S(bullets("Exam link: the RNN version (coming in a later lecture)", [
        "2026 Moed B, Q2: why do gradients vanish or explode in a recurrent network (RNN)?",
        "Official answer: the same matrix W_D is used at every time step (parameter sharing).",
        "Backpropagation through time multiplies by W_D over and over: a power of W_D.",
        "Eigenvalues of W_D below 1: vanishing. Above 1: exploding.",
        "  This is exactly the argument you just learned. The RNN itself comes in a later lecture."]),
      "Why this matters for the exam. The lecturer's twenty twenty-six Moed B, question two, asks why gradients vanish or explode in "
      'a recurrent neural network, or RNN: a network that reads a sequence step by step and reuses the same matrix at every '
      "step. We have not met RNNs yet; they come in a later lecture. But the official answer is today's argument: the same "
      'matrix is used at every time step, so backpropagation through time multiplies by a power of that matrix. Eigenvalues '
      'below one make the gradient vanish, above one make it explode.'),
]
SCENES += [
    S(custom("Fix 1 for exploding gradients: clipping", p_clip(0)),
      'How can we fight this? First, for exploding gradients: gradient clipping, by Mikolov, twenty twelve. Whenever a '
      'gradient is computed, cut every coordinate to the range from minus beta to plus beta.',
      chapter="Fixes: clipping, initialization"),
    S(custom("Fix 1 for exploding gradients: clipping", p_clip(1)),
      "The slide's example uses beta equal to one and the numbers we computed: the gradient one hundred and seven, zero point "
      'zero zero six becomes one, zero point zero zero six. The huge coordinate is cut to one, the small one is untouched. No '
      'layer gets an exploding step.'),
    S(custom("Fix 1 for exploding gradients: clipping", p_clip(2)),
      'There is a price. Clipping changes the direction of the gradient. In my own example, the gradient ten, two points '
      'mostly sideways, but after clipping to one, it becomes one, one, which points diagonally. We no longer step in the '
      'exact steepest direction.'),
    S(custom("Fix 1 for exploding gradients: clipping", p_clip(3)),
      'In summary: clipping is a simple fix for exploding gradients. The threshold beta is found by trial and error, the '
      'clipped direction is not exact, and, most important, vanishing gradients remain. We need another idea.'),
    S(custom("Bad initialization", p_factory(0)),
      'The second idea is the starting point. Imagine you are a bad employee in a very large factory, and the manager wants '
      'to tell you how much your work hurt the final product. You are one weight; the feedback is your gradient. In the first '
      'factory everyone else is a superhero: any mistake you make is loud, it changes the final product a lot, so the manager '
      'tells you.'),
    S(custom("Bad initialization", p_factory(1)),
      'In the second factory everyone else is a muppet. Your fix hardly changes the output, because the muppets mess '
      'everything up anyway. The feedback is tiny. That is vanishing: fixing you barely changes the output.'),
    S(custom("Bad initialization", p_factory(2)),
      'So initialization matters: poorly initialised layers make it impossible to assign credit to a single weight. A good '
      'starting point for the rest of the network lets the gradient identify a bad weight. Yes: the residual layer.'),
]
SCENES += pause_question(
    "In a 50-layer network with all weights equal to w and all ReLUs on, the first layer's gradient factor is w^49. For which w does it keep its size?",
    ["w = 0.9", "w = 0.99", "w = 1", "w = 1.01"], 2,
    "Only w = 1 gives 1 to every power. Any w below 1 vanishes, any w above 1 explodes (more slowly for w close to 1).",
    "Pause and think. In a fifty layer network, with all weights equal to w and all ReLUs on, the first layer's gradient factor is w to the forty-ninth. For which w does it keep its size? Zero point nine, zero point nine nine, one, or one point zero one?",
    'The answer is C, w equal to one. One to any power is one. Zero point nine nine to the forty-ninth is about zero point '
    'six, and one point zero one to the forty-ninth about one point six: not dramatic at fifty layers, but they keep '
    'drifting with depth, as the curves showed.')

# ---------------- Residual connections ----------------
SCENES += [
    S(custom("Residual layers: the idea", p_resblock(0)),
      'Now the main idea of this video, from He and colleagues in twenty fifteen: the residual connection, also called a skip '
      'connection. An ordinary block, with input x: a linear layer W one, then a ReLU, then another linear layer W two. The '
      'block computes W two times the maximum of W one x and zero. Call this function f orig, the original block.',
      chapter="Residual connections"),
    S(custom("Residual layers: the idea", p_resblock(1)),
      'Think of a staircase with an express elevator beside it. The stairs are the layers, the elevator is the skip: a wire '
      'that carries the input x directly to the output, where it is added to the result of the block.'),
    S(custom("Residual layers: the idea", p_resblock(2)),
      "In practice, the block's output is often multiplied by a small number alpha first, called the layer scale. Careful: "
      'this alpha has nothing to do with the learning rate. We come back to its job shortly.'),
    S(custom("Residual layers: the idea", p_resblock(3)),
      'In math, the residual block is f res of x equals W two max of W one x and zero, plus x. Why residual? The layers only '
      'have to learn the residual, what must be added to x to reach the desired output. If the right answer is x plus three, '
      'the block just learns plus three.'),
    S(bullets("Same expressivity, different gradients", [
        "Anything a network without skips can compute, the network with skips can compute too.",
        "Example: if the target is x + 3, the block learns '+3'. If it should do nothing: W2 = 0, so the block is the identity.",
        "So the skip does not make the network more powerful. The difference is only in the gradients.",
        "Instead of f3(f2(f1(x))) each function f_i(x) becomes f_i(x) + x."]),
      'Important: the skip connection does not make the network more expressive. Anything the old network could compute, the '
      'new one can too. If a block should do nothing, it sets W two to zero and the block becomes the identity. In the chain '
      'of functions, each f i of x is replaced by f i of x plus x. The difference is only in the gradients, which we study '
      'next.'),
    S(custom("PyTorch code for a residual block", p_code(0)),
      "In PyTorch, here is the forward function of such a block. The first line applies the linear layer lin one, then the ReLU, then the linear layer lin two. This is f orig of x."),
    S(custom("PyTorch code for a residual block", p_code(1)),
      "The second line, return out plus x, is the whole change. It makes f res of x."),
    S(custom("PyTorch code for a residual block", p_code(2)),
      "One practical condition: the block's output must have the same size as its input, otherwise you cannot add them. A one-line change, and the most important idea in training very deep networks."),
]
SCENES += [
    S(custom("Worked example: one block, one neuron", p_slope(0)),
      "Now why does it help? Take one block with one neuron, and ReLU on, so max of w one x and zero is just w one x. Without the skip, the block computes f orig of x equals w two times w one times x."),
    S(custom("Worked example: one block, one neuron", p_slope(1)),
      "Its slope, the derivative with respect to x, is w two times w one."),
    S(custom("Worked example: one block, one neuron", p_slope(2)),
      "With the skip, f res is w two w one x, plus x. Its slope is w two times w one, plus one. The skip added a plus one."),
    S(custom("Worked example: one block, one neuron", p_slope(3)),
      "Backpropagation through the block uses the chain rule: the derivative of the loss with respect to x is the derivative of the loss with respect to f, times the slope of the block. "
      "So going back through a block, the gradient is multiplied by w two w one without the skip, or by w two w one plus one with the skip."),
    S(custom("Two routes back", p_two_paths(0)),
      "Here is the picture behind the plus one. A block with a skip, drawn again with x on the left and the output on the right."),
    S(custom("Two routes back", p_two_paths(1)),
      "The skip is a second path from x to the output."),
    S(custom("Two routes back", p_two_paths(2)),
      "Backward, the gradient has two routes. Route one goes back through the layers, and gets multiplied by w two w one. That may be tiny."),
    S(custom("Two routes back", p_two_paths(3)),
      "Route two goes back along the skip. Nothing multiplies it except one, so it arrives at full size. The two routes add up."),
    S(custom("Two routes back", p_two_paths(4)),
      "Total slope: w two w one plus one. Even when the weights are tiny, the factor is close to one, not close to zero. This is the whole trick: the plus one is a direct path back through every block."),
]
SCENES += [
    S(custom("Worked example: fifty blocks", p_table_res(1)),
      'Now the fifty-block example from the lecture. Take n identical blocks, so the slopes multiply, with small weights: w '
      'one and w two both equal to zero point one. Without the skip, each block multiplies the gradient by zero point zero '
      'one. With the skip, by one point zero one. After one block: zero point zero one, versus one point zero one.'),
    S(custom("Worked example: fifty blocks", p_table_res(2)),
      "After ten blocks: zero point zero one to the tenth is ten to the minus twenty, which is zero for all practical purposes. One point zero one to the tenth is one point one."),
    S(custom("Worked example: fifty blocks", p_table_res(3)),
      "After fifty blocks: ten to the minus one hundred, against about one point six. The slide writes one point one and one point six four, truncating one point one oh five and one point six four five. "
      "So with skips, even small weights do not make the gradient vanish."),
    S(custom("Without and with skips", p_paths(2)),
      'The same idea as a picture. The top row is a network without skips: the gradient arrow gets thinner at every block. '
      'The bottom row has skips: the arrow keeps its thickness. The gradient reaches block one in both, but one carries '
      'almost nothing.'),
]
SCENES += derivation_steps("The general case with matrices", [
    (r"\nabla_{\mathbf{x}}f_{\mathrm{orig}}=W_1^{T}\,\mathbb{I}(\mathbf{z}>0)\,W_2^{T}", "no skip: the block's gradient is a product of matrices (one neuron: w2 w1)",
     "In general, with matrices, the gradient of the plain block with respect to its input is W one transposed, times the ReLU mask, times W two transposed. With one neuron, that is w two times w one."),
    (r"\nabla_{\mathbf{x}}f_{\mathrm{res}}=W_1^{T}\,\mathbb{I}(\mathbf{z}>0)\,W_2^{T}+\mathbf{I}", "with skip: the same, plus the identity matrix (one neuron: w2 w1 + 1)",
     "With the skip, we add the identity matrix I. With one neuron, that is w two w one plus one: the capital I plays the role of the number one, and W transposed plays the role of w."),
    (r"\mathrm{small}\ W\ \Longrightarrow\ \nabla_{\mathbf{x}}f_{\mathrm{res}}\approx\mathbf{I}", "even small weights cannot cause vanishing gradients",
     'So even with small weights, the gradient of a residual block is close to the identity and cannot vanish. Important for '
     "the exam: residual connections solve vanishing gradients. In the lecturer's Moed B, question three, stochastic depth, which "
     'randomly skips whole blocks, is explained as shortening the path the gradient travels, and it needs skip connections.'),
], legend=[(r"W_1,\ W_2", "weight matrices of the block"), (r"\mathbb{I}(\mathbf{z}>0)", "ReLU mask"), (r"\mathbf{I}", "identity matrix (the skip)"), (r"f_{\mathrm{res}}", "block with skip")], size=62,
   exam="2026 Moed B, Q3(b): skip connections shorten the gradient path")
SCENES += [
    S(bullets("Skips do not fix everything", [
        "Residual connections solve VANISHING gradients.",
        "They do NOT solve EXPLODING gradients: w2 w1 + 1 can still be huge. Example: w1 = w2 = 2, slope 5 per block, 5^10 is about ten million.",
        "Fix for exploding: start with small weights (layer scale alpha: a small number, so the block starts near the identity), plus gradient clipping.",
        "Together: very deep ResNets with more than 1000 layers can be trained."]),
      'Skips do not fix everything. They solve vanishing gradients, but not exploding gradients: with big weights, w two w '
      'one plus one can still be huge. With both weights equal to two, the slope is five per block, and five to the tenth is '
      'almost ten million. The recipe against exploding gradients: start with small weights, which is the job of the layer '
      'scale alpha, so the block starts close to the identity, plus gradient clipping. Together, networks with more than a '
      'thousand layers can be trained.'),
    S(custom("Results: deeper is now better", p_deep_results(0)),
      'Back to the experiment we began with. Plain network: twenty layers, about nine and a half percent test error; '
      'fifty-six layers, worse, about thirteen. These bars are read off the plot, so they are approximate.'),
    S(custom("Results: deeper is now better", p_deep_results(1)),
      "Now with residual connections, the same kind of networks give eight point seven five percent test error at twenty layers, six point nine seven at fifty-six, and six point four three at a hundred and ten layers."),
    S(custom("Results: deeper is now better", p_deep_results(2)),
      "Deeper is now better. The simple plus x rescued deep learning, and the networks you hear about today are built from such blocks."),
]

# ---------------- From Recitation 8 ----------------
SCENES += [
    S(custom("From Recitation 8: clipping by value", p_rclip(1)),
      'From Recitation 8. Back to clipping, with a gradient of five coordinates: zero point nine, three point eight, one '
      'hundred fifty, minus four point six, and zero point two. Clip each coordinate to the range minus one to one, so beta '
      'is one: zero point nine, one, one, minus one, zero point two. Only the coordinates outside the range were cut.',
      chapter="From Recitation 8"),
]
SCENES += derivation_steps("From Recitation 8: clipping by norm", [
    (r"\mathbf{g}\leftarrow\beta\cdot\frac{\mathbf{g}}{\|\mathbf{g}\|}\quad\text{if }\|\mathbf{g}\|>\beta", "if the whole gradient is longer than beta, shrink the WHOLE vector to length beta",
     'A second way to clip: by norm. Compute the length of the whole gradient vector. If it is larger than beta, divide the '
     'vector by its length and multiply by beta: the vector keeps its direction and gets length exactly beta. If it is '
     'already shorter, do nothing.'),
    (r"\|\mathbf{g}\|=\sqrt{0.9^2+3.8^2+150^2+(-4.6)^2+0.2^2}\approx150.1", "square each entry, add, take the square root",
     "For our vector, square each entry and add: zero point eight one, fourteen point four four, twenty-two thousand five hundred, twenty-one point one six, and zero point zero four. The sum is about twenty-two thousand five hundred thirty-six, and its square root is about one hundred fifty point one."),
    (r"\mathbf{g}\leftarrow\frac{1}{150.1}(0.9,\,3.8,\,150,\,-4.6,\,0.2)\approx(0.006,\,0.025,\,0.999,\,-0.031,\,0.001)", "every entry divided by the same number: the new length is exactly 1",
     "Divide every entry by one hundred fifty point one: zero point zero zero six, zero point zero two five, zero point nine nine nine, minus zero point zero three one, zero point zero zero one. The new length is exactly one."),
], legend=[(r"\mathbf{g}", "the gradient vector"), (r"\|\mathbf{g}\|", "its length (L2 norm)"), (r"\beta", "the threshold")], size=44)
SCENES += [
    S(custom("From Recitation 8: value or norm?", p_rclip(3)),
      'Compare the two. Value clipping cut the huge coordinate to one but left the small ones, so the vector now points in a '
      'different direction: its cosine with the original is only zero point five four. The slide just says that value '
      'clipping distorts the direction; the cosine is my own check. Norm clipping multiplies everything by the same number, '
      'so the direction is exactly kept: cosine one. The price: it needs the length over all the weights together, an extra '
      'pass over the parameters. Neither fixes vanishing gradients.'),
    S(bullets("From Recitation 8: why residual? Easy identity", [
        "In theory a 56-layer net is never worse than a 20-layer one: the extra 36 layers just have to pass x on unchanged.",
        "Plain block: FC, ReLU, FC must return EXACTLY x. Hard for gradient descent.",
        "Residual block: x_(l+1) = F(x_l) + x_l. Push the last layer's weights (and bias) to 0, then F = 0 and the output is x. Easy.",
        "So the plain deep net CAN be as good, but training does not find it; the residual one starts there."]),
      'Recitation 8 gives two more reasons for the skip. First, an easy identity. In theory a fifty-six layer network is '
      'never worse than a twenty layer one, because the extra thirty-six layers just pass x on unchanged. For a plain block, '
      'fully connected, ReLU, fully connected, returning exactly x is hard for gradient descent. For a residual block, push '
      'the weights of the last layer, and its bias, to zero: then F is zero and the output is x. Easy.'),
    S(custom("From Recitation 8: small corrections", p_resfix(1)),
      'The second reason: small corrections. A block has some target function H of x; a residual block learns only F, which '
      'is H minus x. Deep in the network x is already good, so H is about x plus a small fix, delta. My own example, not on '
      'the slide: x equal two, minus one, and delta equal zero point one, zero point zero five.'),
    S(custom("From Recitation 8: small corrections", p_resfix(2)),
      "A plain block starts near zero, because the weights are small. Its target is two point one, minus zero point nine five: far away. It must first rebuild x itself, and only then add the fix. The error at the start is about two point three."),
    S(custom("From Recitation 8: small corrections", p_resfix(3)),
      "A residual block starts near zero too, but its output is F plus x, so it starts at x. Its target is only delta, and the error at the start is about zero point one one, twenty times smaller. Like editing a draft instead of rewriting it from scratch."),
]

# ---------------- Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "Worse training error for a deeper net is NOT overfitting: it is an optimization failure.",
        "The vanishing gradient is a property of the BACKWARD pass (the product of many factors), not of the loss function.",
        "In the matrix case it is the eigenvalues of W that matter: below 1 vanish, above 1 explode. Here lambda is an eigenvalue, not the regularization constant.",
        "A residual connection does not add expressivity. It changes the gradient: +1 (identity) is added.",
        "Residual connections fix vanishing, clipping fixes exploding. Neither fixes both."],
        ),
      'Common mix-ups. One: worse training error for a deeper network is not overfitting; it is an optimization failure. Two: '
      'vanishing gradients come from the product of many factors in the backward pass. Three: for matrices, the eigenvalues '
      'of W matter, below one vanish, above one explode; this lambda is not the regularization constant. Four: a residual '
      'connection does not add expressivity, it adds the identity to the gradient. Five: residual connections fix vanishing, '
      'clipping fixes exploding; neither fixes both.',
      chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Very deep plain networks train worse, even on the training data: an optimization problem, not overfitting.",
        "The gradient is a product of one factor per layer: w^(L-1). Below 1 it vanishes, above 1 it explodes. With matrices: eigenvalues.",
        "Clipping fixes exploding (not vanishing). Bad initialization makes credit assignment hard.",
        "Residual connection: f(x) + x. Slope w2 w1 + 1: the gradient always has a direct route. Fixes vanishing, same expressivity.",
        "With small initial weights and clipping, networks with 1000+ layers can be trained."]),
      'Summary. Very deep plain networks train worse, even on the training data: an optimization problem, not overfitting. '
      'The gradient is a product of one factor per layer: w to the L minus one. Below one it vanishes, above one it explodes; '
      'with matrices, eigenvalues decide. Clipping fixes exploding gradients. A residual connection, f of x plus x, gives a '
      'slope of w two w one plus one, so the gradient always has a direct route back: it fixes vanishing, with the same '
      'expressivity. With small initial weights and clipping, we can train networks with more than a thousand layers.'),
    S(bullets("Answer from memory before video 16", [
        "1. Why is a 56-layer network with higher training error than a 20-layer one NOT overfitting, and what is the real problem?",
        "2. Compute 0.9^(L-1) and 1.1^(L-1) for L = 3, 10 and 50, and explain what happens to the gradient of the first layer.",
        "3. Write the residual block, say what slope the gradient gets going back through it, and why that stops vanishing.",
        "Then do the questions under this video, and read the lecturer's 2026 Moed B Q2 and Q3."]),
      'Before the next video, answer from memory. One: why is a fifty-six layer network with a higher training error than a '
      'twenty layer one not overfitting, and what is the real problem? Two: compute zero point nine and one point one to the '
      'power L minus one, for L equal three, ten and fifty, and say what happens to the gradient of the first layer. Three: '
      'write the residual block, say what slope the gradient gets going back through it, and why that stops vanishing. Next: '
      'huge inputs, like long signals and images, with tokens and convolutions.'),
]

# ======================================================================
QUESTIONS = [
 {'q': 'A 56-layer network has higher TRAINING error than a 20-layer network of the same kind. What does this show?',
  'options': ['The deeper network overfits', 'There is too little data', 'Training (optimization) of the deeper network fails to find a good solution', 'The 56-layer network is less expressive'],
  'answer': 2,
  'explain': 'The deeper class contains the shallower one (extra layers can be the identity), so its best training error cannot be worse. Worse training error means the optimizer failed. Overfitting would show low training error and high test error.'},
 {'q': 'One neuron per layer, all ReLUs on, all weights equal to w. What is the factor that multiplies (o - y) x0 in the gradient of the first weight in an L-layer network?',
  'options': ['w^L', 'w^(L-1)', 'L w', 'w / L'],
  'answer': 1,
  'explain': 'The first weight is behind L-1 later layers, each contributing one factor w. So the factor is w^(L-1).'},
 {'q': 'Weights all equal 0.9 and L = 50 layers. About how large is 0.9^49?',
  'options': ['0.9', '0.39', '0.006', '107'],
  'answer': 2,
  'explain': '0.9^49 is about 0.0057, written 0.006 on the slide. (0.39 is 0.9^9 for 10 layers; 107 is 1.1^49.)'},
 {'q': 'Matrix case: the same W in every layer, ReLUs on. The gradient has a factor (W^T)^(L-1). When does it explode?',
  'options': ['When all eigenvalues have absolute value below 1', 'When at least one eigenvalue has absolute value above 1', 'When W is symmetric', 'Never, matrices cannot explode'],
  'answer': 1,
  'explain': 'In the eigenvector basis each direction is multiplied by lambda^(L-1). One |lambda| above 1 is enough for that direction to explode. All |lambda| below 1 gives vanishing.',
  'exam': True},
 {'q': 'What does gradient clipping fix?',
  'options': ['Vanishing gradients', 'Exploding gradients', 'Both', 'Overfitting'],
  'answer': 1,
  'explain': 'Clipping cuts each coordinate of the gradient to [-beta, beta], so it prevents huge updates. Vanishing gradients remain; the clipped direction is not exact; beta is found by trial and error.'},
 {'q': 'For one neuron, ReLU on, what is the slope of the residual block f_res(x) = w2 w1 x + x?',
  'options': ['w2 w1', 'w2 w1 + 1', '(w2 w1) + x', '1'],
  'answer': 1,
  'explain': 'The derivative of w2 w1 x + x with respect to x is w2 w1 + 1. Without the skip it is only w2 w1.',
  'exam': True},
 {'q': 'w1 = w2 = 0.1 in every block. After 10 blocks the gradient factor is about ... without skips and ... with skips.',
  'options': ['10^-20 and 1.10', '10^-2 and 1.01', '0.1 and 1.1', '10^-10 and 2'],
  'answer': 0,
  'explain': 'Without skips each block multiplies by 0.01 (0.01^10 = 10^-20). With skips by 1.01 (1.01^10 = 1.105, shown as 1.10 on the slide).'},
 {'q': 'Which statement about residual connections is TRUE?',
  'options': ['They make the network more expressive', 'They fix both exploding and vanishing gradients on their own', 'They give the gradient a direct route back, so it cannot vanish, but exploding needs small initial weights and clipping', 'They require the block output to have a different size than the input'],
  'answer': 2,
  'explain': 'Same expressivity (W2 = 0 gives the identity), but the gradient slope is W^T-product + I. Exploding gradients are handled by small initial weights (layer scale) and clipping. The addition needs equal sizes. (Related to 2026 Moed B, Q3: stochastic depth needs skip connections.)',
  'exam': True},
 {'q': 'Recitation 8: clip the gradient (3, -4, 12) with beta = 5. Which statement is right? (Its norm is 13.)',
  'options': ['Value clipping gives (3, -4, 5) and changes the direction; norm clipping gives about (1.15, -1.54, 4.62) and keeps the direction', 'Both give (3, -4, 5)', 'Norm clipping gives (3, -4, 5) and value clipping about (1.15, -1.54, 4.62)', 'Neither changes the vector, because every coordinate is below beta'],
  'answer': 0,
  'explain': 'Value clipping cuts each coordinate to [-5, 5]: (3, -4, 5). Norm clipping: the length 13 is above 5, so g becomes 5 g / 13 = (1.15, -1.54, 4.62), length exactly 5, same direction. Norm clipping needs the norm over all weights (extra pass).'},
 {'q': 'Recitation 8: why can a residual block start training closer to its target than a plain block (x_(l+1) = F(x_l) + x_l)?',
  'options': ['Because it has more parameters', 'Because the block only has to learn the small fix F = H - x; with small weights it starts at the identity, while a plain block must first rebuild x itself', 'Because the skip makes the loss convex', 'Because it removes the ReLU'],
  'answer': 1,
  'explain': 'With F close to 0 the output equals x, and deep in the network the target H is about x plus a small delta. A plain block starts near 0 and must reproduce x through FC, ReLU, FC before adding the fix. Same expressivity, easier optimisation.'},
 {'q': 'Explain what the vanishing and exploding gradient problems are, and why they happen in a deep feed-forward network. Mention the eigenvalues.',
  'open': True,
  'explain': 'Vanishing: the gradient tends to 0 as it travels back through many layers, so early layers stop learning. Exploding: it becomes huge (even NaN), giving unstable updates. Cause: by backprop the gradient of an early weight is a product of one factor per later layer (a weight times a ReLU mask). Equal weights w give w^(L-1): below 1 vanishes, above 1 explodes. With the same matrix W repeated, it is (W^T)^(L-1): eigenvalues below 1 vanish, above 1 explode. (Like 2026 Moed B, Q2: the RNN version uses the same matrix at every time step.)',
  'exam': True},
 {'q': 'A residual block is f(x) = W2 max(W1 x, 0) + x. Show why a very deep stack of such blocks does not suffer from vanishing gradients, and say what a skip connection does NOT fix.',
  'open': True,
  'explain': 'The gradient of one block with respect to its input is W1^T I(z>0) W2^T + I. The identity I (one neuron: the +1) is a direct path back through every block, so even if the W terms are tiny the factor is close to I and not close to 0. With 50 blocks of w1 = w2 = 0.1: 0.01^50 = 10^-100 without skips versus 1.01^50 = 1.64 with skips. Skips do not fix exploding gradients (w2 w1 + 1 can be large): use small initial weights (layer scale) and gradient clipping.'},
]

EXAM_FOCUS = [
    "Explain vanishing and exploding gradients: the gradient is a product of one factor per layer, so w^(L-1) goes to 0 (w below 1) or to infinity (w above 1). With a matrix, the eigenvalues decide.",
    "Say why a residual connection helps: the block slope becomes w2 w1 + 1 (matrix: W-part + I), a direct route back, so no vanishing. Same expressivity. It does not fix exploding gradients (small initial weights and clipping do).",
    "Know the numbers: 0.9^(L-1) and 1.1^(L-1) for L = 3, 10, 50 (0.81/1.21, 0.39/2.36, 0.006/107) and 0.01^n against 1.01^n (10^-20 and 1.10 at n = 10; 10^-100 and 1.64 at n = 50).",
]

EXAM_PRACTICE = [
    "2026 Moed B, Question 2 (exams/IML_2026_Moed_B.pdf): vanishing and exploding gradients in a non-linear RNN. Part (a) uses this video directly; part (b) (RNN, BPTT) comes in a later lecture; official answer: exams/IML_2026_Moed_B_Answer.pdf",
    "2026 Moed B, Question 3 (exams/IML_2026_Moed_B.pdf), part (b): stochastic depth, which needs skip connections and the shortened gradient path from this video (dropout in part (a) and the rest of stochastic depth come later); official answer in the Moed B answer file.",
]

RECITATION_PRACTICE = [
    "Lecture 7, slide 9: recompute the factor w^(L-1) for w = 0.9 and w = 1.1 at L = 3, 10, 50 with a calculator.",
    "Lecture 7, slide 17: recompute 0.01^n and 1.01^n for n = 1, 10, 50, and then redo it with w1 = w2 = 0.2.",
    "Recitation 7 (backprop): redo the chain delta_j = delta_(j+1) w_(j+1) I(z_j > 0) on a 4-layer chain of your own numbers.",
    "Recitation 8, slide 9: clip g = (3, -4, 12) with beta = 5 by value and by norm (norm 13): (3, -4, 5) against (1.15, -1.54, 4.62). Which keeps the direction?",
    "Recitation 8, slide 13: x = (2, -1), H(x) = x + (0.1, 0.05). Error of a plain block and of a residual block that both start at output 0 (2.31 against 0.11), and say why the residual one trains faster.",
    "Self-check: for a chain of 5 blocks with weights w1 = 1, w2 = 1 per block, compute the gradient factor with and without skips.",
]

CHEATSHEET = [
    "Layer: z_j = W_j x_(j-1) + b_j, x_j = max(0, z_j), output o = z_L. Backprop: delta_L = o - y, delta_j = delta_(j+1) w_(j+1) I(z_j > 0), dL/dw_j = delta_j x_(j-1).",
    "A 56-layer plain net trains WORSE than a 20-layer one (also on training data): optimization failure, not overfitting.",
    "Equal weights w, ReLUs on: dL/dw_1 = (o - y) w^(L-1) x_0. 0.9^(L-1): 0.81, 0.39, 0.006; 1.1^(L-1): 1.21, 2.36, 107 for L = 3, 10, 50.",
    "Matrix: (W^T)^(L-1) (o - y): eigen-direction i is multiplied by lambda_i^(L-1). One |lambda| > 1 explodes, all |lambda| < 1 vanishes.",
    "Gradient clipping: g[i] = CLIP(grad_i, -beta, beta). Fixes exploding only; beta by trial and error; direction changes.",
    "Residual block: f_res(x) = W2 max(W1 x, 0) + x (PyTorch: return out + x). Same expressivity; W2 = 0 gives identity.",
    "Slope: f_orig: w2 w1;  f_res: w2 w1 + 1 (matrix: W1^T I(z>0) W2^T + I). 0.01^n vs 1.01^n: n = 10: 1e-20 vs 1.10; n = 50: 1e-100 vs 1.64.",
    "Recitation 8, clipping by norm: if ||g|| > beta then g <- beta g / ||g|| (keeps the direction, needs the norm over all weights). Example beta = 1: g = (0.9, 3.8, 150, -4.6, 0.2), ||g|| = 150.1, result (0.006, 0.025, 0.999, -0.031, 0.001); by value: (0.9, 1, 1, -1, 0.2).",
    "Recitation 8, why residual: easy identity (F = 0 gives output x, a plain FC-ReLU-FC must rebuild x exactly) and small corrections (block learns F = H - x, with H about x + delta, close to the initialisation).",
    "Skips fix vanishing, not exploding: small initial weights (layer scale alpha) + clipping. CIFAR-10 with skips: 8.75% (20), 6.97% (56), 6.43% (110) layers.",
]

FLASHCARDS = [
    {'front': 'Why is a 56-layer net with worse training error than a 20-layer net not overfitting?', 'back': 'Overfitting means low training error and high test error. Here the training error is worse, and the deeper class contains the shallower one (extra layers = identity). The optimizer failed: an optimization problem.', 'exam': False},
    {'front': 'Backprop recursion for one neuron per layer?', 'back': 'delta_L = o - y; delta_j = delta_(j+1) w_(j+1) I(z_j > 0); dL/dw_j = delta_j x_(j-1).', 'exam': False},
    {'front': 'Gradient of the first weight with L layers, all weights w, ReLUs on?', 'back': '(o - y) w^(L-1) x_0. One factor per later layer.', 'exam': False},
    {'front': 'Define vanishing and exploding gradients.', 'back': 'Vanishing: the gradient tends to 0 going backward, early layers stop learning. Exploding: the gradient becomes huge or NaN, unstable updates.', 'exam': True},
    {'front': 'Why do eigenvalues decide the matrix case?', 'back': 'The gradient has (W^T)^(L-1). An eigenvector v is multiplied by lambda^(L-1). One |lambda| > 1: explosion. All |lambda| < 1: vanishing.', 'exam': True},
    {'front': '0.9^(L-1) and 1.1^(L-1) for L = 3, 10, 50?', 'back': '0.81 / 1.21, 0.39 / 2.36, 0.006 / 107.', 'exam': False},
    {'front': 'What is gradient clipping and what does it fix?', 'back': 'g[i] = CLIP(grad_i, -beta, beta): cut each coordinate to [-beta, beta]. Fixes exploding gradients only; beta by trial and error; the direction is no longer exact; vanishing remains.', 'exam': False},
    {'front': 'Residual block formula and PyTorch line?', 'back': 'f_res(x) = W2 max(W1 x, 0) + x. In forward(): out = lin2(relu(lin1(x))); return out + x. Needs equal input and output size.', 'exam': False},
    {'front': 'Slope of a one-neuron block with and without a skip?', 'back': 'Without: w2 w1. With: w2 w1 + 1. The +1 is a direct path back (matrix: + I).', 'exam': True},
    {'front': 'w1 = w2 = 0.1, 50 blocks: gradient factor with and without skips?', 'back': 'Without: 0.01^50 = 10^-100. With: 1.01^50 = about 1.64 (slide shows 1.64).', 'exam': False},
    {'front': 'Do residual connections make the network more expressive?', 'back': 'No. Same expressivity (W2 = 0 gives the identity, a block can learn the residual). Only the gradients change.', 'exam': False},
    {'front': 'What do skip connections NOT fix, and what helps?', 'back': 'Exploding gradients (w2 w1 + 1 can be large). Use small initial weights (layer scale alpha) and gradient clipping.', 'exam': False},
    {'front': 'Gradient clipping by norm (Recitation 8): rule and difference from value clipping?', 'back': 'If ||g|| > beta: g <- beta g / ||g||. The whole vector is rescaled, so the direction is kept (cosine 1); value clipping cuts each coordinate and distorts the direction (cosine 0.54 in the slide example). Norm needs a pass over all weights.', 'exam': False},
    {'front': 'Recitation 8 example: clip (0.9, 3.8, 150, -4.6, 0.2) with beta = 1.', 'back': 'By value: (0.9, 1, 1, -1, 0.2). By norm: ||g|| = 150.1, result (0.006, 0.025, 0.999, -0.031, 0.001).', 'exam': False},
    {'front': 'Two reasons a residual block is easier to train (Recitation 8)?', 'back': '1) Easy identity: F = 0 (W -> 0) gives x_(l+1) = x_l, while a plain block must reproduce x exactly. 2) Small corrections: it learns F = H - x, and deep in the net H is about x + small delta, so the target is close to the initialisation (editing a draft vs rewriting).', 'exam': False},
    {'front': 'How does stochastic depth relate to skips (2026 Moed B Q3)?', 'back': 'It randomly skips whole blocks during training, so the input goes through the skip connection. It shortens the gradient path (helps vanishing); at test time all layers are active.', 'exam': True},
]
