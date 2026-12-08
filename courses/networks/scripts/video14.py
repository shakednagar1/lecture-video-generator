from engine import *
import math

L5 = "lectures/5 topologies + intradomain routing.pptx.pdf"

VIDEO = {
    "id": "v14-traffic-engineering-max-flow-mcf",
    "number": 14,
    "lecture": 5,
    "lecture_title": "Topologies + intradomain routing",
    "title": "Traffic engineering I: max-flow and multicommodity flow",
    "subtitle": "How to ask 'what is the best possible use of this network?', and how to PROVE an answer is optimal",
    "source": "Lecture 5, slides 53-62",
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
    """lines: list of (text,color,bold)"""
    for t in lines:
        text, col = t[0], t[1]
        bold = t[2] if len(t) > 2 else False
        y = text_block(d, (x, y), text, size, col, bold=bold, maxw=maxw) + gap
    return y

# K(3,3) geometry used by the exam graphs: bottom row A,B,C and top row D,E,F
KB = {"A": (260, 850), "B": (660, 850), "C": (1060, 850), "D": (260, 350), "E": (660, 350), "F": (1060, 350)}
# 2025 figure: top row F,E,D, bottom row C,B,A
KB25 = {"C": (260, 850), "B": (660, 850), "A": (1060, 850), "F": (260, 350), "E": (660, 350), "D": (1060, 350)}
K_EDGES = [a + b for a in "ABC" for b in "DEF"]
U_NODE = (PALE_OR, ORANGE)
W_NODE = (PALE_TE, TEAL)
HL_NODE = (PALE_PU, PINK)

# ---------------- diagrams ----------------
def p_graph_basics(step):
    pos = {"1": (320, 420), "2": (760, 330), "3": (760, 640), "4": (1200, 420), "5": (1200, 760)}
    edges = ["12", "13", "24", "34", "35", "45"]
    caps = {"12": "10", "13": "10", "24": "10", "34": "4", "35": "10", "45": "10"}
    loads = {"12": "5", "13": "5", "24": "5", "34": "6", "35": "2", "45": "2"}
    def p(d, im):
        text_block(d, (100, 150), "A network is a graph: routers are nodes, links are edges.", 40, INK, True, maxw=1300)
        st, lb = {}, {}
        if step >= 1:
            for e in edges: lb[e] = ("cap " + caps[e], GREY, 0.5)
        if step >= 2:
            for e in edges: lb[e] = (f"load {loads[e]} of {caps[e]}", CYAN if e != "34" else RED, 0.5)
            st["34"] = (RED, 8)
        if step < 1:
            lb = {}
        draw_graph(d, pos, edges, st, lb)
        if step >= 1:
            box(d, (100, 870, 900, 990), "capacity c = the most a link can carry (say, Mbps)", fill=PALE_PU, outline=PURPLE, size=32)
        if step >= 2:
            box(d, (940, 870, 1830, 990), "congestion of a link = load divided by capacity", fill=PALE_RE, outline=RED, size=32)
    return p

def p_layers(step):
    def p(d, im):
        box(d, (200, 220, 1100, 340), "Application: web, video, DNS", fill=CARD, outline=DIM, size=36, color=GREY)
        box(d, (200, 370, 1100, 490), "Transport (L4): TCP, UDP  -  congestion control", fill=(PALE_PU if step >= 2 else CARD), outline=(PURPLE if step >= 2 else DIM), size=36, bold=step >= 2)
        box(d, (200, 520, 1100, 640), "Network (L3): IP, routing  -  traffic engineering", fill=(PALE_OR if step >= 1 else CARD), outline=(ORANGE if step >= 1 else DIM), size=36, bold=step >= 1)
        box(d, (200, 670, 1100, 790), "Link and physical", fill=CARD, outline=DIM, size=36, color=GREY)
        if step >= 1:
            side(d, 1180, 520, [("Traffic engineering", ORANGE, True), ("Inside one organization. Slowly tunes STATIC link weights.", INK)], size=34, maxw=640)
        if step >= 2:
            side(d, 1180, 380, [("Congestion control (next lecture)", PURPLE, True)], size=34, maxw=640)
            arrow(d, (200, 880), (1100, 880), color=GREY, width=5, head=20)
            d.text((200, 900), "slow (minutes to days)", font=font(30), fill=ORANGE)
            d.text((830, 900), "fast (every RTT)", font=font(30), fill=PURPLE)
    return p

def p_loop(step):
    def p(d, im):
        # operational network oval at the bottom
        d.ellipse([500, 780, 1400, 960], fill=(24, 38, 64), outline=(56, 90, 140), width=4)
        center_text(d, 950, 870, "operational network", 36, INK, True)
        if step >= 1:
            box(d, (330, 530, 720, 640), "topology", fill=CARD, outline=CYAN, size=36, bold=True)
            box(d, (800, 530, 1230, 640), "traffic pattern", fill=CARD, outline=CYAN, size=36, bold=True)
            arrow(d, (620, 790), (560, 650), CYAN, 6); arrow(d, (1000, 790), (1010, 650), CYAN, 6)
            d.text((1060, 710), "measure", font=font(34, True), fill=CYAN)
        if step >= 2:
            box(d, (530, 290, 1020, 400), "'what if' model", fill=PALE_PU, outline=PURPLE, size=38, bold=True)
            arrow(d, (540, 520), (700, 410), PURPLE, 6); arrow(d, (1010, 520), (860, 410), PURPLE, 6)
            d.text((180, 300), "model", font=font(36, True), fill=PURPLE)
        if step >= 3:
            box(d, (1230, 290, 1700, 400), "tuning the routing protocol", fill=PALE_OR, outline=ORANGE, size=34, bold=True)
            arrow(d, (1040, 345), (1220, 345), ORANGE, 6)
            arrow(d, (1500, 410), (1250, 800), ORANGE, 7)
            d.text((1480, 640), "control", font=font(36, True), fill=ORANGE)
    return p

def p_loop_points(step):
    items = [("Measurement", CYAN, ["the topology (which links exist)", "the traffic pattern: how much goes from where to where. Collected passively: just watching traffic, not adding any"]),
             ("Network-wide models", PURPLE, ["a representation of topology and traffic", "a 'what if' model of routing: if I set these weights, which paths will packets take and how loaded will each link be?"]),
             ("Network optimization", ORANGE, ["algorithms that search for a good configuration", "plus operational experience, to know the constraints (for example, do not change too many weights at once)"])]
    def p(d, im):
        y = 170
        for i, (h, col, subs) in enumerate(items):
            if i >= step: break
            d.ellipse([100, y + 14, 120, y + 34], fill=col)
            d.text((150, y), h, font=font(46, True), fill=col)
            y += 70
            for s in subs:
                d.rectangle([190, y + 18, 204, y + 24], fill=GREY)
                y = text_block(d, (230, y), s, 36, INK, maxw=1500) + 10
            y += 30
    return p

def p_maxflow(step):
    pos = {"s": (260, 560), "a": (620, 360), "b": (620, 760), "c": (1060, 360), "d": (1060, 760), "t": (1420, 560)}
    E = [("s", "a", "3/3", (0, -28)), ("s", "b", "2/3", (0, 28)), ("a", "c", "3/3", (0, -28)), ("a", "b", "0/2", (-60, 0)),
         ("c", "t", "2/2", (0, -28)), ("c", "d", "1/4", (60, 0)), ("b", "d", "2/2", (0, 28)), ("d", "t", "3/3", (0, 28))]
    def p(d, im):
        text_block(d, (100, 150), "Each edge shows  flow / capacity.  (Slide 58)", 36, GREY, maxw=1200)
        for u, v, lab, off in E:
            col = PURPLE if step < 3 else (RED if (u, v) in (("c", "t"), ("d", "t")) else DIM)
            darrow(d, pos[u], pos[v], 36, col, 6, lab if step >= 0 else None, lcolor=(INK if step < 3 else (RED if (u, v) in (("c", "t"), ("d", "t")) else GREY)), off=off)
        for n, c in pos.items():
            fill = PALE_OR if n == "s" else (PALE_TE if n == "t" else CARD)
            out = ORANGE if n == "s" else (TEAL if n == "t" else PURPLE)
            circle(d, c, 36, fill=fill, outline=out, width=4); center_text(d, c[0], c[1], n, 32, INK, True)
        if step >= 1:
            box(d, (100, 900, 940, 1000), "Flow out of s: 3 + 2 = 5.   Flow into t: 2 + 3 = 5.", fill=PALE_PU, outline=PURPLE, size=34)
        if step >= 2:
            box(d, (980, 900, 1830, 1000), "Flow value = 5, and every other node is balanced", fill=PALE_TE, outline=TEAL, size=32)
        if step >= 3:
            box(d, (100, 900, 940, 1000), "Cut around t: capacity 2 + 3 = 5. Nothing beats 5.", fill=PALE_RE, outline=RED, size=32)
    return p

def p_cut_def(step):
    def p(d, im):
        pos = {"s": (300, 560), "u": (620, 400), "v": (620, 720), "w": (1050, 400), "x": (1050, 720), "t": (1400, 560)}
        edges = ["su", "sv", "uw", "vx", "uv", "wt", "xt", "wx"]
        caps = {"su": 3, "sv": 2, "uw": 2, "vx": 3, "uv": 1, "wt": 2, "xt": 4, "wx": 1}
        st, lb = {}, {}
        nodes = {}
        if step >= 1:
            for n in "suv": nodes[n] = U_NODE
            for n in "wxt": nodes[n] = W_NODE
            d.line([(835, 330), (835, 800)], fill=RED, width=5)
            d.text((760, 810), "the cut", font=font(34, True), fill=RED)
        for e in edges:
            lb[e] = (str(caps[e]), GREY, 0.5)
            if step >= 2 and e in ("uw", "vx"):
                st[e] = (RED, 9); lb[e] = (str(caps[e]), RED, 0.5)
        if step >= 2:
            st["wx"] = (DIM, 4)
        draw_graph(d, pos, edges, st, lb, nodes)
        if step >= 1:
            d.text((560, 200), "U (contains s)", font=font(36, True), fill=ORANGE)
            d.text((1000, 200), "W (contains t)", font=font(36, True), fill=TEAL)
        if step >= 2:
            box(d, (100, 880, 1830, 1000), "capacity of the cut = capacities of edges crossing it = 2 + 3 = 5", fill=PALE_RE, outline=RED, size=40, bold=True)
    return p

def p_mcf_input(step):
    pos = {"1": (300, 560), "2": (700, 380), "3": (700, 740), "4": (1100, 380), "5": (1100, 740)}
    edges = ["12", "13", "24", "34", "35", "45"]
    def p(d, im):
        st, nodes = {}, {}
        if step >= 1:
            st["12"] = (CYAN, 9); st["24"] = (CYAN, 9); nodes["1"] = (PALE_TE, CYAN); nodes["4"] = (PALE_TE, CYAN)
        if step >= 2:
            st["35"] = (PINK, 9); nodes["3"] = (PALE_PU, PINK); nodes["5"] = (PALE_PU, PINK)
        draw_graph(d, pos, edges, st, {}, nodes)
        text_block(d, (100, 150), "Input: a capacitated graph, and a demand matrix D = {d_ij}", 38, INK, True, maxw=1700)
        if step >= 1:
            box(d, (1300, 330, 1840, 490), "commodity 1:\n(node 1 to node 4, demand 6)", fill=PALE_TE, outline=CYAN, size=30)
        if step >= 2:
            box(d, (1300, 530, 1840, 690), "commodity 2:\n(node 3 to node 5, demand 3)", fill=PALE_PU, outline=PINK, size=30)
        if step >= 3:
            box(d, (100, 880, 1830, 1000), "A commodity = (source, destination, demand).   d_ij = how much node i wants to send to node j.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_three_objectives(step):
    rows = [("MAX-MCF", ORANGE, "maximize the TOTAL traffic sent", "each commodity sends AT MOST its demand", "never exceeded"),
            ("Min congestion", RED, "minimize the busiest link: max of load / capacity", "ALL demands sent in full", "may be exceeded (that is the measure)"),
            ("Max concurrent flow", TEAL, "maximize the fraction m: everyone gets m x demand", "each gets the same fraction m (at most 1)", "never exceeded")]
    def p(d, im):
        x = [100, 520, 1060, 1560]
        heads = ["Problem", "What we optimize", "Demands", "Capacities"]
        for i, h in enumerate(heads):
            d.text((x[i], 215), h, font=font(36, True), fill=GREY)
        d.line([(100, 270), (1830, 270)], fill=DIM, width=3)
        y = 295
        for i, (n, col, a, b, c) in enumerate(rows):
            if i >= step: break
            box(d, (90, y, 1840, y + 210), "", fill=CARD, outline=col, width=4)
            d.text((115, y + 70), n if len(n) < 15 else "Max concurrent", font=font(36 if len(n) >= 15 else 40, True), fill=col)
            text_block(d, (x[1], y + 22), a, 32, INK, maxw=490)
            text_block(d, (x[2], y + 22), b, 32, INK, maxw=470)
            text_block(d, (x[3], y + 22), c, 32, INK, maxw=270)
            y += 232
    return p

def p_cut_bounds(step):
    def p(d, im):
        text_block(d, (100, 150), "Pick a cut (U, W). Commodities with one end in U and the other in W MUST cross it.", 38, INK, True, maxw=1500)
        box(d, (100, 300, 1830, 470), "", fill=PALE_OR, outline=ORANGE)
        text_block(d, (140, 320), "MAX-MCF:   total sent traffic of crossing commodities  <=  capacity of the cut", 40, ORANGE, True, maxw=1650)
        text_block(d, (140, 390), "(non-crossing commodities are not limited by this cut)", 32, GREY, maxw=1650)
        if step >= 1:
            box(d, (100, 510, 1830, 680), "", fill=PALE_RE, outline=RED)
            text_block(d, (140, 530), "Min congestion:   congestion  >=  (demand crossing the cut) / (capacity of the cut)", 40, RED, True, maxw=1650)
            text_block(d, (140, 600), "(the cut edges together carry at least that demand, so the busiest one is at least the average)", 32, GREY, maxw=1650)
        if step >= 2:
            box(d, (100, 720, 1830, 890), "", fill=PALE_TE, outline=TEAL)
            text_block(d, (140, 740), "Max concurrent:   m  <=  (capacity of the cut) / (demand crossing the cut)", 40, TEAL, True, maxw=1650)
            text_block(d, (140, 810), "(and of course m is at most 1)", 32, GREY, maxw=1650)
    return p

def p_meets_internet(step):
    def p(d, im):
        box(d, (100, 190, 1830, 340), "Multicommodity flow optimizes two things:", fill=PALE_PU, outline=PURPLE, size=44, color=PURPLE, bold=True)
        box(d, (160, 380, 960, 520), "1. the ROUTES from sources to targets", fill=CARD, outline=PURPLE, size=36)
        box(d, (980, 380, 1770, 520), "2. HOW TRAFFIC IS SPLIT between routes", fill=CARD, outline=PURPLE, size=36)
        if step >= 1:
            box(d, (100, 580, 1830, 700), "Does IP routing optimize 1.? And 2.?   (slide 62: open questions)", fill=PALE_OR, outline=ORANGE, size=40, bold=True)
        if step >= 2:
            side(d, 140, 740, [("Plain shortest-path routing: ONE path per destination, no splitting at all.", INK),
                               ("Its only knobs are the link weights. Next video: how much can they achieve?", ORANGE, True)], size=36, maxw=1600)
    return p

def p_recipe(step):
    boxes = [("1. Find a CUT", "a set of nodes U with small total capacity out of it, that many commodities must cross", ORANGE),
             ("2. Compute the BOUND", "capacity of the cut, and how much demand has to cross it. This says: nothing can be better than X", RED),
             ("3. Build a FLOW", "write explicit paths and amounts that reach exactly X. Check every edge's load and every demand", TEAL)]
    def p(d, im):
        y = 230
        for i, (h, t, col) in enumerate(boxes):
            if i >= step: break
            box(d, (100, y, 1820, y + 190), "", fill=CARD, outline=col, width=5)
            d.text((140, y + 18), h, font=font(46, True), fill=col)
            text_block(d, (140, y + 85), t, 34, INK, maxw=1600)
            y += 212
        if step >= 3:
            box(d, (100, y + 5, 1820, y + 110), "Bound says 'no better'.  Flow says 'this good is possible'.  Together: optimal.", fill=PALE_PU, outline=PURPLE, size=38, bold=True, color=PURPLE)
    return p

def k33_scene(title, edges=K_EDGES, pos=KB, style=None, labels=None, nodes=None, right=None, size=36):
    def p(d, im):
        draw_graph(d, pos, edges, style, labels, nodes)
        if right:
            side(d, 1190, 330, right, size=size, maxw=680)
    return custom(title, p)

def caps_labels(edges, caps):
    return {e: (str(caps.get(e, 1)), GREY, 0.3) for e in edges}

# ----- 2023A example -----
SUB = {"A": (CYAN, "A"), "D": (PINK, "D")}
def ex23_cut():
    st = {e: (DIM, 4) for e in K_EDGES}
    for e in ("AE", "AF", "BD", "CD"): st[e] = (RED, 9)
    nodes = {"A": U_NODE, "D": U_NODE, "B": W_NODE, "C": W_NODE, "E": W_NODE, "F": W_NODE}
    lb = caps_labels(K_EDGES, {})
    for e in ("AE", "AF", "BD", "CD"): lb[e] = ("1", RED, 0.3)
    return k33_scene("Worked example: the cut U = {A, D}", style=st, labels=lb, nodes=nodes,
                     right=[("U = {A, D} (orange), W = {B, C, E, F} (teal)", INK),
                            ("Edges crossing: A-E, A-F, D-B, D-C. Each has capacity 1.", RED, True),
                            ("Capacity of the cut = 4", RED, True),
                            ("A sends to C and D sends to F: both end in W, so ALL their traffic crosses.", INK)], size=35)

def ex23_flow(step):
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = {}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    nodes["A"] = (PALE_TE, CYAN); nodes["C"] = (PALE_TE, CYAN); nodes["D"] = (PALE_PU, PINK); nodes["F"] = (PALE_PU, PINK)
    a_edges = {"AE": "1", "CE": "1", "AD": "1/2", "CD": "1/2", "AF": "1/2", "CF": "1/2"}
    d_edges = {"BD": "1", "BF": "1", "AD": "1/2", "AF": "1/2", "CD": "1/2", "CF": "1/2"}
    if step >= 1:
        for e, t in a_edges.items():
            st[e] = (CYAN, 8); lb[e] = (t, CYAN, 0.3 if e[0] != "C" else 0.3)
    if step >= 2:
        for e, t in d_edges.items():
            if e in a_edges and step == 2:
                st[e] = (ORANGE, 10); lb[e] = ("1", ORANGE, 0.3)
            elif e not in a_edges:
                st[e] = (PINK, 8); lb[e] = (t, PINK, 0.3)
            else:
                st[e] = (ORANGE, 10); lb[e] = ("1", ORANGE, 0.3)
    right = [("Demands: A to C: 2.  D to F: 2.  All capacities 1.", GREY)]
    if step == 1:
        right = [("A sends 2 units to C:", CYAN, True), ("1 unit along A, E, C", CYAN), ("1/2 along A, D, C", CYAN), ("1/2 along A, F, C", CYAN)]
    if step == 2:
        right = [("D sends 2 units to F:", PINK, True), ("1 unit along D, B, F", PINK), ("1/2 along D, A, F", PINK), ("1/2 along D, C, F", PINK),
                 ("Orange edges are shared: 1/2 from A + 1/2 from D = 1, exactly full.", ORANGE, True)]
    if step >= 3:
        for e in K_EDGES:
            st[e] = (GREEN, 8) if e != "BE" else (DIM, 3)
            lb[e] = ("1", GREEN, 0.3) if e != "BE" else ("0", GREY, 0.3)
        right = [("Every edge carries load at most 1 (labels = loads).", GREEN, True), ("A delivers 2, D delivers 2: total 4.", GREEN, True),
                 ("Bound = 4 and flow = 4, so 4 is OPTIMAL.", GREEN, True)]
    return k33_scene("Worked example: an explicit flow of value 4", style=st, labels=lb, nodes=nodes, right=right, size=35)

def ex23_naive():
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = {}
    for e in ("AE", "CE", "AF"): st[e] = (CYAN, 8)
    st["CF"] = (RED, 11)
    for e in ("BD", "BF", "CD"): st[e] = (PINK, 8)
    lb = {"AE": ("1", CYAN, 0.3), "CE": ("1", CYAN, 0.3), "AF": ("1", CYAN, 0.3), "BD": ("1", PINK, 0.3), "BF": ("1", PINK, 0.3), "CD": ("1", PINK, 0.3),
          "CF": ("1 + 1 = 2 !", RED, 0.3)}
    return k33_scene("A tempting but WRONG attempt", style=st, labels=lb,
                     right=[("A sends 1 via E and 1 via F. D sends 1 via B and 1 via C. Whole units, no halves.", INK),
                            ("A's unit goes F to C. D's unit goes C to F.", CYAN),
                            ("Same edge C-F, opposite directions. Load counts BOTH directions: 1 + 1 = 2 > 1.", RED, True),
                            ("That is why the optimum needs halves.", ORANGE, True)], size=35)

def ex23_conc(step):
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = caps_labels(K_EDGES, {})
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    right = [("Commodities (A,C,2) and (D,C,2).", INK), ("Both end at C.", INK)]
    if step >= 1:
        nodes["C"] = HL_NODE
        for e in ("CD", "CE", "CF"): st[e] = (RED, 10); lb[e] = ("1", RED, 0.3)
        right = [("Cut U = {C} alone.", PINK, True), ("Edges C-D, C-E, C-F: capacity 1 + 1 + 1 = 3.", RED), ("Demand into C: 2 + 2 = 4.", INK),
                 ("So the fraction is at most 3/4 = 75 percent.", RED, True)]
    if step >= 2:
        for e in K_EDGES: lb[e] = ("0", GREY, 0.3); st[e] = (DIM, 3)
        flows = {"AF": ("1", CYAN), "CF": ("1", CYAN), "AE": ("1/2", CYAN), "DC": ("1", PINK), "BD": ("1/2", PINK), "BE": ("1/2", PINK), "CE": ("1", ORANGE)}
        for e, (t, c) in flows.items():
            key = e if e in K_EDGES else e[::-1]
            st[key] = (c, 9); lb[key] = (t, c, 0.3)
        st["CD"] = (PINK, 9); lb["CD"] = ("1", PINK, 0.3)
        right = [("m = 3/4: each commodity sends 1.5.", TEAL, True), ("A: 1 along A, F, C and 1/2 along A, E, C.", CYAN),
                 ("D: 1 on the direct edge D-C and 1/2 along D, B, E, C.", PINK),
                 ("Edges into C: CF 1, CE 1/2 + 1/2 = 1 (orange), CD 1. All full.", GREEN, True)]
    return k33_scene("Worked example: max concurrent flow", style=st, labels=lb, nodes=nodes, right=right, size=35)

# ----- 2025A min congestion -----
C25 = {"AD": 2, "BD": 2, "BF": 2, "CE": 2}
def ex25_cong(step):
    st = {e: (DIM, 3) for e in K_EDGES}
    lb = {e: (str(C25.get(e, 1)), GREY, 0.3) for e in K_EDGES}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    nodes["B"] = U_NODE
    right = [("Capacity 2 on A-D, B-D, B-F, C-E. All others 1.", GREY),
             ("Commodities (B,A,12) and (B,E,8). All demands must be sent.", INK, True)]
    if step >= 1:
        for e in ("BD", "BE", "BF"): st[e] = (RED, 10); lb[e] = (str(C25.get(e, 1)), RED, 0.3)
        right = [("Cut U = {B}.", ORANGE, True), ("Capacity: 2 + 1 + 2 = 5.", RED), ("Demand leaving B: 12 + 8 = 20.", INK),
                 ("Congestion >= 20 / 5 = 4.", RED, True)]
    if step >= 2:
        loads = {"BD": 8, "AD": 8, "BF": 8, "AF": 4, "CF": 4, "CE": 4, "BE": 4}
        for e in K_EDGES:
            if e in loads:
                st[e] = (GREEN, 9); lb[e] = (f"{loads[e]}/{C25.get(e,1)}", GREEN, 0.3)
            else:
                st[e] = (DIM, 3); lb[e] = ("0", GREY, 0.3)
        right = [("(B,A,12): 8 along B, D, A and 4 along B, F, A.", INK), ("(B,E,8): 4 on edge B-E and 4 along B, F, C, E.", INK),
                 ("Labels show load/capacity. The largest ratio is 4; none is bigger.", GREEN, True), ("Congestion 4 = lower bound 4: OPTIMAL.", GREEN, True)]
    return k33_scene("Min congestion (2025 Moed A)", pos=KB25, style=st, labels=lb, nodes=nodes, right=right, size=35)

# ----- 2025A max-MCF, modified graph -----
E3 = [e for e in K_EDGES if e != "BE"]
C3 = {"AD": 2, "AE": 2, "BD": 2, "BF": 2, "CE": 2}
def ex25_max(step):
    st = {e: (DIM, 3) for e in E3}
    lb = {e: (str(C3.get(e, 1)), GREY, 0.3) for e in E3}
    nodes = {n: (CARD, PURPLE) for n in "ABCDEF"}
    right = [("Link B-E failed, A-E got capacity 2. Capacity 2 on A-D, A-E, B-D, B-F, C-E.", GREY),
             ("Commodities (B,E,2.5) and (C,A,2.5). MAX-MCF.", INK, True)]
    if step >= 1:
        for n in "CE": nodes[n] = U_NODE
        for n in "ABDF": nodes[n] = W_NODE
        for e in ("CD", "CF", "AE"): st[e] = (RED, 10); lb[e] = (str(C3.get(e, 1)), RED, 0.3)
        right = [("Cut U = {C, E}.", ORANGE, True), ("Crossing edges: C-D 1, C-F 1, A-E 2.", RED), ("Capacity 4. B to E enters U, C to A leaves U: both cross.", INK),
                 ("Total sent <= 4.", RED, True)]
    if step >= 2:
        loads = {"BF": "2/2", "CF": "1/1", "CE": "2/2", "AF": "1/1", "AE": "2/2", "CD": "1/1", "AD": "1/2"}
        for e in E3:
            if e in loads:
                st[e] = (GREEN, 9); lb[e] = (loads[e], GREEN, 0.3)
            else:
                st[e] = (DIM, 3); lb[e] = ("0", GREY, 0.3)
        right = [("B sends 1 along B, F, C, E and 1 along B, F, A, E.", INK), ("C sends 1 along C, E, A and 1 along C, D, A.", INK),
                 ("Every load fits. Total 4 = bound: OPTIMAL.", GREEN, True)]
    return k33_scene("Practice: MAX-MCF after a link failure", pos=KB25, edges=E3, style=st, labels=lb, nodes=nodes, right=right, size=35)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO), "Welcome back. This is lecture five, video fourteen: traffic engineering, part one. "
      "Suppose you run the network of a university or a company. You have links of different sizes and thousands of users. Is there a best way to use that network, and how would you know you had found it? "
      "In this video you learn to ask that question precisely, using flows and cuts, and, most important for the exam, how to prove that an answer is optimal.", chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: the network layer (L3), inside one organization",
        "Video 13: how routers pick shortest paths (Dijkstra, Bellman-Ford, RIP, OSPF)",
        "This video: the theory of the best possible traffic distribution",
        "Next video: what link weights and ECMP can achieve"]),
      "Where are we? Still the network layer, and still inside one organization. In video thirteen you saw how routers compute shortest paths from link weights that the operator configures. "
      "Today we step back and ask: what is the best way the traffic could be spread over the network at all, ignoring for a moment how routers actually do it. "
      "Next video we compare that ideal with what link weights can achieve. Remember our running story: your laptop opens a web page. Your packets cross some organization's network, and how well that network is run decides if the page loads fast."),
]

