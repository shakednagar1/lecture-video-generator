from engine import *

L3 = "lectures/3 LANs.pptx.pdf"

VIDEO = {
    "id": "v07-spanning-tree-protocol",
    "number": 7,
    "lecture": 3,
    "lecture_title": "LANs",
    "title": "Spanning Tree Protocol",
    "subtitle": "Keep every cable for backup, yet never let a frame loop: how switches build a tree by themselves",
    "source": "Lecture 3, slides 19-42",
    "recitation": "Recitation 5 (Spanning Tree)",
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




# ---------------- extra helpers for this video ----------------
def roles_of(res, SW):
    roles = {}
    for s, ls in SW.items():
        for l in ls:
            if res['dp'][l] == s: roles[(s, l)] = 'D'
            elif res['rp'].get(s) == l: roles[(s, l)] = 'R'
            else: roles[(s, l)] = 'X'
    return roles


def lan_report(res, SW, comp):
    """One text line per LAN: who competes and who wins."""
    out = []
    for l in sorted(res['dp']):
        sws = [s for s in res['lans'][l] if s in comp]
        if not sws: continue
        c = sorted(sws, key=lambda s: (res['dist'][s], s))
        out.append((l, "  ".join(f"S{s}({res['dist'][s]})" for s in c), res['dp'][l]))
    return out


def build_tree(res, SW, s):
    kids = []
    for l in sorted(SW[s]):
        if res['dp'][l] == s:
            subs = [t for t in sorted(res['lans'][l]) if t != s and res['rp'].get(t) == l and any(res['dp'][x] == t for x in SW[t])]
            kids.append((l, [build_tree(res, SW, t) for t in subs]))
    return (s, kids)


def _w(n):
    s, kids = n
    return max(1, sum(max(1, sum(_w(c) for c in subs)) for l, subs in kids))


def draw_tree(d, res, SW, root, x0, x1, y0, gap=135, r0_on=None, color=CYAN):
    tree = build_tree(res, SW, root)
    W_ = _w(tree)
    unit = (x1 - x0) / W_
    def lay(n, xa, y):
        s, kids = n
        wt = [max(1, sum(_w(c) for c in subs)) for l, subs in kids]
        tot = sum(wt) or 1
        xc = xa + tot * unit / 2
        pos = [(s, xc, y)]
        cx = xa
        for (l, subs), w in zip(kids, wt):
            lx = cx + w * unit / 2
            d.line([(xc, y + 24), (lx, y + gap - 14)], fill=color, width=4)
            d.line([(lx - 50, y + gap - 14), (lx + 50, y + gap - 14)], fill=(100, 116, 139), width=10)
            d.text((lx + 58, y + gap - 34), l, font=font(28, True), fill=INK)
            if r0_on and l == r0_on:
                d.line([(lx, y + gap - 6), (lx, y + gap + 36)], fill=DIM, width=3)
                circle(d, (lx, y + gap + 60), 24, fill=CARD, outline=GREY, text="R0", size=22)
            sx = cx
            for c in subs:
                cw = _w(c)
                sub_c = sx + cw * unit / 2
                d.line([(lx, y + gap - 8), (sub_c, y + 2 * gap - 24)], fill=color, width=4)
                pos += lay(c, sx, y + 2 * gap)
                sx += cw * unit
            cx += w * unit
        return pos
    for (s, x, y) in lay(tree, x0, y0):
        sw_box(d, x, y, f"S{s}", outline=(ORANGE if s == root else PURPLE), width=4)
    d.text((x0, y0 - 34), "", font=font(20))


def draw_bip(d, res, SW, pos, lan_pos, roles=None, notes=None, active=None, hl=None):
    """Node-link drawing: switches are circles, LANs are green boxes (recitation style)."""
    for s, ls in SW.items():
        for l in ls:
            p, q = pos[s], lan_pos[l]
            if active is None: col, w = (125, 140, 165), 4
            elif (s, l) in active: col, w = (125, 211, 252), 6
            else: col, w = DIM, 2
            if active is not None and (s, l) not in active: dashed(d, p, q, DIM, 2)
            else: d.line([p, q], fill=col, width=w)
    for l, q in lan_pos.items():
        d.rounded_rectangle([q[0] - 46, q[1] - 24, q[0] + 46, q[1] + 24], radius=22, fill=PALE_TE, outline=TEAL, width=3)
        center_text(d, q[0], q[1], l, 28, TEAL, True)
    for s, p in pos.items():
        if s not in SW: continue
        on = active is None or any((s, l) in active for l in SW[s])
        circle(d, p, 30, fill=(CARD if on else (22, 30, 46)), outline=((hl or {}).get(s, PURPLE) if on else DIM), width=4, text=str(s), size=28)
        if notes and s in notes:
            d.text((p[0] + 34, p[1] - 44), notes[s], font=font(24, True), fill=ORANGE)
    if roles:
        for (s, l), role in roles.items():
            p, q = pos[s], lan_pos[l]
            m = ppt(p, q, 62)
            col = {'R': CYAN, 'D': GREEN, 'X': RED}[role]
            d.ellipse([m[0] - 14, m[1] - 14, m[0] + 14, m[1] + 14], fill=BG, outline=col, width=3)
            center_text(d, m[0], m[1] - 1, {'R': 'R', 'D': 'D', 'X': 'x'}[role], 20, col, True)


def legend_roles(d, x, y):
    for i, (c, t, e) in enumerate([(CYAN, "R", "root port (toward the root)"), (GREEN, "D", "designated port (best on its LAN)"), (RED, "x", "blocked port")]):
        d.ellipse([x, y + i * 44, x + 28, y + i * 44 + 28], fill=BG, outline=c, width=3)
        center_text(d, x + 14, y + i * 44 + 13, t, 20, c, True)
        d.text((x + 44, y + i * 44), e, font=font(26), fill=INK)


# ---- recitation 5 network (7 switches, LANs A-E) ----
REC_SW = {0: ['A', 'B'], 1: ['B', 'C'], 2: ['A', 'C'], 3: ['D', 'E'], 4: ['D', 'C', 'B'], 5: ['D', 'B'], 6: ['E', 'C']}
_RT = lambda x, y: (120 + (x - 60) * 4.6, 215 + (y - 65) * 4.3)
REC_POS = {3: _RT(80, 75), 6: _RT(270, 95), 4: _RT(140, 118), 5: _RT(80, 178), 1: _RT(220, 178), 0: _RT(135, 222), 2: _RT(270, 222)}
REC_LAN = {'E': _RT(210, 70), 'D': _RT(80, 120), 'C': _RT(270, 140), 'B': _RT(135, 178), 'A': _RT(210, 218)}
REC = run_stp(REC_SW)
REC_F = run_stp({k: v for k, v in REC_SW.items() if k != 0})
REC_FSW = {k: v for k, v in REC_SW.items() if k != 0}
assert REC['dp'] == {'A': 0, 'B': 0, 'C': 1, 'D': 4, 'E': 3}


# ---------------- diagrams ----------------
def p_redundant(step):
    def p(d, im):
        ys = [270, 440, 610]
        names = ["hosts A, B, C", "hosts D, E, F", "hosts G, H, I"]
        for y, nm in zip(ys, names):
            d.line([(620, y), (1300, y)], fill=(180, 80, 120), width=14)
            d.text((960 - d.textlength("LAN: " + nm, font=font(28)) / 2, y - 44), "LAN: " + nm, font=font(28), fill=GREY)
        s1, s2 = (330, 440), (1590, 440)
        sw_box(d, s1[0], s1[1], "switch 1", w=170, h=60, fill=PALE_PU, size=28)
        sw_box(d, s2[0], s2[1], "switch 2", w=170, h=60, fill=PALE_PU, size=28)
        for y in ys:
            d.line([(s1[0] + 85, s1[1]), (640, y)], fill=(125, 140, 165), width=5)
            d.line([(s2[0] - 85, s2[1]), (1280, y)], fill=(125, 140, 165), width=5)
        if step >= 3:
            for y in (ys[0], ys[2]):
                m = ppt((s2[0] - 85, s2[1]), (1280, y), 110)
                d.ellipse([m[0] - 16, m[1] - 16, m[0] + 16, m[1] + 16], fill=BG, outline=RED, width=4)
                center_text(d, m[0], m[1] - 1, "x", 24, RED, True)
        if step >= 1:
            text_block(d, (120, 730), "Two switches, both connected to all three LANs: if one switch dies, the other still connects everything. That is good.", 32, GREEN, True, maxw=1650)
        if step >= 2:
            text_block(d, (120, 830), "But both are active at once: a cycle. Frames are duplicated and circulate forever. That is bad.", 32, RED, True, maxw=1650)
        if step >= 3:
            text_block(d, (120, 920), "Fix: disable some interfaces (red x). Keep the cables, use only a subset of them.", 32, ORANGE, True, maxw=1650)
    return p


def p_elect(rnd):
    ids = [4, 7, 2, 9, 5]
    vals = [ids[:]]
    cur = ids[:]
    for _ in range(2):
        nxt = [min([cur[i]] + ([cur[i - 1]] if i else []) + ([cur[i + 1]] if i < 4 else [])) for i in range(5)]
        cur = nxt; vals.append(cur[:])
    def p(d, im):
        for i, x in enumerate([260, 620, 980, 1340, 1700]):
            if i < 4: d.line([(x + 60, 520), (x + 320, 520)], fill=(125, 140, 165), width=5)
        for i, x in enumerate([260, 620, 980, 1340, 1700]):
            sw_box(d, x, 520, f"S{ids[i]}", w=120, h=70, fill=PALE_PU, size=36)
            v = vals[rnd][i]
            ok = v == 2
            box(d, (x - 85, 620, x + 85, 710), f"my_root_ID\n= {v}", fill=((20, 70, 55) if ok else CARD), outline=(GREEN if ok else (51, 65, 85)), size=30, bold=True)
        center_text(d, 960, 300, ["Time 0: every switch believes it is the root", "After one round: each switch took the lowest ID it heard from a neighbour",
                                  "After two rounds: everybody agrees: S2 is the root"][rnd], 36, INK, True)
        center_text(d, 960, 830, "Each switch keeps the lowest ID seen so far and keeps announcing it to its neighbours.", 30, GREY)
    return p


BF = {"root": (800, 540), "F": (800, 300), "C": (580, 400), "D": (580, 690), "G": (1040, 690), "E": (800, 860), "A": (340, 430), "B": (340, 770)}
BF_EDGES = [("root", "C"), ("root", "D"), ("root", "G"), ("root", "F"), ("C", "D"), ("C", "A"), ("A", "B"), ("D", "E"), ("E", "G"), ("B", "E")]
BF_STATE = [
    ({"root": 0}, {}),
    ({"root": 0, "C": 1, "D": 1, "G": 1, "F": 1}, {"C": "root", "D": "root", "G": "root", "F": "root"}),
    ({"root": 0, "C": 1, "D": 1, "G": 1, "F": 1, "A": 2, "E": 2}, {"C": "root", "D": "root", "G": "root", "F": "root", "A": "C", "E": "D"}),
    ({"root": 0, "C": 1, "D": 1, "G": 1, "F": 1, "A": 2, "E": 2, "B": 3}, {"C": "root", "D": "root", "G": "root", "F": "root", "A": "C", "E": "D", "B": "A"}),
]
BF_TXT = ["Time 0: the root knows it is 0. Everybody else starts at infinity.",
          "After 1 time unit: the root's neighbours C, D, G, F hear '0' and become 0 + 1 = 1. Parent pointer: the root.",
          "After 2: A hears 1 from C and becomes 2. E hears 1 from D and from G and becomes 2 (it picked D). B still has no finite neighbour.",
          "After 3: B hears 2 from A and from E, becomes 3 (it picked A). Done: every node knows its distance and its parent."]


def p_bf(step):
    def p(d, im):
        dist, par = BF_STATE[step]
        for a, b in BF_EDGES:
            pa, pb = BF[a], BF[b]
            tree = par.get(a) == b or par.get(b) == a
            if (a, b) == ("B", "E"):
                d.line([pa, (600, 920), pb], fill=(GREEN if tree else (110, 125, 150)), width=7 if tree else 3, joint="curve")
            else:
                d.line([pa, pb], fill=(GREEN if tree else (110, 125, 150)), width=8 if tree else 3)
        for n, c in BF.items():
            val = dist.get(n)
            fill = (190, 60, 60) if n == "root" else ((10, 120, 100) if val is not None else CARD)
            circle(d, c, 44, fill=fill, outline=(RED if n == "root" else TEAL), width=4)
            center_text(d, c[0], c[1], "∞" if val is None else str(val), 40, INK, True)
            d.text((c[0] - 14, c[1] - 78), "root" if n == "root" else n, font=font(28, True), fill=GREY)
        text_block(d, (1250, 280), BF_TXT[step], 34, INK, maxw=620)
        text_block(d, (1250, 700), "Rule: dist(v) = min over neighbours u of ( dist(u) + 1 ). The neighbour that gave the minimum is v's parent.", 30, ORANGE, maxw=620)
    return p


def p_desig(step):
    def p(d, im):
        d.line([(300, 420), (1500, 420)], fill=(100, 116, 139), width=16)
        d.text((1520, 395), "one LAN", font=font(34, True), fill=TEAL)
        sws = [("S3", 2, 480), ("S5", 1, 900), ("S9", 1, 1320)]
        for nm, ds, x in sws:
            sw_box(d, x, 640, nm, w=110, h=60, fill=PALE_PU, size=32)
            d.line([(x, 610), (x, 420)], fill=(125, 140, 165), width=5)
            if step >= 1:
                box(d, (x - 170, 740, x + 170, 840), f"BPDU: root=S1\ncost to root = {ds}", fill=CARD, outline=ORANGE, size=28)
                arrow(d, (x, 740), (x, 700), ORANGE, 5, 16)
        if step >= 2:
            d.ellipse([900 - 52, 640 - 52, 900 + 52, 640 + 52], outline=GREEN, width=6)
            box(d, (300, 880, 1620, 985), "S5 and S9 tie on cost (1). The lower switch ID wins: S5 is the DESIGNATED switch of this LAN. S3 and S9 block their ports on it.", fill=(20, 70, 55), outline=GREEN, size=30)
        else:
            text_block(d, (300, 230), "Every switch on the LAN announces how far it is from the root. Only ONE of them may forward for this LAN.", 34, INK, maxw=1300)
    return p


def p_bpdu(d, im):
    box(d, (260, 190, 1660, 330), "BPDU =  ( my root ID ,  my cost to root ,  my ID )", fill=PALE_PU, outline=PURPLE, size=50, color=PURPLE, bold=True)
    rows = [("my_root_ID", "the lowest root ID seen so far", PURPLE), ("my_cost_to_root", "the lowest (cost received + my link cost) towards my_root. Ties: lower ID wins", CYAN),
            ("my ID", "who sent this message", ORANGE)]
    y = 380
    for a, b, c in rows:
        d.text((260, y), a, font=font(40, True), fill=c); text_block(d, (700, y + 4), b, 34, INK, maxw=1100); y += 110
    box(d, (260, 760, 1660, 880), "That is enough. The best switch wins, and it knows it!", fill=PALE_TE, outline=TEAL, size=40, color=TEAL, bold=True)
    text_block(d, (260, 910), "Each switch keeps pumping this one message out of every port.", 32, GREY)


def p_bpdu_ex(step):
    def p(d, im):
        sw_box(d, 400, 560, "S8", w=130, h=70, fill=PALE_PU, size=38)
        d.text((310, 620), "my_root_ID = 8, my cost = 0", font=font(26), fill=GREY)
        sw_box(d, 1400, 560, "S1", w=130, h=70, fill=PALE_OR, outline=ORANGE, size=38)
        d.line([(470, 560), (1330, 560)], fill=(125, 140, 165), width=6)
        d.text((880, 505), "link cost 1", font=font(28), fill=GREY)
        box(d, (780, 600, 1160, 690), "BPDU (1, 0, S1)", fill=CARD, outline=ORANGE, size=34)
        arrow(d, (1330, 590), (480, 590), ORANGE, 5, 16)
        if step >= 1:
            box(d, (180, 760, 1740, 900), "S8 reads (root 1, cost 0, S1): root 1 is lower than my 8, so my_root_ID = 1. Cost = 0 + link cost 1 = 1. The port it came from is my ROOT PORT. Now S8 sends (1, 1, S8).", fill=(20, 70, 55), outline=GREEN, size=32)
    return p


def p_blocking(d, im):
    box(d, (120, 190, 930, 560), "", fill=PALE_TE, outline=TEAL)
    d.text((160, 215), "Active (forwarding) ports", font=font(40, True), fill=TEAL)
    text_block(d, (160, 290), "Only root ports and designated ports carry data frames.", 36, INK, maxw=720)
    box(d, (990, 190, 1800, 560), "", fill=PALE_RE, outline=RED)
    d.text((1030, 215), "Blocking state", font=font(40, True), fill=RED)
    text_block(d, (1030, 290), "All other ports: no data forwarding in or out. A switch with no designated port forwards nothing at all: its root port is blocked too.", 34, INK, maxw=730)
    box(d, (120, 620, 1800, 780), "ALL ports, blocking and active, still send and receive BPDUs. That is how the network notices a failure and adjusts.", fill=PALE_PU, outline=PURPLE, size=38)
    text_block(d, (120, 830), "Why do blocked ports keep listening? If the active path breaks, they must hear the BPDUs change and may be switched on again.", 32, GREY, maxw=1680)


def p_cost(d, im):
    sw_box(d, 500, 520, "S4", w=130, h=70, fill=PALE_PU, size=38)
    d.line([(565, 520), (1050, 400)], fill=(125, 140, 165), width=6); d.line([(565, 535), (1050, 680)], fill=(125, 140, 165), width=6)
    d.line([(1050, 360), (1400, 360)], fill=(100, 116, 139), width=14); d.line([(1050, 700), (1400, 700)], fill=(100, 116, 139), width=14)
    d.text((1420, 335), "LAN X", font=font(30, True), fill=TEAL); d.text((1420, 675), "LAN Y", font=font(30, True), fill=TEAL)
    d.text((620, 360), "port cost 1 (default)", font=font(28, True), fill=GREEN); d.text((700, 705), "port cost 5 (set by admin)", font=font(28, True), fill=RED)
    text_block(d, (140, 780), "A cost is attached to every port (the 'weight' of the connection to a LAN). Default: 1. It can be set by hand or automatically, to push the path to the root away from a slow link.", 34, INK, maxw=1650)


def p_ports_summary(d, im):
    rows = [("Root port", "ONE per non-root switch", "the port on the lowest-cost path towards the root. Equal cost: lowest ID / port.", CYAN),
            ("Designated port", "ONE per LAN", "the port reporting the minimum cost to the root for that LAN. Tie: lowest switch ID, then lowest port ID.", GREEN),
            ("Blocked port", "all the rest", "no forwarding. (Still listens to BPDUs.)", RED)]
    y = 170
    for a, b, c, col in rows:
        box(d, (100, y, 1820, y + 210), "", fill=CARD, outline=col)
        d.text((140, y + 14), a, font=font(44, True), fill=col); d.text((140, y + 70), b, font=font(32, True), fill=INK)
        text_block(d, (140, y + 116), c, 30, INK, maxw=1600); y += 230
    text_block(d, (100, 880), "Only root ports and designated ports stay active.", 36, ORANGE, True, maxw=1700)


def p_exam_stp(stage, caption=None, SW=None, res=None, roles=False, notes=False, cut=False, report=None, comp=None):
    SW_ = SW or EXAM_SW
    R_ = res or STPR
    def p(d, im):
        sn = {s: f"dist {R_['dist'][s]}" for s in SW_} if notes else None
        draw_net(d, SW=SW_, active=(R_['active'] if stage == 'final' else None), roles=(roles_of(R_, SW_) if roles else None),
                 swnote=sn, hl_sw=({min(c): ORANGE for c in R_['comps']} if stage in ('roots', 'dist', 'roles', 'final') else None))
        if cut:
            r = (30 + (789 - 110) * 0.95, 180 + (247 - 100) * 1.15)
            d.line([(r[0] - 30, r[1] + 50), (r[0] + 30, r[1] - 50)], fill=RED, width=1)
            d.rounded_rectangle([r[0] - 95, r[1] + 60, r[0] + 95, r[1] + 108], radius=10, fill=(73, 40, 52), outline=RED, width=2)
            center_text(d, r[0], r[1] + 84, "STP stops here", 26, RED, True)
        if report:
            y = 215
            d.text((1300, y), "Who is best on each LAN?", font=font(26, True), fill=PURPLE); y += 40
            for l, txt, w in report:
                d.text((1300, y), f"{l}:", font=font(26, True), fill=TEAL)
                d.text((1345, y), txt, font=font(23), fill=INK)
                d.text((1730 if len(txt) < 24 else 1730, y), "", font=font(20))
                d.text((1800, y), f"S{w}", font=font(26, True), fill=GREEN); y += 40
        if roles: legend_roles(d, 1300, 800)
        if caption: text_block(d, (40, 745), caption, 30, INK, maxw=1230, spacing=1.2)
    return p


def p_tree_scene(res, SW, root, r0_on, ttl_note, x1=1240):
    def p(d, im):
        draw_tree(d, res, SW, root, 120, x1, 250, 130, r0_on)
        text_block(d, (1320, 260), ttl_note, 32, INK, maxw=560)
        d.text((1320, 760), "Orange box = root.", font=font(26), fill=ORANGE)
        d.text((1320, 800), "LANs and switches are the tree's nodes.", font=font(26), fill=GREY)
    return p


def p_rec(stage, note, res=None, SW=None, notes=False, roles=False, active=False):
    R_ = res or REC; SW_ = SW or REC_SW
    def p(d, im):
        pos = {s: REC_POS[s] for s in SW_}
        draw_bip(d, R_, SW_, pos, REC_LAN, roles=(roles_of(R_, SW_) if roles else None),
                 notes=({s: f"dist {R_['dist'][s]}" for s in SW_} if notes else None), active=(R_['active'] if active else None),
                 hl={min(SW_): ORANGE})
        text_block(d, (1290, 230), note, 32, INK, maxw=590)
        if roles: legend_roles(d, 1290, 840)
    return p


def p_stp_steps(d, im):
    steps = [("1", "Split the figure at the router", "R0 is a router, not a switch: STP runs separately on each side. One side = one spanning tree.", ORANGE),
             ("2", "Root = lowest switch ID on each side", "Everything on a side agrees on that switch. (Mark each root.)", PURPLE),
             ("3", "Distance to the root", "Root = 0. A switch that shares a LAN with a switch at distance d is at most d + 1 (all costs are 1).", CYAN),
             ("4", "Root port, then designated port per LAN", "Root port: the LAN towards the root. Designated switch of a LAN: lowest (distance, ID). All other ports block.", GREEN),
             ("5", "Draw the tree", "Nodes: LANs AND switches. A switch with no designated port forwards nothing: leave it out.", PINK)]
    y = 215
    for n, t, s, c in steps:
        box(d, (80, y, 1840, y + 140), "", fill=CARD, outline=c)
        circle(d, (150, y + 70), 38, fill=BG, outline=c, width=4, text=n, size=40)
        d.text((220, y + 8), t, font=font(36, True), fill=c)
        text_block(d, (220, y + 56), s, 28, INK, maxw=1560, spacing=1.2); y += 152


def p_drill(d, im):
    rows = [("2025 Moed A", "S1 and S7", "S7 -> S12: root S8"),
            ("2025 Moed B", "S6 and S1", "S1 -> S12: root S2"),
            ("2023 Moed A", "S7 and S1", "S1 -> S12: root S2"),
            ("2023 Moed B", "S7 and S1", "S7 -> S12: root S8")]
    d.text((100, 200), "Exam (figure)", font=font(34, True), fill=PURPLE); d.text((620, 200), "Roots of the two trees", font=font(34, True), fill=PURPLE); d.text((1120, 200), "After the replacement", font=font(34, True), fill=PURPLE)
    y = 270
    for a, b, c in rows:
        box(d, (80, y, 1840, y + 130), "", fill=CARD, outline=(51, 65, 85))
        d.text((110, y + 38), a, font=font(36, True), fill=INK); d.text((620, y + 38), b, font=font(36), fill=ORANGE); d.text((1120, y + 38), c, font=font(34), fill=GREEN)
        y += 150
    text_block(d, (100, 900), "Roots from the official solutions. The pattern: when the ROOT is replaced by S12 (a higher ID), the next-lowest ID takes over.", 32, GREY, maxw=1700)


# =====================================================================
S = Scene
STPR = run_stp(EXAM_SW)
SW12 = {k: v for k, v in EXAM_SW.items() if k != 7}; SW12[12] = EXAM_SW[7]
STP12 = run_stp(SW12)
SW3 = {k: v for k, v in EXAM_SW.items() if k != 3}; SW3[12] = EXAM_SW[3]
STP3 = run_stp(SW3)
assert [min(c) for c in STPR['comps']] == [1, 7] and [min(c) for c in STP12['comps']] == [1, 8]

SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is lecture three, video seven: the Spanning Tree Protocol. "
      "Last video ended with a problem. Extra cables give you backup, but active loops break switches. So how can you keep every cable, and still never let a frame loop?",
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: the link layer, layer two",
        "Video 6: a switch learns by itself where hosts are, and it works perfectly on a TREE of switches",
        "The problem: extra cables make loops, and loops break learning",
        "This video: STP, a protocol the switches run among themselves to turn ANY network into a tree",
        "Exam: Question 1 of every exam asks you to run STP by hand. This is where those points are won"]),
      "Where are we? Still at the link layer. In video six, a switch learned where hosts are, and it worked perfectly on a tree of switches. But extra cables make loops, and loops break the learning. "
      "In this video, we meet the protocol that turns any network into a tree. And an important warning: question one of every exam asks you to run this protocol by hand. In the second half of the video, we practise exactly that, on a real exam figure."),
]

