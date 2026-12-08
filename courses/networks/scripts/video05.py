from engine import *
from PIL import Image, ImageDraw
import math, re

L2 = "lectures/2 layers+broadcast.pptx.pdf"

VIDEO = {
    "id": "v05-sharing-one-wire",
    "number": 5,
    "label": "5a",
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Sharing one wire, part 1: TDMA, FDMA and ALOHA",
    "subtitle": "Part 1 of 2: the link layer, the multiple access problem, TDMA and FDMA, slotted and pure ALOHA (CSMA, Ethernet and WiFi follow in part 2)",
    "source": "Lecture 2, slides 34-48 and 68-75 (part 1 of 2; slides 76-103 are in part 2, video 5b)",
    "recitation": "Unit B: Recitations/Recitation 2.pdf and Recitation 3.pdf (ALOHA)",
}

# ---------------- helpers ----------------
def calc(title, lines, upto=None, note=None, y0=230, gap=None):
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

def bars(d, x0, y0, w, h, values, labels, color=CYAN, vmax=None, label_fmt=None, size=30, colors=None):
    vmax = vmax or max(values)
    n = len(values)
    bw = w / n
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3)
    for i, v in enumerate(values):
        hh = h * v / vmax
        c = colors[i] if colors else color
        d.rectangle([x0 + i * bw + bw * 0.15, y0 - hh, x0 + (i + 1) * bw - bw * 0.15, y0], fill=c)
        center_text(d, x0 + (i + 0.5) * bw, y0 + 32, str(labels[i]), size, INK)
        center_text(d, x0 + (i + 0.5) * bw, y0 - hh - 26, label_fmt(v) if label_fmt else f"{v:.3f}", size - 2, INK)

def table(d, x, y, colw, rows, size=34, rowh=None, head=PURPLE, colors=None):
    rowh = rowh or int(size * 1.9)
    for r, row in enumerate(rows):
        xx = x
        for c, cell in enumerate(row):
            col = head if r == 0 else (colors[c] if colors else INK)
            d.text((xx + 12, y + (rowh - size) / 2 - 4), str(cell), font=font(size, bold=(r == 0)), fill=col)
            xx += colw[c]
        y += rowh
        d.line([(x, y - 4), (x + sum(colw), y - 4)], fill=(51, 65, 85), width=2)
    return y

def p_trip(step):
    def p(d, im):
        legs = [("Taxi", "Honolulu to HNL airport"), ("Plane", "HNL to EWR"), ("Plane", "EWR to TLV"), ("Train", "TLV to Jerusalem")]
        text_block(d, (110, 190), "A trip from Honolulu to Jerusalem has four legs, each with a different mode of transport.", 40, INK, maxw=1700)
        for i, (m, r) in enumerate(legs):
            x = 110 + i * 440
            box(d, (x, 360, x + 400, 520), "", fill=(PALE_PU if i < step else CARD), outline=(PURPLE if i < step else (51, 65, 85)))
            center_text(d, x + 200, 410, m, 44, PURPLE, True)
            center_text(d, x + 200, 470, r, 30, INK, maxw=360)
            if i < 3:
                arrow(d, (x + 405, 440), (x + 435, 440), PURPLE, 4, head=14)
        if step >= 4:
            rows = [("passenger", "datagram (the packet)"), ("one leg of the trip", "one communication link"), ("transport mode (taxi, plane, train)", "link layer protocol (Ethernet, 802.11)"),
                    ("travel agent planning the trip", "routing algorithm")]
            y = 600
            for a, b in rows:
                d.text((150, y), a, font=font(38), fill=ORANGE)
                d.text((850, y), "=", font=font(38, True), fill=GREY)
                d.text((920, y), b, font=font(38, True), fill=INK)
                y += 80
    return p

def p_nic(d, im):
    for x, name in ((120, "Sending host"), (1100, "Receiving host")):
        box(d, (x, 220, x + 700, 800), "", fill=CARD, outline=(51, 65, 85))
        center_text(d, x + 350, 255, name, 36, GREY, True)
        box(d, (x + 60, 300, x + 640, 360), "Application, Transport, Network (software on the CPU)", fill=(22, 30, 46), outline=DIM, size=26, color=GREY)
        box(d, (x + 60, 450, x + 640, 560), "", fill=PALE_PU, outline=PURPLE)
        center_text(d, x + 350, 480, "NIC (network adapter card)", 32, PURPLE, True)
        center_text(d, x + 350, 525, "Link + Physical: hardware, software, firmware", 26, INK)
        arrow(d, (x + 350, 360), (x + 350, 440), GREY, 4, head=14)
    d.line([(420, 560), (420, 700), (1400, 700), (1400, 560)], fill=GREY, width=8)
    center_text(d, 910, 740, "the wire (or radio channel)", 32, GREY)
    # frame
    d.rectangle([520, 820, 1480, 900], fill=PALE_PU, outline=PURPLE, width=3)
    d.rectangle([520, 820, 680, 900], fill=PALE_OR, outline=ORANGE, width=3)
    d.rectangle([1320, 820, 1480, 900], fill=PALE_RE, outline=RED, width=3)
    center_text(d, 600, 860, "header", 28, ORANGE, True)
    center_text(d, 1000, 860, "datagram (the network layer packet)", 28, INK, True)
    center_text(d, 1400, 860, "check bits", 26, RED, True)
    text_block(d, (260, 833), "FRAME =", 40, PURPLE, True)

def p_collision(step):
    def p(d, im):
        d.line([(200, 600), (1720, 600)], fill=GREY, width=10)
        center_text(d, 960, 710, "ONE shared channel (a cable, or radio waves everybody hears)", 34, GREY)
        xs = [300, 700, 1100, 1500]
        for i, x in enumerate(xs):
            on = (step == 1 and i == 0) or (step == 2 and i in (0, 2))
            box(d, (x - 90, 360, x + 90, 470), f"Node {i + 1}", fill=(PALE_TE if on else CARD), outline=(TEAL if on else (51, 65, 85)), size=36, bold=on)
            d.line([(x, 470), (x, 600)], fill=(TEAL if on else DIM), width=5)
        if step == 1:
            arrow(d, (300, 540), (1650, 540), TEAL, 6, label="frame heard by everyone", label_size=34, label_offset=(0, -40))
            text_block(d, (110, 780), "One sender: the frame gets through.", 46, GREEN, True)
        if step == 2:
            d.ellipse([650, 500, 1150, 660], outline=RED, width=8)
            center_text(d, 900, 540, "COLLISION", 52, RED, True)
            text_block(d, (110, 780), "Two senders at once: all receivers hear garbage, and both frames are wasted.", 46, RED, True, maxw=1700)
    return p

def p_taxonomy(d, im):
    box(d, (640, 200, 1280, 290), "MAC protocols", fill=PALE_PU, outline=PURPLE, size=44, bold=True, color=PURPLE)
    box(d, (150, 420, 900, 520), "Centralized coordination", fill=PALE_TE, outline=TEAL, size=40, bold=True)
    box(d, (1020, 420, 1770, 520), "Random access", fill=PALE_OR, outline=ORANGE, size=40, bold=True)
    arrow(d, (860, 290), (520, 410), GREY, 4, head=14); arrow(d, (1060, 290), (1400, 410), GREY, 4, head=14)
    box(d, (150, 600, 520, 760), "Channel partitioning:\nTDMA, FDMA\n(fixed pieces)", fill=CARD, outline=(51, 65, 85), size=30)
    box(d, (540, 600, 900, 760), "Taking turns:\npolling, token\n(more to send, longer turn)", fill=CARD, outline=(51, 65, 85), size=28)
    center_text(d, 1395, 620, "channel not divided,\ncollisions allowed,\nrecover from them", 34, INK)
    center_text(d, 1395, 720, "slotted ALOHA, ALOHA,\nCSMA, CSMA/CD, CSMA/CA", 32, ORANGE, True)
    text_block(d, (150, 830), "This video: TDMA, FDMA, slotted ALOHA and pure ALOHA.  Part 2: CSMA and its relatives.", 38, GREY, maxw=1620)

def p_tdma(step):
    def p(d, im):
        text_block(d, (110, 190), "6 stations. Stations 1, 3 and 4 have frames. Stations 2, 5, 6 have nothing to send.", 40, INK, maxw=1700)
        x0, y0, sw = 150, 400, 130
        cols = {1: CYAN, 3: RED, 4: PURPLE}
        for rnd in range(2):
            for k in range(1, 7):
                x = x0 + (rnd * 6 + k - 1) * sw * 0.95 // 1
                used = k in cols
                d.rectangle([x, y0, x + sw * 0.9, y0 + 120], fill=(cols[k] if used else (22, 30, 46)), outline=(GREY if used else DIM), width=2)
                center_text(d, x + sw * 0.45, y0 + 60, str(k), 44, (BG if used else DIM), True)
        for rnd in range(2):
            xa = x0 + rnd * 6 * sw * 0.95
            d.line([(xa, y0 + 150), (xa + 6 * sw * 0.95 - 8, y0 + 150)], fill=ORANGE, width=5)
            center_text(d, xa + 3 * sw * 0.95, y0 + 190, "one round = 6 slots", 32, ORANGE)
        center_text(d, 1100, y0 - 40, "time ->", 30, GREY)
        if step >= 1:
            text_block(d, (110, 690), "Slot length = time to send one packet. Every station owns the same slot every round.", 40, INK, maxw=1700)
        if step >= 2:
            box(d, (110, 810, 1810, 960), "Channel 6 Mbps. Slots 2, 5 and 6 stay IDLE: 3 of 6 slots empty = 50 percent wasted. If only station 1 wanted to send, it would still get just one slot in six = 1 Mbps.", fill=PALE_RE, outline=RED, size=34)
    return p

def p_goodput_curve(d, im):
    N = 10
    x0, y0, w, h = 240, 820, 1150, 520
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - h)], fill=GREY, width=3)
    f = lambda p: N * p * (1 - p) ** (N - 1)
    pts = [(x0 + w * (i / 100), y0 - h * f(0.5 * i / 100) / 0.45) for i in range(0, 101)]
    d.line(pts, fill=ORANGE, width=6)
    px = x0 + w * (0.1 / 0.5)
    d.line([(px, y0), (px, y0 - h * f(0.1) / 0.45)], fill=GREEN, width=3)
    d.ellipse([px - 12, y0 - h * f(0.1) / 0.45 - 12, px + 12, y0 - h * f(0.1) / 0.45 + 12], fill=GREEN)
    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        center_text(d, x0 + w * v / 0.5, y0 + 34, str(v), 28, INK)
    center_text(d, x0 + w / 2, y0 + 80, "p = chance that each node sends in a slot (N = 10 nodes)", 30, GREY)
    center_text(d, x0 + 30, y0 - h - 40, "goodput", 30, GREY)
    text_block(d, (1450, 300), "Too small p: many EMPTY slots.", 36, CYAN, True, maxw=400)
    text_block(d, (1450, 420), "Too large p: many COLLISIONS.", 36, RED, True, maxw=400)
    text_block(d, (1450, 560), "Best p = 1/N = 0.1: goodput 0.387", 36, GREEN, True, maxw=400)

