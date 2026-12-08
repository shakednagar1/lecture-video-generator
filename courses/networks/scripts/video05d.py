from engine import *
from PIL import Image, ImageDraw
import math, re

L2 = "lectures/2 layers+broadcast.pptx.pdf"
SOL23A = "exam/exam - solved/Exam_2023A_-_solution.pdf"
SOL25A = "exam/exam - solved/moed-a-sol.pdf"
SOL25B = "exam/exam - solved/moed-b-sol.pdf"

VIDEO = {
    "id": "v05d-calculations-practice",
    "number": 5.7,
    "label": "5d",
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Calculations practice: probability, ALOHA and CSMA/CD",
    "subtitle": "A problem-solving session: nine calculation problems from the recitations and past exams, solved step by step, from easy to exam level",
    "source": "Recitations 2-4, Week 7 Recap, past exams",
    "recitation": "Recitations 2-4",
}

# ---------------- helpers ----------------
def calc(title, lines, upto=None, note=None, y0=230, gap=None):
    """lines: list of (text, colour, size). Reveals the first `upto` lines."""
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
            f = font(size, bold=(r == 0))
            d.text((xx + 12, y + (rowh - size) / 2 - 4), str(cell), font=f, fill=col)
            xx += colw[c]
        y += rowh
        d.line([(x, y - 4), (x + sum(colw), y - 4)], fill=(51, 65, 85), width=2)
    return y

def chain(title, lines, cuts, says, note=None, exam=None, chapter=None, pauses=None):
    """One scene per step: scene i shows the first cuts[i] lines (the newest line highlighted)."""
    out = []
    for i, (cut, say) in enumerate(zip(cuts, says)):
        last = i == len(cuts) - 1
        out.append(Scene(calc(title, lines, upto=cut, note=(note if last else None)), say,
                         chapter if i == 0 else None, 0.7, exam if i == 0 else None))
    return out

def question(title, source, lines, say, exam=None, chapter=None, note=None):
    """A problem statement card: source tag on top, then the (translated) question."""
    L = [(source, CYAN, 32)] + lines
    return Scene(calc(title, L, note=note, gap=16), say, chapter, 0.7, exam)

def try_it(n, hint, say):
    def p(d, im):
        box(d, (200, 260, W - 200, 470), "", fill=PALE_PU, outline=PURPLE, width=4)
        center_text(d, 960, 330, "Pause and try it", 78, PURPLE, True)
        center_text(d, 960, 420, f"Problem {n}: pen and paper, five minutes.", 40, INK)
        text_block(d, (260, 560), "Use the five steps: model, event, formula with symbols, numbers, sanity check.", 40, GREY, maxw=1400)
        box(d, (200, 740, W - 200, 930), "Hint: " + hint, fill=PALE_TE, outline=TEAL, size=38, color=TEAL)
    return Scene(custom(f"Problem {n}: your turn", p), say, None, 6.0)

def takeaway(n, text, say):
    def p(d, im):
        center_text(d, 960, 330, "TAKEAWAY PATTERN", 52, ORANGE, True)
        box(d, (160, 440, W - 160, 800), text, fill=PALE_OR, outline=ORANGE, size=48, color=INK, bold=True)
    return Scene(custom(f"Problem {n}: the pattern", p), say)

# ---------------- diagrams ----------------
def p_slots3(step):
    def p(d, im):
        text_block(d, (110, 190), "Four stations, p = 1/4 each. A slot succeeds with probability S = 27/64.", 40, GREY)
        for i in range(3):
            x = 150 + i * 580
            box(d, (x, 350, x + 520, 560), "", fill=PALE_TE if step == 0 else PALE_RE, outline=TEAL if step == 0 else RED, width=4)
            center_text(d, x + 260, 400, f"Slot {i + 1}", 44, INK, True)
            if step == 0:
                center_text(d, x + 260, 480, "success: 27/64 = 0.42\nfail: 37/64 = 0.58", 36, TEAL)
            else:
                center_text(d, x + 260, 480, "fails: 37/64 = 0.58", 40, RED, True)
                if i < 2:
                    center_text(d, x + 550, 455, "×", 56, INK, True)
        if step >= 1:
            box(d, (150, 650, W - 150, 760), "(37/64)^3 = 0.193  is the chance that ALL three fail", fill=PALE_RE, outline=RED, size=42, bold=True)
            box(d, (150, 800, W - 150, 910), "P(at least one success) = 1 - 0.193 = 0.807", fill=(20, 70, 55), outline=GREEN, size=48, color=GREEN, bold=True)
    return p

def p_halve(d, im):
    text_block(d, (110, 190), "Pure ALOHA: my frame starts at time t0. Another frame that STARTS inside the window destroys it.", 36, GREY)
    def row(y, flen, label, g):
        u = 300  # pixels per T
        x0 = 900
        d.line([(150, y + 90), (1770, y + 90)], fill=DIM, width=3)
        d.rectangle([x0, y, x0 + flen * u, y + 80], fill=CYAN, outline=INK, width=3)
        center_text(d, x0 + flen * u / 2, y + 40, label, 30, BG, True)
        a, b = x0 - flen * u, x0 + flen * u
        d.line([(a, y + 120), (b, y + 120)], fill=ORANGE, width=8)
        d.line([(a, y + 105), (a, y + 135)], fill=ORANGE, width=6)
        d.line([(b, y + 105), (b, y + 135)], fill=ORANGE, width=6)
        center_text(d, (a + b) / 2, y + 175, g, 36, ORANGE, True)
    row(300, 1.0, "frame T", "window = 2T      G = 0.25      P = e^-0.5 = 0.607")
    row(640, 0.5, "T/2", "window = T (half as long)      G' = 0.125      P = e^-0.25 = 0.779")

def p_p3(step):
    def p(d, im):
        X = lambda t: 200 + 400 * t
        text_block(d, (110, 175), "Slots of length 2T; every frame lasts T. A frame of B starts X after the slot start, with X between 0 and T.", 34, GREY)
        for t, lab in ((0, "0"), (2, "2T"), (4, "4T")):
            d.line([(X(t), 290), (X(t), 740)], fill=GREY, width=3)
            center_text(d, X(t), 770, lab, 34, INK, True)
        def fr(t0, y, color, label, fadecol=None):
            d.rectangle([X(t0), y, X(t0 + 1), y + 55], fill=color, outline=INK, width=2)
            center_text(d, X(t0 + 0.5), y + 28, label, 28, BG, True)
        fr(2.0, 320, CYAN, "A frame [2T, 3T]")
        fr(2.3, 400, ORANGE, "B frame, X = 0.3T")
        fr(2.8, 480, PINK, "B frame, X = 0.8T")
        text_block(d, (X(0) + 20, 335), "slot k = 1", 30, CYAN, True)
        d.line([(X(2.9), 300), (X(2.9), 560)], fill=RED, width=5)
        center_text(d, X(2.9), 600, "t = 2.9T: all three are on the air together", 32, RED, True)
        if step >= 1:
            d.rectangle([X(0.5), 650, X(1.5), 705], fill=DIM, outline=GREY, width=2)
            center_text(d, X(1.0), 678, "B frame of the slot before", 24, INK)
            text_block(d, (X(0) + 20, 715), "It ends at 1.5T, long before 2T.\nNeighbouring slots never overlap.", 28, GREY, maxw=760)
    return p

def p_p4(d, im):
    X = lambda t: 300 + 500 * t
    text_block(d, (110, 175), "Time axis in slots of length T. Both networks, one interval [T, 2T].", 36, GREY)
    center_text(d, 160, 380, "Network B\nslotted", 32, CYAN, True)
    d.rectangle([X(1), 340, X(2), 420], fill=PALE_TE, outline=CYAN, width=3)
    d.rectangle([X(1) + 10, 350, X(2) - 10, 410], fill=CYAN)
    center_text(d, X(1.5), 380, "H1 alone sends", 32, BG, True)
    center_text(d, 160, 640, "Network C\npure", 32, ORANGE, True)
    d.rectangle([X(1.4), 600, X(2.4), 680], fill=ORANGE, outline=INK, width=3)
    center_text(d, X(1.9), 640, "H2 alone", 32, BG, True)
    a, b = X(0.4), X(2.4)
    d.line([(a, 730), (b, 730)], fill=PINK, width=8)
    d.line([(a, 715), (a, 745)], fill=PINK, width=6)
    d.line([(b, 715), (b, 745)], fill=PINK, width=6)
    center_text(d, (a + b) / 2, 790, "everybody else silent on C for two slots (including H1)", 32, PINK, True)
    for t in (1, 2):
        d.line([(X(t), 300), (X(t), 700)], fill=GREY, width=2)
    center_text(d, X(1), 270, "T", 30, GREY)
    center_text(d, X(2), 270, "2T", 30, GREY)

def p_bus(d, im):
    text_block(d, (110, 175), "Bus of 2.5 km, 100 Mbps, signal speed 2.5 × 10^8 m/s, N = 10 stations, frames of 1000 bytes.", 38, GREY)
    d.line([(260, 520), (1660, 520)], fill=GREY, width=10)
    for i in range(10):
        x = 300 + i * 150
        d.line([(x, 520), (x, 440)], fill=GREY, width=4)
        d.rectangle([x - 30, 380, x + 30, 440], fill=PINK, outline=INK, width=2)
        center_text(d, x, 410, str(i + 1), 28, BG, True)
    d.line([(260, 600), (1660, 600)], fill=ORANGE, width=6)
    d.line([(260, 585), (260, 615)], fill=ORANGE, width=6)
    d.line([(1660, 585), (1660, 615)], fill=ORANGE, width=6)
    center_text(d, 960, 650, "2.5 km", 40, ORANGE, True)
    box(d, (260, 740, 1660, 960), "", fill=PALE_PU, outline=PURPLE)
    text_block(d, (300, 760), "Tprop = d / v = 2500 / (2.5 × 10^8) = 10 µs\nTtrans = L / B = 8000 bits / 100 Mbps = 80 µs\nContention slot = 2 Tprop = 20 µs", 38, INK, maxw=1300)

