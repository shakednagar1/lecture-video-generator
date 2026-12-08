from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

R1 = "Recitations/Recitation 1 2026-27 (1).pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"

VIDEO = {
    "id": "v03-math-toolkit",
    "number": 3,
    "lecture": 1,
    "lecture_title": "Foundations and the math toolkit",
    "title": "Math toolkit: derivatives, gradients, Jacobians and the chain rule",
    "subtitle": "Vectors and sums, derivatives, partial derivatives, the gradient, finding the lowest point, Jacobians, the chain rule, backpropagation on a graph and the softmax Jacobian",
    "source": "Recitation 1, slides 1-8 and 9-13; Exercise 1, Part A",
    "recitation": "Recitation 1, slides 1-13 (exercises on slides 7, 8, 11 and 13); Exercise 1, Part A",
}

PANEL = PANEL2


# ======================================================================
# generic drawing helpers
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

def matrix(im, d, x, y, M, cw=120, ch=70, size=40, colors=None, fills=None, bracket=GREY, row_labels=None):
    """Draw a matrix of LaTeX/number entries with brackets. colors/fills: dicts {(i,j): colour}. Returns bbox."""
    r, c = len(M), len(M[0])
    h, w = r * ch, c * cw
    for (i, j), col in (fills or {}).items():
        d.rounded_rectangle([x + 14 + j * cw + 4, y + i * ch + 4, x + 14 + (j + 1) * cw - 4, y + (i + 1) * ch - 4], radius=10, fill=col)
    d.line([(x + 14, y), (x, y), (x, y + h), (x + 14, y + h)], fill=bracket, width=4)
    d.line([(x + w + 14, y), (x + w + 28, y), (x + w + 28, y + h), (x + w + 14, y + h)], fill=bracket, width=4)
    for i in range(r):
        for j in range(c):
            col = (colors or {}).get((i, j), INK)
            formula(im, (x + 14 + j * cw + cw / 2, y + i * ch + ch / 2), [(str(M[i][j]), col)], size, "mm", maxw=cw - 14)
    return (x, y, x + w + 28, y + h)

def axes_panel(d, rect, xr, yr, xticks=(), yticks=(), tick_fs=22):
    x0, y0, x1, y1 = rect
    mp = lambda x, y: (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))
    d.rounded_rectangle(rect, radius=14, fill=PANEL, outline=EDGE, width=2)
    if xr[0] <= 0 <= xr[1]:
        d.line([mp(0, yr[0]), mp(0, yr[1])], fill=DIM, width=3)
    if yr[0] <= 0 <= yr[1]:
        d.line([mp(xr[0], 0), mp(xr[1], 0)], fill=DIM, width=3)
    for t in xticks:
        p = mp(t, max(yr[0], 0) if yr[0] <= 0 <= yr[1] else yr[0])
        center_text(d, p[0], p[1] + 24, str(t), tick_fs, GREY)
    for t in yticks:
        p = mp(max(xr[0], 0) if xr[0] <= 0 <= xr[1] else xr[0], t)
        center_text(d, p[0] - 26, p[1], str(t), tick_fs, GREY)
    return mp

def plot_fn(d, mp, fn, xr, color=CYAN, width=5, n=200):
    pts = [mp(xr[0] + (xr[1] - xr[0]) * i / n, fn(xr[0] + (xr[1] - xr[0]) * i / n)) for i in range(n + 1)]
    d.line(pts, fill=color, width=width, joint="curve")

def clipped_line(d, mp, p, slope, x_lo, x_hi, y_lo, y_hi, color, width=4):
    """Line through world point p with given slope, drawn only inside the world window."""
    xs = [x_lo, x_hi]
    pts = []
    for x in xs:
        y = p[1] + slope * (x - p[0])
        if y > y_hi:
            x = p[0] + (y_hi - p[1]) / slope; y = y_hi
        elif y < y_lo:
            x = p[0] + (y_lo - p[1]) / slope; y = y_lo
        pts.append(mp(x, y))
    d.line(pts, fill=color, width=width)

def fbowl(x, y): return x * x + x * y + 3 * y * y