def p_outcomes(d, im):
    parts = [("success", 0.368, GREEN), ("empty", 0.368, CYAN), ("collision", 0.264, RED)]
    x = 200
    wtot = 1500
    for name, v, c in parts:
        d.rectangle([x, 420, x + wtot * v, 560], fill=c)
        center_text(d, x + wtot * v / 2, 490, f"{name}  {v * 100:.0f}%", 36, BG, True)
        x += wtot * v
    text_block(d, (110, 220), "Best case for many nodes (p = 1/N): what happens in a slot?", 42, INK, maxw=1700)
    text_block(d, (110, 620), "Exactly one sender: 1/e = 0.368.   Nobody sends: (1 - 1/N)^N, also about 1/e = 0.368.", 40, INK, maxw=1700)
    text_block(d, (110, 740), "Everything else is a collision: 1 - 2/e = 0.264.", 40, RED, True, maxw=1700)
    text_block(d, (110, 840), "Even at its best, slotted ALOHA wastes about 63 percent of the slots.", 42, ORANGE, True, maxw=1700)

def p_compare(d, im):
    bars(d, 300, 800, 700, 450, [0.368, 0.184], ["Slotted ALOHA\n(1/e)", "Pure ALOHA\n(1/(2e))"], ORANGE, 0.4, lambda v: f"{v * 100:.0f}%", 32, colors=[GREEN, PINK])
    text_block(d, (1150, 360), "Removing the synchronisation halves the best goodput.", 40, INK, True, maxw=640)
    text_block(d, (1150, 560), "Reason: a frame is exposed to collisions for two slots, not one.", 38, GREY, maxw=640)

def p_two_nets(step):
    def p(d, im):
        box(d, (110, 460, 410, 600), "Host C", fill=PALE_PU, outline=PURPLE, size=44, bold=True)
        box(d, (1450, 460, 1810, 600), "Host D\n(never sends)", fill=CARD, outline=(51, 65, 85), size=36)
        box(d, (650, 250, 1250, 420), "", fill=PALE_TE, outline=TEAL)
        center_text(d, 950, 290, "Upper network: Slotted ALOHA", 36, TEAL, True)
        center_text(d, 950, 360, "2 other nodes", 34, INK)
        box(d, (650, 640, 1250, 810), "", fill=PALE_OR, outline=ORANGE)
        center_text(d, 950, 680, "Lower network: Pure ALOHA", 36, ORANGE, True)
        center_text(d, 950, 750, "3 other nodes", 34, INK)
        arrow(d, (420, 500), (640, 350), TEAL, 5, label="prob p", label_size=30, label_offset=(-70, -30))
        arrow(d, (420, 570), (640, 700), ORANGE, 5, label="prob 1 - p", label_size=30, label_offset=(-50, 40))
        arrow(d, (1260, 340), (1440, 500), TEAL, 4); arrow(d, (1260, 720), (1440, 570), ORANGE, 4)
        text_block(d, (110, 880), "Every node, in every slot, sends with probability q. C sends one message to D. What is the chance it arrives?", 38, INK, maxw=1700)
    return p

def p_window(step):
    def p(d, im):
        text_block(d, (110, 190), "Pure ALOHA: frames start at any moment. Frame length = 1 (one slot time).", 40, INK, maxw=1700)
        x0, sc = 300, 400
        y = 520
        d.line([(x0, 700), (x0 + 3.2 * sc, 700)], fill=GREY, width=4)
        for t, lab in ((0.6, "t0 - 1"), (1.6, "t0"), (2.6, "t0 + 1")):
            d.line([(x0 + (t - 0.6) * sc, 690), (x0 + (t - 0.6) * sc, 710)], fill=GREY, width=3)
            center_text(d, x0 + (t - 0.6) * sc, 740, lab, 32, INK)
        d.rectangle([x0 + 1.0 * sc, 450, x0 + 2.0 * sc, 530], fill=PALE_TE, outline=TEAL, width=4)
        center_text(d, x0 + 1.5 * sc, 490, "my frame", 32, TEAL, True)
        if step >= 1:
            d.rectangle([x0 + 0.4 * sc, 560, x0 + 1.4 * sc, 630], fill=PALE_RE, outline=RED, width=3)
            center_text(d, x0 + 0.9 * sc, 595, "starts earlier: hits my start", 26, RED)
            d.rectangle([x0 + 1.8 * sc, 560, x0 + 2.8 * sc, 630], fill=PALE_RE, outline=RED, width=3)
            center_text(d, x0 + 2.3 * sc, 595, "starts later: hits my end", 26, RED)
        if step >= 2:
            d.line([(x0, 800), (x0 + 2 * sc, 800)], fill=ORANGE, width=6)
            center_text(d, x0 + sc, 850, "any other frame starting in this window of 2 slots collides", 34, ORANGE, True)
    return p

def p_slotcount(d, im):
    res = "CECSECESS"
    cols = {"C": (RED, PALE_RE), "E": (CYAN, CARD), "S": (GREEN, (20, 70, 55))}
    for i, r in enumerate(res):
        x = 230 + i * 170
        box(d, (x, 220, x + 150, 340), r, fill=cols[r][1], outline=cols[r][0], size=56, bold=True, color=cols[r][0])
        center_text(d, x + 75, 375, f"slot {i + 1}", 26, GREY)
    text_block(d, (110, 450), "3 successes, 3 collisions, 3 empty slots.", 42, INK)
    text_block(d, (110, 540), "Goodput = fraction of slots with a SUCCESSFUL transmission = 3/9 = 33 percent", 42, GREEN, True, maxw=1700)
    text_block(d, (110, 690), "Throughput = fraction of slots in which something was transmitted, successful or not = 6/9 = 67 percent", 42, ORANGE, True, maxw=1700)
    text_block(d, (110, 860), "Goodput is the useful part. Throughput minus goodput is the part wasted on collisions.", 40, INK, maxw=1700)

def p_osi(d, im):
    rows = [("#", "Layer", "Data unit", "Function", "Examples"),
            ("7", "Application", "Data", "High-level APIs (a GET request)", "DNS, HTTP"),
            ("6", "Presentation", "Data", "Translation, e.g. encryption", ""),
            ("5", "Session", "Data", "Manage a continuous session", ""),
            ("4", "Transport", "Segment", "Delivery between points (acks)", "TCP, UDP"),
            ("3", "Network", "Packet", "Addressing and routing", "IP"),
            ("2", "Data link", "Frame", "Frames between two nodes", "MAC"),
            ("1", "Physical", "Bit", "Raw bits over a medium", "Wi-Fi (radio)")]
    table(d, 110, 200, [90, 330, 270, 760, 330], rows, size=36, rowh=70)
    d.rounded_rectangle([100, 620, 1810, 688], radius=14, outline=ORANGE, width=4)
    text_block(d, (110, 800), "This video lives at layer 2: the FRAME is the data unit, and the channel is shared.", 40, ORANGE, True, maxw=1700)
    text_block(d, (110, 900), "Recitation 2 lists the layers like this (7, or 5 if you merge 5-7).", 34, GREY, maxw=1700)

def small_bullets(title, items, size=40):
    def f(ctx):
        im, d = base(ctx, title)
        y = 190
        for it in items:
            d.ellipse([100, y + size * 0.45, 116, y + size * 0.45 + 16], fill=PURPLE)
            y = text_block(d, (140, y), it, size, INK, maxw=W - 300) + 16
        return im
    return f


# ---------------- scenes ----------------
S = Scene
SCENES = []

# ===== Welcome
SCENES += [
    S(title_card(VIDEO), "This is video five A of the course Introduction to Communication Networks, and it is part one of two videos about sharing one wire. "
      "Today we meet the multiple access problem, the simple schemes called TDMA and FDMA, and the famous random protocols called slotted ALOHA and pure ALOHA. "
      "Part two, video five B, comes next and continues with CSMA, Ethernet and WiFi. Video six starts only after that.", chapter="Welcome", pause=1.0),
    S(bullets("Hook: everybody talks at once", [
        "Your home WiFi has 20 devices on one radio channel",
        "If two of them transmit at the same instant, nobody understands either",
        "There is no boss telling the devices who goes next",
        "How can a group share one channel with no one in charge, and how efficient can it be?"]),
      "Here is the question for this video. Your home WiFi has twenty devices on one radio channel. If two of them transmit at the same instant, nobody understands either of them. "
      "And there is no boss telling the devices who goes next. So how can a group of devices share one channel with nobody in charge? And how efficient can that ever be? "
      "At the end you will be able to compute the answer: the best simple random protocol uses only about thirty-seven percent of the channel."),
    S(bullets("Where we are", [
        "Layer 2: the Link layer (video 3 introduced the layers)",
        "Video 4 gave us the probability toolkit, and we use it right now",
        "Running story: your laptop opens a web page over WiFi, sharing the air with every other device",
        "The first job of the link layer is: who may transmit, and when?",
        "This is part 1 of 2. Part 2 (video 5b) covers CSMA, CSMA/CD, Ethernet and WiFi"]),
      "Where are we? We are at layer two, the link layer. Video three introduced the layers, and video four gave us a probability toolkit, which we will use constantly today. "
      "In our running story your laptop opens a web page over WiFi, and the radio channel is shared with every other device nearby. "
      "The first job of the link layer is to decide who may transmit, and when. This video is part one of two. Part two, video five B, covers listening before talking: CSMA, Ethernet and WiFi."),
]

