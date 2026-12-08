from engine import *
import collections, copy

EX = "exam/67594_2023_1_1_1.pdf"          # 2023 Moed A, the exam we solve
SOL = "exam/exam - solved/Exam_2023A_-_solution.pdf"  # its official solution

VIDEO = {
    "id": "v11-exam-workshop-question-1",
    "number": 11,
    "lecture": 4,
    "lecture_title": "IP",
    "title": "Exam workshop: solving Question 1 step by step",
    "subtitle": "One real exam question (2023 Moed A), solved slowly: spanning trees, a replaced switch, who hears each message, and the table of DHCP, ARP and DNS messages",
    "source": "Past exams, Question 1 (every year)",
    "recitation": None,
}

# =====================================================================
#  The exam network (rebuilt from the 2023 Moed A figure) and a small simulator.
#  The simulator is used to double-check every answer against the official solution.
# =====================================================================
SW_LANS = {
    'S1': ['A', 'G', 'B'], 'S2': ['A', 'C'], 'S3': ['F', 'D'], 'S4': ['A', 'F', 'E'], 'S5': ['B', 'C', 'E', 'D'], 'S6': ['G', 'F', 'E'],
    'S7': ['H', 'I'], 'S8': ['I', 'J'], 'S9': ['L', 'M', 'J', 'K'], 'S10': ['H', 'L', 'M'], 'S11': ['H', 'M'],
}
HOST_LAN = {'H1': 'A', 'H2': 'D', 'H3': 'E', 'H4': 'J', 'H5': 'L', 'DHCP': 'C', 'DNS': 'K'}
LEFT_LANS = set("ABCDEFG")
R0_LANS = ('F', 'H')   # R0 touches LAN F (A-G group) and LAN H (H-M group)
def sid(n):
    return int(n[1:])

def stp(sw_lans):
    """Standard STP, all weights 1. Returns roles {(switch, lan): root|designated|blocked}, roots, cost per switch."""
    lans = sorted({l for v in sw_lans.values() for l in v})
    comps, seen = [], set()
    for s in sw_lans:
        if s in seen:
            continue
        comp, stack = {s}, [s]
        while stack:
            x = stack.pop()
            for l in sw_lans[x]:
                for y, ls in sw_lans.items():
                    if l in ls and y not in comp:
                        comp.add(y); stack.append(y)
        seen |= comp; comps.append(comp)
    roles, roots, cost = {}, [], {}
    for comp in comps:
        root = min(comp, key=sid); roots.append(root)
        dist = {root: 0}; q = collections.deque([root])
        while q:
            x = q.popleft()
            for l in sw_lans[x]:
                for y in comp:
                    if l in sw_lans[y] and y not in dist:
                        dist[y] = dist[x] + 2; q.append(y)
        cost.update(dist)
        rootport = {}
        for x in comp:
            if x == root:
                continue
            best = None
            for l in sw_lans[x]:
                cands = [(dist[y] + 2, sid(y)) for y in comp if y != x and l in sw_lans[y]]
                if cands:
                    key = (min(cands), l)
                    if best is None or key < best:
                        best = key
            rootport[x] = best[1]
        for l in lans:
            on = [x for x in comp if l in sw_lans[x]]
            if not on:
                continue
            des = min(on, key=lambda x: (dist[x], sid(x)))
            for x in on:
                if rootport.get(x) == l:
                    roles[(x, l)] = 'root'
                elif x == des:
                    roles[(x, l)] = 'designated'
                else:
                    roles[(x, l)] = 'blocked'
    return roles, roots, cost

ROLES1, ROOTS1, COST1 = stp(SW_LANS)
SW_LANS2 = dict(SW_LANS); SW_LANS2['S12'] = SW_LANS2.pop('S1')
ROLES2, ROOTS2, COST2 = stp(SW_LANS2)
FWD1 = {k for k, v in ROLES1.items() if v != 'blocked'}
FWD2 = {k for k, v in ROLES2.items() if v != 'blocked'}
def deliver(fwd, tables, src, dst_mac, start_lan):
    heard = [start_lan]; queue = [(None, start_lan)]; done = set()
    while queue:
        sender, lan = queue.pop(0)
        for (sw, l) in sorted(fwd):
            if l != lan or (sw, lan) in done or sw == sender:
                continue
            done.add((sw, lan))
            tables[sw][src] = lan
            if dst_mac != 'BC' and dst_mac in tables[sw]:
                outs = [tables[sw][dst_mac]] if tables[sw][dst_mac] != lan else []
            else:
                outs = [l2 for (s2, l2) in sorted(fwd) if s2 == sw and l2 != lan]
            for o in outs:
                if o not in heard:
                    heard.append(o)
                queue.append((sw, o))
    return heard

def message(fwd, tables, src, dst):
    sl, dl = HOST_LAN[src], HOST_LAN[dst]
    if (sl in LEFT_LANS) == (dl in LEFT_LANS):
        return [deliver(fwd, tables, src, dst, sl)]
    h1 = deliver(fwd, tables, src, 'R0', sl)
    r0in = R0_LANS[0] if sl in LEFT_LANS else R0_LANS[1]
    assert r0in in h1
    h2 = deliver(fwd, tables, 'R0', dst, R0_LANS[1] if sl in LEFT_LANS else R0_LANS[0])
    return [h1, h2]


MSGS = [('H1', 'H2'), ('H1', 'H5'), ('H2', 'H1'), ('H3', 'H5'), ('H5', 'H2'), ('H4', 'H5')]
OFFICIAL = [set("ABCDEFG"), set("ABCDEFGHIJKLM"), set("DBA"), set("ABCDEFGHIJKLM"), set("LHFABD"), set("JIHLK")]
SNAPS = [{s: {} for s in SW_LANS}]
HEARD = []
_tabs = {s: {} for s in SW_LANS}
for _src, _dst in MSGS:
    _legs = message(FWD1, _tabs, _src, _dst)
    HEARD.append(_legs)
    SNAPS.append(copy.deepcopy(_tabs))
for _i, _legs in enumerate(HEARD):   # verify against the official solution (Exam_2023A_-_solution.pdf, pages 3-4)
    assert set().union(*map(set, _legs)) == OFFICIAL[_i], (_i, _legs)
# trees: official solution page 3 (part 1) and page 3 (part 2)
assert ROOTS1 == ['S1', 'S7'] and ROOTS2 == ['S2', 'S7'], (ROOTS1, ROOTS2)
_blk = lambda R: {k for k, v in R.items() if v == 'blocked'}
assert _blk(ROLES1) == {('S3', 'D'), ('S5', 'C'), ('S5', 'E'), ('S6', 'E'), ('S6', 'F'), ('S9', 'L'), ('S9', 'M'), ('S11', 'M')}
assert _blk(ROLES2) == {('S3', 'D'), ('S5', 'E'), ('S6', 'F'), ('S6', 'G'), ('S9', 'L'), ('S9', 'M'), ('S11', 'M'), ('S12', 'B')}
_off1 = {('S1', 'A'), ('S1', 'G'), ('S1', 'B'), ('S2', 'A'), ('S2', 'C'), ('S4', 'A'), ('S4', 'F'), ('S4', 'E'), ('S5', 'B'), ('S5', 'D'),
         ('S7', 'H'), ('S7', 'I'), ('S10', 'H'), ('S10', 'L'), ('S10', 'M'), ('S8', 'I'), ('S8', 'J'), ('S9', 'J'), ('S9', 'K')}
assert _off1 <= FWD1 and {k for k in FWD1 - _off1} == {('S3', 'F'), ('S6', 'G'), ('S11', 'H')}   # the 3 dead-end switches the official figure leaves bare
_off2 = {('S2', 'A'), ('S2', 'C'), ('S12', 'A'), ('S12', 'G'), ('S4', 'A'), ('S4', 'F'), ('S4', 'E'), ('S5', 'C'), ('S5', 'B'), ('S5', 'D')}
assert _off2 <= FWD2 and FWD2 - _off2 - {k for k in FWD2 if k[0] in ('S7', 'S8', 'S9', 'S10', 'S11')} == {('S3', 'F'), ('S6', 'E')}
assert COST1['S3'] == 4 and COST1['S9'] == 4 and COST2['S6'] == 4 and COST2['S12'] == 2
# DHCP: the broadcast from E reaches the server on C, and the broadcast offer from C reaches E (no relay needed)
assert 'C' in deliver(FWD1, {s: {} for s in SW_LANS}, 'H3', 'BC', 'E') and 'E' in deliver(FWD1, {s: {} for s in SW_LANS}, 'DHCP', 'BC', 'C')
# pause-question check: (e) with empty right-hand tables floods the whole H-M group
assert set(deliver(FWD1, {s: {} for s in SW_LANS}, 'H5', 'R0', 'L')) == set("LHMIJK")
# part (e): who knows what going in
assert SNAPS[4]['S10']['R0'] == 'H' and 'H5' not in SNAPS[5]['S8'] and 'H5' not in SNAPS[5]['S9'] and SNAPS[5]['S7']['H5'] == 'H' and SNAPS[5]['S10']['H5'] == 'L'

# =====================================================================
#  Drawing the network (same orientation as the exam figure: the H-M group on the page-left, the A-G group on the page-right)
# =====================================================================
LANPOS = {'H': (458, 133, 52), 'L': (211, 306, 52), 'M': (464, 353, 52), 'I': (729, 312, 52), 'J': (628, 491, 52), 'K': (264, 541, 52),
          'A': (1084, 108, 54), 'G': (1150, 225, 52), 'B': (1410, 108, 52), 'C': (1550, 90, 50), 'D': (1488, 352, 52), 'E': (1208, 400, 52), 'F': (1043, 383, 52)}
SWPOS = {'S1': (1300, 150), 'S2': (1255, 30), 'S3': (1230, 540), 'S4': (1028, 223), 'S5': (1438, 222), 'S6': (1215, 290), 'S7': (565, 210),
         'S8': (690, 393), 'S9': (327, 407), 'S10': (320, 177), 'S11': (459, 272)}
HOSTPOS = {'H1': (1083, 62, 'A'), 'H2': (1495, 435, 'D'), 'H3': (1210, 443, 'E'), 'H4': (628, 437, 'J'), 'H5': (212, 246, 'L'), 'DHCP': (1588, 180, 'C'), 'DNS': (264, 585, 'K')}
R0POS = (880, 222); NETPOS = (885, 85)
FULL = dict(ox=10, sx=1.15, oy=235, sy=1.1, k=1.0)
SMALL = dict(ox=40, sx=0.68, oy=190, sy=1.05, k=0.72)
LINKC = (100, 116, 139)
ROLECOL = {'root': ORANGE, 'designated': GREEN, 'blocked': RED}

