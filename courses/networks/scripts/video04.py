from engine import *
from PIL import Image, ImageDraw
import math, re

L2 = "lectures/2 layers+broadcast.pptx.pdf"
R1 = "Recitations/week1.pdf"

VIDEO = {
    "id": "v04-probability-toolkit",
    "number": 4,
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Probability toolkit for networks",
    "subtitle": "Probability from zero: events, Bayes, expected value, and the geometric distribution you will use in every ALOHA and Stop-and-Wait question",
    "source": "Lecture 2, slides 49-67 + Recitation week 1",
    "recitation": "Unit A: Recitations/week1.pdf, slides 8-38",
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
            y = text_block(d, (110, y), t, s, col, bold=active or c in (ORANGE, GREEN, PINK), maxw=1700) + (gap if gap is not None else 22)
        if note:
            box(d, (100, 880, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=36)
    return custom(title, p)

def bars(d, x0, y0, w, h, values, labels, color=CYAN, vmax=None, label_fmt=None, size=30, hl=None):
    vmax = vmax or max(values)
    n = len(values)
    bw = w / n
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3)
    for i, v in enumerate(values):
        hh = h * v / vmax
        c = color if (hl is None or i in hl) else DIM
        d.rectangle([x0 + i * bw + bw * 0.15, y0 - hh, x0 + (i + 1) * bw - bw * 0.15, y0], fill=c)
        center_text(d, x0 + (i + 0.5) * bw, y0 + 32, str(labels[i]), size, INK)
        center_text(d, x0 + (i + 0.5) * bw, y0 - hh - 26, label_fmt(v) if label_fmt else f"{v:.3f}", size - 4, INK)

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

def p_die(hl=(), dim=(), sub=None, caption=None, ytop=300, sizes=70):
    def p(d, im):
        for i in range(6):
            x = 330 + i * 200
            f = i + 1
            on = f in hl
            off = f in dim
            box(d, (x, ytop, x + 160, ytop + 160), str(f), fill=(PALE_TE if on else (CARD if not off else (22, 30, 46))),
                outline=(TEAL if on else ((51, 65, 85) if not off else DIM)), size=sizes, bold=True, color=(INK if not off else DIM))
            if sub:
                center_text(d, x + 80, ytop + 205, sub[i], 38, (GREY if not off else DIM))
        if caption:
            text_block(d, (140, ytop + 290), caption, 42, INK, maxw=1640)
    return p

def p_sets(step):
    def p(d, im):
        text_block(d, (110, 200), "Sample space: Omega = {1, 2, 3, 4, 5}", 44, PURPLE, True)
        for i in range(5):
            x = 360 + i * 230
            box(d, (x, 380, x + 160, 520), str(i + 1), fill=CARD, outline=(51, 65, 85), size=64, bold=True)
        if step >= 1:
            d.rounded_rectangle([340, 360, 340 + 3 * 230 - 50, 540], radius=26, outline=TEAL, width=6)
            center_text(d, 340 + (3 * 230 - 50) / 2, 590, "A = {1, 2, 3}", 42, TEAL, True)
        if step >= 2:
            d.rounded_rectangle([340 + 3 * 230, 360, 340 + 5 * 230 - 50, 540], radius=26, outline=ORANGE, width=6)
            center_text(d, 340 + 4 * 230 - 25, 590, "B = {4, 5}", 42, ORANGE, True)
            text_block(d, (110, 700), "No outcome is in both: A and B are DISJOINT.", 42, INK)
            text_block(d, (110, 770), "Together they cover everything: B is the COMPLEMENT of A (written A-bar, \"not A\").", 42, INK, maxw=1700)
    return p

def p_condition(step):
    def p(d, im):
        ev = {2, 4, 6}
        for i in range(6):
            x = 330 + i * 200
            f = i + 1
            if step == 0:
                fill, out, col = CARD, (51, 65, 85), INK
            else:
                fill, out, col = ((PALE_TE, TEAL, INK) if f in ev else ((22, 30, 46), DIM, DIM))
            box(d, (x, 300, x + 160, 460), str(f), fill=fill, outline=out, size=70, bold=True, color=col)
        if step == 0:
            text_block(d, (140, 560), "We toss a fair die. P(2) = 1/6.", 44, INK)
        if step >= 1:
            text_block(d, (140, 560), "Now we are told: the result is EVEN. Only 2, 4, 6 are still possible.", 44, INK)
        if step >= 2:
            box(d, (330 + 200, 300, 330 + 200 + 160, 460), "2", fill=PALE_OR, outline=ORANGE, size=70, bold=True)
            text_block(d, (140, 680), "Inside the smaller world there are 3 equally likely results, so P(2 | even) = 1/3.", 44, ORANGE, True, maxw=1640)
            text_block(d, (140, 800), "By formula: P(2 and even) / P(even) = (1/6) / (3/6) = 1/3.", 44, INK)
    return p

def p_tree(step):
    def p(d, im):
        text_block(d, (110, 190), "1000 packets cross two routers", 44, PURPLE, True)
        box(d, (110, 480, 410, 600), "1000 packets", fill=CARD, outline=PURPLE, size=38, bold=True)
        box(d, (700, 330, 1150, 450), "Router A: 700 packets", fill=PALE_PU, outline=PURPLE, size=36)
        box(d, (700, 640, 1150, 760), "Router B: 300 packets", fill=PALE_PU, outline=PURPLE, size=36)
        arrow(d, (410, 520), (690, 400), PURPLE, 5)
        arrow(d, (410, 560), (690, 700), PURPLE, 5)
        if step >= 1:
            box(d, (1380, 300, 1800, 380), "1% lost = 7 lost", fill=PALE_RE, outline=RED, size=36)
            box(d, (1380, 640, 1800, 720), "5% lost = 15 lost", fill=PALE_RE, outline=RED, size=36)
            arrow(d, (1150, 380), (1370, 340), RED, 4)
            arrow(d, (1150, 700), (1370, 680), RED, 4)
        if step >= 2:
            box(d, (1180, 800, 1800, 960), "22 packets lost in total.\n7 of those 22 came through A.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_chain(n_label, step):
    def p(d, im):
        xs = [180, 520, 860, 1200, 1740]
        names = ["S", "", "", "", "D"]
        for i, x in enumerate(xs):
            if i in (0, 4):
                box(d, (x - 70, 400, x + 70, 520), names[i], fill=(PALE_TE if i else PALE_PU), outline=(TEAL if i else PURPLE), size=56, bold=True)
            elif i == 3:
                pass
            else:
                d.rectangle([x - 35, 430, x + 35, 490], fill=CARD, outline=PURPLE, width=3)
        # draw links: S - n1 - n2 - dots - D
        pts = [250, 485, 560, 825, 900, 1130, 1230, 1670]
        d.line([(250, 460), (485, 460)], fill=GREEN if step >= 1 else GREY, width=8)
        d.line([(560, 460), (825, 460)], fill=GREEN if step >= 1 else GREY, width=8)
        d.line([(900, 460), (1100, 460)], fill=GREEN if step >= 1 else GREY, width=8)
        d.text((1120, 425), "...", font=font(60, True), fill=GREY)
        d.line([(1230, 460), (1670, 460)], fill=GREEN if step >= 1 else GREY, width=8)
        d.rectangle([1195, 430, 1265, 490], fill=CARD, outline=PURPLE, width=3)
        center_text(d, 960, 560, "n links in a row, each fails with probability p (independently)", 38, GREY)
        if step >= 1:
            for x in (367, 692, 1450):
                center_text(d, x, 400, "works: 1 - p", 34, GREEN, True)
    return p

def p_geo_bars(d, im):
    vals = [0.5 ** k for k in range(1, 8)]
    bars(d, 260, 800, 1100, 480, vals, list(range(1, 8)), ORANGE, 0.5, lambda v: f"{v:.3f}".rstrip("0"), 30)
    center_text(d, 810, 880, "k = number of tries until the first success", 34, GREY)
    text_block(d, (1420, 340), "Fair coin, success = heads, p = 1/2", 36, INK, maxw=420)
    text_block(d, (1420, 470), "P(X = k) = (1-p)^(k-1) x p", 34, ORANGE, True, maxw=460)
    text_block(d, (1420, 640), "Each extra try is half as likely as the one before.", 34, GREY, maxw=420)

def p_pois_bars(d, im):
    lam = 2
    vals = [lam ** k * math.exp(-lam) / math.factorial(k) for k in range(8)]
    bars(d, 260, 790, 1100, 440, vals, list(range(8)), TEAL, 0.3, lambda v: f"{v:.3f}", 30)
    center_text(d, 810, 880, "k = number of packets that arrive in 1 ms", 34, GREY)
    text_block(d, (1420, 340), "Average rate 2 packets per ms", 36, INK, maxw=440)
    text_block(d, (1420, 470), "P(X = k) = 2^k * e^-2 / k!", 36, TEAL, True, maxw=440)
    text_block(d, (1420, 640), "Mean = 2, and the variance is also 2.", 34, GREY, maxw=420)

def p_rv(d, im):
    box(d, (200, 300, 500, 420), "Outcome: H", fill=CARD, outline=PURPLE, size=40)
    box(d, (200, 560, 500, 680), "Outcome: T", fill=CARD, outline=PURPLE, size=40)
    box(d, (1100, 300, 1400, 420), "X = 1", fill=PALE_TE, outline=TEAL, size=48, bold=True)
    box(d, (1100, 560, 1400, 680), "X = 0", fill=PALE_TE, outline=TEAL, size=48, bold=True)
    arrow(d, (520, 360), (1080, 360), ORANGE, 6, label="X turns outcomes into numbers", label_size=32)
    arrow(d, (520, 620), (1080, 620), ORANGE, 6)
    text_block(d, (140, 780), "A random variable X is a function that attaches a number to every outcome. Here: 1 for heads, 0 for tails. Numbers can be added, averaged and compared, which words like \"heads\" cannot.", 40, INK, maxw=1640)

def p_slots(d, im):
    text_block(d, (110, 200), "3 nodes share a channel. In one time slot each sends with probability p = 1/3.", 40, INK, maxw=1700)
    for i in range(3):
        x = 260 + i * 520
        on = i == 0
        box(d, (x, 380, x + 330, 520), "", fill=(PALE_TE if on else CARD), outline=(TEAL if on else (51, 65, 85)))
        center_text(d, x + 165, 420, f"Node {i + 1}", 40, INK, True)
        center_text(d, x + 165, 480, "SENDS: p" if on else "quiet: 1 - p", 36, TEAL if on else GREY)
    text_block(d, (140, 640), "Exactly one node (say node 1) sends:  p * (1 - p) * (1 - p)", 44, INK)
    text_block(d, (140, 720), "But any of the 3 nodes could be the lucky one: multiply by 3", 44, INK)
    box(d, (140, 820, 1780, 950), "3 * p * (1 - p)^2 = 3 * (1/3) * (2/3)^2 = 4/9 = 0.444", fill=PALE_OR, outline=ORANGE, size=50, bold=True)

def p_survival(d, im):
    x0, y0, w, h = 260, 800, 1000, 520
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - h)], fill=GREY, width=3)
    center_text(d, x0 + w / 2, y0 + 50, "time t (seconds)", 32, GREY)
    center_text(d, x0 + 20, y0 - h - 30, "chance still alive", 32, GREY)
    tmax = 0.006
    pts_g = [(x0 + w * (i / 100), y0 - h * math.exp(-(tmax * i / 100))) for i in range(101)]
    pts_b = [(x0 + w * (i / 100), y0 - h * math.exp(-1000 * (tmax * i / 100))) for i in range(101)]
    d.line(pts_g, fill=GREEN, width=6); d.line(pts_b, fill=RED, width=6)
    d.text((x0 + 500, y0 - h * 0.9), "good packets: e^(-t)", font=font(36, True), fill=GREEN)
    d.text((x0 + 330, y0 - h * 0.3), "bad packets:\ne^(-1000 t)", font=font(36, True), fill=RED)
    text_block(d, (1380, 330), "Good packets last a long time. Bad packets die almost at once.", 38, INK, maxw=440)
    text_block(d, (1380, 560), "So if a packet is STILL ALIVE, that is evidence it was a good one.", 38, ORANGE, True, maxw=440)

