from engine import *
import math

L5 = "lectures/5 topologies + intradomain routing.pptx.pdf"

VIDEO = {
    "id": "v15-traffic-engineering-ecmp-hashing",
    "number": 15,
    "lecture": 5,
    "lecture_title": "Topologies + intradomain routing",
    "title": "Traffic engineering II: link weights, ECMP and hashing",
    "subtitle": "What can OSPF link weights and equal-cost multipath really achieve, and how routers split traffic with hashing",
    "source": "Lecture 5, slides 63-79",
    "recitation": None,
}

# ---------------- helpers ----------------
def bullets_low(title, items, upto=None):
    """Like engine.bullets, but starts lower so the exam badge (top right, y 100-200) stays clear."""
    def f(ctx):
        im, d = base(ctx, title)
        y = 245
        n = len(items) if upto is None else upto
        for i, it in enumerate(items[:n]):
            sub = it.startswith("  ")
            txt = it.strip()
            x = 160 if sub else 100
            size = 38 if sub else 44
            active = upto is not None and i == n - 1
            col = INK if (active or upto is None) else GREY
            dot = PURPLE if active or upto is None else DIM
            d.ellipse([x, y + size * 0.45, x + 16, y + size * 0.45 + 16], fill=dot) if not sub else d.rectangle([x, y + size * 0.5, x + 14, y + size * 0.5 + 6], fill=dot)
            y = text_block(d, (x + 40, y), txt, size, col, bold=(active and not sub), maxw=W - x - 200) + 16
        return im
    return f

def chip(d, x, y, text, size=26, color=INK, fill=BG, outline=None, bold=True, pad=7):
    f = font(size, bold)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - w / 2 - pad, y - size * 0.78, x + w / 2 + pad, y + size * 0.78], radius=9, fill=fill, outline=outline)
    d.text((x - w / 2, y - size * 0.64), text, font=f, fill=color)

TOP_FRAC = {"D": 0.18, "E": 0.34, "F": 0.5}

def draw_graph(d, pos, edges, style=None, labels=None, nodes=None, r=34, nsize=30):
    """edges: list of 'XY' strings. style[e]=(color,width). labels[e]=(text,color[,frac]) frac measured from e[0]."""
    style, labels, nodes = style or {}, labels or {}, nodes or {}
    for e in sorted(edges, key=lambda e: style.get(e, (DIM, 4))[1]):
        col, w = style.get(e, (DIM, 4))
        d.line([pos[e[0]], pos[e[1]]], fill=col, width=w)
    for e, lab in labels.items():
        text, col = lab[0], lab[1]
        fr = lab[2] if len(lab) > 2 else 0.3
        if fr == 0.3 and e[0] in "ABC" and e[1] in "DEF":
            fr = TOP_FRAC[e[1]]
        p, q = pos[e[0]], pos[e[1]]
        chip(d, p[0] + (q[0] - p[0]) * fr, p[1] + (q[1] - p[1]) * fr, text, 26, col, BG, col)
    for n, p in pos.items():
        fill, out = nodes.get(n, (CARD, PURPLE))
        circle(d, p, r, fill=fill, outline=out, width=4)
        center_text(d, p[0], p[1], n, nsize, INK, True)

def darrow(d, p, q, r=36, color=PURPLE, width=6, label=None, lcolor=None, off=(0, 0), head=22):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    a = (p[0] + r * math.cos(ang), p[1] + r * math.sin(ang))
    b = (q[0] - r * math.cos(ang), q[1] - r * math.sin(ang))
    arrow(d, a, b, color=color, width=width, head=head)
    if label:
        chip(d, (a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], label, 28, lcolor or color, BG, lcolor or color)

def side(d, x, y, lines, size=34, maxw=640, gap=14):
    for t in lines:
        text, col = t[0], t[1]
        bold = t[2] if len(t) > 2 else False
        y = text_block(d, (x, y), text, size, col, bold=bold, maxw=maxw) + gap
    return y

KB = {"A": (260, 850), "B": (660, 850), "C": (1060, 850), "D": (260, 350), "E": (660, 350), "F": (1060, 350)}
KB25 = {"C": (260, 850), "B": (660, 850), "A": (1060, 850), "F": (260, 350), "E": (660, 350), "D": (1060, 350)}
K_EDGES = [a + b for a in "ABC" for b in "DEF"]
E3 = [e for e in K_EDGES if e != "BE"]
U_NODE = (PALE_OR, ORANGE)
W_NODE = (PALE_TE, TEAL)
HL_NODE = (PALE_PU, PINK)

def k33_scene(title, edges=K_EDGES, pos=KB, style=None, labels=None, nodes=None, right=None, size=35):
    def p(d, im):
        draw_graph(d, pos, edges, style, labels, nodes)
        if right:
            side(d, 1190, 330, right, size=size, maxw=680)
    return custom(title, p)

def case_table(title, rows, head=None, note=None):
    """rows: list of (left, right, color). Shows first rows progressively via closure parameter."""
    def build(upto):
        def p(d, im):
            y = 170
            if head:
                y = text_block(d, (100, y), head, 38, INK, True, maxw=1700) + 16
            for i, (a, b, col) in enumerate(rows[:upto]):
                h = 120 if len(b) < 90 else 150
                box(d, (100, y, 1820, y + h), "", fill=CARD, outline=col, width=4)
                text_block(d, (130, y + 14), a, 34, col, True, maxw=520)
                text_block(d, (680, y + 14), b, 33, INK, maxw=1100)
                y += h + 18
            if note and upto >= len(rows):
                box(d, (100, y + 6, 1820, y + 106), note, fill=PALE_RE if "No" in note[:4] else PALE_TE, outline=RED if "No" in note[:4] else TEAL, size=36, bold=True)
        return custom(title, p)
    return build

# ---------------- diagrams ----------------
def p_two_paths(step):
    def p(d, im):
        pos = {"s": (300, 560), "u": (960, 360), "v": (960, 780), "t": (1620, 560)}
        text_block(d, (100, 150), "Demand: 15 units from s to t. Two separate routes.", 38, INK, True, maxw=1300)
        top = ORANGE if step in (1, 3) else DIM
        bot = TEAL if step in (2, 3) else DIM
        if step == 4: top, bot = GREEN, GREEN
        d.line([pos["s"], pos["u"]], fill=top, width=10); d.line([pos["u"], pos["t"]], fill=top, width=10)
        d.line([pos["s"], pos["v"]], fill=bot, width=10); d.line([pos["v"], pos["t"]], fill=bot, width=10)
        for n, c in pos.items():
            circle(d, c, 36, fill=CARD, outline=PURPLE, width=4); center_text(d, c[0], c[1], n, 32, INK, True)
        chip(d, 640, 440, "capacity 10", 30, ORANGE, BG, ORANGE); chip(d, 1300, 440, "capacity 10", 30, ORANGE, BG, ORANGE)
        chip(d, 640, 690, "capacity 5", 30, TEAL, BG, TEAL); chip(d, 1300, 690, "capacity 5", 30, TEAL, BG, TEAL)
        if step == 1:
            box(d, (100, 880, 1830, 1000), "All on the top route: load 15 on capacity 10, congestion 1.5.   (All on the bottom: 3.0.)", fill=PALE_OR, outline=ORANGE, size=36)
        if step == 2:
            box(d, (100, 880, 1830, 1000), "ECMP equal split, 7.5 each: top 0.75, bottom 7.5 / 5 = 1.5.   Congestion 1.5.", fill=PALE_TE, outline=TEAL, size=36)
        if step == 3:
            box(d, (100, 880, 1830, 1000), "Best ECMP can do: congestion 1.5.", fill=PALE_RE, outline=RED, size=40, bold=True)
        if step == 4:
            box(d, (100, 880, 1830, 1000), "Optimal: split 10 and 5 (ratio 2 to 1). Both routes exactly full: congestion 1.", fill=(20, 70, 55), outline=GREEN, size=36, bold=True)
    return p

def p_ecmp_example(step):
    pos = {"P": (160, 650), "Q": (400, 430), "R": (760, 330), "T": (1000, 520), "S": (640, 590), "U": (400, 790), "V": (640, 930), "X": (1000, 800)}
    ed = {"PQ": 3, "PU": 2, "QR": 2, "QS": 1, "RT": 1, "ST": 3, "US": 1, "SX": 5, "UV": 3, "VX": 3}
    def p(d, im):
        st, lb = {}, {}
        for e, w in ed.items():
            lb[e] = (str(w), GREY, 0.5)
        if step >= 1:
            for e in ("PU", "US", "SX"): st[e] = (ORANGE, 10); lb[e] = (str(ed[e]), ORANGE, 0.5)
        if step >= 2:
            for e in ("UV", "VX"): st[e] = (TEAL, 10); lb[e] = (str(ed[e]), TEAL, 0.5)
        if step >= 3:
            for e in ("PQ", "QS"): st[e] = (DIM, 4)
        nodes = {"P": (PALE_OR, ORANGE), "X": (PALE_TE, TEAL)}
        draw_graph(d, pos, list(ed), st, lb, nodes)
        text_block(d, (100, 150), "Traffic enters at P and must reach X.  (Slide 67)", 36, GREY, maxw=1200)
        if step >= 1:
            box(d, (1130, 300, 1850, 370), "Path P, U, S, X:  2 + 1 + 5 = 8", fill=PALE_OR, outline=ORANGE, size=34)
        if step >= 2:
            box(d, (1130, 390, 1850, 460), "Path P, U, V, X:  2 + 3 + 3 = 8", fill=PALE_TE, outline=TEAL, size=34)
        if step >= 3:
            box(d, (1130, 480, 1850, 550), "Path P, Q, S, X:  3 + 1 + 5 = 9 (longer)", fill=CARD, outline=DIM, size=34, color=GREY)
            box(d, (1130, 600, 1850, 720), "Tie at U: U splits 1/2 to S and 1/2 to V", fill=(20, 70, 55), outline=GREEN, size=34, bold=True)
    return p

