from engine import *

L4 = "lectures/4 IP.pptx.pdf"

VIDEO = {
    "id": "v08-joining-a-network",
    "number": 8,
    "lecture": 4,
    "lecture_title": "IP",
    "title": "Joining a network: IP addresses, subnets, DHCP, ARP",
    "subtitle": "How your laptop gets an address, how networks are cut into subnets, and how a packet crosses a router",
    "source": "Lecture 4, slides 4-26, 69-73",
    "recitation": "Recitation 6 (Layer 3)",
}

# ---------------- helpers ----------------
_engine_box = box
def box(d, xy, text="", fill=LIGHT, outline=(51, 65, 85), size=34, color=INK, bold=False, radius=18, width=3):
    """Like the engine box, but keeps explicit newlines in the text."""
    if chr(10) not in text:
        return _engine_box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=radius, width=width)
    _engine_box(d, xy, "", fill=fill, outline=outline, radius=radius, width=width)
    center_text(d, (xy[0] + xy[2]) / 2, (xy[1] + xy[3]) / 2, text, size, color, bold)

def fit(d, text, maxw, size, bold=False, mono=False):
    while size > 14 and d.textlength(text, font=font(size, bold, mono=mono)) > maxw:
        size -= 1
    return font(size, bold, mono=mono)

def tbl(d, x, y, widths, header, rows, rh=62, size=28, upto=None, fills=None, hdr=PURPLE):
    cx = x
    for w, h in zip(widths, header):
        d.text((cx + 10, y), h, font=fit(d, h, w - 16, size, True), fill=hdr)
        cx += w
    y += rh - 6
    d.line([(x, y), (x + sum(widths), y)], fill=DIM, width=2)
    n = len(rows) if upto is None else upto
    for i, r in enumerate(rows[:n]):
        top = y + 4 + i * rh
        if fills and fills[i]:
            d.rounded_rectangle([x - 6, top, x + sum(widths), top + rh - 6], radius=10, fill=fills[i][0], outline=fills[i][1], width=3 if (upto is not None and i == n - 1) else 1)
        cx = x
        for w, c in zip(widths, r):
            col = INK
            if isinstance(c, tuple):
                c, col = c
            if c in ("-", ""):
                c, col = "-", DIM
            d.text((cx + 10, top + (rh - 6 - size * 1.2) / 2), c, font=fit(d, c, w - 16, size), fill=col)
            cx += w
    return y + 4 + n * rh