def p_density(kind):
    def p(d, im):
        x0, y0, w, h = 260, 800, 1100, 450
        d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - h)], fill=GREY, width=3)
        if kind == "uni":
            d.polygon([(x0 + w * 0.2, y0), (x0 + w * 0.2, y0 - h * 0.5), (x0 + w * 0.8, y0 - h * 0.5), (x0 + w * 0.8, y0)], outline=CYAN, fill=None)
            xa, xb = x0 + w * 0.2 + (w * 0.6) * 0.2, x0 + w * 0.2 + (w * 0.6) * 0.5
            d.rectangle([xa, y0 - h * 0.5, xb, y0], fill=PALE_TE)
            d.rectangle([xa, y0 - h * 0.5, xb, y0], outline=TEAL, width=3)
            d.line([(x0 + w * 0.2, y0 - h * 0.5), (x0 + w * 0.8, y0 - h * 0.5)], fill=CYAN, width=6)
            for v, lab in ((0.2, "0"), (0.8, "10")):
                center_text(d, x0 + w * v, y0 + 36, lab, 32, INK)
            center_text(d, xa, y0 + 36, "2", 30, TEAL); center_text(d, xb, y0 + 36, "5", 30, TEAL)
            text_block(d, (1420, 330), "Uniform on 0 to 10: every value equally likely.", 36, INK, maxw=440)
            text_block(d, (1420, 520), "Shaded area = P(2 <= X <= 5) = 3/10", 36, TEAL, True, maxw=440)
            text_block(d, (1420, 700), "The mean is the middle: (0 + 10)/2 = 5.", 34, GREY, maxw=440)
            text_block(d, (110, 930), "Uniform(a, b): mean (a + b)/2, variance (b - a)^2 / 12.  For 0 to 10: variance 100/12 = 8.33.", 32, GREY, maxw=1700)
        else:
            lam = 2.0
            pts = [(x0 + w * (i / 100), y0 - h * math.exp(-lam * 2.5 * i / 100)) for i in range(101)]
            d.line(pts, fill=ORANGE, width=6)
            xa = x0 + w * (0.5 / 2.5)
            poly = [(xa, y0)] + [(x0 + w * (i / 100), y0 - h * math.exp(-lam * 2.5 * i / 100)) for i in range(20, 101)] + [(x0 + w, y0)]
            d.polygon(poly, fill=(74, 52, 30))
            d.line(pts, fill=ORANGE, width=6)
            center_text(d, x0, y0 + 36, "0", 32, INK); center_text(d, xa, y0 + 36, "0.5", 32, INK)
            center_text(d, x0 + w / 2, y0 + 80, "waiting time in minutes", 32, GREY)
            text_block(d, (1420, 330), "Exponential with rate 2 per minute: short waits are likely, long waits are rare.", 36, INK, maxw=440)
            text_block(d, (1420, 600), "Mean wait = 1/2 minute. Area to the right of t is e^(-2t).", 36, ORANGE, True, maxw=440)
            text_block(d, (110, 925), "Exp(lambda): mean 1/lambda, variance 1/lambda^2.   Gaussian N(mu, sigma): mean mu, variance sigma^2 (slide 30 prints only sigma: a typo).", 30, GREY, maxw=1700)
    return p

def p_epochs(step):
    def p(d, im):
        x0, y0 = 200, 520
        sc = 230
        d.line([(x0, y0), (x0 + 6.8 * sc, y0)], fill=GREY, width=4)
        for t in range(0, 7):
            d.line([(x0 + t * sc, y0 - 8), (x0 + t * sc, y0 + 8)], fill=GREY, width=3)
            center_text(d, x0 + t * sc, y0 + 40, str(t), 32, GREY)
        center_text(d, x0 + 7.2 * sc, y0 + 40, "time (s)", 30, GREY)
        S = [2, 5, 6]
        X = [2, 3, 1]
        if step >= 1:
            for i, s in enumerate(S):
                d.ellipse([x0 + s * sc - 16, y0 - 16, x0 + s * sc + 16, y0 + 16], fill=ORANGE)
                center_text(d, x0 + s * sc, y0 - 60, f"S{i + 1} = {s}", 34, ORANGE, True)
        if step >= 2:
            prev = 0
            for i, s in enumerate(S):
                arrow(d, (x0 + prev * sc + 10, y0 + 110), (x0 + s * sc - 10, y0 + 110), TEAL, 4, both=True, head=14)
                center_text(d, x0 + (prev + s) / 2 * sc, y0 + 160, f"X{i + 1} = {X[i]} s", 32, TEAL, True)
                prev = s
        if step >= 3:
            text_block(d, (110, 740), "N(t) = how many arrivals so far:  N(1) = 0,  N(3) = 1,  N(5.5) = 2,  N(6) = 3.", 40, INK, maxw=1700)
            text_block(d, (110, 830), "Counting process: a number that starts at 0 and only ever goes up.", 40, PURPLE, True, maxw=1700)
    return p

# ---------------- scenes ----------------
S = Scene
SCENES = []