def p_ecmp_illus(step):
    pos = {"L": (260, 560), "U": (640, 380), "D": (640, 780), "M1": (1000, 250), "M2": (1000, 470), "M3": (1000, 780), "R": (1380, 560)}
    E = [("L", "U", "0.5", 0.5), ("L", "D", "0.5", 0.5), ("U", "M1", "0.25", 0.5), ("U", "M2", "0.25", 0.5), ("D", "M3", "0.5", 0.5),
         ("M1", "R", "0.25", 0.5), ("M2", "R", "0.25", 0.5), ("M3", "R", "0.5", 0.5)]
    def p(d, im):
        text_block(d, (100, 150), "Incoming flow 1. Every router splits EVENLY among its next hops.  (Slide 68)", 36, GREY, maxw=1500)
        show = {0: [], 1: [0, 1], 2: [0, 1, 2, 3, 4], 3: list(range(8))}[step]
        for i, (a, b, lab, fr) in enumerate(E):
            if i in show:
                big = float(lab) >= 0.5
                col = ORANGE if big else CYAN
                darrow(d, pos[a], pos[b], 30, col, 10 if big else 6, lab, col)
            else:
                d.line([pos[a], pos[b]], fill=DIM, width=3)
        for n, c in pos.items():
            circle(d, c, 30, fill=CARD, outline=PURPLE, width=4)
        arrow(d, (60, 560), (225, 560), color=PURPLE, width=8)
        d.text((60, 600), "flow 1", font=font(30, True), fill=PURPLE)
        if step >= 3:
            arrow(d, (1420, 560), (1700, 560), color=PURPLE, width=8)
            d.text((1560, 600), "flow 1", font=font(30, True), fill=PURPLE)
            box(d, (100, 900, 1830, 1000), "Even split at every router, yet the end-to-end split over the 3 paths is 0.25 / 0.25 / 0.5.", fill=PALE_OR, outline=ORANGE, size=38, bold=True)
    return p

def p_nhalf(step):
    def p(d, im):
        # path vertices
        xs = [260, 520, 780, 1040, 1300]
        y0 = 360
        tpos = (780, 860)
        names = ["s = v1", "v2", "v3", "...", "v(n-1)"]
        for i in range(4):
            d.line([(xs[i], y0), (xs[i + 1], y0)], fill=DIM if step < 1 else CYAN, width=8)
            chip(d, (xs[i] + xs[i + 1]) / 2, y0 - 50, "cap n", 28, CYAN, BG, CYAN)
        for i, x in enumerate(xs):
            if i == 3:
                continue
            d.line([(x, y0), tpos], fill=ORANGE if step >= 1 else DIM, width=4)
        for i, x in enumerate(xs):
            if i == 3:
                center_text(d, x, y0, "...", 44, GREY, True); continue
            circle(d, (x, y0), 40, fill=CARD, outline=PURPLE, width=4); center_text(d, x, y0, names[i], 22, INK, True)
        circle(d, tpos, 44, fill=PALE_TE, outline=TEAL, width=4); center_text(d, tpos[0], tpos[1], "t", 36, INK, True)
        if step >= 1:
            for i, x in enumerate(xs):
                if i == 3: continue
                chip(d, x + (tpos[0] - x) * 0.25, y0 + (tpos[1] - y0) * 0.25, "cap 1", 24, ORANGE, BG, ORANGE)
        text_block(d, (100, 150), "n vertices. Path edges have capacity n. Each path vertex has its own edge of capacity 1 to t. Demand: about n units from s to t.", 32, INK, maxw=880)
        if step >= 2:
            box(d, (1100, 560, 1840, 720), "Optimum: send 1 unit down EACH capacity-1 edge. Congestion at most 1.", fill=(20, 70, 55), outline=GREEN, size=32, bold=True)
        if step >= 3:
            box(d, (1100, 740, 1840, 960), "ECMP: the first node that has t as a next hop still holds ALL the traffic, and it must give t at least half. That edge has capacity 1, so congestion >= n/2.", fill=PALE_RE, outline=RED, size=30, bold=True)
    return p

def p_decision(step):
    qs = [("1. What does the optimum REQUIRE?", "Find the cut that is saturated. It tells you the exact load every edge must carry, and so the exact split ratios at each node.", ORANGE),
          ("2. What can ECMP DO?", "Only shortest paths (positive weights, no loops). Only EVEN splits among equal-cost next hops: 1/2, 1/3, 1/4... Routing depends on the destination only.", PURPLE),
          ("3. Compare", "Possible: choose weights, list distances and next hops, compute loads, confirm they match.  Impossible: case analysis on how the critical node can split.", TEAL)]
    def p(d, im):
        y = 230
        for i, (h, t, col) in enumerate(qs):
            if i >= step: break
            box(d, (100, y, 1820, y + 220), "", fill=CARD, outline=col, width=5)
            d.text((140, y + 18), h, font=font(44, True), fill=col)
            text_block(d, (140, y + 92), t, 34, INK, maxw=1600)
            y += 245
    return p

def p_heuristic(step):
    def p(d, im):
        boxes = [(160, 300, 700, 440, "1. start with some weights", ORANGE), (800, 300, 1340, 440, "2. 'what if' model: compute ECMP paths and link loads", PURPLE),
                 (1440, 300, 1800, 440, "3. score: congestion", RED), (800, 600, 1340, 740, "4. change ONE weight a little", CYAN), (160, 600, 700, 740, "5. better? keep. Worse? undo", GREEN)]
        for i, (x0, y0, x1, y1, t, col) in enumerate(boxes):
            if i < step:
                box(d, (x0, y0, x1, y1), t, fill=CARD, outline=col, size=32, bold=True)
        if step >= 2: arrow(d, (700, 370), (800, 370), GREY, 6)
        if step >= 3: arrow(d, (1340, 370), (1440, 370), GREY, 6)
        if step >= 4: arrow(d, (1620, 450), (1340, 650), GREY, 6)
        if step >= 5: arrow(d, (800, 670), (700, 670), GREY, 6); arrow(d, (430, 590), (430, 450), GREY, 6, label="repeat many times", label_offset=(150, 0), label_size=30)
        if step >= 5:
            box(d, (160, 840, 1800, 960), "Clearly suboptimal (it can get stuck), but shown effective in some real networks.", fill=PALE_OR, outline=ORANGE, size=36, bold=True)
    return p

def p_roundrobin(step):
    def p(d, im):
        pos = {"R1": (300, 560), "up": (960, 340), "dn": (960, 780), "R2": (1620, 560)}
        for a, b in (("R1", "up"), ("R1", "dn"), ("up", "R2"), ("dn", "R2")):
            d.line([pos[a], pos[b]], fill=(56, 140, 200), width=8)
        for n, c in pos.items():
            circle(d, c, 36, fill=CARD, outline=PURPLE, width=4)
        center_text(d, 300, 620, "router 1", 28, GREY); center_text(d, 1620, 620, "router 2", 28, GREY)
        chip(d, 960, 270, "fast path", 28, GREEN, BG, GREEN); chip(d, 960, 850, "slow path", 28, RED, BG, RED)
        if step >= 1:
            text_block(d, (100, 150), "Round-robin: packets 1, 2, 3, 4 of ONE connection alternate between the paths.", 34, INK, True, maxw=1000)
            for i, (x, y, k) in enumerate([(560, 400, "1"), (560, 720, "2"), (780, 370, "3"), (780, 750, "4")]):
                pass
            chip(d, 620, 440, "pkt 1", 26, ORANGE, BG, ORANGE); chip(d, 620, 690, "pkt 2", 26, ORANGE, BG, ORANGE)
            chip(d, 1130, 440, "pkt 3", 26, ORANGE, BG, ORANGE); chip(d, 1130, 690, "pkt 4", 26, ORANGE, BG, ORANGE)
        if step >= 2:
            box(d, (100, 900, 1830, 1000), "Arrival order at router 2:  1, 3, 2, 4.   Reordering! And each path gives different performance.", fill=PALE_RE, outline=RED, size=36, bold=True)
    return p

