from engine import *

L3 = "lectures/3 LANs.pptx.pdf"
EX25A = "exam/exam - solved/moed-a-sol.pdf"

VIDEO = {
    "id": "v06-switches-self-learning",
    "number": 6,
    "lecture": 3,
    "lecture_title": "LANs",
    "title": "Switches and self-learning",
    "subtitle": "How a switch finds out, with no configuration, which cable leads to which computer",
    "source": "Lecture 3, slides 3-18",
    "recitation": "Recitation 5 (learning switch)",
}

# =====================================================================
#  Exam network (2025 Moed A, Question 1) and a tiny simulator.
#  The simulator computes the answers that the narration states,
#  so the pictures and the tables always agree with the official solution.
# =====================================================================
EXAM_SW = {1: ['G', 'F', 'A'], 2: ['D', 'C', 'B'], 3: ['E', 'F', 'B'], 4: ['B', 'A'], 5: ['E', 'D', 'C'], 6: ['E', 'G'],
           7: ['M', 'K', 'L'], 8: ['H', 'L'], 9: ['H', 'J'], 10: ['J', 'K'], 11: ['H', 'I', 'M']}
FIG_SW = {1: (629, 307), 2: (389, 533), 3: (447, 349), 4: (656, 530), 5: (267, 350), 6: (440, 150), 7: (1269, 470),
          8: (985, 477), 9: (1052, 180), 10: (1375, 301), 11: (1143, 344)}
FIG_LAN = {'A': (678, 408, 70), 'B': (500, 440, 70), 'C': (322, 455, 65), 'D': (175, 427, 65), 'E': (335, 268, 70),
           'F': (500, 268, 65), 'G': (575, 210, 70), 'H': (925, 303, 65), 'I': (1055, 254, 70), 'J': (1265, 246, 70),
           'K': (1348, 384, 70), 'L': (1155, 545, 70), 'M': (1035, 388, 65)}
LAN_SIDE = {'A': 'r', 'B': 'r', 'C': 'r', 'D': 'l', 'E': 'l', 'F': 'l', 'G': 'r', 'H': 'l', 'I': 'l', 'J': 'l',
            'K': 'r', 'L': 'r', 'M': 'l'}
FIG_HOST = {'H1': (176, 368), 'DNS': (175, 505), 'DHCP': (328, 178), 'H2': (570, 157), 'H3': (503, 497),
            'H4': (1155, 495), 'H5': (1349, 438)}
HOST_LAN = {'H1': 'D', 'DNS': 'D', 'DHCP': 'E', 'H2': 'G', 'H3': 'B', 'H4': 'L', 'H5': 'K'}
LEFT = set('ABCDEFG')
R0_LAN = {True: 'A', False: 'H'}
R0_POS = (789, 247)


def run_stp(SW):
    lans = {}
    for s, ls in SW.items():
        for l in ls: lans.setdefault(l, []).append(s)
    seen, comps = set(), []
    for s in sorted(SW):
        if s in seen: continue
        comp, st = set(), [s]
        while st:
            x = st.pop()
            if x in comp: continue
            comp.add(x)
            for l in SW[x]: st += [y for y in lans[l] if y not in comp]
        seen |= comp; comps.append(sorted(comp))
    res = {'comps': comps, 'root': {}, 'dist': {}, 'rp': {}, 'dp': {}, 'lans': lans}
    for comp in comps:
        root = min(comp); dist = {root: 0}; fr = [root]
        while fr:
            nf = []
            for x in fr:
                for l in SW[x]:
                    for y in lans[l]:
                        if y not in dist: dist[y] = dist[x] + 1; nf.append(y)
            fr = nf
        for s in comp:
            res['root'][s] = root; res['dist'][s] = dist[s]
            if s != root:
                best = None
                for l in SW[s]:
                    nb = [(dist[u], u) for u in lans[l] if u != s]
                    if not nb: continue
                    cand = min(nb)
                    if cand[0] + 1 == dist[s]:
                        key = (cand[1], l)
                        if best is None or key < best[0]: best = (key, l)
                res['rp'][s] = best[1]
        for l in {l for s in comp for l in SW[s]}:
            res['dp'][l] = min((dist[s], s) for s in lans[l])[1]
    active = set()
    for s in SW:
        dps = [l for l in SW[s] if res['dp'][l] == s]
        if dps:
            for l in dps: active.add((s, l))
            if s in res['rp']: active.add((s, res['rp'][s]))
    res['active'] = active
    return res


def frame(res, tables, src, dst, lan0):
    heard, q, done, new = [lan0], [(lan0, None)], set(), []
    while q:
        l, snd = q.pop(0)
        for s in res['lans'][l]:
            if s == snd or (s, l) not in res['active'] or (s, l) in done: continue
            done.add((s, l))
            if tables[s].get(src) != l: new.append((s, src, l))
            tables[s][src] = l
            if dst in tables[s]:
                o = tables[s][dst]; outs = [] if o == l else [o]
            else:
                outs = [x for x in sorted(res['lans']) if (s, x) in res['active'] and x != l]
            for o in outs:
                if (s, o) in res['active'] and o not in heard:
                    heard.append(o); q.append((o, s))
    return heard, new


def snapshot(tables):
    return {s: dict(t) for s, t in tables.items()}


def run_trace(res, msgs):
    tables = {s: {} for s in EXAM_SW}
    out = []
    for a, b in msgs:
        la, lb = HOST_LAN[a], HOST_LAN[b]
        legs = []
        if (la in LEFT) == (lb in LEFT):
            h, n = frame(res, tables, a, b, la)
            legs.append({'src': a, 'dst': b, 'heard': h, 'new': n, 'tables': snapshot(tables)})
        else:
            h, n = frame(res, tables, a, 'R0', la)
            legs.append({'src': a, 'dst': 'R0', 'heard': h, 'new': n, 'tables': snapshot(tables)})
            h, n = frame(res, tables, 'R0', b, R0_LAN[lb in LEFT])
            legs.append({'src': 'R0', 'dst': b, 'heard': h, 'new': n, 'tables': snapshot(tables)})
        out.append({'a': a, 'b': b, 'legs': legs})
    return out


STP = run_stp(EXAM_SW)
MSGS = [('H2', 'H3'), ('H5', 'H2'), ('H3', 'H2'), ('H1', 'H4'), ('H4', 'H3'), ('H5', 'H4')]
TRACE = run_trace(STP, MSGS)
OFFICIAL = ["ABCDEFG", "AGHIJKLM", "BFG", "ABCDEFHIJKLM", "ABFHL", "JKL"]   # 2025 Moed A official solution
for _t, _o in zip(TRACE, OFFICIAL):
    assert ''.join(sorted({x for lg in _t['legs'] for x in lg['heard']})) == _o, (_t['a'], _t['b'])



def bullets_low(title, items, y0=235, size0=44):
    """Like engine.bullets, but starts lower so the exam badge (top-right) never touches the text."""
    def f(ctx):
        im, d = base(ctx, title)
        y = y0
        for it in items:
            sub = it.startswith("  ")
            txt = it.strip()
            x = 160 if sub else 100
            size = 38 if sub else size0
            if not sub: d.ellipse([x, y + size * 0.45, x + 16, y + size * 0.45 + 16], fill=PURPLE)
            else: d.rectangle([x, y + size * 0.5, x + 14, y + size * 0.5 + 6], fill=PURPLE)
            y = text_block(d, (x + 40, y), txt, size, INK, maxw=W - x - 200) + 16
        return im
    return f

# ---------------- generic drawing helpers ----------------
def dashed(d, p0, p1, color=DIM, width=2, dash=10):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(1, int(L // (dash * 2)))
    for i in range(n + 1):
        a = i / (n + 1); b = min(1.0, a + (dash / L))
        d.line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], fill=color, width=width)


def table(d, x, y, headers, rows, colw, rh=46, size=30, new_rows=(), hl_rows=(), head_col=PURPLE):
    w = sum(colw)
    d.rounded_rectangle([x, y, x + w, y + rh * (len(rows) + 1)], radius=10, fill=CARD, outline=(51, 65, 85), width=2)
    cx = x
    for h, cw in zip(headers, colw):
        d.text((cx + 14, y + rh * 0.18), h, font=font(size - 4, True), fill=head_col); cx += cw
    d.line([(x, y + rh), (x + w, y + rh)], fill=(51, 65, 85), width=2)
    for i, r in enumerate(rows):
        yy = y + rh * (i + 1)
        col = GREEN if i in new_rows else (ORANGE if i in hl_rows else INK)
        if i in new_rows:
            d.rounded_rectangle([x + 3, yy + 3, x + w - 3, yy + rh - 3], radius=8, fill=(20, 70, 55))
        cx = x
        for c, cw in zip(r, colw):
            d.text((cx + 14, yy + rh * 0.14), str(c), font=font(size, i in new_rows), fill=col); cx += cw


def host_box(d, cx, cy, name, fill=PALE_RE, outline=PINK, w=70, h=44, size=28, color=INK):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=8, fill=fill, outline=outline, width=3)
    center_text(d, cx, cy, name, size, color, True)


def sw_box(d, cx, cy, name, w=84, h=48, fill=CARD, outline=PURPLE, color=INK, size=26, width=3):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=10, fill=fill, outline=outline, width=width)
    center_text(d, cx, cy, name, size, color, True)


def ppt(p0, p1, dist):
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
    return (p0[0] + (p1[0] - p0[0]) * dist / L, p0[1] + (p1[1] - p0[1]) * dist / L)


