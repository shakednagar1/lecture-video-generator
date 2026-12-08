from engine import *
import math

L5 = "lectures/5 topologies + intradomain routing.pptx.pdf"

VIDEO = {
    "id": "v12-network-shapes-topologies",
    "number": 12,
    "lecture": 5,
    "lecture_title": "Topologies + intradomain routing",
    "title": "Network shapes (topologies)",
    "subtitle": "How machines can be wired together, and three numbers that tell you how good a shape is",
    "source": "Lecture 5, slides 3-16",
    "recitation": None,
}

# ---------------- helpers ----------------
def tag(d, x, y, text, size=28, color=INK, fill=BG, outline=None, pad=8):
    f = font(size, True)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - w / 2 - pad, y - size * 0.7 - pad / 2, x + w / 2 + pad, y + size * 0.7 + pad / 2], radius=10, fill=fill, outline=outline)
    d.text((x - w / 2, y - size * 0.65), text, font=f, fill=color)

def edges_draw(d, pos, edges, color=DIM, width=4, hl=(), hlcolor=ORANGE, hlwidth=9):
    hl = set(frozenset(e) for e in hl)
    for a, b in edges:
        if frozenset((a, b)) in hl:
            continue
        d.line([pos[a], pos[b]], fill=color, width=width)
    for a, b in edges:
        if frozenset((a, b)) in hl:
            d.line([pos[a], pos[b]], fill=hlcolor, width=hlwidth)

def nodes_draw(d, pos, r=30, fill=CARD, outline=PURPLE, labels=True, size=28, colors=None, text=None):
    for k, c in pos.items():
        col = (colors or {}).get(k)
        circle(d, c, r, fill=(col[0] if col else fill), outline=(col[1] if col else outline), width=4)
        if labels:
            center_text(d, c[0], c[1], (text or {}).get(k, str(k)), size, INK, True)

# ---------------- diagrams ----------------
def p_recap(step):
    def p(d, im):
        R = {"R1": (420, 330), "R2": (220, 700), "R3": (620, 700)}
        lans = {"R1": ((300, 190, 540, 250), "LAN 223.1.1.x"), "R2": ((70, 840, 330, 900), "LAN 223.1.2.x"), "R3": ((520, 840, 780, 900), "LAN 223.1.3.x")}
        for a, b, lab, off in [("R1", "R2", "subnet 223.1.9.x", (-160, 0)), ("R1", "R3", "subnet 223.1.7.x", (170, 0)), ("R2", "R3", "subnet 223.1.8.x", (0, 36))]:
            d.line([R[a], R[b]], fill=CYAN, width=8)
            mx, my = (R[a][0] + R[b][0]) / 2 + off[0], (R[a][1] + R[b][1]) / 2 + off[1]
            tag(d, mx, my, lab, 26, CYAN)
        for k, c in R.items():
            box(d, (c[0] - 60, c[1] - 40, c[0] + 60, c[1] + 40), k, fill=PALE_PU, outline=PURPLE, size=34, color=PURPLE, bold=True)
        for k, (bx, lab) in lans.items():
            c = R[k]
            yy = bx[1] if k == "R1" else bx[1]
            d.line([(c[0], c[1] + (-40 if k == "R1" else 40)), ((bx[0] + bx[2]) / 2, bx[3] if k == "R1" else bx[1])], fill=DIM, width=5)
            box(d, bx, lab, fill=CARD, outline=DIM, size=26)
        text_block(d, (100, 140), "Each link between two routers is itself a subnet.", 32, GREY, maxw=1000)
        if step >= 1:
            box(d, (1000, 190, 1820, 270), "Forget the details: it is a graph", fill=PALE_OR, outline=ORANGE, size=36, bold=True)
            G = {"R1": (1410, 400), "R2": (1160, 800), "R3": (1660, 800)}
            edges_draw(d, G, [("R1", "R2"), ("R1", "R3"), ("R2", "R3")], CYAN, 8)
            nodes_draw(d, G, 46, PALE_PU, PURPLE, True, 32)
            text_block(d, (1000, 900), "Nodes = routers, edges = links", 34, INK, maxw=800)
    return p