def P(sc, x, y):
    return (sc['ox'] + (x - 90) * sc['sx'], sc['oy'] + (y - 45) * sc['sy'])

def lan_pt(sc, lan, fromx):
    cx, cy, hw = LANPOS[lan]
    x = min(max(fromx, cx - hw), cx + hw)
    return P(sc, x, cy)

def dline(d, a, b, col, w=4, dash=14):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(int(L // dash), 1)
    for i in range(0, n, 2):
        t0, t1 = i / n, min((i + 1) / n, 1)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=w)

def draw_net(d, sc=FULL, layers=("lan", "sw", "links", "r0", "hosts"), roles=None, only_roles=None, hear=None, hear2=None, roots=(), costs=None,
             names=None, ring=None, tint=None, dim_r0=False, sw_hl=(), sw_pos_skip=(), lan_note=None, neutral=False):
    k = sc['k']; names = names or {}; tint = tint or {}; ring = ring or {}; hear = hear or []; hear2 = hear2 or []
    big = k >= 0.9
    # links first (under nodes)
    if "links" in layers:
        for sw, lans in SW_LANS.items():
            for l in lans:
                s = SWPOS[sw]; a = P(sc, *s); b = lan_pt(sc, l, s[0])
                role = None
                if roles is not None:
                    role = roles.get((sw, l)) or (roles.get(('S12', l)) if sw == 'S1' else None)
                if neutral and role:
                    if role != 'blocked':
                        d.line([a, b], fill=(120, 135, 165), width=4)
                    continue
                if role and (only_roles is None or role in only_roles):
                    col = ROLECOL[role]
                    if role == 'blocked':
                        dline(d, a, b, col, 5)
                        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                        r = 10 * (1 if big else 0.7); d.line([(mx - r, my - r), (mx + r, my + r)], fill=col, width=4); d.line([(mx - r, my + r), (mx + r, my - r)], fill=col, width=4)
                    else:
                        d.line([a, b], fill=col, width=int(6 * (1 if big else 0.8)))
                else:
                    d.line([a, b], fill=LINKC if roles is None else (60, 72, 92), width=3)
    if "r0" in layers:
        r0 = P(sc, *R0POS); net = P(sc, *NETPOS)
        d.line([r0, net], fill=LINKC, width=3)
        for l in R0_LANS:
            d.line([r0, lan_pt(sc, l, R0POS[0])], fill=(60, 72, 92) if dim_r0 else LINKC, width=3)
    if "hosts" in layers:
        for h, (x, y, l) in HOSTPOS.items():
            d.line([P(sc, x, y), lan_pt(sc, l, x)], fill=LINKC, width=3)
    # LAN bars
    if "lan" in layers:
        for l, (cx, cy, hw) in LANPOS.items():
            a = P(sc, cx - hw, cy); b = P(sc, cx + hw, cy)
            col = GREEN if l in hear else (CYAN if l in hear2 else (190, 200, 215))
            wd = int((12 if (l in hear or l in hear2) else 7) * (1 if big else 0.8))
            d.line([a, b], fill=col, width=wd)
            f = font(int(36 * k) if big else 26, True)
            d.text((b[0] + 8 * k, b[1] - 20 * k - (4 if big else 0)), l, font=f, fill=(col if (l in hear or l in hear2) else INK))
    if "sw" in layers:
        for sw, (x, y) in SWPOS.items():
            if sw in sw_pos_skip:
                continue
            nm = names.get(sw, sw)
            cx, cy = P(sc, x, y)
            w2, h2 = (40 if big else 27), (30 if big else 21)
            isroot = nm in roots or sw in roots
            fill = PALE_PU if isroot else CARD
            out = ORANGE if isroot else tint.get(sw, PURPLE)
            if sw in sw_hl or nm in sw_hl:
                out = PINK; fill = (80, 30, 60)
            d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], radius=8, fill=fill, outline=out, width=(5 if isroot or sw in sw_hl else 3))
            center_text(d, cx, cy, nm, int(30 * k) if big else 22, INK, True)
            if isroot:
                center_text(d, cx, cy - h2 - (16 if big else 11), "ROOT", int(22 * k) if big else 17, ORANGE, True)
            if costs and (sw in costs or nm in costs):
                c = costs.get(sw, costs.get(nm))
                center_text(d, cx, cy + h2 + (20 if big else 14), f"cost {c}", int(24 * k) if big else 17, ORANGE, True)
    if "r0" in layers:
        r0 = P(sc, *R0POS); net = P(sc, *NETPOS)
        circle(d, r0, int(32 * k), fill=(CARD if not dim_r0 else (22, 30, 46)), outline=(CYAN if not dim_r0 else DIM), width=4)
        center_text(d, r0[0], r0[1], "R0", int(30 * k) if big else 22, INK, True)
        box(d, (net[0] - 80 * k, net[1] - 20 * k, net[0] + 80 * k, net[1] + 20 * k), "Internet", fill=(22, 30, 46), outline=DIM, size=int(26 * k) if big else 19, color=GREY, radius=18)
    if "hosts" in layers:
        for h, (x, y, l) in HOSTPOS.items():
            cx, cy = P(sc, x, y); r = int(30 * k) if big else 21
            col = ring.get(h)
            if h in ('DHCP', 'DNS'):
                box(d, (cx - 38 * k - 6, cy - 20 * k - 4, cx + 38 * k + 6, cy + 20 * k + 4), h, fill=(PALE_TE if h == 'DHCP' else PALE_OR), outline=(col or (TEAL if h == 'DHCP' else ORANGE)), size=int(26 * k) if big else 19, bold=True, radius=10, width=(6 if col else 3))
            else:
                pts = [(cx, cy - r - 4), (cx + r + 8, cy), (cx, cy + r + 4), (cx - r - 8, cy)]
                d.polygon(pts, fill=(CARD if not col else (45, 38, 78)), outline=(col or PINK), width=(7 if col else 3))
                center_text(d, cx, cy, h, int(24 * k) if big else 18, INK, True)

def board(d, snap_idx, x=1170, y=215, w=700):
    """Switch memory after message snap_idx (0 = empty)."""
    cur, prev = SNAPS[snap_idx], SNAPS[max(snap_idx - 1, 0)]
    d.rounded_rectangle([x, y, x + w, y + 650], radius=16, fill=(22, 30, 46), outline=DIM, width=2)
    d.text((x + 24, y + 12), "What each switch has learned", font=font(30, True), fill=PURPLE)
    d.text((x + 24, y + 52), "host -> LAN it was heard from (new = green)", font=font(22), fill=GREY)
    yy = y + 96
    for sw in sorted(SW_LANS, key=sid):
        d.text((x + 24, yy), f"{sw}", font=font(26, True), fill=INK)
        xx = x + 110
        ents = cur[sw]
        if not ents:
            d.text((xx, yy + 2), "empty", font=font(24, italic=True), fill=DIM)
        for mac in ents:
            txt = f"{mac}>{ents[mac]}"
            new = prev[sw].get(mac) != ents[mac]
            d.text((xx, yy + 2), txt, font=font(24, new), fill=(GREEN if new else GREY))
            xx += int(d.textlength(txt, font=font(24, new))) + 20
        yy += 48

def bottom(d, text, size=30, col=INK, fill=CARD, outline=DIM, y=880, w=1740, x=90, bold=False):
    f = font(size, bold); lines = []
    for para in text.split("\n"):
        lines += wrap(d, para, f, w - 40)
    h = len(lines) * int(size * 1.3) + 28
    d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=fill, outline=outline, width=3)
    yy = y + 14
    for ln in lines:
        d.text((x + 20, yy), ln, font=f, fill=col); yy += int(size * 1.3)

def netscene(title, **kw):
    note = kw.pop('note', None); nstyle = kw.pop('nstyle', {}); sc = kw.pop('sc', FULL); brd = kw.pop('board', None); exam = kw.pop('exam', None)
    def p(d, im):
        draw_net(d, sc=sc, **kw)
        if brd is not None:
            board(d, brd)
        if note:
            bottom(d, note, **nstyle)
    f = custom(title, p)
    f._exam = exam
    return f

def letters(s):
    return ", ".join(sorted(s))

# ---------------- generic text diagrams ----------------
def p_learn_rules(d, im):
    rows = [("1  Learn", "Frame arrives on port X from source MAC S: write S -> X in the table.", PALE_TE, TEAL),
            ("2  Forward", "Destination MAC is in the table: send out of that port only (drop if it is the port it came from).", PALE_PU, PURPLE),
            ("3  Flood", "Destination unknown, or broadcast: send out of every forwarding port except the one it came from.", PALE_OR, ORANGE),
            ("4  STP", "Blocked ports neither receive nor forward data frames, so they never learn and never flood.", PALE_RE, RED)]
    y = 190
    for t, s, f, c in rows:
        box(d, (100, y, 1820, y + 150), "", fill=f, outline=c)
        d.text((140, y + 18), t, font=font(44, True), fill=c)
        text_block(d, (140, y + 80), s, 34, INK, maxw=1600)
        y += 180

def p_stp_rules(d, im):
    rows = [("Root", "Lowest switch ID in the connected group of switches."),
            ("Cost", "Count links from the root (all weights are 1)."),
            ("Root port", "Each non-root switch: the port on its cheapest path to the root. Tie: lower neighbour ID."),
            ("Designated switch", "Each LAN: exactly one switch forwards on it, the one closest to the root. Tie: lower switch ID."),
            ("Blocked", "Every other port of every switch."),
            ("Router", "R0 does NOT take part in STP: it splits the figure into groups, and STP runs separately in each.")]
    y = 180
    for t, s in rows:
        d.text((100, y + 6), t, font=font(36, True), fill=ORANGE)
        text_block(d, (560, y + 6), s, 34, INK, maxw=1280)
        y += 112

