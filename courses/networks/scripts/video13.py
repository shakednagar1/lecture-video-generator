from engine import *
import math

L5 = "lectures/5 topologies + intradomain routing.pptx.pdf"

VIDEO = {
    "id": "v13-routing-algorithms",
    "number": 13,
    "lecture": 5,
    "lecture_title": "Topologies + intradomain routing",
    "title": "Routing algorithms: Dijkstra, Bellman-Ford, RIP and OSPF",
    "subtitle": "How routers inside one network find the cheapest path, two ways to do it, and what goes wrong",
    "source": "Lecture 5, slides 17-52",
    "recitation": None,
}

INF = "∞"

# ---------------- helpers ----------------
def tag(d, x, y, text, size=28, color=INK, fill=BG, outline=None, pad=8):
    f = font(size, True)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - w / 2 - pad, y - size * 0.7 - pad / 2, x + w / 2 + pad, y + size * 0.7 + pad / 2], radius=10, fill=fill, outline=outline)
    d.text((x - w / 2, y - size * 0.65), text, font=f, fill=color)

def wgraph(d, pos, edges, hl=(), hlcolor=ORANGE, base=DIM, lab=None, wsize=28, tree=(), treecolor=GREEN, red=()):
    """edges: (a, b, w). lab: {frozenset: t} label position along the edge."""
    hl = set(frozenset(e) for e in hl); tree = set(frozenset(e) for e in tree); red = set(frozenset(e) for e in red)
    lab = lab or {}
    order = [e for e in edges if frozenset(e[:2]) not in hl | tree | red] + [e for e in edges if frozenset(e[:2]) in tree] + [e for e in edges if frozenset(e[:2]) in hl] + [e for e in edges if frozenset(e[:2]) in red]
    for a, b, w in order:
        k = frozenset((a, b))
        col, wd = base, 5
        if k in tree: col, wd = treecolor, 10
        if k in hl: col, wd = hlcolor, 11
        if k in red: col, wd = RED, 11
        d.line([pos[a], pos[b]], fill=col, width=wd)
    for a, b, w in edges:
        t = lab.get(frozenset((a, b)), 0.5)
        x = pos[a][0] + (pos[b][0] - pos[a][0]) * t
        y = pos[a][1] + (pos[b][1] - pos[a][1]) * t
        k = frozenset((a, b))
        c = RED if k in red else (INK if k in hl | tree else GREY)
        tag(d, x, y, str(w), wsize, c, BG)

def gnodes(d, pos, r=34, colors=None, size=30, fill=CARD, outline=PURPLE, text=None):
    for k, c in pos.items():
        col = (colors or {}).get(k)
        circle(d, c, r, col[0] if col else fill, col[1] if col else outline, 4)
        center_text(d, c[0], c[1], (text or {}).get(k, k), size, INK, True)

def card(d, xy, title, lines, color=PURPLE, fill=CARD, tsize=36, lsize=30):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=fill, outline=color, width=3)
    d.text((x0 + 24, y0 + 14), title, font=font(tsize, True), fill=color)
    y = y0 + 14 + int(tsize * 1.5)
    for ln in lines:
        y = text_block(d, (x0 + 24, y), ln, lsize, INK, maxw=x1 - x0 - 48) + 4

# the graph of the Dijkstra / Bellman-Ford examples (slides 24 and 28)
UV = {"u": (150, 610), "v": (380, 370), "w": (740, 370), "x": (380, 830), "y": (690, 830), "z": (900, 610)}
UVE = [("u", "v", 2), ("u", "x", 1), ("u", "w", 5), ("v", "x", 2), ("v", "w", 3), ("x", "w", 3), ("x", "y", 1), ("w", "y", 1), ("w", "z", 5), ("y", "z", 2)]
UVL = {frozenset("uw"): 0.7, frozenset("vx"): 0.8, frozenset("xw"): 0.5}

# the eight-router network of slide 19
N8 = {"S": (200, 560), "A": (520, 360), "B": (980, 340), "C": (1380, 500), "M": (860, 580), "L": (520, 780), "D": (860, 900), "T": (1380, 780)}
N8E = [("S", "A", 3), ("S", "L", 2), ("A", "B", 2), ("A", "M", 1), ("B", "C", 1), ("M", "C", 3), ("L", "M", 1), ("M", "T", 5), ("L", "D", 4), ("D", "T", 3)]