SAMPLE = {"A": (520, 560), "B": (520, 800), "C": (800, 680), "D": (1100, 680), "E": (1380, 560), "F": (1380, 800)}
SEDGES = [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"), ("D", "E"), ("D", "F")]

def p_topo_routing(step):
    def p(d, im):
        pos = {"1": (260, 400), "2": (260, 800), "3": (700, 300), "4": (700, 560), "5": (700, 860), "6": (1100, 560)}
        ed = [("1", "3"), ("1", "4"), ("2", "4"), ("2", "5"), ("3", "4"), ("4", "5"), ("3", "6"), ("4", "6"), ("5", "6")]
        text_block(d, (1300, 380), "Topology", 46, PURPLE, True)
        text_block(d, (1300, 440), "= which links exist.\nA fixed property of the wiring.", 34, INK, maxw=520)
        if step >= 1:
            text_block(d, (1300, 600), "Routing", 46, CYAN, True)
            text_block(d, (1300, 660), "= which of those links the data is allowed to use.", 34, INK, maxw=520)
        hl = [("1", "4"), ("4", "6")] if step >= 1 else []
        edges_draw(d, pos, ed, DIM, 5, hl, CYAN, 12)
        nodes_draw(d, pos, 32)
        if step >= 1:
            text_block(d, (140, 920), "Same wiring, but traffic from 1 to 6 follows one chosen path.", 34, GREY, maxw=1100)
    return p

def p_metrics(step):
    """step 0 degree, 1 diameter, 2 bisection"""
    def p(d, im):
        hl, colors = [], {}
        if step == 1:
            hl = [("E", "D"), ("D", "C"), ("C", "A")]
            colors = {"E": (PALE_OR, ORANGE), "A": (PALE_OR, ORANGE)}
        if step == 2:
            for k in "ABC": colors[k] = (PALE_TE, TEAL)
            for k in "DEF": colors[k] = (PALE_RE, RED)
            hl = [("C", "D")]
        edges_draw(d, SAMPLE, SEDGES, DIM, 5, hl, ORANGE if step == 1 else RED, 12)
        nodes_draw(d, SAMPLE, 34, CARD, PURPLE, True, 30, colors)
        if step == 0:
            for k, deg in {"A": 2, "B": 2, "C": 3, "D": 3, "E": 1, "F": 1}.items():
                x, y = SAMPLE[k]
                tag(d, x, y - 64, f"degree {deg}", 26, TEAL)
            box(d, (120, 150, 1800, 250), "Nodal degree = number of links at a node. Here the busiest nodes (C and D) have degree 3.", fill=PALE_TE, outline=TEAL, size=34)
        if step == 1:
            box(d, (120, 150, 1800, 250), "Diameter = the longest of all shortest paths. E to A: E-D, D-C, C-A = 3 hops.", fill=PALE_OR, outline=ORANGE, size=34)
            text_block(d, (120, 900), "Check the other far pairs (E to B, F to A, F to B): also 3. Nothing is farther. Diameter = 3.", 34, GREY, maxw=1600)
        if step == 2:
            box(d, (120, 150, 1800, 250), "Bisection: split into two equal halves, count the links that cross. Here ABC against DEF: 1 link.", fill=PALE_RE, outline=RED, size=34)
            d.line([(950, 400), (950, 860)], fill=RED, width=5)
            tag(d, 950, 420, "cut", 30, RED)
            text_block(d, (120, 900), "No other equal split cuts fewer than 1 link, so the bisection bandwidth is 1 link.", 34, GREY, maxw=1600)
    return p

def p_want(d, im):
    cards = [("Diameter", "LOW", "short worst-case path = low delay", TEAL),
             ("Nodal degree", "LOW", "few ports per router = cheap and simple", TEAL),
             ("Bisection bandwidth", "HIGH", "no thin bottleneck between two halves", ORANGE)]
    for i, (n, v, why, c) in enumerate(cards):
        x0 = 100 + i * 590
        box(d, (x0, 280, x0 + 540, 760), "", fill=CARD, outline=c, width=4)
        center_text(d, x0 + 270, 350, n, 40, INK, True, maxw=500)
        center_text(d, x0 + 270, 500, v, 100, c, True)
        center_text(d, x0 + 270, 660, why, 30, GREY, maxw=480)
    text_block(d, (100, 840), "The slide only asks the questions. These are the standard answers, not written on the slide.", 32, ORANGE, maxw=1700)

def p_bisect_idea(step):
    def p(d, im):
        # many nodes in a bag, cut into two halves, crossing links counted
        L = {i: (380, 300 + i * 130) for i in range(5)}
        R = {i: (1540, 300 + i * 130) for i in range(5)}
        cross = [(0, 1), (0, 3), (1, 4), (2, 0), (3, 2), (4, 3), (1, 2)]
        for a, b in cross:
            d.line([L[a], R[b]], fill=(RED if step >= 1 else DIM), width=(5 if step >= 1 else 3))
        for i in range(5):
            circle(d, L[i], 30, PALE_TE if step >= 1 else CARD, TEAL if step >= 1 else PURPLE, 4)
            circle(d, R[i], 30, PALE_OR if step >= 1 else CARD, ORANGE if step >= 1 else PURPLE, 4)
        center_text(d, 380, 220, "half 1: n/2 nodes" if step >= 1 else "", 34, TEAL, True)
        center_text(d, 1540, 220, "half 2: n/2 nodes" if step >= 1 else "", 34, ORANGE, True)
        if step >= 1:
            box(d, (300, 880, 1620, 990), "The links running between the two halves are the crossing links. We count them.", fill=PALE_RE, outline=RED, size=34, bold=True)
        if step == 0:
            text_block(d, (300, 880), "Take a network and split its nodes into two groups of equal size.", 38, INK, maxw=1400)
        if step >= 2:
            box(d, (300, 880, 1620, 990), "Bisection bandwidth = the SMALLEST count, over every way of splitting into equal halves", fill=PALE_PU, outline=PURPLE, size=34, bold=True)
    return p

def clique_pos():
    cx, cy, r = 520, 560, 230
    P = {}
    for k in range(8):
        a = math.radians(-22.5 + 45 * k) if False else math.radians(22.5 + 45 * k)
        P[f"c{k}"] = (cx + r * math.cos(a), cy - r * math.sin(a))
    return P

def p_clique(step):
    def p(d, im):
        P = clique_pos()
        names = list(P)
        for i in range(8):
            for j in range(i + 1, 8):
                d.line([P[names[i]], P[names[j]]], fill=(60, 74, 100), width=2)
        H = {"hub": (1020, 480), "l1": (1250, 340), "l2": (1300, 500), "l3": (1250, 660)}
        bridge_from = "c7"  # angle 22.5 + 45*7 = 337.5 deg -> lower right; use c0 for upper right
        bridge_from = "c0"
        d.line([P[bridge_from], H["hub"]], fill=ORANGE, width=8)
        for l in ("l1", "l2", "l3"):
            d.line([H["hub"], H[l]], fill=(60, 74, 100), width=4)
        for k, c in P.items():
            circle(d, c, 22, CARD, PURPLE, 3)
        for k, c in H.items():
            circle(d, c, 26, PALE_TE if step >= 2 else CARD, TEAL if step >= 2 else PURPLE, 4)
        center_text(d, 520, 850, "8 nodes, all joined to each other (28 links)", 28, GREY)
        center_text(d, 1200, 760, "4 nodes: a hub and 3 leaves", 28, GREY)
        text_block(d, (100, 140), "A network with a hidden weak spot: one single link joins the two groups.", 34, GREY, maxw=1700)
        if step == 1:
            d.line([(640, 300), (640, 870)], fill=RED, width=5)
            for y in range(300, 870, 40):
                d.line([(640, y), (640, y + 20)], fill=BG, width=7)
            box(d, (100, 890, 1820, 1000), "Balanced cut (6 against 6): cuts the clique and costs 12 links. Bisection bandwidth = 12. Sounds healthy!", fill=PALE_RE, outline=RED, size=32)
        if step >= 2:
            d.ellipse([1140, 270, 1370, 740], outline=TEAL, width=5)
            tag(d, 1255, 250, "S = the small group", 30, TEAL)
            box(d, (100, 890, 1820, 1000), "But cut only S off: 1 link crosses, and S has 4 nodes. 1 divided by 4 = 0.25. Terrible!", fill=PALE_OR, outline=ORANGE, size=32)
    return p

def p_expansion(d, im):
    box(d, (140, 170, 1780, 330), "", fill=PALE_PU, outline=PURPLE)
    text_block(d, (200, 190), "edge expansion  =  the minimum, over every set S of nodes with 0 < |S| at most n/2, of", 36, INK, maxw=1500)
    center_text(d, 960, 285, "EdgesBetween( S , everything else )   divided by   |S|", 42, PURPLE, True)
    items = [("S", "any group of nodes, at most half of all nodes", PURPLE),
             ("EdgesBetween", "number of links with one end in S and the other end outside S", RED),
             ("|S|", "how many nodes are in S: we divide, so a big S is not unfairly penalised", TEAL),
             ("min", "we take the WORST group: the weakest bottleneck anywhere", ORANGE)]
    y = 390
    for k, v, c in items:
        box(d, (140, y, 400, y + 90), k, fill=CARD, outline=c, size=34, color=c, bold=True)
        text_block(d, (430, y + 14), v, 34, INK, maxw=1330)
        y += 110
    box(d, (140, 840, 1780, 990), "Expander = a graph with HIGH edge expansion. A random d-regular graph (every node has exactly d links) has edge expansion about d divided by 2 with high probability: the best possible.", fill=PALE_TE, outline=TEAL, size=32)

def p_explicit(d, im):
    # left: grid with coordinates ; right: irregular
    g = {}
    for i in range(3):
        for j in range(3):
            g[(i, j)] = (260 + 220 * i, 330 + 190 * j)
    for (i, j), p0 in g.items():
        if i < 2: d.line([p0, g[(i + 1, j)]], fill=DIM, width=5)
        if j < 2: d.line([p0, g[(i, j + 1)]], fill=DIM, width=5)
    for (i, j), p0 in g.items():
        circle(d, p0, 36, CARD, PURPLE, 4)
        center_text(d, p0[0], p0[1], f"{i},{j}", 26, INK, True)
    text_block(d, (140, 160), "Explicit: a pattern", 44, PURPLE, True)
    text_block(d, (140, 880), "Nodes have coordinates. A packet to (2,1) can be steered by the coordinates alone.", 30, INK, maxw=800)
    R = {"a": (1180, 360), "b": (1500, 300), "c": (1750, 420), "d": (1300, 560), "e": (1600, 620), "f": (1220, 790), "g": (1700, 830)}
    ed = [("a", "b"), ("b", "c"), ("a", "d"), ("b", "d"), ("d", "e"), ("c", "e"), ("d", "f"), ("e", "g"), ("f", "g")]
    edges_draw(d, R, ed, DIM, 5)
    nodes_draw(d, R, 36, CARD, ORANGE, True, 28)
    text_block(d, (1080, 160), "Non-explicit: arbitrary", 44, ORANGE, True)
    text_block(d, (1080, 880), "No coordinates. Add a link wherever you like. Routing = shortest paths.", 30, INK, maxw=760)

def p_array_ring(step):
    def p(d, im):
        N = 8
        A = {i: (260 + i * 200, 380) for i in range(N)}
        edges_draw(d, A, [(i, i + 1) for i in range(N - 1)], DIM, 6, hl=[(i, i + 1) for i in range(N - 1)] if step == 1 else [], hlcolor=ORANGE)
        nodes_draw(d, A, 30)
        text_block(d, (100, 150), "Linear array", 40, PURPLE, True)
        cx, cy, r = 960, 760, 190
        Rg = {i: (cx + r * math.cos(math.radians(-90 + 360 * i / N)), cy + r * math.sin(math.radians(-90 + 360 * i / N))) for i in range(N)}
        hlr = []
        if step == 1: hlr = [(0, 1), (1, 2), (2, 3), (3, 4)]
        edges_draw(d, Rg, [(i, (i + 1) % N) for i in range(N)], DIM, 6, hlr, ORANGE)
        nodes_draw(d, Rg, 28)
        text_block(d, (100, 530), "Ring", 40, PURPLE, True)
        if step == 1:
            tag(d, 760, 300, "node 0 to node 7: 7 hops", 34, ORANGE)
            tag(d, 1500, 560, "node 0 to node 4: 4 hops", 34, ORANGE)
        if step == 2:
            d.line([(760, 330), (760, 430)], fill=RED, width=6)
            tag(d, 760, 470, "cut 1 link", 30, RED)
            for xy in [(960, 570), (960, 950)]:
                pass
            d.line([(790, 790), (1130, 790)], fill=RED, width=4)
            for k in range(0, 340, 40):
                d.line([(790 + k, 790), (790 + k + 20, 790)], fill=BG, width=7)
            tag(d, 1450, 700, "cut 2 links", 30, RED)
            text_block(d, (1250, 780), "Cut the ring in two places: any half and half split cuts 2 links.", 30, GREY, maxw=560)
    return p

def p_table(rows_shown, hl=None):
    rows = [("Linear array", "2 (ends: 1)", "N - 1", "1"),
            ("Ring", "2", "N divided by 2 (rounded down)", "2"),
            ("Hypercube (N = 2^n)", "n", "n", "N divided by 2"),
            ("Tree (binary)", "fixed (3)", "about 2 log N", "1, i.e. O(1)")]
    ex = ["N=16: 15", "N=16: 8", "N=16 (n=4): 4, 4, 8", "16 leaves: 8"]
    def p(d, im):
        cols = [100, 520, 840, 1300]
        heads = ["Shape", "Nodal degree", "Diameter", "Bisection bandwidth"]
        for x, h in zip(cols, heads):
            d.text((x, 170), h, font=font(36, True), fill=PURPLE)
        y = 250
        for i, r in enumerate(rows[:rows_shown]):
            on = (hl == i)
            box(d, (80, y, 1840, y + 130), "", fill=(PALE_PU if on else CARD), outline=(PURPLE if on else DIM), width=(4 if on else 2))
            for x, t in zip(cols, r):
                text_block(d, (x, y + 20), t, 34, INK, bold=(x == cols[0]), maxw=(cols[cols.index(x) + 1] - x - 20) if x != cols[-1] else 520)
            y += 150
        text_block(d, (100, 900), "These formulas are standard results. The slides leave them as questions, so they are NOT from the slides.", 30, ORANGE, maxw=1700)
    return p

def cube_pos():
    P = {}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                P[f"{a}{b}{c}"] = (560 + 360 * a + 230 * c, 800 - 330 * b - 160 * c)
    return P

def p_cube(step):
    """0: 0D-2D growth, 1: 3-cube with labels, 2: diameter, 3: bisection"""
    def p(d, im):
        if step == 0:
            xs = [300, 800, 1400]
            # 0-D
            circle(d, (200, 560), 24, CARD, PURPLE, 4); center_text(d, 200, 460, "0-D\n1 node", 30, GREY)
            # 1-D
            circle(d, (520, 560), 24, CARD, PURPLE, 4); circle(d, (720, 560), 24, CARD, PURPLE, 4)
            d.line([(520, 560), (720, 560)], fill=PURPLE, width=6)
            center_text(d, 620, 460, "1-D\n2 nodes", 30, GREY)
            center_text(d, 520, 620, "0", 28, INK, True); center_text(d, 720, 620, "1", 28, INK, True)
            # 2-D
            sq = {"00": (1000, 700), "10": (1200, 700), "01": (1000, 520), "11": (1200, 520)}
            for a, b in [("00", "10"), ("00", "01"), ("10", "11"), ("01", "11")]:
                d.line([sq[a], sq[b]], fill=PURPLE, width=6)
            for k, c in sq.items():
                circle(d, c, 24, CARD, PURPLE, 4)
                center_text(d, c[0] + (-46 if k[0] == "0" else 46), c[1], k, 26, INK, True)
            center_text(d, 1100, 450, "2-D\n4 nodes", 30, GREY)
            text_block(d, (100, 840), "Each step up: take two copies of the previous cube and join matching corners.", 36, INK, maxw=1700)
            # 3-D hint
            text_block(d, (1450, 560), "3-D: 8 nodes\n4-D: 16 nodes\n5-D: 32 nodes", 32, GREY, maxw=400)
            return
        P = cube_pos()
        names = list(P)
        hl = []
        if step == 2:
            path = ["000", "100", "110", "111"]
            hl = list(zip(path, path[1:]))
        cutedges = []
        if step == 3:
            cutedges = [(n, "1" + n[1:]) for n in names if n[0] == "0"]
        E = [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if sum(x != y for x, y in zip(a, b)) == 1]
        for a, b in E:
            if (a, b) in cutedges or (b, a) in cutedges:
                d.line([P[a], P[b]], fill=RED, width=10)
            elif (a, b) in hl or (b, a) in hl:
                d.line([P[a], P[b]], fill=ORANGE, width=10)
            else:
                d.line([P[a], P[b]], fill=(90, 104, 130), width=4)
        for k, c in P.items():
            col = (CARD, PURPLE)
            if step == 3: col = (PALE_TE, TEAL) if k[0] == "0" else (PALE_OR, ORANGE)
            if step == 2 and k in ("000", "111"): col = (PALE_OR, ORANGE)
            circle(d, c, 36, col[0], col[1], 4)
            center_text(d, c[0], c[1], k, 26, INK, True)
        if step == 1:
            box(d, (1240, 330, 1850, 620), "Name each node by n bits. Two nodes are linked when their names differ in exactly ONE bit (Hamming distance 1).", fill=PALE_PU, outline=PURPLE, size=28)
            box(d, (100, 900, 900, 990), "3 bits, so N = 2^3 = 8 nodes, each with 3 links", fill=CARD, outline=DIM, size=32)
        if step == 2:
            box(d, (1240, 330, 1850, 620), "000 to 111 differ in all 3 bits, so fix one bit per hop: 3 hops. No pair is farther. Diameter = 3 = n.", fill=PALE_OR, outline=ORANGE, size=28)
        if step == 3:
            box(d, (1240, 330, 1850, 620), "Cut on the first bit: nodes 0xx on one side, 1xx on the other. Each of the 4 nodes in 0xx has exactly 1 link across: 4 = N divided by 2.", fill=PALE_RE, outline=RED, size=28)
    return p

def p_tree(step):
    def p(d, im):
        levels = 5
        pos = {}
        for lv in range(levels):
            cnt = 2 ** lv
            for i in range(cnt):
                pos[(lv, i)] = (160 + (i + 0.5) * (1600 / cnt), 220 + lv * 150)
        E = [((lv, i), (lv + 1, 2 * i + j)) for lv in range(levels - 1) for i in range(2 ** lv) for j in (0, 1)]
        hl, cut = [], []
        if step == 1:
            hl = [((3, 2), (4, 4)), ((2, 1), (3, 2)), ((1, 0), (2, 1)), ((0, 0), (1, 0)), ((0, 0), (1, 1)), ((1, 1), (2, 3)), ((2, 3), (3, 6)), ((3, 6), (4, 13))]
        if step == 2:
            cut = [((0, 0), (1, 1))]
        for a, b in E:
            k = (a, b)
            if k in cut: d.line([pos[a], pos[b]], fill=RED, width=12)
            elif k in hl: d.line([pos[a], pos[b]], fill=ORANGE, width=10)
            else: d.line([pos[a], pos[b]], fill=DIM, width=4)
        for k, c in pos.items():
            leaf = k[0] == levels - 1
            if leaf:
                d.ellipse([c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16], fill=(90, 104, 130), outline=PURPLE, width=2)
            else:
                d.rectangle([c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16], fill=CARD, outline=PURPLE, width=3)
        if step == 1:
            box(d, (120, 880, 1800, 990), "Leaf 5 to leaf 14: up 4 hops to the common ancestor (here the root), then down 4. 8 hops = 2 log N.", fill=PALE_OR, outline=ORANGE, size=32)
        if step == 2:
            tag(d, 1480, 230, "cut ONE link", 32, RED)
            box(d, (120, 880, 1800, 990), "Cut the root's link to its right child: the two halves are split, only 1 link crossed. Bisection bandwidth = 1.", fill=PALE_RE, outline=RED, size=32)
        if step == 0:
            text_block(d, (120, 880), "Leaves (circles) are the machines. Squares are switches. Every switch has the same small number of links.", 32, INK, maxw=1700)
    return p

def p_bipartite(d, im):
    N = 4
    L = {i: (500, 330 + i * 150) for i in range(N)}
    R = {i: (1420, 330 + i * 150) for i in range(N)}
    for i in range(N):
        for j in range(N):
            d.line([L[i], R[j]], fill=(70, 84, 112), width=3)
    for i in range(N):
        circle(d, L[i], 28, CARD, PURPLE, 4); circle(d, R[i], 28, CARD, ORANGE, 4)
    text_block(d, (350, 160), "N nodes on the left", 32, PURPLE, True)
    text_block(d, (1300, 160), "N nodes on the right", 32, ORANGE, True)
    box(d, (120, 880, 1800, 990), "Every left node linked to every right node, capacity 1 each: N times N links in total. Picture N = 4.", fill=CARD, outline=DIM, size=32)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is lecture five, video twelve: network shapes. "
      "Imagine you have to wire a thousand machines together. You can connect them in a line, in a circle, in a tree, or at random. Does the shape matter? It matters a lot, and this video gives you three numbers to judge any shape.",
      chapter="Welcome", pause=1.0),
    S(custom("Where we are", p_recap(0)),
      "Where are we in our running story? Your laptop's data has left your home and is now travelling through the network layer, the layer of IP addresses and routers. "
      "In the earlier videos you learned how a host gets an IP address and what a subnet is. Now we zoom out to look at a whole network of routers: what shape is it, and how does data find its way across it? "
      "This video is about the shape. The next video is about choosing paths."),
    # ---- What you need first
    S(custom("What you need first: IP subnets", p_recap(0)),
      "Two ideas from earlier. First, a subnet is a group of IP addresses that share a prefix and can talk directly, like all the addresses that begin two two three dot one dot one. A router is a machine with a foot in several subnets, and it passes data from one to another. "
      "Second, look at this figure from the slides. Three routers sit in a triangle, and each has a local network of hosts. The links between the routers are subnets too: one for each pair of routers.",
      chapter="What you need first"),
    S(slide_image(L5, 3, "The original figure: three routers joined in a triangle, each with its own LAN.", "Slide 3: Interconnecting IP subnets"),
      "Here is the original slide. Notice the blue highlights: the three local networks, and also the three links between the routers. Each of those is its own subnet, with its own prefix. Two two three dot one dot nine, two two three dot one dot seven, and two two three dot one dot eight."),
    S(custom("From routers to a graph", p_recap(1)),
      "For the rest of this lecture we forget the addresses and the hosts. We keep only the routers and the links between them, and we draw them as a graph. A graph is just dots, called nodes, and lines between them, called edges or links. "
      "Routers are the nodes. Links are the edges. A network of routers is a graph, and everything in this video is about the shape of that graph."),
    # ---- Two key characteristics
    S(custom("Two key characteristics of a network", p_topo_routing(0)),
      "The slides say that a network has two key characteristics. The first is its topology. Topology means the physical interconnection structure: how the components are connected. "
      "Think of a road map of a city. The map shows which roads exist. That is topology. It is fixed by whoever built the roads.",
      chapter="Topology vs routing"),
    S(custom("Two key characteristics of a network", p_topo_routing(1)),
      "The second characteristic is the routing algorithm. Routing restricts the set of paths that data can follow. Back to the city: the roads exist, but a rule says which of them a given truck must use, like a navigation app choosing one route. "
      "Same roads, different rules, different traffic. Topology is about wiring. Routing is about which wires get used. This video covers topology. The next one covers routing."),
    # ---- Measuring
    S(bullets("Topology: three properties to judge it", [
        "Diameter: the maximum distance between any two nodes, counted in hops (links)",
        "Nodal degree: how many links connect to a node",
        "Bisection bandwidth: the lowest bandwidth between half of the nodes and the other half, over all such splits"],
        upto=None),
      "Slide five lists the important properties of a topology. There are three. Diameter, nodal degree, and bisection bandwidth. "
      "In a moment we will take them one at a time with a small example. And the slide asks three questions: should a good topology have a small diameter? A small nodal degree? A large bisection bandwidth? The slide does not answer them, so we will.",
      chapter="Measuring a topology"),
    S(custom("Nodal degree", p_metrics(0)),
      "Take this small network of six nodes. Nodal degree is the number of links that touch a node. It is like the number of doors in a room. Node A has two links, so its degree is two. Node E has one. Nodes C and D are the busiest, with three. "
      "Why do we care? Every link needs a port, a physical socket, on the router. A router with many ports is expensive. So a small degree means cheap and simple nodes. When people quote one number for the degree of a whole topology, they usually mean the largest degree of any node."),
    S(custom("Diameter", p_metrics(1)),
      "Diameter is the longest distance you can be forced to travel. For every pair of nodes, find the shortest path and count its hops. The diameter is the biggest of those numbers. "
      "Here E to A goes E to D, D to C, C to A. That is three hops. It is like asking: in the worst case, how many flights do I need to connect between two cities? Every hop adds delay, so a small diameter means fast worst-case delivery."),
    S(custom("Bisection bandwidth: the idea", p_bisect_idea(0)),
      "The third property is the trickiest. Imagine cutting the network into two halves with the same number of nodes. "
      "Now ask: how much traffic can flow between the halves? If the halves are poorly connected, the network has a bottleneck. Think of a city split by a river with only one bridge. No matter how good the roads on each side are, everything crosses on that one bridge."),
    S(custom("Bisection bandwidth: the idea", p_bisect_idea(1)),
      "Formally: split the n nodes into two halves of n over two nodes each. The links running between the halves are the crossing links, and their total bandwidth is the bandwidth of that split.",
      ),
    S(custom("Bisection bandwidth: the definition", p_bisect_idea(2)),
      "But there are very many ways to split into halves, and some cut many links while others cut few. The bisection bandwidth is the lowest value, over all balanced splits. We take the worst case: the weakest way to cut the network. "
      "Important for the exam: you will be asked to compute it, so remember the recipe. Try every equal split, count the crossing links, and take the minimum. If all links have the same capacity, you can simply count links.",
      exam="Compute it: smallest cut into two equal halves"),
    S(slide_image(L5, 6, "A graph of n nodes. How good is this network?", "Slides 6-8: how good is this network?"),
      "The slides show a graph with n nodes drawn as two columns, and ask how good the network is. The next two slides answer with bisection bandwidth."),
    S(slide_image(L5, 7, "Left half blue, right half green: the orange links cross the cut.", "Slide 7: one balanced split"),
      "Here the left column is one half, in blue, and the right column is the other half, in green. Each half has n over two nodes. The orange links cross between the halves. Counting them gives the bandwidth of this split."),
    S(slide_image(L5, 8, "A different split: top half against bottom half. Different links cross.", "Slide 8: another balanced split"),
      "Here is a different split: the top nodes against the bottom nodes. Different links are cut, and probably a different number. That is why the definition takes the minimum over all of them."),
    S(custom("Our small example", p_metrics(2)),
      "Back to our six-node example. Split it into A, B, C against D, E, F. Only one link, C to D, crosses. Every other equal split cuts at least as many, so the bisection bandwidth is one link. This network is a barbell: two groups and one thin handle. It has a bottleneck, and the bisection bandwidth spots it."),
]
SCENES += pause_question(
    "In our six-node example, which single failure splits the network into two disconnected parts?",
    ["Link A-B", "Link C-D", "Link D-E", "Link A-C"], 1,
    "C-D is the only link crossing the cut that separates ABC from DEF. Its bisection bandwidth is 1.",
    "Quick check. In our six node example, which single link failure would split the network into two disconnected pieces? A to B, C to D, D to E, or A to C?",
    "The answer is B, the link from C to D. It is the only link crossing the cut between A, B, C and D, E, F. That is exactly what a bisection bandwidth of one is telling us: one link holds the two halves together.")