def p_l3_rules(d, im):
    for x0, x1, t in [(100, 880, "LAN 1  (subnet 1)"), (1040, 1820, "LAN 2  (subnet 2)")]:
        d.rounded_rectangle([x0, 200, x1, 540], radius=30, fill=(24, 38, 64), outline=(56, 90, 140), width=3)
        center_text(d, (x0 + x1) / 2, 232, t, 30, GREY)
    srv_ = lambda cx, cy, t, col=CARD, oc=PURPLE: box(d, (cx - 80, cy - 40, cx + 80, cy + 40), t, fill=col, outline=oc, size=30, bold=True)
    srv_(220, 330, "A"); srv_(220, 470, "C"); srv_(1700, 400, "B"); circle(d, (960, 370), 55, fill=CARD, outline=CYAN, width=5, text="R0", size=34)
    arrow(d, (310, 330), (870, 360), PURPLE, 4); arrow(d, (310, 470), (370, 470), GREEN, 4)
    d.line([(1015, 370), (1620, 400)], fill=GREY, width=4)
    text_block(d, (100, 580), "A sends to C (same subnet): destination MAC = C. Destination IP = C.", 34, GREEN, True, maxw=1700)
    text_block(d, (100, 660), "A sends to B (other subnet): destination MAC = R0 (the interface on A's LAN). Destination IP = B.", 34, ORANGE, True, maxw=1700)
    text_block(d, (100, 800), "The IP addresses stay A and B all the way. The MAC addresses are rewritten at every hop by R0. A broadcast never crosses R0.", 34, INK, maxw=1700)
    text_block(d, (100, 920), "BC2 = layer-2 broadcast (MAC FF:FF:FF:FF:FF:FF).  BC3 = layer-3 broadcast (IP 255.255.255.255).", 30, GREY, maxw=1700)


def p_dhcp_flow(step):
    def p(d, im):
        items = [("1", "H3 powers on.  No IP address yet, so: DHCP (4 messages).  The server is on LAN C, reached by broadcast through the switches.", PALE_PU, PURPLE),
                 ("2", "It must send to a NAME.  DHCP gave it the DNS server's IP.  Is DNS on my LAN?  No: it is behind R0.  So ARP for R0's MAC.", PALE_TE, TEAL),
                 ("3", "The DNS query goes to R0's MAC (destination IP = DNS), and the response comes back from R0's MAC.", PALE_OR, ORANGE),
                 ("4", "Finally the UDP message: destination IP = the web name, destination MAC = R0 (already known: no second ARP).", PALE_RE, RED)]
        y = 190
        for i, (n, t, f, c) in enumerate(items):
            if i <= step:
                box(d, (100, y, 1820, y + 170), "", fill=f, outline=c)
                d.text((140, y + 20), n, font=font(60, True), fill=c)
                text_block(d, (230, y + 28), t, 36, INK, maxw=1500)
            y += 195
    return p

ROWS = [("DHCP  DISCOVER", "0.0.0.0", "BC3", "H3", "BC2"),
        ("DHCP  OFFER", "DHCP", "BC3", "DHCP", "BC2"),
        ("DHCP  REQUEST", "0.0.0.0", "BC3", "H3", "BC2"),
        ("DHCP  ACK", "DHCP", "BC3", "DHCP", "BC2"),
        ("ARP  REQUEST  (R0's MAC?)", "-", "-", "H3", "BC2"),
        ("ARP  RESPONSE  (R0's MAC)", "-", "-", "R0", "H3"),
        ("UDP/DNS  QUERY", "H3", "DNS", "H3", "R0"),
        ("UDP/DNS  RESPONSE", "DNS", "H3", "R0", "H3"),
        ("UDP  (the user's message)", "H3", "MOODLE", "H3", "R0")]

def p_table(upto, hl=(), note=None, rows=None, cols=None):
    rows = rows or ROWS
    def p(d, im):
        xs = [100, 760, 1010, 1380, 1590, 1820]
        head = ["Message", "src IP", "dst IP", "src MAC", "dst MAC"]
        y = 215
        d.rectangle([100, y, 1820, y + 54], fill=PALE_PU, outline=PURPLE, width=2)
        for i, h in enumerate(head):
            d.text((xs[i] + 14, y + 7), h, font=font(30, True), fill=PURPLE)
        y += 54
        for r in range(len(rows)):
            on = r < upto
            fill = (45, 38, 78) if r in hl else ((28, 37, 56) if on else (20, 27, 43))
            d.rectangle([100, y, 1820, y + 54], fill=fill, outline=(51, 65, 85), width=2)
            if on:
                for i, v in enumerate(rows[r]):
                    col = INK
                    if i in (1, 2, 3, 4) and v in ("-",):
                        col = DIM
                    if r in hl:
                        col = PINK if i == 0 else INK
                    d.text((xs[i] + 14, y + 9), v, font=font(30, bool(r in hl)), fill=col)
            else:
                d.text((xs[0] + 14, y + 11), f"row {r + 1}", font=font(26, italic=True), fill=DIM)
            y += 54
        if note:
            bottom(d, note, 30, y=y + 12, w=1720, x=100)
    return p

def p_variants(d, im):
    rows = [("Where is DNS?", "Same LAN as the host: ARP for DNS's MAC.  Behind R0: no ARP for DNS, the DNS query goes to R0's MAC.", "Same LAN: 2025 A, 2023 B.  Behind R0: 2025 B, 2023 A."),
            ("Where is DHCP?", "Same switched group: plain 4 messages by broadcast. Otherwise R0 relays (the figure says R0 is the DHCP relay agent).", "2023 A: DHCP on LAN C, no relay needed."),
            ("Which host / which name?", "The host and the web name change (www.cs.huji.ac.il, www.moodle2.cs.huji.ac.il).", "Fields for a host are always its name."),
            ("Replace which switch?", "S1 or S7 becomes S12.", "S1: 2023 A, 2025 B.  S7: 2025 A, 2023 B."),
            ("Extra theory part", "Some years add a short question: Distance Vector (2023 A), or Distance Vector vs Link State (2023 B).", "Read the whole question first."),
            ("Failures", "Older exams: a switch fails, or a link is disconnected, then ask what breaks.", "2017, 2018, 2019, 2020.")]
    y = 170
    for a, b, c in rows:
        d.text((100, y), a, font=font(32, True), fill=ORANGE)
        text_block(d, (520, y), b, 28, INK, maxw=920)
        text_block(d, (1480, y), c, 26, GREY, maxw=360)
        y += 130

# =====================================================================
#  SCENES
# =====================================================================
def S(draw, say, **kw):
    ex = getattr(draw, '_exam', None)
    if ex and kw.get('exam') is None:
        kw['exam'] = ex
    return Scene(draw, say, **kw)
SCENES = []
A = SCENES.append
GRP1 = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']
GRP2 = ['S7', 'S8', 'S9', 'S10', 'S11']

A(S(title_card(VIDEO), "Welcome. This is lecture four, video eleven, and it is a special one: an exam workshop. "
    "There is one question that appears on every single exam of this course, worth about a quarter of the grade. In this video we solve a real one, slowly, step by step. "
    "By the end you will have a method you can repeat on any exam, and a list of past questions to practise on.", chapter="Welcome", pause=1.0))
A(S(custom("The hook", lambda d, im: draw_net(d, sc=FULL, layers=("lan", "sw", "links", "r0", "hosts"))),
    "Look at this network. Eleven switches, thirteen LANs, five computers, two servers, a router. It looks terrifying the first time. "
    "But the exam asks the same few things about it every year, and each one is a mechanical procedure. Once you know the procedure, this question becomes the safest twenty-six points on the exam. "
    "Today I will show you every step, including the traps that cost real students points."))
A(S(bullets("Where we are", [
        "This video builds on videos 6, 7, 8 and 9",
        "Video 6: switches learn where hosts are.  Video 7: the Spanning Tree Protocol",
        "Videos 6 and 7 already used the Question 1 of 2025 Moed A as their example",
        "So today is a DIFFERENT exam you have not seen solved: 2023 Moed A",
        "Videos 8 and 9: IP, DHCP, ARP and DNS.  Running story: your laptop joins the network and opens a web page"]),
    "Where are we? This is a workshop, so it uses what you learned in videos six to nine: how switches learn, the spanning tree protocol, and the IP, DHCP, ARP and DNS messages. "
    "Videos six and seven already worked through the Question one of the two thousand and twenty-five Moed A exam. So today we use a different exam that you have not seen solved: two thousand and twenty-three, Moed A. "
    "In our running story, your laptop joins the network and opens a web page, and today we follow that story message by message. I recommend pausing at every step and trying it yourself first."))

# ---------- what you need first
A(S(custom("What you need first: switches", p_learn_rules),
    "First, a recap of the rules, in the order we need them. A learning switch has a table of host address and port. When a frame arrives, the switch learns: it writes the source address against the arrival port. "
    "Then it forwards: if the destination is in the table, it sends out of that port only, and drops the frame if that is the port it came from. If the destination is unknown, or it is a broadcast, it floods: out of every forwarding port except the arrival one. "
    "And ports blocked by the spanning tree neither receive nor forward data, so they never learn and never flood.", chapter="Recap"))
A(S(custom("What you need first: the Spanning Tree Protocol", p_stp_rules),
    "Second, the spanning tree protocol. The root is the switch with the lowest ID, within each connected group of switches. Cost is the number of links from the root, because every weight is one. "
    "Each non-root switch has one root port, on its cheapest path to the root; ties go to the lower neighbour ID. Each LAN has exactly one designated switch, the one closest to the root; ties go to the lower switch ID. Every other port is blocked. "
    "And one crucial point: the router R0 does not take part. It splits the figure into separate groups, and STP runs separately in each."))
A(S(custom("What you need first: IP, MAC and the router", p_l3_rules),
    "Third, layers two and three. If a host sends to another host in its own subnet, the frame's destination MAC is that host's MAC. If the target is in another subnet, the frame goes to the router: the destination MAC is the router's interface on the sender's LAN, "
    "while the destination IP is still the final target. The router then builds a brand new frame for the next LAN. IP addresses stay the same all the way; MAC addresses are rewritten at every hop. "
    "Broadcasts never cross the router. B C two and B C three are the exam's names for layer-two and layer-three broadcast."))
A(S(bullets("What you need first: DHCP, ARP and DNS in one slide", [
        "DHCP: a new host has no IP, so it sends from 0.0.0.0 to the broadcast address, and 4 messages follow: discover, offer, request, acknowledgement",
        "DHCP also hands over the IP of the DNS server and of the first-hop router (the gateway)",
        "ARP: broadcast 'who has this IP?', and the owner answers with its MAC",
        "DNS: UDP query to the DNS server, and a response with the IP address"], upto=None),
    "And fourth, the application messages. A new host has no IP address, so it uses zero dot zero dot zero dot zero as its source and broadcasts. DHCP takes four messages: discover, offer, request, acknowledgement. "
    "DHCP also tells the host the address of the DNS server and of its gateway, which will matter later. ARP is how a host asks, by broadcast, who owns an IP address, and the owner replies with its MAC. And DNS is a UDP query to the DNS server."))

