from engine import *
from PIL import Image, ImageDraw
import math, re

OLDR = "Recitations/Week 7 Recap.pdf"
NEWR = "Recitations/Week 7 Recap (26 Nov).pdf"

VIDEO = {
    "id": "vR7a-week7-recap-layer2",
    "number": 5.8,
    "label": "R7a",
    "lecture": 2,
    "lecture_title": "Week 7 Recap",
    "group": "Recitation 7",
    "title": "Week 7 Recap: Layer 2 problems (ALOHA, CSMA/CD, backoff, error detection)",
    "subtitle": "Every shared-channel and error-detection problem of both recap versions (23 Nov and 26 Nov): new ones solved step by step, old ones recapped",
    "source": "Week 7 Recap, both versions (23 Nov and 26 Nov)",
    "recitation": "Week 7 Recap",
}

# ---------------- helpers (same format as video 5d) ----------------
def calc(title, lines, upto=None, note=None, y0=230, gap=None):
    def p(d, im):
        y = y0
        n = len(lines) if upto is None else upto
        for i, (t, c, s) in enumerate(lines[:n]):
            active = upto is not None and i == n - 1
            col = c if (upto is None or active or c != INK) else GREY
            y = text_block(d, (110, y), t, s, col, bold=active or c in (ORANGE, GREEN, PINK), maxw=1700) + (gap if gap is not None else 20)
        if note:
            box(d, (100, 880, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=34)
    return custom(title, p)

def grid_table(d, x, y, colw, rows, size=34, head_color=PURPLE, rowh=None, colors=None):
    rowh = rowh or int(size * 1.9)
    for r, row in enumerate(rows):
        xx = x
        for c, cell in enumerate(row):
            col = head_color if r == 0 else (colors[c] if colors else INK)
            d.text((xx + 12, y + (rowh - size) / 2 - 4), str(cell), font=font(size, bold=(r == 0)), fill=col)
            xx += colw[c]
        y += rowh
        d.line([(x, y - 4), (x + sum(colw), y - 4)], fill=(51, 65, 85), width=2)
    return y

def chain(title, lines, cuts, says, note=None, exam=None, chapter=None):
    out = []
    for i, (cut, say) in enumerate(zip(cuts, says)):
        last = i == len(cuts) - 1
        out.append(Scene(calc(title, lines, upto=cut, note=(note if last else None)), say,
                         chapter if i == 0 else None, 0.7, exam if i == 0 else None))
    return out

def question(title, source, lines, say, exam=None, chapter=None, note=None):
    return Scene(calc(title, [(source, CYAN, 32)] + lines, note=note, gap=16), say, chapter, 0.7, exam)

def try_it(n, hint, say):
    def p(d, im):
        box(d, (200, 260, W - 200, 470), "", fill=PALE_PU, outline=PURPLE, width=4)
        center_text(d, 960, 330, "Pause and try it", 78, PURPLE, True)
        center_text(d, 960, 420, f"{n}: pen and paper, five minutes.", 40, INK)
        text_block(d, (260, 560), "Use the five steps: model, event, formula with symbols, numbers, sanity check.", 40, GREY, maxw=1400)
        box(d, (200, 740, W - 200, 930), "Hint: " + hint, fill=PALE_TE, outline=TEAL, size=36, color=TEAL)
    return Scene(custom(f"{n}: your turn", p), say, None, 6.0)

def takeaway(n, text, say):
    def p(d, im):
        center_text(d, 960, 330, "TAKEAWAY PATTERN", 52, ORANGE, True)
        box(d, (160, 440, W - 160, 800), text, fill=PALE_OR, outline=ORANGE, size=44, color=INK, bold=True)
    return Scene(custom(f"{n}: the pattern", p), say)

def recap(title, src, lines, say, chapter=None, note=None):
    L = [(src, CYAN, 32)] + lines
    return Scene(calc(title, L, note=note, gap=18), say, chapter)

# ---------------- diagrams ----------------
def p_vuln(d, im):
    text_block(d, (110, 175), "Tagged frame occupies [0, T). Which other START times would ruin it?", 38, GREY)
    u = 330; x0 = 760
    def row(y, label, a, b, col, txt):
        d.line([(150, y + 100), (1770, y + 100)], fill=DIM, width=3)
        d.rectangle([x0, y, x0 + u, y + 80], fill=CYAN, outline=INK, width=3)
        center_text(d, x0 + u / 2, y + 40, "tagged", 30, BG, True)
        xa, xb = x0 + a * u, x0 + b * u
        d.line([(xa, y + 130), (xb, y + 130)], fill=col, width=9)
        d.line([(xa, y + 115), (xa, y + 145)], fill=col, width=6)
        d.line([(xb, y + 115), (xb, y + 145)], fill=col, width=6)
        center_text(d, (xa + xb) / 2, y + 190, txt, 34, col, True)
        center_text(d, 330, y + 40, label, 40, INK, True)
    row(300, "Slotted", 0, 1, TEAL, "one slot of length T: other starts only at the boundary 0")
    row(640, "Pure", -1, 1, ORANGE, "two frame times: any start in (-T, T)")
    center_text(d, x0, 940, "0", 32, INK, True); center_text(d, x0 + u, 940, "T", 32, INK, True)

def p_models(d, im):
    text_block(d, (110, 215), "Timing (slotted or pure) and attempt statistics (binomial or Poisson) are two independent choices.", 36, GREY)
    rows = [["", "Binomial (N stations, p)", "Poisson (rate g, G = gT)"],
            ["Slotted, window T", "N p (1-p)^(N-1)", "G e^(-G)"],
            ["Pure, window 2T", "N p (1-p)^(2(N-1))", "G e^(-2G)"]]
    grid_table(d, 110, 290, [470, 640, 640], rows, size=40, rowh=100, colors=[INK, ORANGE, ORANGE])
    rows2 = [["Maximum", "at", "value"],
             ["Slotted binomial", "p = 1/N", "(1-1/N)^(N-1) tends to 1/e = 0.368"],
             ["Pure binomial", "p = 1/(2N-1)", "tends to 1/(2e) = 0.184"],
             ["Slotted Poisson", "G = 1", "1/e = 0.368"],
             ["Pure Poisson", "G = 1/2", "1/(2e) = 0.184"]]
    grid_table(d, 110, 640, [520, 400, 780], rows2, size=34, rowh=62, colors=[INK, TEAL, GREEN])

def p_mixed(step):
    def p(d, im):
        X = lambda t: 250 + 430 * t
        if step == 0:
            text_block(d, (110, 170), "Tagged slotted station: its slot is [1, 2). Pure stations have their own clocks (offset 0.4 here).", 34, GREY)
        else:
            text_block(d, (110, 170), "Tagged pure station: its frame is [1.4, 2.4). It touches TWO slots of the slotted stations.", 34, GREY)
        for t in range(0, 4):
            d.line([(X(t), 290), (X(t), 700)], fill=GREY, width=2)
            center_text(d, X(t), 725, f"{t}T", 30, INK, True)
        if step == 0:
            d.rectangle([X(1), 310, X(2), 380], fill=CYAN, outline=INK, width=3)
            center_text(d, X(1.5), 345, "tagged slotted frame", 28, BG, True)
            d.rectangle([X(0.4), 440, X(1.4), 510], fill=ORANGE, outline=INK, width=3)
            center_text(d, X(0.9), 475, "pure, local interval 1", 26, BG, True)
            d.rectangle([X(1.4), 540, X(2.4), 610], fill=PINK, outline=INK, width=3)
            center_text(d, X(1.9), 575, "pure, local interval 2", 26, BG, True)
            text_block(d, (150, 800), "Each OTHER pure station has TWO local intervals that overlap my slot, so it must stay silent twice: (1-q)^2. For M pure stations: (1-q)^(2M).", 34, ORANGE, maxw=1650)
        else:
            d.rectangle([X(1.4), 310, X(2.4), 380], fill=CYAN, outline=INK, width=3)
            center_text(d, X(1.9), 345, "tagged pure frame", 28, BG, True)
            d.rectangle([X(1), 440, X(2), 510], fill=ORANGE, outline=INK, width=3)
            center_text(d, X(1.5), 475, "slotted slot 1", 26, BG, True)
            d.rectangle([X(2), 540, X(3), 610], fill=PINK, outline=INK, width=3)
            center_text(d, X(2.5), 575, "slotted slot 2", 26, BG, True)
            text_block(d, (150, 800), "Each slotted station is silent in both slots: (1-p)^2, for N stations (1-p)^(2N). The other M-1 pure stations: (1-q)^(2(M-1)).", 34, ORANGE, maxw=1650)
    return p

def p_bands(d, im):
    text_block(d, (110, 175), "Three bands of 1/3 of the bandwidth each. Assign N1, N2, N3 stations to fixed bands.", 38, GREY)
    xs = [150, 700, 1250]
    cols = [(PALE_TE, TEAL), (PALE_TE, TEAL), (PALE_PU, PURPLE)]
    labs = ["Band 1: ONE station\np1 = 1 (always sends)", "Band 2: ONE station\np2 = 1 (always sends)", "Band 3: the other N - 2\np3 = 1/(N - 2)"]
    for x, (f, o), l in zip(xs, cols, labs):
        box(d, (x, 300, x + 520, 520), "", fill=f, outline=o)
        center_text(d, x + 260, 410, l, 34, o, True)
    center_text(d, 410, 590, "contributes 1", 38, GREEN, True)
    center_text(d, 960, 590, "contributes 1", 38, GREEN, True)
    center_text(d, 1510, 590, "contributes (1 - 1/(N-2))^(N-3)", 30, PURPLE, True)
    box(d, (150, 680, 1770, 780), "goodput = (1/3) × [ 1 + 1 + (1 - 1/(N-2))^(N-3) ]", fill=PALE_OR, outline=ORANGE, size=44, bold=True)
    box(d, (150, 820, 1770, 940), "N = 10:  (1/3)(2 + (7/8)^7) = 0.798.   A random band for every attempt: best only 0.387.", fill=(20, 70, 55), outline=GREEN, size=36, color=GREEN, bold=True)

def p_sense(d, im):
    text_block(d, (110, 175), "Every slot is EMPTY or BUSY. The rule links each slot to the one before it.", 38, GREY)
    circle(d, (400, 540), 110, fill=PALE_TE, outline=TEAL, text="EMPTY", size=40)
    circle(d, (1500, 540), 110, fill=PALE_RE, outline=RED, text="BUSY", size=40)
    d.arc([300, 320, 500, 440], 200, 340, fill=TEAL, width=6)
    center_text(d, 400, 300, "stays empty: no arrival, e^(-G)", 30, TEAL, True)
    arrow(d, (515, 500), (1385, 500), ORANGE, 6, label="at least one arrival: 1 - e^(-G)", label_size=30, label_offset=(0, -45))
    arrow(d, (1385, 590), (515, 590), PINK, 6, label="always: forced empty slot", label_size=30, label_offset=(0, 45))
    box(d, (150, 700, 1770, 800), "PE = (1 - PE) + PE e^(-G)   so   PE = 1 / (2 - e^(-G))", fill=PALE_OR, outline=ORANGE, size=44, bold=True)
    box(d, (150, 830, 1770, 940), "Success = previous slot empty AND exactly one arrival in it:  η = PE × G e^(-G)", fill=(20, 70, 55), outline=GREEN, size=38, color=GREEN, bold=True)

def p_alt(step):
    def p(d, im):
        X = lambda i: 250 + 230 * i
        text_block(d, (110, 175), "Band A owns 2/3 of the bandwidth, band B owns 1/3. The receiver hears A in odd slots, B in even slots.", 34, GREY)
        for i in range(6):
            d.rectangle([X(i), 320, X(i + 1), 390], fill=PALE_TE if i % 2 == 0 else PALE_PU, outline=GREY, width=2)
            center_text(d, X(i) + 115, 355, f"slot {i + 1}", 28, INK)
            center_text(d, X(i) + 115, 430, "hears A" if i % 2 == 0 else "hears B", 28, TEAL if i % 2 == 0 else PURPLE, True)
        d.text((60, 335), "receiver", font=font(26), fill=GREY)
        d.text((60, 520), "band A", font=font(26), fill=GREY)
        d.rectangle([X(0), 500, X(1), 560], fill=CYAN, outline=INK, width=2); center_text(d, X(0) + 115, 530, "T frame", 26, BG, True)
        d.rectangle([X(2), 500, X(3), 560], fill=CYAN, outline=INK, width=2); center_text(d, X(2) + 115, 530, "T frame", 26, BG, True)
        d.text((60, 640), "band B", font=font(26), fill=GREY)
        if step == 0:
            d.rectangle([X(1), 620, X(2), 680], fill=ORANGE, outline=INK, width=2); center_text(d, X(1) + 115, 650, "T frame", 26, BG, True)
            center_text(d, 960, 810, "T frames: a band-A frame is heard only if it starts in an odd slot; B only in an even slot.\nEach band is heard half the time.", 34, ORANGE, True, maxw=1600)
        else:
            d.rectangle([X(1), 620, X(3), 680], fill=ORANGE, outline=INK, width=2); center_text(d, X(2), 650, "2T frame on B", 26, BG, True)
            d.line([(X(1) + 115, 450), (X(1) + 115, 620)], fill=RED, width=3)
            d.line([(X(2) + 115, 450), (X(2) + 115, 620)], fill=RED, width=3)
            center_text(d, 960, 810, "A 2T frame always covers one slot where the receiver listens to A:\nit is never heard in full. B contributes nothing.", 34, RED, True, maxw=1600)
    return p

def p_cable(d, im):
    text_block(d, (110, 175), "Ideal CSMA/CD bus: maximum separation 8 km, signal speed 4 × 10^7 m/s, bandwidth 5 MB/s.", 38, GREY)
    d.line([(260, 440), (1660, 440)], fill=GREY, width=10)
    for x in (260, 1660):
        d.rectangle([x - 40, 360, x + 40, 420], fill=PINK, outline=INK, width=2)
    d.line([(260, 520), (1660, 520)], fill=ORANGE, width=6)
    d.line([(260, 505), (260, 535)], fill=ORANGE, width=6); d.line([(1660, 505), (1660, 535)], fill=ORANGE, width=6)
    center_text(d, 960, 570, "8 km", 40, ORANGE, True)
    box(d, (200, 650, 1720, 960), "", fill=PALE_PU, outline=PURPLE)
    text_block(d, (240, 670), "Careful with units:  5 MB/s = 5 million BYTES per second = 40 Mbit/s.\nTprop = 8000 / (4 × 10^7) = 2 × 10^-4 s = 200 µs\nTtrans must be at least 2 Tprop = 400 µs", 38, INK, maxw=1450)

def p_bars(d, im):
    text_block(d, (110, 175), "Normalised goodput η = 1 / (1 + 2 a A), a = Tprop / Ttrans. Illustration with A = e - 1 (large N, p = 1/N).", 34, GREY)
    items = [("2000 B at 5 MB/s", 0.368, "a = 0.5", TEAL), ("3000 B at 5 MB/s", 0.466, "a = 0.33", GREEN), ("3000 B at 7 MB/s", 0.384, "a = 0.47", ORANGE)]
    for i, (lab, v, a, col) in enumerate(items):
        x = 300 + i * 520
        h = int(v * 1000)
        d.rectangle([x, 800 - h, x + 300, 800], fill=col, outline=INK, width=3)
        center_text(d, x + 150, 800 - h - 35, f"η = {v:.3f}", 38, INK, True)
        center_text(d, x + 150, 845, lab, 30, INK, True)
        center_text(d, x + 150, 890, a, 30, GREY)
    d.line([(220, 800), (1750, 800)], fill=DIM, width=3)

def p_back(d, im):
    text_block(d, (110, 175), "K = number of collisions until the first success (the first collision is given, so K is at least 1).", 36, GREY)
    P = lambda k: math.prod(2 ** -j for j in range(1, k)) * (1 - 2 ** -k)
    rows = [["k", "P(K ≥ k) = 2^(-k(k-1)/2)", "P(K = k)"]]
    for k in range(1, 6):
        rows.append([str(k), f"{math.prod(2 ** -j for j in range(1, k)):.6f}", f"{P(k):.6f}"])
    grid_table(d, 110, 270, [110, 560, 420], rows, size=36, rowh=70, colors=[INK, ORANGE, GREEN])
    for k in range(1, 6):
        h = int(P(k) * 500)
        x = 1280 + (k - 1) * 110
        d.rectangle([x, 700 - h, x + 80, 700], fill=GREEN, outline=INK, width=2)
        center_text(d, x + 40, 735, str(k), 30, INK, True)
        center_text(d, x + 40, 700 - h - 25, f"{P(k):.2f}", 26, INK)
    d.line([(1250, 700), (1830, 700)], fill=DIM, width=3)
    box(d, (110, 740, 1180, 830), "Sum of the whole column = 1", fill=PALE_TE, outline=TEAL, size=38, color=TEAL, bold=True)

def p_grid(data, rpar, cpar, corner, hi=(), title=None, note=None):
    def p(d, im):
        if title:
            text_block(d, (110, 215), title, 34, GREY, maxw=1700)
        x0, y0, cw = 560, 300, 150
        for c in range(4):
            center_text(d, x0 + c * cw + cw / 2, y0 - 5, f"Col {c}", 30, GREY)
        center_text(d, x0 + 4 * cw + cw / 2, y0 - 5, "Row par.", 30, PURPLE, True)
        for r in range(4):
            cy = y0 + r * 100 + 20
            if r < 3:
                center_text(d, x0 - 90, cy + 40, f"Row {r}", 30, GREY)
            else:
                center_text(d, x0 - 90, cy + 40, "Col par.", 30, PURPLE, True)
            for c in range(5):
                if r < 3 and c < 4:
                    v, par = data[r][c], False
                elif r < 3:
                    v, par = rpar[r], True
                elif c < 4:
                    v, par = cpar[c], True
                else:
                    v, par = corner, True
                bad = (r, c) in hi
                fill = PALE_RE if bad else (PALE_PU if par else CARD)
                outl = RED if bad else (PURPLE if par else (51, 65, 85))
                d.rounded_rectangle([x0 + c * cw + 8, cy, x0 + c * cw + cw - 8, cy + 80], radius=12, fill=fill, outline=outl, width=5 if bad else 3)
                center_text(d, x0 + c * cw + cw / 2, cy + 40, str(v), 44, RED if bad else (PURPLE if par else INK), True)
        if note:
            box(d, (110, 830, W - 110, 990), note, fill=PALE_OR, outline=ORANGE, size=34, color=INK)
    return p

def p_versions(d, im):
    rows = [["Topic", "OLD, 23 Nov (PDF pages)", "NEW, 26 Nov (PDF pages)"],
            ["Definitions", "12 collision domain", "16-17 goodput, units, G"],
            ["ALOHA theory", "16-17 binomial vs Poisson", "18-23 windows, four models, derivations"],
            ["ALOHA problems", "13-15 sensors, 18-19 frame, 20-22 slots", "30-39 Q1 to Q4 (symbolic)"],
            ["CSMA", "23-24 the 8 µs example", "24-25 same example"],
            ["CSMA/CD", "25-26 1.8 km, 27-28 six stations", "26, 28, Q5 pages 40-42 (8 km)"],
            ["Backoff", "29-30 same index after 3 collisions", "27, Q6 pages 43-45 (distribution)"],
            ["Error detection", "31-33 parity, 2D parity", "47-49 same plus a second example"]]
    grid_table(d, 90, 190, [330, 740, 740], rows, size=33, rowh=82, colors=[INK, ORANGE, GREEN])
    text_block(d, (110, 880), "Pages are PDF pages (the slide counter in the footer is different).", 30, GREY)

def p_diff(d, im):
    rows = [["Item", "OLD 23 Nov", "NEW 26 Nov", "Verdict"],
            ["Goodput definition", "fraction of link capacity", "useful time / total time", "Same idea; new clearer"],
            ["Backoff", "P(same) = 1/8 after 3", "2^-k, P(K=k), E[K]", "New generalises old"],
            ["Sensors, 1875 B, six stations", "included", "dropped", "Still fair game"],
            ["2D parity table", "no corner bit", "corner printed as 0", "Should be 1: slip"],
            ["Q5 with B = 7 MB/s", "-", "legality not checked", "Legal (7 < 7.5)"],
            ["Sensing rule (Q3)", "-", "eta_sensing < eta_slotted", "True for THIS rule"]]
    grid_table(d, 70, 200, [470, 400, 480, 470], rows, size=28, rowh=96, colors=[INK, ORANGE, GREEN, PINK])

# ---------------- scenes ----------------
S = Scene
SCENES = []

# ======== Welcome ========
SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is recitation seven, part A, the Layer two half of the week seven recap. Your instructor gave two versions of this recap, one on the twenty-third of November and a corrected one on the twenty-sixth. "
      "You should be able to answer both, so this video covers every shared-channel and error-detection problem of both. "
      "Keep a pen next to you: the new problems are solved step by step, and each one starts with a pause.", chapter="Welcome", pause=1.0),
    S(bullets("Hook: two recaps, one exam", [
        "Version 1 (23 Nov): a list of small numerical problems",
        "Version 2 (26 Nov): theory first, then six symbolic questions",
        "Same exam skills underneath: windows, products of silences, Tprop and Ttrans",
        "Today: every problem of both, with the new ones in full"]),
      "Here is the situation. The first version is a list of small numerical problems: plug in numbers, get a number. The second version has more theory first, and then six symbolic questions, where the answer is a formula. "
      "A new professor may ask either style. Underneath, the skills are identical: find the vulnerable window, multiply the probabilities that everybody else stays silent, and compare transmission time with propagation time. "
      "Remember our running story: your laptop opens a web page over WiFi. Before your frame is even sent, it has to win the shared channel. These problems measure how well that goes."),
    S(bullets("Where we are", [
        "Layer: link layer, sharing one wire and detecting damaged frames",
        "Previous video, 5d: calculation practice (probability, ALOHA, CSMA/CD)",
        "This video: the Layer 2 part of the Week 7 recap, both versions",
        "Next, video 6: switches, how a LAN forwards frames",
        "Already solved in 5a, 5b, 5c and 5d: short recap scenes only"]),
      "Where are we? Video five D was calculation practice for probability, ALOHA and CSMA slash CD. This video is the Layer two part of the week seven recap, in both versions. "
      "The next video, video six, is about switches. One promise: where a recap problem was already solved in detail in videos five A to five D, you get a short recap scene with the result and the key step, and a pointer to where the full solution is. Everything else is solved in full here."),
    S(custom("The two versions, side by side", p_versions),
      "Here is the map. In the old version, the Layer two section is pages twelve to thirty-three: a definitions slide, sensors and cameras, binomial versus Poisson, a frame-length change, reliability over several slots, the eight microsecond CSMA example, a one point eight kilometre cable, six stations, one step of backoff, and parity. "
      "The new version, pages sixteen to forty-nine, has fuller definitions, derivations of the four ALOHA models, and six symbolic questions: mixed ALOHA, three frequency bands, a sensing rule, an alternating receiver, a cable design with eight kilometres, and the distribution of backoffs. Parity comes last in both. "
      "The numerical problems of the old version are dropped from the new one, except the eight microsecond example, which stays."),
]

