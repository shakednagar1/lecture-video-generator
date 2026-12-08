from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

L8 = "Lecturs/iml_2026_27_week08_student.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

VIDEO = {
    "id": "v19b-attention-transformer",
    "number": 19.5,
    "label": "19b",
    "lecture": 8,
    "lecture_title": "RNNs and transformers",
    "title": "Self-attention, positional encoding and the transformer, with the lecturer's exam questions",
    "subtitle": "Queries, keys and values, the attention recipe, multi-head attention, positional encoding, the transformer block, then the ideas the exams add (scaling, masks, teacher forcing) and Moed A Q6, Q9 and Moed B Q9",
    "source": "Week 8, slides 39-53, plus the not-yet-on-slides ideas",
    "recitation": "none (the attention slides have no recitation); exam practice is in the second half of this video",
}


# role colours used in every attention diagram
CX, CK, CQ, CV, CY = GREEN, ORANGE, PINK, CYAN, TEAL
TINT = {CYAN: PALE_TE, ORANGE: PALE_OR, PINK: PALE_PK, TEAL: PALE_GR, GREEN: PALE_GR, RED: PALE_RE, NAVY: PALE_PU}

# ======================================================================
# generic helpers
# ======================================================================
def tbox(d, c, text, col, w=120, h=62, size=28, bold=True, fill=None, width=3, tcol=None):
    x, y = c
    box(d, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), text, fill=(fill or TINT.get(col, CARD)), outline=col,
        size=size, color=(tcol or col), bold=bold, radius=14, width=width)

def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def card(d, xy, title, body, col, tsize=36, bsize=30):
    x0, y0, x1, y1 = xy
    box(d, xy, "", fill=CARD, outline=col, width=4)
    d.text((x0 + 26, y0 + 16), title, font=font(tsize, True), fill=col)
    text_block(d, (x0 + 26, y0 + 20 + tsize * 1.3), body, bsize, INK, maxw=(x1 - x0) - 52, spacing=1.25)

def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

def fmt(v):
    return f"{v:.2f}" if abs(v - round(v)) > 1e-9 else str(int(round(v)))

def grid(d, x0, y0, rows, cw=130, ch=70, size=32, col=INK, hl=None, hlcol=ORANGE, fill=CARD, rowfills=None):
    """draw a matrix of strings; hl = set of row indices to highlight"""
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            hi = hl is not None and i in hl
            box(d, (x0 + j * cw, y0 + i * ch, x0 + (j + 1) * cw - 6, y0 + (i + 1) * ch - 6), v,
                fill=(PALE_OR if hi else fill), outline=(hlcol if hi else EDGE), size=size, color=(INK if hi else col), radius=10, width=(4 if hi else 2))

def sm(S):
    e = np.exp(S - S.max(1, keepdims=True)); return e / e.sum(1, keepdims=True)

# the worked example of this video (3 tokens, d = 2, W_Q = W_K = I, W_V = diag(1, 2))
X3 = np.array([[1, 0], [0, 1], [1, 1.]])
V3 = X3 @ np.diag([1, 2.])
S3 = X3 @ X3.T
A3 = sm(S3)
C3 = A3 @ V3

# ======================================================================
# diagrams
# ======================================================================
def p_seq_vs_att(step):
    def p(d, im):
        words = ["Jack", "has", "a", "ball", "it"]
        # left: RNN
        box(d, (100, 190, 940, 860), "", fill=CARD, outline=TEAL, width=4)
        d.text((130, 210), "RNN: a chain", font=font(44, True), fill=TEAL)
        xs = [195 + 160 * i for i in range(5)]
        for i, (x, w) in enumerate(zip(xs, words)):
            faded = step >= 1 and i == 0
            tbox(d, (x, 420), w, (DIM if faded else TEAL), w=130, h=70, size=32)
            if i < 4:
                arrow(d, (x + 68, 420), (xs[i + 1] - 68, 420), TEAL, 5, 16)
                center_text(d, x + 80, 470, f"s{i + 1}", 24, GREY)
        text_block(d, (130, 560), "One word at a time. Each state waits for the previous state, so nothing can run in parallel.", 36, INK, maxw=780)
        if step >= 1:
            text_block(d, (130, 720), "By the time we reach \"it\", the word \"Jack\" is only a faint trace in the state: far context is forgotten.", 36, ORANGE, maxw=780)
        # right: attention
        if step >= 2:
            box(d, (980, 190, 1820, 860), "", fill=CARD, outline=PINK, width=4)
            d.text((1010, 210), "Attention: all at once", font=font(44, True), fill=PINK)
            xs2 = [1075 + 160 * i for i in range(5)]
            for x, w in zip(xs2, words):
                tbox(d, (x, 420), w, PINK, w=130, h=70, size=32)
            ws = [5, 2, 2, 4, 0]
            for j in range(4):
                dep = 520 + 34 * j
                col = ORANGE if j in (0, 3) else GREY
                d.line([(xs2[4], 455), (xs2[4], dep), (xs2[j], dep), (xs2[j], 456)], fill=col, width=max(3, ws[j] + 1))
                d.polygon([(xs2[j], 456), (xs2[j] - 10, 478), (xs2[j] + 10, 478)], fill=col)
            text_block(d, (1010, 700), "Every token looks at every other token directly, in one step. The line to \"Jack\" is as short as the line to \"ball\".", 34, INK, maxw=780)
        if step >= 3:
            caption_box(d, "RNN: sequential, forgets far context.   Attention: parallel, looks at everything.")
    return p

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
        cards = [("Week 7", "Very deep networks, tokens, 1D convolution on text.\nA window sees only nearby words.", CYAN),
                 ("Video 19a", "RNNs: one state, updated word by word.\nThey can see far, but train slowly and forget.", TEAL),
                 ("This video", "Self-attention: every token looks at every token.\nThen positions, and the transformer block.", ORANGE)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_friends(step):
    friends = [("Ann", "sport", "our team won"), ("Ben", "food", "pasta tonight"), ("Cy", "sport", "match at eight"), ("Dee", "music", "new album")]
    xs = [330, 740, 1150, 1560]
    wts = [0.45, 0.05, 0.45, 0.05]
    def p(d, im):
        for i, ((nm, key, val), x) in enumerate(zip(friends, xs)):
            kept = key == "sport"
            dim = step >= 2 and not kept and step < 4
            oc = DIM if dim else (GREEN if (step >= 2 and kept) else EDGE)
            box(d, (x - 190, 190, x + 190, 400), "", fill=CARD, outline=oc, width=(5 if (step >= 2 and kept) else 3), radius=24)
            d.text((x - 165, 205), "topic (key):", font=font(26), fill=GREY)
            pill(d, (x - 165, 240, x + 165, 292), key, fill=PALE_OR, outline=ORANGE, color=(DIM if dim else ORANGE), size=32)
            d.text((x - 165, 308), "shout (value):", font=font(26), fill=GREY)
            center_text(d, x, 368, val, 34, (DIM if dim else CYAN), True)
            d.polygon([(x - 20, 400), (x + 20, 400), (x, 432)], fill=CARD, outline=oc)
            circle(d, (x, 490), 50, fill=CARD, outline=(DIM if dim else GREEN), width=4)
            center_text(d, x, 490, nm, 32, (DIM if dim else INK), True)
            if step >= 4:
                center_text(d, x, 580, f"weight {wts[i]:.2f}", 34, (ORANGE if wts[i] > 0.2 else GREY), True)
        if step >= 1:
            circle(d, (960, 800), 62, fill=PALE_PK, outline=PINK, width=5)
            center_text(d, 960, 800, "me", 36, PINK, True)
            pill(d, (1050, 765, 1500, 835), "my query: sport", fill=PALE_PK, outline=PINK, color=PINK, size=36)
        if step >= 2:
            for i, x in enumerate(xs):
                kept = friends[i][1] == "sport"
                if step < 4:
                    if kept: arrow(d, (x, 550), (960 + (x - 960) * 0.25, 730), GREEN, 7, 22)
                else:
                    arrow(d, (x, 620), (960 + (x - 960) * 0.25, 730), (ORANGE if wts[i] > 0.2 else DIM), 3 + int(wts[i] * 14), 18)
        if step == 2:
            caption_box(d, "Hard version: keep the shouts whose key matches my query (sport).", 915, 1000)
        if step == 3:
            caption_box(d, "I average the values I kept: a mix of \"our team won\" and \"match at eight\".", 915, 1000, 34)
        if step == 4:
            caption_box(d, "Soft version: every shout gets a weight (they add to 1), a close topic gets a big one.", 915, 1000, 34)
    return p

def p_qkv(step):
    def p(d, im):
        tbox(d, (300, 560), "x_i", CX, w=200, h=90, size=44)
        d.text((215, 462), "the token vector", font=font(28), fill=GREY)
        rows = [(330, CK, "W_K", r"\mathbf{k}_i=W_K\mathbf{x}_i", "KEY: the topic I advertise", 1),
                (560, CQ, "W_Q", r"\mathbf{q}_i=W_Q\mathbf{x}_i", "QUERY: the topic I look for", 2),
                (790, CV, "W_V", r"\mathbf{v}_i=W_V\mathbf{x}_i", "VALUE: the content I send", 3)]
        for y, col, wn, fx, role, k in rows:
            if step >= k:
                arrow(d, (410, 560 + (y - 560) * 0.35), (590, y), col, 5, 20)
                tbox(d, (680, y), wn, col, w=170, h=80, size=38)
                arrow(d, (770, y), (900, y), col, 5, 20)
                formula(im, (940, y - 10), [(fx, col)], 64, "lm")
                text_block(d, (940, y + 40), role, 32, col, True, maxw=860)
        if step >= 4:
            caption_box(d, "W_K, W_Q, W_V are weight matrices. They are learned, like every weight we have trained so far.")
    return p

def p_att_fig(step):
    xs = [560, 900, 1240]
    def p(d, im):
        # lines first (so boxes sit on top)
        if step >= 1:
            for j, x in enumerate(xs):
                arrow(d, (x - 30, 898), (x - 55, 832), CK, 4, 14)
        if step >= 2:
            arrow(d, (xs[0] - 20, 898), (270, 790), CQ, 4, 14)
        if step >= 3:
            for j, x in enumerate(xs):
                arrow(d, (x - 55, 770), (x - 55, 682), CK, 4, 14)
                arrow(d, (310, 740), (x - 75, 676), CQ, 3, 12)
        if step >= 5:
            for j, x in enumerate(xs):
                arrow(d, (x + 30, 898), (x + 55, 832), CV, 4, 14)
                d.line([(x + 55, 770), (x + 55, 466)], fill=CV, width=4)
                d.ellipse([x + 33, 408, x + 77, 452], fill=CARD, outline=CV, width=3)
                center_text(d, x + 55, 430, "x", 28, CV, True)
                arrow(d, (x + 8, 430), (x + 31, 430), CY, 3, 10)
                arrow(d, (x + 55, 406), (900 + (x - 900) * 0.3, 318), CY, 4, 14)
        for j, x in enumerate(xs):
            tbox(d, (x, 930), f"X{j + 1}", CX, w=110, h=62, size=32)
            if step >= 1: tbox(d, (x - 55, 800), f"K{j + 1}", CK, w=96, h=60, size=30)
            if step >= 3: tbox(d, (x - 55, 650), f"E1{j + 1}", CQ, w=96, h=60, size=28)
            if step >= 4: tbox(d, (x - 55, 430), f"A1{j + 1}", CQ, w=96, h=60, size=28)
            if step >= 5: tbox(d, (x + 55, 800), f"V{j + 1}", CV, w=96, h=60, size=30)
        if step >= 2:
            tbox(d, (250, 770), "Q1", CQ, w=96, h=60, size=30)
        if step >= 4:
            box(d, (480, 520, 1320, 580), "softmax", fill=PALE_PU, outline=PURPLE, size=32, color=PURPLE, bold=True, radius=14)
            for x in xs: arrow(d, (x - 55, 614), (x - 55, 582), CQ, 3, 12)
            for x in xs: arrow(d, (x - 55, 518), (x - 55, 462), CQ, 3, 12)
        if step >= 5:
            tbox(d, (900, 280), "Y1", CY, w=130, h=70, size=36)
        # legend on the right
        notes = [("X: the three tokens", CX, 0), ("K = W_K X : keys", CK, 1), ("Q1 = W_Q X1 : query of token 1", CQ, 2),
                 ("E: scores, E1j = Q1 . Kj", CQ, 3), ("A: softmax of the scores", CQ, 4), ("V = W_V X : values;  Y1 = sum A1j Vj", CV, 5)]
        y = 220
        for t, c, k in notes:
            if step >= k:
                y = text_block(d, (1480, y), t, 30, c, True, maxw=400) + 16
    return p

def p_ex_table(step):
    def p(d, im):
        hdr = ["token", "x_i", "q_i = k_i", "v_i"]
        cx = [260, 560, 960, 1400]
        for h, x in zip(hdr, cx):
            if (h == "q_i = k_i" and step < 1) or (h == "v_i" and step < 2): continue
            center_text(d, x, 230, h, 36, GREY, True)
        rows = [("token 1", (1, 0), (1, 0), (1, 0)), ("token 2", (0, 1), (0, 1), (0, 2)), ("token 3", (1, 1), (1, 1), (1, 2))]
        for i, (nm, x, qk, v) in enumerate(rows):
            y = 340 + i * 130
            tbox(d, (cx[0], y), nm, GREY, w=200, h=80, size=34, bold=False)
            tbox(d, (cx[1], y), f"({x[0]}, {x[1]})", CX, w=200, h=80, size=40)
            if step >= 1:
                tbox(d, (cx[2], y), f"({qk[0]}, {qk[1]})", CQ, w=200, h=80, size=40)
            if step >= 2:
                tbox(d, (cx[3], y), f"({v[0]}, {v[1]})", CV, w=200, h=80, size=40)
        if step >= 1:
            text_block(d, (150, 750), "W_Q = W_K = identity matrix (copies the vector), so every query and key equals the token itself.", 32, CQ, maxw=1500)
        if step >= 2:
            text_block(d, (150, 830), "W_V = diag(1, 2): keeps the first number and doubles the second, so v = (x1, 2 x2).", 32, CV, maxw=1500)
    return p

def p_ex_all(step):
    def p(d, im):
        S = [[fmt(v) for v in r] for r in S3]
        A = [[f"{v:.2f}" for v in r] for r in A3]
        C = [[f"{v:.2f}" for v in r] for r in C3]
        d.text((120, 190), "scores S", font=font(36, True), fill=CQ)
        grid(d, 100, 260, S, 170, 100, 44, hl={0} if step == 0 else None)
        if step >= 1:
            d.text((690, 190), "weights A (softmax of each row)", font=font(36, True), fill=CQ)
            grid(d, 690, 260, A, 190, 100, 44, hl={0} if step == 1 else None)
            for i in range(3):
                center_text(d, 1330, 305 + i * 100, "sum = 1", 30, GREY)
        if step >= 2:
            d.text((1440, 190), "outputs c", font=font(36, True), fill=CY)
            grid(d, 1440, 260, [[f"({r[0]}, {r[1]})"] for r in C], 400, 100, 40, col=CY)
        if step == 0:
            text_block(d, (120, 620), "Row i holds the scores of query i against the keys 1, 2, 3.\nRow 1 is the one we computed by hand: 1, 0, 1.\nRow 3 has the biggest numbers, because token 3 = (1, 1) matches itself best: (1,1) . (1,1) = 2.", 40, INK, maxw=1650)
        if step == 1:
            text_block(d, (120, 620), "Softmax is applied to each row separately, so each row adds up to 1.\nRow 1: (0.42, 0.16, 0.42). Row 3: the biggest weight, 0.58, is on itself.", 40, INK, maxw=1650)
        if step == 2:
            text_block(d, (120, 620), "Every output is the weighted average of the three values, using that row's weights.\nNotice that all three outputs are different: each token builds its own context. A fixed average (slide 15) would give all tokens the same one.", 40, INK, maxw=1650)
    return p

def p_multihead(step):
    def p(d, im):
        hx = [330, 700, 1220]
        tbox(d, (780, 930), "tokens X (the same input for every head)", CX, w=760, h=62, size=30)
        nheads = 1 if step == 0 else 3
        for k in range(nheads):
            x = hx[k]
            arrow(d, (780 + (x - 780) * 0.3, 898), (x, 842), GREY, 4, 14)
            tbox(d, (x, 800), "own W_K, W_Q, W_V", CK, w=350, h=60, size=26)
            arrow(d, (x, 770), (x, 702), GREY, 4, 14)
            tbox(d, (x, 660), f"Attention {['1', '2', 'H'][k]}", CQ, w=240, h=70, size=32)
            names = ["sport", "science", "..."]
            if step <= 1: center_text(d, x, 590, f"head {['1', '2', 'H'][k]}: looks for {names[k]}" if k < 2 else "", 26, GREY)
        if step >= 1:
            center_text(d, 960, 660, "...", 50, GREY, True)
        if step >= 2:
            for k in range(3):
                arrow(d, (hx[k], 622), (780 + (hx[k] - 780) * 0.5, 520), CQ, 4, 14)
            tbox(d, (780, 490), "concatenate: g_i = [Att_1(x_i), ..., Att_H(x_i)]", PURPLE, w=900, h=70, size=32, tcol=INK)
        if step >= 3:
            arrow(d, (780, 454), (780, 396), PURPLE, 4, 14)
            tbox(d, (780, 360), "linear layer W_Multi", CY, w=540, h=66, size=32)
            arrow(d, (780, 326), (780, 270), CY, 4, 14)
            tbox(d, (780, 235), "c_i (the output for token i)", CY, w=520, h=62, size=32)
        if step >= 2:
            card(d, (1380, 190, 1860, 600), "Sizes", "H heads, each with small vectors of size d_h.\n\ng_i has H x d_h numbers.\n\nW_Multi maps it back to size d.", PURPLE, 34, 30)
    return p

def p_order(step):
    def p(d, im):
        s1 = ["Bob", "met", "Jack", "he", "has", "a", "ball"]
        s2 = ["Jack", "met", "Bob", "he", "has", "a", "ball"]
        for r, (ss, y) in enumerate([(s1, 300), (s2, 640)]):
            d.text((120, y - 100), f"Sentence {r + 1}", font=font(34, True), fill=GREY)
            for i, w in enumerate(ss):
                x = 190 + i * 245
                hit = w in ("Bob", "ball")
                tbox(d, (x, y), w, (CQ if hit else EDGE), w=200, h=76, size=36, tcol=INK, bold=hit)
        if step >= 1:
            for ss, y, ib in [(s1, 300, 0), (s2, 640, 2)]:
                xb, xl = 190 + ib * 245, 190 + 6 * 245
                dep = y + 120
                d.line([(xb, y + 40), (xb, dep), (xl, dep), (xl, y + 42)], fill=CQ, width=6)
                center_text(d, (xb + xl) / 2, dep + 28, "score(Bob, ball) = q_Bob . k_ball", 30, CQ, True)
        if step >= 2:
            caption_box(d, "Same two vectors, so the same score in both sentences. The score never asks WHERE the words are.", 915, 1000, 34)
    return p

def p_perm(step):
    def p(d, im):
        def col(x0, title, order, perm_note):
            d.text((x0, 190), title, font=font(38, True), fill=INK)
            d.text((x0, 245), "tokens in", font=font(28), fill=GREY)
            d.text((x0 + 430, 245), "attention out", font=font(28), fill=GREY)
            for r, k in enumerate(order):
                y = 330 + r * 120
                tbox(d, (x0 + 150, y), f"({int(X3[k][0])}, {int(X3[k][1])})", CX, w=270, h=76, size=38, tcol=INK)
                arrow(d, (x0 + 300, y), (x0 + 400, y), GREY, 4, 14)
                tbox(d, (x0 + 560, y), f"({C3[k][0]:.2f}, {C3[k][1]:.2f})", [CY, CK, CQ][k], w=280, h=76, size=38, tcol=INK)
                center_text(d, x0 + 150, y + 52, f"token {k + 1}", 22, GREY)
        col(60, "Original order", [0, 1, 2], "")
        if step >= 1:
            col(1000, "Swap tokens 1 and 2", [1, 0, 2], "")
        if step >= 2:
            caption_box(d, "Same output vectors, swapped like the inputs: permutation-equivariant.", 915, 1000, 32)
    return p

def p_clock(step):
    def p(d, im):
        def circ(cx, cy, r, speed, title, last_col=RED):
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=EDGE, width=4)
            center_text(d, cx, 255, title, 34, INK, True)
            pts = []
            for k in range(7):
                a = k * speed
                pts.append((cx + r * math.sin(a), cy - r * math.cos(a)))
            for k, (x, y) in enumerate(pts):
                c = last_col if k == 6 else (CYAN if k == 1 else TEAL)
                d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=BG, outline=c, width=4)
                center_text(d, x, y - 1, str(k), 26, c, True)
            arrow(d, (cx, cy), (pts[1][0] - (pts[1][0] - cx) * 0.12, pts[1][1] - (pts[1][1] - cy) * 0.12), CYAN, 5, 20)
        if step <= 2:
            circ(520, 580, 230, 1.0, "fast hand: angle = pos")
            center_text(d, 520, 880, "tip at 1: (0.84, 0.54)", 32, CYAN, True)
        if step >= 1 and step <= 2:
            center_text(d, 520, 925, "6 lands next to 0 (2 pi is about 6.28)", 32, RED, True)
        if step in (2,):
            circ(1400, 580, 230, 0.25, "slow hand: angle = pos / 4")
            center_text(d, 1400, 880, "0 and 6: far apart", 32, RED, True)
        if step >= 3:
            circ(520, 560, 200, 1.0, "fast hand")
            circ(1400, 560, 200, 0.25, "slow hand")
            box(d, (960 - 90, 470, 960 + 90, 650), "+", fill=BG, outline=BG, size=90, color=GREY, bold=True)
            caption_box(d, "PE(pos) = the tips of ALL the hands. PE(0) = (0, 1, 0, 1)   PE(6) = (-0.28, 0.96, 1.00, 0.07): clearly different.", 915, 1000, 32)
    return p