def p_hash_buckets(step):
    def p(d, im):
        text_block(d, (100, 150), "Per-flow hashing: same flow, same link.", 36, INK, True, maxw=1000)
        flows = [("flow 1", "UDP, 1.1.1.1, 5001, DNS, 53"), ("flow 2", "UDP, 2.2.2.2, 6120, DNS, 53"), ("flow 3", "TCP, 3.3.3.3, 4455, WEB, 80"), ("flow 4", "TCP, 4.4.4.4, 7001, WEB, 80")]
        res = [0, 1, 1, 0]
        d.text((120, 210), "5-tuple (protocol, src IP, src port, dst IP, dst port)", font=font(28, True), fill=GREY)
        for i, (n, t) in enumerate(flows):
            y = 270 + i * 120
            box(d, (100, y, 1000, y + 90), "", fill=CARD, outline=DIM)
            d.text((120, y + 22), n, font=font(32, True), fill=CYAN)
            d.text((300, y + 26), t, font=font(30), fill=INK)
            if step >= 1:
                arrow(d, (1010, y + 45), (1210, y + 45), PURPLE, 6)
        if step >= 1:
            box(d, (1220, 270, 1500, 740), "hash\nfunction\n\nhash value\nmod k", fill=PALE_PU, outline=PURPLE, size=34, bold=True)
        if step >= 2:
            for i, r in enumerate(res):
                y = 270 + i * 120
                arrow(d, (1510, y + 45), (1620, y + 45), PURPLE, 6)
                box(d, (1630, y, 1840, y + 90), f"link {r}", fill=(PALE_OR if r == 0 else PALE_TE), outline=(ORANGE if r == 0 else TEAL), size=34, bold=True)
        if step >= 3:
            box(d, (100, 800, 1830, 1000), "k = number of outgoing links (buckets). Same input, same output (deterministic): all packets of a flow take one path, so no reordering. Different flows spread out roughly evenly.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_collision(step):
    def p(d, im):
        text_block(d, (100, 150), "Hashing balances FLOWS, not BYTES.", 40, INK, True, maxw=1500)
        flows = [("A", 3, 0), ("B", 1, 1), ("C", 2, 1), ("D", 1, 0), ("E", 2, 0), ("F", 1, 1)]
        d.text((120, 240), "6 flows, rates (Mbps):", font=font(32, True), fill=GREY)
        x = 120
        for n, r, _ in flows:
            box(d, (x, 290, x + 220, 380), f"{n}: {r}", fill=CARD, outline=CYAN, size=36, bold=True)
            x += 240
        if step >= 1:
            d.text((120, 420), "The hash sends each flow to link 0 or link 1 (perfectly legal, random-looking):", font=font(32), fill=INK)
            for lk, col, y in ((0, ORANGE, 490), (1, TEAL, 640)):
                fl = [(n, r) for n, r, l in flows if l == lk]
                box(d, (120, y, 460, y + 110), f"link {lk}", fill=CARD, outline=col, size=38, bold=True)
                xx = 480
                for n, r in fl:
                    box(d, (xx, y, xx + r * 110, y + 110), f"{n}", fill=(PALE_OR if lk == 0 else PALE_TE), outline=col, size=34, bold=True)
                    xx += r * 110 + 10
                d.text((xx + 20, y + 28), f"total {sum(r for n, r in fl)}", font=font(38, True), fill=col)
        if step >= 2:
            box(d, (120, 800, 1800, 990), "Perfect even split would be 5 and 5. The hash gave 6 and 4. With only a few flows, or a few huge ('elephant') flows, hashing can be quite uneven. "
                "And ONE flow can never be split.", fill=PALE_RE, outline=RED, size=34)
    return p

def p_dns_table(step):
    rows = [("1", "UDP, 5.5.5.5, 4001, DNS, 53", "new", "0", "next becomes 1"), ("2", "UDP, 6.6.6.6, 4002, DNS, 53", "new", "1", "next becomes 0"),
            ("3", "UDP, 5.5.5.5, 4001, DNS, 53", "seen", "0", "stored value"), ("4", "UDP, 7.7.7.7, 4003, DNS, 53", "new", "0", "next becomes 1")]
    def p(d, im):
        text_block(d, (100, 150), "The mechanism in the exam: next = 0 at the start. Hash input = 5-tuple.", 34, INK, True, maxw=1500)
        d.text((120, 215), "packet", font=font(28, True), fill=GREY); d.text((260, 215), "tuple", font=font(28, True), fill=GREY)
        d.text((900, 215), "new?", font=font(28, True), fill=GREY); d.text((1060, 215), "link", font=font(28, True), fill=GREY); d.text((1200, 215), "what happens", font=font(28, True), fill=GREY)
        for i, (n, t, new, lk, wh) in enumerate(rows):
            y = 260 + i * 95
            box(d, (100, y, 1820, y + 80), "", fill=CARD, outline=DIM)
            d.text((130, y + 20), n, font=font(32, True), fill=CYAN); d.text((260, y + 22), t, font=font(30), fill=INK)
            d.text((910, y + 22), new, font=font(30, True), fill=(ORANGE if new == "new" else GREY))
            d.text((1070, y + 18), lk, font=font(36, True), fill=(ORANGE if lk == "0" else TEAL)); d.text((1200, y + 22), wh, font=font(30), fill=GREY)
        if step >= 1:
            box(d, (100, 670, 940, 960), "", fill=PALE_TE, outline=TEAL)
            text_block(d, (130, 685), "(a) bug zeroes dst IP and dst port", 34, TEAL, True, maxw=780)
            text_block(d, (130, 745), "Those fields are the same (DNS, 53) for every request anyway. The tuples still differ by source, so they still alternate 0, 1, 0, 1: STILL balanced.", 30, INK, maxw=780)
        if step >= 2:
            box(d, (980, 670, 1820, 960), "", fill=PALE_RE, outline=RED)
            text_block(d, (1010, 685), "(b) bug zeroes src IP and src port", 34, RED, True, maxw=780)
            text_block(d, (1010, 745), "Now EVERY request has the tuple (UDP, 0, 0, DNS, 53). The first one gets link 0; all later ones are 'seen before' and also get 0. ALL traffic on one path.", 30, INK, maxw=780)
    return p

def p_loop_longer(step):
    def p(d, im):
        pos = {"D": (1500, 560), "a": (1100, 560), "u": (800, 360), "v": (800, 760)}
        text_block(d, (100, 150), "Destination D. Hops to D:  a = 1,  u = 2,  v = 2.  Edges u-a, v-a, u-v.", 34, INK, True, maxw=900)
        for e in (("D", "a"), ("a", "u"), ("a", "v"), ("u", "v")):
            d.line([pos[e[0]], pos[e[1]]], fill=DIM, width=6)
        for n, c in pos.items():
            circle(d, c, 38, fill=(PALE_TE if n == "D" else CARD), outline=(TEAL if n == "D" else PURPLE), width=4); center_text(d, c[0], c[1], n, 32, INK, True)
        if step >= 1:
            box(d, (100, 880, 1830, 1000), "New rule: also send via neighbors whose distance is the shortest + 1.   u: best = 1 (via a), and v has distance 2 = 1 + 1, so v is allowed.", fill=PALE_OR, outline=ORANGE, size=32)
        if step >= 2:
            arrow(d, (780, 405), (780, 715), RED, 8, both=True)
            text_block(d, (100, 460), "u sends to v, and v sends to u, forever: a FORWARDING LOOP", 36, RED, True, maxw=600)
    return p

# ----- K33 worked examples -----
def labels_w(edges, w, col=GREY):
    return {e: (str(w.get(e, 1)), col, 0.3) for e in edges}

def ex23d(step):
    w = {"CD": 3, "AF": 3, "AE": 3}
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = {}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    nodes["C"] = HL_NODE
    if step == 0:
        for e in K_EDGES: lb[e] = (("w=" + str(w[e])) if e in w else "1", ORANGE if e in w else GREY, 0.3)
        for e in w: st[e] = (ORANGE, 8)
        right = [("2023 Moed A, part d: commodities (A,C,2) and (D,C,2), m = 3/4.", INK, True), ("Weights: edges D-C, A-F, A-E get weight 3.", ORANGE, True), ("All other edges weight 1.", GREY),
                 ("Both commodities go to the SAME destination C, so routing toward C is shared.", CYAN)]
    elif step == 1:
        for e in K_EDGES: lb[e] = (("3" if e in w else "1"), GREY, 0.3)
        flows = {"AD": "1/3", "AE": "1/3", "AF": "1/3", "CD": "1/2", "BD": "1/2", "BE": "1/2", "BF": "1/2", "CE": "1", "CF": "1"}
        for e, t in flows.items(): st[e] = (GREEN, 8); lb[e] = (t, GREEN, 0.3)
        right = [("Distances to C:  E = 1, F = 1, B = 2, D = 3, A = 4.", INK, True),
                 ("A: three equal paths of cost 4 (via D, E, F). A splits 1/3 each.", CYAN),
                 ("D: direct 3, or via B 1+2 = 3. Tie: D splits 1/2 to C, 1/2 to B.", PINK),
                 ("B: via E or via F, cost 2 each. B splits 1/2 and 1/2.", ORANGE),
                 ("Edge labels: fraction of each router's incoming traffic.", GREY)]
    else:
        loads = {"AD": ".5", "AE": ".5", "AF": ".5", "CD": "1", "BD": "1", "BE": ".5", "BF": ".5", "CE": "1", "CF": "1"}
        for e, t in loads.items(): st[e] = (GREEN, 8); lb[e] = (t, GREEN, 0.3)
        right = [("Each commodity sends 1.5 (m = 3/4).", TEAL, True), ("A: 0.5 to D, E, F.  D then holds 1.5 + 0.5 = 2: 1 to C, 1 to B.  B: 0.5 to E, 0.5 to F.", INK),
                 ("Loads: CD 1, CE 1, CF 1, others at most 1.", GREEN, True), ("All within capacity, and m = 3/4 is the optimum: YES, ECMP reaches it.", GREEN, True)]
    return k33_scene("ECMP can reach it (2023 Moed A, part d)", style=st, labels=lb, nodes=nodes, right=right, size=33)

def ex25a4(step):
    pos = KB25
    C3 = {"AD": 2, "AE": 2, "BD": 2, "BF": 2, "CE": 2}
    st = {e: (DIM, 3) for e in E3}
    lb = {}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    if step == 0:
        for e in E3:
            lb[e] = (("2" if e in ("AF", "CF") else "1"), GREY, 0.3)
        for e in ("AF", "CF"): st[e] = (ORANGE, 8); lb[e] = ("2", ORANGE, 0.3)
        right = [("2025 Moed A, part A item 4. Link B-E is gone; the optimum (MAX-MCF) is 4 with (B,E,2.5) and (C,A,2.5).", INK, True),
                 ("Weights: B-D = infinity (never used), A-F = C-F = 2, all the others 1.", ORANGE, True),
                 ("(Infinity is allowed in that question: it removes the link from routing.)", GREY)]
    else:
        for e in E3: lb[e] = ("1" if e not in ("AF", "CF") else "2", GREY, 0.3)
        lb["BD"] = ("inf", RED, 0.3); st["BD"] = (DIM, 2)
        if step == 1:
            for e in ("BF", "AF", "CF", "AE", "CE"): st[e] = (CYAN, 8)
            right = [("(B,E): B has one usable link, to F. From F to E: via A costs 2 + 1 = 3, via C costs 2 + 1 = 3. Tie, so F splits 1/2 and 1/2.", CYAN, True),
                     ("B sends 2 (limit of B-F): 1 via A, 1 via C.", INK)]
        else:
            loads = {"BF": "2/2", "AF": "1/1", "CF": "1/1", "AE": "2/2", "CE": "2/2", "CD": "1/1", "AD": "1/2"}
            for e, t in loads.items(): st[e] = (GREEN, 8); lb[e] = (t, GREEN, 0.3)
            right = [("(C,A): via D costs 1 + 1 = 2, via E costs 1 + 1 = 2, via F costs 4. C splits 1/2 to D and 1/2 to E. C sends 2: 1 via D, 1 via E.", PINK, True),
                     ("All loads fit (labels = load/capacity). Total sent: 2 + 2 = 4 = the optimum.", GREEN, True)]
    return k33_scene("ECMP can reach it (2025 Moed A, A4)", edges=E3, pos=pos, style=st, labels=lb, nodes=nodes, right=right, size=33)

def ex25a2(step):
    st = {e: (DIM, 3) for e in K_EDGES}
    C25 = {"AD": 2, "BD": 2, "BF": 2, "CE": 2}
    lb = {e: (str(C25.get(e, 1)), GREY, 0.3) for e in K_EDGES}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    nodes["B"] = U_NODE
    for e in ("BD", "BE", "BF"): st[e] = (RED, 10)
    if step >= 1:
        for e, t in (("BD", "8"), ("BE", "4"), ("BF", "8")): lb[e] = ("load " + t, RED, 0.3)
    right = [("2025 Moed A, A2. Optimum has congestion 4.", INK, True)]
    if step >= 1:
        right = [("Optimum needs B's edge loads to be exactly 8 (B-D), 8 (B-F) and 4 (B-E): the cut {B} must be saturated.", RED, True),
                 ("Commodities (B,A,12) and (B,E,8). ECMP at B: traffic to A splits evenly over a set N_A of next hops, traffic to E over N_E.", INK)]
    return k33_scene("Why ECMP cannot reach it (2025 Moed A, A2)", pos=KB25, style=st, labels=lb, nodes=nodes, right=right, size=33)

def ex23b(step):
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = {e: ("1", GREY, 0.3) for e in K_EDGES}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    nodes["A"] = U_NODE; nodes["D"] = U_NODE
    for e in ("AE", "AF", "BD", "CD"): st[e] = (RED, 9)
    right = [("2023 Moed A, part b. Commodities (A,C,2), (D,F,2). Optimum = 4 (video 14).", INK, True),
             ("Value 4 needs ALL four cut edges full, and A and D must each push their 2 units out.", RED, True)]
    if step >= 1:
        for e in K_EDGES: st[e] = (DIM, 3)
        for e in ("AE", "AF", "BD", "CD"): st[e] = (RED, 9)
        st["CE"] = (CYAN, 9); st["CF"] = (CYAN, 9)
        lb["CD"] = ("full", RED, 0.3); lb["CE"] = ("full", CYAN, 0.3); lb["CF"] = ("full", CYAN, 0.3)
        nodes["C"] = HL_NODE
        right = [("Last case: A sends 1 to E and 1 to F, D sends 1 to B and 1 to C.", INK, True),
                 ("D's unit arrives at C over C-D, which is now full.", RED),
                 ("A's 2 units must enter C over C-E and C-F, filling both.", CYAN),
                 ("D's unit sitting at C needs C-E or C-F to get on to F. Both are full. IMPOSSIBLE.", RED, True)]
    return k33_scene("Why ECMP cannot reach it (2023 Moed A, part b)", style=st, labels=lb, nodes=nodes, right=right, size=33)

def p_bip_allones(step):
    def p(d, im):
        L = {"u1": (300, 300), "u2": (300, 560), "u3": (300, 820)}
        R = {"r1": (1000, 340), "r2": (1000, 560), "r3": (1000, 780)}
        for a in L:
            for b in R:
                col = DIM
                d.line([L[a], R[b]], fill=(CYAN if (step >= 1 and a == "u1") else DIM), width=(7 if (step >= 1 and a == "u1") else 3))
        for n, c in L.items(): circle(d, c, 38, fill=PALE_PU, outline=PINK, width=4); center_text(d, c[0], c[1], n, 28, INK, True)
        for n, c in R.items(): circle(d, c, 38, fill=PALE_TE, outline=TEAL, width=4); center_text(d, c[0], c[1], n, 28, INK, True)
        d.text((200, 910), "L: nodes that send", font=font(30, True), fill=PINK); d.text((880, 910), "R: relay nodes", font=font(30, True), fill=TEAL)
        if step >= 1:
            side(d, 1180, 230, [("All weights 1.", ORANGE, True), ("Every L-to-L pair has |R| shortest paths of length 2 (u, r, v).", INK),
                                ("ECMP splits each commodity evenly over ALL of R.", INK)], size=34, maxw=680)
        if step >= 2:
            side(d, 1180, 560, [("Let F_u = total traffic leaving u PLUS entering u.", CYAN, True), ("Edge (u, r) carries F_u / |R|.", CYAN),
                                ("Cut {u} has capacity |R|, so congestion >= F_u / |R| for every u.", GREEN, True), ("ECMP hits exactly that bound: optimal.", GREEN, True)], size=34, maxw=680)
    return p

def p_ex1_net(d, im):
    draw_graph(d, KB, K_EDGES, None, {e: ("1", GREY, 0.3) for e in K_EDGES})
    side(d, 1190, 330, [
        ("2023 Moed A, Question 3, part b (6 points).", INK, True), ("Complete bipartite graph, capacities 1, load = both directions.", GREY),
        ("Commodities (A,C,2) and (D,F,2). Optimum = 4 (video 14).", CYAN, True),
        ("Under OSPF/ECMP with positive weights: is there a weight assignment that reaches 4? Show weights, or explain why not.", PINK, True)], size=35, maxw=680)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO), "Welcome back. This is lecture five, video fifteen: traffic engineering, part two. "
      "In video fourteen you learned how to compute the best possible way to spread traffic over a network. But a real router does not solve a flow problem. It runs shortest paths on link weights. "
      "So today's question is: how close can link weights get to the optimum? The answer is the most examined idea of this whole lecture.", chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: network layer (L3), inside one organization (intradomain)",
        "Video 13: shortest paths from link weights (Dijkstra, OSPF)",
        "Video 14: the optimum: max-flow, MAX-MCF, min congestion, cut bounds",
        "This video: can OSPF weights and ECMP reach that optimum? Plus ECMP hashing"]),
      "Where are we? Same layer, same part of the course. Video thirteen taught shortest-path routing, and video fourteen taught what the best possible flow looks like, with cut bounds. "
      "Now we connect the two: static link weights, an extension called equal-cost multipath, and finally how a router actually splits traffic using hashing. "
      "Our running story still applies: your laptop's packets cross the network of an organization, and these are the mechanisms that decide which links they share with everyone else."),
]