def bowl_panel(im, d, rect, win=(-3, 3, -3, 3), marks=None):
    """Contour map of f(x,y) = x^2 + x y + 3 y^2 drawn with numpy (a top view of the bowl)."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    X, Y = np.meshgrid(np.linspace(win[0], win[1], w), np.linspace(win[3], win[2], h))
    V = X * X + X * Y + 3 * Y * Y
    G = np.sqrt((2 * X + Y) ** 2 + (X + 6 * Y) ** 2) + 1e-6
    t = np.clip(V / 48.0, 0, 1)[..., None]
    c0 = np.array(PANEL, dtype=float); c1 = np.array(PALE_PU, dtype=float)
    arr = c0 * (1 - t) + c1 * t
    pw = (win[1] - win[0]) / w
    for L in (1, 3, 6, 10, 15, 21, 28, 36, 45):
        m = np.abs(V - L) / G < pw * 1.4
        arr[m] = np.array(GREY, dtype=float)
    sub = Image.fromarray(arr.astype(np.uint8))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    im.paste(sub, (x0, y0), mask)
    d.rounded_rectangle(rect, radius=14, outline=EDGE, width=2)
    mp = lambda x, y: (x0 + (x - win[0]) / (win[1] - win[0]) * w, y1 - (y - win[2]) / (win[3] - win[2]) * h)
    d.line([mp(win[0], 0), mp(win[1], 0)], fill=DIM, width=2)
    d.line([mp(0, win[2]), mp(0, win[3])], fill=DIM, width=2)
    return mp


# ======================================================================
# diagrams
# ======================================================================
def p_roadmap(step):
    def p(d, im):
        cards = [("One number in, one out", r"f:\mathbb{R}\to\mathbb{R}", r"f(x)=x^{2}", "the DERIVATIVE: one slope", CYAN),
                 ("Many numbers in, ONE out", r"f:\mathbb{R}^{d}\to\mathbb{R}", r"f(x,y)=x^{2}+xy+3y^{2}", "the GRADIENT: a slope for each input", TEAL),
                 ("Many in, MANY out", r"f:\mathbb{R}^{m}\to\mathbb{R}^{d}", r"f(\mathbf{x})=A\mathbf{x}", "the JACOBIAN: a table of slopes", ORANGE)]
        for i, (t, typ, ex, nm, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 220, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 245), t, font=font(36, True), fill=c)
            formula(im, (x + 280, 400), typ, 70, "mm", maxw=500)
            formula(im, (x + 280, 540), ex, 56, "mm", maxw=500)
            text_block(d, (x + 280, 650), nm, 40, INK, True, maxw=500, align="center")
            if i < min(step, 3) - 1: arrow(d, (x + 565, 540), (x + 595, 540), c, 5, 14)
        if step >= 4:
            caption_box(d, "Chain rule: how to differentiate a function inside a function. It connects all three.", 900, 1000)
    return p

def p_vectors(step):
    def p(d, im):
        mp = axes_panel(d, (120, 200, 900, 900), (-1, 6), (-1, 6), [1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        o = mp(0, 0)
        arrow(d, o, mp(3, 4), CYAN, 6, 22)
        center_text(d, mp(3, 4)[0] + 80, mp(3, 4)[1] - 20, "x = (3, 4)", 34, CYAN, True)
        d.ellipse([mp(3, 4)[0] - 9, mp(3, 4)[1] - 9, mp(3, 4)[0] + 9, mp(3, 4)[1] + 9], fill=CYAN)
        if step >= 1:
            arrow(d, o, mp(1, 2), PINK, 6, 22)
            center_text(d, mp(1, 2)[0] - 80, mp(1, 2)[1] - 10, "w = (1, 2)", 34, PINK, True)
        if step >= 2:
            dashed(d, mp(3, 0), mp(3, 4), GREY, 3); dashed(d, mp(0, 4), mp(3, 4), GREY, 3)
            center_text(d, (o[0] + mp(3, 4)[0]) / 2 + 50, (o[1] + mp(3, 4)[1]) / 2 + 50, "length 5", 32, ORANGE, True)
        y = 230
        formula(im, (1000, y), [(r"\|\mathbf{x}\|", CYAN), (r"=\sqrt{3^{2}+4^{2}}=\sqrt{25}=5", INK)], 56, maxw=820)
        text_block(d, (1000, y + 100), "norm = length of the arrow (Pythagoras)", 32, GREY, maxw=800)
        if step >= 1:
            formula(im, (1000, y + 220), [(r"\mathbf{w}^{\top}\mathbf{x}", PINK), (r"=1\cdot 3+2\cdot 4=11", INK)], 56, maxw=820)
            text_block(d, (1000, y + 320), "dot product: multiply matching entries, add up. The small T means transpose: turn the column into a row.", 32, GREY, maxw=800)
        if step >= 2:
            formula(im, (1000, y + 500), [(r"\|\mathbf{x}\|^{2}", ORANGE), (r"=\mathbf{x}^{\top}\mathbf{x}=9+16=25", INK)], 56, maxw=820)
            text_block(d, (1000, y + 600), "squared norm = sum of squares = x dotted with itself", 32, GREY, maxw=800)
    return p

def p_sumnot(step):
    def p(d, im):
        formula(im, (960, 230), r"\mathbf{w}^{\top}\mathbf{x}=\sum_{i=1}^{3}w_i x_i", 80, "mm", maxw=1500)
        ws, xs = [2, -1, 3], [4, 5, 1]
        for i in range(3):
            x = 260 + i * 480
            if step >= 1 + i:
                box(d, (x, 380, x + 400, 520), "", fill=CARD, outline=[CYAN, PINK, TEAL][i], width=4)
                formula(im, (x + 200, 450), [(f"i={i + 1}:\\ w_{i + 1}x_{i + 1}={ws[i]}\\cdot {xs[i]}={ws[i] * xs[i]}", INK)], 44, "mm", maxw=370)
        if step >= 4:
            formula(im, (960, 650), r"8+(-5)+3=6", 90, "mm")
            text_block(d, (960, 780), "w = (2, -1, 3)   x = (4, 5, 1)   so the dot product is 6", 38, GREY, align="center")
        else:
            text_block(d, (960, 650), "i is a counter. The big sigma means: add up the term for i = 1, then i = 2, then i = 3.", 38, GREY, maxw=1500, align="center")
    return p

def p_matvec(step):
    def p(d, im):
        A = [[1, 2], [3, 4], [5, 6]]
        text_block(d, (100, 170), "A has 3 rows and 2 columns (a 3 by 2 matrix). x has 2 numbers. The answer has 3 numbers.", 36, INK, True, maxw=1700)
        fills = {}
        if step >= 1: fills = {(0, 0): PALE_TE, (0, 1): PALE_TE}
        if step >= 2: fills = {(1, 0): PALE_RE, (1, 1): PALE_RE}
        if step >= 3: fills = {(2, 0): PALE_OR, (2, 1): PALE_OR}
        matrix(im, d, 220, 380, A, 110, 80, 46, fills=fills)
        formula(im, (560, 500), r"\cdot", 70, "mm")
        matrix(im, d, 620, 420, [[3], [-1]], 110, 80, 46)
        formula(im, (820, 500), r"=", 70, "mm")
        res = ["1\\cdot 3+2\\cdot(-1)=1", "3\\cdot 3+4\\cdot(-1)=5", "5\\cdot 3+6\\cdot(-1)=9"]
        for i in range(min(step, 3)):
            col = [TEAL, PINK, ORANGE][i]
            formula(im, (900, 420 + 80 * i + 40), [(res[i], col)], 46, "lm", maxw=800)
        if step >= 4:
            matrix(im, d, 1450, 420, [[1], [5], [9]], 110, 80, 46)
            caption_box(d, "Row i of A dotted with x gives output number i. Shape rule: (3 by 2) times (2 by 1) = (3 by 1).", 880, 990)
    return p

def p_slope(step):
    def p(d, im):
        xr, yr = (0, 4.6), (0, 22)
        mp = axes_panel(d, (120, 200, 1100, 900), xr, yr, [1, 2, 3, 4], [5, 10, 15, 20])
        f = lambda x: x * x
        plot_fn(d, mp, f, xr, CYAN, 6)
        P = (3, 9)
        pa = mp(*P)
        secs = [(1, 7, ORANGE), (0.5, 6.5, PINK), (0.1, 6.1, TEAL)]
        for k, (a, sl, col) in enumerate(secs):
            if step >= k + 1 and step <= 3:
                clipped_line(d, mp, P, sl, 1.2, 4.55, 0, 22, col, 4)
                q = mp(3 + a, f(3 + a))
                d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], fill=col)
        if step >= 4:
            clipped_line(d, mp, P, 6, 1.3, 4.55, 0, 22, GREEN, 6)
        d.ellipse([pa[0] - 11, pa[1] - 11, pa[0] + 11, pa[1] + 11], fill=INK)
        center_text(d, pa[0] - 60, pa[1] - 40, "x = 3", 30, INK, True)
        rows = [("a = 1", "(16 - 9) / 1 = 7", ORANGE), ("a = 0.5", "(12.25 - 9) / 0.5 = 6.5", PINK), ("a = 0.1", "(9.61 - 9) / 0.1 = 6.1", TEAL), ("a to 0", "slope = 6", GREEN)]
        formula(im, (1160, 230), r"\frac{f(3+a)-f(3)}{a}\ \mathrm{with}\ f(x)=x^{2}", 54, maxw=700)
        for i, (a, t, col) in enumerate(rows):
            if step >= i + 1:
                box(d, (1160, 380 + i * 110, 1820, 470 + i * 110), "", fill=CARD, outline=col, width=3)
                d.text((1190, 400 + i * 110), a, font=font(34, True), fill=col)
                d.text((1380, 400 + i * 110), t, font=font(34), fill=INK)
    return p

def p_rules(step):
    def p(d, im):
        rules = [(r"\frac{d}{dx}x^{n}=n\,x^{n-1}", r"x^{3}\ \to\ 3x^{2}", CYAN),
                 (r"\frac{d}{dx}(c\,f(x))=c\,f'(x)", r"5x^{2}\ \to\ 10x", PINK),
                 (r"(f+g)'=f'+g'", r"x^{2}+3x\ \to\ 2x+3", TEAL),
                 (r"\frac{d}{dx}e^{x}=e^{x}", r"\mathrm{constant}\ \to\ 0", ORANGE)]
        for i, (r_, ex, c) in enumerate(rules[:step]):
            x, y = 100 + (i % 2) * 880, 230 + (i // 2) * 330
            box(d, (x, y, x + 840, y + 290), "", fill=CARD, outline=c, width=4)
            formula(im, (x + 420, y + 100), r_, 62, "mm", maxw=780)
            formula(im, (x + 420, y + 210), [(ex, c)], 52, "mm", maxw=780)
        if step >= 4:
            caption_box(d, "Four rules are enough for this video. A constant does not change, so its slope is zero.", 900, 1000)
    return p

def p_bowl_view(step):
    def p(d, im):
        rect = (110, 190, 1010, 940)
        mp = bowl_panel(im, d, rect)
        center_text(d, 560, 215, "top view of the bowl  f(x, y) = x^2 + xy + 3y^2", 28, GREY)
        o = mp(0, 0)
        d.ellipse([o[0] - 9, o[1] - 9, o[0] + 9, o[1] + 9], fill=GREEN)
        center_text(d, o[0] + 80, o[1] + 40, "lowest point", 26, GREEN)
        if step >= 1:
            P = mp(1, 2)
            d.ellipse([P[0] - 12, P[1] - 12, P[0] + 12, P[1] + 12], fill=ORANGE, outline=INK, width=2)
            center_text(d, P[0] + 90, P[1] - 30, "(1, 2): f = 15", 30, ORANGE, True)
        if step >= 2:
            P = mp(1, 2)
            arrow(d, P, (P[0] + 140, P[1]), CYAN, 6, 20)
            center_text(d, P[0] + 100, P[1] + 40, "east: change x only", 28, CYAN, True)
        if step >= 3:
            P = mp(1, 2)
            arrow(d, P, (P[0], P[1] - 140), PINK, 6, 20)
            center_text(d, P[0] - 150, P[1] - 150, "north: change y only", 28, PINK, True)
        x = 1060
        if step == 0:
            text_block(d, (x, 230), "f takes TWO numbers, x and y, and returns one number. The picture shows rings of equal height: the centre is the bottom of the bowl, lower than every ring around it.", 36, INK, maxw=780)
        if step >= 1:
            text_block(d, (x, 230), "Stand at the point (1, 2). Its height is f(1, 2) = 1 + 2 + 12 = 15.", 36, INK, maxw=780)
        if step >= 2:
            box(d, (x, 380, 1830, 570), "", fill=CARD, outline=CYAN, width=3)
            formula(im, (x + 380, 440), [(r"\frac{\partial f}{\partial x}", CYAN), (r"=2x+y", INK)], 58, "mm", maxw=700)
            text_block(d, (x + 30, 495), "freeze y, treat it as a constant", 28, GREY, maxw=720)
        if step >= 3:
            box(d, (x, 600, 1830, 790), "", fill=CARD, outline=PINK, width=3)
            formula(im, (x + 380, 660), [(r"\frac{\partial f}{\partial y}", PINK), (r"=x+6y", INK)], 58, "mm", maxw=700)
            text_block(d, (x + 30, 715), "freeze x, treat it as a constant", 28, GREY, maxw=720)
        if step >= 4:
            box(d, (x, 820, 1830, 940), "At (1, 2):  2(1) + 2 = 4   and   1 + 6(2) = 13", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_numcheck(step):
    def p(d, im):
        text_block(d, (100, 170), "Check with real nudges at the point (1, 2), where f = 15:", 38, INK, True)
        box(d, (100, 260, 940, 560), "", fill=CARD, outline=CYAN, width=3)
        d.text((130, 275), "nudge x by 0.01", font=font(34, True), fill=CYAN)
        formula(im, (520, 380), r"f(1.01,\ 2)=1.0201+2.02+12=15.0401", 44, "mm", maxw=780)
        formula(im, (520, 470), r"\frac{15.0401-15}{0.01}=4.01\ \approx\ 4", 50, "mm", maxw=780)
        if step >= 1:
            box(d, (980, 260, 1820, 560), "", fill=CARD, outline=PINK, width=3)
            d.text((1010, 275), "nudge y by 0.01", font=font(34, True), fill=PINK)
            formula(im, (1400, 380), r"f(1,\ 2.01)=1+2.01+12.1203=15.1303", 44, "mm", maxw=780)
            formula(im, (1400, 470), r"\frac{15.1303-15}{0.01}=13.03\ \approx\ 13", 50, "mm", maxw=780)
        if step >= 2:
            caption_box(d, "Tiny nudges give about 4 and 13, matching the formulas. Increasing y moves f more than x.", 700, 800)
            text_block(d, (100, 850), "Note: g(x1, ..., xd) = max(x1, ..., xd) from the slide is not differentiable where two inputs tie for the largest, because the slope jumps there.", 30, GREY, maxw=1700)
    return p

def p_steep(step):
    G = (4, 13)
    def p(d, im):
        cx, cy, sc = 520, 490, 26
        d.ellipse([cx - 290, cy - 290, cx + 290, cy + 290], outline=DIM, width=3)
        center_text(d, cx, cy + 325, "all unit-length directions u", 28, GREY)
        dirs = [("east", (1, 0), CYAN), ("north", (0, 1), PINK), ("along the gradient", (G[0] / 13.6015, G[1] / 13.6015), GREEN),
                ("sideways", (13 / 13.6015, -4 / 13.6015), ORANGE), ("opposite", (-G[0] / 13.6015, -G[1] / 13.6015), RED)]
        rates = ["4", "13", "13.60", "0", "-13.60"]
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK)
        arrow(d, (cx, cy), (cx + G[0] * 18, cy - G[1] * 18), GREEN, 9, 28)
        center_text(d, cx + G[0] * 18 + 110, cy - G[1] * 18 - 10, "gradient (4, 13)", 28, GREEN, True)
        for i, (nm, u, col) in enumerate(dirs[:max(step, 1)]):
            if i == 2: continue
            arrow(d, (cx, cy), (cx + u[0] * 270, cy - u[1] * 270), col, 4, 18)
        x = 960
        text_block(d, (x, 200), "Walk 1 unit in direction u. The function rises by about", 34, INK, maxw=900)
        formula(im, (x, 300), r"\nabla f\cdot\mathbf{u}=\|\nabla f\|\,\cos\theta", 62, maxw=860)
        for i in range(min(step, 5)):
            nm, u, col = dirs[i]
            y = 420 + i * 88
            box(d, (x, y, 1830, y + 76), "", fill=CARD, outline=col, width=3)
            d.text((x + 20, y + 20), f"{nm}", font=font(32, True), fill=col)
            d.text((x + 470, y + 20), f"(4, 13) . ({u[0]:.2f}, {u[1]:.2f}) = {rates[i]}", font=font(30), fill=INK)
        if step >= 6:
            caption_box(d, "cos theta is largest (equal to 1) when u points the same way as the gradient: steepest ascent.", 890, 975, 32)
    return p

def p_minimum(step):
    def p(d, im):
        xr, yr = (0, 6.8), (0, 60)
        mp = axes_panel(d, (120, 200, 1100, 900), xr, yr, [1, 2, 3, 4, 5, 6], [10, 20, 30, 40, 50])
        L = lambda c: sum((x - c) ** 2 for x in (1, 2, 6))
        plot_fn(d, mp, L, xr, CYAN, 6)
        for x in (1, 2, 6):
            q = mp(x, 0)
            d.ellipse([q[0] - 14, q[1] - 14, q[0] + 14, q[1] + 14], fill=PINK, outline=INK, width=2)
        center_text(d, mp(3.5, 0)[0], mp(0, 0)[1] - 50, "data points 1, 2, 6 sit on the c axis", 26, PINK)
        center_text(d, mp(0.7, 54)[0], mp(0.7, 54)[1], "L(c)", 36, CYAN, True)
        if step >= 1:
            for c in (1, 5):
                q = mp(c, L(c)); d.ellipse([q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10], fill=ORANGE)
                center_text(d, q[0] + 10, q[1] + 70, f"L({c}) = {L(c)}", 26, ORANGE)
        if step >= 2:
            q = mp(3, 14)
            d.line([(q[0] - 200, q[1]), (q[0] + 200, q[1])], fill=GREEN, width=5)
            d.ellipse([q[0] - 13, q[1] - 13, q[0] + 13, q[1] + 13], fill=GREEN, outline=INK, width=2)
            center_text(d, q[0], q[1] + 50, "bottom: slope 0, c = 3, L = 14", 30, GREEN, True)
        x = 1150
        text_block(d, (x, 220), "How well does one centre c fit the data 1, 2, 6? Add up the squared distances:", 32, INK, maxw=680)
        formula(im, (x, 350), r"L(c)=(1-c)^{2}+(2-c)^{2}+(6-c)^{2}", 42, maxw=680)
        formula(im, (x, 440), r"\ \ \ \ \ \ \ =3c^{2}-18c+41", 46, maxw=680)
        if step >= 1:
            text_block(d, (x, 540), "A bowl in one dimension. c = 1 and c = 5 are equally bad (26), so the best c is between them.", 32, GREY, maxw=680)
        if step >= 2:
            formula(im, (x, 700), r"L'(c)=6c-18=0\ \Rightarrow\ c=3", 50, maxw=680)
            text_block(d, (x, 790), "and 3 is exactly the mean of 1, 2, 6: (1 + 2 + 6) / 3", 32, GREEN, maxw=680)
    return p


# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []


# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture one, video three: the math toolkit, based on the first recitation. No prophets and no data here: this is the calculus language almost every later video speaks. We cover derivatives, gradients, finding the lowest point, Jacobians, the chain rule, backpropagation and softmax. No school calculus is needed: we explain every symbol and solve every exercise with small numbers.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "Learning means choosing the setting of some knobs so that the error becomes small.",
        "If we nudge a knob a tiny bit, does the error go up or down, and by how much?",
        "That question is called a derivative. With many knobs it becomes a gradient.",
        "  Answer in this video: exact formulas for it, and how to use them to find the best setting."]),
      "Today's question. Learning means choosing the settings of some knobs so that the error becomes small. If I nudge one knob a tiny amount, does the error go up or down, and by how much? That is a derivative; with many knobs, a gradient. These are the tools of gradient descent, linear and logistic regression, and backpropagation."),
    S(custom("Where we are", p_roadmap(4)),
      "Where are we? Foundations. Videos one and two covered prophets, risk, ERM and PAC. This video is a tool break: pure math, no learning yet. One number in, one out: a derivative. Many in, one out: a gradient. Many in, many out: a Jacobian. The chain rule connects all three. The exercises come from the first recitation and part A of the first home exercise."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/3): the vocabulary", [
        "A function f takes an input and returns an output: f(x) = x^2 turns 3 into 9.",
        "A vector is a list of numbers: x = (3, 4). R^d means 'a list of d real numbers'.",
        "A matrix is a grid of numbers with rows and columns.",
        "The symbol 'to' in f: R^m to R^d means: f eats m numbers and returns d numbers."]),
      "The vocabulary. A function f takes an input and returns an output: f of x equals x squared turns three into nine. A vector is a list of numbers, like three and four; R to the d is the set of all lists of d real numbers. A matrix is a grid of rows and columns. And f from R to the m to R to the d eats m numbers and returns d numbers.",
      chapter="What you need first"),
    S(custom("What you need first (2/3): norm and dot product", p_vectors(0)),
      "A vector is an arrow from the origin. Here x is three and four. Its length, called the norm and written with two vertical bars, comes from Pythagoras: the square root of three squared plus four squared, which is the square root of twenty-five, so five."),
    S(custom("What you need first (2/3): norm and dot product", p_vectors(1)),
      "Another vector, w, is one and two. The dot product of w and x multiplies matching entries and adds: one times three plus two times four is eleven. The little T on w means transpose: it turns a column into a row, so that a row times a column gives one number."),
    S(custom("What you need first (2/3): norm and dot product", p_vectors(2)),
      "The squared norm of x is x dotted with itself: three squared plus four squared, twenty-five. It is the sum of the squares of the entries, and it is everywhere, because squared errors are the most common loss in machine learning."),
    S(custom("What you need first (3/3): sums", p_sumnot(0)),
      "More notation: the big sigma, a sum. It adds the same kind of term while a counter i runs from the start value to the end value. The dot product of w and x is the sum over i from one to d of w i times x i."),
    S(custom("What you need first (3/3): sums", p_sumnot(1)),
      "A tiny case. Take w equal to two, minus one, three, and x equal to four, five, one. The first term, for i equal one, is two times four, which is eight."),
    S(custom("What you need first (3/3): sums", p_sumnot(2)),
      "For i equal two: minus one times five, which is minus five."),
    S(custom("What you need first (3/3): sums", p_sumnot(3)),
      "For i equal three: three times one, which is three."),
    S(custom("What you need first (3/3): sums", p_sumnot(4)),
      "Add them: eight minus five plus three equals six. That is the whole meaning of the sum symbol."),
    S(custom("Matrix times vector", p_matvec(0)),
      "Last ingredient: a matrix times a vector. A has three rows and two columns, x has two numbers. We say A is three by two. The product has one number for every row of A: three numbers."),
    S(custom("Matrix times vector", p_matvec(1)),
      "Output one is row one of A dotted with x: one times three plus two times minus one, which is one."),
    S(custom("Matrix times vector", p_matvec(2)),
      "Output two is row two dotted with x: three times three plus four times minus one, which is five."),
    S(custom("Matrix times vector", p_matvec(3)),
      "Output three is row three dotted with x: five times three plus six times minus one, which is nine."),
    S(custom("Matrix times vector", p_matvec(4)),
      "So A times x is one, five, nine. The shape rule: a three-by-two matrix times a two-by-one vector gives a three-by-one vector. The two inner numbers must match, and disappear. We will check shapes like this all the time; it is the easiest way to catch mistakes."),
]

# ---------------- Chapter 3: Derivatives and partial derivatives ----------------
SCENES += [
    S(bullets("The derivative: an everyday picture", [
        "You drive a car. The odometer says how far you are. The speedometer says how fast the odometer is changing right now.",
        "The derivative is the speedometer of a function: how fast the output changes when the input changes a tiny bit.",
        "Positive: the function goes up. Negative: it goes down. Large: steeply."]),
      "Now the derivative. Think of a car: the odometer tells how far you are, the speedometer how fast the odometer is changing right now. The derivative is the speedometer of a function: how fast the output changes when you change the input by a tiny amount. Positive means up, negative means down, large means steep.",
      chapter="Derivatives and partial derivatives"),
    S(definition(r"d/dx f(x) = limit as a to 0 of ( f(x + a) - f(x) ) / a",
                 "Increase x by a tiny amount a. The output changes from f(x) to f(x + a). The ratio 'change in output divided by change in input' is a slope. Let a shrink to zero and you get the slope at exactly x. This is Definition 2.1 on the recitation slide.",
                 "f(x) = x^2 at x = 3: the ratio is (f(3 + a) - 9) / a = 6 + a, which tends to 6.", title="Derivative (Recitation 1, slide 3)"),
      "The precise definition. The derivative of f at x is the limit, as a goes to zero, of f of x plus a, minus f of x, all over a. In words: increase x by a tiny a, see how much the output changes, and divide by a. That ratio is a slope; letting a shrink to zero gives the slope at exactly x."),
    S(custom("Slope by shrinking nudges", p_slope(1)),
      "With real numbers. The function is x squared, and we stand at x equal three, where the height is nine. Nudge a equal to one: the height becomes sixteen, and the ratio is sixteen minus nine over one, which is seven. That is the slope of the orange line through the two points."),
    S(custom("Slope by shrinking nudges", p_slope(2)),
      "Nudge by a half: the height at three and a half is twelve point two five, and the ratio is three point two five over a half, which is six point five."),
    S(custom("Slope by shrinking nudges", p_slope(3)),
      "Nudge by a tenth: nine point six one minus nine over zero point one is six point one. The secant lines are rotating toward one special line."),
    S(custom("Slope by shrinking nudges", p_slope(4)),
      "In the limit, a goes to zero, and the secant becomes the tangent: the line that just touches the curve. Its slope is exactly six. And six is two times three, which is the rule for x squared. So the derivative of x squared is two x."),
    S(custom("Rules you will need", p_rules(1)),
      "We do not compute limits by hand every time. A few rules are enough. First, the power rule: the derivative of x to the power n is n times x to the power n minus one. So x cubed has slope three x squared."),
    S(custom("Rules you will need", p_rules(2)),
      "Second, a constant factor just comes along: five x squared has slope five times two x, which is ten x."),
    S(custom("Rules you will need", p_rules(3)),
      "Third, a sum is differentiated term by term: x squared plus three x has slope two x plus three."),
    S(custom("Rules you will need", p_rules(4)),
      "Fourth, e to the x is its own derivative, and a constant, anything that does not depend on x, has derivative zero, because it never changes. That last fact will matter most in a moment."),
    S(custom("Many inputs: partial derivatives", p_bowl_view(0)),
      "Real models have many knobs, so we need functions of several numbers: f from R to the d to R. The slide's example: f of x and y equals x squared plus x y plus three y squared. Picture the height of a bowl above the floor; the picture shows the top view, with rings of equal height. The lowest point is at the center."),
    S(custom("Many inputs: partial derivatives", p_bowl_view(1)),
      "Stand at the point x equal one, y equal two. The height is one plus two plus twelve, which is fifteen. Now there are two directions in which we can nudge: x and y. We must ask about each knob separately."),
    S(custom("Many inputs: partial derivatives", p_bowl_view(2)),
      "The partial derivative with respect to x, written with a curly d: nudge x a tiny amount while y stays frozen, and look at the slope. Freezing y means treating it as a constant. The derivative of x squared is two x, of x times y is y, and three y squared is zero. The answer: two x plus y."),
    S(custom("Many inputs: partial derivatives", p_bowl_view(3)),
      "With respect to y, freeze x. Now x squared is a constant, so zero. x times y gives x. And three y squared gives six y. The answer: x plus six y."),
    S(custom("Many inputs: partial derivatives", p_bowl_view(4)),
      "At the point one, two: the x slope is two times one plus two, which is four. The y slope is one plus six times two, which is thirteen."),
    S(definition(r"d f / d x_i = limit as a to 0 of ( f(x + a e_i) - f(x) ) / a",
                 "The partial derivative of f with respect to the i-th input. The vector e_i has a 1 in position i and zeros elsewhere, so x + a e_i means 'add a to the i-th entry only'. Everything else stays fixed. This is Definition 2.2 (slide 5).",
                 "f(x, y) = x^2 + x y + 3 y^2 gives 2x + y for x and x + 6y for y.", title="Partial derivative (Recitation 1, slide 5)"),
      "The precise definition. The partial derivative of f with respect to x i is the same limit, but we add a only to the i-th input. The standard basis vector e i has a one in position i and zeros elsewhere, so x plus a e i adds a to entry i and leaves everything else alone. That is what 'other variables stay constant' means."),
    S(custom("Check the partial derivatives with nudges", p_numcheck(1)),
      "Let's verify with actual nudges at one, two, where f is fifteen. Nudge x by a hundredth: f becomes fifteen point zero four zero one, ratio four point zero one, close to four. Nudge y by a hundredth: f becomes fifteen point one three zero three, ratio thirteen point zero three, close to thirteen."),
    S(custom("Check the partial derivatives with nudges", p_numcheck(2)),
      "Both match. A note from the slide: the max of x one up to x d is also a function of many inputs, but it is not differentiable where two inputs tie for the largest, because the slope jumps. Remember this for the ReLU function in neural networks."),
]

# ---------------- Chapter 4: Gradients ----------------
SCENES += [
    S(bullets("The gradient: an everyday picture", [
        "You stand on a hillside in fog. You can feel the slope under your feet in every direction.",
        "The gradient is the arrow that points straight uphill, and its length says how steep the hill is.",
        "Walking against it is the fastest way down: that is gradient descent (a later video)."]),
      "Now the gradient. Imagine standing on a hillside in thick fog. You cannot see the valley, but you feel the slope under your feet in every direction. The gradient is the arrow pointing straight uphill, its length telling how steep. Walking the opposite way is the fastest way down: that is gradient descent, which will train almost every model in this course.",
      chapter="Gradients"),
    S(definition(r"grad f(x) = ( d f/d x_1, ..., d f/d x_d ) as a column",
                 "Collect all d partial derivatives into one vector. For f = x^2 + xy + 3y^2 it is (2x + y, x + 6y). At the point (1, 2) it is (4, 13). The slide says: at a point x the gradient points in the direction of steepest ascent. This is Definition 2.3 (slide 6).",
                 "At (1, 2) the gradient is the vector (4, 13): go mostly in the y direction.", title="Gradient (Recitation 1, slide 6)"),
      "The gradient of f, written with an upside-down triangle called nabla, is the vector of all the partial derivatives, one per input. For our bowl: two x plus y, and x plus six y; at the point one, two, the vector four, thirteen. The slide claims, and asks us to think why: the gradient points in the direction of steepest ascent."),
    S(custom("Why steepest ascent?", p_steep(1)),
      "Let's see why. Choose a direction u of length one, and walk one tiny step. The function changes by about the gradient dotted with u. Walk east, u equal one, zero: the change is four times one, so four."),
    S(custom("Why steepest ascent?", p_steep(2)),
      "Walk north, u equal zero, one: thirteen. North is much steeper than east, as the gradient entries say."),
    S(custom("Why steepest ascent?", p_steep(3)),
      "Now walk in the direction of the gradient itself, four, thirteen divided by its length, which is about thirteen point six. The rate is the length of the gradient: thirteen point six. That is better than both east and north."),
    S(custom("Why steepest ascent?", p_steep(4)),
      "A sideways direction, perpendicular to the gradient: the rate is zero. You walk along a ring of equal height."),
    S(custom("Why steepest ascent?", p_steep(5)),
      "And the opposite direction gives minus thirteen point six: the steepest descent."),
    S(custom("Why steepest ascent?", p_steep(6)),
      "In general, the dot product of the gradient and u equals the length of the gradient times the cosine of the angle between them. The cosine is at most one, and equals one exactly when the angle is zero. So no direction beats the gradient's own, and minus the gradient is the steepest way down.",
      ),
    S(bullets("Exercise 1 (slide 7): the gradient of w-transpose-x", [
        "Let w be a fixed vector in R^d, and f(x) = w^T x = w1 x1 + ... + wd xd.",
        "Find the gradient of f with respect to x.",
        "Think first: if f = 5 x1 - 2 x2, what is the slope in x1? In x2?"],
        note="Pause and try it yourself before the solution."),
      "The first recitation exercise, slide seven. Let w be fixed, and f of x equal w transpose x: w one times x one plus up to w d times x d. Find the gradient of f. Try it first. A hint: if f is five x one minus two x two, what is the slope in x one, and in x two?"),
]
SCENES += derivation_steps("Exercise 1: gradient of w-transpose-x", [
    (r"f(\mathbf{x})=\mathbf{w}^{\top}\mathbf{x}=\sum_{i=1}^{d}w_i x_i", "write the dot product as a sum",
     "Step one: write the dot product as a sum. f of x equals the sum over i from one to d of w i times x i."),
    (r"\frac{\partial f}{\partial x_j}=\sum_{i=1}^{d}\frac{\partial}{\partial x_j}(w_i x_i)", "differentiate with respect to one chosen input, x_j, term by term",
     "Step two: choose one input, x j, and differentiate the sum term by term, using the sum rule."),
    (r"\frac{\partial}{\partial x_j}(w_i x_i)=\begin{cases}w_j&i=j\\0&i\neq j\end{cases}" if False else r"\frac{\partial}{\partial x_j}(w_i x_i)=w_j\ \ \mathrm{if}\ i=j,\qquad 0\ \ \mathrm{if}\ i\neq j", "only the term with i = j contains x_j; the other terms are constants",
     "Step three: look at each term. Only the term with i equal to j contains x j, and its slope is w j. All the other terms contain other variables, which are treated as constants, so their slopes are zero."),
    (r"\frac{\partial f}{\partial x_j}=w_j\ \ \Longrightarrow\ \ \nabla f(\mathbf{x})=\mathbf{w}", "stack all d partial derivatives: the gradient is w itself",
     "Step four: the j-th partial derivative is w j, for every j. Stacking them gives w. So the gradient of w transpose x is simply w, the same everywhere: the vector version of 'the slope of w times x is w'. With w equal two, minus one, three, the gradient is two, minus one, three."),
], legend=[(r"\mathbf{w}", "fixed vector of weights"), (r"x_j", "the j-th input"), (r"\partial f/\partial x_j", "slope in input j"), (r"\nabla f", "gradient (all slopes)")], size=48)
SCENES += [
    S(bullets("Exercise 2 (slide 8): the gradient of the squared norm", [
        "f(x) = ||x||^2 = x1^2 + x2^2 + ... + xd^2.",
        "Each term involves only one variable, so each partial derivative is a one-variable derivative.",
        "Use the power rule: the slope of x_j^2 is 2 x_j.",
        "  So the gradient is 2x. For x = (3, 4): (6, 8)."],
        note="The gradient of the squared norm is twice the vector itself. The gradient of 1/2 ||x||^2 is x."),
      "Exercise two, slide eight: the gradient of the squared norm. f of x is x one squared plus x two squared, up to x d squared. Each term has one variable, so each partial derivative is ordinary. By the power rule, the slope of x j squared is two x j, and every other term is constant with respect to x j.",
      exam="Gradient of a squared norm: ridge, regression"),
    S(bullets("Exercise 2 (slide 8): the gradient of the squared norm", [
        "f(x) = ||x||^2 = x1^2 + x2^2 + ... + xd^2.",
        "Each term involves only one variable, so each partial derivative is a one-variable derivative.",
        "Use the power rule: the slope of x_j^2 is 2 x_j.",
        "  So the gradient is 2x. For x = (3, 4): (6, 8)."],
        note="The gradient of the squared norm is twice the vector itself. The gradient of 1/2 ||x||^2 is x."),
      "So the j-th partial derivative is two x j, and the gradient is two x. Important for the exam: the gradient of a squared norm appears in every squared-error loss. For three, four it is six, eight, pointing away from the origin: the squared length grows fastest walking outward. A variant: one half of the squared norm has gradient exactly x.",
      exam="Gradient of a squared norm: ridge, regression"),
]
SCENES += pause_question(
    "Let f(x) = ||x||^2 on R^2. What is the gradient at the point x = (1, -2)?",
    ["(1, -2)", "(2, -4)", "(2, 4)", "(5, 5)"], 1,
    "The gradient of ||x||^2 is 2x = (2, -4). It points away from the origin.",
    "Pause and think. f of x is the squared norm in two dimensions. What is its gradient at the point one, minus two? Is it A, one, minus two; B, two, minus four; C, two, four; or D, five, five?",
    "The answer is B. The gradient of the squared norm is two times x, which is two, minus four. Option A would be the gradient of one half the squared norm, and option D is nonsense.")


# ---------------- Chapter 4b: Using derivatives to find a minimum ----------------
SCENES += [
    S(bullets("Using derivatives: where is the bottom?", [
        "A ball rolling in a valley stops where the ground is flat: the slope is zero.",
        "At the lowest point of a smooth function, the derivative (or gradient) is zero.",
        "So: write the loss, take its derivative, set it to zero, solve.",
        "  Careful: zero slope also happens at a top or a saddle. For a bowl shape (positive second derivative) it is a minimum."]),
      "A use of derivatives the course needs again and again: finding the lowest point. A ball in a valley stops where the ground is flat: slope zero. So at the lowest point of a smooth function the derivative is zero, or the gradient is the zero vector. Recipe: write the loss, differentiate, set to zero, solve. But zero slope also happens at a hilltop, so check for a bowl: second derivative positive.",
      chapter="Using derivatives: finding a minimum"),
    S(custom("Best centre for some points", p_minimum(0)),
      "A small example you will meet again in K-means. Three data points on a line: one, two and six, and a single centre c that fits them. The loss L of c adds the squared distances from c to each point. Expanding the brackets gives three c squared, minus eighteen c, plus forty-one."),
    S(custom("Best centre for some points", p_minimum(1)),
      "This is a bowl in one dimension. For c equal one the loss is zero plus one plus twenty-five, which is twenty-six. For c equal five it is sixteen plus nine plus one, also twenty-six. Two equally bad centres, so the best one must lie in between."),
    S(custom("Best centre for some points", p_minimum(2)),
      "Take the derivative: six c minus eighteen, set to zero: c equals three. The loss there is fourteen, the bottom of the bowl. And three is exactly the mean of one, two and six. Important for the exam: this is why the best K-means centre is the mean, and the same set-the-derivative-to-zero step solves the KL question in the lecturer's Moed B, question four, and the ridge regression closed form.",
      exam="Derivative = 0 gives the optimum: K-means mean (Moed B Q1), KL (Q4)"),
]
SCENES += derivation_steps("Why the best centre is the mean (any number of points)", [
    (r"L(c)=\sum_{i=1}^{N}(x_i-c)^{2}", "the loss: squared distances from the centre c to the N points",
     "The same argument works for any number of points. The loss is the sum over i from one to N of x i minus c, squared."),
    (r"L'(c)=\sum_{i=1}^{N}2\,(c-x_i)=2Nc-2\sum_{i=1}^{N}x_i", "the slope of (x_i - c)^2 in c is 2(c - x_i); the sum over N identical c terms gives 2Nc",
     "Differentiate with respect to c. The slope of x i minus c, squared, is two times c minus x i, by the power rule, since x i is a constant. Adding N copies of two c gives two N c, and what is left is minus two times the sum of the points."),
    (r"L'(c^{*})=0\ \Rightarrow\ c^{*}=\frac{1}{N}\sum_{i=1}^{N}x_i", "divide by 2N: the best centre is the average of the points",
     "Set this to zero and divide by two N: the best centre is one over N times the sum of the points, which is simply their average. With one, two, six: nine divided by three is three, as we found."),
    (r"L''(c)=2N>0\ \Rightarrow\ \mathrm{a\ minimum}", "the second derivative is positive: bowl shape, so this is the minimum",
     "And the second derivative, the slope of the slope, is two N, which is positive. So the function is a bowl, and the point where the slope is zero is its minimum, not a maximum."),
], legend=[(r"c", "the centre we are choosing"), (r"x_i", "the i-th data point"), (r"N", "number of data points"), (r"L(c)", "total squared distance")], size=42)


# ---------------- Chapter 6: Mix-ups and summary ----------------
SCENES += [
    None,
    None,
    None,
]



from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

R1 = "Recitations/Recitation 1 2026-27 (1).pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"


PANEL = PANEL2


# ======================================================================
# generic drawing helpers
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

def matrix(im, d, x, y, M, cw=120, ch=70, size=40, colors=None, fills=None, bracket=GREY, row_labels=None):
    """Draw a matrix of LaTeX/number entries with brackets. colors/fills: dicts {(i,j): colour}. Returns bbox."""
    r, c = len(M), len(M[0])
    h, w = r * ch, c * cw
    for (i, j), col in (fills or {}).items():
        d.rounded_rectangle([x + 14 + j * cw + 4, y + i * ch + 4, x + 14 + (j + 1) * cw - 4, y + (i + 1) * ch - 4], radius=10, fill=col)
    d.line([(x + 14, y), (x, y), (x, y + h), (x + 14, y + h)], fill=bracket, width=4)
    d.line([(x + w + 14, y), (x + w + 28, y), (x + w + 28, y + h), (x + w + 14, y + h)], fill=bracket, width=4)
    for i in range(r):
        for j in range(c):
            col = (colors or {}).get((i, j), INK)
            formula(im, (x + 14 + j * cw + cw / 2, y + i * ch + ch / 2), [(str(M[i][j]), col)], size, "mm", maxw=cw - 14)
    return (x, y, x + w + 28, y + h)

def axes_panel(d, rect, xr, yr, xticks=(), yticks=(), tick_fs=22):
    x0, y0, x1, y1 = rect
    mp = lambda x, y: (x0 + (x - xr[0]) / (xr[1] - xr[0]) * (x1 - x0), y1 - (y - yr[0]) / (yr[1] - yr[0]) * (y1 - y0))
    d.rounded_rectangle(rect, radius=14, fill=PANEL, outline=EDGE, width=2)
    if xr[0] <= 0 <= xr[1]:
        d.line([mp(0, yr[0]), mp(0, yr[1])], fill=DIM, width=3)
    if yr[0] <= 0 <= yr[1]:
        d.line([mp(xr[0], 0), mp(xr[1], 0)], fill=DIM, width=3)
    for t in xticks:
        p = mp(t, max(yr[0], 0) if yr[0] <= 0 <= yr[1] else yr[0])
        center_text(d, p[0], p[1] + 24, str(t), tick_fs, GREY)
    for t in yticks:
        p = mp(max(xr[0], 0) if xr[0] <= 0 <= xr[1] else xr[0], t)
        center_text(d, p[0] - 26, p[1], str(t), tick_fs, GREY)
    return mp

def plot_fn(d, mp, fn, xr, color=CYAN, width=5, n=200):
    pts = [mp(xr[0] + (xr[1] - xr[0]) * i / n, fn(xr[0] + (xr[1] - xr[0]) * i / n)) for i in range(n + 1)]
    d.line(pts, fill=color, width=width, joint="curve")

def clipped_line(d, mp, p, slope, x_lo, x_hi, y_lo, y_hi, color, width=4):
    """Line through world point p with given slope, drawn only inside the world window."""
    xs = [x_lo, x_hi]
    pts = []
    for x in xs:
        y = p[1] + slope * (x - p[0])
        if y > y_hi:
            x = p[0] + (y_hi - p[1]) / slope; y = y_hi
        elif y < y_lo:
            x = p[0] + (y_lo - p[1]) / slope; y = y_lo
        pts.append(mp(x, y))
    d.line(pts, fill=color, width=width)

def fbowl(x, y): return x * x + x * y + 3 * y * y

def bowl_panel(im, d, rect, win=(-3, 3, -3, 3), marks=None):
    """Contour map of f(x,y) = x^2 + x y + 3 y^2 drawn with numpy (a top view of the bowl)."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    X, Y = np.meshgrid(np.linspace(win[0], win[1], w), np.linspace(win[3], win[2], h))
    V = X * X + X * Y + 3 * Y * Y
    G = np.sqrt((2 * X + Y) ** 2 + (X + 6 * Y) ** 2) + 1e-6
    t = np.clip(V / 48.0, 0, 1)[..., None]
    c0 = np.array(PANEL, dtype=float); c1 = np.array(PALE_PU, dtype=float)
    arr = c0 * (1 - t) + c1 * t
    pw = (win[1] - win[0]) / w
    for L in (1, 3, 6, 10, 15, 21, 28, 36, 45):
        m = np.abs(V - L) / G < pw * 1.4
        arr[m] = np.array(GREY, dtype=float)
    sub = Image.fromarray(arr.astype(np.uint8))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=14, fill=255)
    im.paste(sub, (x0, y0), mask)
    d.rounded_rectangle(rect, radius=14, outline=EDGE, width=2)
    mp = lambda x, y: (x0 + (x - win[0]) / (win[1] - win[0]) * w, y1 - (y - win[2]) / (win[3] - win[2]) * h)
    d.line([mp(win[0], 0), mp(win[1], 0)], fill=DIM, width=2)
    d.line([mp(0, win[2]), mp(0, win[3])], fill=DIM, width=2)
    return mp