# ===== What you need first
SCENES += [
    S(bullets("What you need first", [
        "Link layer = layer 2: moves a packet from one node to the NEXT node on the same network",
        "Its unit of data is the FRAME. A frame carries a packet (also called a datagram)",
        "Transmission time T = L / B: frame size in bits divided by bandwidth in bits per second",
        "  30 bits at 5 bits per second: 30 / 5 = 6 seconds. (Bandwidth B is bits per second, NOT the speed of the signal)",
        "  1500 bytes = 12,000 bits at 100 Mbps: 12,000 / 100,000,000 = 0.12 ms",
        "Probability toolkit from video 4"]),
      "Let's recap what we need. The link layer is layer two. It moves a packet from one node to the next node on the same network. Its unit of data is the frame, which carries a packet, also called a datagram. "
      "From video one: transmission time equals the size in bits divided by the bandwidth. A frame of thirty bits on a five bit per second link takes thirty over five, six seconds. A real frame of fifteen hundred bytes, which is twelve thousand bits, on a hundred megabit per second link takes only point one two milliseconds. "
      "We call this time T, and it will be our slot length. Careful: bandwidth means bits per second. It is not the propagation speed of the signal.", chapter="Need first"),
    S(calc("Toolkit from video 4", [
        ("Independent events multiply:  P(A and B) = P(A) x P(B).", INK, 42),
        ("Exactly ONE of N senders, each sending with probability p:", INK, 42),
        ("          N x p x (1 - p)^(N-1)", ORANGE, 52),
        ("Geometric: if each try succeeds with probability P, the expected number of tries is 1 / P.", INK, 42),
        ("Law of total probability: split into cases, multiply, add.", INK, 42),
        ("(1 - 1/N)^(N-1) is 0.5, 0.444, 0.422, 0.387, 0.370 for N = 2, 3, 4, 10, 100.  Limit: 1/e = 0.368.", GREEN, 40)]),
      "And from video four we need four tools. Independent events multiply. The chance that exactly one of N senders transmits, when each sends with probability p, is N times p times one minus p to the power N minus one. "
      "If each try succeeds with probability P, the expected number of tries is one over P. And the law of total probability: split into cases, multiply, and add. "
      "We also saw that one minus one over N, to the power N minus one, settles at about point three six eight, one over e. Today we find out why that number is so important."),
    S(custom("The layer table again (recitation 2, slides 4-6)", p_osi),
      "One more recap, from the first recitation: the layer table from video three. There are seven layers, or five if you merge the top three. Each layer has its own data unit: a bit at layer one, a frame at layer two, a packet at layer three, a segment at layer four. "
      "Examples: DNS and HTTP at the application layer, TCP and UDP at transport, IP at the network layer, and MAC at the data link layer. The recitation lists WiFi at layer one, which is a simplification, because WiFi's NIC covers both the physical and the link layer. "
      "Today we live at layer two."),
]

# ===== The link layer and the NIC
SCENES += [
    S(bullets("Some terminology (slide 36)", [
        "End hosts and relays (routers, switches) are NODES",
        "A communication channel between adjacent nodes is a LINK:",
        "  wired links, wireless links, and logical links (broadcast domains)",
        "A layer-2 packet is a FRAME. It encapsulates a datagram (a network-layer packet)",
        "The data-link layer is responsible for moving a datagram from one node to an ADJACENT node over a link"]),
      "Now the link layer itself. Some terminology from slide thirty-six. End hosts and relays, meaning routers and switches, are all called nodes. A communication channel that connects adjacent nodes along a path is a link. "
      "Links can be wired, wireless, or logical links, which means broadcast domains, a term we will meet in a moment. A layer two packet is called a frame, and it encapsulates a datagram, which is the network layer's packet. "
      "The key sentence: the data-link layer is responsible for transferring a datagram from one node to an adjacent node over a link.", chapter="Link layer"),
    S(custom("Transportation analogy (slide 37)", p_trip(1)),
      "Slide thirty-seven gives a lovely analogy. You want to travel from Honolulu to Jerusalem. The trip has four legs: a taxi from Honolulu to the airport, a plane to Newark, another plane to Tel Aviv, and a train to Jerusalem. "
      "Each leg uses a different mode of transport with different rules, and the traveller does not care. In the same way, one datagram may cross Ethernet on the first link, and 802.11 WiFi on the next."),
    S(custom("Transportation analogy (slide 37)", p_trip(4)),
      "Here is the mapping. The passenger is the datagram. Each leg of the trip is one communication link. The mode of transport, taxi, plane or train, is the link layer protocol. "
      "And the travel agent who plans the whole route is the routing algorithm, which belongs to the network layer. Each link protocol provides different services: for example, it may or may not provide reliability over that link."),
    S(bullets("Services of a single link (slide 38)", [
        "1. Link access and addressing: the channel is a shared medium, so frames carry MAC addresses of source and destination (NOT the same as IP addresses)",
        "2. Reliable delivery between adjacent nodes: error detection and correction, retransmissions (to be revisited)",
        "  Seldom used on low-error links (fiber, some twisted pair). Wireless links have high error rates",
        "3. ... and more services (the slide leaves this open)"]),
      "What services can a single link offer? Slide thirty-eight lists them. First, link access and addressing. If the channel is shared, each frame must say who it comes from and who it is for, using a MAC address. A MAC address is not an IP address; we meet it properly in part two. "
      "Second, reliable delivery between adjacent nodes, with error detection, error correction and retransmissions. This is rarely used on links with few errors, such as fiber, but wireless links have high error rates, so it matters there. We will revisit it. "
      "And the slide leaves a third service open."),
    S(slide_image(L2, 39, "The link layer lives in the NIC: the network interface card (also called adaptor).", "Where is the link layer implemented? (slide 39)"),
      "Where does the link layer live? In every host, in a piece of hardware called the adaptor, or network interface card, abbreviated NIC. It might be an Ethernet card, or a WiFi card. "
      "The NIC implements both the link layer and the physical layer. It attaches to the host's system bus, and it is a combination of hardware, software and firmware. "
      "So when you buy a laptop, the WiFi chip inside it is the NIC. The upper layers, application, transport and network, run as software on the CPU."),
    S(custom("Adaptors communicating (slide 40)", p_nic),
      "How do two NICs talk? On the sending side, the NIC takes the datagram from the network layer and encapsulates it in a frame: it adds a header, adds error-checking bits, and may do reliable data transfer. "
      "On the receiving side, the NIC looks for errors, extracts the datagram from the frame, and passes it up to the network layer. "
      "That is the whole job on a single link. The hard part, the subject of this video and the next, is what happens when many NICs share the same wire."),
]
SCENES += pause_question(
    "Which statement about a frame is correct?",
    ["A frame is a transport-layer segment", "A frame carries a datagram plus a link-layer header and check bits",
     "A frame is only used on wireless links", "A frame travels end to end across the Internet unchanged"], 1,
    "A frame is the layer-2 packet: header + datagram + error-check bits. It only travels over ONE link; the next link builds a new frame.",
    "Quick check. Which statement about a frame is correct? A: a frame is a transport-layer segment. B: a frame carries a datagram plus a link-layer header and check bits. C: a frame is only used on wireless links. D: a frame travels end to end across the Internet unchanged.",
    "The answer is B. A frame is the layer two packet. It wraps a datagram with a header and check bits, and it only travels over one link. The next link builds a brand new frame.")

# ===== Multiple access
SCENES += [
    S(custom("The multiple access problem (slide 41)", p_collision(1)),
      "Now the main problem of the video. Imagine a single shared broadcast channel: a cable, or the radio waves in a room. Everything one node sends is heard by all the others. "
      "The analogy is a classroom. If one student speaks, everybody hears. If two students speak at once, nobody understands anything. "
      "Here node one is alone, so its frame gets through.", chapter="Multiple access"),
    S(custom("The multiple access problem (slide 41)", p_collision(2)),
      "Now node three also transmits. The signals overlap and every receiver hears garbage. This is called a collision: a node receives two or more signals at the same time. Both frames are wasted. "
      "A multiple access protocol is a distributed algorithm that decides how nodes share the channel, in other words, when a node may transmit. "
      "And there is a catch: the nodes can only coordinate by using the channel itself. There is no separate side channel for saying whose turn it is."),
    S(slide_image(L2, 42, "Bus: all nodes in one collision domain. Star with an active switch: nodes do not collide.", "Wired broadcast domains (slide 42)"),
      "Where does this happen in practice? In wired networks, the old bus topology, popular until the mid nineteen-nineties, had all computers on one coaxial cable. They were all in the same collision domain: they could collide with each other. "
      "Today the star topology prevails. An active switch sits in the center, and each connection runs its own separate Ethernet protocol, so nodes do not collide with each other. Switches come in the next lecture. "
      "But the rules of sharing are still the foundation, and they live on in WiFi."),
    S(slide_image(L2, 43, "Left: A hears B, B hears C, but A and C cannot hear each other (mountain). Right: signals fade with distance.", "Wireless broadcast domains (slide 43)"),
      "Wireless is trickier. In this picture A and B hear each other, and B and C hear each other, but the mountain blocks A from C. They cannot hear each other, even though both can reach B. "
      "On the right, the signal strength from A falls with distance, and the signal from C rises as you get close to C: this is called fading, or attenuation. "
      "These effects make wireless sharing harder, and we come back to the hidden terminal problem in part two."),
    S(bullets("The ideal multiple access protocol (slide 44)", [
        "Broadcast channel of rate R bits per second. We wish:",
        "1. One node wants to send: it can send at the full rate R",
        "2. M nodes want to send: each gets an average rate R / M",
        "3. Fully decentralized: no special node coordinates the transmissions",
        "4. No synchronisation of clocks or slots",
        "5. Simple"]),
      "What would a perfect protocol look like? Slide forty-four lists five wishes for a channel of rate R bits per second. One: when only one node wants to send, it can use the full rate R. "
      "Two: when M nodes want to send, each gets on average R divided by M. With a ten megabit channel and five active nodes, that is two megabits each. "
      "Three: fully decentralized, no special node in charge. Four: no synchronisation of clocks or slots. And five: simple. No real protocol gets all five, so protocols make trade-offs."),
    S(custom("MAC protocols: a taxonomy (slide 45)", p_taxonomy),
      "Protocols for this job are called MAC protocols, for media access control, and there are two broad classes. "
      "Centralized coordination divides the channel up in advance. Channel partitioning cuts it into pieces, such as time slots or frequencies, and gives each node exclusive use of a piece. Taking turns lets nodes with more to send take longer turns. "
      "Random access does not divide the channel at all. It allows collisions, and recovers from them. We start with the partitioning protocols, TDMA and FDMA, then move on to random access."),
]