def p_block(step):
    def p(d, im):
        cx, w = 700, 560
        ys = {"in": 945, "att": 805, "an1": 675, "ff": 545, "an2": 415}
        d.rounded_rectangle([cx - w / 2 - 40, 330, cx + w / 2 + 40, 875], radius=26, outline=DIM, width=3)
        if step >= 1:
            tbox(d, (cx, ys["in"]), "Input = word embedding + positional encoding", CX, w=700, h=64, size=26)
        if step >= 2:
            arrow(d, (cx, ys["in"] - 34), (cx, ys["att"] + 38), GREY, 4, 14)
            tbox(d, (cx, ys["att"]), "Multi-Head Attention", CK, w=w, h=76, size=32)
        xr = cx + w / 2 + 70
        if step >= 3:
            arrow(d, (cx, ys["att"] - 40), (cx, ys["an1"] + 38), GREY, 4, 14)
            tbox(d, (cx, ys["an1"]), "Add & Norm", NAVY, w=w, h=76, size=32)
            d.line([(cx + 120, ys["in"] - 34), (cx + 120, ys["in"] - 62), (xr, ys["in"] - 62), (xr, ys["an1"])], fill=RED, width=5)
            arrow(d, (xr - 30, ys["an1"]), (cx + w / 2 + 4, ys["an1"]), RED, 5, 18)
            center_text(d, xr + 135, 770, "residual connection", 26, RED, True)
        if step >= 4:
            arrow(d, (cx, ys["an1"] - 40), (cx, ys["ff"] + 38), GREY, 4, 14)
            tbox(d, (cx, ys["ff"]), "Position-wise Feed Forward", CV, w=w, h=76, size=32)
        if step >= 5:
            arrow(d, (cx, ys["ff"] - 40), (cx, ys["an2"] + 38), GREY, 4, 14)
            tbox(d, (cx, ys["an2"]), "Add & Norm", NAVY, w=w, h=76, size=32)
            d.line([(cx + 120, ys["an1"] - 40), (cx + 120, ys["an1"] - 66), (xr, ys["an1"] - 66), (xr, ys["an2"])], fill=RED, width=5)
            arrow(d, (xr - 30, ys["an2"]), (cx + w / 2 + 4, ys["an2"]), RED, 5, 18)
            arrow(d, (cx, ys["an2"] - 40), (cx, 310), GREY, 5, 18)
            center_text(d, cx, 285, "output: one vector per token", 30, CY, True)
        notes = [(1, "1. Sum the positional encoding and the token embedding.", CX),
                 (2, "2. Self-attention over all tokens: the only place where tokens talk to each other.", CK),
                 (3, "3. Add a skip connection around attention (x + f(x), as in week 7). The figure also normalises (Norm).", NAVY),
                 (4, "4. A small 1-hidden-layer network on each token, same weights for every token.", CV),
                 (5, "5. Another skip connection (and Norm).", NAVY)]
        y = 250
        for k, tx, c in notes:
            if step >= k:
                col = c if step == k else GREY
                y = text_block(d, (1250, y), tx, 32, col, step == k, maxw=600) + 22
    return p

def cells(d, x0, y0, n, cs, allowed, fills=None, labels=None, lab_size=24, okcol=TEAL, noncol=DIM):
    """n x n grid of cells of size cs; allowed(i,j) -> bool; labels(i,j) -> text"""
    for i in range(n):
        for j in range(n):
            ok = allowed(i, j)
            r = [x0 + j * cs, y0 + i * cs, x0 + (j + 1) * cs - 4, y0 + (i + 1) * cs - 4]
            d.rounded_rectangle(r, radius=8, fill=(PALE_GR if ok else BG), outline=(okcol if ok else noncol), width=3 if ok else 2)
            if labels:
                t = labels(i, j)
                if t: center_text(d, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, t, lab_size, (INK if ok else GREY), ok)

# ======================================================================
# diagrams
# ======================================================================
def p_mat_form(step):
    def p(d, im):
        specs = [("X", "N x d", "one row per token", CX),
                 ("Q = X W_Q\nK = X W_K\nV = X W_V", "each N x d_k", "same X, three matrices", CK),
                 ("S = Q K^T / sqrt(d_k)", "N x N", "row i = scores of query i", CQ),
                 ("A = softmax of each row", "N x N", "each row adds to 1", PURPLE),
                 ("A V", "N x d_k", "row i = output of token i", CY)]
        xs = [200, 580, 960, 1340, 1720]
        for k, ((t, dim, sub, c), x) in enumerate(zip(specs, xs)):
            if step >= k:
                box(d, (x - 168, 250, x + 168, 470), "", fill=TINT.get(c, CARD), outline=c, width=4)
                center_text(d, x, 320, t, 30, c, True, maxw=330)
                center_text(d, x, 410, dim, 34, INK, True)
                center_text(d, x, 520, sub, 26, GREY, maxw=330)
                if k > 0: arrow(d, (x - 180, 360), (x - 192 + 12, 360), GREY, 4, 12) if False else None
        for k in range(1, 5):
            if step >= k:
                arrow(d, (xs[k - 1] + 178, 360), (xs[k] - 178, 360), GREY, 4, 14)
        if step >= 2:
            S = np.array([[1, 0, 1], [0, 1, 1], [1, 1, 2]])
            d.text((140, 600), "Check with the 3-token example (Q = K = X):", font=font(32, True), fill=INK)
            for i in range(3):
                for j in range(3):
                    box(d, (140 + j * 110, 660 + i * 80, 140 + j * 110 + 100, 660 + i * 80 + 70), str(S[i][j]), fill=PALE_PK, outline=CQ, size=36, color=INK, radius=10)
            text_block(d, (520, 665), "Entry (i, j) of Q K^T is the dot product of query i and key j: exactly the scores s_ij of the slide. One matrix product computes ALL N x N scores at once.", 32, INK, maxw=1250)
        if step >= 4:
            caption_box(d, "All together:  Attention(X) = softmax( Q K^T / sqrt(d_k) ) V      (the slide has the same thing without the 1/sqrt(d_k))", 915, 1000, 32)
    return p