# ---- chapter 2: what you need first
SCENES += [
    S(custom("What you need first (1): a network as a graph", p_graph_basics(0)),
      "First, three ideas you already know. One: a network is a graph. Routers are nodes, also called vertices, and links are edges.",
      chapter="What you need first"),
    S(custom("What you need first (1): a network as a graph", p_graph_basics(1)),
      "Each link has a capacity, written c: the most traffic it can carry, for example in megabits per second. Think of it as the width of a pipe."),
    S(custom("What you need first (1): a network as a graph", p_graph_basics(2)),
      "The traffic actually flowing over a link is its load. Load divided by capacity is the congestion, or utilization, of that link. "
      "In this picture the link in red carries six units on a capacity of four, so it is overloaded, and the other links have plenty of room. A good operator wants to avoid exactly this."),
    S(bullets("What you need first (2): how routers choose paths today", [
        "Operator configures a weight on every link",
        "Each router computes shortest paths using the weights (Dijkstra)",
        "All traffic for a destination follows a shortest path",
        "Weights that change with the load: ARPAnet tried it, and it oscillated"]),
      "Two: how routers pick paths today. The operator sets a weight on every link. Each router computes shortest paths using these weights, with Dijkstra's algorithm, and forwards all traffic for a destination along a shortest path. "
      "Three: the old ARPAnet tried to set the weights automatically from the current queue lengths. Everybody switched to the uncongested road at the same time and then back again, so the network oscillated, like drivers who all react to the same radio announcement about a traffic jam. "
      "That history is why the weights in this lecture are static: they are set once by the operator and stay fixed."),
]