# ---- chapter 2: what you need first
SCENES += [
    S(bullets("What you need first (1): the optimization problems", [
        "Commodity = (source, destination, demand); demand matrix D",
        "MAX-MCF: maximize total traffic sent, capacities strict, demand a ceiling",
        "MinCong: send all demands, minimize max over edges of load / capacity",
        "Max concurrent: maximize the same fraction m of every demand",
        "Load on an undirected edge = flow in both directions added"]),
      "First a quick recap of video fourteen, because everything today builds on it. A commodity is a source, a destination and a demand. "
      "MAX-MCF maximizes the total traffic sent, with demands as a ceiling and capacities strict. Min congestion sends all demands and minimizes the largest ratio of load to capacity. "
      "Max concurrent flow maximizes the fraction m that every commodity gets. And the load on an undirected edge counts the flow in both directions together. "
      "The word optimum in this video always means the best flow for such an objective, where traffic may be split in any ratio we like.",
      chapter="What you need first"),
    S(bullets("What you need first (2): shortest paths and ties", [
        "Each link has a positive weight set by the operator (it has nothing to do with capacity unless the operator chooses so)",
        "Path length = sum of the weights on it. Router i's next hop = the first node on a shortest path",
        "A tie: two different paths with the SAME length, so two next hops",
        "Plain OSPF picks one of them. ECMP uses all of them"]),
      "Second, shortest paths. Every link has a weight chosen by the operator. The length of a path is the sum of its weights. "
      "A router's next hop toward a destination is the first node on a shortest path. Sometimes two different paths have exactly the same length: that is a tie. "
      "Plain OSPF would break the tie and pick just one path. The idea of this video is to use all the tied paths at once. "
      "Notice that weights are not capacities. They are just numbers that steer the traffic, and the operator can set them as they like, as long as they are positive."),
]

# ---- chapter 3: static link weights
SCENES += [
    S(slide_image(L5, 64, "The operator configures the weights. Routers compute shortest paths and next hops.", "Optimizing static link weights (slide 64)"),
      "Let's start where the lecture starts. Slide sixty-four is a reminder: routers compute shortest paths to the other routers based on link weights that the network operator configures, and from them they get the next hop to every destination. "
      "Picture a city that decides how attractive each street is by setting a toll. Drivers always take the cheapest route, so the toll numbers steer where the traffic goes.",
      chapter="Weights"),
    S(slide_image(L5, 65, "Why not set link weights dynamically?", "Why not set link weights dynamically? (slide 65)"),
      "The slide now asks: why not set the weights dynamically? For example, instantaneously increase the weight of heavily congested edges. Or set weights inversely proportional to propagation delay. "
      "The next slide adds a hint: you know why."),
    S(slide_image(L5, 66, "You know why...", "Why not set link weights dynamically? (slide 66)"),
      "You do know why, from video thirteen. The original ARPAnet set the weight to the current queue length plus a constant. When a link got congested its weight went up, everyone moved to another path, that one became congested, and so on. "
      "Traffic oscillated, like drivers who all leave the same road after a radio announcement. The second idea, delay-based weights, ignores the traffic completely. "
      "The lecture's answer is: keep the weights static, and choose them carefully, once, with knowledge of the whole network. That is the optimization problem of this video."),
]

