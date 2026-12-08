from engine import *

L4 = "lectures/4 IP.pptx.pdf"

VIDEO = {
    "id": "v09-dns",
    "number": 9,
    "lecture": 4,
    "lecture_title": "IP",
    "title": "DNS: turning names into addresses",
    "subtitle": "How a name like www.cnn.com becomes an IP address, who answers, and why caching makes it fast",
    "source": "Lecture 4, slides 27-44",
    "recitation": "Recitation 6 (Layer 3) and Week 7 Recap",
}

# ---------------- helpers ----------------
_engine_box = box
def box(d, xy, text="", fill=LIGHT, outline=(51, 65, 85), size=34, color=INK, bold=False, radius=18, width=3):
    """Like the engine box, but keeps explicit newlines in the text."""
    if "\n" not in text:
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

def panel(d, text, y=830, h=160, fill=CARD, outline=ORANGE, size=34, color=INK):
    box(d, (100, y, 1820, y + h), "", fill=fill, outline=outline)
    text_block(d, (140, y + 18), text, size, color, maxw=1620, spacing=1.25)

# ---------------- diagrams ----------------
def p_alias(step):
    def p(d, im):
        text_block(d, (100, 150), "Many names, one machine  /  one name, many machines", 40, INK, True)
        # top
        names = ["www.reddit.com", "www.foursquare.com", "www.huffingtonpost.com"]
        if step >= 0:
            for i, n in enumerate(names):
                y = 240 + i * 100
                box(d, (140, y, 640, y + 76), n, fill=CARD, outline=PURPLE, size=32)
                arrow(d, (650, y + 38), (1090, 360), TEAL, 5)
            box(d, (1100, 300, 1500, 420), "ONE server", fill=PALE_TE, outline=TEAL, size=38, bold=True)
            text_block(d, (1540, 330), "aliases", 36, TEAL, True)
        if step >= 1:
            box(d, (140, 640, 640, 716), "www.google.com", fill=CARD, outline=ORANGE, size=34)
            for i in range(4):
                y = 570 + i * 100
                arrow(d, (650, 678), (1090, y + 38), ORANGE, 5)
                box(d, (1100, y, 1500, y + 76), f"server {i + 1}", fill=PALE_OR, outline=ORANGE, size=32)
            text_block(d, (1540, 670), "load\nbalancing", 36, ORANGE, True)
    return p