# ---------------- exam network drawing (schematic of the 2025A figure) ----------------
def draw_net(d, S=(0.95, 1.15), O=(30, 180), SW=None, active=None, heard=(), heard_col=GREEN, src=None, dst=None,
             lan_labels=True, hosts=True, swnote=None, hl_sw=None, show_r0=True, cut=False, roles=None):
    SW = SW or EXAM_SW
    T = lambda x, y: (O[0] + (x - 110) * S[0], O[1] + (y - 100) * S[1])
    pos = {s: T(*FIG_SW.get(s, FIG_SW[7])) for s in SW}
    def lan_pt(l, px):
        x, y, w = FIG_LAN[l]
        a, b = T(x - w / 2, y), T(x + w / 2, y)
        return (min(max(px, a[0]), b[0]), a[1])
    # lan bars
    for l, (x, y, w) in FIG_LAN.items():
        a, b = T(x - w / 2, y), T(x + w / 2, y)
        col = heard_col if l in heard else (100, 116, 139)
        d.line([a, b], fill=col, width=12 if l in heard else 9)
        if lan_labels:
            side = LAN_SIDE[l]
            tx = a[0] - 28 if side == 'l' else b[0] + 18
            d.text((tx, a[1] - 18), l, font=font(28, True), fill=(heard_col if l in heard else GREY))
    # lines switch - lan
    for s, ls in SW.items():
        for l in ls:
            p = pos[s]; q = lan_pt(l, p[0])
            if active is None: d.line([p, q], fill=(110, 125, 150), width=3)
            elif (s, l) in active: d.line([p, q], fill=(125, 211, 252) if l not in heard else heard_col, width=5)
            else: dashed(d, p, q, DIM, 2)
    # r0, internet
    if show_r0:
        r = T(*R0_POS)
        for l in ('A', 'H'):
            d.line([r, lan_pt(l, r[0])], fill=(110, 125, 150), width=3)
        d.text((r[0] - 56, r[1] - 82), "Internet", font=font(24), fill=GREY)
        d.line([(r[0], r[1] - 28), (r[0], r[1] - 52)], fill=(110, 125, 150), width=3)
        circle(d, r, 27, fill=(src == 'R0' and PALE_OR) or (dst == 'R0' and PALE_TE) or CARD, outline=(ORANGE if src == 'R0' else (CYAN if dst == 'R0' else GREY)), width=4, text="R0", size=26)
        if cut:
            d.line([(r[0] - 70, r[1] - 12), (r[0] + 70, r[1] + 70)], fill=RED, width=1)
    # switches
    for s in SW:
        p = pos[s]
        on = active is None or any((s, l) in active for l in SW[s])
        outline = (hl_sw or {}).get(s, PURPLE if on else DIM)
        sw_box(d, p[0], p[1], f"S{s}", outline=outline, color=(INK if on else DIM), width=4 if (hl_sw and s in hl_sw) else 3)
        if swnote and s in swnote:
            d.text((p[0] - 34, p[1] + 28), swnote[s], font=font(22, True), fill=ORANGE)
    # port role markers
    if roles:
        for (s, l), role in roles.items():
            p = pos[s]; q = lan_pt(l, p[0]); m = ppt(p, q, 44)
            col = {'R': CYAN, 'D': GREEN, 'X': RED}[role]
            d.ellipse([m[0] - 12, m[1] - 12, m[0] + 12, m[1] + 12], fill=BG, outline=col, width=3)
            center_text(d, m[0], m[1] - 1, {'R': 'R', 'D': 'D', 'X': 'x'}[role], 18, col, True)
    # hosts
    if hosts:
        for h, (x, y) in FIG_HOST.items():
            p = T(x, y); l = HOST_LAN[h]
            d.line([p, lan_pt(l, p[0])], fill=(110, 125, 150), width=2)
            if h == src: host_box(d, p[0], p[1], h, PALE_OR, ORANGE, w=64 if h != 'DHCP' else 76, h=30, size=22)
            elif h == dst: host_box(d, p[0], p[1], h, PALE_TE, CYAN, w=64 if h != 'DHCP' else 76, h=30, size=22)
            else: host_box(d, p[0], p[1], h, PALE_RE, PINK, w=64 if h != 'DHCP' else 76, h=30, size=22)


def tables_panel(d, snap, new, x=1300, y=215, title="Switch tables (address: LAN learned on)"):
    d.text((x, y), title, font=font(26, True), fill=PURPLE)
    y += 44
    newset = {(s, a) for s, a, l in new}
    for s in (1, 2, 3, 7, 8, 10, 11):
        d.text((x, y), f"S{s}", font=font(28, True), fill=PURPLE)
        cx = x + 80
        ents = snap.get(s, {})
        if not ents: d.text((cx, y), "empty", font=font(26), fill=DIM)
        for a, l in ents.items():
            isn = (s, a) in newset
            t = f"{a}:{l}"
            w = d.textlength(t, font=font(26, isn)) + 26
            if isn: d.rounded_rectangle([cx - 6, y - 2, cx + w - 12, y + 36], radius=8, fill=(20, 70, 55))
            d.text((cx, y), t, font=font(26, isn), fill=(GREEN if isn else INK)); cx += w
        y += 48
    return y


# ---------------- diagrams: switch basics ----------------
HN = ["A", "B", "C", "A'", "B'", "C'"]
HANG = [-90, -30, 30, 90, 150, 210]


def six_port(d, cx, cy, R=205, flows=(), kind="switch", label_ports=True, collide=False, learned=None):
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)) * 0.95) for a in HANG]
    for p in pts:
        d.line([(cx, cy), p], fill=(120, 135, 160), width=5)
    if kind == "switch":
        sw_box(d, cx, cy, "switch", w=170, h=54, fill=PALE_PU, size=28)
    elif kind == "hub":
        sw_box(d, cx, cy, "hub", w=130, h=54, fill=PALE_OR, outline=ORANGE, size=28)
    for i, p in enumerate(pts):
        host_box(d, p[0], p[1], HN[i], PALE_RE, PINK, w=68, h=46, size=28)
        if label_ports and kind == "switch":
            q = ppt((cx, cy), p, 112)
            d.ellipse([q[0] - 17, q[1] - 17, q[0] + 17, q[1] + 17], fill=BG, outline=ORANGE, width=2)
            center_text(d, q[0], q[1], str(i + 1), 24, ORANGE, True)
    for (a, b, col, mode) in flows:  # mode: 'fwd' or 'flood' ; a,b host indices
        pa = ppt(pts[a], (cx, cy), 46); pb = ppt(pts[b], (cx, cy), 46)
        # in
        arrow(d, pa, ppt(pa, (cx, cy), math.hypot(pa[0] - cx, pa[1] - cy) - 40), col, 6, 18)
        arrow(d, ppt((cx, cy), pts[b], 40), pb, col, 6, 18)


def flow_arrows(d, cx, cy, R, src, outs, col_in, col_out):
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)) * 0.95) for a in HANG]
    ps = ppt(pts[src], (cx, cy), 50)
    arrow(d, ps, ppt((cx, cy), pts[src], 30), col_in, 7, 20) if False else None
    d.line([ppt(pts[src], (cx, cy), 48), ppt((cx, cy), pts[src], 38)], fill=col_in, width=9)
    arrow(d, ppt(pts[src], (cx, cy), 48), ppt((cx, cy), pts[src], 38), col_in, 8, 22)
    for o in outs:
        arrow(d, ppt((cx, cy), pts[o], 42), ppt(pts[o], (cx, cy), 48), col_out, 8, 22)


def p_hub_vs_switch(step):
    def p(d, im):
        # left: hub
        for (cx, kind, ttl, col) in [(500, "hub", "Hub (layer 1)", ORANGE), (1420, "switch", "Switch (layer 2)", PURPLE)]:
            center_text(d, cx, 175, ttl, 40, col, True)
            six_port(d, cx, 560, 205, kind=kind, label_ports=False)
        if step >= 1:
            flow_arrows(d, 500, 560, 205, 0, [3], ORANGE, ORANGE)
            flow_arrows(d, 500, 560, 205, 1, [4], CYAN, CYAN)
            center_text(d, 500, 835, "collision!", 36, RED, True)
        if step >= 2:
            flow_arrows(d, 1420, 560, 205, 0, [3], ORANGE, ORANGE)
            flow_arrows(d, 1420, 560, 205, 1, [4], CYAN, CYAN)
            center_text(d, 1420, 835, "both get through", 32, GREEN, True)
        if step >= 3:
            box(d, (120, 870, 880, 990), "Hub: one collision domain. Whatever comes in is repeated on all ports.", fill=PALE_OR, outline=ORANGE, size=30)
            box(d, (1040, 870, 1800, 990), "Switch: every link is its own collision domain. Frames go only where needed.", fill=PALE_PU, outline=PURPLE, size=30)
    return p


def p_six(step):
    def p(d, im):
        cx, cy = 700, 590
        six_port(d, cx, cy, 215)
        if step >= 1:
            flow_arrows(d, cx, cy, 215, 0, [3], ORANGE, ORANGE)
            flow_arrows(d, cx, cy, 215, 4, [1], CYAN, CYAN)
            center_text(d, cx, 850, "A to A' and B' to B at the same time", 30, GREEN, True)
        items = [("Hosts have dedicated, direct connections to the switch", 0),
                 ("The switch buffers frames (it can hold a few while waiting)", 1),
                 ("Ethernet is used on each link, but there are no collisions: links are full duplex", 2),
                 ("Each link is its own collision domain", 3)]
        y = 200
        for i, (t, k) in enumerate(items):
            if step >= k + 2:
                y = text_block(d, (1260, y), t, 32, INK if step == k + 2 else GREY, bold=(step == k + 2), maxw=600) + 30
    return p


def p_table_slide(step):
    def p(d, im):
        cx, cy = 560, 480
        six_port(d, cx, cy, 200)
        if step >= 1:
            table(d, 1130, 220, ["MAC address", "interface", "time stamp"], [["A'", "4", "..."], ["B'", "5", "..."]], [270, 190, 240], size=30)
            center_text(d, 1500, 440, "Each entry: (MAC address of host, interface to reach it, time stamp)", 28, GREY, maxw=700)
        if step >= 2:
            box(d, (1130, 560, 1840, 720), "Question: how are entries created and kept up to date? Nobody types them in.", fill=PALE_OR, outline=ORANGE, size=32)
    return p


SINGLE = [  # (src, dst, learned-table-after, outs, mode)
    (None, None, [], [], ""),
    (0, 3, [("A", 1)], [1, 2, 3, 4, 5], "flood"),
    (3, 0, [("A", 1), ("A'", 4)], [0], "fwd"),
    (1, 3, [("A", 1), ("A'", 4), ("B", 2)], [3], "fwd"),
    (5, 1, [("A", 1), ("A'", 4), ("B", 2), ("C'", 6)], [1], "fwd"),
]


def p_single(step, note=None):
    def p(d, im):
        cx, cy, R = 520, 560, 215
        six_port(d, cx, cy, R)
        src, dst, tab, outs, mode = SINGLE[step]
        if src is not None:
            if mode == "flood":
                flow_arrows(d, cx, cy, R, src, outs, ORANGE, ORANGE)
                center_text(d, cx, 850, "destination unknown: FLOOD", 32, ORANGE, True)
            else:
                flow_arrows(d, cx, cy, R, src, outs, GREEN, GREEN)
                center_text(d, cx, 850, "destination known: SEND ONLY THERE", 30, GREEN, True)
            fr = f"Frame:  source {HN[src]},  destination {HN[dst]}"
            d.text((1130, 200), fr, font=font(36, True), fill=INK)
        else:
            d.text((1130, 200), "No frames yet", font=font(36, True), fill=GREY)
        rows = [[a, i, 60] for a, i in tab]
        table(d, 1130, 270, ["MAC addr", "interface", "TTL"], rows if rows else [["", "", ""]], [250, 200, 180], size=32,
              new_rows=((len(rows) - 1,) if (rows and step > 0) else ()))
        d.text((1130, 270 + 46 * (max(1, len(rows)) + 1) + 14), "Switch table" + (" (empty)" if not rows else ""), font=font(28), fill=GREY)
        if note:
            text_block(d, (1130, 700), note, 34, INK, maxw=720)
    return p


# ---------------- four-switch tree ----------------
T4 = {"S4": (960, 290), "S1": (440, 500), "S2": (960, 500), "S3": (1480, 500)}
H4POS = {"A": (310, 720), "B": (440, 720), "C": (570, 720), "D": (830, 720), "E": (960, 720), "F": (1090, 720),
         "G": (1350, 720), "H": (1480, 720), "I": (1610, 720)}