SCENES += [
    S(bullets("What you need first", [
        "A graph: nodes (here: switches and LANs) joined by edges (cables)",
        "A cycle (loop) = a path that comes back to where it started. A TREE is connected and has no cycles",
        "A spanning tree reaches every node, using only some of the edges",
        "Shortest path = the path with the fewest hops (or the lowest total cost)",
        "Flooding = send a copy out of every port. Learning and flooding from video 6 stay as they are"]),
      "Quick recap. A graph is nodes joined by edges. Here the nodes are switches and LAN segments, and the edges are the cables. A cycle, a loop, is a path that comes back to where it started. A tree is a connected graph with no cycles. "
      "A spanning tree reaches every node, but uses only some of the edges. And a shortest path is the path with the fewest hops, or the lowest total cost. "
      "Finally, remember flooding and learning from video six. Those do not change. STP only decides which ports are allowed to forward.", chapter="What you need first"),
]

# ---- Why
SCENES += [
    S(bullets("Analogy: a building with many corridors", [
        "A building has many corridors connecting its rooms: lots of redundancy",
        "For the fire drill, each room gets ONE assigned route to the main exit; the other doors are locked during the drill",
        "The doors are not removed: if a corridor is blocked, the locks change and another route opens",
        "The coordinator is the main exit: chosen by a fixed rule, for example the lowest room number"]),
      "Think of a building with many corridors between the rooms. For the fire drill, each room gets one assigned route to the main exit. The other doors are locked during the drill. "
      "The doors are not removed. If a corridor gets blocked, the locks change, and another route opens. And the main exit is chosen by a fixed rule, for example the lowest room number. "
      "That's STP: keep the cables, lock some doors, choose the root by lowest ID.", chapter="Why a spanning tree?"),
    S(custom("Slide 19: spanning tree", p_redundant(0)),
      "Here is the lecture's picture. Three LANs, drawn as red bars, with hosts A, B, C, then D, E, F, then G, H, I. Two switches connect the bars."),
    S(custom("Slide 19: redundancy is good", p_redundant(1)),
      "Because both switches connect all three LANs, there are redundant, alternative paths from source to destination. If one switch fails, the other still connects everything. This is the increased reliability that the slide mentions."),
    S(custom("Slide 19: but cycles are bad", p_redundant(2)),
      "But with multiple paths, cycles result. Switches may duplicate and forward a frame forever, exactly as we saw in video six."),
    S(custom("Slide 19: the solution", p_redundant(3)),
      "The solution on the slide: organize the switches in a spanning tree, by disabling a subset of interfaces. The cables stay, but some ports stop forwarding."),
    S(definition("Spanning Tree Protocol (IEEE 802.1D)", "Goal: allow communication between every two LAN segments (broadcast domains) without causing loops. Switches talk to each other using special configuration messages called BPDUs.",
                 "Redundant paths are good. ACTIVE redundant paths are bad, because they cause loops.", "Slide 20: introducing spanning tree"),
      "Slide twenty gives the goal: allow communication between every two LAN segments, the broadcast domains, without causing loops: a loop-free environment. "
      "The switches communicate with special configuration messages, called BPDUs, which we meet soon. The standard is IEEE eight oh two point one D. It uses the older word bridge for what we call a switch. "
      "And the red note on the slide says it all: redundant paths are good. Active redundant paths are bad."),
    S(bullets("Slide 22: overview of STP, three sub-problems", [
        "1. How do we find a root switch?",
        "2. How do we compute a spanning tree of the SWITCHES? (each switch's path to the root)",
        "3. How do we compute a spanning tree of the BROADCAST DOMAINS (LANs)? (who forwards on each LAN)",
        "All of this must be done by the switches themselves, in a distributed way: no one has the whole map"]),
      "Slide twenty-two splits the protocol into three problems. One: how do we find a root switch? Two: how do we compute a spanning tree of the switches? Three: how do we compute a spanning tree of the broadcast domains? "
      "We'll solve them in order. And remember that the switches must do it all by themselves, with each switch talking only to its neighbours. Nobody has the whole map."),
    S(bullets("Self-stabilization", [
        "Switches and cables fail, and new ones are plugged in at any time",
        "A self-stabilizing protocol reaches a correct state from ANY starting state, without anyone resetting it",
        "STP is built this way: keep sending messages, keep updating. Wrong information is simply overwritten by right information",
        "That is why STP works after a switch dies, after a switch is replaced, and after a reboot"]),
      "The lecture adds one concept, called self-stabilization. Switches fail, cables get cut, and new switches are plugged in at any time. "
      "A self-stabilizing protocol reaches a correct state from any starting state, without anyone resetting it. STP is built this way: keep sending messages and keep updating. Wrong information gets overwritten by right information. "
      "That's why STP still works after a switch dies, or is replaced, or reboots. Keep this in mind: in the exam, you'll be asked to redo STP after a change, and the answer is simply to run the same rules again on the new network."),
]
SCENES += pause_question(
    "Why do we keep the redundant cables instead of removing them for good?",
    ["They make the network faster", "If an active link or switch fails, a blocked port can take over", "STP needs them to elect the root", "Hosts cannot work without them"], 1,
    "Blocked ports keep listening for BPDUs, so after a failure the protocol recomputes the tree and may unblock them.",
    "Check yourself. Why do we keep the redundant cables, instead of removing them for good? A: they make the network faster. B: if an active link or switch fails, a blocked port can take over. C: STP needs them to elect the root. Or D: hosts cannot work without them.",
    "The answer is B. Blocked ports still listen for BPDUs. When something fails, the protocol recomputes the tree, and a blocked port may become active. That's the whole point of redundancy.")