def p_cdn(step):
    def p(d, im):
        text_block(d, (100, 150), "Same name, different answers, depending on where you are", 40, INK, True)
        box(d, (100, 300, 560, 460), "User on the\nwest coast", fill=PALE_PU, outline=PURPLE, size=36, bold=True)
        box(d, (1360, 300, 1820, 460), "User on the\neast coast", fill=PALE_PU, outline=PURPLE, size=36, bold=True)
        center_text(d, 960, 240, "asking for the same name: www.netflix.com", 34, GREY)
        if step >= 1:
            box(d, (100, 620, 560, 760), "nearby server\n(west)", fill=PALE_TE, outline=TEAL, size=36, bold=True)
            box(d, (1360, 620, 1820, 760), "nearby server\n(east)", fill=PALE_TE, outline=TEAL, size=36, bold=True)
            arrow(d, (330, 470), (330, 610), TEAL, 7, both=True)
            arrow(d, (1590, 470), (1590, 610), TEAL, 7, both=True)
        if step >= 2:
            box(d, (500, 820, 1420, 960), "Responses may vary based on geography, ISP, etc.\nShorter distance means lower delay.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

NODES = {
    "root": ("(root)", 960, 215, 0, None),
    "com": ("com", 220, 335, 0, "root"), "edu": ("edu", 520, 335, 0, "root"), "mil": ("mil", 820, 335, 0, "root"),
    "uk": ("uk", 1200, 335, 0, "root"), "arpa": ("arpa", 1620, 335, 0, "root"),
    "google": ("google", 220, 455, 1, "com"), "darpa": ("darpa", 820, 455, 1, "mil"),
    "bar": ("bar", 520, 455, 2, "edu"), "west": ("west", 430, 575, 2, "bar"), "east": ("east", 610, 575, 2, "bar"),
    "foo": ("foo", 430, 695, 2, "west"), "my": ("my", 610, 695, 2, "east"),
    "ac": ("ac", 1200, 455, 3, "uk"), "cam": ("cam", 1200, 575, 3, "ac"), "usr": ("usr", 1200, 695, 3, "cam"),
    "in": ("in-addr", 1620, 455, 4, "arpa"),
}

def p_tree(step):
    def p(d, im):
        red = {"my", "east", "bar", "edu", "root"} if step >= 2 else set()
        blue = {"usr", "cam", "ac", "uk", "root"} if step >= 3 else set()
        for k, (lab, x, y, s, par) in NODES.items():
            if s > step or par is None:
                continue
            px, py = NODES[par][1], NODES[par][2]
            col = RED if (k in red and par in red) else (CYAN if (k in blue and par in blue) else DIM)
            d.line([(px, py + 28), (x, y - 28)], fill=col, width=(6 if col != DIM else 3))
        for k, (lab, x, y, s, par) in NODES.items():
            if s > step:
                continue
            col = RED if k in red else (CYAN if k in blue else PURPLE)
            fill = CARD
            box(d, (x - 80, y - 28, x + 80, y + 28), lab, fill=fill, outline=col, size=30, color=col if col != PURPLE else INK, bold=True, radius=14)
        if step >= 0:
            text_block(d, (100, 830), "Top-level domains (TLDs): generic ones (com, edu, mil ...), country ones (uk ...), and arpa.", 34, GREY, maxw=1700)
        if step >= 2:
            center_text(d, 520, 770, "my.east.bar.edu", 36, RED, True)
        if step >= 3:
            center_text(d, 1200, 770, "usr.cam.ac.uk", 36, CYAN, True)
        if step >= 4:
            center_text(d, 1620, 530, "used for reverse\nlookups", 28, GREY)
    return p

def p_query(step):
    desc = [
        "",
        "1. The host asks its local DNS server: what is the IP address of gaia.cs.umass.edu?",
        "2. The local server has nothing cached, so it asks a root server.",
        "3. The root says: I don't know it, but ask the edu server (a referral).",
        "4. The local server asks the edu server.",
        "5. The edu server refers it to the authoritative server dns.cs.umass.edu.",
        "6. The local server asks the authoritative server.",
        "7. The authoritative server answers with the IP address.",
        "8. The local server returns the answer to the host. Only now can the host connect.",
    ]
    def p(d, im):
        host, loc, root, edu, auth = (180, 520), (700, 520), (1330, 280), (1330, 520), (1330, 760)
        box(d, (40, 450, 320, 590), "requesting host\ncs.huji.ac.il", fill=PALE_PU, outline=PURPLE, size=30, bold=True)
        box(d, (540, 450, 860, 590), "local DNS server\n132.65.16.7", fill=PALE_TE, outline=TEAL, size=30, bold=True)
        box(d, (1170, 220, 1500, 340), "root DNS server", fill=CARD, outline=ORANGE, size=30, bold=True)
        box(d, (1170, 460, 1500, 580), "edu DNS server", fill=CARD, outline=ORANGE, size=30, bold=True)
        box(d, (1170, 700, 1700, 820), "authoritative DNS server\ndns.cs.umass.edu", fill=CARD, outline=ORANGE, size=30, bold=True)
        def num(pt, n, col):
            circle(d, pt, 24, fill=BG, outline=col, width=4)
            center_text(d, pt[0], pt[1], str(n), 28, col, True)
        arrs = {
            1: ((320, 505), (540, 505), PURPLE, (430, 470)),
            8: ((540, 545), (320, 545), GREEN, (430, 582)),
            2: ((860, 480), (1170, 290), PINK, (1000, 360)),
            3: ((1170, 320), (860, 495), TEAL, (1070, 440)),
            4: ((860, 515), (1170, 505), PINK, (1010, 480)),
            5: ((1170, 545), (860, 545), TEAL, (1010, 575)),
            6: ((860, 570), (1170, 735), PINK, (1000, 700)),
            7: ((1170, 780), (860, 590), GREEN, (1070, 700)),
        }
        for n in range(1, min(step, 8) + 1):
            a, b, col, lp = arrs[n]
            arrow(d, a, b, col, 6, head=20)
            num(lp, n, col)
        if step >= 1:
            panel(d, desc[min(step, 8)], y=870, h=110, size=34)
    return p

def p_recursive(step):
    def p(d, im):
        box(d, (80, 170, 940, 270), "Recursive: do it all for me", fill=PALE_PU, outline=PURPLE, size=40, color=PURPLE, bold=True)
        box(d, (980, 170, 1840, 270), "Iterative: tell me who to ask next", fill=PALE_OR, outline=ORANGE, size=40, color=ORANGE, bold=True)
        if step >= 0:
            box(d, (100, 380, 380, 480), "host", fill=CARD, outline=PURPLE, size=36, bold=True)
            box(d, (640, 380, 920, 480), "local server", fill=CARD, outline=PURPLE, size=34, bold=True)
            arrow(d, (390, 410), (630, 410), PURPLE, 6, label="name?", label_size=30)
            arrow(d, (630, 455), (390, 455), GREEN, 6, label="the IP", label_size=30, label_offset=(0, 35))
            text_block(d, (100, 540), "The host waits. The server takes over the job and returns the final answer.", 34, INK, maxw=800)
        if step >= 1:
            box(d, (1000, 380, 1280, 480), "local server", fill=CARD, outline=ORANGE, size=34, bold=True)
            box(d, (1560, 380, 1820, 480), "root / TLD", fill=CARD, outline=ORANGE, size=34, bold=True)
            arrow(d, (1290, 410), (1550, 410), ORANGE, 6, label="name?", label_size=30)
            arrow(d, (1550, 455), (1290, 455), TEAL, 6, label="ask them", label_size=30, label_offset=(0, 35))
            text_block(d, (1000, 540), "The server answers: I don't know, but ask this server. The ASKER does the work and goes on to the next one.", 34, INK, maxw=820)
        if step >= 2:
            panel(d, "In the lecture's picture: host to local server = recursive (arrows 1 and 8). Local server to root, edu and authoritative servers = iterative (arrows 2 to 7).", y=800, h=170, size=36, color=ORANGE)
    return p

def p_foobar(step):
    def p(d, im):
        box(d, (80, 170, 560, 330), "Startup FooBar\nblock from ISP:\n212.44.9.128/24", fill=PALE_PU, outline=PURPLE, size=32, bold=True)
        box(d, (80, 470, 560, 630), "Registrar", fill=CARD, outline=ORANGE, size=40, bold=True)
        box(d, (680, 440, 1840, 700), "", fill=PALE_OR, outline=ORANGE)
        center_text(d, 1260, 475, ".com TLD server", 34, ORANGE, True)
        box(d, (680, 760, 1840, 990), "", fill=PALE_TE, outline=TEAL)
        center_text(d, 1260, 790, "FooBar's own authoritative server  dns1.foobar.com", 32, TEAL, True)
        if step >= 1:
            arrow(d, (320, 340), (320, 460), PURPLE, 6, label="register foobar.com:\nname + IP of my server", label_size=26, label_offset=(190, 0))
        if step >= 2:
            arrow(d, (570, 550), (670, 550), ORANGE, 6)
            text_block(d, (720, 520), "(foobar.com, dns1.foobar.com, NS)\n(dns1.foobar.com, 212.44.9.129, A)", 34, INK, maxw=1100)
            text_block(d, (720, 625), "name, value, type", 26, GREY)
        if step >= 3:
            text_block(d, (720, 830), "(www.foobar.com, <web server address>, A)\n(foobar.com, <mail server name>, MX)", 34, INK, maxw=1100)
    return p

def p_rr(step):
    rows = [
        ("A", "name = host name", "value = IPv4 address", "www.kernel.org  ->  172.105.4.254", ORANGE),
        ("NS", "name = a domain", "value = host name of the authoritative server", "kernel.org  ->  ns21.constellix.com", TEAL),
        ("CNAME", "name = an alias", "value = the canonical (real) name", "www.cs.mit.edu  ->  eecsweb.mit.edu", PURPLE),
        ("MX", "name = a domain", "value = name of its mail server (+ preference)", "foobar.com  ->  mail server", PINK),
        ("PTR", "name = reversed IP quads.in-addr.arpa", "value = the host name", "78.56.34.12.in-addr.arpa -> host with IP 12.34.56.78", CYAN),
    ]
    def p(d, im):
        text_block(d, (100, 150), "A record is (name, value, type, ttl).  Five types you must know:", 38, INK, True)
        y = 230
        for i, (t, a, b, ex, col) in enumerate(rows[:step]):
            box(d, (100, y, 1820, y + 130), "", fill=CARD, outline=col, width=5 if i == step - 1 else 2)
            d.text((130, y + 30), t, font=font(48, True), fill=col)
            d.text((340, y + 14), a + "   " + b, font=fit(d, a + "   " + b, 1440, 31), fill=INK)
            d.text((340, y + 70), "e.g.  " + ex, font=fit(d, "e.g.  " + ex, 1440, 31, mono=False), fill=GREY)
            y += 145
    return p

def p_ttl(step):
    def p(d, im):
        X0, X1 = 140, 1780
        def tx(t):
            return X0 + (X1 - X0) * t / 700
        rows = [("portal.example.edu  A  203.0.113.10", "TTL 120 s: expires at t = 120", ORANGE, 120),
                ("example.edu  NS  ns1.example.edu", "TTL 600 s: expires at t = 600", TEAL, 600),
                (".edu  NS  ...", "TTL 3600 s: expires at t = 3600 (off the chart)", PURPLE, 700)]
        d.text((100, 148), "Cached at t = 0.  The site changes its IP at t = 75 s.", font=font(34, True), fill=INK)
        for i, (r, ttl, col, end) in enumerate(rows):
            y = 205 + i * 95
            d.text((140, y), r, font=font(30, True), fill=col)
            d.text((900, y), ttl, font=font(28), fill=GREY)
            d.rounded_rectangle([tx(0), y + 46, tx(end), y + 70], radius=8, fill=(30, 44, 70), outline=col, width=3)
        ay = 850
        d.line([(X0, ay), (X1, ay)], fill=GREY, width=4)
        for t in range(0, 701, 100):
            d.line([(tx(t), ay - 8), (tx(t), ay + 8)], fill=GREY, width=3)
            center_text(d, tx(t), ay + 34, str(t), 26, GREY)
        center_text(d, (X0 + X1) / 2, ay + 80, "time in seconds", 26, GREY)
        # (time, label, colour, stem height, label side)
        ev = []
        if step >= 1:
            ev += [(75, "75 s: the website changes its IP", RED, 330, "r"), (90, "90 s: client asks, gets the OLD IP", CYAN, 250, "r")]
        if step >= 2:
            ev += [(120, "120 s: the A record expires", ORANGE, 170, "r"), (150, "150 s: ask ns1.example.edu directly", GREEN, 90, "r")]
        if step >= 3:
            ev += [(600, "600 s: the NS record expires", TEAL, 90, "l"), (650, "650 s: ask the .edu server again", PINK, 190, "l")]
        for t, lab, col, hgt, side in ev:
            x = tx(t)
            d.line([(x, ay), (x, ay - hgt)], fill=col, width=5)
            circle(d, (x, ay), 11, fill=col, outline=col)
            f = font(28, True)
            if side == "r":
                d.text((x + 14, ay - hgt - 18), lab, font=f, fill=col)
            else:
                d.text((x - 14 - d.textlength(lab, font=f), ay - hgt - 18), lab, font=f, fill=col)
    return p

def p_moodle(step):
    def p(d, im):
        box(d, (100, 190, 900, 330), "University moves moodle.huji.ac.il\nto a NEW IP. The authoritative server is updated.", fill=PALE_PU, outline=PURPLE, size=34, bold=True)
        if step >= 1:
            box(d, (100, 400, 900, 560), "Resolver of a student at home\ncached the OLD record: TTL not over yet", fill=PALE_RE, outline=RED, size=34, bold=True)
            box(d, (1020, 400, 1820, 560), "Resolver on campus\nrecord expired or refreshed: asks again", fill=PALE_TE, outline=TEAL, size=34, bold=True)
            arrow(d, (500, 570), (500, 650), RED, 6)
            arrow(d, (1420, 570), (1420, 650), TEAL, 6)
            box(d, (100, 660, 900, 760), "gets the old IP: cannot connect", fill=CARD, outline=RED, size=34)
            box(d, (1020, 660, 1820, 760), "gets the new IP: connects", fill=CARD, outline=TEAL, size=34)
        if step >= 2:
            panel(d, "Answer: caching. Some resolvers still hold the old record until its TTL runs out. A short TTL makes changes spread faster.", y=830, h=140, size=34)
    return p

# exam table (DNS rows)
TW = [60, 520, 250, 300, 270, 280]
TH = ["#", "Protocol : message type", "src IP", "dst IP", "src MAC", "dst MAC"]
FILL = {"DHCP": (PALE_PU, PURPLE), "ARP": (PALE_TE, TEAL), "DNS": (PALE_OR, ORANGE), "DATA": (PALE_RE, RED)}
DNS_A = [
    ("DHCP", "DHCP : discover ... ACK  (four rows)", "...", "...", "...", "..."),
    ("ARP", "ARP : request + response for R0's MAC", "-", "-", "H3 / R0", "BC / H3"),
    ("DNS", "UDP/DNS : query for the hostname", "H3", "DNS server", "H3", "R0"),
    ("DNS", "UDP/DNS : response", "DNS server", "H3", "R0", "H3"),
    ("DATA", "UDP : message to the website", "H3", "website", "H3", "R0"),
]
DNS_B = [
    ("DHCP", "DHCP : discover ... ACK  (four rows)", "...", "...", "...", "..."),
    ("ARP", "ARP : request + response for the DNS server's MAC", "-", "-", "H1 / DNS", "BC / H1"),
    ("DNS", "UDP/DNS : query for the hostname", "H1", "DNS server", "H1", "DNS server"),
    ("DNS", "UDP/DNS : response", "DNS server", "H1", "DNS server", "H1"),
    ("ARP", "ARP : request + response for R0's MAC", "-", "-", "H1 / R0", "BC / H1"),
    ("DATA", "UDP : message to the website", "H1", "website", "H1", "R0"),
]

def p_dnstable(rows, upto, note=None, y=230, rh=80, size=30):
    def p(d, im):
        r = [(("-" if False else str(i + 1)),) + tuple(x[1:]) for i, x in enumerate(rows)]
        fills = [FILL[x[0]] for x in rows]
        end = tbl(d, 100, y, TW, TH, r, rh=rh, size=size, upto=upto, fills=fills)
        if note:
            panel(d, note, y=max(end + 20, 780), h=200, size=32, color=ORANGE)
    return p

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "Welcome back. This is video nine, still in lecture four: DNS, turning names into addresses. You type www dot cnn dot com into your browser and press Enter. But routers, switches and the whole network layer only understand IP addresses. "
      "So who turns the name into a number, and how can that possibly be fast when there are billions of names? That is the Domain Name System.",
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: the APPLICATION layer. DNS is a client/server application protocol",
        "Video eight: DHCP gave your laptop an address AND the address of a DNS server",
        "Video eight: ARP found the router's MAC address",
        "Running story: your laptop opens a web page. It knows the NAME. It needs the ADDRESS",
        "This video: names, the DNS hierarchy, lookups, caching, records",
        "Next video: DNS security (attacks and defenses) and later lectures"]),
      "Here is where we are. DNS is an application layer protocol, with a simple client and server design. In the last video, DHCP gave your laptop its own address and the address of a DNS server, and ARP found the router. "
      "In our running story, your laptop is about to open a web page. It knows the name, but to send anything it needs the address. This video explains how that translation works."),
    S(bullets("What you need first", [
        "An IP address: 32 bits, hierarchical, tells routers where to send the packet",
        "DHCP told us the DNS server's IP address, so we can contact it directly",
        "Client and server: the client asks, the server answers",
        "DNS messages travel in UDP (the exam tables call them UDP/DNS)",
        "Hierarchy: like country, city, street. You already saw it in IP prefixes"]),
      "Quick recap of what you need. An IP address is a thirty-two bit hierarchical number that tells routers where to send a packet. DHCP already told us the address of our DNS server, so we can talk to it directly. "
      "A client asks and a server answers. DNS messages travel inside UDP, which is why the exam tables write UDP slash DNS. The standard DNS port is fifty-three, though that number is not on the slides. "
      "And hierarchy, like country, city, street, is the idea we saw in IP prefixes, and the one DNS is built on."),

    # ---- chapter 2
    S(definition("The phone book", "To call someone you need their phone number: you can't dial 'Alice'. To mail something you need their street address first.",
                 "On the Internet: to reach Google you need its IP address. But people can't remember IP addresses.", "An everyday analogy"),
      "Names and addresses. To call someone you need their phone number. You can't just dial Alice. To mail a letter you need the street address. On the Internet, to reach Google you need its IP address. "
      "The lecture asks: does anyone know Google's IP? Nobody does, and that is the problem. People can't remember numbers, so we need human-readable names that map to IP addresses, like a giant phone book.", chapter="Names vs. addresses"),
    S(custom("What's in a name?", lambda d, im: (
        box(d, (100, 190, 920, 290), "Names", fill=PALE_PU, outline=PURPLE, size=48, color=PURPLE, bold=True),
        box(d, (1000, 190, 1820, 290), "IP addresses", fill=PALE_TE, outline=TEAL, size=48, color=TEAL, bold=True),
        text_block(d, (120, 330), "Mnemonic: appreciated by humans\nVariable length, full alphabet\nProvide little (if any) information about location\nExamples: www.cnn.com, bbc.co.uk", 38, INK, maxw=780, spacing=1.5),
        text_block(d, (1020, 330), "Numerical: appreciated by routers\nFixed length, binary number\nHierarchical, related to the host's location\nExamples: 64.236.16.20, 212.58.224.131", 38, INK, maxw=780, spacing=1.5))),
      "The lecture compares the two. Names are for humans: easy to remember, variable length, any characters, and they tell you little or nothing about where the server is. Examples are www dot cnn dot com and bbc dot co dot uk. "
      "IP addresses are for routers: numeric, fixed length, binary, and hierarchical, so they are related to the host's location. Examples are sixty-four dot two thirty-six dot sixteen dot twenty, and two twelve dot fifty-eight dot two twenty-four dot one thirty-one."),
    S(bullets("Why separate naming from addressing?", [
        "Names are easier to remember: www.cnn.com vs 64.236.16.20",
        "Addresses can change underneath: move www.cnn.com to 4.125.91.21, or renumber when changing provider",
        "One name can map to MANY addresses: several replicas of the site",
        "  enables load balancing, lower latency (pick a nearby server), tailoring content",
        "MANY names can map to ONE address: aliases like www.cnn.com and cnn.com"],
        note="The name stays; the address underneath can change. That flexibility is the whole point."),
      "Why separate names from addresses? Four reasons from the lecture. Names are easier to remember. Addresses can change underneath: you can move the site to a new address, or renumber when you change provider, and users never notice. "
      "A single name can map to many addresses, for example four replicas of a site. That lets you balance load, cut latency by picking a nearby server, and tailor content to the person asking. "
      "And many names can map to one address, like aliases www dot cnn dot com and cnn dot com."),
    S(custom("Aliasing and load balancing", p_alias(0)),
      "Here is the aliasing picture. One machine can have many aliases. The names reddit, foursquare and huffington post all point to the same server. This is aliasing: many names, one machine."),
    S(custom("Aliasing and load balancing", p_alias(1)),
      "And the other direction: one domain can map to multiple machines. www dot google dot com points to four different servers. Different users get different answers, which spreads the load. Remember these two directions: they correspond to two different DNS record types later."),
    S(custom("Content Delivery Networks", p_cdn(0)),
      "Now the most important use. A content delivery network, or CDN, is a set of servers spread around the world that hold copies of content. Take two users asking for the same name: one on the west coast, one on the east coast."),
    S(custom("Content Delivery Networks", p_cdn(1)),
      "DNS can give each of them a different address, the one of a nearby server. The west coast user gets the west server, the east coast user gets the east server."),
    S(custom("Content Delivery Networks", p_cdn(2)),
      "The lecture's note: responses may vary based on geography, the ISP, and more. So the same name does not always return the same answer. This is something you should remember when we reach caching: the answer for you may not be the answer for me."),
]
SCENES += pause_question(
    "www.google.com maps to four different IP addresses, and www.reddit.com and www.foursquare.com both map to the same IP. Which is which?",
    ["Both are aliasing", "First: load balancing. Second: aliasing", "The first is aliasing; the second is load balancing", "Both are load balancing"], 1,
    "One name to many machines = load balancing. Many names to one machine = aliasing.",
    "Pause and think. www dot google dot com maps to four different IP addresses, while www dot reddit dot com and www dot foursquare dot com both map to the same IP. Which is aliasing and which is load balancing?",
    "The answer is B. One name pointing to many machines is load balancing, or replication. Many names pointing to one machine is aliasing.")

