from engine import *

L1 = "lectures/1 Introduction to networking.pdf"

VIDEO = {
    "id": "v02-circuit-vs-packet-switching",
    "number": 2,
    "lecture": 1,
    "lecture_title": "Introduction to networking",
    "title": "Circuit switching vs packet switching",
    "subtitle": "How the phone network reserves a line for every call, why the Internet sends independent packets instead, and why sharing wins",
    "source": "Lecture 1, slides 38-94",
    "recitation": None,
}

DARKBOX = (22, 30, 46)

# ---------------- small shared helpers ----------------
def host(d, c, label, w=110, h=80, fill=PINK, col=BG):
    d.rounded_rectangle([c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2], radius=10, fill=fill, outline=(190, 70, 140), width=3)
    center_text(d, c[0], c[1], label, 28, col, True)

def node(d, c, label="", r=36, fill=CYAN, outline=PURPLE, tc=BG):
    d.rounded_rectangle([c[0] - r, c[1] - r, c[0] + r, c[1] + r], radius=8, fill=fill, outline=outline, width=3)
    if label: center_text(d, c[0], c[1], label, 26, tc, True)

def line(d, a, b, col=(56, 140, 200), w=5):
    d.line([a, b], fill=col, width=w)

def card(d, xy, title, body, col=PURPLE, fill=CARD, ts=40, bs=32):
    box(d, xy, "", fill=fill, outline=col, width=4)
    d.text((xy[0] + 28, xy[1] + 16), title, font=font(ts, True), fill=col)
    text_block(d, (xy[0] + 28, xy[1] + 16 + int(ts * 1.4)), body, bs, INK, maxw=xy[2] - xy[0] - 56)

# ---------------- diagrams ----------------
def p_phone_path(step):
    # step 0: network only, 1 establish, 2 transfer, 3 teardown
    def p(d, im):
        H1, H2 = (170, 330), (1750, 330)
        S = [(520, 330), (960, 330), (1400, 330)]
        extra = [(520, 520), (960, 520), (1400, 520), (740, 200), (1180, 200)]
        for a, b in [(0, 1), (1, 2)]:
            line(d, S[a], S[b], (60, 80, 110))
        for e, s in [(extra[0], S[0]), (extra[1], S[1]), (extra[2], S[2]), (extra[3], S[0]), (extra[4], S[2])]:
            line(d, e, s, (60, 80, 110))
        line(d, extra[3], extra[4], (60, 80, 110)); line(d, extra[0], extra[1], (60, 80, 110)); line(d, extra[1], extra[2], (60, 80, 110))
        for e in extra:
            node(d, e, "", 26, fill=DIM, outline=DIM)
        on = step in (1, 2)
        col = {1: ORANGE, 2: CYAN, 3: RED}.get(step, (60, 80, 110))
        pts = [H1] + S + [H2]
        for a, b in zip(pts, pts[1:]):
            line(d, a, b, col if step else (60, 80, 110), 9 if step else 5)
        for s in S: node(d, s, "S", 36, fill=(LIGHT if not step else col), outline=PURPLE, tc=(INK if not step else BG))
        host(d, H1, "Alice"); host(d, H2, "Bob")
        center_text(d, 960, 150, "Alice and Bob = hosts, S = switches on the circuit, grey squares = other switches", 30, GREY)
        labels = [("1. Establish", "Alice dials. Switches along the path reserve resources. No free circuit? Busy signal.", ORANGE),
                  ("2. Transfer", "Data flows as a continual stream. No destination address needed: every switch already knows the path.", CYAN),
                  ("3. Teardown", "Alice hangs up. The reserved resources are released for other calls.", RED)]
        for i, (t, b, c) in enumerate(labels):
            on_i = (step == i + 1)
            if step == 0: on_i = False
            box(d, (100 + i * 600, 640, 640 + i * 600, 960), "", fill=(CARD if on_i else DARKBOX), outline=(c if on_i else (51, 65, 85)), width=5 if on_i else 2)
            d.text((130 + i * 600, 660), t, font=font(44, True), fill=(c if on_i or step == 0 else DIM))
            text_block(d, (130 + i * 600, 730), b, 32, (INK if on_i or step == 0 else DIM), maxw=480)
    return p