# ======== What you need first ========
SCENES += [
    S(calc("What you need first: definitions and units", [
        ("Bandwidth B: link rate in bits/s (NOT the propagation speed v, which is in metres/s).", INK, 40),
        ("Frame length L bits:  transmission time  Ttrans = L / B.     Propagation time  Tprop = d / v.", ORANGE, 40),
        ("Throughput: data delivered per second.   Goodput: only the USEFUL data delivered successfully.", INK, 40),
        ("Normalised goodput η = useful transmission time / total channel time = useful bit rate / link capacity.", INK, 40),
        ("Units: 1 byte = 8 bits.   1 MB/s = 8 Mb/s (megabytes versus megabits!).", PINK, 42),
        ("Collision domain: stations whose transmissions interfere.   Broadcast domain: stations that hear each other's L2 broadcasts.", GREY, 36)],
        note="Both versions: B is not v, Ttrans is not Tprop. Most lost points are unit slips."),
      "What you need first. Bandwidth B is the link rate in bits per second. It is not the propagation speed, which is in metres per second. "
      "Transmission time is the frame length over the bandwidth, and propagation time is distance over speed. Throughput is data delivered per second, and goodput counts only useful data delivered successfully. "
      "Normalised goodput, written eta, is the useful transmission time divided by the total channel time. One unit trap: one byte is eight bits, so one megabyte per second is eight megabits per second. The old recap adds the definition of a collision domain, the stations that can interfere, versus a broadcast domain.", chapter="What you need first"),
    S(calc("What you need first: attempts and outcomes", [
        ("N stations; p = probability a station attempts in its slot.  g = attempts per second (INCLUDING retries).  T = frame duration.", INK, 38),
        ("G = g T: offered load, the expected number of attempts per frame time. It lets us compare networks.", ORANGE, 42),
        ("A frame succeeds only if it is transmitted AND nothing overlaps it.", INK, 42),
        ("In a slotted channel: idle, success and collision are disjoint outcomes. They add up to 1.", INK, 42),
        ("Only a success uses the time usefully; idle slots and collisions are wasted.", GREEN, 42)],
        note="Success needs one transmission and silence during EVERY conflicting interval."),
      "Next, symbols. N is the number of stations, and p is the probability that a station attempts in its slot. Small g is the number of attempts per second, including retransmissions, and T is the frame duration. "
      "Capital G is g times T: the expected number of attempts per frame time. Remember: a frame succeeds only if it is transmitted and nothing overlaps it. In a slotted channel, idle, success and collision are disjoint outcomes that add up to one. Only successes use the time usefully."),
    S(custom("Vulnerable window: slotted T, pure 2T", p_vuln),
      "Now the central picture of ALOHA. A tagged frame occupies the interval from zero to T. In slotted ALOHA, frames can only start at slot boundaries, so the only start that hurts is the one in the same slot: the vulnerable interval is T. "
      "In pure ALOHA, frames can start at any time. A frame that started up to T earlier is still on the air, and one that starts up to T later overlaps the end. So the vulnerable interval is two T. This single fact produces the exponent two in every pure formula."),
    S(custom("The four ALOHA models", p_models),
      "The new recap organises everything into a two by two table. Timing is slotted or pure, and attempts are binomial or Poisson. Slotted binomial gives N p times one minus p to the N minus one. Pure binomial doubles the exponent: N p times one minus p to two times N minus one. "
      "In the Poisson model, slotted gives G e to the minus G and pure gives G e to the minus two G. The bottom table lists the maxima: slotted peaks at p equal to one over N, or G equal to one, with value one over e. Pure peaks at p equal to one over two N minus one, or G equal to one half, with value about one over two e.",
      exam="Four models and their maxima: every ALOHA question"),
    S(calc("Derivations (new recap, pages 20-21)", [
        ("Slotted, tagged station:  it transmits (p) and the other N-1 are silent:   p (1-p)^(N-1).", INK, 38),
        ("Any of the N could be the winner (disjoint events), so  η = N p (1-p)^(N-1).", ORANGE, 40),
        ("Maximise: d/dp = 0 gives  1/p = (N-1)/(1-p),  so  p = 1/N.   N = 10: η = 0.9^9 = 0.387.", GREEN, 40),
        ("Pure, tagged station: each other station has TWO local slots overlapping my frame, silent in both: (1-p)^2.", INK, 38),
        ("η = N p (1-p)^(2(N-1)).   Maximise:  1/p = 2(N-1)/(1-p),  so  p = 1/(2N-1).", ORANGE, 40),
        ("N = 10:  p = 1/19,  η = (10/19)(18/19)^18 = 0.199.   Large N: 1/(2e) = 0.184.", GREEN, 40)],
        note="Check: N = 1 gives η = p, maximised at p = 1 (a lone station always sends)."),
      "Here are the derivations that the new recap includes. For slotted ALOHA, the tagged station must transmit, and the other N minus one must be silent: p times one minus p to the N minus one. Any of the N stations could be the winner, and these events are disjoint, so we multiply by N. "
      "Setting the derivative to zero gives p equal to one over N. For ten stations that is zero point three eight seven. For pure ALOHA, every other station has two local slots that overlap my frame, so it must be silent in both. That gives the exponent two times N minus one, and the best p is one over two N minus one. For ten stations, the goodput is zero point one nine nine, approaching zero point one eight four for large N."),
    S(calc("Poisson attempts: the tool", [
        ("Attempts form a Poisson process of rate g:   P{X(t) = k} = (g t)^k e^(-g t) / k!", INK, 40),
        ("No attempts in an interval of length T:   e^(-gT) = e^(-G).      Exactly one:   G e^(-G).", ORANGE, 40),
        ("Counts in disjoint intervals are independent.", INK, 40),
        ("Slotted: success = exactly one attempt in the slot:   η = G e^(-G).   Max 1/e at G = 1.", GREEN, 40),
        ("Pure: a tagged attempt needs no competitor in 2T:  P = e^(-2G).  Attempts per T: G.  η = G e^(-2G).  Max 1/(2e) at G = 1/2.", GREEN, 38),
        ("Why multiply by G in pure? e^(-2G) is conditional on one attempt already existing; G counts how many there are.", PINK, 36)],
        note="Check G = 0.5 pure: η = 0.5 × e^(-1) = 0.184, the maximum."),
      "Now the Poisson tool. If attempts form a Poisson process of rate g, the chance of k attempts in time t is g t to the k, times e to the minus g t, over k factorial. No attempts in an interval of length T has probability e to the minus G, and exactly one has probability G e to the minus G. Counts in disjoint intervals are independent. "
      "So slotted ALOHA has goodput G e to the minus G. For pure ALOHA, a tagged attempt needs silence in a window of two T, probability e to the minus two G. Why do we multiply by G? Because e to the minus two G is a conditional probability, given that an attempt exists. G counts how many attempts there are per frame time."),
]
SCENES += pause_question(
    "Binomial pure ALOHA: N = 3 stations, each attempts with p = 0.2. What is the network goodput?",
    ["0.246", "0.384", "0.082", "0.512"], 0,
    "Tagged: p (1-p)^(2(N-1)) = 0.2 × 0.8^4 = 0.082. Times N = 3 gives 0.246. (0.384 is slotted, 0.082 a single station.)",
    "Quick check of the toolbox. Binomial pure ALOHA, three stations, each attempting with probability zero point two. What is the network goodput?",
    "The tagged station succeeds with probability zero point two times zero point eight to the four, which is zero point zero eight two. Multiply by three stations: zero point two four six. Zero point three eight four would be the slotted answer, and zero point zero eight two is only one station.")