SCENES += [
    # ---- chapter 3: hierarchy
    S(bullets("DNS at a high level", [
        "Proposed in 1983 by Paul Mockapetris",
        "A distributed database: no central server, a hierarchy of name servers",
        "A simple client/server architecture: an application-layer protocol",
        "A hierarchical namespace, replacing the original flat one: .com, then google.com, then mail.google.com",
        "Virtually every application uses DNS"]),
      "Now the Domain Name System itself. It was proposed in nineteen eighty-three by Paul Mockapetris. At a high level, it is a distributed database: there is no single central server, but a hierarchy of name servers. "
      "It has a simple client and server design, and it is an application layer protocol. And the namespace is hierarchical, replacing the original flat list: dot com, then google dot com, then mail dot google dot com. "
      "Virtually every application you use depends on it.", chapter="The DNS hierarchy"),
    S(definition("The corporate org chart", "A big company is not run by one person who knows every employee. The CEO knows the heads of departments, who know their teams.",
                 "DNS: the root knows the top-level domains, each TLD knows its domains, each domain knows its own hosts.", "An everyday analogy"),
      "The analogy is an organization chart. A big company isn't run by one person who knows every employee. The CEO knows the department heads, and each head knows their own team. DNS works the same way. "
      "The root knows the top-level domains. Each top-level domain knows the domains below it. And each domain knows its own hosts. Data is organized as a tree, and each zone is authoritative for its own local data."),
    S(custom("The DNS tree", p_tree(0)),
      "Here is the tree from the lecture. At the top is the root, which has no name. Below it are the top-level domains, or TLDs. Generic ones like com, edu, mil and org, and country ones like uk. There is also a special one called arpa."),
    S(custom("The DNS tree", p_tree(1)),
      "Below each TLD are domains: google under com, darpa under mil. The slide's example: www dot darpa dot mil maps to one twenty-eight dot nine dot one seventy-six dot twenty."),
    S(custom("The DNS tree", p_tree(2)),
      "Edu has a child bar, which has two children, west and east. Under west is foo, under east is my. The full name my dot east dot bar dot edu is read from the leaf up to the root. The least significant label, the host, comes first.",
      ),
    S(custom("The DNS tree", p_tree(3)),
      "Another example: usr dot cam dot ac dot uk. Same rule: the most specific label is on the left, and the TLD on the right. Compare with IP addresses, where the most general part is on the left. Names go the other way round."),
    S(custom("The DNS tree", p_tree(4)),
      "And arpa has a child called in-addr. It is used for reverse lookups, which go from an IP address back to a name. We'll meet it again with the PTR record. Each node of this tree is served by a name server, so no machine holds the whole tree."),

    # ---- chapter 4: lookup
    S(definition("Asking for directions", "You ask a stranger where a shop is. They don't know, but say: ask the tourist office. The tourist office says: ask the shop next door. You do the walking yourself.",
                 "Iterative query: each server answers either with the address or with 'I don't know, but ask THIS server'.", "An everyday analogy"),
      "Now, how does a lookup work? The analogy is asking for directions. You ask a stranger where a shop is. They don't know, but they say: ask at the tourist office. At the tourist office they say: it's next door, ask there. "
      "You do the walking yourself. This is an iterative query: each server either gives the answer, or says I don't know, but ask this other server. Let's see it in the lecture's example.", chapter="How a lookup works"),
    S(custom("DNS query illustration", p_query(1)),
      "The host cs dot huji dot ac dot il wants the IP address of gaia dot cs dot umass dot edu. It doesn't talk to the whole hierarchy. It asks its local DNS server, here with address one thirty-two dot sixty-five dot sixteen dot seven. This is arrow one. The local server is also called the resolver."),
    S(custom("DNS query illustration", p_query(2)),
      "The local server has nothing cached, so it starts at the top. Arrow two goes to a root server. Every resolver knows the addresses of the root servers."),
    S(custom("DNS query illustration", p_query(3)),
      "Arrow three: the root says I don't know this name, but ask the edu server, and tells the resolver where it is. This is called a referral."),
    S(custom("DNS query illustration", p_query(4)),
      "Arrow four: the resolver asks the edu server."),
    S(custom("DNS query illustration", p_query(5)),
      "Arrow five: the edu server doesn't know the host either, but it knows who is responsible for umass dot edu: the authoritative server, dns dot cs dot umass dot edu. Another referral."),
    S(custom("DNS query illustration", p_query(6)),
      "Arrow six: the resolver asks the authoritative server."),
    S(custom("DNS query illustration", p_query(7)),
      "Arrow seven: this server holds the real record for the host, so it answers with the IP address. An authoritative server is the one that holds the official data for a zone."),
    S(custom("DNS query illustration", p_query(8)),
      "Arrow eight: the local server returns the answer to the host. Count them: eight messages, all before a single byte of the web page has been requested. The lecture says this can add more than a second of latency before a download starts. This is why caching matters, in a few minutes."),
    S(custom("Recursive versus iterative", p_recursive(0)),
      "Two words you must know. In a recursive query, you ask a server to do the whole job for you and return the final answer. You wait. The host does this with its local server.",
      ),
    S(custom("Recursive versus iterative", p_recursive(1)),
      "In an iterative query, the server answers only with what it knows, usually a referral to the next server, and the asker continues by itself. The local server does this with the root, the TLD and the authoritative servers. "
      "Recitation six describes it as recursive queries from top to bottom, with authoritative servers responsible for a specific domain."),
    S(custom("Recursive versus iterative", p_recursive(2)),
      "So in the lecture's picture, host to local server is recursive, arrows one and eight. Local server to the others is iterative, arrows two to seven. The local server is working on behalf of the host, and it is the one that also caches the results."),
    S(slide_image(L4, 43, "Slide 43 error: 74.292.124.59 is not a valid IP (292 > 255).", "Illustration revisited, with records"),
      "Here is the same walk-through with the actual records, for www dot google dot com. Assume nothing is cached at the resolver. Step one: ask the resolver. Step two: it queries a root server and gets a delegation: com has name server a dot gtld dash servers dot net, together with that name server's address. "
      "Step three: it asks the com servers, which say google dot com has name server ns one dot google dot com, with its address. Step four: it asks the google dot com servers, and gets www dot google dot com with its address."),
    S(bullets("Slide 43: the records at each step (illustrative values)", [
        "Root answers:  com  NS  a.gtld-servers.net   and   a.gtld-servers.net  A  74.292.124.59",
        "com server answers:  google.com  NS  ns1.google.com   and   ns1.google.com  A  122.45.212.57",
        "google.com server answers:  www.google.com  A  24.122.49.76",
        "Each NS record points DOWN to the next server, plus an A record with its address"],
        note="Slide error: 74.292.124.59 is not a valid IP address (292 is more than 255). The slide only illustrates; the real values differ."),
      "Look closely at the root's answer on this slide: the address printed for a dot gtld dash servers dot net is seventy-four dot two hundred and ninety-two dot one twenty-four dot fifty-nine. That is not a valid IP address. Each of the four numbers must be between zero and two fifty-five, and two hundred and ninety-two is too big. "
      "The slide is illustrative only, so don't memorize it. The pattern is what matters: each server answers with an NS record pointing down to the next server, plus the A record with its address, and only the last server returns the final A record."),
]
SCENES += pause_question(
    "A resolver with an EMPTY cache looks up www.example.com. Which servers does it contact, in order?",
    ["Authoritative server, then root", "Root server, then the .com server, then the example.com authoritative server", "Only the .com server", "Only the root server"], 1,
    "Top-down referrals: root, then TLD, then the authoritative server. Each one points to the next.",
    "Pause and think. A resolver with an empty cache looks up www dot example dot com. Which servers does it contact, in order?",
    "The answer is B. It starts at a root server, which refers it to the dot com servers, which refer it to the authoritative server for example dot com, which returns the A record. Each answer is a referral to the next level down, until the last one gives the address.")