def p_switch(step):
    def p(d, im):
        # incoming links left, outgoing right, mesh in the middle
        bx = (640, 260, 1280, 760)
        box(d, bx, "", fill=CARD, outline=PURPLE, width=4)
        center_text(d, 960, 300, "Switch (a node)", 34, PURPLE, True)
        ins = [360, 500, 640]; outs = [360, 500, 640]
        for y in ins:
            d.rectangle([300, y - 22, 640, y + 22], fill=(40, 55, 85), outline=DIM)
        for y in outs:
            d.rectangle([1280, y - 22, 1620, y + 22], fill=(40, 55, 85), outline=DIM)
        d.text((330, 200), "incoming links", font=font(32), fill=GREY)
        d.text((1290, 200), "outgoing links", font=font(32), fill=GREY)
        circ = [(ins[0], outs[1], CYAN), (ins[1], outs[2], GREEN), (ins[2], outs[0], PINK)]
        if step >= 1:
            for a, b, c in circ:
                d.line([(300, a), (700, a), (1220, b), (1620, b)], fill=c, width=8)
        if step >= 2:
            d.line([(300, ins[0] + 90), (700, ins[0] + 90)], fill=ORANGE, width=1)
        if step == 0:
            text_block(d, (200, 830), "Each circuit comes in on one link and must leave on another. How does the node connect the incoming link to the outgoing link?", 36, INK, maxw=1500)
        elif step == 1:
            text_block(d, (200, 830), "The switch is wired so that each circuit goes straight through, from its incoming link to a chosen outgoing link. No reading of addresses, no waiting.", 36, INK, maxw=1500)
        else:
            box(d, (200, 820, 1720, 960), "How do two circuits that need the same outgoing link share it? That is multiplexing: next section.", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_operator(d, im):
    ys = [330, 450, 570, 690]; cols = [GREY, ORANGE, CYAN, PINK]
    for y, c in zip(ys, cols):
        host(d, (250, y), "phone", 140, 70, fill=CARD, col=INK); host(d, (1670, y), "phone", 140, 70, fill=CARD, col=INK)
    box(d, (600, 260, 1320, 760), "", fill=PALE_PU, outline=PURPLE)
    center_text(d, 960, 300, "Operator's switchboard", 34, PURPLE, True)
    pairs = [(0, 2), (1, 0), (2, 3), (3, 1)]
    for (a, b), c in zip(pairs, cols[1:] + cols[:1]):
        pass
    for y, c in zip(ys, cols):
        d.line([(320, y), (600, y)], fill=c, width=6); d.line([(1320, y), (1600, y)], fill=c, width=6)
    inner = [(ys[0], ys[0]), (ys[1], ys[1]), (ys[2], ys[2]), (ys[3], ys[3])]
    for y, c in zip(ys, cols):
        d.line([(640, y), (1280, y)], fill=c, width=8)
    d.ellipse([930, 150, 990, 210], fill=GREY); d.rounded_rectangle([905, 215, 1015, 260], radius=12, fill=GREY)
    d.text((1040, 170), "human operator plugs each call straight through", font=font(30), fill=GREY)
    text_block(d, (150, 800), "The first switches were people. Later, in 1889, Almon Strowger invented the first mechanical (automatic) switching system, ancestor of all modern switches.", 36, INK, maxw=1650)

def p_circ_timing(step):
    def p(d, im):
        xs = [330, 760, 1190, 1620]; names = ["Host 1", "Switch 1", "Switch 2", "Host 2"]
        for x, n in zip(xs, names):
            center_text(d, x, 165, n, 36, INK, True)
            d.line([(x, 200), (x, 985)], fill=DIM, width=4)
        d.text((60, 200), "time", font=font(30), fill=GREY); arrow(d, (95, 240), (95, 400), GREY, 4, 16)
        def slant(x0, y0, x1, y1, col, th=26):
            d.polygon([(x0, y0), (x0, y0 + th), (x1, y1 + th), (x1, y1)], fill=col)
        sy = 230; hop = 45; th = 16
        if step >= 1:
            for i in range(3):
                slant(xs[i], sy + i * hop, xs[i + 1], sy + (i + 1) * hop, ORANGE, th)
            d.text((420, 285), "setup message", font=font(28, True), fill=ORANGE)
        if step >= 2:
            ry = sy + 3 * hop + 40
            for i in range(3):
                slant(xs[3 - i], ry + i * hop, xs[2 - i], ry + (i + 1) * hop, TEAL, th)
            d.text((780, ry + 90), "reply: circuit ready", font=font(28, True), fill=TEAL)
            d.line([(240, sy), (240, ry + 3 * hop + th)], fill=RED, width=4)
            d.text((60, 400), "a whole\nround\ntrip", font=font(32, True), fill=RED)
        ty = sy + 6 * hop + 100
        if step >= 3:
            d.polygon([(xs[0], ty), (xs[0], ty + 80), (xs[3], ty + 150), (xs[3], ty + 70)], fill=(30, 100, 150), outline=CYAN)
            center_text(d, 975, ty + 75, "Information (the actual data)", 34, INK, True)
        if step >= 4:
            ey = ty + 190
            slant(xs[0], ey, xs[3], ey + 60, PINK, th)
            d.text((620, ey + 40), "teardown: release the circuit", font=font(28, True), fill=PINK)
        notes = {0: "Timing diagram: each vertical line is one device, time runs downward. Slanted bars are messages.",
                 1: "Setup message: the slope is propagation delay, the thickness is transmission delay. It travels hop by hop.",
                 2: "Only when the reply reaches Host 1 can data start: setup costs a full round trip.",
                 3: "Transfer: after setup, one continual stream, with no setup cost per piece.",
                 4: "Teardown frees the circuit."}
        if step == 0:
            text_block(d, (420, 450), notes[0], 36, INK, maxw=1000)
    return p

def p_mux_two(d, im):
    # two circuits (black + orange) share the same outgoing link
    box(d, (640, 260, 1280, 660), "", fill=CARD, outline=PURPLE)
    center_text(d, 960, 295, "Switch", 34, PURPLE, True)
    for y, c in [(360, GREY), (460, ORANGE)]:
        d.line([(300, y), (700, y), (1220, 560), (1620, 560)], fill=c, width=8)
    d.rectangle([1280, 520, 1620, 600], fill=(40, 55, 85), outline=DIM)
    d.text((1300, 620), "ONE outgoing link", font=font(32, True), fill=RED)
    d.text((320, 300), "two circuits", font=font(32), fill=GREY)
    text_block(d, (140, 760), "How do the grey and orange circuits share the single outgoing link? Two classic ways: divide the link by time, or divide it by frequency.", 38, INK, maxw=1640)

def p_td_fd(d, im):
    cols = [CYAN, GREEN, ORANGE, PINK]
    # time-division
    center_text(d, 520, 190, "Time-division (TDM)", 42, CYAN, True)
    d.line([(160, 700), (900, 700)], fill=GREY, width=3); d.line([(160, 700), (160, 260)], fill=GREY, width=3)
    d.text((780, 710), "time", font=font(28), fill=GREY); d.text((170, 230), "link", font=font(28), fill=GREY)
    for i in range(16):
        d.rectangle([180 + i * 44, 340, 180 + i * 44 + 40, 640], fill=cols[i % 4])
    text_block(d, (160, 740), "Each circuit gets certain time slots, in a repeating pattern. It uses the whole link, but only during its slots.", 32, INK, maxw=740)
    # frequency-division
    center_text(d, 1380, 190, "Frequency-division (FDM)", 42, TEAL, True)
    d.line([(1000, 700), (1760, 700)], fill=GREY, width=3); d.line([(1000, 700), (1000, 260)], fill=GREY, width=3)
    d.text((1650, 710), "time", font=font(28), fill=GREY); d.text((1010, 230), "frequency", font=font(28), fill=GREY)
    for i in range(4):
        d.rectangle([1020, 280 + i * 100, 1740, 370 + i * 100], fill=cols[i])
    text_block(d, (1000, 740), "Each circuit gets its own band of frequencies, all the time, like radio stations on different channels.", 32, INK, maxw=760)

def p_tdm(step):
    def p(d, im):
        cols = [CYAN, GREEN, ORANGE, PINK, PURPLE, TEAL]
        # three flows merge
        for i, (c, n) in enumerate([(CYAN, "blue call"), (ORANGE, "orange call"), (TEAL, "teal call")]):
            y = 230 + i * 90
            d.rectangle([100, y, 420, y + 50], fill=c); center_text(d, 260, y + 25, n, 28, BG, True)
        d.line([(420, 255), (620, 380)], fill=CYAN, width=6); d.line([(420, 345), (620, 380)], fill=ORANGE, width=6); d.line([(420, 435), (620, 380)], fill=TEAL, width=6)
        d.rectangle([620, 355, 1300, 405], fill=(40, 55, 85), outline=DIM); center_text(d, 960, 380, "one shared cable (one link)", 28, GREY)
        d.line([(1300, 380), (1500, 255)], fill=CYAN, width=6); d.line([(1300, 380), (1500, 345)], fill=ORANGE, width=6); d.line([(1300, 380), (1500, 435)], fill=TEAL, width=6)
        d.text((1520, 240), "separated again\nat the far end", font=font(30), fill=GREY)
        if step >= 1:
            x0, y0, sw = 140, 640, 120
            slot_col = {0: CYAN, 3: ORANGE, 4: TEAL}
            for f in range(2):
                d.rounded_rectangle([x0 + f * 6 * sw - 4, y0 - 60, x0 + (f + 1) * 6 * sw + 4, y0 + 110], radius=10, outline=PURPLE, width=4)
                center_text(d, x0 + f * 6 * sw + 3 * sw, y0 - 85, f"frame {f}", 32, PURPLE, True)
                for s in range(6):
                    c = slot_col.get(s, DARKBOX)
                    d.rectangle([x0 + (f * 6 + s) * sw, y0, x0 + (f * 6 + s + 1) * sw - 6, y0 + 50], fill=c, outline=DIM)
                    center_text(d, x0 + (f * 6 + s) * sw + sw / 2 - 3, y0 + 80, str(s), 28, GREY)
            d.text((60, 640), "", font=font(20))
        if step >= 2:
            arrow(d, (x0 + 60, 535), (x0 + 60, 635), CYAN, 5, 16)
            text_block(d, (x0 + 90, 495), "slot 0 of every frame is the blue call", 30, CYAN)
        if step >= 3:
            text_block(d, (140, 830), "Sender and receiver must stay synchronized, so the receiver knows which slot belongs to whom. Unused slots stay empty: the capacity is simply lost.", 34, INK, maxw=1650)
        if step == 4:
            box(d, (140, 925, 1780, 995), "Careful: here, frame = one repeating cycle of slots, NOT the link-layer frame of lecture 2.", fill=PALE_RE, outline=RED, size=32, color=INK)
    return p

def p_util(step):
    def p(d, im):
        # bursty traffic against reserved peak
        x0, y0, wid, hgt = 200, 800, 1400, 460
        d.line([(x0, y0), (x0 + wid, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - hgt)], fill=GREY, width=3)
        d.text((x0 + wid - 60, y0 + 8), "time", font=font(28), fill=GREY); d.text((x0 + 8, y0 - hgt - 40), "rate", font=font(28), fill=GREY)
        vals = [0, 0, 5, 9, 10, 4, 0, 0, 0, 1, 0, 8, 10, 3, 0, 0, 0, 0, 2, 0]
        bw = wid // len(vals)
        P = 10; pk = y0 - hgt
        for i, v in enumerate(vals):
            h = hgt * v / P
            if h: d.rectangle([x0 + i * bw + 4, y0 - h, x0 + (i + 1) * bw - 4, y0], fill=CYAN)
        # peak line
        d.line([(x0, pk), (x0 + wid, pk)], fill=RED, width=5)
        d.text((x0 + wid + 20, pk - 20), "P (peak)", font=font(32, True), fill=RED)
        if step >= 1:
            avg = sum(vals) / len(vals)
            ay = y0 - hgt * avg / P
            d.line([(x0, ay), (x0 + wid, ay)], fill=ORANGE, width=5)
            d.text((x0 + wid + 20, ay - 20), "A (average)", font=font(32, True), fill=ORANGE)
        if step >= 2:
            box(d, (180, 870, 1700, 990), "A circuit must reserve P all the time.  Utilization = A / P", fill=PALE_RE, outline=RED, size=44, bold=True)
        if step == 0:
            text_block(d, (180, 190), "An application's traffic is rarely flat. Here it goes up to a peak P, and is idle most of the time.", 36, INK, maxw=1500)
        if step == 1:
            text_block(d, (180, 190), "Its average rate over time is A, far below the peak P.", 36, INK, maxw=1500)
    return p

def p_ratio(d, im):
    rows = [("Voice call", "smooth", "P/A about 3 : 1", "utilization about 1/3 = 33 %", GREEN, 3),
            ("Data application", "bursty", "P/A of 100 : 1 or more", "utilization about 1/100 = 1 %", RED, 100)]
    y = 210
    for n, kind, r, u, c, k in rows:
        box(d, (100, y, 1820, y + 220), "", fill=CARD, outline=c, width=4)
        d.text((140, y + 20), f"{n}  ({kind})", font=font(46, True), fill=c)
        d.text((140, y + 95), r, font=font(40), fill=INK)
        d.text((140, y + 150), u, font=font(40, True), fill=c)
        # bar showing utilization share
        d.rectangle([1100, y + 90, 1740, y + 140], fill=DARKBOX, outline=DIM)
        d.rectangle([1100, y + 90, 1100 + max(6, int(640 / k)), y + 140], fill=c)
        d.text((1100, y + 150), "reserved capacity actually used", font=font(26), fill=GREY)
        y += 250
    box(d, (100, 740, 1820, 960), "", fill=PALE_OR, outline=ORANGE)
    text_block(d, (140, 765), "A 2x penalty might be acceptable. But wasting 100x, several orders of magnitude, is not. Circuit switching is too inefficient for bursty applications.", 42, INK, maxw=1600)

def p_weaknesses(k):
    items = [("1. Not resilient to failure", "Any failure on the path stops the transmission. It must be restarted: all or nothing.", RED),
             ("2. Wastes bandwidth", "The peak P is reserved, but only the average A is used. Utilization = A/P.", ORANGE),
             ("3. Designed around one application", "The phone system was designed around the needs of voice. (A feature of the phone network's design, not of circuit switching itself.)", PURPLE),
             ("4. Setup time", "Every connection needs a round trip before any data moves. Short transfers pay the most.", CYAN)]
    def p(d, im):
        y = 225
        for i, (t, b, c) in enumerate(items[:k]):
            active = i == k - 1
            box(d, (100, y, 1820, y + 170), "", fill=(CARD if active else DARKBOX), outline=c, width=5 if active else 2)
            d.text((140, y + 10), t, font=font(42, True), fill=c)
            text_block(d, (140, y + 70), b, 32, INK if active else GREY, maxw=1600)
            y += 185
    return p

def p_tree(step):
    def p(d, im):
        def nb(cx, cy, t, on, w=520, h=100, col=PURPLE):
            box(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), t, fill=(PALE_PU if on else DARKBOX), outline=(col if on else (51, 65, 85)), size=32, color=(INK if on else DIM), bold=on)
        nb(960, 230, "Communication network (classified by how nodes exchange information)", step >= 0, 1100)
        if step >= 1:
            line(d, (960, 280), (460, 420), PURPLE, 5); line(d, (960, 280), (1400, 420), PURPLE, 5)
        nb(460, 470, "Broadcast network", step >= 1, 520, 100, ORANGE)
        nb(1400, 470, "Switched network", step >= 1, 520, 100, TEAL)
        if step >= 3:
            line(d, (1400, 520), (1130, 650), PURPLE, 5); line(d, (1400, 520), (1650, 640), PURPLE, 5)
        nb(1130, 700, "Circuit-switched", step >= 3, 400, 100, CYAN)
        nb(1650, 700, "Packet-switched (datagram network)", step >= 3, 440, 120, GREEN)
        if step >= 2:
            text_block(d, (110, 560), "Whatever one node sends, every other node receives.", 32, INK, maxw=780)
            text_block(d, (110, 640), "Examples: WiFi, classic Ethernet, even a lecture hall.", 32, GREY, maxw=780)
        if step >= 4:
            box(d, (100, 840, 1820, 960), "This video: switched networks, circuit vs packet. Broadcast networks come back in lecture 2 (the link layer).", fill=PALE_OR, outline=ORANGE, size=36)
    return p

def p_broadcast(step):
    def p(d, im):
        d.ellipse([460, 200, 1460, 760], fill=(24, 38, 64), outline=(56, 90, 140), width=4)
        pts = [(700, 330), (960, 290), (1220, 340), (1260, 560), (960, 640), (680, 560)]
        for p0 in pts:
            for p1 in pts:
                if p0 < p1: d.line([p0, p1], fill=(40, 70, 110), width=2)
        for i, c in enumerate(pts):
            host(d, c, "node", 100, 64, fill=(CYAN if i != 0 else ORANGE), col=BG)
        center_text(d, 960, 175, "one shared medium: everyone hears everyone", 30, GREY)
        items = [("#1 Limited range", "The signal only travels so far, so it only works in a small area, usually a LAN.", ORANGE),
                 ("#2 Coordinating access", "Who may talk when? This is the multiple access problem (lecture 2).", PINK),
                 ("#3 Privacy", "Everybody receives everything, so everyone can read your communication.", RED)]
        y = 780
        for i, (t, b, c) in enumerate(items[:step]):
            x = 100 + i * 600
            box(d, (x, y, x + 580, y + 215), "", fill=CARD, outline=c, width=4)
            d.text((x + 20, y + 10), t, font=font(34, True), fill=c)
            text_block(d, (x + 20, y + 55), b, 28, INK, maxw=540, spacing=1.15)
    return p