SCENES += [
    S(bullets("CSMA, CSMA/CD and backoff: the rules", [
        "CSMA: listen first. 1-persistent: send when idle. Non-persistent: if busy, wait a random time. p-persistent: when idle, send w.p. p",
        "Listening is not enough: a distant station's signal has not arrived yet",
        "CD: keep listening while sending; on a collision stop and jam. Worst case: Ttrans ≥ 2 Tprop, so L ≥ 2 B d / v",
        "CSMA/CD does not remove collisions: it stops wasting a whole frame",
        "Backoff: after collision k pick J from {0, ..., 2^k - 1}; two stations match w.p. 2^(-k)",
        "A success resets the counter. Real Ethernet bounds the exponent and the retries"]),
      "Now the rules of CSMA, CSMA slash CD and backoff. CSMA means listen before sending. One-persistent sends as soon as the channel is idle, non-persistent waits a random time if busy, and p-persistent sends with probability p in an idle slot. "
      "But listening is not enough, because a distant station's signal has not arrived yet. Collision detection means you keep listening while you send, and on a collision you stop and jam. The worst case collision returns after a round trip, so the transmission time must be at least two propagation times. "
      "After the k-th collision, the station picks J uniformly from zero to two to the k minus one, so two stations pick the same J with probability two to the minus k. A success resets the counter, and real Ethernet bounds the exponent."),
    S(bullets("Approach to the exercises (new recap, page 29)", [
        "1. Is the attempt model binomial (N, p) or Poisson (g, T)?",
        "2. Slotted or pure? What is the vulnerable window?",
        "3. A particular station, a successful slot, or normalised goodput?",
        "4. Separate frequency bands, a receiver listening schedule, multi-slot frames?",
        "5. Does a sensing or backoff rule change which slots can contain transmissions?"]),
      "The new recap gives a checklist before any calculation. One: is the attempt model binomial or Poisson? Two: slotted or pure, and what is the vulnerable window? Three: does the question ask about a particular station, a successful slot, or the normalised goodput? "
      "Four: are there separate frequency bands, a receiver listening schedule, or frames that last several slots? Five: does a sensing or backoff rule change which slots can contain transmissions? We will use exactly this checklist in the six questions."),
]

