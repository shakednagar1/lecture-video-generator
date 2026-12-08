from engine import *
from PIL import Image, ImageDraw
import math, re

L2 = "lectures/2 layers+broadcast.pptx.pdf"

VIDEO = {
    "id": "v05b-sharing-one-wire-part-2",
    "number": 5.5,
    "label": "5b",
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Sharing one wire, part 2: CSMA/CD, Ethernet and WiFi",
    "subtitle": "Part 2 of 2: listen before you talk (CSMA), detect collisions (CSMA/CD), Ethernet and its backoff, MAC addresses, WiFi (CSMA/CA, hidden terminal, RTS/CTS)",
    "source": "Lecture 2, slides 76-103 + Recitation 4 slides 1-32",
    "recitation": "Recitations/Recitation 4.pdf slides 1-32 (CSMA/CD); numbers also from Recitations/Week 7 Recap.pdf and exercises/ex1 (3).pdf Q4",
}

# ---------------- helpers (local copies, nothing imported from other scripts) ----------------
def calc(title, lines, upto=None, note=None, y0=230, gap=None):
    def p(d, im):
        y = y0
        n = len(lines) if upto is None else upto
        for i, (t, c, s) in enumerate(lines[:n]):
            active = upto is not None and i == n - 1
            col = c if (upto is None or active or c != INK) else GREY
            y = text_block(d, (110, y), t, s, col, bold=active or c in (ORANGE, GREEN, PINK), maxw=1700) + (gap if gap is not None else 22)
        if note:
            box(d, (100, 880, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=34)
    return custom(title, p)

def table(d, x, y, colw, rows, size=34, rowh=None, head=PURPLE, colors=None):
    rowh = rowh or int(size * 1.9)
    hts = rowh if isinstance(rowh, list) else [rowh] * len(rows)
    for r, row in enumerate(rows):
        xx = x
        for c, cell in enumerate(row):
            col = head if r == 0 else (colors[c] if colors else INK)
            text_block(d, (xx + 12, y + 6), str(cell), size, col, bold=(r == 0), maxw=colw[c] - 24, spacing=1.15)
            xx += colw[c]
        y += hts[r]
        d.line([(x, y - 4), (x + sum(colw), y - 4)], fill=(51, 65, 85), width=2)
    return y

def small_bullets(title, items, size=40):
    def f(ctx):
        im, d = base(ctx, title)
        y = 190
        for it in items:
            d.ellipse([100, y + size * 0.45, 116, y + size * 0.45 + 16], fill=PURPLE)
            y = text_block(d, (140, y), it, size, INK, maxw=W - 300) + 16
        return im
    return f

def star(d, cx, cy, r, color=RED):
    pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.5
        a = math.pi * i / 8
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)

# ---------------- diagrams ----------------
def p_spacetime(step):
    """Week 7 CSMA example: propagation 8 us, A starts at 0, B senses idle at 5 us."""
    def p(d, im):
        xA, xB = 420, 1300
        y = lambda t: 260 + t * 46
        for x, n in ((xA, "A"), (xB, "B")):
            box(d, (x - 50, 190, x + 50, 245), n, fill=PALE_PU, outline=PURPLE, size=36, bold=True)
            d.line([(x, 245), (x, 900)], fill=DIM, width=3)
        center_text(d, 870, 215, "space: the cable from A to B", 28, GREY)
        text_block(d, (80, 420), "time runs downward", 28, GREY, True, maxw=300)
        # A
        d.line([(xA, y(0)), (xA, y(13))], fill=TEAL, width=14)
        d.line([(xA, y(0)), (xB, y(8))], fill=TEAL, width=5)
        text_block(d, (80, 262), "t = 0: A starts sending", 30, TEAL, True, maxw=300)
        text_block(d, (xB + 60, y(8) - 20), "t = 8 us: A's first bit reaches B", 28, TEAL, maxw=500)
        if step >= 2:
            d.line([(xB, y(5)), (xB, y(13))], fill=ORANGE, width=14)
            d.line([(xB, y(5)), (xA, y(13))], fill=ORANGE, width=5)
            text_block(d, (xB + 60, y(5) - 55), "t = 5 us: B senses idle (A's bit not here yet) and starts", 28, ORANGE, True, maxw=520)
        if step >= 3:
            xc = xA + (xB - xA) * 6.5 / 8
            star(d, xc, y(6.5), 38)
            d.line([(xc - 20, y(6.5) + 30), (900, 690)], fill=RED, width=3)
            text_block(d, (830, 695), "t = 6.5 us: the signals cross: COLLISION", 30, RED, True, maxw=420)
            text_block(d, (80, y(13) - 40), "t = 13 us: B's first bit finally reaches A", 28, ORANGE, maxw=330)
    return p

def p_minframe(step):
    """CSMA/CD detection time. P = Tprop. A starts at 0, B starts just before P."""
    def p(d, im):
        xA, xB = 420, 1380
        y = lambda t: 250 + t * 300
        for x, n in ((xA, "A"), (xB, "B")):
            box(d, (x - 50, 185, x + 50, 240), n, fill=PALE_PU, outline=PURPLE, size=36, bold=True)
            d.line([(x, 240), (x, 900)], fill=DIM, width=3)
        for t, lab in ((0, "t = 0"), (1, "t = Tprop"), (2, "t = 2 Tprop")):
            center_text(d, 215, y(t), lab, 30, GREY)
            d.line([(300, y(t)), (xA - 30, y(t))], fill=DIM, width=2)
        if step >= 1:
            d.line([(xA, y(0)), (xA, y(2.3 if step != 4 else 1.4))], fill=(GREEN if step != 4 else RED), width=16)
            d.line([(xA, y(0)), (xB, y(1))], fill=TEAL, width=5)
            text_block(d, (xB + 60, y(1) - 20), "A's first bit reaches B at t = Tprop", 28, TEAL, maxw=440)
        if step >= 2:
            d.line([(xB, y(0.9)), (xB, y(1.9))], fill=ORANGE, width=16)
            d.line([(xB, y(0.9)), (xA, y(1.9))], fill=ORANGE, width=5)
            xc = xA + (xB - xA) * 0.95 / 1.0
            star(d, xc, y(0.95), 34)
            text_block(d, (xB + 60, y(0.9) - 110), "B starts just BEFORE A's bit arrives (sees idle). Clash right next to B.", 28, ORANGE, True, maxw=440)
        if step >= 3:
            circle(d, (xA, y(1.9)), 22, fill=PALE_RE, outline=RED, width=5)
            text_block(d, (xA + 70, y(1.9) + 20), "A hears the clash at about 2 Tprop", 30, RED, True, maxw=620)
        if step == 3:
            text_block(d, (xA + 70, y(2.3) - 10), "A must still be sending now (green bar)", 30, GREEN, True, maxw=700)
        if step == 4:
            text_block(d, (xA + 70, 895), "A stopped at the bottom of the red bar. It thinks all went well, but the frame was destroyed.", 28, RED, True, maxw=1000)
    return p

def p_persist(d, im):
    cols = [(100, 440), (560, 520), (1100, 560), (1680, 150)]
    heads = ["Approach", "Channel FREE: ", "Channel BUSY:", ""]
    rows = [
        ("1-persistent", PALE_RE, RED, "Send at once", "Keep listening; the moment it turns idle, send immediately", "Two waiting nodes ALWAYS collide. High collisions on a loaded channel"),
        ("non-persistent", PALE_TE, TEAL, "Send at once", "Do not keep listening. Back off a random time, then try again", "Fewer collisions, but wastes time: low utilisation when load is low"),
        ("p-persistent", PALE_OR, ORANGE, "Send with probability p", "Wait until idle, then send with probability p (else wait one slot and re-check)", "A compromise between the two"),
    ]
    center_text(d, 330, 210, "Approach", 34, PURPLE, True)
    center_text(d, 800, 210, "Channel free?", 34, PURPLE, True)
    center_text(d, 1380, 210, "Channel occupied?", 34, PURPLE, True)
    center_text(d, 1760, 210, "", 30, PURPLE)
    y = 260
    for name, fill, oc, free, busy, intu in rows:
        box(d, (100, y, 560, y + 230), "", fill=fill, outline=oc)
        center_text(d, 330, y + 75, name, 40, oc, True)
        text_block(d, (130, y + 130), intu, 26, INK, maxw=410, spacing=1.15)
        box(d, (580, y, 1000, y + 230), free, fill=CARD, outline=(51, 65, 85), size=34)
        box(d, (1020, y, 1800, y + 230), busy, fill=CARD, outline=(51, 65, 85), size=34)
        y += 255

def p_states(d, im):
    """Recitation slide 18: frame / contention interval / frame / idle / frame."""
    y0 = 520
    x = 120
    def frame(x, w=300):
        box(d, (x, y0, x + w, y0 + 100), "Frame", fill=PALE_TE, outline=TEAL, size=34)
        return x + w + 10
    x = frame(x)
    cx0 = x
    for i in range(4):
        d.rectangle([x, y0, x + 46, y0 + 100], fill=RED)
        x += 62
    d.line([(cx0, y0 + 140), (x - 16, y0 + 140)], fill=RED, width=5)
    center_text(d, (cx0 + x) / 2, y0 + 185, "contention interval:\nslots of 2 Tprop", 30, RED)
    x = frame(x + 10)
    ix0 = x + 10
    x += 330
    d.line([(ix0, y0 + 50), (x - 20, y0 + 50)], fill=DIM, width=4)
    center_text(d, (ix0 + x) / 2, y0 + 105, "idle", 34, GREY)
    x = frame(x)
    text_block(d, (110, 220), "Three possible states of a CSMA/CD channel (Recitation 4, slides 17-18):", 40, INK, maxw=1700)
    text_block(d, (110, 330), "Idle (nobody sends)   |   Transmitting (one node got through, frame carries useful data)   |   Contention (two or more started within Tprop of each other; they find out after at most 2 Tprop)", 32, GREY, maxw=1700)
    text_block(d, (110, 800), "Goodput = useful frame time divided by ALL time, including contention slots and idle slots.", 40, ORANGE, True, maxw=1700)

def p_eta_curve(d, im):
    x0, y0, w, h = 250, 860, 1100, 520
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - h)], fill=GREY, width=3)
    for v in (0, 0.2, 0.4, 0.6, 0.8, 1.0):
        center_text(d, x0 + w * v, y0 + 34, str(v), 28, INK)
        center_text(d, x0 - 50, y0 - h * v, str(v), 28, INK)
    center_text(d, x0 + w / 2, y0 + 80, "a = PROP / TRANSP  (propagation time over frame time)", 30, GREY)
    center_text(d, x0 + 40, y0 - h - 40, "goodput", 30, GREY)
    for k, c in ((3, ORANGE), (3.44, GREEN), (5, PINK)):
        pts = [(x0 + w * i / 100, y0 - h / (1 + k * i / 100)) for i in range(0, 101)]
        d.line(pts, fill=c, width=6)
    text_block(d, (1420, 300), "Slide 88 model: 1/(1+3a)", 34, ORANGE, True, maxw=460)
    text_block(d, (1420, 380), "Exact A = e-1: 1/(1+3.44a)", 34, GREEN, True, maxw=460)
    text_block(d, (1420, 490), "Simulation (slides 88, 98): 1/(1+5a)", 34, PINK, True, maxw=460)
    text_block(d, (1420, 640), "At a = 0.1: 77%, 74%, 67%.", 34, INK, maxw=460)
    text_block(d, (1420, 740), "Small a is the goal: short cable, long frames.", 34, GREY, maxw=460)