SCENES += [
    # ---- chapter 5: caching, root, anycast
    S(definition("Remembering the answer", "After you look up a friend's number once, you write it in your contacts. You don't call directory enquiries every time.",
                 "A DNS server stores answers for a while. Each answer says how long it may be kept: its TTL, time to live.", "An everyday analogy"),
      "Eight messages for every lookup would be too slow, so DNS uses caching. The analogy is your contact list: you look up a number once, write it down, and don't call directory enquiries again. "
      "DNS servers cache the responses they receive. Each response includes a time to live, or TTL, which says how long the answer may be kept. When the TTL expires, the server deletes the entry.", chapter="Caching and root servers"),
    S(bullets("DNS caching", [
        "Doing all these queries takes time (more than 1 second before a web download can start)",
        "Top-level servers very rarely change",
        "Popular sites (www.cnn.com) are visited all the time",
        "So the local DNS server often has the answer already",
        "DNS servers cache responses; each has a TTL; after the TTL the entry is deleted"]),
      "The lecture's reasoning. Top-level servers very rarely change, so caching their addresses is safe. Popular sites like www dot cnn dot com are visited constantly, so the local server often already has the answer. "
      "So most lookups skip most of the eight steps. The price is that cached data can be stale: if a site changes its address, some resolvers will keep serving the old one until the TTL runs out. Remember this, because the exam asks it.",
      ),
    S(bullets("Caching: tiny numbers example", [
        "A resolver caches  www.example.com  A  1.2.3.4  with TTL = 100 s at time 0",
        "At t = 60 s a client asks: answered from the cache, no other server contacted, still 1.2.3.4",
        "At t = 150 s: the TTL has expired, so the resolver must ask the authoritative server again",
        "If the site changed its IP at t = 30 s, the client at t = 60 s still got the OLD address"],
        note="Cached answers can be out of date up to one TTL. Short TTL = faster changes, but more queries."),
      "A tiny example with numbers. A resolver caches www dot example dot com with address one dot two dot three dot four and a TTL of one hundred seconds, at time zero. "
      "At sixty seconds a client asks: the resolver answers from the cache, without contacting anybody. At a hundred and fifty seconds, the TTL has expired, so it asks the authoritative server again. "
      "And if the site changed its address at thirty seconds, the client at sixty seconds still received the old one. A short TTL spreads changes faster but costs more queries."),
    S(slide_image(L4, 39, "Slide 39: the DNS root is located in Virginia, USA (Verisign, Dulles). How do we make the root scale?", "DNS root"),
      "Now the top of the tree, the root. Every uncached lookup starts there. The lecture shows the first root server, in Virginia in the United States, run by Verisign. The question on the slide: how do we make the root scale? "
      "If every resolver in the world went to one machine in one city, it would melt."),
    S(slide_image(L4, 40, "Slide 40: 13 root servers, named A to M, run by different organizations. 'Does this scale?'", "DNS root servers"),
      "The first answer is thirteen root server names, A to M, run by different organizations: Verisign, the University of Maryland, NASA, ICANN, and others, in the US, London, Stockholm and Tokyo. "
      "But a root server is a name, with one IP address. Does this scale? Thirteen machines for the whole planet? Not even close."),
    S(slide_image(L4, 41, "Slide 41: the same 13 letters, but each one is replicated in many places by anycasting.", "Replication via anycasting"),
      "The real answer is anycast. The same IP address is announced from many places at once, and the network sends you to a nearby one. So each of the thirteen letters is really many physical machines. "
      "Slide forty-one shows letter J at twenty-one locations, F with thirty-seven more, K with sixteen more, I with twenty-nine more, and C and M with several more. "
      "So thirteen root addresses, but hundreds of machines worldwide. Two terms to be careful with: replication means many copies, and anycast is how a client reaches the nearest copy."),
    S(bullets("Root servers: what to remember", [
        "13 root 'servers' (IP addresses), letters A to M",
        "Hundreds of physical machines, thanks to anycast: one IP address announced from many locations",
        "Every resolver knows the root addresses, so it can always start at the top",
        "The root only answers with referrals to TLD servers",
        "Attacks on the root were barely noticed (2002, 2015): the root zone is cached almost everywhere"]),
      "To remember about root servers. Thirteen root addresses, letters A to M, but hundreds of machines, thanks to anycast. Every resolver knows them, so it can always start at the top. The root only gives referrals to the TLD servers. "
      "And in the next video you will see that large attacks on the root in two thousand two and two thousand fifteen went almost unnoticed, because the root information is cached almost everywhere."),

    # ---- chapter 6: records and registering
    S(definition("A label on a box", "Every item in a warehouse has a label: what it is, where it is, how long the label stays valid. DNS stores labels called resource records.",
                 "Resource record (RR): (name, value, type, ttl). The type says how to read the value.", "An everyday analogy"),
      "Now what exactly does DNS store? Think of labels on boxes in a warehouse. DNS stores resource records, or RRs. Each is a four-part entry: name, value, type, and TTL. "
      "The type says how to read the value. Let's go through the types you need.", chapter="Records and registering"),
    S(custom("Resource record types", p_rr(1)),
      "Type A: the name is a host name, the value is its IP address. This is the most common record. It is the answer you finally want: www dot kernel dot org maps to a single IP address, from Recitation six."),
    S(custom("Resource record types", p_rr(2)),
      "Type NS: the name is a domain, such as foo dot com, and the value is the host name of the authoritative name server for that domain. This is what gets returned in referrals: it points to the next server down."),
    S(custom("Resource record types", p_rr(3)),
      "Type CNAME: the name is an alias, and the value is the canonical name, the real one. For example, www dot cs dot mit dot edu is really eecsweb dot mit dot edu. This is how aliasing, from the beginning of the video, is stored."),
    S(custom("Resource record types", p_rr(4)),
      "Type MX: the value is the name of the mail server for the domain, and it also includes a weight, or preference, so there can be a backup mail server. This is where email for foobar dot com is delivered."),
    S(custom("Resource record types", p_rr(5)),
      "Type PTR: for reverse lookups, from an address to a name. The name is the IP address written in reverse, followed by in-addr dot arpa. So seventy-eight dot fifty-six dot thirty-four dot twelve in-addr arpa is the pointer for the machine with IP twelve dot thirty-four dot fifty-six dot seventy-eight. "
      "Why reversed? Because names are most general on the right, and the first number of an IP is the most general."),
    S(bullets("Which record answers which question?", [
        "Which IP address belongs to this name?   A",
        "Who is responsible for this domain?   NS",
        "Is this name only another name for a real one?   CNAME",
        "Where do I send email for this domain?   MX",
        "Which name belongs to this IP address?   PTR"],
        note="Exam rule of thumb: the two records in the lecture's referrals and in Recitation 6 are A and NS."),
      "To fix it in memory, here are the questions each one answers. Which IP belongs to this name? That's A. Who is responsible for this domain? NS. Is this just another name for a real one? CNAME. Where do I send email? MX. And which name belongs to this IP? PTR. "
      "Recitation six treats A and NS as the two main types, and those are the two used in the referrals you just saw."),
    S(custom("Registering foobar.com", p_foobar(0)),
      "Now a story: how does a new name get into DNS? You just created a startup called FooBar. First, get a block of IP addresses from your ISP. The lecture's example is two twelve dot forty-four dot nine dot one twenty-eight, slash twenty-four. "
      "A technical note: a slash twenty-four block would normally start at dot zero, so the printed address is just an illustration. Next you register foobar dot com with a registrar."),
    S(custom("Registering foobar.com", p_foobar(1)),
      "You give the registrar the name and the IP address of your authoritative name server, called dns one dot foobar dot com."),
    S(custom("Registering foobar.com", p_foobar(2)),
      "The registrar inserts two records into the dot com TLD server. First, foobar dot com, dns one dot foobar dot com, type NS: the domain and who is responsible for it. "
      "Second, dns one dot foobar dot com, two twelve dot forty-four dot nine dot one twenty-nine, type A: the address of that server."),
    S(custom("Registering foobar.com", p_foobar(3)),
      "Then, on your own authoritative server, you put the real records: an A record for www dot foobar dot com, and an MX record for foobar dot com. From now on, a lookup for www dot foobar dot com goes root, then com, then your server."),
    S(definition("Glue records", "To find the shop, the signpost says 'ask at the shop next door'. But if the signpost doesn't say where next door is, you are stuck. So it adds the address.",
                 "The second foobar record, (dns1.foobar.com, 212.44.9.129, A), is a GLUE record: the parent includes the address of the name server named in the NS record.", "Why two records?"),
      "Why does the TLD need two records, not just the NS record? Because of a circular problem that Recitation six calls glue. Name servers are identified by name, like dns one dot foobar dot com. "
      "But to look up that name, you need to ask the foobar dot com server, which is the server you are trying to find. A circle. So the parent adds a glue record: the address of the name server, right next to the NS record. "
      "In the lecture, that is the second record we just registered."),
]
SCENES += pause_question(
    "The .com server returns the NS record 'foobar.com NS dns1.foobar.com'. Why must it also include the A record for dns1.foobar.com?",
    ["To save space", "To avoid a circular lookup of the server's address", "Because NS records are always followed by MX records", "To make the TTL longer"], 1,
    "That extra A record is the glue record. (Recitation 6.)",
    "Pause and think. The dot com server returns the NS record: foobar dot com NS dns one dot foobar dot com. Why must it also include the A record for dns one dot foobar dot com?",
    "The answer is B. Without the address, the resolver would have to look up dns one dot foobar dot com, which requires asking foobar dot com's server, which is exactly the one it is looking for. The extra A record, the glue, breaks the circle.")