H4SW = {"A": "S1", "B": "S1", "C": "S1", "D": "S2", "E": "S2", "F": "S2", "G": "S3", "H": "S3", "I": "S3"}
H4PORT = {"A": 4, "B": 3, "C": 2, "D": 4, "E": 3, "F": 2, "G": 4, "H": 3, "I": 2}
T4TABLES = [
    {},
    {"S1": [("A", 4)]},
    {"S1": [("A", 4)], "S4": [("A", 3)], "S2": [("A", 1)], "S3": [("A", 1)]},
    {"S1": [("A", 4)], "S4": [("A", 3)], "S2": [("A", 1)], "S3": [("A", 1), ("I", 2)]},
    {"S1": [("A", 4), ("I", 1)], "S4": [("A", 3), ("I", 1)], "S2": [("A", 1)], "S3": [("A", 1), ("I", 2)]},
]
T4NEW = [set(), {("S1", "A")}, {("S4", "A"), ("S2", "A"), ("S3", "A")}, {("S3", "I")}, {("S4", "I"), ("S1", "I")}]
T4ACT = [  # edges coloured at each step: (a, b, colour)
    [],
    [("A", "S1", ORANGE), ("S1", "B", ORANGE), ("S1", "C", ORANGE), ("S1", "S4", ORANGE)],
    [("S4", "S2", ORANGE), ("S4", "S3", ORANGE), ("S2", "D", ORANGE), ("S2", "E", ORANGE), ("S2", "F", ORANGE),
     ("S3", "G", ORANGE), ("S3", "H", ORANGE), ("S3", "I", ORANGE)],
    [("I", "S3", GREEN), ("S3", "S4", GREEN)],
    [("S4", "S1", GREEN), ("S1", "A", GREEN)],
]


def p_tree4(step, note=None, upto_cum=True):
    def p(d, im):
        cols = {}
        for k in range(step + 1):
            for a, b, c in T4ACT[k]: cols[frozenset((a, b))] = c
        node = lambda n: T4[n] if n in T4 else H4POS[n]
        # links
        for s in ("S1", "S2", "S3"):
            d.line([T4[s], T4["S4"]], fill=cols.get(frozenset((s, "S4")), (110, 125, 150)), width=6 if frozenset((s, "S4")) in cols else 4)
        for h, s in H4SW.items():
            d.line([T4[s], H4POS[h]], fill=cols.get(frozenset((s, h)), (110, 125, 150)), width=6 if frozenset((s, h)) in cols else 4)
        # port numbers
        for h, s in H4SW.items():
            q = ppt(T4[s], H4POS[h], 62)
            center_text(d, q[0], q[1], str(H4PORT[h]), 26, ORANGE, True)
        for s, port, tgt in [("S1", 1, "S4"), ("S2", 1, "S4"), ("S3", 1, "S4")]:
            q = ppt(T4[s], T4["S4"], 62); center_text(d, q[0], q[1], "1", 26, ORANGE, True)
        for s, port in [("S1", 3), ("S2", 2), ("S3", 1)]:
            q = ppt(T4["S4"], T4[s], 62); center_text(d, q[0] + (22 if s == "S1" else (0 if s == "S2" else -22)), q[1] + (0 if s != "S2" else 4), str(port), 26, ORANGE, True)
        for s, (x, y) in T4.items(): sw_box(d, x, y, s, w=96, h=54, fill=PALE_PU, size=30)
        for h, (x, y) in H4POS.items():
            hl = (h == "A" and 1 <= step <= 4)
            col = (PALE_OR, ORANGE) if (h == "A" and 1 <= step <= 2) or (h == "I" and step == 3) else ((PALE_TE, CYAN) if (h == "I" and 1 <= step <= 2) or (h == "A" and step >= 3) else (PALE_RE, PINK))
            host_box(d, x, y, h, col[0], col[1], w=62, h=44)
        # tables
        tabpos = {"S1": (250, 790), "S2": (800, 790), "S3": (1370, 790), "S4": (1150, 215)}
        for s, (tx, ty) in tabpos.items():
            rows = T4TABLES[step].get(s, [])
            d.text((tx, ty - 34), f"{s} table", font=font(24, True), fill=PURPLE)
            if rows:
                nr = [i for i, (a, p_) in enumerate(rows) if (s, a) in T4NEW[step]]
                table(d, tx, ty, ["MAC", "port"], [[a, p_] for a, p_ in rows], [130, 120], rh=38, size=26, new_rows=nr)
            else:
                d.text((tx, ty + 4), "empty", font=font(26), fill=DIM)
        if note:
            text_block(d, (110, 935), note, 28, GREY, maxw=1700)
    return p


# ---------------- institutional network ----------------
def p_inst(d, im):
    d.rounded_rectangle([140, 160, 1780, 990], radius=60, fill=(18, 38, 64), outline=(56, 90, 140), width=3)
    center_text(d, 960, 195, "An institution's network (university, company)", 32, GREY)
    circle(d, (1500, 270), 52, fill=CARD, outline=ORANGE, width=4, text="router", size=26)
    d.line([(1500, 322), (1500, 370)], fill=ORANGE, width=5)
    d.line([(1500, 218), (1500, 175)], fill=ORANGE, width=5)
    d.text((1330, 172), "to external network", font=font(26, True), fill=ORANGE)
    sw_box(d, 960, 420, "central switch", w=250, h=60, fill=PALE_PU, size=28)
    d.line([(1085, 420), (1500, 370)], fill=(110, 125, 150), width=5)
    host_box(d, 580, 300, "mail server", PALE_TE, TEAL, w=190, h=50, size=26)
    host_box(d, 960, 290, "web server", PALE_TE, TEAL, w=190, h=50, size=26)
    d.line([(960, 420), (580, 325)], fill=(110, 125, 150), width=5); d.line([(960, 420), (960, 315)], fill=(110, 125, 150), width=5)
    for i, x in enumerate((420, 960, 1500)):
        d.line([(960, 450), (x, 600)], fill=(110, 125, 150), width=5)
        sw_box(d, x, 620, f"switch {i + 1}", w=170, h=52, fill=PALE_PU, size=26)
        for j in (-1, 0, 1):
            hx = x + j * 150
            d.line([(x, 646), (hx, 790)], fill=(110, 125, 150), width=4)
            host_box(d, hx, 815, "host", PALE_RE, PINK, w=100, h=44, size=24)
    d.text((200, 920), "A tree of switches, with servers and one router to the outside.", font=font(32), fill=INK)


# ---------------- loops ----------------
def p_loop(step):
    def p(d, im):
        yT, yB = 360, 800
        d.line([(430, yT), (1490, yT)], fill=(120, 135, 160), width=14)
        d.line([(430, yB), (1490, yB)], fill=(120, 135, 160), width=14)
        d.text((1500, yT - 20), "LAN 2", font=font(30, True), fill=GREY); d.text((1500, yB - 20), "LAN 1", font=font(30, True), fill=GREY)
        host_box(d, 960, yT - 70, "B", PALE_RE, PINK)
        d.line([(960, yT - 48), (960, yT)], fill=(120, 135, 160), width=4)
        host_box(d, 960, yB + 70, "A", PALE_OR if step >= 1 else PALE_RE, ORANGE if step >= 1 else PINK)
        d.line([(960, yB), (960, yB + 48)], fill=(120, 135, 160), width=4)
        for x, nm in [(640, "Switch 1"), (1280, "Switch 2")]:
            sw_box(d, x, 580, nm, w=190, h=100, fill=PALE_PU, size=30)
            d.line([(x, 530), (x, yT)], fill=(120, 135, 160), width=5)
            d.line([(x, 630), (x, yB)], fill=(120, 135, 160), width=5)
            d.text((x + 14, 440), "port 2", font=font(26, True), fill=ORANGE)
            d.text((x + 14, 690), "port 1", font=font(26, True), fill=ORANGE)
        if step == 0:
            center_text(d, 960, 580, "two paths\nbetween\nthe LANs", 34, GREY)
        if step >= 1:
            arrow(d, (900, yB - 30), (700, yB - 30), ORANGE, 6, 20); arrow(d, (1020, yB - 30), (1230, yB - 30), ORANGE, 6, 20)
            d.text((1030, yB + 50), "A sends a frame", font=font(28, True), fill=ORANGE)
            for x in (640, 1280):
                d.rounded_rectangle([x + 105, 555, x + 335, 605], radius=8, fill=(20, 70, 55), outline=GREEN, width=2)
                center_text(d, x + 220, 580, "A is on port 1", 26, GREEN, True)
        if step >= 2:
            for x in (640, 1280):
                arrow(d, (x - 12, 520), (x - 12, yT + 20), ORANGE, 6, 18)
            center_text(d, 960, yT + 60, "both switches flood a copy onto LAN 2", 28, ORANGE, True)
        if step >= 3:
            for x, o in [(640, 1280), (1280, 640)]:
                arrow(d, (x + 36, yT + 20), (x + 36, 520), RED, 6, 18)
                d.rounded_rectangle([x + 105, 555, x + 335, 605], radius=8, fill=(73, 40, 52), outline=RED, width=2)
                center_text(d, x + 220, 580, "A is on port 2?!", 26, RED, True)
            box(d, (330, 900, 1590, 990), "Each switch hears the other's copy on port 2 and 'learns' A in the wrong place. It then forwards it again...", fill=PALE_RE, outline=RED, size=30)
    return p


LT = {  # loop-free tree, scaled from the slide
    "segs": {"V1": (130, 160, 130, 240), "V2": (228, 165, 228, 255), "V3": (387, 165, 387, 260), "V4": (485, 135, 485, 210),
             "V5": (485, 230, 485, 310), "M": (228, 270, 325, 270), "Bot": (213, 342, 312, 342)},
    "sw": {"X1": (178, 187), "X2": (275, 212), "X3": (248, 306), "X4": (435, 187), "X5": (435, 252)},
    "links": [("X1", "V1"), ("X1", "V2"), ("X2", "V2"), ("X2", "V3"), ("X2", "M"), ("X3", "M"), ("X3", "Bot"), ("X4", "V3"), ("X4", "V4"), ("X5", "V3"), ("X5", "V5")],
    "hosts": {"B": (85, 211, "V1"), "C": (540, 180, "V4"), "A": (235, 380, "Bot")},
}