def p_backoff(upto):
    def p(d, im):
        text_block(d, (110, 190), "After the m-th collision of the same frame, choose K at random from {0, ..., 2^m - 1}, wait K x 512 bit times.", 36, INK, maxw=1700)
        y = 330
        for m in range(1, 5):
            if m > upto: break
            n = 2 ** m
            center_text(d, 230, y + 30, f"collision {m}", 34, PURPLE, True)
            for j in range(n):
                xx = 440 + j * 46
                d.rectangle([xx, y, xx + 42, y + 60], fill=(PALE_PU if m < upto or upto == 5 else PALE_OR), outline=PURPLE if m < upto else ORANGE, width=2)
                center_text(d, xx + 21, y + 30, str(j), 22, INK)
            text_block(d, (1220, y + 5), f"{n} choices, P(two pick the same) = 1/{n}", 30, INK, maxw=600)
            y += 110
        if upto >= 5:
            center_text(d, 230, y + 30, "collision 10", 34, PURPLE, True)
            box(d, (440, y, 1160, y + 70), "K in {0, 1, 2, ..., 1023}", fill=PALE_OR, outline=ORANGE, size=34)
            text_block(d, (1220, y + 5), "1024 choices. Longest wait: 1023 x 512 bit times = 52 ms at 10 Mbps", 30, ORANGE, True, maxw=600)
    return p

def p_hidden(step):
    def p(d, im):
        yc = 540
        pts = {"A": 520, "B": 960, "C": 1400}
        d.ellipse([520 - 500, yc - 290, 520 + 500, yc + 290], outline=TEAL, width=4)
        d.ellipse([1400 - 500, yc - 290, 1400 + 500, yc + 290], outline=ORANGE, width=4)
        text_block(d, (110, 330), "A's radio range", 30, TEAL, maxw=400)
        text_block(d, (1500, 330), "C's radio range", 30, ORANGE, maxw=400)
        for n, x in pts.items():
            lab = {"A": "A", "B": "B (access point)", "C": "C"}[n]
            box(d, (x - 110, yc - 50, x + 110, yc + 50), lab, fill=PALE_PU, outline=PURPLE, size=30 if n == "B" else 40, bold=True)
        if step == 1:
            text_block(d, (110, 880), "A and C can both reach B. But A and C are too far apart (or a mountain is between them): they cannot hear each other. They are HIDDEN from each other.", 36, INK, maxw=1700)
        if step >= 2:
            arrow(d, (640, yc - 15), (850, yc - 15), TEAL, 8, label="A sends to B", label_size=30, label_offset=(0, -40))
            arrow(d, (1280, yc + 15), (1070, yc + 15), ORANGE, 8, label="C sends to B", label_size=30, label_offset=(0, 45))
            star(d, 960, yc - 100, 55)
            center_text(d, 960, yc - 175, "COLLISION at B", 36, RED, True)
            text_block(d, (110, 880), "C listens, hears nothing from A, thinks the channel is idle, and sends. Neither A nor C can detect the clash: it happens at B.", 36, RED, True, maxw=1700)
    return p

def p_csmaca(d, im):
    xs, xr = 260, 760
    d.line([(xs, 250), (xs, 940)], fill=DIM, width=3); d.line([(xr, 250), (xr, 940)], fill=DIM, width=3)
    center_text(d, xs, 215, "sender", 34, PURPLE, True); center_text(d, xr, 215, "receiver", 34, PURPLE, True)
    d.rectangle([xs - 18, 300, xs + 18, 400], fill=PALE_OR, outline=ORANGE, width=3)
    center_text(d, xs - 120, 350, "wait\nDIFS", 30, ORANGE, True)
    d.polygon([(xs, 400), (xr, 520), (xr, 620), (xs, 500)], fill=(30, 64, 110), outline=CYAN)
    center_text(d, (xs + xr) / 2, 510, "DATA", 36, CYAN, True)
    d.rectangle([xr - 18, 620, xr + 18, 680], fill=PALE_OR, outline=ORANGE, width=3)
    center_text(d, xr + 110, 650, "wait SIFS", 30, ORANGE, True)
    d.polygon([(xr, 680), (xs, 780), (xs, 840), (xr, 740)], fill=(20, 70, 55), outline=GREEN)
    center_text(d, (xs + xr) / 2, 760, "ACK", 36, GREEN, True)
    text_block(d, (1000, 200), "Sender", 36, PURPLE, True)
    text_block(d, (1000, 250), "1. Channel idle for DIFS: send the whole frame (no collision detection).", 30, INK, maxw=820)
    text_block(d, (1000, 360), "2. Channel busy: pick a random backoff. The timer counts down only while the channel is idle. At zero: send.", 30, INK, maxw=820)
    text_block(d, (1000, 500), "3. No ACK came back? Assume a collision: double the backoff range and repeat step 2.", 30, INK, maxw=820)
    text_block(d, (1000, 640), "Receiver", 36, PURPLE, True)
    text_block(d, (1000, 690), "Frame received OK: return an ACK after SIFS. (SIFS is shorter than DIFS, so the ACK gets the channel before anyone new starts.)", 30, INK, maxw=820)

def p_rts(step):
    def p(d, im):
        xA, xAP, xB = 330, 960, 1590
        for x, n in ((xA, "A"), (xAP, "AP"), (xB, "B")):
            box(d, (x - 55, 185, x + 55, 240), n, fill=PALE_PU, outline=PURPLE, size=36, bold=True)
            d.line([(x, 240), (x, 960)], fill=DIM, width=3)
        d.text((60, 260), "time", font=font(28, True), fill=GREY)
        arrow(d, (90, 300), (90, 420), GREY, 4, head=12)
        if step >= 1:
            arrow(d, (xA + 8, 300), (xAP - 8, 350), CYAN, 5, head=16, label="RTS(A)", label_size=28, label_offset=(0, -28))
            arrow(d, (xB - 8, 300), (xAP + 8, 350), ORANGE, 5, head=16, label="RTS(B)", label_size=28, label_offset=(0, -28))
            star(d, xAP, 360, 34)
            center_text(d, xAP + 250, 395, "reservation collision (short frames, small loss)", 28, RED, True, maxw=420)
        if step >= 2:
            arrow(d, (xA + 8, 470), (xAP - 8, 510), CYAN, 5, head=16, label="RTS(A) again", label_size=28, label_offset=(-10, -30))
            arrow(d, (xAP - 8, 540), (xA + 8, 590), GREEN, 5, head=16, label="CTS(A)", label_size=28, label_offset=(0, -26))
            arrow(d, (xAP + 8, 540), (xB - 8, 590), GREEN, 5, head=16, label="CTS(A)", label_size=28, label_offset=(0, -26))
        if step >= 3:
            d.rectangle([xA - 14, 620, xA + 14, 820], fill=(30, 64, 110), outline=CYAN, width=3)
            center_text(d, xA - 150, 720, "DATA(A)\nnobody else\nsends", 28, CYAN, True)
            arrow(d, (xAP - 8, 850), (xA + 8, 890), GREEN, 5, head=16, label="ACK(A)", label_size=28, label_offset=(0, -26))
            arrow(d, (xAP + 8, 850), (xB - 8, 890), GREEN, 5, head=16, label="ACK(A)", label_size=28, label_offset=(0, -26))
            d.line([(xB + 60, 600), (xB + 60, 890)], fill=PINK, width=6)
            center_text(d, xB + 60 - 140, 745, "B defers\nfor the whole\nexchange", 28, PINK, True)
    return p

def p_two_by_two(d, im):
    rows = [["Underlying protocol", "Add CSMA (listen first)", "Add CSMA/CD (listen + abort)"],
            ["Slotted ALOHA, Ttrans > 2 Tprop", "NO help: nodes sense only at slot start, always find it free", "NO help: the slot is already wasted even if the clash is detected early"],
            ["Pure ALOHA, Ttrans > 2 Tprop", "YES: a node can see a transmission already in progress", "YES: clashed frames stop early and free the channel"]]
    table(d, 90, 230, [520, 640, 620], rows, size=32, rowh=[80, 200, 200])
    text_block(d, (110, 740), "Recitation 4, Question 5. CSMA and CSMA/CD only pay off when nodes can start at ANY moment and so might walk into a busy channel.", 36, ORANGE, True, maxw=1700)

def p_compare(d, im):
    rows = [["", "Listens first?", "Detects collisions?", "Used in", "Headline"],
            ["ALOHA", "no", "no (ACK)", "(history)", "37% slotted, 18% pure"],
            ["CSMA", "yes", "no", "idea", "propagation delay still causes clashes"],
            ["CSMA/CD", "yes", "yes, aborts at once", "Ethernet (wired)", "needs Ttrans > 2 Tprop; goodput about 1/(1+3a) to 1/(1+5a)"],
            ["CSMA/CA", "yes", "NO: avoids, ACK tells", "WiFi 802.11", "random backoff, ACK, optional RTS/CTS"]]
    table(d, 90, 220, [260, 300, 380, 340, 480], rows, size=30, rowh=135, colors=[ORANGE, INK, INK, INK, INK])

# ---------------- scenes ----------------
S = Scene
SCENES = []

# ===== Welcome
SCENES += [
    S(title_card(VIDEO), "This is video five B, also called part two of sharing one wire, from the course Introduction to Communication Networks. "
      "In part one we met TDMA, FDMA and the ALOHA protocols. Today we improve on ALOHA by letting nodes listen before they talk. "
      "We will cover CSMA, then CSMA slash CD, the minimum frame size, goodput, Ethernet and its exponential backoff, MAC addresses, and finally WiFi with its hidden terminal problem and RTS and CTS.",
      chapter="Welcome", pause=1.0),
    S(bullets("Hook: why is it so polite?", [
        "Slotted ALOHA wastes 63 percent of the channel, pure ALOHA over 80 percent",
        "Humans do better: we listen, and we stop talking when someone else starts",
        "Ethernet cables do exactly that. WiFi cannot, so it does something cleverer",
        "How do these rules work, and how big must a frame be for them to work at all?"]),
      "Here is the question for this video. ALOHA wastes most of the channel. Slotted ALOHA wastes sixty-three percent at best, and pure ALOHA more than eighty percent. People do much better in a conversation: we listen first, and if two people start together, both stop. "
      "Ethernet cables follow exactly that etiquette. WiFi cannot, so it uses a cleverer trick. By the end you will be able to compute how big a frame must be for the etiquette to work at all, and how much of the channel it keeps busy."),
    S(bullets("Where we are", [
        "Layer 2, the link layer: still the question 'who may transmit, and when?'",
        "Video 5a gave us TDMA, FDMA, slotted ALOHA and pure ALOHA",
        "Running story: your laptop opens a web page. Over WiFi it shares the air. Over a cable it is a node on Ethernet",
        "Next video (6): switches, which end collisions on wired networks"]),
      "Where are we? Still at layer two, the link layer, answering the question: who may transmit, and when? Video five A, the previous part, gave us TDMA, FDMA, slotted ALOHA and pure ALOHA. "
      "In our running story, your laptop opens a web page. If it is on WiFi, it shares the air with everyone nearby. If it is on a cable, it is a node on Ethernet. "
      "The next video is about switches, which are the reason modern wired networks rarely suffer collisions."),
]

# ===== What you need first
SCENES += [
    S(bullets("What you need first (from video 5a and earlier)", [
        "Slotted ALOHA: success probability N p (1-p)^(N-1), best p = 1/N, limit 1/e = 0.37",
        "Pure ALOHA: window of two frame times, limit 1/(2e) = 0.18",
        "In ALOHA a collision wastes the WHOLE frame time, and nobody listens",
        "Goodput = fraction of time carrying useful, successful frames",
        "Expected tries until first success = 1/P (geometric). Expected failures = 1/P - 1"]),
      "Let's recap what we need. In slotted ALOHA, the chance that exactly one of N nodes sends is N times p times one minus p to the N minus one. The best p is one over N, and for many nodes the goodput tends to one over e, thirty-seven percent. Pure ALOHA has a window of two frame times and tops out at one over two e, eighteen percent. "
      "The key weakness: in ALOHA nobody listens, so a collision wastes the whole frame time. "
      "And from video four: if each try succeeds with probability P, the expected number of tries is one over P, so the expected number of failures before the success is one over P minus one. We will use that today.", chapter="Need first"),
    S(calc("Two different times: transmission and propagation", [
        ("Transmission time:   Ttrans = L / B", ORANGE, 48),
        ("      time to push all L bits of the frame onto the wire at bandwidth B bits per second", GREY, 34),
        ("Propagation time:   Tprop = d / v", ORANGE, 48),
        ("      time for one bit to travel the distance d at propagation speed v metres per second", GREY, 34),
        ("Example: 1500 bytes = 12,000 bits, B = 100 Mbps, cable 200 m, v = 2 x 10^8 m/s", INK, 38),
        ("      Ttrans = 12,000 / 100,000,000 = 120 microseconds", GREEN, 40),
        ("      Tprop = 200 / 200,000,000 = 1 microsecond", GREEN, 40)],
        note="Bandwidth B (bits per second) is NOT the same as speed v (metres per second). Mixing them up is a classic mistake."),
      "One more recap, and this one is crucial today. There are two different times. Transmission time is L over B: how long it takes to push all the bits of a frame onto the wire. Propagation time is d over v: how long one bit takes to travel along the wire. "
      "Example: a fifteen hundred byte frame is twelve thousand bits. At a hundred megabits per second, the transmission time is one hundred twenty microseconds. On a two hundred metre cable with signal speed two times ten to the eight metres per second, propagation takes just one microsecond. "
      "Bandwidth is not speed. Keep those two apart, and much of today's maths becomes easy."),
]