# ---- chapter 3: traffic management and layering
SCENES += [
    S(slide_image(L5, 54, "Two tools, two layers, two time scales.", "Traffic management: layering to the rescue (slide 54)"),
      "Now the lecture's new topic: traffic management. Picture a city's traffic department. It cannot tell people where to drive each minute, but it can decide which streets are one-way and how the traffic lights are timed. "
      "Network traffic management works in two layers. At the network layer, layer three, we have traffic engineering: inside one organization, we optimize static link weights. "
      "At the transport layer, layer four, TCP and UDP, we have congestion control, which is the next lecture.",
      chapter="Layering"),
    S(custom("Two tools at two time scales", p_layers(1)),
      "Why split the work between layers? Because the two problems live on different time scales. Traffic engineering works slowly. Operators look at how traffic behaves over hours and days and adjust the routing configuration now and then. "
      "That is the lesson of the ARPAnet: do not chase the instant load with routing."),
    S(custom("Two tools at two time scales", p_layers(2)),
      "Congestion control reacts fast, every round trip, in the end hosts' transport protocol. So fast, small changes are left to layer four, and slow, network-wide planning is left to layer three. "
      "Layering to the rescue means each layer does the job it is good at."),
    S(definition("Traffic engineering", "Tuning the routing protocol configuration, that is, tuning the link weights inside the network, in order to optimize network performance.",
                 "Make the busiest link less busy by moving one weight, so that some traffic takes a different path.", "Definition (slide 55)"),
      "Here is the definition from the slide. Traffic engineering is tuning the routing protocol configuration, in practice the link weights inside the network, to optimize the performance of the network. "
      "Notice what is being tuned: not the traffic, which comes from the users, and not the routers' software, but only the configuration numbers."),
]