# ===== Welcome
SCENES += [
    S(title_card(VIDEO), "This is video four of the course Introduction to Communication Networks. It is the probability toolkit. "
      "You do not need any maths beyond school fractions. We will build everything from zero, with small numbers, and every idea here comes back in the next videos.",
      chapter="Welcome", pause=1.0),
    S(bullets("Hook: how many tries until it works?", [
        "A WiFi frame is lost with probability 0.2, so it arrives with probability 0.8",
        "On average, how many times must your laptop send it before it gets through?",
        "Answer: 1 divided by 0.8 = 1.25 tries. By the end of this video you will know why.",
        "Three nodes share a channel. What is the chance that exactly ONE of them transmits?"]),
      "Here is a question to keep in mind. A WiFi frame is lost with probability point two, so it arrives with probability point eight. On average, how many times must your laptop send it before it gets through? "
      "The answer is one divided by point eight, which is one point two five tries. By the end of this video you will know exactly why. "
      "And another one: three nodes share a channel. What is the chance that exactly one of them transmits? That one decides how well the channel is used, and we answer it in this video."),
    S(bullets("Where we are", [
        "Layer: not a layer at all. This is a maths toolbox for the Link layer",
        "Video 3: layers and protocols. Next, video 5a: sharing one wire, part 1 (TDMA, FDMA, ALOHA)",
        "Video 5a uses this toolbox from its very first minute; CSMA/CD comes in part 2 (video 5b)",
        "Running story: your laptop's WiFi frame must fight for the channel, and might collide"]),
      "Where are we? This video is not about a layer. It is a maths toolbox for the link layer. In video three we saw layers and protocols. Next, in video five A, we study how many devices share one wire or one radio channel, "
      "starting with a protocol called ALOHA. Part two, video five B, continues with CSMA. Those protocols are analysed with exactly the tools from this video. In our running story, when your laptop opens a web page over WiFi, its frame may collide with someone else's, and probability tells us how often."),
    S(bullets("Why probability in networking?", [
        "Most things in networks are chance: a WiFi frame may or may not get through",
        "Links fail, packets are lost, two devices may send at the same instant",
        "We use probability for two jobs:",
        "  1. modelling link and packet failure",
        "  2. analysing how efficient a protocol is"]),
      "Why do networks need probability? Because they are mostly a game of chance. A frame over WiFi may or may not get through. Links fail. Packets are lost. Two devices may start sending at exactly the same moment. "
      "We use probability for two jobs. The first is modelling how often links and packets fail. The second is analysing how efficient a protocol is, for example what fraction of the time a shared channel carries useful data. "
      "The lecture and the first recitation both give a quick course on this, and this video combines them."),
]

# ===== What you need first
SCENES += [
    S(bullets("What you need first", [
        "A packet can be LOST on a link, or COLLIDE with another packet (videos 1 to 3)",
        "Fractions, decimals and percent are the same thing: 1/2 = 0.5 = 50 percent",
        "A power means repeated multiplication: 0.9^3 = 0.9 x 0.9 x 0.9 = 0.729",
        "A sum sign means add up many terms: sum of 1, 2, 3 is 6"]),
      "Before we start, four small things. First, from videos one to three: a packet can be lost on a link, and when two devices send at once, their signals can collide. "
      "Second, fractions, decimals and percent are three ways to write the same number: one half is point five is fifty percent. "
      "Third, a power means repeated multiplication: point nine to the power three is point nine times point nine times point nine, which is point seven two nine. "
      "Fourth, the big sigma sign just means add up many terms. That is all the maths you need.", chapter="Need first"),
    S(calc("Small arithmetic you will see all the time", [
        ("Probability is a number from 0 to 1.", INK, 44),
        ("   0 = never happens.    1 = always happens.    0.5 = as likely as not.", GREY, 40),
        ("If success has probability 0.8, failure has probability 1 - 0.8 = 0.2.", INK, 44),
        ("Power example: 0.9^2 = 0.81,   0.9^3 = 0.729,   0.9^10 = 0.349.", ORANGE, 44),
        ("Powers of a number below 1 get SMALLER as the power grows.", INK, 44),
        ("Remember this: many small chances multiplied together are small.", GREEN, 44)]),
      "A probability is a number from zero to one. Zero means it never happens, one means it always happens, and point five means as likely as not. "
      "If success has probability point eight, then failure has probability one minus point eight, which is point two. "
      "And powers of a number below one get smaller as the power grows: point nine squared is point eight one, point nine cubed is point seven two nine, and point nine to the tenth is only point three four nine. "
      "Keep that in mind: many small chances multiplied together become small. That will explain why long paths are fragile."),
]

# ===== Events and probability
SCENES += [
    S(custom("Sample space: all the things that could happen", p_die(sub=["1/6"] * 6, caption="Rolling a die: the sample space is {1, 2, 3, 4, 5, 6}. Tossing a coin: {Heads, Tails}.")),
      "Let's start with chances in everyday life. When you roll a die, there are six things that could happen. The list of everything that could happen is called the sample space, written with the Greek letter omega. "
      "For a die it is one, two, three, four, five, six. For a coin it is heads and tails. The sample space can be finite, like these, or infinite, like all possible waiting times. "
      "In networking, an outcome might be: the frame arrived, or the frame was lost.", chapter="Events"),
    S(custom("Events: groups of outcomes we care about", p_sets(1)),
      "An event is a group of outcomes we care about, in other words a subset of the sample space. Take a small sample space with five outcomes, one to five. "
      "The event A is the outcomes one, two and three. An event can be a single outcome, or many. For a die, the event even is the group two, four, six. "
      "For a network, the event delivered might be: the frame got through on the first try or the second."),
    S(custom("Disjoint and complementary events", p_sets(2)),
      "Now a second event B is the outcomes four and five. A and B share no outcome, so they are called disjoint. "
      "And because together they cover the whole sample space, B is also the complement of A. The complement of A is simply not A. It is written with a bar over the A. "
      "This idea is very useful: the chance that something fails is one minus the chance that it works."),
    S(bullets("The rules of probability", [
        "Every probability is between 0 and 1",
        "Something in the sample space always happens: P(Omega) = 1",
        "Disjoint events ADD: P(A or B) = P(A) + P(B)",
        "  Die: P(even) = P(2) + P(4) + P(6) = 1/6 + 1/6 + 1/6 = 1/2",
        "Complement: P(not A) = 1 - P(A).   P(odd) = 1 - 1/2 = 1/2"]),
      "A probability function follows three simple rules. One: every probability is between zero and one. Two: the whole sample space has probability one, because something always happens. "
      "Three: for disjoint events, probabilities add. For a fair die each number has probability one sixth, so the event even, which is two or four or six, has probability one sixth plus one sixth plus one sixth, which is one half. "
      "From these rules we get the complement rule: the probability of not A is one minus the probability of A. The probability of an odd number is one minus one half, which is one half again."),
    S(calc("Overlapping events: the union bound", [
        ("Die. A = {1, 2}   B = {2, 3}.   They share the outcome 2.", INK, 44),
        ("P(A) = 2/6    P(B) = 2/6    sum = 4/6", INK, 44),
        ("But A or B = {1, 2, 3}, so P(A or B) = 3/6.", ORANGE, 44),
        ("Adding counted the shared outcome 2 twice.", INK, 44),
        ("So in general:  P(A or B)  <=  P(A) + P(B)", GREEN, 48),
        ("Equality holds only when A and B are disjoint.", INK, 44)], note="Handy shortcut: \"at most the sum\" is an upper bound on the chance that at least one of several bad things happens."),
      "What if two events overlap? Take a die, with A equal to one or two, and B equal to two or three. They share the outcome two. "
      "Each has probability two sixths, so the sum is four sixths. But A or B is one, two, three, which has probability three sixths. Adding counted the shared outcome twice. "
      "So in general, the probability of A or B is at most the probability of A plus the probability of B, written less than or equal. Equality holds only when A and B are disjoint. This upper bound is called the union bound, and it is a handy shortcut."),
]
SCENES += pause_question(
    "A fair die is rolled. What is the probability of getting an EVEN number OR a number bigger than 4?",
    ["5/6", "2/3", "1/2", "1/6"], 1,
    "Outcomes {2, 4, 6} or {5, 6} = {2, 4, 5, 6}: that is 4 outcomes out of 6 = 2/3. Adding 3/6 + 2/6 = 5/6 counts the 6 twice.",
    "Pause and think. A fair die is rolled. What is the probability of getting an even number, or a number bigger than four? Is it five sixths, two thirds, one half, or one sixth?",
    "The answer is B, two thirds. List the outcomes: two, four, six, together with five and six. That is two, four, five, six: four outcomes out of six, which is two thirds. "
    "If you added three sixths and two sixths to get five sixths, you counted the six twice. The events overlap, so you cannot just add.")