# ===== CSMA
SCENES += [
    S(bullets("CSMA: carrier sense multiple access (slide 76)", [
        "Listen BEFORE you transmit. 'Carrier sense' = checking whether someone else is using the channel",
        "Channel sensed idle: transmit the entire frame",
        "Channel sensed busy: defer the transmission",
        "Human analogy: do not interrupt others!"]),
      "ALOHA's problem was that nodes were deaf. CSMA, carrier sense multiple access, fixes that. Carrier sense simply means checking whether somebody else is already using the channel. "
      "The rule on slide seventy-six: if the channel is sensed idle, transmit the entire frame. If it is sensed busy, defer. The human analogy is simple: do not interrupt others. "
      "So can there still be collisions? Yes, and the reason is the most important idea in this video.", chapter="CSMA"),
    S(slide_image(L2, 77, "Collisions can still occur: propagation delay means two nodes may not hear each other's transmission.", "CSMA collisions (slide 77)"),
      "Slide seventy-seven shows it. Nodes A, B, C and D sit along a cable, and time runs downward. B starts to transmit, and its signal spreads in both directions, like a widening wedge. "
      "Node D has not heard it yet, so D senses an idle channel and starts as well. The two wedges overlap in the checkered region: a collision. "
      "The whole packet transmission time is wasted. Notice the role of distance and propagation delay: the further apart the nodes, the longer the window in which they cannot know about each other."),
    S(custom("Why listening is not enough: numbers (Week 7 Recap)", p_spacetime(1)),
      "Let's put numbers on it, using a question from the week seven recap. Two stations are at opposite ends of a link, with a one way propagation delay of eight microseconds. "
      "Station A starts sending at time zero. Its first bit travels along the cable and will arrive at B at eight microseconds."),
    S(custom("Why listening is not enough: numbers (Week 7 Recap)", p_spacetime(2)),
      "At five microseconds, B wants to send. It listens to the cable. Is it idle? Yes. A's first bit is still on its way, and has not reached B. So B honestly senses an idle channel and starts its own twenty microsecond frame."),
    S(custom("Why listening is not enough: numbers (Week 7 Recap)", p_spacetime(3)),
      "The two signals cross in the middle of the cable, at six and a half microseconds: a collision. Both stations transmitted before the other's signal could reach them. "
      "B's first bit reaches A only at thirteen microseconds, which is five plus eight. So the answers are: B sees an idle channel because A's signal has not arrived. Yes, they collide despite carrier sensing. And the first evidence of B reaches A at thirteen microseconds."),
    S(bullets("The danger window", [
        "Tprop = the LONGEST one-way propagation time between any two nodes",
        "A node can collide with others only during the first Tprop after it starts transmitting",
        "After Tprop, everyone has heard it and (with CSMA) will defer",
        "So: short cable, or long frames, means few collisions"]),
      "The recitation defines Tprop as the longest propagation time, between any two nodes. And here is the neat conclusion. A node can collide only during the first Tprop after it starts transmitting. After that, its signal has reached everybody, and everyone else will sense a busy channel and defer. "
      "So the danger window is short when the cable is short, and the frame is long compared with it."),
    S(custom("When the channel is busy (Recitation 4)", p_persist),
      "Now: what should a node do if the channel is busy? There are three standard approaches, and the recitation compares them. "
      "One-persistent: keep listening, and the moment the channel goes idle, send immediately. The analogy is a person waiting at a door who rushes in when it opens. If two people wait, they always collide. "
      "Non-persistent: do not keep listening. Back off for a random time, then look again. Fewer collisions, but time is wasted when the load is low. "
      "P-persistent: when the channel becomes idle, send with probability p, otherwise wait a slot and try again. A compromise."),
    S(calc("Calculation pattern: N nodes waiting", [
        ("N nodes were waiting while someone else transmitted. The channel just turned idle.", INK, 40),
        ("1-persistent: all N send at once.  N >= 2:  P(success) = 0.  Certain collision.", RED, 42),
        ("p-persistent: success means exactly one of the N sends:", INK, 42),
        ("          P(success) = N p (1-p)^(N-1)      (same formula as slotted ALOHA!)", ORANGE, 46),
        ("N = 4, p = 1/2:   4 x 0.5 x 0.5^3 = 0.25", INK, 42),
        ("N = 4, p = 1/4:   4 x 0.25 x 0.75^3 = 27/64 = 0.42      <- best p = 1/N", GREEN, 46),
        ("Non-persistent: each waiting node picks a random time, so the sends are spread out in time.", INK, 40)],
        note="p-persistent with p = 1/N reuses the slotted ALOHA maximum. This is the pattern behind Recitation 4's goodput analysis."),
      "The calculation pattern is one you already know. Suppose N nodes were waiting while another node transmitted, and now the channel turns idle. Under one-persistent, all N send at once. With two or more nodes, success probability is zero: a certain collision. "
      "Under p-persistent, success means exactly one node sends: N times p times one minus p to the N minus one. That is exactly the slotted ALOHA formula. With four nodes and p equal one half, it is point two five. With p equal one quarter, the best choice, it is twenty-seven over sixty-four, point four two. "
      "Non-persistent spreads the attempts out in time instead."),
]
SCENES += pause_question(
    "Two nodes are waiting for a busy channel. It turns idle. Which persistence scheme guarantees that they collide?",
    ["Non-persistent", "p-persistent with p = 1/2", "1-persistent", "None of them can collide"], 2,
    "1-persistent: both send the instant the channel is idle. Non-persistent and p-persistent use randomness, so the nodes can avoid each other.",
    "Pause and think. Two nodes are waiting for a busy channel, and it turns idle. Which persistence scheme guarantees that they collide? A: non-persistent. B: p-persistent with p equal one half. C: one-persistent. D: none of them can collide.",
    "The answer is C, one-persistent. Both nodes send the instant the channel becomes idle, so they always collide. Non-persistent and p-persistent use randomness, so there is a chance that only one of them sends.")