# ---------------- diagrams ----------------
def p_cost_recap(step):
    def p(d, im):
        pos = {"S": (300, 560), "A": (800, 380), "B": (800, 760), "T": (1300, 560)}
        E = [("S", "A", 1), ("A", "T", 5), ("S", "B", 2), ("B", "T", 2)]
        hl = [("S", "B"), ("B", "T")] if step >= 1 else []
        wgraph(d, pos, E, hl, ORANGE, lab={frozenset("SA"): 0.45, frozenset("AT"): 0.55})
        gnodes(d, pos, 40, {"S": (PALE_PU, PURPLE), "T": (PALE_TE, TEAL)})
        text_block(d, (100, 150), "Every link has a weight (a cost). The cost of a path is the sum of its weights.", 36, GREY, maxw=1700)
        if step == 0:
            box(d, (1480, 360, 1850, 480), "S-A-T = 1 + 5 = 6", fill=CARD, outline=DIM, size=34)
            box(d, (1480, 640, 1850, 760), "S-B-T = 2 + 2 = 4", fill=CARD, outline=DIM, size=34)
        if step >= 1:
            box(d, (1480, 360, 1850, 480), "S-A-T = 1 + 5 = 6", fill=CARD, outline=DIM, size=34, color=GREY)
            box(d, (1480, 640, 1850, 760), "S-B-T = 2 + 2 = 4", fill=PALE_OR, outline=ORANGE, size=34, bold=True)
            box(d, (200, 900, 1700, 990), "Shortest = smallest total weight. Not the fewest links: both paths here have 2 links.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_bigO(d, im):
    rows = [("n", "n squared", "n log n")]
    d.text((140, 190), "Number of routers n", font=font(36, True), fill=PURPLE)
    d.text((760, 190), "n squared", font=font(36, True), fill=RED)
    d.text((1260, 190), "n times log n", font=font(36, True), fill=GREEN)
    y = 270
    for n, a, b in [(10, "100", "about 33"), (100, "10,000", "about 660"), (1000, "1,000,000", "about 10,000")]:
        box(d, (120, y, 1800, y + 100), "", fill=CARD, outline=DIM, width=2)
        d.text((140, y + 28), f"{n:,}", font=font(40, True), fill=INK)
        d.text((760, y + 28), a, font=font(40, True), fill=RED)
        d.text((1260, y + 28), b, font=font(40, True), fill=GREEN)
        y += 130
    box(d, (120, 700, 1800, 880), "O( ) means: how fast the work grows when the input grows. Double n and an n squared algorithm does FOUR times the work.", fill=PALE_PU, outline=PURPLE, size=36)

def p_scope(step):
    def p(d, im):
        ovals = [((120, 260, 700, 760), "Organization 1\n(a university)", ORANGE), ((760, 260, 1340, 760), "Organization 2\n(an ISP)", CYAN), ((1400, 260, 1800, 760), "Org 3", TEAL)]
        for (xy, name, c) in ovals:
            d.ellipse(xy, outline=c, width=5, fill=(22, 32, 54))
            center_text(d, (xy[0] + xy[2]) / 2, xy[1] + 40, name.split("\n")[0], 32, c, True)
        pos = {"a": (260, 520), "b": (400, 400), "c": (560, 540), "d": (420, 640)}
        for a, b in [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("b", "d")]:
            d.line([pos[a], pos[b]], fill=(100, 116, 139) if step >= 0 else DIM, width=5)
        gnodes(d, pos, 26, text={k: "R" for k in pos}, size=24)
        pos2 = {"e": (900, 520), "f": (1050, 400), "g": (1200, 560), "h": (1000, 650)}
        for a, b in [("e", "f"), ("f", "g"), ("g", "h"), ("h", "e")]:
            d.line([pos2[a], pos2[b]], fill=(100, 116, 139), width=5)
        gnodes(d, pos2, 26, text={k: "R" for k in pos2}, size=24)
        if step >= 1:
            box(d, (120, 800, 700, 960), "This video: INTRAdomain routing, inside ONE organization", fill=PALE_OR, outline=ORANGE, size=32, bold=True)
            d.line([(640, 560), (830, 520)], fill=GREY, width=4)
            d.line([(1260, 520), (1440, 500)], fill=GREY, width=4)
            box(d, (760, 800, 1800, 960), "INTERdomain routing between organizations: a later lecture (BGP)", fill=CARD, outline=DIM, size=32, color=GREY)
    return p

def p_fwd(step):
    def p(d, im):
        box(d, (120, 170, 620, 270), "Routing algorithm", fill=PALE_PU, outline=PURPLE, size=40, color=PURPLE, bold=True)
        arrow(d, (370, 275), (370, 330), PURPLE, 6)
        rows = [("0100", "3"), ("0101", "2"), ("0111", "2"), ("1001", "1")]
        box(d, (120, 340, 620, 770), "", fill=CARD, outline=PURPLE)
        center_text(d, 370, 375, "Forwarding table", 34, PURPLE, True)
        d.text((170, 420), "header value", font=font(28, True), fill=GREY); d.text((470, 420), "output link", font=font(28, True), fill=GREY)
        y = 480
        for h, o in rows:
            on = step >= 1 and h == "0111"
            if on: d.rounded_rectangle([140, y - 8, 600, y + 52], radius=10, fill=PALE_OR, outline=ORANGE, width=3)
            d.text((200, y), h, font=font(38, mono=True), fill=ORANGE if on else INK); d.text((530, y), o, font=font(38, True), fill=ORANGE if on else INK)
            y += 70
        # router with 3 links
        rx, ry = 1250, 600
        box(d, (rx - 110, ry - 70, rx + 110, ry + 70), "Router", fill=PALE_PU, outline=PURPLE, size=36, bold=True)
        for k, (ex, ey) in enumerate([(1100, 800), (1250, 850), (1400, 800)]):
            pass
        ports = {"1": (1120, 860), "2": (1250, 880), "3": (1420, 860)}
        for k, c in ports.items():
            hot = step >= 1 and k == "2"
            d.line([(rx + (-60 if k == "1" else (0 if k == "2" else 60)), ry + 70), c], fill=(ORANGE if hot else DIM), width=(10 if hot else 5))
            tag(d, c[0], c[1] + 30, f"link {k}", 28, ORANGE if hot else GREY)
        arrow(d, (800, 600), (1120, 600), CYAN, 7)
        box(d, (700, 540, 800, 660), "0111", fill=CARD, outline=CYAN, size=34, color=CYAN, bold=True)
        center_text(d, 900, 520, "packet header", 28, CYAN)
        arrow(d, (640, 440), (1140, 560), PURPLE, 4)
        center_text(d, 900, 430, "table copied into router", 26, GREY)
        if step == 0:
            text_block(d, (700, 200), "Routing = building the table. Done rarely, in the background.", 40, PURPLE, True, maxw=1100)
        if step >= 1:
            text_block(d, (700, 200), "Forwarding = looking up ONE packet. Done for every packet, super fast.", 40, ORANGE, True, maxw=1100)
    return p

def p_net8(step):
    """0 network, 1 best path, 2 alternatives"""
    def p(d, im):
        d.ellipse([80, 260, 1760, 980], outline=(56, 90, 140), width=3)
        hl = []
        if step >= 1: hl = [("S", "L"), ("L", "M"), ("M", "T")]
        wgraph(d, N8, N8E, hl, ORANGE, lab={frozenset("SA"): 0.45, frozenset("MC"): 0.5})
        gnodes(d, N8, 36, {"S": (PALE_PU, PURPLE), "T": (PALE_TE, TEAL)})
        center_text(d, 110, 520, "traffic in", 28, PURPLE, True); center_text(d, 1560, 830, "traffic out", 28, TEAL, True)
        if step == 0:
            text_block(d, (100, 150), "Eight routers inside one organization. The numbers are link weights set by the operator.", 34, GREY, maxw=1700)
        if step >= 1:
            box(d, (100, 150, 1000, 240), "Best path S-L-M-T: 2 + 1 + 5 = 8", fill=PALE_OR, outline=ORANGE, size=36, bold=True)
        if step >= 2:
            box(d, (1010, 150, 1820, 240), "S-L-D-T: 2+4+3 = 9.   S-A-M-T: 3+1+5 = 9", fill=CARD, outline=DIM, size=32, color=GREY)
    return p

def p_two_schemes(d, im):
    box(d, (100, 190, 940, 500), "", fill=PALE_PU, outline=PURPLE)
    d.text((140, 210), "Link-state (LS)", font=font(46, True), fill=PURPLE)
    text_block(d, (140, 290), "Global information.\nEveryone learns the WHOLE map by flooding. Each router then runs Dijkstra's algorithm.", 34, INK, maxw=760)
    box(d, (980, 190, 1820, 500), "", fill=PALE_TE, outline=TEAL)
    d.text((1020, 210), "Distance vector (DV)", font=font(46, True), fill=TEAL)
    text_block(d, (1020, 290), "Decentralized information.\nA router knows only its neighbours and the cost to them. They trade estimates, iteratively: the Bellman-Ford algorithm.", 34, INK, maxw=760)
    box(d, (100, 560, 1820, 760), "Both give the same final answer: shortest paths. They differ in HOW the router learns about the network.", fill=PALE_OR, outline=ORANGE, size=38)
    box(d, (100, 800, 1820, 980), "Analogy. LS: everybody receives the full city map and plans their own route. DV: nobody has a map; you ask your neighbours how far each place is, and add the distance to them.", fill=CARD, outline=DIM, size=32)

def p_flood(step):
    def p(d, im):
        P = {"u": (560, 440), "v": (960, 340), "w": (1360, 440), "x": (700, 780), "y": (1220, 780)}
        E = [("u", "v"), ("v", "w"), ("u", "x"), ("x", "y"), ("y", "w"), ("v", "y"), ("v", "x")]
        for a, b in E: d.line([P[a], P[b]], fill=DIM, width=5)
        if step >= 1:
            for k in P:
                if k != "v":
                    arrow(d, (P["v"][0] + (P[k][0] - P["v"][0]) * 0.25, P["v"][1] + (P[k][1] - P["v"][1]) * 0.25), (P[k][0] + (P["v"][0] - P[k][0]) * 0.25, P[k][1] + (P["v"][1] - P[k][1]) * 0.25), ORANGE, 4, 16)
        gnodes(d, P, 40, {"v": (PALE_OR, ORANGE)} if step >= 1 else None)
        if step == 0:
            text_block(d, (100, 150), "Step 1: every router measures the cost of its OWN links.", 38, INK, True, maxw=1700)
            tag(d, 960, 440, "v knows: v-u, v-w, v-y, v-x", 28, GREY)
        if step >= 1:
            text_block(d, (100, 150), "Step 2: router v floods \"my links and their costs\" to everyone. Every router does the same.", 38, INK, True, maxw=1700)
        if step >= 2:
            box(d, (100, 900, 1820, 990), "Result: every router holds the same full map. Then each one runs Dijkstra on it, alone.", fill=PALE_TE, outline=TEAL, size=36, bold=True)
    return p

def p_notation(d, im):
    items = [("c(x,y)", "link cost from node x to node y. Infinity if they are not direct neighbours.", PURPLE),
             ("D(v)", "current estimate of the cost of the path from the source to destination v.", ORANGE),
             ("p(v)", "predecessor: the node just before v on the current best path from the source.", CYAN),
             ("V'", "the set of nodes whose least-cost path is definitely known (finished).", TEAL)]
    y = 190
    for k, v, c in items:
        box(d, (120, y, 460, y + 150), k, fill=CARD, outline=c, size=50, color=c, bold=True)
        text_block(d, (500, y + 30), v, 38, INK, maxw=1300)
        y += 180
    box(d, (120, 920, 1800, 1000), "Dijkstra finds the least-cost paths from ONE source node to all the others. Every node runs it for itself.", fill=PALE_OR, outline=ORANGE, size=32)

CODE = ["1  Initialization:", "2    V' = {u}", "3    for all nodes v", "4      if v adjacent to u", "5        then D(v) = c(u,v)", "6        else D(v) = ∞",
        "7", "8  Loop", "9    find w not in V' such that D(w) is a minimum", "10   add w to V'", "11   update D(v) for all v adjacent to w and not in V':",
        "12     D(v) = min( D(v), D(w) + c(w,v) )", "13   /* new cost to v is either old cost to v or known", "14      shortest path cost to w plus cost from w to v */", "15 until all nodes in V'"]

def p_code(lo, hi, note, color=ORANGE):
    def p(d, im):
        y0 = 180
        if lo:
            d.rounded_rectangle([100, y0 + (lo - 1) * 52 - 4, 1280, y0 + hi * 52 + 2], radius=10, fill=(52, 40, 30) if color == ORANGE else PALE_PU, outline=color, width=3)
        for i, ln in enumerate(CODE):
            on = lo and lo <= i + 1 <= hi
            d.text((120, y0 + i * 52), ln, font=font(34, mono=True), fill=(INK if on else GREY))
        d.text((1010, 135), "source u", font=font(30, True), fill=GREY)
        if note:
            box(d, (1330, 300, 1850, 800), "", fill=CARD, outline=color)
            text_block(d, (1360, 330), note, 32, INK, maxw=460)
    return p

DROWS = [("0", "{u}", ["2,u", "5,u", "1,u", INF, INF]),
         ("1", "{u,x}", ["2,u", "4,x", "", "2,x", INF]),
         ("2", "{u,x,y}", ["2,u", "3,y", "", "", "4,y"]),
         ("3", "{u,x,y,v}", ["", "3,y", "", "", "4,y"]),
         ("4", "{u,x,y,v,w}", ["", "", "", "", "4,y"]),
         ("5", "{u,x,y,v,w,z}", ["", "", "", "", ""])]
FIXED = ["u", "x", "y", "v", "w", "z"]
TREE = [("u", "x"), ("x", "y"), ("u", "v"), ("y", "w"), ("y", "z")]
NEXTPICK = [2, 3, 0, 1, 4, None]  # column index (v,w,x,y,z -> 0..4) chosen after row k

def p_dijk(k):
    def p(d, im):
        fixed = FIXED[:k + 1]
        tree = TREE[:k]
        wgraph(d, UV, UVE, (), ORANGE, lab=UVL, tree=tree)
        cols = {n: (PALE_TE, TEAL) for n in fixed}
        gnodes(d, UV, 34, cols)
        rows = DROWS[:k + 1]
        x0, y0 = 1000, 270
        cw = [60, 250, 105, 105, 105, 105, 105]
        xs = [x0]
        for w in cw: xs.append(xs[-1] + w)
        d.text((xs[0] + 4, y0 - 100), "Step", font=font(26, True), fill=GREY)
        d.text((xs[1] + 4, y0 - 100), "V'", font=font(30, True), fill=TEAL)
        d.text((xs[2] + 4, y0 - 100), "D(.), p(.)", font=font(26, True), fill=GREY)
        for i, n in enumerate("vwxyz"):
            d.text((xs[2 + i] + 30, y0 - 56), n, font=font(34, True), fill=ORANGE)
        d.line([(xs[0], y0 - 4), (xs[-1], y0 - 4)], fill=DIM, width=2)
        for r, (st, vp, cells) in enumerate(rows):
            yy = y0 + r * 78
            last = r == k
            if last:
                d.rounded_rectangle([xs[0] - 6, yy - 6, xs[-1] + 4, yy + 62], radius=8, fill=(30, 40, 62))
            d.text((xs[0] + 14, yy + 10), st, font=font(32, True), fill=INK)
            d.text((xs[1] + 4, yy + 12), vp, font=font(26, mono=True), fill=TEAL if last else GREY)
            for c, txt in enumerate(cells):
                prev = rows[r - 1][2][c] if r > 0 else None
                changed = (r > 0 and txt and txt != prev)
                col = ORANGE if changed else (INK if last else GREY)
                if txt:
                    d.text((xs[2 + c] + 6, yy + 12), txt, font=font(30, True), fill=col)
                else:
                    d.text((xs[2 + c] + 30, yy + 12), "-", font=font(30), fill=DIM)
            if r < k and NEXTPICK[r] is not None:
                c = NEXTPICK[r]
                d.rounded_rectangle([xs[2 + c] - 2, yy - 2, xs[3 + c] - 4, yy + 58], radius=8, outline=GREEN, width=3)
        for n in "vwxyz":
            pass
    return p

def p_ripple(d, im):
    cx, cy = 700, 600
    for r, lab in [(130, "1st"), (260, "2nd"), (390, "3rd")]:
        d.ellipse([cx - r, cy - r + 0, cx + r, cy + r], outline=(56, 90, 140), width=3)
    circle(d, (cx, cy), 36, PALE_PU, PURPLE, 4); center_text(d, cx, cy, "u", 34, INK, True)
    pts = [((cx + 130, cy), "1"), ((cx - 80, cy - 100), "2"), ((cx + 40, cy + 250), "3"), ((cx - 330, cy + 120), "4"), ((cx + 250, cy - 300), "5"), ((cx + 380, cy + 80), "6")]
    for (x, y), n in pts:
        circle(d, (x, y), 28, PALE_TE, TEAL, 4); center_text(d, x, y, n, 28, INK, True)
    text_block(d, (100, 150), "Distance grows outward like ripples. Numbers = the order in which nodes get finalized.", 34, GREY, maxw=1700)
    card(d, (1250, 260, 1860, 940), "Each round", ["1. Pick the unfinished node that is NEAREST to the source. That distance is now final.", "2. From it, check every unfinished neighbour: is the route through this node cheaper than what I knew?", "3. Repeat until everyone is finished."], TEAL, lsize=32)

def p_dijk_setup(d, im):
    wgraph(d, UV, UVE, (), ORANGE, lab=UVL)
    gnodes(d, UV, 34, {"u": (PALE_PU, PURPLE)})
    card(d, (1000, 200, 1860, 560), "The example (slide 24)", ["Source: u. Six nodes: u, v, w, x, y, z.", "Weights: u-v 2, u-x 1, u-w 5, v-x 2, v-w 3, x-w 3, x-y 1, w-y 1, w-z 5, y-z 2"], PURPLE, lsize=32)
    card(d, (1000, 600, 1860, 920), "How to read the table", ["Each cell is D, p: the cost estimate and the predecessor.", "Green frame = the node chosen next.", "Orange = value that just improved."], ORANGE, lsize=32)

def p_dijk_final(d, im):
    wgraph(d, UV, UVE, (), ORANGE, lab=UVL, tree=TREE)
    gnodes(d, UV, 34, {n: (PALE_TE, TEAL) for n in UV})
    card(d, (1000, 200, 1860, 560), "Least costs from u", ["x: 1   (u-x)", "v: 2   (u-v)", "y: 2   (u-x-y)", "w: 3   (u-x-y-w)", "z: 4   (u-x-y-z)"], TEAL, lsize=34)
    card(d, (1000, 600, 1860, 940), "u's forwarding table (next hop)", ["to v: v     to x: x", "to y: x     to w: x", "to z: x", "(Follow the predecessors p(.) backwards, keep the FIRST hop.)"], ORANGE, lsize=32)

def p_flip(step):
    def p(d, im):
        # two parallel routes from S to T with load-dependent cost
        rounds = [("Round 1", "top 1   bottom 2", "all 100 flows pick the TOP", "top now crowded"),
                  ("Round 2", "top 5   bottom 2", "all flows move to the BOTTOM", "bottom now crowded"),
                  ("Round 3", "top 1   bottom 6", "all flows move back to the TOP", "and so on, forever")]
        for i, (r, costs, act, res) in enumerate(rounds[:step + 1]):
            x0 = 100 + i * 590
            box(d, (x0, 250, x0 + 560, 760), "", fill=CARD, outline=(ORANGE if i == step else DIM), width=(4 if i == step else 2))
            d.text((x0 + 24, 266), r, font=font(38, True), fill=ORANGE)
            S, T = (x0 + 70, 520), (x0 + 490, 520)
            top, bot = (x0 + 280, 400), (x0 + 280, 640)
            hot_top = (i % 2 == 0)
            for mid, hot in ((top, hot_top), (bot, not hot_top)):
                d.line([S, mid], fill=(RED if hot and i > -1 else DIM), width=(12 if hot else 5))
                d.line([mid, T], fill=(RED if hot else DIM), width=(12 if hot else 5))
            circle(d, S, 24, PALE_PU, PURPLE, 4); circle(d, T, 24, PALE_TE, TEAL, 4)
            center_text(d, x0 + 280, 340, "top route", 26, GREY); center_text(d, x0 + 280, 700, "bottom route", 26, GREY)
            center_text(d, x0 + 280, 780, "", 26)
            text_block(d, (x0 + 24, 790), "cost now: " + costs, 28, GREY, maxw=520)
            text_block(d, (x0 + 24, 835), act + ". " + res + ".", 28, INK, maxw=520)
        text_block(d, (100, 150), "Link cost = amount of traffic. Traffic goes where cost is lowest. So...", 38, INK, True, maxw=1700)
    return p

def p_dv_intro(d, im):
    box(d, (800, 450, 1120, 600), "Router x", fill=PALE_PU, outline=PURPLE, size=44, bold=True, color=PURPLE)
    nb = [((140, 220), "Neighbour v\n\"Z is 5 away\"", (800, 470)), ((140, 750), "Neighbour w\n\"Z is 3 away\"", (800, 560)), ((1460, 220), "Neighbour y\n\"Z is 9 away\"", (1120, 470))]
    for (x, y), t, tgt in nb:
        box(d, (x, y, x + 400, y + 160), t, fill=CARD, outline=TEAL, size=32)
        arrow(d, (x + 400 if x < 900 else x, y + 80), (tgt[0] if x < 900 else 1120 + 10, tgt[1]), TEAL, 5, 16)
    box(d, (1460, 750, 1860, 910), "x knows: cost to each neighbour (2, 7, 1)", fill=CARD, outline=DIM, size=30)
    text_block(d, (120, 130), "Nobody has the whole map. Each neighbour just announces its own distances.", 36, GREY, maxw=1700)
    box(d, (500, 920, 1420, 1000), "x picks the neighbour that makes the total smallest.", fill=PALE_OR, outline=ORANGE, size=34, bold=True)

def p_bf(step):
    def p(d, im):
        box(d, (140, 170, 1780, 300), "d_x(y) = min over neighbours v of  { c(x,v) + d_v(y) }", fill=PALE_PU, outline=PURPLE, size=54, color=PURPLE, bold=True)
        text_block(d, (140, 330), "d_x(y) = cost of the least-cost path from x to y.", 36, INK, maxw=1600)
        text_block(d, (140, 390), "c(x,v) = cost of the direct link from x to its neighbour v.", 36, INK, maxw=1600)
        text_block(d, (140, 450), "min over v = try every neighbour of x and take the best total.", 36, INK, maxw=1600)
        X = (300, 740)
        nbs = [("v1", (900, 580)), ("v2", (900, 740)), ("v3", (900, 900))]
        Y = (1500, 740)
        box(d, (X[0] - 60, X[1] - 45, X[0] + 60, X[1] + 45), "x", fill=PALE_PU, outline=PURPLE, size=40, bold=True)
        circle(d, Y, 45, PALE_TE, TEAL, 4); center_text(d, Y[0], Y[1], "y", 40, INK, True)
        for i, (n, pnt) in enumerate(nbs):
            circle(d, pnt, 34, CARD, PURPLE, 4); center_text(d, pnt[0], pnt[1], n, 28, INK, True)
            d.line([X, pnt], fill=GREY, width=5); d.line([pnt, Y], fill=GREY, width=5)
            if step >= 1:
                tag(d, (X[0] + pnt[0]) / 2, (X[1] + pnt[1]) / 2 - (30 if i == 0 else (-30 if i == 2 else 0)), f"c(x,{n})", 26, ORANGE)
                tag(d, (Y[0] + pnt[0]) / 2, (Y[1] + pnt[1]) / 2 - (30 if i == 0 else (-30 if i == 2 else 0)), f"d_{n}(y)", 26, CYAN)
        if step >= 2:
            text_block(d, (140, 980 - 60), "Dynamic programming: the best path to y starts with a step to some neighbour, then continues optimally from there.", 30, GREY, maxw=1700)
    return p

def p_bf_ex(step):
    def p(d, im):
        wgraph(d, UV, UVE, [("u", "x"), ("x", "y"), ("y", "z")] if step >= 2 else [], ORANGE, lab=UVL)
        gnodes(d, UV, 34, {"u": (PALE_PU, PURPLE), "z": (PALE_TE, TEAL)})
        if step >= 1:
            tag(d, UV["v"][0], UV["v"][1] - 62, "d_v(z) = 5", 28, CYAN)
            tag(d, UV["x"][0] - 20, UV["x"][1] + 64, "d_x(z) = 3", 28, CYAN)
            tag(d, UV["w"][0], UV["w"][1] - 62, "d_w(z) = 3", 28, CYAN)
        text_block(d, (1000, 200), "Goal: d_u(z), u's cost to reach z.", 36, INK, True, maxw=860)
        if step >= 1:
            card(d, (1000, 300, 1860, 640), "Try each neighbour of u", ["via v:  c(u,v) + d_v(z) = 2 + 5 = 7", "via x:  c(u,x) + d_x(z) = 1 + 3 = 4", "via w:  c(u,w) + d_w(z) = 5 + 3 = 8"], ORANGE, lsize=34)
        if step >= 2:
            box(d, (1000, 680, 1860, 900), "min = 4, achieved via x. So x is u's NEXT HOP towards z, and that goes into the forwarding table.", fill=PALE_TE, outline=TEAL, size=34, bold=True)
    return p

def p_dv_state(d, im):
    box(d, (500, 170, 1420, 270), "What router x keeps in memory", fill=PALE_PU, outline=PURPLE, size=44, bold=True, color=PURPLE)
    items = [("c(x,v)", "the cost to each of its neighbours v", PURPLE),
             ("D_x(y)", "x's own ESTIMATE of the least cost to every destination y. All of them together: x's distance vector D_x = [D_x(y) for every y]", ORANGE),
             ("D_v", "the distance vector of each neighbour v, i.e. [D_v(y) for every y], as last received", CYAN)]
    y = 330
    for k, v, c in items:
        box(d, (120, y, 420, y + 170), k, fill=CARD, outline=c, size=48, color=c, bold=True)
        text_block(d, (460, y + 24), v, 36, INK, maxw=1340)
        y += 210
    text_block(d, (120, 940), "Estimate D_x(y) is a guess that improves over time. It converges to the true least cost d_x(y).", 32, GREY, maxw=1700)

def p_dv_loop(step):
    def p(d, im):
        steps = [("Wait", "for a change in a local link cost, or a message from a neighbour", PURPLE),
                 ("Recompute", "the estimates with the Bellman-Ford equation", ORANGE),
                 ("Changed?", "did my vector change for any destination?", CYAN),
                 ("Notify", "send my vector to my neighbours (only if it changed)", TEAL)]
        pos = [(130, 240), (130 + 440, 240), (130 + 880, 240), (130 + 1320, 240)]
        for i, ((n, t, c), (x, y)) in enumerate(zip(steps, pos)):
            on = i < step + 1
            box(d, (x, y, x + 400, y + 260), "", fill=(CARD if on else (22, 30, 46)), outline=(c if on else DIM), width=4 if on else 2)
            d.text((x + 24, y + 20), n, font=font(44, True), fill=c if on else DIM)
            text_block(d, (x + 24, y + 90), t, 30, INK if on else DIM, maxw=355)
            if i < 3 and on: arrow(d, (x + 404, y + 130), (x + 436, y + 130), GREY, 4, 14)
        if step >= 3:
            d.line([(1520, 510), (1520, 580), (330, 580), (330, 510)], fill=GREY, width=4)
            arrow(d, (330, 530), (330, 504), GREY, 4, 14)
            center_text(d, 925, 620, "...and loop back to waiting, forever.", 34, GREY)
        text_block(d, (130, 720), "Iterative: each round is triggered by a change.   Asynchronous: nodes do not take turns.   Distributed: no one is in charge.", 34, INK, maxw=1650)
        text_block(d, (130, 860), "Quiet network = nothing changes = nobody sends anything.", 34, ORANGE, True, maxw=1650)
    return p

def dv_table(d, x0, y0, title, rows, hl=(), cell=(100, 70), color=PURPLE, size=32, inf=INF):
    d.text((x0, y0), title, font=font(30, True), fill=color)
    cw, ch = cell
    d.text((x0 + cw * 0.5, y0 + 48), "cost to", font=font(24), fill=GREY)
    for j, n in enumerate("xyz"):
        d.text((x0 + cw * (j + 1.3), y0 + 80), n, font=font(28, True), fill=GREY)
    for i, n in enumerate("xyz"):
        yy = y0 + 118 + i * ch
        d.text((x0 + 8, yy + 14), n, font=font(28, True), fill=GREY)
        for j in range(3):
            v = rows[i][j]
            txt = inf if v is None else str(v)
            on = (i, j) in hl
            if on: d.rounded_rectangle([x0 + cw * (j + 1) - 4, yy, x0 + cw * (j + 2) - 4, yy + ch - 6], radius=8, fill=(52, 40, 30), outline=ORANGE, width=3)
            d.text((x0 + cw * (j + 1) + 28, yy + 12), txt, font=font(size, True), fill=(ORANGE if on else INK))
    d.text((x0 - 2, y0 + 118 - 36), "from", font=font(22), fill=GREY)

def tri(d, pos, costs, size=34, hl=()):
    a = [("x", "y"), ("y", "z"), ("x", "z")]
    for (p, q), c in zip(a, costs):
        k = (p, q)
        d.line([pos[p], pos[q]], fill=(ORANGE if k in hl else CYAN), width=8)
        mx, my = (pos[p][0] + pos[q][0]) / 2, (pos[p][1] + pos[q][1]) / 2
        tag(d, mx, my, str(c), size, ORANGE if k in hl else INK, BG)
    gnodes(d, pos, 40)

TRI3 = {"x": (200, 700), "y": (500, 350), "z": (800, 700)}

def p_dv3(t):
    X0 = [[0, 2, 7], [None] * 3, [None] * 3]
    T = {0: {"x": [[0, 2, 7], [None] * 3, [None] * 3], "y": [[None] * 3, [2, 0, 1], [None] * 3], "z": [[None] * 3, [None] * 3, [7, 1, 0]]},
         1: {"x": [[0, 2, 3], [2, 0, 1], [7, 1, 0]], "y": [[0, 2, 7], [2, 0, 1], [7, 1, 0]], "z": [[0, 2, 7], [2, 0, 1], [3, 1, 0]]},
         2: {"x": [[0, 2, 3], [2, 0, 1], [3, 1, 0]], "y": [[0, 2, 3], [2, 0, 1], [3, 1, 0]], "z": [[0, 2, 3], [2, 0, 1], [3, 1, 0]]}}
    def p(d, im):
        tabs = T[t]
        for n, x0 in zip("xyz", (120, 700, 1280)):
            hl = set()
            if t > 0:
                for i in range(3):
                    for j in range(3):
                        if tabs[n][i][j] != T[t - 1][n][i][j]: hl.add((i, j))
            dv_table(d, x0, 190, f"node {n}'s table", tabs[n], hl)
        text_block(d, (120, 190 + 118 + 3 * 70 + 40), "", 28)
        tri(d, {"x": (160, 920), "y": (420, 700), "z": (680, 920)}, (2, 1, 7), 26)
        return
    return p

def p_cti(state):
    """state: dict(costxy, rows, hl, eq, note, loop)"""
    def p(d, im):
        P = {"x": (180, 760), "y": (500, 330), "z": (820, 760)}
        a = [("x", "y"), ("y", "z"), ("x", "z")]
        costs = state["costs"]
        for (p0, q0), c in zip(a, costs):
            d.line([P[p0], P[q0]], fill=CYAN, width=8)
            mx, my = (P[p0][0] + P[q0][0]) / 2, (P[p0][1] + P[q0][1]) / 2
            hot = state.get("hotedge") == (p0, q0)
            tag(d, mx - (50 if (p0, q0) == ("x", "y") else (-50 if (p0, q0) == ("y", "z") else 0)), my + (46 if (p0, q0) == ("x", "z") else 0), str(c), 34, ORANGE if hot else INK, BG)
        gnodes(d, P, 40)
        ty = state.get("ytab", 170)
        dv_table(d, 1000, ty, "Distance vectors (row = that node's own vector)", state["rows"], state.get("hl", ()), (110, 70), PURPLE, 34)
        y = ty + 118 + 3 * 70 + 40
        if state.get("eq"):
            y = text_block(d, (1000, y), state["eq"], 28, INK, maxw=860, spacing=1.35) + 12
        if state.get("note"):
            by = max(y, 640)
            box(d, (1000, by, 1860, by + 150), state["note"], fill=state.get("notefill", PALE_OR), outline=state.get("noteout", ORANGE), size=30)
        if state.get("route"):
            text_block(d, (100, 900), state["route"], 30, GREY, maxw=860)
    return p

def p_pingpong(step):
    vals = [("y", 6), ("z", 7), ("y", 8), ("z", 9), ("y", 10), ("z", 11)]
    def p(d, im):
        center_text(d, 560, 190, "y's estimate to x", 34, ORANGE, True)
        center_text(d, 1360, 190, "z's estimate to x", 34, CYAN, True)
        n = len(vals)
        for i, (w, v) in enumerate(vals[:n]):
            yy = 250 + i * 95
            x = 560 if w == "y" else 1360
            box(d, (x - 90, yy, x + 90, yy + 70), str(v), fill=(PALE_OR if w == "y" else PALE_TE), outline=(ORANGE if w == "y" else CYAN), size=40, bold=True)
            if i > 0:
                px = 1360 if w == "y" else 560
                arrow(d, (px + (-100 if w == "y" else 100), yy - 25), (x + (100 if w == "y" else -100), yy + 35), GREY, 4, 14)
        if step >= 3:
            center_text(d, 960, 830, "...  45, 46, 47, 48, 49 ...", 40, GREY, True)
            box(d, (300, 880, 1620, 990), "Each message adds 1: 'to reach x, go through me' is believed by both.", fill=PALE_RE, outline=RED, size=34)
        else:
            text_block(d, (200, 850), "Each time y and z hear each other's new number, they add the link cost 1.", 34, GREY, maxw=1500)
    return p

def p_poison_rule(d, im):
    P = {"x": (300, 760), "y": (860, 460), "z": (1420, 760)}
    d.line([P["x"], P["y"]], fill=DIM, width=5); d.line([P["y"], P["z"]], fill=CYAN, width=8); d.line([P["x"], P["z"]], fill=DIM, width=5)
    gnodes(d, P, 46)
    tag(d, 1140, 640, "Z's route to X goes through Y", 28, CYAN)
    box(d, (1060, 340, 1800, 450), "Z to Y:  \"my distance to X is infinity\"", fill=PALE_RE, outline=PINK, size=34, bold=True)
    arrow(d, (1060, 395), (930, 430), PINK, 6, 20)
    text_block(d, (100, 150), "The rule", 46, PURPLE, True)
    text_block(d, (100, 220), "If Z routes through Y to get to X, Z tells Y that Z's distance to X is infinite.", 38, INK, maxw=1500)
    box(d, (100, 900, 1820, 990), "A lie on purpose: Y must never be tempted to route to X through Z, because that path goes straight back through Y.", fill=CARD, outline=DIM, size=32)

def p_ring_loop(d, im):
    P = {"a": (560, 460), "b": (1160, 460), "c": (860, 860)}
    gnodes(d, P, 46)
    box(d, (100, 300, 340, 400), "X (down!)", fill=PALE_RE, outline=RED, size=34, bold=True)
    d.line([(340, 350), (510, 440)], fill=RED, width=5)
    def off(p, q, o):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        return (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o, q[1] + ny * o)
    pairs = [("a", "b"), ("b", "c"), ("c", "a")]
    for p0, q0 in pairs:
        s, e = off(P[p0], P[q0], 0)
        a0 = (s[0] + (e[0] - s[0]) * 0.17, s[1] + (e[1] - s[1]) * 0.17); a1 = (s[0] + (e[0] - s[0]) * 0.83, s[1] + (e[1] - s[1]) * 0.83)
        arrow(d, a0, a1, ORANGE, 9, 24)
        s, e = off(P[p0], P[q0], 34)
        a0 = (s[0] + (e[0] - s[0]) * 0.25, s[1] + (e[1] - s[1]) * 0.25); a1 = (s[0] + (e[0] - s[0]) * 0.75, s[1] + (e[1] - s[1]) * 0.75)
        arrow(d, a0, a1, RED, 4, 14)
        mx, my = (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2
        tag(d, mx + (0 if p0 != "c" else 0), my + (-6), INF, 30, RED, BG)
        s, e = off(P[q0], P[p0], 34)
        a0 = (s[0] + (e[0] - s[0]) * 0.25, s[1] + (e[1] - s[1]) * 0.25); a1 = (s[0] + (e[0] - s[0]) * 0.75, s[1] + (e[1] - s[1]) * 0.75)
        arrow(d, a0, a1, GREEN, 4, 14)
    text_block(d, (100, 150), "A loop of THREE: a's next hop is b, b's is c, c's is a.", 38, INK, True, maxw=1700)
    box(d, (1380, 300, 1860, 520), "orange: who routes through whom\nred: poisoned advert (infinity)", fill=CARD, outline=DIM, size=26)
    box(d, (1380, 540, 1860, 640), "green: finite advert", fill=CARD, outline=GREEN, size=26, color=GREEN)
    box(d, (100, 920, 1820, 1000), "Poison goes along the loop; the numbers that keep the loop alive travel the other way. Nobody lies to the one who needs it.", fill=PALE_RE, outline=RED, size=30)

def p_lsdv(rows_shown):
    rows = [("", "Link state (LS)", "Distance vector (DV)"),
            ("What a router holds", "the whole map: all link costs", "own vector + neighbours' vectors (distances only)"),
            ("Algorithm", "Dijkstra", "Bellman-Ford"),
            ("Messages", "O(nE): every node floods to all links", "only between neighbours"),
            ("Convergence", "O(n squared) algorithm; may oscillate", "varies; routing loops; count to infinity"),
            ("Robustness (router malfunctions)", "advertises a wrong LINK cost; each router computes only its OWN table", "advertises a wrong PATH cost; others use it, errors spread: can blackhole traffic")]
    def p(d, im):
        xs = [100, 560, 1220]
        y = 230
        for i, r in enumerate(rows[:rows_shown + 1]):
            h = 70 if i == 0 else 118
            if i == 0:
                d.text((xs[1], y + 10), r[1], font=font(40, True), fill=PURPLE); d.text((xs[2], y + 10), r[2], font=font(40, True), fill=TEAL)
            else:
                box(d, (80, y, 1840, y + h), "", fill=CARD, outline=DIM, width=2)
                text_block(d, (xs[0], y + 14), r[0], 30, ORANGE, True, maxw=440)
                text_block(d, (xs[1], y + 14), r[1], 30, INK, maxw=620)
                text_block(d, (xs[2], y + 14), r[2], 30, INK, maxw=600)
            y += h + 12
    return p

def p_rip(d, im):
    R = {"A": (300, 400), "B": (800, 400), "C": (300, 800), "D": (800, 800)}
    for a, b in [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]:
        d.line([R[a], R[b]], fill=CYAN, width=8)
    gnodes(d, R, 44, {k: (PALE_PU, PURPLE) for k in R})
    subs = {"u": ("A", (160, 290)), "v": ("B", (700, 290)), "w": ("B", (940, 290)), "z": ("C", (160, 900)), "x": ("D", (940, 900)), "y": ("D", (700, 920))}
    for s, (r, c) in subs.items():
        d.line([R[r], c], fill=GREY, width=3)
        box(d, (c[0] - 28, c[1] - 24, c[0] + 28, c[1] + 24), s, fill=PALE_OR, outline=ORANGE, size=28, bold=True)
    box(d, (1150, 240, 1860, 320), "From router A to subnets", fill=PALE_RE, outline=RED, size=36, bold=True)
    y = 340
    for s, h in [("u", 1), ("v", 2), ("w", 2), ("x", 3), ("y", 3), ("z", 2)]:
        d.rounded_rectangle([1150, y, 1860, y + 70], radius=10, fill=CARD, outline=DIM, width=2)
        d.text((1200, y + 12), f"destination {s}", font=font(34, True), fill=INK)
        d.text((1620, y + 12), f"{h} hop{'s' if h > 1 else ''}", font=font(34, True), fill=ORANGE)
        y += 80
    text_block(d, (1150, 880), "Metric = number of hops. Maximum 15; 16 means unreachable.", 32, INK, maxw=700)

def p_ospf(d, im):
    # stack
    box(d, (120, 760, 900, 850), "IP", fill=PALE_PU, outline=PURPLE, size=44, bold=True, color=PURPLE)
    for x, n, c in [(120, "TCP", DIM), (400, "UDP", DIM), (680, "OSPF", ORANGE)]:
        box(d, (x, 640, x + 220, 730), n, fill=(CARD if c == DIM else PALE_OR), outline=c, size=38, bold=(c == ORANGE), color=(INK if c == DIM else ORANGE))
    text_block(d, (120, 560), "OSPF messages ride directly on IP", 32, ORANGE, True, maxw=800)
    # flooding network
    P = {"a": (1100, 300), "b": (1400, 240), "c": (1700, 360), "d": (1250, 560), "e": (1580, 600), "f": (1150, 840), "g": (1550, 880)}
    for a, b in [("a", "b"), ("b", "c"), ("a", "d"), ("b", "d"), ("d", "e"), ("c", "e"), ("d", "f"), ("e", "g"), ("f", "g")]:
        d.line([P[a], P[b]], fill=DIM, width=5)
    gnodes(d, P, 28, {"d": (PALE_OR, ORANGE)}, text={k: "R" for k in P}, size=22)
    for k in P:
        if k != "d":
            arrow(d, (P["d"][0] + (P[k][0] - P["d"][0]) * 0.3, P["d"][1] + (P[k][1] - P["d"][1]) * 0.3), (P[k][0] + (P["d"][0] - P[k][0]) * 0.22, P[k][1] + (P["d"][1] - P[k][1]) * 0.22), ORANGE, 3, 12)
    text_block(d, (1000, 150), "Flooding to the ENTIRE network", 34, ORANGE, True, maxw=800)
    text_block(d, (120, 170), "Open = the specification is public.\nAn advertisement has one entry per neighbour router.\nEvery router then has a topology map and runs Dijkstra.", 34, INK, maxw=860)

def p_arpa(step):
    """0: original; 1: more congested 20"""
    def p(d, im):
        pos = {"S": (200, 600), "A": (520, 400), "B": (980, 360), "C": (1380, 520), "M": (860, 620), "L": (520, 820), "T": (1380, 820)}
        E = [("S", "A", 3), ("S", "L", 2), ("A", "B", 2), ("A", "M", 1), ("B", "C", 1), ("M", "C", 3), ("L", "M", 1), ("M", "T", 5), ("L", "T", 20)]
        wgraph(d, pos, E, [("S", "L"), ("L", "M"), ("M", "T")], ORANGE, red=[("L", "T")], lab={frozenset("LT"): 0.5})
        gnodes(d, pos, 36)
        tag(d, 950, 875, "congested link: weight 20", 30, RED)
        text_block(d, (100, 150), "Weight = instantaneous queue length plus a constant. Recomputed periodically.", 34, INK, maxw=1700)
        if step >= 1:
            box(d, (100, 920, 1840, 1000), "The route avoids the congested link: 2 + 1 + 5 = 8 beats 2 + 20 = 22.", fill=PALE_OR, outline=ORANGE, size=30)
    return p

def p_ayalon(step):
    def p(d, im):
        d.ellipse([100, 300, 400, 460], outline=ORANGE, width=5, fill=PALE_OR); center_text(d, 250, 380, "Tel Aviv", 36, INK, True)
        d.ellipse([1500, 300, 1800, 460], outline=ORANGE, width=5, fill=PALE_OR); center_text(d, 1650, 380, "Jerusalem", 36, INK, True)
        for y, n, c in [(340, "Ayalon", RED if step in (0, 2) else GREY), (420, "Geha", RED if step == 1 else GREY)]:
            d.line([(400, y), (1500, y)], fill=c, width=(14 if c == RED else 6))
            tag(d, 950, y - 34 if n == "Ayalon" else y + 34, n, 34, INK, BG)
        if step == 0:
            text_block(d, (200, 560), "Everyone drives on Ayalon. It gets heavy.", 40, INK, True, maxw=1500)
            text_block(d, (200, 640), "Like a router with a link cost that jumps up because the queue is long.", 34, GREY, maxw=1500)
        if step == 1:
            text_block(d, (200, 560), "Radio: \"Backup at Ayalon!\" Everyone switches to Geha. Now Geha is jammed.", 40, INK, True, maxw=1500)
        if step == 2:
            text_block(d, (200, 560), "Next announcement: \"Backup at Geha!\" Everyone switches back. And so on.", 40, INK, True, maxw=1500)
            box(d, (200, 760, 1700, 940), "ARPAnet problem 1: over-reacting to congestion makes routes oscillate, and the update messages add heavy protocol overhead.", fill=PALE_RE, outline=RED, size=34)
    return p

def p_arpa2(d, im):
    pos = {"S": (300, 560), "m1": (800, 400), "m2": (1100, 400), "T": (1600, 560)}
    d.line([pos["S"], pos["T"]], fill=RED, width=12)
    tag(d, 950, 560, "20 (congested)", 34, RED)
    d.line([pos["S"], pos["m1"]], fill=ORANGE, width=9); d.line([pos["m1"], pos["m2"]], fill=ORANGE, width=9); d.line([pos["m2"], pos["T"]], fill=ORANGE, width=9)
    for lab, a, b in [("2", pos["S"], pos["m1"]), ("1", pos["m1"], pos["m2"]), ("5", pos["m2"], pos["T"])]:
        tag(d, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 36, lab, 34, ORANGE, BG)
    gnodes(d, pos, 36, text={"S": "S", "m1": "", "m2": "", "T": "T"})
    box(d, (200, 760, 1720, 960), "ARPAnet problem 2: longer paths look better than congested ones. 2 + 1 + 5 = 8 beats a single link of weight 20, so traffic takes a detour with more hops and uses more links: inefficient use of resources.", fill=PALE_OR, outline=ORANGE, size=34)

def p_timeline(d, im):
    ev = [("1969", "Original", "weight = instantaneous queue length + a constant; every node recomputes periodically", RED),
          ("1979", "New protocol", "average the link weight over time to reduce fluctuations; send updates less often to cut overhead", ORANGE),
          ("1987", "Revision", "shed traffic gradually to avoid over-reacting; upper bound on link weight so paths never get excessively long", TEAL)]
    d.line([(200, 480), (1720, 480)], fill=DIM, width=6)
    for i, (yr, n, t, c) in enumerate(ev):
        x = 340 + i * 620
        circle(d, (x, 480), 24, c, c)
        center_text(d, x, 410, yr, 48, c, True)
        box(d, (x - 280, 560, x + 280, 900), "", fill=CARD, outline=c)
        center_text(d, x, 600, n, 36, c, True)
        text_block(d, (x - 255, 650), t, 28, INK, maxw=520)

def p_recap_fwd(d, im):
    box(d, (120, 260, 840, 760), "", fill=CARD, outline=PURPLE)
    center_text(d, 480, 310, "What a router does with a packet", 38, PURPLE, True)
    for i, s in enumerate(["1. Read the destination address", "2. Look it up in the forwarding table", "3. Send it out of the matching link"]):
        d.text((160, 400 + i * 100), s, font=font(36), fill=INK)
    box(d, (960, 260, 1800, 760), "", fill=PALE_OR, outline=ORANGE)
    center_text(d, 1380, 310, "The missing piece", 38, ORANGE, True)
    text_block(d, (1000, 380), "Who fills in that table? With what rule? In this video we learn how the routers build their tables themselves, automatically, and keep them up to date when links fail.", 34, INK, maxw=760)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is lecture five, video thirteen: routing algorithms. "
      "Your laptop's packet has just reached a router, and that router has several links leaving it. How does it know which one leads toward the web server by the cheapest path? Nobody types in the answer: the routers work it out together. In this video you learn exactly how.",
      chapter="Welcome", pause=1.0),
    S(custom("Where we are", p_recap_fwd),
      "Where are we in our running story? We are in the network layer. In the last video you saw the shapes a network can take. Now take one given network of routers, and find the best path across it. "
      "We will meet two completely different ways of doing that, called link state and distance vector. We will run each by hand, step by step, see how each can go wrong, and then look at the real protocols, RIP and OSPF."),
    # ---- What you need first
    S(custom("What you need first: weighted graphs", p_cost_recap(0)),
      "Three small ideas first. One: a network of routers is a graph, with routers as nodes and links as edges. Each link has a weight, also called a cost. The cost of a path is the sum of the weights along it. "
      "Look at the two paths from S to T. Going through A costs one plus five, which is six. Going through B costs two plus two, which is four.",
      chapter="What you need first"),
    S(custom("What you need first: weighted graphs", p_cost_recap(1)),
      "The shortest path is the one with the smallest total weight, and not the one with the fewest links. Here both paths have two links, but one is cheaper. "
      "Weights are often chosen by the network operator. A fast link might get a low weight and a slow link a high weight. We will come back to who chooses them."),
    S(custom("What you need first: big-O", p_bigO),
      "Two: big-O notation, which we need for complexity. It tells you how fast the work grows as the input grows. If an algorithm takes order n squared steps, then doubling the number of routers makes it four times slower. "
      "With a thousand routers, n squared is a million steps. An algorithm that takes order n log n steps needs only about ten thousand. Keep this picture in mind for Dijkstra."),
    # ---- Routing vs forwarding
    S(custom("Intradomain routing", p_scope(0)),
      "Now slide seventeen. The Internet is made of many separately owned networks: a university, an ISP, a company. Inside one such organization the routers can all cooperate and trust each other. "
      "Routing inside a single organization is called intradomain routing. A domain is one such organization's network. The routers form a graph, and the links between them represent IP subnets, as you saw in the last video.",
      chapter="Routing vs forwarding"),
    S(custom("Intradomain routing", p_scope(1)),
      "Routing between organizations, called interdomain routing, is different, because the organizations compete and have private policies. That comes in a later lecture, with BGP. "
      "This video is only about routing inside one organization. There, one rule is enough: find the cheapest path."),
    S(custom("Routing vs forwarding", p_fwd(0)),
      "Slide eighteen separates two words that people mix up. Routing is the slow, background job: running an algorithm to work out, for every destination, which outgoing link to use. The result is stored in the router's forwarding table. "
      "Analogy: planning your trip on a map before you leave. The table lists header values, which are destination addresses, and the output link for each."),
    S(custom("Routing vs forwarding", p_fwd(1)),
      "Forwarding is the fast, per-packet job. A packet arrives with a header value, say zero one one one. The router looks it up in the table, finds output link two, and sends the packet out of link two. "
      "Analogy: at each junction, following the sign. Routing builds the table. Forwarding uses the table. Everything in this video is about routing."),
    S(custom("Shortest-path routing with static link weights", p_net8(0)),
      "Slide nineteen shows the plan. Compute shortest paths to the IP subnets, based on link weights. The weights are configured by the network operator, and the slide says we will revisit them. "
      "The result tells each router the next hop, the next router to send to, for every subnet. Here is the slide's network of eight routers, with weights on each link. Traffic enters at the left router and wants to leave at the right."),
    S(custom("Shortest-path routing with static link weights", p_net8(1)),
      "The cheapest path from the entry router goes down to the lower-left router, cost two, then to the middle router, cost one, then to the exit, cost five. The total is eight."),
    S(custom("Shortest-path routing with static link weights", p_net8(2)),
      "Check the alternatives. Through the bottom router costs two plus four plus three, which is nine. Going up and through the top-left router costs three plus one plus five, also nine. So eight wins. "
      "Notice that every router needs to know this kind of answer for every destination. How do all the routers find these paths together? That is the question of the next two chapters."),
    S(custom("Two routing schemes", p_two_schemes),
      "Slides twenty and twenty-one give the two answers. In link-state routing, routers flood information to learn the whole topology, and then each router applies Dijkstra's algorithm. This is global information: all routers have the complete map and all link costs. "
      "In distance-vector routing, a router knows only its direct neighbours and the cost to them. It runs an iterative process, exchanging information with its neighbours, using the Bellman-Ford algorithm. This is decentralized information."),
]
SCENES += pause_question(
    "A packet with header value 0111 arrives at a router. The router looks up its table and sends the packet out of link 2. Is that routing or forwarding?",
    ["Routing", "Forwarding", "Both", "Neither"], 1,
    "Per-packet table lookup = forwarding. Routing is the algorithm that BUILT the table.",
    "Quick check. A packet arrives at a router. The router looks up the packet's header value in its table and sends it out of link two. Is that routing or forwarding?",
    "The answer is B, forwarding. A lookup done for each packet is forwarding. Routing is the background algorithm that built the table in the first place.")