# ---------- the exam question
A(S(slide_image(EX, 3, "Five parts: 6 + 3 + 6 + 3 + 8 = 26 points.", "The question as printed (2023 Moed A)", crop=(0.05, 0.10, 0.97, 0.58)),
    "Here is the question as printed in the exam, two thousand and twenty-three Moed A. Five parts. "
    "One: how many spanning trees, draw them and mark the roots. Six points. Two: the administrator replaces switch S one with a new switch S twelve; redo the trees. Three points. "
    "Three: six UDP messages, and for each, on which LANs is it heard. Six points. Four: a short theory question about the Distance Vector protocol. Three points. "
    "Five: a host powers on for the first time and sends a UDP message to a web name; fill in the table of every message on LAN E. Eight points. Twenty-six in total.",
    chapter="The question"))
A(S(bullets("Every exam has this question", [
        "Question 1 in every exam in the folder: 2017 B, 2018 A, 2019 A and B, 2020 B, 2023 A and B, 2024 A and B, 2025 A and B",
        "About a quarter of the exam: 26 points in 2023 A and B, 24 points in 2025 A and B",
        "Same core tasks: trees, a replaced or failed switch, who hears each message, the message table",
        "Some years add a short theory part (2023 A: Distance Vector)",
        "Only the figure and the hosts change"], upto=None),
    "This is not a one-off. Question one has the same structure in every exam in the folder, and it is about a quarter of the whole exam: twenty-six points in two thousand and twenty-three, twenty-four in two thousand and twenty-five. "
    "The older exams also ask what happens when a switch fails. Some years add a short theory part, like the Distance Vector question we will see today. The figure and the hosts change; the procedure does not. "
    "Important for the exam: if you master this one question, you collect a quarter of the grade.", exam=None))
A(S(slide_image(EX, 2, "Assumptions: Ethernet LANs, all weights 1, standard STP, R0 = OSPF router and DHCP relay, empty tables.", "The figure and the assumptions (2023 Moed A)", crop=(0.05, 0.17, 0.97, 0.46)),
    "Now the figure and the assumptions. The thick bars are Ethernet LANs. All weights are one. The switches are numbered with their IDs and run standard STP. R0 is a standard router running OSPF, and it is also a DHCP relay agent for networks with no DHCP server. "
    "The end hosts are the diamonds. The DNS server has an infinite cache. All TTLs are infinite, and the STP and OSPF processes have finished. "
    "The MAC and IP of every component are simply its name, so the MAC of H three is H three."))
A(S(bullets("Reading the assumptions", [
        "Tables start EMPTY in each sub-question: read its own hints",
        "Infinite TTLs: nothing ever expires, so what is learned stays learned",
        "MAC and IP of a component = its name: write H3, DNS, R0, DHCP",
        "R0 is an OSPF router: it does not run STP, it splits the network",
        "STP and OSPF have already finished: the trees exist, the routes exist"], upto=None),
    "Let me translate what these assumptions mean for you. The tables start empty, so you must track what gets learned. Infinite TTLs mean nothing expires, so anything learned stays learned for the rest of the sub-question. "
    "The name of a component is both its MAC and its IP, so in your answer you simply write H three or DNS. R0 is a router, not a switch: it does not run the spanning tree protocol, and it separates the two halves of the network. "
    "And the protocols have already converged, so you do not need to show how the trees form."))

# rebuild the figure
A(S(netscene("Rebuilding the figure: LANs and switches", layers=("lan", "sw")),
    "Now let's rebuild this figure ourselves, cleanly. First, the nodes. The thick bars are the LANs, named A to M. The squares are the switches, S one to S eleven. A tip: when you start the exam, redraw the figure in a clearer way, or at least circle each LAN. Most mistakes start with misreading which switch touches which LAN.",
    ))
A(S(netscene("Rebuilding the figure: who touches which LAN", layers=("lan", "sw", "links")),
    "Next, the links. Each line connects a switch to a LAN. On the page-right: S one touches A, G and B. S two touches A and C. S three touches F and D. S four touches A, F and E. S five touches B, C, E and D. S six touches G, F and E. "
    "On the page-left: S seven touches H and I. S eight touches I and J. S nine touches L, M, J and K. S ten touches H, L and M. And S eleven touches H and M. I suggest writing this list at the side of your page; the whole question is built on it."))
A(S(netscene("Rebuilding the figure: the router", layers=("lan", "sw", "links", "r0")),
    "Now the router R0. It connects LAN F on the A to G side with LAN H on the H to M side, and also leads to the Internet. Look at what that means. Without the router, the two groups of switches have no connection. "
    "They are two separate Ethernet networks. That single observation gives you the answer to part one: STP runs twice, so we expect two spanning trees. From now on I call them the A to G group and the H to M group."))
A(S(netscene("Rebuilding the figure: the hosts", layers=("lan", "sw", "links", "r0", "hosts")),
    "Finally the end hosts and servers. In the A to G group: H one on LAN A, H two on D, H three on E, and the DHCP server on C. In the H to M group: H four on J, H five on L, and the DNS server on K. "
    "Note which hosts are on which side of R0, because it decides everything later. Two hosts on the same side are in the same subnet. And notice that the DNS server is on the other side from H three, behind R0."))

# ---------- Part 1
A(S(bullets("Part 1 (6 points): how many spanning trees, and who is the root?", [
        "1. Split the figure at R0 into groups of switches",
        "2. In each group the root is the lowest switch ID",
        "3. Compute every switch's cost to the root",
        "4. Pick each switch's root port",
        "5. Pick the designated switch for each LAN",
        "6. Block everything else, and draw the tree"], upto=None),
    "Part one, six points. Here is the recipe. One, split the figure at R zero into groups of switches. Two, in each group the root is the lowest ID. Three, compute every switch's cost to the root. Four, choose each switch's root port. "
    "Five, choose the designated switch for each LAN. Six, block everything else and draw the tree. We follow the recipe on both groups at the same time.", chapter="Part 1: trees", exam=None))
A(S(netscene("Part 1, step 1: split at R0", tint={**{s: CYAN for s in GRP1}, **{s: PINK for s in GRP2}}, dim_r0=True,
             note="Two groups of switches and LANs that do not touch. STP runs separately in each: expect two trees, two roots.", exam=None),
    "Step one. Cut at R zero. The A to G group, in blue, contains S one to S six and the LANs A to G. The H to M group, in pink, contains S seven to S eleven and the LANs H to M. "
    "No switch touches both. So each group runs its own spanning tree protocol, and elects its own root."))
A(S(netscene("Part 1, step 2: the roots", roots=("S1", "S7"), tint={},
             note="Root = lowest ID in the group.  A-G group: S1.  H-M group: S7 (S7 is lower than S8, S9, S10, S11)."),
    "Step two, the roots. The root is the lowest ID in each group. In the A to G group that is S one. In the H to M group the switches are S seven, eight, nine, ten and eleven, so the root is S seven. "
    "Compare the numbers, not the positions on the page."))
A(S(netscene("Part 1, step 3: cost to the root", roots=("S1", "S7"), costs={k: v for k, v in COST1.items()},
             note="Cost = links on the cheapest path. S4 goes S1 - A - S4: 2 links.  S3 goes S1 - A - S4 - F - S3: 4 links."),
    "Step three, cost. Count the links from the root. In the A to G group: S two, S four, S five and S six each share a LAN with S one, so cost two: through A, A, B and G. "
    "S three shares no LAN with S one. It needs LAN F or D and then S four, S six or S five, so cost four. In the H to M group: S eight is cost two through I, S ten through H, S eleven through H. S nine is two steps further: cost four."))
A(S(netscene("Part 1, step 4: root ports", roots=("S1", "S7"), costs=COST1, roles=ROLES1, only_roles=("root",),
             note="Orange = root port: each non-root switch's port on its cheapest path to the root. Ties go to the lower neighbour ID."),
    "Step four, root ports, shown in orange. S two: A. S four: A. S five: B. S six: G. S ten and S eleven: H. S eight: I. "
    "Now the two interesting ones. S three can reach the root through F, behind S four or S six, or through D, behind S five. All cost four. The tie goes to the lowest neighbour ID: S four, so the root port is F. "
    "S nine has three routes at cost four: through L or M behind S ten, or through J behind S eight. The lowest neighbour is S eight, so the root port is J."))
A(S(netscene("Part 1, step 5: designated switch for each LAN", roots=("S1", "S7"), costs=COST1, roles=ROLES1, only_roles=("root", "designated"),
             note="Green = designated port: the one switch that forwards on a LAN. Closest to the root wins; a tie goes to the lower ID."),
    "Step five, the designated switch for each LAN, in green. For each LAN, ask which attached switch is closest to the root. A, G and B belong to the root S one. "
    "LAN C: S two and S five are both at cost two, a tie, and the lower ID wins: S two. LAN E has S four, S five and S six all at cost two: S four wins. LAN F: S four beats S six, and S three at cost four is further. LAN D: S five, at cost two, beats S three. "
    "On the right: H and I belong to S seven. LAN J: S eight at cost two beats S nine. LAN L: S ten beats S nine. LAN M: S ten and S eleven tie at two, so S ten."))
A(S(netscene("Part 1, step 6: block the rest, and the tree", roots=("S1", "S7"), roles=ROLES1,
             note="Red dashed = blocked. A-G group: S3-D, S5-C, S5-E, S6-E, S6-F.  H-M group: S9-L, S9-M, S11-M.  Green and orange links form the two trees.", exam="Spanning trees and roots: every exam"),
    "Step six. Every port that is neither root nor designated is blocked, in red. In the A to G group: S three on D, S five on C and on E, and S six on E and on F. In the H to M group: S nine on L and on M, and S eleven on M. "
    "What remains, green and orange together, is the spanning tree of each group, with no loops. Important for the exam: this is the first thing every exam asks. The answer is two trees, with roots S one and S seven."))