# ===== CSMA/CD
SCENES += [
    S(bullets("CSMA/CD: collision detection (slide 78)", [
        "Carrier sensing as in CSMA",
        "Collisions are detected within a short time",
        "Colliding transmissions are ABORTED, reducing waste",
        "Detection is easy in wired LANs: compare the signal you send with the signal you receive",
        "Detection is difficult in wireless LANs: your own transmission drowns out what you receive",
        "Human analogy: the polite conversationalist"],
        note="Purpose, one line: senders listen WHILE sending, detect a clash and stop at once, so far less time is wasted than in ALOHA."),
      "CSMA slash CD adds collision detection. The node keeps listening while it transmits. As soon as it notices a collision, it aborts, so the wasted time is short instead of a whole frame. The human analogy is the polite conversationalist: if two people start talking together, both stop. "
      "On a wire, detection is easy. The node compares the signal it sends with the signal it receives, and if they differ, someone else is also sending. On wireless, detection is difficult, because the strength of your own transmission overwhelms anything you could receive. "
      "Important for the exam: you are often asked to explain what CSMA slash CD is, and what it solves that ALOHA does not. The answer: listen while sending, abort at once on a collision, and so waste far less channel time.",
      chapter="CSMA/CD", exam="Explain CSMA/CD in 2 lines (2023A Q4.1, 2019A Q4.6c)"),
    S(slide_image(L2, 79, "Same picture, but each node stops when it detects the collision: the overlap region is much smaller.", "CSMA/CD collision detection (slide 79)"),
      "Compare slide seventy-nine with the CSMA picture. It is the same space-time diagram, but now each node stops transmitting when it detects the collision, which is labelled the collision detect or abort time. The overlapping region is much smaller, so far less channel time is lost."),
    S(bullets("The CSMA/CD protocol (slide 80)", [
        "All hosts transmit and receive on ONE channel",
        "When a host has a packet:",
        "  1. Carrier sense: check that the line is quiet before transmitting",
        "  2. Collision detection: detect a collision as soon as possible. If one is detected: stop transmitting, wait a RANDOM time, then go back to step 1",
        "  The nodes also send a JAM signal so everybody knows, and the random wait is the exponential backoff (both coming up)"]),
      "Here is the protocol of slide eighty, in two steps. Step one, carrier sense: check that the line is quiet before transmitting. Step two, collision detection: detect a collision as soon as possible. If a collision is detected, stop transmitting, wait a random time, and go back to step one. "
      "Two details are still to come: the jam signal, which tells everyone about the collision, and the exponential backoff, which decides how long the random wait is. First, one important question: how long does it take to detect a collision?"),
    S(custom("How long until a collision is detected? (slide 81)", p_minframe(1)),
      "Let's find out in the worst case. Nodes A and B are at the two ends of the cable, so the one way propagation time between them is exactly Tprop. A starts transmitting at time zero. Its first bit reaches B at time Tprop."),
    S(custom("How long until a collision is detected? (slide 81)", p_minframe(2)),
      "Now the nastiest case. B starts transmitting just before A's first bit arrives. B has seen an idle line, so it starts, at Tprop minus a tiny epsilon. The collision happens right next to B, and B detects it almost at once, at about Tprop."),
    S(custom("How long until a collision is detected? (slide 81)", p_minframe(3)),
      "But A is far away. The garbled signal has to travel all the way back to A. A will only notice the collision at about two times Tprop, again minus a tiny epsilon. "
      "And here is the catch: A can only react, abort and know it failed, if it is still transmitting at that moment. So A must still be transmitting at time two Tprop. "
      "That means the frame must take longer than two Tprop to send. A round trip, not a one-way trip."),
    S(custom("What if the frame is too short?", p_minframe(4)),
      "What if the frame is shorter? Then A finishes sending before the news of the collision returns. A believes the frame was delivered, but it was destroyed. Nobody knows, and the frame is silently lost. "
      "That is why CSMA slash CD needs a minimum frame length. Slide eighty-two puts it in one sentence: to ensure that a packet is transmitted without a collision, a host must be able to detect a collision before it finishes transmitting the packet."),
    S(calc("The minimum frame size (slide 82)", [
        ("Condition:        Ttrans  >  2 x Tprop", ORANGE, 56),
        ("Ttrans = L / B   so   L / B  >  2 Tprop", INK, 44),
        ("Minimum frame length:    Lmin = 2 x Tprop x B       (in BITS)", GREEN, 52),
        ("Tprop = distance / propagation speed,   with the distance between the two FARTHEST nodes", INK, 42),
        ("Divide by 8 to get bytes.", INK, 42),
        ("Scaling: double the bandwidth B  ->  double the minimum frame. Double the cable  ->  double it too.", PURPLE, 42)],
        note="Slide 82: 'hence we require TRANSP > 2 x PROP: there is a MINIMUM length packet for CSMA/CD networks'."),
      "So the condition is: transmission time must be larger than two times propagation time. Writing transmission time as L over B, the minimum frame length is two times Tprop times B, measured in bits. Divide by eight to get bytes. "
      "Tprop is computed from the distance between the two farthest nodes, divided by the propagation speed. Note how it scales: double the bandwidth, and the minimum frame doubles. Double the cable length, and it doubles too. "
      "Important for the exam: this formula, L min equals two Tprop times B, was Question two, part A, item one of the 2017 Moed B exam: compute the minimum frame size so that a sender can always detect a collision before it finishes sending.",
      exam="Lmin = 2*Tprop*B (2017B Q2A1; many recap variants)"),
    S(calc("Worked example 1: networks 20 km apart", [
        ("B = 10 Mbps, v = 2 x 10^8 m/s. A second CSMA/CD network is added 20 km away.", INK, 38),
        ("Q1: can 64-byte frames be used?", PURPLE, 40),
        ("  Tprop = 20 km / (2 x 10^8 m/s) = 10^-4 s = 100 us.   So 2 Tprop = 200 us.", INK, 40),
        ("  Ttrans(64 B) = 64 x 8 / 10^7 = 51.2 us   <   200 us.   NO.", RED, 40),
        ("Q2: smallest fix?  Lmin = 2 Tprop B = 200 us x 10 Mbps = 2000 bits = 250 bytes.", GREEN, 40),
        ("  (256 B gives 204.8 us, which is just enough.)", GREY, 36),
        ("Q3: B = 100 Mbps?  Ttrans is 10 times smaller, so frames must be 10 times bigger: 2500 bytes.", GREEN, 40)]),
      "Worked example one comes straight from Recitation four. A CSMA slash CD network runs at ten megabits per second, with signal speed two times ten to the eight metres per second. We add a second network twenty kilometres away. "
      "Question one: can we use sixty-four byte frames? Propagation over twenty kilometres takes one hundred microseconds, so two Tprop is two hundred microseconds. Sixty-four bytes is five hundred twelve bits, which takes only fifty-one point two microseconds. That is less than two hundred, so no: a station could finish sending before a worst case collision is heard. "
      "Question two: the smallest fix. Two Tprop times B is two hundred microseconds times ten megabits, which is two thousand bits, or two hundred fifty bytes. "
      "Question three: at a hundred megabits per second, Ttrans is ten times smaller, so we need ten times larger frames: twenty-five hundred bytes."),
    S(slide_image("Recitations/Recitation 4.pdf", 28, "5 km between neighbours. v = 6 x 10^7 m/s, B = 3 Mb/s. Smallest x?", "Worked example 2: smallest message"),
      "Worked example two is Question four of the recitation. Three stations, A, B and C, with five kilometres between neighbours. The speed is six times ten to the seven metres per second, and the bandwidth is three megabits per second. What is the smallest message A can send?"),
    S(calc("Worked example 2: the worst case rules", [
        ("Tprop(A to C) = 10 km / (6 x 10^7 m/s) = (1/6) x 10^-3 s", INK, 42),
        ("Need  x / B  >=  2 Tprop:", INK, 42),
        ("      x / (3 x 10^6)  >=  (1/3) x 10^-3", INK, 42),
        ("      x  >=  10^3 bits  =  1000 bits", GREEN, 52),
        ("From A to B the distance is only 5 km, so 500 bits would do for THAT pair.", INK, 40),
        ("But the protocol must work for every pair, so use the FARTHEST pair (A and C):  x = 1000 bits.", ORANGE, 44)]),
      "The farthest pair is A and C, ten kilometres apart. Propagation is ten kilometres over six times ten to the seven, which is one sixth of a millisecond. Two Tprop is one third of a millisecond. The message needs x over three million to be at least one third of a millisecond, so x is at least one thousand bits. "
      "If we looked only at A and B, five kilometres apart, five hundred bits would be enough. But the protocol must work for every pair, so the worst case rules: one thousand bits."),
    S(calc("Worked example 3: the Week 7 recap numbers", [
        ("Two Ethernet stations 1.8 km apart, 1 Gbit/s, v = 2.4 x 10^8 m/s, classic half-duplex CSMA/CD.", INK, 38),
        ("One-way delay:  Tprop = 1800 / (2.4 x 10^8) = 7.5 us", INK, 42),
        ("Minimum frame:  Lmin = 2 x Tprop x B = 15 us x 10^9 = 15,000 bits = 1875 bytes", GREEN, 44),
        ("Now frames are limited to 512 bytes = 4096 bits. Longest cable?", PURPLE, 42),
        ("  Ttrans = 4096 / 10^9 = 4.096 us  >=  2 Tprop   ->   Tprop <= 2.048 us", INK, 42),
        ("  dmax = 2.048 us x 2.4 x 10^8 m/s = 491.52 m", GREEN, 46),
        ("Faster links need either much longer frames or much shorter cables.", GREY, 38)]),
      "Worked example three is from the week seven recap. Two Ethernet stations, one point eight kilometres apart, at one gigabit per second, with speed two point four times ten to the eight. "
      "Tprop is eighteen hundred over two point four times ten to the eight: seven point five microseconds. The minimum frame is two times seven point five microseconds times ten to the nine bits per second: fifteen thousand bits, which is eighteen hundred seventy-five bytes. "
      "Now turn it around. If frames are limited to five hundred twelve bytes, that is four thousand ninety-six bits, which takes four point zero nine six microseconds. Tprop can be at most half of that, two point zero four eight microseconds, which allows a cable of four hundred ninety-one point five two metres. "
      "Faster links need much longer frames, or much shorter cables."),
]
SCENES += pause_question(
    "A CSMA/CD cable has Tprop = 10 microseconds and B = 100 Mbps. What is the minimum frame size?",
    ["250 bytes", "125 bytes", "2000 bytes", "1000 bits"], 0,
    "Lmin = 2 x 10 us x 100 Mbps = 2000 bits = 250 bytes. 2000 bits is bits, not bytes: divide by 8.",
    "Pause and think. A CSMA slash CD cable has Tprop equal to ten microseconds, and bandwidth one hundred megabits per second. What is the minimum frame size? A: two hundred fifty bytes. B: one hundred twenty-five bytes. C: two thousand bytes. D: one thousand bits.",
    "The answer is A. Two times ten microseconds times one hundred megabits per second is two thousand bits, and dividing by eight gives two hundred fifty bytes. Watch the units: two thousand is bits, not bytes.")

SCENES += [
    S(calc("Worked example 4: an Ethernet hub (ex1 Q4A)", [
        ("Hub with cables: A 1.5 km, B 2.5 km, C 0.5 km, D 3.5 km. v = 2 x 10^8 m/s, 100 Mbps.", INK, 38),
        ("1. Farthest pair: D and B, through the hub: 3.5 + 2.5 = 6 km.", INK, 40),
        ("   Tprop = 6000 / (2 x 10^8) = 30 us.   Lmin = 2 x 30 us x 100 Mbps = 6000 bits = 750 bytes.", GREEN, 40),
        ("2. 1000-byte frames: Ttrans = 8000 / 10^8 = 80 us, so Tprop <= 40 us, so at most 8 km between any pair.", INK, 40),
        ("   New unit E at x km from the hub; farthest partner is D (3.5):  3.5 + x <= 8,   so   x <= 4.5 km.", GREEN, 40),
        ("4. Upgrade to 1 Gbps with E at 4.5 km: Tprop = 40 us.  1000 B now takes only 8 us. NOT valid.", RED, 40),
        ("   New minimum: 2 x 40 us x 10^9 = 80,000 bits = 10,000 bytes.", GREEN, 40)],
        note="Item 3 (goodput with and without E) is on the goodput slides next."),
      "Worked example four is from exercise sheet one, question four, part A, which is a full exam style problem. Four units hang off a hub, with cables of one and a half, two and a half, half a kilometre and three and a half kilometres. The speed is two times ten to the eight, and the bandwidth is one hundred megabits. "
      "Item one: the minimum frame. The farthest pair is D and B, three and a half plus two and a half, six kilometres. Tprop is thirty microseconds, and two Tprop times B gives six thousand bits, seven hundred fifty bytes. "
      "Item two: with thousand byte frames, the transmission time is eighty microseconds, so Tprop may be at most forty microseconds: eight kilometres between any pair. A new unit E at distance x from the hub has D as its farthest partner, so three and a half plus x must be at most eight: x is at most four and a half kilometres. "
      "Item four: at one gigabit per second with E at four and a half kilometres, a thousand byte frame takes only eight microseconds. Not valid. The new minimum is two times forty microseconds times ten to the nine: eighty thousand bits, ten thousand bytes."),
]