def draw_bits(d, x, y, bits, colors, size=52, gap=34):
    f = font(size, mono=True)
    cw = d.textlength("0", font=f)
    for i, b in enumerate(bits):
        d.text((x + i * cw + (i // 8) * gap, y), b, font=f, fill=colors(i))
    return cw

def bits_of(a, b, c, e):
    return "".join(format(v, "08b") for v in (a, b, c, e))

# ---- three-LAN network (slides 6, 7, 9) ----
LANS = {
    "L": dict(rect=(80, 300, 640, 700), hosts=["223.1.1.1", "223.1.1.2", "223.1.1.3"], iface="223.1.1.4", sub="223.1.1.0/24", fill=PALE_PU, out=PURPLE),
    "R": dict(rect=(1280, 300, 1840, 700), hosts=["223.1.2.1", "223.1.2.2"], iface="223.1.2.9", sub="223.1.2.0/24", fill=PALE_TE, out=TEAL),
    "B": dict(rect=(560, 780, 1360, 995), hosts=["223.1.3.1", "223.1.3.2"], iface="223.1.3.27", sub="223.1.3.0/24", fill=PALE_OR, out=ORANGE),
}

def p_lans(mode="addr"):
    def p(d, im):
        rc = (960, 500)
        for k, L in LANS.items():
            x0, y0, x1, y1 = L["rect"]
            if mode in ("subnet", "detach"):
                d.rounded_rectangle(L["rect"], radius=26, fill=L["fill"], outline=L["out"], width=4)
            else:
                d.rounded_rectangle(L["rect"], radius=26, fill=(22, 30, 46), outline=DIM, width=2)
            names = L["hosts"] if mode != "bare" else ["host"] * len(L["hosts"])
            if k == "L":
                for i, n in enumerate(names):
                    by = 345 + i * 95
                    box(d, (110, by, 320, by + 70), n, size=28)
                    d.line([(320, by + 35), (355, by + 35)], fill=GREY, width=4)
                d.line([(355, 380), (355, 620)], fill=GREY, width=5)
                d.line([(355, 500), (430, 500)], fill=GREY, width=4)
                ib = (430, 470, 640, 530)
                link = [(640, 500), (875, 500)]
            elif k == "R":
                for i, n in enumerate(names):
                    by = 395 + i * 95
                    box(d, (1600, by, 1810, by + 70), n, size=28)
                    d.line([(1565, by + 35), (1600, by + 35)], fill=GREY, width=4)
                d.line([(1565, 430), (1565, 525 if len(names) == 2 else 620)], fill=GREY, width=5)
                d.line([(1490, 480), (1565, 480)], fill=GREY, width=4)
                ib = (1280, 450, 1490, 510)
                link = [(1045, 500), (1280, 500)]
            else:
                for i, n in enumerate(names):
                    bx = 620 + i * 470
                    box(d, (bx, 850, bx + 210, 920), n, size=28)
                    d.line([(bx + 105, 820), (bx + 105, 850)], fill=GREY, width=4)
                d.line([(725, 820), (1195, 820)], fill=GREY, width=5)
                d.line([(960, 745), (960, 820)], fill=GREY, width=4)
                ib = (855, 690, 1065, 745)
                link = [(960, 585), (960, 690)]
            if mode != "bare":
                box(d, ib, L["iface"], fill=CARD, outline=ORANGE, size=26, color=ORANGE, bold=True, radius=10)
            if mode == "detach":
                for pt in link:
                    pass
                mx, my = (link[0][0] + link[1][0]) // 2, (link[0][1] + link[1][1]) // 2
                d.line([(mx - 22, my - 22), (mx + 22, my + 22)], fill=RED, width=8)
                d.line([(mx - 22, my + 22), (mx + 22, my - 22)], fill=RED, width=8)
                lx = (x0 + x1) // 2
                ly = 650 if k != "B" else 955
                if k == "B":
                    center_text(d, lx, 955, L["sub"], 36, L["out"], True)
                else:
                    center_text(d, lx, ly, L["sub"], 36, L["out"], True)
            else:
                d.line(link, fill=GREY, width=5)
                if mode == "subnet":
                    lx = (x0 + x1) // 2
                    center_text(d, lx, 650 if k != "B" else 955, "subnet  " + L["sub"], 32, L["out"], True)
        circle(d, rc, 85, fill=CARD, outline=PURPLE, width=5, text="Router", size=34)
        if mode == "detach":
            d.ellipse([rc[0] - 85, rc[1] - 85, rc[0] + 85, rc[1] + 85], outline=RED, width=3)
    return p

def p_binary_basic(step):
    def p(d, im):
        ws = [128, 64, 32, 16, 8, 4, 2, 1]
        x0 = 330
        text_block(d, (100, 160), "An 8-bit group is a number from 0 to 255. Each position is worth a power of two.", 38, GREY)
        for i, w in enumerate(ws):
            x = x0 + i * 150
            box(d, (x, 300, x + 130, 380), str(w), fill=CARD, size=40, bold=True, color=CYAN)
        if step >= 1:
            bits = "11001000"
            for i, b in enumerate(bits):
                x = x0 + i * 150
                box(d, (x, 420, x + 130, 500), b, fill=(PALE_TE if b == "1" else (22, 30, 46)), outline=(TEAL if b == "1" else DIM), size=48, bold=True, color=(TEAL if b == "1" else DIM))
            center_text(d, 190, 460, "bits", 34, GREY)
        if step >= 2:
            box(d, (330, 580, 1550, 680), "128 + 64 + 8 = 200", fill=PALE_OR, outline=ORANGE, size=56, bold=True)
            text_block(d, (330, 730), "So 11001000 is the number 200: the first group of 200.23.16.0.", 40, INK, maxw=1300)
        if step >= 3:
            text_block(d, (330, 840), "An IPv4 address = four such groups = 32 bits. 223.1.1.1 is  11011111 00000001 00000001 00000001", 38, TEAL, maxw=1400)
    return p

def p_bits(step):
    def p(d, im):
        bits = bits_of(200, 23, 16, 0)
        x = 430
        col = lambda i: (CYAN if (step >= 1 and i < 23) else (ORANGE if step >= 1 else INK))
        draw_bits(d, x, 420, bits, col)
        cw = d.textlength("0", font=font(52, mono=True))
        for g, v in enumerate(["200", "23", "16", "0"]):
            center_text(d, x + g * (8 * cw + 34) + 4 * cw, 370, v, 40, GREY, True)
        center_text(d, 960, 215, "200.23.16.0/23", 70, PURPLE, True)
        if step >= 1:
            xe = x + 23 * cw + 2 * 34 + 0  # 23 bits: two full gaps passed
            d.line([(x, 500), (xe, 500)], fill=CYAN, width=6)
            xs = x + 23 * cw + 2 * 34 + 6
            d.line([(xs, 500), (x + 32 * cw + 3 * 34, 500)], fill=ORANGE, width=6)
            center_text(d, (x + xe) / 2, 560, "subnet part: first 23 bits", 36, CYAN, True)
            center_text(d, (xs + x + 32 * cw + 3 * 34) / 2, 560, "host part: last 9", 36, ORANGE, True)
        if step >= 2:
            box(d, (150, 680, 1770, 780), "Same subnet part = same subnet.   Host part = which device inside it.", fill=CARD, size=40, bold=True)
            box(d, (150, 820, 880, 940), "Number of addresses:\n2 to the power 9 = 512", fill=PALE_OR, outline=ORANGE, size=38, bold=True)
            box(d, (940, 820, 1770, 940), "Subnet mask (the 1s of the prefix):\n255.255.254.0", fill=PALE_PU, outline=PURPLE, size=38, bold=True)
    return p

def p_block27(step):
    def p(d, im):
        text_block(d, (100, 160), "Recap question: a host has address 192.168.12.110/27. Which subnet is it in?", 40, INK, True)
        # number line of blocks of 32
        xs = 130
        w = 340
        for i, s in enumerate([64, 96, 128]):
            x = xs + i * w + 30
            hit = (s == 96)
            box(d, (x, 330, x + w - 20, 470), f".{s} to .{s + 31}", fill=(PALE_TE if (hit and step >= 1) else CARD), outline=(TEAL if (hit and step >= 1) else DIM), size=38, bold=True)
        center_text(d, 960, 520, "blocks of 32 addresses (the last 5 bits are the host part)", 32, GREY)
        if step >= 1:
            text_block(d, (130, 590), "/27 = 27 network bits + 5 host bits, so 2 to the 5 = 32 addresses per block.", 38, INK, maxw=1650)
            text_block(d, (130, 650), "The blocks start at multiples of 32: 0, 32, 64, 96, 128 ...   110 falls in the block that starts at 96.", 38, INK, maxw=1650)
        if step >= 2:
            box(d, (130, 780, 1790, 990), "", fill=PALE_OR, outline=ORANGE)
            text_block(d, (170, 795), "Network address: 192.168.12.96/27\nBroadcast address (last one): 192.168.12.127\nUsable hosts: .97 to .126\n.129 is in the next block, so it is NOT in the subnet: send it via the default gateway", 34, INK, maxw=1560, spacing=1.25)
    return p

def p_agg(step):
    def p(d, im):
        orgs = [("Org 0", "200.23.16.0/23"), ("Org 1", "200.23.18.0/23"), ("Org 2", "200.23.20.0/23"), ("Org 3", "200.23.22.0/23"),
                ("Org 4", "200.23.24.0/23"), ("Org 5", "200.23.26.0/23"), ("Org 6", "200.23.28.0/23"), ("Org 7", "200.23.30.0/23")]
        isp = (640, 300, 960, 440)
        isp2 = (640, 740, 960, 880)
        for i, (n, pr) in enumerate(orgs):
            y = 180 + i * 100
            moved = (step >= 3 and i == 1)
            box(d, (80, y, 450, y + 80), f"{n}   {pr}", fill=(PALE_OR if moved else CARD), outline=(ORANGE if moved else (51, 65, 85)), size=28, radius=12)
            if moved:
                d.line([(450, y + 40), (640, 810)], fill=ORANGE, width=5)
            else:
                d.line([(450, y + 40), (isp[0], 370)], fill=(100, 116, 139), width=3)
        box(d, isp, "Fly-By-Night-ISP", fill=PALE_PU, outline=PURPLE, size=34, bold=True)
        box(d, (1250, 330, 1830, 790), "", fill=(24, 38, 64), outline=(56, 90, 140), radius=60)
        center_text(d, 1540, 560, "The rest of the\nInternet", 44, NAVY, True)
        if step >= 1:
            arrow(d, (960, 360), (1245, 450), PURPLE, 6)
            box(d, (990, 190, 1830, 290), "ISP tells the Internet: \"Send me anything beginning 200.23.16.0/20\"", fill=PALE_PU, outline=PURPLE, size=30, color=PURPLE)
        if step >= 2:
            box(d, isp2, "ISPs-R-Us", fill=PALE_TE, outline=TEAL, size=34, bold=True)
            arrow(d, (960, 800), (1245, 670), TEAL, 6)
            box(d, (990, 880, 1830, 985), "\"Send me anything beginning 199.31.0.0/16\"" + (" or 200.23.18.0/23" if step >= 3 else ""), fill=PALE_TE, outline=TEAL, size=30, color=TEAL)
    return p

def p_split(step):
    def p(d, im):
        rows = [("ISP block", 200, 23, 16, 0, 20), ("Org 0", 200, 23, 16, 0, 23), ("Org 1", 200, 23, 18, 0, 23), ("Org 2", 200, 23, 20, 0, 23),
                ("Org 3", 200, 23, 22, 0, 23), ("Org 4", 200, 23, 24, 0, 23), ("Org 5", 200, 23, 26, 0, 23), ("Org 6", 200, 23, 28, 0, 23), ("Org 7", 200, 23, 30, 0, 23)]
        f = font(30, mono=True)
        cw = d.textlength("0", font=f)
        text_block(d, (80, 150), "Block of the ISP is cut into eight pieces by changing three bits.", 36, GREY)
        y = 215
        for i, (n, a, b, c, e, pre) in enumerate(rows):
            if i > step + 1 and step < 8:
                break
            bits = bits_of(a, b, c, e)
            if i == 0:
                colr = lambda k: CYAN if k < 20 else GREY
            else:
                colr = lambda k: CYAN if k < 20 else (PINK if k < 23 else GREY)
            d.text((80, y + 6), n, font=font(32, True), fill=INK)
            draw_bits(d, 330, y + 2, bits, colr, size=38, gap=24)
            d.text((1230, y + 6), f"{a}.{b}.{c}.{e}/{pre}", font=font(32, True), fill=ORANGE)
            y += 82
        if step >= 8:
            box(d, (80, 960 - 5, 1840, 1005), "", fill=BG, outline=BG)
        d.text((330 + 0, 960), "blue = ISP prefix (20 bits)    pink = organization number (3 bits)    grey = host part", font=font(26), fill=GREY)
    return p

HDR_ROWS = [
    [("version", 4), ("header len", 4), ("type of service", 8), ("total length", 16)],
    [("identifier", 16), ("flags", 3), ("fragment offset", 13)],
    [("time to live", 8), ("upper layer", 8), ("header checksum", 16)],
    [("source IP address", 32)],
    [("destination IP address", 32)],
    [("options (if any)", 32)],
    [("data  (a TCP or UDP segment)", 32)],
]

def p_hdr(hi=None, note=None, nc=ORANGE):
    def p(d, im):
        X0, BW = 160, 50
        for k, v in [(0, "0"), (8, "8"), (16, "16"), (24, "24"), (32, "31")]:
            d.text((X0 + k * BW - 6, 150), v, font=font(22), fill=GREY)
        text_block(d, (X0 + 160, 148), "bits", 22, GREY)
        y = 185
        for row in HDR_ROWS:
            x = X0
            for name, nb in row:
                on = (hi is None) or (name in hi)
                box(d, (x, y, x + nb * BW, y + 84), "", fill=(CARD if on else (22, 30, 46)), outline=(PURPLE if (hi and on) else (51, 65, 85)), width=4 if (hi and on) else 2, radius=8)
                d.text((x + 10, y + 22), name, font=fit(d, name, nb * BW - 16, 28, bool(hi and on)), fill=(INK if on else DIM))
                x += nb * BW
            y += 94
        if note:
            box(d, (160, 860, 1760, 985), note, fill=PALE_OR, outline=nc, size=34)
    return p

def p_demux(step):
    def p(d, im):
        text_block(d, (100, 150), "Demultiplexing: each layer has a field that says which protocol gets the payload next.", 38, GREY, maxw=1700)
        # layer 2 -> 3
        box(d, (130, 260, 760, 420), "Layer 2 Ethernet\nfield: \"type\"", fill=CARD, size=36, bold=True)
        arrow(d, (770, 340), (1000, 340), PURPLE, 6)
        box(d, (1010, 260, 1560, 420), "IP (almost always)", fill=PALE_PU, outline=PURPLE, size=36, bold=True)
        if step >= 1:
            box(d, (130, 500, 760, 660), "Layer 3 IP\nfield: \"upper layer\"", fill=CARD, size=36, bold=True)
            for i, (num, nm) in enumerate([("6", "TCP"), ("17", "UDP"), ("1", "ICMP")]):
                y = 470 + i * 70
                arrow(d, (770, 580), (1000, y + 30), PURPLE, 4, head=16)
                box(d, (1010, y, 1560, y + 60), f"{num}  =  {nm}", fill=PALE_TE, outline=TEAL, size=34, bold=True, radius=10)
        if step >= 2:
            box(d, (130, 760, 760, 920), "Layer 4 TCP / UDP\nfield: \"port\"", fill=CARD, size=36, bold=True)
            arrow(d, (770, 840), (1000, 840), PURPLE, 6)
            box(d, (1010, 760, 1790, 920), "the right application (2 to the 16 = 65,536 ports, mostly user-defined)", fill=PALE_OR, outline=ORANGE, size=32, bold=True)
    return p

def p_dhcp(step):
    msgs = [
        ("DHCP discover", "client to server", "src 0.0.0.0 : 68    dst 255.255.255.255 : 67", "yiaddr 0.0.0.0     transaction ID 654", PURPLE, +1),
        ("DHCP offer", "server to client", "src 223.1.2.5 : 67    dst 255.255.255.255 : 68", "yiaddr 223.1.2.4     ID 654     lifetime 3600 s", TEAL, -1),
        ("DHCP request", "client to server", "src 0.0.0.0 : 68    dst 255.255.255.255 : 67", "yiaddr 223.1.2.4     ID 654     lifetime 3600 s", PURPLE, +1),
        ("DHCP ACK", "server to client", "src 223.1.2.5 : 67    dst 255.255.255.255 : 68", "yiaddr 223.1.2.4     ID 654     lifetime 3600 s", TEAL, -1),
    ]
    def p(d, im):
        xs, xc = 400, 1520
        box(d, (xs - 190, 150, xs + 190, 220), "DHCP server  223.1.2.5", fill=PALE_TE, outline=TEAL, size=30, bold=True)
        box(d, (xc - 190, 150, xc + 190, 220), "arriving client", fill=PALE_PU, outline=PURPLE, size=32, bold=True)
        d.line([(xs, 225), (xs, 1000)], fill=DIM, width=4)
        d.line([(xc, 225), (xc, 1000)], fill=DIM, width=4)
        for i, (n, who, l1, l2, col, dr) in enumerate(msgs[:step]):
            y = 310 + i * 175
            if dr > 0:
                arrow(d, (xc - 5, y), (xs + 5, y + 40), col, 6)
            else:
                arrow(d, (xs + 5, y), (xc - 5, y + 40), col, 6)
            center_text(d, 960, y - 38, n, 38, col, True)
            center_text(d, 960, y + 58, l1, 28, INK)
            center_text(d, 960, y + 94, l2, 28, GREY)
    return p

def p_encap(step):
    def p(d, im):
        layers = [
            ("Ethernet frame", "src MAC: laptop     dst MAC: FF-FF-FF-FF-FF-FF (broadcast)", (230, 170, 1690, 900), PALE_RE, RED),
            ("IP datagram", "src 0.0.0.0     dst 255.255.255.255", (330, 270, 1590, 840), PALE_OR, ORANGE),
            ("UDP segment", "src port 68     dst port 67", (430, 370, 1490, 780), PALE_TE, TEAL),
            ("DHCP message", "discover / request", (540, 470, 1380, 730), PALE_PU, PURPLE),
        ]
        order = [3, 2, 1, 0]
        active = set(order[:step])
        for k in [0, 1, 2, 3]:
            if k not in active:
                continue
            n, desc, rect, fl, ol = layers[k]
            d.rounded_rectangle(rect, radius=22, fill=fl, outline=ol, width=4)
            d.text((rect[0] + 24, rect[1] + 12), n, font=font(34, True), fill=ol)
            d.text((rect[0] + 24 + d.textlength(n, font=font(34, True)) + 24, rect[1] + 18), desc, font=font(28), fill=INK)
        if step >= 4:
            text_block(d, (230, 920), "The router (running DHCP) unwraps it in the opposite order: Ethernet, IP, UDP, DHCP.", 32, GREY, maxw=1500)
    return p

def p_arp(step):
    hosts = [("137.196.7.78", "1A-2F-BB-76-09-AD"), ("137.196.7.23", "71-65-F7-2B-08-53"), ("137.196.7.14", "58-23-D7-FA-20-B0"), ("137.196.7.88", "0C-C4-11-6F-E3-98")]
    def p(d, im):
        d.rounded_rectangle((100, 190, 1820, 560), radius=40, fill=(24, 38, 64), outline=(56, 90, 140), width=4)
        center_text(d, 960, 225, "one LAN", 32, NAVY, True)
        for i, (ip, mac) in enumerate(hosts):
            x = 150 + i * 425
            hl = (step >= 1 and i == 0) or (step >= 2 and i == 2)
            box(d, (x, 290, x + 385, 500), f"IP\n{ip}\nMAC\n{mac}", fill=(PALE_PU if hl else CARD), outline=(PURPLE if hl else (51, 65, 85)), size=30, bold=hl)
        if step >= 1:
            box(d, (100, 600, 1820, 690), "Host .78 asks everybody (Ethernet broadcast):  \"Who has IP address 137.196.7.14?\"", fill=PALE_PU, outline=PURPLE, size=36, bold=True)
        if step >= 2:
            box(d, (100, 710, 1820, 800), "Host .14 answers .78 only (unicast):  \"I do. My MAC address is 58-23-D7-FA-20-B0\"", fill=PALE_TE, outline=TEAL, size=36, bold=True)
        if step >= 3:
            box(d, (100, 830, 1820, 985), "", fill=CARD, outline=ORANGE)
            text_block(d, (140, 842), "ARP table of host .78 (IP address ; MAC address ; TTL):\n137.196.7.14 ; 58-23-D7-FA-20-B0 ; about 20 minutes", 36, ORANGE, maxw=1600)
    return p

def p_cross(step):
    def p(d, im):
        y0 = 225
        box(d, (60, y0, 520, y0 + 170), "Host A\nIP 111.111.111.111\nMAC 74-29-9C-E8-FF-55", fill=PALE_PU, outline=PURPLE, size=30)
        box(d, (1400, y0, 1860, y0 + 170), "Host B\nIP 222.222.222.222\nMAC 49-BD-D2-C7-56-2A", fill=PALE_TE, outline=TEAL, size=30)
        box(d, (640, y0, 1280, y0 + 170), "", fill=CARD, outline=ORANGE)
        center_text(d, 960, y0 + 22, "Router R", 32, ORANGE, True)
        center_text(d, 800, y0 + 100, "left interface\n111.111.111.110\nE6-E9-00-17-BB-4B", 24, INK)
        center_text(d, 1120, y0 + 100, "right interface\n222.222.222.220\n1A-23-F9-CD-06-9B", 24, INK)
        d.line([(520, y0 + 85), (640, y0 + 85)], fill=GREY, width=6)
        d.line([(1280, y0 + 85), (1400, y0 + 85)], fill=GREY, width=6)
        center_text(d, 580, y0 + 55, "LAN 1", 26, GREY)
        center_text(d, 1340, y0 + 55, "LAN 2", 26, GREY)
        W_ = [330, 330, 330, 300, 300]
        hdrs = ["Frame", "src MAC", "dst MAC", "src IP", "dst IP"]
        rows = [
            ("1: A to R (LAN 1)", "74-29-9C-E8-FF-55", "E6-E9-00-17-BB-4B", "111.111.111.111", "222.222.222.222"),
            ("2: R to B (LAN 2)", "1A-23-F9-CD-06-9B", "49-BD-D2-C7-56-2A", "111.111.111.111", "222.222.222.222"),
        ]
        fills = [(PALE_PU, PURPLE), (PALE_TE, TEAL)]
        if step >= 1:
            tbl(d, 100, 470, W_, hdrs, rows, rh=90, size=30, upto=(1 if step < 4 else 2), fills=fills)
        if step >= 5:
            box(d, (100, 770, 1820, 860), "IPs never change (last two columns). The MAC addresses are rewritten at every hop.", fill=PALE_OR, outline=ORANGE, size=36, color=ORANGE, bold=True)
        if step >= 6:
            text_block(d, (100, 890), "Also: the router lowers the IP time-to-live by one, and keeps two ARP tables, one per LAN.", 34, INK, maxw=1700)
    return p

def p_domains(step):
    def p(d, im):
        text_block(d, (100, 160), "A router leg = one broadcast domain. Broadcasts stop at the router.", 40, INK, True)
        box(d, (150, 280, 650, 520), "LAN 1\nbroadcast domain 1", fill=PALE_PU, outline=PURPLE, size=40, bold=True)
        circle(d, (960, 400), 80, fill=CARD, outline=ORANGE, text="Router", size=32)
        box(d, (1270, 280, 1770, 520), "LAN 2\nbroadcast domain 2", fill=PALE_TE, outline=TEAL, size=40, bold=True)
        d.line([(650, 400), (880, 400)], fill=GREY, width=6); d.line([(1040, 400), (1270, 400)], fill=GREY, width=6)
        center_text(d, 960, 560, "One router, two sides: 2 domains", 36, GREY)
        if step >= 1:
            box(d, (150, 650, 1770, 880), "", fill=CARD, outline=ORANGE)
            text_block(d, (190, 670), "Recitation 6 example: a bigger network with 6 LANs and 3 links that connect routers to routers.\nEvery router-to-router link is also a broadcast domain, so  6 + 3 = 9 broadcast domains.", 36, INK, maxw=1540)
    return p

# ---- exam tables ----
TW = [60, 520, 250, 300, 270, 280]
TH = ["#", "Protocol : message type", "src IP", "dst IP", "src MAC", "dst MAC"]
FILL = {"DHCP": (PALE_PU, PURPLE), "ARP": (PALE_TE, TEAL), "DNS": (PALE_OR, ORANGE), "DATA": (PALE_RE, RED)}

def exam_table(rows, upto, title_note=None, rh=66, size=28, y=225):
    def p(d, im):
        r = [(str(i + 1),) + tuple(x[1:]) for i, x in enumerate(rows)]
        fills = [FILL[x[0]] for x in rows]
        end = tbl(d, 100, y, TW, TH, r, rh=rh, size=size, upto=upto, fills=fills)
        if title_note:
            box(d, (100, max(end + 15, 880), 1820, 990), title_note, fill=CARD, outline=ORANGE, size=32)
    return p

# rows: (group, protocol:type, srcIP, dstIP, srcMAC, dstMAC)
MINI = [
    ("DHCP", "DHCP : discover", "0.0.0.0", "255.255.255.255", "H3", "broadcast"),
    ("DHCP", "DHCP : offer", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("DHCP", "DHCP : request", "0.0.0.0", "255.255.255.255", "H3", "broadcast"),
    ("DHCP", "DHCP : ACK", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("ARP", "ARP : request  (who has R0's IP?)", "-", "-", "H3", "broadcast"),
    ("ARP", "ARP : response  (R0's MAC)", "-", "-", "R0", "H3"),
    ("DNS", "UDP/DNS : query for the hostname", "H3", "DNS server", "H3", "R0"),
    ("DNS", "UDP/DNS : response", "DNS server", "H3", "R0", "H3"),
    ("DATA", "UDP : the message to the website", "H3", "website", "H3", "R0"),
]

VARIANT = [
    ("DHCP", "DHCP : discover", "0.0.0.0", "255.255.255.255", "H1", "broadcast"),
    ("DHCP", "DHCP : offer", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("DHCP", "DHCP : request", "0.0.0.0", "255.255.255.255", "H1", "broadcast"),
    ("DHCP", "DHCP : ACK", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("ARP", "ARP : request  (who has the DNS server's IP?)", "-", "-", "H1", "broadcast"),
    ("ARP", "ARP : response", "-", "-", "DNS server", "H1"),
    ("DNS", "UDP/DNS : query", "H1", "DNS server", "H1", "DNS server"),
    ("DNS", "UDP/DNS : response", "DNS server", "H1", "DNS server", "H1"),
    ("ARP", "ARP : request  (who has R0's IP?)", "-", "-", "H1", "broadcast"),
    ("ARP", "ARP : response", "-", "-", "R0", "H1"),
    ("DATA", "UDP : the message to the website", "H1", "website", "H1", "R0"),
]

RELAY = [
    ("DHCP", "DHCP discover (client to relay R0)", "0.0.0.0", "255.255.255.255", "MAC(H1)", "broadcast"),
    ("DHCP", "relayed discover, GIADDR = 223.1.1.3 (R0 to server, unicast)", "IP(R0,2)", "IP(DHCP)", "MAC(R0,2)", "MAC(DHCP)"),
    ("DHCP", "offer (server to R0, unicast)", "IP(DHCP)", "223.1.1.3", "MAC(DHCP)", "MAC(R0,2)"),
    ("DHCP", "relayed offer (R0 to client, broadcast)", "IP(R0,1)", "255.255.255.255", "MAC(R0,1)", "broadcast"),
]

R6P1 = [
    ("DHCP", "DHCP discover", "0.0.0.0", "255.255.255.255", "PC", "broadcast"),
    ("DHCP", "DHCP offer", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("DHCP", "DHCP request", "0.0.0.0", "255.255.255.255", "PC", "broadcast"),
    ("DHCP", "DHCP ACK (IP, DNS ...)", "DHCP server", "255.255.255.255", "DHCP server", "broadcast"),
    ("ARP", "ARP request : DNS server", "-", "-", "PC", "broadcast"),
    ("ARP", "ARP response : DNS server", "-", "-", "DNS server", "PC"),
    ("DNS", "DNS request : youtube.com", "PC", "DNS server", "PC", "DNS server"),
    ("DNS", "DNS response : youtube.com", "DNS server", "PC", "DNS server", "PC"),
    ("ARP", "ARP request : default gateway", "-", "-", "PC", "broadcast"),
    ("ARP", "ARP response : default gateway", "-", "-", "Default gw", "PC"),
    ("DATA", "HTTP request", "PC", "IP(youtube.com)", "PC", "Default gw"),
    ("DATA", "HTTP response", "IP(youtube.com)", "PC", "Default gw", "PC"),
]

def p_relay_def(d, im):
    box(d, (140, 250, W - 140, 360), "DHCP relay agent", fill=PALE_PU, outline=PURPLE, size=54, color=PURPLE, bold=True)
    text_block(d, (180, 410), "A router does not forward broadcasts. If the DHCP server is on another network, the router R0 must be configured as a RELAY agent: it forwards DHCP messages between the client's LAN and the server, as unicast.", 46, INK, maxw=W - 360)
    box(d, (140, 780, W - 140, 940), "", fill=PALE_TE, outline=TEAL)
    text_block(d, (180, 805), "Many exams state: 'R0 is a DHCP relay agent' (2019 A and B, 2020 B, 2023 A and B, 2024 A and B, 2025 A and B).", 38, TEAL, maxw=W - 400)

def p_relay(upto):
    def p(d, im):
        text_block(d, (100, 160), "DHCP server on another LAN, router R0 is the relay agent (Recitation 6).", 36, INK, True)
        W_ = [60, 720, 190, 220, 240, 250]
        r = [(str(i + 1), x[1], x[2], x[3], x[4], x[5]) for i, x in enumerate(RELAY)]
        fills = [FILL[x[0]] for x in RELAY]
        tbl(d, 100, 230, W_, TH[:1] + ["Message"] + TH[2:], r, rh=100, size=27, upto=upto, fills=fills)
        if upto >= 4:
            box(d, (100, 800, 1820, 990), "", fill=CARD, outline=ORANGE)
            text_block(d, (140, 815), "Client side of R0: broadcast.  Server side: unicast.\nGIADDR (gateway address) tells the server which subnet the client lives in, so it picks an address from that subnet's pool.\nThen request and ACK follow the same pattern.", 32, ORANGE, maxw=1600, spacing=1.2)
    return p

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is video eight, in lecture four: joining a network. Your laptop has just connected to a WiFi network. It has no address, it doesn't know who else is on the network, and it doesn't know how to leave it. "
      "So how does it join, and how does it start talking? That is what this video answers. We start at the network layer: IP addresses, subnets, and the protocols DHCP and ARP that glue everything together.",
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: the NETWORK layer (layer three)",
        "Video seven: switches and the spanning tree, inside ONE local network",
        "This video: how a host joins a network, and how a packet leaves it through a router",
        "Our running story: your laptop opens a web page. We are at the router step",
        "Next video: DNS, turning a name into the address we use here"]),
      "Here is where we are. Videos five to seven stayed inside a single local network: how devices share a wire, and how switches forward frames. Now we leave it. "
      "This is layer three, the network layer. Back in our running story, your laptop is about to reach the router that connects your network to the rest of the world. "
      "To do that, it needs an address, it needs to find the router, and the packet must cross the router. The next video then deals with names."),
    S(bullets("What you need first", [
        "Layers and encapsulation: each layer wraps the one above, like envelopes inside envelopes",
        "MAC address: 48 bits, flat, one per network card, works only on the local link",
        "Frame: layer two message with source and destination MAC",
        "Broadcast: one message that every device on the LAN receives",
        "Router: a device with several legs, each on a different network"]),
      "Let's quickly recall what we need. First, layers. Each layer wraps the data of the layer above, like envelopes inside envelopes. This wrapping is called encapsulation. "
      "Second, a MAC address is a forty-eight bit label burned into a network card. It is flat: it tells you nothing about where the device is. A layer two message is called a frame, and it carries a source and a destination MAC. "
      "A broadcast is a message addressed to everybody on the local network. And a router is a device with several legs, each plugged into a different network."),
    S(custom("Quick refresher: binary", p_binary_basic(0)),
      "One more thing before we start: binary. An IP address is made of numbers written in binary, so let's refresh. A group of eight bits can hold a number from zero to two hundred and fifty-five. "
      "Each bit position is worth a power of two: one hundred and twenty-eight, sixty-four, thirty-two, sixteen, eight, four, two, and one."),
    S(custom("Quick refresher: binary", p_binary_basic(1)),
      "To read a group, add up the positions that hold a one. Take the bits one, one, zero, zero, one, zero, zero, zero."),
    S(custom("Quick refresher: binary", p_binary_basic(2)),
      "The ones sit at one hundred and twenty-eight, sixty-four, and eight. Add them: one hundred and twenty-eight plus sixty-four plus eight is two hundred. So that group is the number two hundred, the first part of the address two hundred dot twenty-three dot sixteen dot zero."),
    S(custom("Quick refresher: binary", p_binary_basic(3)),
      "An IPv4 address is simply four such groups, so thirty-two bits in total. We write it in dotted decimal: four numbers separated by dots. The address two hundred and twenty-three dot one dot one dot one is the binary you see here."),

    # ---- chapter: why a network layer
    S(bullets("Riddle: why not one huge LAN?", [
        "The lecture's riddle: why can't the Internet be one big LAN?",
        "(The slide gives no answer. This one is our reasoning.)",
        "A switch would need a table entry for every device on Earth",
        "Unknown destination means flooding: billions of devices would hear it",
        "MAC addresses are flat: no way to summarize 'everything over there'",
        "Broadcasts and one spanning tree do not scale to the planet"]),
      "The lecture starts with a riddle: why can't the Internet simply be one giant local network? The slide doesn't answer it, so here is our own reasoning, built on the last videos. "
      "A switch would need a table entry for every device on Earth. A frame to an unknown destination is flooded, so billions of devices would hear it. MAC addresses are flat, so you can't say 'everything over there goes this way'. "
      "And broadcasts and a single spanning tree simply don't scale. We need a layer above that is hierarchical.", chapter="The network layer"),
    S(definition("Postal addresses vs. ID numbers", "Your ID number is flat: it says nothing about where you live. Your postal address is hierarchical: country, city, street, house. Mail can be sorted step by step.",
                 "A MAC address is the ID number. An IP address is the postal address: its first part says which network, its last part says which device.", "An everyday analogy"),
      "Here is the everyday analogy. Your national ID number is flat: it tells the postman nothing about where you live. Your postal address is hierarchical: country, city, street, house number. A sorting office only needs to look at the first part to know which way to send the letter. "
      "A MAC address is like the ID number. An IP address is like the postal address: the first part says which network, the last part says which device inside it."),
    S(slide_image(L4, 5, "The network layer runs in hosts AND routers: IP, routing protocols, ICMP, and a forwarding table.", "The Internet network layer"),
      "This is the lecture's picture of the network layer. It lives in every host and every router, sitting just above the link layer and below transport, which is TCP and UDP. It has three parts. "
      "The IP protocol defines addressing conventions, the format of a packet, and how packets are handled. The routing protocols, named RIP, OSPF and BGP, work out the best paths and fill the forwarding table. "
      "And ICMP reports errors and lets routers signal problems. Routing comes in later videos. This video is about IP addressing and getting started."),
    S(definition("IP address and interface", "An IP address is a 32-bit identifier for a host or router INTERFACE. An interface is the connection between a host or router and a physical link.",
                 "A router has several interfaces, so several IP addresses. A host usually has one or two.", "Definition"),
      "Now the first key definition. An IP address, in version four, is a thirty-two bit identifier. But notice what it identifies: an interface. An interface is the connection between a host or a router and a physical link. "
      "So the address belongs to the connection, not to the machine. A host usually has one or two interfaces. A router has several, so it has several IP addresses, one on each network it touches. This is a classic beginner trap."),
    S(custom("A router with three interfaces", p_lans("bare")),
      "Let's look at the lecture's example. A router sits in the middle with three links. On each link is a small local network with a few hosts. The router is plugged into all three."),
    S(custom("Every interface has its own address", p_lans("addr")),
      "Now the addresses. The hosts on the left have two twenty-three dot one dot one dot one, dot two, and dot three. The router's interface on that link is dot four. On the right network, the hosts start with two twenty-three dot one dot two, and the router's interface is dot nine. "
      "On the bottom, the hosts are two twenty-three dot one dot three, and the router interface is dot twenty-seven. Three links, three interfaces, three addresses for the same router. Notice that hosts on the same link share the first three numbers."),

    # ---- chapter: subnets
    S(definition("Same street, same prefix", "Houses on one street share the street name and differ only by number. Devices on one subnet share the first bits of their address and differ in the last bits.",
                 "Those first bits are the SUBNET part; the last bits are the HOST part.", "An everyday analogy"),
      "Next: subnets. Think of houses on one street. They all share the street name and differ only by house number. Devices on the same subnet are the same: they share the first bits of their IP address and differ in the last bits. "
      "The shared first bits are called the subnet part, the high-order bits. The remaining last bits are the host part, which picks one device inside the subnet.", chapter="Subnets and CIDR"),
    S(custom("Subnet: devices that reach each other without a router", p_lans("subnet")),
      "The precise definition: a subnet is a group of device interfaces that can physically reach each other without an intervening router, and that share the same subnet part of the IP address. "
      "In the lecture's picture, the network consists of three subnets: the left group with its router interface, the right group, and the bottom group. Each is shaded in its own colour."),
    S(custom("CIDR: the subnet part has any length", p_bits(0)),
      "How long is the subnet part? Early Internet designs fixed it in advance. Today we use CIDR, Classless Inter-Domain Routing, where the subnet part can have any length. We write the address, a slash, and a number x: the number of bits in the subnet part. "
      "Here is the example: two hundred dot twenty-three dot sixteen dot zero, slash twenty-three. Underneath is the same address in binary."),
    S(custom("CIDR: the subnet part has any length", p_bits(1)),
      "Slash twenty-three means the first twenty-three bits are the subnet part, in blue. The remaining nine bits, in orange, are the host part. All devices of this subnet share the blue bits."),
    S(custom("CIDR: the subnet part has any length", p_bits(2)),
      "The host part has nine bits, so the subnet has two to the nine, which is five hundred and twelve addresses. Remember: a bigger number after the slash means a longer prefix and fewer addresses. "
      "The subnet mask writes the prefix as ones: twenty-three ones, then zeros, which is 255 dot 255 dot 254 dot 0. The mask idea is useful; the slide itself only shows slash notation."),
    S(custom("Practice: find the subnet of 192.168.12.110/27", p_block27(0)),
      "Here is a worked example from the Week Seven recap. A host has address one ninety-two dot one sixty-eight dot twelve dot one hundred and ten, slash twenty-seven. What are the network address, the broadcast address, and the usable hosts? Think about the bits first."),
    S(custom("Practice: find the subnet of 192.168.12.110/27", p_block27(1)),
      "Slash twenty-seven means twenty-seven network bits and five host bits. Five host bits give two to the five, thirty-two addresses per block. The blocks start at multiples of thirty-two: zero, thirty-two, sixty-four, ninety-six, one twenty-eight. The number one hundred and ten falls in the block starting at ninety-six."),
    S(custom("Practice: find the subnet of 192.168.12.110/27", p_block27(2)),
      "So the network address is dot ninety-six, slash twenty-seven. The last address in the block, dot one twenty-seven, is the broadcast address. The usable hosts run from ninety-seven to one twenty-six. "
      "The address dot one twenty-nine is in the next block, so it is not in this subnet. A host sends to it through its default gateway, the router. This local-versus-gateway decision matters in the exam."),
    S(custom("Recipe for finding the subnets", p_lans("detach")),
      "How do you find the subnets in a picture? The lecture gives a recipe. Detach every router interface, so the router leaves the picture. You are left with islands of isolated networks, and each island is a subnet. "
      "Here we get three islands: two twenty-three dot one dot one dot zero slash twenty-four, dot two dot zero slash twenty-four, and dot three dot zero slash twenty-four. The mask is slash twenty-four: the first three numbers are the subnet part."),
    S(slide_image(L4, 10, "Slide 10: how many subnets are there in this network? The slide gives no answer.", "Subnets: how many?"),
      "Now the lecture's challenge. Here are three routers connected in a triangle. Some links have hosts; others connect just two routers. How many subnets are there? Apply the recipe: detach every router interface and count the islands. Give it a try, then I'll tell you."),
    S(bullets("Counting the subnets: 6 (our derivation, not on the slide)", [
        "Three host LANs: 223.1.1.x, 223.1.2.x, 223.1.3.x",
        "Three router-to-router links: 223.1.9.x, 223.1.7.x, 223.1.8.x",
        "Each link between two routers is a subnet too, with just two interfaces",
        "Total: 3 + 3 = 6 subnets"],
        note="The slide itself does not state the answer. Six is what the recipe gives."),
      "The slide has no answer written on it, so what I'm about to say comes from applying the recipe, not from the lecture. After detaching the interfaces we get six islands. Three are the host networks, with hosts at two twenty-three dot one dot one, dot two, and dot three. "
      "The other three are the links between pairs of routers, at dot nine, dot seven, and dot eight. A link between two routers is a subnet as well, even with no hosts on it. Three plus three is six."),
]
SCENES += pause_question(
    "A router is connected to 3 LANs and has 2 more links, each leading to another router. How many subnets does the recipe find?",
    ["3", "5", "6", "It depends on the number of hosts"], 1,
    "Every router interface sits on exactly one island: 3 LANs + 2 router links = 5 subnets.",
    "Pause and think. A router is connected to three LANs and has two more links, each leading to another router. Using the recipe, how many subnets are there? Three, five, six, or it depends on the number of hosts?",
    "The answer is five. Detach the interfaces: every LAN is an island, and every router-to-router link is an island too. Three plus two is five. The number of hosts doesn't matter.")

SCENES += [
    # ---- chapter: aggregation and address blocks
    S(definition("Sorting mail by country", "A sorting office doesn't list every street in Israel. It says: everything for Haifa goes on this truck. One short rule covers thousands of addresses.",
                 "Route aggregation: advertise ONE short prefix for many longer ones.", "An everyday analogy"),
      "Now why do we bother with prefixes at all? Think of mail sorting. A sorting office doesn't keep a list of every street in the country. It has a rule: everything for Haifa goes on this truck. One short rule covers thousands of addresses. "
      "The Internet does exactly this with IP prefixes. It is called route aggregation, and it is possible only because addresses are hierarchical.", chapter="Address blocks"),
    S(custom("Hierarchical addressing: route aggregation", p_agg(0)),
      "Here is the lecture's example. An ISP, an Internet service provider, called Fly-By-Night connects eight organizations. Organization zero has two hundred dot twenty-three dot sixteen dot zero slash twenty-three, organization one has dot eighteen, then dot twenty, and so on, up to organization seven at dot thirty."),
    S(custom("Hierarchical addressing: route aggregation", p_agg(1)),
      "Does the rest of the Internet need eight separate entries for them? No. The ISP advertises one summary: send me anything beginning with two hundred dot twenty-three dot sixteen dot zero, slash twenty. "
      "The slash twenty prefix covers all eight slash twenty-three blocks. One entry instead of eight. That is route aggregation."),
    S(custom("Hierarchical addressing: more specific routes", p_agg(2)),
      "A second provider, ISPs-R-Us, advertises its own block: send me anything beginning with one ninety-nine dot thirty-one, slash sixteen. Different prefixes, no conflict."),
    S(custom("Hierarchical addressing: more specific routes", p_agg(3)),
      "Now suppose organization one leaves Fly-By-Night and connects to ISPs-R-Us, keeping its addresses. ISPs-R-Us now also advertises two hundred dot twenty-three dot eighteen dot zero, slash twenty-three. "
      "Fly-By-Night still advertises the slash twenty. Which route does a packet for dot eighteen take? The more specific one: the longer prefix wins. The lecture doesn't name this rule, but it is called longest-prefix match."),
    S(bullets("Longest-prefix match: one tiny example", [
        "Packet to 200.23.18.5 matches TWO routes:",
        "  200.23.16.0/20 via Fly-By-Night (20 bits match)",
        "  200.23.18.0/23 via ISPs-R-Us (23 bits match)",
        "The longer prefix, /23, is more specific, so the packet goes to ISPs-R-Us",
        "A packet to 200.23.20.5 matches only the /20 and goes to Fly-By-Night"]),
      "Let's check with numbers. A packet for two hundred dot twenty-three dot eighteen dot five matches both routes: twenty bits match the slash twenty, and twenty-three bits match the slash twenty-three. The slash twenty-three is longer, so it wins, and the packet goes to ISPs-R-Us. "
      "A packet for dot twenty dot five matches only the slash twenty, so it goes to Fly-By-Night. That is why a specific exception can punch a hole in an aggregate."),
    S(definition("ICANN", "Internet Corporation for Assigned Names and Numbers. It allocates blocks of IP addresses, manages DNS, and assigns domain names and resolves disputes.",
                 "How does an ISP get its block? From ICANN. How does a network get its subnet part? A slice of its provider ISP's block.", "Who hands out addresses?"),
      "So who hands out the addresses? The top authority is ICANN, the Internet Corporation for Assigned Names and Numbers. It allocates blocks of IP addresses, it manages the Domain Name System, which is our next video, and it assigns domain names and resolves disputes. "
      "An ISP gets its block of addresses from ICANN. A network, in turn, gets the subnet part of its addresses as a slice of its provider ISP's block."),
    S(custom("An ISP block cut into eight organization blocks", p_split(0)),
      "Here is how the slicing looks in binary. The ISP owns two hundred dot twenty-three dot sixteen dot zero slash twenty. The first twenty bits, in blue, are fixed. To create the first organization, take the next three bits, in pink, and set them to zero zero zero. That gives slash twenty-three, the same address as the ISP's."),
    S(custom("An ISP block cut into eight organization blocks", p_split(1)),
      "Organization one uses pink bits zero zero one, which makes the third number eighteen. Organization two uses zero one zero: twenty."),
    S(custom("An ISP block cut into eight organization blocks", p_split(8)),
      "And so on, until organization seven with one one one, which gives thirty. Three bits can make eight different combinations, so a slash twenty cuts into exactly eight slash twenty-three blocks. In general, adding k bits to a prefix cuts a block into two to the k smaller blocks."),
    S(bullets("Real examples of address blocks", [
        "A /8 is 2^24 = 16,777,216 addresses",
        "  9.0.0.0/8 is IBM, 17.0.0.0/8 is Apple, 18.0.0.0/8 is MIT",
        "A /16 is 2^16 = 65,536 addresses",
        "  Hebrew University: 132.64.0.0/16 and 132.65.0.0/16",
        "Other Israeli institutions have blocks too: Tel Aviv University, Technion, Bar-Ilan, Ben-Gurion, Haifa University, Weizmann"]),
      "Some real examples from the lecture. Some organizations hold a slash eight: that is two to the twenty-four, about sixteen million addresses. IBM has nine dot zero dot zero dot zero slash eight, Apple has seventeen, and MIT has eighteen. "
      "The Hebrew University holds two slash sixteens, one thirty-two dot sixty-four and one thirty-two dot sixty-five. Each has sixty-five thousand five hundred and thirty-six addresses. "
      "Other Israeli universities appear on the slide too. Note that as the Internet grew, thirty-two bits became too few, a story that comes back with IPv6 later."),
]
SCENES += pause_question(
    "An ISP owns 200.23.16.0/20. How many /23 blocks can it hand out?",
    ["2", "4", "8", "23"], 2,
    "A /23 adds 3 bits to a /20: 2 to the 3 = 8 blocks.",
    "Pause and think. An ISP owns two hundred dot twenty-three dot sixteen dot zero, slash twenty. How many slash twenty-three blocks can it hand out? Two, four, eight, or twenty-three?",
    "The answer is eight. Going from slash twenty to slash twenty-three adds three bits, and three bits give two to the three, which is eight different combinations.")

SCENES += [
    # ---- chapter: IP packet
    S(definition("The envelope of the Internet", "An envelope has a sender, a receiver, and instructions: stamps, handling notes. The IPv4 header is the envelope of a packet.",
                 "The packet (also called a datagram) = IP header + data, usually a TCP or UDP segment.", "An everyday analogy"),
      "Now let's open an IP packet. Think of a paper envelope: it carries the sender, the receiver, and handling instructions. The IPv4 header is the envelope of a packet. "
      "A packet, also called a datagram, is the header plus the data inside, which is usually a TCP or UDP segment.", chapter="Inside an IP packet"),
    S(custom("IPv4 datagram format", p_hdr()),
      "Here is the layout, thirty-two bits wide, row by row. The first row has the version, the header length, the type of service, and the total length of the datagram. "
      "The second row has an identifier, flags, and a fragment offset. The third has the time to live, the upper layer, and the header checksum. Then the source address, the destination address, optional fields, and finally the data."),
    S(custom("IPv4 header: the two addresses", p_hdr({"source IP address", "destination IP address"}, "32-bit source and destination IP address: end to end, they do not change on the way (next sections).")),
      "Two fields matter most for us. The source IP address says who sent the packet. The destination IP address says who should get it. Each is thirty-two bits. Remember this: routers read the destination address to decide where to forward the packet."),
    S(custom("IPv4 header: time to live", p_hdr({"time to live"}, "Time to live: the maximum number of remaining hops. Every router decrements it by one.")),
      "Time to live is the maximum number of hops the packet may still make. Every router lowers it by one. This is not on the slide in detail, but the standard reason is: if the count reaches zero, the router discards the packet. "
      "It stops packets from circling forever if the network has a loop."),
    S(custom("IPv4 header: upper layer", p_hdr({"upper layer"}, "Upper layer: which protocol gets the payload. This is the demultiplexing field (next scene).")),
      "The upper layer field says which protocol sits above IP and should get the payload. Six means TCP, seventeen means UDP, and one means ICMP. This is the field that does demultiplexing at the IP layer."),
    S(custom("IPv4 header: the remaining fields", p_hdr({"identifier", "flags", "fragment offset", "header checksum", "options (if any)", "header len", "version", "type of service", "total length"},
                                                       "Identifier, flags and fragment offset are for fragmentation and reassembly. Options: timestamp, record route, list of routers to visit.", PURPLE)),
      "The rest, briefly. Version is the IP version, four. Header length says how long the header is; the slide says bytes, though in the real protocol it counts four-byte words. Type of service describes the type of data, and total length is the whole datagram. "
      "Identifier, flags, and fragment offset are used to split a large datagram into pieces and put it back together. The checksum protects the header. Options are rarely used: a timestamp, a record of the route taken, or a list of routers to visit."),
    S(custom("Demultiplexing at the IP layer", p_demux(0)),
      "Demultiplexing means: a packet arrives, and the receiver must decide who gets it. This happens at every layer. Between layer two and layer three, Ethernet has a type field. Almost everything that arrives says IP."),
    S(custom("Demultiplexing at the IP layer", p_demux(1)),
      "Inside IP, the upper layer field decides: six goes to the process that handles TCP, seventeen to UDP, one to ICMP."),
    S(custom("Demultiplexing at the IP layer", p_demux(2)),
      "And between layer four and the application, ports do the job. There are two to the sixteen possible ports, and most are user-defined and can be changed on demand. So a frame travels through three small lookups before the right program gets its data."),

    # ---- chapter: DHCP
    S(bullets("The roadmap: three protocols that fill in the blanks", [
        "DHCP: how do I get an IP address?   (this video)",
        "ARP: from an IP address to a MAC address   (this video)",
        "DNS: how do I learn the destination's IP address?   (next video)"]),
      "The lecture now gives a roadmap with three protocols that fill in the blanks. DHCP answers: how do I get an IP address? ARP answers: given an IP address, what is the MAC address? And DNS answers: how do I find the destination's IP address from its name? We do DHCP now, then ARP, and DNS next video.",
      chapter="DHCP: getting an address"),
    S(bullets("Riddle: bootstrapping", [
        "How can you get an IP address without an IP address?",
        "To ask a server you need to send a message",
        "To send a message you need a source address",
        "Chicken and egg"]),
      "The lecture asks a riddle: how do you get an IP address without having an IP address? To ask for an address you must send a message, and a message needs a source address. It's a chicken and egg problem. DHCP solves it with a trick: the new host uses a placeholder, and it broadcasts."),
    S(definition("DHCP: the hotel front desk", "When you arrive at a hotel you don't pick a room: you ask at the front desk and get a key for a limited stay. DHCP, the Dynamic Host Configuration Protocol, gives a host an IP address from a server when it joins, for a limited time.",
                 "Alternative: the administrator hard-codes the address in a file. DHCP is 'plug-and-play'.", "An everyday analogy, then the definition"),
      "The analogy is a hotel front desk. When you arrive, you don't pick a room. You ask at the desk and get a key for a limited stay. DHCP, the Dynamic Host Configuration Protocol, works the same way. "
      "The other option is that the system administrator writes the address into a configuration file by hand, which the lecture shows for Windows and Unix. DHCP does it dynamically, so it is called plug-and-play."),
    S(bullets("DHCP: what it gives you", [
        "A host dynamically gets its IP address from a network server when it joins",
        "It can renew its lease on the address it uses",
        "Addresses can be reused: you hold an address only while connected and on",
        "Supports mobile users who want to join the network"]),
      "The goals, from the lecture. A host dynamically obtains its address from a server when it joins the network. It can renew its lease. Addresses are reused: you only hold one while you are connected and switched on. And it supports mobile users who keep joining new networks. "
      "So an address is leased for a limited time and must be renewed, as in the hotel."),
    S(slide_image(L4, 22, "An arriving DHCP client needs an address in this network. The DHCP server sits in the right subnet.", "DHCP client-server scenario"),
      "Here is the lecture's scenario. A laptop arrives at the network. A DHCP server sits on the right-hand subnet. The newcomer needs an address in this network, but it knows nothing: not the server's address, not even whether a server exists."),
    S(custom("DHCP: the four messages", p_dhcp(1)),
      "So it shouts. Message one is DHCP discover. The client has no address, so its source is zero dot zero dot zero dot zero, and the destination is the broadcast address, two fifty-five dot two fifty-five dot two fifty-five dot two fifty-five, which means everyone. "
      "The numbers after the colons are UDP ports: the client uses port sixty-eight, the server listens on sixty-seven. The your-address field, yiaddr, is zero for now. The transaction ID, here six hundred and fifty-four, lets the client match answers to its question."),
    S(custom("DHCP: the four messages", p_dhcp(2)),
      "Message two is the DHCP offer. The server, at two twenty-three dot one dot two dot five, answers from port sixty-seven to port sixty-eight. It offers an address in the your-address field: two twenty-three dot one dot two dot four, with a lifetime of three thousand six hundred seconds, one hour. The same transaction ID, six five four. The destination is still the broadcast address, because the client still has no address."),
    S(custom("DHCP: the four messages", p_dhcp(3)),
      "Message three is the DHCP request. The client says: yes, I'll take two twenty-three dot one dot two dot four, for three thousand six hundred seconds. Why ask again? Because more than one server might have replied. The request is also broadcast, so every server learns which offer was accepted."),
    S(custom("DHCP: the four messages", p_dhcp(4)),
      "Message four is the DHCP ACK, short for acknowledgement. The server confirms the address and the lease. Now the client owns two twenty-three dot one dot two dot four for an hour. The lecture marks discover and offer as optional, so the essential pair is request and ACK. And in the exam, all four messages appear."),
    S(bullets("DHCP exchange: what to remember", [
        "Client has no address: source IP 0.0.0.0, destination 255.255.255.255 (broadcast)",
        "UDP ports: server 67, client 68",
        "yiaddr = 'your IP address': the address offered or assigned",
        "Transaction ID matches the answers to the question",
        "Lifetime (lease): 3600 seconds. The client must renew it"],
        note="Important for the exam: in Question 1 the table has 4 DHCP rows: discover, offer, request, ACK."),
      "Let me collect the facts to remember. A client with no address uses zero dot zero dot zero dot zero as source and broadcasts to two fifty-five everywhere. The server port is sixty-seven and the client port is sixty-eight. "
      "Yiaddr is the address being offered or assigned. The transaction ID matches answers to questions. The lifetime is the lease, here an hour. Important for the exam: in the first-message table that appears in Question 1 of every exam, you write these four DHCP rows.",
      exam="DHCP rows appear in the Q1 table of every exam"),
    S(bullets("DHCP: more than an IP address", [
        "The address of the client's first-hop router (default gateway)",
        "The name and IP address of the DNS server",
        "The network mask: which part of the address is network, which is host"]),
      "DHCP gives more than an address. The ACK can also carry the address of the first-hop router, the default gateway, the name and address of the DNS server, and the network mask, which says which part of the address is the network and which is the host. "
      "This is important: it is exactly how your laptop learns where to send anything that leaves the local network, and whom to ask for names."),
    S(slide_image(L4, 25, "DHCP request: in UDP, in IP, in Ethernet; broadcast to FFFFFFFFFFFF.", "DHCP example: connecting a laptop"),
      "Here is the lecture's example, step by step. A laptop connects and needs its IP address, its first-hop router, and the DNS server, so it uses DHCP. The request is built in layers, from the inside out."),
    S(custom("Encapsulation: DHCP inside UDP inside IP inside Ethernet", p_encap(1)),
      "Start with the DHCP message itself: for instance a discover."),
    S(custom("Encapsulation: DHCP inside UDP inside IP inside Ethernet", p_encap(2)),
      "It is wrapped in a UDP segment, with source port sixty-eight and destination port sixty-seven."),
    S(custom("Encapsulation: DHCP inside UDP inside IP inside Ethernet", p_encap(3)),
      "That is wrapped in an IP datagram, with source zero dot zero dot zero dot zero and destination two fifty-five dot two fifty-five dot two fifty-five dot two fifty-five."),
    S(custom("Encapsulation: DHCP inside UDP inside IP inside Ethernet", p_encap(4)),
      "And that is wrapped in an Ethernet frame, whose destination is all F's: the layer two broadcast address, written F F dash F F dash and so on. "
      "Every device on the LAN receives it, including the router running the DHCP server. The router then unwraps in the opposite order: Ethernet, IP, UDP, DHCP. Each layer's field decides who gets the content next."),
    S(slide_image(L4, 26, "The ACK carries the client's IP, its first-hop router, and the DNS server.", "DHCP example: the reply"),
      "The server then builds the ACK. It contains the client's address, the address of its first-hop router, and the name and address of the DNS server. The server wraps this in UDP, IP and Ethernet, and the frame goes back to the client, which unwraps it up to DHCP. "
      "Now the laptop knows its own address, its router, and the DNS server. It has joined the network."),
]
SCENES += pause_question(
    "A new laptop sends DHCP discover. What are the source and destination IP addresses of that packet?",
    ["Source: its MAC address, destination: the router", "Source 0.0.0.0, destination 255.255.255.255", "Source 255.255.255.255, destination 0.0.0.0", "Source: the DHCP server, destination: the laptop"], 1,
    "No address yet: source 0.0.0.0, and broadcast to 255.255.255.255 because the server's address is unknown.",
    "Pause and think. A new laptop sends DHCP discover. What are the source and destination IP addresses of that packet?",
    "The answer is B. The laptop has no address yet, so it uses zero dot zero dot zero dot zero as source, and it broadcasts to two fifty-five dot two fifty-five dot two fifty-five dot two fifty-five because it doesn't know where the server is.")

SCENES += [
    # ---- DHCP relay
    S(custom("When the server is far away", p_relay_def),
      "There is one complication from Recitation six. A router does not forward broadcasts. So what if the DHCP server is on a different network? The router R0 is configured as a relay agent. "
      "It picks up the client's broadcast and forwards it to the server as a unicast, and forwards the server's reply back to the client. Several past exams state explicitly that R0 is a DHCP relay agent, so you must know this.",
      exam="Exams: 'R0 is a DHCP relay agent'"),
    S(custom("DHCP relay: the messages", p_relay(1)),
      "Look at the table. First, the client's discover goes out as a broadcast from the client's MAC, with source zero dot zero dot zero dot zero."),
    S(custom("DHCP relay: the messages", p_relay(2)),
      "The relay, R0, forwards it to the server as a unicast, from R0's own address on the server side to the server's address. It adds a field called GIADDR, the gateway address, here two twenty-three dot one dot one dot three. It tells the server which subnet the client belongs to."),
    S(custom("DHCP relay: the messages", p_relay(3)),
      "The server picks an address from the pool of that client's subnet, and sends the offer to the relay in unicast."),
    S(custom("DHCP relay: the messages", p_relay(4)),
      "And the relay sends the offer to the client as a broadcast on the client's side. Request and ACK follow the same pattern. So, on the client's LAN, you hear a broadcast discover and a broadcast offer, now coming from the router's interface. "
      "If the server had a pool only for its own subnet, the arrangement wouldn't work: it needs a pool for the client's subnet."),

    # ---- chapter: ARP
    S(definition("Name vs. door", "You know your friend's name, but to deliver a package you need the number of the door on their street.",
                 "ARP: you know the destination's IP address, but on a LAN frames need a MAC address. ARP finds it.", "An everyday analogy"),
      "Now ARP, the Address Resolution Protocol. The analogy: you know your friend's name, but to deliver a package you need the door number. "
      "Once you have an IP address, you still need the MAC address of the destination on the local link, because frames travel by MAC. ARP finds the MAC address that belongs to an IP address.", chapter="ARP and crossing a router"),
    S(custom("ARP: a LAN with four hosts", p_arp(0)),
      "The question the lecture asks: how do I find the MAC address of B, knowing B's IP address? Every node on the LAN, host or router, keeps an ARP table. Each entry holds an IP address, a MAC address, and a time to live. The time to live is typically twenty minutes. "
      "Here is a LAN with four hosts, each with an IP address and a MAC address."),
    S(custom("Building the ARP table", p_arp(1)),
      "When the first host wants to send to dot fourteen and has no entry in its table, it broadcasts: who has IP address one thirty-seven dot one ninety-six dot seven dot fourteen? Everyone on the LAN hears it, but only the owner will answer."),
    S(custom("Building the ARP table", p_arp(2)),
      "The owner replies directly to the asker, in unicast: that's me, and my MAC address is fifty-eight dash twenty-three dash D seven, and so on. The lecture's own example uses a generic address and the same kind of answer."),
    S(custom("Building the ARP table", p_arp(3)),
      "The asker caches the result in its ARP table, with a time to live of about twenty minutes. Next time it can skip the question. No network administrator needs to be involved. The table builds itself."),
    S(bullets("ARP: details from Recitation 6", [
        "The ARP request is a broadcast, the response is a unicast",
        "ARP messages are layer 2: they stay inside the broadcast domain, routers do not forward them",
        "If a valid entry exists in the table, no request is sent",
        "A host can ask for its OWN address: no reply means it is free",
        "First reply wins: a race that enables ARP spoofing",
        "The ARP table maps IP to MAC. A switch table maps MAC to port. Different tables!"]),
      "A few details from Recitation six. The request is a broadcast and the response is a unicast. ARP messages live at layer two: routers do not forward them to other networks. If the table already has a valid entry, nothing is sent. "
      "A neat trick: a host can ask for its own address, and if nobody answers, the address is free. And the first reply wins, which opens the door to ARP spoofing. One more warning: the ARP table maps IP to MAC, while a switch table maps MAC to port. Don't mix them up."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(0)),
      "Now the main event of this video, the lecture's walkthrough. A sends a datagram to B, across a router R. Assume A knows B's IP address. "
      "A is on one LAN, with IP one eleven dot one eleven dot one eleven dot one eleven. B is on another LAN. The router has two interfaces, each with its own IP address and its own MAC address. This is the example to practice."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(0)),
      "Step one. A creates an IP datagram with source IP A, and destination IP B. A sees that B is not in its own subnet, so the packet must go to the router. "
      "That is the decision the subnet mask makes: inside my subnet, go directly; outside my subnet, go to the default gateway."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(0)),
      "Step two. A needs the MAC address of the router's left interface, the one with IP one eleven dot one eleven dot one eleven dot one ten. A uses ARP to get it. The question is for the router's address, not for B's. "
      "A can't ARP for B at all, because B is on another network and ARP broadcasts never cross the router."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(1)),
      "Step three. A creates a link-layer frame. Its destination MAC is the router's MAC address, and inside the frame is the datagram from A to B. A's network card sends it. Notice the first row: source MAC is A, destination MAC is the router, but the IP addresses are A and B."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(1)),
      "Step four. The router's card receives the frame. The router decodes the IP datagram out of the Ethernet frame and sees that it is destined for B. The old frame is thrown away: it has done its job on LAN one."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(2)),
      "Step five. The router uses ARP, on its right interface, to find B's MAC address. Remember: the router has two ARP tables, one for each network it touches."),
    S(custom("Routing across LANs: A sends to B through router R", p_cross(4)),
      "Step six. The router creates a brand new frame, containing the same A to B datagram, and sends it to B. Now the source MAC is the router's right interface, and the destination MAC is B. And the IP addresses? Exactly the same as before: source A, destination B."),
    S(custom("The rule to remember", p_cross(6)),
      "So here is the rule. The IP addresses stay the same from end to end: A and B. The MAC addresses change at every hop, because a MAC address only means something on one local link. "
      "Recitation six draws the same thing with symbols: A to R0 is source MAC a, destination MAC c; R0 to B is source d, destination b; the IP columns stay A and B. The router also decrements the time to live. Important for the exam.",
      exam="IPs end to end, MACs change per hop"),
    S(custom("Broadcast domains", p_domains(0)),
      "One more idea from the recitation: broadcast domains. A router blocks broadcasts, so each router leg belongs to a different broadcast domain. A network with one router and two sides has two broadcast domains."),
    S(custom("Broadcast domains", p_domains(1)),
      "In a bigger example from the recitation, there are six LANs and three links between routers, so nine broadcast domains. Every link between routers counts. The practical consequence: when a host boots and broadcasts, those messages are heard only on its own LAN, and nowhere else."),
]
SCENES += pause_question(
    "Host A (subnet 10.0.1.0/24) sends to server D (10.0.2.20) through router R (interface 10.0.1.1). Whose MAC address does A ask for with ARP?",
    ["D's MAC", "R's MAC on A's side (10.0.1.1)", "The DNS server's MAC", "A's own MAC"], 1,
    "D is on another subnet: A sends the frame to the router, so it ARPs for 10.0.1.1.",
    "Pause and think. Host A, in subnet ten dot zero dot one, sends to server D at ten dot zero dot two dot twenty, through router R whose near interface is ten dot zero dot one dot one. Whose MAC address does A ask for with ARP?",
    "The answer is B, the router's MAC address on A's side. D is on a different subnet, so A hands the frame to the router. ARP can't reach D anyway, because ARP broadcasts do not cross the router. This mirrors the Week Seven recap question.")