def p_packet(d, im):
    box(d, (260, 300, 1100, 520), "", fill=CARD, outline=ORANGE, width=4)
    box(d, (260, 300, 1100, 400), "HEADER: instructions to the network (to: destination address, from: source, ...)", fill=PALE_OR, outline=ORANGE, size=32)
    box(d, (260, 400, 1100, 520), "PAYLOAD (body): the data being transferred", fill=PALE_TE, outline=TEAL, size=36)
    center_text(d, 680, 250, "A packet (also called a datagram)", 40, INK, True)
    box(d, (1220, 270, 1820, 560), "", fill=CARD, outline=GREY, width=3)
    d.text((1250, 290), "Parcel analogy", font=font(34, True), fill=GREY)
    text_block(d, (1250, 355), "The label with the address = header.\nWhat is inside the box = payload.", 32, INK, maxw=540)
    text_block(d, (200, 620), "In packet switching:", 40, INK, True)
    text_block(d, (200, 690), "each packet is switched independently of the others\neach header carries the full destination address\nno resources are reserved in advance", 38, INK, maxw=1500)

def p_pkt_timing(step):
    def p(d, im):
        xs = [330, 760, 1190, 1620]; names = ["Host 1", "Node 1", "Node 2", "Host 2"]
        for x, n in zip(xs, names):
            center_text(d, x, 165, n, 36, INK, True)
            d.line([(x, 200), (x, 775)], fill=DIM, width=4)
        d.text((60, 200), "time", font=font(30), fill=GREY); arrow(d, (95, 240), (95, 400), GREY, 4, 16)
        cols = [CYAN, GREEN, ORANGE]
        def pkt(i, start):
            # slanted band for packet i across 3 links: tx=60, prop=70
            tx, prop = 60, 70
            t = start
            for h in range(3):
                x0, x1 = xs[h], xs[h + 1]
                d.polygon([(x0, t), (x0, t + tx), (x1, t + prop + tx), (x1, t + prop)], fill=cols[i])
                t += tx + prop
            return t
        n = 1 if step < 3 else 3
        for i in range(n):
            pkt(i, 240 + i * 60)
        if step == 0:
            text_block(d, (100, 800), "Packet 1 leaves Host 1. The slope of the band is the propagation delay to Node 1.", 36, INK, maxw=1700)
        if step == 1:
            text_block(d, (100, 800), "The thickness of the band is the transmission time: the time to push all the packet's bits onto the link.", 36, INK, maxw=1700)
        if step == 2:
            text_block(d, (100, 800), "Node 1 receives the whole packet, reads the header (a short processing delay), then forwards it to Node 2, then Host 2.", 36, INK, maxw=1700)
        if step == 3:
            text_block(d, (100, 800), "Pipelining: while packet 1 is on the second link, packet 2 is already on the first, and so on. The links work in parallel.", 36, INK, maxw=1700)
        if step >= 4:
            box(d, (100, 790, 1820, 960), "Example: tx 1 ms, prop 2 ms per link, 3 links. One packet: 3 x (1 + 2) = 9 ms. Three packets arrive at 9, 10, 11 ms, not 27.", fill=PALE_OR, outline=ORANGE, size=38)
    return p

N_POS = {"1": (470, 520), "2": (790, 320), "3": (1210, 320), "4": (470, 780), "5": (830, 620), "6": (920, 860), "7": (1330, 760)}
N_LINKS = ["12", "15", "14", "23", "35", "37", "45", "46", "67"]
H_POS = {"A": (170, 520), "B": (170, 880), "C": (790, 160), "D": (1650, 320), "E": (1700, 760)}
H_LINK = {"A": "1", "B": "4", "C": "2", "D": "3", "E": "7"}

def p_example_net(step):
    def p(d, im):
        for l in N_LINKS: line(d, N_POS[l[0]], N_POS[l[1]], (60, 80, 110), 5)
        for h, n in H_LINK.items(): line(d, H_POS[h], N_POS[n], (60, 80, 110), 5)
        pathA = [H_POS["A"], N_POS["1"], N_POS["5"], N_POS["3"], H_POS["D"]]
        pathB = [H_POS["B"], N_POS["4"], N_POS["5"], N_POS["3"], H_POS["D"]]
        if step >= 1:
            for a, b in zip(pathA, pathA[1:]): line(d, a, b, CYAN, 10)
        if step >= 2:
            for a, b in zip(pathB, pathB[1:]): line(d, a, b, ORANGE, 10)
        for k, c in N_POS.items(): node(d, c, k, 34)
        for k, c in H_POS.items(): host(d, c, k, 80, 70)
        msg = {0: "A network of hosts A to E and nodes 1 to 7. Every packet is routed independently, hop by hop.",
               1: "A sends packets to D: they travel A, node 1, node 5, node 3, D.",
               2: "B also sends to D, via node 4, node 5, node 3. On the links node 5 to node 3 and node 3 to D, packets from A and B are interleaved. No one reserved anything."}[step]
        text_block(d, (60, 925), msg, 30, INK, maxw=1800, spacing=1.2)
    return p

def p_bursts(d, im):
    d.text((120, 200), "Smooth: evenly spaced packets", font=font(40, True), fill=GREEN)
    d.line([(120, 330), (1800, 330)], fill=DIM, width=3)
    for i in range(14): d.rectangle([160 + i * 115, 290, 160 + i * 115 + 50, 340], fill=CYAN)
    d.text((120, 440), "Bursty: clusters of packets, then silence", font=font(40, True), fill=RED)
    d.line([(120, 570), (1800, 570)], fill=DIM, width=3)
    starts = [160, 215, 270, 325, 380, 710, 765, 820, 875, 1300, 1355, 1410, 1465, 1520, 1575]
    for sx in starts: d.rectangle([sx, 530, sx + 50, 580], fill=CYAN)
    box(d, (100, 700, 1820, 960), "", fill=CARD, outline=ORANGE, width=3)
    text_block(d, (140, 725), "Both streams can have the same long-term average. But during a burst, packets arrive faster than the link can send them. The transient arrival rate exceeds the transmission rate even though the average is below it.", 38, INK, maxw=1620)

def p_buffer(step):
    def p(d, im):
        box(d, (140, 330, 520, 480), "Packets arrive", fill=CARD, outline=CYAN, size=34)
        arrow(d, (540, 405), (700, 405), CYAN, 6)
        # buffer
        d.rectangle([700, 340, 1240, 470], fill=DARKBOX, outline=PURPLE, width=4)
        n = 7 if step >= 1 else 3
        for i in range(n):
            d.rectangle([1220 - (i + 1) * 70 + 5, 355, 1220 - i * 70 - 5, 455], fill=(ORANGE if i > 4 else CYAN))
        center_text(d, 970, 300, "buffer (queue) in the router", 32, PURPLE, True)
        arrow(d, (1260, 405), (1420, 405), TEAL, 6)
        box(d, (1440, 330, 1780, 480), "Outgoing link\n(fixed rate)", fill=CARD, outline=TEAL, size=32)
        if step == 0:
            text_block(d, (140, 560), "Option 1: drop the packets that do not fit. Simple, but wasteful.", 40, INK, maxw=1600)
        if step >= 1:
            text_block(d, (140, 560), "Better (typically): add a buffer that holds the excess packets until the burst ends.", 40, INK, maxw=1600)
        if step >= 2:
            text_block(d, (140, 680), "But: even with a buffer, packets are sometimes lost (the buffer fills).\nEven with an infinite buffer, packets can be lost.\nAnd buffers add latency: waiting in the queue takes time.", 36, ORANGE, maxw=1600)
    return p

def p_queue_terms(d, im):
    box(d, (100, 190, 900, 440), "", fill=CARD, outline=CYAN, width=4)
    d.text((130, 205), "Arrival process", font=font(40, True), fill=CYAN)
    text_block(d, (130, 265), "How packets arrive.\nAverage rate A, peak rate P.", 34, INK, maxw=740)
    box(d, (1020, 190, 1820, 440), "", fill=CARD, outline=TEAL, width=4)
    d.text((1050, 205), "Service process", font=font(40, True), fill=TEAL)
    text_block(d, (1050, 265), "How long a packet takes to send. For networks it depends on the packet size.", 34, INK, maxw=740)
    box(d, (100, 500, 900, 760), "", fill=CARD, outline=ORANGE, width=4)
    d.text((130, 515), "W = waiting time", font=font(40, True), fill=ORANGE)
    text_block(d, (130, 575), "The average time a packet waits in the queue (buffer).", 34, INK, maxw=740)
    box(d, (1020, 500, 1820, 760), "", fill=CARD, outline=PINK, width=4)
    d.text((1050, 515), "L = length of queue", font=font(40, True), fill=PINK)
    text_block(d, (1050, 575), "The average number of packets waiting in the queue.", 34, INK, maxw=740)
    box(d, (100, 820, 1820, 960), "These four terms come back when we calculate delays in later lectures.", fill=PALE_PU, outline=PURPLE, size=38)

def flows_chart(d, x0, y0, w, h, series, cap=None, title=None, fills=None):
    d.line([(x0, y0), (x0 + w, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - h)], fill=GREY, width=3)
    n = 8
    bw = w / n
    for t in range(n):
        d.text((x0 + t * bw + bw / 2 - 8, y0 + 4), str(t + 1), font=font(22), fill=GREY)

FLOWS = [[3, 2, 1, 0, 0, 0, 0, 0], [0, 0, 1, 2, 2, 1, 0, 0], [0, 0, 0, 0, 0, 1, 3, 2]]