SCENES += [
    # ---- chapter 7: exam
    S(bullets("Exam: DNS lives inside the Question 1 table", [
        "Every exam's Question 1 has the 'host boots, sends to a hostname' message table",
        "DNS adds two rows: the QUERY (UDP/DNS) and the RESPONSE",
        "Query: src IP = host, dst IP = DNS server. Response: src IP = DNS server, dst IP = host",
        "MAC columns: if the DNS server is on the host's side of R0 (no router in between), dst MAC = the DNS server. If it is behind R0, dst MAC = R0 (response: src MAC = R0)",
        "The resolver's own lookups (root, TLD ...) happen far away: ignore them here"],
        note="Worth 7-10 points, in every exam since 2017. Also see Video 8 for the full recipe."),
      "Now the exam. DNS appears in every exam, inside the Question 1 message table you met last video. DNS adds two rows: the query and the response, both UDP slash DNS. "
      "The query goes from the host's IP to the DNS server's IP, and the response comes back the other way. The MAC columns depend on where the DNS server is: on the host's LAN, the destination MAC is the DNS server itself. Behind R0, it is R0's MAC. "
      "Important for the exam: this is the single most repeated DNS item. And the resolver's own lookups to the root and the TLD happen far away from the host's LAN, so follow the LAN the question names.",
      chapter="Exam: DNS in Q1", exam="DNS rows in the Q1 table, every exam"),
    S(custom("DNS rows: server BEHIND R0 (like 2023 A, 2025 B)", p_dnstable(DNS_A, 5, "ARP is only for R0's MAC. Never ARP for the DNS server: it is not on the LAN. The DNS response's source MAC on this LAN is R0.", y=240, rh=88, size=30)),
      "Case one: the DNS server is behind R0, as in 2023 Moed A and 2025 Moed B. After the four DHCP rows, the host runs ARP for R0's MAC only. Then the DNS query goes out with source MAC the host and destination MAC R0, and the response arrives with source MAC R0. "
      "Finally the real message to the website, again with destination MAC R0. Never send an ARP request for the DNS server in this case.",
      exam="DNS behind R0: dst MAC = R0"),
    S(custom("DNS rows: server on the SAME LAN (like 2023 B, 2025 A)", p_dnstable(DNS_B, 6, "ARP for the DNS server comes first. R0 is needed later, only for the website.", y=240, rh=76, size=29)),
      "Case two: the DNS server is on the host's own side of R0, as in 2023 Moed B and 2025 Moed A. In 2025 Moed A it is on the very same LAN; in 2023 Moed B it is on another LAN joined to the host's by switches, so there is still no router in between. Now the host must first ARP for the DNS server's MAC. The query and response go directly between the host and the DNS server. "
      "Only afterwards, for the website, does the host ARP for R0. The same two DNS rows, but different MAC addresses. Always check the figure for where the DNS server sits."),
    S(bullets("Short explanation questions about DNS", [
        "2019 Moed B Q4.1(b): 'explain briefly how DNS works and what it is for'",
        "Good short answer: DNS maps names to IP addresses. A resolver queries root, then TLD, then the authoritative server (referrals) and caches the answers with a TTL.",
        "Also useful: root has 13 names but many machines (anycast); records A and NS",
        "A good answer is short and exact: extra information loses points"]),
      "The exams also ask short explanations. In 2019 Moed B, Question four, part one, you must explain briefly how DNS works and what it is for. A good answer is two or three sentences: DNS maps names to IP addresses; the resolver queries the root, then the TLD, then the authoritative server, following referrals, and caches the answers with a time to live. "
      "Exam instructions say a good answer is short and exact, and extra information loses points."),
    S(custom("DNS caching: a TTL timeline", p_ttl(0)),
      "Now the caching timeline, from the Week Seven recap. Important for the exam: the Week Seven recap uses exactly this style, and the related caching idea was asked in 2025 Moed B. A recursive resolver caches three records at time zero, each with its own TTL. "
      "The website's A record has a TTL of one hundred and twenty seconds. The NS record for example dot edu has six hundred. The NS record for dot edu has three thousand six hundred. At seventy-five seconds, the website changes its address.",
      exam="Caching / TTL: Week 7 Recap timeline; 2025 Moed B Q4.1"),
    S(custom("DNS caching: a TTL timeline", p_ttl(1)),
      "Question one: what answer does a client get at ninety seconds? The A record's TTL has not expired, so the resolver still has it. It returns the old address, two oh three dot zero dot one thirteen dot ten. The client may be sent to the wrong place, even though the site has changed. That's the price of caching."),
    S(custom("DNS caching: a TTL timeline", p_ttl(2)),
      "Question two: at a hundred and fifty seconds, which server must the resolver ask? The A record expired at one twenty. But the NS record for example dot edu is valid until six hundred, so the resolver already knows the authoritative server and asks ns one dot example dot edu directly. "
      "It skips the root and the TLD, because those referrals are still cached."),
    S(custom("DNS caching: a TTL timeline", p_ttl(3)),
      "Question three: at six hundred and fifty seconds, which earlier referral has expired? The authoritative NS referral, which expired at six hundred. The resolver may need to ask the dot edu server again, whose own record is still valid until three thousand six hundred. "
      "The simplifying assumption: new queries only refresh the entries they actually obtain. Rule: each record expires on its own clock, and a lookup starts from the deepest cached referral."),
    S(custom("Exam: the moved website (2025 Moed B)", p_moodle(0)),
      "Here is the same idea in a short exam question, 2025 Moed B, Question four, part one. The university moves its moodle server to a new IP address and updates the authoritative DNS server. After the change, some students can't connect, while others can. Why?",
      exam="Why do some users still see the old IP? Caching"),
    S(custom("Exam: the moved website (2025 Moed B)", p_moodle(1)),
      "Students at home use their ISP's resolver, which cached the old record. Until its TTL expires, it keeps handing out the old address, so those students can't connect. Students on campus use a resolver that has refreshed, so they get the new address."),
    S(custom("Exam: the moved website (2025 Moed B)", p_moodle(2)),
      "The answer is caching: some resolvers hold the old record until its TTL runs out. That is the whole answer. A good model answer is two sentences, and a good tip is to name the TTL explicitly."),
]
SCENES += pause_question(
    "A resolver cached www.site.com A 5.5.5.5 at t = 0 with TTL 300 s. The site moves to 6.6.6.6 at t = 100 s. What does a client asking at t = 200 s receive?",
    ["6.6.6.6: the resolver is always up to date", "5.5.5.5: the cached record is still valid", "An error", "Nothing: the resolver must ask the root"], 1,
    "The TTL runs until t = 300 s, so the resolver still answers 5.5.5.5 (stale).",
    "Pause and think. A resolver cached www dot site dot com with address five dot five dot five dot five at time zero, with a TTL of three hundred seconds. The site moves to six dot six dot six dot six at a hundred seconds. What does a client asking at two hundred seconds receive?",
    "The answer is B. The TTL runs until three hundred seconds, so the resolver still answers with the old address. The client gets stale data until the TTL expires.")