# ---- Root and distances
SCENES += [
    S(custom("Step 1: choosing the root", p_elect(0)),
      "Step one: choosing a root switch. We assume that each switch has a unique identifier. Each switch remembers the best, meaning the lowest, ID it has seen so far. We call it my root ID. At the start, every switch thinks it is the root, so my root ID is its own ID.",
      chapter="Root and distances"),
    S(custom("Step 1: choosing the root", p_elect(1)),
      "Periodically, every switch sends its my root ID to all its neighbours. That's flooding. When a switch receives an ID, it updates if necessary. After one round, each switch has taken the lowest ID among itself and its neighbours."),
    S(custom("Step 1: choosing the root", p_elect(2)),
      "After one more round, the lowest ID in the network, here two, has reached everybody. Everyone agrees: S two is the root. The rule to remember for the exam: the root is the switch with the lowest ID.", exam="Root = the switch with the LOWEST ID"),
    S(bullets("Step 2: compute the tree given a root", [
        "Idea: each switch finds its shortest path to the root. Together the shortest paths form a shortest-path tree",
        "Output: at each switch, a PARENT pointer (towards the root) and a distance",
        "How: the Bellman-Ford algorithm, run in a DISTRIBUTED way"]),
      "Step two: given the root, compute a spanning tree of the switches. The idea: each switch finds its shortest path to the root, and all these shortest paths together form a shortest-path tree. "
      "The output is, at each switch, a parent pointer, which says which neighbour leads to the root, and a distance. The algorithm is called Bellman-Ford, and here it runs in a distributed way."),
    S(bullets("Distributed Bellman-Ford", [
        "Assumption: there is a unique root s",
        "Idea: each node, periodically, tells all its neighbours its own distance from s. But how can it know its distance?",
        "The root: easy. dist(s) = 0, always",
        "Any other node v: dist(v) = min over neighbours u of ( dist(u) + 1 )",
        "Mark the neighbour that gave the minimum as the PARENT"]),
      "Distributed Bellman-Ford. Assume there's a unique root, s. Each node, periodically, tells all its neighbours its own distance from s. But how can a node know its distance? "
      "The root is easy: its distance is zero, always. Any other node v takes the minimum, over its neighbours u, of u's distance plus one. And the neighbour that gave the minimum is marked as the parent."),
    S(custom("Why does this work? Slides 27-30", p_bf(0)),
      "Why does this work? Let's watch it run, on the lecture's graph with eight nodes. Suppose all nodes start with distance infinity, except the root, and updates are sent every time unit."),
    S(custom("Why does this work? After one time unit", p_bf(1)),
      "After one time unit, the root's four neighbours, C, D, G and F, hear zero, so each becomes zero plus one, which is one. Their parent pointer, the thick green arrow, points to the root. A, B and E still have infinity."),
    S(custom("Why does this work? After two time units", p_bf(2)),
      "After two time units, A hears one from C, and becomes two. E hears one from both D and G, and becomes two. The slide picked D as its parent. When two neighbours tie, either is a legal shortest path. B still has no finite neighbour."),
    S(custom("Why does this work? After three time units", p_bf(3)),
      "After three time units, B hears two from A and two from E, and becomes three. It could go through either, and the slide picks A. Now every node knows its distance, which is the number of hops to the root, and its parent. The distances spread outward from the root, one hop per round."),
    S(bullets("Bellman-Ford: properties (slide 31)", [
        "Works for any non-negative link weights w(u,v):  dist(v) = min over neighbours u of ( dist(u) + w(u,v) )",
        "Works when the system operates asynchronously (no common clock)",
        "Works regardless of the initial distances: that is exactly why it is self-stabilizing",
        "In STP the weights are the PORT COSTS (default 1)"]),
      "Slide thirty-one lists three properties. It works for any non-negative link weights: distance of v is the minimum, over neighbours u, of u's distance plus the weight of the link. It works asynchronously, with no common clock. "
      "And it works regardless of the initial distances. That last property is why it is self-stabilizing: even if the starting numbers are garbage, the right numbers win. In STP, the weights are the port costs, which are one by default."),
    S(custom("Tiny example with real numbers", p_bf(2)),
      "Let's check one by hand, on the same graph. Node E has neighbours D, at distance one, and G, at distance one, and B, which is still infinity. So E is the minimum of one plus one, one plus one, and infinity plus one, which is two. "
      "If the link from E to D had weight five instead of one, then E would use G: one plus one is two, beats one plus five. The parent pointer simply follows the cheaper total."),
]
SCENES += pause_question(
    "Switches X, Y, Z share LAN segments as a line: X - Y - Z. IDs: X=5, Y=2, Z=8. All port costs 1. What are the distances to the root?",
    ["X=1, Y=0, Z=1", "X=0, Y=1, Z=2", "X=2, Y=0, Z=1", "X=1, Y=0, Z=2"], 0,
    "The root is the lowest ID, Y. Its two neighbours are 1 hop away.",
    "Pause and think. Three switches in a line: X, Y, Z. Their IDs are five, two, and eight. All port costs are one. What are the distances to the root? A: X one, Y zero, Z one. B: X zero, Y one, Z two. C: X two, Y zero, Z one. Or D: X one, Y zero, Z two.",
    "The answer is A. The root is the lowest ID, which is Y with ID two. Its distance is zero, and both of its neighbours, X and Z, are one hop away. Notice that X and Z do not care that their own IDs are bigger or smaller than each other.")