def p_masks(step):
    def p(d, im):
        n, cs = 6, 74
        specs = [("Full (encoder): every token sees all", lambda i, j: True, 120),
                 ("Causal (GPT): token i sees j <= i", lambda i, j: j <= i, 700),
                 ("Window k = 1: |i - j| <= 1", lambda i, j: abs(i - j) <= 1, 1280)]
        for k, (ttl, f, x0) in enumerate(specs):
            if step >= k:
                center_text(d, x0 + n * cs / 2, 230, ttl, 28, INK, True, maxw=520)
                cells(d, x0, 290, n, cs, f, labels=lambda i, j, f=f: ("ok" if f(i, j) else "-inf"), lab_size=24)
                center_text(d, x0 + n * cs / 2, 290 + n * cs + 30, "rows = queries, columns = keys", 24, GREY)
        if step == 0:
            caption_box(d, "A mask is added to the scores QK^T BEFORE softmax. 'ok' = add 0, '-inf' = forbidden.", 915, 1000, 32)
        if step == 1:
            caption_box(d, "Causal mask: no peeking at the future. Needed when the model predicts the next word.", 915, 1000, 32)
        if step == 2:
            caption_box(d, "Window mask: only near neighbours interact (a cheaper, local attention).", 915, 1000, 32)
    return p

def p_causal(step, title=True):
    def p(d, im):
        cs = 120
        def mat(x0, y0, labfn, allowed, hdr, col=INK):
            center_text(d, x0 + 1.5 * cs, y0 - 40, hdr, 30, GREY, True, maxw=500)
            cells(d, x0, y0, 3, cs, allowed, labels=labfn, lab_size=34)
        mat(120, 300, lambda i, j: "z", lambda i, j: True, "scores QK^T: every entry z")
        if step >= 1:
            d.text((520, 450), "+", font=font(80, True), fill=GREY)
            mat(620, 300, lambda i, j: ("0" if j <= i else "-inf"), lambda i, j: j <= i, "causal mask")
        if step >= 2:
            d.text((1020, 450), "=", font=font(80, True), fill=GREY)
            mat(1120, 300, lambda i, j: ("z" if j <= i else "-inf"), lambda i, j: j <= i, "masked scores")
        if step >= 3:
            A = [["1", "0", "0"], ["1/2", "1/2", "0"], ["1/3", "1/3", "1/3"]]
            center_text(d, 780, 740, "after softmax of each row:", 32, CQ, True)
            for i in range(3):
                for j in range(3):
                    hit = i in (0, 2)
                    box(d, (620 + j * 130, 780 + i * 0 if False else 0, 0, 0), "") if False else None
            # compact result strip
            for i in range(3):
                rowtxt = f"row {i + 1}:   [ " + ",  ".join(A[i]) + " ]"
                col = ORANGE if i in (0, 2) else GREY
                d.text((560, 770 + i * 50), rowtxt, font=font(36, i in (0, 2)), fill=col)
            d.text((120, 770), "Exam asks rows 1 and 3.", font=font(30), fill=ORANGE)
    return p

def p_tf(step):
    def p(d, im):
        # training panel
        box(d, (100, 190, 1000, 860), "", fill=CARD, outline=TEAL, width=4)
        d.text((130, 210), "TRAINING (teacher forcing)", font=font(40, True), fill=TEAL)
        ins = ["The", "cat", "sat", "on"]
        tgt = ["cat", "sat", "on", "the"]
        for i in range(4):
            x = 230 + i * 190
            tbox(d, (x, 380), ins[i], CX, w=150, h=64, size=32)
            arrow(d, (x, 415), (x, 495), TEAL, 4, 14)
            tbox(d, (x, 530), tgt[i], CY, w=150, h=64, size=32)
        d.text((120, 305), "inputs (all known):", font=font(26), fill=GREY)
        d.text((120, 588), "predict the next word at EVERY position:", font=font(26), fill=GREY)
        text_block(d, (130, 660), "All true tokens are known, so we feed them all at once. The causal mask hides token t+1 onwards from position t. All the outputs and the loss: ONE matrix operation.", 32, INK, maxw=830)
        if step >= 1:
            box(d, (100, 880, 1000, 1000), "RNN: state t needs state t-1, so the steps must wait for each other.", fill=PALE_RE, outline=RED, size=32)
        if step >= 2:
            box(d, (1040, 190, 1820, 860), "", fill=CARD, outline=PINK, width=4)
            d.text((1070, 210), "INFERENCE (generating)", font=font(40, True), fill=PINK)
            words = ["The", "cat", "sat", "?"]
            for i in range(4):
                x = 1130 + i * 190
                tbox(d, (x, 420 + 0), words[i], (CQ if i == 3 else CX), w=140, h=64, size=32)
                if i < 3: arrow(d, (x + 72, 420), (x + 118, 420), PINK, 4, 12)
            d.line([(1130 + 3 * 190, 455), (1130 + 3 * 190, 540), (1130, 540), (1130, 455)], fill=PINK, width=3)
            center_text(d, 1430, 580, "the new word is fed back as input", 28, PINK, True)
            text_block(d, (1070, 650), "No true future exists. We must wait for token t before we can compute token t+1: sequential, like an RNN.", 32, INK, maxw=720)
    return p

def p_pe_counter(step):
    def p(d, im):
        # left panel: counter
        L, R, T, B = 120, 880, 260, 800
        box(d, (L - 20, 190, R + 20, 850), "", fill=CARD, outline=RED, width=4)
        d.text((L, 205), "counter: PE(pos) = pos", font=font(38, True), fill=RED)
        px = lambda p_: L + 40 + p_ / 40 * (R - L - 60)
        py = lambda v: B - 40 - v / 40 * (B - T - 90)
        d.line([(px(0), py(0)), (px(40), py(0))], fill=GREY, width=3)
        d.rectangle([px(0), T + 60, px(20), py(0)], fill=PALE_GR)
        d.line([(px(0), py(0)), (px(36), py(36))], fill=RED, width=5)
        d.text((px(2), T + 66), "seen in training (up to 20)", font=font(26), fill=TEAL)
        d.ellipse([px(35) - 13, py(35) - 13, px(35) + 13, py(35) + 13], fill=RED)
        center_text(d, px(35) - 100, py(35) + 4, "35: never seen", 26, RED, True)
        if step >= 1:
            box(d, (940, 190, 1820, 850), "", fill=CARD, outline=TEAL, width=4)
            d.text((970, 205), "sin / cos at several speeds", font=font(38, True), fill=TEAL)
            qx = lambda p_: 980 + p_ / 40 * 800
            qy = lambda v: 520 - v * 180
            d.line([(qx(0), qy(0)), (qx(40), qy(0))], fill=GREY, width=2)
            for yv in (-1, 1): d.line([(qx(0), qy(yv)), (qx(40), qy(yv))], fill=DIM, width=2)
            center_text(d, 950, qy(1), "1", 24, GREY); center_text(d, 950, qy(-1), "-1", 24, GREY)
            for sp, col in [(1.0, CYAN), (1 / 4, PINK), (1 / 12, ORANGE)]:
                pts = [(qx(t / 10), qy(math.sin(t / 10 * sp))) for t in range(0, 401)]
                d.line(pts, fill=col, width=4)
            d.rectangle([qx(0), 232 + 130, qx(20), 232 + 130], fill=None) if False else None
            d.ellipse([qx(35) - 12, qy(math.sin(35)) - 12, qx(35) + 12, qy(math.sin(35)) + 12], fill=CYAN)
            d.ellipse([qx(35) - 12, qy(math.sin(35 / 4)) - 12, qx(35) + 12, qy(math.sin(35 / 4)) + 12], fill=PINK)
            d.ellipse([qx(35) - 12, qy(math.sin(35 / 12)) - 12, qx(35) + 12, qy(math.sin(35 / 12)) + 12], fill=ORANGE)
            d.text((980, 740), "fast hand", font=font(26, True), fill=CYAN)
            d.text((1180, 740), "medium hand", font=font(26, True), fill=PINK)
            d.text((1440, 740), "slow hand", font=font(26, True), fill=ORANGE)
            d.text((970, 780), "At position 35 (new!) every value is still in [-1, 1].", font=font(28), fill=INK)
        if step >= 2:
            caption_box(d, "Counter: unbounded, new positions give out-of-range numbers.  Sin/cos: bounded, every position a pattern.", 915, 1000, 32)
    return p

def p_band(step):
    def p(d, im):
        n, cs = 8, 80
        x0, y0 = 250, 270
        center_text(d, x0 + n * cs / 2, 225, "keys j = 1 ... 8", 28, GREY, True)
        for j in range(n): center_text(d, x0 + j * cs + cs / 2 - 2, 250, str(j + 1), 22, GREY)
        for i in range(n): center_text(d, x0 - 30, y0 + i * cs + cs / 2 - 2, str(i + 1), 24, GREY)
        d.text((60, y0 + n * cs / 2 - 40), "queries\ni = 1..8", font=font(26, True), fill=GREY)
        if step == 0:
            cells(d, x0, y0, n, cs, lambda i, j: True, labels=lambda i, j: "v")
        else:
            k = 1 if step in (1, 2) else 2
            cells(d, x0, y0, n, cs, lambda i, j: abs(i - j) <= k, labels=lambda i, j: ("v" if abs(i - j) <= k else "0"), lab_size=26)
        if step == 0:
            card(d, (980, 270, 1830, 700), "Standard (global)", "Every query meets every key, so all 8 x 8 entries hold a value (v).\n\nThere are no zeros.", TEAL, 38, 34)
        if step == 1:
            card(d, (980, 270, 1830, 700), "Windowed, k = 1", "Only |i - j| <= 1 holds a value: the diagonal plus one stripe on each side.\n\nEverything else is zero.", ORANGE, 38, 34)
        if step == 2:
            card(d, (980, 270, 1830, 700), "A band matrix", "Width of the band: 2k + 1 = 3 entries per row (k to the left, k to the right, and the diagonal itself).\n\nRows near the corners have fewer.", ORANGE, 38, 34)
        if step == 3:
            card(d, (980, 270, 1830, 700), "Windowed, k = 2", "For k = 2 the band is wider: 2k + 1 = 5.\n\n'Zero' means masked: the score is set to -inf before softmax, so the weight is exactly 0.", ORANGE, 38, 34)
    return p

def p_receptive(step):
    xs = [470 + 200 * j for j in range(5)]
    ys = [880, 730, 580, 430, 280]
    def p(d, im):
        nl = max(step, 1)
        for l in range(0, nl + 1):
            for j in range(5):
                c = GREY
                fillc = CARD
                if step == 0 and l == 1 and j == 0: c, fillc = CYAN, PALE_TE
                if step == 0 and l == 0 and j in (0, 1): c, fillc = CYAN, PALE_TE
                if step >= 1:
                    # does node (layer l, token j) carry information of x5 ?
                    if j >= 4 - l: c, fillc = PINK, PALE_PK
                    if l == 4 and j == 0: c, fillc = ORANGE, PALE_OR
                if l >= 1:
                    for jj in (j - 1, j, j + 1):
                        if 0 <= jj < 5:
                            d.line([(xs[j], ys[l] + 28), (xs[jj], ys[l - 1] - 28)], fill=DIM, width=2)
                d.ellipse([xs[j] - 30, ys[l] - 30, xs[j] + 30, ys[l] + 30], fill=fillc, outline=c, width=4)
                center_text(d, xs[j], ys[l], f"x{j + 1}", 26, (INK if c != GREY else GREY), True)
            center_text(d, 230, ys[l], "input" if l == 0 else f"layer {l}", 30, GREY, True)
        if step == 0:
            card(d, (1500, 270, 1860, 700), "k = 1", "In layer 1, token 1 attends only to tokens 1 and 2. Token 5 is not in its window: NO.", CYAN, 34, 30)
        if step >= 1:
            msg = {1: "Layer 1: x4 now contains information of x5.", 2: "Layer 2: x3 gets it (through x4).", 3: "Layer 3: x2 gets it.", 4: "Layer 4: x1 gets it. Answer: 4 layers."}[step]
            card(d, (1500, 270, 1860, 640), f"After layer {step}", msg, PINK, 34, 30)
    return p