SCENES += [
    S(bullets("Common mix-ups", [
        "Name vs address: DNS maps names to IP addresses. ARP maps IP addresses to MAC addresses",
        "Aliasing (many names, one machine: CNAME) is NOT load balancing (one name, many machines)",
        "Iterative: the server returns a referral. Recursive: the server returns the final answer",
        "13 root servers = 13 addresses, but hundreds of machines (anycast)",
        "TTL = how long an answer may be cached. It does NOT say how long a server is alive",
        "A and NS records: A gives an address, NS gives a server's NAME (so glue is needed)"]),
      "Common mix-ups. DNS maps names to IP addresses; ARP maps IP addresses to MAC addresses. Aliasing, many names for one machine, is not load balancing, one name for many machines. "
      "In an iterative query, the server returns a referral; in a recursive one it returns the final answer. Thirteen root servers means thirteen addresses, but hundreds of machines through anycast. "
      "The TTL says how long an answer may be cached, nothing more. And an NS record gives a server's name, not its address, which is why glue records are needed.", chapter="Summary"),
    S(bullets("Summary", [
        "Names for humans, addresses for routers: aliases, load balancing, CDNs",
        "DNS: distributed hierarchical database: root, TLD, authoritative; names read leaf to root",
        "Lookup: host to resolver (recursive), then iterative referrals down the tree",
        "Caching with TTL makes it fast. Root: 13 addresses, many machines (anycast)",
        "Records (name, value, type, ttl): A, NS, CNAME, MX, PTR. Glue breaks circles",
        "Exam: DNS rows in the Q1 table, and caching / TTL timelines"]),
      "Let's summarize. Names are for humans and addresses are for routers, and separating them allows aliases, load balancing and CDNs. DNS is a distributed hierarchical database: root, TLD and authoritative servers, with names read from leaf to root. "
      "A lookup goes from the host to the local resolver, which follows referrals down the hierarchy. Caching with TTL makes it fast, and anycast makes the root scale. "
      "The record types are A, NS, CNAME, MX and PTR, and glue records break circular dependencies. For the exam: the DNS rows in the Question one table, and caching timelines."),
    S(bullets("Answer from memory before video 10", [
        "1. A resolver has an empty cache and looks up www.example.com. List the servers it asks, in order, and what each returns.",
        "2. Which records does the registrar insert in the .com server when you register foobar.com, and why two?",
        "3. A cached record has TTL 120 s and the site changes its IP at t = 75 s. Who gets the old IP, and until when?",
        "Then try the questions under this video on the course website."]),
      "Before video ten, answer these from memory. One: a resolver with an empty cache looks up www dot example dot com: which servers does it ask, in order, and what does each return? "
      "Two: which records does the registrar insert when you register foobar dot com, and why two? "
      "Three: a cached record has a TTL of a hundred and twenty seconds and the site changes its address at seventy-five seconds. Who gets the old address, and until when? Then try the questions on the course website. "
      "In the next video, we'll see how attackers abuse everything we just learned: DNS spoofing, cache poisoning, and the Kaminsky attack."),
]