# ---- Ports and roles
SCENES += [
    S(bullets("Step 3: spanning tree of the LAN segments", [
        "Assumption: we already have a spanning tree of the switches",
        "Each broadcast domain (LAN) has at least one switch attached. Only ONE of them should forward frames for it",
        "Choose the switch CLOSEST to the root. Tie: lowest switch ID. Still a tie: lowest port ID",
        "Implementation: switches listen to all distance announcements on each port. A port becomes a DESIGNATED PORT if it is the best on its LAN"]),
      "Step three: the spanning tree of the LAN segments. We assume the spanning tree of switches. But a LAN may have several switches attached, and if all of them forward, we have a loop again. "
      "So each broadcast domain has exactly one switch that forwards for it: the one closest to the root. Ties are broken by the lowest switch ID, and if still tied, by the lowest port ID. "
      "In practice, switches listen to all the distance announcements on each port. A port is marked designated if it is the best one on its LAN.",
      chapter="Ports and roles"),
    S(custom("Choosing the designated switch of a LAN", p_desig(0)),
      "Here is one LAN with three switches attached: S three, S five and S nine."),
    S(custom("Choosing the designated switch of a LAN", p_desig(1)),
      "Each one announces its distance to the root. S three says two. S five says one. S nine says one.", exam="Designated switch: lowest distance, then lowest ID"),
    S(custom("Choosing the designated switch of a LAN", p_desig(2)),
      "S five and S nine tie on distance. The lower switch ID breaks the tie: S five is the designated switch on this LAN. S three and S nine block their ports on it."),
    S(custom("Slide 33: link cost", p_cost),
      "Now the concepts, one by one. Link cost: a cost is associated with each port on each switch. It is the weight of the connection to a broadcast domain. The default is one. It can be assigned manually or automatically, and it can be used to alter the path to the root switch: give the slow link a big cost, and the protocol avoids it. "
      "When costs are not one, replace hop counting by adding up the port costs along the path. Everything else is the same."),
    S(bullets("Slide 34: root port", [
        "Each NON-root switch has exactly one root port",
        "It is the port on the path towards the root: the parent pointer of Bellman-Ford",
        "It is part of the lowest-cost path to the root",
        "If port costs are equal, the port with the lowest ID becomes the root port"]),
      "Root port. Each non-root switch has a root port: the port on the path towards the root switch. That's the parent pointer from Bellman-Ford. It's part of the lowest-cost path towards the root. If two ports offer the same cost, the port with the lowest ID becomes the root port. "
      "In the exams, you may also see the rule phrased as: the neighbour with the lowest ID wins the tie."),
    S(bullets_low("Slide 37: designated port", [
        "Each broadcast domain has a single designated port",
        "It is the port reporting the minimum-cost path to the root for that LAN",
        "ONLY designated ports and root ports remain active!",
        "Slide 41: a switch with no designated port forwards nothing at all. Its root port is blocked too"]),
      "Designated port. Each broadcast domain has a single designated port: the port reporting the minimum-cost path to the root switch for that domain. "
      "And now the key sentence: only designated ports and root ports remain active. Everything else is blocked. And slide forty-one adds a detail that matters in the exam: if a switch has no designated port, there is no forwarding at all, so you block its root port too.", exam="Active = root ports + designated ports only"),
    S(custom("Port roles at a glance", p_ports_summary),
      "Let's summarize the three roles. A root port: one per non-root switch, towards the root. A designated port: one per LAN, the best on that LAN. A blocked port: all the rest, no forwarding, but it still listens to BPDUs. "
      "Remember the difference: the root port is where a switch sends towards the root. The designated port is where a LAN sends towards the root."),
]