def p_girl(step):
    words = "The girl who lived in the big yellow house across the street was happy".split()
    def p(d, im):
        f = font(30, True)
        ws = [d.textlength(w, font=f) + 28 for w in words]
        gap = 8
        total = sum(ws) + gap * (len(ws) - 1)
        x = (W - total) / 2
        pos = []
        for w, wd in zip(words, ws):
            pos.append((x, x + wd))
            x += wd + gap
        for k, (w, (a, b)) in enumerate(zip(words, pos)):
            col = EDGE
            if w == "girl": col = CYAN
            if w == "was": col = PINK
            if step >= 1 and w == "street": col = GREEN
            box(d, (a, 420, b, 490), w, fill=(TINT.get(col, CARD)), outline=col, size=30, color=INK, bold=(col != EDGE), radius=12)
        gi, wi, si = words.index("girl"), words.index("was"), words.index("street")
        if step >= 1:
            a, b = pos[si][0], pos[wi][1]
            d.line([(a, 520), (a, 545), (b, 545), (b, 520)], fill=GREEN, width=6)
            center_text(d, (a + b) / 2, 585, "window k = 1: \"was\" sees only itself and \"street\"", 30, GREEN, True)
        if step >= 2:
            ga, gb = pos[gi]
            cx_, cy_ = (ga + gb) / 2, 390
            wx = (pos[wi][0] + pos[wi][1]) / 2
            d.line([(wx, 410), (wx, 340), (cx_, 340), (cx_, 410)], fill=RED, width=5)
            d.line([(wx - 28, 360), (wx + 28, 320)], fill=RED, width=7)
            d.line([(wx - 28, 320), (wx + 28, 360)], fill=RED, width=7)
            center_text(d, (cx_ + wx) / 2, 290, "\"was\" needs \"girl\" (singular), but never sees it", 30, RED, True)
        if step == 0:
            text_block(d, (160, 620), "To choose between \"was\" and \"were\" the model must remember the subject \"girl\", ten words earlier.", 38, INK, maxw=1600)
        if step >= 2:
            text_block(d, (160, 650), "The nearest word, \"street\", is a singular noun too, but in other sentences the near noun is plural (\"the girls who live across the streets ...\"). A model with a one-word memory is likely to pick the wrong verb.", 34, INK, maxw=1600)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      ("Welcome back. This is lecture eight, video nineteen b: "
      "self-attention, positional encoding and the transformer, the idea behind ChatGPT, in the lecturer's Moed A and Moed B. "
      "First we teach everything on the slides, with small numbers you can follow by hand. "
      "Then we add the ideas the exams use that the slides do not show, and solve the lecturer's three transformer questions."),
      chapter="Welcome", pause=1.0),
]

SCENES += [
    S(custom("In the last video: RNNs", p_seq_vs_att(0)),
      "Last video: recurrent neural networks. An RNN reads a sentence one word at a time and keeps a state, a vector that summarizes everything read so far."),
]

SCENES += [
    S(custom("In the last video: RNNs", p_seq_vs_att(1)),
      ("It has two problems. It is sequential: state three waits for state two, so we cannot use many processors at once. "
      "And by the word it, the word Jack is a faint trace: far context is forgotten.")),
]

SCENES += [
    S(custom("The new idea: attention", p_seq_vs_att(2)),
      ("Attention fixes both. Do not walk along the sentence: let every word look at every other word directly, all at once. "
      "From it to Jack is one step, as short as from it to ball.")),
]

SCENES += [
    S(custom("The new idea: attention", p_seq_vs_att(3)),
      "So how can a word decide which other words to look at? And since everyone looks at everyone at once, how does the model still know the order?"),
]

SCENES += [
    S(bullets("Today's question", [
        "In the sentence \"Jack has a ball ... it\", the word \"it\" needs \"ball\" or \"Jack\", not \"has\".",
        "Can the network learn WHICH words to look at, depending on the sentence?",
        "And if every word sees every word at once, how does it know the word order?",
        "  Answer: queries, keys and values for the first; positional encoding for the second."]),
      ("Today's question. In Jack has a ball, and later the word it: can a network learn to look at ball or Jack, not at has, depending on the sentence? "
      "Answer one: queries, keys and values. And if every word sees every word, who came first? Answer two: positional encoding.")),
]

SCENES += [
    S(custom("Where we are", p_where(3)),
      ("Where are we? The deep stage. "
      "Convolution on text sees only nearby words; RNNs keep one state updated word by word; now self-attention, where every word sees every word. "
      "This video covers slides thirty-nine to fifty-three, then the exam questions.")),
]

SCENES += [
    S(bullets("What you need first (1/3): tokens and vectors", [
        "A sentence is cut into tokens (words or word pieces). Each token gets an id.",
        "The embedding layer turns each id into a vector x_i, for example (1, 0). It is a lookup in a table of vectors.",
        "The dot product of two vectors multiplies matching numbers and adds them: (1, 2) . (3, 4) = 3 + 8 = 11.",
        "A big dot product means the two vectors point the same way: they are similar."]),
      ("What we need first. Tokens and vectors: "
      "a sentence is cut into tokens, each token has an id, and the embedding layer looks up its vector, called x sub i. Then the dot product: "
      "multiply matching numbers and add. One two dot three four is three plus eight, eleven. "
      "Vectors pointing the same way have a big dot product, so it is a similarity score.")),
]

SCENES += derivation_steps("What you need first (2/3): softmax turns scores into weights", [
    (r"\mathrm{softmax}(s)_j=\frac{e^{s_j}}{\sum_{k}e^{s_k}}", "exponentiate every score, then divide by the total",
     ("Softmax turns any list of scores into weights. "
      "Raise e to the power of each score, so every number is positive; then divide by the total, so they add up to one.")),
    (r"s=(2,\,1,\,0):\quad e^{s}=(7.39,\ 2.72,\ 1),\ \ \mathrm{sum}=11.11", "step 1: exponentiate; the sum of the three is 11.11",
     "An example. Scores two, one and zero. E to the power two is seven point three nine, e to the one is two point seven two, e to the zero is one. The total is eleven point one one."),
    (r"\mathrm{softmax}(s)=(0.67,\ 0.24,\ 0.09)", "step 2: divide each by 11.11; all positive, they add to 1",
     ("Divide each by eleven point one one: zero point six seven, zero point two four, zero point zero nine. "
      "All positive, adding to one, the biggest score gets the biggest weight. If all scores are equal, all weights are equal: "
      "three equal scores give one third each. An exam question uses this.")),
], legend=[(r"s_j", "score number j"), (r"e", "2.718..., Euler's number"), (r"\sum_k", "sum over all the scores")], size=62)

SCENES += [
    S(bullets("What you need first (3/3): weighted average, skip connection", [
        "Weighted average: weights that add to 1, times values, summed. Weights (0.5, 0.3, 0.2) on values 10, 20, 30: 5 + 6 + 6 = 17.",
        "Slide 14-15 idea: averaging the neighbours with FIXED weights. It is not enough: the weights cannot depend on the sentence.",
        "Skip connection (week 7): output = x + f(x). The input is added back to what a layer computed, so information and gradients can pass.",
        "A network with one hidden layer: matrix, non-linearity, matrix."]),
      ("Third, a weighted average: weights that add to one, times values, summed. "
      "Weights zero point five, zero point three, zero point two on values ten, twenty, thirty give five plus six plus six, seventeen. "
      "Earlier we averaged neighbors with fixed weights, and slide fifteen said that is not enough, since the weights cannot depend on the sentence. "
      "Attention fixes that. Fourth, the skip connection from week seven: x plus f of x. Last, a network with one hidden layer: matrix, non-linearity, matrix.")),
]

SCENES += [
    S(slide_image(L8, 40, "The lecture's picture: friends shouting. Each shout has a topic (key) and a content (value).", "Slide 40: the intuition"),
      ("The lecture's picture: friends shouting to each other. Each shout has a content, its value, and a topic, its key. "
      "I am only interested in sport, so my query is sport. I browse the keys, keep the shouts whose key is sport, and average their values. "
      "Let's build it slowly."),
      chapter="Attention step by step"),
]

SCENES += [
    S(custom("Friends shouting", p_friends(0)),
      ("Four friends in a room. Ann: topic sport, content our team won. Ben: topic food, content pasta tonight. Cy: sport again, match at eight. Dee: "
      "music, new album. A shout's topic is its key, its content its value.")),
]

SCENES += [
    S(custom("Friends shouting", p_friends(1)),
      "Now me. I am only interested in sport. What I am looking for is called my query. My query is sport."),
]

SCENES += [
    S(custom("Friends shouting", p_friends(2)),
      "The hard version: I compare my query with every key. Ann and Cy match, Ben and Dee do not. I keep the matching shouts, and ignore the others."),
]

SCENES += [
    S(custom("Friends shouting", p_friends(3)),
      ("I average the values of the shouts I kept: a mixture of our team won and match at eight. That is my personal summary of the room. "
      "In a network, it is the new vector for my token: its context.")),
]

SCENES += [
    S(custom("Friends shouting", p_friends(4)),
      ("The soft version is what the network really does. Every shout gets a weight between zero and one, adding up to one. "
      "Ann and Cy, whose topic matches, get zero point four five each; Ben and Dee still get zero point zero five. This is exactly the job of softmax.")),
]

SCENES += [
    S(custom("Queries, keys and values", p_qkv(0)),
      ("Now in math. Self-attention is an adaptive context mechanism: the context a token gets depends on the sentence. Start from the token's vector x sub i. "
      "Each token plays three roles, so we make three vectors from it.")),
]

SCENES += [
    S(custom("Queries, keys and values", p_qkv(1)),
      "Multiply x by a weight matrix W K, and we get the key, k sub i: the topic that this token advertises to the others."),
]

SCENES += [
    S(custom("Queries, keys and values", p_qkv(2)),
      "Multiply the same x by a different matrix, W Q, and we get the query, q sub i: what this token is looking for in the other tokens."),
]

SCENES += [
    S(custom("Queries, keys and values", p_qkv(3)),
      "And with a third matrix, W V, we get the value, v sub i: the content that this token sends to whoever pays attention to it."),
]

SCENES += [
    S(custom("Queries, keys and values", p_qkv(4)),
      ("The three matrices are learned in training. Self means that queries, keys and values all come from the same sentence. "
      "For example, the query of it can learn to match the key of ball.")),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(0)),
      "Now the lecture's figure, which was built step by step over five slides. We take a three-token example. At the bottom, the three token vectors, X one, X two and X three."),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(1)),
      "Each token goes through the matrix W K, giving the keys K one, K two and K three."),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(2)),
      "We now focus on token one. It goes through W Q, and gives the query Q one."),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(3)),
      "Query one meets every key. Each meeting gives a score: E one one for key one, E one two for key two, E one three for key three. These are dot products."),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(4)),
      "The three scores go through softmax, and become the attention weights, A one one, A one two and A one three. Positive numbers that add up to one."),
]

SCENES += [
    S(custom("Building the attention figure", p_att_fig(5)),
      ("Finally, each token also goes through W V, giving its value. Each value is multiplied by its attention weight, and the results are added: "
      "that is the output for token one, Y one. Tokens two and three do the same with their own queries.")),
]

SCENES += [
    S(slide_image(L8, 44, "All three queries: a 3 by 3 block of scores E, a 3 by 3 block of weights A, outputs Y1, Y2, Y3.", "Slide 44: all three queries"),
      ("The final slide of the build-up, for all three tokens: "
      "three queries, so a three by three block of scores E, a three by three block of attention weights A, and three outputs. "
      "In this figure each column belongs to one query, and the rows run over the keys. Next we put numbers into it.")),
]

_rec = derivation_steps("The attention recipe (slide 45)", [
    (r"s_{ij}=\mathbf{q}_i\cdot\mathbf{k}_j,\qquad j=1,\dots,N", "step 1, scores: the query of token i against the key of every token j",
     ("Slide forty-five gives the recipe in three lines. For token i, step one, the score: "
      "the dot product of its query with the key of every token j, from one to N, the number of tokens. A big score means this key matches my query.")),
    (r"\mathbf{a}_i=\mathrm{softmax}\,(s_{i1},\dots,s_{iN})", "step 2, weights: softmax of token i's scores",
     "Step two: the attention weights. Apply softmax to the N scores of token i. We get N weights, all positive, adding up to one."),
    (r"\mathbf{c}_i=\sum_{j=1}^{N}a_{ij}\,\mathbf{v}_j", "step 3, output: the average of all values, weighted by the attention",
     ("Step three: the output. Multiply each value v sub j by its weight a sub i j and add. "
      "The result, c sub i, is the new vector of token i, with context from the whole sentence. Important for the exam: "
      "this recipe, scores, softmax, weighted sum, is used in the lecturer's Moed A question nine and Moed B question nine. Learn it by heart.")),
], legend=[(r"N", "number of tokens"), (r"\mathbf{q}_i", "query of token i"), (r"\mathbf{k}_j", "key of token j"), (r"s_{ij}", "score of i on j"),
           (r"a_{ij}", "attention weight"), (r"\mathbf{v}_j", "value of token j"), (r"\mathbf{c}_i", "output for token i")], size=60,
   exam="scores, softmax, weighted sum (A-Q9b, B-Q9a)")
SCENES += _rec

SCENES += [
    S(bullets("What the recipe gives us (1/2)", [
        "Weights are positive and add up to 1: c_i is a weighted average of the values.",
        "The weights depend on the data (queries and keys), unlike a fixed window or a fixed average. This fixes slide 15."]),
      ("What does the recipe give us? First, the weights are positive and add up to one, so each output is a weighted average of the values. "
      "Second, the weights come from the data, so each sentence gets its own averaging. A fixed window could not.")),
]

SCENES += [
    S(bullets("What the recipe gives us (2/2)", [
        "Every token sees every token in ONE step: no forgetting of far words, and all tokens can be computed in parallel.",
        "Cost: N queries times N keys gives an N by N matrix of scores: about N squared times d work."]),
      ("Third, every token sees every token in one step, so nothing far is forgotten, and all tokens are computed at once, unlike an RNN. The price: "
      "N queries times N keys is an N by N matrix, so the work grows like N squared times d, where d is the vector size. "
      "The slide does not write this cost out, but we use it in the exam workshop.")),
]

SCENES += [
    S(custom("Worked example: the three tokens", p_ex_table(0)),
      ("Now let's compute attention by hand. This worked example is our own, not on the slides, but every step is the slide forty-five recipe. "
      "Three tokens with two numbers each, so d is two: token one is one zero, token two zero one, token three one one.")),
]

SCENES += [
    S(custom("Worked example: the three tokens", p_ex_table(1)),
      "To keep the arithmetic simple, we choose W Q and W K to be the identity matrix, which copies the vector. So the query and the key of each token are the token itself."),
]

SCENES += [
    S(custom("Worked example: the three tokens", p_ex_table(2)),
      "And W V is the diagonal matrix with one and two. It keeps the first number, and doubles the second. So the values are one zero, zero two, and one two. Now, token one."),
]