# ---- chapter 4: measure, model, control
SCENES += [
    S(custom("Measure, model, and control (1)", p_loop(0)),
      "How does an operator do that in practice? The slides give a three-step loop: measure, model, control. "
      "An analogy: a city traffic planner counts the cars on every street, builds a computer simulation of the city, asks 'what if I make this street one-way?', and only then changes the signs. "
      "Here is the loop for a network. At the bottom is the operational network, the real thing carrying real traffic.",
      chapter="Measure, model, control"),
    S(custom("Measure, model, and control (2)", p_loop(1)),
      "Step one, measure. We measure two things. The topology: which routers and links exist, and their capacities. And the traffic pattern: how much traffic goes from each source to each destination."),
    S(custom("Measure, model, and control (3)", p_loop(2)),
      "Step two, model. Both measurements feed a what-if model. The operator can ask: if I set the weights like this, which paths will the traffic take, and how loaded will each link be? "
      "Asking in a model is safe, because an experiment on the real network could hurt real users."),
    S(custom("Measure, model, and control (4)", p_loop(3)),
      "Step three, control. When the model finds a better configuration, the operator tunes the routing protocol, that is, changes some link weights, and that is applied back to the operational network. Then the loop starts again with new measurements."),
    S(custom("Measure, model, and control: the three parts", p_loop_points(1)),
      "Slide fifty-seven lists the parts. Measurement: the topology, and the traffic pattern. The traffic pattern is gathered by passive measurement, meaning we only watch the traffic that is already there and do not send extra probes. "
      "The result is a table with one number for every pair of routers: how much traffic goes from one to the other. This table is called the demand matrix, and it is the input to everything that follows."),
    S(custom("Measure, model, and control: the three parts", p_loop_points(2)),
      "Network-wide models: representations of topology and traffic, and a what-if model of routing. Given weights, the model predicts the paths and the link loads."),
    S(custom("Measure, model, and control: the three parts", p_loop_points(3)),
      "Network optimization: algorithms that search for a good configuration, together with operational experience that tells us the constraints. For example, an operator may not want to change fifty weights at once. "
      "The rest of this video and the next are about this last box: what does 'good' mean, and what is the best we could hope for?"),
]