# ===== TDMA and FDMA
SCENES += [
    S(custom("TDMA: time division multiple access (slide 46)", p_tdma(0)),
      "TDMA, time division multiple access, is like a classroom where the teacher gives each student exactly one minute per round, in order. Access to the channel is organised in rounds. "
      "Each station gets a fixed-length slot in each round. The slot length is the time to transmit one packet. And if a station has nothing to send, its slot goes idle. "
      "In the slide's example there are six stations. Stations one, three and four have packets, so slots one, three and four are used, while slots two, five and six stay empty.",
      chapter="TDMA, FDMA"),
    S(custom("TDMA: time division multiple access (slide 46)", p_tdma(2)),
      "Now the numbers. Suppose the channel runs at six megabits per second. Three of the six slots are empty, so half of the capacity is wasted. "
      "Worse, if only station one has data, it still gets only its own slot in every round, which means one sixth of the channel, one megabit per second, while the other five slots go unused. "
      "TDMA is perfectly fair and has no collisions at all, but it violates wish number one: a single active node cannot use the full rate."),
    S(slide_image(L2, 47, "Each station has a fixed frequency band; unused bands go idle.", "FDMA: frequency division multiple access (slide 47)"),
      "FDMA, frequency division multiple access, does the same thing in frequency instead of time. The channel's spectrum is divided into frequency bands, and each station is assigned a fixed band. "
      "Think of radio stations: each one broadcasts on its own frequency, and they never interfere. The same six-station example applies: bands one, three and four carry data, and bands two, five and six sit idle. "
      "Again no collisions, but again wasted capacity, because unused bands cannot be lent to a busy station."),
    S(bullets("TDMA and FDMA against the ideal", [
        "Good: no collisions, perfectly fair, predictable",
        "Bad: unused slots or bands are wasted",
        "Bad: one busy node can use only R / N, even if everybody else is silent (breaks wish 1)",
        "Needs a fixed, known set of stations (and TDMA also needs synchronised clocks)",
        "Idea: let nodes just try, and recover from collisions: RANDOM ACCESS"]),
      "Let's compare these with the ideal. The good side: no collisions, perfect fairness, predictable timing. The bad side: unused slots or bands are wasted, and a single busy node can only use one N-th of the channel, even if everybody else is silent. "
      "They also need a fixed, known set of stations, and TDMA needs synchronised clocks. "
      "This suggests a different idea: why not just let nodes try, and recover from collisions when they happen? That is random access."),
]
SCENES += pause_question(
    "A 12 Mbps channel uses TDMA with 6 stations. Only station 2 has data to send. What rate can it achieve?",
    ["12 Mbps", "6 Mbps", "2 Mbps", "0 Mbps"], 2,
    "It owns only 1 of 6 slots per round: 12 / 6 = 2 Mbps. The other 5 slots stay idle.",
    "Pause and think. A twelve megabit per second channel uses TDMA with six stations. Only station two has data to send. What rate can it achieve?",
    "The answer is C, two megabits per second. It owns one slot out of six in every round, so twelve divided by six is two. The five other slots stay idle, which is exactly the waste we want to avoid.")

# ===== Slotted ALOHA
SCENES += [
    S(bullets("Random access protocols (slide 48)", [
        "A node with a packet transmits at the FULL channel rate R, with no prior coordination",
        "If two or more nodes transmit: a COLLISION",
        "A random access protocol says how to DETECT collisions and how to RECOVER (e.g. delayed retransmission)",
        "Examples: slotted ALOHA, ALOHA, CSMA, CSMA/CD, CSMA/CA",
        "History: ALOHA, 1968, radio between the Hawaiian islands. Terminals share one frequency to the mainframe"]),
      "Random access protocols, slide forty-eight. A node with a packet simply transmits at the full channel rate R, with no prior coordination. If two or more nodes transmit, that is a collision. "
      "The protocol must say how to detect a collision, and how to recover from it, for example by retransmitting after a random delay. "
      "The examples are slotted ALOHA, ALOHA, CSMA, CSMA/CD and CSMA/CA. ALOHA is the ancestor of almost all of them: it was built in nineteen sixty-eight to connect terminals across the Hawaiian islands, which shared one radio frequency to the mainframe.",
      chapter="Slotted ALOHA"),
    S(bullets("Slotted ALOHA: the assumptions (slide 70)", [
        "All frames have the same size",
        "Time is divided into equal slots; one slot = the time to send one frame, T = L / B",
        "Nodes start transmitting only at the beginning of a slot",
        "Nodes are synchronised, so they agree where the slots begin",
        "If two or more nodes transmit in a slot, all nodes detect the collision"]),
      "Slotted ALOHA makes five assumptions. All frames have the same size. Time is divided into slots, each exactly long enough to send one frame. Nodes may start transmitting only at the beginning of a slot. "
      "The nodes are synchronised, so they all agree where the slots begin. And if two or more nodes transmit in the same slot, every node detects the collision. "
      "The recitation adds three more simplifications. A node that gets a frame in the middle of a slot waits and sends it at the beginning of the next slot. Propagation delay is ignored, so signals arrive instantly. And a node learns about a collision when it finishes transmitting. Channel noise is ignored too."),
    S(bullets("Slotted ALOHA: the operation (slide 70)", [
        "A node with a fresh frame transmits it in the next slot",
        "No collision: the frame is delivered, and the node may send a new frame in the next slot",
        "Collision: the node retransmits the frame in each subsequent slot with probability p, until success",
        "The random choice stops the colliding nodes from colliding again and again"]),
      "Here is the operation. When a node gets a fresh frame, it transmits it in the next slot. If there is no collision, the frame is delivered, and the node can send a new frame in the next slot. "
      "If there is a collision, the node retransmits the frame in each following slot, but only with probability p. That coin flip is the key. If both colliding nodes retransmitted immediately, they would collide forever. "
      "With a random coin, sooner or later one of them transmits alone."),
    S(slide_image(L2, 71, "Slot results: C E C S E C E S S  (C = collision, E = empty, S = success).", "Slotted ALOHA in action (slide 71)"),
      "Here is the slide's example with three nodes over nine slots. In the first slot all three transmit: collision, C. In slot two nobody transmits: empty, E. In slot three nodes one and two transmit: collision. "
      "In slot four only node two transmits: success, S. Slot five is empty. Slot six has nodes one and three: collision. Slot seven is empty. In slot eight node one succeeds, and in slot nine node three succeeds."),
    S(custom("Counting slots: goodput and throughput", p_slotcount),
      "Let's count. Of the nine slots there are three successes, three collisions, and three empty slots. This lets us define two words from slide seventy-two. "
      "Goodput is the long-run fraction of slots that carry a successful transmission: here three out of nine, thirty-three percent. "
      "Throughput is the long-run fraction of slots in which something was transmitted, successful or not: here six out of nine. Goodput is the useful part. The difference between them is the part wasted on collisions. "
      "The recitation writes goodput with the Greek letter eta: the useful transmission time divided by the total time, a number between zero and one. Be careful: these definitions are for many nodes that all have many frames to send."),
    S(bullets("Slotted ALOHA: pros and cons", [
        "Pro: a single active node can send continuously at the full rate R",
        "Pro: highly decentralized, only the slot times must be in sync",
        "Pro: simple",
        "Con: collisions waste slots",
        "Con: empty slots waste time",
        "Con: nodes may be able to detect a collision in less than a slot",
        "Con: clock synchronisation is needed"]),
      "What are the pros and cons? On the plus side, a single active node can send continuously at the full rate, which TDMA could not do. It is highly decentralized, only slot times need to be in sync, and it is simple. "
      "On the minus side: collisions waste slots, empty slots waste time, nodes might detect a collision in less than a whole slot, which would be faster, and clocks must be synchronised. "
      "The next question is the important one: how much is wasted, exactly?"),
]
SCENES += [
    S(calc("Slotted ALOHA goodput (slide 73)", [
        ("N nodes, all always have frames to send.", INK, 44),
        ("In each slot, each node transmits with probability p, independently.", INK, 44),
        ("P(a GIVEN node succeeds) = p x (1 - p)^(N-1)", ORANGE, 48),
        ("      (it sends, and all the other N-1 nodes stay quiet)", GREY, 38),
        ("P(SOME node succeeds) = N x p x (1 - p)^(N-1)", GREEN, 52),
        ("      (N disjoint cases, one per node, so we add them)", GREY, 38),
        ("This is also the goodput:  fraction of slots with a success.", INK, 44)]),
      "Now the central calculation, slide seventy-three. We have N nodes, all with frames to send. In each slot, each node transmits with probability p, independently. "
      "A given node succeeds if it transmits, which has probability p, and all the other N minus one nodes stay quiet, each with probability one minus p. So the chance is p times one minus p to the power N minus one. "
      "Some node succeeds if exactly one node transmits. There are N such cases, one per node, and they cannot happen together, so we add them up: N times p times one minus p to the N minus one. "
      "The recitation says it with expected time: a slot carries useful time T with probability P and zero otherwise, so the expected useful time is T times P, and dividing by the slot length T leaves just P. "
      "Important for the exam: this is the goodput of slotted ALOHA, and it is the base of every ALOHA question.",
      exam="ALOHA questions: 2019B, 2020B, 2023A, 2024B"),
    S(calc("How does the goodput depend on p? (N = 3 nodes)", [
        ("goodput(p) = 3 x p x (1 - p)^2", ORANGE, 46),
        ("p = 0.1:      3 x 0.1 x 0.81  = 0.243", INK, 44),
        ("p = 1/3:      3 x 0.333 x 0.444  = 0.444      <- the best", GREEN, 44),
        ("p = 0.6:      3 x 0.6 x 0.16  = 0.288", INK, 44),
        ("p = 0.9:      3 x 0.9 x 0.01  = 0.027", RED, 44),
        ("Everyone eager (p large): constant collisions.  Everyone shy (p small): empty slots.", PURPLE, 40)],
        note="A middle value of p works best. Its location: p = 1/N."),
      "How does this depend on p? Take three nodes. If p is point one, the goodput is three times point one times point eight one, which is point two four three. "
      "If p is one third, it is point four four four. If p is point six, it drops to point two eight eight. And if p is point nine, everybody is eager, there are collisions all the time, and the goodput is only point zero two seven. "
      "So a middle value is best: if p is too small the slots stay empty, and if p is too big there are too many collisions."),
    S(custom("Goodput against p (N = 10 nodes)", p_goodput_curve),
      "Here is the whole curve for ten nodes. It rises while p is small, because there are fewer empty slots. It peaks at p equal to point one, with goodput point three eight seven. And then it falls, because collisions take over. "
      "The peak is exactly at p equal to one over N. On average, one node transmits per slot. That is the sweet spot."),
    S(calc("Finding the best p (the derivative)", [
        ("goodput(p) = N p (1 - p)^(N-1)", INK, 46),
        ("d/dp = N (1 - p)^(N-1) - N p (N - 1)(1 - p)^(N-2)", INK, 42),
        ("      = N (1 - p)^(N-2) x [ (1 - p) - (N - 1) p ]", INK, 42),
        ("      = N (1 - p)^(N-2) x (1 - N p)", ORANGE, 46),
        ("The derivative is zero when  1 - N p = 0, that is:", INK, 42),
        ("                p* = 1 / N", GREEN, 56),
        ("(Check: N = 10 gives p* = 0.1, as in the graph.)", GREY, 38)]),
      "Let's find the peak with a derivative. The derivative of N times p times one minus p to the N minus one is N times one minus p to the N minus one, minus N times p times N minus one times one minus p to the N minus two. "
      "Factor out N times one minus p to the N minus two, and what remains is one minus p, minus N minus one times p. That simplifies to one minus N times p. "
      "The derivative is zero when one minus N p equals zero, so p star equals one over N. For ten nodes, that is point one, exactly as in the graph."),
    S(calc("How good is p* = 1/N? The limit 1/e", [
        ("Goodput at p* = (1 - 1/N)^(N-1)", INK, 46),
        ("N = 2:  0.500       N = 3:  0.444       N = 5:  0.410", ORANGE, 44),
        ("N = 10: 0.387       N = 100: 0.370      N = very large: 0.368", ORANGE, 44),
        ("Limit as N goes to infinity:  1 / e = 0.368   (e = 2.718, the number from video 4)", GREEN, 46),
        ("Slotted ALOHA is efficient at most about 37 percent of the time.", RED, 46)],
        note="Why 1/e? (1 - 1/N)^N approaches 1/e as N grows. That is a standard limit; you do not have to prove it."),
      "How good is this best choice? Put p equal to one over N into the formula and the goodput becomes one minus one over N, to the N minus one. "
      "For two nodes, point five. For five nodes, point four one. For ten, point three eight seven. For a hundred, point three seven. And as the number of nodes goes to infinity, it settles at one over e, point three six eight. "
      "The fact that one minus one over N, to the power N, tends to one over e is a standard limit, and you can quote it. "
      "So at best, the channel is used for useful transmissions only thirty-seven percent of the time. That is the headline result of slotted ALOHA.",
      exam="Slotted ALOHA max goodput 1/e = 37%"),
    S(custom("At the best p: what happens in a slot?", p_outcomes),
      "Where does the rest go? With p equal to one over N and many nodes, the chance that exactly one node transmits is one over e, thirty-seven percent. The chance that nobody transmits is one minus one over N to the N, also about thirty-seven percent. "
      "Everything else is a collision: about twenty-six percent. So the wasted part is split into thirty-seven percent empty slots and twenty-six percent collisions. "
      "Notice that goodput is the fraction of successful slots, which is thirty-seven percent, and it is not the fraction of collisions."),
    S(calc("Second view: expected slots per delivered frame", [
        ("Each slot succeeds with probability P = N p (1 - p)^(N-1).", INK, 44),
        ("Slots until the next success ~ Geometric(P), so the expected number of slots is 1 / P.", INK, 44),
        ("Useful time per delivered frame = 1 slot, out of 1/P slots in total:", INK, 44),
        ("          goodput = 1 / (1/P) = P", GREEN, 52),
        ("At the best p: P = 1/e, so e = 2.72 slots are spent per delivered frame.", ORANGE, 44),
        ("Each of the N nodes gets on average  goodput / N  of the channel.", INK, 44)]),
      "There is a second way to see the same result, used in recitation two. Each slot succeeds with probability P. The number of slots until the next success is geometric, so on average one over P slots. "
      "Of those one over P slots, exactly one is useful, so the goodput is one divided by one over P, which is just P. "
      "At the best p, P is one over e, so the network spends about two point seven two slots for each frame it delivers. And each of the N nodes gets on average a share of one over N of the goodput."),
]
SCENES += pause_question(
    "Four nodes each transmit in a slot with probability 1/4. What fraction of slots carries a successful frame?",
    ["1/4", "27/64 (about 0.42)", "3/4", "1/e = 0.37"], 1,
    "N p (1-p)^(N-1) = 4 x 1/4 x (3/4)^3 = 27/64 = 0.42. Here p = 1/N, so this is the best p; 1/e is only the limit for MANY nodes.",
    "Pause and think. Four nodes each transmit in a slot with probability one quarter. What fraction of slots carries a successful frame?",
    "The answer is B, twenty-seven sixty-fourths, about point four two. Plug in N equals four and p equals one quarter: four times one quarter times three quarters cubed. "
    "That is the best p for four nodes. The one over e value of point three seven is only the limit for very many nodes, so it is not the right answer here.")