def p_looptree(step):
    heard_by = [[], ["Bot"], ["Bot", "M"], ["Bot", "M", "V2", "V3"], ["Bot", "M", "V2", "V3", "V1", "V4", "V5"],
                ["Bot", "M", "V2", "V3", "V1", "V4", "V5"]]
    labels = [{}, {"X3": "A is down"}, {"X3": "A is down", "X2": "A is down"},
              {"X3": "A is down", "X2": "A is down", "X1": "A is to the right", "X4": "A is to the left", "X5": "A is to the left"}]
    labels += [labels[3], labels[3]]
    def p(d, im):
        T = lambda x, y: (110 + (x - 60) * 2.7, 215 + (y - 130) * 2.75)
        hb = heard_by[step]
        for l, (x0, y0, x1, y1) in LT["segs"].items():
            d.line([T(x0, y0), T(x1, y1)], fill=(ORANGE if l in hb else (100, 116, 139)), width=14)
        for a, b in LT["links"]:
            p0 = T(*LT["sw"][a]); s = LT["segs"][b]
            q = T((s[0] + s[2]) / 2, (s[1] + s[3]) / 2)
            if s[0] == s[2]: q = (q[0], min(max(p0[1], T(0, s[1])[1]), T(0, s[3])[1]))
            else: q = (min(max(p0[0], T(s[0], 0)[0]), T(s[2], 0)[0]), q[1])
            d.line([p0, q], fill=(130, 145, 170), width=4)
        for n, (x, y) in LT["sw"].items():
            c = T(x, y); circle(d, c, 26, fill=(10, 120, 100), outline=TEAL, width=3)
            if n in labels[step]:
                t = labels[step][n]
                tw = d.textlength(t, font=font(24, True))
                d.rounded_rectangle([c[0] - tw / 2 - 8, c[1] - 66, c[0] + tw / 2 + 8, c[1] - 36], radius=6, fill=BG)
                d.text((c[0] - tw / 2, c[1] - 66), t, font=font(24, True), fill=GREEN)
        for h, (x, y, s) in LT["hosts"].items():
            c = T(x, y)
            got = (step == 5 and h in ("B", "C")) or (h == "A" and step >= 1)
            host_box(d, c[0], c[1], h, PALE_TE if h != "A" else PALE_OR, TEAL if h != "A" else ORANGE, w=60, h=44)
            if step == 5 and h in ("B", "C"):
                d.rounded_rectangle([c[0] - 36, c[1] - 30, c[0] + 36, c[1] + 30], radius=8, outline=GREEN, width=5)
        text_block(d, (1500, 330), "A message from A will mark A's location", 38, INK, True, maxw=380)
        steps_txt = ["", "A sends. The switch right above A learns: A is below me.", "The frame is forwarded up. The next switch learns: A is below me.",
                     "It spreads. The switches to the left and right learn which way A is.", "It is copied onto the far segments.", "It reaches the hosts. Every segment saw it exactly once."]
        if step: text_block(d, (1500, 560), steps_txt[step], 30, GREEN, maxw=380)
    return p


# ---------------- misc slides ----------------
def p_layers(d, im):
    rows = [("Layer 1  physical", "Hub", "repeats bits out of every port", "one big collision domain"),
            ("Layer 2  link", "Switch", "reads MAC addresses, keeps a table", "every port its own collision domain"),
            ("Layer 3  network", "Router", "reads IP addresses, routes between networks", "separates broadcast domains")]
    d.text((100, 200), "Layer", font=font(34, True), fill=PURPLE); d.text((620, 200), "Device", font=font(34, True), fill=PURPLE); d.text((1010, 200), "What it does", font=font(34, True), fill=PURPLE)
    y = 270
    for r, col in zip(rows, (ORANGE, PURPLE, CYAN)):
        box(d, (80, y, 1840, y + 190), "", fill=CARD, outline=col)
        d.text((110, y + 30), r[0], font=font(36, True), fill=col)
        d.text((620, y + 30), r[1], font=font(44, True), fill=INK)
        d.text((1010, y + 30), r[2], font=font(32), fill=INK)
        d.text((1010, y + 100), r[3], font=font(32, True), fill=GREY)
        y += 220


def p_domains(d, im):
    box(d, (100, 190, 940, 540), "", fill=PALE_PU, outline=PURPLE)
    d.text((140, 215), "Broadcast domain", font=font(46, True), fill=PURPLE)
    text_block(d, (140, 290), "All the machines that receive each other's Layer 2 broadcast frames (destination: everyone).", 34, INK, maxw=760)
    box(d, (980, 190, 1820, 540), "", fill=PALE_OR, outline=ORANGE)
    d.text((1020, 215), "Collision domain", font=font(46, True), fill=ORANGE)
    text_block(d, (1020, 290), "All the machines whose transmissions can interfere with each other on the shared wire.", 34, INK, maxw=760)
    text_block(d, (100, 600), "Hub: the whole hub is one collision domain.", 40, INK, True, maxw=1700)
    text_block(d, (100, 670), "Switch: every link is its own collision domain. In the lecture's drawings each thick bar (LAN segment) is called a broadcast domain, and the switches interconnect them into one bigger LAN.", 38, INK, maxw=1700)
    text_block(d, (100, 830), "But a broadcast frame is still flooded by the switches to every segment. Only a ROUTER stops it.", 38, ORANGE, True, maxw=1700)


def p_code(hl):
    lines = [("When a frame is received:", 0),
             ("1. record the link associated with the sending host", 1),
             ("2. index the switch table using the MAC destination address", 2),
             ("3. if an entry is found for the destination then {", 3),
             ("      if destination is on the segment the frame came from then { drop the frame }", 4),
             ("      else { forward the frame on the interface indicated }", 5),
             ("   }", 6),
             ("   else flood        // forward on all interfaces except the one it arrived on", 7)]
    def p(d, im):
        y = 250
        box(d, (80, 220, 1840, 810), "", fill=(22, 30, 46), outline=(51, 65, 85))
        for t, k in lines:
            on = k in hl
            f = font(38, on)
            if on:
                d.rounded_rectangle([100, y - 4, 1820, y + 58], radius=8, fill=(45, 38, 78))
            d.text((120, y), t, font=f, fill=(INK if on else GREY))
            y += 68
        if 7 in hl:
            box(d, (120, 840, 1800, 950), "Flood = send a copy out of every interface EXCEPT the one the frame came in on.", fill=PALE_OR, outline=ORANGE, size=34)
        if 1 in hl:
            box(d, (120, 840, 1800, 950), "Learning uses the SOURCE address. Forwarding looks up the DESTINATION address.", fill=PALE_TE, outline=TEAL, size=34)
    return p


# ---------------- exam trace scenes ----------------
def p_trace(i, leg, stage=1, caption=None):
    t = TRACE[i]; lg = t['legs'][leg]
    def p(d, im):
        heard = lg['heard'] if stage >= 1 else []
        draw_net(d, active=STP['active'], heard=heard, src=lg['src'], dst=lg['dst'])
        if stage >= 1:
            tables_panel(d, lg['tables'], lg['new'])
        else:
            prev = TRACE[i - 1]['legs'][-1]['tables'] if i > 0 else {s: {} for s in EXAM_SW}
            if leg == 1: prev = t['legs'][0]['tables']
            tables_panel(d, prev, [], title="Switch tables BEFORE this frame")
        label = f"Frame: source MAC {lg['src']}, destination MAC {lg['dst']}"
        d.text((40, 715), label, font=font(34, True), fill=INK)
        d.text((40, 760), "Orange = sender. Blue = destination. Green bars = LANs that hear the frame.", font=font(25), fill=GREY)
        if stage >= 1:
            ans = ", ".join(heard)
            box(d, (40, 805, 1240, 880), "", fill=(20, 70, 55), outline=GREEN)
            d.text((64, 824), "Heard on: " + ans, font=font(36, True), fill=GREEN)
        if caption:
            text_block(d, (40, 895), caption, 27, INK, maxw=1230, spacing=1.2)
        # legend of dashed ports
        d.text((1300, 715), "Solid blue = active ports of the tree.", font=font(25), fill=(125, 211, 252))
        d.text((1300, 750), "Dashed grey = blocked ports.", font=font(25), fill=GREY)
        d.text((1300, 785), "Greyed switches forward nothing.", font=font(25), fill=GREY)
    return p


def p_net_plain(roles=False, cut=False, caption=None, heard=(), hl=None):
    def p(d, im):
        draw_net(d, active=(STP['active'] if roles else None), heard=heard, cut=cut, hl_sw=hl)
        if caption: text_block(d, (40, 740), caption, 32, INK, maxw=1700)
    return p


def p_method(d, im):
    steps = [("0", "Know the tree", "Which ports are active? Blocked ports never forward. A switch with no active port forwards nothing.", PURPLE),
             ("1", "Pick the frame's destination MAC", "Same side of R0: the host's own MAC. Other side (or outside): R0's MAC, then R0 sends a NEW frame on its other side.", CYAN),
             ("2", "At every switch that hears it", "LEARN the source on this LAN. Destination known on another LAN: send only there. Known on this LAN: drop. Unknown: flood.", ORANGE),
             ("3", "Keep a notebook", "Write down what each switch learned. Later messages meet the tables left by the earlier ones.", GREEN),
             ("4", "Write the answer", "List the LANs that carried the frame, in the order given. Do not forget the LAN where the sender sits.", PINK)]
    y = 215
    for n, t, s, c in steps:
        box(d, (80, y, 1840, y + 140), "", fill=CARD, outline=c)
        circle(d, (150, y + 70), 38, fill=BG, outline=c, width=4, text=n, size=40)
        d.text((220, y + 8), t, font=font(36, True), fill=c)
        text_block(d, (220, y + 56), s, 28, INK, maxw=1560, spacing=1.2)
        y += 152


# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is lecture three, LANs, and this is video six: switches and self-learning. "
      "Here is a question for you. A switch is a box with lots of sockets, and you never configure it. "
      "So how does it know which cable leads to which computer?", chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: the link layer, layer two. Machines in the same LAN talk using MAC addresses",
        "Last video: how machines share ONE wire without talking over each other",
        "This video: how a SWITCH connects many LANs together, and learns by itself",
        "Next video: what goes wrong when the switches form a loop, and the protocol that fixes it",
        "Running story: your laptop's web request passes through the switches of your network"]),
      "Where are we? We are at the link layer, layer two, where machines in the same local network talk using MAC addresses. "
      "In the last video, you saw how machines share one wire without talking over each other. In this video, we connect many such networks using a switch, and we see how a switch learns by itself where everyone is. "
      "In the next video, we'll see what goes wrong when switches are connected in a loop, and the protocol that fixes it. "
      "And in our running story, the web request from your laptop passes through exactly these switches."),
]