SCENES += [
    # ---- Link state & Dijkstra
    S(custom("Link state: step one, flooding", p_flood(0)),
      "Let's start with link state. Slide twenty-two. The idea is that the network topology and all the link costs are known to all nodes. How? Through a link state broadcast. "
      "First, each router measures the costs of its own links, only the ones touching it. Router v here knows its four links, and nothing more.",
      chapter="Link state and Dijkstra"),
    S(custom("Link state: step two, flooding", p_flood(1)),
      "Second, router v floods a message saying: here are my links and their costs. Flooding means that every router that receives the message passes it on to all its other neighbours. Soon everyone has it. "
      "Every router does this, and so after a while everyone has the same information."),
    S(custom("Link state: every router has the map", p_flood(2)),
      "Now every router holds the same complete map, like everybody receiving the same city map. And each router computes its own best paths on this map, using Dijkstra's algorithm, on its own, without asking anyone. "
      "Dijkstra computes the least-cost paths from one node, which we call the source, to all other nodes. That gives that node's forwarding table."),
    S(custom("Dijkstra's notation", p_notation),
      "Four pieces of notation, all on slide twenty-two. c of x comma y is the cost of the link from x to y, or infinity if they are not direct neighbours. "
      "D of v is the current estimate of the cost of the path from the source to v. p of v is the predecessor, the node just before v on that path. And V prime is the set of nodes whose least-cost path is definitely known. "
      "The algorithm is iterative: after k iterations, we know the least-cost path to k destinations."),
    S(custom("Dijkstra's algorithm: the idea", p_ripple),
      "Here is the idea in plain words, with an analogy. Imagine a ripple spreading from the source, like a stone dropped in a pond. The ripple reaches the nearest node first, then the next nearest, and so on. "
      "At each step, you finalize the nearest node you have not finalized yet, and then check whether going through it gives any other node a cheaper route. Now let's read the actual pseudocode."),
    S(custom("Dijkstra's algorithm (source u)", p_code(1, 6, "Initialization. The finished set V' contains just the source u. For every node v: if v is adjacent to u, its cost estimate D(v) is the direct link cost; otherwise it is infinity.")),
      "Slide twenty-three, the pseudocode. Initialization, lines one to six. We start by saying that V prime contains only u, the source. Then, for each other node v: if v is a direct neighbour of u, set D of v to the link cost c of u comma v. If it isn't, set D of v to infinity, because we don't know any path yet."),
    S(custom("Dijkstra's algorithm (source u)", p_code(8, 10, "Loop, part 1. Pick the unfinished node w with the smallest estimate D(w). That estimate is now certain, so add w to V'.")),
      "Now the loop, lines eight to fifteen. First, find a node w, not yet in V prime, whose D of w is the minimum. Then add w to V prime. "
      "Why is it safe to finalize w? Because every other unfinished node is at least as far away, and all the weights are positive, so no detour through them could give w a shorter path."),
    S(custom("Dijkstra's algorithm (source u)", p_code(11, 14, "Loop, part 2: relax. For each unfinished neighbour v of w, compare the old estimate D(v) with going via w: D(w) + c(w,v). Keep the smaller.")),
      "Then update. For every neighbour v of w that is not finished, the new D of v is the minimum of the old D of v, and D of w plus c of w comma v. "
      "The comment on the slide says it: the new cost to v is either the old cost, or the known shortest path cost to w plus the cost from w to v. Then repeat, until every node is in V prime."),
    S(custom("Dijkstra: worked example setup", p_dijk_setup),
      "Slide twenty-four is the worked example. The source is u. The graph has six nodes, and the weights are: u to v two, u to x one, u to w five, v to x two, v to w three, x to w three, x to y one, w to y one, w to z five, y to z two. "
      "Let me run it, one row of the table at a time. Each cell shows D comma p: the cost estimate, and the predecessor. Step zero is the initialization."),
    S(custom("Dijkstra step 0: initialization", p_dijk(0)),
      "Step zero. V prime is just u. The direct neighbours of u get their link costs: v gets two via u, w gets five via u, x gets one via u. The nodes y and z are not adjacent to u, so they get infinity. "
      "Now look for the smallest estimate among the unfinished nodes. It's x, with cost one. That is the next one to finalize."),
    S(custom("Dijkstra step 1: finalize x", p_dijk(1)),
      "Step one. Add x to V prime, and the edge u to x joins the tree, in green. Now relax the neighbours of x that are not finished. "
      "For w: the old value is five. Going through x costs one plus three, which is four. Four is smaller, so w becomes four via x. For y: old value infinity. Through x it costs one plus one, which is two. So y becomes two via x. And v: through x costs one plus two, which is three, not better than two, so v stays. "
      "Now the smallest unfinished values are v and y, both at two. A tie! The slide picks y."),
    S(custom("Dijkstra step 2: finalize y", p_dijk(2)),
      "Step two. Add y. Its neighbours that are not finished are w and z. For w: the old value is four, and through y costs two plus one, which is three. Three is better, so w becomes three via y. For z: the old value is infinity; through y it costs two plus two, which is four. So z becomes four via y. "
      "The smallest unfinished estimate is now v, at two."),
    S(custom("Dijkstra step 3: finalize v", p_dijk(3)),
      "Step three. Add v, with its edge from u. The unfinished neighbours of v are w and x, but x is already finished. For w, going through v costs two plus three, which is five. That's worse than the current three, so nothing changes. "
      "The smallest unfinished estimate is now w, at three."),
    S(custom("Dijkstra step 4: finalize w", p_dijk(4)),
      "Step four. Add w, reached through y. The only unfinished neighbour of w is z. Through w, z costs three plus five, which is eight. That's worse than four, so z stays at four via y. Only z is left."),
    S(custom("Dijkstra step 5: finalize z", p_dijk(5)),
      "Step five. Add z, and everyone is in V prime. The algorithm ends. Three details to remember for an exam run. First, every row keeps all estimates from earlier rows unless they improve. Second, once a node is finalized, we never touch it again. And third, when there is a tie, any choice gives the right final costs, but say which one you picked."),
    S(custom("Dijkstra: the result", p_dijk_final),
      "The result: the least costs from u are x one, v two, y two, w three and z four. To get the forwarding table, follow the predecessors backwards. The path to z is u, x, y, z, so the next hop for z is x. "
      "The next hop for y is x, for w it is x, for x it is x, and for v it is v. This table is what u uses for forwarding."),
]
SCENES += pause_question(
    "In step 1 of the example, D(w) dropped from 5 to 4. Why?",
    ["The u-w link got cheaper", "The path u-x-w costs 1 + 3 = 4", "w was finalized", "z told w a shorter cost"], 1,
    "x was just finalized with cost 1. Relaxing x's neighbour w gives min(5, 1 + 3) = 4.",
    "Check yourself. In step one of the Dijkstra example, D of w dropped from five to four. Why?",
    "The answer is B. After finalizing x, whose cost is one, we compare going straight to w, cost five, with going through x, cost one plus three, which is four. The minimum is four. That's the update rule on line twelve.")
