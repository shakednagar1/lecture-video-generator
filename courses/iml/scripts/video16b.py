from engine import *
import math
from PIL import Image, ImageDraw

S = Scene

VIDEO = {'id': 'v16b-pooling-vgg',
 'number': 16.5,
 'label': '16b',
 'lecture': 7,
 'lecture_title': 'Deep networks and CNNs',
 'title': 'Convolutional networks, part b: receptive field, pooling, VGG and trained networks',
 'subtitle': "Recitation 8 convolution practice, receptive field, pooling, the lecturer's Moed B question 8, VGG, how far a token sees (212), depthwise "
             'convolution, ResNet-18, 1x1 and grouped convolutions, linear probing and finetuning',
 'source': 'Week 7, slides 55-67; Recitation 8, slides 15-33',
 'recitation': 'Recitation 8, slides 15-33: CNN motivation and shift robustness, the 5x5 convolution example, kernels as feature detectors, padding, '
               'multi-channel filters, striding, max and average pooling, ResNet-18, 1x1 convolution, regular, grouped, depthwise and '
               'depthwise-separable convolution (with parameter counts)'}

# ======================================================================
# helpers
# ======================================================================
L7 = "Lecturs/iml_2026_27_week07_student.pdf"

def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

EXB = "exams/IML_2026_Moed_B.pdf"

EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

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

