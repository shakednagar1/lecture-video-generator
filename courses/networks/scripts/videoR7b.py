from engine import *
from PIL import Image, ImageDraw
import math

NEW = "Recitations/Week 7 Recap (26 Nov).pdf"
OLD = "Recitations/Week 7 Recap.pdf"
EXB = "exam/67594_2025_1_2_1.pdf"
SOLB = "exam/exam - solved/moed-b-sol.pdf"

VIDEO = {
    "id": "vR7b-week7-recap-layer3",
    "number": 11.5,
    "label": "R7b",
    "lecture": 4,
    "lecture_title": "Week 7 Recap",
    "group": "Recitation 7",
    "title": "Week 7 Recap: Layer 3 problems (switching, STP, DHCP, ARP, DNS)",
    "subtitle": "A problem-solving session on both versions of the recap: switching, spanning trees, DHCP relay, ARP, the full message table, and DNS caching, step by step",
    "source": "Week 7 Recap, both versions (23 Nov and 26 Nov)",
    "recitation": "Week 7 Recap",
}

# ---------------- helpers ----------------
def calc(title, lines, upto=None, note=None, y0=200, gap=16):
    """lines: list of (text, colour, size). Reveals the first `upto` lines."""
    def p(d, im):
        y = y0
        n = len(lines) if upto is None else upto
        for i, (t, c, s) in enumerate(lines[:n]):
            active = upto is not None and i == n - 1
            col = c if (upto is None or active or c != INK) else GREY
            y = text_block(d, (110, y), t, int(s * 1.12), col, bold=active or c in (ORANGE, GREEN, PINK), maxw=1700) + gap
        if note:
            box(d, (100, 870, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=34)
    return custom(title, p)

def try_it(n, hint, say, steps="Use the method: first the destination MAC, then each switch in turn."):
    def p(d, im):
        box(d, (200, 250, W - 200, 470), "", fill=PALE_PU, outline=PURPLE, width=4)
        center_text(d, 960, 330, "Pause and try it", 78, PURPLE, True)
        center_text(d, 960, 420, f"{n}: pen and paper, a few minutes.", 40, INK)
        text_block(d, (260, 540), steps, 40, GREY, maxw=1400)
        box(d, (200, 740, W - 200, 930), "Hint: " + hint, fill=PALE_TE, outline=TEAL, size=38, color=TEAL)
    return Scene(custom(f"{n}: your turn", p), say, None, 6.0)

def takeaway(n, text, say):
    def p(d, im):
        center_text(d, 960, 330, "TAKEAWAY PATTERN", 52, ORANGE, True)
        box(d, (160, 440, W - 160, 800), text, fill=PALE_OR, outline=ORANGE, size=44, color=INK, bold=True)
    return Scene(custom(f"{n}: the pattern", p), say)

FILL = {"DHCP": (PALE_PU, PURPLE), "ARP": (PALE_TE, TEAL), "DNS": (PALE_OR, ORANGE), "DATA": (PALE_RE, RED), None: None}

def table(title, head, colw, rows, upto=None, size=28, note=None, y0=215, rowh=None, kinds=None, x0=100):
    """kinds: optional list of FILL keys per row. The newest revealed row is orange."""
    size = int(size * 1.12)
    def p(d, im):
        rh = rowh or int(size * 1.75)
        y = y0
        xx = x0
        for c, h in enumerate(head):
            d.text((xx + 10, y + 6), h, font=font(size, True), fill=PURPLE)
            xx += colw[c]
        y += rh
        d.line([(x0, y - 4), (x0 + sum(colw), y - 4)], fill=PURPLE, width=3)
        n = len(rows) if upto is None else upto
        for i, row in enumerate(rows[:n]):
            active = upto is not None and i == n - 1
            k = FILL[kinds[i]] if kinds else None
            if k:
                d.rounded_rectangle([x0 - 4, y - 2, x0 + sum(colw), y + rh - 6], radius=8, fill=k[0])
            xx = x0
            for c, cell in enumerate(row):
                col = ORANGE if active else (k[1] if (k and c == 1) else INK)
                s = size
                while d.textlength(str(cell), font=font(s, active)) > colw[c] - 14 and s > 18:
                    s -= 1
                d.text((xx + 10, y + (rh - s) / 2 - 6), str(cell), font=font(s, active), fill=col)
                xx += colw[c]
            y += rh
        if note:
            box(d, (100, max(y + 12, 870), W - 100, 1000), note, fill=CARD, outline=ORANGE, size=32)
    return custom(title, p)

def chips(title, groups, legs, lines=None, note=None, y0=215):
    """LAN chips. groups: [(label, [letters])]; legs: [(set, colour, text)] (heard sets)."""
    def p(d, im):
        cw, gap, ggap = 100, 14, 90
        total = sum(len(g[1]) for g in groups) * (cw + gap) + ggap * (len(groups) - 1) - gap
        x = (W - total) // 2
        for label, letters in groups:
            gx0 = x
            for L in letters:
                col = None
                for s, c, _ in legs:
                    if L in s:
                        col = c
                fill = {PINK: (80, 30, 60), CYAN: (14, 60, 84), GREEN: (20, 70, 55), ORANGE: PALE_OR}.get(col, CARD)
                d.rounded_rectangle([x, y0 + 40, x + cw, y0 + 40 + cw], radius=16, fill=fill, outline=col or DIM, width=5 if col else 2)
                center_text(d, x + cw / 2, y0 + 40 + cw / 2, L, 52, col or DIM, True)
                x += cw + gap
            center_text(d, (gx0 + x - gap) / 2, y0 + 15, label, 28, GREY)
            x += ggap - gap
        # legend
        ly = y0 + 165
        lx = 140
        for s, c, t in legs:
            d.rounded_rectangle([lx, ly, lx + 34, ly + 34], radius=6, fill=c)
            d.text((lx + 48, ly - 2), t, font=font(32), fill=INK)
            lx += 80 + int(d.textlength(t, font=font(32))) + 40
        if lines:
            yy = y0 + 235
            for t, c, sz in lines:
                yy = text_block(d, (120, yy), t, int(sz * 1.12), c, maxw=1680, bold=(c in (ORANGE, GREEN, PINK))) + 12
        if note:
            box(d, (100, 880, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=34)
    return custom(title, p)

def dashed(d, p0, p1, col, w=5, dash=16):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(1, int(L // (dash * 2)))
    for i in range(n + 1):
        a = i / (n + 0.5)
        b = min(1.0, a + 0.5 / (n + 0.5))
        d.line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a), (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], fill=col, width=w)

# ---- the old recap's two-subnet network (10.14.x) ----
N10 = {"S9": (250, 600), "S5": (520, 440), "S7": (520, 760), "S2": (790, 600), "R": (960, 600), "S1": (1130, 600),
       "S4": (1400, 440), "S6": (1400, 760), "S8": (1670, 600)}
H10 = {"A": ("S9", (130, 450)), "B": ("S7", (520, 920)), "C": ("S8", (1790, 450)), "D": ("S6", (1400, 920))}
E10 = [("S2", "S5"), ("S2", "S7"), ("S5", "S9"), ("S7", "S9"), ("S5", "S7"),
       ("S1", "S4"), ("S1", "S6"), ("S4", "S8"), ("S6", "S8"), ("S4", "S6")]
BLOCK10 = {("S5", "S7"): "S7", ("S7", "S9"): "S9", ("S4", "S6"): "S6", ("S6", "S8"): "S8"}

def p_net10(mode="plain", path=None, note=None, roots=False):
    path = path or []
    pe = set(path) | set((b, a) for a, b in path)
    def p(d, im):
        center_text(d, 520, 262, "Subnet 10.14.1.0/24", 34, CYAN, True)
        center_text(d, 1460, 262, "Subnet 10.14.2.0/24", 34, CYAN, True)
        for a, b in E10:
            pa, pb = N10[a], N10[b]
            if mode == "plain":
                d.line([pa, pb], fill=GREY, width=4)
                continue
            st = "on"
            blk = BLOCK10.get((a, b))
            if mode == "fail":
                if (a, b) == ("S2", "S7"):
                    st = "dead"
                elif (a, b) == ("S5", "S7"):
                    blk = None
            if st == "dead":
                dashed(d, pa, pb, DIM, 3)
                mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
                center_text(d, mx, my, "X", 54, RED, True)
            elif blk:
                dashed(d, pa, pb, RED, 5)
                q = pb if blk == b else pa
                o = pa if blk == b else pb
                bx, by = q[0] + (o[0] - q[0]) * 0.28, q[1] + (o[1] - q[1]) * 0.28
                d.ellipse([bx - 14, by - 14, bx + 14, by + 14], fill=(73, 40, 52), outline=RED, width=4)
            else:
                d.line([pa, pb], fill=ORANGE if (a, b) in pe else GREEN, width=9 if (a, b) in pe else 6)
        r = N10["R"]
        d.polygon([(r[0], r[1] - 40), (r[0] + 40, r[1]), (r[0], r[1] + 40), (r[0] - 40, r[1])], fill=PALE_OR, outline=ORANGE)
        center_text(d, r[0], r[1], "R", 34, INK, True)
        d.line([N10["S2"], r], fill=GREEN if mode != "plain" else GREY, width=5)
        d.line([r, N10["S1"]], fill=GREEN if mode != "plain" else GREY, width=5)
        for n, (x, y) in N10.items():
            if n == "R":
                continue
            isroot = roots and n in ("S2", "S1")
            d.rounded_rectangle([x - 50, y - 32, x + 50, y + 32], radius=10, fill=PALE_OR if isroot else CARD, outline=ORANGE if isroot else PURPLE, width=4)
            center_text(d, x, y, n, 36, INK, True)
        for h, (sw, (x, y)) in H10.items():
            d.line([N10[sw], (x, y)], fill=GREY, width=3)
            circle(d, (x, y), 36, fill=PALE_TE, outline=TEAL, width=4, text=h, size=34)
    return p

# ---- chips groups ----
G_L2 = [("Left of R0 (R0 port 3)", ["A", "B", "C", "X", "Y", "Z"]), ("Right of R0 (R0 port 2)", ["D", "E"])]
G_Q1 = [("Left tree (root S6)", list("ABCDEFG")), ("Right tree (root S1)", list("HIJKLM"))]

def S(draw, say, **kw):
    return Scene(draw, say, **kw)

SCENES = []
A = SCENES.append

# =====================================================================
#  SCENES
# =====================================================================
A(S(title_card(VIDEO),
    "Welcome. This is recitation seven, part B. It is a problem-solving session. In part A you did the shared-channel problems of the Week Seven recap. "
    "Here we do everything from the recap that belongs to layers two and three: learning switches, the spanning tree, subnets, DHCP, ARP and DNS. "
    "The recap exists in two versions, one from the twenty-third of November and a corrected one from the twenty-sixth. You need both, so we solve both. "
    "Each problem follows the same rhythm: the question, a pause so that you can try it, a step-by-step solution, and the pattern to take away.",
    chapter="Welcome", pause=1.0))

A(S(bullets("Where we are, and the plan", [
    "Hook: a new laptop joins a network and loads a page. Which exact messages cross which cables?",
    "Layer 2 and 3: switches, STP, router, DHCP, ARP; plus DNS from layer 7",
    "Video 11 gave you the method for Question 1 of the exam; this video drills it",
    "Next, video 12 moves on to network shapes and topologies",
    "Each problem: question, Pause and try it, solution, takeaway"]),
    "Here is the hook. A new laptop joins a network and loads a web page. Which exact messages cross which cables, and which cables hear them? "
    "That one question is the heart of Question one in almost every exam. Video eleven gave you the method for it. This video is the drill. "
    "We solve every layer two and layer three problem in the recap. When the next video starts, it will move on to network shapes and topologies, but only after you can do this."))

A(S(bullets("Two versions of the recap", [
    "OLD, 23 Nov: 57 numbered slides (83 PDF pages, answers revealed step by step): a 10.14.x two-subnet network, gateway ARP, DHCP relay, DNS timeline",
    "NEW, 26 Nov: 82 slides: week-6 problems, then Q1 on a big network, then DNS Q2A and Q2B",
    "NEW Question 1 is the SAME network and the same answers as 2025 Moed B, Question 1",
    "Where they disagree (claim F about switch 11), the NEWEST version (26 Nov) is the one to follow; confirm with the TA",
    "We flag every disagreement, and we say which version to follow"]),
    "There are two versions. The old one, from the twenty-third of November, has fifty-seven numbered slides, in eighty-three PDF pages, because answers appear step by step. Its layer three half uses a small network with two subnets, ten dot fourteen dot one and ten dot fourteen dot two. "
    "The new one, from the twenty-sixth, has eighty-two slides. It brings back the week-six problems, then a big Question one, then two DNS questions. "
    "Here is a very important fact. The new Question one is the same network, with the same frames and the same answers, as Question one of the 2025 Moed B exam. We checked every answer against the official solution. "
    "Where the two versions disagree, we say so clearly. The rule is: follow the newest version, the one from the twenty-sixth, and confirm with the teaching assistant.", exam="NEW Q1 = 2025 Moed B Q1"))

A(S(bullets("Already solved in full elsewhere", [
    "/27 subnet arithmetic (192.168.12.110/27): video 8",
    "The 12-row YouTube message table (week-6 Problem 1): video 8",
    "DNS iterative resolution and the TTL timeline (t = 90, 150, 650 s): video 9",
    "Six-frame item on the 2025 Moed A and 2023 Moed A networks: videos 6, 7 and 11",
    "Here: only a short recap of those, and full solutions of everything else"]),
    "To avoid repeating ourselves, here is what is already solved in full in earlier videos. The slash twenty-seven subnet example and the twelve-row YouTube table are in video eight. "
    "The DNS iterative resolution and the cache timeline are in video nine. The six-frame questions on other exam networks are in videos six, seven and eleven. "
    "In this video each of those gets only a short recap. Everything else gets a full solution, so you will see something new here even if you watched those videos."))

A(S(bullets("What you need first: the rules", [
    "Learning switch: learn the SOURCE port; destination known elsewhere: send only there; known on the arrival port: drop; unknown or broadcast: flood",
    "STP: lowest ID is root; each other switch has one root port; each LAN has one designated switch; the rest are blocked",
    "Layer 3: same subnet means the destination's MAC; different subnet means the gateway's MAC; IP addresses never change, MACs change at every router",
    "ARP request is a broadcast and ARP reply is unicast; routers do not forward broadcasts",
    "Tables: the switch maps MAC to port; the host ARP cache maps IP to MAC"]),
    "Here are the rules you need. A learning switch learns the source port of every frame. If the destination is known on another port, it sends only there. If it is known on the port the frame came from, it drops. If it is unknown or a broadcast, it floods. "
    "In the spanning tree, the lowest ID is the root. Every other switch has one root port. Every LAN has one designated switch. All other ports are blocked. "
    "At layer three, the same subnet gets the destination's own MAC, another subnet gets the gateway's MAC. IPs stay the same all the way, while MACs are rewritten at every router. ARP requests are broadcasts, replies are unicast, and routers never forward broadcasts."))

# ---------------- Chapter 2: week-6 problems ----------------
A(S(table("New recap, Problem 1: a new PC loads www.youtube.com",
          ["#", "Message", "src MAC", "src IP", "dst MAC", "dst IP"], [50, 520, 270, 270, 300, 310],
          [("1", "DHCP discover", "PC", "0.0.0.0", "broadcast", "255.255.255.255"),
           ("2", "DHCP offer", "DHCP server", "DHCP server", "broadcast", "255.255.255.255"),
           ("3", "DHCP request", "PC", "0.0.0.0", "broadcast", "255.255.255.255"),
           ("4", "DHCP ACK (IP, DNS...)", "DHCP server", "DHCP server", "broadcast", "255.255.255.255"),
           ("5", "ARP request: DNS server", "PC", "-", "broadcast", "-"),
           ("6", "ARP response: DNS server", "DNS server", "-", "PC", "-"),
           ("7", "DNS request: youtube.com", "PC", "PC", "DNS server", "DNS server"),
           ("8", "DNS response", "DNS server", "DNS server", "PC", "PC"),
           ("9", "ARP request: default gateway", "PC", "-", "broadcast", "-"),
           ("10", "ARP response: default gateway", "Default gw", "-", "PC", "-"),
           ("11", "HTTP request", "PC", "PC", "Default gw", "IP(youtube.com)"),
           ("12", "HTTP response", "Default gw", "IP(youtube.com)", "PC", "PC")],
          size=26, rowh=52, y0=190, kinds=["DHCP"] * 4 + ["ARP"] * 2 + ["DNS"] * 2 + ["ARP"] * 2 + ["DATA"] * 2,
          note="Short recap (full solution in video 8). One slide simplification: real HTTP needs a TCP handshake first, so the first reply from YouTube would be the SYN-ACK."),
    "The new recap opens with the week-six problems. Problem one: a brand new PC, with the DNS and DHCP servers inside its LAN, loads YouTube. This is solved in full in video eight, so here is the short version. "
    "Four DHCP messages by broadcast. Then ARP for the DNS server, because it is on the LAN. Then the DNS query and answer. Then ARP for the default gateway, because YouTube is outside the subnet. Then HTTP, addressed to the gateway's MAC but to YouTube's IP. "
    "One honest note: the slide ignores the TCP handshake. A real browser would send a SYN first, and the first response would be a SYN-ACK. Exams avoid this by using a single UDP message.",
    chapter="Week 6 problems: switching"))

A(S(slide_image(NEW, 6, "Network: switches 10, 11, 12; router R0 with 3 ports; LAN segments A, B, C, D, E, X, Y, Z; hosts a, b, c, d, e, x, z.", "Problem 2: where is each message heard?",
                crop=(0.12, 0.41, 0.90, 0.955)),
    "Problem two. This network has three switches, numbered ten, eleven and twelve, and one router, R zero. R zero has three ports. Port one goes to the internet. Port two goes to LAN D. Port three goes to LAN X. "
    "Switch ten connects Z, Y and X. Switch eleven connects Y, A, C and B. Switch twelve connects D and E. So the left subnet is A, B, C, X, Y, Z, and the right is D and E. "
    "The switching tables are erased and every node knows every address. Six messages are sent in order: a to b, a to z, e to b, x to z, c to a, and z to c. Which segments hear each one?"))

A(try_it("Problem 2", "Each switch starts empty. After EVERY message, write what each switch learned. A message between the two subnets goes through R0 in two frames.",
         "Pause the video now. Write the six sets of segments. Use the notebook method: after every message, note what switch ten and switch eleven learned. Remember that e to b crosses the router, so it is two separate frames."))

def p2(i, legs, lines, say, exam=None):
    return S(chips(f"Problem 2, message {i}", G_L2, legs, lines), say, exam=exam)

A(p2(1, [({"A", "B", "C", "X", "Y", "Z"}, PINK, "heard")],
     [("a to b. Both on the left. Switch 11 learns a on port 2 (LAN A). b is unknown, so it floods to B, C and Y.", INK, 34),
      ("Switch 10 hears it on Y, learns a, and floods to Z and X.", INK, 34),
      ("Heard on all six left segments: A, B, C, X, Y, Z. Notebook: sw11 {a: 2}, sw10 {a: Y}.", GREEN, 36)],
     "Message one: a sends to b. Both are on the left. Switch eleven learns a on its port two, which is LAN A. It has never heard of b, so it floods to B, C and Y. Switch ten hears it on Y, learns a, and floods to Z and X. "
     "So the message is heard on all six left segments. Router R zero hears it on X too, but it ignores a frame that is not addressed to it. Notebook: switch eleven knows a, switch ten knows a."))
A(p2(2, [({"A", "B", "C", "X", "Y", "Z"}, PINK, "heard")],
     [("a to z. Switch 11 already knows a, but it does not know z (z has never sent anything).", INK, 34),
      ("Unknown destination: flood again. Same path as before.", INK, 34),
      ("Heard on all six: A, B, C, X, Y, Z. Nothing new learned.", GREEN, 36)],
     "Message two: a sends to z. Switch eleven already knows a, but it has never heard from z. The destination is unknown, so it floods again, and the same six segments hear it. Learning depends on SOURCES. z has not sent anything yet, so nobody knows where it is."))
A(p2(3, [({"E", "D"}, CYAN, "frame 1: e to R0 port 2"), ({"X", "Y", "Z", "A", "B", "C"}, PINK, "frame 2: R0 port 3 to b")],
     [("e is on the right, b on the left: e sends to R0's MAC on port 2. Switch 12 floods (R0 unknown): E and D. R0 receives it.", INK, 32),
      ("R0 builds a NEW frame: source MAC R0 port 3, destination b, on LAN X. Switch 10 learns R0-3 on X, b unknown: floods Y and Z.", INK, 32),
      ("Switch 11 hears it on Y, learns R0-3 on port 1, floods A, B, C.", INK, 32),
      ("Heard: D, E and all six on the left: eight segments.", GREEN, 36)],
     "Message three: e sends to b. They are in different subnets, so this is two frames. Frame one goes from e to the router, port two. Switch twelve does not know the router yet, so it floods to E and D. "
     "The router builds a new frame, with source MAC R zero port three, destination b, onto LAN X. Switch ten learns R zero port three, and floods Y and Z. Switch eleven learns R zero on its port one and floods A, B and C. "
     "The answer is every segment: A, B, C, X, Y, Z, D and E.", exam="Cross-router message = two frames, heard on both sides"))
A(p2(4, [({"X", "Y", "Z", "A", "B", "C"}, PINK, "heard")],
     [("x to z, same subnet. Switch 10 learns x on X, but z is unknown: it floods to Z and Y.", INK, 34),
      ("Switch 11 hears it on Y, learns x on port 1, z unknown: floods A, B, C.", INK, 34),
      ("Heard on all six left segments again.", GREEN, 36)],
     "Message four: x sends to z. Switch ten learns x, but z is still unknown, so it floods to Z and Y. Switch eleven learns x on port one and floods A, B and C. All six left segments again."))
A(p2(5, [({"C", "A"}, PINK, "heard")],
     [("c to a. Switch 11 learns c on port 3. It KNOWS a (message 1, port 2): forward only to A.", INK, 34),
      ("Switch 10 never hears it: Y is not used, nothing floods.", INK, 34),
      ("Heard only on A and C.", GREEN, 36)],
     "Message five: c sends to a. Switch eleven learns c on port three. And it already knows a, on port two, from message one. So it forwards only to A. Switch ten never hears anything. Only A and C hear this message. This is the first message that is not flooded."))
A(p2(6, [({"Z", "Y", "X", "C"}, PINK, "heard")],
     [("z to c. Switch 10 learns z, but it has never heard c (message 5 stayed on switch 11): floods to Y and X.", INK, 32),
      ("Switch 11 hears it on Y, learns z on port 1, and KNOWS c on port 3: forward to C only.", INK, 32),
      ("Heard: Z, Y, X, C. Compare with the slide: Z, Y, X, C. Correct.", GREEN, 36)],
     "Message six: z sends to c. Switch ten learns z, but it has never heard c, because message five stayed inside switch eleven. So switch ten floods to Y and X. Switch eleven hears it on Y, learns z on port one, and knows c on port three, so it forwards only to C. "
     "The answer is Z, Y, X and C. That matches the recap slide exactly."))
A(takeaway("Problem 2", "Notebook per switch. Learn the SOURCE after every frame, forward by the DESTINATION. A message to another subnet is two frames: heard on both sides.",
           "The pattern. Keep a notebook for every switch. After every frame, write down the source you learned. Then decide by the destination: known elsewhere, forward only there; known on the arrival port, drop; unknown, flood. "
           "And a message between subnets is two frames, so both sides hear it."))

# ---- Problem 3
P3 = [("a", "2"), ("b", "-"), ("c", "3"), ("x", "1"), ("z", "1"), ("R0,3", "1")]
P3 = [("a", "2"), ("b", "-"), ("c", "3"), ("x", "1"), ("z", "1"), ("R0,3", "1")]
A(S(calc("Problem 3: fill switch 11's table", [
        ("Right after the six messages of Problem 2, what is in switch 11's table?", INK, 42),
        ("Switch 11's ports: 1 = LAN Y, 2 = LAN A, 3 = LAN C, 4 = LAN B", CYAN, 40),
        ("Rule: the table holds one row per SOURCE that switch 11 heard.", GREY, 38)], y0=300),
    "Problem three. Fill the table of switch eleven right after the last message. Its ports are numbered: port one faces LAN Y, port two faces LAN A, port three faces LAN C and port four faces LAN B. "
    "The rule is simple: one row for each source that switch eleven heard, with the port it came in on. Walk through the six messages and write a row each time a new source appears."))
A(try_it("Problem 3", "One row per SOURCE heard by switch 11. Ports: 1 = Y, 2 = A, 3 = C, 4 = B.", "Pause the video and write the table. Remember that only sources are learned, so some host may have no row at all.",
         steps="Go through the six messages again and list every SOURCE that switch 11 heard."))
A(S(table("Problem 3: switch 11's table", ["MAC address", "Port"], [420, 220], [("a", "2"), ("R0,3", "1")], size=40, y0=330, rowh=70),
      "From message one, a arrived on port two, LAN A. Row: a, two. From message three, the router's frame arrived from Y, on port one. Row: R zero port three, one."))

A(S(table("Problem 3: switch 11's table", ["MAC address", "Port"], [420, 220], [("a", "2"), ("R0,3", "1"), ("x", "1"), ("c", "3")], size=40, y0=330, rowh=70),
      "From message four, x came from the left through switch ten, so it arrives on port one, LAN Y. Row: x, one. From message five, c arrived on port three. Row: c, three."))

A(S(table("Problem 3: the final table", ["MAC address", "Port"], [420, 220], P3, size=40, y0=330, rowh=70,
            note="b is never a source, so it is never learned (dash). A destination is never learned."),
      "From message six, z arrived on port one. Row: z, one. And b? b never sent anything, so there is no row for b, only a dash. The final table is a two, b dash, c three, x one, z one, R zero port three one. That is exactly the recap's table.",
      exam="Learning uses SOURCES only"))

# ---- Problem 4
A(S(calc("Problem 4: a sends an IP message to d", [
        ("Right after the messages above, node a sends an IP message to node d.", INK, 42),
        ("For this question only: a and d know the IP addresses of all others; ALL ARP tables are empty.", INK, 40),
        ("Reminder: ARP responses are unicast.", GREY, 38),
        ("Describe every transmitted message and the LAN segments that hear it.", CYAN, 42),
        ("(Same Problem in the old recap, slides 3-8, and in Recitation 6: identical table.)", GREY, 34)], y0=260),
    "Problem four. Right after those messages, a sends an IP message to d. This time all the ARP tables are empty, and a and d know everyone's IP address. Describe every message that is transmitted and which segments hear it. "
    "This problem appears in both versions of the recap and also in Recitation six, with the same table. The switching tables are not empty: they hold what you just computed.",
    chapter="Week 6 problems: ARP and claims"))
A(try_it("Problem 4", "a is on the left, d on the right. What does a need to resolve first, and whose MAC? Then list the router's own ARP.",
         "Pause the video. Write the list of frames. Ask: whose MAC does a need first? Then which frames does the router add on the other side?",
         steps="For each frame write: src MAC, dst MAC, src IP, dst IP, and the LANs that hear it."))
P4 = [("1", "ARP request: IP(R0,3)", "MAC(a)", "-", "broadcast", "-", "A, B, C, X, Y, Z"),
      ("2", "ARP response: MAC(R0,3)", "MAC(R0,3)", "-", "MAC(a)", "-", "A, X, Y"),
      ("3", "IP message", "MAC(a)", "IP(a)", "MAC(R0,3)", "IP(d)", "A, X, Y"),
      ("4", "ARP request: IP(d)", "MAC(R0,2)", "-", "broadcast", "-", "D, E"),
      ("5", "ARP response: MAC(d)", "MAC(d)", "-", "MAC(R0,2)", "-", "D"),
      ("6", "IP message (forwarded)", "MAC(R0,2)", "IP(a)", "MAC(d)", "IP(d)", "D")]
P4W = [50, 470, 250, 170, 270, 170, 340]
P4H = ["#", "Message", "src MAC", "src IP", "dst MAC", "dst IP", "heard on"]
def p4(n, note=None):
    return table("Problem 4: the frames", P4H, P4W, P4, upto=n, size=28, y0=215, note=note)
A(S(p4(1), "Row one. a wants to send to d, which is in another subnet. So a must send to its gateway, and it needs the gateway's MAC. Its gateway is R zero port three. a does not know that MAC, so it broadcasts an ARP request for IP of R zero port three. "
    "A broadcast floods everything on the left: A, B, C, X, Y and Z. The router does not forward it to the right."))
A(S(p4(3), "Row two. R zero answers with a unicast ARP response, source MAC R zero port three, destination MAC a. Switches ten and eleven already know where a is, so only the path from X to a hears it: X, Y and A. "
    "Row three. Now a sends the real IP message. Source MAC a, source IP a, destination MAC R zero port three, and destination IP d. Notice: the destination MAC is the router's, the destination IP is d. Same path again: A, Y and X."))
A(S(p4(6, note="The recap table stops at row 5; row 6, the forwarded IP message, is needed too. Both versions of the recap and R6 agree on MAC(R0,3) in row 3."),
    "Rows four to six happen on the right side. The router must now send to d, but its ARP table is empty too. So row four: R zero port two broadcasts an ARP request for d. Switch twelve floods it: D and E. "
    "Row five: d replies by unicast, heard on D only. Row six: the router finally forwards the message, source MAC R zero port two, source IP still a, destination MAC d. Heard on D. "
    "The recap slide ends after row five, but the question says describe ALL messages, so row six belongs in your answer.",
    exam="Gateway ARP, then the router's own ARP"))
A(takeaway("Problem 4", "ARP for the GATEWAY first, then the packet to the gateway's MAC; the router ARPs for the destination on the other side. IPs fixed, MACs change.",
           "The pattern. Whenever the destination is in another subnet: first ARP for the gateway, then send the packet with the destination IP of d but the gateway's MAC. Then the router does its own ARP on the far side, and sends a new frame with new MACs. "
           "That is six frames when every ARP table is empty."))

# claims
CL = [("A", "Node d will hear an ARP request from node z with IP(b)", "False", "ARP broadcasts stay in the subnet; d is on the other side of R0"),
      ("B", "Node d will hear an ARP request from node z with IP(e)", "False", "z would never ARP for e: e is in another subnet, z ARPs for the gateway"),
      ("C", "Router R0 has (at least) 3 IP addresses", "True", "one per port: Internet, D, X"),
      ("D", "Router R0 has (at least) 3 MAC addresses", "True", "every router interface has its own MAC"),
      ("E", "Switch 11 has (at least) 4 IP addresses", "False", "a switch works at layer 2; it needs no IP address"),
      ("F", "Switch 11 has (at least) 4 MAC addresses", "True (NEW)", "4 ports = 4 interfaces, each with a MAC. OLD said False; follow NEW, confirm with TA.")]
def claims(upto):
    def p(d, im):
        y = 215
        for i, (k, s, a, why) in enumerate(CL[:upto]):
            ok = a.startswith("True")
            box(d, (100, y, W - 100, y + 118), "", fill=(20, 60, 50) if ok else PALE_RE, outline=GREEN if ok else RED, width=3)
            text_block(d, (125, y + 10), f"{k}. {s}", 32, INK, bold=True, maxw=1240)
            text_block(d, (125, y + 62), why, 28, GREY, maxw=1400)
            d.text((1560, y + 28), a, font=font(40, True), fill=GREEN if ok else RED)
            y += 130
    return custom("Problem 4: true or false?", p)
A(S(claims(2),
    "Now the true or false claims. Claim A: node d will hear an ARP request from z for IP of b. False. An ARP request is a broadcast, and the router blocks it, so it never reaches D. "
    "Claim B: d hears an ARP request from z for IP of e. False. z would not even send it. e is in the other subnet, so z would ARP for its gateway instead. And it is a broadcast anyway."))
A(S(claims(4),
    "Claim C: R zero has at least three IP addresses. True: one on each of its three ports. Claim D: at least three MAC addresses. True again. Every router interface has its own MAC and its own IP. This is exactly the mix-up in the common mistakes list: a router has a different MAC address on every port."))
A(S(claims(6),
    "Claim E: switch eleven has at least four IP addresses. False. A switch works at layer two. It forwards by MAC and needs no IP address. "
    "Claim F: at least four MAC addresses. Here the versions disagree. The old recap, from the twenty-third, says false. The new recap, from the twenty-sixth, and Recitation six, say true. We follow the newest version: true. The reasoning is that switch eleven has four ports, every port is a network interface, and every interface has its own MAC address. "
    "Since the slides disagree, confirm this one with the teaching assistant. So: no IP addresses, yet one MAC per port.", exam="Router: IP + MAC per port. Switch: MAC per port, no IP"))
A(S(table("Problem 4, last part: z moves to LAN X", ["Statement", "Answer", "Why"], [620, 160, 940], [
        ("z must send a DHCP request", "False", "z is still in the SAME subnet (X and Z are both left of R0): its IP is still valid"),
        ("An IP packet from a to z arrives", "False", "Switch 11 and switch 10 still say z is on Z (stale entry); the frame goes to Z, not X"),
        ("An IP packet from d to z arrives", "True", "R0 sends the last hop onto LAN X, where z now sits; no switch is in the way")],
        size=30, y0=250, rowh=130, note="Warm-up in the old recap: a host moves ports, the stale entry loses frames until the host sends something."),
    "The last part. z is moved from LAN Z to LAN X, and tables stay as they were. Must z send a DHCP request? False. X and Z are both left of the router, so the address is still valid. "
    "Does a packet from a to z arrive? False. The switches still believe z is on Z. And from d to z? True. The router sends the last hop directly onto LAN X, and z is there."))

# ---------------- Chapter 3: Q1 ----------------
A(S(slide_image(NEW, 54, "Bars A-M: LANs. S1-S11: switches (ID = number). R0: router. H1-H5: hosts. Costs 1.", "Question 1: the big network",
                crop=(0.04, 0.17, 0.99, 0.60)),
    "Now the big one: Question one of the new recap. This is exactly the network of the 2025 Moed B exam. The thick bars A to M are Ethernet LANs. The squares are switches, and their ID is their number. R zero is the router. "
    "Left of R zero are switches six to eleven, LANs A to G, hosts H one to H three, and the DNS server on LAN D. Right of R zero are switches one to five, LANs H to M, hosts H four and H five, and the DHCP server on LAN J. "
    "All costs are one, and R zero is a router and DHCP relay agent. Four parts follow: trees, a replaced switch, six frames, and the message table.",
    chapter="Question 1: trees and frames", exam="This network = 2025 Moed B Q1"))
A(try_it("Q1.1", "R0 is a router, not a switch: STP runs separately on each side. Find the lowest ID on each side.",
         "Pause the video. How many independent spanning trees are there, and who is the root of each? Then try to say which switch blocks which LAN on the left side.",
         steps="Question: how many spanning trees, and what is each root?"))
A(S(calc("Q1.1: how many trees, and which roots?", [
        ("R0 is a router: it does not take part in STP. So the network is TWO layer-2 components, and each has its own tree.", INK, 38),
        ("Left component: switches S6 to S11. Lowest ID: S6 is the root.", CYAN, 40),
        ("Right component: switches S1 to S5. Lowest ID: S1 is the root.", CYAN, 40),
        ("Answer: two trees, roots S6 and S1.", GREEN, 46)], y0=250),
    "Step by step. R zero is a router. It does not run the spanning tree protocol, so it splits the network into two separate layer-two components. Each component builds its own tree. "
    "On the left the switches are six to eleven, and the lowest ID is S six. On the right the switches are one to five, and the lowest ID is S one. Answer: two trees, roots S six and S one.",
    exam="Q1 item 1 (6 pts): how many trees, roots"))
LS = [("S6 root: ports on E, F, B (all designated)", ""),
      ("S10: root port on E (2 links); G tie with S11, S10 has the lower ID, so S10 is designated on G", ""),
      ("S9: root port on E; its ports on C and D lose to S8 (tie, lower ID), so they are blocked", ""),
      ("S11: root port on F; blocked on G (S10 wins) and on A (S7 wins)", ""),
      ("S8: root port on B; designated on C and D", ""),
      ("S7: root port on B; designated on A", "")]
A(S(calc("Q1.1: the LEFT tree, root S6", [
        ("Distances to S6 (counting links): S6 = 0; S10, S9, S11, S8, S7 = 2 each (through E, F or B).", INK, 36),
        ("LAN by LAN, the designated switch is the one nearest the root; ties go to the lower ID:", GREY, 34),
        ("E: S6.   F: S6.   B: S6.", INK, 36),
        ("A: S7 and S11 tie at 2, so S7.   C: S8 beats S9.   D: S8 beats S9.   G: S10 beats S11.", INK, 36),
        ("Forwarding links: S6-E, S6-F, S6-B, S10-E, S10-G, S9-E, S11-F, S8-B, S8-C, S8-D, S7-B, S7-A.", GREEN, 36),
        ("S9 and S11 are leaves: all their other ports are blocked, so the official drawing leaves them unconnected.", ORANGE, 34)], y0=210, gap=14),
    "The left tree. S six is the root. S ten and S nine reach it through E, S eleven through F, S eight and S seven through B: all two links. "
    "Each LAN picks the closest designated switch, ties to the lower ID. E, F and B belong to S six. LAN A: S seven beats S eleven. LANs C and D: S eight beats S nine. LAN G: S ten beats S eleven. "
    "S nine and S eleven forward on one port each, so they are leaves, and the official drawing leaves them unconnected."))
A(S(slide_image(NEW, 56, "Only forwarding links are drawn. Left root S6, right root S1.", "Q1.1: the official trees",
                crop=(0.03, 0.12, 0.99, 0.60)),
    "Here is the official picture. On the left, root S six, with E, F and B hanging from it. Below B, S eight and S seven, and S eight reaches C and D. S ten reaches G, and E. S nine and S eleven are drawn alone. "
    "On the right, the root is S one, with H, I and M. S two goes to L, S three reaches J, and S four reaches K. S five is alone. Let's check the right side in the next scene."))
A(S(calc("Q1.1: the RIGHT tree, root S1", [
        ("Distances to S1: S1 = 0; S2, S3 via H = 2; S4 via M = 2; S5 = 4 either way (via J or via K).", INK, 36),
        ("H: S1.   I: S1.   M: S1.", INK, 36),
        ("L: S2 and S4 tie at 2: S2 (lower ID).   J: S3 (2) beats S5 (4).   K: S4 (2) beats S5 (4).", INK, 36),
        ("S5: two equal paths of cost 4; tie-break on the sender: S3 is lower than S4, so S5's root port is on J.", ORANGE, 36),
        ("Forwarding: S1-H, S1-I, S1-M, S2-H, S2-L, S3-H, S3-J, S4-M, S4-K, S5-J.", GREEN, 36),
        ("Blocked: S4 on L, S5 on K.", RED, 36)], y0=215, gap=14),
    "The right tree. The root is S one. S two and S three reach it through H, S four through M. S five has two paths of the same cost, four, through J or through K. The tie-break compares the neighbour's ID: S three beats S four, so S five's root port is on J. "
    "LAN L is shared by S two and S four, both at distance two, and S two wins. LAN K goes to S four, which is nearer than S five. So S four is blocked on L, and S five is blocked on K."))

A(S(calc("Q1.2: S1 is replaced by S12", [
        ("The administrator replaces S1 by a new switch S12 (ID 12). Does anything change? Who is the right-hand root?", INK, 40),
        ("Left tree: nothing changes (S6 is still the lowest).", CYAN, 40),
        ("Right: the lowest ID is now S2, which becomes the root. The tree is rebuilt from scratch.", GREEN, 42)], y0=300),
    "Question one point two. S one is replaced by a new switch with ID twelve. The left tree is unaffected. On the right, S one was the root. Now the lowest ID is S two, so S two becomes the root and the tree is computed again. "
    "Here the new switch has ID twelve, higher than every other ID, which matters because the replaced switch was the root.", exam="Q1 item 2 (3 pts): switch replaced by S12"))
A(S(calc("Q1.2: the new right tree, root S2", [
        ("Distances to S2: S12 = 2 (via H), S3 = 2 (via H), S4 = 2 (via L), S5 = 4 (via J or K; S3 < S4, so J).", INK, 36),
        ("H: S2.   L: S2.   I: only S12.   J: S3.   K: S4.", INK, 36),
        ("M: S12 and S4 tie at 2: S4 wins, so S12 is BLOCKED on M and S4 is designated on M.", ORANGE, 38),
        ("Forwarding: S2-H, S2-L, S3-H, S3-J, S12-H, S12-I, S4-L, S4-M, S4-K, S5-J.", GREEN, 36),
        ("Compare with the old tree: M now hangs from S4, and S4 reaches the root through L.", GREY, 34)], y0=215, gap=14),
    "The new tree, root S two. S two is the designated switch on H and L. S twelve and S three reach the root through H, S four through L, and S five through J. The interesting change is LAN M. S twelve and S four both sit at distance two, and the lower ID wins. "
    "That is S four, so now S twelve is blocked on M. Compare the official solution: M is connected through S four, and S four reaches the root through L, not through M. The cables are the same, but the active tree is different."))

# frames
FR = [
    ("1: H1 to H3", [({"A", "B", "C", "D", "E", "F", "G"}, PINK, "frame")], "A, B, C, D, E, F, G",
     [("Both on the left; tables are empty, so H1's frame floods the whole left tree. D to S8 (S9 is blocked on D), then B, C, S6, E, F, S10, G, S7, A. S9 and S11 only hear via E and F.", INK, 31),
      ("Learned: every left switch now knows H1.", GREY, 32)],
     "Frame one: H one sends to H three. Both are on the left. All the tables are empty, so the frame floods the whole tree. It leaves D through S eight, goes to B and C, through S six to E and F, through S ten to G, and through S seven to A. Seven LANs: A to G. "
     "Every left switch now knows where H one is: towards D."),
    ("2: H2 to H1", [({"G", "E", "B", "D"}, PINK, "frame")], "G, E, B, D",
     [("H2 on G. S10 learns H2, knows H1 is toward E: forward on E only.", INK, 31),
      ("On E: S6 knows H1 on B: forward to B. S9 knows H1 on E (the arrival port): drop. On B: S8 knows H1 on D: forward to D.", INK, 31),
      ("S7 hears on B; it drops, H1 is on B side. Heard: G, E, B, D.", GREEN, 34)],
     "Frame two: H two to H one. H two is on G. Switch ten learned H one from frame one, so it forwards only to E. On E, S six knows H one is toward B, and S nine knows H one is on E itself, so S nine drops. S six forwards to B, and S eight sends it to D. "
     "The answer is G, E, B and D. No flooding at all."),
    ("3: H4 to H5", [({"H", "I", "J", "K", "L", "M"}, PINK, "frame")], "H, I, J, K, L, M",
     [("Both on the right. The right switches have never heard anything: flood. K, then S4 to M, S1 to H and I, S2 to L, S3 to J.", INK, 31),
      ("S5 hears it on J but forwards nowhere (K is blocked). Not heard on A: R0 does not forward it.", INK, 31),
      ("Heard on all six right LANs: H, I, J, K, L, M.", GREEN, 34)],
     "Frame three: H four to H five. Both are on the right, and the right-hand tables are empty. So it floods the whole right tree: K, then M through S four, H and I through S one, L through S two, and J through S three. "
     "All six right LANs. The left side hears nothing, because R zero does not forward it."),
]
for t, legs, ans, lines, say in FR:
    A(S(chips(f"Q1.3 frame {t}", G_Q1, legs, lines + [(f"Answer: {ans}", GREEN, 38)]), say, exam=("Q1 item 3 (6 pts): which LANs hear each frame" if t.startswith("1") else None)))
A(try_it("Q1.3 frames 4 to 6", "H1 to H4 crosses R0: TWO frames, with R0's MAC on the left leg. What do the switches already know?",
         "Pause the video. Frames four, five and six cross the router. For each, write the two legs. Think about what each switch has learned so far, including R zero's MAC.",
         steps="Continue: 4. H1 to H4, 5. H5 to H2, 6. H1 to H5. Tables are NOT reset."))
FR2 = [
    ("4: H1 to H4", [({"A", "B", "C", "D", "E", "F", "G"}, PINK, "leg 1: H1 to R0(3)"), ({"H", "M", "K"}, CYAN, "leg 2: R0(2) to H4")],
     [("H1 sends to its gateway R0. No switch has ever heard R0: flood the whole left tree. A to G.", INK, 32),
      ("R0 sends a new frame on H. S1 knows H4 (frame 3): M. S4 knows H4 on K. S2 and S3 drop (H4 on H).", INK, 32),
      ("Answer: A, B, C, D, E, F, G, H, M, K.", GREEN, 36)],
     "Frame four: H one to H four, a different subnet. Leg one: H one sends to R zero's MAC. No left switch has heard from R zero, so it floods the whole left tree. Leg two: R zero sends a new frame onto H. Now the right tables know H four from frame three. "
     "S one forwards on M, S four forwards on K, and S two and S three drop. Answer: A to G, plus H, M and K."),
    ("5: H5 to H2", [({"J", "H"}, PINK, "leg 1: H5 to R0(2)"), ({"A", "B", "E", "G"}, CYAN, "leg 2: R0(3) to H2")],
     [("H5 is on J. S3 now knows R0 on H (frame 4): forward on H. S5 has nothing else to forward to.", INK, 32),
      ("R0 sends on A. S7 knows H2 on B, S6 knows H2 on E, S10 knows H2 on G (frame 2). S8 and S9 drop.", INK, 32),
      ("Answer: J, H, A, B, E, G.", GREEN, 36)],
     "Frame five: H five to H two. Leg one: H five sends to R zero on LAN J. Switch three learned R zero on H during frame four, so it forwards only to H. Leg two: R zero sends onto A. S seven knows H two is toward B, S six knows it is toward E, S ten knows it is on G. S eight and S nine hear it but drop it, because H two is behind the port the frame arrived on. "
     "Answer: J, H, A, B, E, G."),
    ("6: H1 to H5", [({"D", "B", "A"}, PINK, "leg 1: H1 to R0(3)"), ({"H", "J"}, CYAN, "leg 2: R0(2) to H5")],
     [("S8 knows R0(3) is toward B (frame 5): forward to B; S6 drops; S7 sends to A.", INK, 32),
      ("Leg 2: S3 knows H5 on J: forward to J; S1 and S2 drop on H.", INK, 32),
      ("Answer: D, B, A, H, J. Matches the official solution.", GREEN, 36)],
     "Frame six: H one to H five. Leg one: from D. Switch eight knows R zero from frame five, so it forwards only on B. On B, S six drops it and S seven sends it to A. Leg two: R zero sends onto H. S three knows H five is on J, from frame five. So only J. "
     "The answer is D, B, A, H and J. All six sets match the official solution of 2025 Moed B."),
]
for t, legs, lines, say in FR2:
    A(S(chips(f"Q1.3 frame {t}", G_Q1, legs, lines), say, exam=None))
A(S(table("Q1.3: the six answers", ["Frame", "LANs that hear it"], [260, 1400], [
        ("H1 to H3", "A, B, C, D, E, F, G"), ("H2 to H1", "G, E, B, D"), ("H4 to H5", "H, I, J, K, L, M"),
        ("H1 to H4", "A, B, C, D, E, F, G, H, M, K"), ("H5 to H2", "J, H, A, B, E, G"), ("H1 to H5", "D, B, A, H, J")],
        size=36, y0=250, rowh=84, note="Verified against the official solution of 2025 Moed B (exam/exam - solved/moed-b-sol.pdf)."),
    "Here are the six answers together. Notice that the order of the letters does not matter, only the set. The order of the frames does matter. And notice how the same trap appears in frame five: if you forget what a switch learned, you flood where the real answer is a single LAN.",
    exam="Order of frames matters; tables are not reset"))
A(S(chips("Q1.3 trap check", G_Q1, [({"D", "B", "A"}, PINK, "leg 1 of frame 6")], [
        ("Trap: flooding leg 1 of frame 6 to the whole left tree (it would give A to G).", RED, 34),
        ("Cure: after frame 5, S8 learned R0(3) from R0's frame. Write it in the notebook.", GREEN, 34)]),
    "A trap. In frame six, many students flood the left leg across all of A to G, because they forget that frame five taught the switches where R zero is. R zero's own frame is a source, and switches learn from every source. The notebook method prevents this."))

# Q1.4
A(S(calc("Q1.4: H1 needs DHCP", [
        ("H1 joins the left network. There is no DHCP server in that broadcast domain (the DHCP server is on LAN J, right of R0).", INK, 38),
        ("Question: what must be configured so that H1 can get an address automatically?", CYAN, 40),
        ("1. R0 acts as a DHCP RELAY agent on the left interface (LAN A), pointed at the DHCP server's IP.", GREEN, 40),
        ("2. The DHCP server needs a valid POOL and parameters (mask, gateway, DNS) for H1's subnet.", GREEN, 40)], y0=250),
    "Question one point four. H one joins the left network, but there is no DHCP server on the left. The DHCP server is on LAN J, on the right. What must be configured? "
    "Two things. First, R zero must work as a DHCP relay agent for the left network, with the server's address. Second, the server itself needs an address pool, and the matching parameters, for H one's subnet. "
    "Without the pool for the left subnet, the server has nothing valid to offer, as the old recap also says.", chapter="Question 1: relay, DHCP, ARP, DNS"))
A(S(calc("Q1.4: how the messages travel", [
        ("1. H1 broadcasts DHCP Discover on LAN A..G (src 0.0.0.0, dst 255.255.255.255).", INK, 38),
        ("2. R0 (the relay) hears it on LAN A and forwards it to the server as unicast, writing the client's subnet in giaddr.", INK, 38),
        ("3. The server picks an address from the LEFT subnet pool and returns the Offer to R0.", INK, 38),
        ("4. R0 delivers the Offer to H1 on LAN A. Request and ACK repeat the same pattern.", INK, 38),
        ("The relay crosses IP networks by re-sending DHCP messages. It does NOT bridge the two spanning trees.", ORANGE, 36)], y0=215, gap=18),
    "The sequence. H one broadcasts a Discover on its LAN. The router hears it, and since it is a relay it forwards it as a unicast to the server, and it writes the client's subnet into a field called giaddr. "
    "The server uses giaddr to pick an address from the left pool, and sends the Offer back to R zero, which delivers it to H one. Request and ACK follow the same pattern. "
    "Note the common mix-up on the slide: the relay is not an Ethernet bridge. The two spanning trees stay separate.", exam="Relay agent: what to configure, how Discover travels"))

# Q1.5
A(S(calc("Q1.5: H4 boots and sends one UDP message", [
        ("H4 is powered on for the first time and sends ONE UDP message to www.cs.huji.ac.il (IP 128.139.7.26).", INK, 38),
        ("List in order every message seen on LANs H and A.", CYAN, 40),
        ("Assume: the DNS server has the records; all ARP caches and switch tables start empty.", INK, 36),
        ("BC2 = layer-2 broadcast (MAC); BC3 = layer-3 broadcast (IP). Nothing else is on the network.", INK, 36),
        ("(The 2025 Moed B exam asked the same for LAN K, the LAN of H4: see the comparison below.)", GREY, 34)], y0=250),
    "Question one point five. The big table. H four is powered on for the first time and sends one UDP message to the Huji website. List, in order, every message seen on LANs H and A. All caches and switch tables are empty. "
    "BC two means a layer-two broadcast MAC, BC three a layer-three broadcast IP. Before you look at the table, decide the stages and their order.", exam="Q1 item 4 (9 pts): the message table"))
A(try_it("Q1.5", "Where are the DHCP server, the DNS server and R0 relative to H4? Same LAN: ARP for them. Behind R0: use R0's MAC.",
         "Pause the video. First write the stages in order, then fill the table. Ask yourself: is the DHCP server on H4's side of R zero? Is the DNS server?",
         steps="Stages first, then one row per message: src MAC, dst MAC, src IP, dst IP, LAN."))
A(S(calc("Q1.5: the stages, in order", [
        ("1. DHCP: H4 gets an address. The DHCP server is on LAN J, on H4's side: plain broadcast, no relay.", INK, 38),
        ("2. ARP: the website is outside the subnet, so H4 needs R0's MAC (R0 port 2).", INK, 38),
        ("3. DNS query goes to R0's MAC: the DNS server is on the LEFT, behind R0, so H4 never ARPs for it.", INK, 38),
        ("4. R0 does its own ARP on LAN A for the DNS server (the DNS server is on LAN D of the left tree).", INK, 38),
        ("5. DNS answer comes back through R0.", INK, 38),
        ("6. H4 sends the UDP message to 128.139.7.26 via R0.", INK, 38)], y0=215, gap=20),
    "The stages. One: DHCP. The DHCP server is on LAN J, on H four's own side of the router, so it is four broadcast messages with no relay. Two: ARP for R zero's MAC, because the website is outside the subnet. "
    "Three: the DNS query, addressed to R zero's MAC. The DNS server is behind R zero, so H four never ARPs for it. Four: R zero does its own ARP on the left. Five: the DNS answer returns through R zero. Six: the UDP message, again addressed to R zero."))
Q15 = [("DHCP discover", "H4", "BC2", "0.0.0.0", "BC3", "H"),
       ("DHCP offer", "DHCP", "BC2", "DHCP", "BC3", "H"),
       ("DHCP request", "H4", "BC2", "0.0.0.0", "BC3", "H"),
       ("DHCP ACK", "DHCP", "BC2", "DHCP", "BC3", "H"),
       ("ARP request (R0's MAC?)", "H4", "BC2", "-", "-", "H"),
       ("ARP reply", "R0(2)", "H4", "-", "-", "H")]
Q15B = [("DNS query", "H4", "R0(2)", "H4", "DNS", "H"),
        ("ARP request (DNS's MAC?)", "R0(3)", "BC2", "-", "-", "A"),
        ("ARP reply", "DNS", "R0(3)", "-", "-", "A"),
        ("DNS query (forwarded)", "R0(3)", "DNS", "H4", "DNS", "A"),
        ("DNS reply", "DNS", "R0(3)", "DNS", "H4", "A"),
        ("DNS reply (delivered)", "R0(2)", "H4", "DNS", "H4", "H"),
        ("UDP data", "H4", "R0(2)", "H4", "128.139.7.26", "H")]
QH = ["Message", "src MAC", "dst MAC", "src IP", "dst IP", "LAN"]
QW = [560, 260, 260, 260, 340, 120]
A(S(table("Q1.5 solution, part 1: LAN H (setup)", QH, QW, Q15, size=30, y0=215, rowh=64,
          kinds=["DHCP"] * 4 + ["ARP"] * 2,
          note="DHCP: src IP 0.0.0.0 when the client has no address; the server answers by broadcast. Row 6: R0(2) answers by unicast."),
    "The first six rows. The discover: source MAC H four, destination BC two, source IP zero, destination IP BC three. The offer from the DHCP server, again to broadcast. The request, again from zero dot zero dot zero dot zero. The ACK. "
    "Then the ARP request: source H four, destination broadcast, no IPs in an ARP row. And the ARP reply from R zero port two, unicast to H four. All of these are heard on LAN H, because the right tree is one broadcast domain and DHCP's broadcasts flood across it."))
A(S(table("Q1.5 solution, part 2: DNS over H and A", QH, QW, Q15B, size=30, y0=215, rowh=64,
          kinds=["DNS", "ARP", "ARP", "DNS", "DNS", "DNS", "DATA"],
          note="IP source and destination are the same through R0; the MAC header changes between LAN H and LAN A."),
    "The last seven rows. The DNS query: source H four, destination MAC R zero port two, destination IP the DNS server, on LAN H. Then on LAN A, R zero ARPs for the DNS server, source MAC R zero port three, broadcast. The DNS server replies by unicast. "
    "R zero forwards the query: new MACs, same IPs, on LAN A. The DNS answer comes back on A, and is delivered on H with R zero port two as source MAC. Finally the UDP message, destination MAC R zero, destination IP the website. "
    "The key observation: IP addresses never change through R zero, but the MAC header is replaced at every LAN.", exam="DNS behind R0: no ARP for DNS from the host"))
A(S(table("Official 2025 Moed B answer: the table seen on LAN K", ["Row", "Message", "src MAC", "dst MAC", "src IP", "dst IP"], [80, 480, 260, 260, 300, 340], [
        ("1-4", "DHCP discover / offer / request / ACK", "H4 / DHCP", "BC2", "0.0.0.0 / DHCP", "BC3"),
        ("5", "ARP request: R0's MAC?", "H4", "BC2", "-", "-"),
        ("6", "ARP response: R0's MAC", "R0", "H4", "-", "-"),
        ("7", "DNS query", "H4", "R0", "H4", "DNS"),
        ("8", "DNS response", "R0", "H4", "DNS", "H4"),
        ("9", "UDP", "H4", "R0", "H4", "www.cs.huji.ac.il")],
        size=28, y0=215, rowh=70,
        note="Nine rows: R0's ARP for the DNS server happens on LAN A, so it never appears on K. The recap's LAN H/A table is the same story, seen from two LANs."),
    "Now compare with the official 2025 exam. The exam asked for the messages seen on LAN K, H four's own LAN. There, the official table has nine rows: four DHCP, the ARP for R zero, the DNS query and response, and the UDP message. "
    "The ARP that R zero does for the DNS server happens on the left, so it does not appear on K. So the recap's table and the exam's table tell the same story from two different observation points. Always check which LAN the question asks about, and write only what that LAN hears."))
A(takeaway("Q1.5", "Where is each server? Same side of R0: ARP for it. Behind R0: use R0's MAC, and R0 does its own ARP. Stages: DHCP, ARP, DNS, data.",
           "The pattern for Question one, the big table. Locate the DHCP server, the DNS server and R zero, relative to the host. Then walk the stages in order: DHCP, ARP, DNS, data. And always ask yourself which LAN the question looks at."))

# ---------------- Chapter 4: DNS in the new recap ----------------
A(S(calc("Q2A: Drekflix, video by country", [
        ("Drekflix serves movies.local.drekflix.com. Its .com delegation points to ns1.drekflix.com, which guesses a country from the RESOLVER's IP address.", INK, 36),
        ("Each country has its own authoritative server, e.g. ns1.israel.drekflix.com, which knows the loads of its local video servers.", INK, 36),
        ("An Israeli user's local resolver starts with an EMPTY cache.", INK, 36),
        ("Question: list the DNS queries and the records returned, in order, until the client has the IP address of a local video server.", CYAN, 38)], y0=230),
    "Now DNS. Question two A. A streaming service, Drekflix, serves movies dot local dot drekflix dot com. Its dot com delegation points to ns one dot drekflix dot com. That server guesses the country from the IP address of whoever is asking. "
    "Each country has another authoritative server, for example ns one dot israel dot drekflix dot com, which knows the load of its own video servers. An Israeli user's resolver has an empty cache. List the queries and the records returned, in order.",
    chapter="DNS: Drekflix and Madripour", exam="DNS resolution with delegations: list queries and records"))
A(try_it("Q2A.1", "Each query goes to ONE server and gets back either a referral (NS record) or the final answer (A record). Count the servers.",
         "Pause the video. Write the queries in order. For each one say: who is asked, and is the reply a referral or the final answer?",
         steps="Remember: the CLIENT asks only its local resolver; the resolver does the rest."))
DQ = [("1", "client to resolver", "A record for movies.local.drekflix.com?", "(the resolver has an empty cache)"),
      ("2", "resolver to root", "same name", "NS referral: the .com TLD servers"),
      ("3", "resolver to .com TLD", "same name", "NS referral: ns1.drekflix.com"),
      ("4", "resolver to ns1.drekflix.com", "same name", "infers Israel: NS referral to ns1.israel.drekflix.com"),
      ("5", "resolver to Israeli DNS", "same name", "A record: a video server chosen by current load"),
      ("6", "resolver to client", "-", "the IP address of the chosen video server")]
def dtab(n):
    return table("Q2A.1: the six steps", ["#", "From to", "Query", "Reply"], [60, 500, 500, 660], DQ, upto=n, size=26, y0=215, rowh=86,
                 kinds=["DNS", "DNS", "DNS", "DNS", "DNS", "DATA"],
                 note="Root and TLD give DELEGATIONS only. The country choice is made by ns1.drekflix.com; the server choice by the Israeli server." if n == 6 else None)
A(S(dtab(3), "The solution. Step one: the client asks its local resolver for the A record of the movie name. Step two: the resolver asks a root server, which returns a referral, an NS record, for the dot com TLD. "
    "Step three: the resolver asks the dot com server, which refers it to ns one dot drekflix dot com, the organisation's own server. Root and TLD servers only provide delegations. They never pick the movie server."))
A(S(dtab(6), "Step four: the resolver asks ns one dot drekflix dot com. It looks at the resolver's IP address, infers Israel, and returns an NS referral: for local dot drekflix dot com, ask ns one dot israel dot drekflix dot com. "
    "Step five: the resolver asks the Israeli server. It knows the current loads and returns an A record for a lightly loaded local video server. Step six: the resolver returns the IP address to the client. "
    "The assumption on the slide: the addresses of the name servers, the glue, are available, so we do not count extra lookups."))
A(S(calc("Q2A.2 and Q2A.3: the TTLs", [
        ("Q2A.2: Who determines the original TTL of a cached record? The DNS server that serves the record. The resolver only stores a copy whose remaining lifetime counts down.", INK, 34),
        ("So a resolver cannot keep an expired A record 'valid forever'.", GREY, 32),
        ("Q2A.3: TTLs of one minute or one day?", CYAN, 36),
        ("ONE DAY: root to .com, .com to Drekflix, Drekflix to its country DNS. These referrals almost never change.", GREEN, 34),
        ("ONE MINUTE: the final video-server A record, so loads can be rebalanced quickly.", GREEN, 34),
        ("Trade-off: long TTL = fewer queries but slow adaptation; short TTL = fresh decisions but more DNS traffic.", ORANGE, 32)], y0=225, gap=14),
    "Question two A two: when the resolver caches a record, who sets its TTL? The server that serves the record. The resolver keeps a copy with a countdown, and it cannot make it last longer. "
    "Question two A three: one minute or one day? One day for the stable referrals: root to dot com, dot com to Drekflix, Drekflix to its country server. One minute for the final video server record, so that the load can be rebalanced quickly. "
    "The trade-off: a long TTL means fewer requests but slower adaptation. A short TTL gives fresher decisions but more DNS traffic.", exam="TTL choice: long for stable referrals, short for load-balanced answers"))
A(S(calc("Q2B: the lost TLD server", [
        ("The fictitious country Madripour has the country-code TLD .mad, served by exactly ONE authoritative server, on a distant island. A storm destroys it.", INK, 36),
        ("Q: Why can users in Madripour lose access to sites ending in .mad, although the dead server was outside the country and the web servers are fine?", CYAN, 38),
        ("A: the delegation for every .mad name lives only on that server. A resolver without cached information cannot find ANY .mad authoritative server: name resolution fails.", GREEN, 36),
        ("The links and the web servers still work: by IP address they are reachable. DNS is a single point of failure.", GREY, 34)], y0=230),
    "Question two B. The country Madripour has the top-level domain dot mad, held by exactly one server, on a distant island. A storm destroys it. Why do users in Madripour lose access to dot mad websites, though the dead server was abroad and the web servers are fine? "
    "Because every dot mad name depends on that one server for its delegation. A resolver that has no cached answer cannot find the authoritative server of any dot mad site, so the name never turns into an address. The web servers still work if you know their IP, but nobody can look the name up."))
A(S(bullets("Q2B: why was the outage gradual?", [
        "Different resolvers cached different NS and A records at different moments",
        "Each cached record has its own remaining TTL",
        "Cached answers keep working until they expire",
        "As records expire, more resolvers must ask the dead TLD server and fail",
        "Fix: several independent authoritative servers (old recap: two authoritative servers)"]),
    "Why was the outage gradual instead of instant? Different resolvers cached different records at different times, and each record has its own remaining TTL. Cached answers keep working until they expire. As more and more records expire, more resolvers must contact the dead server and fail. "
    "So the damage grows over hours or days. Established connections keep working too, because they do not need DNS any more. The design fix is the one from the old recap: several independent authoritative servers, so that one failure does not remove the delegation.",
    exam="Why DNS failure is gradual: caches and TTLs"))
A(S(table("Old recap: DNS cache timeline (video 9)", ["Question", "Answer", "Why"], [620, 400, 700], [
        ("t = 90 s: what is returned?", "old A 203.0.113.10", "TTL 120 s not expired: stale answer"),
        ("t = 150 s: which server is queried?", "ns1.example.edu", "A expired at 120; NS valid until 600"),
        ("t = 650 s: which referral expired?", "example.edu NS (600 s)", ".edu NS (3600 s) still valid: ask the .edu TLD")],
        size=29, y0=250, rowh=104, note="The site changed IP at t = 75 s. Each entry expires by its own TTL: new queries refresh only what they obtain."),
    "From the old recap, the cache timeline. At time zero the resolver caches an A record with TTL one hundred and twenty seconds, the authoritative NS with six hundred, and the dot edu referral with three thousand six hundred. The website changes address at seventy-five seconds. "
    "At ninety seconds, the old A record is still valid, so the client gets the stale old address. At one hundred and fifty, the A record is expired, but the NS is still valid, so the resolver asks the authoritative server directly. At six hundred and fifty, the authoritative NS expired, but the dot edu referral is still valid, so it asks the TLD. "
    "This is solved in full in video nine."))
A(S(calc("Old recap: two authoritative servers", [
        ("A zone has two authoritative servers ns1 and ns2. At noon ns1 becomes unreachable; ns2 still serves the same zone.", INK, 38),
        ("Cache HIT: the resolver returns the cached A record until its TTL ends, asking nobody.", GREEN, 38),
        ("Cache MISS: it retries with ns2, provided it knows and can reach ns2.", GREEN, 38),
        ("If BOTH are down, uncached lookups fail although the web server is healthy.", RED, 38),
        ("Why independent servers? Availability. Why a short final TTL? Address changes spread faster.", ORANGE, 36)], y0=250),
    "The old recap also has two authoritative servers. A zone advertises ns one and ns two. At noon, ns one dies, ns two is fine. With a cache hit, the resolver simply answers from its cache until the TTL ends. With a cache miss, it retries with ns two. "
    "Only if both are down do uncached lookups fail, although the website itself is healthy. That is why independent authoritative servers improve availability, and why a short final TTL helps address changes spread faster. Compare it with Madripour: there was only one server."))

# ---------------- Chapter 5: old recap layer 2/3 ----------------
A(S(calc("Old recap warm-up: a host changes ports", [
        ("A learning switch has four ports. A is on port 1; B was on port 2, then B moves to unused port 4. The table still says B = port 2.", INK, 36),
        ("1. Where does an A to B frame go? To port 2, where it is lost. The switch does NOT flood: B is known.", GREEN, 36),
        ("2. How does the switch learn the new port? As soon as B sends any frame on port 4: source MAC B = port 4. No controller needed.", GREEN, 36),
        ("3. Must B's MAC or IP change? No: the port is not part of either address, as long as B stays in the same subnet and broadcast domain.", GREEN, 36),
        ("Key distinction: ARP table = IP to MAC; switch table = MAC to port.", ORANGE, 38)], y0=215, gap=20),
    "Now the old recap, layer by layer. A warm-up: a host changes ports. The switch table still says B is on port two. An A to B frame goes to port two, and it is lost. It is not flooded, because B is a known entry. "
    "The switch learns the new port as soon as B sends any frame on port four. And B's addresses need not change: the port is not part of the MAC or IP address, provided B stays in the same subnet. "
    "This is exactly the lesson of the last part of Problem four. Remember: the ARP table maps IP to MAC, the switch table maps MAC to port.",
    chapter="Old recap: STP and layer 3"))
A(S(table("Old recap: three-port switch, three frames", ["Frame", "Learns", "Decision"], [520, 280, 920], [
        ("A to B (arrives on port 1)", "A = 1", "B unknown: flood on ports 2 and 3"),
        ("C to A (arrives on port 3)", "C = 3", "A known on 1: send on port 1 only"),
        ("B to C (arrives on port 2)", "B = 2", "C known on 3: send on port 3 only")],
        size=30, y0=250, rowh=100, note="Final table: A = 1, B = 2, C = 3. The switch learns from SOURCES even when the destination is unknown. The order matters."),
    "A three-port learning switch with A on port one, B on two and C on three. The table starts empty. Frames: A to B, then C to A, then B to C. "
    "First frame: the switch learns A on port one. B is unknown, so it floods to ports two and three. Second: it learns C on port three, and A is known, so it sends only on port one. Third: it learns B on port two, and C is known, so only port three. The final table has all three, and the order of the frames mattered."))
A(S(custom("The two-subnet network of the old recap", p_net10("plain")),
    "Now the two-subnet network of the old recap. On the left, subnet ten dot fourteen dot one, there are switches two, five, seven and nine, with hosts A on S nine and B on S seven. On the right, subnet ten dot fourteen dot two, switches one, four, six and eight, with hosts C and D. "
    "The router R connects S two and S one. Every switch-to-switch link is a separate Ethernet segment with cost one. The router does not bridge broadcasts, so STP runs on each side separately. "
    "The question: find the root in each subnet, the root port of S nine and S eight, and the blocked ends."))
A(try_it("STP on the 10.14 network", "Left side: S2, S5, S7, S9. Count the cost from S2. When two paths cost the same, compare the sender's ID.",
         "Pause the video. Find the roots, the root ports of S nine and S eight, and every link with a blocked endpoint. The hint on the slide: when equal-cost paths exist, compare the sender bridge ID.",
         steps="Costs are 1 per link. Lowest ID is root."))
A(S(custom("STP solution: roots S2 and S1", p_net10("solved", roots=True)),
    "The solution. Roots: S two on the left, S one on the right. S nine is two links from S two, through S five or S seven: a tie. The sender with the lower ID wins, S five, so that is S nine's root port. "
    "On the S five to S seven link both ends are at distance one, and S five has the lower ID, so S seven blocks. On S seven to S nine, S nine is farther, so S nine blocks. The right side mirrors it: S eight's root port points to S four, S six blocks on S four to S six, and S eight on S six to S eight.",
    exam="STP roots, root ports, blocked ends; tie-break by sender ID"))
A(S(calc("STP rules used above", [
        ("Root: lowest bridge ID in each component (S2 left, S1 right; R is not a bridge).", INK, 38),
        ("Root port: the link with the lowest cost to the root; tie: lower sender ID, then lower port ID.", INK, 38),
        ("S9: via S5 = 2, via S7 = 2. Tie. S5 < S7, so the root port goes to S5.", CYAN, 38),
        ("Designated port per segment: the switch closest to the root; tie: lower ID.", INK, 38),
        ("Blocked: S7 on S5-S7; S9 on S7-S9; S6 on S4-S6; S8 on S6-S8.", RED, 38)], y0=240, gap=20),
    "Here are the rules behind it. The root is the lowest ID. The root port is the lowest cost to the root, and on a tie, the lower sender ID wins. A designated port is the switch closest to the root on each segment, again ties by ID. Everything else is blocked. "
    "Notice a blocked port only blocks its own end. The other end of a dashed link is still a designated port, and can forward."))
A(S(custom("Link S2-S7 fails: the new tree", p_net10("fail", roots=True)),
    "A link fails. The link S two to S seven is cut. Does the root change? No, S two is still the lowest ID. S seven loses its direct path, so now it reaches S two through S five, cost two. S nine still prefers S five. "
    "On the S seven to S nine link both are at distance two, and S seven has the lower ID, so S nine stays blocked. The active edges are S two to S five, S five to S seven, and S five to S nine. The S five to S seven link was blocked before, and is now active.", exam="Link failure: redo STP from the new graph"))
A(S(custom("A to B, then B to A: who learns what", p_net10("solved", path=[("S9", "S5"), ("S5", "S2"), ("S2", "S7")], roots=True)),
    "A conversation. Restore the original topology. Tables are empty. A sends to B, then B replies. Why is the first frame flooded? B is unknown. S nine learns A, floods through S five and S two to S seven, and each switch learns A on its incoming port. S seven delivers it to B. The router also hears it on its left interface, but does not forward it to the right as an Ethernet frame. "
    "Four switches learn A: S nine, S five, S two and S seven. The reply B to A is a known path, B, S seven, S two, S five, S nine, A, and on the way every switch learns B in the other direction."))
A(S(table("Old recap: crossing the router", ["Field", "LAN 1: A to RL", "LAN 2: RR to C"], [420, 620, 680], [
        ("Source MAC", "MAC(A)", "MAC(RR)"),
        ("Destination MAC", "MAC(RL)", "MAC(C)"),
        ("Source IP", "10.14.1.10", "10.14.1.10"),
        ("Destination IP", "10.14.2.10", "10.14.2.10"),
        ("IP TTL", "h", "h - 1")],
        size=32, y0=290, rowh=84, note="A sees C outside its /24 and sends to its GATEWAY MAC(RL). Does an Ethernet broadcast from A cross R? No: a router bounds the broadcast domain."),
    "Crossing the router. A sends to C, in the other subnet. Gateways are RL, ten dot fourteen dot one dot one, and RR, ten dot fourteen dot two dot one. A sees that C is outside its slash twenty-four and sends the frame to the MAC of RL, not to C. "
    "R extracts the packet and builds a new frame: source MAC RR, destination MAC C. The IP addresses stay the same, assuming no NAT, and the TTL drops by one. A broadcast from A never crosses R: it is the boundary of the broadcast domain.",
    exam="Header changes at the router: MACs change, IPs stay, TTL minus 1"))
A(S(calc("Old recap: subnet arithmetic (video 8)", [
        ("192.168.12.110/27: 27 network bits, 5 host bits, 2 to the 5 = 32 addresses per block.", INK, 40),
        ("The block that contains .110 starts at .96 (96 = 3 x 32).", INK, 40),
        ("Network 192.168.12.96/27, broadcast 192.168.12.127, usable hosts .97 to .126.", GREEN, 40),
        ("Is 192.168.12.129 in the same subnet? NO (the next block starts at .128): use the default gateway.", ORANGE, 40)], y0=250),
    "A quick recap of the subnet question, solved in full in video eight. Slash twenty-seven means five host bits, thirty-two addresses per block. The block holding dot one-ten starts at dot ninety-six. "
    "So the network is dot ninety-six slash twenty-seven, the broadcast is dot one twenty-seven, and the usable hosts are dot ninety-seven to dot one twenty-six. Dot one-twenty-nine is in the next block, so it is outside, and the host must use its default gateway."))
A(try_it("Gateway ARP trace", "A has IP 10.14.1.10, gateway 10.14.1.1, knows the DNS server is 10.14.2.53. Its ARP cache and R's are empty. Which IP does A ARP for first?",
         "Pause the video. Which IP address does A ask for in its first ARP request? Does A ever ARP for the DNS server directly? And which IP does the router resolve on the other subnet?",
         steps="Question: write the six steps, left subnet and right subnet."))
AR = [("1", "A: ARP request for 10.14.1.1", "broadcast on the left subnet; find RL"),
      ("2", "RL: ARP reply to A", "unicast back with the gateway MAC"),
      ("3", "A: IP packet to 10.14.2.53", "Ethernet destination is MAC(RL)"),
      ("4", "RR: ARP request for 10.14.2.53", "broadcast on the right subnet; find the server's MAC"),
      ("5", "Server: ARP reply to RR", "unicast back to the router"),
      ("6", "RR: forwarded IP packet", "new Ethernet frame addressed to the server")]
A(S(table("Old recap: the necessary ARP exchanges", ["#", "Message", "Where and why"], [60, 780, 880], AR, size=30, y0=230, rowh=80,
          kinds=["ARP", "ARP", "DATA", "ARP", "ARP", "DATA"],
          note="Answers: A asks for 10.14.1.1 (the gateway), never for 10.14.2.53; the router resolves 10.14.2.53. If the switch tables are empty, the first unicast may be flooded."),
    "The solution. One: A broadcasts an ARP request for ten dot fourteen dot one dot one, the gateway. Two: RL replies, unicast. Three: A sends the IP packet for the server, with the destination MAC of RL. "
    "Four: on the right, RR broadcasts an ARP request for the server. Five: the server replies. Six: R forwards the packet in a new frame to the server. So A never ARPs for the server, and the router does. "
    "And if the switch table is empty but the ARP cache is full, the first unicast is flooded, not single-path.", exam="ARP for the gateway only; router ARPs on the far side"))
A(S(calc("Old recap: DHCP and the DHCP relay puzzle", [
        ("DHCP in order: Discover, Offer, Request, ACK. The client learns IP lease, mask, default gateway, DNS. Start: src 0.0.0.0, dst 255.255.255.255.", INK, 34),
        ("Puzzle: the only DHCP server is on 10.14.2.0/24. A new host A on the left has no IP. Why can't the server hear its Discover?", CYAN, 34),
        ("It is a local broadcast, and R does not forward L2 broadcasts.", GREEN, 34),
        ("A relay on RL forwards it by unicast to the server, with giaddr = the client's subnet 10.14.1.0/24.", GREEN, 34),
        ("The server picks an address from the LEFT pool (10.14.1.0/24), not from its own subnet. Offers return via the relay.", GREEN, 34),
        ("Would it work with only a 10.14.2.0/24 pool? No: it needs a pool for A's subnet.", RED, 34)], y0=215, gap=14),
    "DHCP in the old recap: Discover, Offer, Request, ACK. The client learns an address, mask, gateway and DNS server. The first messages are broadcasts from zero dot zero dot zero dot zero. "
    "The relay puzzle. The only DHCP server is on the right subnet, and a new host on the left broadcasts a Discover. The router does not forward layer two broadcasts, so a relay on its left interface forwards it as a unicast, marked with the client's subnet in giaddr. "
    "The server chooses from the left pool, not its own, and with only a right-hand pool it would fail. Offers and ACKs return through the relay."))
A(S(table("Old recap: quick layer 2 / layer 3 quiz", ["Statement", "Answer", "Why"], [820, 160, 740], [
        ("An ARP request for a remote server's MAC crosses ordinary routers", "False", "ARP is local to the broadcast domain"),
        ("A learning switch normally records the source MAC of an incoming frame", "True", "switches learn from sources"),
        ("DNS must finish before a host knows the server's IP (if not cached)", "True", "name resolution produces the IP"),
        ("A router has one single MAC address for all its ports", "False", "each interface has its own MAC")],
        size=30, y0=250, rowh=110),
    "The old recap has a quick quiz. One: an ARP request for a remote server crosses ordinary routers. False, ARP is local. Two: a learning switch records the source MAC of an incoming frame. True. Three: DNS must finish before the host knows the server's IP, if nothing is cached. True. Four: a router has a single MAC for all its ports. False, every interface has its own."))
A(S(table("Old recap: one last integrated question", ["Question", "Answer"], [780, 940], [
        ("1. Which protocol gives the initial IP configuration?", "DHCP (a relay if the server is remote)"),
        ("2. Which resolves the gateway's link-layer address?", "ARP, for the default gateway interface"),
        ("3. Which resolves the website's IP address?", "DNS: resolver, root, TLD, authoritative"),
        ("4. What does the switch do if the next-hop MAC is unknown?", "Floods in the active STP tree; learns the source"),
        ("5. What stays constant and what changes at the first router?", "IPs stay; Ethernet addresses replaced; TTL minus 1")],
        size=29, y0=215, rowh=120),
    "The last integrated question of the old recap. A new host joins an Ethernet LAN behind a router and opens an external website by name, with empty caches. One: DHCP. Two: ARP, for the gateway. Three: DNS. "
    "Four: if the next-hop MAC is unknown to a switch, it floods the frame within the active tree and learns the source. Five: the IP endpoints stay the same, the Ethernet addresses are replaced at the router, and the TTL drops by one. That is the whole story of this video in five lines."))

# ---------------- Chapter 6: comparing versions ----------------
A(S(table("OLD versus NEW: where they differ", ["Item", "OLD", "NEW", "Verdict"], [640, 240, 240, 600], [
        ("Claim E: switch 11 has 4 IPs (R6: True)", "False", "False", "False: both recaps agree; R6 differs"),
        ("Claim F: switch 11 has 4 MACs (R6: True)", "False", "True", "Follow NEW (26 Nov); confirm with TA"),
        ("Problem 4 row 3: destination MAC", "MAC(R0,3)", "MAC(R0,3)", "R0,3 in all documents"),
        ("Problem 4 table", "5 rows", "5 rows", "needs a 6th: forwarded IP"),
        ("Week-6 Problems 1-3", "missing", "included", "NEW restores them"),
        ("Q1 (2025 B network), Q2A, Q2B", "absent", "present", "only in NEW"),
        ("10.14 network, gateway ARP, DNS timeline", "present", "absent", "only in OLD")],
        size=27, y0=215, rowh=78, note="Problem 4 says 'the messages in question 1': those messages are in the NEW recap and R6 (as Problem 2), not in the old recap."),
    "The two versions side by side. Claim F, four MAC addresses on switch eleven: the old version says false, the new one and Recitation six say true. Follow the newest version, because every port is an interface with a MAC, and confirm it with the teaching assistant. "
    "Claim E, four IP addresses: Recitation six said true, but both recaps say false, which is right. "
    "The Problem four table is identical in all three documents, with R zero port three as the destination MAC of row three; it just lacks its last row. "
    "The old version alone has the ten dot fourteen network, gateway ARP and the timeline. The new one alone has Problems one to three, Question one, and the DNS questions. You need both.",
    chapter="Both versions: mix-ups and summary", exam="Switch: MAC per port, no IP. Router: both, per port"))
A(S(bullets("Common mix-ups", [
    "Learning a destination MAC because a frame is addressed to it: only SOURCES are learned",
    "Treating a switch as a router, or assuming ARP broadcasts cross routers",
    "Confusing destination IP (the remote endpoint) with destination MAC (the next hop)",
    "Forgetting that a message between subnets is TWO frames, heard on both sides",
    "ARP for a DNS server that is behind R0 (wrong), or forgetting R0's own ARP",
    "Assuming all DNS records share one TTL, or that one DNS failure erases all caches at once"]),
    "The common mix-ups. Learning a destination MAC because a frame is addressed to it: switches learn sources only. Treating a switch as a router, or thinking ARP crosses routers. Confusing the destination IP, the remote end, with the destination MAC, the next hop. "
    "Forgetting that a message between subnets is two frames, heard on both sides. Writing an ARP for a DNS server that is behind R zero, or forgetting R zero's own ARP. And thinking that all DNS records share the same TTL, or that one server failing erases every cache at once."))
A(S(bullets("Summary", [
    "Switch: learn the source, forward by the destination; order of frames matters",
    "STP: lowest ID root, root ports, designated ports, tie-break by sender ID; R0 splits the network into separate trees",
    "Layer 3: same subnet means the destination's MAC, otherwise the gateway's; IPs fixed, MACs rewritten, TTL minus 1",
    "DHCP four messages; relay for a remote server needs a pool for the client's subnet",
    "Message table: DHCP, ARP, DNS, data, with the right LAN",
    "DNS: referrals long TTL, final A short TTL; one TLD server is a single point of failure"]),
    "To sum up. Switches learn sources and forward by destination, and the order of the frames matters. In STP, the lowest ID is the root, with tie-breaks by sender ID, and the router splits the network into separate trees. "
    "At layer three, the destination MAC is the host's own if it is on the same subnet, and the gateway's otherwise. IPs stay, MACs change, the TTL drops. DHCP has four messages and a relay needs a pool for the client's subnet. The message table runs DHCP, ARP, DNS, data. "
    "And in DNS, stable referrals get long TTLs, the final answer gets a short one, and one lone authoritative server is a single point of failure."))
A(S(bullets("Answer from memory before video 12", [
    "1. In frame 5 of Q1.3, why is leg 2 heard only on A, B, E and G and not flooded?",
    "2. When S1 is replaced by S12, which switch is the new right root, and which switch blocks M?",
    "3. List the rows of the Q1.5 table, and say which rows disappear if the DNS server were on H4's LAN"]),
    "Answer from memory before video twelve. One: in frame five of Question one point three, why is the second leg heard only on A, B, E and G? Two: when S one is replaced by S twelve, which switch becomes the right root, and which switch blocks LAN M? "
    "Three: list the rows of the Question one point five table, and say what changes if the DNS server were on H four's own LAN. Pause and answer out loud. Video twelve covers network shapes and topologies.", pause=1.5))

# ---------------- data ----------------
QUESTIONS = [
    {"q": "New recap Q1.2 (= 2025 Moed B Q1 item 2): S1 is replaced by S12 (ID 12). Which switch becomes the root of the right-hand tree?",
     "options": ["S12", "S2", "S3", "S5"], "answer": 1,
     "explain": "The lowest ID left on the right side is S2. (Like 2025 Moed B, Q1 item 2.)", "exam": True},
    {"q": "In Q1.3 (2025 Moed B), H5 sends to H2 after frames 1-4. Which LANs hear the whole message (both legs)?",
     "options": ["J, H, A, B, E, G", "J, H, A, B, C, D, E, F, G", "J, H, A, G", "K, L, J, A, G"], "answer": 0,
     "explain": "Leg 1: J and H (S3 knows R0 on H). Leg 2: R0 on A, then B (S7), E (S6), G (S10); S8 and S9 drop. (2025 Moed B, Q1 item 3.)", "exam": True},
    {"q": "H1 (left, no DHCP server on its side) must get an address automatically. What do you configure?",
     "options": ["Only a bigger lease time", "R0 as DHCP relay toward the server, and a pool for H1's subnet on the server",
                 "A second spanning tree", "An ARP entry for the server in every switch"], "answer": 1,
     "explain": "The relay forwards the Discover by unicast with giaddr; the server needs a pool for the client's subnet. (New recap Q1.4.)", "exam": True},
    {"q": "Problem 2: e sends to b (different subnets, switch tables erased). Which segments hear the message?",
     "options": ["D and E only", "A, B, C, X, Y, Z only", "All eight: D, E and A, B, C, X, Y, Z", "D, E, X"], "answer": 2,
     "explain": "Frame 1 (e to R0 port 2) is heard on E and D; R0's new frame is flooded on the left because b is unknown. (New recap Problem 2.)"},
    {"q": "After the six messages of Problem 2, what is switch 11's entry for b?",
     "options": ["port 4", "port 1", "no entry", "port 3"], "answer": 2,
     "explain": "b never sent anything, so it was never learned. Only sources are learned. (New recap Problem 3.)", "exam": True},
    {"q": "Claim: 'Switch 11 has at least 4 MAC addresses.' Which statement is right?",
     "options": ["False, a switch has no MAC address", "True, each port is an interface with its own MAC (the 26 Nov version)",
                 "True, but only because it also has IP addresses", "False, a switch has exactly one MAC"], "answer": 1,
     "explain": "The versions disagree: NEW recap (26 Nov) and Recitation 6 say True; the old 23 Nov slide said False. Follow the newest version and confirm with the TA. A switch has no IP address (claim E is False)."},
    {"q": "Old recap 10.14 network: what is S9's root port, given S5 and S7 both sit one link from the root S2?",
     "options": ["toward S7", "toward S5 (tie, lower sender ID)", "toward S2 directly", "S9 has no root port"], "answer": 1,
     "explain": "Both paths cost 2, so the lower sender ID wins: S5 < S7. (Old recap, STP worked solution.)", "exam": True},
    {"q": "The link S2-S7 fails (old recap). Which links are active on the left?",
     "options": ["S2-S5, S5-S7, S5-S9", "S2-S5, S2-S7, S7-S9", "S5-S7 and S7-S9", "none"], "answer": 0,
     "explain": "S2 stays root; S7 reaches it through S5; S7-S9 stays blocked at S9 (S7 has the lower ID at equal distance)."},
    {"q": "Drekflix (new recap Q2A): which record should get the one-minute TTL?",
     "options": ["root to .com referral", "the final A record of the video server", "ns1.drekflix.com's NS referral", "the .com NS record"], "answer": 1,
     "explain": "The final A record changes with server load, so it must expire quickly; the referrals are stable and can last a day.", "exam": True},
    {"q": "A host in 10.14.1.0/24 sends to 10.14.2.53 (empty caches). Which IP does it ARP for first?",
     "options": ["10.14.2.53", "10.14.1.1 (the gateway)", "10.14.2.1", "255.255.255.255"], "answer": 1,
     "explain": "The destination is in another subnet, so the host ARPs for its gateway; the router ARPs for 10.14.2.53 on the far side. (Old recap.)"},
    {"q": "Explain Q2B: why does the loss of the only .mad TLD server hurt more and more over hours or days, instead of at once?",
     "open": True,
     "explain": "Resolvers cached the .mad delegation (NS) and A records at different times, each with its own TTL. Cached answers keep working until they expire. As they expire, more resolvers must query the dead server and cannot complete a new lookup. Hosts and established connections are unaffected; only new name lookups fail. (Same idea as 2025 Moed B Q4.1 on caching and TTL.)"},
    {"q": "H4 boots and sends one UDP message to a website. DHCP server on H4's side of R0, DNS server behind R0. List the message rows in order.",
     "open": True,
     "explain": "Four DHCP (discover, offer, request, ACK, by broadcast; src IP 0.0.0.0 for discover and request). ARP request for R0's MAC (broadcast) and the reply (unicast). DNS query to R0's MAC (dst IP DNS), then R0's own ARP on the far LAN, the query forwarded, the answer back, delivered with src MAC R0. Finally the UDP message to R0's MAC with the website's IP. On the exam's LAN K only 9 rows appear (R0's ARP for DNS is not heard there). (2025 Moed B Q1 item 4.)", "exam": True},
]

CHEATSHEET = [
    "Switch: learn SOURCE port; destination known elsewhere: send there; known on arrival port: drop; unknown/broadcast: flood. Keep a notebook per switch; frame order matters.",
    "A message between subnets = TWO frames (host to R0 MAC; R0's new frame to the target). Both sides hear them; switches learn R0's MAC from R0's own frames.",
    "STP: root = lowest ID per component (R0 splits components); root port = lowest cost, tie: lower sender ID; designated switch per LAN = nearest, tie: lower ID; the rest blocked. Leaf switches may forward on one port only.",
    "2025 Moed B Q1: roots S6 and S1; S1 -> S12 gives root S2 and M hangs from S4. Six frames: A-G; G,E,B,D; H-M; A-G,H,M,K; J,H,A,B,E,G; D,B,A,H,J.",
    "Relay: R0 forwards Discover by unicast with giaddr; the server needs a pool for the client's subnet. The relay is not a bridge.",
    "Message table order: DHCP (4: 0.0.0.0 and BC3 on discover/request), ARP for R0 (or for DNS if on the same LAN), DNS query to R0's MAC, R0's own ARP, DNS answer, data. Observe the LAN the question asks about (K, or H and A).",
    "Router: IP and MAC per port; IP never changes, MACs rewritten, TTL minus 1. Switch: MAC per port, no IP. ARP request broadcast, reply unicast; ARP stays in the subnet.",
    "Gateway ARP trace: host ARPs for the gateway only, router ARPs for the destination; switch with empty table floods an unknown unicast.",
    "DNS referral path: client, resolver, root (NS .com), TLD (NS org), org server (maybe NS for the country), country server (A). TTL is set by the serving server.",
    "TTL choice: day for stable referrals, minute for load-balanced final A. One TLD server is a single point of failure; the outage grows as caches expire.",
    "Claim F (switch 11 has 4 MACs): old recap False, NEW recap and R6 True. Follow NEW (26 Nov), confirm with the TA. Switch has no IP (claim E False). Old Problem 4 table lacks the final forwarded IP row.",
]

EXAM_FOCUS = [
    "Question 1 of 2025 Moed B: trees (S6 and S1), replacement of S1 by S12 (root S2), six frames with learning, the 9-row message table.",
    "Notebook method for switches: learn SOURCES after every frame; cross-router messages are two frames.",
    "Message table logic: where DHCP, DNS and R0 sit decides the ARP rows; destination MAC is R0's for anything off-subnet.",
    "DNS: referral chain, TTL choice, caching and a lost server (gradual outage).",
    "STP tie-breaks: lower sender ID, per-LAN designated switch, a failed link (old recap 10.14 network).",
]

EXAM_PRACTICE = [
    "2025 Moed B, Question 1, all four items (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf (this video solves them).",
    "2025 Moed B, Question 4 item 1 (DNS and TTL) (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf (video 9).",
    "2025 Moed A, Question 1 (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf (same format, different network).",
    "2023 Moed A, Question 1 (exam/67594_2023_1_1_1.pdf) and 2023 Moed B, Question 1 (exam/67594_2023_1_2_1.pdf); official solutions: exam/exam - solved/Exam_2023A_-_solution.pdf and exam/exam - solved/Exam 2023B - solution (1).pdf.",
    "Week 7 Recap, both versions (Recitations/Week 7 Recap.pdf and Recitations/Week 7 Recap (26 Nov).pdf): redo Problems 2-4, Q1.1-Q1.5, Q2A and Q2B without looking.",
]

# ---- keep only the genuinely recurring exam badges, and say them aloud once
_KEEP = {
    30: "Important for the exam: this is Question one of the 2025 Moed B exam, and every exam has a Question one like it. ",
    32: "Important for the exam: Question one always starts by asking how many spanning trees there are and who the roots are. ",
    38: "Important for the exam: Question one always asks which LANs hear each of six frames. ",
    49: "Important for the exam: Question one always ends with a message table like this one. ",
    60: "Important for the exam: the TTL choice and why caches make failures gradual come back in DNS questions. ",
    69: "Important for the exam: roots, root ports and blocked ends, with ties broken by the sender's ID. ",
}
for _i, _sc in enumerate(SCENES):
    if _i in _KEEP:
        _sc.say = _KEEP[_i] + _sc.say
    else:
        _sc.exam = None