def p_threeflows(step):
    # step 0: flows alone; 1: each gets 1/3; 2: shared
    def p(d, im):
        cols = [CYAN, ORANGE, TEAL]
        cap = 4.0
        unit = 70
        if step == 0:
            for i in range(3):
                x0, y0 = 120 + i * 520, 520
                chart_box = (x0, y0)
                d.line([(x0, y0), (x0 + 460, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - 260)], fill=GREY, width=3)
                d.text((x0, y0 - 300), f"Flow {i+1} data rate", font=font(30, True), fill=cols[i])
                for t, v in enumerate(FLOWS[i]):
                    if v: d.rectangle([x0 + t * 57 + 4, y0 - v * unit, x0 + (t + 1) * 57 - 4, y0], fill=cols[i])
                d.text((x0 + 200, y0 + 6), "time slots 1 to 8", font=font(24), fill=GREY)
            text_block(d, (120, 640), "Three flows with bursty arrivals. Each one is busy for a few time slots and idle the rest of the time. The link has a total capacity, drawn on the next slides.", 38, INK, maxw=1650)
        elif step == 1:
            cap_each = 1.3
            for i in range(3):
                x0, y0 = 120 + i * 520, 560
                d.line([(x0, y0), (x0 + 460, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - 260)], fill=GREY, width=3)
                d.text((x0, y0 - 300), f"Flow {i+1}: 1/3 of capacity", font=font(30, True), fill=cols[i])
                for t, v in enumerate(FLOWS[i]):
                    lim = min(v, cap_each)
                    if v:
                        d.rectangle([x0 + t * 57 + 4, y0 - lim * unit, x0 + (t + 1) * 57 - 4, y0], fill=cols[i])
                        if v > cap_each:
                            d.rectangle([x0 + t * 57 + 4, y0 - v * unit, x0 + (t + 1) * 57 - 4, y0 - cap_each * unit], fill=RED)
                for xx in range(x0, x0 + 460, 24):
                    d.line([(xx, y0 - cap_each * unit), (xx + 12, y0 - cap_each * unit)], fill=INK, width=3)
            box(d, (120, 640, 1800, 760), "Each flow gets a fixed third. Red = bursts above its third: frequent overloading.", fill=PALE_RE, outline=RED, size=38, bold=True)
            text_block(d, (120, 800), "This is exactly what circuit switching (TDM or FDM with fixed shares) does. Meanwhile, the other two thirds sit idle.", 36, INK, maxw=1650)
        else:
            x0, y0 = 220, 600
            d.line([(x0, y0), (x0 + 1000, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - 300)], fill=GREY, width=3)
            d.text((x0, y0 - 350), "One shared link, three flows stacked", font=font(32, True), fill=INK)
            for t in range(8):
                base_y = y0
                for i in range(3):
                    v = FLOWS[i][t]
                    if v:
                        d.rectangle([x0 + t * 120 + 6, base_y - v * 60, x0 + (t + 1) * 120 - 6, base_y], fill=cols[i]); base_y -= v * 60
            capy = y0 - 4 * 60
            d.line([(x0 - 20, capy), (x0 + 1030, capy)], fill=RED, width=5); d.text((x0 + 1050, capy - 20), "Capacity", font=font(32, True), fill=RED)
            box(d, (120, 680, 1800, 770), "The bursts do not overlap: no overloading.", fill=(20, 70, 55), outline=GREEN, size=40, bold=True)
            text_block(d, (120, 800), "Statistical multiplexing bets that not all flows burst at the same time. Very similar to insurance, and with the same failure case.", 36, INK, maxw=1650)
    return p

def p_slots(d, im):
    x0, y0, sw = 140, 330, 70
    for f in range(3):
        d.rounded_rectangle([x0 + f * 8 * sw - 4, y0 - 20, x0 + (f + 1) * 8 * sw + 4, y0 + 100], radius=8, outline=PURPLE, width=4)
        d.text((x0 + f * 8 * sw + 20, y0 - 70), f"frame {f + 1}", font=font(32, True), fill=PURPLE)
        for s in range(8):
            d.rectangle([x0 + (f * 8 + s) * sw, y0, x0 + (f * 8 + s + 1) * sw - 6, y0 + 80], fill=DARKBOX, outline=DIM)
    d.text((x0, y0 + 110), "frames are divided into slots; a slot carries one packet", font=font(28), fill=GREY)
    items = ["P = the most packets a flow sends in one frame (peak)", "A = the average number of packets per frame",
             "To never drop anything, one flow must be given P slots per frame.", "But P can be far bigger than A: very wasteful.",
             "Hope: many flows together can exploit the Law of Large Numbers."]
    y = 520
    for i, it in enumerate(items):
        text_block(d, (160, y), it, 38, (ORANGE if i == 3 else INK), maxw=1600, bold=(i == 4)); y += 76

def p_lln(step):
    def p(d, im):
        Ns = [1, 4, 25, 100, 10000]; need = [10, 8.0, 4.4, 3.2, 2.12]
        x0, y0, hgt = 260, 800, 460
        d.line([(x0, y0), (x0 + 1300, y0)], fill=GREY, width=3); d.line([(x0, y0), (x0, y0 - hgt)], fill=GREY, width=3)
        d.text((x0, 245), "Slots per frame to allocate, per flow", font=font(30, True), fill=INK)
        sc = hgt / 10.0
        # reference lines
        d.line([(x0, y0 - 10 * sc), (x0 + 1300, y0 - 10 * sc)], fill=RED, width=3); d.text((x0 + 1310, y0 - 10 * sc - 18), "P = 10", font=font(28, True), fill=RED)
        d.line([(x0, y0 - 2 * sc), (x0 + 1300, y0 - 2 * sc)], fill=ORANGE, width=3); d.text((x0 + 1310, y0 - 2 * sc - 18), "A = 2", font=font(28, True), fill=ORANGE)
        for i, (n, v) in enumerate(zip(Ns, need)):
            x = x0 + 60 + i * 250
            if step == 0 and i > 0: continue
            d.rectangle([x, y0 - v * sc, x + 160, y0], fill=CYAN)
            center_text(d, x + 80, y0 - v * sc - 28, f"{v:g}", 30, INK, True)
            center_text(d, x + 80, y0 + 34, f"N = {n:,}", 28, GREY)
        cap = {0: "One flow alone must be given its full peak.", 1: "Share between more and more flows: the allocation per flow falls toward the average.", }
        text_block(d, (160, 880), cap.get(step, ""), 34, INK, maxw=1650)
        d.text((x0, 195), "Illustration only (rough numbers): a flow sends 10 packets with probability 0.2 per frame, else 0, so A = 2, P = 10. Overload kept rare.", font=font(24, italic=True), fill=GREY)
    return p

def p_lln_text(d, im):
    box(d, (100, 190, 1820, 420), "", fill=PALE_PU, outline=PURPLE, width=4)
    d.text((140, 205), "Law of Large Numbers (about 1713)", font=font(44, True), fill=PURPLE)
    text_block(d, (140, 275), "Take any distribution, even a very variable one, from 0 up to P. Take N samples. Their sum is very close to N times A, and gets percentage-wise closer as N grows.", 38, INK, maxw=1620)
    box(d, (100, 470, 1820, 730), "", fill=CARD, outline=GREEN, width=4)
    d.text((140, 485), "What it means for networks", font=font(44, True), fill=GREEN)
    text_block(d, (140, 555), "With many flows sharing (high aggregation), the total traffic per frame stays close to N times A. So you only need to allocate a little more than A slots per flow, not P. Sharing smooths out the variations.", 38, INK, maxw=1620)
    box(d, (100, 780, 1820, 960), "Same logic as an insurance company: your accident is unpredictable, but across a million customers the total is predictable. Failure case: everyone claims at once.", fill=PALE_OR, outline=ORANGE, size=36)

def p_compare(step):
    circ = [("Guaranteed bandwidth", "predictable, not best-effort"), ("Simple abstraction", "a reliable channel: no lost or reordered packets"),
            ("Simple forwarding", "by time slot or frequency, no header lookup"), ("Low per-packet overhead", "no header on every packet")]
    circd = [("Wasted bandwidth", "idle in silences, no statistical multiplexing"), ("Blocked connections", "refused when resources run out, no 'okay' service for everybody"),
             ("Network state", "per-connection info in nodes: failures hurt more"), ("Setup delay", "nothing moves until setup is done: bad for small transfers")]
    pk = [("Reliability", "routers know nothing about conversations: on a failure, just use another path"), ("Efficiency", "exploits statistical multiplexing"),
          ("Deployability", "networks link up easily: nobody promises to reserve resources for others")]
    def p(d, im):
        data, title, col = {0: (circ, "Circuit switching: advantages", GREEN), 1: (circd, "Circuit switching: disadvantages", RED), 2: (pk, "Packet switching: advantages", GREEN)}[step]
        d.text((100, 170), title, font=font(48, True), fill=col)
        y = 260
        for t, b in data:
            box(d, (100, y, 1820, y + 130), "", fill=CARD, outline=col, width=3)
            d.text((140, y + 15), t, font=font(40, True), fill=col)
            d.text((140, y + 70), b, font=font(34), fill=INK)
            y += 150
        if step == 2:
            box(d, (100, y, 1820, y + 130), "", fill=PALE_RE, outline=RED, width=3)
            d.text((140, y + 15), "Disadvantage: must handle congestion", font=font(40, True), fill=RED)
            d.text((140, y + 70), "more complex routers (buffers, smart dropping); harder to promise delay or bandwidth guarantees", font=font(32), fill=INK)
    return p

def p_scenarios(d, im):
    rows = [("Fixed number of stations, fixed connection time", "Circuit", "steady, predictable load: reservation costs little"),
            ("Many link failures", "Packet", "packets simply re-route around a failure"),
            ("Very many sources, each sending a little, unpredictably", "Packet", "bursty: statistical multiplexing pays off"),
            ("Urgent messages that must arrive in real time", "Circuit", "guaranteed bandwidth and delay")]
    y = 235
    d.text((100, y - 10), "Scenario", font=font(34, True), fill=PURPLE); d.text((1000, y - 10), "Choose", font=font(34, True), fill=PURPLE); d.text((1250, y - 10), "Because", font=font(34, True), fill=PURPLE)
    y += 60
    for s, c, b in rows:
        box(d, (100, y, 1820, y + 135), "", fill=CARD, outline=(CYAN if c == "Circuit" else GREEN), width=3)
        text_block(d, (130, y + 20), s, 34, INK, maxw=830)
        d.text((1000, y + 40), c, font=font(40, True), fill=(CYAN if c == "Circuit" else GREEN))
        text_block(d, (1250, y + 20), b, 30, GREY, maxw=540)
        y += 150
    text_block(d, (100, y + 5), "The Internet uses packet switching.", 40, GREEN, True)