SCENES += [
    S(custom("What do we want from a good topology?", p_want),
      "So what values do we want? The slide leaves these as questions; here are the standard answers, flagged as not written on the slide. "
      "Small diameter, because short worst-case paths mean low delay. Small nodal degree, because each node then needs few ports and stays cheap. And large bisection bandwidth, because there is then no thin bottleneck between any two halves. "
      "Important for the exam: a past exam asks you to name three topology properties, say whether we want them high or low, and explain why. These are the answers.",
      exam="2019 Moed B: 3 properties, high or low, why"),
    S(bullets("What we want from a topology (standard answers)", [
        "Diameter: LOW. Short worst-case path means low delay",
        "Nodal degree: LOW. Fewer ports per router: cheap, simple, easy to wire",
        "Bisection bandwidth: HIGH. No thin bottleneck between any two halves",
        "These pull against each other: a full mesh has diameter 1 but degree N-1",
        "Not on the slides: this table is the standard textbook answer"], upto=None),
      "Notice they pull against each other. Connect every node to every node, a full mesh, and the diameter is one hop and the bisection bandwidth is huge. But the degree is N minus one, which is impossible to build for a big network. "
      "Good topologies compromise: small degree and diameter, with decent bisection bandwidth. We will see how the classic shapes score.", ),
    # ---- Why bisection isn't enough
    S(custom("Is bisection bandwidth enough?", p_clique(0)),
      "Slide nine asks: is bisection bandwidth a good enough measure? Look at this network. Two thirds of the nodes form a clique, which means everyone is connected to everyone. "
      "The other third, a hub and its leaves, hangs off the clique by a single link. Obviously there is a weak spot: that one link.",
      chapter="Why bisection alone fails"),
    S(custom("Is bisection bandwidth enough?", p_clique(1)),
      "Now compute bisection bandwidth. The halves must be equal, so we must cut the clique in two. In our small version, with 12 nodes, a split of six against six has to cut through the clique, and that cuts 12 links. This is my own small count; the slide shows only the picture. "
      "Twelve crossing links looks healthy. The bisection bandwidth completely hides the weak link, because it forces us to compare equal halves."),
    S(custom("Is bisection bandwidth enough?", p_clique(2)),
      "The slide's answer is to look at all groups, not only equal halves. Take just the small group S. One link leaves it, and S has four nodes. One link per four nodes is a ratio of one quarter. That is tiny, so the ratio exposes the weak spot immediately."),
    S(custom("Expansion of a graph", p_expansion),
      "That ratio is the idea behind edge expansion, slides ten and eleven. Look at every possible group S with at most half the nodes. For each one, count the edges between S and the rest, and divide by the size of S. The smallest result is the edge expansion. "
      "A graph with a high edge expansion is called an expander. The slide says a random graph where every node has exactly d links has edge expansion about d over two with high probability, and that is the best possible. "
      "So random wiring is, surprisingly, an excellent shape."),
]
SCENES += [
    # ---- Explicit vs non-explicit
    S(custom("Explicit vs non-explicit topologies", p_explicit),
      "Now slide twelve: two ways to build a topology. Explicit constructions connect the nodes in a pattern. The graph has a structure, nodes are identified by coordinates, and routing can usually be worked out in advance from the coordinates. "
      "Think of a city built on a grid, like Manhattan: to get from 2nd street to 7th you simply walk five blocks. Non-explicit constructions connect nodes arbitrarily, like an old town that grew street by street. They are more extensible, since you can add a link anywhere, and they usually use shortest-path routing. The Internet is non-explicit.",
      chapter="Classic shapes"),
    # linear array / ring
    S(custom("Linear arrays and rings", p_array_ring(0)),
      "Now the classic explicit shapes. First the linear array: nodes in a row, numbered zero to N minus one, where node i connects to node i plus one. Picture people standing in a queue, each passing a note to the next. "
      "Add one more link from the last node back to the first, and you get a ring. Node i connects to i plus one, with the numbering wrapping around, which mathematicians write as mod N. Slide fourteen gives exactly these two definitions."),
    S(custom("Linear arrays and rings: diameter", p_array_ring(1)),
      "Slide thirteen asks for the diameter, degree and bisection bandwidth, without answers. Here are the standard answers, not from the slides. "
      "In an array with N nodes, the two ends are N minus one hops apart, so the diameter is N minus one. With eight nodes, that is seven. In a ring, you can go either way around, so the farthest node is halfway: about N over two. With eight nodes, that is four."),
    S(custom("Linear arrays and rings: bisection and degree", p_array_ring(2)),
      "Degree: every node in the array has at most two links, and the ends have one. Every node in the ring has exactly two. "
      "Bisection: cut the array in the middle and one link crosses, so the bisection bandwidth is one. For a ring, cutting it into two halves cuts it in two places, so the bisection bandwidth is two. Cheap, but both are poor: long distances and thin bottlenecks.",
      exam="Bisection / degree / diameter of simple shapes"),
    S(custom("Summary so far", p_table(2, 1)),
      "Here is the table so far, with N equal to sixteen as an example. Array: degree two, diameter fifteen, bisection one. Ring: degree two, diameter eight, bisection two. "
      "Small degree, but a large diameter and tiny bisection bandwidth. Can we do better without making the degree huge? Yes, with hypercubes."),
    # hypercube
    S(custom("Hypercubes", p_cube(0)),
      "Hypercubes, slide fifteen. Start with one node, a zero-dimensional cube. Take two copies and join them: a line, a one-dimensional cube. Two copies of that, joined corner to corner, give a square. Two squares give a cube. Two cubes give a four-dimensional hypercube, and so on. "
      "An n-dimensional cube, called a binary n-cube, has N equals two to the power n nodes. So a five-dimensional cube already has thirty-two nodes."),
    S(custom("Hypercubes: naming the nodes", p_cube(1)),
      "Each node is described by its binary representation, a name made of n bits. And there is a link between two nodes exactly when their names differ in one bit. That is called Hamming distance one. Hamming distance simply counts the positions where two bit strings differ. "
      "Take the three-bit cube. Node zero zero zero connects to one zero zero, zero one zero, and zero zero one. Each of the eight nodes has exactly three links."),
    S(custom("Hypercubes: diameter", p_cube(2)),
      "Slide fifteen asks for the degree, the diameter and the bisection bandwidth. Standard answers, not on the slide. "
      "The degree is n, one link for each bit you can flip. The diameter is also n. To travel from zero zero zero to one one one you must flip all three bits, one per hop, and no pair of names differs in more than n places. So the diameter is n, which is log base two of N: very small."),
    S(custom("Hypercubes: bisection bandwidth", p_cube(3)),
      "Bisection bandwidth: cut on the first bit, with all names starting with zero on one side and those starting with one on the other. Each node on one side has exactly one link that flips the first bit, so exactly N over two links cross. With eight nodes, that is four. "
      "That this is the minimum is a known result; the exam only asks you to show it is at most N over two, and this cut does that. Important for the exam: hypercube degree, diameter and bisection came up in 2020 Moed B.",
      exam="2020 Moed B Q3.1: hypercube degree, diameter, bisection"),
    S(custom("Hypercubes versus the rest", p_table(3, 2)),
      "So a hypercube with a million nodes, which is two to the power twenty, has degree twenty, diameter twenty, and a bisection bandwidth of half a million links. Compare that with the ring, where a million nodes meant a diameter of five hundred thousand. "
      "The price is a degree that grows slowly, as log N. Excellent diameter and bisection bandwidth for a modest degree."),
]
SCENES += pause_question(
    "A hypercube has 64 nodes. What are its degree, diameter and bisection bandwidth?",
    ["6, 6, 32", "6, 64, 1", "32, 6, 6", "64, 6, 32"], 0,
    "64 = 2^6, so n = 6. Degree 6, diameter 6, bisection N/2 = 32.",
    "Check yourself. A hypercube has sixty-four nodes. What are its degree, diameter and bisection bandwidth?",
    "The answer is A. Sixty-four is two to the power six, so n is six. The degree is six, the diameter is six, and the bisection bandwidth is N over two, which is thirty-two.")