SCENES += [
    # ---- chapter: exam table
    S(bullets("Exam: Question 1 has a message table", [
        "Every exam has a big Question 1 with a network figure (LANs, switches, router R0, DNS and DHCP servers)",
        "One sub-question: 'Host H boots for the first time and sends a message to a hostname. Fill in the table of messages'",
        "Columns: src IP, dst IP, src MAC, dst MAC, protocol, message type, short description",
        "Worth 7 to 10 points, in all 11 exams",
        "This is where this video pays off"],
        note="Past exams: 2017 B, 2018 A, 2019 A and B, 2020 B, 2023 A and B, 2024 A and B, 2025 A and B."),
      "Now the part that pays off most. Every exam has a big Question 1, with a network figure: LANs drawn as horizontal bars, switches, a router called R0, and a DNS and a DHCP server. "
      "One sub-question always says: host H has just booted for the first time and sends a message to a web address. Fill in a table of all the messages. It is worth seven to ten points. Since two thousand nineteen the table has both IP and MAC columns. "
      "Important for the exam: in all eleven past exams, this table is there. Let's learn it as a recipe.",
      chapter="Exam: the message table", exam="Q1 of EVERY exam: first-message table"),
    S(bullets("The recipe, rule by rule", [
        "1. DHCP first: discover, offer, request, ACK (the host has no IP yet)",
        "2. ARP for a MAC ONLY when the target is on the SAME LAN",
        "3. Anything off the host's subnet is sent to R0's MAC. So the host must ARP for R0 once",
        "4. DNS query, then DNS response (the host needs the website's IP)",
        "5. Finally the UDP or TCP message to the website",
        "Leave irrelevant fields EMPTY (ARP has no IP columns). Do not invent."]),
      "Here is the recipe, rule by rule. One: DHCP first, four messages, because the host has no address yet. Two: ARP is used to find a MAC address only when the target is on the same LAN as the host. "
      "Three: anything that is off the host's subnet is sent to R0's MAC address, the default gateway, so the host must ARP once for R0's MAC. Four: the DNS query and response, to learn the website's IP. Five: finally the message to the website. "
      "And a last rule from the graders: fill only the relevant fields. ARP messages have no IP columns, so leave them empty.",
      exam="Recipe: DHCP, ARP (same LAN only), DNS, data"),
    S(custom("Worked mini-table: DNS server behind R0", exam_table(MINI, 4)),
      "Let's build a mini-table. Setup, like the 2023 Moed A exam: host H3 has just booted. The DHCP server is on H3's side of R0, reachable through switches, so no relay is involved. The DNS server and the website are behind R0. "
      "Rows one to four are DHCP. Discover: source IP zero dot zero dot zero dot zero, destination the broadcast two fifty-five address. Source MAC H3, destination MAC broadcast. The offer and the ACK come from the DHCP server, again to the broadcast addresses. The exams write BC three and BC two for IP broadcast and Ethernet broadcast."),
    S(custom("Worked mini-table: DNS server behind R0", exam_table(MINI, 6)),
      "Now H3 wants to send to the DNS server, but the DNS server is behind R0, so it is off the subnet. H3 must send the frame to R0's MAC. So it first runs ARP: the request has source MAC H3, destination MAC broadcast, and asks for R0's IP. IP columns stay empty. "
      "The response is a unicast from R0 to H3. Notice we do not ARP for the DNS server: it is not on our LAN."),
    S(custom("Worked mini-table: DNS server behind R0", exam_table(MINI, 8)),
      "Row seven is the DNS query, a UDP message. IP: from H3 to the DNS server. MAC: from H3 to R0, because it leaves the subnet. Row eight is the response, from the DNS server's IP to H3, but on this LAN the frame comes from R0's MAC to H3's MAC. The IP addresses are end to end, the MAC addresses are hop by hop."),
    S(custom("Worked mini-table: DNS server behind R0", exam_table(MINI, 9, "ARP for R0 was needed only once. The final message reuses it: dst MAC = R0, dst IP = the website.")),
      "Row nine is the real message. The destination IP is the website, and the destination MAC is R0 again. We don't ARP for R0 a second time, because H3 already knows it. This table, row for row, is the official solution of 2023 Moed A."),
    S(custom("Variant: DNS server on the SAME LAN as the host", exam_table(VARIANT, 6, rh=58, size=26)),
      "Now a variant, like the 2025 Moed A exam. This time the DNS server is on H1's own LAN. After the four DHCP rows, H1 needs the DNS server's MAC, so it runs ARP for the DNS server, directly. A broadcast request, a unicast response from the DNS server."),
    S(custom("Variant: DNS server on the SAME LAN as the host", exam_table(VARIANT, 11, rh=58, size=26)),
      "Then the DNS query goes directly: destination MAC is the DNS server, not R0. The response comes straight back. Only afterwards, for the website, which is off the subnet, does H1 ARP for R0's MAC, and then sends the final message with destination MAC R0. "
      "So in 2023 B and 2025 A the DNS was on the host's side of R0, and in 2023 A and 2025 B it was behind R0. Always look at the figure first: where do DNS, DHCP and R0 sit relative to the host?"),
    S(bullets("Where marks are lost", [
        "Wrong destination MAC: off-subnet traffic goes to R0's MAC, not the website's MAC",
        "ARP for the DNS server when it sits behind R0 (not allowed: not on the LAN)",
        "ARP for the website (never: it is not on the LAN)",
        "Filling irrelevant fields (IP for ARP, or '?')",
        "Imprecise DHCP details: forgetting 0.0.0.0 and the broadcast addresses",
        "If DHCP is via the relay R0, the client-side offer comes from R0's interface"],
        note="Based on grader comments on a graded 2018-19 student exam, plus the logic of the recipe."),
      "Where can students lose marks? Using the website's MAC as the destination, instead of R0's. Sending an ARP request for the DNS server when it is behind R0. Sending ARP for the website, which is never on the LAN. "
      "Filling irrelevant fields, for example writing IP addresses on ARP rows, or question marks. Or being imprecise about the DHCP rows, forgetting the zero address and the broadcast addresses. And when DHCP goes through the relay, remember that on the client's LAN the offer comes from R0's interface.",
      exam="Common lost marks in the Q1 table"),
    S(custom("Recitation 6, Problem 1: a new PC loads www.youtube.com", exam_table(R6P1, 12, rh=56, size=26)),
      "Finally, Recitation six, Problem one. A new PC connects and browses to YouTube. DHCP and DNS are in the LAN, and every other component has been active for a long time. Here are the twelve steps: four DHCP, ARP and DNS, ARP for the default gateway, then the HTTP request and response. "
      "It has the same pattern as the exams. Try covering the table and building it yourself before you look. Notice that here the gateway is ARPed after the DNS, because DNS was on the LAN."),
]
SCENES += pause_question(
    "Host H has just booted. The DNS server is behind R0 (not on H's LAN). H sends the DNS query. What is the destination MAC of that frame?",
    ["The DNS server's MAC", "Broadcast", "R0's MAC (the interface on H's LAN)", "The DHCP server's MAC"], 2,
    "Off-subnet traffic goes to the default gateway's MAC. (Like 2023 Moed A, Q1.5.)",
    "Pause and think. Host H has just booted. The DNS server is behind R0, not on H's LAN. H sends the DNS query. What is the destination MAC of that frame?",
    "The answer is C, R0's MAC address, the interface that sits on H's LAN. The destination IP is the DNS server, but the frame is addressed to the next hop on this link. This is exactly the point graders check.")