# ---- chapter 4: ECMP
SCENES += [
    S(definition("Equal-Cost Multipath (ECMP)", "Each router i computes shortest paths to every router j. nxt(i,j) = the set of ALL of i's next hops on shortest paths to j. Then router i splits the traffic for j EVENLY between all nodes in nxt(i,j).",
                 "If a router has two equally short ways to a destination, it sends half of the traffic each way.", "Slide 67"),
      "Now the main tool: equal-cost multipath, ECMP. It has two steps. Step one: each router i computes shortest paths to each other router j using the configured weights. "
      "It collects all of its next hops on shortest paths to j into a set, called nxt i j. Not just one: all of them. "
      "Step two: router i splits the traffic destined to j evenly between all nodes in that set. Evenly, and the slide says the splitting is done by hashing; we'll look at that at the end of the video. "
      "Important for the exam: ECMP means shortest paths only, and even split only.",
      chapter="ECMP"),
    S(custom("ECMP example from the slide", p_ecmp_example(0)),
      "Here is the slide's example. Traffic enters at P and must reach X. The link weights are on the edges. Let's compute the lengths of the paths."),
    S(custom("ECMP example from the slide", p_ecmp_example(1)),
      "Path P, U, S, X costs two plus one plus five, which is eight."),
    S(custom("ECMP example from the slide", p_ecmp_example(2)),
      "Path P, U, V, X costs two plus three plus three, also eight. The weights on the bottom path were chosen so that this is a tie."),
    S(custom("ECMP example from the slide", p_ecmp_example(3)),
      "And the path through Q costs nine, so it is not a shortest path. So at router U, the set of next hops toward X has two members: S and V. U splits the traffic evenly: half goes each way. "
      "Before this change, with the bottom link heavier, all traffic took the upper path. Now we use two paths and spread the load."),
    S(slide_image(L5, 68, "Incoming flow 1 splits 0.5 / 0.5, then 0.25 / 0.25 on the top.", "ECMP illustration (slide 68)"),
      "Slide sixty-eight shows something subtle. One unit of flow enters on the left. The first router has two next hops, so it sends half up and half down. "
      "The upper router again has two next hops, so it splits its half into a quarter and a quarter. The lower router has just one next hop, so it passes on the whole half. "
      "Every router splits evenly, but the end-to-end split over the three paths is a quarter, a quarter and a half. That is not even."),
    S(custom("The same picture, step by step", p_ecmp_illus(1)),
      "Let's watch it again. The first router splits one unit: point five up, point five down."),
    S(custom("The same picture, step by step", p_ecmp_illus(2)),
      "The upper router splits its half: point two five and point two five. The lower router has one next hop and keeps the whole half."),
    S(custom("The same picture, step by step", p_ecmp_illus(3)),
      "At the end, three paths carry point two five, point two five and point five. The lesson: ECMP splits evenly at every router, but the ratio between whole paths can be uneven: only powers like one half, one quarter, and so on can arise from a chain of two-way splits. "
      "Splits by three give thirds. You can build some ratios, but only by structuring the network and weights."),
    S(bullets_low("What ECMP can and cannot do", [
        "Only shortest paths. With positive weights there are never loops",
        "Only EVEN splits among equal-cost next hops: 1/2, 1/3, 1/4, ... at each router",
        "Routing depends on the DESTINATION only: all traffic to the same destination shares the next hops",
        "ONE weight per link (both directions) set once; you cannot give each commodity its own paths",
        "So a desired split like 2 to 1 cannot be made at a single router"]),
      "Let's collect the rules, because the exam turns on them. One: only shortest paths. With positive weights, there are never forwarding loops. "
      "Two: only even splits among equal-cost next hops. Three: routing depends on the destination only, so two commodities heading to the same destination share the same next hops at every router. "
      "Four: there is one weight per link, set once. You cannot give each commodity different paths. Five, the consequence: a split such as two to one cannot be made at a single router. "
      "Important for the exam: whenever the optimum needs an uneven split, ECMP has a problem.",
      exam="Even split + destination-based: the key to every ECMP question"),
]
SCENES += pause_question(
    "A router has three next hops on shortest paths to D, with 6 units of traffic for D. A second commodity also goes to D and brings 3 more units to the same router. What does each next hop get?",
    ["2 and 1 and 0", "3 each", "2 each from the first commodity only", "Depends on which commodity it is"], 1,
    "ECMP is destination-based: all 9 units for D are split evenly among 3 next hops, so 3 each. It does not matter which commodity they belong to.",
    "Check yourself. A router has three next hops on shortest paths to destination D. Six units of traffic for D arrive. A second commodity also goes to D and brings three more units to the same router. What does each next hop get?",
    "The answer is B, three units each. ECMP works per destination. All nine units for D are split evenly among the three next hops, whichever commodity they belong to. "
    "This detail matters: in exam questions with two commodities going to the same destination, they merge and share the splits.")

# ---- chapter 5: how to set weights
SCENES += [
    S(slide_image(L5, 69, "Inversely proportional to link capacity? Network-wide optimization?", "How to set link weights (slide 69)"),
      "So how should the operator choose the weights? Slide sixty-nine suggests two ideas. First, weights inversely proportional to link capacity: fat links get small weights, so shortest paths prefer them. It's simple and common as a starting rule. "
      "Second, a network-wide optimization: choose all the weights together so that the resulting traffic is as good as possible. The first idea ignores the demands, so the second is the real goal.",
      chapter="Choosing weights"),
    S(slide_image(L5, 70, "Input: graph and demand matrix. Output: link weights such that the ECMP flow is optimal.", "The optimization problem (slide 70)"),
      "Slide seventy states the problem. Input: an undirected capacitated graph and a demand matrix. Output: link weights such that the ECMP flow is the optimal solution with respect to a specific objective function: for example, minimum congestion, or maximum total throughput. "
      "Notice the difference from video fourteen. There, we looked for the best flow of any kind. Here, the flow is not ours to choose: it is whatever ECMP produces from the weights we pick."),
    S(slide_image(L5, 73, "Output: optimal link weights such that the resulting ECMP flow is 'closest' to the objective.", "Link-weight optimization (slide 73)"),
      "Slide seventy-three restates this with a softer word. The output is the link weights such that the resulting ECMP flow is closest to the optimum for the objective. "
      "Why closest? Because, as we'll see, exactly optimal is often impossible. The slides ask: are there always link weights such that the ECMP flow is optimal? And are there always weights that are at least close to optimal?"),
]

# ---- chapter 6: can ECMP always reach the optimum?
SCENES += [
    S(custom("A tiny example: ECMP cannot split 2 to 1", p_two_paths(1)),
      "Let's find out with the smallest possible example. A source s must send fifteen units to t. There are two separate routes: one made of links with capacity ten, the other with capacity five. "
      "Total capacity fifteen, so a perfect solution exists. What can ECMP do? Option one: make the top route shorter, so all traffic takes it. Load fifteen on capacity ten: congestion one and a half.",
      chapter="Reach the optimum?"),
    S(custom("A tiny example: ECMP cannot split 2 to 1", p_two_paths(2)),
      "Option two: make the routes tie, so ECMP splits evenly: seven and a half on each. The top route is fine, but the bottom, with capacity five, gets seven and a half. Congestion one and a half again. "
      "Option three: all on the bottom route is even worse, congestion three."),
    S(custom("A tiny example: ECMP cannot split 2 to 1", p_two_paths(3)),
      "So no choice of weights does better than one and a half."),
    S(custom("A tiny example: ECMP cannot split 2 to 1", p_two_paths(4)),
      "The optimal flow splits ten and five, a ratio of two to one, and both routes are exactly full: congestion one. ECMP cannot make a two to one split, so it ends up fifty percent worse. "
      "This is the pattern to recognize: when the optimum needs an uneven split, ECMP falls short."),
    S(slide_image(L5, 71, "Are there always link weights such that the ECMP flow is optimal? Close to optimal?", "Is the optimal solution always achievable with ECMP? (slide 71)"),
      "Slide seventy-one asks the question formally, for the congestion objective: minimize the maximum of f e over c e, while satisfying all demands, possibly exceeding capacities. Are there always weights such that the ECMP flow is optimal? Are there always weights that are close to optimal? "
      "We just saw that the answer to the first is no. The next slide shows that the answer to the second is also no, and in a dramatic way."),
    S(custom("Slide 72: ECMP can be n/2 times worse", p_nhalf(0)),
      "Here is the slide's construction. There are n vertices. A path starts at s and runs to the right. Every edge along the path has a big capacity, n. "
      "In addition, every vertex on the path has its own direct edge to one special vertex t, and each of those edges has capacity one.",
      ),
    S(custom("Slide 72: ECMP can be n/2 times worse", p_nhalf(1)),
      "The demand is about n units from s to t. Highlight the capacity-one edges to t: there are about n of them, so together they can carry about n units. The big path edges are just the highways that bring flow to each exit.",
      ),
    S(custom("Slide 72: ECMP can be n/2 times worse", p_nhalf(2)),
      "Optimal flow: send one unit down each capacity-one edge. The path edges carry the rest and never exceed capacity n. So the optimum has congestion at most one. That is the slide's note: OPT star is at most one.",
      ),
    S(custom("Slide 72: ECMP can be n/2 times worse", p_nhalf(3)),
      "Now ECMP. Walk along the path from s. As long as a vertex does not have t as a next hop, it passes all the traffic along the path. So the first vertex that has t among its next hops still holds all n units. "
      "It splits evenly between its next hops, so t gets at least half, n over two units, through an edge of capacity one. Congestion at least n over two. That is the slide's second note: OPT ECMP is at least n over two. "
      "So whatever weights you choose, ECMP can be n over two times worse than optimal.",
      exam="2019 Moed B Q3.5: ECMP counterexample"),
    S(slide_image(L5, 74, "NP-hard, even for simple objective functions.", "Complexity (slide 74)"),
      "Maybe the best weights are hard to find, but at least we can compute them? Slide seventy-four: link-weight optimization is NP-hard, even for simple objective functions. "
      "NP-hard means that no fast algorithm is known, and most researchers believe none exists: the time grows explosively as the network grows, like trying every combination of a huge lock. "
      "The theorem on the slide is stronger: approximating the min-congestion multicommodity flow within any constant factor is NP-hard, even for a single source-target pair. "
      "So not only is the exact optimum hard, even a guarantee like within twice the optimum is hard."),
    S(slide_image(L5, 75, "Heuristics: searching through weight settings. Clearly suboptimal, but effective in some real-life environments.", "So what do network operators do? (slide 75)"),
      "So what do operators do? Slide seventy-five: heuristics, which means rules of thumb that search through weight settings. Clearly suboptimal, but shown effective in some real-life environments. "
      "Remember measure, model, control from the last video. The what-if model plays the role of the scorer here."),
    S(custom("A typical heuristic: local search", p_heuristic(5)),
      "Here's how such a search could work. Start with some weights. Use the what-if model to compute the ECMP paths and the link loads, and score the result by the congestion. "
      "Then change one weight a little, and score again. If it is better, keep it; if not, undo it. Repeat many times. This can get stuck in a local optimum, which is why it is only a heuristic, but it often finds good weights in practice."),
]