SCENES += pause_question(
    "Why does the ARPAnet lesson lead to STATIC link weights in traffic engineering?",
    ["Because routers cannot add numbers quickly", "Because reacting to instant load makes traffic flip-flop between paths", "Because static weights are always optimal", "Because layer four forbids it"], 1,
    "Dynamic weights chase the load: everyone leaves the congested path at once and overloads the other one. Slow tuning of static weights, plus fast congestion control in TCP, works better.",
    "A quick check. Why does the ARPAnet lesson lead to static link weights? Because routers are slow at arithmetic, because reacting to instant load makes traffic flip-flop between paths, because static weights are always optimal, or because layer four forbids it?",
    "The answer is B. If weights follow the load, everyone moves away from the congested path at the same moment and overloads the other path, so the network oscillates. "
    "Static weights are tuned slowly, and the fast reactions are left to congestion control. Option C is wrong: static weights are not always optimal. How far from optimal they can be is the topic of the next video.")

# ---- chapter 5: max flow and min cut
SCENES += [
    S(slide_image(L5, 58, "Theory: flow optimization. Each edge shows  flow / capacity.", "Theory: flow optimization (slide 58)"),
      "Now the theory part of the lecture: flow optimization. This picture comes from the divider slide. Think of water in a system of pipes. Water enters at the source, called s, and drains at the target, called t. "
      "Each pipe can carry only so much, and each edge here is labelled with the flow it carries, over its capacity. Let's check this flow together.",
      chapter="Max-flow and min-cut"),
    S(custom("Flow: what the rules are", p_maxflow(0)),
      "Two rules define a legal flow. Rule one, capacity: the flow on an edge never exceeds its capacity. Rule two, conservation: at every node other than s and t, the flow coming in equals the flow going out. Nothing is created or lost in the middle. "
      "Look at the top-left node: three units come in from s, and three go out to the right. Zero goes down. The bottom-left node receives two from s and sends two onwards."),
    S(custom("Flow: what the rules are", p_maxflow(1)),
      "The value of the flow is how much leaves s, which must equal how much arrives at t. From s: three plus two is five. Into t: two plus three is five. The value of this flow is five."),
    S(custom("Flow: what the rules are", p_maxflow(2)),
      "Is five the best we can do? The edge from the top-right node down has capacity four but carries only one, so there is room, and one edge, the middle one, carries nothing. Yet we cannot push more. To see why, we need the idea of a cut."),
    S(custom("Flow: what the rules are", p_maxflow(3)),
      "Look at the two edges entering t. They have capacities two and three. Everything must arrive through these two edges, so no flow can ever be bigger than two plus three, which is five. We found a flow of five and a barrier of five, so five is the maximum. "
      "That barrier is a cut."),
    S(custom("Cuts", p_cut_def(0)),
      "Here is the general definition. First, the graph, with capacities on the edges, a source s and a target t.",
      ),
    S(custom("Cuts", p_cut_def(1)),
      "A cut splits the nodes into two groups: a set U that contains the source s, and the rest, W, which contains the target t. Imagine drawing a line between them. Everything that flows from s to t must cross this line.", pause=0.7),
    S(definition("Capacity of a cut", "The sum of the capacities of the edges that connect U to W. Edges inside U, or inside W, are not counted.",
                 "In the picture the edges crossing the cut have capacities 2 and 3, so the cut has capacity 5.", "Definition"),
      "The capacity of the cut is the sum of the capacities of the edges that cross between the two groups. Edges inside one group do not count, because flow moving inside U has not crossed yet."),
    S(custom("Cuts", p_cut_def(2)),
      "In the picture, the edges crossing from U to W are the two red ones, with capacities two and three, so this cut has capacity five. The flow from s to t can never be bigger than the capacity of any cut: like water through the narrowest place in a pipe system."),
    S(slide_image(L5, 59, "Max-flow = min-cut! The dashed line is a cut.", "Max-flow (slide 59)"),
      "Slide fifty-nine states the max-flow problem. The input is an undirected capacitated graph, with a source s and a target t. The output is a maximum flow from s to t. "
      "And the slide gives the key theorem in orange: max-flow equals min-cut. The biggest possible flow is equal to the smallest capacity of any cut. The dashed blue line on the slide is one such cut."),
    S(bullets("Max-flow = min-cut: how you use it", [
        "Any flow is at most the capacity of any cut (water must pass the cut)",
        "The theorem says: the smallest cut is reached by some flow, exactly",
        "So to PROVE a flow is maximum: show a cut with the same value",
        "Undirected graph: flow may go either way over an edge, but the load counts BOTH directions together"]),
      "Here is how you use it. Any flow is at most the capacity of any cut, so every cut gives an upper bound. The theorem adds that the best cut, the smallest, is exactly tight: some flow reaches it. "
      "So to prove that a flow is maximum, you show a cut with the same value. We will use this over and over. "
      "One detail: in this lecture the graphs are undirected. Flow may go in either direction over an edge, but the capacity limits the total of both directions together. Exam questions say this in words: the load on an edge is the sum of the flow in both directions."),
]
SCENES += pause_question(
    "Source s, target t. Edges: s-a capacity 4, s-b capacity 2, a-t capacity 3, b-t capacity 5, a-b capacity 1. What is the maximum flow from s to t?",
    ["5", "6", "8", "9"], 1,
    "Cut U = {s, a}: crossing edges s-b 2, a-t 3, a-b 1 add to 6. And a flow of 6 exists: a sends 3 to t and 1 to b, b sends 3 on to t.",
    "Try this one. Source s and target t. The edges are: s to a with capacity four, s to b with capacity two, a to t with capacity three, b to t with capacity five, and a to b with capacity one. What is the maximum flow from s to t?",
    "The answer is six. Look at the cut with s and a on one side, and b and t on the other. The crossing edges are s to b, two, a to t, three, and a to b, one. That is six. "
    "And a flow of six exists: s sends four to a, and two to b. From a, three go to t and one goes to b. Then b has three and sends all three to t. Cut six and flow six: proved.")