SCENES += derivation_steps("Worked example: attention for token 1", [
    (r"s_{1j}:\ \ (1,0)\!\cdot\!(1,0)=1,\ \ (1,0)\!\cdot\!(0,1)=0,\ \ (1,0)\!\cdot\!(1,1)=1", "step 1, scores of query 1 against the three keys: (1, 0, 1)",
     "Step one, the scores. The query of token one is one zero. Against key one, one zero: one times one plus zero times zero, equals one. Against key two, zero one: zero. Against key three, one one: one. So the scores are one, zero, one."),
    (r"e^{s}=(e^{1},\,e^{0},\,e^{1})=(2.718,\ 1,\ 2.718),\qquad \mathrm{sum}=6.437", "softmax, part 1: exponentiate, then add",
     "Step two, softmax. Exponentiate: e to the one is two point seven one eight, e to the zero is one, e to the one again is two point seven one eight. The sum is six point four three seven."),
    (r"\mathbf{a}_1=\left(\frac{2.718}{6.437},\ \frac{1}{6.437},\ \frac{2.718}{6.437}\right)=(0.422,\ 0.155,\ 0.422)", "softmax, part 2: divide by the sum; the weights add to 1",
     "Divide by the sum: zero point four two two, zero point one five five, zero point four two two. They add up to one. Token one pays equal attention to itself and to token three, and less to token two."),
    (r"\mathbf{c}_1=0.422\,(1,0)+0.155\,(0,2)+0.422\,(1,2)=(0.845,\ 1.155)", "step 3: weight the values and add",
     ("Step three, the weighted sum of the values: "
      "zero point four two two times one zero, plus zero point one five five times zero two, plus zero point four two two times one two. First coordinate: "
      "zero point four two two plus zero plus zero point four two two is zero point eight four five. Second: "
      "zero plus zero point three one plus zero point eight four five is one point one five five. "
      "So token one's new vector is zero point eight four five, one point one five five.")),
], size=48, exam="by-hand attention (A-Q9b)")

SCENES += [
    S(custom("Worked example: all three tokens", p_ex_all(0)),
      ("Same for all three tokens. The scores form a three by three matrix S: row i holds the scores of query i against keys one, two, three. "
      "Row one is the one we computed. Row three has the biggest numbers, because token three, one one, matches itself best: one one dot one one is two.")),
]

SCENES += [
    S(custom("Worked example: all three tokens", p_ex_all(1)),
      ("Softmax on every row separately. Row one: zero point four two, zero point one six, zero point four two. "
      "Row two is similar, with the large weights on tokens two and three. Row three: "
      "zero point two one, zero point two one, and zero point five eight on itself. Each row adds up to one.")),
]

SCENES += [
    S(custom("Worked example: all three tokens", p_ex_all(2)),
      ("And the outputs: each is the weighted average of the three values using its own row. "
      "The three outputs differ, because each token looks at the sentence differently. "
      "A fixed average from slide fifteen would give every token the same context. This is the adaptive context the lecture promised.")),
]

SCENES += pause_question(
    "For one query, the scores against three keys are 0, 0, 0. The three values are (1, 0), (0, 2), (1, 2). What does attention output?",
    ["The first value, (1, 0)", "The average of the three values, (2/3, 4/3)", "Zero", "The largest value, (1, 2)"], 1,
    "Equal scores give equal weights, 1/3 each. Output = (1/3)(1,0) + (1/3)(0,2) + (1/3)(1,2) = (2/3, 4/3).",
    "Pause and think. A query has score zero against all three keys. The values are one zero, zero two, and one two. What does attention output?",
    ("The answer is B. Three equal scores give three equal weights, one third each, since the exponentials are all one. "
      "The output is the plain average of the values: a third of one zero, plus a third of zero two, plus a third of one two, equals two thirds, four thirds. "
      "The same trick as the exam question below."))

SCENES += [
    S(custom("Multi-head attention", p_multihead(0)),
      ("One problem. With one set of matrices, two tokens get only one attention number. But a token may care about sports and science at once. "
      "Slide forty-six's solution: "
      "several attention layers in parallel, called heads, each with its own W K, W Q and W V, so each learns its own kind of relevance. "
      "Head one might look for sport."),
      chapter="Multi-head and order"),
]

SCENES += [
    S(custom("Multi-head attention", p_multihead(1)),
      "Head two might look for science. And so on, up to H heads. All of them read the same tokens."),
]

SCENES += [
    S(custom("Multi-head attention", p_multihead(2)),
      ("Every head produces its own output for token i. We stack them one after another, called concatenation, into a long vector g sub i. "
      "If each head has vectors of size d h, g has H times d h numbers: four heads of size two give a vector of eight numbers.")),
]

SCENES += [
    S(custom("Multi-head attention", p_multihead(3)),
      "A linear layer, W multi, then reduces the long vector back to the original size, and gives the output c sub i. So multi-head attention is just several attention layers side by side, with a final mixing layer."),
]

SCENES += [
    S(slide_image(L8, 46, "The original figure (d2l.ai): per-head FC boxes, one Attention block per head, Concat, then a final FC.", "Slide 46: the lecture's figure"),
      ("The lecture's figure. At the bottom, queries, keys and values each pass through a fully connected box, our weight matrix, separately for every head. "
      "Each head is an attention block. All heads go into one concat box, and a last fully connected box on top is W multi.")),
]

SCENES += [
    S(custom("Attention does not see order", p_order(0)),
      ("Now the second question: order. Two sentences. Bob met Jack, he has a ball. Jack met Bob, he has a ball. "
      "In the first, Bob is the first word; in the second, Jack is first and Bob third. A human knows these mean different things.")),
]

SCENES += [
    S(custom("Attention does not see order", p_order(1)),
      ("But look at the score between Bob and ball: the query of Bob dot the key of ball. "
      "It depends only on those two vectors, which are the same in both sentences, so the score is exactly the same.")),
]

SCENES += [
    S(custom("Attention does not see order", p_order(2)),
      ("The score never asks where the words are, so attention treats a sentence like a bag of words. Convolution from week seven is the opposite: "
      "its window gives relative position. We must put position into the vectors."),
      exam="why attention ignores order (B-Q9a)"),
]

SCENES += [
    S(custom("Showing it with numbers", p_perm(0)),
      ("Let's see this with our numbers, another check of our own. On the left, the outputs we computed: "
      "token one gives zero point eight four, one point one six; token two, zero point five eight, one point six nine; token three, zero point seven nine, one point five eight.")),
]

SCENES += [
    S(custom("Showing it with numbers", p_perm(1)),
      ("Now swap the first two tokens: the input is zero one, one zero, one one. Same attention, same matrices. "
      "Out come zero point five eight, one point six nine, then zero point eight four, one point one six, then zero point seven nine, one point five eight.")),
]

SCENES += [
    S(custom("Showing it with numbers", p_perm(2)),
      ("The same three output vectors appear, only swapped, exactly as the input tokens were. No vector changed. The precise name is permutation-equivariant: "
      "permute the inputs, and the outputs are permuted the same way. The slide says order invariant, which is loose: "
      "truly invariant would mean the output does not change at all, for example a sum of all outputs. Important for the exam: "
      "The lecturer's Moed B question nine asks you to explain this mathematically. We prove it later in this video."),
      exam="permutation-equivariance (B-Q9a)"),
]

_nv = derivation_steps("A naive idea: add the position number", [
    (r"\mathrm{Bob}:\ \ \mathbf{e}=(1,0)", "the embedding of the word Bob",
     "So how do we tell the model the position? The first idea on slide forty-eight: just add the position number. Say the word Bob has the embedding one zero."),
    (r"\mathrm{Bob\ met\ Jack}:\ \ (1,0)+1\cdot(1,1)=(2,\,1)", "position 1: add 1 to every coordinate",
     "In Bob met Jack, Bob is at position one. Add one to every coordinate: one zero plus one one gives two one."),
    (r"\mathrm{Jack\ met\ Bob}:\ \ (1,0)+3\cdot(1,1)=(4,\,3)", "position 3: add 3 to every coordinate",
     "In Jack met Bob, Bob is at position three: one zero plus three three gives four three. Two different vectors for the same word, so the order is visible. It works, but only at first sight."),
    (r"\mathrm{position}\ 500:\ \ (1,0)+500\cdot(1,1)=(501,\,500)", "the word is lost under the big position number",
     "At position five hundred, the vector becomes five hundred one, five hundred. The numbers are huge, and the word itself, one zero, is lost. "
     "What we want is small numbers, and a new pattern at every position."),
], size=68)
_nv[0].chapter = "Positional encoding"
SCENES += _nv

SCENES += [
    S(custom("Positional encoding: clock hands", p_clock(0)),
      ("The fix is the clock-hands idea of slide forty-nine. Picture a hand that turns one step per position. "
      "The tip of the hand at position pos is the point sine of pos, cosine of pos, with the angle in radians. "
      "On a circle the numbers always stay between minus one and one: they never explode. "
      "At position one the tip is at zero point eight four, zero point five four."),
      exam="why sin and cos, not a counter (B-Q9b)"),
]

SCENES += [
    S(custom("Positional encoding: clock hands", p_clock(1)),
      ("But a circle has a problem. After about six positions the hand is back at the start, since a full turn is two pi, about six point two eight radians. "
      "Position six lands next to position zero, and the model could confuse them."),
      exam="why sin and cos, not a counter (B-Q9b)"),
]

SCENES += [
    S(custom("Positional encoding: clock hands", p_clock(2)),
      "The cure is a second, slower hand. Here the angle is pos divided by four. Now positions zero to six only cover a part of the circle, and zero and six are far apart.",
      exam="why sin and cos, not a counter (B-Q9b)"),
]

SCENES += [
    S(custom("Positional encoding: clock hands", p_clock(3)),
      ("The positional encoding, PE of pos, is the tips of all the hands together, like seconds, minutes and hours. "
      "The fast hand separates neighbors, the slow hand far positions. "
      "With two hands, PE of zero is zero one zero one, and PE of six is minus zero point two eight, zero point nine six, one, zero point zero seven: "
      "clearly different. Important for the exam: The lecturer's Moed B asks why sines and cosines at several speeds, and not a counter. Two reasons: "
      "bounded, and every position gets its own pattern. Full answer later in this video."),
      exam="why sin and cos, not a counter (B-Q9b)"),
]

SCENES += [
    S(slide_image(L8, 49, "Left: fast hand, angle = pos; 6 lands next to 0. Right: slow hand, angle = pos / 4; 0 and 6 are far apart.", "Slide 49: the lecture's clock hands"),
      ("The lecture's two pictures. Left, the fast hand: points zero to five go around the circle, and six, in red, lands next to zero. Right, the slow hand: "
      "the same points bunched in a quarter circle, with zero and six, in red, far apart. The speed pos over four is only an example. "
      "Real models use many speeds; the formula comes later in this video.")),
]

SCENES += derivation_steps("Worked example: the position of a token (slide 50)", [
    (r"PE(\mathrm{pos})=(\sin\mathrm{pos},\ \cos\mathrm{pos}):\quad PE(1)=(0.84,\ 0.54)", "angle in radians: sin 1 = 0.84, cos 1 = 0.54",
     ("Slide fifty uses one hand. PE of pos is sine pos, cosine pos. At position one: "
      "sine of one is zero point eight four, cosine of one is zero point five four. The angle is in radians, so put your calculator in radian mode.")),
    (r"PE(2)=(0.91,\ -0.42),\qquad PE(3)=(0.14,\ -0.99)", "the table of the slide: positions 2 and 3",
     "Position two: zero point nine one, minus zero point four two. Position three: zero point one four, minus zero point nine nine. The vector of every position has the same size as the embedding, two numbers, so we can add them."),
    (r"\mathrm{Bob\ met\ Jack}:\ \mathbf{x}=(1,0)+(0.84,0.54)=(1.84,\ 0.54)", "Bob at position 1: embedding plus PE(1)",
     "The model input is the embedding plus the positional encoding. Bob met Jack: Bob has the embedding one zero, at position one. One zero plus zero point eight four, zero point five four, gives one point eight four, zero point five four."),
    (r"\mathrm{Jack\ met\ Bob}:\ \mathbf{x}=(1,0)+(0.14,-0.99)=(1.14,\ -0.99)", "Bob at position 3: embedding plus PE(3)",
     ("Jack met Bob: Bob is at position three. "
      "One zero plus zero point one four, minus zero point nine nine, gives one point one four, minus zero point nine nine. "
      "The same word now has a different vector, so attention can finally see the order, and the numbers stay small.")),
], size=50, exam="PE(pos) = (sin pos, cos pos) (B-Q9b)")

SCENES += pause_question(
    "Using PE(pos) = (sin pos, cos pos) with PE(2) = (0.91, -0.42): Bob has embedding (1, 0) and is at position 2. What is his input vector?",
    ["(2, 1)", "(1.91, -0.42)", "(1.84, 0.54)", "(1.14, -0.99)"], 1,
    "x = e + PE(2) = (1, 0) + (0.91, -0.42) = (1.91, -0.42).",
    "Pause and think. Bob has the embedding one zero and is at position two. The positional encoding at position two is zero point nine one, minus zero point four two. What is his input vector?",
    "The answer is B. Add the two vectors: one plus zero point nine one is one point nine one, and zero plus minus zero point four two is minus zero point four two. Answer A is the naive idea of adding the position number. "
    "C belongs to position one, and D to position three.")

SCENES += [
    S(slide_image(L8, 51, "Slide 51: the encoder block in the lecture's figure, with the residual connections in red.", "Slide 51: the transformer block"),
      ("We have all the pieces for the transformer block of slide fifty-one, an encoder block. From the bottom: "
      "the inputs, word embedding plus positional encoding; multi-head attention; an Add and Norm box; a position-wise feed forward network; and another Add and Norm. "
      "The two red lines are the residual, or skip, connections. Let's build it step by step."),
      chapter="The transformer block"),
]

SCENES += [
    S(custom("The transformer block", p_block(1)),
      "Step one: add the positional encoding to the token embeddings. This is the input of the block, one vector per token."),
]