# ---- chapter 7: exam skill
SCENES += [
    S(custom("Exam skill: can ECMP reach it?", p_decision(1)),
      "Now the exam skill. In seven or more exam questions, right after you solve an optimization problem, comes: does there exist a positive weight assignment for which OSPF with ECMP achieves this optimum? Show the weights, or explain why not. "
      "Here is the method. Step one: find out what the optimum requires. Usually a cut is saturated, which tells you the exact load every edge must carry.",
      chapter="Exam skill"),
    S(custom("Exam skill: can ECMP reach it?", p_decision(2)),
      "Step two: remember what ECMP can do. Shortest paths only, even splits only, destination-based routing. "
      "Step three: compare. If you can design weights, give them, list distances and next hops, compute the loads, and confirm they equal the optimum's. If you cannot, do a case analysis on how the critical router can split, and show each case fails.",
      ),
    S(custom("Example 1: the network again", p_ex1_net),
      "Example one is the question that follows the one from video fourteen. Same graph, commodities A to C, two units, and D to F, two units. The optimum is four. "
      "Is there a positive weight assignment under which OSPF with ECMP achieves four?",
      exam="2023 Moed A Q3b: No, by case analysis"),
    S(ex23b(0),
      "First, what does the optimum require? Four means that all four edges of the cut A-E, A-F, D-B and D-C are full, and that A pushes out all of its two units and D all of its two units. "
      "Now case analysis on how A can split, using ECMP's even splits. If A uses only one next hop, it can send at most one unit, since the edge has capacity one. Impossible.",
      ),
    S(ex23b(0),
      "If A's next hops include D, then some of A's traffic goes through D. Look at D's three edges, each of capacity one, so three in total. D must push out its own two units. And whatever arrives from A loads D's edge A-D when it comes in, and another edge of D when it leaves. "
      "If A sends one unit to D, that is one plus one plus two: four units of load on D's three edges, more than three. If A splits three ways, two thirds goes to D: two thirds plus two thirds plus two is three and one third, still more than three. Both impossible.",
      ),
    S(ex23b(1),
      "So A's only possible next hops are E and F, one unit each, and by symmetry D's are B and C, one unit each. Now watch node C. D's unit arrives at C over the edge C-D, filling it. A's two units must enter C over C-E and C-F, filling both. "
      "But D's unit is sitting at C and needs to get to F, over C-E or C-F, and both are already full. Contradiction. So four cannot be reached, and the answer is no. "
      ),
    S(ex23d(0),
      "Example two has the opposite answer. Same graph, but now the commodities are A to C and D to C, and the problem is max concurrent flow, whose optimum is three quarters, from video fourteen. Is there a weight assignment? Yes. The official solution gives weight three to the edges D-C, A-F and A-E, and weight one to the others. "
      "Why these? We want three even-looking splits to work out. Let's verify.",
      exam="2023 Moed A Q3d: Yes, with weights"),
    S(ex23d(1),
      "Compute distances to C. E and F are one away. B is two away. D is three away: directly, or through B, one plus two. And A is four away, through D, E or F. "
      "So A has three tied next hops: it splits one third each. D has a tie between going directly to C and going through B, so it splits half and half. And B has a tie between E and F.",
      ),
    S(ex23d(2),
      "Now the loads, with each commodity sending one and a half. A sends half a unit to each of D, E and F. D then holds its own one and a half plus A's half, two units, and sends one to C and one to B. B sends half to E and half to F. "
      "The three edges into C each carry exactly one, the cut is saturated, and no edge is over capacity. So ECMP reaches three quarters: the answer is yes. The lesson: ECMP can make unequal-looking end-to-end splits by combining several even splits.",
      ),
    S(ex25a4(0),
      "Example three, 2025 Moed A, part A, item four. The link B-E has failed and the optimum for MAX-MCF with commodities B to E and C to A, two and a half units each, is four, from video fourteen. "
      "Does a weight assignment exist? Yes: weight infinity for B-D, which removes it from routing, weight two for A-F and C-F, and weight one for the others.",
      ),
    S(ex25a4(1),
      "Check commodity B to E. B has only one usable link, to F. From F, the way to E via A costs two plus one, three, and via C also two plus one, three. A tie, so F splits half and half. B sends two units, the capacity of B-F: one through A and one through C."),
    S(ex25a4(2),
      "Commodity C to A: through D costs one plus one, two. Through E also two. Through F costs four. So C splits evenly between D and E and sends two units, one each. "
      "Now the loads: B-F two out of two, A-E two out of two, C-E two out of two, and the rest fit. Total four, equal to the optimum. Notice how the weights two on A-F and C-F were needed to make F's two choices tie, and to keep C away from F."),
    S(ex25a2(0),
      "Example four is the other kind, from the same exam: part A, item two. The optimization problem is minimum congestion, with commodities B to A, twelve units, and B to E, eight units. The optimum is congestion four. Can ECMP reach it?",
      exam="2025 Moed A Q3 A2: No"),
    S(ex25a2(1),
      "The optimum needs loads of exactly eight on B-D, eight on B-F and four on B-E. Because the cut around B has capacity five and twenty units must leave, every cut edge has to be exactly at congestion four. "
      "Now ECMP at B: the twelve units to A go evenly to a set of next hops, and the eight units to E go evenly to another set. Let's try all the cases.",
      ),
]
_t = case_table("Why ECMP cannot reach it: the cases at B", [
    ("A-traffic to ONE neighbor", "All 12 units on one edge: load 12 is more than 8 (or 4). No.", RED),
    ("A-traffic to D and F: 6 + 6", "Then E-traffic must add 2 on B-D, 2 on B-F, 4 on B-E: an UNEVEN split 2 : 2 : 4. ECMP cannot. No.", RED),
    ("A-traffic to E and something", "E gets 6 from this alone, more than the 4 allowed on B-E. No.", RED),
    ("A-traffic to all three: 4 + 4 + 4", "E is a next hop for A, so B-E is on a shortest path to A; its first part, B-E, is then a shortest path to E, so E-traffic uses B-E as well: load more than 4. No.", RED),
], head="Loads must be exactly B-D 8, B-F 8, B-E 4.", note="No case works, so no weights reach congestion 4.")
SCENES += [
    S(_t(1), "Case one: B sends all twelve units for A to one neighbor. Then one edge carries twelve, more than the eight or four allowed. Impossible."),
    S(_t(2), "Case two: B splits the twelve between D and F, six each. Then the eight units for E must add two on B-D, two on B-F and four on B-E. That is a split of two to two to four. It is not even, and ECMP cannot do it. Impossible."),
    S(_t(3), "Case three: E is one of the neighbors used for A, together with D or F. Then B-E carries six, more than four. Impossible."),
    S(_t(4), "Case four: three-way split, four units each. Then E is a next hop for destination A, so B, E, A is a shortest path. The first part of a shortest path is itself a shortest path, so B-E is a shortest path to E. "
      "ECMP therefore also sends some of the E traffic over B-E, and the load is more than four. Impossible. All cases fail, so the answer is no. This matches the official solution."),
    S(custom("Example 5: a case that is always YES", p_bip_allones(0)),
      "Example five is a favorite twist. 2025 Moed A, part B: a complete bipartite graph, with a group L of senders and a group R of relay nodes, all capacities one. Each node u in L wants to send some amount, called d u v, to every other node v in L; the demands differ. "
      "Question: minimize congestion under ECMP with positive weights: is it necessarily possible to get an optimal flow? If not, give a counterexample.",
      ),
    S(custom("Example 5: a case that is always YES", p_bip_allones(1)),
      "Set every weight to one. Two L nodes are not adjacent, so every path between them is u, r, v for some r in R, of length two, and there are exactly size of R such paths. ECMP therefore splits every commodity evenly over all of R."),
    S(custom("Example 5: a case that is always YES", p_bip_allones(2)),
      "Let F u be the total traffic leaving u plus the total entering u. Every edge at u then carries F u divided by the size of R. The cut around u alone has capacity size of R, so any solution has congestion at least F u over size of R, for the heaviest u. ECMP hits exactly that bound. So yes: it is always possible. "
      "The official solution reaches the same conclusion, and it also builds the optimum explicitly. The lesson: do not assume the answer is always no. Check the structure.",
      ),
    S(bullets_low("Special cases: equal vs arbitrary capacities", [
        "Single commodity + all capacities EQUAL: ECMP can reach the max-flow (2019 Moed B, Q3.4, 8 points)",
        "  Take an acyclic max-flow that uses each edge fully or not at all. Weight each used edge L(u) - L(v) (a topological numbering), unused edges a huge weight",
        "  Then every flow-carrying path has equal length, so every used out-edge is a tie and the even split gives exactly c on each (course sketch, not the official solution)",
        "Single commodity, ARBITRARY capacities: NOT always (slide 72, or the 10-and-5 example)",
        "Several commodities: usually needs a case analysis, as in the examples"], upto=3),
      "Two more facts that appear in the exams. First, the good news: with a single commodity and all capacities equal, ECMP can always reach the max-flow. The proof idea, hinted at in the exam: take a max-flow with no cycles that uses each edge either fully or not at all. "
      "Number the nodes in topological order and give each used edge the weight equal to the difference of the numbers at its ends, and everything else a huge weight. Then all flow-carrying paths have equal length, so every used out-edge is a tie.",
      ),
    S(bullets_low("Special cases: equal vs arbitrary capacities", [
        "Single commodity + all capacities EQUAL: ECMP can reach the max-flow (2019 Moed B, Q3.4, 8 points)",
        "  Take an acyclic max-flow that uses each edge fully or not at all. Weight each used edge L(u) - L(v) (a topological numbering), unused edges a huge weight",
        "  Then every flow-carrying path has equal length, so every used out-edge is a tie and the even split gives exactly c on each (course sketch, not the official solution)",
        "Single commodity, ARBITRARY capacities: NOT always (slide 72, or the 10-and-5 example)",
        "Several commodities: usually needs a case analysis, as in the examples"]),
      "At every node except s and t, the number of used edges coming in equals the number going out, because every used edge carries the same amount. So the even split gives exactly full capacity on each used edge. This is a proof sketch written for this course, not an official solution; the exam itself only gives a hint about layers. "
      "The bad news: with arbitrary capacities this fails, by the examples we saw: the two routes with capacities ten and five, and slide seventy-two. And with several commodities you usually need a case analysis, as in the examples.",
      ),
    S(custom("Bonus: what if ECMP also used slightly longer paths?", p_loop_longer(0)),
      "One more variation that appears in the exams: the manager changes the protocol so that routers also send along paths one longer than the shortest. Each router splits among neighbors whose distance is the shortest or the shortest plus one. "
      "What fundamental problem can arise? Take a destination D, with weights all one. Router a is one hop from D. Routers u and v are both two hops from D and are neighbors of each other.",
      exam="Loops: 2020 Moed B, 2024 Moed A"),
    S(custom("Bonus: what if ECMP also used slightly longer paths?", p_loop_longer(1)),
      "Router u's best neighbor is a, at distance one. Router v has distance two, which is one plus one, so under the new rule, v is allowed as a next hop for u.",
      ),
    S(custom("Bonus: what if ECMP also used slightly longer paths?", p_loop_longer(2)),
      "By symmetry, u is allowed as a next hop for v. So a packet can go from u to v, back to u, and again, forever: a forwarding loop. The loop appears between any two neighbors at the same distance from the destination. "
      "With strictly shortest paths and positive weights this can never happen, which is one more reason why plain ECMP uses only shortest paths.",
      ),
]
SCENES += pause_question(
    "An optimal flow needs some node to send 8 units over one edge and 4 over another, to the same destination. Can ECMP at that node produce this?",
    ["Yes, with unequal weights", "No: one node splits evenly (6 and 6, or 4, 4, 4)", "Yes, if the weights are zero", "Only if the destination is a neighbor"], 1,
    "One router splits evenly, so 8 : 4 is impossible there (unless several even splits combine, as in example 2).",
    "One more check. An optimal flow needs some node to send eight units over one edge and four over another edge, all to the same destination. Can ECMP at that node produce this split directly?",
    "The answer is B. At a single node, ECMP splits evenly among its next hops, so twelve units would become six and six, or four, four and four, never eight and four. "
    "Unequal ratios can only arise from several even splits combined along the way, as in the example where A split in thirds and D then split in halves. But when there is no such structure, the answer to the exam question is no.")