# ===== Conditional probability, independence, Bayes
SCENES += [
    S(custom("Conditional probability: new information shrinks the world", p_condition(0)),
      "Next idea: conditional probability. The analogy is a game show. First you know nothing. Then the host whispers a hint, and the set of possibilities shrinks. "
      "Take a fair die. The chance of a two is one sixth.", chapter="Bayes"),
    S(custom("Conditional probability: new information shrinks the world", p_condition(1)),
      "Now somebody tells you: the result is even. The odd numbers are ruled out, and only two, four and six remain."),
    S(custom("Conditional probability: new information shrinks the world", p_condition(2)),
      "Inside that smaller world, three results are equally likely, so the chance of a two is one third. The formula says the same: the probability of A given B equals the probability of A and B together, divided by the probability of B. "
      "Here, the chance of two and even is one sixth, the chance of even is three sixths, and one sixth divided by three sixths is one third. "
      "We write it with a vertical bar: P of A given B. It needs the probability of B to be bigger than zero."),
    S(definition("P(A | B) = P(A and B) / P(B)", "The chance that A happens, if we already know that B happened. Rearranged: P(A and B) = P(A | B) times P(B).",
                 "Of 100 frames, 20 went over WiFi and 4 of those were lost. P(lost | WiFi) = 4/20 = 0.2.", "Conditional probability"),
      "Let's try a network example with real counts. Of one hundred frames, twenty went over WiFi, and four of those were lost. "
      "Given that a frame went over WiFi, the chance it was lost is four out of twenty, which is point two. "
      "The formula can also be turned around: the chance that both A and B happen is the chance of A given B, times the chance of B."),
    S(calc("Independent events: multiply", [
        ("A and B are INDEPENDENT if knowing B tells you nothing about A:", INK, 44),
        ("      P(A | B) = P(A)      which gives      P(A and B) = P(A) x P(B)", ORANGE, 44),
        ("Two coin tosses: P(heads and heads) = 1/2 x 1/2 = 1/4.", INK, 44),
        ("Two independent links, each works with probability 0.9:", INK, 44),
        ("      P(both work) = 0.9 x 0.9 = 0.81", GREEN, 48),
        ("NOT independent: A = \"even\", B = \"the number 2\". P(A and B) = 1/6, but 1/2 x 1/6 = 1/12.", PINK, 40)]),
      "Two events are independent when knowing one tells you nothing about the other. Then the probability of both is simply the product of the two probabilities. "
      "Two coin tosses: the chance of heads and then heads is one half times one half, which is one quarter. "
      "Two independent links, each working with probability point nine: the chance that both work is point nine times point nine, which is point eight one. "
      "Be careful: not every pair is independent. Even, and the number two, are linked: if you know it is two, it is certainly even. So you cannot multiply there."),
    S(calc("Why long paths are fragile: Example I (lecture slide 56)", [
        ("A communication uses 50 components. Each works 99% of the time. All must work.", INK, 42),
        ("P(all 50 work) = 0.99^50 = 0.605", ORANGE, 46),
        ("P(communication fails) = 1 - 0.605 = 0.395  =  about 39.5 percent", RED, 46),
        ("Better parts? 99.9% reliable: 0.999^50 = 0.951,  failure = 4.9 percent.", INK, 42),
        ("Even 99.9% parts leave nearly a 5 percent failure chance.", GREEN, 42),
        ("Lesson from the lecture: design the system to EXPECT failure.", PURPLE, 44)],
        note="Powers: 0.99^10 = 0.904,  0.99^20 = 0.818,  0.99^50 = 0.605."),
      "Here is the lecture's first example, slide fifty-six. A communication uses fifty components, and each one works ninety-nine percent of the time. For the communication to succeed, all fifty must work. "
      "Independent, so we multiply: point nine nine to the fiftieth power is point six zero five. So the chance of failure is one minus that, about thirty-nine point five percent. "
      "Even with components that are ninety-nine point nine percent reliable, the failure chance is nearly five percent. The lesson from the lecture: design the system to expect failure."),
]
SCENES += [
    S(custom("Total probability: split into cases", p_tree(1)),
      "Now the most useful trick of all. Imagine one thousand packets crossing two routers. Router A handles seven hundred packets and loses one percent of them. Router B handles three hundred packets and loses five percent. "
      "How many packets are lost in total? Router A loses seven, router B loses fifteen, so twenty-two out of one thousand: point zero two two. "
      "This is the law of total probability: split the world into cases that do not overlap and cover everything, and add up the chance of each case times the chance within the case. "
      "Point seven times point zero one plus point three times point zero five equals point zero two two."),
    S(custom("Bayes: from the effect back to the cause", p_tree(2)),
      "Now turn the question around. A packet was lost. Which router did it come through? Of the twenty-two lost packets, seven came through router A. So the chance is seven twenty-seconds, about thirty-two percent. "
      "This reversal is called Bayes' theorem. We knew the chance of loss given each router. Bayes gives us the chance of each router given that we saw a loss. "
      "Notice the surprise: router A carries seventy percent of the traffic, but only thirty-two percent of the losses, because it is more reliable."),
    S(calc("Bayes' theorem", [
        ("P(A | B) = P(B | A) x P(A) / P(B)", ORANGE, 52),
        ("Complete version, with cases B1, B2, ... that do not overlap and cover everything:", INK, 40),
        ("P(A) = sum of  P(A | Bi) x P(Bi)          (law of total probability)", INK, 40),
        ("P(A | D) = P(D | A) x P(A)  /  [ sum of P(D | Bi) x P(Bi) ]", INK, 40),
        ("Routers: P(A | lost) = (0.01 x 0.7) / (0.01 x 0.7 + 0.05 x 0.3) = 0.007 / 0.022 = 0.318", GREEN, 40),
        ("Recipe: (1) chance of each case times its chance of the effect, (2) divide by their total.", PURPLE, 40)],
        note="Prior = P(case) before you saw anything.  Posterior = P(case | effect) after you saw it."),
      "Here is the formula, as on slides fifty-four and fifty-five. The probability of A given B equals the probability of B given A, times the probability of A, divided by the probability of B. "
      "The denominator is found with the law of total probability, which is the sum, over all cases, of the chance of the effect in that case times the chance of the case. "
      "For our routers: point zero one times point seven, divided by the sum of point zero one times point seven plus point zero five times point three. That is point zero zero seven over point zero two two, point three one eight. "
      "A simple recipe: first multiply each case's chance by its chance of the effect, then divide by the total. Important for the exam: this shape of question appears when a sender chooses between two methods.",
      exam="Bayes / total probability: 2025 Moed A Q2.3, 2025 Moed B Q2.4"),
    S(custom("Example II: good and bad packets (slides 57-59)", p_survival),
      "Now the lecture's second example. A network has only two kinds of packets. A good packet survives at least t seconds with probability e to the minus t. A bad packet survives with probability e to the minus one thousand t, which drops to almost zero very fast. "
      "And the chance that a newly created packet is good is p. The graph shows the two decay curves. Good packets last, bad packets vanish almost immediately. "
      "The letter e is just a constant, about two point seven one eight. You only need a calculator for it."),
    S(calc("Example II, question 1: does the packet survive?", [
        ("A = \"the packet survived t seconds\".   B = \"it was a good packet\".", INK, 42),
        ("Total probability, two cases (good, bad):", INK, 42),
        ("P(A) = P(A | good) P(good) + P(A | bad) P(bad)", ORANGE, 44),
        ("      = e^(-t) x p  +  e^(-1000 t) x (1 - p)", ORANGE, 44),
        ("Numbers: p = 0.5, t = 0.002 seconds.  e^(-0.002) = 0.998,   e^(-2) = 0.135", INK, 42),
        ("P(A) = 0.5 x 0.998 + 0.5 x 0.135 = 0.499 + 0.068 = 0.567", GREEN, 46)]),
      "The first question: a single packet is created at time zero. What is the chance it is still alive at time t? Define A as the packet survived t seconds, and B as a good packet was created. "
      "Two cases, good or bad, so total probability gives: e to the minus t, times p, plus e to the minus one thousand t, times one minus p. "
      "Let's try numbers: p equals point five and t equals two milliseconds, point zero zero two seconds. The good term is point five times point nine nine eight, which is point four nine nine. "
      "The bad term is point five times point one three five, which is point zero six eight. Together: about point five six seven."),
    S(calc("Example II, question 2: was it a good packet?", [
        ("We SAW the packet survive t seconds. How likely is it that it was good?", INK, 42),
        ("Bayes:  P(good | A) = P(A | good) P(good) / P(A)", ORANGE, 44),
        ("      = e^(-t) p  /  [ e^(-t) p + e^(-1000 t) (1 - p) ]", ORANGE, 44),
        ("Numbers (p = 0.5, t = 0.002):  0.499 / 0.567 = 0.88", GREEN, 48),
        ("Before: 50 percent good.  After seeing survival: 88 percent good.", INK, 42),
        ("Surviving long is evidence of being good. Bayes puts a number on it.", PURPLE, 42)]),
      "Question two. We know the packet survived t seconds. What is the chance it was a good one? This is Bayes' theorem. The top is the chance of surviving given good, times the chance of good: that is point four nine nine. "
      "The bottom is the total chance of surviving, point five six seven. Point four nine nine divided by point five six seven is about point eight eight. "
      "Before we saw anything, half the packets were good. After seeing that the packet survived, we are eighty-eight percent sure it was good. Seeing the effect updated our belief about the cause."),
]
SCENES += pause_question(
    "Link A carries 60% of the packets and loses 5% of them. Link B carries 40% and loses 10%. A packet was lost. What is the probability it came through link A?",
    ["0.60", "3/7 (about 0.43)", "0.05", "0.50"], 1,
    "Lost via A: 0.6 x 0.05 = 0.03. Lost via B: 0.4 x 0.10 = 0.04. P(A | lost) = 0.03 / 0.07 = 3/7.",
    "Pause and think. Link A carries sixty percent of the packets and loses five percent. Link B carries forty percent and loses ten percent. A packet was lost. What is the probability it came through link A?",
    "The answer is B, three sevenths, about point four three. Lost through A: point six times point zero five, which is point zero three. Lost through B: point four times point one, which is point zero four. "
    "Total losses point zero seven. So A's share is point zero three divided by point zero seven, three sevenths. Notice it is not sixty percent, because link B loses more often.")