SCENES += [
    S(custom("The transformer block", p_block(2)),
      "Step two: multi-head self-attention over all the tokens. The queries, the keys and the values all come from the same input. This is the only place where tokens exchange information."),
]

SCENES += [
    S(custom("The transformer block", p_block(3)),
      ("Step three: a skip connection. The input of the attention is added back to its output, x plus f of x, as in week seven, which helps deep stacks train. "
      "The figure's box says Add and Norm: it also normalizes. The slide text only mentions the skip connection; normalization comes in a later lecture.")),
]

SCENES += [
    S(custom("The transformer block", p_block(4)),
      "Step four: a network with one hidden layer, applied to each token separately. The same small network, with the same weights, for every token, which is why the figure calls it position-wise feed forward. Tokens do not talk to each other here."),
]

SCENES += [
    S(custom("The transformer block", p_block(5)),
      "Step five: another skip connection, with its Add and Norm. The output is again one vector per token, the same size as the input. That is why blocks can be stacked: real transformers pass the sentence through many such blocks, one after another."),
]

SCENES += [
    S(bullets("So what can we do with transformers? (slide 52)", [
        "Very powerful architectures.",
        "They work on text, images, audio, video and more.",
        "They power ChatGPT and Sora (video generation).",
        "  We will learn generative models in a few weeks."]),
      ("Slide fifty-two asks: what can we do with transformers? They are very powerful architectures and work on text, images, audio, video and more. "
      "They are the engine of ChatGPT, and of Sora, the video generator. "
      "The lecturer says we learn generative models in a few weeks; for now we only need the block.")),
]

SCENES += [
    S(bullets("What you should be able to do (slide 53)", [
        "Turn a sentence into vectors: ids, one-hot, lookup.   (video 19a)",
        "Say why a fixed weighted average is not enough.   (video 19a)",
        "Run the RNN state update for a few tokens; say why RNN training explodes or vanishes.   (video 19a)",
        "Compute attention for one token.   (this video)",
        "Say why attention needs positions, and add them.   (this video)",
        "List the parts of a transformer block.   (this video)"]),
      ("Slide fifty-three lists what you should be able to do. The first three are from video nineteen a: "
      "turn a sentence into vectors, say why a fixed average is not enough, and explain why RNN training explodes or vanishes. From this video: "
      "compute attention for one token, as with weights zero point four two, zero point one six, zero point four two; say why attention needs positions and add them, like clock hands; and list the parts of a transformer block.")),
]

SCENES += [
    S(bullets("Not on the slides yet, but the lecturer's exams ask it", [
        "1. Matrix form of attention and the 1 / sqrt(d_k) scaling.",
        "2. The mask: add minus infinity to forbidden scores before softmax (causal mask, window mask).",
        "3. Teacher forcing: why transformers train in parallel but generate one word at a time.",
        "4. Sinusoidal encoding at many frequencies, and why it beats a counter."]),
      ("Now the second half. The exams need four ideas that the slides do not show. One: the matrix form of attention, with a scaling factor. Two: "
      "masks, which add minus infinity to forbidden scores before the softmax. Three: "
      "teacher forcing, which explains why transformers train in parallel but generate one word at a time. Four: the sinusoidal encoding at many frequencies. "
      "Then the lecturer's three questions: Moed A six, Moed A nine, Moed B nine."),
      chapter="Not on the slides yet"),
]

SCENES += [
    S(custom("Matrix form of attention", p_mat_form(1)),
      ("Idea one. Stack the N token vectors as the rows of a matrix X, N by d. "
      "Multiply by three weight matrices to get Q, K and V, each with one row per token: all the queries, keys and values at once.")),
]

SCENES += [
    S(custom("Matrix form of attention", p_mat_form(2)),
      ("Q times K transposed is an N by N matrix. Its entry in row i, column j is the dot product of query i with key j: exactly the scores of the slide. "
      "In our three-token example it is the matrix one zero one, zero one one, one one two. One product, all the scores.")),
]

SCENES += [
    S(custom("Matrix form of attention", p_mat_form(4)),
      ("Softmax on each row, then times V, gives the outputs, one row per token. The official formula: "
      "softmax of Q K transpose, divided by the square root of d k, all times V. Important for the exam: "
      "The lecturer writes it exactly like this in Moed B question nine. The new piece is the square root of d k. Why is it there?"),
      exam="Softmax(QK^T / sqrt(d_k)) V (B-Q9a)"),
]

SCENES += derivation_steps("Why divide by the square root of d_k?", [
    (r"\mathbf{q}\cdot\mathbf{k}=\sum_{m=1}^{d_k}q_mk_m:\quad \mathrm{typical\ size}\ \sqrt{d_k}", "d_k = 4: about 2;  d_k = 64: about 8;  d_k = 512: about 23",
     ("A dot product is a sum of d k products. With random numbers, such a sum grows like the square root of d k: "
      "about two for four numbers, eight for sixty-four, twenty-three for five hundred and twelve. "
      "A rule of thumb for random entries of size about one, not on the slides. Big vectors give big scores.")),
    (r"(8,0,0)\ \rightarrow\ \mathrm{softmax}=(0.999,\ 0.0003,\ 0.0003)", "huge scores make softmax almost one-hot",
     "Big scores hurt softmax. Scores eight, zero, zero give weights zero point nine nine nine and almost nothing for the others. Attention then looks at only one token, and learning gets stuck."),
    (r"\frac{(8,0,0)}{\sqrt{64}}=(1,0,0)\ \rightarrow\ (0.58,\ 0.21,\ 0.21)", "dividing by sqrt(d_k) = 8 keeps the scores moderate",
     "Divide by the square root of sixty-four, which is eight, and the scores become one, zero, zero. Softmax now gives zero point five eight, zero point two one, zero point two one: a soft choice. That is the whole purpose of the scaling."),
], size=60)

SCENES += derivation_steps("Idea 2: softmax with minus infinity", [
    (r"\mathrm{softmax}(z,-\infty,-\infty)=\left(\frac{e^{z}}{e^{z}+0+0},\,0,\,0\right)=(1,0,0)", "e to the minus infinity is 0, so forbidden entries get weight exactly 0",
     ("Idea two: masks. E to the power of minus infinity is zero. "
      "So if we add minus infinity to a score before the softmax, that entry gets weight exactly zero, and the others share the whole one. "
      "A row with scores z, minus infinity, minus infinity gives one, zero, zero.")),
    (r"\mathrm{softmax}(z,z,z)=\left(\frac{1}{3},\frac{1}{3},\frac{1}{3}\right)", "equal scores give equal weights, whatever z is",
     "A row with three equal scores gives one third each, and the value of z cancels, because softmax does not change when you add the same number to all scores. Remember these two rows: The lecturer asks them."),
], size=64)

SCENES += [
    S(custom("Three kinds of mask", p_masks(0)),
      "A mask is a matrix added to the scores before the softmax. Rows are queries and columns are keys. The standard, encoder attention has no restriction: every token sees every token.",),
]

SCENES += [
    S(custom("Three kinds of mask", p_masks(1)),
      "The causal mask, used by GPT-style models, keeps only the lower triangle. Token i sees tokens one to i, and the upper triangle is minus infinity. This forbids peeking at future words."),
]

SCENES += [
    S(custom("Three kinds of mask", p_masks(2)),
      "A window mask keeps only a band around the diagonal: tokens within distance k. It is a cheaper, local attention. Both Moed A questions use these masks."),
]

SCENES += [
    S(custom("Idea 3: training versus generating", p_tf(0)),
      ("Idea three: teacher forcing. When training on a text, all the true words are known, so we feed the whole text at once. "
      "With the causal mask, position t cannot see words after t, so the model predicts the next word at every position, with the loss for all positions, in one matrix operation."),
      exam="parallel training vs sequential inference (A-Q9a)"),
]

SCENES += [
    S(custom("Idea 3: training versus generating", p_tf(1)),
      "An RNN cannot do this. State t needs state t minus one, so the steps must wait for each other.",
      exam="parallel training vs sequential inference (A-Q9a)"),
]

SCENES += [
    S(custom("Idea 3: training versus generating", p_tf(2)),
      "When generating new text, there is no true future. The model must produce word t, feed it back as input, and only then compute word t plus one. So at inference, the transformer is sequential too.",
      exam="parallel training vs sequential inference (A-Q9a)"),
]

SCENES += derivation_steps("Idea 4: positional encoding at many frequencies", [
    (r"PE(pos,2i)=\sin\frac{pos}{10000^{2i/d}},\quad PE(pos,2i+1)=\cos\frac{pos}{10000^{2i/d}}", "pair number i is a clock hand; larger i means a slower hand",
     ("Idea four. The full positional encoding has many pairs of coordinates. "
      "Pair i is sine and cosine of the position divided by ten thousand to the power two i over d. "
      "Pair zero is the fast hand, later pairs are slower and slower: a whole family of clock speeds.")),
    (r"d=4:\quad PE(1)=(\sin1,\cos1,\sin0.01,\cos0.01)=(0.84,\ 0.54,\ 0.01,\ 1.00)", "two hands: speed 1 and speed 1/100",
     "For d equal to four there are two hands, with speeds one and one over one hundred. Position one is zero point eight four, zero point five four, zero point zero one, one."),
    (r"\sin(p+k)=\sin p\cos k+\cos p\sin k,\quad \cos(p+k)=\cos p\cos k-\sin p\sin k", "PE(p + k) is a linear function of PE(p); the coefficients depend only on the shift k",
     ("Now the property the lecturer wants. "
      "The angle addition formulas say that sine and cosine of p plus k are linear combinations of sine and cosine of p, with coefficients that depend only on the shift k. "
      "So the encoding of position p plus k is a fixed rotation of the encoding of p, and linear layers can learn relative positions easily.")),
    (r"p=1,\ k=2:\quad \sin 3=0.84\cdot(-0.42)+0.54\cdot0.91=0.14", "check: matches sin 3 = 0.1411",
     ("Check with numbers: p equals one, k equals two. Sine of three is sine one times cosine two, plus cosine one times sine two: "
      "zero point eight four times minus zero point four two, plus zero point five four times zero point nine one, which is zero point one four. Correct.")),
], size=52)

SCENES += [
    S(custom("Counter versus sine and cosine", p_pe_counter(2)),
      ("Why this beats a counter. Left: "
      "a counter grows without bound; if training sentences have up to twenty words, position thirty-five gives a number never seen before. Right: "
      "every sine and cosine stays between minus one and one, even for new positions, and the hands at different speeds still give each position its own pattern. "
      "That is the heart of Moed B question nine, part b."),
      exam="counter vs sin/cos (B-Q9b)"),
]

SCENES += [
    S(slide_image(EXA, 9, "Moed A, Q6 (11 points): windowed self-attention, |i - j| <= k.", "2026 Moed A, Question 6", crop=(0, 0.5, 1, 0.85)),
      ("Moed A question six, eleven points. A standard encoder has global self-attention. The proposal: "
      "windowed self-attention, where token i attends only to tokens j at distance at most k. Part a: what does the N by N attention matrix look like? Part b: "
      "the complexity, standard and windowed. Part c: with k equal to one, can x one be affected by x five, and how many layers are needed?"),
      chapter="Moed A Q6: windowed attention"),
]

SCENES += [
    S(custom("Q6a: the band matrix", p_band(1)),
      ("Part a. Entry i j holds a value only when i minus j is at most k in absolute value: "
      "a band matrix, the diagonal plus k stripes on each side, so two k plus one entries per row. The far corners are zeros. A zero means masked: "
      "the score is minus infinity before softmax, so the weight is exactly zero."),
      exam="band matrix, O(N^2 d) vs O(Nkd), receptive field (A-Q6)"),
]

SCENES += derivation_steps("Q6b: complexity", [
    (r"\mathrm{standard}:\ N\ \mathrm{queries}\times N\ \mathrm{keys}\ \Rightarrow\ N\times N\ \mathrm{matrix},\quad O(N^{2}d)", "each of the N queries is compared with ALL N keys; each comparison costs d",
     "Part b. Standard: each of the N queries is compared with all N keys. The score matrix is N by N, and each score is a dot product costing d operations. Total: order N squared times d, quadratic in the length."),
    (r"\mathrm{windowed}:\ N\times(2k+1)\ \mathrm{scores},\quad O(Nkd)", "each query meets only its 2k+1 neighbours: linear in N for a small constant k",
     "Windowed: each query meets only its two k plus one neighbors. So N times two k plus one scores, order N k d. For a fixed small k this is linear in N."),
    (r"N=1000,\ d=64,\ k=5:\quad 1000^{2}\cdot64=6.4\times10^{7}\ \ \mathrm{vs}\ \ 1000\cdot11\cdot64\approx7\times10^{5}", "about 90 times cheaper",
     "With a thousand tokens, d equal to sixty-four, and k equal to five: standard is sixty-four million operations, windowed is about seven hundred thousand. Ninety times cheaper."),
], size=50)

SCENES += [
    S(custom("Q6c: receptive field with k = 1", p_receptive(0)),
      "Part c, one. In the first layer, with k equal to one, token one attends only to tokens one and two. Token five is outside its window, so the answer is no: the output of x one does not depend on x five at all."),
]

SCENES += [
    S(custom("Q6c: receptive field with k = 1", p_receptive(2)),
      "Part c, two. Each layer lets information travel one step. Layer one: the information of x five reaches x four. Layer two: it reaches x three, since x three attends to x four. Layer three reaches x two."),
]

SCENES += [
    S(custom("Q6c: receptive field with k = 1", p_receptive(4)),
      ("Layer four reaches x one: four layers. "
      "In general the receptive field grows by k per layer, so the number of layers is the distance divided by k, rounded up: "
      "here five minus one, which is four. Same idea as the receptive field of stacked convolutions from week seven."),
      exam="receptive field, 4 layers (A-Q6c)"),
]