SCENES += [
    S(custom("Trees", p_tree(0)),
      "Last shape, slide sixteen: trees. Picture a company org chart, or a pyramid of switches: machines at the bottom as leaves, and switches above them that merge traffic upward, until one switch at the top, the root. "
      "The slide gives three facts: a fixed nodal degree, a diameter of order log N, and a bisection bandwidth of order one. And the routing rule is simple: go up to the common ancestor, then go down."),
    S(custom("Trees: diameter and routing", p_tree(1)),
      "Take a binary tree with sixteen leaves. That is four levels of switches above the leaves. To go from leaf five to leaf fourteen you climb to their common ancestor, here the root, in four hops, and then descend four hops. Eight hops in total, which is two times log base two of sixteen. "
      "Two leaves that share a parent are only two hops apart. So the diameter grows only logarithmically, while every switch keeps the same degree."),
    S(custom("Trees: bisection bandwidth", p_tree(2)),
      "The weakness is the bisection bandwidth. Split the tree into its left half and right half, and the halves are connected only through the root. Cutting one link, from the root to one child, separates them. Counting the halves by their leaves, the machines, and with links of the same capacity, that means a bisection bandwidth of one, which is order one. "
      "Everything from the left half to the right half must squeeze through the top. Important for the exam: this is exactly the 2018 question on the bisection bandwidth of a binary tree.",
      exam="2018 Q3.1: bisection bandwidth of a binary tree"),
    S(custom("Trees versus the rest", p_table(4, 3)),
      "Here is the complete comparison. The tree is cheap, with a fixed degree and a small diameter. But its bisection bandwidth does not grow with the size of the network. Hypercubes and later shapes pay a bigger degree to get a bigger bisection bandwidth. "
      "Remember again that the formulas in this table are the standard answers, flagged as not from the slides."),
    # ---- Exam worked
    S(custom("A bipartite exam example", p_bipartite),
      "Let's practise on an exam style question. In 2024 Moed A, the graph has N nodes on the left and N nodes on the right, and every left node is linked to every right node, each link with capacity one. What is its bisection bandwidth? "
      "The exam also says: prove your answer. Let us do exactly that, assuming N is even.", chapter="Exam practice"),
    S(bullets("Bisection of the complete bipartite graph (derived)", [
        "An equal split puts a left nodes and N-a right nodes on side one",
        "Side two then has N-a left nodes and a right nodes",
        "Crossing links: left of side one to right of side two = a times a",
        "Plus left of side two to right of side one = (N-a) times (N-a)",
        "Total a squared + (N-a) squared. Smallest at a = N/2 (N even): N squared / 2",
        "(Splitting left against right would cross N squared links: not the minimum!)"], upto=None),
      "Here is the derivation. It is my own working, since the slides do not cover it. Put a left nodes and N minus a right nodes on one side. Left nodes on side one connect to the a right nodes on side two: a times a links. "
      "Left nodes on side two connect to the N minus a right nodes on side one: N minus a, squared. The total is a squared plus N minus a squared, which is smallest when a is N over two, giving N squared over two. "
      "Splitting left against right cuts all N squared links. That is a valid split but not the minimum. Always minimise over all splits. The 2018 exam asked a close cousin: k nodes in total, k over two on each side, which by the same formula gives k squared over eight.",
      exam="2024 Moed A Q3 B.1: bisection of bipartite graph"),
]