SCENES += [
    S(bullets("Common mix-ups", [
        "An IP address belongs to an INTERFACE, not to a machine. A router has several",
        "MAC = flat, local link, never changes. IP = hierarchical, end to end",
        "ARP table (IP to MAC) is NOT the switch table (MAC to port)",
        "Dst IP = the final destination. Dst MAC = the NEXT HOP on this link",
        "ARP and DHCP broadcasts do NOT cross a router (unless a relay is set up)",
        "A bigger number after the slash means a SMALLER subnet"]),
      "Common mix-ups. An IP address belongs to an interface, not to a machine. MAC addresses are flat and local; IP addresses are hierarchical and end to end. The ARP table maps IP to MAC; the switch table maps MAC to port. "
      "The destination IP is the final destination, but the destination MAC is the next hop on this link. Broadcasts from ARP and DHCP don't cross a router, unless a relay is configured. "
      "And a bigger number after the slash means a longer prefix and a smaller subnet.", chapter="Summary"),
    S(bullets("More mix-ups", [
        "The slide says the DHCP discover and offer are optional; request and ACK are the essential pair",
        "DHCP gives the address AND the default gateway, DNS server and mask",
        "A router's two ARP tables: one for each network it touches",
        "The router decrements TTL; it does not copy the Ethernet header, it makes a new one",
        "Longest prefix wins, not the first prefix that matches"]),
      "More mix-ups. DHCP discover and offer are marked optional in the lecture, but in exam tables we write all four messages. DHCP gives much more than an address: the gateway, the DNS server, and the mask. "
      "A router has a separate ARP table for each network it touches. A router creates a new Ethernet frame at each hop and lowers the time to live. "
      "And when several prefixes match, the longest one wins, not the first."),
    S(bullets("Summary", [
        "IP address = 32 bits, on an INTERFACE. Subnet part + host part. CIDR: a.b.c.d/x",
        "Subnets: detach the router interfaces; each island is a subnet. Aggregation and longest-prefix match",
        "ICANN gives blocks to ISPs; ISPs slice them for organizations",
        "IPv4 header: addresses, TTL, upper layer (6 TCP, 17 UDP, 1 ICMP) and more",
        "DHCP: discover, offer, request, ACK (0.0.0.0 to 255.255.255.255, ports 68 and 67); a relay for far servers",
        "ARP: broadcast request, unicast reply. Crossing a router: IPs stay, MACs change per hop"]),
      "Let's summarize. An IP address is thirty-two bits and belongs to an interface. It splits into a subnet part and a host part, written with CIDR as a slash x. "
      "To find subnets, detach the router interfaces. Aggregation shrinks routing tables, and the longest prefix wins. ICANN gives blocks to ISPs, and ISPs slice them. "
      "The IPv4 header holds the addresses, the time to live and the upper layer field. DHCP has four messages from zero address to broadcast, and uses a relay for faraway servers. "
      "ARP finds MAC addresses with a broadcast request and a unicast reply. And crossing a router, the IPs stay and the MACs change at each hop."),
    S(bullets("Answer from memory before video 9", [
        "1. Write the four DHCP messages, with source and destination IP of the first one.",
        "2. A on LAN 1 sends to B on LAN 2 through router R. List src MAC, dst MAC, src IP, dst IP on each of the two links.",
        "3. A host boots and sends to a website. DNS is behind R0. Which messages appear? Which ARP requests?",
        "Then try the questions under this video on the course website."]),
      "Before you start video nine, close your notes and answer these from memory. One: write the four DHCP messages, with the source and destination of the first. "
      "Two: A on one LAN sends to B on another, through a router. List the four addresses on each link. "
      "Three: a host boots and sends to a website, with DNS behind R0. Which messages appear, and which ARP requests? Then try the questions on the course website. "
      "In the next video, we answer a question we have been postponing: how does the host turn a website name into an IP address? That's DNS."),
]