# ---- chapter 6: multicommodity flow
SCENES += [
    S(custom("Multicommodity flow: the input", p_mcf_input(0)),
      "Max-flow has one source and one target. A real network carries many conversations at once: your laptop to a web server, a phone call, a backup. An analogy: many drivers, each with their own start and destination, sharing the same roads. "
      "One driver's route uses up road capacity that another driver needs. This is multicommodity flow.",
      chapter="Multicommodity flow"),
    S(custom("Multicommodity flow: the input", p_mcf_input(1)),
      "The input, from slide sixty: an undirected capacitated graph, as before, and a demand matrix D with entries d i j. Each entry says how much traffic node i wants to send to node j. "
      "In this picture, the first conversation wants to send six units from node one to node four."),
    S(custom("Multicommodity flow: the input", p_mcf_input(2)),
      "And a second conversation wants to send three units from node three to node five. Both must share the same links."),
    S(custom("Multicommodity flow: the input", p_mcf_input(3)),
      "Each conversation is called a commodity, written as three things: source, destination, demand. The exams write it like this, in parentheses: A, C, 2 means node A wants to send two units to node C. "
      "The output is a flow that sends each commodity along paths, and it may split a commodity over several paths. 'Such that' what? That depends on the objective, and there are several."),
    S(slide_image(L5, 61, "Max-multicommodity-flow, and minimize congestion. Other objectives: fairness.", "Multicommodity flow: the objectives (slide 61)"),
      "Slide sixty-one gives two objectives. First, maximum multicommodity flow: maximize the total amount of traffic sent, the sum of what every source sends, without exceeding capacities or demands. "
      "Second, minimize congestion: minimize the load on the most congested edge, the maximum over edges of flow divided by capacity, while satisfying all demands, possibly exceeding capacities. And the slide mentions other objectives, such as fairness."),
    S(custom("Three objectives, three exam names", p_three_objectives(1)),
      "Let's name them as the exams do. MAX-MCF, short for maximum multicommodity flow. We want to push as much total traffic as possible. Every commodity may send at most its demand, and no edge may exceed its capacity. "
      "Think of it as: the network is the boss; use it as fully as you can, with no promises to anyone. Important for the exam: you are asked for the optimal total, a proof, and the flow split.",
      exam="MAX-MCF: optimal value + proof + flow split"),
    S(custom("Three objectives, three exam names", p_three_objectives(2)),
      "Min congestion, written MinCong-MCF in the exams. Now every demand must be sent in full. Capacities are allowed to be exceeded, and we measure by how much: the congestion is the biggest load divided by capacity, over all edges. "
      "If it is one or less, everything fits. If it is four, the busiest link carries four times what it can handle. We want that number as small as possible. "
      "Important for the exam: this is asked as a number, a proof, and a flow split.",
      exam="Min congestion: demands exact, minimize max load/capacity"),
    S(custom("Three objectives, three exam names", p_three_objectives(3)),
      "Max concurrent flow, which the exam defines in its own text, because it is not on the slides. Every commodity gets the same fraction m of its demand, and we maximize m. Capacities are never exceeded. "
      "Example from the exam: demands X to Y of four, and W to Z of two. If a flow sends one unit for each, they get twenty-five percent and fifty percent, so the fraction is twenty-five percent, the minimum. If it sends one for the first and three for the second, the minimum is fifty percent. We want to maximize that minimum. "
      "Important for the exam: it appeared in the 2023 Moed A exam.",
      exam="Max concurrent flow: maximize the same fraction m for all"),
    S(bullets("MAX-MCF vs MinCong: easy to mix up", [
        "MAX-MCF: demands are a CEILING (send up to d). Capacities are strict.",
        "MinCong: demands are a MUST (send exactly d). Capacities may be broken, and we measure how badly",
        "Max concurrent: same fraction of every demand, capacities strict",
        "In all three, flow may be split over several paths; load on an edge = flow in both directions added"]),
      "A warning. These three are easy to mix up, so use this rule. In MAX-MCF the demand is a ceiling: send up to it. In MinCong the demand is a must: send exactly it, and capacities can be broken. "
      "In max concurrent flow, everyone gets the same fraction. And in all of them, flow can be split across several paths. This is stated in the exam text, usually in a note at the top of the question."),
    S(slide_image(L5, 60, "Input: graph and demand matrix. Output: a flow f such that...", "Multicommodity flow: the problem (slide 60)"),
      "Back to the slide for a second. See that it does not mark a source and a target any more: the demand matrix says who sends to whom. A single max-flow is the special case with only one commodity, and then the min-cut theorem gives the exact answer. "
      "With many commodities, a cut still gives an upper bound, but the bound may not always be reached. That is why the exam always asks for both a bound and an explicit flow."),
    S(custom("Cut bounds for multicommodity flow", p_cut_bounds(0)),
      "Here is the toolbox. Pick a cut: a set of nodes U. Commodities with one endpoint inside U and one outside must cross it. For MAX-MCF the total sent by the crossing commodities cannot exceed the capacity of the cut."),
    S(custom("Cut bounds for multicommodity flow", p_cut_bounds(1)),
      "For min congestion, the crossing demand has to fit through the cut edges. Their combined load is at least the crossing demand, and their combined capacity is the capacity of the cut. The busiest edge is at least as loaded as the average, so congestion is at least crossing demand divided by cut capacity."),
    S(custom("Cut bounds for multicommodity flow", p_cut_bounds(2)),
      "For max concurrent flow, the fraction m times the crossing demand must fit in the cut, so m is at most cut capacity divided by crossing demand. "
      "These three one-line facts are the whole proof technique. Learn them."),
    S(slide_image(L5, 62, "Does IP routing optimize the routes? The split between routes?", "Multicommodity flow meets the Internet (slide 62)"),
      "Slide sixty-two connects theory and Internet. A multicommodity flow computation optimizes two things: one, the routes from sources to targets, and two, how traffic is split between routes. "
      "The slide asks: does IP routing do the same? Remember that shortest-path routing sends all traffic of a destination along one path, with no splitting. "
      "So it has only the link weights as a tool. Whether that is enough is exactly what the exams ask in every traffic engineering question, and it is the topic of video fifteen."),
]
SCENES += pause_question(
    "A network must carry commodities (P,Q,3) and (R,S,5). A cut U containing P and R but not Q and S has capacity 4. What does this say about the MAX-MCF optimum?",
    ["It is at least 4", "It is at most 4", "It is exactly 8", "Nothing, the cut is irrelevant"], 1,
    "Both commodities cross the cut, so together they can send at most the cut capacity, 4. It is an upper bound only; you still need a flow to show 4 is reachable.",
    "Check yourself. A network must carry two commodities: from P to Q, three units, and from R to S, five units. A cut U contains P and R, but not Q and S, and has capacity four. What does this say about the MAX-MCF optimum? At least four, at most four, exactly eight, or nothing?",
    "The answer is B, at most four. Both commodities start inside U and end outside U, so both must cross the cut, and together they can send at most the cut's capacity of four, even though the demands add up to eight. "
    "But it is only an upper bound. To claim that four is the optimum, you still need an explicit flow of value four. That's the next chapter.")

# ---- chapter 7: the exam skill
SCENES += [
    S(custom("The exam skill: prove it is optimal", p_recipe(1)),
      "Now the most important part of this video. Traffic engineering appears on eight of the eleven exams in the folder, often as a whole question worth twenty-five or so points. And the part that costs the most points is the proof. "
      "The pattern is always the same three steps. Step one: find a cut.",
      chapter="Prove optimality",
      pause=0.5),
    S(custom("The exam skill: prove it is optimal", p_recipe(2)),
      "Step two: compute the bound from the cut: the capacity, and how much demand has to cross. This is the claim that nothing can do better.",
      pause=0.5),
    S(custom("The exam skill: prove it is optimal", p_recipe(3)),
      "Step three: build an explicit flow that reaches the bound, writing the paths and the amounts, and check every edge and every demand. "
      "Why both? The bound alone does not show that the value can be reached. The flow alone does not show that nothing better exists. Together they prove optimality. "
      "Important for the exam: write both parts. A flow without a bound loses most of the points, and so does a bound without a flow.",
      exam="Prove optimal: cut bound + explicit flow"),
    S(bullets("How to choose the cut", [
        "Look for a vertex, or a small set, with big demands but few or thin edges",
        "Check that the commodities really do cross it (one end inside, one outside)",
        "In the exam graphs the cut is often one vertex, or two vertices like {A, D}",
        "If your flow cannot reach the bound, try another cut"]),
      "How do you choose the cut? Look for a vertex, or a small set of vertices, that has a lot of demand but few or thin edges leaving it. "
      "Check that the commodities really cross it. In exam graphs the cut is usually a single vertex, or two vertices. If you cannot build a flow that reaches your bound, try another cut: the bound is only tight for the right one."),
    # ---- worked example 2023A
    S(k33_scene("Worked example: the network (2023A Q3)", style=None, labels=caps_labels(K_EDGES, {}),
                right=[("Complete bipartite graph. S = {A,B,C} on the bottom, T = {D,E,F} on top. Every S node connects to every T node.", INK),
                       ("All capacities are 1.", GREY),
                       ("Edges are undirected: the load is the flow in both directions together.", ORANGE, True),
                       ("Commodities: (A,C,2) and (D,F,2).", CYAN, True),
                       ("Question (a): solve MAX-MCF and prove it is optimal.", PINK, True)], size=34),
      "Let's do it on a real exam. This is 2023 Moed A, question three, with the official solution to compare. The graph is complete bipartite: three nodes A, B, C at the bottom, three nodes D, E, F on top, and every bottom node connects to every top node. "
      "All capacities are one. The load on an edge is the flow in both directions together. There are two commodities: A wants to send two units to C, and D wants to send two units to F. "
      "Part a: solve MAX-MCF, and prove your solution is optimal.",
      exam="2023 Moed A Q3a: MAX-MCF on K(3,3)"),
    S(ex23_cut(),
      "Step one, the cut. Choose U equal to A and D. The edges leaving U are: A to E, A to F, D to B, and D to C. The edge A to D is inside U, so it does not count. That makes four edges of capacity one: the cut has capacity four. "
      "Both commodities cross it: A is in U and C is outside; D is in U and F is outside. So the total traffic that can be delivered is at most four. The bound is four."),
    S(ex23_naive(),
      "Step three, the flow. Can we actually reach four? A natural try: send A's traffic as one unit through E and one through F, and D's as one unit through B and one through C. "
      "But look: A's unit through F travels F to C, and D's unit through C travels C to F. It is the same edge, in opposite directions. The load adds up to two, and the capacity is one. This attempt overloads the edge C-F. "
      "So we need a smarter split, using halves."),
    S(ex23_flow(1),
      "Here is the official solution. A sends one unit along A, E, C. And one half along A, D, C, and one half along A, F, C. That is two units in total."),
    S(ex23_flow(2),
      "Symmetrically, D sends one unit along D, B, F, one half along D, A, F, and one half along D, C, F. Now four edges carry traffic from both: A-D, A-F, D-C and C-F. Each carries one half from A's flow and one half from D's, exactly one. Full, but not over capacity."),
    S(ex23_flow(3),
      "Check every edge: all loads are at most one, and edge B-E is unused. A delivers two, D delivers two. The total is four, equal to the bound. So four is the optimum, and the proof has both halves: the cut bound and the explicit flow. "
      "Important for the exam: this is exactly the format the official solution uses. Write the bound, write the paths with amounts, check the loads.",
      ),
    S(k33_scene("Worked example: max concurrent (2023A)", style=None, labels=caps_labels(K_EDGES, {}),
                right=[("Same graph, capacities 1.", GREY), ("New commodities: (A,C,2) and (D,C,2).", CYAN, True),
                       ("Maximize m, the same fraction of every demand.", PINK, True)], size=35),
      "Now the same graph with a different problem: max concurrent flow, with commodities A to C, two units, and D to C, two units. We want the largest fraction m that every commodity can send. "
      "Notice that both commodities end at the same node, C.",
      ),
    S(ex23_conc(1),
      "The cut is the node C by itself. It has three edges, to D, to E and to F, each of capacity one, so the cut has capacity three. The demand entering C is two plus two, four. "
      "So m times four is at most three, and m is at most three quarters, seventy-five percent. That is the official bound."),
    S(ex23_conc(2),
      "The flow. With m equal to three quarters, each commodity sends one and a half units. The official solution: A sends one unit along A, F, C and one half along A, E, C. D sends one unit on the direct edge D to C and one half along D, B, E, C. "
      "Check the three edges into C: C-F carries one, C-D carries one, and C-E carries one half from A plus one half from D, so one. All full. Three quarters is optimal."),
]
SCENES += pause_question(
    "Commodities (B,A,12) and (B,E,8) must be sent in full. B has three edges, of capacities 2, 1 and 2. What is the best possible congestion?",
    ["At least 2", "At least 4, from the cut {B}", "At least 20", "Exactly 5"], 1,
    "Cut {B}: demand 12 + 8 = 20 must leave through capacity 2 + 1 + 2 = 5, so congestion is at least 20/5 = 4. And a flow whose largest load/capacity is exactly 4 exists.",
    "Your turn, before I show the solution. In 2025 Moed A, the network has capacity two on edges A-D, B-D, B-F and C-E, and capacity one elsewhere. We must send all of B to A, twelve units, and B to E, eight units. B has three edges, of capacity two, one and two. What is the best possible congestion?",
    "The answer is B, four. Take the cut around B alone. Twenty units must leave through edges of total capacity five, so some edge has congestion at least twenty divided by five, four. Next we build a flow that reaches exactly four.", think=6.0)