QUESTIONS = [
    {"q": "A name that maps to four different servers, so that users are spread among them, is an example of:",
     "options": ["Aliasing", "Load balancing / replication", "Reverse lookup", "Glue"], "answer": 1,
     "explain": "One name to many machines = load balancing. Many names to one machine = aliasing (CNAME)."},
    {"q": "Which of these is a hierarchical domain name read from the most specific label to the most general?",
     "options": ["edu.bar.east.my", "my.east.bar.edu", "bar.my.edu.east", "my/east/bar/edu"], "answer": 1,
     "explain": "Names read from leaf to root: my.east.bar.edu. The TLD (edu) is the most general and sits on the right."},
    {"q": "A host asks its local DNS server for gaia.cs.umass.edu and the local server contacts a root server, then the edu server, then the authoritative server. Which statement is correct?",
     "options": ["Host to local server is iterative; local server to others is recursive", "Host to local server is recursive; local server to others is iterative", "Everything is recursive", "Everything is iterative"], "answer": 1,
     "explain": "In the lecture's picture the host's query is recursive (arrows 1, 8) and the local server queries iteratively (arrows 2-7)."},
    {"q": "What does a root server return when asked for www.google.com?",
     "options": ["The IP address of www.google.com", "A referral: the .com name servers (NS plus A/glue)", "An error", "The MAC address of Google"], "answer": 1,
     "explain": "Root and TLD servers answer with referrals (NS records with their addresses); only the authoritative server returns the final A record."},
    {"q": "The 13 'root servers' of DNS are actually:",
     "options": ["13 physical machines", "13 addresses, each served by many machines via anycast", "13 organizations with one server each", "A single machine with 13 names"], "answer": 1,
     "explain": "Thirteen letters A-M, but hundreds of machines, since the same IP address is announced from many places (anycast)."},
    {"q": "Which record type gives the host name of the authoritative name server for a domain?",
     "options": ["A", "NS", "MX", "PTR"], "answer": 1,
     "explain": "NS: the name is a domain, the value is the host name of its authoritative server. A gives an address, MX a mail server, PTR a reverse mapping."},
    {"q": "Why does the .com TLD server return an A record (glue) together with the NS record for dns1.foobar.com?",
     "options": ["To lower the TTL", "To avoid the circular problem of finding the server's address using that same server", "Because MX records need it", "To enable reverse lookups"], "answer": 1,
     "explain": "NS records give a NAME. To find the name's address you would need that very server. The glue A record breaks the circle. (Recitation 6.)"},
    {"q": "Slide 43 shows the address 74.292.124.59 for a.gtld-servers.net. What is wrong with it?",
     "options": ["Nothing", "292 is not a valid octet (must be 0-255): the slide is only illustrative", "It is an IPv6 address", "It should have 5 numbers"], "answer": 1,
     "explain": "Each number of an IPv4 address is 8 bits, so at most 255. The slide's value is just an illustration."},
    {"q": "A resolver cached portal.example.edu A 203.0.113.10 with TTL 120 s at t = 0. The site changes its IP at t = 75 s. What does the resolver return to a client at t = 90 s?",
     "options": ["The new IP", "The old IP 203.0.113.10", "An error", "It asks the root server"], "answer": 1,
     "explain": "The record is still valid until t = 120 s, so the old address is returned (stale). (Like the Week 7 Recap and 2025 Moed B.)", "exam": True},
    {"q": "Host H boots and sends to a hostname. The DNS server is on H's own LAN. What is the destination MAC of the DNS query frame?",
     "options": ["R0's MAC", "The DNS server's MAC", "Broadcast", "The website's MAC"], "answer": 1,
     "explain": "A target on the same LAN is reached directly after an ARP for its MAC. If the DNS server were behind R0, the answer would be R0's MAC. (Like 2025 Moed A and 2023 Moed B, Q1. In 2023 Moed A the DNS server is behind R0, so the answer there is R0's MAC.)", "exam": True},
    {"q": "After a university changes the IP of its server and updates its authoritative DNS server, some students cannot reach the new server and others can. Explain briefly why. (Like 2025 Moed B, Q4.1.)",
     "open": True,
     "explain": "DNS caching. Recursive resolvers (for example the students' ISPs) cache the old A record until its TTL expires, so students behind those resolvers still get the old IP. Students whose resolver has refreshed (record expired) get the new address."},
    {"q": "Describe all the servers a resolver with an empty cache contacts to resolve www.example.com, and what each returns. Then say which of these answers can be cached and for how long.",
     "open": True,
     "explain": "Root server: referral to the .com servers (NS plus glue A). .com server: referral to the authoritative server of example.com (NS plus A). Authoritative server: the A record of www.example.com. The resolver returns the address to the client. Every answer can be cached for the TTL it carries, so later lookups can skip the root or TLD steps."},
]