# ===== Goodput
SCENES += [
    S(bullets("CSMA/CD goodput: the model (slide 83)", [
        "Time is slotted. All frames have the same length",
        "A time slot equals 2 x PROP (the contention slot of the last section)",
        "In any slot, a host decides to transmit with probability p (first transmissions AND retransmissions)",
        "This is p-persistent CSMA/CD with no exponential backoff. A collision wastes the whole contention slot",
        "Nodes always have data. N stations. Ttrans > 2 Tprop"]),
      "Now the goodput of CSMA slash CD, slides eighty-three to eighty-eight, and Recitation four. The model: time is slotted, all frames have the same length, and the slot length is two times PROP, which is exactly the time a collision needs to be noticed. "
      "In any slot, each host decides to transmit with probability p. That includes new frames and retransmissions. This is the p-persistent scheme without exponential backoff, and nodes always have data. "
      "The analogy: think of a meeting where everybody keeps raising a hand at random. If exactly one hand is up, that person gets the room for a whole frame.", chapter="Goodput"),
    S(custom("The three states of the channel (Recitation 4, slide 18)", p_states),
      "The channel is always in one of three states. Idle: nobody is sending. Transmitting: some node got through, and a frame carries useful data. Contention: two or more nodes started within Tprop of each other, and they will find out after at most two Tprop. "
      "The picture shows a frame, then a contention interval made of several short slots, then another frame, an idle period, and another frame. The goodput is the useful frame time divided by all of the time, including contention and idle slots."),
    S(calc("Step 1: probability of a successful slot (slide 84)", [
        ("alpha(p) = P(exactly one node transmits in a slot) = N p (1-p)^(N-1)", ORANGE, 48),
        ("d alpha / dp = N (1-p)^(N-1) - p N (N-1) (1-p)^(N-2)", INK, 42),
        ("Set to zero:   p = 1/N", GREEN, 52),
        ("alpha_max = (1 - 1/N)^(N-1)  ->  1/e = 0.368 as N grows", GREEN, 46),
        ("Recitation names it  S = (1 - 1/n)^(n-1).", INK, 42),
        ("Careful: slide 84 writes 'about 37 percent, about 40 percent'. Both are rounded versions of the same limit.", PURPLE, 38)],
        note="Slide 85-86 then use 0.4, the coin with P(heads) = 0.4. With exact 1/e = 0.368 the numbers change a little (see next scenes)."),
      "Step one is the same as slotted ALOHA. The probability alpha of p that exactly one node transmits in a slot is N times p times one minus p to the N minus one. Taking the derivative gives the maximum at p equal one over N, and the value is one minus one over N to the N minus one, which tends to one over e, about point three six eight. "
      "A gentle warning: slide eighty-four writes both thirty-seven percent and forty percent as the maximum. These are two roundings of the same idea, and the next slide happens to use point four for its arithmetic. The exact limit is thirty-seven percent."),
    S(calc("Step 2: expected wasted slots (slides 85-86)", [
        ("A = expected number of slots WASTED before a frame goes through", INK, 44),
        ("A = alpha x 0  +  (1 - alpha)(1 + A)       (success: 0 wasted; failure: 1 wasted, then start over)", INK, 40),
        ("Solve:  A = (1 - alpha) / alpha  =  1/alpha - 1", ORANGE, 52),
        ("Slide's number, alpha = 0.4:   A = 0.6 / 0.4 = 1.5", GREEN, 46),
        ("Coin picture: heads w.p. 0.4. Expected tosses 1/0.4 = 2.5 = 1.5 failures + 1 success.", INK, 40),
        ("Exact alpha = 1/e:   A = e - 1 = 1.72", GREEN, 46)]),
      "Step two: define A as the expected number of slots wasted before a frame goes through. If the slot is a success, we waste nothing. If it fails, we waste one slot and then start over. That gives A equals one minus alpha times one plus A, which solves to A equals one over alpha minus one. "
      "With the slide's value, alpha equals point four, A is one point five. The coin picture says the same: a coin with a forty percent chance of heads needs two and a half tosses on average, which is one and a half failures and one success. This is exactly the geometric fact from video four. With the exact limit, one over e, A is e minus one, about one point seven two."),
    S(calc("Step 3: the goodput (slides 87-88)", [
        ("eta = TRANSP / (TRANSP + A x 2 PROP)  =  1 / (1 + 2A a)", ORANGE, 46),
        ("where  a = PROP / TRANSP  and  A = expected wasted slots", INK, 36),
        ("One formula. The only question is which value of A you plug in:", INK, 40),
        ("Slide 87-88 uses A = 1.5 (the coin with 0.4):      eta = 1 / (1 + 3a)", GREEN, 44),
        ("Exact limit for many stations, A = e - 1 = 1.72:   eta = 1 / (1 + 3.44a)      (Recitation 4, slide 21)", GREEN, 44),
        ("Slides 88 and 98 also quote, from simulation:       eta = 1 / (1 + 5a)", PINK, 44)],
        note="Three constants, one idea. 3 and 3.44 are the same derivation with A rounded or exact. 5 is just a number quoted from simulation. Always write the chain, then say which constant you use."),
      "Step three: the goodput is the transmission time divided by the transmission time plus the wasted time. The wasted time is A slots, each lasting two PROP. Dividing top and bottom by TRANSP gives one over one plus two A times a, where a is PROP divided by TRANSP. That is the one formula to remember. "
      "Now, three different constants appear in the course, and they are just three values of A. Slide eighty-eight uses A equal one and a half, from the point four coin, and gets one over one plus three a. Recitation four uses the exact limit, A equal e minus one, about one point seven two, which gives one over one plus three point four four a. "
      "And slides eighty-eight and ninety-eight also quote one over one plus five a, which they say comes from simulation and more precise models. They give no derivation, so treat five as a quoted number. In an exam, write the chain, and say which constant you use."),
    S(custom("Goodput against a = PROP / TRANSP", p_eta_curve),
      "Here are the three formulas as curves. They all start at one, when a is zero, meaning the cable is very short compared with the frame, and fall as a grows. For a equal point one, the goodput is seventy-seven percent, seventy-four percent, or sixty-seven percent, depending on the formula. "
      "Compare that with eighteen to thirty-seven percent for ALOHA. That is why Ethernet was so successful: a short cable and long frames keep a small. The goodput tends to one as propagation tends to zero, or as transmission time tends to infinity, because then the risky Tprop period is tiny compared with the useful part."),
    S(calc("Worked example 5: p-persistent contention (Week 7 Recap)", [
        ("6 stations, p = 1/6. Contention slot 2 Tprop = 8 us. A successful frame takes 100 us.", INK, 40),
        ("1. S = P(exactly one sends) = 6 x (1/6) x (5/6)^5 = (5/6)^5 = 0.402", GREEN, 44),
        ("2. Expected failed contention slots before a success:  1/S - 1 = 1.488", GREEN, 44),
        ("3. Useful fraction of time:", INK, 40),
        ("      eta = 100 / (100 + 8 x 1.488) = 100 / 111.9 = 0.894", GREEN, 48),
        ("Not to be confused: S = 0.402 is a probability per SLOT, eta = 0.894 is a fraction of TIME.", ORANGE, 42)]),
      "Worked example five, from the week seven recap, applies exactly this chain. Six stations, p equal one sixth, a contention slot of eight microseconds, and a successful frame of one hundred microseconds. "
      "One: the probability S that exactly one station sends is six times one sixth times five sixths to the fifth, which equals five sixths to the fifth, point four zero two. "
      "Two: the expected number of wasted slots is one over S minus one, one point four eight eight. "
      "Three: the useful fraction of time is one hundred over one hundred plus eight times one point four eight eight, which is point eight nine four. The recap itself warns: a successful attempt probability is not a fraction of transmission time. Point four oh two is per slot, point eight nine four is per unit of time."),
    S(calc("Worked example 6: goodput with and without E", [
        ("Use p = 1/N, slot = 2 Tprop.  Goodput = Ttrans / (Ttrans + 2 Tprop (1/S - 1)),  S = (1 - 1/N)^(N-1)", INK, 38),
        ("Ttrans = 80 us for 1000-byte frames.", INK, 40),
        ("Before E:  N = 4,  Tprop = 30 us (2 Tprop = 60 us)", INK, 40),
        ("    S = (3/4)^3 = 0.422,  1/S - 1 = 1.370,  wasted = 82 us,  goodput = 80 / 162 = 0.49", GREEN, 40),
        ("After E at 4.5 km:  N = 5,  Tprop = 40 us (2 Tprop = 80 us)", INK, 40),
        ("    S = (4/5)^4 = 0.410,  1/S - 1 = 1.441,  wasted = 115 us,  goodput = 80 / 195 = 0.41", GREEN, 40),
        ("The goodput FALLS: more stations (lower S) AND a longer contention slot.", ORANGE, 44)]),
      "Worked example six finishes the exercise sheet problem. Use p equal to one over N, and a slot of two Tprop. Goodput is Ttrans over Ttrans plus two Tprop times one over S minus one. "
      "Before E there are four units and Tprop is thirty microseconds. S is three quarters cubed, point four two two, so one over S minus one is one point three seven, wasted time is eighty-two microseconds, and the goodput is eighty over one hundred sixty-two, point four nine. "
      "After E joins at four and a half kilometres, there are five units and Tprop is forty microseconds. S is four fifths to the fourth, point four one, the wasted time is one hundred fifteen microseconds, and the goodput is eighty over one hundred ninety-five, point four one. "
      "So the goodput falls. Two things went wrong at once: more stations make success per slot less likely, and the contention slot got longer."),
    S(calc("2017 Moed B Q2A: OUR READING (no official solution)", [
        ("Exam setup: N hosts on a bus, CSMA/CD. Packet size Psize is the one from item 1, so Ttrans = Psize / B = 2 Tprop. Slot = one packet time; each host sends in a slot with probability p; hosts are NOT synchronised.", INK, 32),
        ("A1:  Lmin = 2 x Tprop x B bits.", GREEN, 40),
        ("A2:  P_success(p) = N p (1-p)^(N-1)      (lecture model: exactly one host sends in the slot)", ORANGE, 40),
        ("A3:  E_wasted(p) = (1/P_success - 1) x 2 Tprop      (expected failed slots x slot length)", ORANGE, 40),
        ("A4:  Goodput(p) = Ttrans / (Ttrans + E_wasted).   With Ttrans = 2 Tprop this is simply P_success(p).", ORANGE, 40),
        ("Caveat: 'not synchronised' may intend a longer window, p (1-p)^(2(N-1)) per host. Then reuse the SAME A3 and A4 chain with that P_success.", GREY, 32)],
        gap=18),
      "Now the 2017 Moed B exam, Question two, part A. There is no official solution in the course folder, so everything here is our reading, built from the lecture model. N hosts share a bus and run CSMA slash CD. The packet size is the one from item one, so the transmission time is exactly two Tprop, and a slot lasts one packet time. "
      "Item one: the minimum size, two Tprop times B. Item two: the probability that a slot carries exactly one sender: N times p times one minus p to the N minus one. Item three: the expected wasted time is the expected number of failed slots, one over P success minus one, times the slot length, two Tprop. "
      "Item four: goodput is Ttrans over Ttrans plus the wasted time. Since Ttrans equals two Tprop, this simplifies to P success itself. "
      "One honest caveat. The exam says the hosts are not synchronised. If your teacher then uses a longer collision window in item two, keep the same steps for items three and four."),
    S(calc("Worked example 7: Tprop = 0 (2023A Q2 f-g)", [
        ("Network C, n units. In each slot a unit sends with probability q. A message is short (T) w.p. p, long (2T) w.p. 1-p.", INK, 36),
        ("Senders start only in every third slot, so time per 'round' = 3T:", INK, 38),
        ("   short message fills 1/3 of the time, long message fills 2/3.  Weight =  p/3 + 2(1-p)/3", PURPLE, 40),
        ("f)  Plain network C:  goodput = (p/3 + 2(1-p)/3) x n q (1-q)^(n-1)       (exactly one sender)", ORANGE, 42),
        ("g)  Add CSMA/CD and Tprop = 0:  the first sender takes the channel, all others sense it and wait.", INK, 40),
        ("     Success whenever AT LEAST ONE tries:   (p/3 + 2(1-p)/3) x (1 - (1-q)^n)", GREEN, 46),
        ("Numbers: n = 3, q = 0.2, p = 0.5:  weight 0.5;  f) 0.5 x 0.384 = 0.192;  g) 0.5 x 0.488 = 0.244", GREEN, 40)],
        note="Official solution: with CSMA/CD and Tprop = 0 there are no collisions at all, so success needs only that someone tries."),
      "Worked example seven is from the 2023 Moed A exam, question two, parts f and g, and the official solution is in the folder. Network C has n units. In each slot a unit sends with probability q. In this part the senders start only in every third slot, and a message is short, length T, with probability p, or long, length two T, with probability one minus p. "
      "A short message fills one third of the time, a long one two thirds. So the weight is p over three, plus two times one minus p over three. Part f, the plain network: weight times n q times one minus q to the n minus one, since exactly one sender must go. "
      "Part g adds CSMA slash CD, with propagation time zero. Now the first unit to try always wins, because everyone else senses it instantly. Success happens whenever at least one unit tries: one minus, one minus q to the n. "
      "With n equal three, q point two, p one half: part f gives point one nine two, part g gives point two four four.",
      exam="Tprop = 0: success iff at least one sends (2023A Q2 f-g)"),
    S(custom("Does adding CSMA help ALOHA? (Recitation 4, Q5)", p_two_by_two),
      "A conceptual question from Recitation four, question five. Does adding CSMA or CSMA slash CD improve the goodput of ALOHA, when the transmission time is larger than two Tprop? "
      "For slotted ALOHA, no. Nodes only start at slot boundaries, and when they sense at the start of a slot they always find it free. And even if CSMA slash CD detects a collision early, the slot is already wasted. "
      "For pure ALOHA, yes. A node that starts at any moment can see a transmission already in progress and defer. And CSMA slash CD stops the colliding frames early, freeing the medium. This links directly to the 2019 Moed A conceptual question about slotted versus pure ALOHA."),
]
SCENES += pause_question(
    "CSMA/CD goodput is 1/(1+3a), where a = PROP/TRANSP. If the frames are made 3 times longer on the same cable, what happens to a, and to the goodput?",
    ["a is 3 times larger, goodput rises", "a is 3 times smaller, goodput rises", "a is unchanged, goodput is unchanged", "a is 3 times smaller, goodput falls"], 1,
    "Longer frames mean a larger TRANSP, so a = PROP/TRANSP is 3 times smaller, and 1/(1+3a) rises toward 1.",
    "Pause and think. CSMA slash CD goodput is one over one plus three a, where a is PROP divided by TRANSP. If the frames are made three times longer on the same cable, what happens to a, and to the goodput? A: a is three times larger, goodput rises. B: a is three times smaller, goodput rises. C: nothing changes. D: a is three times smaller, goodput falls.",
    "The answer is B. Longer frames mean a larger TRANSP, so a becomes three times smaller. A smaller a makes one over one plus three a bigger, closer to one. The goodput rises.")