SCENES += [
    S(custom("Dijkstra: complexity", p_bigO),
      "Complexity, slide twenty-five. With n nodes, the straightforward implementation does n times n plus one over two comparisons in total: in the first round it looks at about n nodes, in the next at about n minus one, and so on. That adds up to order n squared. "
      "More efficient implementations, using a priority queue, get to order n log n. For a thousand routers, that's the difference between a million steps and ten thousand."),
    S(slide_image(L5, 26, "Slide 26: four small networks; each recompute flips the traffic to the other side.", "Oscillations (slide 26)"),
      "The same slide says that oscillations are possible if link weights are set dynamically, for example if the link cost is the amount of traffic the link carries. Slide twenty-six illustrates it with four small networks. "
      "Each time the routers recompute, the traffic switches to the other side, so the links that were cheap become expensive and the other way around. The route flip-flops in every round.",
      chapter=None),
    S(custom("Oscillation: why it happens", p_flip(0)),
      "Here is a simpler picture of the same effect. Cost equals traffic, and traffic goes where cost is lowest. In round one, the top route costs one and the bottom costs two, so every flow picks the top.",
      ),
    S(custom("Oscillation: why it happens", p_flip(1)),
      "Now the top route is crowded, so its cost jumps to five. At the next recomputation, every flow moves to the bottom route."),
    S(custom("Oscillation: why it happens", p_flip(2)),
      "Then the bottom is crowded, its cost jumps, and everyone moves back. The cost depends on the traffic, and the traffic follows the cost, so the routing never settles. "
      "Keep this in mind: it is the reason real networks use static weights, and it is the heart of the ARPAnet story at the end of this video."),
]