SCENES += [
    S(slide_image(EXAA, 5, "Official answer, Q6 (Hebrew): band matrix; O(N^2 d) and O(N k d); no, then 4 layers.", "Official answer to Moed A, Question 6", crop=(0.06, 0.16, 0.94, 0.72)),
      ("The official answer page, in Hebrew. Part a: a band matrix of width two k plus one, zeros elsewhere. Part b: "
      "standard is O of N squared d, windowed is O of N k d. Part c: no for the first layer, and four layers in total, one more step per layer. "
      "This matches our derivation.")),
]

SCENES += [
    S(slide_image(EXA, 13, "Moed A, Q9 (12 points): autoregressive transformers and masks.", "2026 Moed A, Question 9", crop=(0, 0.5, 1, 1)),
      ("Moed A question nine, twelve points. Part a: why do autoregressive transformers train efficiently compared to RNNs, and why is inference sequential? "
      "Part b: length three, all raw scores equal to z; give the attention matrix after the causal mask and softmax: the first and the third row. Part c: "
      "a window mask with k equal to one by mistake; how does it hurt long-term dependencies?"),
      chapter="Moed A Q9: masks"),
]

SCENES += [
    S(bullets("Q9a: model answer", [
        "Training: teacher forcing. All true tokens are known, so they are fed at once. The causal mask hides tokens t+1 onwards, so every position t and the whole loss are computed in parallel (one matrix operation).",
        "RNN: state s_t depends on s_(t-1), so step t cannot start before step t-1 finishes.",
        "Inference: no ground truth exists. Token t+1 needs the generated token t as input, so generation is sequential, like an RNN."]),
      ("Part a is exactly idea three. Training: "
      "teacher forcing, all true tokens known, the causal mask hides the future, so all positions and the loss are computed in parallel. "
      "The RNN cannot, because state t needs state t minus one. Inference: "
      "no ground truth exists, token t plus one needs the generated token t, so generation is sequential."),
      exam="teacher forcing, parallel training (A-Q9a)"),
]

SCENES += [
    S(custom("Q9b: the causal attention matrix", p_causal(2)),
      "Part b. The raw scores are all z. The causal mask adds minus infinity above the diagonal. So row one is z, minus infinity, minus infinity.",
      exam="causal mask rows (A-Q9b)"),
]

SCENES += [
    S(custom("Q9b: the causal attention matrix", p_causal(3)),
      ("Softmax of row one: only the first entry survives, so one, zero, zero. Row three is z, z, z, since token three sees all three tokens: one third each. "
      "Row two, not asked, is one half, one half, zero. The answer does not depend on z."),
      exam="causal mask rows (A-Q9b)"),
]

SCENES += [
    S(custom("Q9c: window mask with k = 1", p_girl(1)),
      "Part c. With the window mask, each token sees only itself and the previous token. In the sentence, the girl who lived in the big yellow house across the street was happy, the verb was sees only street and itself."),
]

SCENES += [
    S(custom("Q9c: window mask with k = 1", p_girl(2)),
      ("But the correct verb depends on the subject girl, ten words back. "
      "The model learned in training to ignore distant history, so its effective context is tiny, and it will likely pick the wrong verb. "
      "Long-term dependencies are lost. Answer: the model cannot use distant information; example: this sentence."),
      exam="window mask hurts long-term dependencies (A-Q9c)"),
]

SCENES += [
    S(slide_image(EXAA, 7, "Official answer, Q9 (Hebrew): teacher forcing; [1,0,0] and [1/3,1/3,1/3]; girl ... was.", "Official answer to Moed A, Question 9", crop=(0.06, 0.38, 0.94, 0.9)),
      ("The official answer page for question nine. Part a: teacher forcing for training, no ground truth at inference. Part b: "
      "row one is one, zero, zero, and row three is one third each. Part c: the model ignores distant history, with the girl and was example. "
      "Compare it line by line with your own answer.")),
]

SCENES += [
    S(slide_image(EXB, 11, "Moed B, Q9 (8 points): attention ignores order; Fourier positional encoding.", "2026 Moed B, Question 9", crop=(0, 0.36, 1, 0.6)),
      "Moed B question nine, eight points. Part a: explain mathematically why self-attention does not distinguish the position of a token. Part b: why sine and cosine at different frequencies instead of a counter, and how does this help with sentences longer than seen in training?",
      chapter="Moed B Q9: order and positions"),
]

SCENES += derivation_steps("Q9a: self-attention is permutation-equivariant", [
    (r"X'=PX\ \Rightarrow\ Q'=PQ,\quad K'=PK,\quad V'=PV", "P = permutation matrix: it only reorders the rows; Q = X W_Q etc.",
     "Part a. Let P be a permutation matrix, which only reorders rows. If the input is P times X, then Q, K and V, which are X times a weight matrix, are just P times the old Q, K and V."),
    (r"Q'K'^{T}=P\,(QK^{T})\,P^{T}", "the score matrix has its rows and its columns reordered",
     "The score matrix becomes P times Q K transpose times P transpose. The same scores, with rows and columns reordered. The square root of d k does not matter, it is a constant."),
    (r"\mathrm{softmax}(PSP^{T})=P\,\mathrm{softmax}(S)\,P^{T}", "softmax works on each row separately, so it only follows the reordering",
     "Softmax acts on each row separately, so it just follows the reordering."),
    (r"A'V'=PAP^{T}PV=P\,(AV)\quad (P^{T}P=I)", "the output is the old output, with rows reordered by P",
     ("Finally, A prime times V prime is P A P transpose P V. P transpose P is the identity, so we get P times A V: "
      "the new outputs are the old outputs, reordered the same way. Each token is updated exactly the same way wherever it stands: position is invisible. "
      "That is the answer. The fix is to add positions to the inputs.")),
], size=60)

SCENES += [
    S(bullets("Q9b: model answer", [
        "Boundedness: a counter grows without limit. Trained on lengths up to 512, the model meets position 1000, a number it has never seen. Sin and cos always stay in [-1, 1].",
        "Several frequencies: fast and slow hands give every position its own pattern (like seconds, minutes, hours).",
        "Relative positions: PE(p + k) is a fixed linear (rotation) function of PE(p), the same for every p. Layers made of linear maps and dot products can easily learn 'the next word' or 'three tokens back'.",
        "So longer sentences at inference still get in-range, meaningful encodings."]),
      ("Part b. Two main reasons. First, boundedness: "
      "a counter grows without limit, so a longer sentence than in training gives numbers outside the training range, while sine and cosine stay between minus one and one for any position. "
      "Second, relative positions: "
      "the encoding of p plus k is a linear function of the encoding of p, with a rotation that depends only on k, which linear layers and dot products learn easily. "
      "The several frequencies give each position its own pattern. This helps with longer sentences at inference."),
      exam="why sin/cos, long sentences (B-Q9b)"),
]

SCENES += [
    S(slide_image(EXBA, 6, "Official answer, Q9 (Hebrew): the formula, permutation argument, two reasons.", "Official answer to Moed B, Question 9", crop=(0.06, 0.52, 0.94, 0.96)),
      ("The official answer, in Hebrew. Part a: "
      "the formula with the square root of d K, and every calculation depends only on inner products between token vectors, so a permuted input gives the same attention matrix, permuted. "
      "Part b: "
      "boundedness, with the example of training up to length five hundred and twelve and then position one thousand, and relative positions through trigonometric identities. "
      "The answer continues on the next page: next word, previous word, and distance of three tokens.")),
]

SCENES += [
    S(bullets("Common mix-ups", [
        "Query, key and value are three different vectors from the same token, made with three different matrices. Attention is the only part of the block that mixes tokens.",
        "Each row of attention weights adds up to one. The mask is added BEFORE the softmax (minus infinity), not multiplied after it.",
        "Causal mask: token i sees j <= i. Window mask: |i - j| <= k, a band. Windowed cost is O(N k d), not O(N k).",
        "Attention is permutation-equivariant, not invariant. Position: sin/cos in radians, bounded and relative, not a counter.",
        "Training is parallel (teacher forcing), generation is sequential."]),
      "Common mix-ups. Query, key and value are three different vectors from one token, made by three matrices, and only attention mixes tokens. "
      "Each row of weights adds up to one. The mask is added before the softmax. A causal mask is a lower triangle, a window mask is a band, and the windowed cost is N k d. "
      "Attention is permutation-equivariant, not invariant, so we add sines and cosines, bounded and relative, not a counter. Training is parallel, generation is sequential.",
      chapter="Summary"),
    S(bullets("Video 19b: summary", [
        "Every token makes a query, key and value. Attention(X) = softmax(Q K^T / sqrt(d_k) + mask) V; scores q.k, softmax, weighted sum. Multi-head: several in parallel, mixed by W_multi.",
        "Cost O(N^2 d). Window mask = band matrix, cost O(N k d), receptive field grows by k per layer. Causal rows for equal scores: [1,0,0], [1/2,1/2,0], [1/3,1/3,1/3].",
        "Attention does not see order: add a sin/cos positional encoding (clock hands, bounded, relative positions).",
        "Transformer block: embedding + PE, attention, Add and Norm, per-token network, Add and Norm.",
        "Training is parallel (teacher forcing), inference sequential."]),
      "Summary. Every token makes a query, a key and a value. Scores are query dot keys, softmax gives weights, and the output is the weighted sum of the values: softmax of Q K transpose over root d k, plus a mask, times V. Multi-head runs several in parallel. "
      "The cost is N squared d; a window mask is a band costing N k d, with the receptive field growing by k per layer. "
      "Attention does not see order, so we add sine and cosine clock hands. The block: embedding plus position, attention, skip and norm, a per-token network, skip and norm. Training is parallel, inference is sequential."),
    S(bullets("Answer from memory before the next video", [
        "1. Write the three steps of attention for token i, and the 3 by 3 causal matrix for equal scores z.",
        "2. Why does attention not know the order? What do we add, and why sin/cos and not a counter (two reasons)?",
        "3. How many layers with k = 1 connect token 1 with token 9? What are the two costs? Which part of the block mixes tokens?"]),
      "Before the next video, answer from memory. "
      "One: write the three steps of attention for token i, and the three by three causal matrix for equal scores. "
      "Two: why does attention not know the order of the words, what do we add, and why sines and cosines and not a counter? Give two reasons. "
      "Three: how many layers with k equal to one connect token one with token nine, what are the two costs, and which part of the transformer block mixes tokens?"),
]

QUESTIONS = [{'q': 'Scores of one query against three keys are (2, 1, 0). What are the attention weights (softmax, rounded)?',
  'options': ['(0.67, 0.24, 0.09)', '(0.5, 0.33, 0.17)', '(1, 0, 0)', '(0.33, 0.33, 0.33)'],
  'answer': 0,
  'explain': 'e^2 = 7.39, e^1 = 2.72, e^0 = 1, sum 11.11, so (0.67, 0.24, 0.09). They add to 1.',
  'exam': True},
 {'q': 'A query has scores (0, 0, 0) against three keys and the values are (1, 0), (0, 2), (1, 2). What is the output?',
  'options': ['(1, 0)', '(2/3, 4/3)', '(0, 0)', '(1, 2)'],
  'answer': 1,
  'explain': 'Equal scores give weights 1/3 each, so the output is the plain average: (2/3, 4/3). (The idea of 2026 Moed A, Q9b.)',
  'exam': True},
 {'q': 'If we swap two input tokens of a self-attention layer (no positional encoding), what happens to the outputs?',
  'options': ['They all change',
              'The same output vectors appear, with the two outputs swapped too (permutation-equivariant)',
              'Everything becomes zero',
              'Only the first output changes'],
  'answer': 1,
  'explain': 'Scores depend only on the vectors, not on their place. So outputs are permuted exactly as the inputs. (Like 2026 Moed '
             'B, Q9a.)',
  'exam': True},
 {'q': 'Why not add the position counter 1, 2, 3, ... to the embedding?',
  'options': ['It is too small',
              'It is unbounded: at position 500 the numbers (501, 500) swamp the word, and large positions look very different from small '
              'ones',
              'It is not different for different positions',
              'Computers cannot add integers'],
  'answer': 1,
  'explain': 'Sin and cos stay between -1 and 1, and the hands at several speeds give every position its own pattern. (Like 2026 '
             'Moed B, Q9b.)',
  'exam': True},
 {'q': 'Which part of the transformer block lets tokens exchange information?',
  'options': ['The skip connection', 'The position-wise feed-forward network', 'Multi-head self-attention', 'The embedding lookup'],
  'answer': 2,
  'explain': 'Attention mixes tokens. The feed-forward network works on each token separately with the same weights; the skip connection '
             'adds the input back.'},
 {'q': 'Why is the score matrix divided by sqrt(d_k) in softmax(Q K^T / sqrt(d_k)) V?',
  'options': ['To make the rows add to 1',
              'Dot products grow like sqrt(d_k); without scaling softmax saturates to almost one-hot',
              'To mask the future',
              'To save memory'],
  'answer': 1,
  'explain': 'A sum of d_k products has typical size sqrt(d_k). Big scores make softmax nearly one-hot and learning stalls. (Formula as in '
             '2026 Moed B, Q9a.)',
  'exam': True},
 {'q': 'L = 3, raw scores all equal z, causal mask. What is the third row of the attention matrix?',
  'options': ['[1, 0, 0]', '[1/2, 1/2, 0]', '[1/3, 1/3, 1/3]', '[0, 0, 1]'],
  'answer': 2,
  'explain': 'Token 3 sees all three tokens with equal scores: one third each. Row 1 is [1,0,0], row 2 is [1/2,1/2,0]. (2026 Moed A, '
             'Q9b.)',
  'exam': True},
 {'q': 'Windowed attention with window k (|i-j| <= k). Complexity?',
  'options': ['O(N^2 d)', 'O(N k d)', 'O(N k)', 'O(k d)'],
  'answer': 1,
  'explain': 'Each of N queries meets 2k+1 keys, each dot product costs d: O(N k d). Standard attention is O(N^2 d). (2026 Moed A, '
             'Q6b.)',
  'exam': True},
 {'q': 'Windowed attention with k = 1 on 5 tokens. How many stacked layers until x_1 can receive information from x_5?',
  'options': ['2', '3', '4', '5'],
  'answer': 2,
  'explain': 'Each layer moves information one step; the distance is 5 - 1 = 4, so 4 layers (ceil(distance / k)). (2026 Moed A, '
             'Q6c.)',
  'exam': True},
 {'q': 'Why can a transformer be trained in parallel over all positions but generates text one token at a time?',
  'options': ['The GPU is slower at generation',
              'In training all true tokens are known (teacher forcing) and the mask hides the future; at inference token t+1 needs the '
              'generated token t',
              'Softmax is sequential',
              'The mask is removed at inference'],
  'answer': 1,
  'explain': 'Teacher forcing plus the causal mask give one matrix operation; at inference no true future exists. (2026 Moed A, '
             'Q9a.)',
  'exam': True},
 {'q': 'In the proof that self-attention is permutation-equivariant, which fact removes P from inside the softmax and from the product '
       "A'V'?",
  'options': ['P is symmetric', 'softmax acts row by row, and P^T P = I', 'V is the identity', 'd_k = 1'],
  'answer': 1,
  'explain': 'softmax(P S P^T) = P softmax(S) P^T, and P A P^T P V = P A V. (2026 Moed B, Q9a.)',
  'exam': True},
 {'q': 'Explain in 3 sentences why the transformer block needs a positional encoding, and why sin/cos clock hands at different speeds are '
       'a good choice.',
  'open': True,
  'exam': True,
  'explain': 'Attention scores depend only on token vectors, so without positions the model sees a bag of words. We add PE(pos) to the '
             'embedding. Sines and cosines are bounded in [-1, 1], so large positions do not blow up the numbers; a fast hand separates '
             'neighbours, slower hands separate far positions, so every position gets its own pattern, like seconds, minutes and hours.'},
 {'q': 'A model was mistakenly trained with a window mask k = 1 instead of the full causal mask. What goes wrong at inference and give a '
       'failing sentence.',
  'open': True,
  'exam': True,
  'explain': 'It learned to ignore distant history, so its effective context is only the previous token and itself: long-term dependencies '
             "are lost. Example: 'The girl who lived in the big yellow house across the street was happy': to choose 'was' it must "
             "remember 'girl' but sees only 'street'. (2026 Moed A, Q9c.)"},
 {'q': 'Explain in a few lines why self-attention does not distinguish positions, and why sin/cos encodings help with sentences longer '
       'than seen in training.',
  'open': True,
  'exam': True,
  'explain': "Q, K, V come from X by matrix products, so for a permutation matrix P, X' = PX gives Q'=PQ, K'=PK, V'=PV and output P times "
             'the old output: position is invisible. Sin/cos encodings are bounded in [-1,1] for any position (a counter leaves the '
             'trained range, e.g. 1000 vs 512), and PE(p+k) is a fixed linear (rotation) function of PE(p), so relative positions are easy '
             'to learn. (2026 Moed B, Q9.)'}]