def p_setup_example(d, im):
    text_block(d, (100, 160), "Send ONE packet of 1,000 bits over 3 links. Each link: 1 Mbps (tx 1 ms), propagation 2 ms. Setup message also 1 ms per link.", 36, INK, maxw=1700)
    box(d, (100, 330, 940, 800), "", fill=CARD, outline=CYAN, width=4)
    d.text((130, 345), "Circuit switching", font=font(44, True), fill=CYAN)
    rows = ["Setup, one way: 3 x (1 + 2) = 9 ms", "Reply back: 9 ms", "First bit leaves at 18 ms", "Then data: 1 ms + 3 x 2 ms = 7 ms", "Total: about 25 ms"]
    y = 420
    for r in rows:
        text_block(d, (130, y), r, 36, (CYAN if r.startswith("Total") else INK), bold=r.startswith("Total"), maxw=780); y += 70
    box(d, (980, 330, 1820, 800), "", fill=CARD, outline=GREEN, width=4)
    d.text((1010, 345), "Packet switching", font=font(44, True), fill=GREEN)
    rows = ["No setup: send right away", "Each link: 1 ms tx + 2 ms prop", "3 links: 3 x (1 + 2) = 9 ms", "(we ignore processing)", "Total: 9 ms"]
    y = 420
    for r in rows:
        text_block(d, (1010, y), r, 36, (GREEN if r.startswith("Total") else INK), bold=r.startswith("Total"), maxw=780); y += 70
    box(d, (100, 850, 1820, 960), "For one small packet, the circuit's setup round trip makes it far slower.", fill=PALE_OR, outline=ORANGE, size=38, bold=True)

def p_queue_example(d, im):
    text_block(d, (100, 160), "A link sends 1 packet per millisecond. A burst of 5 packets arrives at once, then silence.", 38, INK, maxw=1700)
    for i in range(5):
        d.rectangle([140 + i * 140, 300, 140 + i * 140 + 110, 380], fill=CYAN)
        center_text(d, 195 + i * 140, 340, f"P{i+1}", 32, BG, True)
        d.text((145 + i * 140, 400), f"wait {i} ms", font=font(28, True), fill=ORANGE)
    text_block(d, (100, 500), "P1 goes out at once, P2 waits 1 ms, P3 waits 2 ms, P4 waits 3 ms, P5 waits 4 ms.", 38, INK, maxw=1700)
    box(d, (100, 640, 940, 800), "W = (0 + 1 + 2 + 3 + 4) / 5 = 2 ms", fill=PALE_OR, outline=ORANGE, size=44, bold=True)
    box(d, (980, 640, 1820, 800), "L: up to 4 packets wait in the buffer at the start, then it drains to 0", fill=PALE_PU, outline=PINK, size=34)
    text_block(d, (100, 850, ), "Without a buffer, 4 of the 5 packets would be dropped. With a buffer they are delayed, not lost.", 38, GREEN, True, maxw=1700)

def p_flows_numbers(d, im):
    text_block(d, (100, 170), "Capacity of the link: 4 units per slot. Flow rates in slots 1 to 8:", 38, INK, maxw=1700)
    hdr = ["", "1", "2", "3", "4", "5", "6", "7", "8"]
    rows = [("Flow 1", FLOWS[0], CYAN), ("Flow 2", FLOWS[1], ORANGE), ("Flow 3", FLOWS[2], TEAL)]
    tot = [sum(f[t] for f in FLOWS) for t in range(8)]
    x0, y = 140, 270
    for j, h in enumerate(hdr):
        d.text((x0 + 260 + j * 130, y), h, font=font(36, True), fill=GREY) if j else d.text((x0, y), "slot", font=font(36, True), fill=GREY)
    y += 70
    for n, vals, c in rows:
        d.text((x0, y), n, font=font(36, True), fill=c)
        for t, v in enumerate(vals):
            d.text((x0 + 260 + (t + 1) * 130, y), str(v), font=font(36), fill=INK)
        y += 65
    d.line([(x0, y), (x0 + 1300, y)], fill=GREY, width=2); y += 10
    d.text((x0, y), "Total", font=font(36, True), fill=GREEN)
    for t, v in enumerate(tot):
        d.text((x0 + 260 + (t + 1) * 130, y), str(v), font=font(36, True), fill=GREEN)
    text_block(d, (100, 690), "Fixed shares: each flow gets 4/3 = about 1.33 units. Flow 1 wants 3 in slot 1: overload, in several slots.", 36, RED, maxw=1700)
    text_block(d, (100, 790), "Shared link: the total never exceeds 3, which is below the capacity of 4. Nothing is dropped. The same total capacity serves everyone better.", 36, GREEN, maxw=1700)

def p_side_by_side(d, im):
    rows = [("", "Circuit switching", "Packet switching"),
            ("Setup", "Yes: a round trip first", "None: just send"),
            ("Resources", "Reserved for the whole call", "Shared, nothing reserved"),
            ("Address", "Not in the data", "Full destination in every header"),
            ("Bursty traffic", "Wasteful: utilization A/P", "Efficient: statistical multiplexing"),
            ("After a failure", "Circuit breaks, start again", "Packets go another way"),
            ("Guarantees", "Bandwidth and delay", "None (best effort), congestion"),
            ("Example", "Telephone network", "The Internet")]
    y = 160
    for i, (a, b, c) in enumerate(rows):
        hdr = i == 0
        if not hdr:
            d.line([(100, y - 6), (1820, y - 6)], fill=(51, 65, 85), width=2)
        d.text((100, y), a, font=font(36, True), fill=PURPLE)
        d.text((560, y), b, font=font(36, hdr), fill=(CYAN if hdr else INK))
        d.text((1200, y), c, font=font(36, hdr), fill=(GREEN if hdr else INK))
        y += 100 if not hdr else 80

def p_answer_template(d, im):
    box(d, (100, 220, 1820, 480), "", fill=PALE_PU, outline=PURPLE, width=4)
    d.text((140, 230), "Template: two differences", font=font(44, True), fill=PURPLE)
    text_block(d, (140, 295), "1. Circuit reserves resources for the whole connection (setup, transfer, teardown); packet reserves nothing and routes each packet on its own.\n2. Circuit gives guaranteed performance but wastes bandwidth on bursty traffic; packet shares links (statistical multiplexing) but must handle congestion.", 32, INK, maxw=1650, spacing=1.2)
    box(d, (100, 510, 1820, 690), "", fill=PALE_TE, outline=TEAL, width=4)
    d.text((140, 520), "Which does the Internet use?", font=font(44, True), fill=TEAL)
    text_block(d, (140, 585), "Packet switching. One advantage: efficiency (statistical multiplexing), or reliability (easy to re-route), or deployability.", 34, INK, maxw=1650)
    box(d, (100, 730, 1820, 920), "", fill=PALE_OR, outline=ORANGE, width=4)
    d.text((140, 745), "Tip", font=font(44, True), fill=ORANGE)
    text_block(d, (140, 810), "Always give a reason, not just a label: say WHY (peak versus average, setup round trip, bursts, failures).", 34, INK, maxw=1650)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO), "Welcome back. This is video two of lecture one: circuit switching versus packet switching. "
      "By the end you will know the two big ways to build a network, why the telephone network chose one, and why the Internet chose the other.", chapter="Welcome", pause=1.0),
    S(bullets("The question for this video", [
        "Your laptop opens a web page. Its data must cross many links.",
        "Should the network set aside a private line for you?",
        "Or should it chop your data into packets and mix them with everyone else's?"]),
      "Here is the hook. Your laptop opens a web page, and its data has to cross many links shared with millions of other people. "
      "Should the network set aside a private line for you, like the phone network does for a call? Or should it chop your data into small packets and mix them with everyone else's? "
      "We are still in the foundations: this video builds on the vocabulary of video one, and prepares us for the layers in video three."),
    S(bullets("What you need first", [
        "Host = an end device. Node = a router or switch passing data along. Link = the connection between them.",
        "Bandwidth = bits per second a link can carry.",
        "Transmission delay = packet size divided by bandwidth.",
        "Propagation delay = distance divided by signal speed.",
        "Queueing delay = time waiting in line behind other packets."]),
      "Before we start, a quick recap of video one. A host is an end device, like your laptop. A node is a router or a switch that passes data along. A link is the connection between them. "
      "Bandwidth is how many bits per second a link carries. Transmission delay is the packet size divided by the bandwidth. Propagation delay is the distance divided by the signal speed. "
      "And queueing delay is the time spent waiting in line behind other packets. We will meet all of these again."),
]

SCENES += [
    # ---------- Circuit switching ----------
    S(bullets("Analogy: a private road for every trip", [
        "Imagine you must book a private road from your door to your friend's door before you may travel.",
        "While you hold the booking, nobody else can use any part of that road, even when you stand still.",
        "That is circuit switching."]),
      "Let's start with an analogy. Imagine that before you may travel to a friend, you must book a private road all the way from your door to theirs. "
      "While you hold the booking, nobody else can use any part of that road, even when you stop to rest. That is the idea of circuit switching.", chapter="Circuit switching and multiplexing"),
    S(slide_image(L1, 39, "Alexander Graham Bell demonstrated the telephone in 1876, at the US Centenary Exhibition in Philadelphia.", "The telephone network"),
      "The best known example is the telephone network. Alexander Graham Bell demonstrated the telephone in eighteen seventy-six, at an exhibition in Philadelphia. "
      "A phone call needs a steady, uninterrupted stream of voice, so the telephone network was built around reserving a path for each call."),
    S(custom("The telephone network uses circuit switching", p_phone_path(0)),
      "Here is a small telephone network. Alice and Bob are the hosts. The squares marked S are switches: nodes that connect one link to another. "
      "Switching just means moving data from an incoming link to an outgoing link. Circuit switching means that a whole circuit, a reserved path from Alice to Bob, is set up first. It has three phases."),
    S(custom("Phase 1: establish", p_phone_path(1)),
      "Phase one is establish. Alice's call creates a circuit to Bob. Every switch along the path stores information about this connection and reserves resources for it. "
      "If no circuit is available, because every resource on the way is taken, Alice hears a busy signal."),
    S(custom("Phase 2: transfer", p_phone_path(2)),
      "Phase two is transfer. Alice sends data over the circuit, as a continual stream. Notice that the data does not carry a destination address. It doesn't need one, because every switch already knows the path."),
    S(custom("Phase 3: teardown", p_phone_path(3)),
      "Phase three is teardown. When the call is over, Alice tears the circuit down, and all the reserved resources are released so that other calls can use them."),
    S(custom("The switch in circuit switching", p_switch(0)),
      "Now let's look inside one switch. Several circuits arrive on incoming links, and each must leave on some outgoing link. The question is: how does the node connect an incoming link to an outgoing link?"),
    S(custom("The switch in circuit switching", p_switch(1)),
      "In circuit switching the answer is simple. The switch is configured at setup time so that each circuit is wired straight through, from its incoming link to its chosen outgoing link. "
      "It never needs to read anything inside the data. That makes switching very simple and fast."),
    S(custom("Circuit switching with a human operator", p_operator),
      "In the early days, the switch really was a person. An operator sat at a switchboard and plugged each caller straight through to the line they asked for. "
      "Later, in eighteen eighty-nine, Almon Strowger invented the first automatic mechanical switch, and modern switches descend from it."),
    S(custom("Timing in circuit switching", p_circ_timing(0)),
      "Let's draw the timing of a circuit. Each vertical line is one device: Host one, two switches, and Host two. Time runs downward. A slanted bar is a message in flight."),
    S(custom("Timing in circuit switching: establishment", p_circ_timing(1)),
      "First the setup message goes out. Two delays show up in the picture. The slope of the bar is the propagation delay, the time to cross the distance. "
      "The thickness of the bar is the transmission delay, the time to push the message's bits onto the link. The setup message is passed from Host one to Switch one, to Switch two, and on to Host two."),
    S(custom("Timing in circuit switching: round trip", p_circ_timing(2)),
      "Host two answers back along the same path, saying the circuit is ready. Only when this reply arrives can Host one start sending. "
      "So establishing a circuit costs a whole round trip. Remember from video one that a round trip to New York takes at least a hundred and forty milliseconds."),
    S(custom("Timing in circuit switching: transfer", p_circ_timing(3)),
      "Now the transfer. After the setup, the information flows from Host one to Host two as one continuous stream along the reserved path."),
    S(custom("Timing in circuit switching: teardown", p_circ_timing(4)),
      "And at the end, the teardown message releases the circuit. Establish, transfer, teardown: that is the whole life of a circuit."),
    S(custom("Tiny example: the cost of setup", p_setup_example),
      "A tiny example with real numbers. Send one packet of a thousand bits over three links. Each link has a bandwidth of one megabit per second, so transmission takes one millisecond, and propagation takes two milliseconds. "
      "With a circuit, the setup message takes three times one plus two, which is nine milliseconds, and the reply takes nine more. The first bit leaves after eighteen milliseconds. Then the data needs one millisecond to transmit and six to propagate. "
      "Total, about twenty-five milliseconds. Packet switching just sends: three times one plus two is nine milliseconds. For small transfers, setup dominates."),
]
SCENES += pause_question(
    "A circuit is established over a path with a round trip of 140 ms. You then want to send a message that takes 1 ms to transmit. What is the problem?",
    ["None, circuits are fast", "The setup takes about 140 times longer than the message itself", "The message needs an address", "The circuit is shared"], 1,
    "Setup costs a full round trip before any data moves, which hurts short transfers badly.",
    "Pause and think. A circuit is set up over a path with a round trip of a hundred and forty milliseconds, and then you want to send a message that takes one millisecond. What is the problem?",
    "The answer is B. Before a single bit moves, you wait a full round trip, about a hundred and forty times longer than the message itself. This is the setup time weakness, and we will list all four weaknesses soon.")