SCENES += [
    S(bullets("Common mix-ups", [
        "Topology (which links exist) is NOT routing (which links data uses)",
        "Diameter counts HOPS, not distance in kilometres",
        "Bisection: the halves must be EQUAL, and we take the MINIMUM over all splits",
        "Bisection bandwidth can hide a bottleneck, so edge expansion looks at every group",
        "Ring diameter is about N/2 (you can go either way), not N - 1",
        "Hypercube bisection is N/2 and not N: only half the nodes have a link across"], upto=None),
      "Let's collect the common mix-ups. Topology is not routing. Diameter counts hops, not kilometres. In a bisection, the halves must be equal and you take the minimum, not the maximum and not some random split. "
      "Bisection can hide a bottleneck, which is why edge expansion exists. A ring's diameter is about N over two, since you can go around either way. And for the hypercube, only half of the nodes have a link crossing the cut, so the bisection is N over two.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Topology = which links exist. Routing = which links are used",
        "Diameter (low), nodal degree (low), bisection bandwidth (high)",
        "Edge expansion: min over groups S of crossing edges / |S|. Catches bottlenecks that bisection misses",
        "Explicit topologies have a pattern and coordinates. Non-explicit ones are arbitrary and use shortest paths",
        "Array: 2, N-1, 1.   Ring: 2, N/2, 2.   Hypercube: n, n, N/2.   Tree: fixed, log N, 1"], upto=None),
      "To summarise. Topology is which links exist, and routing is which of them are used. We judge a topology with three numbers: a low diameter, a low nodal degree, and a high bisection bandwidth. "
      "Edge expansion catches the bottlenecks that bisection misses. Explicit topologies follow a pattern with coordinates; non-explicit ones are arbitrary and rely on shortest-path routing. "
      "And the classic shapes: array, ring, hypercube and tree, each with its own trade-off."),
    S(bullets("Answer from memory before video 13", [
        "1. Define diameter, nodal degree and bisection bandwidth. Which should be high and which low?",
        "2. Give degree, diameter and bisection bandwidth of a hypercube with N = 2^n nodes, and show the cut.",
        "3. Why can a tree with 1000 leaves have a tiny diameter and yet a terrible bisection bandwidth?",
        "Then try the questions under this video on the course website."], upto=None),
      "Before video thirteen, close your notes and answer these three questions out loud. Then try the understanding questions under this video on the course website. "
      "In the next video, we use these graphs to find the best path from one router to another, with the algorithms of Dijkstra and Bellman-Ford. See you there."),
]