# ---- What you need first
SCENES += [
    S(bullets("What you need first (1): addresses and frames", [
        "A MAC address identifies a network card on the local network. Every card has one",
        "  In the exams you will see names like H1: the question says 'the MAC address of H1 is H1'",
        "A frame is a packet at the link layer: it carries a source MAC and a destination MAC",
        "A broadcast frame is addressed to everyone in the LAN",
        "Ethernet is the common link layer technology; an Ethernet LAN can be a shared wire (a 'bus') or switched"]),
      "Before we start, let's recap four ideas. First, a MAC address identifies a network card on the local network. Every card has one. "
      "In the exams, you won't see long hexadecimal numbers. You'll see names, and the question says the MAC address of H one is simply H one. "
      "Second, a frame is a packet at the link layer. It carries a source MAC address and a destination MAC address. "
      "Third, a broadcast frame is addressed to everyone in the LAN. And Ethernet is the common technology. An Ethernet LAN can be a shared wire, which the exams draw as a thick bar and call a bus, or it can be switched.",
      chapter="What you need first"),
    S(custom("What you need first (2): two kinds of domain", p_domains),
      "Second recap. Two words that sound alike but mean different things. A collision domain is the set of machines whose transmissions can interfere with each other on the shared wire. "
      "A broadcast domain is the set of machines that receive each other's broadcast frames. "
      "With a hub, the whole hub is one collision domain. With a switch, every link becomes its own collision domain. In the lecture's drawings, each thick bar, each LAN segment, is called a broadcast domain, and the switches interconnect them into one bigger LAN. "
      "But a broadcast frame is still flooded by the switches to every segment. Only a router stops it. Remember this, because it will matter in the exam."),
    S(custom("What you need first (3): hub, switch, router", p_layers),
      "Third recap. Network boxes are classified by the layer they work at. A hub works at layer one. It does not look at addresses at all. Whatever bits come in on one port are repeated on all the other ports, so everyone shares one wire and collisions are possible. "
      "A switch works at layer two. It reads the MAC addresses in frames, and it keeps some state, a table, so it can send frames in a smarter way. "
      "A router works at layer three. It reads IP addresses and moves data between different networks. That's video eight. Today the star is the switch."),
]

# ---- Switch vs hub
SCENES += [
    S(bullets("Analogy: shouting room versus post office", [
        "Hub = a room where everyone shares one loudspeaker: whatever one person says, everybody hears; two people at once is chaos",
        "Switch = a clerk at a desk with a list: 'Dana sits at door 4'. A message for Dana goes to door 4 only",
        "Two pairs of people can talk at the same time, in different corridors, without disturbing each other",
        "And the clerk writes the list by himself, from the return address on every envelope that arrives"]),
      "Here is an everyday picture. A hub is a room where everybody shares one loudspeaker. Whatever one person says, everybody hears, and if two people speak at once, it's chaos. "
      "A switch is like a clerk at a desk with a list: Dana sits at door four. A message for Dana goes to door four only. So two different pairs of people can talk at the same time, in different corridors. "
      "And the really clever part: the clerk writes his own list, using the return address on every envelope that arrives. That's self-learning, and we'll get there in a minute.",
      chapter="Switches versus hubs"),
    S(bullets("Slide 3: what a switch is", [
        "A link-layer (layer 2) device that 'breaks' domains: precisely, it separates COLLISION domains and joins LAN segments",
        "It STORES and FORWARDS Ethernet frames",
        "It examines the MAC address in an incoming frame and selectively forwards it to one or more outgoing links",
        "  When it forwards onto a shared segment, it uses CSMA/CD to access that segment",
        "Switches are 'transparent': hosts do not know the switches are there",
        "Switches are 'plug-and-play, self-learning': no configuration needed"]),
      "Here is the lecture's definition. A switch is a link-layer device. It stores and forwards Ethernet frames. It reads the destination MAC address of each incoming frame and selectively forwards it to one or more outgoing links. "
      "When it forwards a frame onto a segment that is a shared wire, it uses CSMA/CD, the access method from the last video, to get its turn. "
      "Two more properties. A switch is transparent: the hosts are unaware that switches exist. A host just puts the destination MAC address in a frame, and the frame arrives. "
      "And a switch is plug-and-play and self-learning. You plug in the cables and it works, with no configuration."),
    S(bullets("A note on the word 'breaks'", [
        "Slide 3 says a switch 'breaks' broadcast domains. The wording is loose",
        "A switch separates COLLISION domains: every link gets its own",
        "It joins LAN segments (the lecture's 'domains') into one bigger LAN",
        "A broadcast frame is FLOODED through the switch to every segment",
        "Only a ROUTER stops a broadcast"]),
      "One note on the slide's first line, which says a switch breaks broadcast domains. That wording is loose, so here is the precise version. A switch separates collision domains: every link gets its own. "
      "It joins LAN segments, which the lecture calls domains, into one bigger LAN. A broadcast frame is still flooded through the switch to every segment. Only a router stops a broadcast."),
    S(custom("A hub versus a switch", p_hub_vs_switch(0)),
      "Let's compare a hub and a switch with the same six computers. Here are A, B and C, and A prime, B prime and C prime. On the left they hang off a hub. On the right they hang off a switch."),
    S(custom("A hub versus a switch", p_hub_vs_switch(1)),
      "Suppose A sends to A prime, and at the same moment B prime sends to B. With a hub, there is one shared wire. The two frames overlap, and we get a collision. Both senders must stop and try again later."),
    S(custom("A hub versus a switch", p_hub_vs_switch(2)),
      "With a switch, both frames go through at the same time. A's frame travels to A prime on its own link, and B prime's frame travels to B on a different one. Nothing collides. This is exactly what the lecture means by multiple simultaneous transmissions."),
    S(custom("A hub versus a switch", p_hub_vs_switch(3)),
      "So, with a hub, everyone is in one collision domain. With a switch, every link is its own collision domain."),
    S(custom("Slide 4: switch with six interfaces", p_six(0)),
      "Here is the lecture's picture. One switch with six interfaces, numbered one to six. Six computers are attached, one on each interface: A on interface one, B on two, C on three, A prime on four, B prime on five, and C prime on six. "
      "Keep this picture in mind. We'll use it for the whole self-learning story."),
    S(custom("Slide 4: simultaneous transmissions", p_six(1)),
      "A to A prime and B prime to B can transmit simultaneously, without collisions. That is not possible with a dumb hub."),
    S(custom("Why there are no collisions", p_six(2)),
      "Why? First, hosts have dedicated, direct connections to the switch. Nobody shares their cable with anybody else."),
    S(custom("Why there are no collisions", p_six(3)),
      "Second, the switch buffers frames. If two frames want to leave through the same interface at the same moment, one waits in memory while the other goes."),
    S(custom("Why there are no collisions", p_six(4)),
      "Third, the Ethernet protocol is still used on each link, but no collisions occur, because the links are full duplex. A full duplex link carries data in both directions at the same time, one wire for each direction. So a host and the switch never fight over the cable."),
    S(custom("Why there are no collisions", p_six(5)),
      "And so each link is its own collision domain. A collision domain with only two machines, which can send in both directions at once, can't have a collision."),
]
SCENES += pause_question(
    "A hub is replaced by a switch, with the same 6 computers. What changes?",
    ["Nothing, a switch is just a faster hub", "Each link is its own collision domain: two transfers at once",
     "Broadcast frames reach only one computer", "The computers need new MAC addresses"], 1,
    "A switch reads MAC addresses and uses separate links, so several conversations can run at once. Broadcast frames still reach everyone.",
    "Quick check. A hub is replaced by a switch, with the same six computers. What changes? A: nothing. B: each link becomes its own collision domain, so two conversations can run at once. C: broadcast frames now reach only one computer. Or D: the computers need new MAC addresses.",
    "The answer is B. A switch reads the MAC addresses and gives every host its own link, so several conversations can run at once. A is wrong, a switch is much smarter. C is wrong, because a broadcast frame still goes everywhere. And D is wrong, because switches are transparent: the hosts don't even know they are there.")

# ---- Self learning
SCENES += [
    S(bullets("Analogy: the reception desk that learns", [
        "A visitor arrives through door 1 and says 'I am Dana'. The clerk writes: Dana = door 1",
        "Later someone asks for Dana. The clerk looks up the list: door 1",
        "If the name is not on the list yet, the clerk sends the message out of every other door and waits for Dana to answer",
        "Dana's answer teaches the clerk where she is"]),
      "Think of a reception desk with six doors. A visitor arrives through door one and says: I am Dana. The clerk writes down: Dana equals door one. "
      "Later, someone asks for Dana. The clerk looks at the list and sends the message straight to door one. "
      "If a name isn't on the list yet, the clerk sends the message out of every other door and waits. When Dana answers, the clerk learns where she is. "
      "That's the whole algorithm. Now let's do it properly.", chapter="The switch table and self-learning"),
    S(custom("Slide 5: the switch table", p_table_slide(0)),
      "Here is the same switch with six interfaces. The question on the slide: how does the switch know that A prime is reachable via interface four and B prime via interface five?"),
    S(custom("Slide 5: the switch table", p_table_slide(1)),
      "The answer: each switch has a switch table. Each entry has three fields: the MAC address of a host, the interface through which to reach that host, and a time stamp. The time stamp is used to forget old entries, we'll come back to that."),
    S(custom("Slide 5: the switch table", p_table_slide(2)),
      "The next question: how are entries created and maintained in the switch table? Surely a human does not type them. And indeed, the switch learns them by itself."),
    S(custom("Slide 6: self-learning", p_single(1, "The switch learns the location of the SENDER: the incoming interface.")),
      "This is self-learning. When a frame is received, the switch learns the location of the sender: the LAN segment the frame came in from. It records the sender and interface pair in its switch table. "
      "Here, A sends a frame to A prime, so the frame arrives on interface one. The switch writes: A is on interface one, with a time to live of sixty. "
      "That time to live is a timer. When it runs out, the entry is forgotten. The slide doesn't give units, so just think of it as a countdown, which is refreshed every time a frame from A arrives."),
    S(custom("Slide 7: filtering and forwarding", p_code({0})),
      "Now the full algorithm, from slide seven. It's pseudo-code, and you should know it by heart. When a frame is received, the switch does three things.", exam="Used in EVERY exam: Question 1, UDP message items"),
    S(custom("Slide 7: filtering and forwarding", p_code({1})),
      "Step one: record the link associated with the sending host. That is the learning step, and note that it uses the source address of the frame. "
      "Important for the exam: learning always uses the source address, and forwarding always uses the destination address. Mixing those up is the root of many mistakes.", exam="Learn from SOURCE, forward by DESTINATION"),
    S(custom("Slide 7: filtering and forwarding", p_code({2, 3})),
      "Step two: index the switch table using the destination address. Step three: if an entry is found for the destination, there are two cases."),
    S(custom("Slide 7: filtering and forwarding", p_code({4, 5})),
      "If the destination is on the segment from which the frame arrived, drop the frame. Nobody else needs it, because the destination already heard it on that segment. "
      "Otherwise, forward the frame on the interface indicated by the table, and only that one."),
    S(custom("Slide 7: filtering and forwarding", p_code({6, 7})),
      "And if no entry is found for the destination, flood. Flooding means: forward on all interfaces except the one on which the frame arrived. "
      "Flooding looks wasteful, but it's safe: the destination is somewhere out there, and it will get the frame. And when it answers, the switch learns where it is."),
]
SCENES += [
    S(custom("Slide 8: self-learning and forwarding, step by step", p_single(0, "The table starts empty.")),
      "Now let's run the algorithm on the lecture's example. The switch is plugged in and its table is empty. "
      "A small warning about slide eight: its picture still carries the caption 'initially empty', which is a leftover from the previous slide. The table it shows is the table after the two frames, not before. We'll build it step by step, so you won't be confused."),
    S(custom("Frame 1: A sends to A'", p_single(1, "Learn A on 1. A' is unknown, so flood to 2, 3, 4, 5, 6.")),
      "Frame one: A sends to A prime. The frame arrives on interface one. Step one, learn: A is on interface one. Step two, look up A prime. There's no entry. So, step three, flood: the switch sends a copy out of interfaces two, three, four, five and six, everything except one. "
      "Every host gets a copy, but only A prime accepts it, because the frame is addressed to A prime. The others ignore it."),
    S(custom("Frame 2: A' answers", p_single(2, "Learn A' on 4. A is known on 1, so send ONLY to 1.")),
      "Frame two: A prime replies to A. It arrives on interface four. Learn: A prime is on four. Now look up the destination, A. There is an entry: A is on interface one. That is not the interface the frame arrived on, so the switch sends the frame only out of interface one. "
      "This is selective send. B, C and the others never see this frame. The table now has two entries, which is exactly the table on slide eight."),
    S(custom("Frame 3: B sends to A'", p_single(3, "Learn B on 2. A' is known on 4, so send ONLY to 4. No flooding any more.")),
      "Let's continue a bit, with numbers of our own. Frame three: B sends to A prime. It arrives on interface two, so learn B on two. A prime is already known on four, so the frame goes only out of interface four. No flooding this time, because the switch already knows where A prime is."),
    S(custom("Frame 4: C' sends to B", p_single(4, "Learn C' on 6. B is known on 2, so send ONLY to 2.")),
      "Frame four: C prime sends to B. Learn C prime on six. B is known on two, so send only out of two. Notice the pattern: every frame teaches the switch about its sender, and every frame is delivered using what the switch already knows about its destination. After a short while, almost nothing needs to be flooded."),
    S(bullets("Special case: the destination is behind the same interface", [
        "Imagine interface 1 does not lead to a single host but to a shared segment, with A and A2 on it",
        "A sends a frame to A2. It arrives on interface 1. The table says A2 is on interface 1",
        "The frame arrived from that very segment, so A2 has already heard it",
        "Rule: drop the frame. Sending it back would only create duplicates",
        "Aging: if a host moves, its old entry stays wrong until the TTL runs out or the host sends a frame from its new place"]),
      "One more case, which is the DROP branch in the pseudo-code. Imagine that interface one does not lead to a single host, but to a shared segment, a bus, with two hosts on it, A and A two. "
      "When A sends to A two, the frame arrives on interface one, and the table says A two is also on interface one. The frame came from that very segment, so A two has already heard it. The switch drops the frame. "
      "You'll see exactly this in the exam trace later. And a note on aging: if a host moves, the old entry stays wrong until its timer runs out or the host sends a frame from its new place."),
]
SCENES += pause_question(
    "A switch table holds: A on port 1, B on port 2. A frame from C arrives on port 3, destined to D. What does the switch do?",
    ["Drops the frame", "Sends it only to port 1", "Learns C on port 3, then floods on every port except 3", "Waits until D announces itself"], 2,
    "D is not in the table, so flood on all ports except the one the frame came in on. C is learned on port 3 anyway.",
    "Your turn. A switch table holds: A on port one, B on port two. A frame from C arrives on port three, destined to D. What does the switch do? A: drop it. B: send it only to port one. C: learn C on port three, then flood out of every port except three. Or D: wait until D announces itself.",
    "The answer is C. Step one is always to learn the source, so C goes into the table on port three. Then it looks up D. D is not in the table, so the switch floods on every port except three. It never waits.")