# ======================================================================
# diagrams
# ======================================================================
def p_roadmap(step):
    def p(d, im):
        cards = [("One number in, one out", r"f:\mathbb{R}\to\mathbb{R}", r"f(x)=x^{2}", "the DERIVATIVE: one slope", CYAN),
                 ("Many numbers in, ONE out", r"f:\mathbb{R}^{d}\to\mathbb{R}", r"f(x,y)=x^{2}+xy+3y^{2}", "the GRADIENT: a slope for each input", TEAL),
                 ("Many in, MANY out", r"f:\mathbb{R}^{m}\to\mathbb{R}^{d}", r"f(\mathbf{x})=A\mathbf{x}", "the JACOBIAN: a table of slopes", ORANGE)]
        for i, (t, typ, ex, nm, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 220, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 245), t, font=font(36, True), fill=c)
            formula(im, (x + 280, 400), typ, 70, "mm", maxw=500)
            formula(im, (x + 280, 540), ex, 56, "mm", maxw=500)
            text_block(d, (x + 280, 650), nm, 40, INK, True, maxw=500, align="center")
            if i < min(step, 3) - 1: arrow(d, (x + 565, 540), (x + 595, 540), c, 5, 14)
        if step >= 4:
            caption_box(d, "Chain rule: how to differentiate a function inside a function. It connects all three.", 900, 1000)
    return p