# ===== Pure ALOHA
SCENES += [
    S(slide_image(L2, 74, "A frame in the slot starting at t0 collides with frames starting in [t0 - 1, t0 + 1].", "Pure (unslotted) ALOHA (slide 74)"),
      "Slotted ALOHA needs synchronised clocks, and that is expensive. Pure ALOHA, also called unslotted ALOHA, removes the synchronisation. Each host behaves as if it ran slotted ALOHA, sending with probability p in each of its own slots, but now every host has its own clock. "
      "The cost is a higher collision probability. A frame sent in a slot that starts at time t zero collides with other frames starting anywhere in the window from t zero minus one slot to t zero plus one slot.",
      chapter="Pure ALOHA"),
    S(custom("Why the vulnerable window is two slots", p_window(1)),
      "Here is the picture, with the frame length equal to one. My frame, in teal, starts at t zero. A frame that started earlier, up to one slot earlier, would still be on the air when my frame starts: it overlaps the start of my frame. "
      "A frame that starts later, up to one slot later, would overlap the end of my frame.", chapter=None),
    S(custom("Why the vulnerable window is two slots", p_window(2)),
      "So any other frame that starts in a window of two slots, one before and one after, destroys mine. In slotted ALOHA this window was just one slot, the slot itself. "
      "That is the whole difference, and it is why Pure ALOHA is worse. Important for the exam: the vulnerable period of pure ALOHA is two frame times. Many exam questions test exactly this.",
      exam="Pure ALOHA vulnerable period = 2 frame times"),
    S(calc("Pure ALOHA goodput (slide 75)", [
        ("P(a node succeeds) = P(it transmits) x P(no other node starts in [t0 - 1, t0 + 1])", INK, 40),
        ("      = p x P(no other in [t0 - 1, t0]) x P(no other in [t0, t0 + 1])", INK, 40),
        ("      = p x (1 - p)^(N-1) x (1 - p)^(N-1)", ORANGE, 46),
        ("      = p (1 - p)^(2 (N-1))", ORANGE, 50),
        ("Goodput (some node succeeds) = N p (1 - p)^(2 (N-1))", GREEN, 50),
        ("Derivative zero at  p* = 1 / (2N - 1).   N = 10:  p* = 1/19, goodput 0.199", INK, 42),
        ("Many nodes (N to infinity):  goodput = 1 / (2e) = 0.184", RED, 50)]),
      "Now the calculation, slide seventy-five. A node succeeds if it transmits, with probability p, and no other node starts in the window from t zero minus one to t zero plus one. We split this window into two halves. "
      "In each half, each of the other N minus one nodes stays quiet with probability one minus p. So the success probability for a node is p times one minus p to the power two times N minus one. "
      "For some node, multiply by N. Taking a derivative gives the best p equal to one over two N minus one, and in the limit of many nodes the best goodput is one over two e, which is point one eight four. "
      "Even worse than slotted ALOHA.",
      exam="Pure ALOHA goodput 1/(2e) = 18%"),
    S(custom("Slotted against pure ALOHA", p_compare),
      "So the price for removing synchronisation is that the best goodput drops from thirty-seven percent to eighteen percent: exactly half. "
      "Pure ALOHA wastes more than eighty percent of the channel. That is why real systems move beyond ALOHA: in part two we will see CSMA, where nodes listen before talking."),
]
SCENES += pause_question(
    "Pure ALOHA with N = 3 nodes, each sending with probability p = 0.1. What is the probability that SOME node succeeds in a slot?",
    ["3 x 0.1 x 0.9^2 = 0.243", "3 x 0.1 x 0.9^4 = 0.197", "0.1 x 0.9^4 = 0.066", "1/(2e) = 0.184"], 1,
    "Pure: N p (1-p)^(2(N-1)) = 3 x 0.1 x 0.9^4 = 0.197. Option A is the SLOTTED formula, and C is for one given node only.",
    "Pause and think. Pure ALOHA with three nodes, each sending with probability point one. What is the probability that some node succeeds? Option A: three times point one times point nine squared. Option B: three times point one times point nine to the fourth. Option C: point one times point nine to the fourth. Option D: one over two e.",
    "The answer is B, about point one nine seven. For pure ALOHA the exponent is two times N minus one, which is four. Option A is the slotted formula. Option C is the success probability of one given node, not of some node. And option D is only the limit for very many nodes.")