SCENES += [
    # ---------- Multiplexing ----------
    S(custom("Sharing a link", p_mux_two),
      "Two circuits might need the same outgoing link. Does that break the idea of reservation? No. Circuit switching lets circuits share a link by splitting the link's capacity into fixed parts. This is called multiplexing, meaning many signals on one link.",
      ),
    S(custom("Two ways to multiplex a link", p_td_fd),
      "There are two classic ways. Time-division multiplexing, or TDM, gives each circuit certain time slots in a repeating pattern: it uses the whole link, but only for its own moments. "
      "Frequency-division multiplexing, or FDM, gives each circuit its own band of frequencies, all the time, like radio stations on different channels."),
    S(custom("Time-division multiplexing", p_tdm(0)),
      "Let's look at TDM more closely. On the left are three calls, the blue, the orange and the teal. They are merged onto one cable, and separated again at the far end."),
    S(custom("Time-division multiplexing", p_tdm(1)),
      "Time on the cable is divided into frames, and each frame is divided into slots. Here a frame has six slots, numbered zero to five. "
      "Notice what a frame means here: it is one repeating cycle of slots."),
    S(custom("Time-division multiplexing", p_tdm(2)),
      "The position of a slot inside the frame tells you which conversation the data belongs to. For example, slot zero of every frame always belongs to the blue call, and slots three and four to the orange and teal calls. "
      "The slot is bound to the conversation when the circuit is set up."),
    S(custom("Time-division multiplexing", p_tdm(3)),
      "Two consequences. First, the sender and the receiver must be synchronized, so that the receiver knows where each frame starts. "
      "Second, if a conversation has nothing to say, its slots go empty, and nobody else may use them. The capacity is lost."),
    S(custom("Be careful with the word frame", p_tdm(4)),
      "A warning about words. In TDM, a frame means one repeating cycle of slots. In lecture two, you will meet the link-layer frame, which is a very different thing: a unit of data with a header sent over a link. "
      "Same word, different meaning. Always check which one is meant. Tiny example: a six megabit per second link split into six equal slots gives each circuit exactly one megabit per second, whether it is talking or not."),
    S(slide_image(L1, 53, "Frames contain slots; the slot's position tells which conversation it belongs to.", "Time-division multiplexing and demultiplexing"),
      "Here is the lecture's own picture of the same idea. Three conversations, blue, green and orange, are merged onto one cable. Time is divided into frames, frames into slots, numbered zero to five, and the position of a slot inside the frame decides which conversation it belongs to. "
      "To do this the network must dynamically bind a slot to a conversation when the call starts, and if a conversation does not use its slot, the capacity is lost."),
]

SCENES += [
    # ---------- Strengths and weaknesses
    S(bullets("Strengths of circuit switching", [
        "Predictable performance: known delay, no drops",
        "Easy to reason about",
        "So what is wrong with it? Four weaknesses."]),
      "So what is good about circuit switching? Performance is predictable: once the circuit exists, the delay is known and nothing is dropped. It is also easy to reason about. "
      "Then why isn't the whole world built this way? Because of four weaknesses.", chapter="Strengths and weaknesses"),
    S(custom("Weaknesses of circuit switching", p_weaknesses(1)),
      "Weakness one: not resilient to failure. Any failure along the path, a broken link or a crashed switch, prevents the transmission, and the entire transmission has to be restarted. It is all or nothing.",
      ),
    S(custom("Peak and average rate", p_util(0)),
      "Weakness two needs a picture. Look at the traffic of a typical application over time. It is not flat. It reaches a peak, which we call P, and is idle for much of the time."),
    S(custom("Peak and average rate", p_util(1)),
      "Averaged over time, the traffic has a much lower rate. We call this average rate A."),
    S(custom("Weakness 2: wasted bandwidth", p_util(2)),
      "A circuit has to reserve the peak rate P for the whole connection, because the network can't know when the next burst comes. But only the average A is actually used. "
      "So the utilization, the fraction of the reserved capacity that is really used, is A divided by P."),
    S(custom("Smooth vs bursty", p_ratio),
      "How bad is it? A voice call is smooth: its peak is only about three times its average, a P to A ratio of three to one, so utilization is about one third. That is fine. "
      "But data applications are bursty. A P to A ratio of a hundred to one, or more, is common, which means utilization of one percent or less. A factor of two wasted might be acceptable. A factor of a hundred is not."),
    S(custom("Weaknesses of circuit switching", p_weaknesses(3)),
      "Weakness three: the design is tied to one application. The telephone network was designed around the needs of voice. "
      "The lecture is careful here: this is not a general feature of circuit switching, but part of how the phone network was designed.",
      ),
    S(custom("Weaknesses of circuit switching", p_weaknesses(4)),
      "Weakness four: setup time. Every connection needs a round trip before the first bit can move. For a long phone call that is nothing, but it hurts short transfers, like loading a small web page, a great deal. "
      "Important for the exam: these weaknesses, especially wasted bandwidth and setup time, are the standard material for explaining why the Internet does not use circuit switching.",
      exam="The 4 weaknesses, esp. A/P and setup time"),
]
SCENES += pause_question(
    "An application has peak rate 10 Mbps and average rate 0.1 Mbps. It uses a circuit. What is the utilization?",
    ["100 %", "10 %", "1 %", "0.1 %"], 2,
    "Utilization = A / P = 0.1 / 10 = 0.01 = 1 %.",
    "Quick calculation. An application has a peak rate of ten megabits per second and an average rate of zero point one megabits per second. It uses a circuit. What is the utilization?",
    "The answer is C. Utilization is average divided by peak: zero point one divided by ten is zero point zero one, which is one percent. Ninety nine percent of what the circuit reserves is wasted. That is a data-like application.")
SCENES += [
    S(bullets("How to overcome these problems?", [
        "Paul Baran, 'On Distributed Communications' (1964):",
        "  distributed control: no single central switch in charge",
        "  send a message in small blocks: packets",
        "  store-and-forward delivery",
        "Later analyzed by Leonard Kleinrock: statistical multiplexing"]),
      "How can we fix these problems? In nineteen sixty-four, Paul Baran wrote a paper called On Distributed Communications. His ideas: distributed control, so no single machine is in charge; transferring a message in small blocks called packets; "
      "and store-and-forward delivery, meaning each node receives a whole packet, stores it, and then forwards it. Leonard Kleinrock later analyzed the maths of sharing links this way, which is called statistical multiplexing. We will get to both ideas shortly."),
]

SCENES += [
    # ---------- Taxonomy
    S(custom("Taxonomy of communication networks", p_tree(0)),
      "Let's organize what we know in a family tree. At the top: a communication network. We classify networks by how their nodes exchange information.",
      chapter="Kinds of networks"),
    S(custom("Taxonomy of communication networks", p_tree(1)),
      "There are two main branches. A broadcast network, and a switched network."),
    S(custom("Taxonomy of communication networks", p_tree(2)),
      "In a broadcast network, whatever one node transmits is received by every other node. This usually happens only in local area networks, or LANs. Examples: WiFi, classic Ethernet, and even a lecture hall, where whatever the lecturer says is heard by everybody."),
    S(custom("Taxonomy of communication networks", p_tree(3)),
      "A switched network splits again into two: circuit-switched, like the phone network, and packet-switched, also called a datagram network, like the Internet. The rest of this video compares these two."),
    S(custom("Taxonomy of communication networks", p_tree(4)),
      "Broadcast networks come back in lecture two, which is the link layer. But first, why are they a problem?"),
    S(custom("Broadcast networks and their problems", p_broadcast(1)),
      "Broadcast networks raise three problems. Problem one: limited range. A signal on a shared medium only reaches so far, so it covers just a small area.", exam=None),
    S(custom("Broadcast networks and their problems", p_broadcast(2)),
      "Problem two: coordinating access to the shared medium. If two nodes talk at once, their signals collide. Deciding who talks when is called the multiple access problem, and it fills a big part of the course."),
    S(custom("Broadcast networks and their problems", p_broadcast(3)),
      "Problem three: privacy. Everybody receives everything, so everyone can read what you send. These three problems are why we cannot build the whole Internet as one big broadcast network."),
]