QUESTIONS = [
    {"q": "What is the diameter of a network?",
     "options": ["The largest nodal degree", "The maximum distance (in hops) between any two nodes", "The number of nodes", "The bandwidth of the slowest link"],
     "answer": 1, "explain": "Diameter = the longest shortest path between any two nodes, counted in hops (links)."},
    {"q": "Which values do we WANT for diameter, nodal degree and bisection bandwidth?",
     "options": ["Low, low, high", "High, low, high", "Low, high, low", "High, high, high"],
     "answer": 0, "explain": "Low diameter (low delay), low degree (few ports, cheap) and high bisection bandwidth (no bottleneck). (Like 2019 Moed B, Q4.2; the slides leave this as a question, the answer is the standard one.)", "exam": True},
    {"q": "A ring has N = 20 nodes. What is its diameter and bisection bandwidth?",
     "options": ["19 and 1", "10 and 2", "10 and 1", "20 and 2"],
     "answer": 1, "explain": "In a ring the farthest node is halfway around: 10 hops. Any split into halves cuts the ring in two places: bisection 2."},
    {"q": "A hypercube has N = 2^n nodes. What is the bisection bandwidth?",
     "options": ["n", "N", "N / 2", "1"],
     "answer": 2, "explain": "Cut on one bit: each of the N/2 nodes on one side has exactly one link crossing. At most N/2 = 2^(n-1). (Like 2020 Moed B, Q3.1.)", "exam": True},
    {"q": "In a hypercube, two nodes are linked when...",
     "options": ["They have the same number of 1 bits", "Their names differ in exactly one bit (Hamming distance 1)", "Their names differ in all bits", "Their names are consecutive numbers"],
     "answer": 1, "explain": "Hamming distance one means the binary names differ in exactly one position."},
    {"q": "What is the bisection bandwidth of a complete binary tree with unit-capacity links?",
     "options": ["1", "log N", "N / 2", "N"],
     "answer": 0, "explain": "Cut one link next to the root and the tree splits into two halves: bisection bandwidth 1, which is O(1). (Like 2018 Q3.1.)", "exam": True},
    {"q": "Why is bisection bandwidth not a good enough measure on its own?",
     "options": ["It is impossible to compute", "Because it forces equal halves, it can hide a small group that hangs on a single link", "Because it counts nodes rather than links", "Because it ignores diameter"],
     "answer": 1, "explain": "In the clique-plus-hub example, any equal split cuts many clique links, yet one link is a clear bottleneck. Edge expansion (min over all groups S) catches it."},
    {"q": "Which statement about explicit topologies is TRUE?",
     "options": ["Nodes are connected arbitrarily", "Nodes have coordinates, and routing can often be pre-determined from them", "They can never be used in practice", "They always use shortest-path routing only"],
     "answer": 1, "explain": "Explicit constructions have a pattern; nodes are identified by coordinates, so routing can be computed from the coordinates. Non-explicit ones are arbitrary and use shortest-path variants."},
    {"q": "Topology and routing are different. Give one sentence for each, with an everyday analogy.",
     "open": True,
     "explain": "Topology = the physical interconnection structure, which links exist (the roads of a city). Routing = the algorithm that restricts which paths data may follow on that structure (the route a navigation app picks)."},
    {"q": "Complete bipartite graph: N nodes on the left, N on the right, every left node linked to every right node, capacity 1. Derive its bisection bandwidth.",
     "open": True,
     "explain": "A split with a left and N-a right nodes on one side crosses a*a + (N-a)*(N-a) links. This is minimised at a = N/2, giving N^2 / 2. (Splitting left against right crosses N^2, which is not the minimum.) (Like 2024 Moed A, Q3 part B item 1: 2N nodes, left N joined to right N, capacity 1. Derived by us; no official solution is in the folder.)", "exam": True},
]