SCENES += [
    # ---- Distance vector
    S(custom("Distance vector: the idea", p_dv_intro),
      "Now the second approach: distance vector. Here nobody has the whole map. A router knows only the cost to its direct neighbours. "
      "Analogy: you are in a town and want to reach Z, but you have no map. You ask each neighbouring town how far it is to Z. One says five, one says three, one says nine. Then you add the distance to that neighbour and choose the smallest total. That is the whole idea.",
      chapter="Distance vector"),
    S(custom("Bellman-Ford equation", p_bf(0)),
      "Slide twenty-seven makes it precise. Define d sub x of y as the cost of the least-cost path from x to y. Then the Bellman-Ford equation says: d sub x of y equals the minimum, over all neighbours v of x, of c of x comma v plus d sub v of y."),
    S(custom("Bellman-Ford equation", p_bf(1)),
      "In words: to go from x to y, you must first step to one of your neighbours v. That costs c of x comma v. Then you continue from v to y as cheaply as v can, which is d sub v of y. Add the two, try every neighbour, and keep the smallest."),
    S(custom("Bellman-Ford equation", p_bf(2)),
      "This is called dynamic programming: the big problem, the best path to y, is solved by combining answers to smaller problems, the neighbours' best paths. "
      "The neighbour that gives the minimum is the next hop on the shortest path, and it goes into the forwarding table."),
    S(custom("Bellman-Ford example", p_bf_ex(0)),
      "Slide twenty-eight applies it to the same network as the Dijkstra example. We want u's least cost to z. To use the equation, we need to know what u's neighbours say about their own costs to z.",
      ),
    S(custom("Bellman-Ford example", p_bf_ex(1)),
      "Reading from the graph, the neighbour v has cost five to z, x has cost three, and w has cost three. Now try each of u's three neighbours. Through v: the link costs two, plus five, which is seven. Through x: one plus three, which is four. Through w: five plus three, which is eight."),
    S(custom("Bellman-Ford example", p_bf_ex(2)),
      "The minimum is four, achieved through x. So d sub u of z is four, the same answer Dijkstra gave. And x is u's next hop towards z. "
      "Notice what we used: only the neighbours' numbers, never the whole map. That is the distinguishing feature of distance vector."),
    S(custom("DV algorithm: what a router remembers", p_dv_state),
      "Now the actual algorithm, slides twenty-nine to thirty-one. Each node x keeps three things. The cost to each neighbour, c of x comma v. Its own estimate of the least cost to every destination y, written D sub x of y. All those estimates together form x's distance vector, D sub x. "
      "And x also keeps each neighbour's distance vector, as last received. The estimate is a guess that improves, and converges to the true least cost."),
    S(custom("DV algorithm: the basic idea", p_dv_loop(0)),
      "The basic idea: from time to time, each node sends its own distance vector estimate to its neighbours. This is asynchronous: nodes do not take turns. "
      "When x receives a new vector from a neighbour, it updates its own vector with the Bellman-Ford equation: for every destination y, D sub x of y becomes the minimum over neighbours v of c of x comma v plus D sub v of y."),
    S(custom("DV algorithm: the loop", p_dv_loop(3)),
      "Each node loops forever: wait for a change, either in a local link cost or a message from a neighbour. Recompute the estimates. If the vector changed for any destination, notify the neighbours; if not, say nothing. "
      "So it is iterative and asynchronous, since each round is triggered by a local event, and distributed, since nodes notify their neighbours only when their vector changes, and those neighbours pass it on if necessary."),
    S(custom("DV example: three nodes, time 0", p_dv3(0)),
      "Slides thirty-two and thirty-three give a full run. Three nodes in a triangle: x to y costs two, y to z costs one, x to z costs seven. "
      "Each node has a table with a row for x, y and z, and columns showing the cost to x, y and z. At time zero, each node knows only its own row, from its link costs. Node x: zero, two, seven. Node y: two, zero, one. Node z: seven, one, zero. Everything else is infinity.",
      ),
    S(custom("DV example: time 1", p_dv3(1)),
      "Now every node sends its row to its neighbours. At time one, each node's table has its neighbours' rows filled in. Node x recomputes its own row. Cost to y: the minimum of two plus zero, and seven plus one: that is two. "
      "Cost to z: the minimum of two plus one, and seven plus zero. Two plus one is three, which beats seven. So x now reaches z at cost three, through y. The change is shown in orange."),
    S(custom("DV example: time 1, other nodes", p_dv3(1)),
      "By symmetry, node z finds that its cost to x is the minimum of one plus two and seven, which is three, through y. Node y is in the middle: its own row is zero, two, one for x, y and z. Going directly is already best, so nothing changes for y."),
    S(custom("DV example: time 2, converged", p_dv3(2)),
      "At time two, x and z, whose vectors changed, send them out, and y and the others receive them. Every table is now the same: x's row is zero, two, three; y's row is two, zero, one; z's row is three, one, zero. "
      "Nothing changes any more, so nobody sends any more messages. The algorithm has converged. Notice that y never changed its own row, so it never had anything to send after the start."),
]
SCENES += pause_question(
    "Node x has neighbours y (link cost 2) and z (link cost 7). y says its cost to t is 10, z says its cost to t is 1. What does x set D_x(t) to?",
    ["8, via z", "12, via y", "1, via z", "10, via y"], 0,
    "Via y: 2 + 10 = 12. Via z: 7 + 1 = 8. The minimum is 8, so the next hop is z.",
    "Check yourself. Node x has two neighbours: y, at link cost two, and z, at link cost seven. y says its cost to t is ten. z says its cost to t is one. What does x set its estimate to t to?",
    "The answer is A, eight, via z. Through y it would be two plus ten, which is twelve. Through z it is seven plus one, which is eight. The minimum is eight, and z is the next hop. Notice that the larger link cost didn't matter: what counts is the total.")