# ===== Worked examples
SCENES += [
    S(calc("From binomial to Poisson (recitation 3)", [
        ("Binomial model: N nodes, each sends with probability p per slot.", INK, 42),
        ("Poisson model: very many nodes in total, frames arrive at average rate g per second.", INK, 42),
        ("Let G = g x T: the average number of frames per slot or frame time.", ORANGE, 46),
        ("P(k frames in time T) = G^k e^(-G) / k!", INK, 44),
        ("Slotted: P(exactly 1) = G e^(-G).  Maximum at G = 1:  1/e = 0.368.", GREEN, 44),
        ("Pure: window 2T, so P(none in window) = e^(-2G).  Goodput = G e^(-2G).", GREEN, 44),
        ("d/dG:  e^(-2G) (1 - 2G) = 0, so G = 1/2.  Maximum = 1/(2e) = 0.184.", GREEN, 44)],
        note="Same answers as the binomial model: with N p = G and N large, (1 - p)^N is about e^(-G)."),
      "The recitation also uses a second model of the same protocols, the Poisson model. Instead of N nodes each sending with probability p, we have very many nodes in total, whose frames arrive at an average rate g per second. "
      "Let G be g times T, the average number of frames per frame time. The number of frames in a time T is Poisson with parameter G. "
      "For slotted ALOHA, success means exactly one frame in the slot: G times e to the minus G, which is largest at G equal to one, giving one over e. "
      "For pure ALOHA the window is two frame times, so the chance of no other frame is e to the minus two G, the goodput is G e to the minus two G, and it peaks at G equal to one half with one over two e. The same answers, in a different language."),
    S(calc("Poisson: the slot view and the packet view (recitation 3)", [
        ("g = rate of ALL frames offered per second (new ones AND retransmissions).   G = g x T.", INK, 40),
        ("SLOT view:  P(exactly one frame in the slot) = G e^(-G)  =  goodput.", ORANGE, 44),
        ("PACKET view: a frame has been sent. P(nobody else sends) = P0 = e^(-G).", ORANGE, 44),
        ("   Each slot carries G frames on average, each succeeds w.p. e^(-G):  goodput = G x e^(-G).  Same answer.", INK, 40),
        ("Pure, packet view: no other frame in TWO frame times:  e^(-G) x e^(-G) = e^(-2G),  goodput G e^(-2G).", GREEN, 42),
        ("Independent Poisson counts add up:  Pois(a) + Pois(b) = Pois(a + b).  Two traffic types merge into rate g.", PURPLE, 40)],
        note="Strictly, the packet view needs 'no OTHER frame', which is N - 1 nodes. With very many nodes the difference is negligible."),
      "Recitation three explains the Poisson model in two ways. First the definitions: small g is the rate of all frames offered to the channel per second, new ones and retransmissions together, and G is g times T. "
      "The slot view asks: what is the chance that exactly one frame is in this slot? That is G e to the minus G. "
      "The packet view asks: given that a frame is sent, what is the chance nobody else sends? That is e to the minus G. Each slot carries G frames on average, each with that chance, so again G e to the minus G. For pure ALOHA the packet view needs silence for two frame times, giving e to the minus two G. "
      "One more tool: independent Poisson counts add, so a Poisson of a plus a Poisson of b is a Poisson of a plus b. We use it when two kinds of traffic share the channel. Strictly speaking we should say no OTHER frame, but with very many nodes the difference vanishes."),
    S(custom("Worked example A: two networks (recitation 2, Question 1)", p_two_nets(0)),
      "Now seven worked examples, A to G, in the style of the exams. Example A is Question one of recitation two. Host C wants to send a message to host D, which never sends anything. "
      "There are two networks. The upper one runs slotted ALOHA and contains two other nodes. The lower one runs pure ALOHA and contains three other nodes. Other means besides C: the recitation's own answers show this reading, as you will see. "
      "C first chooses the upper network with probability p, otherwise the lower one, and then sends with probability q. Every other node, in every slot, also sends with probability q. What is the probability that the message arrives?",
      chapter="Examples"),
    S(calc("Example A: two cases, total probability", [
        ("Case 1, upper network (slotted ALOHA, 2 other nodes besides C). C sends, both others quiet:", INK, 40),
        ("      q x (1 - q)^2", ORANGE, 48),
        ("Case 2, lower network (pure ALOHA, 3 other nodes besides C). Each is quiet for TWO slots:", INK, 40),
        ("      q x ((1 - q)^2)^3 = q (1 - q)^6", ORANGE, 48),
        ("Total probability (video 4):", INK, 40),
        ("      P = p x q (1 - q)^2  +  (1 - p) x q (1 - q)^6", GREEN, 48)],
        note="Reading check: the slide says each network 'contains' 2 or 3 nodes. The solution q(1-q)^2 and q((1-q)^2)^3 only fits if those are the nodes besides C. Question 1b agrees: C plus 2 = 3 active nodes."),
      "Let's solve it with the law of total probability. Case one, the upper slotted network, has two other nodes. C must send, with probability q, and both others must be quiet: q times one minus q squared. "
      "Case two, the lower pure network, has three other nodes, and each one must stay quiet for two slots, because of the vulnerable window. That gives q times, one minus q squared, cubed, which is q times one minus q to the sixth. "
      "Now combine the cases: with probability p we are in case one, and with probability one minus p in case two. So the answer is p times q times one minus q squared, plus one minus p times q times one minus q to the sixth. Important for the exam: this split into cases is the standard pattern.",
      exam="Random choice between two networks: 2019 Moed B Q2, recitation 2 Q1"),
    S(calc("Example A with numbers", [
        ("Take q = 0.2 and p = 0.5.", INK, 46),
        ("Upper: 0.2 x 0.8^2 = 0.2 x 0.64 = 0.128", INK, 46),
        ("Lower: 0.2 x 0.8^6 = 0.2 x 0.262 = 0.0524", INK, 46),
        ("Total: 0.5 x 0.128 + 0.5 x 0.0524 = 0.064 + 0.0262 = 0.0902", GREEN, 50),
        ("About 9 percent. The pure network is much worse: 0.0524 against 0.128.", PURPLE, 44)]),
      "With numbers: q equals point two, p equals point five. The upper network gives point two times point eight squared, which is point one two eight. "
      "The lower network gives point two times point eight to the sixth, which is point zero five two four. "
      "Half and half: point zero six four plus point zero two six two, a total of point zero nine zero two, about nine percent. See how much worse the pure network is: point zero five against point one three."),
    S(calc("Example A, part b: upper-network goodput (R2 Q1b)", [
        ("Now C tries to send in every slot too (with probability q, like everyone else).", INK, 42),
        ("Goodput of the upper network = P(exactly one sender in a slot).", INK, 42),
        ("C chose the upper network (prob p): 3 active nodes (C + 2):   3 x q (1 - q)^2", ORANGE, 44),
        ("C chose the lower network (prob 1 - p): 2 active nodes:       2 x q (1 - q)", ORANGE, 44),
        ("eta = p x 3 q (1 - q)^2  +  (1 - p) x 2 q (1 - q)", GREEN, 48),
        ("q = 0.2, p = 0.5:   0.5 x 0.384 + 0.5 x 0.32 = 0.352", PURPLE, 44)]),
      "Part b of the same question asks for the goodput of the upper network when C tries to send in every slot. Goodput is the chance of exactly one sender in the slot. "
      "If C chose the upper network, which happens with probability p, there are three active nodes: C and the two others. The chance of exactly one sender is three times q times one minus q squared. "
      "If C chose the lower network, the upper network has only its two own nodes, so the chance is two times q times one minus q. Combine with total probability. With q equal to point two and p equal to a half: half of point three eight four, plus half of point three two, which is point three five two."),
    S(calc("Example B: a mixed network (R2 Q2a)", [
        ("2n nodes. n nodes run PURE ALOHA with frames of length T.", INK, 42),
        ("n nodes run SLOTTED ALOHA with slots (and frames) of length 2T. All send w.p. p.", INK, 42),
        ("Chance that a given SLOTTED node succeeds:", INK, 42),
        ("   it sends:  p       the other n-1 slotted nodes quiet:  (1 - p)^(n-1)", ORANGE, 42),
        ("   every pure node must stay quiet in the 3 pure slots that overlap the 2T slot:  (1 - p)^(3n)", ORANGE, 42),
        ("   P = p (1 - p)^(n-1) (1 - p)^(3n)        (n = 2, p = 0.1:  0.1 x 0.9^7 = 0.048)", GREEN, 42)]),
      "Example B comes from the same recitation, and it is exactly the structure of 2020 Moed B, question two, item one, parts a, b and c. "
      "There are two n nodes. Half of them run pure ALOHA with frames of length T. Half run slotted ALOHA with slots of length two T. All send with probability p. "
      "What is the chance that a given slotted node succeeds? It sends, p. The other n minus one slotted nodes stay quiet. And each of the n pure nodes must be quiet for three of its slots: the two inside our long slot, plus the one just before it, whose frame would spill over into it. "
      "That gives p times one minus p to the n minus one, times one minus p to the three n.",
      exam="Mixed slotted/pure network: 2020 Moed B Q2.1 (a-c)"),
    S(calc("Example B, part b: a PURE node succeeds (R2 Q2b)", [
        ("A pure frame has length T. A slotted slot has length 2T. The frame lies in ONE or TWO slotted slots.", INK, 38),
        ("Case 1: the frame sits inside a single slotted slot:", INK, 40),
        ("   p x (1 - p)^n  [all n slotted nodes quiet]  x (1 - p)^(2(n-1))  [other pure nodes quiet, 2 slots]", ORANGE, 38),
        ("Case 2: the frame straddles two slotted slots:", INK, 40),
        ("   p x (1 - p)^(2n)  [slotted nodes quiet in both slots]  x (1 - p)^(2(n-1))", ORANGE, 38),
        ("n = 2, p = 0.1:   case 1: 0.1 x 0.9^4 = 0.0656      case 2: 0.1 x 0.9^6 = 0.0531", GREEN, 40)],
        note="2020 Moed B Q2.1b says: separate the two cases. The pure node's frame can sit inside one 2T slot or cross the border between two."),
      "Part b asks for a pure node. Its frame lasts T, but the slotted nodes use slots of length 2T, so our frame either fits inside one slotted slot, or straddles the border between two. We separate the two cases, as the exam does. "
      "In case one, we need: our node sends, p. All n slotted nodes stay quiet in that one slot: one minus p to the n. And the other n minus one pure nodes stay quiet for two of their slots: one minus p to the two times n minus one. "
      "In case two, the slotted nodes must be quiet in both slots, so one minus p to the two n, and the pure nodes are the same as before. With n equal to two and p equal to point one: case one is point zero six five six, case two is point zero five three one."),
    S(calc("Example B, part c: everybody synchronised (R2 Q2c)", [
        ("Pure nodes now use slots of length T synchronised with the 2T slots. In one 2T slot, x = n p (1-p)^(n-1):", INK, 36),
        ("A: slotted frame succeeds:        x (1 - p)^(2n)", ORANGE, 40),
        ("D: pure frames succeed in BOTH halves:  x^2 (1 - p)^n", ORANGE, 40),
        ("B: pure frame OK in first half only:  x (1 - p)^n (1 - x)       C: second half only: the same", ORANGE, 38),
        ("Useful time: A fills the whole 2T slot, B or C fill half, D fills it all:", INK, 40),
        ("      eta = A + B/2 + C/2 + D", GREEN, 50),
        ("n = 2, p = 0.1:  x = 0.18,  A = 0.118,  B = C = 0.120,  D = 0.026,  eta = 0.264", PURPLE, 38)]),
      "Part c: now the pure nodes switch to slots of length T that are synchronised with the long slots. Look at one long slot of length two T. The useful outcomes are four. "
      "A: a slotted frame succeeds. Exactly one slotted node sends, which has probability x equal to n p one minus p to the n minus one, and all n pure nodes stay quiet for two slots: one minus p to the two n. "
      "D: a pure frame succeeds in each of the two halves: x squared, times all slotted nodes quiet, one minus p to the n. "
      "B: a pure frame succeeds in the first half only: x, times the slotted nodes quiet, times one minus x for the second half. C is the same for the second half. "
      "Now weigh by useful time. A fills the whole long slot. B or C fill half of it. D fills all of it, two halves. So eta is A plus a half B plus a half C plus D. With n equal to two and p point one, that is about point two six four."),
    S(calc("Example C: sensors and cameras (recitation week 7)", [
        ("Slotted ALOHA. 3 sensors send w.p. 1/5 each.  2 cameras send w.p. 1/4 each.", INK, 42),
        ("Nobody sends:   (4/5)^3 x (3/4)^2 = 36/125", INK, 44),
        ("Success = exactly one sender:", INK, 42),
        ("   a sensor alone:  3 x (1/5)(4/5)^2 x (3/4)^2 = 27/125", ORANGE, 44),
        ("   a camera alone:  2 x (1/4)(3/4) x (4/5)^3 = 24/125", ORANGE, 44),
        ("P(success) = 51/125.     P(collision) = 1 - 36/125 - 51/125 = 38/125.", GREEN, 44),
        ("Given that the channel was BUSY:  P(success | busy) = (51/125) / (89/125) = 51/89 = 0.57", PURPLE, 42)]),
      "Example C comes from the week seven recap, and it uses conditional probability from video four. In slotted ALOHA, three sensors each send with probability one fifth, and two cameras each send with probability one quarter. "
      "The chance that nobody sends is four fifths cubed, times three quarters squared: thirty-six over one hundred twenty-five. Success means exactly one sender. A sensor alone: twenty-seven over one hundred twenty-five. A camera alone: twenty-four over one hundred twenty-five. "
      "So the success probability is fifty-one over one hundred twenty-five, and collisions are the remaining thirty-eight over one hundred twenty-five. "
      "Given that the channel was busy, meaning someone sent, the chance of success is fifty-one over eighty-nine, about fifty-seven percent."),
    S(calc("Example D: two copies (2023A)", [
        ("n units. Each unit sends its message on network B (slotted) w.p. qB, AND on network C (pure) w.p. qC.", INK, 38),
        ("Message delivered if at least one copy succeeds.", INK, 40),
        ("P_B = qB (1 - qB)^(n-1)          P_C = qC (1 - qC)^(2(n-1))", ORANGE, 44),
        ("P(success) = 1 - (1 - P_B)(1 - P_C)        ('at least one' = 1 - P(none))", GREEN, 44),
        ("Expected attempts until success = 1 / P(success)   (geometric)", GREEN, 44),
        ("Numbers: n = 3, qB = qC = 0.2:  P_B = 0.128, P_C = 0.0819", INK, 42),
        ("P(success) = 1 - 0.872 x 0.918 = 0.199  ->  1/0.199 = 5.0 attempts", PURPLE, 42)],
        note="Do not add P_B + P_C: the two events can happen together."),
      "Example D is modelled on part a and b of the 2023 Moed A exam, question two. Each unit sends its message on a slotted network B with probability q B, and on a pure network C with probability q C. The message is delivered if at least one copy succeeds. "
      "On the slotted network, a unit succeeds with q B times one minus q B to the n minus one. On the pure network, with q C times one minus q C to the two times n minus one. "
      "At least one succeeds is one minus the chance that both fail. Then the expected number of attempts is one over that probability, because the number of attempts is geometric. "
      "With three units and both probabilities point two, P B is point one two eight, P C is point zero eight two, success is point one nine nine, and five attempts are expected. Do not add the two probabilities: both can happen together.",
      exam="'At least one' = 1 - P(none); attempts = 1/P (2023A, 2019B)"),
    S(calc("Example E: two frame sizes (recitation 3, Q1)", [
        ("Slotted ALOHA, slot length L, Poisson frames. A frame is short (length S) w.p. p, long (length L) w.p. 1 - p.", INK, 38),
        ("Only the useful TIME counts: a short frame fills S of the slot of length L.", INK, 40),
        ("P(exactly one frame in the slot) = G e^(-G),  with G = g L", ORANGE, 44),
        ("goodput = G e^(-G) x [ p x (S/L) + (1 - p) x 1 ]", GREEN, 48),
        ("Numbers: G = 1, S/L = 1/2, p = 1/2:", INK, 42),
        ("      0.368 x [ 0.5 x 0.5 + 0.5 ] = 0.368 x 0.75 = 0.276", PURPLE, 46)]),
      "Last example, from recitation three, using the Poisson model. In slotted ALOHA, the slot length is L, the length of a long frame. A frame is short, of length S, with probability p, and long with probability one minus p. "
      "Exactly one frame in the slot has probability G e to the minus G, where G is g times L. But a short frame uses only a fraction S over L of the slot, so goodput measured in time is G e to the minus G, times p S over L plus one minus p. "
      "With G equal to one, S over L equal to a half, and p equal to a half, the bracket is point seven five, and the goodput is point three six eight times point seven five, point two seven six."),
    S(calc("Example F: two frame sizes, PURE (R3 Q2)", [
        ("Same traffic (short S w.p. p, long L w.p. 1 - p, rate g), but no slots. 1 bit/s, so lengths are times.", INK, 36),
        ("A LONG frame at time 0 is hit by long frames starting in (-L, +L) and short ones in (-S, +L).", INK, 36),
        ("   P(safe) = e^(-g(2L - p(L - S)))      [rates (1-p)g and p g times windows 2L and L + S]", ORANGE, 36),
        ("A SHORT frame is hit by long frames starting in (-L, +S) and short ones in (-S, +S).", INK, 36),
        ("   P(safe) = e^(-g(L + S - p(L - S)))", ORANGE, 36),
        ("eta = (1-p) g L e^(-g(2L - p(L-S)))  +  p g S e^(-g(L + S - p(L-S)))", GREEN, 38),
        ("g L = 1, S/L = 1/2, p = 1/2:   0.087 + 0.072 = 0.159   (slotted gave 0.276)", PURPLE, 38)],
        note="Slide 27's last line drops the factors g L and g S. Check yourself: with S = L the result must be G e^(-2G)."),
      "Recitation three then asks the same question for pure ALOHA. Frames are short, S, with probability p, or long, L, with probability one minus p, and nobody is synchronised. "
      "A long frame starting at time zero is destroyed by any long frame starting in the window from minus L to plus L, and by any short frame starting from minus S to plus L. Long frames arrive at rate one minus p times g, short ones at rate p times g, so the chance of being safe is e to the minus g times, two L minus p times L minus S. "
      "A short frame is destroyed by long frames starting from minus L to plus S, and by short frames starting from minus S to plus S, so it is safe with probability e to the minus g times, L plus S minus p times L minus S. "
      "Multiply each by how often that kind of frame is sent, and by its length as a fraction of L. The slide's last line drops two factors, g L and g S; the check is that S equal to L must give G e to the minus two G. With numbers, the goodput is about point one five nine, much worse than slotted."),
    S(calc("Example G: two bandwidth groups (R3 Q3)", [
        ("Slotted. Group X: short frames (size S), 1/4 of the bandwidth.  Group Y: frames alpha x S (alpha > 1), 3/4.", INK, 34),
        ("Different frequencies: X and Y never disturb each other.   Slot T = S.   Rates: short p g, long (1-p) g.", INK, 34),
        ("X: P_X = p g S e^(-p g S)                       (exactly one short frame in the slot)", ORANGE, 38),
        ("Y: a long frame spans k = ceil(alpha) slots. Others must not start in k-1 slots before or k-1 after:", INK, 34),
        ("      P_Y = (1-p) g S e^(-(1-p) g S (2k - 1))", ORANGE, 38),
        ("eta = 3/4 x alpha x P_Y  +  1/4 x P_X      (a long frame carries alpha times more; weights = bandwidth shares)", GREEN, 34),
        ("g S = 1, p = 1/2, alpha = 2 (k = 2):   P_Y = 0.112,  P_X = 0.303,   eta = 0.75 x 2 x 0.112 + 0.25 x 0.303 = 0.243", PURPLE, 32)]),
      "The last recitation question splits the nodes into two groups with separate frequencies. Group X sends short frames of size S and owns a quarter of the bandwidth. Group Y sends frames of size alpha times S, with alpha bigger than one, and owns three quarters. "
      "Because their frequencies do not overlap, each group only competes with itself. The system is slotted, with slot length S. "
      "For X, success means exactly one short frame in the slot: p g S times e to the minus p g S. "
      "A long frame of group Y occupies k slots, where k is alpha rounded up. To succeed, nobody else of that group may start in the k minus one slots before it or the k minus one slots after it, so the quiet window is two k minus one slots. That gives one minus p, g S, times e to the minus one minus p, g S, times two k minus one. "
      "For the goodput, each long frame carries alpha times more useful time than a short one, and the groups are weighted by their bandwidth shares, three quarters and one quarter. So eta is three quarters, alpha, P Y, plus a quarter P X. With the numbers on the slide, about point two four."),
]