# ===== Random variables and expected value
SCENES += [
    S(custom("Random variables: attach a number to every outcome", p_rv),
      "Now we upgrade from events to numbers. Think of a random variable as a scoreboard: every outcome gets a score. Formally, a random variable X is a function that attaches a number to each outcome of the sample space. "
      "For a coin, we can say X equals one for heads and zero for tails. This special kind, with values zero and one, is called an indicator. "
      "Numbers can be added and averaged, which words like heads cannot. A random variable can be discrete, like counting packets, or continuous, like measuring time.",
      chapter="Random variables"),
    S(calc("Discrete random variables: the distribution", [
        ("P(X = x) means: the probability that X takes the value x.", INK, 44),
        ("Fair coin:  P(X = 1) = 1/2,   P(X = 0) = 1/2.", INK, 44),
        ("Biased coin with bias b:  P(X = 1) = b,   P(X = 0) = 1 - b.", INK, 44),
        ("X = number of heads in 2 fair tosses:", ORANGE, 44),
        ("      P(X = 0) = 1/4     P(X = 1) = 1/2     P(X = 2) = 1/4", ORANGE, 44),
        ("All the probabilities add up to 1.", GREEN, 44)]),
      "For a discrete random variable, we describe it by listing the probability of each value. We write P of X equals x. For a fair coin, X equals one with probability one half and zero with probability one half. "
      "A biased coin with bias b gives one with probability b, and zero with probability one minus b. "
      "Another one: X is the number of heads in two tosses of a fair coin. Zero heads happens with probability one quarter, one head with one half, two heads with one quarter. All probabilities always add up to one."),
    S(calc("Expected value: the long-run average", [
        ("E(X) = sum over all values x of  x times P(X = x)", ORANGE, 48),
        ("Fair die:  E = (1 + 2 + 3 + 4 + 5 + 6) / 6 = 3.5   (never rolled, still the average)", INK, 42),
        ("Retransmissions of a frame: 0 w.p. 0.5,  1 w.p. 0.3,  2 w.p. 0.2", INK, 42),
        ("      E = 0 x 0.5 + 1 x 0.3 + 2 x 0.2 = 0.7", GREEN, 46),
        ("Meaning: repeat the experiment many times, and the average of the results approaches E(X).", PURPLE, 40)]),
      "The expected value, also called the mean or expectation, is the averaged value over many experiments. To compute it, multiply each value by its probability and add. "
      "For a fair die: one plus two plus three plus four plus five plus six, divided by six, gives three point five. You never roll a three point five, but that is the long-run average. "
      "A network example: a frame needs zero retransmissions with probability point five, one with point three, two with point two. The expected number is zero times point five, plus one times point three, plus two times point two, which is point seven."),
    S(calc("Linearity of expectation, and variance", [
        ("Linearity:  E(a X + b Y) = a E(X) + b E(Y).   It holds even if X and Y are NOT independent.", ORANGE, 42),
        ("Example: 5 hops, each needs on average 1.1 sends.  Total on average = 5 x 1.1 = 5.5.", INK, 42),
        ("Variance = how spread out the values are around the mean:", INK, 42),
        ("      Var(X) = E[ (X - E(X))^2 ] = E[X^2] - (E[X])^2", PURPLE, 44),
        ("Bernoulli (0 or 1, success chance p):  X^2 = X, so Var = p - p^2 = p (1 - p).", INK, 40),
        ("p = 0.9: mean 0.9, variance 0.09.", GREEN, 42)]),
      "Two useful properties. Linearity of expectation: the expected value of a sum is the sum of the expected values, and constants come out. This is true even if the variables are not independent, which makes it a superpower. "
      "For example, five hops that each need on average one point one sends need, on average, five point five sends in total. "
      "Variance measures how spread out values are around the mean: it is the expected squared distance from the mean, which also equals the expected value of X squared, minus the mean squared. "
      "For a zero-or-one variable with success chance p, the variance is p times one minus p. With p equal to point nine, that is point zero nine. None of the past exams asks for a variance, so treat it as background."),
]

# ===== The distributions
SCENES += [
    S(calc("Bernoulli: one try", [
        ("One experiment: it succeeds (X = 1) with probability p, or fails (X = 0).", INK, 44),
        ("Notation:  X ~ Ber(p)", PURPLE, 48),
        ("Mean  E(X) = p.         Variance = p (1 - p).", ORANGE, 46),
        ("Example: a link works with probability 0.9.  X ~ Ber(0.9).", INK, 44),
        ("Analogy: ONE toss of a coin that is not necessarily fair.", GREY, 42)]),
      "Now four named distributions, the ones in the table on slide sixty-three. They are all built from one little brick. The first is Bernoulli. One experiment, one try. It succeeds with probability p or fails. "
      "We write X distributed as Bernoulli of p. Its mean is p and its variance is p times one minus p. "
      "A link that works with probability point nine is a Bernoulli with p equal to point nine. Think of one toss of a coin that is not necessarily fair.",
      chapter="Distributions"),
    S(calc("Binomial: how many successes out of n tries", [
        ("Do n independent Bernoulli experiments. X = the number of successes.   X ~ Bin(n, p)", INK, 42),
        ("P(X = k) = C(n, k) x p^k x (1 - p)^(n - k)", ORANGE, 48),
        ("C(n, k) = number of ways to choose WHICH k tries succeed.   C(4, 2) = 6", INK, 42),
        ("Mean E(X) = n p.     Variance = n p (1 - p).", PURPLE, 44),
        ("10 frames, each arrives with probability 0.9:", INK, 42),
        ("   expected arrivals 9;  all 10 arrive: 0.9^10 = 0.349;  exactly 9: 10 x 0.9^9 x 0.1 = 0.387", GREEN, 40)]),
      "Next, the binomial. Run n independent Bernoulli experiments, and let X count the successes. The chance of exactly k successes is: the number of ways to choose which k tries succeed, times p to the k, times one minus p to the n minus k. "
      "The number of ways is written n choose k. For four tries and two successes there are six ways. The mean is n times p, and the variance is n times p times one minus p. "
      "Example: ten frames, each arriving with probability point nine. We expect nine to arrive. All ten arrive with probability point three four nine. Exactly nine arrive with probability ten times point nine to the ninth, times point one, which is point three eight seven."),
    S(custom("Geometric: tries until the first success", p_geo_bars),
      "Now the star of this video: the geometric distribution. Do independent experiments until the first success, and let X be the number of tries, counting the successful one. "
      "The analogy: rolling a die until you get a six. Sometimes you are lucky on the first throw, sometimes it takes ten. "
      "To need exactly k tries, the first k minus one must fail and the k-th must succeed: one minus p, to the power k minus one, times p. "
      "For a fair coin, p is one half: one try has probability one half, two tries one quarter, three tries one eighth. Each extra try is half as likely as the one before."),
    S(calc("Why the expected number of tries is 1 / p", [
        ("X ~ Geo(p).   Let E be the expected number of tries.", INK, 44),
        ("Try once. With probability p we are done: that cost 1 try.", INK, 44),
        ("With probability (1 - p) we failed, and we are back at the start (no memory).", INK, 44),
        ("      E = 1 + (1 - p) E", ORANGE, 52),
        ("      E - (1 - p) E = 1     so     p E = 1     so     E = 1 / p", GREEN, 52),
        ("Die: p = 1/6, E = 6 tries.   Fair coin: p = 1/2, E = 2.   WiFi: p = 0.8, E = 1.25.", PURPLE, 42)]),
      "Why is the expected number of tries one over p? Here is a short argument you can redo on paper. Let E be the expected number of tries. You try once, and that costs one try. "
      "With probability p you are done. With probability one minus p you failed, and you are back at the start, because the past does not matter, so you expect E more tries. "
      "So E equals one plus one minus p times E. Move terms: p times E equals one, so E equals one over p. "
      "A die: one over one sixth is six tries. A coin: two tries. And our WiFi frame with success chance point eight: one point two five tries. Important for the exam: this one over p result is used in almost every ALOHA and Stop-and-Wait question.",
      exam="E = 1/p tries; failures = 1/p - 1"),
    S(calc("Tries versus failures: do not mix them up", [
        ("Expected number of TRIES (including the one that works):   1 / p", ORANGE, 48),
        ("Expected number of FAILURES before the success:           1 / p - 1  =  (1 - p) / p", ORANGE, 48),
        ("Frame success p = 0.25:   4 tries on average,   3 failures on average.", INK, 44),
        ("Frame success p = 0.8:   1.25 tries,   0.25 failures.", INK, 44),
        ("Each failure usually costs time (a timeout, a wasted slot),", GREY, 42),
        ("so exam answers are:  expected time = (1/p - 1) x (time of a failure)  +  (time of the success).", GREEN, 42)],
        note="Exam pattern (Stop-and-Wait, ALOHA): 2017 B Q2, 2019 A Q2, 2020 B Q2, 2023 B Q2, 2025 A Q2, 2025 B Q2."),
      "An important detail that costs students points. The expected number of tries, including the successful one, is one over p. But the expected number of failures before the success is one over p minus one. "
      "With a success chance of point two five, that is four tries on average and three failures. With point eight, one point two five tries and point two five failures. "
      "Why does this matter? Because failures usually cost time, like a timeout or a wasted slot, and the success costs different time. "
      "Important for the exam: the expected time equals one over p minus one, times the time of a failure, plus the time of the success. You will see this in many Stop-and-Wait questions."),
]
SCENES += pause_question(
    "A WiFi frame is delivered with probability 0.25 each time it is sent, independently. On average, how many tries and how many failures?",
    ["4 tries, 3 failures", "4 tries, 4 failures", "3 tries, 4 failures", "0.25 tries, 0.75 failures"], 0,
    "Tries = 1/p = 4. Failures = tries - 1 = 3. (Like the Stop-and-Wait exam questions.)",
    "Pause and think. A WiFi frame is delivered with probability point two five each time it is sent, independently. On average, how many tries are needed, and how many failures happen before the success?",
    "The answer is A. Tries equal one over point two five, which is four. Failures are one less, three. "
    "A frequent mistake is to say four failures. The last try is the success, so it is not a failure.")