# ======== Already solved: short recaps ========
SCENES += [
    recap("Recap 1: sensors and cameras", "OLD pages 13-15  ·  solved in full in video 5a (Example C)", [
        ("Slotted ALOHA: 3 sensors send w.p. 1/5, 2 cameras w.p. 1/4, all independent. Four questions.", INK, 36),
        ("Key step: exactly one sender, everyone else silent, with the two classes multiplied.", ORANGE, 38),
        ("Idle: (4/5)^3 (3/4)^2 = 36/125.   Sensor alone: 3 (1/5)(4/5)^2 (3/4)^2 = 27/125.   Camera alone: 2 (1/4)(3/4)(4/5)^3 = 24/125.", INK, 36),
        ("Success = 51/125.   Collision = 1 - 36/125 - 51/125 = 38/125.", GREEN, 40),
        ("P(success | not idle) = 51/89 = 0.573.  NOT the goodput: idle slots use time too.", GREEN, 40)],
          "Recap one, the sensors and cameras on old pages thirteen to fifteen, solved in full in video five A. Three sensors send with probability one fifth and two cameras with probability one quarter. "
          "The key step is that exactly one station sends and everybody else is silent, multiplying the two classes. Idle is thirty-six over one hundred twenty-five. A sensor alone is twenty-seven over a hundred twenty-five and a camera alone is twenty-four, so the success probability is fifty-one over one hundred twenty-five, and the collision probability is thirty-eight. "
          "Given that the slot was not idle, the success probability is fifty-one over eighty-nine. The slide warns that this is not the goodput.", chapter="Already solved: recaps"),
    recap("Recap 2: changing the frame length", "OLD pages 18-19  ·  solved in full in video 5d (Problem 2)", [
        ("Pure ALOHA, G = g T = 0.25. Frames are halved, g is unchanged.", INK, 40),
        ("Key step: convert to G first. New G = g (T/2) = 0.125, and the window shrinks to 2 × T/2 = T.", ORANGE, 40),
        ("Before:  P = e^(-0.5) = 0.607,   η = 0.25 × 0.607 = 0.152.", INK, 42),
        ("After:   P = e^(-0.25) = 0.779,   η = 0.125 × 0.779 = 0.097.", GREEN, 42),
        ("Shorter frames collide less, but each success carries half as many bits.", GREY, 38)],
          "Recap two, the frame-length change on old pages eighteen and nineteen, solved in full in video five D, problem two. In pure ALOHA with G equal to zero point two five, the frames are halved. "
          "The key step is to convert to G first: the new G is zero point one two five, and the vulnerable window shrinks from two T to T. The success probability rises from zero point six zero seven to zero point seven seven nine, but the goodput falls from zero point one five two to zero point zero nine seven."),
    recap("Recap 3: reliability over several slots", "OLD pages 20-22  ·  solved in full in video 5d (Problem 1)", [
        ("Four saturated stations, p = 1/4: chance of at least one success in the next three slots?", INK, 40),
        ("Key step: 'at least one' = 1 - P(none).   One slot: S = 4 p (1-p)^3 = (3/4)^3 = 27/64.", ORANGE, 40),
        ("Slots independent:   1 - (1 - 27/64)^3 = 1 - (37/64)^3 = 0.807.", GREEN, 46),
        ("Not 3 S = 1.27! And not 'one message retransmitted twice': a different event.", PINK, 40)],
          "Recap three, old pages twenty to twenty-two, solved in full in video five D, problem one. Four saturated stations with probability one quarter, at least one success in three slots. "
          "At least one is one minus none. One slot succeeds with probability twenty-seven over sixty-four, so the answer is one minus thirty-seven over sixty-four, cubed, about zero point eight zero seven. The slide stresses: this is not the same as retransmitting one identical message twice."),
    Scene(slide_image(NEWR, 25, "CSMA, Tprop = 8 µs: B hears silence at 5 µs and starts; A's signal reaches B at 8 µs, B's evidence reaches A at 13 µs.", "Recap 4: a collision despite listening"),
          "Recap four, the eight microsecond example, on old pages twenty-three and twenty-four and new page twenty-five, solved in full in video five B. A starts at time zero. B listens at five microseconds and hears silence, because A's first bit only reaches B at eight microseconds. "
          "So B starts, and the frames collide. The first evidence of B's transmission reaches A at five plus eight, thirteen microseconds. Listening cannot remove collisions."),
    recap("Recap 5: a different cable design", "OLD pages 25-26  ·  solved in full in video 5b", [
        ("1.8 km, 1 Gbit/s, v = 2.4 × 10^8 m/s, classic half-duplex CSMA/CD.", INK, 40),
        ("Tprop = 1800 / (2.4 × 10^8) = 7.5 µs.", ORANGE, 42),
        ("Lmin = 2 Tprop B = 15 µs × 10^9 = 15,000 bits = 1875 bytes.", GREEN, 42),
        ("Frames limited to 512 B = 4096 bits: Ttrans = 4.096 µs ≥ 2 Tprop, so Tprop ≤ 2.048 µs.", ORANGE, 40),
        ("d_max = 2.048 µs × 2.4 × 10^8 = 491.52 m.   (Formula: d_max = L v / (2 B).)", GREEN, 42)],
          "Recap five, the cable design on old pages twenty-five and twenty-six, solved in full in video five B. One point eight kilometres at one gigabit per second with speed two point four times ten to the eight. Propagation is seven point five microseconds. "
          "The minimum frame is two times seven point five microseconds times one gigabit: fifteen thousand bits, which is eighteen seventy-five bytes. If frames are limited to five hundred twelve bytes, the largest separation is length times speed over two B: four hundred ninety-one point five two metres."),
    recap("Recap 6: six stations, contention and useful time", "OLD pages 27-28  ·  solved in full in video 5b", [
        ("Six stations, p = 1/6, mini-slot 2 Tprop = 8 µs, a successful frame lasts 100 µs.", INK, 40),
        ("S = 6 (1/6)(5/6)^5 = (5/6)^5 = 0.402.", ORANGE, 42),
        ("Expected unsuccessful mini-slots before a success: 1/S - 1 = 1.488.", ORANGE, 42),
        ("η = 100 / (100 + 8 × 1.488) = 0.894.", GREEN, 46),
        ("0.402 is a probability per mini-slot. 0.894 is a fraction of time. Do not mix them (new page 28 repeats this).", PINK, 36)],
          "Recap six, the six stations on old pages twenty-seven and twenty-eight, solved in full in video five B. With p equal to one sixth, the success probability per mini-slot is five sixths to the fifth, zero point four zero two. The expected number of wasted mini-slots is one over S minus one, one point four eight eight. "
          "Each costs eight microseconds, so the goodput is one hundred over one hundred plus eight times one point four eight eight, zero point eight nine four. A success probability is not a fraction of transmission time. The new recap repeats this warning on page twenty-eight."),
    recap("Recap 7: backoff, one step", "OLD pages 29-30  ·  solved in full in video 5b", [
        ("After three collisions two stations each choose an index from {0, ..., 7}.", INK, 40),
        ("P(same) = 8 × (1/8)^2 = 1/8.", GREEN, 48),
        ("Different indices: the earlier one transmits first; the later one senses a busy medium and waits.", INK, 38),
        ("Backoff reduces repeated contention; it cannot remove every collision (new recap page 27 generalises this to 2^(-k)).", GREY, 36)],
          "Recap seven, backoff after three collisions, old pages twenty-nine and thirty, solved in video five B. Two stations choose independently from zero to seven. The chance of the same index is eight times one eighth squared, which is one eighth. "
          "With different indices, the earlier station transmits first and the later one hears a busy medium and waits. Backoff reduces repeated contention, but it cannot eliminate collisions. The new version generalises this to two to the minus k, and then goes much further, as you will see in question six."),
]

# ======== ALOHA questions ========
Q1a = [
    ("N stations run Slotted ALOHA, attempt probability p. M other stations run Pure ALOHA on unsynchronised clocks, probability q per local frame interval. Every frame lasts T.", INK, 36),
    ("(1) P(a particular slotted station transmits successfully in its slot)?", INK, 38),
    ("(2) P(a particular pure station transmits successfully in its local slot)?", INK, 38),
    ("(3) Derive the network's normalised goodput.", INK, 38),
    ("Hint: which and how many attempt intervals of the other protocol can overlap a tagged frame?", GREY, 34),
]
Q1 = [
    ("Slotted tagged: transmits (p); the N-1 other slotted stations silent in ONE slot; all M pure stations silent in TWO local intervals.", INK, 36),
    ("   P_S = p (1-p)^(N-1) (1-q)^(2M)", ORANGE, 46),
    ("Pure tagged: transmits (q); the N slotted stations silent in TWO slots each; the other M-1 pure stations in two intervals each.", INK, 36),
    ("   P_P = q (1-p)^(2N) (1-q)^(2(M-1))", ORANGE, 46),
    ("Goodput = expected successful frame-times per T, summed over stations:", INK, 38),
    ("   η = N P_S + M P_P", GREEN, 54),
    ("Sanity: M = 0 gives N p (1-p)^(N-1).  N = 0 gives M q (1-q)^(2(M-1)).  Both known formulas.", PURPLE, 34),
]
SCENES += [
    question("Question 1: question", "QUESTION 1 (NEW) · Week 7 Recap, 26 Nov, pages 30-31  ·  like 2020 Moed B Q2.1 and 2019 Moed B Q2", Q1a,
             "Question one of the new recap: mixed ALOHA. On one shared channel, N stations run slotted ALOHA with attempt probability p. Another M stations run pure ALOHA on unsynchronised clocks, with probability q in each local frame interval. Every frame lasts T. "
             "Find the success probability of a particular slotted station, of a particular pure station, and derive the network's normalised goodput. The hint asks: which and how many attempt intervals of the other protocol can overlap a tagged frame?",
             chapter="ALOHA exam-style questions", exam="Mixed slotted + pure: 2020 Moed B Q2.1"),
    try_it("Question 1", "Draw my frame on a time axis, then draw the other protocol's frames that touch it. Count them.",
           "Pause and try it. The hint: draw the tagged frame on a time axis, and then draw the frames of the other protocol that touch it. Count them, for each of the two cases."),
    Scene(custom("Question 1: slotted tagged frame", p_mixed(0)),
          "Step one, the tagged slotted station. Its frame is exactly one slot. Another slotted station overlaps it only by sending in the same slot. But a pure station has its own clock, so its local intervals are not aligned with my slot. "
          "Two of its local intervals overlap my slot: one that started before, and one that starts inside. The pure station must be silent in both, probability one minus q, squared."),
    Scene(custom("Question 1: pure tagged frame", p_mixed(1)),
          "Step two, the tagged pure station. Its frame straddles two slots of the slotted stations. Every slotted station must be silent in both slots: one minus p, squared, for each of the N stations. "
          "The other M minus one pure stations are in the same situation as in step one: two overlapping local intervals each. Notice that the tagged pure station is not counted among the others."),
]
SCENES += chain("Question 1: solution", Q1, [2, 4, 6, 7], [
    "Collecting the first case. The tagged slotted station transmits with probability p, the other N minus one slotted stations are silent in one slot, and all M pure stations are silent twice. So P S equals p times one minus p to the N minus one, times one minus q to the two M.",
    "The second case. The tagged pure station transmits with probability q. The N slotted stations are each silent twice, and the other M minus one pure stations each twice. P P equals q times one minus p to the two N, times one minus q to the two times M minus one.",
    "Part three. The goodput is the expected number of successful frame-times per T, summed over all stations: N times P S plus M times P P. The slide stresses: P S and P P are tagged-station probabilities, not the network goodput by themselves.",
    "A sanity check. With no pure stations, M equals zero, we get N p times one minus p to the N minus one, the slotted formula. With no slotted stations, we get M q times one minus q to the two times M minus one, the pure formula. For N equal three, M equal two, and p and q both zero point two, the goodput is zero point two two four.",
], note="Common slip: counting the tagged station among the others (it is N-1 or M-1). Python check, N=3, M=2, p=q=0.2: P_S = 0.0524, P_P = 0.0336, η = 0.224.")
SCENES += [
    takeaway("Question 1", "Tagged-station probability = P(transmits) × product of silences over EVERY overlapping interval.\nThen goodput = sum over stations.",
             "The pattern: the probability that one tagged station succeeds is its own sending probability times the product of silences over every interval that overlaps. Then the network goodput is the sum over all stations. Always count how many intervals of the other protocol overlap."),
]