# ---- chapter 8: hashing
SCENES += [
    S(slide_image(L5, 76, "How does ECMP split traffic evenly between 'next hops'?", "A closer look at ECMP: how does it split? (slide 76)"),
      "We left one question open. A router has two next hops: how does it actually split the traffic in half? Think of a post office sorting letters into two trucks. "
      "If the sorter alternated trucks letter by letter, then the pages of one long letter would travel on different trucks, arrive in the wrong order, and one truck might be slower. Sorting must keep the pages of one letter together.",
      chapter="ECMP hashing"),
    S(custom("Why not just round-robin the packets?", p_roundrobin(1)),
      "Slide seventy-eight asks: why not just round-robin the packets, one up, one down, one up? Because packets of one connection would take different paths."),
    S(custom("Why not just round-robin the packets?", p_roundrobin(2)),
      "Two problems, as the slide says. Reordering: the paths have different delays, so packets arrive out of order, and the transport protocol at the receiver treats late packets as signs of loss and slows down. And different performance per path: the connection sees a mixture of fast and slow. "
      "The solution on the slide: hash at a per-flow level. A flow is the stream of packets of one connection, identified by header fields.",
      ),
    S(definition("Hash function", "Maps a large datum into a small datum, often a single integer that indexes a table. In short: maps an n-bit datum into k buckets, where k is much smaller than 2 to the n.",
                 "Phone numbers mapped to one of 16 drawers by a rule. Main goals: low cost, deterministic, uniform (load balanced).", "Slide 77"),
      "Slide seventy-seven reminds us of hashing. A hash function maps a large piece of data into a small one, typically one number that picks a bucket, among k buckets, where k is much smaller than the number of possible inputs. It gives a time and space saving data structure. "
      "Its main goals: low cost, so it is fast; deterministic, so the same input always gives the same output; and uniform, so the inputs spread evenly over the buckets."),
    S(slide_image(L5, 77, "Two different keys land in the same bucket: a collision.", "Hash function and collisions (slide 77)"),
      "The picture on the slide shows four keys, names, mapped to hash values. Two of them, in red, John Smith and Sandra Dee, land in bucket two. That is called a collision: two different inputs with the same hash value. "
      "Collisions are unavoidable when there are more possible inputs than buckets. Keep that word in mind; it comes back as a problem."),
    S(custom("Path selection via hashing", p_hash_buckets(1)),
      "Slide seventy-nine applies this to routing. The number of buckets equals the number of outgoing links. The router hashes network information from the packet header, such as the source and destination addresses, to select the outgoing link. "
      "In practice the exams give the five-tuple: protocol, source IP, source port, destination IP, destination port. These identify a flow."),
    S(custom("Path selection via hashing", p_hash_buckets(2)),
      "The hash value, taken modulo the number of links, picks link zero or link one. Flows one and four, in this made-up example, go to link zero, and flows two and three to link one."),
    S(custom("Path selection via hashing", p_hash_buckets(3)),
      "Because the hash is deterministic, every packet of the same flow takes the same link. The slide calls this preserving flow affinity: no reordering, and steady performance. And because the hash spreads different flows around, the overall load is balanced, in the long run. "
      "Important for the exam: explain how ECMP hashing works, in three exams. The three points: hash the flow's header fields, same flow same path, different flows spread out.",
      exam="Explain ECMP hashing (several exams)"),
    S(custom("What can go wrong with hashing", p_collision(1)),
      "Now what can go wrong. First: collisions and uneven loads. Hashing balances flows, not bytes. Here are six flows with rates three, one, two, one, two and one. The hash sends some to link zero and some to link one, legally and randomly.",
      exam="Hashing problem + example (several exams)"),
    S(custom("What can go wrong with hashing", p_collision(2)),
      "Link zero gets six and link one gets four. A perfect split would be five and five. With only a few flows, or a few huge flows, which are called elephants, the imbalance can be large, and a single flow can never be split. "
      "Why this matters for the exams: ECMP analysis assumes perfectly even splits. If an optimum needs, say, one unit on each of two links and the demand is two flows of rate one, hashing may put both on the same link, load two on capacity one, and your earlier answer no longer holds in practice. "
      "Important for the exam: explain the problem, and draw such an example.",
      ),
    S(bullets_low("What can go wrong with hashing (summary)", [
        "Collisions: few or very unequal flows can land on the same link: uneven load, even congestion",
        "Hash input choice: if the fields used are identical for many flows, they all collide (2023 Moed A example, next)",
        "Beyond the slides: 'polarization': routers in a row that use the SAME hash on the SAME fields make the same choice each time, so flows that collided once keep colliding",
        "Affects exam answers: the 'even split' of ECMP is only approximate for a small number of flows"]),
      "To summarize the problems. One: collisions, when few or very unequal flows land on the same link. Two: a bad choice of hash input fields; the next example shows an extreme case. "
      "Three, beyond the slides but a classic: polarization. If several routers in a row use the same hash function on the same fields, then flows that went to link zero at the first router also all go to link zero at the next, so the balance gets worse along the path. "
      "And four: this affects exam answers, because the even split of ECMP is only an approximation when there are few flows.",
      ),
    S(custom("Exam example: 2023 Moed A, Question 3 item 2", p_dns_table(0)),
      "Now the official exam example. A network has many users sending requests to a DNS server. The router sends all traffic toward the server over ECMP, with two neighbors, zero and one. The hash input is the five-tuple. "
      "The mechanism: next starts at zero. When a tuple arrives for the first time, return next, and then flip next between zero and one. Otherwise, return the value that was returned the first time this tuple arrived. "
      "In the table, new tuples alternate between link zero and link one, and repeated packets of a flow keep their link.",
      ),
    S(custom("Exam example: 2023 Moed A, Question 3 item 2", p_dns_table(1)),
      "Part a: a bug passes zero instead of the destination IP and destination port. How is the split between the two paths affected? The official answer: those two fields are identical in every request to the DNS server anyway, since they all go to the same server and port. "
      "So replacing them with other identical fields changes nothing: tuples still differ by source, and the traffic is still split evenly.",
      ),
    S(custom("Exam example: 2023 Moed A, Question 3 item 2", p_dns_table(2)),
      "Part b: the bug passes zero instead of source IP and source port. Now all requests that cross the router have the same tuple. The first one is new, gets link zero, and every later one is seen before, so it also gets link zero. All requests take the same path. The split is completely unbalanced. "
      "The lesson: the hash must use fields that differ between flows. Fields that are the same for everyone carry no information.",
      ),
]

# ---- wrap up
SCENES += [
    S(bullets("Common mix-ups", [
        "ECMP uses only EQUAL-COST shortest paths, never longer ones, and cannot do 2 : 1",
        "ECMP routes by destination: commodities to one destination share the splits",
        "Even split at each router is NOT an even split end to end (0.25 / 0.25 / 0.5)",
        "Weights are not capacities. Best weights: NP-hard; operators use heuristics",
        "'No weights' needs a CASE ANALYSIS; 'yes' needs weights plus checked loads",
        "Hashing is per FLOW and balances flows, not bytes; collisions overload a link"]),
      "Common mix-ups. ECMP uses only equal-cost shortest paths, never longer ones, and it cannot do two to one. It routes by destination, so commodities to the same destination share the splits. "
      "An even split at each router does not give an even split end to end. Weights are not capacities, and the best weights are hard to find. To show that no weights exist you need a case analysis; to show that weights exist you must give them and check distances and loads. "
      "And hashing is per flow, not per packet, and it balances flows, not bytes.", chapter="Summary"),
    S(bullets("Summary", [
        "Traffic engineering tunes STATIC link weights; dynamic weights oscillate (ARPAnet)",
        "ECMP: shortest paths only, split evenly among all next hops on shortest paths",
        "Even splits only: ECMP can be far from optimal (10-and-5 example; factor n/2 on slide 72)",
        "Best weights: NP-hard, even to approximate. Operators use heuristic search",
        "Exam: weights + checked loads for YES; case analysis for NO",
        "Hashing: per-flow on the 5-tuple, keeps packets in order; problems: collisions, bad hash fields"]),
      "Let's summarize. Traffic engineering tunes static link weights, because dynamic weights oscillate. ECMP uses only shortest paths and splits evenly among all next hops. "
      "Because it can only split evenly, it can be far from optimal: fifty percent in the ten and five example, and a factor of n over two on slide seventy-two. Finding the best weights is NP-hard, even to approximate, so operators use heuristic search. "
      "In the exam, a yes answer needs weights with checked distances and loads, and a no answer needs a case analysis. Finally, routers hash the flow's fields to split traffic: packets of a flow stay in order, but collisions and bad fields cause trouble."),
    S(bullets("Answer from memory before the next lecture", [
        "1. State the two steps of ECMP, and give an optimum that ECMP can NOT reach (why?).",
        "2. How do you answer 'can OSPF/ECMP achieve the optimum?' for a YES and for a NO?",
        "3. How does ECMP hashing work, and what two things can go wrong?",
        "Then try the questions under this video on the course website."]),
      "Before you move on, close your notes and answer these from memory, out loud. One: the two steps of ECMP, and an optimum that ECMP cannot reach, with the reason. Two: how you would answer an exam question that asks whether OSPF with ECMP can achieve the optimum, for a yes and for a no. "
      "Three: how ECMP hashing works, and what can go wrong. Then try the questions on the website. "
      "This finishes the traffic engineering topic. In the next lecture we move to the transport layer, and congestion control, which handles the fast reactions that traffic engineering leaves out. See you there."),
]