# ---- Example and BPDU
SCENES += [
    S(slide_image(L3, 35, "Eight switches S1 to S8, joined by LAN segments. Protocol: 1. pick a root. 2. each switch picks a root port.", "Slide 35: example network"),
      "Let's see the lecture's example, on slides thirty-five to thirty-eight. Eight switches, S one to S eight, joined by thick LAN segments. There are cycles, so there is redundancy. "
      "The protocol: one, pick a root. Two, each switch picks a root port.",
      chapter="Example and BPDUs"),
    S(slide_image(L3, 36, "S1 is the root (lowest ID). Arrows mark root ports. The inset is the spanning tree of switches.", "Slide 36: root and root ports"),
      "Slide thirty-six: S one has the lowest ID, so it is the root. Each other switch picks its root port, shown by an arrow towards the segment on its path to the root. The pink inset is the resulting spanning tree of the switches: one on top, with children two, four, five, six and seven. Three hangs under two, and eight under five. "
      "The dotted lines are attachments that were not chosen as root ports."),
    S(slide_image(L3, 38, "Red X: blocked ports. S3 and S6 forward nothing. Forwarding tree: 1 over 2, 4, 5, 7, and 8 under 5.", "Slide 38: designated ports"),
      "Slide thirty-eight adds the designated ports. The red crosses mark the blocked ports: both ports of S three, the top port of S seven, and both ports of S six. S three and S six are not the best switch for any LAN segment, so they forward nothing. The yellow note says it: S three and S six forward nothing. "
      "The forwarding tree in the pink inset is smaller than the spanning tree of switches: one, with children two, four, five and seven, and eight under five. So the spanning tree of the switches and the final forwarding tree are not the same. The forwarding tree drops the switches that are not designated anywhere.", ),
    S(bullets("Slide 39: requirements", [
        "Each switch has a unique identifier",
        "Every port on every switch has a unique ID too: switch ID + port number is globally unique",
        "(In some exams the port numbers are given: 'clockwise from 12 o'clock')"]),
      "What does the protocol require? Each switch has a unique identifier. And a unique port identifier for every port on every switch. Switch ID plus port number is a globally unique ID for every port. "
      "That's what makes the last tie-breaker work. Some exams state a convention for numbering the ports, for example clockwise starting from twelve o'clock. Then port numbers decide ties that nothing else decides."),
    S(custom("Slide 40: the BPDU", p_bpdu),
      "How is it implemented? Each switch keeps pumping a single message: my root ID, my cost to root, my ID. This message is the BPDU, the Bridge Protocol Data Unit. "
      "When it receives one, a switch updates two variables. My root ID: the lowest seen so far. My cost to root: the lowest cost received towards my root, plus the link cost. Ties are broken by ID. The slide says it in one line: that's enough, the best switch wins, and it knows it!"),
    S(custom("A BPDU in action", p_bpdu_ex(0)),
      "Here's a tiny example with numbers. Switch S eight believes it is the root, so its my root ID is eight and its cost is zero. Switch S one sends the BPDU: root one, cost zero, sender S one. The link has cost one."),
    S(custom("A BPDU in action", p_bpdu_ex(1)),
      "S eight reads it. Root one is lower than eight, so it adopts one as the root. Its cost is zero plus the link cost one, which is one. The port the message came in on becomes its root port, and now S eight sends BPDUs saying: root one, cost one, sender S eight."),
    S(custom("Slide 41: forwarding and blocking", p_blocking),
      "Slide forty-one: forwarding and blocking states. One: only root and designated ports are active for data forwarding. Other ports are in the blocking state: no forwarding. If a switch has no designated port, there is no forwarding at all, and you block the root port too. "
      "Two: all ports, both blocking and active, send BPDU messages. That allows adjusting to changes in the network."),
    S(slide_image(L3, 42, "Message format: (sender ID, root=its believed root, dist=its cost to the root). S1 announces (S1, root=S1, dist=0).", "Slide 42: protocol execution"),
      "Slide forty-two shows the protocol executing on the same network. The root, S one, sends messages: S one, root equals S one, distance zero, to all its neighbours. S six and S four reply with their own messages: sender S six, root equals S one, distance one. "
      "The format of each message is: sender ID, the root it believes in, and its distance to that root. A dark red cross blocks one of S six's ports. And all this is just the BPDU, repeated by every switch on every port."),
]
SCENES += pause_question(
    "Which ports forward DATA frames?",
    ["All ports of all switches", "Root ports and designated ports", "Only designated ports", "Only root ports"], 1,
    "Only root ports and designated ports are active. Blocked ports still send and listen to BPDUs, but no data.",
    "Check yourself. Which ports forward data frames? A: all ports of all switches. B: root ports and designated ports. C: only designated ports. Or D: only root ports.",
    "The answer is B. Root ports and designated ports are active. All other ports are in the blocking state: no data, but they still send and listen to BPDUs. One detail: a switch that has no designated port forwards nothing at all.")