# ---- Multiple switches
SCENES += [
    S(custom("Slide 9: interconnecting switches", p_tree4(0)),
      "Switches can be connected together. Here are four of them in a tree. S four is at the top. Below it are S one, S two and S three. "
      "S one has hosts A, B and C. S two has hosts D, E and F. S three has hosts G, H and I. The red numbers are the port numbers of each switch. "
      "The slide asks: sending from A to I, how does S one know to forward the frame via S four, and how does S four know to send it via S three? "
      "The slide's wording mentions G, but the example is about I, so we'll use I. The answer on the slide: self-learning, and it works exactly the same as in the single-switch case!",
      chapter="Many switches"),
    S(custom("Slide 10: A sends to I", p_tree4(1, "S1 receives the frame on port 4: learns A on 4. I is unknown: flood on ports 3, 2 and 1.")),
      "Slide ten leaves this as an exercise, so let's do it. All the switch tables start empty. A sends a frame to I. It reaches S one on port four. S one learns: A is on port four. I is unknown, so S one floods the frame on its other ports: three, two, and one. B and C get a copy, and so does S four."),
    S(custom("Slide 10: the flood spreads", p_tree4(2, "S4 learns A on 3 and floods to 2 and 1. S2 and S3 learn A on port 1 (their uplink) and flood to their hosts.")),
      "The frame arrives at S four on port three. S four learns: A is on port three. It doesn't know I, so it floods on ports two and one. S two and S three both receive it on their port one, their uplink. "
      "Both learn: A is on port one. And both flood to all their hosts. Only I accepts the frame, but now four switches know where A is."),
    S(custom("Slide 10: I replies", p_tree4(3, "S3 learns I on port 2. A is known on port 1, so it sends the reply ONLY up port 1.")),
      "Now I replies to A. The reply enters S three on port two. S three learns: I is on port two. It looks up A, and A is on port one, so S three forwards only on port one, up to S four."),
    S(custom("Slide 10: the reply goes straight to A", p_tree4(4, "S4 learns I on 1, sends only on 3. S1 learns I on 1, sends only on 4. S2 never sees the reply.")),
      "S four receives it on port one and learns: I is on port one. A is known on port three, so S four sends it only out of port three, to S one. "
      "S one learns: I is on port one, its uplink. A is on port four, so it delivers to A. Look at S two: it never saw the reply at all, and its table still says only A. "
      "So the final tables: S one knows A and I. S three knows A and I. S four knows A and I. S two knows only A."),
    S(custom("Slide 11: an institutional network", p_inst),
      "Slide eleven shows what this looks like in real life: an institution's network. A central switch connects a mail server, a web server, and a router that leads to the external network. "
      "The central switch also connects to three other switches, each with three hosts. It's a tree of switches. Every switch is plug-and-play and learns by itself, so nobody has to configure thousands of tables."),
]
SCENES += pause_question(
    "In the four-switch tree, A sent to I and I replied (tables were empty before). Which switch table never learned I?",
    ["S1", "S2", "S3", "S4"], 1,
    "S2 saw A's flooded frame but never saw the reply, which went only S3, S4, S1. So S2 never learned I.",
    "Check yourself on the four-switch tree. A sent to I and I replied. The tables were empty before. Which switch never learned I? A: S one. B: S two. C: S three. D: S four.",
    "The answer is B, S two. S two saw A's flooded frame, so it learned A. But it was not on the path of the reply, which went from S three to S four to S one. So S two never saw I as a sender, and never learned I.")

# ---- Loops
SCENES += [
    S(bullets("Why would anyone build a loop?", [
        "Redundancy! If one link or switch breaks, another path still works",
        "So real networks often have extra cables, which creates cycles in the switch topology",
        "Self-learning was designed for TREES. What happens on a cycle?"]),
      "So far our switches formed a tree. But real network designers want redundancy: if one cable or switch breaks, another path should still work. "
      "That means extra cables, and extra cables create cycles, which we call loops. And the self-learning we just saw was designed for a tree. So what happens when there's a loop?",
      chapter="The problem: loops"),
    S(custom("Slide 12: what happens with loops?", p_loop(0)),
      "Here is the lecture's example. Two switches are connected to each other by two LAN segments, so there are two paths between them. Host B is on the top segment, and host A is on the bottom segment. Each switch has port one on the bottom segment and port two on the top segment. The slide's title: unstable switch table!"),
    S(custom("Slide 12: A sends a frame", p_loop(1)),
      "Now A sends a frame. It travels along the bottom segment, and both switches hear it on port one. Both learn: A is on port one. So far, correct."),
    S(custom("Slide 12: both switches flood", p_loop(2)),
      "The destination is unknown, so both switches flood. Each puts a copy of the frame onto the top segment. So there are now two copies of A's frame. Duplication is the first problem."),
    S(custom("Slide 12: incorrect learning", p_loop(3)),
      "And here is the second problem. Switch one now hears switch two's copy on port two, and thinks: A is on port two! It overwrites its table. Switch two does the same. "
      "They then flood the frames again, back onto the bottom segment, and it goes around and around. The entry for A flips between port one and port two, which is why the slide says the switch table is unstable. "
      "Ethernet frames carry no hop counter, so copies can circulate forever and multiply. A broadcast storm can bring down a whole network."),
    S(bullets("Loops: the three problems", [
        "Frame duplication: one frame becomes many copies",
        "Frames can circulate forever, using up the bandwidth of the links",
        "Switch tables become wrong and unstable: the same address is learned on different ports again and again",
        "Fix, as we'll see: keep the cables, but do not use all of them at once"]),
      "So loops cause three problems. Frames are duplicated. Frames can circulate forever, eating up the bandwidth. And the switch tables become wrong and unstable. "
      "The fix, which is the topic of the next video, is to keep all the cables for redundancy, but to use only a loop-free subset of them at any moment."),
    S(custom("Slides 13-18: loop-free tree", p_looptree(0)),
      "Now let's see why a loop-free structure works. Slides thirteen to eighteen are one animation. The thick black bars are LAN segments, the broadcast domains. The green circles are switches, each joining two or three segments. A, B and C are hosts. There are no cycles: it's a tree. "
      "The caption says: a message from A will mark A's location."),
    S(custom("Slide 14: A sends", p_looptree(1)),
      "A sends a message on its own segment. The switch right above A hears it, and learns: A is below me."),
    S(custom("Slide 15: forwarded up", p_looptree(2)),
      "The switch forwards the frame up onto the next segment. The switch above that hears it, and also learns: A is below me."),
    S(custom("Slide 16: spreading", p_looptree(3)),
      "The frame spreads to more segments. The switch on the left learns that A is to its right. The two switches on the right learn that A is to their left. Every switch is now learning the correct direction of A."),
    S(custom("Slide 17: far segments", p_looptree(4)),
      "The frame is copied onto the far segments, including B's segment on the left, and C's segment on the right."),
    S(custom("Slide 18: arrival", p_looptree(5)),
      "And the frame reaches the hosts: C and B receive it. In a tree, every switch learns the correct direction of A, and every segment sees the frame exactly once. There are no loops, so no duplicates and no unstable tables. "
      "That is why the next video's goal is to build a tree on top of any network."),
]