# ===== Ethernet and backoff
SCENES += [
    S(small_bullets("Summary of MAC protocols (slide 89)", [
        "Channel partitioning: by time, frequency or code (time division, frequency division)",
        "Taking turns: polling from a central site, token passing (Bluetooth, FDDI, IBM Token Ring)",
        "Random access (dynamic): ALOHA, S-ALOHA, CSMA, CSMA/CD",
        "Carrier sensing is easy in some technologies (wire) and hard in others (wireless)",
        "CSMA/CD is used in Ethernet.  CSMA/CA is used in 802.11 (WiFi)"]),
      "Slide eighty-nine summarises the families of MAC protocols. Channel partitioning, by time, frequency or code: that is TDMA and FDMA. Taking turns: polling from a central site, or token passing, used in Bluetooth, FDDI and IBM Token Ring. And random access: ALOHA, slotted ALOHA, CSMA and CSMA slash CD. "
      "Carrier sensing is easy on a wire, and hard on wireless. CSMA slash CD is what Ethernet uses, and CSMA slash CA is what WiFi uses. Let's finish with Ethernet.", chapter="Backoff"),
    S(bullets("Ethernet CSMA/CD algorithm (slide 90)", [
        "1. The NIC receives a datagram from the network layer and creates a frame",
        "2. NIC senses channel idle: start transmitting. Channel busy: wait until it is idle, then transmit",
        "3. NIC transmits the entire frame without detecting another transmission: done with the frame",
        "4. NIC detects another transmission while transmitting: ABORT and send a JAM signal",
        "5. After aborting: EXPONENTIAL BACKOFF. After the m-th collision choose K at random from {0, 1, ..., 2^m - 1}. Wait K x 512 bit times, return to step 2"]),
      "Slide ninety gives the full Ethernet algorithm, in five steps. One: the NIC receives a datagram from the network layer and makes a frame. Two: if it senses the channel idle, it starts transmitting. If busy, it waits until idle, and then transmits. "
      "Three: if it transmits the entire frame without detecting another transmission, it is done. Four: if it detects another transmission while transmitting, it aborts and sends a jam signal. "
      "Five: after aborting, it enters exponential backoff. After the m-th collision, the NIC chooses K at random from zero to two to the m minus one, waits K times five hundred twelve bit times, and returns to step two."),
    S(bullets("Jam signal and bit time (slide 91, Recitation 4 slide 12)", [
        "Jam signal: makes sure ALL other transmitters are aware of the collision. It is 48 bits long",
        "Why needed: listeners hear garbled data but cannot tell it was a collision. After the jam, everyone discards the corrupted frame",
        "Bit time: the time to send one bit.  0.1 microsecond for 10 Mbps Ethernet (1 / 10^7 s)",
        "512 bit times at 10 Mbps = 51.2 microseconds: this is the unit of the backoff wait",
        "For K = 1023: 1023 x 512 x 0.1 us = 52.4 ms, 'about 50 msec' on the slide"]),
      "Two details. The jam signal, forty-eight bits long, makes sure all other transmitters are aware of the collision. Without it, other nodes would hear garbled data but not know why. After the jam, everybody knows to discard the corrupted frame. "
      "The bit time is the time to send one bit: point one microsecond on a ten megabit Ethernet. So five hundred twelve bit times is fifty-one point two microseconds, and that is one backoff step. For the largest choice, K equal one thousand twenty-three, the wait is one thousand twenty-three times fifty-one point two microseconds, about fifty-two milliseconds. The slide rounds it to fifty."),
    S(custom("Exponential backoff (slide 91)", p_backoff(1)),
      "Why wait a random time, and why a growing range? The goal is to adapt retransmission attempts to the current load. After the first collision, choose K from zero or one. If two stations collided, they pick the same value half of the time. "
      "Analogy: two people bump into each other in a doorway. Each flips a coin to decide who steps first.", chapter=None),
    S(custom("Exponential backoff (slide 91)", p_backoff(4)),
      "If they collide again, the range doubles. After the second collision, choose from zero to three. After the third, zero to seven, and after the fourth, zero to fifteen. Each time the range doubles, so the chance that two particular stations pick the same number halves. "
      "Heavy load means many collisions, and many collisions mean longer random waits: the protocol slows itself down exactly when the channel is crowded."),
    S(custom("Exponential backoff (slide 91)", p_backoff(5)),
      "After ten collisions, the range is zero to one thousand twenty-three, the longest wait we computed. One more rule from Recitation four: after a successful transmission, that node's attempt counter resets to zero, and the other nodes' counters are not affected. "
      "In the recap, after three collisions two stations choose from zero to seven. The chance that they choose the same index is eight times one eighth squared, which is one eighth. If they choose different indices, the earlier one transmits first, and the later one should hear it and wait."),
    S(calc("Worked example 8: expected collisions (ex1 Q4B)", [
        ("Two units just collided and each independently picks j slots to wait. Distinct j: the smaller one goes, success.", INK, 38),
        ("Equal j: collide again.   X = number of collisions until the first success, INCLUDING the first one.", INK, 38),
        ("1) j always from {0, 1}:   P(equal) = 1/2 each time", PURPLE, 42),
        ("   Collisions after the first are geometric:   E[X] = 1 + (1/2)/(1/2) = 2", GREEN, 48),
        ("2) Binary exponential backoff, after the k-th collision j from {0, ..., 2^k - 1}:", PURPLE, 42),
        ("   P(equal after collision k) = 1/2^k.   P(X > k) = (1/2)(1/4)...(1/2^k) = 2^(-k(k+1)/2)", INK, 40),
        ("   E[X] = sum over k >= 0 of P(X > k) = 1 + 1/2 + 1/8 + 1/64 + 1/1024 + ... = 1.64", GREEN, 46)],
        note="BEB wins: 1.64 < 2. If your sheet does not count the first collision, subtract 1 from both answers. No official solution is in the folder: derived by us."),
      "Worked example eight is from exercise sheet one, question four, part B. Two units have just collided. Each picks a number of slots j to wait, independently. If the numbers are different, the smaller one transmits and succeeds. If equal, they collide again. X is the number of collisions until the first success, including the first one. "
      "Item one: j is always chosen from zero or one. Each round they pick equal numbers with probability one half. After the first collision, the number of extra collisions is geometric, so on average one more. E of X is two. "
      "Item two: binary exponential backoff. After the k-th collision, they pick from two to the k choices, so they collide again with probability one over two to the k. The chance that X exceeds k is the product one half times one quarter and so on: two to the minus k times k plus one over two. "
      "The expected value is the sum of these tail probabilities: one plus one half plus one eighth plus one sixty-fourth and so on, about one point six four. Exponential backoff is better than a fixed window. We derived this ourselves, there is no official solution in the folder. If your sheet does not count the first collision, subtract one from both answers."),
    S(calc("2025 Moed B Q4.2: why not a fixed range?", [
        ("Ethernet with N units. The manager proposes: always draw the wait from a FIXED range {0, ..., 2^(n-1)}, n a constant.", INK, 36),
        ("Why can this be worse than exponential backoff?  (6 points, no calculation)", INK, 38),
        ("Few collisions:  a large fixed range means a long average wait for nothing (the original starts small).", ORANGE, 40),
        ("Many collisions:  the range cannot grow, so stations keep picking the same values and collide again and again.", ORANGE, 40),
        ("The best range depends on the NUMBER of colliding stations, which changes. Exponential backoff ADAPTS to the load;", GREEN, 40),
        ("a fixed range cannot.", GREEN, 40)],
        note="Official solution (moed-b-sol.pdf, p. 9): small number of collisions: longer average waits; many collisions: want a larger range."),
      "Now a real exam question, 2025 Moed B, question four, item two. Ethernet with N units. The network manager proposes that each unit always draws its waiting time from a fixed range, zero up to two to the power n minus one, with n a constant chosen in advance. Why might that be worse than exponential backoff? No calculation needed. "
      "The official answer has two halves. When there are few collisions, a large fixed range makes stations wait longer than necessary. And when there are many collisions, we want the range to become larger, to reduce the chance of colliding again, but a fixed range cannot grow. "
      "The deeper idea: the best range depends on how many stations are colliding, which changes over time. Exponential backoff adapts, a fixed range does not. Important for the exam: this idea, adapting to the load, is also the stated goal on slide ninety-one.",
      exam="Why exponential backoff adapts to load (2025B Q4.2)"),
]

# ===== MAC addresses and Ethernet today
SCENES += [
    S(bullets("MAC addresses (slide 93)", [
        "MAC (also: LAN, physical or Ethernet) address",
        "Function: get a frame from one interface to another physically-connected interface (same network)",
        "48 bits for most LANs, written as six hex pairs, e.g. 1A-2F-BB-76-09-AD",
        "Burned into the NIC ROM; sometimes software settable",
        "Do not confuse with the IP address (end-to-end, hierarchical): the MAC address works only on one link"]),
      "Remember from part one that frames carry source and destination addresses, because the channel is shared. These are MAC addresses, also called LAN, physical or Ethernet addresses. Their function is to get a frame from one interface to another physically connected interface, on the same network. "
      "For most LANs a MAC address is forty-eight bits, written as six pairs of hexadecimal digits, burned into the ROM of the network card, and sometimes software settable. "
      "A MAC address works only on one link. The IP address, which we meet later, is the end to end address.", chapter="MAC and Ethernet"),
    S(slide_image(L2, 94, "Each adapter on a LAN has a UNIQUE LAN address.", "LAN addresses (slide 94)"),
      "Slide ninety-four shows a LAN, wired or wireless, with four computers. Each adapter has its own unique address, like one A F, B B, seven six, zero nine, A D. Every adapter on the LAN must have a different one, so that a frame can be addressed to exactly one of them."),
    S(bullets("Who hands out MAC addresses? (slide 95)", [
        "Allocation is administered by the IEEE",
        "A manufacturer buys a portion of the address space (to assure uniqueness)",
        "Analogy: a MAC address is like your national ID number",
        "MAC address is FLAT, therefore PORTABLE: move a network card from one LAN to another and it keeps its address",
        "IP addresses are hierarchical, therefore NOT portable (later in the course)"]),
      "Who makes sure the addresses are unique? The IEEE administers the allocation. A manufacturer buys a portion of the address space, and so guarantees uniqueness among its own cards. The analogy on the slide is a national identity number: it belongs to you, wherever you live. "
      "The MAC address is flat: it has no structure telling you where the card is. That makes it portable. You can move a network card from one LAN to another and keep its address. The IP addresses we see later are hierarchical, and therefore not portable."),
    S(bullets("Ethernet today (slides 96-97)", [
        "Bus topology (one coaxial cable, everybody in the same broadcast and collision domain) was popular through the mid 1990s",
        "Today the STAR prevails: an active switch in the center; each 'speaker' runs a separate Ethernet protocol, so nodes do not collide (switches: next lecture and video 6)",
        "Ethernet is the 'dominant' wired LAN technology",
        "Cheap: about $20 for a NIC. First widely used LAN technology. Simpler and cheaper than token LANs and ATM",
        "Kept up with the speed race: 10 Mbps up to 100 Gbps"]),
      "Slides ninety-six and ninety-seven put Ethernet in context. The bus topology, where all nodes share one coaxial cable and can collide with each other, was popular until the mid nineteen-nineties. Today the star topology prevails: an active switch sits in the center, and each connection runs its own separate Ethernet protocol, so nodes do not collide. We study switches in the next video. "
      "Ethernet is the dominant wired LAN technology. It is cheap, about twenty dollars for a network card, it was the first widely used LAN technology, simpler and cheaper than token LANs and ATM, and it kept up with the speed race, from ten megabits to one hundred gigabits per second. "
      "That explains why CSMA slash CD, the minimum frame size and the backoff are still famous, even though the cable itself is mostly point to point today."),
    S(slide_image(L2, 97, "Metcalfe's original Ethernet sketch: a shared 'ether' bus with a terminator at the end.", "Ethernet (slide 97)"),
      "And here is Metcalfe's original Ethernet sketch: a long yellow cable, the ether, with a terminator at the end, and stations connected by taps and an interface cable. Everything we derived, the minimum frame, the jam signal and the exponential backoff, was designed for this one shared cable."),
]