SCENES += [
    # ---- Count to infinity
    S(custom("Link cost changes: good news", p_cti(dict(costs=(1, 1, 50), rows=[[0, 1, 2], [1, 0, 1], [2, 1, 0]], hotedge=("x", "y"),
                                                         eq="t0: y sees the cost drop 4 to 1, updates its vector, tells neighbours.\nt1: z hears it and finds a cheaper path to x, tells its neighbours.\nt2: y hears z, but y's costs do not change, so y sends nothing.",
                                                         note="Good news travels fast.", notefill=PALE_TE, noteout=TEAL))),
      "What happens when link costs change? Slides thirty-four onward use a different triangle: x to y costs four, y to z costs one, x to z costs fifty. First, good news: the cost of the link x to y drops from four to one. "
      "At time zero, y notices, updates its vector and tells its neighbours. At time one, z hears it, finds a cheaper path to x, and tells its neighbours. At time two, y hears z, but nothing changes for y, so it says nothing. Done. Good news travels fast.",
      chapter="Count to infinity"),
    S(custom("Bad news: the starting state", p_cti(dict(costs=("4 > 60", 1, 50), rows=[[0, 4, 5], [4, 0, 1], [5, 1, 0]], hotedge=("x", "y"),
                                                       eq="Each row is a node's own vector.\nx reaches y and z through y (x-y 4, then y-z 1).\nz reaches x through y: 1 + 4 = 5.",
                                                       route="Routing: x uses y for both; y uses x for x and z for z; z uses y for both.",
                                                       note="Now the cost x-y jumps from 4 up to 60.", notefill=PALE_RE, noteout=RED))),
      "Now bad news: the cost of the link x to y jumps from four up to sixty. Before the change, the vectors are: x: zero, four, five. y: four, zero, one. z: five, one, zero. "
      "So x reaches z through y, and z reaches x through y, at cost five. And the slide warns: bad news travels slowly. This is the famous count to infinity problem, and the slide says it takes forty-four iterations before the algorithm stabilizes."),
    S(custom("Bad news: all nodes recompute", p_cti(dict(costs=(60, 1, 50), rows=[[0, 51, 50], [6, 0, 1], [5, 1, 0]], hl={(1, 0)}, hotedge=("x", "y"),
                                                         eq="D_x(y) = min{60+0, 50+1} = 51\nD_x(z) = min{60+1, 50+0} = 50\nD_y(x) = min{60+0, 1+5} = 6   <- !\nD_z(x) = 5 still (z has not heard yet)",
                                                         route="LOOP: y sends traffic for x to z, and z sends it back to y.",
                                                         note="y trusts z's OLD belief that x costs 5. But z's path to x goes through y!", notefill=PALE_RE, noteout=RED))),
      "The link has changed, and x and y both notice. They recompute. Node x: to reach y it now prefers going through z, at fifty plus one, which is fifty-one. To reach z, fifty. Fine. "
      "But node y: to reach x, it compares sixty directly, with one plus five, going through z. Five is what z last said its cost to x was. So y picks six, through z. The problem: z's path to x goes through y! y is believing a number that is based on itself."),
    S(custom("Bad news: z believes y", p_cti(dict(costs=(60, 1, 50), rows=[[0, 51, 50], [6, 0, 1], [7, 1, 0]], hl={(2, 0)}, hotedge=("x", "y"),
                                                  eq="y sends its new vector to z.\nD_z(x) = min{ c(z,x) + D_x(x), c(z,y) + D_y(x) }\n         = min{ 50 + 0, 1 + 6 } = 7",
                                                  route="Infinite loop: y -> z -> y -> z ...",
                                                  note="z now routes to x via y at cost 7, and the loop is real.", notefill=PALE_RE, noteout=RED))),
      "Now z receives y's new vector. It says: my cost to x is the minimum of fifty directly, or one plus six through y, which is seven. So z picks seven, through y. Now y sends traffic for x to z, and z sends it back to y. A forwarding loop: packets for x bounce between y and z forever, until they are dropped. The slide calls it an infinite loop."),
    S(custom("Bad news: y believes z", p_cti(dict(costs=(60, 1, 50), rows=[[0, 51, 50], [8, 0, 1], [7, 1, 0]], hl={(1, 0)}, hotedge=("x", "y"),
                                                  eq="z sends its new vector to y.\nD_y(x) = min{ 60 + 0, 1 + 7 } = 8",
                                                  route="Still the loop. Each exchange raises the estimates.",
                                                  note="y and z keep pushing each other's number up.", notefill=PALE_RE, noteout=RED))),
      "Then y receives z's vector: its cost to x is the minimum of sixty directly, or one plus seven, which is eight. So y's estimate goes up to eight. Then z hears eight and goes to nine. Then y goes to ten. "
      "Each time one of them hears the other's number, it adds one. They are pushing each other's estimate up by one per message, and neither realises the truth."),
    S(custom("Counting up", p_pingpong(0)),
      "Here are the numbers. y says six, z says seven, y says eight, z says nine, and so on.",
      ),
    S(custom("Counting up", p_pingpong(3)),
      "This continues until the estimates reach the true alternative, which is the direct link between x and z of cost fifty. The count crawls up one step at a time from the old, wrong number to fifty. The slide counts forty-four iterations before it stabilizes."),
    S(custom("Bad news: finally correct", p_cti(dict(costs=(60, 1, 50), rows=[[0, 51, 50], [51, 0, 1], [50, 1, 0]], hl={(1, 0), (2, 0)}, hotedge=("x", "y"),
                                                     eq="D_y(x) = min{60+0, 1+49} = 50\nD_z(x) = min{50+0, 1+50} = 50   (direct!)\nD_y(x) = min{60+0, 1+50} = 51",
                                                     route="Final: z goes to x directly. y goes to x through z.",
                                                     note="Correct and stable.", notefill=PALE_TE, noteout=TEAL))),
      "At last: y's estimate reaches fifty, and then z compares its direct link, fifty, with going through y, which is one plus fifty, fifty-one. Direct is cheaper, so z finally routes to x directly. Then y's cost is one plus fifty, which is fifty-one, better than sixty. "
      "Everything is correct again: x, y and z all reach each other by the real cheapest paths. Notice the lesson: the number of rounds depends on the difference between the old wrong value and the true answer. If the link had jumped to ten thousand instead of sixty, it would take far more rounds."),
]
SCENES += [
    S(bullets("Count to infinity: the summary", [
        "Good news (a link gets cheaper) travels fast",
        "Bad news (a link gets worse, or dies) travels slow",
        "Cause: a node believes an estimate that secretly depends on itself",
        "Symptom: a routing loop, and estimates that creep up by 1 per message",
        "In the slide: 44 iterations before the algorithm stabilizes"], upto=None),
      "Let's summarize. Good news travels fast. Bad news travels slowly, because nodes believe each other's old numbers, which secretly depend on themselves. The symptom is a routing loop, with estimates that creep upward one message at a time. "
      "Real protocols deal with this by choosing a small maximum for infinity, as RIP does with sixteen hops, so the count stops early. Now: is there a smarter fix?"),
    S(custom("Poisoned reverse: the rule", p_poison_rule),
      "Yes, a trick called poisoned reverse, slides forty-one to forty-three. The rule: if Z routes through Y to get to X, then Z tells Y that its own distance to X is infinite. "
      "Important for the exam: this is asked as an explain question. You must state the rule, say which problem it solves, count to infinity, and whether it always works. It is a lie told on purpose. The point is that Y must never be tempted to route through Z, since that path would loop straight back through Y.",
      exam="2020 Moed B Q4.5: explain poisoned reverse; does it always work?"),
    S(custom("Poisoned reverse: rerun the example", p_cti(dict(costs=(60, 1, 50), rows=[[0, 51, 50], [51, 0, 1], [50, 1, 0]], hl={(2, 0)}, hotedge=("x", "y"), ytab=240,
                                                             eq="z routes to x via y, so z tells y:  D_z(x) = " + INF + "\nz's own value: min{1+" + INF + ", 50+0} = 50\ny: D_y(x) = min{60+0, 1+50} = 51\ny: D_y(z) = min{1+0, 60+50} = 1",
                                                             route="Converges immediately. No loop, no counting.",
                                                             note="y cannot be fooled: z's honest-looking number is replaced by infinity.", notefill=PALE_TE, noteout=TEAL))),
      "Let's rerun the bad-news example with poisoned reverse. z routes to x through y, so z tells y: my cost to x is infinity. Now y can no longer be fooled by z's old number five. "
      "Meanwhile z recomputes: through y costs one plus infinity, directly costs fifty plus zero, so z picks fifty, directly. Then y sees z's fifty and sets its cost to one plus fifty, which is fifty-one, better than sixty. "
      "The algorithm converges immediately, with no loop and no counting.",
      exam="Poisoned reverse: rule, problem solved, limits"),
    S(bullets("Will this completely solve count to infinity?", [
        "Slide 44 asks the question...",
        "Slide 45 answers: NO! What about longer loops?",
        "Poisoned reverse only breaks loops between TWO neighbours",
        "Loops through three or more nodes can still form, and then the estimates still count up"], upto=None),
      "Slide forty-four asks: will this completely solve the count to infinity problem? Slide forty-five answers: no. What about longer loops? "
      "Poisoned reverse only stops two-node loops, where two neighbours each route through the other. Loops through three or more nodes can still form. The slide gives no example, so the next picture is my own illustration, flagged as not from the slides."),
    S(custom("Why longer loops fool it (my illustration)", p_ring_loop),
      "Suppose messages cross in flight and a loop forms among three nodes: a's next hop towards the dead destination X is b, b's is c, and c's is a. Poisoned reverse tells each node to send infinity only to its own next hop. So a tells b infinity, b tells c infinity, and c tells a infinity. These are the red arrows. "
      "But the numbers that keep the loop alive are the finite ones, in green, going the other way: b tells a a finite cost, c tells b a finite cost, a tells c a finite cost. Each node believes its next hop, and nobody is poisoned.",
      exam="Does it always work? No: loops of 3 or more nodes"),
    S(bullets("The longer loop, in words (my own reasoning)", [
        "a believes: my cost = 1 + b's cost",
        "b believes: my cost = 1 + c's cost",
        "c believes: my cost = 1 + a's cost",
        "Every lap round the loop adds 3 to all of the estimates",
        "No node is the next hop of the one that advertises to it, so no poison is ever sent where it is needed",
        "The counting continues until some alternative path wins, or a maximum cost (like RIP's 16) is reached"], upto=None),
      "Spelled out: a thinks its cost is one plus b's cost. b thinks its cost is one plus c's. c thinks its cost is one plus a's. So each lap around the loop raises every estimate by three, and the counting goes on. "
      "A poison message is only sent from a node to its own next hop, and here every node's advertisement to the node that uses it is finite. So poisoned reverse never triggers. "
      "If the exam asks for a counterexample, draw a loop of three nodes like this and explain it. The conclusion to write: poisoned reverse does not always solve count to infinity."),
]
SCENES += pause_question(
    "Router Z routes to X through router Y. Under poisoned reverse, what does Z tell Y about its own distance to X?",
    ["The true distance", "Infinity", "Zero", "Nothing at all"], 1,
    "Z advertises distance infinity to Y, so Y never routes to X via Z. (It does not help with loops of three or more nodes.)",
    "Check yourself. Router Z routes to X through router Y. With poisoned reverse, what does Z tell Y about its own distance to X?",
    "The answer is B: infinity. Z deliberately tells Y that it cannot reach X, so that Y will never try to send traffic for X via Z. Remember that this only prevents two-node loops.")