A(S(slide_image(SOL, 3, "Official solution: two trees, roots S1 and S7 (highlighted).", "Check against the official solution", crop=(0.03, 0.15, 0.97, 0.395)),
    "Let's check against the official solution. It shows the same two trees, with the roots highlighted: S one and S seven. "
    "One thing looks odd: S three, S six and S eleven are drawn with no lines at all. Each of them has only a root port, no designated port. They are dead ends: they forward nothing between LANs, so they are left out of the drawing. "
    "Compare the edges: S one to A, G and B; S two to A and C; S four to A, F and E; S five to B and D; and on the other side S ten to H, L and M. It all matches."))
A(S(bullets("Part 1: how to write the answer, and the mistakes", [
        "Answer: two trees. Roots S1 and S7. Draw both, LANs and switches as nodes",
        "Mistake: one tree for the whole figure, or a tree that goes through R0",
        "Mistake: picking the root by position instead of by lowest ID",
        "Mistake: forgetting that ties go to the lower ID",
        "Keep it short: 'a good answer is short and precise'"], upto=None),
    "How to write the answer. Two trees, roots S one and S seven, drawn with LANs and switches as nodes. The common mistakes: drawing one tree for the whole figure, or a tree that passes through R zero, which is wrong because R zero is a router, not a switch. "
    "Picking the root by position instead of the lowest ID. And forgetting that ties go to the lower ID. Also remember the exam's instruction: a good answer is short and precise."))
SCENES += pause_question(
    "In this figure, what would change if R0 were replaced by a SWITCH with ID 0?",
    ["Nothing, R0 never mattered", "The two groups merge into one, so only one spanning tree with one root", "Two trees, but with different roots", "STP would stop working"], 1,
    "A switch joins LAN F and LAN H into one big switched network, with one root, the lowest ID in it.",
    "Pause and think. What would change if R zero were replaced by a switch with ID zero?",
    "The answer is B. A switch would join LAN F and LAN H into one group, so there would be a single spanning tree. And since the new switch has the lowest ID of all, it would be the root. That is exactly why a router matters here: it ends the broadcast domain and the STP group.")

# ---------- Part 2
A(S(bullets("Part 2 (3 points): S1 is replaced by S12", [
        "The administrator found S1 not working and replaced it with a new switch, S12",
        "Same cables: S12 connects to A, G and B, just like S1",
        "Only the ID changes: 12 instead of 1",
        "Will the trees change? If yes, draw them and mark the root"], upto=None),
    "Part two, three points. The administrator found that S one did not work and replaced it with a new switch, S twelve. The new switch is plugged into the same LANs: A, G and B. The only thing that changed is the ID: twelve instead of one. "
    "Will the trees change? If so, draw the updated trees and mark the root. Think first: which tree could possibly be affected? And S one was the root.", chapter="Part 2: S12"))
A(S(netscene("Part 2, step 1: only the A-G group can change", roots=("S7",), sw_hl=("S1",), names={"S1": "S12"}, tint={s: PINK for s in GRP2},
             note="The H-M group is untouched: its tree and root S7 stay. S12 is in the A-G group, and 12 is higher than 2, 3, 4, 5, 6."),
    "Step one. The H to M group has no S one, so its tree does not change. In the A to G group, S twelve replaces S one. The group is now S two, three, four, five, six and twelve. "
    "The lowest ID is S two, so S two becomes the root, instead of S one. A new ID that is higher than everything else means the old root is gone and the next lowest takes over."))
A(S(netscene("Part 2, step 2: recompute costs", roots=("S2", "S7"), names={"S1": "S12"}, sw_hl=("S1",), costs={k: v for k, v in COST2.items() if k not in GRP2},
             note="Root S2 (on A and C). Cost 2: S12 and S4 (through A), S5 (through C). Cost 4: S6 and S3."),
    "Step two, recompute from scratch. The root is S two, on LANs A and C. S twelve and S four reach it through A, cost two. S five reaches it through C, cost two. "
    "S six and S three are two steps further, cost four. Notice that S five used to reach the root through B; now its path goes through C instead."))
A(S(netscene("Part 2, step 3: roles", roots=("S2", "S7"), names={"S1": "S12"}, sw_hl=("S1",), roles=ROLES2,
             note="LAN B: S5 and S12 tie at cost 2, S5 is lower, so S12 is blocked on B.  LAN G: S12 (cost 2) beats S6 (cost 4).", exam="Replaced switch: every exam"),
    "Step three, the roles. S twelve has root port A. On LAN G it is designated, at cost two against S six at cost four. But on LAN B, S twelve and S five tie at cost two, and the lower ID, S five, wins: so S twelve is blocked on B. "
    "S five takes C as its root port, and is designated on B and D; on E, S four wins, so S five is blocked there. S four is designated on F and E. "
    "Important for the exam: the replaced switch gets a different role, and the root moves."))
A(S(slide_image(SOL, 3, "Official solution: new root S2; S12 hangs below A and G; S5 connects C, B and D; S4 connects A, F and E.", "Check against the official solution", crop=(0.48, 0.44, 0.93, 0.68)),
    "Compare with the official solution. The root is S two, highlighted. S two connects A and C. S twelve connects A and G. S four connects A, F and E. S five connects C, B and D. "
    "S three and S six are left out as dead ends. And the H to M tree is not redrawn, because it did not change. It matches what we derived."))
A(S(bullets("Part 2: the lessons", [
        "Yes, the trees change: the A-G tree gets a new root, S2",
        "The H-M tree stays the same",
        "Rule: if the replaced switch was the root, redo the election; if it was not, check only the tie-breaks that involved its ID",
        "Other years: 2025 B: S1 -> S12 gives root S2.  2025 A (videos 6 and 7) and 2023 B: S7 -> S12 gives root S8",
        "Mistake: thinking 'S12 is the biggest, so it is the root'. The LOWEST ID wins"], upto=None),
    "The lessons from part two. Yes, the trees change: the A to G group gets a new root, S two, while the H to M tree stays as it was. "
    "The general rule: if the replaced switch was a root, you must redo the election; if it was not the root, only tie-breaks that used its ID can change. Past exams do the same: in two thousand and twenty-five Moed B, S one is replaced by S twelve and the root becomes S two; in two thousand and twenty-five Moed A, the one from videos six and seven, and in two thousand and twenty-three Moed B, S seven is replaced and the root becomes S eight. "
    "And the classic mistake: thinking twelve is the biggest ID so it wins. The lowest ID wins."))

# ---------- Part 3
A(S(bullets("Part 3 (6 points): six messages, which LANs hear each?", [
        "Original trees (ignore part 2)",
        "Hint 1: ARP tables are full, switch tables are EMPTY at the start",
        "Hint 2: each host knows the IP of its destination",
        "Hint 3: each host knows the MAC of its router (R0)",
        "The messages are sent in order: every message teaches the switches",
        "(a) H1 to H2   (b) H1 to H5   (c) H2 to H1   (d) H3 to H5   (e) H5 to H2   (f) H4 to H5"], upto=None),
    "Part three, six points, one per message. We use the original trees, ignoring part two. The hints matter. ARP tables are full, so nobody needs to ARP. Switch tables are empty at the start. Each host knows the destination IP and the MAC of its router. "
    "And the messages are sent in this order, so each one teaches the switches something that affects the next. That last sentence is where most points are lost.", chapter="Part 3: messages", exam=None))
A(S(bullets("Part 3: the procedure for every message", [
        "1. Same subnet as the sender? (both in the A-G group, or both in the H-M group)",
        "     Yes: destination MAC = the target.   No: destination MAC = R0",
        "2. Flow through the spanning tree: at each switch, learn the source, then forward if known or flood if not",
        "3. Off-subnet: R0 receives the frame on its LAN, builds a NEW frame on the other side, and the flow starts again there",
        "4. Write down every LAN that carries the frame, and update the switch tables"], upto=None),
    "Here is the procedure to run for every message. One: is the target in the same subnet? Same side of R zero means yes, so the destination MAC is the target. Otherwise the destination MAC is R zero. "
    "Two: follow the frame through the tree. Every switch learns the source, then forwards if it knows the destination, or floods if it does not. "
    "Three: if the message crosses R zero, R zero receives it and sends a new frame on the other side, and the process starts again there. Four: list every LAN the frame touched, and update the tables. We keep the tables visible on the right of each picture."))

def msg_scenes(i):
    src, dst = MSGS[i]
    legs = HEARD[i]
    sl, dl = HOST_LAN[src], HOST_LAN[dst]
    ring = {src: ORANGE, dst: CYAN}
    return src, dst, legs, ring, sl, dl