SCENES += [
    S(ex25_cong(0),
      "This is question three, part A, item one, of 2025 Moed A, with the official solution. Capacity two on the bold edges, one on the others. We minimize congestion, so all demands must be sent in full, and we measure the busiest edge as load divided by capacity.",
      exam="2025 Moed A Q3 A1: min congestion, cut {B}"),
    S(ex25_cong(1),
      "The cut is B alone. Its edges have capacities two, one and two: capacity five. All twenty units leave B. So some edge on the cut has load over capacity of at least twenty over five, which is four. That is the lower bound."),
    S(ex25_cong(2),
      "The flow: for B to A, eight units along B, D, A and four along B, F, A. For B to E, four units directly on edge B-E, and four along B, F, C, E. Now divide each load by its capacity. B-D: eight over two, four. D-A: eight over two, four. B-F: four plus four is eight, over two, four. F-A: four over one, four. F-C: four over one, four. B-E: four over one, four. And C-E: four over two, only two. So the largest ratio is four and none is bigger. Congestion four equals the lower bound, so it is optimal. The official solution gives the same flow."),
    S(ex25_max(0),
      "One more, for practice, from the same exam: part A, item three. The link B-E has failed, and A-E now has capacity two. We want MAX-MCF for commodities B to E, two and a half units, and C to A, two and a half. Pause and find the cut and the flow before I continue.",
      exam="2025 Moed A Q3 A3: MAX-MCF, cut {C,E}", pause=6.0),
    S(ex25_max(1),
      "The cut: U equal to C and E. The edges leaving U are C-D, capacity one, C-F, capacity one, and A-E, capacity two. Total four. B to E ends inside U and C to A starts inside U, so both cross. The total is at most four."),
    S(ex25_max(2),
      "The flow: B sends one unit along B, F, C, E and one unit along B, F, A, E. C sends one along C, E, A and one along C, D, A. Check: B-F carries two, capacity two. C-E carries two, capacity two. A-E carries two, capacity two. The others carry one. Total four, equal to the bound. Optimal."),
    S(bullets_low("Exam checklist: optimum + proof", [
        "1. Name the cut U and list the edges that cross it",
        "2. Add their capacities. Say which commodities cross, and their total demand",
        "3. State the bound (MAX-MCF: total <= cap;  MinCong: >= demand/cap;  concurrent: m <= cap/demand)",
        "4. Write the flow as paths with amounts, for every commodity",
        "5. Check every edge: load = flow in both directions together, compared with capacity",
        "6. Conclude: bound = flow value, so optimal"]),
      "Here is the checklist to copy into your exam. One: name the cut and list the crossing edges. Two: add up their capacities, and state which commodities cross and their total demand. "
      "Three: state the bound, with the right formula for your problem. Four: write the flow as paths with amounts for every commodity. Five: check every edge, remembering that flow in both directions adds up. Six: conclude that the bound equals the flow value, so it is optimal. "
      "If the question says show the flow split, the paths with amounts in step four are exactly that.",
      ),
]

# ---- chapter 8: mix-ups, summary
SCENES += [
    S(bullets("Common mix-ups", [
        "A cut bound alone is NOT a proof; you also need a flow that reaches it",
        "Flow in opposite directions on one edge ADDS (undirected load), it does not cancel",
        "MAX-MCF: demand is a ceiling. MinCong: demand must be sent exactly",
        "MinCong lower bound is a ratio (demand / capacity), not a total",
        "A cut must separate each crossing commodity: source in U, destination in W",
        "Max-flow = min-cut is exact for ONE commodity; for many it is only a bound"]),
      "Common mix-ups. First, a cut bound alone is not a proof; you also need a flow that reaches it. "
      "Second, flow in opposite directions on the same edge adds up, in these exams, it does not cancel. Third, in MAX-MCF the demand is a ceiling, in MinCong it must be sent exactly. "
      "Fourth, the lower bound for congestion is a ratio, demand divided by capacity, and not a plain total. Fifth, make sure your cut separates each commodity's source from its destination. "
      "And sixth, max-flow equals min-cut is exact only for a single commodity; with many commodities the cut is an upper bound that you must still show is reachable.", chapter="Summary"),
    S(bullets("Summary", [
        "Traffic engineering = tuning static link weights at layer 3; congestion control = layer 4, fast",
        "Measure (topology, traffic), model ('what if'), control (tune weights)",
        "Max-flow: legal flow obeys capacity and conservation; max-flow = min-cut",
        "Multicommodity flow: commodities (src, dst, demand); MAX-MCF, min congestion, max concurrent flow",
        "Proof pattern: cut bound + explicit flow, checking every edge",
        "Next: can OSPF/ECMP weights reach the optimum?"]),
      "Let's summarize. Traffic engineering tunes static link weights at layer three, while congestion control works at layer four, much faster. The loop is measure, model, control. "
      "Max-flow: a legal flow obeys capacity and conservation, and the maximum flow equals the minimum cut. "
      "Multicommodity flow: a commodity is a source, a destination and a demand, and the three objectives are MAX-MCF, minimum congestion, and maximum concurrent flow. "
      "The proof pattern is a cut bound plus an explicit flow, checking every edge. And in the next video we ask whether the link weights of OSPF and ECMP can reach these optima."),
    S(bullets("Answer from memory before video 15", [
        "1. State the three steps of an optimality proof, and the cut bound for MAX-MCF and for min congestion.",
        "2. What is the difference between MAX-MCF, MinCong-MCF and max concurrent flow?",
        "3. Why is the load on an undirected edge the sum of both directions?",
        "Then try the questions under this video on the course website."]),
      "Before video fifteen, close your notes and answer these from memory, out loud. One: the three steps of an optimality proof and the cut bounds. Two: the difference between the three objectives. Three: why the load on an undirected edge is the sum of both directions. "
      "Then try the questions on the website. In the next video we meet ECMP, which splits traffic evenly among equally short paths, and we see exactly why it often cannot reach the optimum you learned to compute today. See you there."),
]