SCENES += [
    # ---- LS vs DV
    S(custom("Link state vs distance vector: what each router holds", p_lsdv(1)),
      "Now slide forty-six, the comparison. First, what does a router hold? A link-state router holds the whole map: every link cost in the network. It computes its paths with Dijkstra. "
      "A distance-vector router holds only distances: its own vector, plus the vectors it received from its neighbours. It never sees the topology, and it uses Bellman-Ford. "
      "Important for the exam: this is the classic 'what does a DV router hold, what do its messages contain, who gets them' question.",
      chapter="LS vs DV", exam="2017, 2019, 2023 A/B: LS vs DV"),
    S(custom("Link state vs distance vector: algorithms and messages", p_lsdv(3)),
      "Algorithm: Dijkstra for link state, Bellman-Ford for distance vector. Messages: in link state, with n nodes and E links, order n times E messages are sent, since each node's broadcast is flooded to all links. "
      "In distance vector, nodes exchange messages only between neighbours, but the convergence time varies."),
    S(custom("Link state vs distance vector: speed and robustness", p_lsdv(5)),
      "Speed of convergence: in link state, the algorithm has order n squared run time, and may oscillate if weights depend on traffic. In distance vector, the convergence time varies, and there may be routing loops and the count-to-infinity problem. "
      "Robustness: what if a router malfunctions? In link state, a node can advertise an incorrect link cost, but each node computes only its own table, so the damage is limited. "
      "In distance vector, a node can advertise an incorrect path cost, and since every table is used by others, errors propagate through the network and can blackhole traffic. Blackholing means that packets simply disappear.",
      exam="Robustness and convergence: LS vs DV"),
    S(bullets("How to answer the exam question", [
        "Information: LS = global (whole map, flooded to all). DV = decentralized (neighbours only)",
        "Algorithm: LS = Dijkstra on the map. DV = Bellman-Ford with neighbours' vectors",
        "A DV router holds: its own vector + each neighbour's vector; it SENDS only its own vector, only to neighbours",
        "Examples: LS = OSPF, DV = RIP",
        "Weaknesses: LS oscillation, flooding cost. DV count to infinity, loops, error spreading"], upto=None),
      "To answer an exam question on this, write four things. The information: global for link state, decentralized for distance vector. The algorithm: Dijkstra versus Bellman-Ford. What a distance-vector router holds: its own vector and its neighbours' vectors, and it sends only its own vector, only to its neighbours. "
      "Give an example of each: OSPF for link state and RIP for distance vector. And, if asked, the weaknesses."),
]
SCENES += [
    # ---- Protocols and history
    S(custom("RIP: Routing Information Protocol", p_rip),
      "Now two real protocols. RIP, slide forty-seven. It is a distance vector algorithm, included in the BSD-UNIX distribution in 1982. Its metric is the number of hops, with a maximum of fifteen hops. "
      "Look at the table from router A. To subnet u, attached to A itself, one hop. To v and w, attached to B, two hops. To z, two hops. To x and y, attached to D, three hops. Notice that the hops count the subnet at the end. "
      "That maximum of fifteen is RIP's answer to count to infinity: sixteen means infinity.",
      chapter="Protocols and history", exam="2019 Moed A Q4.1: where RIP is used"),
    S(custom("OSPF: Open Shortest Path First", p_ospf),
      "OSPF, slide forty-eight, stands for Open Shortest Path First. Open means that the specification is publicly available. It uses the link state algorithm: link state packets are disseminated, every node builds a topology map, and routes are computed with Dijkstra's algorithm. "
      "An OSPF advertisement carries one entry per neighbour router. Advertisements are disseminated to the entire network by flooding, and they are carried in OSPF messages directly over IP, rather than over TCP or UDP."),
    S(custom("ARPAnet routing, 1969", p_arpa(0)),
      "The last topic of this video is a story, slides fifty to fifty-two: the history of routing in the ARPAnet, the ancestor of the Internet. The original routing, from 1969, used shortest-path routing with dynamic link weights. "
      "The weight of a link was its instantaneous queue length plus a constant, and every node updated its distance computation periodically. The idea sounds smart: avoid congested links automatically.",
      ),
    S(custom("ARPAnet routing, 1969", p_arpa(1)),
      "On the slide, the link at the bottom is congested, so its weight is twenty. The route from the entry to the exit avoids it, and takes the path through the middle router, with cost eight. So far so good. But there were problems."),
    S(custom("ARPAnet problem 1: over-reacting", p_ayalon(0)),
      "Problem one: over-reacting to congestion. The slide uses an Israeli analogy. Tel Aviv and Jerusalem are joined by two roads, Ayalon and Geha. Everyone drives on Ayalon, and it gets heavy.",
      ),
    S(custom("ARPAnet problem 1: over-reacting", p_ayalon(1)),
      "The radio announces: backup at Ayalon! Everyone switches to Geha, and now Geha is jammed. The slide's caption: a backup at Ayalon announcement triggers congestion at Geha."),
    S(custom("ARPAnet problem 1: over-reacting", p_ayalon(2)),
      "Then comes the announcement: backup at Geha! Everyone switches back. In a network, this is the oscillation we saw earlier, and the constant stream of update messages creates high protocol overhead."),
    S(custom("ARPAnet problem 2: longer paths", p_arpa2),
      "Problem two: longer paths appear better than congested paths. With a congested direct link of weight twenty, a detour with weights two, one and five looks cheaper, at a total of eight. "
      "So traffic is steered onto longer paths with more hops, which uses more links in total. That's inefficient use of resources."),
    S(custom("Evolution of ARPAnet routing", p_timeline),
      "The protocol evolved, slide fifty-two. In 1979 a new protocol averaged the link weight over time to reduce fluctuations, and reduced the frequency of updates to cut the protocol overhead. "
      "In 1987 came a revision: shed traffic gradually to prevent over-reaction to congestion, and put an upper bound on the link weight to avoid excessively long paths. "
      "The lesson: setting weights dynamically from traffic is dangerous. That is why this video assumed static weights, configured by the operator, and why the next video asks how to choose them well."),
    S(bullets("Common mix-ups", [
        "Routing builds the table; forwarding uses it for each packet",
        "LS routers flood the MAP (link costs). DV routers share distances, only with neighbours",
        "Dijkstra needs ALL link costs. Bellman-Ford needs only neighbours' vectors",
        "Dijkstra's V' only grows; once a node is in V' its cost never changes",
        "Count to infinity is a distance-vector problem, not a link-state one",
        "Poisoned reverse = tell the next hop 'my distance is infinity'. It fixes 2-node loops only",
        "RIP = DV, max 15 hops. OSPF = LS, runs directly over IP"], upto=None),
      "Let's collect the common mix-ups. Routing builds the table and forwarding uses it. Link-state routers flood the map, while distance-vector routers share distances only with neighbours. "
      "Dijkstra needs all the link costs. Bellman-Ford needs only the neighbours' vectors. Once a node is finalized in Dijkstra, its cost never changes. Count to infinity is a distance-vector problem. "
      "Poisoned reverse fixes only two-node loops. And RIP is distance vector with a maximum of fifteen hops, while OSPF is link state and runs directly over IP.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Intradomain routing: find least-cost paths inside one organization. Routing builds the forwarding table; forwarding uses it",
        "Link state: flood the whole map, run Dijkstra. O(n squared), may oscillate",
        "Distance vector: neighbours trade vectors, Bellman-Ford: D_x(y) = min over v of { c(x,v) + D_v(y) }",
        "DV problem: count to infinity. Poisoned reverse fixes 2-node loops only",
        "RIP = DV (max 15 hops). OSPF = LS, over IP. ARPAnet: dynamic weights oscillated"], upto=None),
      "Let's summarize. Intradomain routing finds least-cost paths inside one organization. Routing builds the forwarding table, and forwarding uses it for each packet. "
      "Link state floods the whole map and runs Dijkstra. Distance vector has neighbours trade their vectors, using the Bellman-Ford equation. Distance vector suffers from count to infinity, and poisoned reverse fixes only two-node loops. "
      "RIP is a distance-vector protocol, OSPF is a link-state protocol, and the ARPAnet showed the danger of setting weights dynamically."),
    S(bullets("Answer from memory before video 14", [
        "1. Run Dijkstra on a small graph, writing the D(v), p(v) table.",
        "2. Write the Bellman-Ford equation and explain count to infinity with the 4 / 1 / 50 triangle.",
        "3. Compare link state and distance vector: information, algorithm, messages, robustness.",
        "Then try the questions under this video on the course website."], upto=None),
      "Before video fourteen, close your notes and do these three things out loud. First, run Dijkstra on a small graph. Second, write the Bellman-Ford equation and explain count to infinity. Third, compare link state and distance vector. "
      "Then try the questions under this video on the course website. "
      "In the next video, we step up from picking routes to managing traffic: how to choose link weights, and how to split the load. See you there."),
]