# ---- Exam recipe
SCENES += [
    S(bullets_low("The exam question, every time", [
        "Question 1 of EVERY exam: a big figure with LANs (thick bars), switches S1...S11 (squares), a router R0, hosts, DNS and DHCP servers",
        "Item 1 (6 points): 'How many spanning trees does STP build? Draw them and mark the root of each'",
        "Item 2 (3 points): 'A switch is replaced by a new switch S12. Do the trees change? Draw the updated trees and mark the roots'",
        "Older exams: a switch FAILS; an edge weight changes; 'what do the STP messages contain?'",
        "Conventions: all costs are 1; standard STP (lowest ID is root); R0 does not take part in STP"]),
      "Now the most valuable part of this video. Every exam has a question one built on a big figure, and it starts, every time, with STP. Item one, worth six points: how many spanning trees does STP build? Draw them and mark the root of each. "
      "Item two, worth three points: a switch is replaced by a new switch, S twelve. Do the trees change? Draw the updated trees and mark the roots. Older exams used a failing switch or a changed edge weight instead. "
      "The conventions are always: all costs are one, standard STP with the lowest ID as root, and the router R zero does not take part in STP.",
      chapter="Exam: how many spanning trees?", pause=1.0),
    S(custom("The five-step recipe", p_stp_steps),
      "Here is the five-step recipe. One: split the figure at the router. Two: the root of each side is its lowest switch ID. Three: compute the distance to the root of every switch. "
      "Four: find each switch's root port, then the designated switch of every LAN. Five: draw the tree with LANs and switches as nodes, leaving out switches that forward nothing. We'll do it now, slowly, on the 2025 Moed A figure."),
    S(custom("Step 1: split at the router", p_exam_stp('raw', "Switches S1 to S11, LANs A to M. R0 is a router: it is attached to LANs A and H, but it is NOT a switch and does not run STP.", cut=True)),
      "Here is the figure again. Step one: R zero is a router, not a switch. It's attached to LAN A on the left and LAN H on the right, but it doesn't forward frames between them at layer two, and it takes no part in STP. So, STP runs separately on each side. "
      "The left side has switches S one to S six and LANs A to G. The right side has S seven to S eleven and LANs H to M. How many trees? One tree per side: two spanning trees. That is the answer to the first half of the question: two.", exam="R0 splits the network: one tree per side"),
    S(custom("Step 2: the roots", p_exam_stp('roots', "Left side: S1 to S6, the lowest ID is S1. Right side: S7 to S11, the lowest ID is S7. Roots in orange.")),
      "Step two: the roots. On the left, the lowest ID among S one to S six is S one. On the right, among S seven to S eleven, it is S seven. So the two roots are S one and S seven. Mark them on your drawing."),
    S(custom("Step 3: distances to the root", p_exam_stp('dist', "Distance = number of hops from the root (all costs 1). S1: 0. S3, S4, S6 share a LAN with S1: 1. S2, S5: 2.", notes=True)),
      "Step three: distances. The root has distance zero. A switch that shares a LAN with the root is at distance one. On the left, S three shares LAN F with S one, S four shares LAN A, and S six shares LAN G, so all three are at distance one. "
      "S two and S five are not on a LAN of S one. S two shares LAN B with S three and S four, so its distance is two. S five shares LAN E with S three and S six, so also two. "
      "On the right, S eight, S ten and S eleven share LANs with S seven, so they're at distance one, and S nine, which touches only S eight, S ten and S eleven, is at two."),
]
rep_left = lan_report(STPR, EXAM_SW, set(STPR['comps'][0]))
rep_right = lan_report(STPR, EXAM_SW, set(STPR['comps'][1]))
SCENES += [
    S(custom("Step 4a: designated switch of every LAN, left side", p_exam_stp('dist', "On each LAN: lowest distance wins; tie: lowest ID. Example, LAN B: S3 (1), S4 (1), S2 (2): a tie between S3 and S4, so S3.", notes=True, report=rep_left)),
      "Step four. For every LAN, list the switches attached, with their distances, and pick the lowest distance. If there is a tie, the lowest ID wins. The table shows it. LAN A: S one at zero beats S four at one. LAN B: S three and S four both have distance one, and S two has two. A tie between three and four, and the lower ID, S three, wins. "
      "LAN C and D: S two and S five both have distance two, and S two wins. LAN E: S three and S six both at one, S three wins. LAN F and G: S one wins."),
    S(custom("Step 4b: designated switch of every LAN, right side", p_exam_stp('dist', "Right side. LAN H: S8 (1), S11 (1), S9 (2): S8 wins the tie. LAN J: S10 (1) beats S9 (2). LAN I touches only S11.", notes=True, report=rep_right)),
      "The right side. LAN K, L and M touch the root S seven, so S seven wins all three. LAN H: S eight and S eleven tie at one, and S nine is at two. S eight wins by its lower ID. LAN J: S ten at one beats S nine at two. LAN I has only one switch attached, S eleven, so S eleven wins by default."),
    S(custom("Step 4c: root ports and the roles of every port", p_exam_stp('roles', "Every switch port is root (R), designated (D) or blocked (x). Root port of S2: LAN B (towards S3).", roles=True, notes=True)),
      "Now give every port a role. A switch's port on a LAN where it was the winner is designated: D. The port that points towards the root, on the path of minimum distance, is the root port: R. Every other port is blocked. "
      "For example, S two has its root port on LAN B, towards S three, and is designated on C and D. S three beats S four for the root port because S three has the lower ID among the two neighbours at distance one. Look at S four. Its root port is on A. On B it lost to S three. So S four has no designated port at all. "
      "S five and S six, on the left, and S nine on the right, are in the same situation. They forward nothing, and their root ports are blocked too."),
    S(custom("Active ports of the final tree", p_exam_stp('final', "Solid = active ports. S4, S5, S6, S9 have no designated port: they forward nothing (grey).", roles=True)),
      "Here are the active ports, solid blue, and the blocked ones, dashed. S four, S five, S six and S nine are greyed: no designated port, so no forwarding. This is exactly the picture that you used in video six for the UDP messages. Everything fits together: STP tells you which ports forward, and the switch learning of video six runs on top of those ports."),
    S(custom("Step 5: draw the tree, left side", p_tree_scene(STPR, EXAM_SW, 1, 'A', "Root S1 (orange). Its designated LANs: A, F, G. S3 hangs under F (its root port is on F), and has E and B below. S2 hangs under B, with C and D below. R0 is attached to A but is not part of the tree.")),
      "Step five: draw the tree. The recommended form, from the 2025 solution: LANs and switches are the nodes. Start with the root S one. Below it, the LANs where it is designated: A, F and G. Under LAN F, the switch whose root port is on F: S three. S three is designated on E and B. Under B hangs S two, whose root port is on B, and it is designated on C and D. "
      "S four, S five and S six do not appear, because they forward nothing. R zero is attached to LAN A, but it isn't part of the tree. That is the first tree.", exam="Draw LANs AND switches as nodes; mark the root"),
    S(custom("Step 5: draw the tree, right side", p_tree_scene(STPR, EXAM_SW, 7, 'H', "Root S7 (orange). It is designated on M, K, L. S11 hangs under M (designated on I), S10 under K (designated on J), S8 under L (designated on H). S9 forwards nothing.")),
      "The second tree. The root is S seven, designated on M, K and L. Under M, S eleven, which is designated on I. Under K, S ten, designated on J. Under L, S eight, designated on H, where R zero is attached. S nine forwards nothing and is left out. "
      "So the answer to item one: two spanning trees, with roots S one and S seven."),
]
SCENES += pause_question(
    "In the 2025 Moed A figure, why does S4 appear in neither tree?",
    ["It has the highest ID", "It is attached to the router", "It is not designated on any LAN, so it forwards nothing", "It has a failed link"], 2,
    "S4 is at distance 1 on both of its LANs, but S1 wins A and S3 wins B. A switch with no designated port forwards nothing.",
    "Check yourself. In the 2025 Moed A figure, why does S four appear in neither tree? A: it has the highest ID. B: it is attached to the router. C: it is not designated on any LAN, so it forwards nothing. Or D: it has a failed link.",
    "The answer is C. S four lost the designated election on both of its LANs: S one won LAN A, and S three won LAN B. A switch with no designated port forwards nothing, and its root port is blocked too.")

# ---- Replacement
SCENES += [
    S(custom("Item 2: S7 is replaced by S12", p_exam_stp('raw', "S7 is replaced by a new switch S12, plugged into the same LANs (M, K, L). Only its ID changed: 12 is higher than S11.", SW=SW12, res=STP12)),
      "Item two. The network manager replaces S seven with a new switch, S twelve. S twelve is plugged into the same LANs as S seven was: M, K and L. The only thing that changed is the ID. And twelve is larger than every other ID. "
      "Do the trees change? The procedure is exactly the same: run all five steps again, on the new network. But you can be smart about where to look.",
      exam="Replace a switch by S12: redo STP on that side"),
    S(bullets("Replacement: what to expect", [
        "The new switch S12 has the HIGHEST ID: it loses every tie",
        "If it replaces the ROOT: a new root is elected (the next-lowest ID) and its side is recomputed from scratch",
        "If it replaces another switch: the tree may still change, because IDs decide ties (designated switch of a LAN, root port)",
        "The OTHER side of R0 does not change at all",
        "Always redraw the affected side and mark its root"]),
      "Here is what to expect. S twelve has the highest ID, so it loses every tie. If it replaces the root, a new root is elected, the next lowest ID, and that side is recomputed from scratch. "
      "If it replaces some other switch, the tree may still change, because IDs decide ties. And the other side of the router does not change at all. Whatever you expect, redraw the affected side and mark its root."),
    S(custom("Redo, right side: new root S8", p_exam_stp('dist', "Right side without S7: IDs 8, 9, 10, 11, 12. The root is S8. S9, S11 and S12 are at distance 1, S10 at distance 2.", SW=SW12, res=STP12, notes=True, report=lan_report(STP12, SW12, set(STP12['comps'][1])))),
      "Let's redo the right side. The switches are now S eight, nine, ten, eleven and twelve. The lowest ID is S eight: S eight is the new root. Distances: S eight shares LAN H with S nine and S eleven, so they are at one. It shares LAN L with S twelve, so S twelve is at one. S ten shares J with S nine and K with S twelve, so it's at two. "
      "Designated switches: LAN H: S eight. LAN L: S eight beats S twelve. LAN J: S nine at one beats S ten at two. LAN K: S twelve at one beats S ten. LAN M: S eleven and S twelve tie at one, and S eleven wins by its lower ID. LAN I: S eleven."),
    S(custom("Redo, right side: the new tree", p_tree_scene(STP12, SW12, 8, 'H', "New root S8, designated on H and L. S9 and S11 hang under H; S12 under L. S9 is designated on J, S11 on I and M, S12 on K. S10 forwards nothing.")),
      "The new tree. Root S eight, designated on H and L. Under H hang S nine, designated on J, and S eleven, designated on I and M. Under L hangs S twelve, designated on K. S ten now forwards nothing. "
      "So yes, the trees change. The right tree has a new root, S eight, and a different shape. The left tree does not change. That matches the official solution: S twelve hanging under the new tree, root S eight."),
    S(custom("Replacing a non-root switch also changes things", p_exam_stp('final', "Here S3 (left side) is replaced by S12. The root is still S1, but S4 now wins LAN B and S6 wins LAN E. S12 forwards nothing.", SW=SW3, res=STP3, roles=True)),
      "Here is a different replacement, to show that it isn't only about the root. Suppose S three is replaced by S twelve. The root is still S one, but S three used to win LAN B and LAN E on ties. Now S twelve loses those ties: S four wins LAN B, and S six wins LAN E. "
      "S twelve is left with no designated port, so it forwards nothing. The tree changed even though the root didn't."),
    S(custom("Drill: roots in the official solutions", p_drill),
      "Here are the roots in four official solutions, so that you can check yourself on the exam figures. 2025 Moed A: roots S one and S seven, and after replacing S seven, the root is S eight. 2025 Moed B: roots S six and S one, and after replacing S one, S two. "
      "2023 Moed A: roots S seven and S one, and replacing S one gives S two. 2023 Moed B: roots S seven and S one, and replacing S seven gives S eight. Notice the pattern: the replaced root is succeeded by the next-lowest ID."),
]
fail_s4 = run_stp({k: v for k, v in EXAM_SW.items() if k != 4})
fail_s1 = run_stp({k: v for k, v in EXAM_SW.items() if k != 1})
assert fail_s4['dp']['B'] == 3 and min(fail_s1['comps'][0]) == 2
SCENES += [
    S(bullets_low("Older variants", [
        "A switch FAILS: remove it and rerun the five steps. The root failed: new root. It forwarded nothing (S4, S5, S6 here): no change",
        "A failure can DISCONNECT LANs: check whether there are now more components (more trees)",
        "An edge weight rises (2019 Moed A): add up port costs instead of counting hops",
        "STP messages (2020 Moed B): sent by switches to neighbouring switches, carrying (root ID, cost to root, sender ID)"], size0=40),
      "Older exams used other changes. A switch fails: remove it and rerun the five steps. In our figure, if S four, S five or S six fail, nothing changes, because they forwarded nothing. If S one, the root, fails, S two becomes the root of the left side, and the tree is recomputed. "
      "A failure can also disconnect LANs, so check whether the picture splits into more components, and then there is more than one tree. If an edge weight rises, replace hop counting by the sum of port costs. "
      "And the 2020 Moed B asked: what do the STP messages contain? They are sent by switches, to the neighbouring switches, and carry the root ID, the cost to the root, and the sender's ID."),
]