texts_setup = [
    "Message a: H1, on LAN A, sends to H2, on LAN D. Both are in the A to G group, so the same subnet, and the destination MAC is H2's. All switch tables are empty, so every switch floods.",
    "Message b: H1, on LAN A, sends to H5, on LAN L. They are on opposite sides of R zero, so the destination MAC is R0's. The frame floods the A to G group first. Then R0 sends a new frame on the H to M side, toward H5. Remember what the switches have learned so far.",
    "Message c: H2, on LAN D, sends to H1, on LAN A. Same side, so the destination MAC is H1's. This time the tables are not empty: messages a and b have already taught the switches where H1 is.",
    "Message d: H3, on LAN E, sends to H5, on LAN L. Opposite sides, so the destination MAC is R0's, then R0 sends a new frame on the H to M side. Who already knows where R0 is, on each side?",
    "Message e: H5, on LAN L, sends to H2, on LAN D. Opposite sides again: destination MAC R0, then a new frame on the A to G side. The tables now know a lot. Be careful with each switch.",
    "Message f: H4, on LAN J, sends to H5, on LAN L. Both in the H to M group, same subnet, destination MAC is H5's. R0 is not involved. Think about which switches have already seen H5.",
]
texts_result = [
    "Result a: the frame floods the whole A to G tree. S one floods from A to G and B, S two to C, S four to F and E, S five to D. S three and S six only receive it, because their other ports are blocked. Heard on A, B, C, D, E, F, G. R zero hears it on F but ignores it: it is not addressed to R zero. This matches the official answer. Every switch in the group has now learned H one.",
    "Result b: the destination is R zero, and no switch in the group knows where R zero is, so the frame floods the same seven LANs again. R zero hears it on F and sends a new frame on H, addressed to H5. Nobody on that side knows H5, so it floods the whole H to M tree: H, L, M, I, J, K. Heard everywhere: all thirteen LANs. The official answer is all of them. Side effect: the right-hand switches have now learned R zero.",
    "Result c: H2 sends on D. S five, designated on D, knows H1 is on B, learned in message a, so it forwards to B only. S one, on B, knows H1 is on A, so it forwards to A. S two and S four, on A, know H1 is on A, the arrival LAN, so they drop it. Heard on D, B, A. The official answer: D, B, A.",
    "Result d: H3 sends on E, destination R zero. No switch in the A to G group has ever seen R zero as a source, so everything floods: S four sends to A and F, S one to G and B, S two to C, S five to D. All seven LANs. R zero hears it on F and sends the new frame on H, destined for H5. Still unknown there, so the whole H to M tree floods. Again all thirteen LANs, as in the official answer.",
    "Result e: H5 sends on L toward R zero. S ten, designated on L, knows R zero is on H, learned in messages b and d, so it forwards to H only. S nine is blocked on L, so it never hears it. S seven and S eleven drop it: R zero is on H, the arrival LAN. So just L and H. R zero then sends on F toward H2. S four knows H2 is on A, learned in message c, so it forwards to A. S one knows H2 is on B, S five knows it is on D. S two drops it. Official: L, H, F, A, B, D.",
    "Result f: H4 sends on J toward H5. S eight and S nine both hear it, and neither has ever seen H5: S nine is blocked on L, so it missed message e. S eight floods to I, S nine floods to K. S seven, on I, knows H5 is on H, so it forwards to H. S ten knows H5 is on L, so it forwards there. S eleven drops it. Heard: J, I, K, H, L. Official: J, I, H, L, K. If you forgot S nine, you would miss K.",
]
for i in range(6):
    src, dst, legs, ring, sl, dl = msg_scenes(i)
    letter = "abcdef"[i]
    ttl = f"Part 3 ({letter}): {src} to {dst}"
    A(S(netscene(ttl, sc=SMALL, board=i, ring=ring, roles=ROLES1, neutral=True,
                 note=f"{src} on LAN {sl}  ->  {dst} on LAN {dl}.  " + ("Same subnet: destination MAC = " + dst + "." if len(legs) == 1 else "Different subnets: destination MAC = R0.") + "  (orange ring = sender, blue ring = target)"),
        texts_setup[i], ))
    full = set().union(*map(set, legs))
    if len(legs) == 1:
        ans = letters(full)
        sc_kw = dict(hear=list(full))
    else:
        ans = letters(set(legs[0])) + "  then  " + letters(set(legs[1]))
        sc_kw = dict(hear=list(legs[0]), hear2=list(legs[1]))
    A(S(netscene(ttl + " - answer", sc=SMALL, board=i + 1, ring=ring, roles=ROLES1, neutral=True,
                 note=("Heard on: " + ans) + ("   (green: first frame, blue: R0's new frame)" if len(legs) > 1 else ""), nstyle=dict(size=34, col=GREEN, bold=True), exam=("Switch learning state: every exam" if i == 2 else None), **sc_kw),
        texts_result[i] + (" Important for the exam: the learning state decides the answer, so always keep the table of what each switch knows." if i == 2 else "")))
SCENES += pause_question(
    "Message (e) again, but suppose NO earlier message had been sent. Which LANs on the H-M side would hear the first frame?",
    ["Only L and H, as in the official answer", "L, H, M, I, J and K: the whole H-M group", "Only L", "None: R0 filters it"], 1,
    "Without earlier messages no switch knows R0's MAC, so S10 floods and the frame spreads through the whole H-M tree.",
    "Pause and think. Take message e again, H five to H two. Suppose no earlier message had been sent, so all tables are empty. Which LANs in the H to M group hear the first frame?",
    "The answer is B. In the official order, S ten had already learned that R zero is on H, so it forwarded to H only. With empty tables, S ten floods to H and M, S seven floods on to I, S eight to J, and S nine to K. So L, H, M, I, J and K. This is why the order of the messages matters.")

A(S(bullets("Part 3: common mistakes", [
        "Forgetting a learned entry: in 2023 Moed B a student missed LAN B because S3 had not yet learned H2. The student appealed and got the point back, but it shows the trap",
        "Forgetting that R0 splits the broadcast domain: the first frame stops at R0, a second frame starts on the other side",
        "Using the target's MAC for an off-subnet message: it must be R0's MAC",
        "Letting the frame pass through blocked ports, or through dead-end switches (they forward nothing)",
        "Forgetting that a switch drops a frame if the destination is on the arrival port"], upto=None),
    "The common mistakes in part three. One: forgetting a learned entry. In two thousand and twenty-three Moed B, a student missed LAN B because switch S three had not learned H two yet, and the grader noted that S three does not know H two's address. "
    "Two: forgetting that R zero splits the broadcast domain, so the frame stops there and a second frame starts on the other side. Three: using the target's MAC for an off-subnet message; it must be R zero's. "
    "Four: sending frames through blocked ports. And five: forgetting that a switch drops a frame whose destination is on the port it arrived on.", chapter=None))
A(S(slide_image(SOL, 3, "Official answers: (a) A,B,C,D,E,F,G  (b) all  (c) D,B,A", "Check against the official solution (a, b, c)", crop=(0.05, 0.66, 0.97, 0.93)),
    "And the official answers. A: A, B, C, D, E, F, G. B: all of the LANs, written as everything. C: D, B, A. All three match what we derived step by step."))
A(S(slide_image(SOL, 4, "Official answers: (d) all  (e) L,H,F,A,B,D  (f) J,I,H,L,K", "Check against the official solution (d, e, f)", crop=(0.05, 0.08, 0.97, 0.17)),
    "And the rest. D: all. E: L, H, F, A, B, D. F: J, I, H, L, K. All six match the simulation we ran behind the scenes, message by message."))

# ---------- Part 4: Distance Vector
A(S(slide_image(SOL, 4, "Part 4 (3 points): what does a Distance Vector router hold, what do its messages contain, and who sends them?", "Part 4: a theory question", crop=(0.05, 0.18, 0.97, 0.28)),
    "Part four, three points, is not about this figure at all. It asks about the Distance Vector routing protocol: what information does each router hold, what do the messages it receives contain, and from whom does it receive them. "
    "The official answer: a router receives messages from its neighbors, and each message contains the neighbor's distance vector. Each router holds its own distance vector and the distance vectors it received from its neighbors. In addition, each router knows the weights of its own outgoing links. "
    "Three short sentences earn three points. This part comes from the routing material, not from this lecture, so if it feels unfamiliar, revisit that material.", chapter="Parts 4-5: table"))
A(S(bullets("Part 4: the answer in one slide", [
        "Messages: a router sends its distance vector (its distance to every destination) to its neighbours",
        "Source: the messages come only from the direct neighbours, never from far away",
        "A router holds: its own distance vector, the vectors it received from each neighbour, and the weights of its own links",
        "Exam tip: a short, exact answer. Three sentences are enough"], upto=None),
    "So in one slide. The messages carry a distance vector, which is the sender's distance to every destination. They come only from direct neighbours. A router keeps its own vector, the vectors of its neighbours, and the weights of its own links. "
    "Keep the answer short and exact: the exam instructions say a good answer is short and precise."))

# ---------- Part 5
A(S(slide_image(EX, 3, "Part 5: H3 boots and sends UDP to www.moodle2.cs.huji.ac.il. List every message on LAN E.", "Part 5 (8 points): the message table", crop=(0.05, 0.58, 0.97, 0.86)),
    "Part five, eight points, the biggest. H three has just powered on for the first time and wants to send a UDP message to the name www dot moodle two dot cs dot huji dot ac dot il, which is somewhere on the Internet. Fill a table of all messages that cross LAN E, in order. "
    "The columns are source IP, destination IP, source MAC, destination MAC, protocol name, message type, and a short description. The hints: do not fill more fields than necessary, and leave irrelevant fields empty. For broadcasts, B C two or B C three is enough. The DNS server has the right entry in its tables, and all other tables are empty. "
    "And no other messages are created apart from those H three causes."))
A(S(custom("Part 5: think in four stages", p_dhcp_flow(0)),
    "How do you attack this one? Think in four stages. Stage one: H three has no IP address at all, so it must run DHCP first. Four messages. The DHCP server is on LAN C, in the same switched group, so the broadcasts reach it through the switches. We checked: a broadcast from E reaches C, and the offer from C reaches E. No relay is needed."))
A(S(custom("Part 5: think in four stages", p_dhcp_flow(1)),
    "Stage two: H three has been asked to send to a name, so it needs the IP address of that name, and that means DNS. DHCP gave H three the IP of the DNS server. The question is whether the DNS server is on H three's own LAN. Here it is not: it is on LAN K, behind R zero. "
    "So the DNS query must go to the gateway. H three needs R zero's MAC, so it sends an ARP request. This differs from the 2025 exam, where DNS was on the host's own LAN."))
A(S(custom("Part 5: think in four stages", p_dhcp_flow(2)),
    "Stage three: the DNS exchange. The query has destination IP equal to the DNS server, but destination MAC equal to R zero, because the next hop is the router. The response comes back with source IP DNS, but source MAC R zero, since it arrives through the router. "
    "Note the order: H three only ARPs for R zero when it is about to use it."))
A(S(custom("Part 5: think in four stages", p_dhcp_flow(3)),
    "Stage four: the actual UDP message, with the destination IP of the web name, and the destination MAC of R zero. R zero's MAC is already known from stage two, so there is no second ARP. That is nine messages in total. Let's fill the table row by row."))
A(S(custom("Part 5, rows 1 and 2: DHCP discover and offer", p_table(2, hl=(0, 1), note="Discover: H3 has no IP, so src IP = 0.0.0.0, dst IP = BC3 (255.255.255.255), dst MAC = BC2 (broadcast). Offer: the server answers by broadcast too.")),
    "Row one, DHCP discover. H three has no IP, so the source IP is zero dot zero dot zero dot zero. It does not know the server, so the destination IP is the layer-three broadcast, B C three. "
    "The source MAC is H three, and the destination MAC is the layer-two broadcast, B C two. Row two, the offer. The source is the DHCP server, called DHCP, and in the official table the offer is also sent to B C three and B C two, because H three still has no address to send to."))
A(S(custom("Part 5, rows 3 and 4: DHCP request and acknowledgement", p_table(4, hl=(2, 3), note="Request: still from 0.0.0.0 to BC3 (not yet configured). ACK: from DHCP to the broadcast addresses. Now H3 has its IP, the DNS server's IP and R0's IP.")),
    "Row three, the request. H three is still not configured, so it again uses zero dot zero dot zero dot zero and the broadcasts. Row four, the acknowledgement, from DHCP, again to the broadcast addresses. "
    "Now H three has an IP address. It also knows the address of its DNS server and its gateway, because DHCP delivers those as well. Important for the exam: these four rows are the same in every exam, so memorise them.", exam="DHCP: 4 rows, same every year"))