# ---- Exam
SCENES += [
    S(slide_image(EX25A, 2, "Every exam: Question 1 draws a network like this. Thick bars are Ethernet LANs, squares are switches, R0 is a router.", "Exam setting: Question 1", crop=(0.03, 0.125, 0.97, 0.45)),
      "Now the most important part of this video for the exam. Every exam in this course has a Question 1 built on a big network figure like this one. It has thick bars, which are Ethernet LANs, labeled with letters. Squares are switches. Diamonds are hosts. And R zero is a router. "
      "This one is from the 2025 Moed A exam. Question 1 always asks you, first, how many spanning trees form, which is the next video. And then it asks a six-item question: for each of six UDP messages, on which LANs is the message heard?",
      chapter="Exam: which LANs hear the message?", exam="Question 1 of EVERY exam: 6 items", pause=1.0),
    S(bullets("The conventions the question gives you", [
        "Switch, ARP and DNS tables are infinite-TTL: no entry is ever forgotten",
        "Before the first message: ARP tables are FULL, and the switch tables are EMPTY",
        "Every host knows the IP address of the host it sends to, and the MAC address of its own router",
        "The messages are sent IN THE ORDER GIVEN: earlier messages teach the switches",
        "The MAC address of a host is simply its name: the MAC of H1 is H1",
        "Use the spanning trees from item 1: only their ports forward (we compute these in video 7)"]),
      "Let's read the conventions of the question. All the table entries live forever. Before the first message, the ARP tables are full and the switch tables are empty. Every host knows the IP address of its destination, and the MAC address of its own router. "
      "So no ARP requests are needed in this item, and we only watch the switches. The messages are sent in the order given, so earlier messages teach the switches. And the MAC address of a host is its name. "
      "Finally, you must use the spanning trees from item one, because a switch forwards only on its tree ports. In this video, we take the trees as given. Next video, you'll learn how to compute them."),
    S(custom("The method in five steps", p_method),
      "Here is the method, the one you'll use in the exam. Step zero: know the tree. Which ports are active? Step one: decide the destination MAC. If the destination host is on the same side of the router, it's the host's own MAC. If it's on the other side of the router, the sender doesn't know the destination's MAC. It addresses the frame to its router, R zero, and R zero will send a new frame on its other side. "
      "Step two: at every switch that hears the frame, learn the source, then forward by the destination: known elsewhere, send only there; known on this LAN, drop; unknown, flood. "
      "Step three: keep a notebook of what each switch learned. Step four: write the LANs that carried the frame.", exam="The method for Question 1, the 6-message item"),
    S(custom("Step 0: the tree of this network", p_net_plain(True, caption="R0 is a router: STP stays on each side of it. Active ports are solid. Switches S4, S5, S6 and S9 have no active port at all, so they forward nothing.")),
      "Step zero for our example network. Here's the tree from video seven, drawn on the network. The router R zero splits the network into two sides, and STP runs separately on each side. On the left side, S one is the root. On the right side, S seven is the root. "
      "Solid lines are active ports. Dashed grey lines are blocked ports. Notice that S four, S five, S six and S nine are greyed out: they have no active port at all, so they forward nothing. Take that on trust for now; video seven explains why."),
    S(custom("Message (a): H2 sends to H3", p_trace(0, 0, 0, "H2 is on LAN G, H3 is on LAN B. Both on the left of R0, so the frame is addressed to H3 itself. All tables are empty.")),
      "Message a: H two sends to H three. H two is on LAN G and H three is on LAN B. Both are on the left of R zero, so the destination MAC is H three itself. All switch tables are empty. Let's trace it."),
    S(custom("Message (a): H2 to H3", p_trace(0, 0, 1, "S1 learns H2 on G and floods. S3 learns H2 on F and floods. S2 learns H2 on B and floods.")),
      "The frame appears on LAN G. Which switches are active on G? Only S one. S six is blocked. S one learns H two on G. It doesn't know H three, so it floods to its other active LANs: F and A. "
      "On F, S three hears it. It learns H two on F and floods to E and B. On B, S two hears it. It learns H two on B, and floods to D and C. "
      "So the frame was heard on every LAN of the left tree: A, B, C, D, E, F and G. That matches the official solution. And look at the panel: three switches learned H two."),
    S(custom("Message (b): H5 sends to H2", p_trace(1, 0, 0, "H5 is on K (right side). H2 is on the left. So the frame is addressed to R0, which sits on LAN H.")),
      "Message b: H five sends to H two. H five is on LAN K, on the right of the router. H two is on the left. So H five does not use H two's MAC. It sends the frame to its router: the destination MAC is R zero. R zero is attached to LAN H on this side. This is the first leg."),
    S(custom("Message (b), first leg: H5 to R0", p_trace(1, 0, 1, "S7 floods (R0 unknown): L, M. S8 floods to H. S11 floods to I. S10 floods to J. S9 is blocked.")),
      "On the right tree, S seven is active on K, and it floods, since R zero is unknown. It sends to L and M. S eight on L floods to H. S eleven on M floods to I. And S ten, which is also on K, floods to J. S nine is blocked. "
      "So leg one was heard on K, L, M, H, I and J. R zero receives it on H. R zero now builds a new frame and sends it onto its other side."),
    S(custom("Message (b), second leg: R0 to H2", p_trace(1, 1, 1, "New frame from R0 on LAN A. S1 already learned H2 on G (message a)! So S1 sends it ONLY to G.", ), ),
      "The second leg. R zero sends a new frame, source R zero, destination H two, onto LAN A. Now, who is active on A? Only S one. And here is the crucial point: S one has already learned H two, on LAN G, from message a. So it does not flood. It sends the frame only to G. "
      "S three, S two and the rest never see it. The answer to message b is A and G on the left, together with K, L, M, H, I and J on the right. That is exactly the official solution, which says H, I, J, K, L, M, A, G.", exam="Common mistake: forgetting what a switch already learned"),
    S(bullets_low("The classic mistake", [
        "A student flooded the second leg to F, E, B... as if S1 were empty",
        "But S1 had learned H2 on LAN G from message (a)",
        "On the graded sheets, one point was lost for exactly this kind of error: 'S3 did not learn H2, so it must flood to B'",
        "Cure: after EVERY message, update the notebook. Before EVERY switch decision, look at the notebook"]),
      "Let me stress this. This is the most common way to lose points in this item. A student floods the second leg to F, E and B, as if S one were empty. But S one had learned H two from message a. "
      "On a graded exam sheet I found a comment, translated: the switch three did not learn H two, so it must flood to B. One of the six sets was wrong because the student forgot a switch's learning state. "
      "The cure is mechanical. After every message, update your notebook. Before every switch decision, look at the notebook."),
    S(custom("Message (c): H3 sends to H2", p_trace(2, 0, 1, "H3 on B. S3 knows H2 on F: forward to F only. S2 knows H2 on B: same LAN, DROP. S1 knows H2 on G: forward to G only.")),
      "Message c: H three sends to H two. Both are on the left. The frame appears on LAN B, where S three and S two are active. "
      "S three learns H three on B. It knows H two is on F, from message a, so it forwards only to F. S two also hears it. It learned H two on B earlier, and the frame arrived on B too. Same LAN, so it drops. It doesn't flood to D and C. "
      "On F, S one hears it, learns H three on F, knows H two is on G, and forwards only to G. The answer: B, F, G. That matches the official solution."),
    S(custom("Message (d): H1 sends to H4", p_trace(3, 0, 1, "H1 on D, H4 on the right: destination MAC is R0. S2 does not know R0: flood. S3 does not: flood. S1 knows R0 is on A.")),
      "Message d: H one sends to H four. H one is on LAN D and H four is on the right of R zero, so this is addressed to R zero again. S two is active on D. S two has never seen R zero as a sender, so it floods to C and B. "
      "On B, S three hears it. It also doesn't know R zero, so it floods to E and F. On F, S one knows R zero is on A, learned from message b, so it sends only to A. "
      "So the left leg: D, C, B, E, F and A. R zero receives it on A."),
    S(custom("Message (d), second leg: R0 to H4", p_trace(3, 1, 1, "R0 sends on LAN H. S8 floods to L (S9 and S11 are blocked on H). S7 floods to K and M. S10 floods to J. S11 floods to I.")),
      "Second leg: R zero sends to H four on LAN H. No right-hand switch knows H four yet, so they flood along the right tree. S eight is the only active switch on H. It floods to L. S seven, on L, floods to K and M. S ten floods to J, and S eleven floods to I. "
      "The right side hears it on H, L, K, M, J and I. The official answer for message d is therefore all the left LANs except G, plus H to M: A, B, C, D, E, F, H, I, J, K, L, M."),
    S(custom("Message (e): H4 sends to H3", p_trace(4, 0, 1, "H4 on L. S8 knows R0 is on H: forward to H only. S7 knows R0 is on L: same LAN, drop.")),
      "Message e: H four sends to H three. Different sides, so the destination MAC is R zero. The frame appears on LAN L, where S eight and S seven are active. S eight learned R zero on H from message d, so it forwards only to H. "
      "S seven learned R zero on L, because R zero's frame came through S eight to L. So S seven drops this frame. It does not flood to K and M. This leg is heard on L and H."),
    S(custom("Message (e), second leg: R0 to H3", p_trace(4, 1, 1, "R0 sends on A. S1 knows H3 on F: forward to F. S3 knows H3 on B: forward to B. S2 sees it on B: drop.")),
      "Second leg: R zero sends to H three on LAN A. S one learned H three on F from message c, so it sends only to F. S three knows H three is on B, so it sends only to B. S two hears it on B, knows H three is on B, so it drops. "
      "The left leg is A, F and B. The official answer is L, H, A, F, B."),
    S(custom("Message (f): H5 sends to H4", p_trace(5, 0, 1, "H5 on K, H4 on L: same side. S7 knows H4 on L: forward to L only. S10 does not know H4: floods to J.")),
      "Last one. Message f: H five sends to H four. Both are on the right of R zero, so no router is needed. The frame appears on K. Two switches are active on K: S seven and S ten. "
      "S seven learned H four on L in message e, so it sends only to L. But S ten never heard H four. It floods to J. This is the trap: S ten is a switch that most people forget. The answer is K, L and J. And that matches the official solution again.", exam="The last item of 2025 Moed A: K, L, J"),
]
SCENES += [
    S(bullets("2025 Moed A, Question 1 item 3: the official answers", [
        "(a) H2 to H3:  A, B, C, D, E, F, G",
        "(b) H5 to H2:  H, I, J, K, L, M, A, G",
        "(c) H3 to H2:  B, F, G",
        "(d) H1 to H4:  D, C, B, E, F, A, H, I, J, K, L, M",
        "(e) H4 to H3:  L, H, A, F, B",
        "(f) H5 to H4:  K, L, J",
        "Our trace matched every line. Now try your own: H1 to H3 next? Answer on the next card"]),
      "Here are the six answers. Our method matched every one of the official answers. "
      "Notice that the order inside the answer doesn't matter, only the set. But the order of the messages matters a great deal. If you had run the same six messages in a different order, the answers would be different. "
      "Now try your own."),
]
SCENES += pause_question(
    "After the six messages above, H1 sends one more UDP message, to H3. Which LANs hear it?",
    ["A, B, C, D, E, F, G", "D and B", "D only", "D, B, F, G"], 1,
    "S2 (on D) knows H3 on B: forward to B. S3 (on B) knows H3 on B: same LAN, drop. So only D and B.",
    "Try one yourself. After the six messages, H one sends one more UDP message, to H three. Which LANs hear it? A: A, B, C, D, E, F and G. B: D and B. C: D only. Or D: D, B, F and G.",
    "The answer is B: D and B. The frame is on LAN D, where only S two is active. S two knows H three is on LAN B, so it forwards to B. On B, S three hears it, but it knows H three is on B too, so it drops. Nothing floods. With empty tables, the answer would have been the whole tree, A to G, so the tables really matter.")