# ===== WiFi
SCENES += [
    S(bullets("WiFi: 802.11 multiple access (slide 99)", [
        "Goal: avoid collisions (2 or more nodes transmitting at the same time)",
        "802.11 uses CSMA: sense before transmitting, so you do not collide with an ongoing transmission",
        "802.11 has NO collision detection!",
        "  Difficult to receive while transmitting: the received signals are weak (fading) next to your own",
        "  Cannot sense all collisions anyway: HIDDEN TERMINAL, fading",
        "So: avoid them in the first place: CSMA/CA (collision AVOIDANCE)"]),
      "Now WiFi, IEEE eight oh two point eleven. The goal is to avoid collisions, where two or more nodes transmit at the same time. WiFi uses CSMA: sense before transmitting. But there is no collision detection. The analogy: try to listen to a whisper while you are shouting. "
      "First, it is difficult to receive while transmitting, because the received signals are weak, due to fading, next to your own signal. Second, even if it were possible, a node cannot sense all collisions: the hidden terminal and fading problems. "
      "So WiFi tries to avoid collisions, and the protocol is called CSMA slash CA, for collision avoidance.", chapter="WiFi"),
    S(custom("The hidden terminal problem (slides 43 and 99)", p_hidden(1)),
      "Here is the hidden terminal problem. B is the access point. A and C can both reach B, but A and C are too far apart, or a mountain is in the way, so they cannot hear each other. They are hidden from each other."),
    S(custom("The hidden terminal problem (slides 43 and 99)", p_hidden(2)),
      "Now A sends to B. C listens first, as CSMA says, hears nothing, and decides the channel is idle. So C sends to B too. The two signals collide at B, and neither A nor C can detect that, because the clash happens at B, far from both. "
      "That is why waiting for silence is not enough in wireless. Collision detection would not help either, since the senders do not hear the collision. We need a different tool."),
    S(custom("802.11 CSMA/CA (slide 100)", p_csmaca),
      "Here is the 802.11 MAC protocol. Sender: if the channel is sensed idle for a short time called DIFS, transmit the entire frame, with no collision detection. If the channel is busy, start a random backoff time. The backoff timer counts down only while the channel is idle. When it expires, transmit. "
      "If no acknowledgement arrives, assume a collision, increase the random backoff interval, and repeat. Receiver: if the frame is received correctly, return an ACK after an even shorter wait, called SIFS. "
      "The acknowledgement is how the sender learns about collisions, since it cannot detect them. And SIFS is shorter than DIFS, so the ACK gets the channel before anyone new can start."),
    S(calc("Backoff countdown example", [
        ("Channel busy. A picks backoff 5 slots, B picks 3 slots. Both count down only while the channel is idle.", INK, 38),
        ("After 3 idle slots:   B reaches 0 and transmits.   A has 2 slots left (A FREEZES while B sends).", INK, 40),
        ("B's frame ends, B's ACK arrives, channel idle again:  A resumes and counts the remaining 2 slots, then sends.", INK, 40),
        ("If both had picked the SAME number, both would send, collide, and get no ACK.", RED, 40),
        ("Then each doubles its backoff range:  e.g. choose from a range twice as large. Collisions become rarer.", GREEN, 40)],
        note="Same idea as Ethernet's exponential backoff, but the nodes cannot detect the clash. They learn it from the MISSING ACK."),
      "A small illustration of that backoff. The channel is busy. Station A picks a backoff of five slots, station B picks three. Both count down only while the channel is idle. After three idle slots, B reaches zero and transmits. A has two slots left and freezes its counter while B sends. "
      "When B's frame and acknowledgement are over and the channel is idle again, A resumes counting and sends after its remaining two slots. If both had picked the same number, both would transmit, collide, and receive no acknowledgement. Then each increases its backoff range. "
      "It is the same idea as Ethernet's exponential backoff, but WiFi learns about the collision only from the missing acknowledgement."),
    S(bullets("Avoiding collisions with reservations: RTS/CTS (slide 101)", [
        "Idea: let the sender RESERVE the channel, instead of random access for long data frames",
        "The sender first sends a small request-to-send (RTS) packet to the AP (base station), using CSMA",
        "  RTSs may still collide with each other, but they are SHORT",
        "The AP broadcasts a clear-to-send (CTS) in response to the RTS. The CTS is heard by ALL nodes",
        "  The sender transmits its data frame. Other stations DEFER their transmissions",
        "Data frame collisions are avoided completely using small reservation packets!"]),
      "To cure the hidden terminal problem, WiFi can use reservations, slide one hundred one. The analogy: before speaking at length in a classroom, you raise your hand and wait for the teacher to say go. "
      "The sender first sends a small request to send packet, RTS, to the access point, using ordinary CSMA. Two RTS packets may still collide, but they are short, so little is lost. "
      "The access point answers with a clear to send packet, CTS, which it broadcasts. Everybody in range of the access point hears it, including nodes hidden from the sender. The sender transmits its data, and everyone else defers. Long data frames no longer collide."),
    S(custom("RTS/CTS exchange (slide 102)", p_rts(1)),
      "Let's follow slide one hundred two. Stations A and B both send their RTS to the access point at nearly the same time. The two requests collide at the access point: a reservation collision. But RTS frames are tiny, so almost nothing was lost."),
    S(custom("RTS/CTS exchange (slide 102)", p_rts(2)),
      "A tries again, and this time its RTS gets through alone. The access point replies with a CTS addressed to A, and the CTS spreads to both A and B."),
    S(custom("RTS/CTS exchange (slide 102)", p_rts(3)),
      "Now A sends its big data frame with nobody interfering. The access point acknowledges it. Meanwhile B heard the CTS, so B defers for the whole period, from the CTS to the acknowledgement. "
      "That is how B, which could not hear A, still knows to stay quiet: it heard the access point."),
    S(calc("CSMA/CD vs CSMA/CA: exam answers", [
        ("Q: describe CSMA/CA as used in an access point (WiFi).  (2018 Moed A, Q4 item 1, 5 points)", PURPLE, 38),
        ("Sense the channel idle for DIFS, then send. Else random backoff, counting down only while idle. Receiver ACKs after SIFS; no ACK: double the backoff. Optional RTS/CTS: the AP broadcasts CTS so hidden stations defer.", INK, 34),
        ("Q: why is CSMA/CD not used in wireless networks?  (2020 Moed B, Q4 item 2a, 3 points)", PURPLE, 38),
        ("A node's own transmission is far stronger than what it receives (fading), so it cannot detect a clash while sending; and with hidden terminals the clash happens at the receiver, out of earshot of the senders.", INK, 34),
        ("Q: why is CSMA/CA not used in wired networks?  (2020 Moed B, Q4 item 2b, 2 points)", PURPLE, 38),
        ("Collision detection works on a wire, aborts early, and is cheaper: no ACKs and no RTS/CTS overhead.", INK, 34)],
        y0=215, gap=26),
      "Let's turn this into exam answers. In the 2018 Moed A exam, question four, item one, you describe the CSMA slash CA protocol that an access point uses. The answer: sense the channel idle for DIFS, then send. Otherwise choose a random backoff, counting down only while the channel is idle. The receiver sends an acknowledgement after SIFS, and no acknowledgement means collision, so double the backoff range. Optionally, use RTS and CTS, where the access point's CTS makes hidden stations defer. "
      "In the 2020 Moed B exam, question four, item two, you explain why CSMA slash CD is not used in wireless networks. Your own transmission is much stronger than what you receive, so you cannot detect a collision while sending, and hidden terminals mean the clash happens at the receiver. And why is CSMA slash CA not used on wired networks? Collision detection works on a wire, aborts early and is cheaper, with no acknowledgement or reservation overhead. "
      "Important for the exam: these two short explanation questions appeared in two of the five early exams.",
      exam="CSMA/CA; why no CD on wireless (2018A, 2020B)"),
]