A(S(custom("Part 5, rows 5 and 6: ARP for R0", p_table(6, hl=(4, 5), note="DNS is behind R0, so H3 first needs R0's MAC. An ARP request is a broadcast; the reply is unicast. IP fields stay empty in the official answer.")),
    "Rows five and six. H three knows the IP of the DNS server, but the DNS server is behind R zero, so the frame must go to R zero's MAC. It broadcasts an ARP request: source MAC H three, destination MAC B C two, asking for R zero's MAC. "
    "R zero replies directly to H three: source MAC R zero, destination MAC H three. The official table leaves the IP columns empty for ARP rows, and writes R zero's MAC in the description column. Do not fill irrelevant fields, or you lose points."))
A(S(custom("Part 5, rows 7 and 8: the DNS query and response", p_table(8, hl=(6, 7), note="Both are UDP/DNS. IPs are the real endpoints (H3, DNS); MACs are this LAN's next hop (H3, R0).")),
    "Rows seven and eight, the DNS exchange. The query: source IP H three, destination IP DNS, source MAC H three, destination MAC R zero. The response: source IP DNS, destination IP H three, but source MAC R zero and destination MAC H three. "
    "IP names the real endpoints; MAC names who is next on this LAN. The DNS server has the entry in its cache, so it answers immediately and no other messages appear on LAN E."))
A(S(custom("Part 5, row 9: the UDP message", p_table(9, hl=(8,), note="Destination IP = the web name (the final target; MOODLE in the official table). Destination MAC = R0. IP says where it is going, MAC says who is next.")),
    "Finally, row nine, the actual UDP message. Source IP H three, destination IP the web name, written MOODLE in the official table. Source MAC H three, and the destination MAC is R zero, the next hop. Important for the exam: this is the rule graders look for. "
    "The destination IP is the target; the destination MAC is the router. This is a classic place to lose points, together with filling irrelevant fields.", exam="Off-subnet: dst MAC is R0, dst IP is the target"))
A(S(slide_image(SOL, 4, "Official table: 9 rows, in this order.", "Check against the official solution", crop=(0.03, 0.44, 0.97, 0.83)),
    "Here is the official solution table. The same nine rows in the same order: four DHCP messages, ARP for R zero and its response, the DNS query and response, and the UDP message. "
    "Our table matches it exactly. Notice what the official answer leaves empty: the IP fields of the ARP rows, and the description column for most rows."))
SCENES += pause_question(
    "Same question, but now the DNS server sits on the SAME LAN as H3 (like 2025 Moed A). What changes in the table?",
    ["Nothing", "ARP for DNS's MAC is added; DNS rows use DNS's MAC", "Four more DHCP rows", "The UDP row disappears"], 1,
    "DNS is on the LAN: ARP for DNS's MAC comes first, DNS rows use DNS's MAC. The ARP for R0 then comes just before the UDP message.",
    "Pause and think. Same question, but the DNS server is on the same LAN as H three, as in the two thousand and twenty-five Moed A exam. What changes?",
    "The answer is B. H three must ARP for the DNS server's MAC, and the DNS query and response use DNS's MAC and H three's MAC directly, with no router. Then, only when the final UDP message is about to be sent, it ARPs for R zero's MAC. That makes eleven rows instead of nine. "
    "The rule: always check where DNS, DHCP and R0 sit relative to the host.")
A(S(custom("What changes between years", p_variants),
    "Here is what changes from exam to exam. Where the DNS server sits decides whether there is an ARP for DNS. Where the DHCP server sits decides whether R zero is involved; read the figure. The host and the web name change. Which switch is replaced changes. "
    "Some years add a short theory part. And older exams, from two thousand and seventeen to two thousand and twenty, also ask what happens when a switch fails, or a link is disconnected. The procedure does not change: rerun STP, then reuse the new tree.", chapter="Practice"))
A(S(bullets("Part 5: common mistakes", [
        "Filling irrelevant fields, or writing (?) in empty fields: leave them empty",
        "ARP for the DNS server when it is behind R0, or no ARP when it is on the LAN",
        "Using the target's MAC for off-subnet traffic: it is R0's MAC",
        "Forgetting the DHCP exchange, or writing a real IP instead of 0.0.0.0 for discover and request",
        "Wrong order: ARP for R0 only comes when the host needs to send to it",
        "Mixing up BC2 (MAC broadcast) and BC3 (IP broadcast)"], upto=None),
    "Mistakes in part five, from the graded sheets. One student on the graded two thousand and eighteen to nineteen sheet lost a point for inaccurate DHCP rows and for writing question marks in empty fields: fill only the relevant fields. "
    "Others write an ARP for the DNS server when it is behind R zero, or none when it is on the LAN. Or use the target's MAC for off-subnet traffic. Or forget the zero dot zero dot zero dot zero. Or confuse B C two and B C three."))
A(S(bullets("How to attack Question 1: the checklist", [
        "0. Redraw the figure; write 'switch -> LANs' for every switch; mark R0 and where H, DNS, DHCP sit",
        "1. Trees: split at R0; root = lowest ID; costs; root ports; designated switches; blocked; draw",
        "2. Replaced switch: new ID in the same place; rerun the election and ties; compare",
        "3. Messages: same side of R0? dst MAC; follow the tree; learn; flood or forward; R0 makes a NEW frame; keep a table",
        "4. Table: DHCP x4, ARP for DNS only if on LAN, DNS query and response, ARP for R0, UDP (dst IP = target, dst MAC = R0)",
        "5. Check against the hints; keep answers short and exact"], upto=None),
    "Here is your checklist for attacking Question one. Zero: redraw the figure, write down which LANs each switch touches, and mark R zero and where the hosts and servers are. "
    "One, trees: split at R zero, root is the lowest ID, costs, root ports, designated switches, blocked, draw. Two, a replaced switch: same place, new ID, rerun everything and compare. "
    "Three, messages: same side of R zero? Destination MAC, follow the tree, learn, flood or forward, R zero makes a new frame, keep a table of what each switch knows. "
    "Four, the table: DHCP four rows, ARP for DNS only if it is on the LAN, DNS query and response, ARP for R zero, UDP. And five: check against the hints, and keep answers short and exact.",
    ))
A(S(bullets("Time and points", [
        "2023 A: Part 1: 6 pts   Part 2: 3 pts   Part 3: 6 pts   Part 4: 3 pts   Part 5: 8 pts",
        "A quarter of the exam, but mostly mechanical: do not rush it, and do not skip it",
        "You may bring two A4 sheets: write the rules and the DHCP/ARP/DNS row order on them",
        "Practise on at least two other years before the exam"], upto=None),
    "A word about time and points. Part one is six points, part two three, part three six, part four three, and part five eight. It is a quarter of the exam and mostly mechanical, so do not rush it, and do not skip it. "
    "You are allowed two A4 sheets of notes: put the STP rules and the order of the table rows on them. And practise on at least two other years before the exam. Next we list them."))

# ---------- practice
A(S(bullets("Practise on every other Question 1", [
        "2025 Moed A (exam/67594_2025_1_1_1.pdf): the one from videos 6 and 7, with official solution",
        "2017 B (..._2017_1_2_1.pdf) and 2018 A (..._2018_1_1_1.pdf): switch failures, TCP table to a web site",
        "2019 A (..._2019_1_1_1.pdf): two routers, two DHCP servers.  2019 B (..._2019_1_2_1.pdf): S3 and S8 fail",
        "2020 B (..._2020_1_2_1.pdf): a link is disconnected; asks which messages STP sends",
        "2023 B, 2024 A and B, 2025 A and B: replace a switch by S12, six messages, message table"], upto=None),
    "Now practice. Every exam in the folder has a Question one. The older exams, two thousand seventeen to two thousand twenty, ask what happens when switches fail, and use a TCP or UDP message to a web site. "
    "Two thousand nineteen Moed A has two routers and two DHCP servers, so read its hints carefully. Two thousand twenty also asks which messages STP sends. "
    "From two thousand twenty-three on, the question matches what we just did: replace a switch by S twelve, six messages, and a message table. The two thousand and twenty-five Moed A is the one from videos six and seven, so you can revisit it too.", ))
A(S(bullets("Which ones have an official solution?", [
        "2023 Moed A (the one we solved): solution exam/exam - solved/Exam_2023A_-_solution.pdf",
        "2023 Moed B: Exam 2023B - solution (1).pdf (same folder)",
        "2025 Moed A (videos 6 and 7): moed-a-sol.pdf.  2025 Moed B: moed-b-sol.pdf",
        "No official solution: 2017, 2018, 2019, 2020, 2024: solve, then check with this method and the simulator-style table",
        "A graded student sheet for 2023 Moed B is also in the folder (with grader comments)"], upto=None),
    "Which of these have an official solution? Two thousand twenty-three A and B, and two thousand twenty-five A and B, in the solved folder. Start with those, since you can check yourself. "
    "For the older ones, there is no official solution in the folder, so use the method from this video, and check your work against the hints. The folder also has a graded student sheet for two thousand twenty-three Moed B, where you can see exactly what the graders marked."))

A(S(bullets("Summary", [
        "Part 1: split at R0, root = lowest ID, costs, root ports, designated switches, blocked -> 2 trees (S1, S7)",
        "Part 2: new ID, rerun everything -> new root S2 in the A-G group",
        "Part 3: dst MAC = target (same side) or R0 (other side); follow the tree; learn; R0 makes a new frame; keep a table",
        "Part 4: Distance Vector: neighbours' vectors, own vector, own link weights",
        "Part 5: 9 rows: DHCP x4, ARP for R0, DNS x2 (via R0), UDP with dst MAC = R0",
        "Mistakes: forgetting learned state, forgetting R0 splits, filling irrelevant fields"]),
    "Let's summarize. Part one: split at R zero, root is the lowest ID, costs, root ports, designated switches, blocked: two trees with roots S one and S seven. "
    "Part two: the new ID, rerun everything, and the A to G group gets a new root, S two. Part three: the destination MAC is the target on the same side, or R zero on the other side; follow the tree, learn, and R zero makes a new frame. "
    "Part four: Distance Vector, neighbours' vectors plus own link weights. Part five: nine rows, DHCP four times, ARP for R zero, DNS twice through R zero, and the UDP message to R zero's MAC. The mistakes to avoid: forgetting learned state, forgetting that R zero splits the network, and filling irrelevant fields.", ))