SCENES += [
    # ---------- Packet switching
    S(bullets("Analogy: the postal service", [
        "You do not book a road. You put your letter in an envelope with an address.",
        "Each letter is routed on its own. Letters from many people share the same trucks.",
        "Nothing is reserved in advance."]),
      "Now the other side. Think of the postal service. You do not book a road. You write an address on an envelope and drop it in a box. Every letter is handled on its own, and letters from many people share the same trucks and sorting machines. "
      "Nothing is reserved in advance. That's packet switching.", chapter="Packet switching"),
    S(custom("Packets", p_packet),
      "A packet, also called a datagram, has two parts. The payload, or body, is the data being transferred. The header holds instructions to the network about how to handle the packet, such as where it should go. "
      "Think of a parcel: the address label is the header, and what is in the box is the payload. In packet switching, each packet is switched independently, each header carries the full destination address, and no resources are reserved in advance."),
    S(custom("Timing of packet switching", p_pkt_timing(0)),
      "Here is the timing diagram for packets. Host one sends packet one. As before, the slope of the bar is the propagation delay."),
    S(custom("Timing of packet switching", p_pkt_timing(1)),
      "The thickness of the bar is the transmission time of the packet at Host one: how long it takes to put all its bits onto the link."),
    S(custom("Timing of packet switching", p_pkt_timing(2)),
      "Node one waits until it has received the whole packet, then reads the header. That is the processing delay, the small gap before it forwards the packet to Node two. Then the packet goes to Host two."),
    S(custom("Timing of packet switching: pipelining", p_pkt_timing(3)),
      "Now three packets. While packet one is on the second link, packet two is on the first link. The packets form a staircase. This is called pipelining: all the links work in parallel, instead of waiting for one packet to finish its whole trip."),
    S(custom("Timing of packet switching: pipelining", p_pkt_timing(4)),
      "A tiny example with real numbers. Every link has bandwidth one megabit per second, each packet is one thousand bits, so transmission takes one millisecond per link. "
      "Propagation takes two milliseconds per link, and we ignore processing. There are three links. One packet needs three times one plus two, which is nine milliseconds. "
      "Three packets sent back to back arrive at nine, ten and eleven milliseconds. Not twenty-seven. That is the gain from pipelining."),
    S(custom("A datagram network", p_example_net(0)),
      "Here is the lecture's example network: hosts A to E, and nodes one to seven. Packets are routed one by one through the nodes."),
    S(custom("A datagram network", p_example_net(1)),
      "Host A sends packets to Host D. They travel through Node one, Node five and Node three. The dark blue path shows the route."),
    S(custom("A datagram network", p_example_net(2)),
      "Now Host B also sends to Host D, through Node four, Node five and Node three. The orange packets are interleaved with A's packets on the links they share. "
      "No one reserved anything: the packets simply take turns. Because every packet is routed independently, a later packet could even take a different path."),
]

SCENES += [
    # ---------- Bursts and queues
    S(custom("Bursts", p_bursts),
      "Now the catch. Traffic is bursty: instead of evenly spaced packets, they arrive in clusters, then silence. "
      "Even if the long-term average arrival rate is below the link's transmission rate, during a burst the arrival rate can temporarily exceed it. What should the router do with the excess?",
      chapter="Bursts, buffers and queues"),
    S(custom("Buffers", p_buffer(0)),
      "One option is to drop the packets that don't fit. That works, but it wastes the work already done to bring them this far."),
    S(custom("Buffers", p_buffer(1)),
      "Typically, it is better to add a buffer: memory that saves the excess packets until the burst ends. The packets wait in a queue."),
    S(custom("Buffers: limits", p_buffer(2)),
      "But buffers are not magic. Even with a buffer, packets are sometimes lost, once the buffer is full. In fact, even with an infinite buffer, packets can still be lost in some situations. "
      "And a buffer adds latency, because packets now wait. That waiting time is the queueing delay we met in video one."),
    S(custom("Basic queueing terminology", p_queue_terms),
      "Queueing theory gives us a few terms. The arrival process describes how packets arrive: the average rate A, and the peak rate P. The service process describes how long it takes to send a packet; "
      "for networks it depends on the packet size. W is the average time a packet waits in the queue, the waiting time. And L is the average number of packets waiting in the queue, the length of the queue. "
      "These are background now, and we will use them in later calculations."),
    S(custom("Tiny example: a burst in a queue", p_queue_example),
      "A tiny example. A link sends one packet per millisecond. A burst of five packets arrives at once, then nothing. The first packet goes out immediately. The second waits one millisecond, the third two, the fourth three, and the fifth four. "
      "The average waiting time W is zero plus one plus two plus three plus four, divided by five, which is two milliseconds. At the start, four packets are waiting in the buffer, so the queue length L peaks at four and then drains to zero. "
      "Without a buffer, four of the five packets would be dropped. With one, they are only delayed."),
]

SCENES += [
    # ---------- Statistical multiplexing
    S(custom("Statistical multiplexing: three flows", p_threeflows(0)),
      "Now for the big idea. Here are three flows with bursty arrivals, over eight time slots. Flow one is busy early, flow two in the middle, flow three at the end.",
      chapter="Statistical multiplexing"),
    S(custom("When each flow gets one third", p_threeflows(1)),
      "Suppose each flow is given a third of the capacity, like a circuit would do. During its burst, each flow wants more than its third. The red parts are overload: data that does not fit. "
      "Meanwhile, the other thirds sit idle. So we get frequent overloading."),
    S(custom("When flows share total capacity", p_threeflows(2)),
      "Now let all three flows share the total capacity. Because their bursts happen at different times, they never add up to more than the capacity. There is no overloading at all. "
      "Statistical multiplexing relies on one assumption: not all flows burst at the same time. It is very similar to insurance, and has the same failure case: if everyone has an accident at once, the insurer cannot pay.",
      exam="Why packet switching is efficient (statistical multiplexing)"),
    S(custom("Three flows with numbers", p_flows_numbers),
      "Let's put numbers on it. The link capacity is four units per slot. The three flows have the rates in this table. With fixed shares, each flow gets four thirds, about one point three three units. Flow one wants three in the first slot, so it is overloaded, and so are the others during their bursts. "
      "But if they share, the total in each slot is never more than three, which is below the capacity of four. Nothing is dropped, using the very same capacity."),
    S(custom("How many slots per frame do we need?", p_slots),
      "Let's make it more precise. Time is divided into frames, and frames into slots. Each flow generates packets during each frame. Its peak number of packets per frame is P, and its average is A. "
      "A single flow would need to be given P slots to never drop a packet. But P might be much bigger than A, which is very wasteful. With many flows, however, we can use the Law of Large Numbers."),
    S(custom("The Law of Large Numbers", p_lln_text),
      "The Law of Large Numbers, from about seventeen thirteen, says: take any probability distribution, even a very variable one that ranges from zero to P. Take N samples. "
      "Then their sum is very close to N times the average, and it gets closer, percentage-wise, as N increases. For networks: with many flows sharing, the total number of packets per frame stays near N times A, "
      "so you only need to allocate slightly more than A slots per flow, not P. Sharing smooths out the variations."),
    S(custom("The Law of Large Numbers in numbers", p_lln(0)),
      "An illustration with real numbers. Say each flow sends ten packets in a frame with probability one in five, otherwise nothing. So the peak is ten, and the average is two. One flow alone needs ten slots."),
    S(custom("The Law of Large Numbers in numbers", p_lln(1)),
      "Now share the link between more flows. With four flows we need about eight slots each. With twenty-five flows, about four point four. With a hundred, about three point two. With ten thousand flows, only about two point one, almost exactly the average. "
      "The numbers are rough, but the trend is the point: the more flows, the closer to the average."),
]
SCENES += pause_question(
    "Why does statistical multiplexing work better with MORE flows sharing a link?",
    ["Each flow gets a faster link", "Variations in individual flows average out, so the total is close to N times A", "Packets get smaller", "Circuits are reserved faster"], 1,
    "The Law of Large Numbers: the sum of many samples is close to N times the average, so little extra capacity is needed.",
    "Pause and think. Why does statistical multiplexing work better with more flows sharing a link?",
    "The answer is B. Ups and downs of individual flows average out, so the total is close to N times the average, and you need little extra capacity. This is the Law of Large Numbers.")