def p_vecvec(step):
    """Bipartite picture: inputs x1..xm on the left, outputs f1..fd on the right; each line is one partial derivative."""
    def p(d, im, hl=None):
        xs = [(260, 380), (260, 660)]
        fs = [(760, 300), (760, 520), (760, 740)]
        for i, fp in enumerate(fs):
            for j, xp in enumerate(xs):
                on = hl == (i, j)
                d.line([xp, fp], fill=(ORANGE if on else DIM), width=(8 if on else 2))
        for j, xp in enumerate(xs):
            circle(d, xp, 46, PALE_TE, CYAN, 4, f"x{j + 1}", 34)
        for i, fp in enumerate(fs):
            circle(d, fp, 46, PALE_RE, PINK, 4, f"f{i + 1}", 34)
        center_text(d, 260, 250, "inputs (m = 2)", 30, CYAN, True)
        center_text(d, 760, 190, "outputs (d = 3)", 30, PINK, True)
        sym = [[r"\frac{\partial f_%d}{\partial x_%d}" % (i + 1, j + 1) for j in range(2)] for i in range(3)]
        fills = {}
        if hl: fills = {hl: PALE_OR}
        if step >= 3: fills = {(i, j): (PALE_RE if i == 1 else CARD) for i in range(3) for j in range(2)}
        matrix(im, d, 1050, 330, sym, 270, 130, 54, fills=fills)
        center_text(d, 1350, 270, "the Jacobian: 3 rows, 2 columns", 30, ORANGE, True)
        if step >= 3:
            center_text(d, 1350, 770, "row i = the gradient of f_i, laid on its side", 30, PINK, True)
    return p

def p_vecvec_step(step, hl):
    pp = p_vecvec(step)
    return lambda d, im: pp(d, im, hl)

def p_axjac(step):
    def p(d, im):
        text_block(d, (100, 170), "f(x) = A x, where A is a d by m matrix. Output i is the dot product of row i of A with x.", 34, INK, True, maxw=1700)
        A = [["1", "2"], ["3", "4"], ["5", "6"]]
        formula(im, (100, 270), r"f_1=1\,x_1+2\,x_2,\qquad f_2=3\,x_1+4\,x_2,\qquad f_3=5\,x_1+6\,x_2", 56, maxw=1700)
        if step >= 1:
            sym = [[r"\partial f_%d/\partial x_%d" % (i + 1, j + 1) for j in range(2)] for i in range(3)]
            matrix(im, d, 160, 430, [["1", "2"], ["3", "4"], ["5", "6"]], 120, 90, 52, colors={(0, 0): CYAN, (0, 1): CYAN, (1, 0): PINK, (1, 1): PINK, (2, 0): TEAL, (2, 1): TEAL})
            formula(im, (560, 565), r"=\ J_{\mathbf{x}}(f)\ =\ A", 64, "lm", maxw=700)
        if step >= 2:
            box(d, (1000, 420, 1830, 700), "", fill=CARD, outline=ORANGE, width=3)
            text_block(d, (1030, 440), "Row 1 is the gradient of f1 = 1 x1 + 2 x2, which by the w-transpose-x rule is the vector (1, 2).\nSame for rows 2 and 3.", 32, INK, maxw=770)
        if step >= 3:
            caption_box(d, "The Jacobian of x -> A x is A itself, at every x. Matrix version of: the slope of c x is c.", 820, 930)
    return p

def p_sigma_jac(step):
    def p(d, im):
        formula(im, (100, 200), r"f(\sigma)=(\ \sigma_1\sigma_2,\ \ \sigma_1^{2}+\sigma_2^{2},\ \ \sigma_1\ )^{\top}", 62, maxw=1700)
        text_block(d, (100, 300), "Two inputs, three outputs. Take each output and differentiate it with respect to each input.", 34, GREY, maxw=1700)
        sym = [[r"\sigma_2", r"\sigma_1"], [r"2\sigma_1", r"2\sigma_2"], [r"1", r"0"]]
        matrix(im, d, 160, 420, sym, 180, 110, 56, colors={(0, 0): CYAN, (0, 1): CYAN, (1, 0): PINK, (1, 1): PINK, (2, 0): TEAL, (2, 1): TEAL})
        if step >= 1:
            arrow(d, (620, 540), (780, 540), ORANGE, 6, 20)
            center_text(d, 700, 490, "put in (1, 2)", 26, ORANGE)
            matrix(im, d, 820, 420, [["2", "1"], ["2", "4"], ["1", "0"]], 140, 110, 56, colors={(0, 0): CYAN, (0, 1): CYAN, (1, 0): PINK, (1, 1): PINK, (2, 0): TEAL, (2, 1): TEAL})
        if step >= 2:
            text_block(d, (1250, 420), "Row 1: slopes of sigma1 times sigma2\nRow 2: slopes of the sum of squares\nRow 3: slopes of sigma1 alone: 1 and 0 (it ignores sigma2)", 32, INK, maxw=580)
        if step >= 3:
            caption_box(d, "This is exactly the Jacobian used in Exercise 1, question 1.2. Keep it: we use it again at the end of the chain-rule chapter.", 800, 920, 32)
    return p

def p_gears(step):
    def p(d, im):
        text_block(d, (100, 170), "h(x) = (x^2 + 1)^3 is a chain: first u = x^2 + 1, then h = u^3.   Take x = 1.", 36, INK, True, maxw=1700)
        pos = [(200, 440), (760, 440), (1320, 440)]
        box(d, (100, 380, 340, 500), "x = 1", fill=PALE_TE, outline=CYAN, size=44, bold=True)
        box(d, (660, 380, 900, 500), "u = 2", fill=PALE_PU, outline=PURPLE, size=44, bold=True)
        box(d, (1220, 380, 1460, 500), "h = 8", fill=PALE_RE, outline=PINK, size=44, bold=True)
        arrow(d, (340, 440), (660, 440), CYAN, 6, 22)
        arrow(d, (900, 440), (1220, 440), PINK, 6, 22)
        center_text(d, 500, 395, "u = x^2 + 1", 32, GREY)
        center_text(d, 1060, 395, "h = u^3", 32, GREY)
        if step >= 1:
            center_text(d, 500, 545, "du/dx = 2x = 2", 32, CYAN, True)
        if step >= 2:
            center_text(d, 1060, 545, "dh/du = 3u^2 = 12", 32, PINK, True)
        if step >= 3:
            formula(im, (960, 650), r"\frac{dh}{dx}=\frac{dh}{du}\cdot\frac{du}{dx}=12\cdot 2=24", 76, "mm", maxw=1600)
        if step >= 4:
            text_block(d, (100, 780), "Nudge test: x from 1 to 1.001 moves u by 0.002 (2 times as much), which moves h by about 0.024 (12 times that). Direct computation: h(1.001) is about 8.024. Slope 24. Correct.", 34, INK, maxw=1700)
    return p