SCENES += [
    S(custom("Exactly one node sends: n p (1-p)^(n-1)", p_slots),
      "Here is the second formula to master, and it is the heart of the next video. Several nodes share a channel. In one time slot, each of n nodes sends with probability p, independently. "
      "What is the chance that exactly one node sends? If it is node one: node one sends, with probability p, and each of the other n minus one stays quiet, with probability one minus p. But any of the n nodes could be that one, so multiply by n. "
      "With three nodes and p equal to one third: three times one third times two thirds squared, which is four ninths. That is point four four four. This is a binomial probability with k equal to one. "
      "Important for the exam: the formula n p one minus p to the n minus one is the success probability in almost every ALOHA question.",
      exam="Success = n p (1-p)^(n-1): ALOHA questions in 2019B, 2020B, 2023A, 2024B"),
    S(calc("How good can n p (1-p)^(n-1) get?", [
        ("Take p = 1/n (on average, one node tries per slot). Then the success chance is (1 - 1/n)^(n-1):", INK, 40),
        ("     n = 2:   0.500        n = 3:   0.444        n = 4:   0.422  (= 27/64)", ORANGE, 44),
        ("     n = 10:  0.387        n = 100: 0.370        n = 1000: 0.368", ORANGE, 44),
        ("It settles near 0.368, which is 1/e  (e = 2.718).", GREEN, 48),
        ("So with many nodes, at best about 37 percent of the slots carry one clean frame.", INK, 42),
        ("Video 5a shows WHY p = 1/n is the best choice, and uses this for ALOHA.", PURPLE, 42)]),
      "What happens when we pick p equal to one over n, meaning on average one node tries per slot? The success chance becomes one minus one over n, to the power n minus one. "
      "For two nodes that is one half. For three nodes, point four four four. For four nodes, twenty-seven sixty-fourths, point four two two. For ten nodes, point three eight seven. For a hundred, point three seven. For a thousand, point three six eight. "
      "It settles near point three six eight, which is exactly one over e. So with many nodes, at best about thirty-seven percent of the slots carry exactly one frame. Video five A proves that this p is the best choice, and uses the result for ALOHA."),
    S(calc("Poisson: counting events in a period of time", [
        ("Count how many events (packet arrivals) happen in a period. Average rate: lambda per period.", INK, 42),
        ("X ~ Pois(lambda)       P(X = k) = lambda^k e^(-lambda) / k!", ORANGE, 46),
        ("Mean E(X) = lambda.       Variance = lambda.", PURPLE, 44),
        ("Packets arrive at 2 per millisecond. In one millisecond:", INK, 42),
        ("   P(0 packets) = e^-2 = 0.135      P(1) = 2 e^-2 = 0.271      P(2) = 0.271      P(3) = 0.180", GREEN, 40),
        ("k! = 1 x 2 x 3 x ... x k.     (0! = 1)", GREY, 38),
        ("When n is large and p is tiny, Bin(n, p) is well approximated by Pois(n p).", PURPLE, 40)]),
      "The fourth distribution is Poisson. It counts how many events happen during a period of time, like packet arrivals, when the average is lambda per period. "
      "The chance of exactly k events is lambda to the k, times e to the minus lambda, divided by k factorial. Its mean is lambda, and its variance is also lambda. "
      "Suppose packets arrive at two per millisecond. In one millisecond, the chance of zero packets is e to the minus two, point one three five. One packet, point two seven one. Two packets, also point two seven one. Three packets, point one eight. "
      "Also, when n is big and p is tiny, the binomial is well approximated by a Poisson with lambda equal to n times p."),
    S(slide_image(L2, 63, "The lecture's table: Bernoulli, Binomial, Geometric, Poisson, with mean and variance.", "The lecture's table of discrete distributions"),
      "Here is the table from the lecture, slide sixty-three. Look at the rows: what each distribution counts, its notation, its mean and its variance. "
      "Bernoulli is one try, with mean p. Binomial counts successes in n tries, with mean n p. Geometric counts tries until the first success, with mean one over p and variance one minus p over p squared. And Poisson counts events in a period, with mean lambda. "
      "For the exam, the ones you will use constantly are the geometric mean and the binomial probability."),
]

# ===== Lecture's three examples
SCENES += [
    S(custom("Example III: a message over a chain of n links (slides 64-67)", p_chain("n", 0)),
      "Back to the lecture's examples. Example one, the fifty components, and example two, good and bad packets, we already did. Example three is the most useful. "
      "Node S sends a message to node D over a chain of n links, with n minus one nodes in between. Each link fails with probability p, independently. At time zero, S sends the message. "
      "Question one: what is the probability that D gets the message?", chapter="Examples"),
    S(custom("Example III, question 1: probability that D gets it", p_chain("n", 1)),
      "D gets the message only if no link fails. One link succeeds with probability one minus p. All n links must succeed, and they are independent, so we multiply: one minus p, to the power n. "
      "Let's put numbers in: p equals point one, so each link works ninety percent of the time. With five links: point nine to the fifth is point five nine zero. "
      "With twenty links: point nine to the twentieth is only point one two two. With fifty links, point zero zero five. Long chains deliver almost nothing in one go. Important for the exam: the success probability of a path is the product over its links.",
      exam="Chain of links: (1-p)^n"),
    S(calc("Example III, question 2: expected number of sends", [
        ("If the message does not reach D, S sends it again, until success.", INK, 42),
        ("X = number of sends.  Each send succeeds with probability (1 - p)^n,  so X ~ Geo((1 - p)^n).", ORANGE, 44),
        ("E(X) = 1 / (1 - p)^n", GREEN, 52),
        ("p = 0.1:   5 links:  1 / 0.590 = 1.69 sends", INK, 44),
        ("                  20 links:  1 / 0.122 = 8.2 sends", INK, 44),
        ("                  50 links:  1 / 0.005 = 194 sends!", RED, 44)],
        note="The more links, the worse it grows, and every send also wastes link capacity."),
      "Question two: if the message does not reach D, S sends it again until success. How many sends on average? Each attempt succeeds with probability one minus p, to the n. That is a geometric distribution, so the expected number of sends is one over, one minus p to the n. "
      "With p equal to point one: five links need on average one point six nine sends. Twenty links need eight point two. Fifty links need a hundred and ninety-four sends. "
      "The expected effort explodes as the path gets longer, because a single failure anywhere sends us back to the start."),
    S(calc("Example III, questions 3 and 4: retry on every hop", [
        ("New mechanism: every node keeps sending the message to its next hop until it gets there.", INK, 42),
        ("(In the lecture's version, the very first node S sends only once. Slide 28 and lecture slide 67 are built that way.)", GREY, 36),
        ("Q3: probability D gets it = probability the first hop works = 1 - p.   The other hops always succeed in the end.", INK, 40),
        ("Q4: one node sends X ~ Geo(1 - p) times, so  E(X) = 1 / (1 - p).", ORANGE, 44),
        ("p = 0.1:  1 / 0.9 = 1.11 sends per node.", GREEN, 44),
        ("If EVERY node (also the first) retries, delivery becomes certain and, by linearity, the total is n / (1 - p).  50 hops: 55.6 sends, not 194.", PURPLE, 38)]),
      "Now a better mechanism: every node keeps sending the message to its next hop until it gets there. In the lecture's version, the first node sends only once. That is a slightly odd choice, made so that question three has a clean answer. "
      "Question three: what is the chance D gets the message? Every later hop eventually succeeds, so it is just the chance that the first hop works, one minus p. "
      "Question four: how many times does a single node send? It is geometric with success chance one minus p, so the expected number is one over one minus p. With p of point one, that is one point one one. "
      "If the first node also retried, the message would be delivered for sure, and linearity of expectation says the total number of sends is n over one minus p. For fifty hops, that is fifty-five point six sends, instead of a hundred and ninety-four whole-path attempts. This is why networks recover errors hop by hop."),
]
SCENES += pause_question(
    "A message crosses 3 links in a row. Each link fails with probability 0.2, independently. S resends the whole message until it arrives. How many sends on average?",
    ["1.25", "About 1.95", "3.75", "5"], 1,
    "P(arrive) = 0.8^3 = 0.512, so E = 1 / 0.512 = 1.95. (Option 3.75 would be 3 links each with 1/0.8, the hop-by-hop total.)",
    "Pause and think. A message crosses three links in a row. Each link fails with probability point two, independently. S resends the whole message until it arrives. On average, how many sends are needed?",
    "The answer is B, about one point nine five. All three links must work: point eight cubed is point five one two. Then the expected number of sends is one over point five one two, which is about one point nine five. "
    "Option C, three point seven five, is the hop-by-hop total, where each of the three links needs one over point eight sends.")