QUESTIONS = [
    {"q": "How many addresses does the subnet 200.23.16.0/23 contain (including the first and last)?",
     "options": ["23", "256", "512", "1024"], "answer": 2,
     "explain": "The host part has 32 - 23 = 9 bits, so 2 to the 9 = 512 addresses."},
    {"q": "An IP address identifies:",
     "options": ["A machine", "A network interface", "A user", "A network cable"], "answer": 1,
     "explain": "IP addresses belong to interfaces. A router has several, so it has several addresses."},
    {"q": "Using the recipe 'detach every router interface', how many subnets are there in the triangle of three routers on slide 10 (three host LANs plus three router-to-router links)?",
     "options": ["3", "4", "6", "9"], "answer": 2,
     "explain": "3 host LANs + 3 router-router links = 6. Note: the slide itself does not state the answer; it is derived with the recipe."},
    {"q": "A packet to 200.23.18.5 matches both 200.23.16.0/20 (via ISP 1) and 200.23.18.0/23 (via ISP 2). Where does it go?",
     "options": ["ISP 1: it was announced first", "ISP 2: the longer prefix is more specific", "Both", "It is dropped"], "answer": 1,
     "explain": "Longest-prefix match: the /23 beats the /20."},
    {"q": "A new host sends DHCP discover. Which source and destination IP addresses does the packet carry?",
     "options": ["0.0.0.0 and 255.255.255.255", "255.255.255.255 and 0.0.0.0", "The router's IP and the DHCP server's IP", "The host's MAC and the server's MAC"], "answer": 0,
     "explain": "The host has no address (0.0.0.0) and doesn't know the server, so it broadcasts. UDP ports: client 68, server 67."},
    {"q": "Host H boots, its DNS server is behind R0. In the message table, which ARP request(s) appear before the DNS query?",
     "options": ["For the DNS server's MAC", "For R0's MAC", "For the website's MAC", "None: ARP is not needed"], "answer": 1,
     "explain": "H must send the frame to R0's MAC, so it ARPs for R0 only. (Like 2023 Moed A, Q1.5 and 2025 Moed B, Q1.4.)", "exam": True},
    {"q": "Host H sends a UDP message to a website on the Internet. What are the destination IP and the destination MAC of the frame on H's LAN?",
     "options": ["IP: website, MAC: website", "IP: website, MAC: R0", "IP: R0, MAC: R0", "IP: website, MAC: broadcast"], "answer": 1,
     "explain": "The destination IP is the final destination. The destination MAC is the next hop, R0. (Like every Q1 message table.)", "exam": True},
    {"q": "A sends to B through a router. Which of these change when the packet crosses the router?",
     "options": ["Source and destination IP", "Source and destination MAC", "Both", "Neither"], "answer": 1,
     "explain": "IP addresses stay end to end; the MACs are rewritten at every hop (the TTL also drops by one). Recitation 6 and the lecture, slides 72-73."},
    {"q": "Can host A learn B's MAC address with ARP if B is on a different LAN behind a router?",
     "options": ["Yes, the ARP broadcast crosses the router", "No: ARP is local to the broadcast domain, A asks for the router's MAC", "Yes, but only with a relay", "No: ARP is not used anymore"], "answer": 1,
     "explain": "Routers do not forward ARP broadcasts. A resolves the MAC of its gateway instead."},
    {"q": "Why does a DHCP relay agent exist?",
     "options": ["To make DHCP faster", "Because routers do not forward broadcasts and the DHCP server is on another network", "To encrypt DHCP messages", "To replace ARP"], "answer": 1,
     "explain": "The relay (R0) receives the client's broadcast and forwards it in unicast to the server, adding GIADDR, and returns the reply. (Like 2019 Moed A and 2020 Moed B, which state R0 is a relay.)", "exam": True},
    {"q": "Explain, in your own words, how a host with no IP address manages to get one using DHCP. Mention the four messages and why broadcast is used.",
     "open": True,
     "explain": "The host broadcasts DHCP discover (src 0.0.0.0, dst 255.255.255.255) because it has no address and doesn't know the server. A server answers with an offer (yiaddr, lifetime). The host broadcasts a request for that offer, and the server sends an ACK. DHCP messages are UDP, ports 68 (client) and 67 (server). The ACK can also carry the default gateway, DNS server and mask."},
    {"q": "Host H1 has just booted. The DHCP server and the DNS server are on H1's LAN; the website is behind R0. List, in order, all the messages in the table with src/dst MAC (leave irrelevant fields empty).",
     "open": True,
     "explain": "DHCP discover (H1 to broadcast, 0.0.0.0 to broadcast), DHCP offer (server to broadcast), DHCP request, DHCP ACK; ARP request for the DNS server (H1 to broadcast), ARP response (DNS to H1); DNS query (H1 to DNS server, MAC to DNS), DNS response; ARP request for R0 (H1 to broadcast), ARP response (R0 to H1); UDP to the website (src IP H1, dst IP website, src MAC H1, dst MAC R0). (Like 2025 Moed A, Q1.4.)"},
]