EXAM_FOCUS = [
    "Compute bisection bandwidth: smallest number of links crossing a split into two EQUAL halves (trees: 1, counting equal halves of the leaves with equal-capacity links; hypercube: N/2; complete bipartite on 2N nodes: N^2/2, N even).",
    "Hypercube with N = 2^k nodes: degree k, diameter k, bisection bandwidth at most 2^(k-1), shown by cutting on one bit.",
    "Name three properties of a topology, say whether you want them high or low, and why (diameter low, degree low, bisection high).",
]

EXAM_PRACTICE = [
    "2018 Moed A, Question 3 items 1-3 (exam/67594_2018_1_1_1.pdf): 3.1: bisection bandwidth of a binary tree; 3.2: of the complete bipartite graph with k nodes, k/2 on each side (answer k^2/8 by our derivation); 3.3: of the shown two-level topology (A,B on top; C-F; G-J). No official solution is in the folder.",
    "2019 Moed B, Question 4 item 2 (exam/67594_2019_1_2_1.pdf): name 3 topology properties and say what values you want for each.",
    "2020 Moed B, Question 3 item 1 (exam/67594_2020_1_2_1.pdf): hypercube with N = 2^k nodes: degree, diameter, and show bisection bandwidth is at most 2^(k-1).",
    "2024 Moed A, Question 3 part B item 1 (exam/67594_2024_2_1_1.pdf): bisection bandwidth of the complete bipartite graph on 2N nodes, with proof (we derive N^2/2; no official solution in the folder).",
]

CHEATSHEET = [
    "Topology = which links exist. Routing = which of them data may use.",
    "Diameter = max over node pairs of the shortest path, in hops. Want LOW.",
    "Nodal degree = links at a node. Want LOW (fewer ports, cheaper).",
    "Bisection bandwidth = min, over all splits into two EQUAL halves, of the bandwidth crossing the split. Want HIGH.",
    "Edge expansion = min over S (|S| at most n/2) of EdgesBetween(S, rest) / |S|. Expander = high. Random d-regular: about d/2.",
    "Explicit: pattern + coordinates, routing from coordinates. Non-explicit: arbitrary, shortest-path routing.",
    "Linear array (N nodes): degree 2, diameter N-1, bisection 1. Ring: degree 2, diameter N/2, bisection 2.",
    "Hypercube (N = 2^n): nodes = n-bit names, link if Hamming distance 1. Degree n, diameter n, bisection N/2.",
    "Tree: fixed degree, diameter about 2 log N, bisection 1 = O(1). Route: up to common ancestor, then down.",
    "Complete bipartite K(N,N), unit capacity, N even: bisection N^2 / 2 (derived, not from slides).",
    "Array/ring/hypercube/tree values are the standard answers; the slides leave them as questions.",
]