def p_spectrum(step):
    def p(d, im):
        text_block(d, (110, 175), "Network C, pure ALOHA. Its bandwidth is split into two bands that do not interfere with each other.", 38, GREY)
        x0, x1 = 200, 1720
        xm = x0 + (x1 - x0) // 3
        box(d, (x0, 300, xm, 420), "F1: 1/3 of the bandwidth", fill=PALE_TE, outline=TEAL, size=32, color=TEAL, bold=True)
        box(d, (xm, 300, x1, 420), "F2: 2/3 of the bandwidth", fill=PALE_PU, outline=PURPLE, size=36, color=PURPLE, bold=True)
        if step >= 1:
            for i in range(4):
                circle(d, (x0 + 60 + i * 110, 520), 36, fill=CYAN, outline=INK, text=f"U{i + 1}", size=28)
            center_text(d, (x0 + xm) // 2, 610, "m = n - 1 units share F1\nthey play pure ALOHA: p = 1/(2n-3)", 32, TEAL, True)
            circle(d, ((xm + x1) // 2, 520), 44, fill=PINK, outline=INK, text="U5", size=32)
            center_text(d, (xm + x1) // 2, 620, "ONE unit alone in F2\nit always sends: p = 1", 34, PURPLE, True)
        if step >= 2:
            box(d, (200, 740, 1720, 830), "goodput = (1/3) × P_F1  +  (2/3) × P_F2", fill=PALE_OR, outline=ORANGE, size=44, bold=True)
            box(d, (200, 860, 1720, 960), "P_F2 = 1 (nobody to collide with) gives 2/3 at once", fill=(20, 70, 55), outline=GREEN, size=40, color=GREEN, bold=True)
    return p

def p_capture(d, im):
    text_block(d, (110, 175), "N = 5 units, one channel F1 (it has all the bandwidth, q = 0). Every unit sends in a slot with probability p.", 36, GREY)
    xs = [360 + i * 300 for i in range(5)]
    for i, x in enumerate(xs):
        circle(d, (x, 330), 44, fill=CYAN, outline=INK, text=f"U{i + 1}", size=32)
    box(d, (160, 560, 1760, 640), "Capture rule: 1 sender succeeds; k > 1 senders: exactly TWO (chosen uniformly) succeed", fill=PALE_TE, outline=TEAL, size=34, color=TEAL, bold=True)
    for i in (0, 2, 3):
        d.line([(xs[i], 376), (xs[i], 555)], fill=TEAL, width=5)
    circle(d, (xs[2], 330), 44, fill=GREEN, outline=INK, text="U3", size=32)
    circle(d, (xs[3], 330), 44, fill=GREEN, outline=INK, text="U4", size=32)
    center_text(d, 960, 700, "Example: U1, U3, U4 sent (k = 3); the lottery picked U3 and U4. U1 failed.", 34, GREEN, True)
    box(d, (160, 780, 1760, 960), "", fill=PALE_PU, outline=PURPLE)
    text_block(d, (200, 800), "Successes in a slot = min(k, 2). By symmetry every unit is equally likely to be one of them. So:\nP(H1 succeeds) = E[min(k, 2)] / N", 38, INK, maxw=1500)

def p_tree(step):
    def p(d, im):
        text_block(d, (110, 175), "Every transmission picks its rate at random, then succeeds or fails.", 38, GREY)
        box(d, (120, 520, 420, 620), "one transmission", fill=CARD, outline=PURPLE, size=34, bold=True)
        box(d, (620, 330, 1060, 430), "rate R   (q = 0.4)", fill=PALE_TE, outline=TEAL, size=38, bold=True)
        box(d, (620, 710, 1060, 810), "rate R/2   (1-q = 0.6)", fill=PALE_PU, outline=PURPLE, size=38, bold=True)
        arrow(d, (420, 550), (610, 400), GREY, 5)
        arrow(d, (420, 590), (610, 730), GREY, 5)
        leaves = [(330, "fail  0.2", RED, "0.4 × 0.2 = 0.08"), (430, "success  0.8", GREEN, "0.4 × 0.8 = 0.32"),
                  (710, "fail  0.1", RED, "0.6 × 0.1 = 0.06"), (810, "success  0.9", GREEN, "0.6 × 0.9 = 0.54")]
        for y, lab, col, prob in leaves:
            hl = step >= 1 and col == RED
            box(d, (1260, y - 5, 1560, y + 75), lab, fill=(PALE_RE if col == RED else (20, 70, 55)), outline=col, size=34, color=col, bold=True, width=5 if hl else 3)
            d.line([(1060, 380 if y < 600 else 760), (1250, y + 35)], fill=GREY, width=4)
            center_text(d, 1740, y + 35, prob, 30, INK if not hl else RED, hl)
        if step >= 1:
            box(d, (200, 905, W - 200, 995), "P(fail) = 0.08 + 0.06 = 0.14      P(R/2 | fail) = 0.06 / 0.14 = 3/7      P(R | fail) = 4/7", fill=PALE_RE, outline=RED, size=36, bold=True)
    return p

def p_thresh(d, im):
    text_block(d, (110, 190), "Split into k packets only when the channel is bad:  p ≥ 2k / (3k + 2)", 44, ORANGE, True)
    rows = [["k (packets)", "threshold p", "meaning"],
            ["1", "-", "same as one packet: nothing to decide"],
            ["2", "0.500", "split only if more than half the attempts fail"],
            ["3", "0.545", ""],
            ["4", "0.571", ""],
            ["10", "0.625", ""],
            ["very large", "2/3 = 0.667", "the threshold never exceeds 2/3"]]
    grid_table(d, 140, 330, [330, 360, 1000], rows, size=38, rowh=78, colors=[INK, ORANGE, GREY])
    text_block(d, (110, 900), "Why? Every extra small packet pays its own round trip of waiting (2 Tprop). Splitting saves retransmitted bytes only if errors are frequent.", 34, GREY)

# ---------------- scenes ----------------
S = Scene
SCENES = []

# ======== Welcome ========
SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is video five D of the course Introduction to Communication Networks. It is a different kind of video: a problem-solving session. "
      "There is no new theory. We take nine calculation problems on probability, ALOHA and CSMA slash CD, from the recitations and from past exams, and we solve each one step by step. "
      "This is the video to watch with a pen in your hand.", chapter="Welcome", pause=1.0),
    S(bullets("Hook: can you do an exam calculation?", [
        "Exam calculation questions look scary: a long story, many symbols",
        "Underneath there are only about eight patterns",
        "Today: nine problems, from easy to exam level",
        "Recognise the pattern, write the formula, plug in the numbers"]),
      "Exam calculation questions look scary. There is a long story, there are many symbols, and the clock is ticking. But underneath, there are only about eight patterns. "
      "Today we practise them on nine problems, from easy to exam level. Your skill is to recognise the pattern, write the formula, and plug in the numbers. "
      "Remember our running story: your laptop opens a web page over WiFi. Before your frame even reaches the access point, it has to win the shared channel. These calculations measure how well that goes."),
    S(bullets("Where we are", [
        "Layer: link layer, sharing one wire (videos 5a, 5b, 5c)",
        "Video 5c: error detection, how a receiver notices a damaged frame",
        "This video: calculations for probability, ALOHA and CSMA/CD",
        "Next, video 6: switches, how a LAN forwards frames",
        "Problems already solved in videos 4, 5a and 5b are NOT repeated"]),
      "Where are we? We are still on the link layer, in the part about sharing one wire. Video five C covered error detection: how a receiver notices a damaged frame. "
      "This video is calculation practice for everything in videos four, five A and five B. The next video, video six, is about switches. "
      "One promise: the problems solved in videos four, five A and five B, such as the two-network example, the sensors and cameras, and the minimum frame size, are not repeated here. Every problem today is new."),
]

# ======== Method ========
SCENES += [
    S(calc("What you need first: probability", [
        ("P(not A) = 1 - P(A).      'At least one' = 1 - P(none).", INK, 44),
        ("Independent events multiply:  P(A and B) = P(A) × P(B).", INK, 44),
        ("Total probability:  P(F) = sum of  P(F | case) × P(case).", INK, 44),
        ("Bayes:  P(case | F) = P(F | case) × P(case) / P(F).", INK, 44),
        ("Geometric: success probability P per try:  expected tries = 1/P,  expected failures = 1/P - 1.", ORANGE, 44),
        ("Expected time = (1/P - 1) × (time of one failure) + (time of the success).", ORANGE, 44)],
        note="Video four, in six lines. Everything today is built from these."),
      "First, what you need. From video four, the probability toolkit in six lines. "
      "Not A is one minus A, and at least one means one minus the chance of none. Independent events multiply. Total probability splits into cases, and Bayes turns it around. "
      "For a geometric process, with success probability P per try, the expected number of tries is one over P, and the expected number of failures is one over P minus one. "
      "And the expected time is the expected number of failures times the time of one failure, plus the time of the success. Keep this last line in mind. It appears in problem nine.", chapter="The method"),
    S(calc("What you need first: ALOHA and CSMA/CD", [
        ("Slotted ALOHA, N stations, each sends w.p. p:   success = N p (1-p)^(N-1).   Best p = 1/N, limit 1/e = 0.37.", INK, 40),
        ("Pure ALOHA: a frame is hit by any frame starting within one frame time before or after:   p (1-p)^(2(N-1)).   Limit 1/(2e) = 0.18.", INK, 40),
        ("Poisson model, G = g × T:   slotted  G e^(-G),   pure  G e^(-2G).", INK, 40),
        ("CSMA/CD:  Tprop = d / v,   Ttrans = L / B,   Lmin = 2 Tprop B.", INK, 40),
        ("Contention slot 2 Tprop.  S = N p (1-p)^(N-1),  wasted slots A = 1/S - 1,", INK, 40),
        ("      goodput = Ttrans / (Ttrans + 2 Tprop A) = 1 / (1 + 2 A a),   a = Tprop / Ttrans.", ORANGE, 44)],
        note="Videos 5a and 5b in six lines."),
      "And from videos five A and five B. Slotted ALOHA success is N p times one minus p to the N minus one. Pure ALOHA doubles the exponent, because the window is two frame times. "
      "In the Poisson model, with G equal to g times T, slotted is G e to the minus G, and pure is G e to the minus two G. "
      "For CSMA slash CD, propagation time is distance over speed, transmission time is length over bandwidth, and the minimum frame is two times propagation time times bandwidth. "
      "The goodput is transmission time divided by transmission time plus two propagation times times the expected wasted slots. Dividing by transmission time gives one over one plus two A a."),
    S(bullets("The five-step method", [
        "1. MODEL: slotted or pure? binomial or Poisson? which window? which time units?",
        "2. EVENT: say in words what must happen ('exactly one sends', 'at least one succeeds')",
        "3. FORMULA: write it with symbols FIRST, numbers later",
        "4. NUMBERS: plug in, keep fractions as long as you can",
        "5. SANITY: is it between 0 and 1? check a limit (p = 0, N = 1, large N)"],
        upto=None),
      "Here is the method we use for every problem. Step one, the model: is it slotted or pure, binomial or Poisson, and in what units is time measured? "
      "Step two, the event: say in words exactly what has to happen, for example exactly one station sends, or at least one succeeds. "
      "Step three, write the formula with symbols first. Step four, plug in numbers, and keep fractions as long as you can. "
      "Step five, a sanity check: a probability must be between zero and one, and a limit case, like p equal to zero or one station only, must give an answer you can predict. In an exam, symbols earn most of the points. Numbers are only for checking."),
]

# ======== Warm-up ========
P1 = [
    ("Four saturated stations attempt independently with p = 1/4 in every slot.", INK, 38),
    ("How likely is it that at least one successful transmission occurs in the next three slots?", INK, 38),
    ("Model: slotted ALOHA, every slot independent.  One slot succeeds when EXACTLY ONE station sends.", INK, 38),
    ("S = N p (1-p)^(N-1) = 4 × (1/4) × (3/4)^3 = (3/4)^3 = 27/64 = 0.4219", ORANGE, 44),
    ("All three slots fail:  (1 - S)^3 = (37/64)^3 = 0.1932", ORANGE, 44),
    ("At least one success = 1 - P(all fail) = 1 - 0.1932 = 0.807", GREEN, 50),
    ("Bonus: expected slots until the first success = 1/S = 64/27 = 2.37, so 1/S - 1 = 1.37 failed slots first.", PURPLE, 36),
]
SCENES += [
    question("Problem 1: question", "PROBLEM 1 of 9  ·  Week 7 Recap, PDF page 20 (our solution follows the recap)", P1[:2],
             "Problem one, from the week seven recap. Four saturated stations attempt independently with probability one quarter in every slot. Saturated means they always have something to send. "
             "How likely is it that at least one successful transmission occurs in the next three slots? Take a moment to read it, and think about which model applies.", chapter="Warm-up"),
    try_it(1, "What is the chance that ONE slot succeeds? Then ask: what is the opposite of 'at least one'?",
           "Pause the video and try it. A hint: first find the chance that one single slot succeeds. Then think about what the opposite of at least one is."),
]
SCENES += chain("Problem 1: solution", P1[2:], [1, 2, 3, 4, 5], [
    "Step one, the model. This is slotted ALOHA, and each slot is independent. A slot succeeds when exactly one station sends.",
    "Step two, the formula for one slot: N p times one minus p to the N minus one. That is four times one quarter times three quarters cubed, which is three quarters cubed: twenty-seven over sixty-four, about zero point four two.",
    "Step three. At least one success in three slots is awkward to count directly, so use the opposite. All three slots fail, and the slots are independent, so we multiply: thirty-seven over sixty-four, cubed, is about zero point one nine three.",
    "Step four, the answer: one minus zero point one nine three, which is zero point eight zero seven. The sanity check: more slots give more chances, so the answer must be bigger than the single-slot zero point four two. It is.",
    "A bonus that exams like. The expected number of slots until the first success is one over S, which is sixty-four over twenty-seven, about two point three seven. So the expected number of failed slots before it is one point three seven. Tries, and failures: do not mix them up.",
], note="Trap: 3 × S = 1.27 is not a probability. Slots are not disjoint events, so you cannot add. Use 1 - P(none).")
SCENES += [
    Scene(custom("Problem 1: the picture", p_slots3(1)),
          "Here is the picture. Each slot fails with probability thirty-seven over sixty-four. The three slots are independent, so all three fail with probability zero point one nine three, and the rest, zero point eight zero seven, is the chance of at least one success."),
    takeaway(1, "'At least one' = 1 - P(none).\nOne slot: N p (1-p)^(N-1).  Independent slots: multiply.",
             "The pattern to remember: at least one equals one minus the chance of none. Compute one slot with N p times one minus p to the N minus one, then multiply over independent slots."),
]

P2 = [
    ("Poisson attempts, rate g frames per second. Pure ALOHA frames last T, and G = g T = 0.25.", INK, 38),
    ("The channel switches to frames of HALF the duration, with g unchanged. Success probability and goodput before and after?", INK, 38),
    ("Before:  window = 2T,   P(success) = e^(-2G) = e^(-0.5) = 0.607,   goodput η = G e^(-2G) = 0.152", ORANGE, 42),
    ("After: frame T/2, so G' = g × (T/2) = 0.125.   Window = 2 × (T/2) = T.", ORANGE, 42),
    ("P(success) = e^(-2G') = e^(-0.25) = 0.779       η' = G' e^(-2G') = 0.125 × 0.779 = 0.0974", GREEN, 44),
    ("Frames delivered per second:  g × 0.779  against  g × 0.607:  28% MORE frames get through.", INK, 38),
    ("But each frame is half as long and the offered load halved:  η falls from 0.152 to 0.097.", PURPLE, 38),
]
SCENES += [
    question("Problem 2: question", "PROBLEM 2 of 9  ·  Week 7 Recap, PDF page 18", P2[:2],
             "Problem two, also from the week seven recap. Frames arrive as a Poisson process of rate g frames per second, in pure ALOHA. Each frame lasts T seconds, and G, which is g times T, equals zero point two five. "
             "Now the channel switches to frames of half the duration, and g does not change. What happens to the success probability of a frame, and to the goodput?"),
    try_it(2, "Convert to G first: G = g × (frame time). What is the vulnerability window in TIME, before and after?",
           "Pause and try it. The hint: always convert to G first, with G equal to g times the frame time. And ask yourself how long the vulnerability window is, in seconds, before and after."),
]
SCENES += chain("Problem 2: solution", P2[2:], [1, 3, 4, 5], [
    "Step one, before the change. Pure ALOHA with the Poisson model: a frame survives if no other frame starts in a window of two frame times. The probability is e to the minus two G, which is e to the minus zero point five, zero point six zero seven. The goodput is G times that, zero point one five two.",
    "Step two, after the change. The frame lasts T over two, and g is the same, so the new G is g times T over two: zero point one two five. The window is two times T over two, which is T, half as long as before. So the success probability is e to the minus zero point two five, zero point seven seven nine. The goodput is zero point one two five times that, zero point zero nine seven.",
    "Step three: interpret. Success probability went up from sixty-one to seventy-eight percent. Per second, twenty-eight percent more frames get through.",
    "But the goodput, the fraction of time that carries useful frames, went down. Each frame is half as long, and the offered load in time units also halved. Shorter frames collide less, but a smaller share of the channel is even attempted.",
], note="Mix-up to avoid: 'success probability' and 'goodput' are different numbers. η = G × P(success).")
SCENES += [
    Scene(custom("Problem 2: the picture", p_halve),
          "The picture shows why. The orange bracket is the window where another frame would destroy mine. Halving the frame halves the window, so collisions are less likely."),
    takeaway(2, "Convert to G = g × (frame time) FIRST.\nWindow is in TIME: pure = 2 frame times.  η = G × P(success).",
             "The pattern: first convert to G, which is g times the frame time. The window is measured in time, two frame times for pure ALOHA. And the goodput is G times the success probability."),
]

# ======== ALOHA exam questions ========
P3a = [
    ("Two buses, A (slotted ALOHA) and B (pure ALOHA). n hosts are on BOTH. Slots last 2T, every frame lasts T.", INK, 36),
    ("Bus A slots start at 0, 2T, 4T, ...  On B, host i's slots start at X_i + 2kT, where X_i is in (0, T), all X_i different.", INK, 36),
    ("At the start of each slot a host picks network A w.p. q (else B), and then sends w.p. p, as that protocol says.", INK, 36),
    ("(1) P(a message of H1 is sent successfully)?   (2) Expected number of attempts of H1 until success?", INK, 38),
    ("(3) P(two messages succeed during the interval [2T, 4T])?", INK, 38),
]
P3 = [
    ("Step 1. Frames in the same slot ALWAYS overlap: A frame = [0, T]; B frame = [X, X + T] with X < T;  two B frames differ by < T.", INK, 36),
    ("Frames of neighbouring slots NEVER overlap: a B frame of the slot before ends at X - T + 2kT < 2kT.", INK, 36),
    ("Step 2. Any host sends w.p. q p + (1-q) p = p, whichever network it picks.", ORANGE, 42),
    ("(1)  H1 succeeds exactly when H1 sends and the other n-1 hosts are silent:   P = p (1-p)^(n-1)       (q disappears!)", GREEN, 44),
    ("(2)  Geometric:   expected attempts = 1 / P = 1 / (p (1-p)^(n-1))", GREEN, 44),
    ("      n = 4, p = 0.3:   P = 0.3 × 0.7^3 = 0.1029,   about 9.7 attempts      (simulation: 0.1024)", PURPLE, 38),
    ("(3)  The interval [2T, 4T] is exactly ONE slot. All frames in it overlap, so at most ONE succeeds:   P = 0", GREEN, 46),
]
SCENES += [
    question("Problem 3: question", "PROBLEM 3 of 9  ·  2019 Moed B, Q2 items 1-3 (exam/67594_2019_1_2_1.pdf)  ·  no official solution: OUR SOLUTION", P3a,
             "Problem three is a real exam question: 2019 Moed B, question two, items one to three. There is no official solution in the folder, so this is our own careful solution, and I will say where we had to interpret. "
             "Two buses share n hosts. Bus A runs slotted ALOHA and bus B runs pure ALOHA. Slots are two T long, but every frame lasts only T. Hosts on B start their slots at a personal offset X i, between zero and T. "
             "At each slot a host picks network A with probability q, and then sends with probability p. Items: the success probability of host one, the expected number of attempts, and the probability that two messages succeed in the interval from two T to four T.",
             chapter="ALOHA exam questions", exam="2019 Moed B Q2.1-3 (real exam)"),
    try_it(3, "Draw the frames in one slot. Can two of them ever avoid each other?",
           "Pause and try it. A hint: draw the frames of one slot on a time axis, an A frame and two B frames. Can any two of them avoid each other?"),
    Scene(custom("Problem 3: who overlaps?", p_p3(0)),
          "Step one, the key picture. A frame of A occupies the first T of the slot. A frame of B starts X after the slot start, with X smaller than T, so it always overlaps the A frame. "
          "Two B frames start less than T apart, so they overlap too. At the red line, all three are on the air together."),
    Scene(custom("Problem 3: who overlaps?", p_p3(1)),
          "And frames of neighbouring slots never overlap. A B frame of the previous slot ends at most at two T minus something, so it is over before the next slot starts. "
          "So the rule is: frames in the same slot always collide, frames in different slots never do. This turns the question into a simple counting problem."),
]
SCENES += chain("Problem 3: solution", P3, [3, 4, 6, 7], [
    "Step two: a host sends with probability q times p if it picks A, plus one minus q times p if it picks B. That adds up to p, whichever network it picks. So the choice of network does not matter.",
    "Item one. H1 succeeds if H1 sends, and every one of the other n minus one hosts is silent. The probability is p times one minus p to the n minus one. Notice that q disappeared from the answer. Exam questions like to include a parameter that cancels.",
    "Item two. The number of attempts is geometric, so the expected value is one over that probability. For four hosts and p equal to zero point three, the probability is zero point one zero two nine, so about nine point seven attempts. We also checked this by simulation, and got zero point one zero two four.",
    "Item three is a trap. The interval from two T to four T is exactly one slot, and all frames in a slot overlap. So at most one message can succeed, and the probability of two successes is exactly zero. A three-point question with a one-word answer.",
], note="Our reading: no official solution. If the exam intended something else for item 3, the overlap argument is still the way to check it.")
SCENES += [
    takeaway(3, "Draw the frames. If any two overlap for sure,\nat most ONE succeeds per slot. Parameters can cancel (q).",
             "The pattern: draw the frames on a time axis first. If any two frames in a slot must overlap, then at most one can succeed per slot, and some probabilities, like the one for two successes, are exactly zero. Also expect parameters, like q, to cancel."),
]

P4a = [
    ("Two networks, B slotted ALOHA and C pure ALOHA; n units are on both. T = slot = frame time.", INK, 36),
    ("In every interval [kT, (k+1)T), each unit sends its next message on B w.p. qB and, independently, on C w.p. qC.", INK, 36),
    ("(c)  What is the probability that two DIFFERENT messages start in [T, 2T] and both are delivered successfully?", INK, 40),
    ("(Parts a and b, success probability and expected attempts, were solved in video 5a.)", GREY, 32),
]
P4 = [
    ("Model: B slotted, C pure. Two different messages can both succeed only as ONE on B and ONE on C:", INK, 38),
    ("   B allows one success per slot; frames on C that start in [T, 2T] all overlap each other.", INK, 36),
    ("Unit i is alone on B:        P_B = qB (1-qB)^(n-1)", ORANGE, 44),
    ("Unit j is alone on C (window 2 slots; i must be silent too):     P_C = qC (1-qC)^(2(n-1))", ORANGE, 42),
    ("The B coins and the C coins are independent, so for a FIXED pair (i, j):   P_B × P_C", INK, 40),
    ("Pairs with i ≠ j:  n (n-1) disjoint cases", INK, 40),
    ("P = n (n-1) × P_B × P_C", GREEN, 54),
    ("n = 5, qB = qC = 0.2:  P_B = 0.0819,  P_C = 0.0336,  P = 20 × 0.0819 × 0.0336 = 0.0550  (simulation: 0.054)", PURPLE, 36),
]
SCENES += [
    question("Problem 4: question", "PROBLEM 4 of 9  ·  2023 Moed A, Q2 part c (exam/67594_2023_1_1_1.pdf)  ·  official solution available", P4a,
             "Problem four is 2023 Moed A, question two, part c. There is an official solution, and we will compare with it. Same setting as video five A, example D: two networks, slotted B and pure C, with n units on both. "
             "Each unit sends on B with probability q B and, independently, on C with probability q C. Part c asks: what is the probability that two different messages start in the interval from T to two T, and both are delivered successfully?",
             exam="2023 Moed A Q2c (real exam, with official solution)"),
    try_it(4, "Which networks can the two successful messages be on? Then who sent them, and are those events independent?",
           "Pause and try it. A hint: on which networks can the two successful messages be? And are the events on the two networks independent?"),
]
SCENES += [
    Scene(custom("Problem 4: the picture", p_p4),
          "Here is the picture. On B, one unit sends alone in the slot. On C, a different unit sends alone, and everybody else, including the first unit, stays silent for two slots around its frame. That is the only way two messages can both succeed."),
]
SCENES += chain("Problem 4: solution", P4, [2, 4, 6, 7, 8], [
    "Step one, the model. B is slotted, so at most one message succeeds per slot. On C, frames that start inside the interval from T to two T all overlap each other, so at most one succeeds there too. So two successes means one on B and one on C, from different units.",
    "Step two. Unit i is alone on B: q B times one minus q B to the n minus one. Unit j is alone on C: q C times one minus q C to the two times n minus one, because the pure window is two slots, and unit i must be silent on C as well.",
    "Step three. The coins on B and the coins on C are independent, so for a fixed pair, the probability is the product. And the pairs are disjoint cases, so we add them: n choices for i, and n minus one for j.",
    "The answer is n times n minus one, times P B, times P C. This is exactly the official solution.",
    "A numeric check. With five units and both probabilities zero point two, P B is zero point zero eight one nine, P C is zero point zero three three six, and the answer is zero point zero five five. A simulation gave zero point zero five four.",
], note="Do not square P_suc or add P_B + P_C. Different units, independent networks: pairs times a product.", exam=None)
SCENES += [
    Scene(slide_image(SOL23A, 6, "Official solution, part c (the yellow highlight): n(n-1) × P_suc,H1 × P_suc,H2.", "Compare with the official solution", crop=(0.0, 0.07, 1.0, 0.29)),
          "Compare with the official solution, shown here on page six. Part c, in yellow: n times n minus one pairs, times the two success probabilities. The same as ours. The Hebrew text just says that H1 is the unit that succeeds on B, and H2 the one that succeeds on C."),
    takeaway(4, "Two successes in one interval = a PAIR of different units.\nCount the pairs, multiply independent success probabilities.",
             "The pattern: when two different messages must succeed, think about who and where. Count the ordered pairs of units, and multiply the success probabilities, which are independent across networks."),
]

# ======== CSMA/CD calculation ========
P5a = [
    ("A bus of 2.5 km carries CSMA/CD at B = 100 Mbps. Signal speed v = 2.5 × 10^8 m/s. N = 10 stations. Frames: 1000 bytes.", INK, 36),
    ("(a) What is the smallest legal frame? Is 1000 bytes legal?", INK, 38),
    ("(b) Simplified p-persistent model, p = 1/N, contention slot = 2 Tprop: success probability per slot, expected wasted slots, goodput.", INK, 38),
    ("(c) The cable is upgraded to 1 Gbps, same length. Is a 1000-byte frame still legal? Give two fixes, and the goodput with the first.", INK, 38),
    ("(Built from the Recitation 4 / exercise 1, Q4 recipe, with fresh numbers. Written by us, for practice.)", GREY, 30),
]
P5 = [
    ("(a)  Tprop = d / v = 2500 / (2.5 × 10^8) = 10 µs.   Lmin = 2 Tprop B = 2 × 10 µs × 100 Mbps = 2000 bits = 250 bytes.", ORANGE, 38),
    ("       1000 bytes = 8000 bits:  Ttrans = 80 µs ≥ 2 Tprop = 20 µs.  Legal.", GREEN, 40),
    ("(b)  S = N p (1-p)^(N-1) = 10 × 0.1 × 0.9^9 = 0.9^9 = 0.3874", ORANGE, 42),
    ("       Wasted slots A = 1/S - 1 = 1.581,   each 2 Tprop = 20 µs  →  31.6 µs of waiting per frame", ORANGE, 40),
    ("       η = Ttrans / (Ttrans + 2 Tprop A) = 80 / (80 + 31.6) = 0.717       (a = Tprop/Ttrans = 0.125)", GREEN, 44),
]
P5c = [
    ("(c)  At 1 Gbps:  Lmin = 2 Tprop B = 2 × 10 µs × 10^9 = 20,000 bits = 2500 bytes.", ORANGE, 40),
    ("       A 1000-byte frame now lasts only 8 µs, less than 2 Tprop = 20 µs:  NOT legal.", GREEN, 40),
    ("       Fix 1: pad every frame to 2500 bytes.  Ttrans = 20 µs:   η = 20 / (20 + 31.6) = 0.387   (a = 0.5)", GREEN, 40),
    ("       Fix 2: shorten the cable:   d_max = L v / (2B) = 8000 × 2.5 × 10^8 / (2 × 10^9) = 1000 m.", GREEN, 40),
]
SCENES += [
    question("Problem 5: question", "PROBLEM 5 of 9  ·  CSMA/CD pipeline  ·  our own practice problem, on the Recitation 4 recipe", P5a,
             "Problem five is a CSMA slash CD pipeline, the kind of calculation that appears in the 2017 Moed B exam and in exercise sheet one, question four. The numbers are fresh, written by us, so you cannot just remember the answer. "
             "A bus of two and a half kilometers runs CSMA slash CD at one hundred megabits per second. The signal speed is two point five times ten to the eight meters per second. Ten stations, frames of one thousand bytes. "
             "Part a: the smallest legal frame. Part b: the success probability, the wasted slots and the goodput. Part c: the upgrade to one gigabit per second.",
             chapter="CSMA/CD calculation", exam="CSMA/CD pipeline: 2017 Moed B Q2A, exercise 1 Q4"),
    Scene(custom("Problem 5: the numbers", p_bus),
          "Here are the given numbers. The propagation time is the distance over the speed: two thousand five hundred meters over two point five times ten to the eight, which is ten microseconds. "
          "The transmission time of a one thousand byte frame is eight thousand bits over one hundred megabits per second, which is eighty microseconds. And a contention slot is two propagation times: twenty microseconds."),
    try_it(5, "Lmin = 2 × Tprop × B. Then S = N p (1-p)^(N-1) and goodput = Ttrans / (Ttrans + 2 Tprop A).",
           "Pause and try it. The hint: the minimum frame is two times propagation time times bandwidth. Then the success probability, the wasted slots, and the goodput formula from video five B."),
]
SCENES += chain("Problem 5: solution", P5, [2, 3, 4, 5], [
    "Part a. The minimum frame is two times the propagation time times the bandwidth: two times ten microseconds times one hundred megabits per second, which is two thousand bits, or two hundred and fifty bytes. "
    "A frame of one thousand bytes has a transmission time of eighty microseconds, longer than twenty. So it is legal.",
    "Part b, step one. In the p-persistent model, a slot succeeds when exactly one station sends: ten times zero point one times zero point nine to the nine, which is zero point nine to the nine, about zero point three eight seven.",
    "Step two: the number of wasted contention slots is geometric. Expected failures are one over S minus one, which is one point five eight one. Each wasted slot costs two propagation times, twenty microseconds, so about thirty-one point six microseconds of waiting per delivered frame.",
    "Step three, the goodput: eighty over eighty plus thirty-one point six, which is zero point seven one seven. As a check, the parameter a, propagation over transmission, is zero point one two five. With very many stations, the formula one over one plus two times e minus one times a gives about zero point seven. Close, as it should be.",
])
SCENES += chain("Problem 5: solution, part c", P5c, [2, 3, 4], [
    "Part c. At one gigabit, the minimum frame becomes twenty thousand bits, or two thousand five hundred bytes. A one thousand byte frame now lasts only eight microseconds, shorter than the round trip of twenty. So it is not legal any more.",
    "Fix one: pad every frame to two thousand five hundred bytes. Then the transmission time is twenty microseconds, and the goodput drops to zero point three eight seven. We bought a legal frame and paid with half the goodput.",
    "Fix two: shorten the cable. The maximum length is frame bits times speed, over two times bandwidth, which is one thousand meters.",
], note="Faster link or longer cable: a = Tprop / Ttrans grows and goodput FALLS. That is why Gigabit Ethernet left the shared bus.")
SCENES += [
    takeaway(5, "Lmin = 2 Tprop B.   S = N p (1-p)^(N-1),   A = 1/S - 1,\nη = 1 / (1 + 2 A a),   a = Tprop / Ttrans.  Bigger a = worse.",
             "The pattern, a whole pipeline. Minimum frame is two Tprop times B. Then the success probability S, the wasted slots one over S minus one, and the goodput one over one plus two A a. A larger a, from a faster link or a longer cable, always means a worse goodput."),
]

# ======== Harder ALOHA ========
P6a = [
    ("Same two networks, but now qB = 0: only the pure network C is used.", INK, 36),
    ("C's bandwidth is split into two bands that do not overlap: F1 is one third of the bandwidth, F2 is two thirds.", INK, 36),
    ("m units transmit only in F1, the other n - m units only in F2. Each sends w.p. q per slot, as before.", INK, 36),
    ("(d) What is the goodput of C?     (e) Choose m, p_F1 and p_F2 to MAXIMISE it. Explain.", INK, 40),
]
P6 = [
    ("(d)  Each band is a separate pure-ALOHA channel.  In F1:  P_F1 = m q (1-q)^(2(m-1))    In F2:  P_F2 = (n-m) q (1-q)^(2(n-m-1))", INK, 36),
    ("       goodput = (1/3) P_F1 + (2/3) P_F2      (a band's contribution = its share of the bandwidth × its success probability)", ORANGE, 40),
    ("(e)  F2 counts twice as much. A band with ONE unit that always sends (p = 1) has P = 1: nobody can collide.", INK, 40),
    ("       So put exactly one unit in F2 (m = n - 1) with p_F2 = 1: it contributes 2/3 by itself.", ORANGE, 42),
    ("       F1 holds n - 1 units: pure ALOHA optimum  p_F1 = 1 / (2(n-1) - 1) = 1/(2n - 3).", ORANGE, 42),
    ("       Why not 2 or more units in F2?  Such a band gives at most 8/27 = 0.30, so total ≤ (2/3)(0.30) + 1/3 = 0.53 < 2/3.", INK, 38),
    ("Check n = 5:  m = 4, p_F1 = 1/7:   P_F1 = 4 × (1/7)(6/7)^6 = 0.2266,   goodput = 0.2266/3 + 2/3 = 0.742   (brute-force search agrees)", PURPLE, 36),
]
SCENES += [
    question("Problem 6: question", "PROBLEM 6 of 9  ·  2023 Moed A, Q2 parts d-e (exam/67594_2023_1_1_1.pdf)  ·  official solution available", P6a,
             "Problem six is the next part of the same exam: 2023 Moed A, question two, parts d and e. From now on, only the pure network is used. Its bandwidth is split into two bands that do not interfere: F one gets a third of the bandwidth, and F two gets two thirds. "
             "m units use only F one, and the others use only F two. Part d: what is the goodput? Part e: choose m and the two sending probabilities to maximise the goodput.",
             chapter="Harder ALOHA", exam="2023 Moed A Q2 d-e (real exam, with official solution)"),
    Scene(custom("Problem 6: the two bands", p_spectrum(0)),
          "Picture the spectrum as a bar. The left third is F one, the right two thirds is F two. Units in different bands never disturb each other. Think of two separate pure ALOHA networks, a small one and a big one."),
    try_it(6, "Which band is worth more? What is the best a band can possibly do, and with how few units?",
           "Pause and try it. The hint: which band is worth more? And what is the best a single band could possibly do, and with how few units?"),
]
SCENES += chain("Problem 6: solution", P6, [2, 4, 5, 6, 7], [
    "Part d. Each band is its own pure ALOHA channel. In F one, a given unit succeeds with q times one minus q to the two times m minus one, so the band has m times that. F two is the same with n minus m units. "
    "The goodput is the sum, weighted by how much bandwidth each band owns: one third of P F one plus two thirds of P F two. This is the official answer.",
    "Part e, the idea. F two is worth twice as much, so we want it to work perfectly. A band with one single unit that always sends has success probability one, because there is nobody to collide with. "
    "So we put exactly one unit in F two, with sending probability one. That alone gives two thirds of the goodput.",
    "The other n minus one units share F one, and they should use the pure ALOHA optimum: sending probability one over two times n minus one, minus one, which is one over two n minus three.",
    "Why not two or more units in F two? A pure ALOHA band with at least two units has success probability at most eight over twenty-seven, about zero point three, attained with two units and p equal one third. "
    "So the total would be at most two thirds times point three, plus one third, about zero point five three, which is less than two thirds. The single-unit solution wins.",
    "A numeric check with five units: four units in F one with p equal one seventh, one unit in F two with p equal one. The F one success is zero point two two six six, and the goodput is zero point seven four two. A brute-force search over all splits and probabilities found exactly this optimum.",
])
SCENES += [
    Scene(custom("Problem 6: the best split", p_spectrum(2)),
          "Here is the optimal split. One unit alone in the big band, always sending. All the others share the small band, with the pure ALOHA optimum."),
    Scene(slide_image(SOL23A, 6, "Official solution, parts d and e: (1/3) P_F1 + (2/3) P_F2, and m = n-1, p_F2 = 1, p_F1 = 1/(2(n-1)-1).", "Compare with the official solution", crop=(0.0, 0.32, 1.0, 0.73)),
          "And here is the official solution, parts d and e, on page six. Part d: one third P F one plus two thirds P F two. Part e: one unit in F two with probability one, and n minus one units in F one, with probability one over two times n minus one, minus one. Exactly what we derived."),
    takeaway(6, "Splitting bandwidth: goodput = Σ (share × band success).\nMaximise: a LONE node at p = 1 in the biggest band.",
             "The pattern for splitting bandwidth. Goodput is the sum, over the bands, of the share of bandwidth times the band's success probability. To maximise, put a lone node, sending with probability one, in the biggest band."),
]

P7a = [
    ("Slotted ALOHA, N units, slot and frame T. Each slot a unit sends w.p. p. (The exam has two channels; for items 2-4 only, q = 0 and F1 has ALL the bandwidth.)", INK, 34),
    ("Capture rule: if exactly one unit sends in a slot it succeeds; if k > 1 units send, EXACTLY TWO of them, chosen uniformly, succeed and the others fail.", INK, 36),
    ("(3)  For unit H1: what is the expected number of attempts until its message succeeds?", INK, 40),
    ("(Our solution. We count one attempt per slot, like 2023 Moed A part b (1/P_suc), where P_suc includes the sending probability p.)", GREY, 30),
]
P7 = [
    ("Model: one channel. In a slot with k senders, min(k, 2) of them succeed.  (k = 1: 1 succeeds;  k = 2: both;  k >= 3: two lucky ones.)", INK, 36),
    ("By symmetry all N units are equally likely to be a winner, so   P_suc = E[min(k, 2)] / N", ORANGE, 44),
    ("min(k, 2) = [k >= 1] + [k >= 2]:   E[min(k,2)] = P(k >= 1) + P(k >= 2)", INK, 40),
    ("P(k >= 1) = 1 - (1-p)^N       P(k >= 2) = 1 - (1-p)^N - N p (1-p)^(N-1)", ORANGE, 42),
    ("P_suc = [2 (1 - (1-p)^N) - N p (1-p)^(N-1)] / N      (check N = 2: P_suc = p)", GREEN, 40),
    ("Geometric:   expected attempts = 1 / P_suc", GREEN, 48),
    ("N = 5, p = 0.3:   P_suc = (2 × 0.8319 - 0.3601) / 5 = 0.2607,   expected attempts = 3.84   (simulation: 0.2611)", PURPLE, 36),
]
SCENES += [
    question("Problem 7: question", "PROBLEM 7 of 9  ·  2024 Moed B, Q2 item 3 (exam/67594_2024_2_2_1.pdf)  ·  no official solution: OUR SOLUTION", P7a,
             "Problem seven is 2024 Moed B, question two, item three. There is no official solution in the folder, so this is our own solution, and I state the assumptions. "
             "Slotted ALOHA, N units, each sending in a slot with probability p. For items two to four the exam sets q to zero, so a single channel with all the bandwidth is used. "
             "Now the unusual capture rule from the exam: if one unit sends, it succeeds, and if k units collide, with k bigger than one, exactly two of them, chosen uniformly, succeed and the rest fail. "
             "Item three: for unit H one, what is the expected number of attempts until its message succeeds?",
             exam="2024 Moed B Q2.3 (real exam, symmetry trick)"),
    Scene(custom("Problem 7: capture and symmetry", p_capture),
          "Here is the idea. Suppose units one, three and four send. With this capture rule, two of the three succeed, say units three and four. Now the key trick: by symmetry, every unit is equally likely to be one of the winners, whatever the others do. "
          "So the chance that H one succeeds is the expected number of successes in a slot, divided by N."),
    try_it(7, "How many frames succeed in a slot with k senders? Take the expectation, then use symmetry to divide by N.",
           "Pause and try it. The hint: how many frames succeed in a slot when k units send? Take the expected value of that, and use symmetry to divide by N."),
]
SCENES += chain("Problem 7: solution", P7, [1, 2, 4, 5, 6, 7], [
    "Step one, the model. Only one channel is used. In a slot with k senders, the number of successes is the smaller of k and two.",
    "Step two, the symmetry trick. The N units are identical, so each one gets the same share of the successes: the probability that H one succeeds is the expected number of successes divided by N.",
    "Step three. The smaller of k and two equals the indicator that k is at least one, plus the indicator that k is at least two. So its expectation is the probability that at least one sends, plus the probability that at least two send. "
    "At least one is one minus one minus p to the N. At least two is that, minus the probability of exactly one sender, N p times one minus p to the N minus one.",
    "Putting it together: P suc is two times one minus one minus p to the N, minus N p times one minus p to the N minus one, all over N. Sanity check: with N equal two, this gives p, which is right, because with two units, nobody who sends ever fails.",
    "Step four. Counting one attempt per slot, as in 2023 Moed A part b, the number of attempts is geometric, so the expected value is one over P suc.",
    "Numbers: five units and p equal zero point three. P suc is zero point two six zero seven, so about three point eight four attempts. A simulation agrees: zero point two six one one. "
    "The trap: using the ordinary slotted ALOHA formula, p times one minus p to the N minus one, gives zero point zero seven two and nearly fourteen attempts. Wrong here, because a collision still lets two frames through.",
], note="Trap: p(1-p)^(N-1) = 0.072 would give 13.9 attempts. If only slots where H1 sends count as attempts: p / P_suc = 1.15. State your convention.")
SCENES += [
    takeaway(7, "Capture: count the expected number of successes per slot.\nIdentical units: each gets 1/N of it (symmetry beats summation).",
             "The pattern: with a capture rule, count the expected number of successes in a slot, and since the units are identical, each one gets one over N of it. Symmetry beats summation. And read the capture rule carefully: here two frames succeed, not one."),
]

# ======== Expected time and Bayes ========
P8a = [
    ("Stop-and-Wait. A sends a file of L = S·k bits over a link of rate R, one-way delay Tprop. ACKs are instant and never lost.", INK, 34),
    ("Packets may arrive damaged, but they always arrive; B always notices; there is no NACK; A uses a timeout Tout.", INK, 34),
    ("T_avg = expected time from the start of one file to the start of the next.   Option 1: ONE packet of L bits, error prob p.", INK, 34),
    ("Option 2: k packets of S bits, each with error probability p/k.", INK, 34),
    ("(1)  Assume Tprop = S/R and Tout = 2 Tprop.   For which p is T_avg SMALLER when splitting into k packets?", INK, 40),
]
P8 = [
    ("Failure costs  (transmit + Tout);   the success costs  (transmit + 2 Tprop).   Failures before success: expected 1/(1-p) - 1.", INK, 34),
    ("T_L = (1/(1-p) - 1)(L/R + Tout) + (L/R + 2 Tprop)", ORANGE, 42),
    ("T_S = k × [ (1/(1-p/k) - 1)(S/R + Tout) + (S/R + 2 Tprop) ]", ORANGE, 42),
    ("Let t = Tprop = S/R. Then Tout = 2t and L/R = k t:", INK, 40),
    ("T_L = (p/(1-p)) (k+2) t + (k+2) t = (k+2) t / (1-p)", GREEN, 44),
    ("T_S = k × [ (p/k)/(1-p/k) × 3t + 3t ] = 3 k t / (1 - p/k) = 3 k² t / (k - p)", GREEN, 44),
    ("Splitting is better when T_L ≥ T_S:   (k+2)(k-p) ≥ 3k²(1-p)   →   p (3k² - k - 2) ≥ 2k² - 2k", INK, 40),
    ("3k² - k - 2 = (3k+2)(k-1), so for k > 1:     p ≥ 2k / (3k + 2)", GREEN, 50),
]
SCENES += [
    question("Problem 8: question", "PROBLEM 8 of 9  ·  2025 Moed A, Q2 item 1 (exam/67594_2025_1_1_1.pdf)  ·  official solution available", P8a,
             "Problem eight is 2025 Moed A, question two, item one. It is Stop-and-Wait, which comes properly in a later video, but the calculation uses only the geometric distribution you know. "
             "Station A sends a file of L bits, which is S times k. It can send it as one packet of L bits, with error probability p, or as k small packets of S bits, each with error probability p over k. "
             "ACKs are instant and never lost, and there is no NACK, so A just waits for a timeout. The question: for which values of p is the average time smaller if we split? Assume the propagation time equals S over R, and the timeout is twice the propagation time.",
             chapter="Expected time and Bayes", exam="2025 Moed A Q2.1 (real exam, official solution)"),
    try_it(8, "Write T_avg for each option as (expected failures) × (cost of a failure) + (cost of the success). Then compare.",
           "Pause and try it. The hint: for each option, write the average time as expected failures times the cost of a failure, plus the cost of the success. Then compare the two."),
]
SCENES += chain("Problem 8: solution", P8, [1, 3, 5, 6, 8], [
    "Step one, the model. In Stop-and-Wait with no NACK, a failed attempt costs the transmission time plus the whole timeout, because A just waits. The successful attempt costs the transmission plus a round trip of two propagation times. "
    "The number of failures before the success is geometric, with expected value one over one minus p, minus one.",
    "Step two, the two formulas. For the single packet: expected failures times L over R plus T out, plus L over R plus two T prop. For the small packets: k times the same expression, with S instead of L, and the error probability p over k. That is the official setup.",
    "Step three: plug in the special values. Let t be the propagation time, which equals S over R. The timeout is two t, and L over R is k t. The single packet takes k plus two, times t, over one minus p.",
    "The split version takes three t per attempt, so three k t over one minus p over k, which is three k squared t over k minus p.",
    "Step four: compare. Splitting is better when the single packet takes longer. Cross multiply, k plus two times k minus p is at least three k squared times one minus p. Collect the p terms: p times three k squared minus k minus two is at least two k squared minus two k. "
    "The official answer stops here. But three k squared minus k minus two factors as three k plus two, times k minus one, so for k bigger than one it simplifies to p at least two k over three k plus two.",
], note="Official answer: p ≥ (2k²-2k)/(3k²-k-2) = 2k/(3k+2) for k > 1. Check k = 4: p = 0.6 gives T_L = 15t > T_S = 14.1t; p = 0.5 gives 12t < 13.7t.", exam="Expected time = failures × cost + success (2025A, 2025B)")
SCENES += [
    Scene(custom("Problem 8: when does splitting pay?", p_thresh),
          "Here are some thresholds. For two packets, split only if more than half of the attempts fail. For four, above point five seven. And no matter how large k is, the threshold stays below two thirds. "
          "The intuition: each extra small packet pays its own round trip of waiting. Splitting saves retransmitted data only if errors are frequent."),
    Scene(slide_image(SOL25A, 6, "Official solution: both T_avg formulas and the final inequality p ≥ (2k²-2k)/(3k²-k-2).", "Compare with the official solution", crop=(0.15, 0.06, 0.9, 0.44)),
          "And the official solution, on page six. The same two formulas at the top, the substitution, and the final line: p at least two k squared minus two k, over three k squared minus k minus two. Ours is the same, only simplified."),
    takeaway(8, "T_avg = (1/P - 1) × (cost of a failure) + (cost of the success).\nWrite it for each option, then compare with algebra.",
             "The pattern: average time equals expected failures, times the cost of a failure, plus the cost of the success. Write that for each option, then compare the two with plain algebra. Factor before you present the result."),
]

P9a = [
    ("Stop-and-Wait with NACK. A sends a file; B always detects errors, after Tpt sends a NACK (transmission Tnack) if damaged, an ACK (Tack) if fine.", INK, 32),
    ("A resends at once after a NACK. A can transmit at rate R (error prob. p) or at rate R/2 (error prob. p/2).", INK, 34),
    ("Every new transmission or retransmission uses R w.p. q and R/2 w.p. 1 - q.", INK, 34),
    ("(3) P(a transmission arrives without errors)?   (4) It arrived damaged: P(it was sent at R/2)?", INK, 38),
    ("(5) Expected time wasted on failed transmissions before the successful one?", INK, 38),
    ("Our numbers: L/R = 8 ms, Tprop = 2 ms, Tpt = 1 ms, Tnack = 0.5 ms, q = 0.4, p = 0.2.", PURPLE, 34),
]
P9 = [
    ("(3) Total probability over the two rates:   P_suc = q (1-p) + (1-q)(1 - p/2) = 0.4 × 0.8 + 0.6 × 0.9 = 0.86", ORANGE, 36),
    ("(4) Bayes:   P(R/2 | fail) = P(fail | R/2) P(R/2) / P(fail) = (p/2)(1-q) / (1 - P_suc) = 0.06 / 0.14 = 3/7 = 0.429", ORANGE, 36),
    ("       and P(R | fail) = 4/7.   Failures come mostly from R: it has the higher error probability.", INK, 34),
    ("(5) One failure costs:  at R:  L/R + 2 Tprop + Tpt + Tnack = 8 + 4 + 1 + 0.5 = 13.5 ms", INK, 34),
    ("                  at R/2:  2L/R + 2 Tprop + Tpt + Tnack = 16 + 4 + 1 + 0.5 = 21.5 ms", INK, 34),
    ("       E[failure] = (4/7) × 13.5 + (3/7) × 21.5 = 16.93 ms.   Failures expected: 1/P_suc - 1 = 0.1628", ORANGE, 36),
    ("       E[wasted] = 0.1628 × 16.93 = 2.76 ms        (simulation: 2.76 ms)", GREEN, 44),
]
SCENES += [
    question("Problem 9: question", "PROBLEM 9 of 9  ·  2025 Moed B, Q2 items 3-5 (exam/67594_2025_1_2_1.pdf)  ·  official solution available", P9a,
             "Problem nine is the exam-level finale: 2025 Moed B, question two, items three to five. Stop-and-Wait with a NACK: if B sees an error, it sends a negative acknowledgement, and A resends immediately. "
             "A can transmit at rate R, with error probability p, or at half the rate, with error probability p over two. Each transmission picks R with probability q, and R over two otherwise. "
             "Item three: the probability that a transmission succeeds. Item four: given that it failed, the probability that it was sent at half rate. Item five: the expected time wasted on failed transmissions before the success. "
             "The exam keeps everything symbolic. We add numbers so that we can check every step.",
             exam="2025 Moed B Q2.3-5 (real exam, official solution)"),
    try_it(9, "Item 3: total probability over the two rates. Item 4: Bayes. Item 5: expected time = (1/P - 1) × (E[time of a failure]).",
           "Pause and try it. A hint for each item. Item three is total probability over the two rates. Item four is Bayes. Item five is the line I told you to keep in mind: expected failures times the expected cost of a failure.", ),
    Scene(custom("Problem 9: the tree", p_tree(0)),
          "Here is the tree. A transmission first picks a rate, R with probability zero point four, R over two with probability zero point six. Then it fails or succeeds, with the error probabilities p and p over two. "
          "The four leaves have probabilities zero point zero eight, zero point three two, zero point zero six and zero point five four."),
]
SCENES += chain("Problem 9: solution", P9, [1, 3, 6, 7], [
    "Item three, total probability. Add the two branches: q times one minus p, plus one minus q times one minus p over two. With our numbers: zero point three two plus zero point five four, which is zero point eight six.",
    "Item four, Bayes. We want the chance that the rate was R over two, given a failure. The numerator is the failure probability at that rate, p over two, times the chance of picking that rate, one minus q. That is zero point zero six. The denominator is the total failure probability, one minus P suc, zero point one four. So three sevenths, about zero point four three. "
    "Notice it is smaller than the prior zero point six: failures come mostly from the less reliable rate R.",
    "Item five, the wasted time. First the cost of one failure: transmission, a round trip, the processing time at B, and the NACK. At rate R it is thirteen point five milliseconds. At R over two, the transmission doubles, so twenty-one point five. "
    "Average them with the Bayes weights, four sevenths and three sevenths, not the original q and one minus q. That is sixteen point nine three milliseconds.",
    "Finally, multiply by the expected number of failures, one over P suc minus one, which is zero point one six two eight. The expected wasted time is two point seven six milliseconds. A simulation of the whole process gave the same. "
    "The trap: using q instead of the Bayes weights gives eighteen point three milliseconds per failure, and two point nine eight in total. Wrong, because failures are not drawn from the prior.",
], note="Using the prior q instead of P(rate | fail) gives 2.98 ms: WRONG. The official solution uses Bayes in item 4 exactly for item 5.")
SCENES += [
    Scene(custom("Problem 9: the tree", p_tree(1)),
          "Back to the tree. Only the two red leaves count as failures. Their probabilities are zero point zero eight and zero point zero six, total zero point one four, and the Bayes weights are just each red leaf divided by that total: four sevenths and three sevenths."),
    Scene(slide_image(SOL25B, 6, "Official solution: items 3, 4 and 5: P_suc, the Bayes formula, and E[Failures] with the (1/P_suc - 1) factor.", "Compare with the official solution", crop=(0.1, 0.445, 0.95, 0.91)),
          "And the official solution, page six. Item three, P suc. Item four, the Bayes formula. Item five, expected failures equals one over P suc minus one, times the bracket with the two weighted failure costs. Exactly our structure."),
    takeaway(9, "Failure cost must be averaged with BAYES weights P(case | fail),\nnot with the prior. Then × (1/P_suc - 1).",
             "The pattern: when failures come from different cases, average the cost of a failure using the Bayes weights, the chance of each case given a failure, not the prior. Then multiply by one over P suc minus one."),
]

# ======== Cheat sheet ========
SCENES += [
    S(calc("Calculation patterns cheat sheet (1): probability", [
        ("Success of one slot, N senders:   N p (1-p)^(N-1)        (best p = 1/N,  limit 1/e = 0.37)", INK, 40),
        ("Expected tries = 1/p;   expected failures = 1/p - 1;   'at least one' = 1 - P(none)", INK, 40),
        ("Expected time = (1/P - 1) × (time of one failure) + (time of the success)", ORANGE, 42),
        ("Total probability: P(F) = Σ P(F | case) P(case).     Bayes: P(case | F) = P(F | case) P(case) / P(F)", INK, 40),
        ("Failure cost with several cases: average with P(case | fail), not P(case).", ORANGE, 40),
        ("Path of n links, each fails w.p. p:   (1-p)^n.     Two different units must succeed: pairs n(n-1) × product.", INK, 40),
        ("Backoff, two units, X = collisions until success:  fixed {0,1}: E[X] = 2;  binary exponential: E[X] = 1.64.", INK, 40)],
        note="Left to right: how many tries, how long, which case. Write symbols first."),
      "Let's collect everything into a cheat sheet. Part one, probability. The success of one slot with N senders is N p times one minus p to the N minus one. Expected tries are one over p, expected failures one over p minus one, and at least one is one minus none. "
      "Expected time is expected failures times the cost of a failure, plus the cost of the success. Total probability and Bayes turn cases into answers, and when failures come from several cases, average their cost with the Bayes weights. "
      "A path of n links succeeds with one minus p to the n. And for backoff with two units, the expected number of collisions is two with a fixed range, and one point six four with binary exponential backoff.", chapter="Cheat sheet"),
    S(calc("Calculation patterns cheat sheet (2): ALOHA and CSMA/CD", [
        ("Slotted ALOHA:  G e^(-G),  max 1/e = 0.37 at G = 1.            Pure ALOHA:  G e^(-2G),  max 1/(2e) = 0.18 at G = 1/2.", INK, 38),
        ("Pure: window = 2 frame times; convert G = g × (frame time) first. η = G × P(success).", INK, 38),
        ("Slotted, one slot success S;  m slots: P(at least one) = 1 - (1-S)^m.", INK, 38),
        ("Split bandwidth: goodput = Σ (share of bandwidth × band success).", INK, 38),
        ("CSMA/CD:  Tprop = d/v,   Ttrans = L/B,   Lmin = 2 Tprop B,   d_max = L v / (2B).", ORANGE, 40),
        ("Goodput:   η = Ttrans / (Ttrans + 2 Tprop A) = 1 / (1 + 2 A a),   A = 1/S - 1,   a = Tprop / Ttrans.", ORANGE, 40),
        ("Tprop = 0: success whenever at least one sends = 1 - (1-q)^n.   Large N: 1/(1 + 2(e-1) a).", INK, 38)],
        note="All of these appeared in videos 4, 5a, 5b and today's nine problems."),
      "Part two: ALOHA and CSMA slash CD. Slotted ALOHA is G e to the minus G, at most one over e. Pure ALOHA is G e to the minus two G, at most one over two e. Remember: the pure window is two frame times, and convert to G first. "
      "For several slots, at least one success is one minus one minus S, to the m. When the bandwidth is split, the goodput is the sum of share times band success. "
      "For CSMA slash CD, propagation is distance over speed, the minimum frame is two Tprop times B, and the longest allowed cable is frame bits times speed over two B. The goodput is one over one plus two A a, where A is one over S minus one, and a is propagation over transmission."),
    S(bullets("Common mix-ups", [
        "3 × S is NOT 'at least one in 3 slots': use 1 - (1-S)^3",
        "Expected TRIES = 1/p; expected FAILURES = 1/p - 1",
        "P(success) is not goodput: η = G × P(success); S is per slot, η is per time",
        "Pure ALOHA: the window is in time, two FRAME times (not two slots)",
        "Bayes weights for failure costs, not the prior",
        "Faster link / longer cable: Lmin grows, goodput falls"]),
      "Common mix-ups from today. Three times S is not at least one in three slots: use one minus one minus S, cubed. Expected tries are one over p, but expected failures are one over p, minus one. "
      "The success probability is not the goodput. The pure ALOHA window is in time: two frame times. Use Bayes weights for the cost of failures, not the prior. And a faster link or a longer cable means a larger minimum frame and a worse goodput."),
]

# ======== Summary ========
SCENES += [
    S(bullets("Summary", [
        "Nine problems: warm-up, ALOHA exam questions, a CSMA/CD pipeline, bandwidth splits, capture, expected time, Bayes",
        "Method: model, event, formula with symbols, numbers, sanity check",
        "Patterns: 1 - P(none); pairs × product; lone node at p = 1; symmetry for capture",
        "Time = (1/P - 1) × failure cost + success cost, with Bayes weights for cases",
        "CSMA/CD: Lmin = 2 Tprop B; η = 1/(1 + 2 A a)",
        "Where no official solution exists we said 'our solution': check it against your own"]),
      "Let's summarize. We solved nine problems: a warm-up, real ALOHA exam questions, a full CSMA slash CD pipeline, bandwidth splitting, capture, expected time and Bayes. "
      "The method is always the same: model, event, formula with symbols, numbers, sanity check. The patterns: at least one is one minus none; two different successes are pairs times a product; a lone node with probability one in the biggest band; symmetry for capture. "
      "Time equals expected failures times failure cost plus success cost, with Bayes weights when there are cases. And for CSMA slash CD, the minimum frame is two Tprop times B, and the goodput is one over one plus two A a. "
      "Where there is no official solution, we said so. Compare with your own solution.", chapter="Summary"),
    S(bullets("Answer from memory before video 6", [
        "1. Four stations, p = 1/4: write the chance of at least one success in 3 slots, with symbols.",
        "2. A bus is upgraded from 100 Mbps to 1 Gbps: what happens to Lmin, and what are two fixes?",
        "3. A failure can come from two methods: how do you average the cost of a failure?",
        "Then try the questions under this video on the course website."]),
      "Before you start video six, close your notes and answer these three questions from memory. First, four stations, each sending with probability one quarter: write the chance of at least one success in three slots, with symbols. "
      "Second, a bus is upgraded from one hundred megabits to one gigabit: what happens to the minimum frame, and what are two fixes? Third, a failure can come from two methods: how do you average the cost of a failure? "
      "Then try the understanding questions under this video on the course website. And do the exam practice list: those questions are still waiting. In the next video, video six, we leave the shared wire and meet the switch: how a LAN learns where everybody is. See you there."),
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
    {"q": "Three stations use slotted ALOHA, each sending with probability 1/3. What is the probability of at least one successful slot in two slots?",
     "options": ["8/9", "56/81 (about 0.69)", "4/9", "16/81"], "answer": 1,
     "explain": "One slot: S = 3 x (1/3) x (2/3)^2 = 4/9. Two slots: 1 - (5/9)^2 = 56/81 = 0.69. Not 2 x 4/9 = 8/9. (Like Week 7 Recap, 'reliability over multiple slots'.)", "exam": True},
    {"q": "Pure ALOHA with G = g T = 0.5. The frames are halved in length while g stays the same. What is the new success probability of a frame?",
     "options": ["e^-1 = 0.37", "e^-0.5 = 0.61", "e^-0.25 = 0.78", "e^-2 = 0.14"], "answer": 1,
     "explain": "New G' = g T/2 = 0.25, and the success probability is e^(-2G') = e^-0.5 = 0.61 (it was e^-1 = 0.37 before). (Week 7 Recap, 'changing the frame length'.)"},
    {"q": "In the 2019 Moed B network (slots of 2T, frames of T, B offsets X_i in (0,T)), how many frames can succeed in one slot, at most?",
     "options": ["0", "1", "2", "n"], "answer": 1,
     "explain": "All frames that start in the same slot overlap each other, so at most one succeeds per slot. Our reading of 2019 Moed B Q2 item 3 (no official solution).", "exam": True},
    {"q": "n = 3 units; each sends on slotted network B w.p. 0.5 and on pure network C w.p. 0.5, independently. Probability that two different messages succeed in [T, 2T] (one on B, one on C)?",
     "options": ["0.0234", "0.0039", "0.156", "0.0469"], "answer": 0,
     "explain": "P_B = 0.5 x 0.5^2 = 0.125; P_C = 0.5 x 0.5^4 = 0.03125; n(n-1) = 6 pairs: 6 x 0.125 x 0.03125 = 0.0234. (2023 Moed A Q2c.)", "exam": True},
    {"q": "A bus has d = 4 km, v = 2 x 10^8 m/s and B = 10 Mbps. What is the smallest legal frame?",
     "options": ["25 bytes", "50 bytes", "100 bytes", "400 bytes"], "answer": 1,
     "explain": "Tprop = 20 us; Lmin = 2 x 20 us x 10 Mbps = 400 bits = 50 bytes."},
    {"q": "The same bus is upgraded from 10 Mbps to 100 Mbps, same cable. What happens to the minimum frame size?",
     "options": ["It stays the same", "It becomes 10 times larger", "It becomes 10 times smaller", "It becomes 100 times larger"], "answer": 1,
     "explain": "Lmin = 2 Tprop B is proportional to B: ten times faster means a ten times larger minimum frame (500 bytes). Alternatively shorten the cable ten times.", "exam": True},
    {"q": "n = 4 units run pure ALOHA. Band F1 has 1/3 of the bandwidth and F2 has 2/3. What is the best goodput you can get by choosing the split and the sending probabilities?",
     "options": ["0.749", "0.667", "0.5", "0.25"], "answer": 0,
     "explain": "One unit alone in F2 with p = 1 gives 2/3; 3 units in F1 with p = 1/5 give (1/3) x 3 x 0.2 x 0.8^4 = 0.082. Total 0.749. (2023 Moed A Q2 d-e.)", "exam": True},
    {"q": "Same setting as the 2025 Moed A question with k = 3 packets: for which p is splitting into 3 packets better (Tprop = S/R, Tout = 2 Tprop)?",
     "options": ["p >= 1/2", "p >= 6/11 (0.545)", "p >= 2/3", "p >= 3/11"], "answer": 1,
     "explain": "p >= 2k/(3k+2) = 6/11 = 0.545. (2025 Moed A Q2 item 1.)", "exam": True},
    {"q": "Method M1 is used w.p. 0.5 and fails w.p. 0.1. Method M2 is used w.p. 0.5 and fails w.p. 0.3. A transmission failed. What is the probability that it used M2?",
     "options": ["0.5", "0.3", "0.75", "0.6"], "answer": 2,
     "explain": "P(fail) = 0.05 + 0.15 = 0.20. P(M2 | fail) = 0.15 / 0.20 = 0.75. (Bayes, like 2025 Moed A Q2 item 3 and 2025 Moed B Q2 item 4.)", "exam": True},
    {"q": "A transmission succeeds with probability 0.8, and each failed transmission costs 5 ms. Expected total time wasted on failures before the success?",
     "options": ["1.25 ms", "1 ms", "5 ms", "6.25 ms"], "answer": 0,
     "explain": "Expected failures = 1/0.8 - 1 = 0.25; 0.25 x 5 ms = 1.25 ms. (Pattern of 2025 Moed B Q2 item 5.)"},
    {"q": "Explain in your own words why 'at least one success in three slots' is 1 - (1 - S)^3 and not 3 S. Give a number for S = 0.4.",
     "open": True,
     "explain": "The three events 'slot 1 succeeds', 'slot 2 succeeds', 'slot 3 succeeds' are not disjoint, so their probabilities cannot be added (3 x 0.4 = 1.2 is not even a probability). The opposite event, all three slots fail, is easy because the slots are independent: (1 - 0.4)^3 = 0.216. So the answer is 1 - 0.216 = 0.784."},
    {"q": "A shared-bus Ethernet is upgraded from 100 Mbps to 1 Gbps with the same cable and 1000-byte frames that were legal before. Explain what breaks and give two fixes and their price.",
     "open": True,
     "explain": "Lmin = 2 Tprop B grows ten times, so the old frames can be shorter than the round trip and a sender can finish before it hears a collision. Fix 1: pad to the new minimum frame (more overhead, lower goodput because a = Tprop/Ttrans grows). Fix 2: shorten the cable (d_max = L v / 2B shrinks ten times, so a smaller network). In practice Gigabit Ethernet moved to switches and full-duplex links."},
]

EXAM_FOCUS = [
    "Write the formula with symbols first (model, event, formula, numbers, sanity check): symbols earn most of the points.",
    "Geometric pattern: expected time = (1/P - 1) x (cost of a failure) + (cost of the success); with several cases use Bayes weights for the failure cost.",
    "ALOHA: success of one unit, pairs of units (n(n-1)), splitting bandwidth (lone node at p = 1), window = 2 frame times for pure; some probabilities are exactly 0.",
    "CSMA/CD: Lmin = 2 Tprop B, goodput 1/(1 + 2 A a); a faster link or a longer cable makes things worse.",
]

EXAM_PRACTICE = [
    "2019 Moed B, Question 2 items 4-7 (capture, throughput, jam signal with zero propagation); items 1-3 were solved here, 'our solution' (exam/67594_2019_1_2_1.pdf; no official solution in the folder).",
    "2020 Moed B, Question 2 item 2 (a-c): Stop-and-Wait over a network with two random routes: success probability per route, expected number of messages and expected time (Bayes over routes) (exam/67594_2020_1_2_1.pdf; no official solution in the folder).",
    "2017 Moed B, Question 2 Part B: path success probability with a 50/50 split at s2, plus the timeout (exam/67594_2017_1_2_1.pdf; no official solution in the folder).",
    "2023 Moed B, Question 2 (relay S -> M -> T with buffer): items b and c use geometric expected values (exam/67594_2023_1_2_1.pdf); official solution: exam/exam - solved/Exam 2023B - solution (1).pdf. Needs Stop-and-Wait (later video).",
    "2024 Moed A, Question 2 Part A items 1-4 (Stop-and-Wait with 2D parity and a three-way error model) (exam/67594_2024_2_1_1.pdf; no official solution in the folder).",
    "2024 Moed B, Question 2 items 1, 2, 4, 5, 6 (synchronisation messages, pure vs slotted, capture goodput, Stop-and-Wait over ALOHA); item 3 solved here (exam/67594_2024_2_2_1.pdf; no official solution in the folder).",
    "2025 Moed A, Question 2 items 2-5 (m attempts, two methods with Bayes, Go-Back-N and Selective Repeat with bursts); item 1 solved here (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf.",
    "2025 Moed B, Question 2 items 1-2 (T_avg with rate R/2 and NACK); items 3-5 solved here (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf.",
    "2024 Moed A, Question 4 item 2: pure ALOHA with CSMA and Ttrans > 5 Tprop, reason from the danger window of Tprop (exam/67594_2024_2_1_1.pdf; no official solution in the folder).",
    "Exercise sheet 1 (exercises/ex1 (3).pdf), Questions 1-3: reservation ALOHA, non-persistent CSMA with mini-slots, mixed pure and slotted Poisson, two copies; Recitation practice: Recitation 3 Questions 1-3 were solved in video 5a.",
]

CHEATSHEET = [
    "Five steps: model, event, formula with symbols, numbers, sanity check.",
    "Slotted ALOHA: success of one slot N p (1-p)^(N-1) (best p = 1/N, limit 1/e). Pure: window 2 frame times, p (1-p)^(2(N-1)), limit 1/(2e). Poisson: G e^-G and G e^-2G, G = g x frame time.",
    "Expected tries = 1/p. Expected failures = 1/p - 1. At least one = 1 - P(none); at least one success in m slots = 1 - (1-S)^m.",
    "Expected time = (1/P - 1) x (time of one failure) + (time of the success). Several cases: total probability for P, Bayes weights P(case | fail) for the failure cost.",
    "Two different units must succeed: n(n-1) pairs x product of independent success probabilities. Parameters can cancel (2019B Q2.1) and some answers are exactly 0.",
    "Split bandwidth: goodput = sum of share x band success; a lone node with p = 1 in the biggest band is the best.",
    "Capture with N identical units: P(H1 succeeds) = E[successes per slot]/N (symmetry); if min(k,2) frames succeed: [2(1-(1-p)^N) - N p (1-p)^(N-1)]/N. Read the capture rule in the question.",
    "CSMA/CD: Tprop = d/v, Ttrans = L/B, Lmin = 2 Tprop B, d_max = L v/(2B); S = N p (1-p)^(N-1), A = 1/S - 1, goodput = 1/(1 + 2 A a) with a = Tprop/Ttrans; N large: 1/(1 + 2(e-1) a).",
    "Backoff, two units, X = collisions until success: fixed {0,1}: E[X] = 2; binary exponential: E[X] = 1.64; P(same choice after m collisions) = 1/2^m.",
    "Stop-and-Wait split rule (2025A Q2.1): with Tprop = S/R and Tout = 2 Tprop, splitting into k packets pays when p >= 2k/(3k+2).",
]