# ===== Continuous, memorylessness, Poisson process
SCENES += [
    S(custom("Continuous random variables: areas under a curve", p_density("uni")),
      "From the recitation, one more family: continuous random variables. Think of waiting for a bus. The wait could be any real number, so there are infinitely many values, and the chance of exactly three point zero zero zero minutes is zero. "
      "So instead we ask for the chance of a range, and it equals the area under a curve called the density. The total area under the curve is one. "
      "The mean is the integral of x times the density, and the variance is the integral of the squared distance from the mean times the density. "
      "The simplest is the uniform distribution: every value in a range is equally likely. Uniform between zero and ten: the chance of landing between two and five is three tenths. The mean is in the middle, five, and the variance is b minus a, squared, over twelve.",
      chapter="Poisson process"),
    S(custom("The exponential distribution: the waiting time", p_density("exp")),
      "The one you need in networking is the exponential distribution, with a rate lambda. It models the waiting time until the next arrival. Short waits are likely and long waits are rare. "
      "The chance of waiting longer than t is e to the minus lambda t, and the mean wait is one over lambda. "
      "With two arrivals per minute, the mean wait is half a minute, and the chance of waiting more than a whole minute is e to the minus two, about point one three five. "
      "The variance is one over lambda squared. "
      "The recitation also lists the Gaussian, or normal, distribution: the famous bell curve around a mean mu. Its variance is sigma squared, where sigma is the standard deviation. Careful: the slide's table writes just sigma as the variance, which is a typo. We will not use the Gaussian in this course."),
    S(calc("Memorylessness: the past does not matter", [
        ("Some random variables forget the past:   P(X > s + t  |  X > t) = P(X > s)", ORANGE, 46),
        ("The geometric and the exponential distributions have this property.", INK, 44),
        ("Die until a six: you already failed 5 times. Expected further tries? Still 6.", INK, 42),
        ("Exponential, rate 2 per minute: P(wait > 1 min) = e^-2 = 0.135.", INK, 42),
        ("Already waited half a minute with no arrival? P(wait > 1.5 total | > 0.5) = e^-2 = 0.135. The same.", GREEN, 40),
        ("Slide 31: the wait for a new customer after the 9th has arrived is distributed like the wait for the 1st.", INK, 38),
        ("It is also why E = 1 + (1 - p) E worked: after a failure we are back at the start.", PURPLE, 40)]),
      "Memorylessness. A random variable is memoryless if, having already waited t, the chance of waiting s more is the same as if you had just started. In symbols: the probability that X is bigger than s plus t, given that X is bigger than t, equals the probability that X is bigger than s. "
      "The geometric and the exponential distributions are memoryless. Roll a die until you get a six, and suppose you already failed five times. The expected number of further rolls is still six. The die does not remember. "
      "With the exponential: after waiting half a minute with no arrival, the chance of waiting a whole extra minute is still e to the minus two. The recitation's version: the time until a new customer arrives after the ninth customer has the same distribution as the time until the first one. This is the idea behind our one plus one minus p times E argument."),
    S(custom("Stochastic process: arrivals over time", p_epochs(1)),
      "Real networks change over time, so we model packets entering and leaving a node as a stochastic, or random, process. Suppose the times between arrivals are random variables X one, X two, and so on. "
      "Then the arrival epochs, the exact moments that packets arrive, are S one equals X one, S two equals S one plus X two, and so on. In this example, S one is at two seconds, S two at five, S three at six."),
    S(custom("Stochastic process: arrivals over time", p_epochs(3)),
      "The gaps between them are two seconds, three seconds, and one second. The counting process N of t counts how many arrivals happened up to time t. It starts at zero, never decreases, and N of t minus N of s counts the arrivals in between. "
      "Here, N of one is zero, N of three is one, N of five and a half is two, and N of six is three. Think of counting how many frisbees you have caught so far. One more fact from slide thirty-two: the total number of successes in a row of independent Bernoulli trials is binomial."),
    S(bullets("The Poisson process", [
        "A counting process with rate lambda (events per second) and three extra properties:",
        "  1. Independent increments: counts in disjoint time intervals are independent",
        "  2. Stationary increments: the count in an interval of length t is Pois(lambda t)",
        "  3. No bunching: two arrivals at the exact same instant do not happen",
        "The gaps between arrivals are independent and Exp(lambda)",
        "Bus boardings are NOT a Poisson process: people board in groups, and more at rush hour"]),
      "A Poisson process is a counting process with a rate lambda and three extra properties. One: independent increments, meaning counts in separate time intervals are independent. "
      "Two: stationary increments, meaning the number of events in an interval of length t is Poisson with parameter lambda times t, so it depends on the length of the interval and not on when it starts. "
      "Three: no bunching, so the chance of two arrivals at the same instant is negligible. A beautiful fact: the gaps between arrivals are independent and exponential with rate lambda. "
      "As a counter-example, the number of people boarding a bus is not a Poisson process: people arrive in groups, and there are more of them at rush hour."),
    S(calc("Example: exactly one packet in a period T (recitation slide 38)", [
        ("Packets are sent at rate g per second, as a Poisson process.", INK, 44),
        ("In a period of length T the number of packets is Pois(g T).", INK, 44),
        ("P(exactly 1) = (g T)^1 e^(-g T) / 1!  =  g T e^(-g T)", ORANGE, 50),
        ("Numbers: g = 2 packets per ms, T = 0.5 ms, so g T = 1:", INK, 44),
        ("      P(exactly 1) = 1 x e^-1 = 0.368", GREEN, 50),
        ("This formula is the seed of the slotted ALOHA analysis in video 5a.", PURPLE, 44)]),
      "The recitation ends with an example that points straight to the next video. Packets are sent as a Poisson process with rate g. In a period of length T, the count is Poisson with parameter g times T. "
      "So the chance that exactly one packet is sent is g T times e to the minus g T. With g equal to two packets per millisecond, and T equal to half a millisecond, g T is one, and the chance of exactly one packet is e to the minus one, about point three six eight. "
      "Exactly one packet in a slot means success, and we get the same thirty-seven percent we saw before. That is the seed of the slotted ALOHA analysis."),
]