SCENES += [
    # ---------- Verdict
    S(bullets("If you were building a network, which would you choose?", [
        "Circuit switching or packet switching?",
        "Let's list what each one gives you."]),
      "Now the verdict. If you were building a network, which would you choose? Let's list what each approach gives us.", chapter="The verdict"),
    S(custom("Circuit vs packet switching", p_compare(0)),
      "Advantages of circuit switching. One: guaranteed bandwidth, so performance is predictable instead of best-effort. Two: a simple abstraction for the application, a reliable channel with no lost or out-of-order packets. "
      "Three: simple forwarding, because switches act by time slot or frequency and never inspect a header. Four: low per-packet overhead, since there is no header on each packet."),
    S(custom("Circuit vs packet switching", p_compare(1)),
      "Disadvantages. Wasted bandwidth: the connection is idle in silent periods, and we can't get the gains of statistical multiplexing. Blocked connections: if resources are insufficient, the connection is refused, so we can't give everyone okay service. "
      "Network state: nodes store per-connection information, which makes failures more disruptive. And setup delay: no communication happens until the setup is done.",
      exam="Circuit vs packet: 2017, 2024 Moed B"),
    S(custom("Circuit vs packet switching", p_compare(2)),
      "Packet switching has three advantages. Reliability: routers know nothing about individual conversations, so after a failure it is easy to switch to a different path. "
      "Efficiency: it exploits statistical multiplexing. Deployability: it is easier for different parties to connect their networks, because nobody promises to reserve resources for anyone else. "
      "The disadvantage: packet switching must handle congestion. Routers need more buffering and smarter dropping, and it is harder to give delay or bandwidth guarantees.",
      exam="Circuit vs packet: 2017, 2024 Moed B"),
    S(custom("Circuit vs packet: side by side", p_side_by_side),
      "Here is everything side by side. Setup: circuits need a round trip, packets just send. Resources: reserved for the whole call, or shared. Address: not in the data for circuits, a full destination address in every packet header. "
      "Bursty traffic: wasteful for circuits, efficient for packets. After a failure: a circuit breaks and must restart, while packets simply go another way. Guarantees: circuits can promise bandwidth and delay, packet switching is best effort. "
      "The phone network is the circuit example, and the Internet is the packet example."),
    S(custom("How to answer the exam question", p_answer_template),
      "Here is how to answer the typical exam question: give two differences between circuit and packet switching. "
      "One: circuit switching reserves resources for the whole connection, with setup, transfer and teardown, while packet switching reserves nothing and routes each packet on its own. "
      "Two: circuits give guaranteed performance but waste bandwidth on bursty traffic, while packets share links through statistical multiplexing but must handle congestion. "
      "If asked which one the Internet uses, say packet switching, and give one advantage such as efficiency. Always give a reason, not just a label.",
      exam="Two differences + which one the Internet uses (2024 Moed B)"),
    S(custom("Choosing for a scenario", p_scenarios),
      "Important for the exam: you may be asked to choose for a scenario. A fixed number of stations with fixed connection times: circuit, because the load is steady. A network with many link failures: packet, because packets re-route. "
      "Very many sources each sending a little, unpredictably: packet, thanks to statistical multiplexing. Urgent messages that must arrive in real time: circuit, for its guaranteed delay. "
      "And remember: the Internet uses packet switching.",
      exam="Pick circuit or packet: 2017 Moed B Q4.5"),
    S(bullets("Common mix-ups", [
        "Circuit switching reserves the PEAK rate, so utilization is A/P. Do not reserve the average.",
        "'Frame' in TDM = a repeating cycle of slots. The link-layer frame (lecture 2) is different.",
        "Datagram (packet-switched) networks need an address in EVERY packet. Circuit data needs none.",
        "Packet switching is not always better: it gives no guarantees and must handle congestion.",
        "Statistical multiplexing fails if all flows burst together (insurance failure case)."]),
      "A few common mix-ups. Circuit switching reserves the peak rate, so utilization is average over peak, not the other way around. "
      "A frame in TDM is a repeating cycle of slots, and is not the link-layer frame of lecture two. Packets need a destination address in every header, while data in an established circuit needs none. "
      "Packet switching is not always better: it can't promise delay or bandwidth, and it has to handle congestion. And statistical multiplexing fails if all flows burst together, which is the insurance failure case."),
]
SCENES += [
    S(bullets("Summary", [
        "Circuit switching: establish, transfer, teardown. Reserves resources. Phone network.",
        "Multiplexing a link by time (TDM, slots in frames) or frequency (FDM).",
        "Weaknesses: not resilient, wasted bandwidth (A/P: voice 3:1, data 100:1+), tied to voice, setup time.",
        "Packet switching: header + payload, each packet routed independently, nothing reserved.",
        "Bursts need buffers, which add queueing delay. Statistical multiplexing + Law of Large Numbers = efficiency.",
        "Packet: reliable, efficient, deployable, but must handle congestion. The Internet uses it."]),
      "Let's summarize. Circuit switching sets up a reserved path in three phases: establish, transfer and teardown. It multiplexes a link by time slots or by frequencies. "
      "Its weaknesses are poor resilience, wasted bandwidth, a design tied to voice, and setup time. Utilization is average over peak: about a third for voice, one percent or less for data. "
      "Packet switching sends packets with a header and a payload, routed independently, with nothing reserved. Bursts need buffers, which add queueing delay. "
      "Statistical multiplexing and the Law of Large Numbers make sharing efficient. Packet switching is reliable, efficient and easy to deploy, but must handle congestion, and it is what the Internet uses.", chapter="Summary"),
    S(bullets("Answer from memory before video 3", [
        "1. Name the three phases of circuit switching. Why does setup cost a full round trip?",
        "2. Why is the utilization of a circuit A over P? What are typical P/A ratios for voice and data?",
        "3. Give two advantages of packet switching and one disadvantage.",
        "Then try the questions under this video on the course website."]),
      "Before video three, close your notes and answer these from memory. One: name the three phases of circuit switching, and explain why setup costs a full round trip. "
      "Two: why is the utilization of a circuit average over peak, and what are the typical ratios for voice and data? Three: give two advantages and one disadvantage of packet switching. "
      "In the next video we move to lecture two and meet the layers of the Internet. See you there."),
]

QUESTIONS = [
    {"q": "Which is the correct order of the phases of circuit switching?",
     "options": ["Transfer, establish, teardown", "Establish, transfer, teardown", "Establish, teardown, transfer", "Teardown, establish, transfer"],
     "answer": 1, "explain": "A circuit is first established (resources reserved), then data is transferred, and finally the circuit is torn down."},
    {"q": "In an established circuit, why doesn't each piece of data need a destination address?",
     "options": ["Because the data is encrypted", "Because every switch already stores the path of the connection", "Because the destination is a broadcast address", "Because the switches guess it"],
     "answer": 1, "explain": "Nodes along the path stored the connection information at setup, so they know where to send the stream."},
    {"q": "A link carries a TDM frame of 6 slots and has bandwidth 12 Mbps. What rate does each circuit (one slot per frame) get?",
     "options": ["1 Mbps", "2 Mbps", "6 Mbps", "12 Mbps"],
     "answer": 1, "explain": "12 Mbps divided into 6 equal slots gives 2 Mbps per circuit, whether or not it is talking."},
    {"q": "An application has peak rate P = 20 Mbps and average rate A = 0.2 Mbps. Its circuit utilization is:",
     "options": ["100 %", "10 %", "1 %", "0.1 %"],
     "answer": 2, "explain": "Utilization = A / P = 0.2 / 20 = 0.01 = 1 %. (Utilization A/P is the standard argument for why circuits suit bursty data badly; it supports circuit-vs-packet questions such as 2017 Moed B Q4.5 and 2024 Moed B Q4.1.)", "exam": True},
    {"q": "Which of these is NOT one of the four weaknesses of circuit switching listed in the lecture?",
     "options": ["Not resilient to failure", "Wastes bandwidth", "Needs a destination address in every packet", "Setup time"],
     "answer": 2, "explain": "Circuit switching needs no address on data. Needing a full address in every packet is a feature of packet (datagram) switching. The four weaknesses: not resilient, wasted bandwidth, design tied to voice, setup time."},
    {"q": "Statistical multiplexing relies on the assumption that:",
     "options": ["All flows send at their peak together", "Flows do not all burst at the same time", "Every flow has a reserved circuit", "Buffers are infinite"],
     "answer": 1, "explain": "If bursts of different flows happen at different times, the shared link rarely overloads. The failure case, like in insurance, is when everyone bursts at once."},
    {"q": "As more flows share a link, the allocation needed per flow gets closer to:",
     "options": ["The peak P", "The average A", "Zero", "Twice the peak"],
     "answer": 1, "explain": "Law of Large Numbers: the sum of N samples is very close to N times the average A, percentage-wise closer as N grows."},
    {"q": "A network has very many sources, each sending a little, unpredictably. Which switching method fits best, and why?",
     "options": ["Circuit, because of guaranteed bandwidth", "Packet, because of statistical multiplexing", "Circuit, because it needs no header", "Packet, because it has no congestion"],
     "answer": 1, "explain": "Bursty, unpredictable sources waste a reserved circuit, but share a packet-switched link efficiently. (Like 2017 Moed B, Q4.5.)", "exam": True},
    {"q": "Name one advantage of packet switching over circuit switching, and one advantage of circuit switching over packet switching.",
     "open": True, "exam": True,
     "explain": "Packet over circuit: any of efficiency (statistical multiplexing), reliability (easy fail-over to another path, routers keep no per-conversation state), deployability (no reservations between networks). "
                "Circuit over packet: any of guaranteed bandwidth/predictable performance, simple abstraction (reliable channel), simple forwarding, low per-packet overhead. The Internet uses packet switching. (Like 2024 Moed B, Q4.1 and 2017 Moed B, Q4.5.)"},
    {"q": "Explain why a TDM link wastes capacity, and why statistical multiplexing does not. Use the words peak and average.",
     "open": True,
     "explain": "With TDM each circuit owns its slots; the capacity must cover the peak rate P, but the circuit uses only the average A, so the unused slots are lost (utilization A/P). In statistical multiplexing the flows share the capacity, and since flows rarely peak together, the total is close to N times A (Law of Large Numbers), so little more than the average per flow is needed."},
    {"q": "In this video's TDM description, what does the word 'frame' mean?",
     "options": ["A link-layer data unit with a header", "One repeating cycle of slots", "A single packet", "A TCP segment"],
     "answer": 1, "explain": "In TDM a frame is a repeating cycle of slots. It is not the link-layer frame of lecture 2."},
]

EXAM_FOCUS = [
    "Circuit vs packet switching as a short explain question: know 2 advantages and 2 disadvantages of each, and which one the Internet uses.",
    "Circuit weaknesses: wasted bandwidth (utilization A/P; voice 3:1, data 100:1 or more) and setup time (a full round trip).",
    "Statistical multiplexing: why sharing works (bursts do not coincide, Law of Large Numbers) and its failure case. Background for later calculations with queues and delays.",
    "Pick circuit or packet for a given scenario and justify it.",
]

EXAM_PRACTICE = [
    "2017 Moed B, Question 4, part 5 (exam/67594_2017_1_2_1.pdf): for four network descriptions (fixed stations and call times; many link failures; very many small unpredictable sources; urgent real-time messages) choose circuit or packet switching and explain why. No official solution for this exam is in exam/exam - solved/, so check your answers against the reasoning in this video.",
    "2024 Moed B, Question 4, parts 1(a) and 1(b) (exam/67594_2024_2_2_1.pdf, dated 16.09.2024): two differences between circuit and packet switching; which one the Internet uses and one advantage of it. No official solution for this exam is in the folder (moed-b-sol.pdf is the 3.3.2025 Moed B, a different exam).",
]

CHEATSHEET = [
    "Circuit switching: establish (reserve resources, else busy signal), transfer (continual stream, no address), teardown.",
    "Setup costs a full round trip before any data; teardown releases the resources.",
    "Multiplexing: TDM = time slots in repeating frames (frame here = a TDM cycle, NOT a link-layer frame); FDM = frequency bands. Unused slots are lost.",
    "Utilization of a circuit = A / P (average over peak). Voice P:A about 3:1 (33 %); data 100:1 or more (1 % or less).",
    "Four weaknesses: not resilient to failure, wasted bandwidth, design tied to voice, setup time.",
    "Packet = header (instructions, full destination address) + payload (data). Each packet routed independently, nothing reserved.",
    "Pipelining: links work in parallel; 3 packets over 3 links with tx 1 ms and prop 2 ms arrive at 9, 10, 11 ms.",
    "Bursts: transient arrival rate can exceed the link rate; buffers hold the excess but add delay; W = waiting time, L = queue length, A = average rate, P = peak rate.",
    "Statistical multiplexing bets that flows do not burst together (insurance); Law of Large Numbers: sum of N samples is close to N times A.",
    "Circuit: guaranteed bandwidth, simple abstraction, simple forwarding, low per-packet overhead. Packet: reliability, efficiency, deployability, but must handle congestion. The Internet = packet switching.",
]