# ===== Summary
SCENES += [
    S(small_bullets("Common mix-ups", [
        "p(1-p)^(N-1) is for ONE GIVEN node. N p (1-p)^(N-1) is for SOME node (the goodput)",
        "Slotted window = 1 slot. Pure window = 2 frame times, so the exponent is 2(N-1)",
        "1/e = 0.37 is the limit for MANY nodes with the best p. For N = 4 the best is 0.42",
        "Goodput counts successful slots. Collisions are about 26 percent, not 63 percent",
        "Goodput is not throughput: throughput includes failed transmissions",
        "Expected tries = 1/P, expected FAILURES = 1/P - 1",
        "TDMA/FDMA: no collisions, but idle slots are wasted, and one node gets only R/N"]),
      "Let's collect the common mix-ups. One: p times one minus p to the N minus one is for one given node, while N times that is for some node, and the goodput is the second one. "
      "Two: slotted ALOHA has a window of one slot, pure ALOHA has two frame times, so the exponent is two times N minus one. Three: one over e is the limit for many nodes. For four nodes the best is point four two. "
      "Four: goodput counts successful slots; about twenty-six percent of slots are collisions, and sixty-three percent is the total waste, including empty slots. Five: goodput is not throughput. "
      "Six: expected tries are one over P, but expected failures are one over P minus one. And seven: TDMA and FDMA have no collisions, but waste idle slots.", chapter="Summary"),
    S(small_bullets("Summary", [
        "Link layer: frames between adjacent nodes, implemented in the NIC; shared channel means collisions",
        "A MAC protocol decides who transmits when. Ideal: full rate alone, R/M each, decentralized, no sync, simple",
        "TDMA/FDMA: fixed slots or bands. No collisions but wasteful",
        "Slotted ALOHA: send with probability p. Goodput N p (1-p)^(N-1), best p = 1/N, limit 1/e = 37%",
        "Pure ALOHA: no sync, window 2. Goodput N p (1-p)^(2(N-1)), best p = 1/(2N-1), limit 1/(2e) = 18%",
        "Poisson version: G e^(-G) and G e^(-2G). Use total probability and geometric (1/P) for exam variants",
        "Next, part 2 (video 5b): listen before you talk: CSMA, CSMA/CD, Ethernet, WiFi"]),
      "Let's summarize. The link layer moves frames between adjacent nodes and is implemented in the NIC. When the channel is shared, collisions happen, and a MAC protocol decides who transmits when. "
      "The ideal protocol gives the full rate to a lone sender, R over M each to M senders, and is decentralized, unsynchronised and simple. TDMA and FDMA use fixed slots or bands: no collisions, but wasteful. "
      "Slotted ALOHA has goodput N p one minus p to the N minus one, a best p of one over N, and a limit of thirty-seven percent. Pure ALOHA has no synchronisation, a window of two, and a limit of eighteen percent. "
      "And the exam variants combine these with total probability and the geometric expected value. In part two, video five B, we add listening before talking: CSMA, Ethernet and WiFi."),
    S(bullets("Answer from memory before part 2 (video 5b)", [
        "1. Why does a single active node get only R/N under TDMA?",
        "2. Derive the slotted ALOHA success probability for N nodes and explain where p = 1/N comes from",
        "3. Why is the pure ALOHA window two frame times, and what goodput does it give?",
        "Then try the questions under this video on the course website."]),
      "Before you continue, close your notes and answer three questions from memory. First: why does a single active node get only R over N under TDMA? "
      "Second: derive the slotted ALOHA success probability for N nodes, and explain where the best p equal to one over N comes from. "
      "Third: why is the pure ALOHA window two frame times, and what goodput does it give? "
      "Then try the understanding questions under this video on the course website. Part two of this topic, video five B, replaces blind transmission by listening first: CSMA, CSMA/CD, Ethernet and WiFi. Video six comes only after that. See you there."),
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
    {"q": "On which part of a host is the link layer implemented?",
     "options": ["The operating system's application code", "The NIC (network adaptor card)", "The router", "The DNS server"], "answer": 1,
     "explain": "Link and physical layers live in the NIC: hardware, software and firmware (Ethernet card, 802.11 card)."},
    {"q": "Under TDMA with 8 stations on a 16 Mbps channel, only one station has data. What rate can it use?",
     "options": ["16 Mbps", "8 Mbps", "2 Mbps", "1 Mbps"], "answer": 2,
     "explain": "It owns 1 of 8 slots per round: 16 / 8 = 2 Mbps. This breaks wish 1 of the ideal MAC protocol."},
    {"q": "Which of the following is NOT one of the five wishes for an ideal multiple access protocol?",
     "options": ["A lone node can send at rate R", "M nodes get R/M each on average", "A special node coordinates the transmissions", "It is simple"], "answer": 2,
     "explain": "The ideal protocol is fully decentralized: no special coordinating node."},
    {"q": "Slotted ALOHA, 3 nodes, each sends in a slot with probability 1/3. What fraction of slots has a successful transmission?",
     "options": ["1/3", "4/9", "8/27", "1/e"], "answer": 1,
     "explain": "N p (1-p)^(N-1) = 3 x 1/3 x (2/3)^2 = 4/9. (The slotted-ALOHA success probability, as asked in ALOHA questions such as 2023 Moed A Q2 and 2024 Moed B Q2.)", "exam": True},
    {"q": "For slotted ALOHA with N nodes, which p maximises the goodput, and what is the limit of the goodput for many nodes?",
     "options": ["p = 1/2, goodput 1/2", "p = 1/N, goodput 1/e", "p = 1/N, goodput 1/(2e)", "p = 1/(2N-1), goodput 1/e"], "answer": 1,
     "explain": "Setting the derivative of N p (1-p)^(N-1) to zero gives p = 1/N, and the goodput tends to 1/e = 0.37.", "exam": True},
    {"q": "Why is the best goodput of pure ALOHA only half that of slotted ALOHA?",
     "options": ["Frames are twice as long", "A frame can collide with others starting in a window of two frame times instead of one",
                 "It needs two channels", "Nodes retransmit twice"], "answer": 1,
     "explain": "Vulnerable window is [t0 - 1, t0 + 1], two frame times, so the success probability is p(1-p)^(2(N-1)) and the limit is 1/(2e) = 0.18. (Pure-ALOHA reasoning is needed in 2019 Moed B Q2 and 2020 Moed B Q2.1.)", "exam": True},
    {"q": "Pure ALOHA with 3 nodes, p = 0.1. What is the probability that SOME node succeeds in a given frame time?",
     "options": ["0.243", "0.197", "0.066", "0.184"], "answer": 1,
     "explain": "N p (1-p)^(2(N-1)) = 3 x 0.1 x 0.9^4 = 0.197.", "exam": True},
    {"q": "A frame is delivered with probability P = 0.2 per attempt (independent). Expected number of attempts until it is delivered?",
     "options": ["0.2", "4", "5", "0.8"], "answer": 2,
     "explain": "Geometric: 1/P = 5. (Like 2023 Moed A Q2 part b: expected attempts = 1/P_suc.)", "exam": True},
    {"q": "In slotted ALOHA at the best p with many nodes, roughly what fraction of slots are collisions?",
     "options": ["37%", "26%", "63%", "18%"], "answer": 1,
     "explain": "Success 1/e = 37%, empty about 37%, so collisions are 1 - 2/e = 26%."},
    {"q": "What is the difference between goodput and throughput as defined in the lecture?",
     "options": ["They are the same", "Goodput counts only successful slots; throughput counts every slot with a transmission, successful or not",
                 "Throughput counts only successful slots", "Goodput is measured in bits per second, throughput in packets"], "answer": 1,
     "explain": "Goodput = long-run fraction of successful slots. Throughput = long-run fraction of slots in which there was a transmission."},
    {"q": "Sketch why p(1-p)^(2(N-1)) is the success probability of a given node in pure ALOHA, and why the optimum p is 1/(2N-1).",
     "open": True,
     "explain": "The node must send (p) and none of the other N-1 nodes may start in the window [t0-1, t0+1], which is two frame times; each other node is quiet with probability (1-p) in each of the two halves, giving (1-p)^(2(N-1)). Differentiating N p (1-p)^(2(N-1)) gives (1-p)^(2N-3) (1 - (2N-1)p), zero at p = 1/(2N-1). For large N the goodput tends to 1/(2e) = 0.18."},
    {"q": "Two networks: network B runs slotted ALOHA, network C runs pure ALOHA, with n units each connected to both. A unit sends its message on B with probability qB and on C with probability qC; it succeeds if at least one copy gets through. Give the success probability and the expected number of attempts.",
     "open": True,
     "explain": "(Like 2023 Moed A Q2 a-b.) P_B = qB (1-qB)^(n-1); P_C = qC (1-qC)^(2(n-1)); P_suc = 1 - (1-P_B)(1-P_C); expected attempts = 1/P_suc (geometric)."},
]