Q2a = [
    ("N stations run Slotted ALOHA. The bandwidth is split into three equal non-interfering bands. A station attempts w.p. p, then picks a band uniformly. Frames last T.", INK, 36),
    ("(1) Success probability of a particular station?", INK, 38),
    ("(2) Total normalised goodput relative to the ORIGINAL full bandwidth?", INK, 38),
    ("(3) Instead N_i fixed stations in band i, each sending w.p. p_i: find η.", INK, 38),
    ("(4) For N ≥ 3 and every band nonempty, choose N_i and p_i to maximise η.", INK, 38),
]
Q2 = [
    ("(1) Another station interferes only if it attempts (p) AND picks my band (1/3): p/3.   P_tagged = p (1 - p/3)^(N-1)", ORANGE, 38),
    ("(2) Sum over N stations; each success uses only 1/3 of the bandwidth:   η = (N p / 3)(1 - p/3)^(N-1)", ORANGE, 38),
    ("      This is N p'(1-p')^(N-1) with p' = p/3: the best, p = 3/N, gives only 0.387 (N = 10).", GREY, 34),
    ("(3) Each band is its own slotted channel:   η = (1/3) Σ N_i p_i (1 - p_i)^(N_i - 1)", GREEN, 42),
    ("(4) Best p_i = 1/N_i. A band contributes at most 1, reached only by a band with ONE station and p = 1.", INK, 36),
    ("      At most two bands can be singletons:  (N_1, N_2, N_3) = (1, 1, N-2),  p_1 = p_2 = 1,  p_3 = 1/(N-2).", GREEN, 38),
    ("      η = (1/3)[1 + 1 + (1 - 1/(N-2))^(N-3)].   N = 10:  (1/3)(2 + (7/8)^7) = 0.798.", GREEN, 38),
]
SCENES += [
    question("Question 2: question", "QUESTION 2 (NEW) · Week 7 Recap, 26 Nov, pages 32-33  ·  same idea as 2023 Moed A Q2 d-e and 2024 Moed B Q2", Q2a,
             "Question two of the new recap: three non-overlapping frequencies. N stations use slotted ALOHA. The bandwidth is divided into three equal bands that do not interfere. Each station attempts with probability p and, when it attempts, picks a band uniformly. "
             "Part one: the success probability of a station. Part two: the total normalised goodput, relative to the original full bandwidth. Part three: instead assign N i fixed stations to band i, each with probability p i, and find the goodput. And then the slide asks how to choose them to maximise it.",
             exam="Splitting the spectrum: 2023 Moed A Q2 d-e"),
    try_it("Question 2", "A band with ONE station that always sends can never collide. What does it contribute?",
           "Pause and try it. The hint for the optimisation: a band with just one station that always sends can never collide. What does it contribute to the goodput?"),
    Scene(custom("Question 2: the optimal allocation", p_bands),
          "Here is the picture of the optimal answer, which we will derive in a moment. Two bands hold a single station each, sending with probability one. The third band holds all the other N minus two stations, sending with probability one over N minus two."),
]
SCENES += chain("Question 2: solution", Q2, [1, 3, 4, 7], [
    "Part one. Another station interferes with mine only if it attempts, probability p, and picks my band, probability one third. So each other station is a problem with probability p over three, and the tagged success probability is p times one minus p over three, to the N minus one.",
    "Part two. Sum over the N stations. But each success only uses one third of the bandwidth, so the contribution is divided by three: N p over three, times one minus p over three, to the N minus one. Notice this is an ordinary slotted formula in p over three, so the best you can do is zero point three eight seven for ten stations.",
    "Part three. Now each band is its own slotted channel with N i stations. The goodput is one third times the sum over the three bands of N i p i times one minus p i to the N i minus one.",
    "Part four, the optimisation. For a band with N i stations, the best p i is one over N i. Each band contributes at most one, and only a band with a single station and p equal to one reaches one. With N at least three and every band nonempty, at most two bands can be singletons. So choose one, one, and N minus two, with p one and p two equal to one, and p three equal to one over N minus two. "
    "For ten stations, that is one third of two plus seven eighths to the seventh, which is zero point seven nine eight, twice as good as the random choice. A brute-force search over all allocations confirmed this.",
], note="Slide note: the 1/3 weight appears because each band offers one third of the original capacity.")
SCENES += [
    takeaway("Question 2", "Goodput = Σ (bandwidth share) × (that band's success).\nA lone station with p = 1 never collides: give it a band.",
             "The pattern: goodput is the sum over bands of the bandwidth share times that band's success. And the trick for optimisation: a band with a single station that always sends has success probability one, so use singleton bands wherever you can."),
]
SCENES += pause_question(
    "Three bands of 1/3 each, N = 3 stations, one per band, all with p = 1. Normalised goodput?",
    ["1/3", "2/3", "1", "0.368"], 2,
    "Each band: 1 × 1 × (1-1)^0 = 1, weight 1/3, three bands: (1/3)(1+1+1) = 1. Perfect FDMA, no collisions.",
    "A quick check of the allocation idea. Three bands of one third each, three stations, one per band, all with p equal to one. What is the normalised goodput?",
    "Each band contributes one, with weight one third, three bands: the goodput is one. Perfect frequency division, no collisions at all. This is the N equals three special case of the optimal allocation.")

Q3a = [
    ("Attempts (including retries) form a Poisson process of rate g. Slots and frames last T. New sensing rule:", INK, 38),
    ("  • attempt arrives while the channel is idle: transmit at the next slot boundary", INK, 36),
    ("  • attempt arrives while busy: defer to a retry (already counted in g)", INK, 36),
    ("  • propagation negligible; the slot right after a transmission slot has NO transmissions", INK, 36),
    ("(1) Steady-state probability P_E that a slot is empty?   (2) Goodput, compared with ordinary Slotted ALOHA.", INK, 38),
]
Q3 = [
    ("G = g T.  A slot is empty in two DISJOINT ways:", INK, 40),
    ("   (a) the previous slot transmitted: this one is forced empty:   probability 1 - P_E", ORANGE, 38),
    ("   (b) the previous slot was empty AND had no arrivals:   P_E e^(-G)", ORANGE, 38),
    ("   P_E = (1 - P_E) + P_E e^(-G)   →   P_E (2 - e^(-G)) = 1   →   P_E = 1 / (2 - e^(-G))", GREEN, 42),
    ("Success needs: previous slot empty (P_E) AND exactly one arrival in it (G e^(-G)).", INK, 38),
    ("   η_sensing = P_E G e^(-G) = G e^(-G) / (2 - e^(-G))  <  G e^(-G) = η_slotted   for G > 0", GREEN, 42),
    ("G = 1:  P_E = 0.613,  η = 0.225 versus 0.368.   Sanity: G → ∞ gives P_E → 1/2.", PURPLE, 36),
]
SCENES += [
    question("Question 3: question", "QUESTION 3 (NEW) · Week 7 Recap, 26 Nov, pages 34-36", Q3a,
             "Question three: Poisson slotted ALOHA with a sensing rule. Attempts, including retries, arrive as a Poisson process of rate g, and slots and frames both have length T. "
             "A station whose attempt arrives while the channel is idle schedules its transmission for the next slot boundary. If the channel is busy, it defers, and that retry is already counted in g. Propagation is negligible, and after a transmission slot, the slot right after has no transmissions under this rule. "
             "Find the steady-state probability that a slot is empty, and the goodput, and compare with ordinary slotted ALOHA."),
    try_it("Question 3", "Write P_E in terms of the previous slot: two disjoint cases. Then success needs the previous slot to be empty too.",
           "Pause and try it. The hint: express the probability that a slot is empty in terms of the previous slot. There are two disjoint cases. Then ask what a success needs."),
    Scene(custom("Question 3: a two-state chain", p_sense),
          "Here is the picture. Every slot is empty or busy. After a busy slot, the next slot is forced to be empty, with probability one. After an empty slot, the next one is busy if at least one attempt arrived during it, and empty with probability e to the minus G. "
          "Because a busy slot always forces an empty one, each slot depends on the one before, and the equation we need is a balance equation."),
]
SCENES += chain("Question 3: solution", Q3, [4, 6, 7], [
    "Part one. A slot is empty in two disjoint ways. Either the previous slot transmitted, probability one minus P E, and then this slot is forced to be empty. Or the previous slot was empty and no attempts arrived during it: P E times e to the minus G. "
    "So P E equals one minus P E plus P E e to the minus G. Solve: P E times two minus e to the minus G equals one, so P E is one over two minus e to the minus G.",
    "Part two. A success in the current slot needs the previous slot to be empty, because otherwise the arrivals were deferred, and exactly one arrival in that slot. That is P E times G e to the minus G, which is G e to the minus G over two minus e to the minus G. "
    "The denominator is bigger than one, so this is smaller than the ordinary slotted goodput G e to the minus G, for every positive G.",
    "A numerical check. At G equal one, P E is zero point six one three, and the goodput is zero point two two five, against zero point three six eight for ordinary slotted ALOHA. A simulation of the slot process gave zero point six one two and zero point two two five. "
    "The slide's sanity check: as G goes to infinity, P E goes to one half, because busy and forced-empty slots alternate. And the discussion on the slide is important: this does not say that all sensing systems are worse. It says that this particular rule wastes a slot after every transmission.",
], note="Beyond the slide: this rule's goodput peaks at G about 0.77 with value 0.232, below 1/e = 0.368 (our computation).")
SCENES += [
    takeaway("Question 3", "Write a recursion for the state of a slot (disjoint cases), solve it,\nthen a success = right state in the previous slot AND exactly one arrival.",
             "The pattern: when a rule links a slot to the previous one, write a balance equation over disjoint cases and solve it. Then a success is the right previous state together with exactly one arrival."),
]