# ---- Recitation example
SCENES += [
    S(custom("Recitation 5: a seven-switch example", p_rec(0, "Seven switches 0-6 (circles) and five LANs A-E (green). Switch 0 has the lowest ID, so it is the root.")),
      "Recitation five has a complete worked example on a smaller network, with seven switches, numbered zero to six, and five LANs, A to E. Switch zero has the lowest ID, so it is the root. Let's run STP on it. "
      "This example is useful because the recitation also solves it with a second method that many people find faster.",
      chapter="Worked example: Recitation 5"),
    S(custom("Recitation 5: step 1 and 2", p_rec(1, "Switch 0 sends HELLO(root 0, cost 0, sender 0) on A and B. Switches 1, 2, 4, 5 hear it: distance 1. Switch 0 is designated on A and B.", notes=True)),
      "Switch zero sends its HELLO, which is the BPDU, on LANs A and B: root zero, cost zero. Switches two, one, four and five hear it, and each sets root zero, with distance one. Since switch zero is the root, it is the designated switch on A and on B. "
      "Remember the note on the slide: the root port is where a switch sends towards the root, and the designated port is where a LAN sends towards the root."),
    S(custom("Recitation 5: LAN C", p_rec(2, "LAN C: switches 1, 2, 4 and 6. Switch 6 learns root 0 with distance 2. On C, switches 1, 2, 4 all have distance 1: lowest ID wins, so switch 1 is designated on C.", notes=True)),
      "Now LAN C. Switches one, two, four and six send HELLOs on C. Switches one, two and four already know the root with cost one, so they learn nothing new. Switch six updates its root to zero, with distance two. "
      "Who is designated on C? The comparison order is: one, cost to root; two, switch ID; three, port ID. Switches one, two and four tie on cost, so the lowest ID wins: switch one is designated on C."),
    S(custom("Recitation 5: LANs D and E", p_rec(3, "LAN D: switches 3, 4, 5. Switch 3 learns distance 2. Switch 4 beats 5 (same distance, lower ID). LAN E: switches 3 and 6 tie at 2: switch 3 wins.", notes=True)),
      "LAN D has switches three, four and five. Switch three learns the root with distance two. Switches four and five both have distance one, and four has the lower ID, so switch four is designated on D. "
      "LAN E has switches three and six. They are both at distance two, and three has the lower ID, so switch three is designated on E."),
    S(custom("Recitation 5: roles of all ports", p_rec(4, "R = root port, D = designated port, x = blocked. Switches 2, 5 and 6 have no designated port: they forward nothing.", notes=True, roles=True)),
      "Now mark all the ports. Switch zero is designated on A and B. Switch one: root port on B, designated on C. Switch four: root port on B, designated on D, blocked on C. Switch three: root port on D, designated on E. "
      "Switch two has its root port on A, and is blocked on C. Switch five has its root port on B, and is blocked on D. Switch six has its root port on C and is blocked on E. "
      "Those three have no designated port."),
    S(custom("Recitation 5: the final tree", p_rec(5, "Disable the ports that are neither root nor designated, and the switches that forward nothing. Final tree: A - 0 - B, B - 1 - C, B - 4 - D, D - 3 - E.", roles=True, active=True)),
      "Disable the ports that are neither root nor designated, and switches that forward nothing. The final tree: LAN A, switch zero, LAN B; then LAN B, switch one, LAN C; LAN B, switch four, LAN D; and LAN D, switch three, LAN E. "
      "Five LANs, four switches, no loops. That is exactly the form the exam solutions use."),
    S(custom("Recitation 5: the alternative method", p_rec(5, "Alternative method (slides 46-49): start with the LANs. Add the root and its LANs (A, B). Go to the next unconnected LAN (C): connect it through the switch with the lowest distance, ties by ID. Repeat for D, E.", roles=True, active=True)),
      "The recitation also shows an alternative method that starts with the LANs. Draw all the LANs. Add the root with its LANs. Then go to the next unconnected LAN, here C, and connect it through the switch with the lowest distance to the root, with ties broken by ID. That's switch one. Then connect D and E the same way. "
      "When all LANs are connected, you are done. It gives the same answer, with less bookkeeping, but be careful to compute distances correctly."),
    S(custom("Recitation 5: what if switch 0 crashes?", p_rec(6, "Switch 0 fails: switch 1 becomes the root. Switch 2 replaces 0 on LAN A, switch 6 replaces 3 on E. Switch 4 uses its port on B or C: equal distance, lower port number wins.", res=REC_F, SW=REC_FSW, roles=True, active=True)),
      "What if switch zero crashes? The next lowest ID, switch one, becomes the root. Switch two is now alone on LAN A, so it replaces switch zero there. Switch six, at distance one from the new root, replaces switch three on E. "
      "And switch four has two equally good routes to the root, so the lower port number decides which one is its root port. The recitation also shows that if switch one crashes instead, switch two simply replaces it on LAN C. The method is always the same: rerun the rules on what remains."),
    S(bullets("Recitation 5: the exam-style question", [
        "A previous exam network with LANs (bars), end nodes (small letters) and switches (numbers)",
        "Run STP with the dotted links disconnected, then again with them connected (answer: no change)",
        "Mark the root(s), the disabled ports or switches, and the parent (root) ports",
        "Then: after a long time, every end node has sent to every other. Fill the switching table of switch 1 and of switch 2"]),
      "The recitation ends with a question from a previous exam. You run STP twice, once with some dotted links disconnected, and once with them connected, and mark the roots, the disabled ports, and the root ports. In that question, connecting the dotted links changed nothing. "
      "Then you fill in the switching tables of two switches, after all the end nodes have talked to all the others. That second part uses video six: along the tree, each switch's entry for a host is the port towards that host. I suggest solving it from the PDF after this video."),
]

SCENES += [
    S(bullets("Common mix-ups", [
        "R0 is a router: it is NOT in the tree and does not connect the two sides. One tree per side",
        "The root is the lowest ID, not the highest, not the 'most connected' switch",
        "Root port (one per switch, towards the root) is not the same as designated port (one per LAN, towards the root)",
        "A switch with no designated port forwards nothing: draw it out of the tree",
        "A replaced switch gets a HIGHER ID: redo the protocol; do not assume nothing changes",
        "Order of tie-breaks: cost, then switch ID, then port ID"]),
      "Let's list the common mix-ups. R zero is a router: it is not in the tree, and there is one tree per side. The root is the lowest ID. The root port is one per switch, the designated port is one per LAN, and they are different. "
      "A switch with no designated port forwards nothing, so draw it out. A replaced switch gets a higher ID, so redo the protocol. And the order of tie-breaks is: cost, then switch ID, then port ID.", chapter="Summary"),
    S(bullets("Summary", [
        "STP turns any network into a loop-free tree by blocking some ports. The cables stay, for redundancy",
        "1. Root: the switch with the lowest ID (flood the lowest ID seen)",
        "2. Each switch's distance and root port: distributed Bellman-Ford, dist(v) = min( dist(u) + cost )",
        "3. Each LAN's designated port: lowest distance, then lowest switch ID, then lowest port ID",
        "Only root ports and designated ports forward. Switches exchange BPDUs: (root ID, cost to root, sender ID)",
        "Exam: split at R0, find roots, distances, designated switches; draw LANs and switches; redo after replacing a switch"]),
      "Summary. STP turns any network into a loop-free tree by blocking some ports. The cables stay for redundancy. Step one: the root is the switch with the lowest ID. Step two: each switch's distance and root port, using distributed Bellman-Ford. "
      "Step three: each LAN's designated port, the lowest distance, then the lowest switch ID, then the lowest port ID. Only root ports and designated ports forward. The switches exchange BPDUs, carrying the root ID, the cost to the root, and the sender's ID. "
      "In the exam: split at R zero, find the roots, the distances and the designated switches, draw LANs and switches, and redo it after replacing a switch."),
    S(bullets("Answer from memory before video 8", [
        "1. State the three steps of STP and what each one computes",
        "2. Which port is the root port, which is the designated port? Which ports forward data?",
        "3. In a figure with a router R0 splitting the switches into two sides, how many spanning trees are there? What happens to them when the root of one side is replaced by S12?",
        "Then redo the 2025 Moed A figure from scratch, and check against the official solution"]),
      "Before you start video eight, close your notes and answer these questions from memory. Then redo the 2025 Moed A figure from scratch and check it against the official solution. "
      "In the next video, we leave the link layer and move up to the network layer: IP addresses, and how your laptop gets one. See you there."),
]