QUESTIONS = [
    {"q": "What is the difference between routing and forwarding?",
     "options": ["They are the same thing", "Routing builds the forwarding table; forwarding looks up each packet in it", "Forwarding builds the table; routing sends packets", "Routing is between organizations, forwarding is inside one"],
     "answer": 1, "explain": "Routing is the algorithm (slow, background) that computes the table. Forwarding is the per-packet lookup."},
    {"q": "In Dijkstra's algorithm, what does the set V' contain?",
     "options": ["All nodes", "Nodes whose least-cost path from the source is definitively known", "The neighbours of the source", "Nodes with infinite cost"],
     "answer": 1, "explain": "V' holds the finished nodes. After k iterations, we know the least-cost path to k destinations."},
    {"q": "What is the complexity of the straightforward implementation of Dijkstra with n nodes?",
     "options": ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"],
     "answer": 2, "explain": "n(n+1)/2 comparisons = O(n^2). Better implementations (priority queue) reach O(n log n)."},
    {"q": "In the lecture's Dijkstra example (source u), what is the least cost from u to z, and what is the first hop?",
     "options": ["4, via x", "5, via w", "4, via v", "3, via y"],
     "answer": 0, "explain": "Path u-x-y-z costs 1 + 1 + 2 = 4; the first hop is x."},
    {"q": "Which statement is the Bellman-Ford equation?",
     "options": ["d_x(y) = max over v of { c(x,v) + d_v(y) }", "d_x(y) = min over v of { c(x,v) + d_v(y) }", "d_x(y) = sum over v of c(x,v)", "d_x(y) = min over v of c(x,v)"],
     "answer": 1, "explain": "The least cost from x to y = the minimum, over neighbours v of x, of (cost to v + v's least cost to y)."},
    {"q": "What does a distance-vector router hold and send?",
     "options": ["It holds the whole map and floods it", "It holds its own vector and its neighbours' vectors, and sends only its own vector to its neighbours", "It holds only its own links and sends them to everyone", "It holds nothing and asks a server"],
     "answer": 1, "explain": "DV routers keep their own distance vector plus each neighbour's vector, and send only their own vector, only to neighbours. (Like 2023 Moed A, Q1.4.)", "exam": True},
    {"q": "In the 4 / 1 / 50 triangle, link x-y rises from 4 to 60. Why does y first set D_y(x) = 6?",
     "options": ["The y-x link costs 6", "y uses z's old belief that x costs 5, which actually goes through y itself", "y adds 1 to 5 by mistake", "The x-z link costs 6"],
     "answer": 1, "explain": "D_y(x) = min{60, 1 + D_z(x)} and z still says 5. But z's path to x goes through y, so y relies on a stale number that depends on itself: the start of count to infinity."},
    {"q": "Poisoned reverse: if Z routes through Y to reach X, what does Z tell Y?",
     "options": ["Its true distance to X", "That its distance to X is infinite", "That X is down", "Nothing"],
     "answer": 1, "explain": "Z advertises infinity to Y so Y never routes to X via Z. It stops two-node loops only. (Like 2020 Moed B, Q4.5.)", "exam": True},
    {"q": "Which is a TRUE statement about link state (LS) vs distance vector (DV)?",
     "options": ["LS routers flood the whole map; each computes only its own table", "DV needs the full map", "Only LS suffers count to infinity", "In DV each router computes everyone's table"],
     "answer": 0, "explain": "In LS each router has the global map and computes only its own table, so a wrong advert affects less. In DV, tables are used by others, so errors spread. (Like 2017, 2019, 2023 A/B.)", "exam": True},
    {"q": "Which protocol is link-state and runs directly over IP (not TCP or UDP)?",
     "options": ["RIP", "OSPF", "BGP", "DNS"],
     "answer": 1, "explain": "OSPF is link-state: flooding, a topology map at each node, Dijkstra. RIP is distance vector (max 15 hops)."},
    {"q": "Compare link-state and distance-vector routing: information, algorithm, messages, and robustness. Give an example protocol of each.",
     "open": True,
     "explain": "LS: global information (whole map flooded to all routers), each router runs Dijkstra, O(nE) messages, O(n^2) runtime and possible oscillations, a router may advertise a wrong LINK cost but computes only its own table. Example: OSPF. DV: decentralized (a router knows only neighbours and costs), Bellman-Ford with neighbours' vectors, messages only between neighbours, convergence varies, routing loops and count to infinity, a wrong PATH cost spreads and can blackhole traffic. Example: RIP. (Like 2017 Q4.1, 2019 Moed B Q4.1, 2023 A Q1.4, 2023 B Q1d.)", "exam": True},
    {"q": "Explain poisoned reverse: the rule, the problem it solves, and whether it always works. Give a counterexample if not.",
     "open": True,
     "explain": "Rule: if Z routes through Y to reach X, Z tells Y that Z's distance to X is infinite. It solves the count-to-infinity between two neighbours (the 4/1/50 example converges at once). It does NOT always work: with a loop of three or more nodes a -> b -> c -> a, each node sends infinity only to its next hop, while the finite numbers that sustain the loop travel the other way, so the estimates still count up. (Like 2020 Moed B, Q4.5. Counterexample derived, not on the slides.)", "exam": True},
]

EXAM_FOCUS = [
    "Compare link state and distance vector: information (global vs neighbours), algorithm (Dijkstra vs Bellman-Ford), what a DV router holds and sends, robustness, with an example protocol each.",
    "Poisoned reverse: state the rule, the problem it solves (count to infinity), and show it does not always work (loops of 3+ nodes).",
    "Be able to run Dijkstra and the distance-vector tables by hand, writing every iteration. No past exam in the folder asks for this numerically, but a new examiner might.",
    "RIP (distance vector, max 15 hops) vs OSPF (link state, runs over IP).",
]

EXAM_PRACTICE = [
    "2017 Moed B, Question 4 item 1 (exam/67594_2017_1_2_1.pdf): main difference between routing with global information (link state) and decentralized information (distance vector); give an example of each.",
    "2019 Moed A, Question 4 item 1 (exam/67594_2019_1_1_1.pdf): match protocols (including RIP) to the layer where they are used.",
    "2019 Moed B, Question 4 item 1(d) (exam/67594_2019_1_2_1.pdf): explain how Link State works and what it is for.",
    "2020 Moed B, Question 4 item 5 (exam/67594_2020_1_2_1.pdf): explain poisoned reverse and what problem it solves; does it always solve it? (counterexample: loops of 3+ nodes).",
    "2023 Moed A, Question 1 item 4 (exam/67594_2023_1_1_1.pdf): what does a DV router hold, what do the messages contain, who receives them; official solution: exam/exam - solved/Exam_2023A_-_solution.pdf.",
    "2023 Moed B, Question 1 item (d) (exam/67594_2023_1_2_1.pdf): difference between link state and distance vector; official solution: exam/exam - solved/Exam 2023B - solution (1).pdf.",
]

CHEATSHEET = [
    "Routing = algorithm that builds the forwarding table. Forwarding = per-packet lookup in the table.",
    "Intradomain = inside one organization. Interdomain (BGP) = between organizations, later.",
    "Link state: flood link costs, every router has the full map, runs Dijkstra. Global information.",
    "Dijkstra: V'={u}; D(v)=c(u,v) or infinity; repeat: pick w not in V' with min D(w), add to V', D(v)=min(D(v), D(w)+c(w,v)). O(n^2), O(n log n) with a heap.",
    "Dijkstra example (source u): x1, v2, y2, w3, z4; next hop for everything but v is x.",
    "Distance vector: d_x(y) = min over neighbours v of { c(x,v) + d_v(y) } (Bellman-Ford). Router keeps own vector + neighbours' vectors, tells neighbours only when its vector changes.",
    "DV 3-node example (x-y 2, y-z 1, x-z 7): converges to x [0,2,3], y [2,0,1], z [3,1,0].",
    "Good news travels fast; bad news slow: count to infinity (4/1/50 triangle, x-y to 60: 44 iterations).",
    "Poisoned reverse: if Z routes to X via Y, Z tells Y its distance to X is infinity. Only fixes loops of 2 nodes.",
    "LS vs DV: messages O(nE) vs neighbours only; O(n^2)+oscillation vs loops+count to infinity; wrong LINK cost vs wrong PATH cost (errors spread, blackhole).",
    "RIP: DV, hop count, max 15. OSPF: LS, Dijkstra, flooding, runs directly over IP.",
    "ARPAnet 1969: weight = queue length + constant: oscillation + longer paths look better. Fixes in 1979 and 1987.",
]