EXAM_FOCUS = [
    "The Question 1 message table (every exam, 8-10 points): DHCP x4, ARP only for MACs on the same LAN, ARP for R0, DNS, final UDP/TCP with dst MAC = R0.",
    "IP addresses stay end to end; MAC addresses change at each hop. Know what each column holds in each row.",
    "DHCP details: 0.0.0.0 to broadcast, ports 68/67, and the relay agent R0 with GIADDR.",
    "Subnet and prefix arithmetic: /x means x network bits; 2 to the (32 - x) addresses; local or via the gateway.",
    "Where the DNS and DHCP servers sit compared to the host decides which ARP rows exist.",
]

EXAM_PRACTICE = [
    "Q1 sub-item 'host boots and sends to a hostname: fill the message table' in every exam: 2017 Moed B Q1.5 (exam/67594_2017_1_2_1.pdf), 2018 Moed A Q1.5 (exam/67594_2018_1_1_1.pdf), 2019 Moed A Q1.5 (exam/67594_2019_1_1_1.pdf, with relay and MAC columns), 2019 Moed B Q1.5 (exam/67594_2019_1_2_1.pdf, relay and MAC columns), 2020 Moed B Q1.5 (exam/67594_2020_1_2_1.pdf, relay).",
    "2023 Moed A Q1.5 (exam/67594_2023_1_1_1.pdf); official solution: exam/exam - solved/Exam_2023A_-_solution.pdf. 2023 Moed B Q1.5 (exam/67594_2023_1_2_1.pdf); official solution: exam/exam - solved/Exam 2023B - solution (1).pdf.",
    "2024 Moed A Q1.4 (exam/67594_2024_2_1_1.pdf), 2024 Moed B Q1.4 (exam/67594_2024_2_2_1.pdf).",
    "2025 Moed A Q1.4 (exam/67594_2025_1_1_1.pdf); official solution: exam/exam - solved/moed-a-sol.pdf. 2025 Moed B Q1.4 (exam/67594_2025_1_2_1.pdf); official solution: exam/exam - solved/moed-b-sol.pdf.",
    "Recitation 6 (Recitations/Recitation 6.pdf), Problem 1 (slides 74-75), Problem 4 (slides 81-86), and DHCP relay example (slides 55-58).",
    "2024 Moed A Q4 part 1: wrong DHCP configuration, can host A reach the DNS server? (exam/67594_2024_2_1_1.pdf; checks the subnet mask and local-versus-gateway decision).",
    "Short explanations of ARP, DHCP and DNS: 2019 Moed B Q4.1 (exam/67594_2019_1_2_1.pdf), 2023 Moed A Q4.1 (ARP).",
]