Q4a = [
    ("Poisson attempt rate g split EQUALLY between bands A and B. Frames last T and start at slot boundaries. A owns 2/3 of the bandwidth, B owns 1/3.", INK, 34),
    ("The base station listens to A on odd slots, B on even slots. A frame succeeds only if heard in full, without collision.", INK, 34),
    ("(1) η with T-long frames on both bands.", INK, 36),
    ("(2) Frames on B now last 2T, receiver still alternates: what changes?", INK, 36),
    ("(3) Instead the receiver listens to BOTH bands all the time, B frames last 2T: find η.", INK, 36),
]
Q4 = [
    ("G = g T. Attempts per band per slot: G/2.   Exactly one attempt on a band:  s = (G/2) e^(-G/2).", ORANGE, 38),
    ("(1) Each band is heard half the time:  η1 = (2/3 · 1/2 + 1/3 · 1/2) s = s/2 = (G/4) e^(-G/2)", GREEN, 40),
    ("(2) A 2T frame on B always covers a slot where the receiver listens to A: B is never heard in full.", INK, 36),
    ("      η2 = (2/3)(1/2) s = (G/6) e^(-G/2)", GREEN, 40),
    ("(3) Band A: (2/3) s = (G/3) e^(-G/2).  Band B: a 2T frame succeeds only if NO other B frame starts in the previous, current or next slot:", INK, 36),
    ("      s_B = (G/2) e^(-3G/2);  each success = TWO slots of useful time; B's share is 1/3", ORANGE, 36),
    ("      η3 = (G/3) e^(-G/2) + (1/3)(2 s_B) = (G/3) e^(-G/2) (1 + e^(-G))", GREEN, 42),
]
SCENES += [
    question("Question 4: question", "QUESTION 4 (NEW) · Week 7 Recap, 26 Nov, pages 37-39  ·  frequency-split family of 2024 Moed B Q2", Q4a,
             "Question four, the last and hardest ALOHA question: a receiver that alternates frequencies. Poisson attempts of rate g are split equally between two bands, A and B. Frames are T long and start at slot boundaries. Band A owns two thirds of the bandwidth, band B owns one third. "
             "The base station listens to A in odd slots and to B in even slots. A frame succeeds only if its whole transmission is heard without collision. "
             "Part one: the goodput with T-long frames. Part two: B frames last two T, and the receiver still alternates. Part three: the receiver listens to both bands at once, with B frames of two T.",
             exam="Several bands + schedule: 2024 Moed B Q2"),
    try_it("Question 4", "Each band gets G/2 attempts per slot. For part 3: which slots can a 2T frame on B collide with?",
           "Pause and try it. The hint: each band gets half of the attempts, so G over two per slot. For part three, ask which other B frames can overlap a frame that lasts two slots."),
    Scene(custom("Question 4: T frames, alternating receiver", p_alt(0)),
          "Here is the picture. The receiver alternates: A in the odd slots, B in the even slots. With T-long frames on both bands, a frame on A is heard only if it starts in an odd slot, and one on B only in an even slot. Each band is heard half of the time."),
    Scene(custom("Question 4: a 2T frame on B", p_alt(1)),
          "Now frames on B last two T. A frame on B covers two consecutive slots, and the receiver spends one of them listening to A. So no B frame is ever heard in full."),
]
SCENES += chain("Question 4: solution", Q4, [2, 4, 7], [
    "Write G as g times T. The attempts are split equally, so each band gets G over two attempts per slot. The chance of exactly one attempt on a band in a slot is s equals G over two times e to the minus G over two. "
    "Part one: each band is heard only half of the time, and the bandwidth shares two thirds and one third add up to one, so eta one is one half of s: G over four, times e to the minus G over two.",
    "Part two. A two T frame on B always overlaps a slot where the receiver listens to A. So no B frame can be heard fully, and only A contributes. Two thirds times one half times s gives eta two equal to G over six, times e to the minus G over two. So the goodput drops, from G over four to G over six.",
    "Part three. The receiver listens to both bands all the time. Band A contributes two thirds of s: G over three times e to the minus G over two. "
    "For band B, a two T frame that starts in a slot is hit by another B frame starting in the previous slot, the same slot, or the next slot. So no other starts in three slots, and exactly one start in this one. The probability is G over two, times e to the minus three G over two. Each success gives two slots of useful time, and B has one third of the bandwidth. "
    "Add up: G over three, e to the minus G over two, times one plus e to the minus G. At G equal one, the three goodputs are zero point one five two, zero point one zero one, and zero point two seven seven.",
], note="Checked: at G = 1, η1 = 0.152, η2 = 0.101, η3 = 0.277. A simulation of the B-band window rule agrees with s_B.")
SCENES += [
    takeaway("Question 4", "Split G between bands first. A 2-slot frame is hit by other starts in the 3 slots around it,\nand a success counts 2 slots of useful time × the band's share.",
             "The pattern: split G between bands first. For a frame that lasts several slots, count the slots in which another start would hurt: previous, current and next for a two-slot frame. Then multiply by the slots of useful time and by the band's bandwidth share."),
]

# ======== CSMA/CD ========
Q5a = [
    ("Max station separation 8 km, signal speed 4 × 10^7 m/s, bandwidth 5 MB/s. Ideal CSMA/CD.", INK, 38),
    ("(1) Minimum permissible frame length in bytes?", INK, 38),
    ("(2) The frame is raised to 3000 B at unchanged bandwidth: does the goodput go up or down? Why?", INK, 38),
    ("(3) With 3000 B frames, what is the maximum permissible bandwidth in MB/s?", INK, 38),
    ("(4) The bandwidth is raised from 5 to 7 MB/s: what happens to the normalised goodput?", INK, 38),
]
Q5 = [
    ("(1) Tprop = d / v = 8000 / (4 × 10^7) = 2 × 10^-4 s.   Ttrans ≥ 2 Tprop = 4 × 10^-4 s.", ORANGE, 38),
    ("      Lmin = B × 4 × 10^-4 s = 5 × 10^6 B/s × 4 × 10^-4 s = 2000 bytes.", GREEN, 42),
    ("(2) η = 1 / (1 + (2 Tprop / Ttrans)(1/S - 1)).   3000 B: Ttrans = 600 µs (was 400): the ratio shrinks: η UP.", INK, 36),
    ("(3) Ttrans = L / B ≥ 2 Tprop  →  B ≤ L / (2 Tprop) = 3000 / (4 × 10^-4) = 7.5 × 10^6 B/s = 7.5 MB/s.", GREEN, 38),
    ("(4) 7 MB/s is still legal (7 ≤ 7.5): Ttrans = 3000 / (7 × 10^6) = 429 µs ≥ 400 µs. Ttrans is SHORTER, so 2 Tprop / Ttrans grows: η goes DOWN.", INK, 36),
]
SCENES += [
    question("Question 5: question", "QUESTION 5 (NEW) · Week 7 Recap, 26 Nov, pages 40-42  ·  CSMA/CD frame size and goodput: 2017 Moed B Q2A", Q5a,
             "Question five of the new recap: a CSMA slash CD cable design. The maximum separation is eight kilometres, the signal speed is four times ten to the seven metres per second, and the bandwidth is five megabytes per second. Ideal CSMA slash CD. "
             "Part one: the minimum frame length in bytes. Part two: the frame is raised to three thousand bytes at unchanged bandwidth: does the goodput go up or down? Part three: with three thousand byte frames, what is the maximum bandwidth? Part four: what happens to the goodput if the bandwidth rises from five to seven megabytes per second?",
             chapter="CSMA/CD cable design", exam="CSMA/CD min frame, goodput: 2017 Moed B Q2A"),
    Scene(custom("Question 5: the numbers", p_cable),
          "First the units, because they are the trap. Capital B, megabytes per second: five megabytes per second is five million bytes per second, forty megabits per second. The propagation time is eight thousand metres over four times ten to the seven, which is two times ten to the minus four seconds: two hundred microseconds. "
          "And the transmission time must be at least two propagation times: four hundred microseconds."),
    try_it("Question 5", "Lmin = B × 2 Tprop (B is already in bytes per second). For parts 2-4: what happens to Ttrans?",
           "Pause and try it. The hint: the minimum frame is B times two Tprop, and the bandwidth is already in bytes per second, so no division by eight. For parts two to four, ask what happens to the transmission time, and how it enters the goodput."),
]
SCENES += chain("Question 5: solution", Q5, [2, 3, 4, 5], [
    "Part one. Tprop is two times ten to the minus four seconds. The transmission time must be at least two Tprop, four times ten to the minus four seconds. Multiply by the bandwidth, five million bytes per second: two thousand bytes. The slide agrees.",
    "Part two. The goodput formula is Ttrans over Ttrans plus two Tprop times one over S minus one. Divide top and bottom by Ttrans: one over one plus two Tprop over Ttrans times one over S minus one. With three thousand byte frames at the same bandwidth, Ttrans grows from four hundred to six hundred microseconds, so the ratio two Tprop over Ttrans shrinks. The goodput goes up. S and Tprop do not change.",
    "Part three. The legal condition is Ttrans at least two Tprop, so B is at most L over two Tprop. For three thousand bytes: three thousand over four times ten to the minus four, which is seven point five million bytes per second, seven point five megabytes per second. The slide does not write this number out, but part four is designed around it.",
    "Part four. Seven megabytes per second is below seven point five, so the frame is still legal. The transmission time of three thousand bytes is now four hundred twenty-nine microseconds, shorter than six hundred. The ratio two Tprop over Ttrans grows, so the normalised goodput decreases. "
    "The slide adds an important remark: normalised goodput can fall even though a faster link may still carry more useful bits per second.",
], note="Same lesson as videos 5b and 5d: a faster link or a longer cable means a larger a = Tprop/Ttrans and a worse η.")
SCENES += [
    Scene(custom("Question 5: the three cases compared", p_bars),
          "To see it, pick a contention behaviour. For many stations with p equal to one over N, the wasted slots are e minus one, about one point seven two. Then the goodput is zero point three six eight at two thousand bytes and five megabytes per second, zero point four six six at three thousand bytes, and falls to zero point three eight four at seven megabytes per second. "
          "These specific numbers are our illustration, since the question leaves S unspecified. The direction, up in part two and down in part four, holds for any S."),
    takeaway("Question 5", "Lmin = B × 2 Tprop.   Bmax = L / (2 Tprop).   η = 1 / (1 + 2 a A), a = Tprop / Ttrans.\nLonger frame: η up.  Faster link: η down.",
             "The pattern: the minimum frame is B times two Tprop, and the maximum bandwidth for a given frame is L over two Tprop. The goodput depends on a, propagation over transmission time. A longer frame lowers a and raises the goodput. A faster link raises a and lowers it. Always check the units: capital B means bytes."),
]
SCENES += pause_question(
    "A bus: d = 2 km, v = 2 × 10^8 m/s, bandwidth 10 MB/s (megabytes!). Minimum CSMA/CD frame?",
    ["100 bytes", "200 bytes", "400 bytes", "1600 bytes"], 1,
    "Tprop = 2000 / (2 × 10^8) = 10 µs. Lmin = 10^7 B/s × 20 µs = 200 bytes. (If it were 10 Mbit/s: 200 bits = 25 bytes.)",
    "Quick check. A bus of two kilometres, speed two times ten to the eight, bandwidth ten megabytes per second. What is the minimum frame?",
    "Propagation is ten microseconds. Two Tprop is twenty microseconds. Ten million bytes per second times twenty microseconds is two hundred bytes. If the bandwidth had been ten megabits per second, we would have gotten two hundred bits, which is twenty-five bytes. Check the units.")