# ---- Mix-ups and summary
SCENES += [
    S(bullets("Common mix-ups", [
        "Learning uses the SOURCE address; forwarding uses the DESTINATION address",
        "A switch floods on every port EXCEPT the one the frame came in on",
        "Known destination on the same port as arrival: DROP, do not flood",
        "A switch only knows senders it has actually heard. A switch off the path never learns",
        "Hub: one collision domain. Switch: collision domain per link, but broadcasts are still flooded everywhere",
        "Extra cables are fine (redundancy), but ACTIVE loops break self-learning"]),
      "Let's list the common mix-ups. Learning uses the source address, and forwarding uses the destination address. A switch floods on every port except the one the frame came in on. If the destination is on the same port as the arrival, drop, don't flood. "
      "A switch only knows senders it has actually heard, so a switch off the path never learns. A switch splits collision domains but not the broadcast domain. "
      "And extra cables are fine for redundancy, but active loops break self-learning.", chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "A switch is a plug-and-play, transparent layer 2 device that stores and forwards frames",
        "Every link is its own collision domain: several transmissions at once, no collisions",
        "Self-learning: learn the SOURCE and its interface; look up the DESTINATION: forward / drop / flood",
        "Several switches in a tree: the same algorithm works, with no configuration",
        "Loops cause duplicated frames, endless circulation and unstable tables",
        "Exam: trace UDP messages in order, keeping a notebook of what each switch has learned"]),
      "Summary. A switch is a plug-and-play, transparent layer-two device that stores and forwards frames. Every link is its own collision domain, so several transmissions happen at once. "
      "Self-learning: learn the source and its interface, look up the destination, then forward, drop, or flood. Several switches in a tree use the same algorithm with no configuration. "
      "Loops cause duplicated frames, endless circulation and unstable tables. And in the exam, trace the UDP messages in order, with a notebook of what each switch learned."),
    S(bullets("Answer from memory before video 7", [
        "1. Write the three steps a switch performs when a frame arrives",
        "2. A frame for an unknown destination arrives on port 3 of a 5-port switch. Where does it go? What does the switch learn?",
        "3. Why do loops of switches break self-learning?",
        "Then try the questions under this video on the course website, and the 2025 Moed A trace from scratch"]),
      "Before you start video seven, close your notes and answer these three questions from memory. Saying them aloud works best. "
      "Then try the questions under this video on the course website, and the 2025 Moed A trace from scratch, without looking at my notebook. "
      "In the next video, we solve the loop problem: the Spanning Tree Protocol. And you'll see how to compute the trees that this trace relied on."),
]

QUESTIONS = [
    {"q": "Which of these best describes a switch?",
     "options": ["A layer 1 device that repeats bits on all ports", "A layer 2 device that forwards frames using MAC addresses and a learned table",
                 "A layer 3 device that routes IP packets", "A cable that joins two LANs"],
     "answer": 1, "explain": "A switch is a layer 2 device: it reads the destination MAC address and forwards using its switch table. A hub is layer 1, a router is layer 3."},
    {"q": "On a switch with full-duplex dedicated links, A sends to A' while B' sends to B. What happens?",
     "options": ["A collision", "Both frames go through at the same time", "One is dropped", "The switch floods both"],
     "answer": 1, "explain": "Each link is its own collision domain, and the switch buffers frames, so simultaneous transmissions work. With a hub they would collide."},
    {"q": "A switch receives a frame on interface 3. Which address does it use to LEARN, and which to FORWARD?",
     "options": ["Learn from destination, forward by source", "Learn from source, forward by destination", "Both use the source", "Both use the destination"],
     "answer": 1, "explain": "Learning records the SOURCE address and the incoming interface. Forwarding looks up the DESTINATION address."},
    {"q": "A frame arrives on interface 2 of a 6-interface switch. The destination is not in the table. Where is the frame sent?",
     "options": ["Nowhere: it is dropped", "Out of interface 2 only", "Out of all interfaces except 2", "Out of all six interfaces"],
     "answer": 2, "explain": "Unknown destination means flood: all interfaces except the one the frame arrived on."},
    {"q": "A frame arrives on port 1. The table says the destination is also on port 1. What does the switch do?",
     "options": ["Floods it", "Sends it out of port 1 again", "Drops it", "Asks for a new table"],
     "answer": 2, "explain": "The destination is on the segment the frame came from, so it has already heard the frame. The switch drops it."},
    {"q": "In the four-switch tree (S4 on top), A sends to I and I replies, with empty tables. Which switch has seen only A (never I)?",
     "options": ["S1", "S2", "S3", "S4"],
     "answer": 1, "explain": "The reply travels S3, S4, S1 only. S2 saw A's flooded frame but never the reply."},
    {"q": "Why do loops of switches break self-learning?",
     "options": ["Switches have no memory", "Copies of a frame arrive on different ports, so tables become wrong and frames circulate forever",
                 "Loops make the cables too long", "Hubs and switches cannot be connected"],
     "answer": 1, "explain": "With a loop, a frame comes back on another port: the address is learned in the wrong place, the table flips, and copies circulate (Ethernet has no hop limit)."},
    {"q": "Which statement about hubs and switches is TRUE?",
     "options": ["A hub gives every host its own collision domain", "A switch makes every link its own collision domain, yet broadcast frames are still flooded to every segment",
                 "A switch stops broadcast frames from leaving a segment", "A switch and a hub behave identically"],
     "answer": 1, "explain": "A switch gives every link its own collision domain, but it floods broadcast frames to all segments. Only a router stops broadcasts."},
    {"q": "(Like 2025 Moed A, Q1 item 3.) Two switches S and T are active on the LAN where host X sends a frame to Y. S has learned Y on this very LAN, T has never heard Y. What do they do?",
     "options": ["Both drop it", "S drops it; T floods it", "S floods it; T drops it", "Both forward only to the learned port"],
     "answer": 1, "explain": "S knows Y is on the arrival LAN, so it drops. T has no entry for Y, so it floods. This is exactly the message (f) trap with S7 and S10.", "exam": True},
    {"q": "(Like 2025 Moed A, Q1 item 3.) A host on one side of R0 sends a UDP message to a host on the other side of R0, with ARP tables full. What is the destination MAC address of the frame the sender puts on its own LAN?",
     "options": ["The destination host's MAC", "R0's MAC", "A broadcast address", "The MAC of the nearest switch"],
     "answer": 1, "explain": "The sender knows the MAC of its own router (the conventions say so), so it addresses the frame to R0. R0 then sends a NEW frame on its other side with the real destination MAC.", "exam": True},
    {"q": "Explain, with the pseudo-code, what a switch does when a frame arrives, and why flooding is safe.",
     "open": True,
     "explain": "1. Record the source address and the arrival interface in the table. 2. Look up the destination address. 3. If found: drop it if it is on the arrival interface, otherwise forward on the recorded interface only. If not found: flood on all interfaces except the arrival interface. Flooding is safe because the real destination is somewhere and will accept it, and its reply teaches the switch where it is."},
    {"q": "(Exam style.) Explain in your own words how you trace the question 'on which LANs is this UDP message heard?' and name the most common mistake.",
     "open": True,
     "explain": "Use the spanning-tree ports only. Decide the destination MAC (own-side host or R0). At every switch on the LAN: learn the source, then drop / forward to the known LAN / flood. After a router crossing, repeat with R0 as the source on the other side. Keep a notebook of learned addresses, since later messages depend on earlier ones. The most common mistake is forgetting that a switch already learned an address and flooding anyway (or the opposite: forgetting a switch that never learned it)."},
]

EXAM_FOCUS = [
    "Question 1 of EVERY exam: six UDP messages, 'on which LANs is each heard?'. Trace in the given order with a notebook of switch tables.",
    "Learn from the SOURCE, forward by the DESTINATION: known elsewhere = send only there, known on the arrival LAN = drop, unknown = flood.",
    "Off-subnet traffic goes to R0's MAC; R0 then sends a NEW frame on its other side. Blocked ports and switches with no active port never forward.",
    "The classic lost point: forgetting a switch that already learned an address (or a switch that never heard it).",
]

EXAM_PRACTICE = [
    "2025 Moed A, Question 1 item 3 (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf (the worked example in this video)",
    "2025 Moed B, Question 1 (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf",
    "2023 Moed A, Question 1 item 3 (exam/67594_2023_1_1_1.pdf); solution: exam/exam - solved/Exam_2023A_-_solution.pdf",
    "2023 Moed B, Question 1 item (c) (exam/67594_2023_1_2_1.pdf); solution: exam/exam - solved/Exam 2023B - solution (1).pdf",
    "2024 Moed A and Moed B, Question 1 item 3 (exam/67594_2024_2_1_1.pdf, exam/67594_2024_2_2_1.pdf)",
    "2017-2020 versions: the 'UDP messages, which LANs hear' item (exam/67594_2017_1_2_1.pdf, 2018_1_1_1, 2019_1_1_1, 2019_1_2_1, 2020_1_2_1). You need video 7 for their trees first.",
    "Recitation 5 (Recitations/Recitation 5.pdf): the learning-switch slides and the switching-table question at the end.",
]

CHEATSHEET = [
    "Switch = layer 2, plug-and-play, transparent, store-and-forward. Hub = layer 1 repeater, one collision domain.",
    "Every switch link is its own collision domain (full duplex, buffered). Broadcast frames are still flooded to all segments; only a router stops them.",
    "Switch table entry: (MAC address, interface, time stamp/TTL).",
    "On frame arrival: 1) learn SOURCE -> incoming interface. 2) look up DESTINATION. 3) found on another interface: send there only; found on the arrival interface: DROP; not found: FLOOD (all interfaces except the arrival one).",
    "Self-learning works on a tree exactly as on one switch: no configuration.",
    "Loops: duplicated frames, frames circulating forever (no hop limit), unstable/wrong switch tables.",
    "Exam trace: use only tree ports; dest MAC = host (same side of R0) or R0 (other side); R0 sends a new frame; keep a notebook; messages in the given order.",
    "2025 Moed A answers: H2>H3 A-G; H5>H2 A,G,H-M; H3>H2 B,F,G; H1>H4 A-F,H-M; H4>H3 A,B,F,H,L; H5>H4 J,K,L.",
    "Most common lost point: forgetting that a switch already learned (or never heard) an address.",
]