# ---- receptive field ----
def p_rf1d(step):
    def p(d, im):
        text_block(d, (100, 160), "Receptive field: the input pixels one neuron can see. Each conv layer is 3 wide, stride 1.", 34, INK, True, maxw=1700)
        n, cw = 9, 110
        x0 = int((W - n * cw) / 2) - 100
        def yl(l): return 740 - 170 * l
        top = 4
        cols = [None, ORANGE, GREEN, PINK]
        for l in range(step + 1):
            y = yl(l)
            d.text((60, y + 18), "input" if l == 0 else f"layer {l}", font=font(30, True), fill=GREY)
            lo, hi = top - (step - l), top + (step - l)
            for i in range(n):
                inside = lo <= i <= hi
                col = CYAN if l == 0 else cols[l]
                d.rectangle([x0 + i * cw + 4, y, x0 + (i + 1) * cw - 4, y + 64], fill=(PALE_TE if inside else CARD), outline=(col if inside else EDGE), width=(4 if inside else 2))
            if l >= 1:
                for i in range(lo, hi + 1):
                    for j in (i - 1, i, i + 1):
                        if top - (step - l + 1) <= j <= top + (step - l + 1):
                            d.line([(x0 + (i + 0.5) * cw, y + 64), (x0 + (j + 0.5) * cw, yl(l - 1))], fill=DIM, width=2)
        yt = yl(step)
        box(d, (x0 + n * cw + 40, yt - 5, x0 + n * cw + 520, yt + 75), f"sees {2 * step + 1} input pixels", fill=PALE_OR, outline=ORANGE, size=32, color=ORANGE, bold=True)
        msgs = {1: "One layer: a neuron sees 3 input pixels (itself and one neighbour on each side).",
                2: "Two layers: it sees 3 neurons of layer 1, and each of those saw 3 pixels, overlapping. Together 5 pixels.",
                3: "Three layers: 7 pixels. Each extra 3-wide layer adds only 2. After L layers: 2L + 1."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

def p_rf2d(step):
    def p(d, im):
        text_block(d, (100, 160), "The same in 2D: two conv layers with 3 x 3 kernels, stride 1, no padding.", 34, INK, True, maxw=1500)
        c = 50
        ix, iy = 150, 300
        l1x, l1y = 760, 350
        l2x, l2y = 1200, 400
        in_f = {(r, cc): PALE_OR for r in range(1, 6) for cc in range(1, 6)} if step >= 2 else {}
        l1_f = {(r, cc): PALE_PU for r in range(1, 4) for cc in range(1, 4)} if step >= 1 else {}
        l2_f = {(1, 1): PALE_TE} if step >= 1 else {}
        grid(d, ix, iy, 7, 7, c, in_f, EDGE)
        grid(d, l1x, l1y, 5, 5, c, l1_f, EDGE)
        grid(d, l2x, l2y, 3, 3, c, l2_f, EDGE)
        center_text(d, ix + 3.5 * c, iy + 7 * c + 35, "input 7 x 7", 28, GREY)
        center_text(d, l1x + 2.5 * c, l1y + 5 * c + 35, "layer 1: 5 x 5", 28, GREY)
        center_text(d, l2x + 1.5 * c, l2y + 3 * c + 35, "layer 2: 3 x 3", 28, GREY)
        if step >= 1:
            dashed(d, (l2x + c, l2y + c), (l1x + 4 * c, l1y + c), CYAN, 3)
            dashed(d, (l2x + c, l2y + 2 * c), (l1x + 4 * c, l1y + 4 * c), CYAN, 3)
            d.rectangle([l1x + c, l1y + c, l1x + 4 * c, l1y + 4 * c], outline=PURPLE, width=5)
            d.rectangle([l2x + c, l2y + c, l2x + 2 * c, l2y + 2 * c], outline=CYAN, width=5)
        if step >= 2:
            dashed(d, (l1x + c, l1y + c), (ix + 6 * c, iy + c), PURPLE, 3)
            dashed(d, (l1x + c, l1y + 4 * c), (ix + 6 * c, iy + 6 * c), PURPLE, 3)
            d.rectangle([ix + c, iy + c, ix + 6 * c, iy + 6 * c], outline=ORANGE, width=6)
        msgs = {0: "Input 7 x 7, after one 3 x 3 conv: 5 x 5, after a second: 3 x 3 (7 - 3 + 1 = 5, then 5 - 3 + 1 = 3).",
                1: "The centre neuron of layer 2 looks at a 3 x 3 block of layer 1.",
                2: "Each of those 9 neurons looked at a 3 x 3 block of the input. The blocks overlap: together a 5 x 5 block of the input."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

# ---- pooling ----
PX = [[1, 1, 2, 4], [5, 6, 7, 8], [3, 2, 1, 0], [1, 2, 3, 4]]

PQ = [[(0, 0), (0, 1), (1, 0), (1, 1)], [(0, 2), (0, 3), (1, 2), (1, 3)], [(2, 0), (2, 1), (3, 0), (3, 1)], [(2, 2), (2, 3), (3, 2), (3, 3)]]

PCOL = [CYAN, TEAL, ORANGE, PINK]

PPALE = [PALE_TE, PALE_GR, PALE_OR, PALE_RE]

def p_pool(step):
    def p(d, im):
        text_block(d, (100, 160), "Pooling: shrink the image. Take every 2 x 2 patch (stride 2) and keep ONE number.", 34, INK, True, maxw=1700)
        x0, y0, cell = 140, 290, 110
        n_show = {0: 0, 1: 1, 2: 4, 3: 4}[step]
        fills = {}
        for q in range(n_show):
            for rc in PQ[q]:
                fills[rc] = PPALE[q]
        grid(d, x0, y0, 4, 4, cell, fills, EDGE, PX, 40)
        for q in range(n_show):
            (r0, c0), (r1, c1) = PQ[q][0], PQ[q][3]
            d.rectangle([x0 + c0 * cell, y0 + r0 * cell, x0 + (c1 + 1) * cell, y0 + (r1 + 1) * cell], outline=PCOL[q], width=6)
        d.text((x0, y0 - 45), "input slice 4 x 4", font=font(30, True), fill=CYAN)
        mx, my, mc = 760, 340, 130
        d.text((mx, my - 85), "max pool 2x2, stride 2", font=font(30, True), fill=ORANGE)
        mv = [[6, 8], [3, 4]]
        vals = [["?", "?"], ["?", "?"]]
        mf = {}
        for q in range(n_show):
            r, c = divmod(q, 2)
            vals[r][c] = mv[r][c]
            mf[(r, c)] = PPALE[q]
        grid(d, mx, my, 2, 2, mc, mf, ORANGE, vals, 44, {(r, c): PCOL[r * 2 + c] for r in range(2) for c in range(2)})
        arrow(d, (x0 + 4 * cell + 20, 500), (mx - 20, 500), GREY, 4, 14)
        if step >= 1:
            text_block(d, (700, 660), "max(1, 1, 5, 6) = 6" if step == 1 else "maxima: 6, 8, 3, 4", 36, INK, True, maxw=700)
        if step >= 3:
            ax = 1240
            d.text((ax, my - 85), "average pool instead", font=font(30, True), fill=GREEN)
            av = [["3.25", "5.25"], ["2", "2"]]
            grid(d, ax, my, 2, 2, 150, {(r, c): PALE_GR for r in range(2) for c in range(2)}, GREEN, av, 40)
            text_block(d, (ax - 20, 690), "(1+1+5+6)/4 = 3.25", 34, GREEN, True, maxw=600)
        msgs = {0: "A 4 x 4 slice of one channel (numbers from the lecture slide). We cut it into four 2 x 2 patches.",
                1: "The top-left patch holds 1, 1, 5, 6. Max pooling keeps the largest: 6.",
                2: "The four patches give 6, 8, 3, 4: a 2 x 2 output. The image is half as wide and half as high.",
                3: "Average pooling keeps the mean instead. Either way: NO weights to learn, and each channel is pooled separately."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

def p_pyramid(step):
    def p(d, im):
        text_block(d, (100, 160), "Pooling again and again: a feature pyramid. Blue = the input area one token covers.", 34, INK, True, maxw=1700)
        c = 40
        yb = 740
        sizes = [8, 4, 2]
        xs = [160, 760, 1260]
        names = ["8 x 8 tokens", "4 x 4", "2 x 2"]
        shown = step + 1
        for k in range(shown):
            n = sizes[k]
            x, y = xs[k], yb - n * c
            nb = 2 ** (step - k) if step >= 1 else (1 if k == 0 else 0)
            fl = {(r, cc): PALE_TE for r in range(nb) for cc in range(nb)}
            grid(d, x, y, n, n, c, fl, EDGE)
            if nb:
                d.rectangle([x, y, x + nb * c, y + nb * c], outline=CYAN, width=5)
            center_text(d, x + n * c / 2, y - 30, names[k], 28, GREY)
            if k < shown - 1:
                arrow(d, (x + n * c + 30, yb - 120), (xs[k + 1] - 30, yb - 120), GREY, 4, 14, label="pool 2x2", label_size=26, label_offset=(0, -35))
        msgs = {0: "Start with 8 x 8 tokens, each one pixel.",
                1: "After one pool: 4 x 4 tokens. Each token now covers 2 x 2 input pixels (the blue square).",
                2: "After the second pool: 2 x 2 tokens; one token covers a 4 x 4 block. Each pool: 4x fewer tokens, field of view 2x wider."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

# ---- From Recitation 8: the 5 x 5 example, padding, per-channel kernels, stride ----
R8 = "Recitations/Recitation 8 - 2027.pdf"

R8X = [[3, 3, 2, 1, 0], [0, 0, 1, 3, 1], [3, 1, 2, 2, 3], [2, 0, 0, 2, 2], [2, 0, 0, 0, 1]]

R8K = [[0, 1, 2], [2, 2, 0], [0, 1, 2]]

R8Y = [[sum(R8X[r + i][c + j] * R8K[i][j] for i in range(3) for j in range(3)) for c in range(3)] for r in range(3)]

def p_r8conv(shown, hl=None):
    """shown: list of output cells (r, c) already filled; hl: the window (r, c) currently highlighted."""
    def p(d, im):
        text_block(d, (100, 160), "Recitation 8: a 5 x 5 input, a 3 x 3 kernel, no padding, stride 1.", 34, INK, True, maxw=1700)
        x0, y0, cell = 100, 270, 100
        d.text((x0, y0 - 45), "input (5 x 5)", font=font(30, True), fill=CYAN)
        grid(d, x0, y0, 5, 5, cell, None, CYAN, R8X, 40)
        fx, fy, fc = 700, 270, 90
        d.text((fx, fy - 45), "kernel (3 x 3)", font=font(30, True), fill=ORANGE)
        grid(d, fx, fy, 3, 3, fc, {(r, c): PALE_OR for r in range(3) for c in range(3)}, ORANGE, R8K, 38, None, 2)
        ox, oy, oc = 1100, 270, 120
        d.text((ox, oy - 45), "output (3 x 3)", font=font(30, True), fill=PINK)
        vals = [["?"] * 3 for _ in range(3)]
        fills = {}
        for (r, c) in shown:
            vals[r][c] = R8Y[r][c]
            fills[(r, c)] = PALE_RE
        grid(d, ox, oy, 3, 3, oc, fills, PINK, vals, 40)
        if hl is not None:
            r, c = hl
            d.rounded_rectangle([x0 + c * cell - 4, y0 + r * cell - 4, x0 + (c + 3) * cell + 4, y0 + (r + 3) * cell + 4], radius=8, outline=ORANGE, width=6)
            d.rounded_rectangle([ox + c * oc, oy + r * oc, ox + (c + 1) * oc, oy + (r + 1) * oc], radius=6, outline=ORANGE, width=5)
            win = [R8X[r + i][c + j] for i in range(3) for j in range(3)]
            wf = [R8K[i][j] for i in range(3) for j in range(3)]
            terms = " + ".join(f"{b}x{a}" for a, b in zip(win, wf))
            text_block(d, (100, 800), f"kernel x window:  {terms}  =  {R8Y[r][c]}", 31, INK, True, maxw=1700)
            text_block(d, (100, 880), "Multiply entry by entry, then add: one output number per window.", 30, GREY, maxw=1700)
        else:
            text_block(d, (100, 800), "The kernel slides over the input. At each position: multiply entry by entry, add everything, write ONE number.", 30, GREY, maxw=1700)
    return p

def p_r8pad(step):
    def p(d, im):
        text_block(d, (100, 160), "Padding: in how many 3 x 3 windows does each pixel of a 5 x 5 input appear? (stride 1)", 34, INK, True, maxw=1700)
        cell = 100
        nop = [[1, 2, 3, 2, 1], [2, 4, 6, 4, 2], [3, 6, 9, 6, 3], [2, 4, 6, 4, 2], [1, 2, 3, 2, 1]]
        pad = [[4, 6, 6, 6, 4], [6, 9, 9, 9, 6], [6, 9, 9, 9, 6], [6, 9, 9, 9, 6], [4, 6, 6, 6, 4]]
        for k, (grid_v, ttl, col, x0) in enumerate([(nop, "no padding", CYAN, 150), (pad, "padding 1 (zeros around)", GREEN, 1000)]):
            if k + 1 > step: break
            d.text((x0, 255), ttl, font=font(34, True), fill=col)
            fills = {}
            colors = {}
            for r in range(5):
                for c in range(5):
                    v = grid_v[r][c]
                    fills[(r, c)] = PALE_RE if v <= 2 else (PALE_OR if v <= 6 else PALE_GR)
            grid(d, x0, 310, 5, 5, cell, fills, col, grid_v, 40)
        if step == 1:
            box(d, (800, 330, 1800, 480), "corner pixel: 1 window.  Centre pixel: 9 windows.", fill=PALE_OR, outline=ORANGE, size=36)
            box(d, (800, 520, 1800, 700), "The output is only 3 x 3: the edges are trimmed, and the border pixels hardly count.", fill=CARD, outline=EDGE, size=34)
        if step == 2:
            caption_box2(d, "With padding 1 the output is 5 x 5 (same size) and the corner pixel now appears in 4 windows, an edge pixel in 6, an inner one in 9.", 850, 990, 32)
    return p

def p_r8multi(step):
    def p(d, im):
        text_block(d, (100, 160), "Multi-channel: a FILTER is a collection of kernels, one kernel per input channel.", 34, INK, True, maxw=1700)
        chans = [("R channel", "kernel K_R", RED, PALE_RE), ("G channel", "kernel K_G", GREEN, PALE_GR), ("B channel", "kernel K_B", CYAN, PALE_TE)]
        for i, (a, b, col, pale) in enumerate(chans):
            y = 270 + i * 140
            box(d, (100, y, 520, y + 100), a, fill=pale, outline=col, size=34, color=col, bold=True)
            arrow(d, (525, y + 50), (640, y + 50), col, 4, 14)
            box(d, (650, y, 1130, y + 100), b + "  (unique weights)", fill=CARD, outline=col, size=30)
            arrow(d, (1135, y + 50), (1250, 410), col, 4, 14)
        circle(d, (1290, 410), 42, fill=PALE_PU, outline=PURPLE, width=4, text="+", size=50)
        center_text(d, 1290, 520, "sum the 3 results", 26, GREY)
        if step >= 1:
            arrow(d, (1336, 410), (1440, 410), GREY, 4, 14)
            box(d, (1450, 350, 1820, 470), "+ bias b, then ReLU", fill=PALE_OR, outline=ORANGE, size=32, color=ORANGE, bold=True)
            arrow(d, (1635, 475), (1635, 560), GREY, 4, 14)
            box(d, (1450, 570, 1820, 670), "ONE output channel", fill=PALE_GR, outline=GREEN, size=32, color=GREEN, bold=True)
            formula(im, (960, 760), r"f(z)=\max\left(0,\ \sum_{c=1}^{C}K_c*z_c+b\right)", 62, "mm", maxw=1500)
            caption_box2(d, "M filters give M output channels (concatenate them). Parameters M (K x K x C + 1): the same count as before.", 850, 990, 32)
    return p

def p_r8stride(step):
    def p(d, im):
        text_block(d, (100, 160), "Stride 2 on the same 5 x 5 input and kernel: skip every other window position.", 34, INK, True, maxw=1700)
        x0, y0, cell = 100, 270, 100
        grid(d, x0, y0, 5, 5, cell, None, CYAN, R8X, 40)
        cols = [ORANGE, PINK, GREEN, TEAL]
        starts = [(0, 0), (0, 2), (2, 0), (2, 2)]
        for q, (r, c) in enumerate(starts[:step]):
            d.rounded_rectangle([x0 + c * cell + 6 * q, y0 + r * cell + 6 * q, x0 + (c + 3) * cell - 6 * q, y0 + (r + 3) * cell - 6 * q], radius=8, outline=cols[q], width=5)
        ox, oy, oc = 1000, 340, 150
        d.text((ox, oy - 50), "output (2 x 2)", font=font(30, True), fill=PINK)
        vals = [["?", "?"], ["?", "?"]]
        fills = {}
        for q, (r, c) in enumerate(starts[:step]):
            vals[r // 2][c // 2] = R8Y[r][c]
            fills[(r // 2, c // 2)] = PALE_RE
        grid(d, ox, oy, 2, 2, oc, fills, PINK, vals, 44, {(r // 2, c // 2): cols[q] for q, (r, c) in enumerate(starts)})
        formula(im, (1150, 740), r"\left\lfloor\frac{5+0-3}{2}\right\rfloor+1=2", 54, "mm", maxw=900)
        caption_box2(d, "Window positions 1 and 3 only: the outputs are the entries 12, 17, 9, 14 of the stride-1 result. About half the size in each direction.", 850, 990, 32)
    return p

# ---- VGG ----
def p_vgg(step):
    def p(d, im):
        text_block(d, (100, 160), "VGG (2014): five blocks of [3 x 3 conv + ReLU] layers, each block ending with a max pool, then a classifier.", 34, INK, True, maxw=1700)
        stages = [("conv1", "2 convs", "224x224x64"), ("conv2", "2 convs", "112x112x128"), ("conv3", "3 convs", "56x56x256"),
                  ("conv4", "3 convs", "28x28x512"), ("conv5", "3 convs", "14x14x512")]
        pools = ["112x112", "56x56", "28x28", "14x14", "7x7"]
        for i, (n, c, s) in enumerate(stages):
            if step < 1 and i > 1: break
            x = 75 + i * 360
            box(d, (x, 300, x + 330, 500), "", fill=PALE_TE, outline=CYAN, width=3)
            center_text(d, x + 165, 335, n, 36, CYAN, True)
            center_text(d, x + 165, 385, c, 30, INK)
            center_text(d, x + 165, 435, "-> " + s, 30, INK, True)
            box(d, (x + 60, 520, x + 270, 580), "max pool", fill=PALE_RE, outline=RED, size=28, color=RED, bold=True)
            center_text(d, x + 165, 610, "-> " + pools[i], 28, GREY)
        if step >= 1:
            center_text(d, 960, 680, "5 pools: height and width halve each time (224 -> 112 -> 56 -> 28 -> 14 -> 7). Channels grow: 64, 128, 256, 512, 512.", 30, GREY, False, maxw=1700)
        if step >= 2:
            box(d, (75, 740, 575, 840), "7x7x512 = 25,088 numbers, flattened", fill=CARD, outline=ORANGE, size=30)
            for i, (n, s) in enumerate([("fc6", "4096"), ("fc7", "4096"), ("fc8", "1000")]):
                x = 680 + i * 400
                arrow(d, (x - 100, 790), (x - 5, 790), GREY, 4, 14)
                box(d, (x, 740, x + 340, 840), f"{n}: {s}", fill=PALE_GR, outline=GREEN, size=34, color=GREEN, bold=True)
        msgs = {0: "Blue = convolution + ReLU, red = max pooling. We show the first two blocks.",
                1: "13 conv layers (2 + 2 + 3 + 3 + 3) and 5 pools: the whole feature-extraction part.",
                2: "Then 3 fully connected layers (green): fc6 and fc7 with 4096 numbers, fc8 with 1000 class scores."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

# ---- how far can a token see ----
def rf_rows():
    seq = [('conv 3', 2)] * 0
    layers = [("conv 3", 2), ("pool 2", 1), ("conv 3", 2), ("pool 2", 1), ("conv 3", 3), ("pool 2", 1), ("conv 3", 3), ("pool 2", 1), ("conv 3", 3), ("pool 2", 1)]
    rows = []
    r, j = 1, 1
    for name, n in layers:
        for _ in range(n if name.startswith("conv") else 1):
            if name.startswith("conv"):
                add = 2 * j
                r += add
                rows.append((name, j, add, r))
            else:
                add = 1 * j
                r += add
                rows.append((name, j, add, r))
                j *= 2
    return rows

RFROWS = rf_rows()

def p_rftable(k, note=None):
    def p(d, im):
        text_block(d, (100, 160), "One row of pixels, 3-wide convs. step = pixels between two tokens. conv adds 2 x step; pool adds 1 x step, then the step doubles.", 30, INK, True, maxw=1700)
        for col in range(2):
            x0 = 130 + col * 880
            for c, (t, w) in enumerate([("layer", 220), ("step", 170), ("adds", 170), ("sees", 220)]):
                pass
            hx = [x0, x0 + 240, x0 + 420, x0 + 600]
            for h, t in zip(hx, ["layer", "step", "adds", "sees"]):
                d.text((h, 255), t, font=font(30, True), fill=GREY)
            d.line([(x0, 295), (x0 + 800, 295)], fill=EDGE, width=2)
            for rr in range(9):
                idx = col * 9 + rr
                if idx >= k: break
                name, j, add, sees = RFROWS[idx]
                y = 310 + rr * 62
                pool = name.startswith("pool")
                last = idx == k - 1
                fill = PALE_RE if pool else PALE_TE
                if last: d.rounded_rectangle([x0 - 10, y - 4, x0 + 800, y + 52], radius=10, fill=fill, outline=ORANGE, width=3)
                col_t = RED if pool else INK
                d.text((hx[0], y + 4), name, font=font(32, True), fill=col_t)
                d.text((hx[1], y + 4), str(j), font=font(32), fill=INK)
                d.text((hx[2], y + 4), f"+ {add}", font=font(32), fill=INK)
                d.text((hx[3], y + 4), str(sees), font=font(32, True), fill=CYAN)
        if note:
            caption_box2(d, note, 880, 990, 32)
    return p

# ---- averaging, learned weights, depthwise, full ----
def p_threew(step):
    def p(d, im):
        text_block(d, (100, 160), "g = 1 (window M = 3), C = 2 channels. Three tokens in, ONE new token out.", 34, INK, True, maxw=1700)
        # inputs
        xs = [(2, 6), (4, 3), (9, 0)]
        names = ["x(i-1)", "x(i)", "x(i+1)"]
        for i, (a, b) in enumerate(xs):
            x = 560 + i * 130
            d.text((x + 10, 215), names[i], font=font(24), fill=GREY)
            box(d, (x, 245, x + 110, 300), str(a), fill=PALE_TE, outline=CYAN, size=34, bold=True, radius=8)
            box(d, (x, 305, x + 110, 360), str(b), fill=PALE_GR, outline=GREEN, size=34, bold=True, radius=8)
        d.text((330, 255), "channel 1", font=font(28), fill=CYAN)
        d.text((330, 315), "channel 2", font=font(28), fill=GREEN)
        d.text((1180, 215), "new token", font=font(28, True), fill=PINK)
        d.text((1560, 215), "# weights", font=font(28, True), fill=GREY)
        rows = [("Average", "all weights 1/3, fixed", "1/3   1/3   1/3", "(2+4+9)/3 = 5\n(6+3+0)/3 = 3", "(5, 3)", "0"),
                ("Learned weights", "one e_j per position, shared", "-1   0   1", "ch1: -2+0+9 = 7\nch2: -6+0+0 = -6", "(7, -6)", "3 = M"),
                ("Depthwise conv", "own weights per channel", "ch1: -1 0 1\nch2:  1 2 1", "ch1: -2+0+9 = 7\nch2: 6+6+0 = 12", "(7, 12)", "6 = M C"),
                ("Full conv", "2x2 matrix per position", "[-1 0; 0 1]  [0 1; 1 2]\n[1 0; 0 1]", "out1: -2+9+3 = 10\nout2: 4+6+6+0 = 16", "(10, 16)", "12 = M C C")]
        cols = [ORANGE, PURPLE, GREEN, PINK]
        for i, (nm, sub, wts, calc, out, nw) in enumerate(rows):
            if i + 1 > step: break
            y = 395 + i * 125
            box(d, (100, y, W - 100, y + 115), "", fill=CARD, outline=cols[i], width=3)
            d.text((120, y + 8), nm, font=font(36, True), fill=cols[i])
            text_block(d, (120, y + 62), sub, 24, GREY, maxw=440)
            text_block(d, (590, y + 12), wts, 32, INK, True, maxw=560, spacing=1.15)
            text_block(d, (1030, y + 12), calc, 30, INK, False, maxw=480, spacing=1.15)
            center_text(d, 1520, y + 57, out, 36, PINK, True)
            center_text(d, 1715, y + 57, nw, 32, GREEN, True)
        if step >= 5:
            caption_box2(d, "7 x 7 window, C = 256: depthwise 49 x 256 = 12,544 weights; full conv 49 x 256 x 256 = 3,211,264.", 905, 995, 32)
    return p

# ---- using trained networks ----
def p_probe(step):
    def p(d, im):
        text_block(d, (100, 160), "Take a trained network (VGG). Its layer before the last gives a vector for every image.", 34, INK, True, maxw=1700)
        box(d, (80, 270, 360, 370), "image", fill=PALE_TE, outline=CYAN, size=36, color=CYAN, bold=True)
        arrow(d, (365, 320), (470, 320), GREY, 4, 14)
        box(d, (480, 250, 1100, 390), "conv + pool blocks, then fc6, fc7\n(trained on a big dataset)", fill=CARD, outline=ORANGE, size=32)
        arrow(d, (1105, 320), (1210, 320), GREY, 4, 14)
        box(d, (1220, 270, 1840, 370), "representation: 4096 numbers", fill=PALE_PU, outline=PURPLE, size=34, color=PURPLE, bold=True)
        if step >= 1:
            box(d, (80, 440, 920, 740), "", fill=PALE_GR, outline=GREEN, width=3)
            d.text((110, 460), "Linear probing", font=font(44, True), fill=GREEN)
            text_block(d, (110, 535), "Network FROZEN. Train only a linear classifier on the 4096 numbers.", 36, INK, maxw=780)
            text_block(d, (110, 665), "Cheap, and can work very well.", 34, GREY, maxw=780)
        if step >= 2:
            box(d, (1000, 440, 1840, 740), "", fill=PALE_TE, outline=CYAN, width=3)
            d.text((1030, 460), "Nearest neighbours", font=font(44, True), fill=CYAN)
            text_block(d, (1030, 535), "k-NN with L2 distance on the 4096 numbers. NOTHING is trained.", 36, INK, maxw=780)
            text_block(d, (1030, 665), "Images of the same kind land close together.", 34, GREY, maxw=780)
        if step >= 3:
            box(d, (80, 760, 1840, 890), "", fill=PALE_OR, outline=ORANGE, width=3)
            d.text((110, 770), "Finetuning", font=font(44, True), fill=ORANGE)
            text_block(d, (110, 828), "Initialise a new model with the pretrained weights, then KEEP TRAINING them (all layers) on the new data.", 34, INK, maxw=1700)
        if step >= 4:
            caption_box2(d, "Foundation model = train a massive model on a huge general dataset once, then finetune it for your task.", 905, 995, 32)
    return p

# ---- Moed B Q8 picture ----
def p_q8(step):
    def p(d, im):
        text_block(d, (100, 160), "Moed B Q8: RGB 32 x 32 x 3  ->  conv (16 filters, 3x3, padding 1)  ->  max pool 2x2.", 34, INK, True, maxw=1300)
        slab(d, 120, 420, 230, 230, 40, PALE_TE, CYAN)
        center_text(d, 235, 730, "32 x 32 x 3", 34, CYAN, True)
        center_text(d, 235, 775, "input", 28, GREY)
        if step >= 1:
            arrow(d, (440, 540), (680, 540), ORANGE, 5, 16)
            center_text(d, 560, 430, "CONV", 34, ORANGE, True)
            center_text(d, 560, 470, "16 filters 3x3x3", 26, GREY)
            center_text(d, 560, 505, "pad 1, stride 1", 26, GREY)
            slab(d, 720, 420, 230, 230, 120, PALE_RE, PINK)
            center_text(d, 835, 730, "32 x 32 x 16", 34, PINK, True)
        if step >= 2:
            arrow(d, (1130, 540), (1370, 540), GREEN, 5, 16)
            center_text(d, 1250, 430, "MAX POOL", 34, GREEN, True)
            center_text(d, 1250, 470, "2x2, stride 2", 26, GREY)
            slab(d, 1410, 480, 115, 115, 120, PALE_GR, GREEN)
            center_text(d, 1520, 730, "16 x 16 x 16", 34, GREEN, True)
        msgs = {0: "The input is height 32, width 32, depth 3.",
                1: "(32 + 2 - 3) / 1 + 1 = 32: the padding keeps the size. 16 filters give 16 channels.",
                2: "Pooling halves height and width: (32 - 2) / 2 + 1 = 16. The channels stay 16."}
        caption_box2(d, msgs[step], 880, 990, 32)
    return p

def p_resnet(step):
    def p(d, im):
        text_block(d, (100, 160), "ResNet-18, read from the Recitation 8 figure (spatial sizes are for a 224 x 224 input).", 34, INK, True, maxw=1700)
        stages = [("stem", "3x3 conv, 64", "(real network: 7x7 conv, stride 2, + max pool)", GREY, CARD, "112 -> 56"),
                  ("stage 1", "2 blocks, 4 convs 3x3, 64 channels", "56 x 56 x 64", CYAN, PALE_TE, ""),
                  ("stage 2", "first conv stride 2 (/2), 128 channels", "28 x 28 x 128", GREEN, PALE_GR, ""),
                  ("stage 3", "first conv stride 2 (/2), 256 channels", "14 x 14 x 256", ORANGE, PALE_OR, ""),
                  ("stage 4", "first conv stride 2 (/2), 512 channels", "7 x 7 x 512", PINK, PALE_RE, "")]
        y = 250
        for i, (a, b, c, col, pale, extra) in enumerate(stages):
            if i == 0:
                box(d, (100, y, 1820, y + 96), "stem: one first conv, 64 channels (the figure draws a 3x3 conv; the real network uses a 7x7 conv with stride 2 and a max pool)", fill=CARD, outline=GREY, size=28)
                y += 112
                continue
            box(d, (100, y, 330, y + 96), a, fill=pale, outline=col, size=34, color=col, bold=True)
            box(d, (345, y, 1250, y + 96), b, fill=CARD, outline=col, size=30)
            box(d, (1265, y, 1820, y + 96), c, fill=pale, outline=col, size=34, color=col, bold=True)
            y += 112
        if step >= 1:
            box(d, (100, 800, 1000, 990), "1 conv + 4 stages x 4 convs + 1 FC = 1 + 16 + 1 = 18 layers with weights (hence the name)", fill=PALE_OR, outline=ORANGE, size=32)
            box(d, (1040, 800, 1820, 990), "Skip arcs: one per block of 2 convs. Dashed (/2): the shape changes, so the shortcut uses stride 2 and a 1x1 conv.", fill=PALE_PU, outline=PURPLE, size=30)
    return p

def p_r8tab(step):
    def p(d, im):
        text_block(d, (100, 160), "Weights of one layer: 8 input channels, 8 output channels, 3 x 3 kernel (no biases). The slide shows these pictures, not the counts.", 32, INK, True, maxw=1700)
        heads = [("variant", 110), ("each filter sees", 480), ("weights", 960), ("count", 1560)]
        for h, x in heads:
            d.text((x, 270), h, font=font(34, True), fill=PURPLE)
        rows = [("Regular", "all 8 channels", "3 x 3 x 8 x 8 filters = 9 x 8 x 8", "576", ORANGE),
                ("Grouped, g = 2", "4 channels (its group)", "9 x 4 x 8", "288", PINK),
                ("Depthwise", "1 channel (its own)", "9 x 8: one 3x3 kernel per channel", "72", GREEN),
                ("Depthwise separable", "depthwise, then 1x1 over channels", "9 x 8  +  8 x 8 = 72 + 64", "136", CYAN)]
        for i, (a, b, c, e, col) in enumerate(rows):
            if i + 1 > step: break
            y = 330 + i * 120
            box(d, (100, y, W - 100, y + 100), "", fill=CARD, outline=col, width=3)
            d.text((120, y + 28), a, font=font(34, True), fill=col)
            d.text((480, y + 30), b, font=font(30), fill=INK)
            d.text((960, y + 30), c, font=font(30), fill=INK)
            d.text((1560, y + 22), e, font=font(48, True), fill=col)
        if step >= 5:
            caption_box2(d, "Bigger: 64 -> 128 channels, 3 x 3: regular 73,728; grouped (g = 4) 18,432; separable 576 + 8,192 = 8,768, about 8.4 times fewer.", 850, 990, 32)
    return p

# ---------------- Exam workshop ----------------
EXQB = "2026 Moed B, Q8 (10 pts)"

# ======================================================================
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      "Welcome back to Introduction to Machine Learning. This is lecture seven, video sixteen, part b. We start with extra convolution practice from Recitation 8, then see how far a neuron can see and why pooling helps, and solve the lecturer's Moed B question eight. Then come a full network called VGG, a cheaper kind of convolution, and how to reuse a trained network.",
      chapter="Welcome", pause=1.0),
    S(bullets("Recap of part a, and today's questions", [
        "Recap: ONE shared W on every window; a filter spans ALL input channels (K x K x C); output floor((n + 2P - K)/S) + 1; parameters M (K^2 C + 1).",
        "A neuron looks at a small patch. How can the network still use the whole picture?",
        "What does pooling do, and how far can one token see in a full network (VGG)?",
        "Can we use a large neighbourhood without a huge W? How do we reuse a trained network?  Exam link: 2026 Moed B Q8."]),
      "A quick reminder of part a. A convolution layer uses one shared matrix W on every window, so its parameters do not depend on the input size. A filter spans all the input channels, the output size is the floor of n plus two P minus K, over S, plus one, and the parameters are M times K squared C plus one. Today's questions. A neuron looks only at a small patch, so how can the network still use the whole picture? What does pooling do, and exactly how far can a token see in a full network? Can we look at a large neighbourhood without a huge matrix? And how do we reuse a trained network?"),
    S(bullets("From Recitation 8: why convolutions, once more", [
        "Fully connected on an image: a 224 x 224 x 3 image has 150,528 numbers, so ONE square FC layer has about 22.7 billion weights.",
        "A much smaller output loses information. Idea: every neuron sees only a PATCH of the input.",
        "Shift robustness: an FC neuron is tied to fixed pixel positions. Shift a '9' by a few pixels: different inputs fire, its detectors miss it.",
        "A conv slides the SAME kernel over the image, so it finds the feature anywhere (the output map shifts with the input)."]),
      "From Recitation 8: some motivation again, then extra examples. A fully connected layer on a two hundred twenty-four by two hundred twenty-four colour image has over one hundred fifty thousand inputs, so one square layer has about twenty-two point seven billion weights. That count is my own arithmetic; the slide only says the cost is huge. Making the output much smaller loses information, so let each neuron see only a patch. There is a second benefit, shift robustness. A fully connected neuron is tied to fixed pixel positions: shift a nine by a few pixels, and different inputs fire. A convolution slides the same kernel everywhere, so it finds the feature anywhere.",
      chapter="Recitation 8: convolutions"),
    S(custom("From Recitation 8: a 5 x 5 convolution", p_r8conv([])),
      "Recitation 8 has a bigger worked example. The five by five input is on the screen. The kernel is three by three, with rows zero, one, two; two, two, zero; and zero, one, two. No padding, stride one, so the output will be three by three."),
    S(custom("From Recitation 8: a 5 x 5 convolution", p_r8conv([(0, 0)], (0, 0))),
      "Window one is the top-left block, with rows three, three, two; zero, zero, one; three, one, two. Multiply entry by entry. Row one of the kernel gives zero times three, plus one times three, plus two times two: seven. Row two gives zero, row three gives zero plus one plus four: five. Seven plus zero plus five is twelve."),
    S(custom("From Recitation 8: a 5 x 5 convolution", p_r8conv([(0, 0), (0, 1), (0, 2)], (0, 2))),
      "Slide one step to the right: twelve again. Slide once more: seventeen, as written on the screen. The first row of the output is twelve, twelve, seventeen."),
    S(custom("From Recitation 8: a 5 x 5 convolution", p_r8conv([(r, c) for r in range(3) for c in range(3)], (2, 0))),
      "Continue row by row. The full output is twelve, twelve, seventeen; ten, seventeen, nineteen; nine, six, fourteen. Check the bottom-left window: rows three, one, two; two, zero, zero; two, zero, zero. Row one gives five, row two gives four, row three gives zero: nine. "
      "The five by five input shrank to three by three, five minus three plus one."),
    S(slide_image(R8, 18, "Recitation 8, slide 18: a kernel as a feature detector (picture from a video, pixel-art character).", "From Recitation 8: kernels as feature detectors"),
      "A kernel is a feature detector. On this slide, a small kernel slides over a pixel-art picture, and the picture on the right shows where it responds: strongly positive in some places, strongly negative in others, nothing on flat areas. This kernel reacts to edges of one orientation, like the sides of the legs. It is the same idea as the one, zero, minus one difference detector from the one-dimensional case. A network learns many such kernels, one per filter."),
    S(custom("From Recitation 8: padding", p_r8pad(1)),
      "Padding, again from Recitation 8. Count in how many three by three windows each pixel of a five by five input appears, with no padding. A corner pixel is in just one window, the centre pixel in nine; the slide says that. The other counts on the screen are my own calculation. The border hardly counts, and the output shrinks to three by three."),
    S(custom("From Recitation 8: padding", p_r8pad(2)),
      "Now pad with a ring of zeros. The output is five by five, the same size as the input. The corner pixel appears in four windows, an edge pixel in six, and every inner pixel in nine. The slide only says that edge pixels join more windows; these exact counts are my own. Padding lets the border pixels join in, and keeps the size."),
    S(custom("From Recitation 8: a filter is a collection of kernels", p_r8multi(0)),
      "Recitation 8 describes the multi-channel layer as a collection of kernels. A filter has one kernel for each input channel, and each kernel has its own, unique weights. Each channel is processed with its own kernel, and the three results are summed."),
    S(custom("From Recitation 8: a filter is a collection of kernels", p_r8multi(1)),
      "Then add the bias and apply the ReLU: the output is the maximum of zero and the sum over channels of kernel convolved with channel, plus b. This is exactly the seventy-five number dot product from before, written as three small kernels that are added. "
      "Each filter gives one output channel, and M filters give M channels."),
    S(custom("From Recitation 8: stride 2", p_r8stride(4)),
      "Striding, from Recitation 8, skips window positions. On the same five by five input with stride two, the kernel visits only positions one and three in each direction: four windows, and a two by two output, twelve, seventeen, nine, fourteen. Check with the formula: five minus three, over two, rounded down, plus one, is two. Stride shrinks the data without pooling, so it also makes the receptive field of later layers grow faster."),
    S(slide_image(L7, 55, "Slide 55: stack conv layers to enlarge the context, but the receptive field grows slowly.", "Lecture slide: limited context"),
      "Each neuron of a conv layer looks only at a small patch: nine pixels for a three by three kernel. Can the network still understand a whole picture? Stacking conv layers increases the context, but slowly. The receptive field is the part of the input that one neuron sees. On the slide, with three by three kernels, after L layers it is two L plus one wide. So the token on the left eye is unlikely to see the token on the mouth.",
      chapter="Receptive field and pooling"),
    S(custom("Receptive field in one dimension", p_rf1d(1)),
      "Let's see why, in one dimension first. A neuron in layer one sees three pixels: itself and one neighbour on each side."),
    S(custom("Receptive field in one dimension", p_rf1d(2)),
      "Add a second layer. A neuron there sees three neurons of layer one, and each of those saw three pixels. The groups overlap, so together it sees five pixels."),
    S(custom("Receptive field in one dimension", p_rf1d(3)),
      "A third layer: seven pixels. Each extra layer adds only two, one on each side. The growth is linear: one, three, five, seven."),
]

SCENES += derivation_steps("Receptive field of stacked conv layers", [
    (r"\mathrm{layer\ 1}:\ \ \mathrm{RF}_1=K", "a neuron looks at K pixels (K = kernel size, stride 1)",
     "Let's derive it. Stride is one in every layer. A neuron of layer one looks at K input pixels, where K is the kernel size. For K equal three, that is three."),
    (r"\mathrm{layer\ 2}:\ \ \mathrm{RF}_2=K+(K-1)", "it sees K neurons of layer 1; neighbouring ones are shifted by 1 pixel, so each adds only K - 1 new pixels",
     "A neuron of layer two looks at K neighbouring neurons of layer one. Neighbours are shifted by one pixel, so they overlap, and together they add only K minus one new pixels beyond the first one. So K plus K minus one. For K equal three: three plus two, five."),
    (r"\mathrm{each\ extra\ layer\ adds}\ K-1\ \Rightarrow\ \mathrm{RF}_L=1+L\,(K-1)", "the receptive field grows by K - 1 per layer, starting from 1",
     "The same argument repeats for every layer: each extra layer adds K minus one. Starting from one pixel, after L layers the receptive field is one plus L times K minus one."),
    (r"K=3:\ \ \mathrm{RF}_L=1+2L,\quad \mathrm{RF}_2=5,\ \mathrm{RF}_3=7", "for 3 x 3 kernels: 2L + 1, the lecture's formula",
     "For kernels of size three, one plus two L. That is the lecture's formula, two L plus one. Two layers: five. Three layers: seven. "
     "Important for the exam: The lecturer's Moed B question eight, part c, asks exactly this, two three by three layers, and the answer is five by five."),
], legend=[(r"K", "kernel size"), (r"L", "number of conv layers (stride 1)"), (r"\mathrm{RF}", "receptive field: input pixels one neuron sees")], size=58,
   exam="2026 Moed B Q8(c): receptive field of two 3x3 layers = 5")

SCENES += [
    S(custom("Receptive field in two dimensions", p_rf2d(0)),
      "The same in two dimensions. Start with a seven by seven input. A three by three conv gives five by five, and a second one gives three by three."),
    S(custom("Receptive field in two dimensions", p_rf2d(1)),
      "Take the centre neuron of layer two. It looks at a three by three block of layer one."),
    S(custom("Receptive field in two dimensions", p_rf2d(2)),
      "Each of those nine neurons looks at a three by three block of the input. The blocks overlap, and together they cover a five by five block of the input. That is the answer to the exam question: five pixels by five pixels. This is the picture from the recitation that the official answer refers to."),
    S(bullets("A slow growth is a problem", [
        "After L layers of 3 x 3 convs the receptive field is 2L + 1 wide.",
        "To see 101 pixels in one direction you would need 50 layers.",
        "A token on the left eye cannot see a token on the mouth: a face needs both.",
        "We need a way to grow the field of view faster, without adding many layers."]),
      "So the growth is slow: to see one hundred and one pixels in one direction, you would need fifty layers. A token on the left eye would never see the mouth, but recognising a face needs both. We need to grow the field of view faster, without so many layers. The tool is pooling."),
    S(slide_image(L7, 56, "Slide 56: feature pyramids. Pool the data after a conv stack: 4 times fewer tokens, field of view twice as wide.", "Lecture slide: feature pyramids"),
      "Pooling, or downscaling, the data after a stack of conv layers. For example, take the average of every two by two patch. This reduces the number of tokens by a factor of four, and increases the receptive field by a factor of two in each direction. On the right of the slide is a famous network called VGG, which we meet shortly: the red layers are pooling."),
    S(custom("Feature pyramid", p_pyramid(0)),
      "Here is the idea, with eight by eight tokens, one pixel each."),
    S(custom("Feature pyramid", p_pyramid(1)),
      "Pool by two by two. The result has four by four tokens. A token now stands for a two by two block, so the same three by three conv that follows sees a region twice as wide."),
    S(custom("Feature pyramid", p_pyramid(2)),
      "Pool again: two by two tokens. One token now covers a four by four block of the input. Each pooling makes four times fewer tokens, and doubles the field of view. Like zooming out on a map: the same window shows a bigger area."),
    S(slide_image(L7, 57, "Slide 57 (CS231n): max pooling, 2 x 2 filters with stride 2.", "Lecture slide: max pooling"),
      "Here is the lecture's slide on max pooling. A four by four slice. We use a two by two window with stride two, so the windows do not overlap, and keep the largest number in each. The output is two by two.",
      ),
    S(custom("Max pooling by hand", p_pool(0)),
      "Let's do it by hand, with the slide's numbers. This is one channel of a four by four image. We cut it into four patches of two by two."),
    S(custom("Max pooling by hand", p_pool(1)),
      "The top-left patch holds one, one, five, six. The maximum is six."),
    S(custom("Max pooling by hand", p_pool(2)),
      "Top right: two, four, seven, eight, maximum eight. Bottom left: three, two, one, two, maximum three. Bottom right: one, zero, three, four, maximum four. The output is six, eight, three, four. Height and width are halved."),
    S(custom("Max pooling by hand", p_pool(3)),
      "Average pooling would take the mean instead: one plus one plus five plus six over four is three point two five, and the others are five point two five, two and two. "
      "Max pooling and average pooling have no weights at all: nothing to learn. And each channel is pooled separately, so the number of channels does not change."),
]

SCENES += derivation_steps("Pooling: output size and parameters", [
    (r"\left\lfloor\frac{n-2}{2}\right\rfloor+1=\frac{n}{2}", "output-size formula with K = 2, S = 2, P = 0, n even",
     "What does pooling do to the size? Use the same output size formula, with kernel two, stride two and no padding. For an even size n, n minus two over two, plus one, is n over two. Heights and widths are halved. For a twenty-eight by twenty-eight map: fourteen by fourteen."),
    (r"28\times 28\times 6\ \longrightarrow\ 14\times 14\times 6", "the number of channels is unchanged: each channel is pooled separately",
     "With six channels, a twenty-eight by twenty-eight by six block becomes fourteen by fourteen by six. The depth is unchanged."),
    (r"\#\mathrm{parameters}=0", "pooling is a fixed operation: max or average, nothing to learn",
     "And the number of parameters is zero: pooling is a fixed operation. Important for the exam: The lecturer's official answer for Moed B question eight says explicitly that the max pooling layer has zero parameters."),
], legend=[(r"n", "height (or width) before pooling"), (r"2", "pooling window and stride")], size=60,
   exam="2026 Moed B Q8: pooling halves the size and has 0 parameters")

SCENES += [
    S(bullets("Why pool? Two reasons", [
        "1. Shrink the data gradually: 4 times fewer tokens each time (cheaper, fewer parameters later).",
        "2. Receptive field: a conv adds a little, pooling doubles the distance between tokens, so later convs see much more.",
        "Feature pyramid: conv stack, pool, conv stack, pool, ... the tokens get fewer and richer.",
        "Pooling has no parameters. Max pooling keeps the strongest response."]),
      "Why pool? Two reasons. First, to shrink the data gradually: four times fewer tokens each time, so later layers are cheaper. Second, for the receptive field: pooling doubles the distance between tokens, so later convs see much more. The pattern of convolutions and pooling, repeated, is called a feature pyramid."),
]

SCENES += pause_question(
    "A 28 x 28 x 6 block goes through max pooling 2 x 2, stride 2. What is the output size, and how many parameters does the layer have?",
    ["14 x 14 x 6, 0 parameters", "14 x 14 x 3, 0 parameters", "14 x 14 x 6, 6 parameters", "27 x 27 x 6, 0 parameters"], 0,
    "Height and width halve: 14 x 14. Channels stay 6. Pooling has no parameters.",
    "Pause and think. A twenty-eight by twenty-eight by six block goes through max pooling, two by two, stride two. What is the output size, and how many parameters does the layer have?",
    "The answer is A. Height and width are halved to fourteen. The six channels are each pooled separately, so they stay six. And pooling is a fixed operation, with zero parameters. Answer D would be a window sliding with stride one.")

SCENES += [
    S(slide_image(EXB, 10, "2026 Moed B, Question 8 (10 points): output shapes, parameters, receptive field.", "Exam workshop: Moed B, Question 8", crop=(0.1, 0.40, 0.9, 0.72), zoom_box=(120, 200, W - 120, 1010)),
      "Time for the exam workshop: The lecturer's twenty twenty-six Moed B, question eight, ten points. Important for the exam: this is exactly what we learned. "
      "The input is an RGB image of thirty-two by thirty-two by three. A two-dimensional CNN with two operations. One: a convolution layer with M equal sixteen filters, spatial kernel size K equal three, padding one, stride one, and each filter has a single bias. "
      "Two: max pooling with a two by two window and stride two.",
      chapter="Exam workshop: Moed B Q8", exam=EXQB),
    S(slide_image(EXB, 10, "Parts: (a) 4 pts shapes, (b) 3 pts parameters per layer, (c) 3 pts receptive field.", "Exam workshop: the three questions", crop=(0.1, 0.40, 0.9, 0.72), zoom_box=(120, 200, W - 120, 1010)),
      "Part a, four points: what is the dimension of the output tensor after the convolution layer, and after the max pooling layer? Part b, three points: how many learned parameters, weights plus biases, in total? Detail the calculation for each layer. Part c, three points: ignoring the pooling, take two consecutive conv layers, both with K equal three and stride one. What is the receptive field of one neuron at the output of the second layer, in pixels of the original image?"),
    S(bullets("Exam workshop: plan before you write", [
        "Letters here: M = 16 FILTERS, K = 3 KERNEL size (the opposite of the 1D lecture slides).",
        "(a) Use floor((n + 2P - K)/S) + 1 for the conv, then again for the pool. Channels after conv = number of filters. Give BOTH shapes (4 points).",
        "(b) Per layer: conv M (K x K x C + 1); pool 0. Show the sum.",
        "(c) Stacked 3 x 3 stride-1 convs: 1 + L (K - 1) = 5."]),
      "First, the plan. Watch the letters: here M is sixteen, the number of filters, and K is three, the kernel size, the opposite of the one-dimensional slides. For part a, use the output size formula for the conv, and again for the pool; the channels after the conv equal the number of filters. Give both shapes, since the four points need both. For part b, go layer by layer, and write that pooling has zero parameters. For part c, use one plus L times K minus one."),
    S(custom("Exam B-Q8(a): the input", p_q8(0)),
      "Part a. We draw the input: thirty-two high, thirty-two wide, three channels."),
    S(custom("Exam B-Q8(a): after the conv layer", p_q8(1)),
      "After the convolution. Height: thirty-two plus two times one, minus three, over one, plus one. Thirty-four minus three is thirty-one, plus one, thirty-two. The padded input is thirty-four by thirty-four, and the three by three window has thirty-two positions. Same for the width. "
      "The number of channels is the number of filters, sixteen. So thirty-two by thirty-two by sixteen."),
    S(custom("Exam B-Q8(a): after the max pool", p_q8(2)),
      "After the pooling, with a two by two window and stride two: thirty-two minus two, over two, plus one, is sixteen. Height and width are halved, and the channels are unchanged. The answer is sixteen by sixteen by sixteen. "
      "Both shapes: thirty-two, thirty-two, sixteen; and sixteen, sixteen, sixteen."),
]

SCENES += derivation_steps("Exam B-Q8(b): count the parameters", [
    (r"\mathrm{conv\ weights\ per\ filter}=K\times K\times C=3\times3\times3=27", "each filter spans ALL 3 input channels",
     "Part b. Layer one, the convolution. Each filter spans all the input channels, so the weights per filter are three times three times three, twenty-seven. This is the twenty-seven we saw earlier."),
    (r"\mathrm{plus\ one\ bias}:\ 27+1=28", "the exam says each filter has a single bias",
     "Add the single bias of the filter: twenty-eight per filter."),
    (r"16\times 28=448", "multiply by the 16 filters; check: 16 x 27 = 432 weights + 16 biases = 448",
     "Multiply by the sixteen filters: four hundred and forty-eight. Check: sixteen times twenty-seven is four hundred and thirty-two weights, plus sixteen biases, is four hundred and forty-eight."),
    (r"\mathrm{max\ pool}:\ 0\ \mathrm{parameters}\ \Rightarrow\ \mathrm{total}=448", "pooling is a fixed operation; say it explicitly: the official answer insists on it",
     "Layer two, the max pooling: zero parameters, a fixed operation. Say it explicitly, because the official answer does. The total is four hundred and forty-eight."),
], legend=[(r"K", "kernel size (exam: 3)"), (r"C", "input channels (RGB: 3)"), (r"M", "number of filters (exam: 16)")], size=56,
   exam="2026 Moed B Q8(b): 448 parameters, pooling 0")

SCENES += [
    S(slide_image(EXBA, 6, "Official answer, part c: two stacked 3 x 3 layers see a 5 x 5 input block.", "Exam B-Q8(c): the official picture", crop=(0.28, 0.23, 0.85, 0.42), zoom_box=(120, 200, W - 120, 1010)),
      "Part c, the receptive field. The official answer draws our picture: in the first layer, each neuron sees a three by three region of the input. In the second layer, each neuron sees a three by three region of the first layer's output. "
      "The overlapping windows together cover a five by five region of the original image. Check with the formula: one plus two times two, which is five. The answer: five by five pixels."),
    S(bullets("Variations to try alone", [
        "Same network, but padding 0: conv output 30 x 30 x 16, after the pool 15 x 15 x 16, parameters still 448.",
        "Change K to 5 with padding 2: parameters 16 x (5 x 5 x 3 + 1) = 1216, shape still 32 x 32 x 16.",
        "Three stacked 3 x 3 convs: receptive field 7 x 7."]),
      "A professor may change the numbers, so try variations. Same network with padding zero: the conv output is thirty by thirty by sixteen, the pool gives fifteen by fifteen by sixteen, and the parameters are still four hundred and forty-eight, because padding does not change the weights. "
      "With kernel five and padding two: parameters sixteen times seventy-six, which is twelve hundred and sixteen, and the shape stays thirty-two by thirty-two by sixteen. And three stacked three by three convolutions: receptive field seven by seven."),
    S(slide_image(L7, 58, "Slide 58: a typical ConvNet: [conv layers + pooling] x 5, then a classifier (VGG, 2014).", "Lecture slide: a full conv network, VGG '14"),
      "Here is a real network, called VGG, from twenty fourteen. A typical architecture is a stack of convolution layers, which are linear models for small three by three patches, then a pooling layer, repeated five times, and then a classifier. "
      "On the picture, blue layers are convolution plus ReLU, red layers are max pooling, and green layers are fully connected plus ReLU.",
      chapter="A full network: VGG"),
    S(custom("VGG, block by block", p_vgg(0)),
      "Let's read it block by block. The input image is two hundred twenty-four by two hundred twenty-four. The first block has two three by three conv layers with sixty-four filters, and ends with a max pool. The second block has two conv layers with a hundred twenty-eight filters, at a hundred twelve by a hundred twelve."),
    S(custom("VGG, block by block", p_vgg(1)),
      "Blocks three, four and five have three conv layers each. Each pooling halves the height and width: two twenty-four, one twelve, fifty-six, twenty-eight, fourteen, seven. While the number of channels grows: sixty-four, a hundred twenty-eight, two fifty-six, five twelve, five twelve. "
      "In total, thirteen conv layers and five pools. Notice how the picture shrinks in space while it grows in depth: fewer tokens, richer tokens."),
    S(custom("VGG, block by block", p_vgg(2)),
      "The last block gives seven by seven by five hundred twelve, which is twenty-five thousand and eighty-eight numbers. They are flattened, and followed by three fully connected layers: fc six and fc seven with four thousand ninety-six numbers each, and fc eight with one thousand, the scores of one thousand classes."),
    S(bullets("Extra: where are VGG's parameters? (my own check)", [
        "First conv: 3 x 3 x 3 x 64 weights + 64 biases = 1,792 parameters.",
        "fc6: 25,088 x 4096 weights + 4096 biases = 102,764,544 parameters.",
        "So the conv part is cheap thanks to weight sharing, and the fully connected part is huge: the same lesson as in part a."]),
      "A small check, not from the slides, to apply our counting rules. The first conv layer has three times three times three, twenty-seven weights per filter, times sixty-four filters, plus sixty-four biases: one thousand seven hundred ninety-two parameters. "
      "The layer fc six multiplies twenty-five thousand eighty-eight inputs by four thousand ninety-six outputs: about a hundred and three million parameters. Weight sharing makes the convolutional part cheap, and the fully connected part is huge. That is the lesson of part a, again."),
    S(bullets("Worked example: how far can a token see?", [
        "One row of pixels, 3-wide convs. step = pixels between two neighbouring tokens (starts at 1).",
        "A conv adds 2 x step to the receptive field.",
        "A pool (2) adds 1 x step, and THEN the step doubles.",
        "Why: a token after pooling stands for 2 pixels, so its neighbours are twice as far."]),
      "Now let's count how far a token can see. We follow one row of pixels, with three-wide convs. The step is the number of pixels between two neighbouring tokens: at the start, one. A conv adds two times the step to the receptive field, one step on each side. A pool of size two adds one times the step, and then the step doubles: each token now stands for two of the previous ones, so neighbours are twice as far apart.",
      chapter="How far can a token see?", exam="Receptive field: Moed B Q8(c) and Moed A Q6(c)"),
    S(slide_image(L7, 59, "Slide 59: step, adds, sees. VGG16 on 224 pixels: a token sees 212. The same 13 convs without pooling: 27.", "Lecture slide: how far can a token see?"),
      "Here is the lecture's table. The punchline on the left of the slide: in VGG sixteen, on a two hundred twenty-four wide image, a token sees two hundred and twelve pixels. The same thirteen convs without any pooling would see only twenty-seven. Let's rebuild the table."),
    S(custom("Receptive field step by step", p_rftable(1)),
      "Start with receptive field one, step one. First conv three: adds two times one, so the token sees three pixels."),
    S(custom("Receptive field step by step", p_rftable(2)),
      "Second conv three: step still one, adds two, five pixels."),
    S(custom("Receptive field step by step", p_rftable(3)),
      "Now a pool two: it adds one times the step, one, so six pixels. And the step doubles to two."),
    S(custom("Receptive field step by step", p_rftable(6, "First six rows = the lecture's table: 3, 5, 6, 10, 14, 16.")),
      "Now the step is two, so a conv adds two times two, four: ten pixels, then fourteen. The next pool adds one times two, two, giving sixteen, and the step doubles to four. These six rows, three, five, six, ten, fourteen, sixteen, are the lecture's table."),
    S(custom("Receptive field step by step", p_rftable(10)),
      "We continue with the same rule. In block three the step is four, so each of the three convs adds eight: twenty-four, thirty-two, forty. The pool adds four: forty-four, and the step becomes eight."),
    S(custom("Receptive field step by step", p_rftable(14)),
      "Block four has step eight, so each conv adds sixteen: sixty, seventy-six, ninety-two. The pool adds eight: one hundred."),
    S(custom("Receptive field step by step", p_rftable(18, "Final: 212 pixels with pooling. Without pooling: 1 + 2 x 13 = 27.")),
      "Block five has step sixteen, so each conv adds thirty-two: a hundred thirty-two, a hundred sixty-four, a hundred ninety-six. The last pool adds sixteen: two hundred and twelve. "
      "Without any pooling, the thirteen convs would add two each, one plus two times thirteen, which is twenty-seven. Pooling is what gives a large context cheaply: and the token in the last layer sees almost the whole picture."),
    S(slide_image(L7, 60, "Slide 60: depthwise convolutions: a learned weighted average per channel, scalable to large neighbourhoods.", "Lecture slide: token averaging instead of concatenation"),
      "Now a different question: the size of the neighbourhood. Traditionally, a conv layer concatenates the features of all the neighbours, which is expensive for a large neighbourhood, so people use three by three. "
      "Recent methods compute a learned weighted average of the neighbours instead, with a different weighting for every channel. These are called depthwise convolutions, and they scale to large neighbourhoods.",
      chapter="Averaging instead of concatenation"),
]

SCENES += derivation_steps("The three weightings", [
    (r"\bar{\mathbf{x}}_i[f]=\sum_{j=-g}^{g}e_j[f]\ \mathbf{x}_{i+j}[f]", "new token = weighted sum over the 2g + 1 window; channel f uses weights e_j[f]",
     "Here is the formula behind all the variants. To build the new token x bar i, take each channel f separately: sum over j from minus g to g of a weight e j for channel f, times the value of channel f in token i plus j. The variants differ in how the weights e are chosen."),
    (r"\mathrm{Average}:\ e_j[f]=\frac{1}{3}\ \Rightarrow\ \bar{\mathbf{x}}_i=(5,\,3)", "(2+4+9)/3 = 5 and (6+3+0)/3 = 3; nothing is learned: 0 weights",
     "Variant one, the plain average. Every weight is one third, fixed. Our example tokens: x i minus one is two, six; x i is four, three; x i plus one is nine, zero. Channel one: two plus four plus nine, over three, is five. Channel two: six plus three plus zero, over three, is three. Zero weights to learn."),
    (r"\mathrm{Learned}:\ e=(-1,0,1)\ \Rightarrow\ \bar{\mathbf{x}}_i=(7,\,-6)", "one weight per position, shared by all channels: M = 3 weights",
     "Variant two: learn the weights, one per position in the window, the same for all channels. With weights minus one, zero, one: channel one is minus two, plus zero, plus nine, which is seven. Channel two is minus six, plus zero, plus zero, which is minus six. Three weights, M."),
    (r"\mathrm{Depthwise}:\ e[1]=(-1,0,1),\ e[2]=(1,2,1)\ \Rightarrow\ (7,\,12)", "own weights for every channel: M C = 6 weights; each channel only mixes across tokens",
     "Variant three, depthwise: every channel has its own weights. Channel one uses minus one, zero, one: seven. Channel two uses one, two, one: one times six, plus two times three, plus one times zero, is twelve. Six weights, M times C. Each channel only mixes information across tokens, never across channels."),
    (r"\mathrm{Full\ conv}:\ \text{a }2\times2\text{ matrix per position}\ \Rightarrow\ (10,\,16),\ \ M\,C\,C=12", "mixes tokens AND channels: this is the regular conv we studied above",
     "Variant four, our regular full convolution, which mixes both the tokens and the channels. For each position in the window there is a two by two matrix. The results are ten and sixteen, and the number of weights is M times C times C: twelve. A full conv is the most expressive, and the most expensive."),
], legend=[(r"g", "tokens on each side (window M = 2g + 1)"), (r"C", "channels (here 2)"), (r"e_j[f]", "weight of position j for channel f")], size=50)

SCENES += [
    S(custom("Three weightings: the lecture's example", p_threew(5)),
      "Here is the whole example in one table: average with no weights, learned with three, depthwise with six, and the full conv with twelve. Now the punchline, for a big window: seven by seven pixels with two hundred fifty-six channels. Depthwise: forty-nine times two hundred fifty-six, twelve thousand five hundred forty-four weights. A full conv: forty-nine times two hundred fifty-six squared, over three million, three million two hundred eleven thousand two hundred sixty-four. That is why depthwise convolutions allow large neighbourhoods."),
]

SCENES += pause_question(
    "A conv with a 5 x 5 window and C = 64 channels. Weights: depthwise vs full (ignore biases)?",
    ["Depthwise 1,600; full 102,400", "Depthwise 25; full 1,600", "Depthwise 102,400; full 1,600", "Both 1,600"], 0,
    "Depthwise: M x C = 25 x 64 = 1,600. Full: M x C x C = 25 x 64 x 64 = 102,400.",
    "Pause and think. A conv layer has a five by five window and C equals sixty-four channels. How many weights does a depthwise conv have, and how many a full conv, ignoring biases?",
    "The answer is A. Depthwise: the window has twenty-five positions, times sixty-four channels, is sixteen hundred. Full: twenty-five times sixty-four times sixty-four, a hundred and two thousand four hundred. The full conv has C times more weights.")

SCENES += [
    S(slide_image(R8, 28, "Recitation 8, slide 28: ResNet-18. Curved arrows are skip connections; dashed ones change the shape.", "From Recitation 8: ResNet-18"),
      "From Recitation 8: ResNet-18, a full network that uses the residual idea of video fifteen. The input goes through three by three convolutions, then average pooling, a fully connected layer and a softmax. The curved arrows are the skip connections, one per block of two convolutions. The dashed arrows, labelled slash two, are shortcuts that change the shape. In the standard ResNet, which the slide does not spell out, they use stride two and a one by one convolution to match the channels. The addition needs equal sizes, or a projection.",
      chapter="Recitation 8: ResNet, 1x1, groups"),
    S(custom("From Recitation 8: ResNet-18", p_resnet(0)),
      "Read the picture as four stages, with sixty-four, one hundred twenty-eight, two hundred fifty-six and five hundred twelve channels. At every new stage the first convolution has stride two, so height and width halve while the channels double. "
      "For a two hundred twenty-four input, the sizes are fifty-six, twenty-eight, fourteen and seven. These sizes are not on the slide: I used the standard network."),
    S(custom("From Recitation 8: ResNet-18", p_resnet(1)),
      "Count the layers: one convolution at the start, four stages with four convolutions each, which is sixteen, and one fully connected layer. One plus sixteen plus one is eighteen layers with weights, hence the name. "
      "A caveat: the real ResNet-18 starts with a seven by seven convolution with stride two and a max pool, while the slide's figure draws a three by three convolution."),
    S(slide_image(R8, 29, "Recitation 8, slide 29: a 1 x 1 convolution on a 64 x 64 x 192 input gives a 64 x 64 map.", "From Recitation 8: 1 x 1 convolution"),
      "Now the one by one convolution. The input is sixty-four by sixty-four with one hundred ninety-two channels, and the kernel is one by one by one hundred ninety-two. At each pixel it takes a dot product over all the channels, and gives one number. "
      "It looks at a single position, so it has no spatial context: it only mixes channels, like a fully connected layer applied at every pixel."),
]

SCENES += derivation_steps("From Recitation 8: counting a 1 x 1 convolution", [
    (r"1\times1\times C_{in}\ \Rightarrow\ C_{in}\ \mathrm{weights\ per\ filter}", "one position, all input channels: 192 weights (+ 1 bias) per filter in the slide",
     "A one by one filter has one by one by C in weights, which is one hundred ninety-two in the slide, plus a bias. With N filters we get N output channels, and the height and width are unchanged."),
    (r"64\times64\times192\ \longrightarrow\ 64\times64\times32", "32 filters of 1x1: change the number of channels without touching the size",
     "So a one by one convolution is a cheap way to change the number of channels. For example, thirty-two filters turn sixty-four by sixty-four by one hundred ninety-two into sixty-four by sixty-four by thirty-two."),
    (r"192\cdot32=6144\qquad\mathrm{versus}\qquad 3\cdot3\cdot192\cdot32=55296", "the 1x1 layer has 9 times fewer weights than a 3x3 layer with the same channels",
     "It costs one hundred ninety-two times thirty-two, six thousand one hundred forty-four weights, against fifty-five thousand two hundred ninety-six for a three by three layer. "
     "Beyond the slide: this is why deeper ResNets use one by one convolutions to shrink the channels before a three by three convolution, and to grow them back after."),
], legend=[(r"C_{in}", "input channels"), (r"1\times1", "kernel: one pixel, no neighbours"), (r"N", "number of filters = output channels")], size=54)

SCENES += [
    S(bullets("From Recitation 8: four kinds of convolution", [
        "Regular: every filter spans ALL input channels: K x K x C_in weights per filter.",
        "Grouped (cardinality g): split channels and filters into g groups; a filter sees only C_in / g channels.",
        "Depthwise: grouped with g = number of channels: one K x K kernel per channel, no mixing between channels.",
        "Depthwise separable: depthwise (mixes space) followed by a 1 x 1 convolution (mixes channels)."]),
      "Recitation 8 ends with a family of convolutions, drawn with animations. Regular: every filter spans all the input channels. Grouped, with cardinality g: split channels and filters into g groups, and a filter sees only its group. "
      "Depthwise: grouped with as many groups as channels, so one kernel per channel and no mixing between channels. Depthwise separable: a depthwise convolution to mix space, followed by a one by one convolution to mix channels."),
    S(slide_image(R8, 31, "Recitation 8, slide 31: grouped convolution, filters split into 2 groups (cardinality = 2).", "From Recitation 8: grouped convolution"),
      "Here is grouped convolution with two groups. The filters are split into two sets, and each set sees only half of the input channels. So each filter is half as deep, and the layer has half as many weights. "
      "The slides give no counts, so the next scenes derive them."),
]

SCENES += derivation_steps("Counting weights of the four kinds (no biases)", [
    (r"\mathrm{regular}:\ \ K^2\,C_{in}\,C_{out}", "each of the C_out filters spans K x K pixels and ALL C_in channels",
     "Regular convolution: each of the C out filters covers K by K pixels and all C in channels. So K squared, times C in, times C out weights. This is the count we used all video."),
    (r"\mathrm{grouped}\ (g\ \mathrm{groups}):\ \ K^2\,\frac{C_{in}}{g}\,C_{out}", "a filter sees only C_in / g channels: g times fewer weights",
     "Grouped convolution with g groups: each filter sees only C in over g channels, so the count is g times smaller."),
    (r"\mathrm{depthwise}\ (g=C):\ \ K^2\,C", "one K x K kernel per channel: the output has the same C channels",
     "Depthwise convolution is the extreme case, g equal to the number of channels: one K by K kernel for each channel, so K squared times C weights. In the one-dimensional version, this was M times C."),
    (r"\mathrm{separable}:\ \ K^2\,C_{in}+C_{in}\,C_{out}", "depthwise (spatial) + a 1x1 pointwise convolution (channel mixing)",
     "Depthwise separable convolution does a depthwise convolution, then a one by one convolution that mixes the channels: K squared C in, plus C in times C out."),
    (r"\frac{K^2C_{in}+C_{in}C_{out}}{K^2C_{in}C_{out}}=\frac{1}{C_{out}}+\frac{1}{K^2}", "the saving versus a regular conv: about 1/9 for K = 3 and many output channels",
     "Compared with the regular convolution, the ratio is one over C out, plus one over K squared. For three by three kernels and many output channels, that is about one ninth. That is why light, fast networks are often built from separable convolutions."),
], legend=[(r"K", "kernel size (K x K)"), (r"C_{in},\ C_{out}", "input and output channels"), (r"g", "number of groups (cardinality)")], size=52)

SCENES += [
    S(custom("Four kinds of convolution: counts", p_r8tab(1)),
      "Let's try numbers: eight input channels, eight output channels, three by three kernels, no biases. These counts are mine; the slide only shows animations. Regular: nine times eight times eight, five hundred seventy-six weights.",),
    S(custom("Four kinds of convolution: counts", p_r8tab(2)),
      "Grouped with two groups: each filter sees four channels, so nine times four times eight: two hundred eighty-eight. Half as many."),
    S(custom("Four kinds of convolution: counts", p_r8tab(3)),
      "Depthwise: one three by three kernel for each of the eight channels: nine times eight, seventy-two."),
    S(custom("Four kinds of convolution: counts", p_r8tab(4)),
      "Depthwise separable: seventy-two for the depthwise part, plus eight times eight, sixty-four, for the one by one part: one hundred thirty-six, about four times fewer than regular."),
    S(custom("Four kinds of convolution: counts", p_r8tab(5)),
      "With more channels the saving grows: from sixty-four to one hundred twenty-eight channels with three by three kernels, regular is seventy-three thousand seven hundred twenty-eight weights, and separable is only eight thousand seven hundred sixty-eight: about eight point four times fewer."),
    S(slide_image(R8, 33, "Recitation 8, slide 33: depthwise separable convolution (the slide says filters split into 8 groups).", "From Recitation 8: depthwise separable"),
      "And the slide for depthwise separable convolution: the input goes through a depthwise step to an intermediate block, then through one by one filters to the output. "
      "A wording note: the slide's phrase filters split into eight groups describes the depthwise step, one group per channel. The second step is an ordinary, ungrouped one by one convolution."),
]

SCENES += pause_question(
    "A conv layer maps 64 channels to 128 channels with a 3 x 3 kernel (no biases). How many weights if it is a regular convolution, and if it is depthwise separable?",
    ["73,728 and 8,768", "73,728 and 576", "8,192 and 8,768", "73,728 and 73,728"], 0,
    "Regular: 9 x 64 x 128 = 73,728. Separable: depthwise 9 x 64 = 576 plus pointwise 64 x 128 = 8,192, total 8,768.",
    "Pause and think. A conv layer maps sixty-four channels to one hundred twenty-eight channels with a three by three kernel, no biases. How many weights does it have as a regular convolution, and as a depthwise separable convolution?",
    "The answer is A. Regular: nine times sixty-four times one hundred twenty-eight, seventy-three thousand seven hundred twenty-eight. Separable: nine times sixty-four, five hundred seventy-six, plus sixty-four times one hundred twenty-eight, eight thousand one hundred ninety-two, together eight thousand seven hundred sixty-eight. "
    "Answer B forgot the one by one part, which is what changes the channels from sixty-four to one hundred twenty-eight.")

SCENES += [
    S(slide_image(L7, 62, "Slide 62: intermediate activations are representations, like F(x) in kNN but learned.", "Lecture slide: networks as representation learners"),
      "The last part of the lecture is about using what a trained network has learned. The activations of the intermediate layers are representations of the image. Remember F of x in the k nearest neighbours lecture, in week two? There, we chose the features by hand, so that distances were meaningful. Now the network takes raw pixels and learns useful representations itself, and deeper layers are more semantic: closer to what separates a cat from a dog than to raw colours.",
      chapter="Trained networks as features"),
    S(custom("Using a trained network", p_probe(0)),
      "Here is the recipe. Take a network trained for classification, like VGG. Feed an image, and look at the vector of the layer before the last one, fc seven: four thousand ninety-six numbers. That vector is the representation of the image. We can now use it in three ways."),
    S(custom("Using a trained network", p_probe(1)),
      "Way one: linear probing. We keep the network frozen, and train a linear classifier on the four thousand ninety-six numbers of every image. Only the linear classifier learns. This is cheap, and it can work very well."),
    S(custom("Using a trained network", p_probe(2)),
      "Way two: nearest neighbours. We compute the k nearest neighbours with the L2 distance on the same four thousand ninety-six numbers. Nothing is trained at all."),
    S(slide_image(L7, 64, "Slide 64: a query image (left, in the purple box) and its 10 nearest neighbours by VGG features.", "Lecture slide: nearest neighbours on features"),
      "On the slide, the queries are a golden retriever and a dessert. Their nearest neighbours in the dataset are visually and semantically the same category: other dogs, other desserts. In pixel space, the same dog under different lighting would look totally different, but in deep features it is close. "
      "This is useful for retrieval, when we have no labels. Wherever we picked a hand-made representation, we can replace it with a learned one."),
    S(custom("Using a trained network", p_probe(3)),
      "Way three: finetuning. Train a model on one dataset, then use its weights to initialise some layers of another model, and continue training on the new dataset. Unlike linear probing, the pretrained weights keep training too. "
      "Advantages: lower test risk, and faster optimization. It helps most when you have little data for your task, but a lot for a related task: early layers learn general image features, deeper ones are more specific."),
    S(custom("Using a trained network", p_probe(4)),
      "This leads to the current paradigm: foundation models. Train a massive model on a huge general dataset once, for example all the images or all the text on the internet, and then finetune it on the task you want, with few examples. The lecture says: you will do that yourself in exercise four."),
]

SCENES += pause_question(
    "You have a pretrained VGG and a small new dataset. You keep VGG frozen, take the 4096-dim fc7 vector of each image and train a logistic-regression classifier on it. What is this called?",
    ["Finetuning", "Linear probing", "Nearest neighbours", "Training from scratch"], 1,
    "A frozen network plus a trained linear classifier on its representation = linear probing. Finetuning would also update the network's weights.",
    "Pause and think. You have a pretrained VGG and a small new dataset. You keep VGG frozen, take the four thousand ninety-six dimensional fc seven vector of each image, and train a logistic regression classifier on it. What is this called?",
    "The answer is B, linear probing. The network is frozen and only a linear classifier learns. Finetuning would continue training the network's own weights too, and nearest neighbours would train nothing.")

SCENES += [
    S(bullets("Common mix-ups", [
        "Receptive field is NOT multiplied: stacked 3 x 3 convs give 2L + 1 (5 for two layers). A pool adds the step, then doubles it.",
        "Pooling: 0 parameters, channels unchanged, height and width halved.",
        "Depthwise mixes only across tokens (M C weights); a full conv mixes tokens AND channels (M C C weights).",
        "Linear probing: network FROZEN, only a linear classifier trains. Finetuning keeps training the pretrained weights. kNN on features trains nothing.",
        "The representation is the layer before the classifier (4096 numbers), not the 1000 class scores. Exam letters: K = kernel size, M = filters."]),
      "Common mix-ups. One: the receptive field is not multiplied: stacked three by three convs give two L plus one, five for two layers, and a pool adds the step and then doubles it. Two: pooling has no parameters, keeps the channels, and halves height and width. Three: depthwise mixes only across tokens, M times C weights; a full conv mixes tokens and channels, M times C times C. Four: linear probing freezes the network and trains only a linear classifier; finetuning keeps training the pretrained weights; nearest neighbours on features trains nothing. Five: the representation is the layer before the classifier, not the class scores.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Receptive field of L stacked K-wide stride-1 convs: 1 + L (K - 1) = 2L + 1 for 3 x 3. Pooling 2 x 2: halves the size, 0 parameters, doubles the field of view.",
        "Moed B Q8: 32 x 32 x 16, 16 x 16 x 16, 448 parameters, receptive field 5 x 5.",
        "VGG: 5 x [3 x 3 convs + pool], then FC. Space 224 to 7, channels 64 to 512. A token sees 212 pixels (27 without pooling).",
        "Combining neighbours: average (0 weights), learned (M), depthwise (M C), full conv (M C C).",
        "Trained networks: linear probing, nearest neighbours on features, finetuning, foundation models."]),
      "Let's summarize. The receptive field of L stacked convolutions with kernel K is one plus L times K minus one. Pooling halves the size, has no parameters, and doubles the field of view. The lecturer's Moed B question eight: thirty-two by thirty-two by sixteen, sixteen by sixteen by sixteen, four hundred forty-eight parameters, receptive field five by five. In VGG, a token sees two hundred twelve pixels, against twenty-seven without pooling. To combine neighbours: zero, M, M C and M C C weights. And trained networks give features for linear probing, nearest neighbours or finetuning, which leads to foundation models."),
    S(slide_image(L7, 67, "Slide 67: what you should be able to do. Check each item against this video.", "Lecture slide: what you should be able to do"),
      "Finally, the lecture's own checklist for week seven. You should be able to say why a very deep net can stop learning, compute the factor of a deep chain, and explain how clipping and skip connections help: that was video fifteen. "
      "Count weights for a fully connected layer, a per-token layer, a convolution and a depthwise convolution. Compute the output length of a convolution from window, stride and padding. Compute the receptive field: convs add, pools double the step. And use a trained network with k nearest neighbours, a linear probe, or finetuning."),
    S(bullets("Answer from memory before video 17", [
        "1. Rebuild the receptive-field table for the first six layers of VGG, and state the rule.",
        "2. A 64 x 64 x 3 image: conv (8 filters, 3 x 3, padding 1, stride 1, biases) then 2 x 2 max pool, stride 2: shapes and parameters?",
        "3. Compare average, learned weights, depthwise and full conv; explain linear probing, nearest neighbours on features and finetuning in one sentence each.",
        "Then the questions under this video, and redo 2026 Moed B Q8 alone."]),
      "Before video seventeen, answer these from memory. One: rebuild the receptive field table for the first six layers of VGG, and state the rule. The answer is three, five, six, ten, fourteen, sixteen. Two: a sixty-four by sixty-four by three image goes through a conv with eight filters, three by three, padding one, stride one, with biases, then a two by two max pool, stride two. Sixty-four, sixty-four, eight; then thirty-two, thirty-two, eight; two hundred and twenty-four parameters. Three: compare average, learned, depthwise and full convolution, and explain linear probing, nearest neighbours on features, and finetuning in one sentence each. In the next video, we use everything from weeks one to seven on full exam questions."),
]

# ======================================================================
QUESTIONS = [{'q': 'Two consecutive 3 x 3 conv layers with stride 1. What is the receptive field of one neuron of the second layer, in input pixels?',
  'options': ['3 x 3', '5 x 5', '6 x 6', '9 x 9'],
  'answer': 1,
  'explain': 'Each layer adds K - 1 = 2: 1 + 2 x 2 = 5. (Like 2026 Moed B, Q8(c).)',
  'exam': True},
 {'q': 'Max pooling 2 x 2 with stride 2 is applied to a 28 x 28 x 6 block. What is the output and how many parameters does the pooling layer have?',
  'options': ['14 x 14 x 6 and 0 parameters', '14 x 14 x 6 and 6 parameters', '14 x 14 x 3 and 0 parameters', '28 x 28 x 6 and 0 parameters'],
  'answer': 0,
  'explain': 'Height and width are halved, channels unchanged, and pooling is a fixed operation with no parameters. (Like 2026 Moed B, '
             'Q8(a),(b).)',
  'exam': True},
 {'q': 'Max pooling 2 x 2, stride 2 on the slice [[1,1,2,4],[5,6,7,8],[3,2,1,0],[1,2,3,4]]. What is the output?',
  'options': ['[[6, 8], [3, 4]]', '[[3.25, 5.25], [2, 2]]', '[[1, 2], [1, 0]]', '[[5, 8], [3, 4]]'],
  'answer': 0,
  'explain': 'Patches: (1,1,5,6) -> 6; (2,4,7,8) -> 8; (3,2,1,2) -> 3; (1,0,3,4) -> 4. Answer B is average pooling.'},
 {'q': 'Recitation 8: a 5 x 5 input, a 3 x 3 kernel, no padding. In how many windows does the corner pixel appear, and the centre pixel? And what '
       'changes with padding 1?',
  'options': ['1 and 9; with padding 1 the corner appears in 4 windows and the output is 5 x 5',
              '1 and 9; with padding 1 nothing changes',
              '9 and 9; the output is 3 x 3',
              '3 and 9; the output is 7 x 7'],
  'answer': 0,
  'explain': 'No padding: the corner pixel is covered by only the top-left window (1), the centre by all 9 windows that contain it. Padding 1 adds a '
             'ring of zeros: the corner joins 4 windows (an edge pixel 6, an inner pixel 9), and the output is (5 + 2 - 3)/1 + 1 = 5, the same size '
             'as the input.'},
 {'q': 'Receptive-field rule (one row of pixels, 3-wide convs): what does a 2-pool add, and what happens to the step?',
  'options': ['Adds 2 x step; the step stays',
              'Adds 1 x step; the step doubles',
              'Adds 2 x step; the step doubles',
              'Adds nothing; the step is halved'],
  'answer': 1,
  'explain': 'A conv adds 2 x step. A pool of size 2 adds 1 x step and then the step doubles (the tokens are twice as far apart).'},
 {'q': 'Layers: conv 3, conv 3, pool 2, conv 3 (starting with step 1 and receptive field 1). How many pixels does a token see at the end?',
  'options': ['7', '8', '10', '12'],
  'answer': 2,
  'explain': '3, 5, then pool adds 1: 6 (step becomes 2), then conv adds 2 x 2 = 4: 10.',
  'exam': True},
 {'q': 'Roughly what receptive field would the same 13 conv layers have without any pooling?',
  'options': ['27 pixels', '212 pixels', '13 pixels', '169 pixels'],
  'answer': 0,
  'explain': '1 + 2 x 13 = 27, versus 212 with the 5 pools. Pooling gives a large context cheaply.'},
 {'q': 'Window 7 x 7 and C = 256 channels. How many weights in a depthwise conv, and in a full conv (no biases)?',
  'options': ['12,544 and 3,211,264', '49 and 12,544', '3,211,264 and 12,544', '256 and 65,536'],
  'answer': 0,
  'explain': 'Depthwise: 49 x 256 = 12,544. Full: 49 x 256 x 256 = 3,211,264.'},
 {'q': 'Recitation 8: a 1 x 1 convolution is applied to a 64 x 64 x 192 input with 32 filters. What is the output size and how many weights (no '
       'biases)?',
  'options': ['64 x 64 x 32 and 6,144 weights', '64 x 64 x 32 and 55,296 weights', '62 x 62 x 32 and 6,144 weights', '64 x 64 x 192 and 192 weights'],
  'answer': 0,
  'explain': 'A 1 x 1 kernel has no spatial extent, so height and width stay 64. It spans all 192 channels: 192 weights per filter, 32 filters = '
             '6,144. (A 3 x 3 conv would need 55,296.)'},
 {'q': 'Recitation 8: 64 -> 128 channels, 3 x 3 kernel. Which statement about the weight counts (no biases) is correct?',
  'options': ['Regular 73,728; grouped with g = 4: 18,432; depthwise separable: 8,768',
              'Regular 73,728; grouped with g = 4: 73,728 / 2; depthwise separable: 576',
              'Regular 8,768; depthwise separable 73,728',
              'All three have 73,728'],
  'answer': 0,
  'explain': 'Regular 9 x 64 x 128 = 73,728. Grouped with g groups: g times fewer: 73,728 / 4 = 18,432. Separable: depthwise 9 x 64 = 576 plus '
             'pointwise 64 x 128 = 8,192, in total 8,768.'},
 {'q': 'You keep a pretrained network frozen and train only a linear classifier on its 4096-dim fc7 vectors. What is this?',
  'options': ['Finetuning', 'Linear probing', 'k-NN', 'Training from scratch'],
  'answer': 1,
  'explain': 'Frozen network + trained linear classifier on the representation = linear probing. Finetuning would also update the network weights.'},
 {'q': 'Derive the receptive field of L stacked conv layers with kernel size K and stride 1, and use it to explain why we add pooling to see larger '
       'regions of an image.',
  'open': True,
  'explain': 'A neuron of layer 1 sees K pixels. A neuron of layer 2 sees K neighbouring layer-1 neurons which are shifted by one pixel, so it adds '
             'only K - 1 new pixels: K + (K - 1). Each further layer adds K - 1, so RF = 1 + L (K - 1); for K = 3 this is 2L + 1: two layers give 5. '
             'The growth is linear and slow (about 50 layers to see 101 pixels). Pooling 2 x 2 reduces the number of tokens by 4 and doubles the '
             'distance between tokens, so the following convolutions see twice as wide a region in each direction. (Like 2026 Moed B, Q8(c).)',
  'exam': True},
 {'q': '2026 Moed B Q8: RGB 32 x 32 x 3, conv with 16 filters, K = 3, padding 1, stride 1, one bias per filter, then max pool 2 x 2 stride 2. '
       '(a) shapes, (b) total parameters per layer, (c) receptive field of two stacked 3 x 3 stride-1 convs.',
  'open': True,
  'explain': '(a) Conv: (32 + 2 - 3)/1 + 1 = 32, 16 channels: 32 x 32 x 16. Max pool: (32 - 2)/2 + 1 = 16: 16 x 16 x 16. (b) Conv: each filter spans '
             '3 input channels: 3 x 3 x 3 = 27 + 1 bias = 28; 16 x 28 = 448. Max pool: 0. Total 448. (c) 1 + 2 x 2 = 5, so 5 x 5 pixels. (2026 '
             'Moed B, Q8.)',
  'exam': True},
 {'q': 'Compare an average, learned weights, a depthwise conv and a full conv for combining 2g + 1 = 3 neighbouring tokens with C channels: what '
       'does each mix, and how many weights does it have?',
  'open': True,
  'explain': 'Average: fixed 1/3, nothing learned, 0 weights. Learned weights: one weight per position, shared by all channels: M weights. '
             'Depthwise: separate weights per channel, mixes only across tokens of the same channel: M C. Full conv: mixes tokens and channels, a C '
             'x C matrix per position: M C C. For a 7 x 7 window with C = 256: 12,544 for depthwise vs 3,211,264 for full, so depthwise scales to '
             'large neighbourhoods.'}]

EXAM_FOCUS = ['Moed B Q8 type: output shapes of conv (floor((n + 2P - K)/S) + 1, channels = filters) and pool (halved), parameters M (K x K x C + 1) with pooling '
 '0, receptive field 1 + L (K - 1).',
 'The receptive-field rule with pooling: conv adds 2 x step, pool adds 1 x step then the step doubles (3, 5, 6, 10, 14, 16; VGG16: 212 vs 27 without '
 'pooling).',
 'Parameter counts for FC, per-token, conv and depthwise: depthwise M C vs full M C C (12,544 vs 3,211,264 for 7 x 7, C = 256).',
 'Know the three ways to use a trained network: linear probing (frozen), nearest neighbours on features (nothing trained), finetuning (keep '
 'training); foundation models.',
 'Receptive field of stacked 3x3 stride-1 convs: 1 + L (K - 1) = 2L + 1, so 5 for two layers (Moed B Q8c).']

EXAM_PRACTICE = ['2026 Moed B, Question 8 (exams/IML_2026_Moed_B.pdf): CNN shapes, parameters, receptive field; official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed A, Question 5 (exams/IML_2026_Moed_A.pdf): 1D convolution and parameter count (video 16a); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf',
 '2026 Moed A, Question 6c (exams/IML_2026_Moed_A.pdf): how many windowed-attention layers until x1 is influenced by x5 (the '
 'receptive-field idea; the rest of the question needs a later video); official answer: exams/IML_2026_Moed_A_Answer.pdf']

RECITATION_PRACTICE = ['Lecture 7, slide 57: max pool and average pool the 4 x 4 slice yourself (answers [[6,8],[3,4]] and [[3.25,5.25],[2,2]]).',
 'Recitation 8, slide 17: do all nine windows of the 5x5 convolution by hand (answer 12,12,17 / 10,17,19 / 9,6,14), then redo it with padding 1 (5x5 '
 'output) and with stride 2 (12,17 / 9,14).',
 'Recitation 8, slide 19: for a 5x5 input and a 3x3 kernel, count how many windows contain each pixel, with and without padding 1.',
 'Recitation 8, slides 26-27: max and average pool the 4x4 matrix (2,2,7,3 / 9,4,6,1 / 8,5,2,4 / 3,1,2,6) with a 2x2 window, stride 2 (max 9,7 / '
 '8,6; average 4.25,4.25 / 4.25,3.5).',
 'Self-check: a 3 x 3 conv with padding 1, stride 1, then 2 x 2 max pool, twice, on a 64 x 64 x 3 image with 8 then 16 filters: shapes and '
 'parameters (64x64x8, 32x32x8, 32x32x16, 16x16x16; 224 + 1168 = 1392).',
 'Lecture 7, slide 59: extend the receptive-field table for VGG16 yourself and check the final 212 and the 27 without pooling.',
 'Lecture 7, slide 61: recompute the three weightings with weights (1, 1, 1) for depthwise channel 1 and (0, 1, 0) for channel 2; then count weights '
 'for a 5 x 5 window and C = 64.',
 'Lecture 7, slides 62-65: for a pretrained network and a small labelled dataset, write when you would use linear probing, nearest neighbours or '
 'finetuning (and the exercise 4 connection).',
 'Recitation 8, slide 28: count the weighted layers of ResNet-18 from the figure (17 convs + 1 FC = 18) and say what the dashed arrows do and why '
 'the real network differs from the figure.',
 'Recitation 8, slide 29: a 1 x 1 conv on 256 channels with 64 filters, then a 3 x 3 conv with 64 filters, then a 1 x 1 conv back to 256 '
 '(bottleneck): total weights 69,632 against 589,824 for one 3 x 3 conv 256 -> 256.',
 'Recitation 8, slides 30-33: for C_in = 16, C_out = 32, K = 3: count regular, grouped (g = 4), depthwise separable weights (4,608; 1,152; 144 + 512 '
 '= 656) and the ratio.',
 'Self-check: two conv layers 3 x 3 stride 1 then pool 2 x 2, then two more conv layers 3 x 3: receptive field (3, 5, 6, 10, 14).']

CHEATSHEET = ['Receptive field = input pixels one neuron sees. L stacked K-wide stride-1 convs: 1 + L (K - 1); K = 3: 2L + 1 (5 for two layers).',
 'Pooling 2x2 stride 2: height and width halved (4 times fewer tokens), channels unchanged, 0 parameters. Max keeps the largest; average the mean. '
 'Doubles the field of view.',
 'Recitation 8 example: input rows (3,3,2,1,0), (0,0,1,3,1), (3,1,2,2,3), (2,0,0,2,2), (2,0,0,0,1), kernel rows (0,1,2), (2,2,0), (0,1,2), no '
 'padding: output (12,12,17), (10,17,19), (9,6,14). Padding 1 gives 5x5; stride 2 gives (12,17), (9,14). Window counts of a 5x5 input: no padding '
 'corner 1, centre 9; padding 1 corner 4, edge 6.',
 'A filter = a collection of kernels, one per input channel (own weights); convolve each channel, SUM, add bias, ReLU: f(z) = max(0, sum_c K_c * z_c '
 '+ b). Each filter gives one output channel. Convolution is shift-equivariant: the same kernel finds the feature anywhere.',
 'VGG16: 5 blocks of [3x3 conv + ReLU] (2, 2, 3, 3, 3 = 13 convs), each followed by a 2x2 max pool; 224 -> 112 -> 56 -> 28 -> 14 -> 7, channels 64, '
 '128, 256, 512, 512; then FC 4096, 4096, 1000.',
 'Receptive field (1 row, 3-wide convs): step = pixels between tokens (starts 1). conv adds 2 x step; pool 2 adds 1 x step, then step doubles. '
 'Table: conv 3, conv 3, pool 2, conv 3, conv 3, pool 2 -> sees 3, 5, 6, 10, 14, 16. VGG16 on 224 pixels: 212 (13 convs without pooling: 27).',
 'Averaging neighbours: x_bar_i[f] = sum_j e_j[f] x_(i+j)[f]. Average (0 weights), learned weights (M), depthwise (M C), full conv (M C C). Example '
 'x(i-1) = (2,6), x(i) = (4,3), x(i+1) = (9,0): average (5,3); learned (-1,0,1): (7,-6); depthwise (7,12); full conv (10,16).',
 '7 x 7 window, C = 256: depthwise 49 x 256 = 12,544 weights; full conv 49 x 256 x 256 = 3,211,264.',
 'Representation = layer before the classifier (VGG fc7, 4096 numbers). Linear probing: frozen net + linear classifier. kNN on features: L2 '
 'distance, nothing trained. Finetuning: initialise from pretrained weights and keep training. Foundation model: train a massive model on a huge '
 'general dataset, then finetune on the task (Exercise 4).',
 'Recitation 8 weight counts (no biases), K x K kernel, C_in -> C_out: regular K^2 C_in C_out; grouped (g groups) K^2 (C_in / g) C_out; depthwise (g '
 '= C) K^2 C; separable K^2 C_in + C_in C_out (ratio 1/C_out + 1/K^2); 1x1: C_in C_out. Example 64 -> 128, K = 3: 73,728; 18,432 (g = 4); 8,768.',
 'ResNet-18 (Recitation 8): 1 conv + 4 stages x 4 convs (3x3; 64, 128, 256, 512 channels; first conv of stages 2-4 has stride 2) + FC = 18 weighted '
 'layers; skip arcs per block, dashed = shape change (stride 2 + 1x1 projection). 1x1 conv: no spatial context, mixes channels, 64x64x192 -> '
 '64x64x32 costs 192 x 32 = 6,144 weights.',
 '2026 Moed B Q8: 32x32x3, 16 filters 3x3 pad 1 -> 32x32x16; max pool 2x2 s2 -> 16x16x16; parameters 16 (27 + 1) = 448, pool 0; RF of two 3x3 '
 'layers = 5 x 5.']

FLASHCARDS = [{'front': 'What is the receptive field?',
  'back': 'The part of the input (pixels) that one neuron sees. Stride-1 K-wide convs: 1 + L (K - 1); K = 3: 2L + 1.',
  'exam': True},
 {'front': 'Receptive field of two stacked 3 x 3 stride-1 convs?',
  'back': '5 x 5 pixels (3 + 2). Three layers: 7 x 7. (2026 Moed B Q8c.)',
  'exam': True},
 {'front': 'What does pooling 2 x 2, stride 2 do to shape and parameters?',
  'back': 'Height and width halve, channels unchanged, 0 parameters (fixed operation). 4 times fewer tokens.',
  'exam': True},
 {'front': 'Why pool in a ConvNet?',
  'back': 'Shrinks the data gradually, and doubles the distance between tokens, so later convs see a much larger receptive field (feature pyramid).',
  'exam': False},
 {'front': 'Max pool vs average pool on (1,1,5,6)?',
  'back': 'Max: 6. Average: (1 + 1 + 5 + 6)/4 = 3.25. Neither has weights; each channel is pooled separately.',
  'exam': False},
 {'front': 'Recitation 8: 5x5 input, 3x3 kernel (0,1,2 / 2,2,0 / 0,1,2), rows of input 3,3,2,1,0 / 0,0,1,3,1 / 3,1,2,2,3 / 2,0,0,2,2 / 2,0,0,0,1. '
           'Output?',
  'back': '3 x 3: (12, 12, 17), (10, 17, 19), (9, 6, 14). First window: 7 + 0 + 5 = 12.',
  'exam': False},
 {'front': 'How many 3x3 windows contain a corner pixel, an edge pixel and an inner pixel of a 5x5 input?',
  'back': 'No padding: corner 1, centre 9 (edges 2 or 3, others up to 6). Padding 1: corner 4, edge 6, inner 9, and the output is 5x5.',
  'exam': False},
 {'front': 'What is a filter in a multi-channel conv layer (Recitation 8)?',
  'back': 'A collection of kernels, one per input channel, each with its own weights. Convolve each channel, sum the results, add the bias, apply '
          'ReLU: one output channel. M filters: M output channels.',
  'exam': False},
 {'front': 'Shift robustness: why do CNNs help over fully connected layers?',
  'back': 'An FC neuron is tied to fixed pixel positions: shifting the object makes different inputs fire. A conv slides the same kernel everywhere, '
          'so it finds the feature anywhere (the map shifts with the input: equivariance; pooling adds a little invariance).',
  'exam': False},
 {'front': "Letters in the lecturer's exam vs the 1D lecture slides?",
  'back': 'Exam: K = kernel size, M = number of filters, D or C = input channels. Lecture 1D: M = window, K = filters. Read the question.',
  'exam': False},
 {'front': 'Describe VGG16 in one line.',
  'back': '5 blocks of 3x3 conv + ReLU (2, 2, 3, 3, 3 = 13 convs), each block ending in a 2x2 max pool, then 3 FC layers; 224x224x3 in, 1000 class '
          'scores out; space 224 -> 7, channels 64 -> 512.',
  'exam': False},
 {'front': 'Receptive-field rule with pooling?',
  'back': 'step = pixels between tokens. A conv adds 2 x step; a pool 2 adds 1 x step and then the step doubles.',
  'exam': True},
 {'front': 'conv 3, conv 3, pool 2, conv 3, conv 3, pool 2: pixels seen?', 'back': '3, 5, 6, 10, 14, 16.', 'exam': True},
 {'front': 'How far does a token of VGG16 see, with and without pooling?',
  'back': '212 pixels with the 5 pools; 1 + 2 x 13 = 27 without pooling.',
  'exam': False},
 {'front': 'Why does pooling help the receptive field?',
  'back': 'It makes tokens stand for more pixels: the step doubles, so every later conv adds twice as much.',
  'exam': False},
 {'front': 'What is a depthwise convolution?',
  'back': 'A learned weighted average of the neighbours with different weights per channel; mixes only across tokens of the same channel. M C '
          'weights (full conv: M C C).',
  'exam': False},
 {'front': '7x7 window, C = 256: depthwise vs full weights?', 'back': 'Depthwise 49 x 256 = 12,544; full 49 x 256 x 256 = 3,211,264.', 'exam': False},
 {'front': 'Average, learned weights, depthwise, full conv: number of weights?', 'back': '0, M, M C, M C C (window M, channels C).', 'exam': False},
 {'front': 'What is the representation of an image in a trained CNN?',
  'back': 'The activations of an intermediate layer, usually the layer before the classifier (VGG fc7: 4096 numbers). Like F(x) in kNN but learned.',
  'exam': False},
 {'front': 'What is linear probing?',
  'back': 'Keep the pretrained network frozen; train a linear classifier on its representation vectors.',
  'exam': False},
 {'front': 'Nearest neighbours on learned features?',
  'back': 'k-NN with L2 distance on the deep feature vectors (e.g. 4096-dim); nothing is trained; same-category images land close.',
  'exam': False},
 {'front': 'What is finetuning, and when does it help?',
  'back': 'Initialise a model with weights pretrained on another dataset and continue training them on the new data. Lower test risk, faster '
          'optimization, especially with little data.',
  'exam': False},
 {'front': 'What is a foundation model?',
  'back': 'A massive model trained once on a huge general dataset, then finetuned for the desired task.',
  'exam': False},
 {'front': '2026 Moed B Q8: shapes, parameters, receptive field?',
  'back': '32x32x16 after conv, 16x16x16 after max pool; 16 x (3x3x3 + 1) = 448, pool 0; RF 5x5.',
  'exam': True},
 {'front': 'Does pooling have parameters? What does it do to channels?',
  'back': 'No parameters (fixed operation), channels unchanged; halves height and width (2x2, stride 2).',
  'exam': True},
 {'front': 'Describe ResNet-18 (Recitation 8).',
  'back': '3x3 convs in 4 stages (64, 128, 256, 512 channels), 2 residual blocks per stage (4 convs), first conv of stages 2-4 has stride 2 (the '
          'dashed shortcut: stride 2 + 1x1 projection), then average pool, FC, softmax. 1 + 16 + 1 = 18 weighted layers. (The real net starts with a '
          '7x7 stride-2 conv + max pool.)',
  'exam': False},
 {'front': 'What does a 1 x 1 convolution do, and what does it cost?',
  'back': 'It looks at one position and mixes all channels (a per-pixel fully connected layer): no spatial context, height and width unchanged. C_in '
          'x C_out weights, e.g. 64x64x192 -> 64x64x32 costs 192 x 32 = 6,144 (a 3x3 conv would cost 55,296).',
  'exam': False},
 {'front': 'Weights of regular, grouped, depthwise and depthwise-separable convolution?',
  'back': 'Regular K^2 C_in C_out. Grouped (g groups) K^2 (C_in/g) C_out. Depthwise K^2 C (g = C, no channel mixing). Separable K^2 C_in + C_in '
          'C_out (depthwise then 1x1). Ratio of separable to regular: 1/C_out + 1/K^2.',
  'exam': False},
 {'front': '8 -> 8 channels, 3x3: regular, grouped (g = 2), depthwise, separable weights?', 'back': '576; 288; 72; 72 + 64 = 136.', 'exam': False}]