def p_dims(step):
    def p(d, im):
        m, dd, k = 2, 3, 4
        u = 100
        x0, y0 = 300, 300
        d.rectangle([x0, y0, x0 + dd * u, y0 + m * u], fill=PALE_RE, outline=PINK, width=4)
        center_text(d, x0 + dd * u / 2, y0 + m * u / 2, "J of f", 40, PINK, True)
        d.rectangle([x0 + dd * u + 130, y0 - 0, x0 + dd * u + 130 + k * u, y0 + dd * u], fill=PALE_TE, outline=CYAN, width=4)
        center_text(d, x0 + dd * u + 130 + k * u / 2, y0 + dd * u / 2, "J of g", 40, CYAN, True)
        center_text(d, x0 + dd * u + 65, y0 + m * u / 2, "times", 30, GREY)
        if step >= 1:
            center_text(d, x0 + dd * u / 2, y0 - 36, "d columns (outputs of g)", 28, PINK)
            d.text((x0 - 130, y0 + 10), "m rows", font=font(28), fill=PINK)
            center_text(d, x0 + dd * u + 130 - 80, y0 + dd * u / 2 - 160 + 0 - 40, "", 20, GREY)
            d.text((x0 + dd * u + 40, y0 + dd * u + 14), "d rows", font=font(28), fill=CYAN)
            center_text(d, x0 + dd * u + 130 + k * u / 2, y0 - 36, "k columns (inputs of g)", 28, CYAN)
        if step >= 2:
            rx = x0 + dd * u + 130 + k * u + 150
            d.text((rx - 60, y0 + 60), "=", font=font(60, True), fill=INK)
            d.rectangle([rx + 20, y0, rx + 20 + k * u, y0 + m * u], fill=PALE_PU, outline=PURPLE, width=4)
            center_text(d, rx + 20 + k * u / 2, y0 + m * u / 2, "J of f after g", 36, PURPLE, True)
            center_text(d, rx + 20 + k * u / 2, y0 - 36, "k columns", 28, PURPLE)
            d.text((rx + 20 - 120, y0 + 40), "m rows", font=font(28), fill=PURPLE)
        if step >= 3:
            formula(im, (960, 740), r"(m\times d)\,(d\times k)=(m\times k)", 80, "mm", maxw=1500)
            text_block(d, (960, 800), "the two middle numbers d must agree, and they disappear", 36, GREY, align="center")
        if step >= 4:
            box(d, (100, 860, W - 100, 990), "Careful: the outer Jacobian is evaluated at g(x), the INNER function's output, not at x.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_sqgraph(step):
    def p(d, im):
        text_block(d, (100, 170), "f(x) = ||A x - y||^2   with x in R^k, y in R^d, A a d by k matrix.", 36, INK, True, maxw=1700)
        box(d, (100, 330, 360, 450), "x   (k numbers)", fill=PALE_TE, outline=CYAN, size=34)
        box(d, (620, 330, 940, 450), "g = A x - y   (d numbers)", fill=PALE_PU, outline=PURPLE, size=32)
        box(d, (1200, 330, 1500, 450), "f = ||g||^2   (one number)", fill=PALE_RE, outline=PINK, size=32)
        arrow(d, (360, 390), (620, 390), CYAN, 6, 22); arrow(d, (940, 390), (1200, 390), PINK, 6, 22)
        if step >= 1:
            center_text(d, 490, 470, "inner: g(x) = A x - y", 30, CYAN, True)
            formula(im, (490, 570), [(r"J_{\mathbf{x}}(g)=A", CYAN)], 56, "mm", maxw=500)
            center_text(d, 490, 640, "d by k: the minus y is a constant, it vanishes", 26, GREY, maxw=460)
        if step >= 2:
            center_text(d, 1070, 470, "outer: phi(g) = ||g||^2", 30, PINK, True)
            formula(im, (1070, 570), [(r"J_{\mathbf{g}}(\phi)=(2\mathbf{g})^{\top}", PINK)], 56, "mm", maxw=560)
            center_text(d, 1070, 640, "1 by d: a row (from the gradient 2g)", 26, GREY, maxw=500)
        if step >= 3:
            formula(im, (960, 760), r"J_{\mathbf{x}}(f)=2\,(A\mathbf{x}-\mathbf{y})^{\top}A\ \ \ (1\times k)", 62, "mm", maxw=1700)
        if step >= 4:
            formula(im, (960, 880), [(r"\nabla f(\mathbf{x})=(J_{\mathbf{x}}(f))^{\top}=2A^{\top}(A\mathbf{x}-\mathbf{y})", GREEN)], 66, "mm", maxw=1700)
            text_block(d, (960, 960), "(k by 1: a column, one slope for each of the k inputs)", 28, GREY, align="center")
    return p

def p_numsq(step):
    def p(d, im):
        text_block(d, (100, 170), "A = [[1, 2], [3, 4]],  y = (1, 1),  at the point x = (1, 1).", 38, INK, True, maxw=1700)
        matrix(im, d, 130, 280, [["1", "2"], ["3", "4"]], 110, 80, 46)
        formula(im, (420, 360), r"\mathbf{x}=\binom{1}{1}", 50, "lm")
        if step >= 1:
            text_block(d, (130, 480), "Residual:  g = A x - y", 34, CYAN, True)
            formula(im, (130, 540), r"A\mathbf{x}=\binom{3}{7},\qquad \mathbf{g}=A\mathbf{x}-\mathbf{y}=\binom{2}{6}", 54, maxw=1200)
        if step >= 2:
            text_block(d, (130, 650), "Transpose of A (rows become columns):", 34, PINK, True)
            matrix(im, d, 800, 640, [["1", "3"], ["2", "4"]], 110, 80, 46, colors={(0, 0): PINK, (0, 1): PINK, (1, 0): PINK, (1, 1): PINK})
        if step >= 3:
            formula(im, (130, 830), r"2A^{\top}\mathbf{g}=2\binom{1\cdot 2+3\cdot 6}{2\cdot 2+4\cdot 6}=2\binom{20}{28}=\binom{40}{56}", 54, maxw=1300)
        if step >= 4:
            box(d, (1180, 280, 1830, 640), "", fill=CARD, outline=GREEN, width=3)
            d.text((1205, 295), "Direct check", font=font(32, True), fill=GREEN)
            formula(im, (1500, 400), r"f=(x_1+2x_2-1)^2+(3x_1+4x_2-1)^2", 36, "mm", maxw=600)
            formula(im, (1500, 480), r"\partial_1 f=2\cdot 2\cdot 1+2\cdot 6\cdot 3=40", 40, "mm", maxw=600)
            formula(im, (1500, 560), r"\partial_2 f=2\cdot 2\cdot 2+2\cdot 6\cdot 4=56", 40, "mm", maxw=600)
    return p

def p_hq1(step):
    def p(d, im):
        text_block(d, (100, 170), "Exercise 1, questions 1.1 and 1.2:  h(s) = 1/2 ||f(s) - y||^2   with f from before, s = (1, 2), y = (1, 1, 1).", 34, INK, True, maxw=1700)
        formula(im, (960, 330), [(r"\nabla h(\sigma)=J_\sigma(f)^{\top}\,(f(\sigma)-\mathbf{y})", GREEN)], 70, "mm", maxw=1700)
        if step >= 1:
            formula(im, (130, 450), r"f(\sigma)=\begin{pmatrix}2\\5\\1\end{pmatrix}\ \ \Rightarrow\ \ f-\mathbf{y}=(1,\ 4,\ 0)" if False else r"f(\sigma)=(2,\ 5,\ 1),\qquad f(\sigma)-\mathbf{y}=(1,\ 4,\ 0)", 54, maxw=1600)
        if step >= 2:
            text_block(d, (130, 560), "Jacobian at (1, 2), transposed (3 columns):", 32, CYAN, True)
            matrix(im, d, 130, 610, [["2", "2", "1"], ["1", "4", "0"]], 110, 80, 46)
            formula(im, (560, 690), r"\cdot\ \ (1,4,0)^{\top}", 50, "lm")
        if step >= 3:
            formula(im, (130, 800), r"=\binom{2\cdot 1+2\cdot 4+1\cdot 0}{1\cdot 1+4\cdot 4+0\cdot 0}=\binom{10}{17}", 64, maxw=1500)
        if step >= 4:
            box(d, (1150, 600, 1830, 920), "", fill=PALE_OR, outline=ORANGE, width=3)
            text_block(d, (1175, 615), "Watch the factor. The 1/2 is there so the gradient of 1/2 ||g||^2 is just g (not 2g). And the norm is SQUARED: do not differentiate it like a plain length.", 30, INK, maxw=620)
    return p

def p_backprop(step):
    # step: 0 forward only; 1..4 backward stages
    def p(d, im):
        N = {"w0": (140, 300), "x0": (140, 430), "m0": (380, 365), "w1": (140, 600), "x1": (140, 730), "m1": (380, 665),
             "p0": (600, 515), "w2": (620, 770), "p1": (900, 590), "c": (1180, 590), "inv": (1460, 590)}
        vals = {"w0": 1, "x0": 3, "w1": 2, "x1": -2, "w2": -1, "m0": 3, "m1": -4, "p0": -1, "p1": -2, "c": -1, "inv": -1}
        ops = {"m0": "*", "m1": "*", "p0": "+", "p1": "+", "c": "+1", "inv": "1/x"}
        edges = [("w0", "m0"), ("x0", "m0"), ("w1", "m1"), ("x1", "m1"), ("m0", "p0"), ("m1", "p0"), ("p0", "p1"), ("w2", "p1"), ("p1", "c"), ("c", "inv")]
        for a, b in edges:
            arrow(d, N[a], N[b], DIM, 3, 14)
        for k, c in N.items():
            if k in ops:
                circle(d, c, 40, PALE_PU, PURPLE, 4, ops[k], 30)
            else:
                circle(d, c, 36, PALE_TE, CYAN, 4, k, 28)
        # forward values (green) above/below nodes
        for k, c in N.items():
            center_text(d, c[0], c[1] - 58, f"{vals[k]}", 30, GREEN, True)
        center_text(d, 1460, 660, "output = -1", 28, GREEN)
        d.text((100, 150), "green = forward value,  pink = gradient of the output", font=font(28), fill=GREY)
        # backward gradients on edges
        G = {1: [("c", "inv", "A", "-1"), ("p1", "c", "B", "-1")],
             2: [("p0", "p1", "C", "-1"), ("w2", "p1", "F", "-1")],
             3: [("m0", "p0", "D", "-1"), ("m1", "p0", "E", "-1")],
             4: [("w0", "m0", "J", "-3"), ("x0", "m0", "I", "-1"), ("w1", "m1", "H", "2"), ("x1", "m1", "G", "-2")]}
        for s in range(1, step + 1):
            for a, b, nm, v in G[s]:
                mx, my = (N[a][0] + N[b][0]) / 2, (N[a][1] + N[b][1]) / 2
                box(d, (mx - 62, my - 30, mx + 62, my + 30), f"{nm} = {v}", fill=PALE_PK, outline=PINK, size=28, color=PINK, bold=True, radius=12)
        notes = ["Forward pass: compute the values left to right.", "1/x node: local slope -1/x^2 = -1 at x = -1. So A = 1 * (-1) = -1. The +1 node has slope 1, so B = -1.",
                 "A plus node copies the incoming gradient to both inputs: C = -1 and F = -1.", "Again a plus node: D = -1, E = -1.",
                 "A times node: each input gets the upstream gradient times the OTHER input. J = -1 * 3 = -3, I = -1 * 1 = -1, H = -1 * (-2) = 2, G = -1 * 2 = -2."]
        text_block(d, (100, 870), notes[step], 32, INK, True, maxw=1700)
    return p

def p_softmax(step):
    def p(d, im):
        xs = [0, 1, 2]; e = [1.0, math.e, math.e ** 2]; Z = sum(e); S = [v / Z for v in e]
        text_block(d, (100, 170), "Scores x = (0, 1, 2)  ->  probabilities S = e^x / (sum of e^x)", 36, INK, True)
        for i in range(3):
            x = 200 + i * 260
            d.rectangle([x, 700 - 40 * xs[i] - 10, x + 100, 700], fill=PALE_TE, outline=CYAN, width=3)
            center_text(d, x + 50, 735, f"x{i + 1} = {xs[i]}", 28, CYAN)
            if step >= 1:
                hh = S[i] * 420
                d.rectangle([x + 110, 700 - hh, x + 210, 700], fill=PALE_RE, outline=PINK, width=3)
                center_text(d, x + 160, 700 - hh - 24, f"{S[i]:.3f}", 28, PINK, True)
        d.line([(180, 700), (1000, 700)], fill=DIM, width=3)
        if step >= 1:
            text_block(d, (100, 800), "probabilities add to 1: 0.090 + 0.245 + 0.665", 32, GREY)
        if step >= 2:
            J = [[S[i] * ((1 if i == j else 0) - S[j]) for j in range(3)] for i in range(3)]
            Ms = [[f"{J[i][j]:.3f}" for j in range(3)] for i in range(3)]
            fills = {(i, i): PALE_TE for i in range(3)}
            matrix(im, d, 1100, 330, Ms, 210, 110, 48, fills=fills, colors={(i, j): (CYAN if i == j else PINK) for i in range(3) for j in range(3)})
            center_text(d, 1430, 280, "Jacobian of softmax at this x", 30, ORANGE, True)
        if step >= 3:
            text_block(d, (1100, 700), "Diagonal (blue): S_i (1 - S_i), positive.\nOff-diagonal (pink): -S_i S_j, negative.\nEvery row adds to 0.", 30, INK, maxw=720)
            center_text(d, 1430, 860, "row 1: 0.082 - 0.022 - 0.060 = 0", 28, GREEN, True)
    return p



# ======================================================================
# SCENES
# ======================================================================
S = Scene


# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    None,
    None,
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    None,
]