# ===== Common mix-ups, summary
SCENES += [
    S(bullets("Common mix-ups", [
        "P(A and B) = P(A) x P(B) ONLY if independent. Otherwise use P(A | B) x P(B)",
        "P(A | B) is not P(B | A): the chance of a loss given router A is not the chance of router A given a loss",
        "Tries = 1/p but FAILURES = 1/p - 1",
        "\"At least one\" = 1 - P(none). Not the sum of the chances",
        "Success of a path = product over links (1-p)^n, not 1 - p^n",
        "Poisson and binomial are for counts; geometric is for tries until success"]),
      "Let's finish with the common mix-ups. One: multiplying probabilities is only correct for independent events. Two: do not confuse the chance of A given B with the chance of B given A. The chance of a loss through router A is not the chance that a loss came through router A. "
      "Three: tries equal one over p, failures equal one over p minus one. Four: for at least one, compute one minus the chance of none. Five: a path works only if all links work, so the chance is the quantity one minus p, raised to the power n. It is not one minus the quantity p to the power n. "
      "Six: binomial and Poisson count successes, geometric counts the tries until the first success.", chapter="Summary"),
    S(bullets("Summary", [
        "Sample space, events, probability rules: add for disjoint events, complement 1 - P",
        "Conditional P(A|B) = P(A and B)/P(B); independent means multiply",
        "Total probability and Bayes: from causes to effects, and back",
        "Expected value E(X) = sum of x P(X = x); linearity always works",
        "Geometric Geo(p): tries until first success, E = 1/p.  Binomial: E = np",
        "Exactly one of n nodes sends: n p (1-p)^(n-1), about 37 percent at p = 1/n",
        "Exponential waiting time, memoryless; Poisson process; P(exactly 1 in T) = gT e^(-gT)"]),
      "Let's summarize. A sample space lists outcomes, events are groups of them, and disjoint events add. Conditional probability shrinks the world, and independent events multiply. "
      "Total probability and Bayes help us go from causes to effects and back. Expected value is the long-run average, and linearity always works. "
      "The geometric distribution counts tries until the first success, with mean one over p. The chance of exactly one of n nodes sending is n p one minus p to the n minus one, about thirty-seven percent at p equals one over n. "
      "And continuous waiting times are exponential, and memoryless, while a Poisson process counts arrivals. You will use all of these in video five A, and again in part two, video five B."),
    S(bullets("Answer from memory before video 5a", [
        "1. A frame arrives with probability 0.4. Expected number of tries? Expected number of failures?",
        "2. Four nodes each send with probability 1/4. Chance that exactly one sends?",
        "3. Two routers: write the formula for the chance a lost packet came from router A (Bayes).",
        "Then try the questions under this video on the course website."]),
      "Before you start video five A, close your notes and answer these three questions from memory. First, a frame arrives with probability point four: how many tries on average, and how many failures? "
      "Second, four nodes each send with probability one quarter: what is the chance that exactly one sends? Third, write the Bayes formula for the chance that a lost packet came from router A. "
      "Then try the understanding questions under this video on the course website. In video five A we put these tools to work on TDMA, FDMA and ALOHA, the first protocols that decide who may use a shared wire. Part two, video five B, then covers CSMA, Ethernet and WiFi. See you there."),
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
    {"q": "A fair die is rolled. P(result is 5 or 6, or the result is even)?",
     "options": ["5/6", "2/3", "1/2", "1/3"], "answer": 1,
     "explain": "Outcomes {2, 4, 5, 6} = 4 out of 6 = 2/3. The events overlap in 6, so you cannot add 2/6 + 3/6."},
    {"q": "A and B are independent events with P(A) = 0.5 and P(B) = 0.2. What is P(A and B)?",
     "options": ["0.7", "0.1", "0.2", "0.25"], "answer": 1,
     "explain": "Independent events multiply: 0.5 x 0.2 = 0.1."},
    {"q": "Route through 4 independent links, each fails with probability 0.1. What is the probability the message arrives (no link fails)?",
     "options": ["0.9", "0.6561", "0.4", "0.0001"], "answer": 1,
     "explain": "(1 - 0.1)^4 = 0.9^4 = 0.6561. All links must work.", "exam": True},
    {"q": "A frame is delivered with probability 0.2 on each attempt. What is the expected number of attempts (including the successful one)?",
     "options": ["0.2", "4", "5", "10"], "answer": 2,
     "explain": "Geometric: E = 1/p = 1/0.2 = 5. (Like the expected-attempts items 2019 Moed B Q2.2 and 2023 Moed A Q2b.)", "exam": True},
    {"q": "Same frame as before (success 0.2 per attempt). What is the expected number of FAILURES before the success?",
     "options": ["4", "5", "0.8", "1"], "answer": 0,
     "explain": "Failures = tries - 1 = 5 - 1 = 4 = (1 - p)/p.", "exam": True},
    {"q": "Three nodes each transmit in a slot with probability 1/3, independently. What is the probability that exactly one transmits?",
     "options": ["1/3", "4/9", "8/27", "2/3"], "answer": 1,
     "explain": "n p (1-p)^(n-1) = 3 x (1/3) x (2/3)^2 = 4/9. (The slotted-ALOHA success probability, used in ALOHA questions such as 2019 Moed B Q2, 2023 Moed A Q2 and 2024 Moed B Q2.)", "exam": True},
    {"q": "Link A carries 60% of the packets and loses 5%. Link B carries 40% and loses 10%. A packet was lost. What is the probability it used link A?",
     "options": ["0.60", "3/7", "0.03", "0.5"], "answer": 1,
     "explain": "P(A | lost) = 0.6 x 0.05 / (0.6 x 0.05 + 0.4 x 0.1) = 0.03 / 0.07 = 3/7. (Bayes, like 2025 Moed A Q2 item 3 and 2025 Moed B Q2 item 4.)", "exam": True},
    {"q": "Which expected value is correct for X ~ Bin(10, 0.9), the number of frames that arrive out of 10?",
     "options": ["0.9", "1/0.9", "9", "10"], "answer": 2,
     "explain": "The binomial mean is n p = 10 x 0.9 = 9."},
    {"q": "What does 'memoryless' mean for the exponential distribution?",
     "options": ["It never takes the same value twice", "Having already waited t, the chance of waiting s more is the same as if you just started",
                 "Its mean is zero", "It only models discrete counts"], "answer": 1,
     "explain": "P(X > s + t | X > t) = P(X > s). The geometric distribution has the same property."},
    {"q": "Packets arrive as a Poisson process of rate 3 per second. What is the probability that exactly one packet arrives in 1/3 of a second?",
     "options": ["e^-1 = 0.368", "3 e^-3 = 0.149", "1/3", "0.5"], "answer": 0,
     "explain": "g T = 3 x 1/3 = 1, and P(exactly 1) = g T e^(-g T) = 1 x e^-1 = 0.368."},
    {"q": "Explain in your own words why the expected number of tries until a success with probability p is 1/p. Give one example.",
     "open": True,
     "explain": "Let E be the expected number of tries. One try is always made; with probability p we stop, with probability 1-p we are back at the start (no memory), so E = 1 + (1-p)E, which gives E = 1/p. Example: a die until a six needs 1/(1/6) = 6 rolls on average."},
    {"q": "A message crosses n links, each failing with probability p independently. Give (a) the probability it arrives; (b) the expected number of end-to-end sends until it arrives; (c) why retrying on every hop is cheaper.",
     "open": True,
     "explain": "(a) (1-p)^n. (b) Geometric with success (1-p)^n, so 1/(1-p)^n. (c) With hop-by-hop retries each link needs on average 1/(1-p) sends, so the total grows only linearly, n/(1-p), instead of exponentially in n."},
]

EXAM_FOCUS = [
    "Geometric distribution: expected tries = 1/p and expected failures = 1/p - 1. It sits inside almost every ALOHA and Stop-and-Wait question.",
    "Success probability of exactly one of n senders: n p (1-p)^(n-1), and the product rule for independent links ((1-p)^n for a path).",
    "Bayes and total probability: P(case | failure) = P(failure | case) P(case) / P(failure).",
    "Expected time = (1/p - 1) x (time of a failure) + (time of the success).",
]

EXAM_PRACTICE = [
    "2019 Moed B, Question 2 items 1-2: success probability and expected attempts (exam/67594_2019_1_2_1.pdf; no official solution in the folder).",
    "2020 Moed B, Question 2 item 2 (b, c): path success probability averaged over two routes, expected number of sends and expected time (exam/67594_2020_1_2_1.pdf; no official solution in the folder).",
    "2023 Moed A, Question 2 (a)-(c): ALOHA success probability and expected attempts 1/P (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf.",
    "2017 Moed B, Question 2 Part A (A2-A3) and Part B (B2): success probability and expected wasted time, path success probability (exam/67594_2017_1_2_1.pdf).",
    "2025 Moed A, Question 2 item 1 (expected failures 1/(1-p) - 1) and item 3 (Bayes with two methods) (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf.",
    "2025 Moed B, Question 2 items 3-5: success with two rates, Bayes P(R/2 | failure), expected waste (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf.",
]

CHEATSHEET = [
    "P(not A) = 1 - P(A).  Disjoint: P(A or B) = P(A) + P(B).  In general P(A or B) <= P(A) + P(B).",
    "P(A | B) = P(A and B) / P(B).  Independent: P(A and B) = P(A) P(B).",
    "Total probability: P(A) = sum of P(A | Bi) P(Bi).  Bayes: P(Bi | A) = P(A | Bi) P(Bi) / P(A).",
    "E(X) = sum of x P(X = x).  E(aX + bY) = a E(X) + b E(Y), always.  Var = E[X^2] - E[X]^2.",
    "Bernoulli(p): E = p.  Binomial(n, p): E = np, P(k) = C(n,k) p^k (1-p)^(n-k).",
    "Geometric(p): P(k) = (1-p)^(k-1) p.  Expected tries = 1/p.  Expected failures = 1/p - 1.",
    "Exactly one of n senders (each with prob p): n p (1-p)^(n-1).  At p = 1/n and large n: about 1/e = 0.368.",
    "Path of n links, each failing w.p. p: success (1-p)^n, expected end-to-end sends 1/(1-p)^n; hop-by-hop: n/(1-p) in total.",
    "Poisson(lambda): P(k) = lambda^k e^-lambda / k!, E = Var = lambda.  Exactly one in period T: gT e^(-gT).",
    "Exponential(lambda): E = 1/lambda, P(X > t) = e^(-lambda t).  Geometric and exponential are memoryless.",
]