CHEATSHEET = [
    "IP address: 32 bits, belongs to an INTERFACE. a.b.c.d/x: first x bits = subnet part, the rest = host part; 2 to the (32 - x) addresses.",
    "Subnet recipe: detach every router interface; each island is a subnet (router-to-router links count).",
    "Route aggregation: one short prefix for many; longest-prefix match wins.",
    "ICANN gives address blocks to ISPs; ISPs slice them for organizations. A /8 = 2^24, a /16 = 2^16 addresses.",
    "IPv4 header fields: version, header length, type of service, total length, identifier/flags/offset, TTL, upper layer (6 TCP, 17 UDP, 1 ICMP), checksum, src IP, dst IP.",
    "DHCP: discover, offer, request, ACK. 0.0.0.0 to 255.255.255.255, ports client 68 / server 67, yiaddr, lease (3600 s), also gives gateway, DNS, mask.",
    "DHCP relay: R0 forwards broadcasts as unicast, adds GIADDR; the server picks from the client's subnet pool.",
    "ARP: broadcast 'who has IP x?', unicast reply with MAC; table <IP; MAC; TTL about 20 min>. Does not cross routers.",
    "Crossing a router: IPs unchanged end to end; MACs rewritten per hop; TTL minus 1; the router has one ARP table per LAN.",
    "Q1 table: DHCP x4; ARP only for same-LAN targets; off-subnet frames go to R0's MAC; ARP rows leave IP empty; ARP for R0 once.",
]