# ---------------- Chapter 5: Jacobians ----------------
SCENES += [
    S(bullets("The Jacobian: an everyday picture", [
        "A mixing desk has a few sliders (inputs) and a few output meters.",
        "Each meter reacts to each slider by a different amount. Write all these reactions in a table.",
        "That table of 'how much does output i react to input j' is the Jacobian."]),
      "Next, the Jacobian. Picture a mixing desk: sliders as inputs, output meters. Each meter reacts to each slider by a different amount. Write all the reactions in a table, one row per meter and one column per slider: that is the Jacobian, the gradient idea extended to many outputs.",
      chapter="Jacobians"),
    S(custom("Functions with many outputs", p_vecvec_step(0, None)),
      "A function with several outputs, from R to the m to R to the d, is d ordinary functions stacked: f of x is f one of x up to f d of x. Here two inputs feed three outputs. A warning: on slide nine the input size is m and the output d, but on slide twelve the roles change. Always check which is input and which is output."),
    S(definition(r"J_x(f) = the d-by-m matrix whose (i, j) entry is d f_i / d x_j",
                 "Row i is the gradient of the i-th output f_i, written as a row. Column j says how every output reacts to input j. For a function with ONE output, the Jacobian is the gradient laid on its side: a 1-by-m row. This is Definition 2.4 (slide 10).",
                 "Shape: (number of outputs) rows by (number of inputs) columns.", title="Jacobian (Recitation 1, slide 10)"),
      "The definition. The Jacobian of f is a matrix with d rows, one per output, and m columns, one per input. Entry i, j is the partial derivative of output i with respect to input j. So row i is the gradient of f i, as a row. With one output, the Jacobian is a single row: the gradient on its side. Shape: outputs by inputs."),
    S(custom("Reading the Jacobian", p_vecvec_step(1, (0, 0))),
      "In the picture each line between an input and an output is one partial derivative. The first cell of the matrix, row one and column one, says how much output one reacts to a nudge of input one."),
    S(custom("Reading the Jacobian", p_vecvec_step(2, (1, 1))),
      "Row two and column two: how much output two reacts to input two. Each cell is one line in the diagram."),
    S(custom("Reading the Jacobian", p_vecvec_step(3, None)),
      "And a whole row is the gradient of one output. The highlighted row two is the gradient of f two, with respect to both inputs."),
    S(bullets("Slide 11: the Jacobian of f(x) = A x", [
        "A is a d-by-m matrix, x has m numbers, so f(x) = A x has d numbers.",
        "Output i is f_i(x) = (row i of A) times x.",
        "By Exercise 1, the gradient of (row i)x is row i itself.",
        "  So row i of the Jacobian is row i of A, and the Jacobian is A."],
        note="Solve it yourself for A = [[1,2],[3,4],[5,6]] first."),
      "Slide eleven: the Jacobian of f of x equals A x, with A a d by m matrix. Output i is row i of A dotted with x. By the first exercise, the gradient of a dot product with a fixed row is that row. So row i of the Jacobian is row i of A: the Jacobian is A. Now with numbers."),
    S(custom("Jacobian of A x, with numbers", p_axjac(0)),
      "Take A with rows one two, three four, five six. The three outputs are f one equals x one plus two x two, f two equals three x one plus four x two, and f three equals five x one plus six x two."),
    S(custom("Jacobian of A x, with numbers", p_axjac(1)),
      "Differentiate each output with respect to each input. In f one, the slope in x one is one and in x two is two. In f two: three and four. In f three: five and six. The Jacobian is exactly the matrix A."),
    S(custom("Jacobian of A x, with numbers", p_axjac(2)),
      "That is no accident: row one of the Jacobian is the gradient of one x one plus two x two, which by the earlier exercise is the vector one, two. Same for the other rows."),
    S(custom("Jacobian of A x, with numbers", p_axjac(3)),
      "So the Jacobian of x to A x is A, at every point. This is the matrix version of a familiar fact: the slope of c times x is c."),
    S(custom("A non-linear example (Exercise 1, Part A)", p_sigma_jac(0)),
      "A non-linear example from the first home exercise. Two inputs sigma one and sigma two, three outputs: sigma one times sigma two, sigma one squared plus sigma two squared, and sigma one. Output one: sigma two and sigma one. Output two: two sigma one and two sigma two. Output three is just sigma one: one and zero, since it ignores sigma two."),
    S(custom("A non-linear example (Exercise 1, Part A)", p_sigma_jac(1)),
      "At the point sigma equal one, two, put the numbers in: the first row is two, one. The second row is two, four. The third row is one, zero. This is a three by two matrix, three outputs by two inputs, as the shape rule demands."),
    S(custom("A non-linear example (Exercise 1, Part A)", p_sigma_jac(2)),
      "Read the rows: each is the gradient of one output. Row three, one and zero, says that the third output rises one for one with sigma one and is deaf to sigma two."),
    S(custom("A non-linear example (Exercise 1, Part A)", p_sigma_jac(3)),
      "Keep this matrix. In the chain rule chapter, we will use it to finish question one of the exercise."),
]

# ---------------- Chapter 6: Chain rule ----------------
SCENES += [
    S(bullets("The chain rule: an everyday picture", [
        "Gears: gear A turns gear B twice as fast, and gear B turns gear C three times as fast. Then A turns C six times as fast.",
        "Chained rates multiply.",
        "The chain rule says: the slope of a function inside a function is the product of the slopes of the two steps."]),
      "The most important tool: the chain rule. Think of gears. Gear A turns B twice as fast, and B turns C three times as fast, so A turns C six times as fast: the rates multiply. The chain rule says the same for functions: the slope of the whole is the product of the slopes of the steps. Neural networks are long chains of functions, which is what makes training them possible.",
      chapter="The chain rule"),
    S(custom("Chain rule in one variable (slide 12)", p_gears(0)),
      "The one-variable theorem: if h of x equals f of g of x, then h prime of x equals f prime of g of x, times g prime of x. An example from the recitation notes: h of x equals x squared plus one, all cubed. Two steps: u equals x squared plus one, then h equals u cubed. At x equal one, u is two and h is eight."),
    S(custom("Chain rule in one variable (slide 12)", p_gears(1)),
      "The first step has slope two x, which is two at x equal one."),
    S(custom("Chain rule in one variable (slide 12)", p_gears(2)),
      "The second step has slope three u squared. Careful: it is evaluated at u, the output of the first step, which is two. So twelve."),
    S(custom("Chain rule in one variable (slide 12)", p_gears(3)),
      "Multiply: twelve times two is twenty-four. In the symbols: three times x squared plus one squared, times two x, which at x equal one is three times four times two, twenty-four."),
    S(custom("Chain rule in one variable (slide 12)", p_gears(4)),
      "A sanity check with a real nudge: moving x from one to one point zero zero one moves u by point zero zero two and h by about point zero two four, so slope twenty-four. The rule works."),
    S(custom("Chain rule for vectors (slide 12)", p_dims(0)),
      "The vector version, Theorem 2.2. Let g map R to the k into R to the d, and f map R to the d into R to the m. Then f of g of x has the Jacobian of f at g of x, times the Jacobian of g at x: a matrix product, so the shapes must fit."),
    S(custom("Chain rule for vectors (slide 12)", p_dims(1)),
      "The Jacobian of f is m by d: m outputs, d inputs. The Jacobian of g is d by k. The d inputs of f are exactly the d outputs of g, so the shapes line up."),
    S(custom("Chain rule for vectors (slide 12)", p_dims(2)),
      "The product has the number of rows of the first and the number of columns of the second: m by k. That is the Jacobian of the composite: m outputs, k inputs."),
    S(custom("Chain rule for vectors (slide 12)", p_dims(3)),
      "In one line: m by d, times d by k, gives m by k. If the middle numbers do not match, you wrote the product in the wrong order. Checking shapes is your best friend in this course."),
    S(custom("Chain rule for vectors (slide 12)", p_dims(4)),
      "One detail that is easy to forget: the outer Jacobian is evaluated at g of x, the inner function's output, not at x. In the one-variable example, the slope three u squared used u equal two, not x equal one.",
      exam="Chain rule with Jacobians: dimensions and where each is evaluated"),
    S(bullets("Slide 13: the gradient of ||A x - y||^2", [
        "A is d-by-k, x in R^k, y in R^d. Find the gradient of f(x) = ||A x - y||^2.",
        "This is the squared error of a linear model: the loss of linear regression (video 10).",
        "Plan: split f into the inner step g(x) = A x - y and the outer step phi(g) = ||g||^2, find both Jacobians, multiply."],
        note="We solve it step by step, then check the answer with numbers."),
      "Slide thirteen brings everything together: the gradient of f of x equals the squared norm of A x minus y, with A a d by k matrix, x with k numbers and y fixed with d numbers. This is the squared error of a linear model, the loss of linear regression in video ten. The plan: split f into an inner and an outer step, find each Jacobian, multiply."),
    S(custom("Solving slide 13", p_sqgraph(0)),
      "The input x has k numbers. The inner step g computes A x minus y, a list of d numbers. The outer step takes the squared norm of g, one number. Two steps in a chain."),
    S(custom("Solving slide 13", p_sqgraph(1)),
      "Inner Jacobian first. By the A x example, the Jacobian of A x is A. The constant y has no x in it, so its slope is zero and it disappears. So the Jacobian of g with respect to x is A, a d by k matrix."),
    S(custom("Solving slide 13", p_sqgraph(2)),
      "Outer Jacobian. By exercise two, the gradient of the squared norm is two g. A Jacobian of a one-output function is the gradient laid on its side, so it is two g transposed, a one by d row."),
    S(custom("Solving slide 13", p_sqgraph(3)),
      "Chain rule: multiply, outer evaluated at g of x, times inner. The Jacobian of f is two times A x minus y, transposed, times A. Shapes: one by d, times d by k, gives one by k. A row, as it should be for a one-output function."),
    S(custom("Solving slide 13", p_sqgraph(4)),
      "The gradient is the transpose of that row. Transposing a product reverses the order and transposes each factor: two times A transposed, times A x minus y: a k by one column, one slope per input. Important for the exam: setting it to zero gives the closed form of linear and ridge regression; the same differentiate-and-set-to-zero pattern appears in K-means and in the lecturer's Moed B KL question.",
      exam="Gradient of ||Ax - y||^2 = 2 A^T (Ax - y); derivative = 0"),
    S(custom("Check it with numbers", p_numsq(0)),
      "Let's test the formula with small numbers. Take A equal to one two, three four, y equal one, one, and the point x equal one, one."),
    S(custom("Check it with numbers", p_numsq(1)),
      "First A x: one plus two is three, three plus four is seven. Subtract y: the residual g is two, six."),
    S(custom("Check it with numbers", p_numsq(2)),
      "The transpose of A swaps rows and columns: one, three, then two, four."),
    S(custom("Check it with numbers", p_numsq(3)),
      "Multiply: first entry one times two plus three times six equals twenty, second entry two times two plus four times six equals twenty-eight. Times two: forty, fifty-six."),
    S(custom("Check it with numbers", p_numsq(4)),
      "Direct check: f is x one plus two x two minus one, squared, plus three x one plus four x two minus one, squared. The derivative with respect to x one is two times two times one plus two times six times three: forty. With respect to x two: eight plus forty-eight, fifty-six. Same answer. A diagonal matrix A equal to diag one, two gives zero, four."),
    S(custom("Exercise 1, Part A: questions 1.1 and 1.2", p_hq1(0)),
      "We finish the home exercise, part A. Question one point one: h of sigma is one half of the squared norm of f of sigma minus y, with f mapping a vector to a vector. Find the gradient of h with the Jacobian of f. Slide thirteen again: the outer function has gradient g, the inner, f minus y, has the Jacobian of f. So the gradient is the Jacobian of f transposed, times f of sigma minus y."),
    S(custom("Exercise 1, Part A: questions 1.1 and 1.2", p_hq1(1)),
      "Question one point two: evaluate it at sigma equal one, two, with y equal one, one, one. f of sigma is sigma one times sigma two, which is two; sigma one squared plus sigma two squared, which is five; and sigma one, which is one. So f is two, five, one, and f minus y is one, four, zero."),
    S(custom("Exercise 1, Part A: questions 1.1 and 1.2", p_hq1(2)),
      "The Jacobian at this point is the matrix we computed: two one, two four, one zero. Its transpose has three columns: two, two, one in the first row and one, four, zero in the second."),
    S(custom("Exercise 1, Part A: questions 1.1 and 1.2", p_hq1(3)),
      "Multiply by the vector one, four, zero. First entry: two times one, plus two times four, plus one times zero: ten. Second entry: one times one plus four times four plus zero: seventeen. The gradient is ten, seventeen."),
    S(custom("Exercise 1, Part A: questions 1.1 and 1.2", p_hq1(4)),
      "A common slip: forgetting that the norm is squared, and differentiating it like a plain length. The one half cancels the two that comes from the square, so the gradient of one half the squared norm is just g. The answer is the vector ten, seventeen, which also matches a numerical check with small nudges."),
]
SCENES += pause_question(
    "g maps R^4 to R^3 and f maps R^3 to R^2. What is the shape of the Jacobian of f(g(x))?",
    ["3 by 3", "2 by 4", "4 by 2", "3 by 4"], 1,
    "J_f is 2 by 3 and J_g is 3 by 4. Product: (2 by 3)(3 by 4) = 2 by 4: outputs by inputs of the composite.",
    "Pause and think. The inner function g maps four numbers to three numbers, and the outer function f maps three numbers to two numbers. What is the shape of the Jacobian of f of g of x? Is it A, three by three; B, two by four; C, four by two; or D, three by four?",
    "The answer is B. The Jacobian of f is two by three, the Jacobian of g is three by four, and the product is two by four: two outputs by four inputs. The middle three disappears.")
SCENES += [
    S(bullets("The chain rule on a computational graph", [
        "Backpropagation = the chain rule applied node by node, from the output backwards.",
        "Each node multiplies the gradient arriving from the right by its own local slope.",
        "plus node: copies the gradient. times node: swaps the other input in. 1/x node: slope -1/x^2."]),
      "Another use of the chain rule, on exams. A neural network is a chain of simple operations, and backpropagation, video fourteen, applies the chain rule node by node, from the output backwards. Each node multiplies the gradient from its right by its local slope. A plus node copies the gradient to both inputs. A times node gives each input the gradient times the other input. A one over x node has slope minus one over x squared. Now the lecturer's Moed A, question four.", chapter="Backprop on a graph"),
    S(custom("Moed A, question 4: forward pass", p_backprop(0)),
      "The graph computes one over one plus the quantity w zero x zero plus w one x one plus w two. With w zero one, x zero three, w one two, x one minus two, and w two minus one. Forward: the products are three and minus four, their sum is minus one, adding w two gives minus two, adding one gives minus one, and one over that is minus one.",
      exam="Moed A Q4: backprop on a graph"),
    S(custom("Moed A, question 4: backward pass", p_backprop(1)),
      "Backward. The output's gradient with respect to itself is one. The one over x node has local slope minus one over x squared, which at x equal minus one is minus one. So the gradient entering it, A, is minus one. The plus one node has slope one, so B is also minus one.",
      exam="Moed A Q4: backprop on a graph"),
    S(custom("Moed A, question 4: backward pass", p_backprop(2)),
      "The next node is a plus: a plus node copies the gradient to both inputs, so C and F are both minus one.",
      exam="Moed A Q4: backprop on a graph"),
    S(custom("Moed A, question 4: backward pass", p_backprop(3)),
      "Another plus node: D and E are both minus one.",
      exam="Moed A Q4: backprop on a graph"),
    S(custom("Moed A, question 4: backward pass", p_backprop(4)),
      "The multiplication nodes. For w zero and x zero: upstream minus one times the other input. J, for w zero, is minus one times three: minus three. I, for x zero, is minus one. For w one and x one: H is minus one times minus two: two; G is minus one times two: minus two. These match the official answers: A to F minus one, G minus two, H two, I minus one, J minus three.",
      exam="Moed A Q4: backprop on a graph"),
]