# ======== Backoff ========
Q6a = [
    ("Two Ethernet stations start together; their first frames collide. Simplified UNCAPPED binary exponential backoff: after collision k each picks uniformly from {0, ..., 2^k - 1}. A further collision occurs exactly when the indices match.", INK, 34),
    ("(1) Probability of another collision after the k-th collision?", INK, 38),
    ("(2) K = total number of collisions before a success. Derive P(K = k) for k ≥ 1.", INK, 38),
    ("(3) Express E[K] as an infinite series.", INK, 38),
]
Q6 = [
    ("(1) After collision k there are 2^k choices; the stations match with probability 2^(-k).", ORANGE, 40),
    ("(2) K ≥ 1 already. Exactly k collisions: all k-1 earlier retries collide (j = 1, ..., k-1), then retry k succeeds.", INK, 36),
    ("      P(K = k) = [ Π_{j=1}^{k-1} 2^(-j) ] (1 - 2^(-k)) = 2^(-k(k-1)/2) (1 - 2^(-k))", GREEN, 42),
    ("      P(K=1) = 1/2,   P(K=2) = (1/2)(3/4) = 3/8,   P(K=3) = (1/8)(7/8) = 7/64", PURPLE, 38),
    ("(3) E[K] = Σ_{k≥1} P(K ≥ k).   P(K ≥ k) = Π_{j=1}^{k-1} 2^(-j) = 2^(-k(k-1)/2).", INK, 36),
    ("      E[K] = 1 + 1/2 + 1/8 + 1/64 + 1/1024 + ... = 1.642", GREEN, 44),
]
SCENES += [
    question("Question 6: question", "QUESTION 6 (NEW) · Week 7 Recap, 26 Nov, pages 43-45  ·  backoff: 2025 Moed B Q4.2 (why exponential)", Q6a,
             "Question six, the last of the new recap: two stations and backoff. Two Ethernet stations begin simultaneously and their first frames collide. In the simplified uncapped binary exponential backoff, after collision k each station independently chooses uniformly from zero to two to the k minus one. A further collision occurs precisely when the chosen indices match. "
             "Part one: the probability of another collision after the k-th. Part two: let K be the total number of collisions before a successful transmission, and derive P of K equals k. Part three: express the expected value of K as an infinite series.",
             chapter="Backoff: two stations", exam="Exponential backoff: 2025 Moed B Q4.2"),
    try_it("Question 6", "To have exactly k collisions: what must happen at retries 1, ..., k-1, and what at retry k?",
           "Pause and try it. The hint: to have exactly k collisions, what must happen at the first, second, up to the k minus first retry, and what must happen at retry k?"),
]
SCENES += chain("Question 6: solution", Q6, [1, 4, 6], [
    "Part one. After collision k, each station picks from two to the k indices, so the probability that they match, and collide again, is two to the minus k.",
    "Part two. The first collision is given, so K is at least one. To have exactly k collisions, the first k minus one retries must all collide, with probabilities one half, one quarter, and so on up to two to the minus k minus one, and then retry k must succeed, with probability one minus two to the minus k. "
    "The product of the first factors is two to the minus k times k minus one over two. So P of K equals one is one half, P of K equals two is three eighths, and P of K equals three is seven over sixty-four. The slide agrees with each of these.",
    "Part three. For a positive integer variable, the expected value is the sum over k of the probability that K is at least k. K at least k means the first k minus one retries all collided: two to the minus k times k minus one over two. The series is one plus one half plus one eighth plus one sixty-fourth, and so on, about one point six four two. "
    "As a check, the sum of k times P of K equals k gives the same number.",
], note="Video 5b solved the same number as E[X] = sum over k ≥ 0 of P(X > k): the index is shifted, the series is identical. Fixed range {0,1}: E = 2.")
SCENES += [
    Scene(custom("Question 6: the distribution of K", p_back),
          "Here is the distribution. Almost all of the probability sits on one, two and three collisions: one half, three eighths, and seven sixty-fourths. Four collisions is about one and a half percent, and five is under one tenth of a percent. The whole column adds up to one, which is a good check on the formula. "
          "And the mean, one point six four two, is smaller than the two collisions you expect with a fixed range of zero or one. That is why backoff doubles its range: it adapts to the load."),
    takeaway("Question 6", "P(K = k) = Π_{j<k} 2^(-j) × (1 - 2^(-k)).   E[K] = Σ P(K ≥ k) = 1.642.\nTail sums are easier than Σ k × P(K = k).",
             "The pattern: the probability of exactly k collisions is the product of the first k minus one collision probabilities, times the chance that the last one succeeds. And for the mean of a positive integer variable, sum the tail probabilities."),
]
SCENES += pause_question(
    "Two stations have just had their 4th collision (uncapped binary exponential backoff). Probability they pick the same index?",
    ["1/8", "1/16", "1/4", "1/15"], 1,
    "After collision k the range has 2^k values: 2^4 = 16 indices {0..15}, so P(same) = 16 × (1/16)^2 = 1/16 = 2^(-4).",
    "Quick check. Two stations have just had their fourth collision. What is the probability that they pick the same index?",
    "After the fourth collision the range is zero to fifteen, sixteen values. The chance of a match is one over sixteen, which is two to the minus four. After three collisions it was one eighth, as in the old recap.")

# ======== Error detection ========
D1 = [[1, 0, 1, 0], [0, 1, 1, 0], [1, 0, 0, 1]]
D2 = [[0, 1, 1, 0], [1, 1, 0, 1], [1, 1, 1, 0]]
SCENES += [
    S(bullets("Error detection: parity (both versions)", [
        "Repetition codes add redundancy and can sometimes correct errors",
        "1D (even) parity: one extra bit; detects an ODD number of flipped bits; cannot fix any",
        "2D parity: parity for every row AND column; one flipped bit sits where the failing row meets the failing column, and can be corrected",
        "Check bits can be flipped too: the failing row and the failing column of check bits point at it",
        "Fully explained in video 5c; here are the recap examples"]),
      "Now error detection, which is the same topic in both versions of the recap. A repetition code adds redundancy and can correct some errors. One dimensional even parity adds one bit and detects an odd number of flipped bits, but cannot fix them. "
      "Two dimensional parity checks every row and every column, so a single flipped bit is located where the failing row meets the failing column, and can be corrected. The check bits themselves can be flipped too, and the new recap has an example of that. Video five C explained all this in detail. Here are the recap examples.",
      chapter="Error detection"),
    Scene(custom("2D parity example 1: where is the error?", p_grid(D1, [0, 1, 0], [0, 0, 0, 1], 0, title="Even parity on every row and column. A single bit flipped in transit. This is what arrived.", note="Question: if row 1 and column 1 report parity errors, where was the flipped bit?")),
          "Example one, old pages thirty-two and thirty-three, new page forty-eight. Even parity is used on every row and column, and one bit flipped in transit. This table arrived. The old version asks: row one and column one report parity errors; where was the flipped bit? The new version just asks: where is the error?",
          exam="2D parity: locate and correct: 2020 Moed B Q4, 2023 Moed B Q4d"),
    try_it("2D parity example 1", "Count the ones in each row and each column, including its parity bit. Which sums are odd?",
           "Pause and try it. The hint: count the ones in each row and each column, including the parity bit. Which sums come out odd?"),
    Scene(custom("2D parity example 1: solution", p_grid(D1, [0, 1, 0], [0, 0, 0, 1], 0, hi={(1, 1)}, title="Row 1: 0+1+1+0 + parity 1 = 3 (odd).  Column 1: 0+1+0 + parity 0 = 1 (odd).  All others even.", note="The only cell on BOTH failing lines is row 1, column 1: that bit flipped. Flip it back (1 to 0) and every check passes.")),
          "Solution. Row zero: one, zero, one, zero is two ones, plus parity zero, even. Row one: zero, one, one, zero is two ones, but the parity bit is one, so the total is three, odd, a failing row. Row two is fine. "
          "Columns: column zero has two ones, fine. Column one has just one, plus parity zero, so odd, failing. Columns two and three are fine. The only cell on both failing lines is row one, column one. Flip it back, and every check passes. "
          "The error is at the intersection, as both slides say. One detail: the new table prints a corner bit of zero, which would itself not satisfy even parity here, it should be one. This is a small slip on the slide. It does not matter, because the answer comes from the data rows and columns."),
    Scene(custom("2D parity example 2 (new recap only)", p_grid(D2, [0, 0, 1], [0, 1, 0, 1], 0, title="Another received block, even parity, a single bit flipped. Where is the error?", note="New recap page 49. Hint: look for failing rows, failing columns, and check the parity column too.")),
          "Example two is only in the new recap, page forty-nine. Another block arrives, again with even parity and a single flipped bit. Where is the error? Look for failing rows and failing columns, and this time, also check the column of row parity bits."),
    try_it("2D parity example 2", "Check each row, each column, and the parity column itself (row parity bits plus the corner).",
           "Pause and try it. The hint: check each row, each column, and the parity column itself, the three row parity bits plus the corner bit."),
    Scene(custom("2D parity example 2: solution", p_grid(D2, [0, 0, 1], [0, 1, 0, 1], 0, hi={(1, 4)}, title="Row 1: 1+1+0+1 + parity 0 = 3 (odd). All columns even. Parity column 0+0+1 + corner 0 = 1 (odd).", note="Failing row 1 and a failing parity column: the error is row 1's own PARITY BIT (it should be 1). Flip it back.")),
          "Solution. Row zero has two ones, parity zero, fine. Row one: one, one, zero, one is three ones, plus parity bit zero, total three, odd, failing. Row two has three ones plus parity one, fine. "
          "Now the columns. Column zero: two ones, fine. Column one: three ones plus parity one, four, fine. Column two: two, fine. Column three: one plus parity one, two, fine. So no ordinary column fails. But the column of parity bits, zero, zero, one, with corner zero, has one one, so it is odd and fails. "
          "Failing row one, failing parity column: the error is at their crossing, which is row one's own parity bit. The data are fine, only the check bit flipped, and flipping it back repairs it. The slide gives the same answer."),
    takeaway("2D parity", "Failing row × failing column = the flipped bit (data OR check bit).\nOne error: located and corrected. Two errors: detected, not located.",
             "The pattern: the flipped bit is where the failing row meets the failing column. It may be a data bit, or one of the check bits, in which case the failing line is the column or row of check bits. One error is located and corrected, two errors are only detected."),
]

# ======== Summary ========
SCENES += [
    S(custom("The two versions: disagreements and slips", p_diff),
      "Did the two versions disagree? Not in any formula. I checked every number. Where they differ, the new version generalises the old one: the old backoff example is the case k equals three of the new two to the minus k, and the new definitions of goodput refine the old ones. "
      "The old numerical problems were dropped from the new version, but they remain fair game. I found three small slips. First, the 2D parity table in the new version prints a corner bit of zero, which does not satisfy even parity in example one: it should be one. The answer is unaffected. "
      "Second, in question five the slide never checks that seven megabytes per second is legal: it is, because the limit is seven point five. Third, the sensing result in question three holds only for this specific rule, as the slide itself warns.", chapter="Summary"),
    S(bullets("Common mix-ups", [
        "Capital B (bytes) versus small b (bits): 5 MB/s = 40 Mb/s",
        "Tprop is distance over SPEED, Ttrans is length over BANDWIDTH",
        "A tagged-station probability is not the network goodput: sum over stations",
        "Pure window 2T; each other pure station overlaps with 2 local intervals",
        "S per slot is not a fraction of time; expected failures = 1/S - 1",
        "A 2T frame needs silence in three slots (previous, current, next)",
        "2D parity: the flipped bit may be a check bit"]),
      "Common mix-ups from today. Capital B is bytes and small b is bits. Propagation is distance over speed and transmission is length over bandwidth. A tagged station's probability is not the network goodput: sum over stations. "
      "The pure window is two T, and every other pure station overlaps with two local intervals. The success probability per slot is not a fraction of time, and expected failures are one over S minus one. A two T frame needs silence in three slots. And in two D parity, the flipped bit may be a check bit."),
    S(bullets("Summary", [
        "Both recaps: windows, products of silences, Tprop versus Ttrans",
        "ALOHA: slotted N p (1-p)^(N-1), pure N p (1-p)^(2(N-1)), Poisson G e^(-G), G e^(-2G)",
        "Mixed, banded and sensing questions: tagged probability, then sum with the bandwidth share",
        "CSMA/CD: Lmin = 2 Tprop B, Bmax = L/(2 Tprop), η = 1/(1 + 2 a A)",
        "Backoff: P(same) = 2^(-k); P(K=k) = 2^(-k(k-1)/2)(1 - 2^(-k)); E[K] = 1.642",
        "Parity: failing row × failing column locates one flipped bit"]),
      "Let's summarize. Both recaps test the same skills: vulnerable windows, products of silences, and propagation versus transmission time. ALOHA: slotted is N p times one minus p to the N minus one, pure doubles the exponent, and the Poisson versions are G e to the minus G and G e to the minus two G. "
      "For mixed, banded, and sensing questions, compute the tagged probability first, then sum with the bandwidth share. For CSMA slash CD, the minimum frame is two Tprop times B, and the goodput is one over one plus two a A. Backoff: two to the minus k, the distribution of K, and the mean one point six four two. And in parity, the failing row and column locate the flipped bit."),
    S(bullets("Answer from memory before video 6", [
        "1. N slotted stations (p) and M pure stations (q): write P_S and P_P.",
        "2. 8 km, 4 × 10^7 m/s, 5 MB/s: minimum frame, and the largest bandwidth for 3000 B frames?",
        "3. Derive P(K = 3) for the two-station backoff and explain E[K] = 1.642.",
        "Then try the questions under this video on the course website."]),
      "Before video six, close your notes and answer three questions from memory. One: slotted ALOHA with N stations and M pure stations with probability q: write the success probabilities of a slotted and a pure station. "
      "Two: eight kilometres, four times ten to the seven metres per second, five megabytes per second: the minimum frame, and the largest bandwidth for three thousand byte frames. Three: derive the probability that K equals three in the two-station backoff, and explain the mean of one point six four two. "
      "Then try the understanding questions on the course website. In the next video, video six, we leave the shared wire and meet the switch: how a LAN learns where everybody is."),
]