EXAM_FOCUS = [
    "Slotted ALOHA success probability: p(1-p)^(N-1) for a given node, N p (1-p)^(N-1) for some node; best p = 1/N; limit 1/e = 37%.",
    "Pure ALOHA: vulnerable window of two frame times, exponent 2(N-1), best p = 1/(2N-1), limit 1/(2e) = 18%.",
    "Exam variants mix networks and use total probability, 'at least one succeeds' = 1 - P(none), and expected attempts = 1/P.",
    "Mixed slotted/pure networks: count carefully how many slots of the other network overlap (the 3n in the 2T-slot example).",
]

EXAM_PRACTICE = [
    "2023 Moed A, Question 2, ALOHA (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf. Parts a-c use this video; parts d-f (frequency split into F1 and F2, new slot pattern) reuse the pure-ALOHA window idea; only part g (CSMA/CD with zero propagation) needs part 2 (video 5b).",
    "2019 Moed B, Question 2, slotted network A and pure network B with random choice between them (exam/67594_2019_1_2_1.pdf; no official solution in the folder). Items 1-4, 6 and 7 use this video; item 5 (jam signal, zero propagation) needs part 2.",
    "2020 Moed B, Question 2 item 1 (a-c), mixed pure and slotted units: this is recitation 2 Question 2 (exam/67594_2020_1_2_1.pdf; no official solution in the folder). Item 2 of the same question is Stop-and-Wait (video 4 plus later videos).",
    "2024 Moed B, Question 2, slotted ALOHA over two channels F1 and F2 (exam/67594_2024_2_2_1.pdf; no official solution in the folder). The slotted and pure items use this video.",
    "2019 Moed A, Question 4 item 6 (a, b): slotted versus pure ALOHA, conceptual; item 6c is CSMA/CD (exam/67594_2019_1_1_1.pdf).",
    "2017 Moed B, Question 2 Part A, items 2-3 (success probability and expected wasted time in an unsynchronised slotted protocol) (exam/67594_2017_1_2_1.pdf); items 1 and 4 need part 2.",
    "Recitation practice: Recitation 2 Questions 1, 1b and 2a-2c; Recitation 3 Questions 1-3 (Recitations/Recitation 2.pdf, Recitations/Recitation 3.pdf).",
]

CHEATSHEET = [
    "Transmission time T = L / B = slot length. Goodput = fraction of slots with a successful frame. Throughput = fraction of slots with any transmission.",
    "Ideal MAC (rate R): one node gets R; M nodes get R/M each; decentralized; no sync; simple.",
    "TDMA: fixed slot per station per round. FDMA: fixed frequency band. No collisions, but idle slots are wasted and a lone node gets R/N.",
    "Slotted ALOHA: P(given node succeeds) = p(1-p)^(N-1); goodput = N p (1-p)^(N-1); best p = 1/N; many nodes: 1/e = 0.37.",
    "At the best p (many nodes): 37% success, 37% empty, 26% collisions. Each delivered frame costs e = 2.72 slots on average.",
    "Pure ALOHA: window = 2 frame times; P(given node succeeds) = p(1-p)^(2(N-1)); best p = 1/(2N-1); many nodes: 1/(2e) = 0.18.",
    "Poisson model (G = gT): slotted G e^(-G), max 1/e at G = 1; pure G e^(-2G), max 1/(2e) at G = 1/2.",
    "Expected attempts = 1/P_success (geometric). Failures = 1/P - 1. At least one of two = 1 - (1-P1)(1-P2).",
    "Mixed networks: count how many slots of the other protocol overlap your frame; use total probability over choices. Synchronised mix of T and 2T slots: eta = A + B/2 + C/2 + D.",
    "Poisson, two frame sizes (short S, long L): slotted eta = G e^(-G) [p S/L + 1 - p]; pure: use windows 2L and L+S, with eta = (1-p) gL e^(-g(2L - p(L-S))) + p gS e^(-g(L+S - p(L-S))).",
]