CHEATSHEET = ['Self-attention: k_i = W_K x_i (key), q_i = W_Q x_i (query), v_i = W_V x_i (value); all from the same sentence.',
 'Recipe for token i: s_ij = q_i . k_j (j = 1..N); a_i = softmax(s_i); c_i = sum_j a_ij v_j. Weights positive, each row sums to 1.',
 'Worked example (x = (1,0),(0,1),(1,1); W_Q = W_K = I; W_V = diag(1,2)): scores of token 1 = (1,0,1), weights (0.42, 0.16, 0.42), output '
 '(0.845, 1.155).',
 'Equal scores (z, z, z) give weights (1/3, 1/3, 1/3), so the output is the plain average of the values.',
 'Attention(X) = softmax(Q K^T / sqrt(d_k)) V with Q = X W_Q, K = X W_K, V = X W_V (N x d_k each); Q K^T is N x N, entry (i,j) = q_i . '
 'k_j. Dividing by sqrt(d_k) keeps scores moderate; otherwise softmax is almost one-hot.',
 'Mask: add -inf to forbidden scores before softmax; exp(-inf) = 0, so weights are exactly 0. Equal scores z,z,z give 1/3 each; z cancels.',
 'Causal mask (token i sees j <= i), L = 3, equal scores: rows [1,0,0], [1/2,1/2,0], [1/3,1/3,1/3].',
 'Cost: N queries x N keys = N x N matrix, O(N^2 d). Window attention |i-j| <= k: band matrix of width 2k+1; cost O(N k d) vs O(N^2 d). '
 'Receptive field grows by k per layer: layers = ceil(distance / k) (k=1, x_5 to x_1: 4).',
 'Training of a transformer: teacher forcing, causal mask, all positions in parallel. Inference: one token at a time. RNN: s_t needs '
 "s_(t-1). Window k=1 mistaken for causal mask: model ignores distant history, fails long-term dependencies ('The girl ... was').",
 'Multi-head: H heads, each with its own W_K, W_Q, W_V; concatenate g_i = [Att_1(x_i), ..., Att_H(x_i)]; c_i = W_Multi g_i.',
 'Attention is permutation-equivariant (outputs permute with inputs), so it needs positions. Counter 1,2,3 is unbounded (500 gives '
 "(501,500)). Permutation equivariance: X' = PX gives Q'=PQ, K'=PK, V'=PV, softmax(P S P^T) = P softmax(S) P^T, P^T P = I, so output' = P "
 'output.',
 'Clock hands: PE(pos) = (sin pos, cos pos) is bounded in [-1,1]; a fast hand repeats after about 6.28 positions; a slow hand (pos/4) '
 'separates 0 and 6. Angles in radians. PE(pos,2i) = sin(pos / 10000^(2i/d)), PE(pos,2i+1) = cos(...). Bounded in [-1,1]; PE(p+k) = '
 'rotation(k) PE(p): relative positions; fine for lengths unseen in training.',
 'Input of a block: x = e_word + PE(pos). Example: Bob (1,0) at position 1 gives (1.84, 0.54); at position 3 gives (1.14, -0.99).',
 'Transformer block: embedding + PE -> multi-head attention -> Add & Norm -> per-token MLP -> Add & Norm. Only attention mixes tokens.']

EXAM_FOCUS = ['The attention recipe: scores q_i . k_j, softmax, weighted sum of values; equal scores give equal weights (Moed A Q9b); N x N matrix and '
 'O(N^2 d) (Moed A Q6b).',
 'Matrix form softmax(Q K^T / sqrt(d_k)) V (Moed B Q9); why divide by sqrt(d_k); masks add -inf before softmax; causal-mask rows for equal '
 'scores; the window mask is a band (Moed A Q9b, Q6a).',
 'Windowed attention: cost O(N k d) vs O(N^2 d) and layers needed = ceil(distance / k) (Moed A Q6b, Q6c).',
 'Teacher forcing: parallel training, sequential generation; RNN comparison (Moed A Q9a, Q9c).',
 'Why attention ignores order and the permutation-equivariance proof with a permutation matrix (Moed B Q9a); the two reasons for sin/cos '
 'positional encoding: bounded and relative positions (Moed B Q9b).',
 'The parts of a transformer block and which part mixes tokens.']

EXAM_PRACTICE = ['2026 Moed A, Question 6 (windowed self-attention, exams/IML_2026_Moed_A.pdf, pages 9-10); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf, page 5. Solved in this video.',
 '2026 Moed A, Question 9 (autoregressive transformers, masks, exams/IML_2026_Moed_A.pdf, page 13); official answer: '
 'exams/IML_2026_Moed_A_Answer.pdf, page 7. Solved in this video.',
 '2026 Moed B, Question 9 (permutation-equivariance and Fourier positional encoding, exams/IML_2026_Moed_B.pdf, page 11); '
 'official answer: exams/IML_2026_Moed_B_Answer.pdf, pages 6-7. Solved in this video.']

RECITATION_PRACTICE = ['Self-check: take three tokens of your own, with d = 2, and W_Q = W_K = identity. Compute the scores, softmax rows and outputs for token '
 '2 by hand (the notes give the answer for the example of this video: weights (0.16, 0.42, 0.42), output (0.58, 1.69)).',
 'Self-check: compute PE(4) = (sin 4, cos 4) in radians and the input vector of a word with embedding (1, 0) at position 4.',
 'Self-check: for L = 4 and all scores equal z, write the 4 x 4 causal attention matrix, then the matrix for a window mask k = 1 (token '
 'sees itself and the previous token).',
 'Self-check: with window k = 2 on 9 tokens, how many layers until x_1 hears x_9? (answer: 4)']

FLASHCARDS = [{'front': 'What are the query, key and value of a token?',
  'back': 'Three vectors made from the token x_i with three learned matrices: q = W_Q x (what it looks for), k = W_K x (the topic it '
          'advertises), v = W_V x (the content it sends).',
  'exam': False},
 {'front': 'The three steps of self-attention for token i (slide 45).',
  'back': '1) scores s_ij = q_i . k_j for all j; 2) a_i = softmax(s_i); 3) c_i = sum_j a_ij v_j (weighted average of the values).',
  'exam': True},
 {'front': 'What do the attention weights look like?',
  'back': 'Positive, and they add up to 1 for each token (each row). They depend on the data, unlike a fixed average.',
  'exam': False},
 {'front': 'Scores (z, z, z) against three keys: what is the output?',
  'back': 'Weights (1/3, 1/3, 1/3), so the output is the plain average of the three values.',
  'exam': True},
 {'front': 'Why is self-attention expensive for long text?',
  'back': 'N queries each meet N keys: an N x N score matrix, O(N^2 d) work.',
  'exam': True},
 {'front': 'What is multi-head attention?',
  'back': 'H attention layers in parallel, each with its own W_K, W_Q, W_V. Outputs are concatenated into g_i and a linear layer W_Multi '
          'maps back to size d.',
  'exam': False},
 {'front': "Why is attention 'blind' to word order?",
  'back': 'Each score depends only on the two token vectors. Permuting the inputs permutes the outputs: permutation-equivariant (not '
          'invariant).',
  'exam': True},
 {'front': 'What is the clock-hands positional encoding?',
  'back': 'PE(pos) = tips of several hands, e.g. (sin pos, cos pos) and a slower hand (sin pos/4, cos pos/4). Bounded in [-1, 1]; radians. '
          'Fast hands separate neighbours, slow hands separate far positions.',
  'exam': True},
 {'front': 'Bob has embedding (1,0) at position 1. What is his input vector with PE(pos) = (sin pos, cos pos)?',
  'back': '(1,0) + (0.84, 0.54) = (1.84, 0.54). At position 3: (1,0) + (0.14, -0.99) = (1.14, -0.99).',
  'exam': False},
 {'front': 'The parts of a transformer (encoder) block.',
  'back': 'Input = embedding + positional encoding; multi-head attention; Add & Norm (skip connection); position-wise feed-forward network '
          '(one hidden layer per token); Add & Norm.',
  'exam': False},
 {'front': 'Which part of the block mixes information between tokens?',
  'back': 'Only multi-head self-attention. The feed-forward network works on each token separately, with shared weights.',
  'exam': False},
 {'front': 'Matrix form of self-attention?',
  'back': 'softmax(Q K^T / sqrt(d_k)) V, with Q = X W_Q, K = X W_K, V = X W_V. Q K^T is N x N with entries q_i . k_j.',
  'exam': True},
 {'front': 'Why divide by sqrt(d_k)?',
  'back': 'A dot product of d_k-dim vectors has size ~ sqrt(d_k); big scores saturate softmax to nearly one-hot.',
  'exam': False},
 {'front': 'How does a mask work?',
  'back': 'Add -inf to forbidden scores before softmax: exp(-inf) = 0, weights exactly 0, the rest renormalise.',
  'exam': True},
 {'front': 'Causal mask, L = 3, all scores z: the three rows?',
  'back': '[1,0,0], [1/2,1/2,0], [1/3,1/3,1/3]; independent of z.',
  'exam': True},
 {'front': 'Windowed attention: matrix shape and cost?',
  'back': 'Band matrix of width 2k+1 (zeros elsewhere = masked); O(N k d) instead of O(N^2 d).',
  'exam': True},
 {'front': 'Receptive field of stacked windowed attention?',
  'back': 'Grows by k per layer: layers = ceil(distance / k). k=1, x_5 to x_1: 4 layers; x_1 does not see x_5 in layer 1.',
  'exam': True},
 {'front': 'Why can transformers train in parallel but not generate in parallel?',
  'back': 'Training: teacher forcing, all true tokens known, causal mask hides the future. Inference: token t+1 needs generated token t. '
          'RNN: s_t needs s_(t-1).',
  'exam': True},
 {'front': 'Window mask k = 1 used by mistake instead of causal: effect?',
  'back': "Model ignores distant history, loses long-term dependencies. 'The girl who lived in the big yellow house across the street was "
          "happy': 'was' needs 'girl'.",
  'exam': True},
 {'front': 'Prove self-attention is permutation-equivariant.',
  'back': "X' = PX gives Q'=PQ, K'=PK, V'=PV; Q'K'^T = P QK^T P^T; softmax(P S P^T) = P softmax(S) P^T; A'V' = P A P^T P V = P A V.",
  'exam': True},
 {'front': 'Why sin/cos positional encoding instead of a counter?',
  'back': 'Bounded in [-1,1] (counter leaves the trained range, e.g. 1000 vs 512); several frequencies give distinct patterns; PE(p+k) is '
          'a fixed rotation of PE(p), giving relative positions.',
  'exam': True},
 {'front': 'Full sinusoidal formula?',
  'back': 'PE(pos,2i) = sin(pos / 10000^(2i/d)), PE(pos,2i+1) = cos(pos / 10000^(2i/d)).',
  'exam': False}]