# ===== Summary
SCENES += [
    S(custom("The four protocols side by side (slide 103)", p_compare),
      "Slide one hundred three sums up MAC protocols in practice. There are two broad classes. Centralized coordination, which includes channel partitioning, and random access: ALOHA, slotted ALOHA, CSMA and CSMA slash CD. Carrier sensing is easy on a wire and hard in wireless. CSMA slash CD is used in Ethernet. CSMA slash CA is used in 802.11. "
      "In the table: ALOHA does not listen and gets thirty-seven or eighteen percent. CSMA listens, but propagation delay still causes clashes. CSMA slash CD listens and aborts at once, needs frames longer than two Tprop, and reaches a goodput of about one over one plus three a to one over one plus five a. CSMA slash CA avoids collisions with random backoff, acknowledgements and optionally RTS and CTS.",
      chapter="Summary"),
    S(small_bullets("Common mix-ups", [
        "Minimum frame is 2 x Tprop x B, not Tprop x B. A ROUND trip, and the answer is in BITS (divide by 8 for bytes)",
        "Use the FARTHEST pair of nodes for Tprop. B is bandwidth, v is speed",
        "CSMA does not remove collisions: propagation delay hides a transmission that has already started",
        "Goodput 0.402 (per slot) is not 0.894 (per unit of time). Expected failures = 1/S - 1, not 1/S",
        "CSMA/CD detects, CSMA/CA avoids. WiFi cannot detect: it uses ACKs, backoff and optionally RTS/CTS",
        "Exponential backoff: range doubles each collision, P(same) = 1/2^k. It resets after a success",
        "Slotted ALOHA: neither CSMA nor CSMA/CD helps (Recitation 4, Q5). Pure ALOHA: both help"]),
      "Common mix-ups. One: the minimum frame is two Tprop times B, a round trip, not one Tprop, and the answer comes out in bits, so divide by eight for bytes. Two: for Tprop use the farthest pair of nodes, and do not confuse bandwidth B with speed v. "
      "Three: CSMA does not remove collisions, because propagation delay hides a transmission that has already started. Four: the point four oh two is per slot, and point eight nine four is per unit of time; and the expected failures are one over S minus one, not one over S. "
      "Five: CSMA slash CD detects, CSMA slash CA avoids, and WiFi cannot detect. Six: backoff ranges double, and reset after a success. And seven: neither CSMA nor CSMA slash CD helps slotted ALOHA, but both help pure ALOHA."),
    S(small_bullets("Summary", [
        "CSMA: listen first. Collisions remain because of propagation delay Tprop: danger window = first Tprop of a transmission",
        "1-persistent, non-persistent, p-persistent: what to do while the channel is busy",
        "CSMA/CD: listen while sending, abort, send a 48-bit jam signal, back off. Needs Ttrans > 2 Tprop, so Lmin = 2 x Tprop x B",
        "Goodput: slot = 2 Tprop; S = (1-1/N)^(N-1); wasted slots = 1/S - 1; eta = Ttrans / (Ttrans + 2 Tprop (1/S - 1)); about 1/(1+3a) to 1/(1+5a)",
        "Ethernet: after the m-th collision K in {0..2^m - 1}, wait K x 512 bit times. MAC address: 48 bits, flat, unique, in the NIC",
        "WiFi: no CD (own signal drowns out the rest, hidden terminal). CSMA/CA: DIFS, random backoff, ACK after SIFS, optional RTS/CTS",
        "Next: video 5c (error detection), then 5d (calculations practice)"]),
      "Let's summarize. CSMA means listen first, but collisions remain because of propagation delay, so the danger window is the first Tprop of a transmission. There are three persistence schemes for a busy channel. "
      "CSMA slash CD listens while sending, aborts, sends a forty-eight bit jam signal and backs off. It needs the transmission time to exceed two Tprop, so the minimum frame is two Tprop times B. "
      "The goodput uses a slot of two Tprop, success probability S, one over S minus one wasted slots per frame, and gives roughly one over one plus three a to one over one plus five a. Ethernet's exponential backoff doubles the range after each collision, in units of five hundred twelve bit times. A MAC address is forty-eight bits, flat, unique, and stored in the card. "
      "WiFi cannot detect collisions, so it uses CSMA slash CA with random backoff, acknowledgements and optional RTS and CTS. Next comes video five C, on error detection."),
    S(bullets("Answer from memory before video 5c", [
        "1. Why must a CSMA/CD frame take longer than 2 x Tprop to send? Derive Lmin = 2 x Tprop x B and compute it for a 6 km cable at 100 Mbps, v = 2 x 10^8 m/s",
        "2. Explain exponential backoff, and why a FIXED range is worse",
        "3. Why can WiFi not use collision detection, and how do CSMA/CA and RTS/CTS cope with hidden terminals?",
        "Then try the questions under this video on the course website."]),
      "Before you continue, close your notes and answer three questions from memory. First: why must a CSMA slash CD frame take longer than two times Tprop to send? Derive the minimum frame length, and compute it for a six kilometre cable at one hundred megabits per second, with speed two times ten to the eight. The answer should be seven hundred fifty bytes. "
      "Second: explain exponential backoff, and why a fixed range is worse. "
      "Third: why can WiFi not use collision detection, and how do CSMA slash CA and RTS and CTS cope with the hidden terminal? "
      "Then try the understanding questions under this video on the course website. Next, video five C covers error detection, and video five D is a calculations practice session. Switches follow in video six. See you there."),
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
    {"q": "Why can collisions still happen in CSMA even though every node listens before sending?",
     "options": ["Nodes ignore the carrier", "Propagation delay: a signal that has already started may not have reached the node yet", "The channel is too fast", "Frames are too short to be sensed"], "answer": 1,
     "explain": "Two nodes can both sense an idle channel if each one's first bit has not yet reached the other. The danger window is the first Tprop after a transmission starts."},
    {"q": "Two stations are waiting for a busy channel, which turns idle. Which scheme makes a collision certain?",
     "options": ["Non-persistent", "p-persistent with p = 1/2", "1-persistent", "CSMA/CD"], "answer": 2,
     "explain": "1-persistent nodes both send the instant the channel is idle. The other two schemes use randomness. (Recitation 4, slide 8.)"},
    {"q": "A CSMA/CD network has Tprop = 25 microseconds and B = 10 Mbps. What is the minimum frame size?",
     "options": ["62.5 bytes", "250 bits", "125 bytes", "500 bytes"], "answer": 0,
     "explain": "Lmin = 2 x 25 us x 10 Mbps = 500 bits = 62.5 bytes. (Like 2017 Moed B Q2 Part A item 1: Lmin = 2 Tprop B.)", "exam": True},
    {"q": "Stations 1.8 km apart, 1 Gbit/s, v = 2.4 x 10^8 m/s. What is the minimum CSMA/CD frame size?",
     "options": ["937.5 bytes", "1875 bytes", "3750 bytes", "15 bytes"], "answer": 1,
     "explain": "Tprop = 7.5 us, Lmin = 2 x 7.5 us x 10^9 = 15,000 bits = 1875 B. (Week 7 Recap.)", "exam": True},
    {"q": "Why must a CSMA/CD frame take longer than 2 x Tprop to send?",
     "options": ["So the receiver has time to answer", "So that the sender is still transmitting when news of a worst-case collision gets back to it", "To keep the cable warm", "To save bandwidth"], "answer": 1,
     "explain": "Worst case: B starts just before A's first bit arrives. A hears the clash after a round trip of about 2 Tprop. If A has already finished, it thinks the frame was delivered.", "exam": True},
    {"q": "In a p-persistent CSMA/CD model with success probability per slot S, how many slots are wasted on average before a successful frame?",
     "options": ["S", "1/S", "1/S - 1", "1 - S"], "answer": 2,
     "explain": "The number of slots until the first success is geometric with mean 1/S, so 1/S - 1 are wasted. Each wasted slot costs 2 Tprop. (Recitation 4, slide 21; 2017 Moed B A3.)", "exam": True},
    {"q": "6 stations, p = 1/6, contention slot 8 microseconds, successful frame 100 microseconds. What fraction of time carries useful frames?",
     "options": ["0.402", "0.894", "0.598", "0.5"], "answer": 1,
     "explain": "S = (5/6)^5 = 0.402; wasted slots 1/S - 1 = 1.488; eta = 100/(100 + 8 x 1.488) = 0.894. 0.402 is a per-slot probability, not a fraction of time. (Week 7 Recap.)", "exam": True},
    {"q": "With CSMA/CD and propagation time 0, units that send with probability q each (n units). The goodput is proportional to which probability?",
     "options": ["n q (1-q)^(n-1)", "1 - (1-q)^n", "q (1-q)^(2(n-1))", "(1 - 1/n)^(n-1)"], "answer": 1,
     "explain": "With Tprop = 0 the first sender always wins and the others defer, so a slot succeeds whenever at least one unit tries. (Like 2023 Moed A, Q2 part g.)", "exam": True},
    {"q": "Ethernet backoff: after the 3rd collision, two stations each pick K at random from {0, ..., 7}. What is the probability they pick the same K?",
     "options": ["1/2", "1/4", "1/8", "1/16"], "answer": 2,
     "explain": "8 x (1/8)^2 = 1/8. (Week 7 Recap.) Each collision doubles the range, halving this chance.", "exam": True},
    {"q": "Why is a FIXED backoff range worse than exponential backoff?",
     "options": ["It cannot adapt: too long for few collisions, too short for many", "It needs more bandwidth", "It forbids retransmission", "It makes frames longer"], "answer": 0,
     "explain": "The best range depends on how many stations are colliding. (2025 Moed B, Q4 item 2, official solution.)", "exam": True},
    {"q": "Why does 802.11 not use collision detection? Choose the best explanation.",
     "options": ["Radio is too slow", "A node's own transmission drowns out what it receives, and hidden terminals collide out of its earshot", "Wireless nodes do not have addresses", "Collisions never happen in WiFi"], "answer": 1,
     "explain": "That is why WiFi avoids collisions (CSMA/CA) and uses ACKs. (Like 2020 Moed B Q4 item 2a and 2018 Moed A Q4 item 1.)", "exam": True},
    {"q": "Explain the hidden terminal problem and how RTS/CTS solves it. Why do the RTS frames not ruin this?",
     "open": True,
     "explain": "A and C both reach the access point B but cannot hear each other, so C finds the channel idle while A transmits, and both frames collide at B. With RTS/CTS the sender first sends a short RTS to the AP (using CSMA); RTS frames can still collide, but they are short so little is lost. The AP broadcasts a CTS, heard by every node including those hidden from the sender; the sender transmits its data and all others defer until the ACK. (Like 2018 Moed A Q4.1, 2020 Moed B Q4.2.)"},
    {"q": "Exercise-sheet style: hub with cable lengths A 1.5 km, B 2.5 km, C 0.5 km, D 3.5 km, v = 2 x 10^8 m/s, 100 Mbps. (a) Minimum frame size? (b) With 1000-byte frames, what is the maximum cable length x for a new unit E? (c) Is a 1000-byte frame still valid at 1 Gbps?",
     "open": True,
     "explain": "(Exercise sheet 1, Q4 part A.) (a) Farthest pair D and B: 6 km, Tprop = 30 us, Lmin = 2 x 30 us x 100 Mbps = 6000 bits = 750 B. (b) 1000 B = 80 us, so Tprop <= 40 us, 8 km; 3.5 + x <= 8, so x <= 4.5 km. (c) At 1 Gbps with E at 4.5 km, Tprop = 40 us, 1000 B takes 8 us: not valid. New minimum 2 x 40 us x 10^9 = 80,000 bits = 10,000 B."},
]

EXAM_FOCUS = [
    "Minimum CSMA/CD frame: Ttrans > 2 Tprop, Lmin = 2 x Tprop x B (use the farthest pair, answer in bits then bytes).",
    "CSMA/CD goodput chain: S = N p (1-p)^(N-1), wasted slots 1/S - 1, each costs 2 Tprop, goodput = Ttrans / (Ttrans + 2 Tprop (1/S - 1)); approximate formula 1/(1+3a) (slide 88) or 1/(1+5a).",
    "With Tprop = 0 CSMA/CD gives success whenever at least one unit tries (2023 Moed A f-g).",
    "Ethernet exponential backoff: K in {0..2^m - 1}, 512 bit times, P(same) = 1/2^m; why it adapts to load, and expected collisions for two stations.",
    "WiFi: why no collision detection, CSMA/CA steps (DIFS, random backoff, ACK after SIFS), hidden terminal, RTS/CTS.",
]

EXAM_PRACTICE = [
    "2017 Moed B, Question 2 Part A items 1-4: CSMA/CD with N hosts, minimum frame size, P_success, E_wasted, goodput (exam/67594_2017_1_2_1.pdf). No official solution in the folder; item 1 is Lmin = 2 Tprop B.",
    "2023 Moed A, Question 2 parts f-g: CSMA/CD with propagation time zero (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf (p. 7).",
    "2023 Moed A, Question 4 item 1a: explain CSMA/CD in two lines (same exam and solution).",
    "2025 Moed B, Question 4 item 2: fixed versus exponential backoff range (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf (p. 9).",
    "2018 Moed A, Question 4 item 1: describe the CSMA/CA protocol of an access point (exam/67594_2018_1_1_1.pdf).",
    "2020 Moed B, Question 4 item 2: why CSMA/CD is not used in wireless, and CSMA/CA not in wired (exam/67594_2020_1_2_1.pdf).",
    "2019 Moed A, Question 4 item 6: slotted versus pure ALOHA, and what CSMA/CD solves (exam/67594_2019_1_1_1.pdf).",
    "2024 Moed A, Question 4 item 2: pure ALOHA with CSMA (no CD) and Ttrans > 5 Tprop, an attacker trying to maximise collisions; read the question text and reason from the danger window of Tprop (exam/67594_2024_2_1_1.pdf; no official solution in the folder).",
    "Exercise sheet 1 (exercises/ex1 (3).pdf), Question 4 parts A and B: hub cable lengths, minimum frame, goodput with a fifth unit, expected collisions with fixed and binary exponential backoff.",
    "Week 7 Recap (Recitations/Week 7 Recap.pdf): the 8-microsecond CSMA example, 1875 B and 491.52 m, the six-station p-persistent example, and backoff after three collisions.",
]

CHEATSHEET = [
    "CSMA: listen first; collisions remain because of Tprop (danger window = first Tprop after a start). Tprop = d / v of the FARTHEST pair; Ttrans = L / B.",
    "Persistence: 1-persistent (send at once when idle), non-persistent (back off randomly), p-persistent (send with probability p; N nodes: N p (1-p)^(N-1)).",
    "CSMA/CD: sense, send, listen while sending, abort on collision, 48-bit jam, exponential backoff. Detection takes up to 2 Tprop.",
    "Minimum frame: Ttrans > 2 Tprop, so Lmin = 2 x Tprop x B bits (/8 for bytes). Example: 6 km, 100 Mbps, 2e8 m/s: 750 B. 1.8 km, 1 Gbps, 2.4e8: 1875 B.",
    "Goodput (slot = 2 Tprop): S = (1-1/N)^(N-1); wasted slots = 1/S - 1; eta = Ttrans / (Ttrans + 2 Tprop (1/S - 1)); N large: 1/(1 + 2(e-1) a); slide 88: 1/(1+3a), simulation 1/(1+5a), a = PROP/TRANSP.",
    "Tprop = 0 with CSMA/CD: success iff at least one sends = 1 - (1-q)^n.",
    "Ethernet backoff: after the m-th collision K in {0..2^m - 1}, wait K x 512 bit times (51.2 us at 10 Mbps; K = 1023: 52 ms). P(two pick the same) = 1/2^m. E[X] for two units: fixed {0,1}: 2; BEB: 1.64.",
    "MAC address: 48 bits, hex pairs, unique, flat (portable), in the NIC; works on one link only. IP is hierarchical, end to end.",
    "WiFi: no collision detection (own signal drowns out; hidden terminal). CSMA/CA: idle for DIFS then send, else random backoff counting down only when idle, ACK after SIFS, no ACK: bigger backoff. RTS/CTS: AP broadcasts CTS, everyone else defers.",
    "Adding CSMA or CSMA/CD does NOT help slotted ALOHA (Ttrans > 2 Tprop), but DOES help pure ALOHA.",
]