# ---------------- Chapter 7: Softmax Jacobian ----------------
SCENES += [
    S(bullets("Softmax: from scores to probabilities", [
        "A classifier produces a list of scores x1, ..., xd (one per class), possibly negative and not adding to 1.",
        "Softmax turns them into probabilities: S_j(x) = e^{x_j} / (e^{x_1} + ... + e^{x_d}).",
        "All outputs lie between 0 and 1 and add up to exactly 1. Bigger score = bigger probability.",
        "It is a function R^d to R^d, so its derivative is a Jacobian: a d-by-d matrix."]),
      "The last tool: softmax, which turns scores into probabilities. A classifier gives each class a score, possibly negative. Softmax raises e to each score and divides by the total, so every output is between zero and one and they add up to one. It maps R to the d into R to the d, so its derivative is a d by d Jacobian, central for logistic regression and neural networks.",
      chapter="The softmax Jacobian"),
    S(custom("Softmax with numbers", p_softmax(0)),
      "With the scores zero, one, two, the exponentials are one, two point seven two, and seven point three nine, and their total is eleven point one one."),
    S(custom("Softmax with numbers", p_softmax(1)),
      "The probabilities are zero point zero nine, zero point two four five, and zero point six six five. They add up to one, and the biggest score has the biggest share."),
]
SCENES += derivation_steps("Exercise 1, question 2: the softmax Jacobian", [
    (r"S_i=\frac{e^{x_i}}{Z},\qquad Z=\sum_{l=1}^{d}e^{x_l}", "Z is the shared denominator: the sum of all the exponentials",
     "We need the entry in row i and column j: how output i reacts to score j. Call the denominator Z, the sum of all the exponentials, so S i is e to the x i divided by Z."),
    (r"\frac{\partial Z}{\partial x_j}=e^{x_j}", "only the term e^(x_j) of Z depends on x_j",
     "When we nudge x j, only one term of Z changes, the one with e to the x j, so the derivative of Z with respect to x j is e to the x j."),
    (r"\frac{\partial S_i}{\partial x_j}=\frac{\delta_{ij}\,e^{x_i}\,Z-e^{x_i}\,e^{x_j}}{Z^{2}}", "quotient rule: (top' times bottom minus top times bottom') over bottom squared; the top e^(x_i) has slope e^(x_i) if i = j, else 0",
     "The quotient rule: the derivative of top over bottom is the derivative of the top times the bottom, minus the top times the derivative of the bottom, all over the bottom squared. The derivative of e to the x i with respect to x j is e to the x i if i equals j and zero otherwise: delta i j times e to the x i."),
], legend=[(r"S_i", "softmax output i (a probability)"), (r"Z", "sum of all e^{x_l}"), (r"\delta_{ij}", "1 if i = j, else 0"), (r"\mathrm{diag}(S)", "matrix with S on its diagonal")], size=50)
SCENES += derivation_steps("Exercise 1, question 2: the two cases", [
    (r"\frac{\partial S_i}{\partial x_j}=\frac{\delta_{ij}\,e^{x_i}\,Z-e^{x_i}\,e^{x_j}}{Z^{2}}", "the quotient-rule line from before; now we split it into two cases",
     "Now take the line we just got, and split it into two cases: the diagonal, where i equals j, and the off-diagonal, where they differ."),
    (r"i=j:\ \ \frac{e^{x_i}Z-e^{2x_i}}{Z^{2}}=S_i\,(1-S_i)", "diagonal entries: split the fraction",
     "On the diagonal, where i equals j, we get e to the x i times Z, minus e to the two x i, over Z squared. Split into two fractions: S i minus S i squared, which is S i times one minus S i. This is positive."),
    (r"i\neq j:\ \ \frac{-e^{x_i}e^{x_j}}{Z^{2}}=-S_i\,S_j", "off-diagonal entries: the first term is 0",
     "Off the diagonal, the first term is zero, and we are left with minus e to the x i times e to the x j over Z squared, which is minus S i times S j. This is negative: raising the score of class j steals probability from class i."),
    (r"J_S(\mathbf{x})=\mathrm{diag}(S)-S\,S^{\top}\ \ \Longleftrightarrow\ \ \frac{\partial S_i}{\partial x_j}=S_i(\delta_{ij}-S_j)", "one formula for both cases: delta_ij is 1 when i = j and 0 otherwise",
     "Both cases fit one formula: the Jacobian is the diagonal matrix of S minus the outer product of S with itself. Equivalently, the entry is S i times delta i j minus S j, with delta i j one when i equals j and zero otherwise. Every row adds to zero, because the outputs always add up to one."),
], legend=[(r"S_i", "softmax output i (a probability)"), (r"Z", "sum of all e^{x_l}"), (r"\delta_{ij}", "1 if i = j, else 0"), (r"\mathrm{diag}(S)", "matrix with S on its diagonal")], size=44)
SCENES += [
    S(custom("The softmax Jacobian with numbers", p_softmax(2)),
      "With our numbers, S equals zero point zero nine, zero point two four five, zero point six six five. The diagonal entries: zero point zero nine times zero point nine one, which is zero point zero eight two; then zero point one eight five, and zero point two two three."),
    S(custom("The softmax Jacobian with numbers", p_softmax(3)),
      "Off the diagonal the entries are negative: row one is minus zero point zero two two and minus zero point zero six. Row one adds up to zero point zero eight two minus zero point zero two two minus zero point zero six, which is zero. Every row and column sums to zero."),
]


# ---------------- Chapter 6: Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "Gradient = a column of d numbers. Jacobian of a scalar function = the same numbers as a ROW. Transposing is the last step.",
        "Jacobian shape: OUTPUTS by INPUTS. Chain rule: evaluate the outer Jacobian at g(x), not at x, and check (m by d)(d by k).",
        "The 'squared' in ||g||^2 matters: gradient of ||g||^2 is 2g, of 1/2 ||g||^2 is g.",
        "The Jacobian of A x is A; the gradient of ||A x - y||^2 is 2 A^T (A x - y), with the A TRANSPOSED.",
        "Softmax Jacobian: diagonal S_i (1 - S_i) is positive, off-diagonal -S_i S_j is negative, rows sum to 0."]),
      "Common mix-ups. The gradient is a column; for a scalar function the Jacobian is the same numbers as a row. In a partial derivative the other variables are constants: they vanish alone, but stay as multipliers in x times y. The Jacobian has outputs as rows and inputs as columns; evaluate the outer one at g of x. The squared norm of g has gradient two g, half of it g; the squared-error gradient uses A transposed. Zero slope can be a maximum.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Derivative: slope of f(x). Partial derivative: slope in one input, others frozen. Gradient: all partials in a column, points uphill.",
        "grad(w^T x) = w, grad ||x||^2 = 2x. Minimum: set the derivative to zero (best centre = the mean).",
        "Jacobian: d-by-m table of d f_i / d x_j; row i = gradient of output i. J(A x) = A.",
        "Chain rule: J(f of g) = J_f(g(x)) times J_g(x). Shapes (m by d)(d by k).",
        "Gradient of ||A x - y||^2 = 2 A^T (A x - y). Gradient of 1/2 ||f(s) - y||^2 = J_f^T (f(s) - y).",
        "Backprop: plus copies, times swaps in the other input, 1/x has slope -1/x^2. Softmax Jacobian = diag(S) - S S^T."]),
      "Summary. A derivative is the slope of a one-variable function; a partial derivative, the slope in one input with the others frozen; the gradient collects them in a column pointing uphill. The gradient of w transpose x is w, of the squared norm two x. A zero derivative finds the lowest point: the best centre is the mean. Row i of the Jacobian is the gradient of output i. The chain rule multiplies Jacobians, the outer one at the inner output. Backprop is the chain rule node by node. The softmax Jacobian is diagonal of S minus S S transpose."),
    S(bullets("Answer from memory before video 4", [
        "1. What is the gradient, where does it point, and what is the best single centre for points under squared distance?",
        "2. Jacobian shape and the chain rule with shapes. Derive the gradient of ||A x - y||^2 in two steps; which matrix is transposed?",
        "3. State the backprop rule for a plus node, a times node and a 1/x node."]),
      "Before video four, from memory. One: what is the gradient, where does it point, and what is the best single centre for points under squared distance? Two: the Jacobian shape, the chain rule with shapes, and the gradient of the squared norm of A x minus y in two steps. Three: the backprop rules for plus, times and one over x. See you in video four: nearest neighbors."),
]




SCENES = [s for s in SCENES if s is not None]

# ---- tails of the old parts (selected below) ----
_QUESTIONS_A = [
    {'q': 'f(x, y) = x^2 + x y + 3 y^2. What is the partial derivative of f with respect to x?',
     'options': ['2x + y', 'x + 6y', '2x + 6y', 'x^2 + 3'],
     'answer': 0,
     'explain': 'Freeze y (it is a constant): the slope of x^2 is 2x, the slope of x y is y, and 3 y^2 is a constant (0). So 2x + y. At (1, 2) this is 4.'},
    {'q': 'f(x) = 3x^2 + 5x. What is the slope of f at x = 2?',
     'options': ['11', '12', '17', '22'],
     'answer': 2,
     'explain': 'Power rule and sum rule: f\'(x) = 6x + 5. At x = 2: 12 + 5 = 17.'},
    {'q': 'The gradient of f(x) = w^T x with respect to x is:',
     'options': ['x', 'w^T', 'w', '0'],
     'answer': 2,
     'explain': 'f = sum of w_i x_i. Only the term w_j x_j contains x_j, so the j-th partial derivative is w_j. The gradient is the vector w (Recitation 1, slide 7).'},
    {'q': 'What is the gradient of f(x) = ||x||^2 at x = (3, 4)?',
     'options': ['(3, 4)', '(6, 8)', '(9, 16)', '25'],
     'answer': 1,
     'explain': 'The gradient of ||x||^2 = x1^2 + ... + xd^2 is 2x, so (6, 8). It points away from the origin (Recitation 1, slide 8).',
     'exam': True},
    {'q': 'At a point x, in which direction does the gradient of f point?',
     'options': ['The direction of steepest descent', 'The direction in which f is constant', 'The direction of steepest ascent', 'Towards the minimum of f'],
     'answer': 2,
     'explain': 'The rate of change in a unit direction u is grad(f) . u = ||grad f|| cos(theta), largest when u is parallel to the gradient. Minus the gradient is steepest descent.'},
    {'q': 'A is a 3 by 2 matrix and x has 2 numbers. What is A x?',
     'options': ['One number', 'A vector with 2 numbers', 'A vector with 3 numbers', 'A 3 by 2 matrix'],
     'answer': 2,
     'explain': 'Each of the 3 rows of A is dotted with x, giving 3 numbers. Shape rule: (3 by 2)(2 by 1) = (3 by 1).'},
    {'q': 'Which single centre c minimises the sum of squared distances to the data points 2, 4 and 9?',
     'options': ['4', '5', '5.5', '9'],
     'answer': 1,
     'explain': 'L(c) = sum (x_i - c)^2 has derivative 2Nc - 2 sum x_i, which is zero at the mean: (2 + 4 + 9) / 3 = 5. This is why the K-means centre is the cluster mean (like 2026 Moed B, Q1).',
     'exam': True},
    {'q': 'The derivative of a smooth function is zero at a point. Which is TRUE?',
     'options': ['It is certainly a minimum', 'It is certainly a maximum', 'It could be a minimum, a maximum or a saddle: check the second derivative or the shape', 'The function is constant'],
     'answer': 2,
     'explain': 'Zero slope only says the ground is flat there. A bowl (positive second derivative) gives a minimum; a hill gives a maximum.'},
    {'q': 'Derive the gradient of f(x) = w^T x for w in R^d, one line per step, and give it for w = (2, -1, 3).',
     'open': True,
     'explain': 'f = sum_i w_i x_i. Differentiate with respect to x_j: only the term i = j contains x_j, giving w_j; the other terms are constants (slope 0). Stack all j: the gradient is w, at every point. For w = (2, -1, 3) it is (2, -1, 3). (Recitation 1, slide 7.)'},
    {'q': 'Explain why the gradient points in the direction of steepest ascent, using the example f(x, y) = x^2 + x y + 3 y^2 at (1, 2) where the gradient is (4, 13).',
     'open': True,
     'explain': 'In a unit direction u the function changes at the rate grad(f) . u = ||grad f|| cos(theta). East gives 4, north gives 13, the gradient direction gives sqrt(4^2 + 13^2) = 13.6, the sideways direction gives 0 and the opposite gives -13.6. cos(theta) is largest (1) when u is parallel to the gradient, so no direction beats it, and minus the gradient is steepest descent.'},
]

_EXAM_FOCUS_A = [
    "The gradient of a squared norm: grad ||x||^2 = 2x, and grad(w^T x) = w. These are the building blocks of every squared-error loss in the course.",
    "Derivative = 0 finds the optimum: the best centre under squared distance is the mean (K-means, 2026 Moed B Q1), and the same step solves the KL question (Moed B Q4) and ridge regression.",
    "The gradient points to steepest ascent, so gradient descent walks against it (used in videos 9 to 12 and every neural network).",
]

_EXAM_PRACTICE_A = [
    "2026 Moed B, Question 4 (exams/IML_2026_Moed_B.pdf): KL divergence of a Gaussian fitted to a uniform, set the derivative to zero to find mu and sigma squared (11 points); official answer: exams/IML_2026_Moed_B_Answer.pdf",
    "2026 Moed B, Question 1 (exams/IML_2026_Moed_B.pdf): K-means, one step; the update step is the 'best centre is the mean' fact from this video; official answer: exams/IML_2026_Moed_B_Answer.pdf",
]

_RECITATION_PRACTICE_A = [
    "Recitation 1, slide 5: partial derivatives of f(x, y) = x^2 + x y + 3 y^2; redo with f(x, y) = x^2 y + 3y at (2, 1) and check with a nudge of 0.001.",
    "Recitation 1, slide 7: gradient of w^T x; slide 8: gradient of ||x||^2. Redo both with your own small vectors and check by hand.",
    "Self-check: find the best centre for the data 1, 3, 4, 8 by setting the derivative of the sum of squared distances to zero (answer 4).",
]