EXAM_FOCUS = [
    "DNS rows in the Question 1 message table (every exam): query and response, with the MAC columns depending on whether the DNS server is on the host's LAN or behind R0.",
    "Caching and TTL: stale answers, expiry times of each record, and which server the resolver asks next (Week 7 Recap timeline; the 2025 Moed B Q4.1 moved-server question).",
    "Iterative resolution: root, TLD, authoritative referrals; recursive versus iterative; records A and NS, and glue.",
    "A short exam-style explanation of what DNS is and how it works (2019 Moed B).",
]

EXAM_PRACTICE = [
    "Q1 'host boots and sends to a hostname' message table, DNS rows: 2023 Moed A Q1.5 (exam/67594_2023_1_1_1.pdf; official solution exam/exam - solved/Exam_2023A_-_solution.pdf, DNS behind R0), 2025 Moed A Q1.4 (exam/67594_2025_1_1_1.pdf; solution exam/exam - solved/moed-a-sol.pdf, DNS on the host's LAN), 2025 Moed B Q1.4 (exam/67594_2025_1_2_1.pdf; solution exam/exam - solved/moed-b-sol.pdf, DNS behind R0).",
    "2025 Moed B, Question 4 part 1: server IP moved, why do some students fail to connect? (exam/67594_2025_1_2_1.pdf; official solution exam/exam - solved/moed-b-sol.pdf).",
    "2019 Moed B, Question 4 part 1: explain briefly how ARP, DNS, DHCP and Link State work, 1 point each; DNS is part (b) (exam/67594_2019_1_2_1.pdf).",
    "Week 7 Recap (Recitations/Week 7 Recap.pdf), DNS cache timeline slides (t = 90 s, 150 s, 650 s) and the iterative resolution example.",
    "Recitation 6 (Recitations/Recitation 6.pdf), DNS slides 59-73 (A and NS records, TTL, glue, full example) and Problem 1 (slides 74-75).",
]

CHEATSHEET = [
    "Names (human, variable, no location) vs addresses (routers, fixed, hierarchical). Separating them allows aliases, load balancing, CDNs.",
    "DNS = distributed hierarchical database: root, TLD (com, edu, uk ...), authoritative servers; names read from leaf to root (my.east.bar.edu).",
    "Lookup: host asks local resolver (recursive); resolver asks root, TLD, authoritative in turn (iterative referrals), then answers the host.",
    "Caching: every answer has a TTL; the resolver keeps it until then. Stale answers possible until the TTL expires.",
    "Root: 13 addresses (A-M), hundreds of machines through anycast (same IP announced from many places).",
    "Records are (name, value, type, ttl): A (name to IP), NS (domain to authoritative server name), CNAME (alias to canonical name), MX (mail server + preference), PTR (reverse, in-addr.arpa).",
    "Registering foobar.com: registrar adds (foobar.com, dns1.foobar.com, NS) and (dns1.foobar.com, IP, A: glue) to the .com server; you add A and MX on your own server.",
    "Glue: the parent returns the NS server's address too, to avoid a circular lookup.",
    "Slide 43 error: 74.292.124.59 is not a valid IP (292 > 255).",
    "Q1 table: DNS query src IP host, dst IP DNS server; dst MAC = DNS server if on the same LAN, else R0 (response: src MAC = R0).",
]