QUESTIONS = [
    {"q": "In the 'measure, model, control' loop, what does the 'what if' model do?",
     "options": ["Measures live traffic by sending probes", "Predicts paths and link loads for a proposed set of weights", "Replaces TCP congestion control", "Computes the demand matrix from packet headers"],
     "answer": 1, "explain": "The model takes the measured topology and traffic pattern and answers: if I set these weights, which paths will traffic use and how loaded will each link be?"},
    {"q": "Which statement about the layering of traffic management is correct?",
     "options": ["Traffic engineering is at layer 4 and congestion control at layer 3", "Traffic engineering tunes static link weights at layer 3; congestion control (TCP) works at layer 4 and reacts much faster",
                 "Both are at layer 3", "Both change link weights every few milliseconds"],
     "answer": 1, "explain": "Slide 54: traffic engineering is network layer, within an organization, optimizing STATIC link weights. Congestion control is the transport layer: TCP, UDP."},
    {"q": "A flow sends 3 units into a node (not s or t) from the left. Which is a legal total going out?",
     "options": ["2", "3", "4", "Any amount up to the capacity"],
     "answer": 1, "explain": "Flow conservation: at every node other than s and t, flow in equals flow out."},
    {"q": "A cut of a graph (U contains s, W contains t) has crossing edges with capacities 4, 3 and 2. A flow of value 7 exists. What can you conclude?",
     "options": ["The flow is maximum", "The max flow is at most 9, and the flow is not proven maximum by this cut alone", "The flow is illegal", "The cut is minimum"],
     "answer": 1, "explain": "The cut capacity is 9, only an upper bound. To prove 7 is maximum you would need a cut of capacity 7."},
    {"q": "Which problem requires every commodity to be sent in full, allowing capacities to be exceeded?",
     "options": ["MAX-MCF", "Minimum congestion (MinCong-MCF)", "Max concurrent flow", "Single-source max-flow"],
     "answer": 1, "explain": "In MinCong every demand is satisfied exactly and we minimize the largest load/capacity. In MAX-MCF capacities are strict and demands are ceilings. (Like 2025 Moed A, Q3.)", "exam": True},
    {"q": "Cut U = {B} has capacity 5. Commodities (B,A,12) and (B,E,8) leave B. What lower bound does the cut give on the congestion?",
     "options": ["5", "12", "4", "20"],
     "answer": 2, "explain": "Demand 20 must cross a cut of capacity 5, so some edge has load/capacity of at least 20/5 = 4. (Like 2025 Moed A, Q3 A1.)", "exam": True},
    {"q": "Complete bipartite graph, all capacities 1. Commodities (A,C,2) and (D,F,2). The cut U = {A,D} has crossing edges A-E, A-F, D-B, D-C. What is the MAX-MCF optimum?",
     "options": ["2", "3", "4", "8"],
     "answer": 2, "explain": "The cut gives an upper bound of 4, and an explicit flow of value 4 exists (A and D each use half-splits). (Like 2023 Moed A, Q3a.)", "exam": True},
    {"q": "Same graph, commodities (A,C,2) and (D,C,2). What is the max concurrent flow fraction m?",
     "options": ["1/2", "3/4", "1", "1/4"],
     "answer": 1, "explain": "Cut {C} has capacity 3 (edges to D, E, F), demand into C is 4, so m <= 3/4, and a flow with m = 3/4 exists. (Like 2023 Moed A, Q3 part c.)", "exam": True},
    {"q": "An optimality proof for MAX-MCF should contain:",
     "options": ["Only a feasible flow", "Only a cut", "A cut giving an upper bound and an explicit flow reaching it", "A drawing of the network"],
     "answer": 2, "explain": "Bound + flow together prove optimality. This is the structure of the official solutions.", "exam": True},
    {"q": "On an undirected edge of capacity 1, one commodity sends 1 unit one way and another sends 1 unit the other way. Is this allowed in the exam's model?",
     "options": ["Yes, directions cancel", "Yes, each direction has its own capacity 1", "No, the load is 1 + 1 = 2 > 1", "Only if weights are positive"],
     "answer": 2, "explain": "The exam says the load on an edge is the flow in both directions together. This is exactly why the naive flow in the 2023 example fails.", "exam": True},
    {"q": "Explain the three steps of proving that a multicommodity flow solution is optimal, and say which formula you use for MAX-MCF and for minimum congestion.",
     "open": True,
     "explain": "1) Pick a cut U separating the sources of (some of) the commodities from their destinations; list the crossing edges and add their capacities. 2) Bound: MAX-MCF: total delivered traffic of the crossing commodities <= capacity of the cut. Min congestion: congestion >= (demand crossing the cut) / (capacity of the cut). 3) Give an explicit flow (paths with amounts for every commodity) that reaches the bound, and check each edge's load (both directions added) against its capacity. Bound equals flow value, so the solution is optimal."},
    {"q": "Compare MAX-MCF, minimum congestion and max concurrent flow: what is optimized, and what is fixed?",
     "open": True,
     "explain": "MAX-MCF: maximize the total traffic sent; each commodity sends at most its demand; capacities are strict. Min congestion: all demands sent in full; capacities may be exceeded; minimize the largest load/capacity over edges. Max concurrent flow: every commodity gets the same fraction m of its demand; capacities strict; maximize m."},
]

EXAM_FOCUS = [
    "Prove optimality with a CUT BOUND plus an EXPLICIT FEASIBLE FLOW (paths and amounts, every edge checked). Both halves earn points.",
    "Know the three problems and their cut bounds: MAX-MCF (total <= cut capacity), MinCong (congestion >= crossing demand / cut capacity), max concurrent (m <= cut capacity / crossing demand).",
    "Load on an undirected edge = flow in BOTH directions added. Demands: ceiling in MAX-MCF, exact in MinCong.",
    "Typical graphs: small complete bipartite graphs, capacities 1 or 2, two commodities; the cut is one vertex or two vertices.",
]

EXAM_PRACTICE = [
    "2023 Moed A, Question 3 (Traffic Engineering, 25 pts) parts a and c (MAX-MCF and max concurrent flow on K(3,3)) (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf, pages 8-9.",
    "2025 Moed A, Question 3 Part A items 1 and 3 (min congestion with cut {B}; MAX-MCF with cut {C,E}) (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf, pages 9-10.",
    "Also the same pattern in 2017, 2018, 2019 Moed B and 2020 Moed B Question 3 (exam folder; no official solutions in the folder): use the checklist and compare with your own proof.",
]

CHEATSHEET = [
    "Traffic engineering (L3): tune STATIC link weights, slowly. Congestion control (L4, TCP): fast. Loop: measure (topology, traffic) - model ('what if') - control.",
    "Flow rules: capacity (flow <= c on every edge) and conservation (in = out at every node except s and t). Value = flow out of s.",
    "Cut (U, W): s in U, t in W. Capacity of the cut = sum of capacities of crossing edges. Max-flow = min-cut (single commodity, exact).",
    "Commodity = (source, destination, demand). Demand matrix D = {d_ij}.",
    "MAX-MCF: maximize total sent, each commodity at most its demand, capacities strict. Cut bound: total <= capacity of cut.",
    "MinCong: all demands sent exactly; minimize max over edges of load / capacity. Cut bound: congestion >= crossing demand / cut capacity.",
    "Max concurrent flow: maximize m, every commodity gets m x its demand. Cut bound: m <= cut capacity / crossing demand.",
    "Undirected edge: load = flow in both directions added. Opposite flows do not cancel.",
    "Optimality proof = cut bound + explicit flow (paths with amounts) that reaches it. Check every edge.",
    "2023A: K(3,3), (A,C,2),(D,F,2): cut {A,D} = 4, optimum 4. (A,C,2),(D,C,2): cut {C} = 3, m = 3/4. 2025A: cut {B}: 20/5 = 4.",
]