def _split(scenes, limit=112):
    out = []
    for sc in scenes:
        if len(sc.say.split()) <= limit:
            out.append(sc); continue
        sents = re.split(r"(?<=[.!?])\s+", sc.say.strip())
        chunks, cur = [], []
        for t in sents:
            if cur and len(" ".join(cur + [t]).split()) > limit:
                chunks.append(" ".join(cur)); cur = [t]
            else:
                cur.append(t)
        chunks.append(" ".join(cur))
        for i, c in enumerate(chunks):
            out.append(Scene(sc.draw, c, sc.chapter if i == 0 else None, sc.pause, sc.exam))
    return out

SCENES = _split(SCENES)

QUESTIONS = [
    {"q": "Slotted ALOHA with N = 10 stations. Which p maximises the network success probability, and what is the maximum?",
     "options": ["p = 1/10, 0.387", "p = 1/19, 0.199", "p = 1/2, 0.01", "p = 1, 0"], "answer": 0,
     "explain": "N p (1-p)^(N-1) is maximised at p = 1/N: 0.9^9 = 0.387. (1/19 is the pure-ALOHA optimum, 0.199.)", "exam": True},
    {"q": "Binomial pure ALOHA: why is the exponent 2(N-1)?",
     "options": ["Each other station must be silent in two overlapping local slots", "There are twice as many stations", "Frames last twice as long", "Slots are twice as long"], "answer": 0,
     "explain": "A frame of length T overlaps two local slots of every other station; the vulnerable interval is 2T. (New recap page 21.)", "exam": True},
    {"q": "Mixed network: N slotted stations (p), M pure stations (q). Success probability of a tagged SLOTTED station?",
     "options": ["p (1-p)^(N-1) (1-q)^(2M)", "p (1-p)^(N-1) (1-q)^M", "p (1-p)^(2N) (1-q)^(2(M-1))", "N p (1-p)^(N-1)"], "answer": 0,
     "explain": "Other slotted: silent once; every pure station: two overlapping local intervals. (New recap Q1; like 2020 Moed B Q2.1.)", "exam": True},
    {"q": "Three bands of 1/3, N = 10 stations: one station alone in band 1 (p = 1), one alone in band 2 (p = 1), the other 8 in band 3 with p = 1/8. Goodput?",
     "options": ["0.798", "0.667", "0.387", "1"], "answer": 0,
     "explain": "(1/3)(1 + 1 + (7/8)^7) = (1/3)(2.393) = 0.798. (New recap Q2; like 2023 Moed A Q2 d-e.)", "exam": True},
    {"q": "In the sensing rule of Q3, what is the probability P_E that a slot is empty?",
     "options": ["1/(2 - e^(-G))", "e^(-G)", "1 - G e^(-G)", "1/2"], "answer": 0,
     "explain": "P_E = (1 - P_E) + P_E e^(-G), so P_E = 1/(2 - e^(-G)). At G = 1 this is 0.613."},
    {"q": "Alternating receiver (band A 2/3, B 1/3, T frames, G = 1): η1 = ?",
     "options": ["(G/4) e^(-G/2) = 0.152", "(G/6) e^(-G/2) = 0.101", "G e^(-G) = 0.368", "(G/3) e^(-G/2)(1+e^(-G)) = 0.277"], "answer": 0,
     "explain": "Each band is heard half of the time: η1 = s/2 with s = (G/2) e^(-G/2). (Recap Q4 part 1.)"},
    {"q": "A bus has d = 8 km, v = 4 × 10^7 m/s, B = 5 MB/s. Minimum CSMA/CD frame?",
     "options": ["2000 bytes", "250 bytes", "16000 bytes", "400 bytes"], "answer": 0,
     "explain": "Tprop = 200 µs; Lmin = 5 × 10^6 B/s × 400 µs = 2000 bytes. (Recap Q5; like 2017 Moed B Q2A item 1.)", "exam": True},
    {"q": "Same bus with 3000 B frames: maximum permissible bandwidth?",
     "options": ["7.5 MB/s", "5 MB/s", "7.5 Mb/s", "12 MB/s"], "answer": 0,
     "explain": "B ≤ L / (2 Tprop) = 3000 / (4 × 10^-4 s) = 7.5 MB/s. Going from 5 to 7 MB/s is still legal, but η falls because Ttrans shrinks."},
    {"q": "Two stations, uncapped binary exponential backoff. P(K = 2), the probability of exactly two collisions in total?",
     "options": ["3/8", "1/2", "1/8", "7/64"], "answer": 0,
     "explain": "P(K=2) = (1/2)(1 - 1/4) = 3/8. (Recap Q6; P(K=1) = 1/2, P(K=3) = 7/64.)", "exam": True},
    {"q": "In an even-parity 2D block only row 2 and column 0 fail. Where is the flipped bit?",
     "options": ["Row 2, column 0", "Row 0, column 2", "The corner", "It cannot be located"], "answer": 0,
     "explain": "The flipped bit is at the intersection of the failing row and column. (Recap parity examples; like 2020 Moed B Q4 and 2023 Moed B Q4d.)", "exam": True},
    {"q": "Explain why the three-band question is best solved with one station alone in two of the bands, and give the goodput formula.",
     "open": True,
     "explain": "A band is an independent slotted channel contributing (1/3) N_i p_i (1-p_i)^(N_i - 1), at most 1/3. A band with one station sending with p = 1 never collides and reaches the maximum, so use two singleton bands (all three must be nonempty) and put the other N-2 stations in the third band with p = 1/(N-2): η = (1/3)[2 + (1 - 1/(N-2))^(N-3)]. (Recap Q2; like 2023 Moed A Q2 d-e.)"},
    {"q": "Derive P(K = k) and E[K] for two stations with uncapped binary exponential backoff, and explain why 1.642 beats a fixed window {0,1} (E = 2).",
     "open": True,
     "explain": "After collision j the stations match with probability 2^(-j). P(K=k) = prod_{j<k} 2^(-j) × (1 - 2^(-k)) = 2^(-k(k-1)/2)(1 - 2^(-k)). E[K] = sum_{k>=1} P(K>=k) = 1 + 1/2 + 1/8 + 1/64 + ... = 1.642. The window doubles, so repeated collisions become ever less likely, whereas with a fixed window {0,1} every round collides with probability 1/2 (E = 2). (Recap Q6; like 2025 Moed B Q4.2.)"},
]

EXAM_FOCUS = [
    "ALOHA: find the vulnerable window, count the overlapping intervals of each protocol, then multiply the silences (tagged station) and sum over stations.",
    "Splitting bandwidth or a listening schedule: goodput = sum of (bandwidth share x useful slots x success); a lone station with p = 1 never collides.",
    "CSMA/CD: Lmin = B x 2 Tprop, Bmax = L/(2 Tprop), goodput 1/(1 + 2 a A); watch MB/s versus Mb/s.",
    "Backoff: P(same) = 2^(-k), P(K=k) = 2^(-k(k-1)/2)(1 - 2^(-k)), E[K] = 1.642 via the tail sum.",
    "2D parity: the failing row and failing column give the flipped bit, which may be a check bit.",
]

EXAM_PRACTICE = [
    "2019 Moed B, Question 2 (two buses, slotted and pure ALOHA with slots of 2T) (exam/67594_2019_1_2_1.pdf); no official solution in the folder; items 1-3 solved in video 5d.",
    "2020 Moed B, Question 2 item 1 a-c (mixed pure and slotted units) and Question 4 item 4 (2D parity) (exam/67594_2020_1_2_1.pdf); no official solution in the folder.",
    "2023 Moed A, Question 2 (slotted B, pure C, split bands, CSMA/CD with zero propagation) (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf.",
    "2024 Moed B, Question 2 (Slotted ALOHA over two channels F1, F2) (exam/67594_2024_2_2_1.pdf); no official solution in the folder.",
    "2017 Moed B, Question 2 Part A (CSMA/CD, N hosts, minimum frame, goodput) (exam/67594_2017_1_2_1.pdf); no official solution in the folder.",
    "2025 Moed B, Question 4 item 2 (fixed versus exponential backoff range) (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf.",
    "2023 Moed B, Question 4 item d (repetition, parity, 2D parity with at most one error) (exam/67594_2023_1_2_1.pdf); official solution: exam/exam - solved/Exam 2023B - solution (1).pdf.",
]

CHEATSHEET = [
    "Units: B = link rate; 1 B = 8 bits; 5 MB/s = 40 Mb/s. Ttrans = L/B, Tprop = d/v.",
    "Vulnerable window: slotted T, pure 2T. Binomial: N p (1-p)^(N-1) and N p (1-p)^(2(N-1)); best p = 1/N and 1/(2N-1).",
    "Poisson: G = g T; slotted G e^(-G) (max 1/e at G=1); pure G e^(-2G) (max 1/(2e) at G=1/2). Pure needs the factor G.",
    "Mixed N slotted (p) + M pure (q): P_S = p(1-p)^(N-1)(1-q)^(2M); P_P = q(1-p)^(2N)(1-q)^(2(M-1)); eta = N P_S + M P_P.",
    "Three bands: random band eta = (Np/3)(1-p/3)^(N-1); assigned eta = (1/3) sum N_i p_i (1-p_i)^(N_i-1); best (1,1,N-2), p = 1,1,1/(N-2).",
    "Sensing rule Q3: P_E = 1/(2 - e^(-G)); eta = G e^(-G)/(2 - e^(-G)) < G e^(-G).",
    "Alternating receiver: eta1 = (G/4)e^(-G/2); 2T frames on B: eta2 = (G/6)e^(-G/2); both bands heard: eta3 = (G/3)e^(-G/2)(1 + e^(-G)).",
    "CSMA/CD: Lmin = B x 2 Tprop; Bmax = L/(2 Tprop); eta = 1/(1 + 2 a A), A = 1/S - 1, a = Tprop/Ttrans; large N: A = e - 1.",
    "Backoff: P(match after k) = 2^(-k); P(K=k) = 2^(-k(k-1)/2)(1 - 2^(-k)); E[K] = sum of 2^(-k(k-1)/2) = 1.642.",
    "2D parity: failing row x failing column = flipped bit (data or check bit). 1D parity detects odd numbers of flips only.",
]