QUESTIONS = [
    {"q": "How is the root switch chosen in STP?",
     "options": ["The switch with the most ports", "The switch with the lowest ID", "The switch with the highest ID", "The switch closest to the router"],
     "answer": 1, "explain": "Every switch announces the lowest ID it has seen, so everybody ends up agreeing on the lowest ID."},
    {"q": "What is the Bellman-Ford rule used for the distance of a non-root switch v?",
     "options": ["dist(v) = max over neighbours u of dist(u)", "dist(v) = min over neighbours u of (dist(u) + link cost)", "dist(v) = number of ports of v", "dist(v) = ID of its parent"],
     "answer": 1, "explain": "The root has distance 0. Every other switch takes the minimum of (neighbour distance + link cost). The neighbour that gave the minimum is the parent."},
    {"q": "What does 'self-stabilizing' mean for STP?",
     "options": ["It never needs messages", "It reaches the correct tree from any starting state, for example after a failure", "It only works if all switches start together", "It makes the root never change"],
     "answer": 1, "explain": "Bellman-Ford works regardless of initial distances and asynchronously, so wrong information is overwritten by right information."},
    {"q": "On a LAN with switches S3 (distance 2), S5 (distance 1) and S9 (distance 1), who is the designated switch?",
     "options": ["S3", "S5", "S9", "None: the LAN is blocked"],
     "answer": 1, "explain": "Lowest distance wins; S5 and S9 tie at 1, and the lower ID, S5, wins."},
    {"q": "Which ports forward data frames?",
     "options": ["All ports", "Root ports and designated ports only", "Designated ports only", "Blocked ports only"],
     "answer": 1, "explain": "All others are blocking. A switch with no designated port forwards nothing at all (its root port is blocked too)."},
    {"q": "What does a BPDU contain?",
     "options": ["(source MAC, destination MAC, data)", "(my root ID, my cost to root, my ID)", "(IP address, subnet mask)", "(port number, TTL)"],
     "answer": 1, "explain": "The Bridge Protocol Data Unit carries the root the sender believes in, the sender's cost to that root, and the sender's own ID."},
    {"q": "(Like 2025 Moed A, Q1 item 1.) An exam figure has switches S1-S6 on one side of router R0 and S7-S11 on the other. How many spanning trees does STP build, and what are the roots?",
     "options": ["One tree, root S1", "Two trees, roots S1 and S7", "Two trees, roots S6 and S11", "Eleven trees"],
     "answer": 1, "explain": "R0 is a router and does not take part in STP, so each side builds its own tree, rooted at its lowest ID.", "exam": True},
    {"q": "(Like 2025 Moed A, Q1 item 2.) The root S7 of the right-hand side is replaced by a new switch S12 (same LANs). The right side has S8, S9, S10, S11. What happens?",
     "options": ["Nothing changes", "A new tree: the root becomes S8", "The root becomes S12", "The two sides merge into one tree"],
     "answer": 1, "explain": "S12 has the highest ID, so S8 is the lowest and becomes the root. The right side is recomputed; the left side does not change.", "exam": True},
    {"q": "(Exam style.) Two neighbours of switch X give it the same distance to the root. How does X choose its root port?",
     "options": ["Randomly", "The neighbour with the lower ID wins; if it is still tied, the lower port ID", "The neighbour with the higher ID", "X blocks both"],
     "answer": 1, "explain": "Tie-break order: cost to root, then (switch) ID, then port ID.", "exam": True},
    {"q": "(Exam style.) In an exam figure, a switch is the root of its side and fails. What must you do?",
     "options": ["Nothing: the tree is unchanged", "Remove it, elect the next-lowest ID as root and redo the five steps; check whether LANs become disconnected", "Replace it by the highest ID", "Make the router the new root"],
     "answer": 1, "explain": "STP is self-stabilizing: run the same rules on the remaining network. Also check whether the failure disconnects part of the network.", "exam": True},
    {"q": "Run STP by hand on a small network of your choice (for example the 7-switch network of Recitation 5) and describe, in order, what you compute.",
     "open": True,
     "explain": "1. Root = lowest switch ID. 2. Distance of every switch to the root (neighbour distance + port cost), and its root port (lowest total cost; tie: lower neighbour ID, then lower port). 3. For every LAN the designated switch: lowest distance, tie lowest switch ID, then port ID. 4. Mark ports R / D / blocked; a switch with no designated port forwards nothing. 5. Draw the tree with LANs and switches as nodes. For the Recitation 5 network: root 0, designated 0 on A and B, 1 on C, 4 on D, 3 on E."},
    {"q": "(Like 2023 Moed A / 2025 Moed A, Q1 items 1-2.) Explain how you answer 'how many spanning trees are built, and what happens if switch S7 is replaced by S12?'",
     "open": True,
     "explain": "Split the figure at the router R0 (it does not run STP): one tree per side. On each side the root is the lowest switch ID. Compute distances, root ports and designated switches and draw each tree (LANs and switches as nodes, mark the root). For the replacement: S12 has the highest ID, so it loses every tie; if S7 was the root, the next-lowest ID becomes the root of that side and the side is recomputed (the other side is unchanged); if it was not the root, redo the designated and root port elections, since ties may now go the other way. Redraw and mark the roots."},
]

EXAM_FOCUS = [
    "Question 1 of EVERY exam, item 1: how many spanning trees (one per side of R0) and their roots (lowest ID). Draw them with LANs AND switches as nodes.",
    "Item 2 of every exam: a switch is replaced by S12 (highest ID) or fails: redo the five steps on that side only; a new root if the root was replaced.",
    "Rules to recite: root = lowest ID; distance = hops (or sum of port costs); designated switch per LAN = lowest distance, then lowest switch ID, then port ID; only root and designated ports forward.",
    "A switch that is designated on no LAN forwards nothing and is left out of the drawn tree.",
]

EXAM_PRACTICE = [
    "2025 Moed A, Question 1 items 1-2 (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf (the worked example in this video)",
    "2025 Moed B, Question 1 items 1-2 (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf (roots S6 and S1; S1 replaced by S12)",
    "2023 Moed A, Question 1 items 1-2 (exam/67594_2023_1_1_1.pdf); solution: exam/exam - solved/Exam_2023A_-_solution.pdf (S1 replaced by S12)",
    "2023 Moed B, Question 1 items a-b (exam/67594_2023_1_2_1.pdf); solution: exam/exam - solved/Exam 2023B - solution (1).pdf (S7 replaced by S12)",
    "2024 Moed A and Moed B, Question 1 items 1-2 (exam/67594_2024_2_1_1.pdf, exam/67594_2024_2_2_1.pdf)",
    "Failures and edge weights: 2017 Moed B (67594_2017_1_2_1.pdf), 2018 Moed A (67594_2018_1_1_1.pdf, S4 then S1 fail), 2019 Moed A (67594_2019_1_1_1.pdf, edge weights 5), 2019 Moed B (67594_2019_1_2_1.pdf, S3 / S8 fail), 2020 Moed B (67594_2020_1_2_1.pdf, STP message contents)",
    "Recitation 5 (Recitations/Recitation 5.pdf): the seven-switch STP example, switch 0 and 1 failures, and the previous-exam question at the end",
]

CHEATSHEET = [
    "STP goal: keep all cables (redundancy), but make the ACTIVE topology a tree by blocking ports. Standard: IEEE 802.1D; messages: BPDUs.",
    "Step 1, root: the switch with the LOWEST ID (each switch floods the lowest ID it has seen).",
    "Step 2, distances (distributed Bellman-Ford): dist(root) = 0; dist(v) = min over neighbours u of (dist(u) + port cost); the minimising neighbour is the parent. Self-stabilizing.",
    "Step 3, LANs: ONE designated port per LAN = lowest distance, tie lowest switch ID, then lowest port ID.",
    "Root port: one per non-root switch, towards the root. Default port cost 1 (can be set to steer paths).",
    "Only root ports and designated ports forward data. A switch with no designated port forwards nothing at all.",
    "BPDU = (my root ID, my cost to root, my ID), sent on every port, also by blocked ports (so changes are noticed).",
    "Exam: R0 is a router and does NOT run STP: one tree per side. Draw LANs and switches as nodes, mark each root.",
    "Replacement by S12 (highest ID): S12 loses all ties. If the root is replaced, the next-lowest ID is the new root. Redo that side only.",
    "Failed switch: remove and rerun; a failed root gives a new root; check if LANs get disconnected. Edge weights: sum port costs instead of hops.",
]