A(S(bullets("Answer from memory before video 12", [
        "1. Write the six steps for building the spanning trees of a group of switches",
        "2. Why is the destination MAC R0's MAC when sending to another subnet?",
        "3. List the rows of the message table in order, and say which ones appear or disappear if DNS is on the host's LAN",
        "Then solve the Question 1 of 2023 Moed B and check it against its official solution."]),
    "Before video twelve, answer these from memory. One: write the six steps for building the spanning trees. Two: why is the destination MAC R zero's MAC when sending to another subnet? "
    "Three: list the rows of the table in order, and say which rows appear or disappear if the DNS server is on the host's own LAN. Then solve Question one of two thousand twenty-three Moed B, and check it against its official solution. "
    "In the next lecture we leave the network edge and look at network shapes, called topologies. See you there."))

QUESTIONS = [
    {"q": "In Question 1's figure, why do we expect two spanning trees?",
     "options": ["There are two DHCP servers", "R0 is a router, so the switches form two separate groups and STP runs in each", "Two switches have the same ID", "STP always builds two trees"],
     "answer": 1, "explain": "A router does not take part in STP, so the A-to-G group and the H-to-M group of switches are separate Ethernet networks, each with its own root. (Like every year's Q1, part 1.)", "exam": True},
    {"q": "Which switch is the root of the H-to-M group in the 2023 Moed A figure (S7, S8, S9, S10, S11)?",
     "options": ["S8, because it is drawn leftmost", "S7, the lowest ID", "S11, the highest ID", "S9, the middle one"],
     "answer": 1, "explain": "The root is the switch with the lowest ID in the group, here S7."},
    {"q": "After replacing S1 by S12 in the A-to-G group (S1..S6), what is the new root?",
     "options": ["S12", "S1", "S2", "S6"], "answer": 2,
     "explain": "S12 has a higher ID than S2..S6, so the lowest ID is now S2. (Like 2023 Moed A, part 2, and 2025 Moed B where S1 is replaced; in 2025 Moed A and 2023 Moed B it is S7 that is replaced and the root becomes S8.)", "exam": True},
    {"q": "Host A sends to host B, both in the same subnet. What is the destination MAC of the frame?",
     "options": ["R0's MAC", "B's MAC", "The broadcast MAC", "A's MAC"], "answer": 1,
     "explain": "Same subnet: the frame is addressed directly to the target's MAC (the host knows it via ARP)."},
    {"q": "Host A sends to a host in another subnet, through R0. Which pair is right?",
     "options": ["dst IP = R0, dst MAC = R0", "dst IP = target, dst MAC = R0", "dst IP = target, dst MAC = target", "dst IP = R0, dst MAC = target"],
     "answer": 1, "explain": "The IP address names the final target; the MAC address names the next hop on this LAN, which is R0. (This row appears in every exam's table.)", "exam": True},
    {"q": "In message (c) of the solved question (H2 to H1), why is it heard only on D, B and A, not on the whole A-to-G tree?",
     "options": ["R0 filters it", "S5 and S1 already learned from message (a) where H1 is, so they forward only toward it", "D, B and A are the only LANs there", "H1 is on D"],
     "answer": 1, "explain": "Switch learning: earlier messages teach switches. H1's frame in message (a) taught S5 (H1 is on B) and S1 (H1 is on A). (Forgetting a learned entry is the trap that cost a student a point in 2023 Moed B.)", "exam": True},
    {"q": "An ARP request is sent as:",
     "options": ["A unicast to the target", "A broadcast: destination MAC = BC2", "A broadcast with destination IP = BC3 only", "A frame sent to R0"],
     "answer": 1, "explain": "The host doesn't know the MAC yet, so it broadcasts at layer 2 (BC2). The reply is unicast."},
    {"q": "In the message table of a host that has just booted, what are the source IP and destination IP of DHCP discover?",
     "options": ["its own IP and DHCP's IP", "0.0.0.0 and BC3 (255.255.255.255)", "R0's IP and 0.0.0.0", "empty and empty"],
     "answer": 1, "explain": "The host has no IP yet (0.0.0.0) and doesn't know the server, so it broadcasts to 255.255.255.255 (BC3), with dst MAC BC2.", "exam": True},
    {"q": "The DNS server is behind R0, not on the booting host's LAN. Compared with DNS on the same LAN, what changes?",
     "options": ["There is no ARP for DNS's MAC: the host ARPs for R0 and sends the DNS query to R0's MAC", "A second DHCP exchange appears", "A TCP handshake is added", "Nothing changes"],
     "answer": 0, "explain": "Behind R0 the DNS query goes to R0's MAC and no ARP for DNS appears (2023 Moed A: 9 rows). On the same LAN the host must ARP for DNS's MAC (2025 Moed A: 11 rows).", "exam": True},
    {"q": "Which of these is a common mistake in the message table?",
     "options": ["Leaving irrelevant fields empty", "Writing (?) or filling fields that do not apply", "Using BC2 and BC3", "Writing H3 as H3's MAC"],
     "answer": 1, "explain": "A graded 2018-19 sheet lost a point for inaccuracies and (?) fields. Only fill the relevant fields."},
    {"q": "Explain how you decide the root, root ports and designated switches for ONE group of switches. Use the A-to-G group of the solved figure as your example.",
     "open": True,
     "explain": "Root = lowest ID = S1. Cost = number of links to S1: S2, S4, S5, S6 cost 2; S3 costs 4. Root ports: S2 on A, S4 on A, S5 on B, S6 on G, S3 on F (its paths through F and D tie at cost 4; the lower neighbour S4 wins). Designated switches: S1 on A, G, B; S2 on C (tie with S5, lower ID wins); S4 on E and F (ties, lower ID); S5 on D. All other ports are blocked: S3-D, S5-C, S5-E, S6-E, S6-F. (Like Question 1, part 1 of every exam; official solution: exam/exam - solved/Exam_2023A_-_solution.pdf.)", "exam": True},
    {"q": "A host boots, has no IP, and sends a UDP message to www.example.com. DHCP is on its own LAN but DNS is behind R0. List the table rows in order.",
     "open": True,
     "explain": "1 DHCP discover (src 0.0.0.0, dst BC3, src MAC host, dst MAC BC2); 2 DHCP offer (src DHCP, dst BC3, MACs DHCP and BC2); 3 DHCP request (like 1); 4 DHCP ack (like 2); 5 ARP request for R0's MAC (src MAC host, dst MAC BC2); 6 ARP response (src MAC R0, dst MAC host); 7 DNS query (src IP host, dst IP DNS, src MAC host, dst MAC R0); 8 DNS response (src IP DNS, dst IP host, src MAC R0, dst MAC host); 9 UDP message (src IP host, dst IP www.example.com, src MAC host, dst MAC R0). (Like 2023 Moed A, Q1 part 5; official solution: exam/exam - solved/Exam_2023A_-_solution.pdf.)", "exam": True},
]

EXAM_FOCUS = [
    "Question 1 appears on every exam (24 to 26 points): practise all its parts until they are routine.",
    "STP: split at R0, root = lowest ID, costs, root ports, designated switches (ties to the lower ID), blocked ports, a new tree after a switch is replaced.",
    "Which LANs hear a message: same side of R0 means dst MAC = target, other side means dst MAC = R0; the learning state of earlier messages changes the answer.",
    "The message table: DHCP x4, ARP for DNS only when it is on the LAN (otherwise ARP for R0), DNS query and response, then the UDP message (dst IP = target, dst MAC = R0). Leave irrelevant fields empty.",
]

EXAM_PRACTICE = [
    "2023 Moed A, Question 1 (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf (solved in this video).",
    "2025 Moed A, Question 1 (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf (the Question 1 worked in videos 6 and 7; DNS is on the host's own LAN).",
    "2025 Moed B, Question 1 (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf (DNS is behind R0 in this one).",
    "2023 Moed B, Question 1 (exam/67594_2023_1_2_1.pdf); official solution: exam/exam - solved/Exam 2023B - solution (1).pdf; graded student sheet: exam/exam - solved/מבחן רשתות מועד ב_compressed.pdf.",
    "2024 Moed A, Question 1 (exam/67594_2024_2_1_1.pdf) and 2024 Moed B, Question 1 (exam/67594_2024_2_2_1.pdf): no official solution in the folder.",
    "2020 Moed B, Question 1 (exam/67594_2020_1_2_1.pdf): a link is disconnected, and a part asks which messages STP sends.",
    "2019 Moed A (exam/67594_2019_1_1_1.pdf) and 2019 Moed B (exam/67594_2019_1_2_1.pdf), Question 1: failures of switches; 2019 A also has two routers and two DHCP servers.",
    "2018 Moed A (exam/67594_2018_1_1_1.pdf) and 2017 Moed B (exam/67594_2017_1_2_1.pdf), Question 1: switch failures, and a TCP message table.",
]

CHEATSHEET = [
    "Question 1 = trees and roots, a replaced switch, which LANs hear 6 UDP messages, (sometimes a short theory part), and a table of all messages when a host boots and sends to a name.",
    "STP: R0 is not a switch, so it splits the figure; one tree per group. Root = lowest ID. Cost = links to root. Root port = cheapest port to root. One designated switch per LAN. Ties: lower ID. Everything else blocked.",
    "Replaced switch: same cables, new ID. Rerun the election (the lowest ID is root) and the tie-breaks; compare with the old trees.",
    "Learning switch: learn the source port, forward if destination known, flood if unknown or broadcast, drop if destination is on the arrival port. Blocked ports never receive or forward.",
    "Same subnet: dst MAC = target. Other subnet: dst MAC = R0, dst IP = target. R0 builds a NEW frame on the other side. Broadcasts do not cross R0.",
    "Keep a table of what every switch has learned after each message. Earlier messages change later answers.",
    "Message table order: DHCP discover, offer, request, ack; ARP for DNS (only if DNS is on the LAN) or ARP for R0 (when the first message goes to R0); DNS query and response; UDP message.",
    "DHCP rows: src 0.0.0.0 / dst BC3 / dst MAC BC2 for client messages; server's replies also go to BC3 and BC2 in the official answer.",
    "ARP request: dst MAC BC2, IP fields empty in the official answer. ARP response: unicast.",
    "Leave irrelevant fields empty; check where DNS, DHCP and R0 sit; keep answers short and exact.",
]