_CHEATSHEET_A = [
    "Norm ||x|| = sqrt(x1^2 + ... + xd^2). Dot product w^T x = sum w_i x_i (ONE number). Matrix times vector: row i of A dotted with x; shape (d x m)(m x 1) = (d x 1).",
    "Derivative: f'(x) = lim (f(x+a) - f(x))/a. Power rule (x^n)' = n x^(n-1); constants have slope 0; sums go term by term; (e^x)' = e^x.",
    "Partial derivative df/dx_i: nudge only x_i, treat all other variables as constants. f = x^2 + xy + 3y^2: df/dx = 2x + y, df/dy = x + 6y (at (1,2): 4 and 13).",
    "Gradient: grad f = (df/dx_1, ..., df/dx_d)^T, points to steepest ascent (rate = |grad f| cos(angle)); -grad f is steepest descent.",
    "grad(w^T x) = w.   grad ||x||^2 = 2x.   grad (1/2 ||x||^2) = x.",
    "Minimum of a smooth function: set the derivative (gradient) to zero, check the bowl shape (second derivative > 0).",
    "Best single centre under squared distance: L(c) = sum (x_i - c)^2, L'(c) = 2Nc - 2 sum x_i = 0, so c = mean.",
]

_FLASHCARDS_A = [
    {'front': 'Definition of the derivative of f at x?', 'back': "f'(x) = limit as a to 0 of (f(x+a) - f(x)) / a: the slope when x is nudged a tiny amount.", 'exam': False},
    {'front': 'What is a partial derivative?', 'back': 'The derivative with respect to one input x_i while all other inputs are held constant.', 'exam': False},
    {'front': 'What is the gradient of f: R^d -> R and what does it point to?', 'back': 'The column (df/dx_1, ..., df/dx_d). It points to the direction of steepest ascent; its length is the steepness. Minus the gradient is steepest descent.', 'exam': False},
    {'front': 'Why is the gradient the steepest direction?', 'back': 'The rate in unit direction u is grad f . u = |grad f| cos(theta), which is largest when theta = 0.', 'exam': False},
    {'front': 'grad of w^T x? grad of ||x||^2?', 'back': 'w, and 2x. (And grad of 1/2 ||x||^2 = x.)', 'exam': True},
    {'front': 'How do you find where a smooth function is smallest?', 'back': 'Compute the derivative (gradient), set it to zero, solve; check it is a minimum (second derivative positive). Used for K-means centres, KL and ridge.', 'exam': True},
    {'front': 'Best single centre c for points x_1..x_N under squared distance?', 'back': 'L(c) = sum (x_i - c)^2; L\'(c) = 2Nc - 2 sum x_i = 0 gives c = mean of the points; L\'\'(c) = 2N > 0 so it is a minimum.', 'exam': True},
    {'front': 'Norm and dot product of x = (3, 4) and w = (1, 2)?', 'back': '||x|| = sqrt(9 + 16) = 5; w^T x = 1*3 + 2*4 = 11; ||x||^2 = x^T x = 25.', 'exam': False},
    {'front': 'Shape rule for matrix times vector?', 'back': '(d by m) times (m by 1) = (d by 1): the inner numbers must match and disappear. Output i = row i of A dotted with x.', 'exam': False},
    {'front': 'Power rule, constant rule, sum rule?', 'back': '(x^n)\' = n x^(n-1); a constant has slope 0 and a constant factor comes along; (f + g)\' = f\' + g\'.', 'exam': False},
]


# Exercise 3 links (added from notes/exercise3.md)
_RECITATION_PRACTICE_A = list(_RECITATION_PRACTICE_A) + ["Exercise 3, Sec 4: compute the gradient of f(x,y)=(x-3)^2+(y-5)^2 for the GD update"]

_QUESTIONS_B = [
    {'q': 'f maps R^2 to R^3. What is the shape of its Jacobian?',
     'options': ['2 by 3', '3 by 2', '3 by 3', '1 by 6'],
     'answer': 1,
     'explain': 'The Jacobian has one row per output and one column per input: 3 rows (outputs) by 2 columns (inputs).'},
    {'q': 'What is the Jacobian of f(x) = A x, where A is a d by m matrix?',
     'options': ['A^T', 'A', 'x', '2A'],
     'answer': 1,
     'explain': 'Row i of the Jacobian is the gradient of (row i of A) x, which is row i of A. So the Jacobian is A, at every point (Recitation 1, slide 11).'},
    {'q': 'The gradient of f(x) = ||A x - y||^2 with respect to x is:',
     'options': ['2 A (A x - y)', '2 A^T (A x - y)', '2 (A x - y)^T A^T', '(A x - y)^T A'],
     'answer': 1,
     'explain': 'Chain rule: outer Jacobian (2g)^T times inner Jacobian A gives the row 2 (A x - y)^T A; its transpose is the gradient 2 A^T (A x - y), a column. (Recitation 1, slide 13; the loss of linear regression.)',
     'exam': True},
    {'q': 'A is 3 by 4, x is in R^4 and y is in R^3. What is the shape of the gradient of ||A x - y||^2 with respect to x?',
     'options': ['3 by 1', '1 by 3', '4 by 1', '4 by 3'],
     'answer': 2,
     'explain': '2 A^T (A x - y): A^T is 4 by 3 and (A x - y) is 3 by 1, so the result is 4 by 1: one slope for each of the 4 inputs.'},
    {'q': 'In the chain rule J(f o g)(x) = J_f(?) J_g(x), where is the Jacobian of the outer function f evaluated?',
     'options': ['At x', 'At g(x)', 'At f(x)', 'At 0'],
     'answer': 1,
     'explain': 'The outer function receives the OUTPUT of the inner one, so its slope is taken at g(x). In h = (x^2 + 1)^3 the slope 3 u^2 uses u = x^2 + 1.',
     'exam': True},
    {'q': 'In a computational graph, a node z = a * b receives the gradient 5 from the right. a = 2, b = -3. What are the gradients sent to a and b?',
     'options': ['5 and 5', '-15 and 10', '10 and -15', '-3 and 2'],
     'answer': 1,
     'explain': 'A times node sends to each input the upstream gradient times the OTHER input: to a: 5 * (-3) = -15; to b: 5 * 2 = 10. (Like 2026 Moed A, Q4.)',
     'exam': True},
    {'q': 'A 1/x node receives the upstream gradient 3 and its input value is x = 2. What gradient does it send to its input?',
     'options': ['3/2', '-3/4', '-3/2', '3/4'],
     'answer': 1,
     'explain': 'Local slope of 1/x is -1/x^2 = -1/4. Multiply by the upstream gradient: 3 * (-1/4) = -3/4. (Like 2026 Moed A, Q4.)',
     'exam': True},
    {'q': 'In the softmax Jacobian, what is the entry dS_i/dx_j for i different from j?',
     'options': ['S_i (1 - S_j)', '- S_i S_j', 'S_i S_j', '0'],
     'answer': 1,
     'explain': 'Off the diagonal: -e^{x_i} e^{x_j} / Z^2 = -S_i S_j (negative: raising the score of class j takes probability from class i). The diagonal is S_i (1 - S_i).'},
    {'q': 'Compute the gradient of h(s) = 1/2 ||f(s) - y||^2 in terms of the Jacobian J of f at s. Then evaluate it when J = [[2,1],[2,4],[1,0]] (rows), f(s) = (2,5,1), y = (1,1,1).',
     'open': True,
     'explain': 'The outer function 1/2 ||g||^2 has gradient g; the inner f - y has Jacobian J. So grad h = J^T (f(s) - y). Here f - y = (1, 4, 0), J^T = [[2,2,1],[1,4,0]], so grad h = (2*1 + 2*4 + 1*0, 1*1 + 4*4 + 0) = (10, 17). (Exercise 1, questions 1.1 and 1.2.)'},
    {'q': 'Explain, with the example h(x) = (x^2 + 1)^3, why the chain rule multiplies the two slopes, and why 3u^2 must be evaluated at u = x^2 + 1.',
     'open': True,
     'explain': 'A change of dx in x changes u = x^2 + 1 by (2x) dx, and a change du in u changes h = u^3 by (3u^2) du, evaluated at the CURRENT value of u. So dh = 3u^2 * 2x dx. At x = 1: u = 2, slope = 3*4*2 = 24, which a nudge test confirms (h(1.001) is about 8.024).'},
]

_EXAM_FOCUS_B = [
    "Gradient of the squared error: grad ||A x - y||^2 = 2 A^T (A x - y), derived by the chain rule with shapes checked. It leads to the closed form of linear and ridge regression (2026 Moed B Q11).",
    "The chain rule on a computational graph: plus node copies the gradient, times node sends the upstream gradient times the other input, 1/x node has slope -1/x^2 (2026 Moed A, Q4, 10 points, full backprop).",
    "Know the Jacobian shape (outputs by inputs), the chain rule for Jacobians with shapes (m by d)(d by k), and that the outer Jacobian is evaluated at g(x).",
]

_EXAM_PRACTICE_B = [
    "2026 Moed A, Question 4 (exams/IML_2026_Moed_A.pdf): backpropagation on a computational graph with *, +, +1 and 1/x nodes (10 points); official answer: exams/IML_2026_Moed_A_Answer.pdf",
    "2026 Moed B, Question 11 (exams/IML_2026_Moed_B.pdf): ridge closed form and its SGD alternative; uses the gradient of the squared error from this video (full topic is video 10); official answer: exams/IML_2026_Moed_B_Answer.pdf",
    "2026 Moed B, Question 2 (exams/IML_2026_Moed_B.pdf): vanishing and exploding gradients in an RNN; the repeated product of Jacobians is the chain rule from this video (video 15 and later); official answer: exams/IML_2026_Moed_B_Answer.pdf",
]

_RECITATION_PRACTICE_B = [
    "Recitation 1, slide 11: Jacobian of A x; slide 13: gradient of ||A x - y||^2. Redo each with your own small numbers and check with a nudge of 0.001.",
    "Exercise 1, Part A, questions 1.1 and 1.2 (gradient of 1/2 ||f(s) - y||^2 and its value (10, 17)), and question 2 (the softmax Jacobian). Redo the softmax Jacobian for the scores (0, 0, 0) and check that rows sum to 0 (answer: diagonal 2/9, off-diagonal -1/9).",
    "Self-check: replay the Moed A question 4 graph with w0 = 2, x0 = 1, w1 = 1, x1 = 1, w2 = 0 and check dL/dw0 with a nudge.",
]

_CHEATSHEET_B = [
    "Jacobian of f: R^m -> R^d is d x m, entry (i,j) = df_i/dx_j, row i = gradient of f_i. J(Ax) = A. For scalar f, J = (grad f)^T.",
    "Chain rule: (f o g)' = f'(g(x)) g'(x); J_x(f o g) = J_{g(x)}(f) J_x(g), shapes (m x d)(d x k) = (m x k). Outer Jacobian evaluated at g(x).",
    "grad ||Ax - y||^2 = 2 A^T (Ax - y) (shape k x 1). With the 1/2: A^T (Ax - y). Closed form: set it to zero.",
    "grad of 1/2 ||f(s) - y||^2 = J_f(s)^T (f(s) - y). Example: J = [[2,1],[2,4],[1,0]], f - y = (1,4,0) gives (10, 17).",
    "Computational graph: + copies the gradient; * sends gradient times the OTHER input; 1/x has local slope -1/x^2. Moed A Q4: A..F = -1, G = -2, H = 2, I = -1, J = -3.",
    "Softmax S_i = e^{x_i} / sum e^{x_l}; J = diag(S) - S S^T; dS_i/dx_j = S_i (delta_ij - S_j); every row sums to 0.",
]

_FLASHCARDS_B = [
    {'front': 'Shape and meaning of the Jacobian of f: R^m -> R^d?', 'back': 'd x m matrix; entry (i, j) = df_i/dx_j; row i is the gradient of output i written as a row.', 'exam': True},
    {'front': 'Jacobian of f(x) = A x?', 'back': 'A itself (A is d x m), at every x.', 'exam': False},
    {'front': 'Jacobian of a function with ONE output?', 'back': 'A 1 x m row: the gradient laid on its side (transpose).', 'exam': False},
    {'front': 'Chain rule for Jacobians?', 'back': 'J_x(f o g) = J_{g(x)}(f) J_x(g). Shapes (m x d)(d x k) = m x k. Outer Jacobian is evaluated at g(x).', 'exam': True},
    {'front': 'Gradient of ||Ax - y||^2 (derivation in two steps)?', 'back': 'Inner g = Ax - y, J = A. Outer phi = ||g||^2, J = (2g)^T. Product 2(Ax-y)^T A; transpose: gradient = 2 A^T (Ax - y).', 'exam': True},
    {'front': 'Gradient of 1/2 ||f(s) - y||^2?', 'back': 'J_f(s)^T (f(s) - y). Example: J = [[2,1],[2,4],[1,0]], f - y = (1,4,0) gives (10, 17).', 'exam': False},
    {'front': 'Backprop rules for plus, times and 1/x nodes?', 'back': 'Plus: copy the upstream gradient to both inputs. Times: upstream gradient times the other input. 1/x: multiply by -1/x^2.', 'exam': True},
    {'front': 'Moed A Q4 answers (w0=1, x0=3, w1=2, x1=-2, w2=-1)?', 'back': 'A to F = -1, G = -2 (dL/dx1), H = 2 (dL/dw1), I = -1 (dL/dx0), J = -3 (dL/dw0).', 'exam': True},
    {'front': 'Softmax and its Jacobian?', 'back': 'S_i = e^{x_i}/sum_l e^{x_l}. J = diag(S) - S S^T: diagonal S_i(1 - S_i), off-diagonal -S_i S_j, rows sum to 0.', 'exam': False},
    {'front': 'Why do the rows of the softmax Jacobian sum to 0?', 'back': 'The outputs always add up to 1, so a nudge of any x_j cannot change their total: the changes sum to 0.', 'exam': False},
]


QUESTIONS = [_QUESTIONS_A[i] for i in (0, 2, 3, 4, 6, 9)] + [_QUESTIONS_B[i] for i in (0, 2, 4, 5, 6, 7, 8, 9)]
CHEATSHEET = _CHEATSHEET_A + _CHEATSHEET_B
EXAM_FOCUS = _EXAM_FOCUS_A + _EXAM_FOCUS_B
EXAM_PRACTICE = _EXAM_PRACTICE_A + _EXAM_PRACTICE_B
RECITATION_PRACTICE = _RECITATION_PRACTICE_A + _RECITATION_PRACTICE_B
FLASHCARDS = [c for i, c in enumerate(_FLASHCARDS_A) if i != 9] + [c for i, c in enumerate(_FLASHCARDS_B) if i != 2]