QUESTIONS = [
    {"q": "Which statement describes ECMP correctly?",
     "options": ["Each router sends all traffic on one shortest path", "Each router splits traffic evenly among ALL next hops on shortest paths", "Each router splits traffic in proportion to link capacity", "Each router splits traffic evenly among all neighbors"],
     "answer": 1, "explain": "Slide 67: nxt(i,j) is the set of all next hops on shortest paths; traffic for j is split EVENLY between them.", "exam": True},
    {"q": "In the slide 68 illustration, one unit enters. The first router has two next hops; the upper one has two next hops; the lower one has one. What is the end-to-end split over the three paths?",
     "options": ["1/3 each", "0.25, 0.25, 0.5", "0.5, 0.25, 0.25 in any order is impossible", "0.5, 0.5, 0"],
     "answer": 1, "explain": "First router: 0.5 up, 0.5 down. Upper router splits its 0.5 into 0.25 and 0.25; the lower passes 0.5. Even at every router, uneven end to end."},
    {"q": "Why does the lecture say not to set link weights dynamically from the current congestion?",
     "options": ["It is too expensive to compute shortest paths", "Traffic flip-flops between paths and the network oscillates (ARPAnet)", "OSPF cannot change weights", "It always increases propagation delay"],
     "answer": 1, "explain": "Everyone leaves the congested path at once and overloads the other one, then back again. Hence static weights, tuned slowly."},
    {"q": "Two disjoint routes from s to t have capacities 10 and 5; demand 15. Best possible ECMP congestion?",
     "options": ["1", "1.5", "2", "3"],
     "answer": 1, "explain": "All on the top route: 15/10 = 1.5. Equal split: 7.5/5 = 1.5. The optimum (10 and 5) is 1, but ECMP cannot split 2 to 1.", "exam": True},
    {"q": "What does slide 72 show?",
     "options": ["ECMP is always optimal", "A graph where ECMP is at least n/2 times worse than the optimum", "That OSPF has loops", "That max-flow is NP-hard"],
     "answer": 1, "explain": "OPT* <= 1 but OPT_ECMP >= n/2: the first node that uses t as a next hop holds all the traffic and must give t half of it over a capacity-1 edge.", "exam": True},
    {"q": "What is the complexity of choosing optimal link weights, according to the lecture?",
     "options": ["Polynomial, solved by Dijkstra", "NP-hard, even for simple objectives (and hard to approximate within any constant)", "Linear in the number of links", "Unknown, nobody has studied it"],
     "answer": 1, "explain": "Slide 74: NP-hard, even for simple objective functions. Operators use heuristics (slide 75)."},
    {"q": "Two commodities go to the SAME destination and meet at a router with two equal-cost next hops. How is the combined traffic split?",
     "options": ["Each commodity uses a different next hop", "All their traffic together is split evenly between the two next hops", "The bigger commodity takes both", "Randomly, per packet"],
     "answer": 1, "explain": "ECMP is destination-based: all traffic for that destination is split evenly, regardless of its commodity. (Like 2023 Moed A, part d.)", "exam": True},
    {"q": "An exam asks 'is there a positive weight assignment so that ECMP reaches the optimum?' and you believe the answer is NO. What should you write?",
     "options": ["A guess", "A case analysis showing every way the critical router can split fails (uneven split needed, or an edge overloaded)", "Just the optimum value again", "Weights equal to 1"],
     "answer": 1, "explain": "Compare what the optimum requires (usually a saturated cut) with ECMP's even splits among shortest paths, and cover all cases. (Like 2023 Moed A Q3b and 2025 Moed A Q3 A2.)", "exam": True},
    {"q": "Why does ECMP use hashing per flow rather than round-robin per packet?",
     "options": ["Hashing is cheaper than counters, and legally required", "Round-robin would reorder packets of a connection and mix path performance; per-flow hashing keeps a flow on one path", "Round-robin cannot split evenly", "Hashing never has collisions"],
     "answer": 1, "explain": "Slide 78: reordering and different performance per path. Slide 79: hash source/destination info to preserve flow affinity.", "exam": True},
    {"q": "A router hashes the 5-tuple, but a bug sets source IP and source port to zero. All flows go to the same DNS server and port. What happens to the split between two paths?",
     "options": ["Still balanced", "All traffic takes one path", "The traffic is dropped", "It splits by packet size"],
     "answer": 1, "explain": "Every flow now has the same tuple, so the hash returns the same link for all. (2023 Moed A, Q3 item 2b.) If instead the destination fields are zeroed, they were identical anyway: still balanced (Q3 item 2a).", "exam": True},
    {"q": "Explain how ECMP hashing works, its goal, and give one problem it can cause with an example.",
     "open": True,
     "explain": "The router takes header fields identifying a flow (protocol, source IP, source port, destination IP, destination port), applies a hash function, and uses the result modulo the number of equal-cost next hops to choose the outgoing link. Same flow gives the same hash, so its packets stay in order on one path (flow affinity), while different flows spread over the links, balancing load. Problem: hashing balances flows, not bytes, and collisions can put several heavy flows on the same link. Example: two flows of rate 1 over two links of capacity 1: the hash may put both on one link, giving load 2 where ECMP analysis assumed 1 each. Another: if the hash input fields are the same for all flows (e.g. only dst IP and port, all to one server), all traffic takes one path. (Like 2017 Moed B Q4.2, 2018 Moed A Q3.6-3.7, 2020 Moed B Q3.2e, 2023 Moed A Q3 item 2.)"},
    {"q": "Optimal min-congestion flow in a network requires a node B to send 12 units to A and 8 units to E with exact loads 8, 8, 4 on its three edges (capacities 2, 2, 1). Explain why OSPF/ECMP with positive weights cannot achieve this optimum.",
     "open": True,
     "explain": "ECMP at B splits traffic for A evenly over a set of next hops and traffic for E over another set. One neighbor: load 12 on an edge, too much. Two neighbors D,F: 6 and 6, so the E-traffic must add 2, 2, 4: an uneven split, impossible. Two neighbors including E: 6 on edge B-E, more than 4. Three neighbors: E is then on a shortest path to A, so B-E is a shortest path to E and the E-traffic also uses B-E: load more than 4. All cases fail. (2025 Moed A, Q3 A2.)"},
]

EXAM_FOCUS = [
    "'Can positive OSPF/ECMP weights achieve this optimum?': for YES give weights and verify distances, next hops and loads; for NO give a case analysis (needs an uneven split, or some edge overloaded).",
    "ECMP rules: shortest paths only, EVEN split among equal-cost next hops, destination-based, one weight per link. Even splits at each router can combine into uneven end-to-end splits.",
    "Counterexamples: 10-and-5 two-route example (1.5 vs 1) and slide 72 (factor n/2). Equal capacities + single commodity: ECMP can reach max-flow.",
    "ECMP hashing: explain how it works (5-tuple, same flow same path), why per flow, and what goes wrong (collisions, bad hash fields, effect on the 'even split' assumption).",
]

EXAM_PRACTICE = [
    "2023 Moed A, Question 3 (25 pts), parts b and d (ECMP cannot / can reach the optimum on K(3,3)) (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf, pages 8-9.",
    "2023 Moed A, Question 3 item 2 (ECMP hashing with zeroed fields, 4 pts) (same exam file); official solution: Exam_2023A_-_solution.pdf, pages 9-10.",
    "2025 Moed A, Question 3 Part A items 2 and 4, and Part B (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf, pages 9-11.",
    "2024 Moed A, Question 3 (K(2,3) network: ECMP weights, and the 'also use paths one or two longer' loop question) (exam/67594_2024_2_1_1.pdf); no official solution in the folder: check yourself against the checklists.",
    "2024 Moed B, Question 4 item 4 (triangle network: demands for which no weights reach the optimum) (exam/67594_2024_2_2_1.pdf); no official solution in the folder.",
    "2019 Moed B Q3 (equal capacities and ECMP, arbitrary capacities counterexample, hashing) (exam/67594_2019_1_2_1.pdf), 2018 Moed A Q3, 2017 Moed B Q3 and Q4.2, 2020 Moed B Q3 (exam folder; no official solutions in the folder).",
]

CHEATSHEET = [
    "Static link weights set by the operator; dynamic weights oscillate (ARPAnet). Traffic engineering = tune static weights (L3).",
    "ECMP: nxt(i,j) = all next hops on shortest paths; router i splits traffic to j EVENLY among them. Destination-based, positive weights, no loops.",
    "Even split per router can give uneven end-to-end splits (slide 68: 0.25 / 0.25 / 0.5), but never a 2 : 1 split at one router.",
    "Optimum vs ECMP: two routes with capacities 10 and 5, demand 15: optimum congestion 1, ECMP best 1.5. Slide 72: OPT <= 1, ECMP >= n/2.",
    "Optimal weights are NP-hard (even to approximate within a constant). Operators use heuristic local search on the what-if model.",
    "Exam YES: give weights, compute distances, next hops and loads (2023A part d: DC, AF, AE = 3). NO: case analysis (2023A part b; 2025A A2 via B-E on a shortest path).",
    "Equal capacities + single commodity: ECMP reaches max-flow. Complete bipartite, all weights 1, demands between L nodes: ECMP is optimal (bound F_u / |R|).",
    "Allowing paths 'one longer' than shortest can create forwarding loops between neighbors at the same distance.",
    "Hashing: per flow on the 5-tuple (protocol, src IP, src port, dst IP, dst port); bucket = hash mod number of links; keeps order (flow affinity).",
    "Hash problems: collisions (balances flows, not bytes), bad fields (all-same tuple sends everything to one path), polarization (beyond slides).",
    "Round-robin per packet is bad: reordering and different path performance.",
]
