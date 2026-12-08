from engine import *

L4 = "lectures/4 IP.pptx.pdf"

VIDEO = {
    "id": "v10-attacking-dns-and-ipv6",
    "number": 10,
    "lecture": 4,
    "lecture_title": "IP",
    "title": "Attacking DNS, and IPv6",
    "subtitle": "How DNS answers get forged, the Kaminsky attack step by step, how DNSSEC fixes it, and why the Internet needs IPv6",
    "source": "Lecture 4, slides 45-68, 74-78",
    "recitation": None,
}

# ---------------- small drawing helpers ----------------
def srv(d, cx, cy, label, fill=CARD, outline=PURPLE, w=250, h=100, size=30, color=INK, bold=True, sub=None):
    box(d, (cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), label, fill=fill, outline=outline, size=size, color=color, bold=bold)
    if sub:
        center_text(d, cx, cy + h // 2 + 22, sub, 24, GREY)

def dashed(d, p0, p1, color=DIM, width=4, dash=16):
    x0, y0 = p0; x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    n = int(L // dash)
    for i in range(0, n, 2):
        a = i / max(n, 1); b = min((i + 1) / max(n, 1), 1)
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=color, width=width)

def cross(d, c, r=24, color=RED, width=8):
    d.line([(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)], fill=color, width=width)
    d.line([(c[0] - r, c[1] + r), (c[0] + r, c[1] - r)], fill=color, width=width)

def tick(d, c, r=24, color=GREEN, width=8):
    d.line([(c[0] - r, c[1]), (c[0] - r * 0.3, c[1] + r * 0.8), (c[0] + r, c[1] - r * 0.8)], fill=color, width=width)

def note(d, xy, text, size=34, color=INK, fill=CARD, outline=DIM, w=900, h=None, bold=False):
    x, y = xy
    f = font(size, bold)
    lines = []
    for para in text.split("\n"):
        lines += wrap(d, para, f, w - 40)
    hh = len(lines) * int(size * 1.3) + 30
    d.rounded_rectangle([x, y, x + w, y + hh], radius=16, fill=fill, outline=outline, width=3)
    yy = y + 15
    for ln in lines:
        d.text((x + 20, yy), ln, font=f, fill=color); yy += int(size * 1.3)
    return y + hh

# ---------------- diagrams ----------------
def p_hook(d, im):
    srv(d, 260, 520, "Your laptop", w=300, h=130, size=38)
    srv(d, 960, 520, "DNS", fill=PALE_PU, w=300, h=130, size=44)
    srv(d, 1640, 520, "Server at\n66.66.66.92", fill=PALE_RE, outline=RED, w=330, h=150, size=34)
    arrow(d, (420, 480), (800, 480), PURPLE, 6, label="www.bankofamerica.com ?", label_size=30, label_offset=(0, -40))
    arrow(d, (800, 570), (420, 570), ORANGE, 6, label="66.66.66.92", label_size=34, label_offset=(0, 38))
    arrow(d, (1130, 520), (1470, 520), RED, 6)
    text_block(d, (200, 760), "The answer looks normal. Your laptop believes it and connects to the attacker.", 42, INK, True, maxw=1500)
    text_block(d, (200, 920), "This video: how an attacker makes DNS lie, and how the Internet fights back.", 38, GREY, maxw=1500)

def p_resolve(mode=0):
    def p(d, im):
        srv(d, 210, 560, "Host", w=230, h=100)
        srv(d, 700, 560, "Local resolver", fill=PALE_PU, w=300, h=110)
        srv(d, 1380, 290, "Root server", w=290, h=90, size=30)
        srv(d, 1380, 560, ".com server (TLD)", w=290, h=90, size=30)
        srv(d, 1380, 830, "Authoritative\nserver of google.com", w=330, h=110, size=28)
        arrow(d, (330, 520), (545, 520), PURPLE, 5, label="1 query", label_size=28, label_offset=(0, -34))
        arrow(d, (545, 600), (330, 600), TEAL, 5, label="8 answer", label_size=28, label_offset=(0, 34))
        for i, (y, nm) in enumerate([(290, "root"), (560, "TLD"), (830, "auth")]):
            ya = 250 if i == 0 else (520 if i == 1 else 790)
            arrow(d, (860, 520 + (ya - 520) * 0.45), (1230, ya + 20), PURPLE, 4)
            arrow(d, (1230, ya + 60), (860, 600 + (ya - 520) * 0.3), TEAL, 4)
        center_text(d, 1000, 380, "ask", 28, PURPLE); center_text(d, 1030, 470, "referral", 28, TEAL)
        text_block(d, (120, 940), "The resolver asks root, then .com, then google.com, and finally hands the answer back to the host.", 30, GREY, maxw=1700)
        if mode >= 1:
            note(d, (120, 700), "Every query and answer is a UDP message (port 53) with a 16-bit ID. There is no password and no signature.", 30, INK, PALE_OR, ORANGE, w=980, h=110)
        if mode >= 2:
            note(d, (480, 215), "Cache: www.google.com = 24.1.2.3, TTL 300 s", 30, INK, PALE_TE, TEAL, w=760, h=60)
    return p

def p_dos(step):
    def p(d, im):
        rows = [("Root servers", "2002 and 2015: huge floods. Users did not even notice: the root information is cached almost everywhere."),
                ("Your local resolver", "Flood it, and nobody behind it can use DNS at all."),
                ("An authoritative server", "Flood it, and only that domain becomes unreachable.")]
        for i in range(3):
            y = 270 + i * 230
            on = (i == step)
            srv(d, 1480, y, rows[i][0], fill=(PALE_RE if on else (22, 30, 46)), outline=(RED if on else DIM), w=400, h=110, size=34, color=(INK if on else DIM))
            if on:
                for k in range(4):
                    bx = 200 + k * 190
                    d.rectangle([bx, y - 25 + (k % 2) * 40 - 20, bx + 90, y + 25 + (k % 2) * 40 - 20], fill=PALE_RE, outline=RED, width=3)
                    arrow(d, (bx + 95, y + (k % 2) * 40 - 20), (1260, y), RED, 3, head=14)
                center_text(d, 520, y + 100, "flood of requests", 30, RED, True)
        note(d, (120, 960 - 70), rows[step][1], 32, INK, PALE_OR, ORANGE, w=1680, h=80)
    return p

def p_race(step):
    def p(d, im):
        srv(d, 220, 450, "Host", w=230, h=100)
        srv(d, 760, 450, "Caching DNS\nserver", fill=PALE_PU, w=280, h=120, size=30)
        srv(d, 1440, 330, "Real DNS server", w=300, h=100)
        if step == 0:
            arrow(d, (340, 420), (610, 420), PURPLE, 5, label="www.darpa.mil ?", label_size=28, label_offset=(0, -34))
            arrow(d, (610, 480), (340, 480), TEAL, 5, label="correct address", label_size=28, label_offset=(0, 34))
            arrow(d, (910, 420), (1280, 340), PURPLE, 5); arrow(d, (1280, 380), (910, 470), TEAL, 5)
            text_block(d, (120, 780), "Normal case: the resolver asks the real server and passes the honest answer back.", 40, INK, True)
        if step == 1:
            srv(d, 1440, 700, "Attacker", fill=PALE_RE, outline=RED, w=300, h=100)
            arrow(d, (340, 420), (610, 420), PURPLE, 5, label="www.darpa.mil ?", label_size=28, label_offset=(0, -34))
            arrow(d, (910, 420), (1280, 340), PURPLE, 5)
            arrow(d, (1280, 390), (910, 450), TEAL, 5, label="1 honest: 192.5.18.195", label_size=28, label_offset=(110, 50))
            arrow(d, (1280, 680), (900, 480), RED, 5, label="1 forged: 128.9.128.127", label_size=28, label_offset=(-10, 60))
            note(d, (120, 780), "Whichever answer arrives first wins. The second one is silently dropped. The attacker only has to be faster.", 36, INK, PALE_RE, RED, w=1680, h=100)
        if step == 2:
            srv(d, 760, 450, "Resolver run by\nthe cafe", fill=PALE_RE, outline=RED, w=300, h=130, size=30)
            arrow(d, (340, 420), (600, 420), PURPLE, 5, label="google.com ?", label_size=28, label_offset=(0, -34))
            arrow(d, (600, 490), (340, 490), RED, 5, label="any answer it likes", label_size=28, label_offset=(0, 34))
            note(d, (120, 780), "Case 1: the resolver itself is dishonest.\nCase 2: a man in the middle who relays your query can edit the reply, or the query, in both directions.", 36, INK, PALE_RE, RED, w=1680, h=170)
    return p

def p_poison(step):
    def p(d, im):
        srv(d, 760, 420, "Resolver\n(dns.huji.ac.il)", fill=PALE_PU, w=330, h=130, size=30)
        for i, y in enumerate([270, 420, 570]):
            srv(d, 220, y, f"Client {i+1}", w=210, h=80, size=28)
            arrow(d, (330, y), (590, 420 + (y - 420) * 0.35), PURPLE, 4)
        srv(d, 1500, 300, "Real server\nns1.google.com", w=320, h=110, size=28)
        srv(d, 1500, 640, "Attacker", fill=PALE_RE, outline=RED, w=300, h=100)
        if step == 0:
            arrow(d, (930, 390), (1330, 300), PURPLE, 5)
            note(d, (360, 600), "CACHE of the resolver: only honest entries", 30, GREY, CARD, DIM, w=800)
            text_block(d, (120, 860), "Before the attack: the cache holds honest entries and clients are fine.", 38, INK, True)
        if step >= 1:
            arrow(d, (1350, 620), (930, 460), RED, 6, label="bankofamerica.com = 66.66.66.92", label_size=28, label_offset=(60, -60))
        if step == 1:
            note(d, (360, 600), "CACHE:  bankofamerica.com = 66.66.66.92   (TTL 1 hour)", 30, RED, PALE_RE, RED, w=860)
            text_block(d, (120, 860), "The forged answer is stored in the cache, exactly like an honest one.", 38, INK, True)
        if step == 2:
            for y in [270, 420, 570]:
                arrow(d, (590, 420 + (y - 420) * 0.35), (330, y), RED, 4)
            note(d, (360, 600), "CACHE:  bankofamerica.com = 66.66.66.92   (TTL 1 hour)", 30, RED, PALE_RE, RED, w=860)
            note(d, (120, 830), "Until the TTL expires, EVERY client of this resolver gets the poisoned answer. Whole ISPs can be affected.", 38, INK, PALE_RE, RED, w=1680, bold=True)
    return p

def p_txid(step):
    def p(d, im):
        srv(d, 260, 340, "Resolver", fill=PALE_PU, w=280, h=90)
        srv(d, 1400, 340, "Real server", w=300, h=90)
        box(d, (480, 270, 1120, 330), "QUERY: www.google.com ?   ID = 41873", fill=CARD, outline=PURPLE, size=30)
        arrow(d, (400, 300), (480, 300), PURPLE, 4, head=14)
        arrow(d, (1120, 300), (1240, 320), PURPLE, 4, head=14)
        if step >= 1:
            box(d, (440, 400, 1160, 460), "REPLY: www.google.com = 74.125.131.26   ID = 41873", fill=PALE_TE, outline=TEAL, size=28)
            arrow(d, (1240, 360), (1160, 430), TEAL, 4, head=14); arrow(d, (440, 430), (400, 380), TEAL, 4, head=14)
            center_text(d, 800, 500, "The real server copies the ID from the query into its reply.", 30, TEAL)
        if step >= 2:
            srv(d, 1400, 720, "Attacker", fill=PALE_RE, outline=RED, w=300, h=90)
            box(d, (440, 650, 1160, 710), "FAKE REPLY: www.google.com = 6.6.6.6   ID = ???", fill=PALE_RE, outline=RED, size=28)
            arrow(d, (1250, 720), (1160, 690), RED, 4, head=14)
            center_text(d, 800, 760, "The attacker never saw the query, so he has to guess the ID.", 30, RED)
        if step >= 3:
            note(d, (200, 830), "16 bits = 65,536 possible IDs. One blind guess succeeds with probability 1 in 65,536.", 36, INK, PALE_OR, ORANGE, w=1520, h=80, bold=True)
    return p

def p_birthday(d, im):
    text_block(d, (120, 150), "n queries in flight, n forged replies with random IDs. Chance that some forged ID matches a real one:", 34, INK, maxw=1650)
    rows = [("1 query, 1 reply", 1 / 65536, "0.0015 %"), ("100 and 100", 1 - math.exp(-10000 / 65536), "about 14 %"),
            ("256 and 256", 1 - math.exp(-1), "about 63 %"), ("500 and 500", 1 - math.exp(-250000 / 65536), "about 98 %")]
    y = 330
    for nm, pr, lab in rows:
        d.text((140, y + 10), nm, font=font(38, True), fill=INK)
        d.rounded_rectangle([640, y, 640 + 1000, y + 70], radius=12, fill=(22, 30, 46), outline=DIM, width=2)
        w = max(int(1000 * pr), 6)
        d.rounded_rectangle([640, y, 640 + w, y + 70], radius=12, fill=(GREEN if pr > 0.5 else ORANGE), outline=INK, width=1)
        d.text((1670, y + 12), lab, font=font(34, True), fill=INK)
        y += 105
    note(d, (140, 780), "Rule of thumb: chance is about (queries times replies) divided by 65,536. This arithmetic is mine, not from the slide.\nThe slide's point: with hundreds of both, the chance is close to 1.", 30, GREY, CARD, DIM, w=1640, h=150)

def p_timeline(step):
    def p(d, im):
        d.line([(160, 480), (1760, 480)], fill=GREY, width=6)
        for x, lab in [(220, "attacker asks for\nwww.google.com"), (620, "race: the real\nanswer wins"), (1100, "honest answer cached\nTTL = 1 hour"), (1700, "TTL ends")]:
            d.ellipse([x - 14, 466, x + 14, 494], fill=PURPLE)
            center_text(d, x, 390, lab, 32, INK)
        if step >= 1:
            d.rounded_rectangle([520, 540, 1780, 640], radius=14, fill=PALE_RE, outline=RED, width=3)
            center_text(d, 1150, 590, "Any new attempt on that name is answered from the cache", 34, RED, True)
        if step >= 2:
            note(d, (160, 720), "So the attacker must wait up to an hour per try. That made poisoning a popular name slow and hard.\nThen, in summer 2008, Dan Kaminsky found a way around the wait.", 36, INK, PALE_OR, ORANGE, w=1600)
    return p

def p_kam(step):
    def p(d, im):
        srv(d, 230, 700, "Attacker", fill=PALE_RE, outline=RED, w=260, h=90)
        srv(d, 880, 470, "Victim's resolver", fill=PALE_PU, w=340, h=120, size=32)
        srv(d, 1620, 290, "Real name server\nof google.com", w=330, h=110, size=30)
        if step == 0:
            arrow(d, (360, 680), (720, 510), RED, 6, label="1  ask: 1.google.com ?", label_size=34, label_offset=(-10, 60))
            note(d, (120, 850), "A random name nobody asked about before: it is NOT in the cache, so the resolver must ask google.com's own server.", 34, INK, CARD, DIM, w=1680)
        if step >= 1:
            arrow(d, (360, 680), (720, 510), DIM, 4)
            arrow(d, (1050, 430), (1450, 310), PURPLE, 6, label="2  query, random ID and port", label_size=30, label_offset=(-70, -55))
        if step == 1:
            note(d, (120, 850), "A race starts: a real answer is on its way, and the attacker has a short window to beat it.", 34, INK, CARD, DIM, w=1680)
        if step >= 2:
            for k in range(4):
                arrow(d, (360, 705 + k * 10), (730, 520 + k * 10), RED, 4, head=12)
            center_text(d, 380, 800, "3  flood of forged replies", 32, RED, True)
        if step == 2:
            note(d, (120, 850), "Each forged reply has a different guessed ID, and pretends to come from the real name server.", 34, INK, CARD, DIM, w=1680)
        if 3 <= step < 6:
            note(d, (1080, 560), "FORGED REPLY\nAnswer:     1.google.com A 6.6.6.6\nAuthority:  google.com NS www.badguy.google.com\nExtra:      www.badguy.google.com A 6.6.6.6", 26, RED, PALE_RE, RED, w=780)
        if 4 <= step <= 6:
            note(d, (570, 620), "4  CACHE now holds:\ngoogle.com NS www.badguy.google.com\nwww.badguy.google.com A 6.6.6.6", 24, TEAL, PALE_TE, TEAL, w=480)
        if step == 5:
            note(d, (120, 880), "Lost the race? Ask 2.google.com, 3.google.com ... right away. No waiting.", 36, ORANGE, CARD, ORANGE, w=1680, bold=True)
        if step >= 6:
            srv(d, 230, 290, "Any user", w=240, h=80, size=28)
            arrow(d, (350, 290), (720, 440), PURPLE, 5, label="www.google.com ?", label_size=30, label_offset=(-30, -40))
            arrow(d, (1050, 520), (1400, 640), RED, 6, label="resolver asks 6.6.6.6", label_size=30, label_offset=(90, -45))
            srv(d, 1620, 700, "Attacker's server\n6.6.6.6", fill=PALE_RE, outline=RED, w=330, h=110, size=28)
            note(d, (120, 880), "Now EVERY name under google.com is answered by the attacker, for as long as the TTL lasts.", 36, INK, PALE_RE, RED, w=1680, bold=True)
    return p

def p_records(d, im):
    box(d, (100, 160, 940, 560), "", fill=PALE_RE, outline=RED)
    d.text((130, 175), "Slide 61 version: does not work", font=font(34, True), fill=RED)
    d.text((130, 245), "google.com        NS   www.google.com", font=font(32, mono=True), fill=INK)
    d.text((130, 295), "www.google.com    A    6.6.6.6", font=font(32, mono=True), fill=INK)
    text_block(d, (130, 370), "But the real address of www.google.com is probably already in the cache. The resolver keeps the good entry, so nobody is fooled.", 32, INK, maxw=780)
    box(d, (980, 160, 1820, 560), "", fill=PALE_TE, outline=TEAL)
    d.text((1010, 175), "Slide 63 version: works", font=font(34, True), fill=TEAL)
    d.text((1010, 245), "google.com        NS   www.badguy.google.com", font=font(30, mono=True), fill=INK)
    d.text((1010, 295), "www.badguy.google.com  A  6.6.6.6", font=font(30, mono=True), fill=INK)
    text_block(d, (1010, 370), "www.badguy.google.com is a name nobody has cached. Now it sits in the cache as an authoritative name server for all of google.com.", 32, INK, maxw=780)
    note(d, (100, 620), "Read the NS record as an instruction: \"For any question about names in google.com, go and ask the server called www.badguy.google.com. Its address is 6.6.6.6.\"", 36, INK, PALE_PU, PURPLE, w=1720, h=140)
    note(d, (100, 800), "Why the name sits inside google.com: a resolver is willing to believe extra records about names inside the very domain it was asking about. (Standard background, not on the slides.)", 30, GREY, CARD, DIM, w=1720, h=110)

def p_stages(d, im):
    items = ["1  Attacker asks the resolver for a random, uncached name: 1.google.com.",
             "2  The resolver asks google.com's real name server, so a race starts.",
             "3  Attacker floods forged replies with guessed IDs (and ports).",
             "4  The forged reply carries an NS record: google.com is served by www.badguy.google.com, plus its address 6.6.6.6.",
             "5  Lose the race: try 2.google.com at once. No TTL wait. Win: the resolver caches the evil name server.",
             "6  From now on, every name under google.com is answered by the attacker."]
    y = 250
    for it in items:
        y = text_block(d, (110, y), it, 40, INK, maxw=1700, spacing=1.25) + 22

def p_races(d, im):
    text_block(d, (120, 150), "100 forged replies per race, so each race wins with probability about 100 / 65,536, roughly 0.15 %.", 34, INK, maxw=1650)
    rows = [("100 races", 1 - (1 - 100 / 65536) ** 100), ("454 races", 1 - (1 - 100 / 65536) ** 454), ("1,000 races", 1 - (1 - 100 / 65536) ** 1000), ("3,000 races", 1 - (1 - 100 / 65536) ** 3000)]
    y = 330
    for nm, pr in rows:
        d.text((140, y + 10), nm, font=font(38, True), fill=INK)
        d.rounded_rectangle([540, y, 540 + 1000, y + 70], radius=12, fill=(22, 30, 46), outline=DIM, width=2)
        d.rounded_rectangle([540, y, 540 + max(int(1000 * pr), 6), y + 70], radius=12, fill=(GREEN if pr > 0.5 else ORANGE), outline=INK, width=1)
        d.text((1570, y + 12), f"{pr * 100:.0f} %", font=font(34, True), fill=INK)
        y += 105
    note(d, (140, 780), "No waiting between races, so thousands of races take only minutes. Arithmetic is mine, not from the slide: 1 - (1 - 100/65536) to the power of the number of races.", 30, GREY, CARD, DIM, w=1640, h=120)

def p_ports(d, im):
    box(d, (120, 250, 900, 520), "", fill=PALE_RE, outline=RED)
    d.text((150, 265), "Before: guess the ID only", font=font(38, True), fill=RED)
    d.text((150, 330), "16 bits  =  65,536 options", font=font(40, True), fill=INK)
    text_block(d, (150, 410), "Source port was fixed, so it was free information.", 32, GREY, maxw=700)
    box(d, (1020, 250, 1800, 520), "", fill=PALE_TE, outline=TEAL)
    d.text((1050, 265), "After: randomize the UDP port", font=font(38, True), fill=TEAL)
    d.text((1050, 330), "ID x port  =  about 2^32 options", font=font(38, True), fill=INK)
    text_block(d, (1050, 410), "Roughly 4 billion; a bit fewer in practice because not every port is used (my estimate).", 30, GREY, maxw=720)
    note(d, (120, 600), "Mitigates, but does not solve: the attack is still possible, just much slower, and it is bandwidth limited.", 36, INK, PALE_OR, ORANGE, w=1680, h=90, bold=True)
    note(d, (120, 730), "Same lesson as a TCP off-path attack on a graded exam sheet: a grader wrote \"you can't perform the attack without guessing the port\". When asked what the attacker must guess, name every field.", 32, INK, CARD, DIM, w=1680, h=130)

def p_dnssec(step):
    def p(d, im):
        zones = [("Root zone\n(ICANN)", 600, 290), (".com zone\n(Verisign)", 1060, 290), ("google.com\nzone", 1520, 290)]
        for i, (nm, x, y) in enumerate(zones):
            srv(d, x, y, nm, fill=PALE_TE, outline=TEAL, w=290, h=110, size=30)
            d.rounded_rectangle([x - 145, y - 150, x - 45, y - 115], radius=10, fill=PALE_OR, outline=ORANGE, width=2)
            center_text(d, x - 95, y - 133, "KEY", 24, ORANGE, True)
            d.line([(x - 95, y - 115), (x - 95, y - 55)], fill=ORANGE, width=3)
        srv(d, 220, 560, "Resolver", fill=PALE_PU, w=280, h=110, size=34)
        note(d, (80, 400), "It already knows the root's public key (the trust anchor).", 28, ORANGE, CARD, ORANGE, w=460)
        if step >= 1:
            arrow(d, (750, 290), (910, 290), ORANGE, 6, label="vouches for", label_size=26, label_offset=(0, -40))
        if step >= 2:
            arrow(d, (1210, 290), (1370, 290), ORANGE, 6, label="vouches for", label_size=26, label_offset=(0, -40))
        if step >= 3:
            box(d, (1180, 470, 1860, 590), "www.google.com  A 24.1.2.3\nSIG: signed with google.com's key", fill=PALE_TE, outline=TEAL, size=28)
            arrow(d, (1520, 350), (1520, 465), ORANGE, 5, label="signs", label_size=26, label_offset=(60, 0))
        if step >= 4:
            arrow(d, (380, 560), (1170, 540), GREEN, 5, label="checks the chain, bottom to top", label_size=28, label_offset=(0, 45))
            tick(d, (1000, 520), 20)
        if step >= 5:
            srv(d, 1060, 830, "Fake server (attacker)", fill=PALE_RE, outline=RED, w=330, h=90, size=28)
            box(d, (1290, 770, 1860, 890), "IP 66.66.66.93   Key: <his own key>\nSIG: 9na8x7040a3 (garbage)", fill=PALE_RE, outline=RED, size=26)
            d.line([(1225, 830), (1290, 830)], fill=RED, width=4)
            dashed(d, (1060, 350), (1060, 780), DIM, 4)
            cross(d, (1060, 660), 30)
            arrow(d, (895, 820), (330, 620), RED, 4)
            note(d, (80, 920), "No chain leads from his key to the root key, and he cannot sign as .com. The resolver rejects the answer.", 30, INK, PALE_RE, RED, w=1760)
    return p

def p_state(d, im):
    rows = [("Roots signed", "2010", None), ("Top-level domains with keys, 2016 study", "90 %", 0.90), ("Recursive resolvers that support DNSSEC, 2016", "83 %", 0.83),
            ("Second-level domains (example.com) with keys, 2016", "0.75 to 1 %", 0.01), ("TLDs with keys, 2021 (1371 of 1498)", "about 91.5 %", 0.915), ("TLDs with keys, 2025", "93 %", 0.93)]
    y = 180
    for nm, lab, fr in rows:
        d.text((100, y), nm, font=font(34, True), fill=INK)
        if fr is not None:
            d.rounded_rectangle([1030, y + 4, 1630, y + 50], radius=10, fill=(22, 30, 46), outline=DIM, width=2)
            d.rounded_rectangle([1030, y + 4, 1030 + max(int(600 * fr), 6), y + 50], radius=10, fill=(RED if fr < 0.1 else GREEN))
        d.text((1660 if fr is not None else 1030, y + 4), lab, font=font(32, True), fill=ORANGE)
        y += 95
    note(d, (100, 800), "The weak spot is the long tail: the vast majority of ordinary domains are not signed, so for them DNSSEC protects nothing yet.", 34, INK, PALE_OR, ORANGE, w=1720, h=100)

def p_addr(d, im):
    box(d, (120, 240, 1800, 440), "", fill=PALE_RE, outline=RED)
    d.text((160, 255), "IPv4: 32-bit addresses", font=font(42, True), fill=RED)
    d.text((160, 325), "2^32 = 4,294,967,296  (about 4.3 billion)", font=font(44, True), fill=INK)
    d.text((160, 390), "Lecture 1: about 34 billion connected devices in 2025. There are not enough.", font=font(30), fill=GREY)
    box(d, (120, 470, 1800, 680), "", fill=PALE_TE, outline=TEAL)
    d.text((160, 485), "IPv6: 128-bit addresses", font=font(42, True), fill=TEAL)
    d.text((160, 555), "2^128 = about 3.4 followed by 38 zeros", font=font(44, True), fill=INK)
    d.text((160, 620), "Enough for every device, with space left over, for the foreseeable future.", font=font(30), fill=GREY)
    note(d, (120, 760), "Slide 75: \"Initial motivation: 32-bit address space soon to be completely allocated.\"", 36, INK, PALE_PU, PURPLE, w=1680, h=90)

def p_hdr(step):
    def p(d, im):
        x0, W32 = 120, 1000
        def cell(x, y, w, h, t, col=CARD, oc=PURPLE, sz=28):
            box(d, (x, y, x + w, y + h), t, fill=col, outline=oc, size=sz, width=3, radius=6)
        u = W32 / 32
        y = 190
        d.text((x0, y - 5), "32 bits wide", font=font(26), fill=GREY)
        y += 40
        cell(x0, y, 4 * u, 90, "Ver\n4 bits", sz=24); cell(x0 + 4 * u, y, 8 * u, 90, "Traffic class\n8 bits", sz=24); cell(x0 + 12 * u, y, 20 * u, 90, "Flow label\n20 bits", sz=26)
        y += 90
        cell(x0, y, 16 * u, 90, "Payload length\n16 bits", sz=26); cell(x0 + 16 * u, y, 8 * u, 90, "Next header\n8 bits", sz=24); cell(x0 + 24 * u, y, 8 * u, 90, "Hop limit\n8 bits", sz=24)
        y += 90
        cell(x0, y, W32, 190, "Source address\n128 bits", col=PALE_OR, oc=ORANGE, sz=34)
        y += 190
        cell(x0, y, W32, 190, "Destination address\n128 bits", col=PALE_OR, oc=ORANGE, sz=34)
        y += 190
        d.text((x0, y + 20), "Total: exactly 40 bytes, always (slide 75)", font=font(36, True), fill=PURPLE)
        if step >= 1:
            note(d, (1180, 230), "Compared with IPv4:", 34, ORANGE, PALE_OR, ORANGE, w=650, h=64, bold=True)
            items = ["No header length field: the size is fixed.", "No header checksum: routers do less work.", "No fragmentation fields: routers do not split packets.",
                     "No options in the main header: extras go in separate extension headers.", "TTL is renamed hop limit; the 'upper layer' field is now next header."]
            yy = 320
            for it in items:
                yy = text_block(d, (1190, yy), it, 28, INK, maxw=640, spacing=1.2) + 14
            note(d, (1180, 760), "These field details are standard IPv6 facts, not on the slide. The slide says only: fixed 40 byte header, built for fast forwarding and QoS.", 26, GREY, CARD, DIM, w=650, h=170)
    return p

def p_trans(step):
    def p(d, im):
        xs = [170, 520, 880, 1240, 1600, 1830]
        names = ["IPv6\nhost", "IPv6\nrouter", "IPv4\nrouter", "IPv4\nrouter", "IPv6\nrouter", "IPv6\nhost"]
        xs = [170, 470, 800, 1120, 1450, 1750]
        y = 400
        for x, nm in zip(xs, names):
            v6 = "IPv6" in nm
            srv(d, x, y, nm, fill=(PALE_TE if v6 else PALE_OR), outline=(TEAL if v6 else ORANGE), w=210, h=100, size=28)
        for a, b in zip(xs, xs[1:]):
            d.line([(a + 105, y), (b - 105, y)], fill=GREY, width=5)
        text_block(d, (120, 230), "The Internet cannot switch over in one day: there are no \"flag days\".", 36, INK, True, maxw=1150)
        if step == 0:
            cross(d, (960, 520), 28)
            text_block(d, (120, 590), "Problem: an IPv6 packet reaching an IPv4-only router cannot be understood. What now?", 40, RED, True, maxw=1650)
            note(d, (120, 760), "Slides 76 and 77 only ask \"So?\". The answers below are standard, not from the slides.", 34, GREY, CARD, DIM, w=1680)
        if step == 1:
            text_block(d, (120, 580), "Answer 1: dual stack", 44, TEAL, True)
            text_block(d, (120, 660), "A device or router speaks both IPv4 and IPv6 and talks to each neighbour in the language it understands. Most hosts today do this.", 36, INK, maxw=1650)
        if step == 2:
            d.rounded_rectangle([590, 530, 1330, 740], radius=12, fill=(22, 30, 46), outline=ORANGE, width=3)
            d.text((610, 540), "IPv4 header   (upper layer = 41, i.e. IPv6 inside)", font=font(26), fill=ORANGE)
            d.rounded_rectangle([610, 590, 1310, 720], radius=10, fill=PALE_TE, outline=TEAL, width=3)
            center_text(d, 960, 655, "complete IPv6 packet = payload", 30, TEAL, True)
            text_block(d, (120, 780), "Answer 2: tunneling. The first IPv6 router wraps the whole IPv6 packet inside an IPv4 packet, the IPv4 routers carry it as ordinary payload, and the last IPv6 router unwraps it.", 34, INK, maxw=1650)
        if step == 3:
            text_block(d, (120, 580), "Answer 3: translation", 44, TEAL, True)
            text_block(d, (120, 660), "A gateway converts between the two formats, so an IPv6-only device can still reach an IPv4-only server. It works, but it is the least elegant choice.", 36, INK, maxw=1650)
    return p

def p_riddle(d, im):
    center_text(d, 960, 330, "Riddle (slide 78)", 54, PURPLE, True)
    center_text(d, 960, 470, "Why can't the Internet be one big IP network?", 62, INK, True, maxw=1500)
    note(d, (260, 640), "Not answered on the slide. Hints: think about who owns the pieces, and about how big one routing table would have to be. We tackle both in the routing videos.", 34, GREY, CARD, DIM, w=1400, h=140)

# ---------------- scenes ----------------
S = Scene
SCENES = []
A = SCENES.append

A(S(title_card(VIDEO), "Welcome back. This is lecture four, IP, and video ten: attacking DNS, and IPv6. "
    "In the last video DNS looked like a friendly phone book. Today we meet the people who want to write wrong numbers into it, and we see how the Internet defends itself.", chapter="Welcome", pause=1.0))
A(S(custom("The hook", p_hook),
    "Here is today's question. Your laptop asks DNS for the address of your bank. An answer comes back. It looks perfectly normal. But what if it is a lie, and the address belongs to an attacker? "
    "Nothing in plain DNS stops that. We will see exactly how an attacker pulls this off, why one famous trick from two thousand and eight was so dangerous, and what the long-term fix is."))
A(S(bullets("Where we are", [
        "Application layer: DNS, the Internet's phone book",
        "Video 9: how names are turned into addresses",
        "This video, part 1: how DNS answers get forged",
        "This video, part 2: IPv6, because IPv4 addresses run out",
        "Running story: before your laptop opens the web page, it must trust the address it got"]),
    "Where are we? We are still at the application layer, with DNS. Video nine showed how a name becomes an address. "
    "This video has two parts. First, how DNS answers get forged and how that is fixed. Second, IPv6, the new version of IP addresses. "
    "In our running story, your laptop is about to open a web page. Before it connects, it has to trust the address that DNS gave it."))

# ---- What you need first
A(S(custom("What you need first: DNS in one picture", p_resolve(0)),
    "Let's recap the DNS essentials from video nine. Your host asks its local resolver for www dot google dot com. A resolver is the DNS server that does the work of looking names up for you. "
    "If it does not know the answer, it asks the root server, which points it to the dot com servers, which point it to the authoritative server of google dot com. That last server owns the truth about google dot com. The answer travels back to your host.",
    chapter="Recap"))
A(S(custom("What you need first: DNS in one picture", p_resolve(1)),
    "Two facts matter for today. First, these messages are small UDP messages. UDP means no handshake: you just send a packet and hope. Each query carries a sixteen-bit number called the transaction ID, and the reply must repeat it. "
    "Second, notice what is missing. There is no password, no signature, nothing that proves a reply really came from the server it claims to come from."))
A(S(custom("What you need first: DNS in one picture", p_resolve(2)),
    "One more recap fact: caching. Resolvers remember the answers they get, so the next person who asks is answered instantly. "
    "Every record comes with a time to live, or TTL, which says how many seconds the resolver may keep it. After that, the entry is deleted and the resolver asks again. Caching makes DNS fast, and as we will see, it also makes attacks last."))

# ---- DoS
A(S(bullets("Why DNS is worth attacking", [
        "Without DNS, how would you reach any website?",
        "Your identity online is tied to your email address, so whoever controls your mail server's DNS can reset your passwords",
        "DNS is the root of trust for the web: you type www.bankofamerica.com and expect your bank",
        "If the DNS record is compromised, even a perfect website cannot save you"], upto=None),
    "Why is DNS such an attractive target? First, without it you could not reach any website by name. Second, your identity on most websites is your email address. If an attacker hijacks the DNS of your mail server, he can receive the password reset mails for all your accounts. "
    "Third, DNS is the root of trust for the web. When you type your bank's name, you expect your bank. If the DNS record is wrong, the best website in the world cannot help you.",
    chapter="Attack 1: DoS"))
A(S(custom("Security problem 1: denial of service (DoS)", p_dos(0)),
    "The simplest attack is denial of service, or DoS: send so many requests that the server cannot answer real users. The lecture mentions that in two thousand and two, and again in two thousand and fifteen, the root name servers were hit by massive attacks. "
    "And the effect? Users did not even notice, because the root information is cached almost everywhere. So the root is a tough target."))
A(S(custom("Security problem 1: denial of service (DoS)", p_dos(1)),
    "More targeted attacks work better. Flood the local resolver that your ISP or your company runs, and every user behind it loses DNS. They can still reach the Internet by raw IP address, but nobody types those."))
A(S(custom("Security problem 1: denial of service (DoS)", p_dos(2)),
    "Or flood the authoritative server of one domain. Then that domain, and only that domain, cannot be reached by name, unless the answer is already cached. "
    "A denial of service attack knocks DNS over, but it does not make DNS lie. The next attacks are more subtle: they make DNS give wrong answers."))
SCENES += pause_question(
    "An attacker floods the authoritative DNS server of example.com. Who is affected?",
    ["Everyone on the Internet", "Only names under example.com, and only if not cached", "Only the attacker's neighbours", "Nobody, DNS is immune"], 1,
    "A flood on one authoritative server hurts exactly the names it is responsible for, and cached answers keep working until their TTL ends.",
    "Quick check. An attacker floods the authoritative DNS server of example dot com. Who is affected?",
    "The answer is B. Only names under example dot com are affected, and only for users whose resolver has no cached answer. This is why attacks on the root were hardly noticed: everyone had it cached.")

# ---- Spoofing
A(S(slide_image(L4, 48, "Whoever answers your DNS question can say anything.", "Security problem 2: spoofing and the man in the middle"),
    "Security problem two. Imagine you sip an espresso at a cafe and surf the web. How does your laptop find google dot com? It asks the local name server, which is run by the cafe or its contractor. "
    "That server can return any answer it pleases. A related danger is the man in the middle: someone who sits on the path, forwards your query to Google, gets the reply, and can change anything in either direction. "
    "How can you know you got correct data? Often you cannot. If the site uses HTTPS, that helps, but plain DNS itself gives no proof.",
    chapter="Attack 2: spoofing"))
A(S(definition("Spoofing", "Sending a forged message that pretends to come from someone else.",
               "An attacker sends a DNS reply that claims to come from the real server for www.darpa.mil.", "Definition"),
    "Let's give it a name. Spoofing means sending a forged message that pretends to come from someone else. "
    "In DNS, spoofing is easy for two reasons. UDP has no handshake, so a sender can write any source address it likes. And the resolver has no way to check a reply except by matching it to its question. Think of a letter: anyone can write a return address on an envelope."))
A(S(custom("Spoofing: the race", p_race(1)),
    "Here is the race from slide fifty. The resolver asked the real server about www dot darpa dot mil. The honest answer is one nine two dot five dot eighteen dot one nine five. "
    "But an attacker sends a forged answer too, with the address one twenty-eight dot nine dot one twenty-eight dot one twenty-seven. The rule of the resolver is simple: the first response wins, and the second is silently dropped on the floor. "
    "So the attacker does not need to break anything. He only needs to be faster than the real server."))
A(S(custom("Spoofing: the dishonest resolver", p_race(2)),
    "The other two cases need no race at all. If the resolver itself is dishonest, like a cafe's resolver, it simply returns the wrong address. "
    "And a man in the middle sees your question and the answer, so he can edit either one. Notice the difference: a pure spoofer who is not on the path must guess details of the query. A man in the middle sees them, so he does not need to guess anything."))

# ---- Cache poisoning
A(S(bullets("Recall: caching", [
        "DNS responses are cached: repeated lookups are instant",
        "Caching also stores servers, not only addresses (NS records)",
        "Even negative answers are cached: a misspelled name is remembered as not existing",
        "Every record has a TTL, and old data times out"], upto=None),
    "Before we upgrade the attack, one more look at caching, slide fifty-one. Resolvers cache answers, and also the servers for a domain, the NS records. They even cache negative results, so a misspelled name is remembered as nonexistent. "
    "Every record has a TTL, and when it expires the entry times out. Remember this: whatever a resolver believes, it will keep believing until the TTL runs out.",
    chapter="Attack 3: poisoning"))
A(S(custom("Security problem 3: cache poisoning", p_poison(0)),
    "Spoofing fools one user once. Cache poisoning is much worse. Picture a university resolver, dns dot huji dot ac dot il, serving thousands of clients. "
    "Everyone shares its cache, like a shared address book. Now suppose someone writes a wrong phone number into that shared book. Everyone who looks it up gets the wrong number."))
A(S(custom("Security problem 3: cache poisoning", p_poison(1)),
    "Here the attacker forges an answer for bank of america dot com, claiming it is sixty-six dot sixty-six dot sixty-six dot ninety-two. If it arrives first and looks right, the resolver stores it in its cache, like any honest answer."))
A(S(custom("Security problem 3: cache poisoning", p_poison(2)),
    "From then on, until the TTL expires, all queries for bank of america to that resolver return the poisoned result. Every client is sent to the attacker. "
    "That is why the lecture says it is much worse than spoofing or the man in the middle, and that whole ISPs can be impacted. The attacker wins once, and the cache serves his lie thousands of times. Important for the exam: a past exam described a student who reaches the real bank site through the university network, but a fake site from home, and asked what could cause it and how the fake site's owners did it. Cache poisoning of the home resolver is the answer.",
    exam="Cache poisoning scenario: 2023 Moed B Q4a"))
A(S(slide_image(L4, 52, "The forged answer goes into the cache of dns.huji.ac.il.", "Slide 52 as drawn in the lecture"),
    "This is slide fifty-two as the professor drew it. Two clients ask dns dot huji, the resolver talks to the real google server, and the red devil injects a fake answer for bank of america. "
    "Keep the roles straight: the clients are victims, the resolver is the thing being poisoned, and the real server is the one being impersonated."))
A(S(custom("What stops the attacker? The transaction ID", p_txid(0)),
    "So what is supposed to prevent this? The transaction ID. When the resolver sends a query, it puts a sixteen-bit random number in it. Here, forty-one thousand eight hundred and seventy-three."))
A(S(custom("What stops the attacker? The transaction ID", p_txid(1)),
    "The real server knows the number, because it is in the query, and copies it into its reply. The resolver only accepts a reply whose ID matches its outstanding query."))
A(S(custom("What stops the attacker? The transaction ID", p_txid(3)),
    "The attacker never saw the query. So he has to guess. Sixteen bits means sixty-five thousand five hundred and thirty-six possible IDs. A single blind guess works with probability one in sixty-five thousand, five hundred and thirty-six. "
    "That sounds safe. But the lecture shows several ways to improve the odds."))
A(S(bullets("Guessing the ID", [
        "Early DNS servers simply counted up: ID 1, 2, 3...",
        "  Then the attacker asks one query himself, sees an ID, and predicts the next",
        "Later servers had weak random number generators",
        "  Seeing a few previous IDs lets the attacker predict the next one",
        "Lesson: a short secret is only as good as its randomness"]),
    "Slide fifty-four. Early DNS servers did not use random IDs at all. They incremented the number each time. How would the attacker learn it? Easily: he makes the resolver query his own server and reads the ID. "
    "Later, researchers found weaknesses in the random number generators. If the attacker sees several previous IDs, he can predict the next. So the secret was not really secret."))
A(S(custom("Improving the odds: the birthday paradox", p_birthday),
    "Slide fifty-five suggests another trick. Have hundreds of clients ask the resolver for the same name, so that each generates a query. At the same moment, send hundreds of forged replies with random IDs. "
    "Because of the birthday paradox, the chance that some forged ID matches some real one grows very fast. The paradox says that in a room of just twenty-three people, two probably share a birthday, because pairs multiply. "
    "Here the pairs are queries times replies. Hundreds times hundreds is tens of thousands of pairs, against sixty-five thousand IDs."))
A(S(custom("Would this attack work?", p_timeline(0)),
    "But would this attack work? Slide fifty-six says: the server could just query for the name once. A sensible resolver sends one query per name and waits. So hundreds of clients asking does not create hundreds of races. There is a single race, with a single ID. "
    "And that is not all. If the attacker loses the race, the real answer is cached with a TTL."))
A(S(custom("Would this attack work?", p_timeline(1)),
    "Once the honest answer is cached, any new attempt on that name is simply answered from the cache. The resolver never asks again, so there is no race to win."))
A(S(custom("Would this attack work?", p_timeline(2)),
    "So the attacker has to wait for the TTL to run out, maybe an hour, for each try. Poisoning a popular name like google dot com was hard. "
    "Then came summer two thousand and eight, and Dan Kaminsky changed the game. DNS servers worldwide were quickly patched, but, as the lecture says, patches only go so far."))
SCENES += pause_question(
    "The attacker lost the race for www.example.com, whose TTL is 1 hour. Can he try again for the same name after 5 minutes?",
    ["Yes, the resolver asks again after every failure", "No: the honest answer stays cached, so there is no new race", "Yes, but only with more forged packets", "Only if the attacker changes his IP"], 1,
    "The cache answers repeats. A new race starts only when the entry expires.",
    "Pause and think. The attacker lost the race for www dot example dot com, whose TTL is one hour. Can he try again for the same name after five minutes?",
    "The answer is B. The honest answer sits in the cache, so the resolver does not ask again, and no race happens until the TTL ends. This waiting is exactly the problem Kaminsky removed.")

# ---- Kaminsky
A(S(slide_image(L4, 58, "Ask for 1.google.com, 2.google.com, 3.google.com... Each new name is a new race.", "What is new in the Kaminsky attack?"),
    "Here is the key idea, on slide fifty-eight. The attacker does not need to wait to try again. If he asks for www dot google dot com and loses, further attempts on that name are suppressed by the TTL. "
    "But if he asks for one dot google dot com, two dot google dot com, three dot google dot com, and so on, every name is new, so every query starts a fresh race. Eventually he wins. "
    "Say he spoofs one hundred and eighty-three dot google dot com. So what? No one wants to visit one hundred and eighty-three dot google dot com! The next slides show why it matters anyway.",
    chapter="Kaminsky"))
A(S(bullets("The analogy", [
        "Old attack: one lock, one key guess, then wait an hour before the next guess",
        "Kaminsky: a new door every millisecond, so you can keep guessing without waiting",
        "And the prize is not one door but the entire building"], upto=None),
    "An analogy. In the old attack the burglar had one lock, and after each failed key guess he had to wait an hour. Kaminsky's insight: ring a different doorbell every time, so there is no waiting. "
    "And better still, winning at any one door gives you the whole building. Let's see how, step by step."))
A(S(custom("Kaminsky step 1: ask a name nobody asked", p_kam(0)),
    "Step one. The attacker asks the victim's resolver for a random name inside the target domain, say one dot google dot com. "
    "He can do this because resolvers answer questions from anyone, or from any of their users, and the attacker can be one of the users.",
    exam="Kaminsky attack, all stages: 2020 Moed B Q4.1"))
A(S(custom("Kaminsky step 2: the resolver starts a race", p_kam(1)),
    "Step two. That name is not in the cache, so the resolver must ask the real name server of google dot com. It sends a query with a random ID, and by now a random port too. "
    "A race has started: the real answer is on its way."))
A(S(custom("Kaminsky step 3: flood forged replies", p_kam(2)),
    "Step three. At once, the attacker floods the resolver with forged replies that pretend to come from the real name server, each with a different guessed ID. "
    "He knows exactly when to send them, because he triggered the query himself. With a good number of replies he has a real chance, and he can afford to try again and again."))
A(S(custom("Kaminsky step 4: what the forged reply contains", p_kam(3)),
    "Step four, and this is the clever part. What does the forged reply say? The answer section says one dot google dot com has address six dot six dot six dot six, which no one cares about. "
    "But it also carries an authority record: the name servers for google dot com are www dot badguy dot google dot com. And an additional record gives the address of that server: six dot six dot six dot six."))
A(S(custom("Why the name www.badguy.google.com?", p_records),
    "Why that odd name? Slide sixty-one first tried: google dot com name server is www dot google dot com, address six dot six dot six dot six. "
    "Slide sixty-two points out the problem: the real address of www dot google dot com is probably already in the cache, so the fake is ignored. Who cares? "
    "Slide sixty-three fixes it: use www dot badguy dot google dot com. Nobody has it cached, so it gets stored. A name server record is an instruction: for questions about google dot com, ask this server."))
A(S(custom("Kaminsky step 5: the cache is poisoned", p_kam(4)),
    "Step five. If one forged reply matches the ID and arrives first, the resolver accepts the whole message, including the extra records. "
    "Its cache now says that the name server of google dot com is www dot badguy dot google dot com, at six dot six dot six dot six. That is the poisoned entry. And the attacker can give it a very high TTL, so that at some point only this entry survives."))
A(S(custom("Kaminsky step 6: lost the race? Just try again", p_kam(5)),
    "What if the real server answered first? Nothing is lost. The cache holds an honest answer for one dot google dot com, but the attacker simply asks for two dot google dot com, then three dot google dot com. "
    "Each name is new, so each starts a new race. There is no wait penalty for losing, and the attack can start at any time, without waiting for old cache entries to expire. The attack is only limited by the attacker's bandwidth."))
A(S(custom("Kaminsky step 7: the payoff", p_kam(6)),
    "Step seven, the payoff. Later, any user asks for www dot google dot com, or mail dot google dot com, or any name under google dot com. "
    "At some point, the resolver follows the poisoned name server record, and sends the query to six dot six dot six dot six. The attacker answers whatever he wants. All of google dot com is his."))
A(S(custom("How many races does he need? (my arithmetic)", p_races),
    "How fast does this succeed? Suppose he sends one hundred forged replies per race. Each race then succeeds with probability about one hundred over sixty-five thousand, which is roughly point one five percent. "
    "After a thousand races, that is already about seventy-eight percent, and after three thousand, almost certain. Races take milliseconds, so this is a matter of minutes. That is my own arithmetic, not from the slides, but it shows why the attack was so dangerous."))
A(S(custom("Defense: also randomize the port", p_ports),
    "Now the defense, from slide sixty-four. Randomize the UDP port used to send the query. The attacker now has to guess the port correctly as well, which multiplies his work by tens of thousands, to roughly four billion combinations. "
    "But look at the wording on the slide: this mitigates, but does not solve the problem. The attack is still possible, only slower. "
    "Important for the exam: if asked what the attacker has to guess, name every field. One graded sheet lost a point for forgetting the port in a similar attack.",
    exam="What must be guessed: ID and port (graded sheet)"))
A(S(custom("Kaminsky: the answer template", p_stages),
    "Important for the exam: an exam asked, in two thousand and twenty, to explain the purpose of the Kaminsky attack and all its stages. "
    "The purpose: poison a resolver's cache so that a whole domain is served by the attacker, and do it without waiting for TTLs. The stages are on the screen. Practise saying them in order, in a few short lines.",
    exam="Purpose and all stages: 2020 Moed B Q4.1"))
SCENES += pause_question(
    "What is the main new trick in the Kaminsky attack?",
    ["Guessing the transaction ID with a faster PC", "Random sub-names (a new race each time) plus a forged NS record",
     "Breaking the UDP checksum", "Flooding the root servers"], 1,
    "Random sub-names remove the TTL waiting, and the forged NS record hands over the entire domain.",
    "Check yourself. What is the main new trick in the Kaminsky attack?",
    "The answer is B. Random sub-names mean every query is a fresh race with no waiting, and the poisoned name server record gives the attacker the entire domain, not just one name.")

# ---- DNSSEC
A(S(slide_image(L4, 65, "Slide 65 is only a picture. Next we read it.", "Long-term solution: DNSSEC"),
    "The patches slow the attack down but do not remove the real problem: DNS replies carry no proof. The long-term solution is DNSSEC. Slide sixty-five is only a picture, so let's read it together. "
    "On the left, a resolver asks where bank of america dot com is. It sends queries to the root zone, run by ICANN, to dot com, run by Verisign, and to a fake server. Each real zone has a key icon. "
    "The fake server answers with an address, its own key, and a signature that is garbage. Let's build the idea step by step.",
    chapter="DNSSEC"))
A(S(bullets("Digital signatures in one minute", [
        "A zone has a pair of keys: a private key (secret) and a public key (shared with everyone)",
        "Signing: only the private key can produce a valid signature of a record",
        "Checking: anyone with the public key can verify the signature",
        "Change one bit of the record, or sign with another key, and the check fails"], upto=None),
    "First, a minute on digital signatures, which the slide assumes. Think of a wax seal. A zone has two keys: a private key that only it knows, and a public key that everyone can see. "
    "Only the private key can sign a record. Anyone with the public key can check the signature. If the record is changed even slightly, or signed with a different key, the check fails. "
    "That is standard cryptography background, not from the slides."))
A(S(custom("DNSSEC: the chain of trust", p_dnssec(0)),
    "Now the chain. Every zone has a key, shown by the key icons. The resolver knows the root zone's public key in advance, built into its software. That is the trust anchor, the one thing it believes without proof. "
    "Everything else must be proven from there.", chapter=None))
A(S(custom("DNSSEC: the chain of trust", p_dnssec(1)),
    "Link one. The root zone signs the key of dot com. In the picture, the grey arrow from the root's key to the dot com key means: vouches for. "
    "Since the resolver trusts the root, it can now trust the dot com key."))
A(S(custom("DNSSEC: the chain of trust", p_dnssec(2)),
    "Link two. The dot com zone signs the key of google dot com. Now the resolver can trust google dot com's key, with trust passed down from the root through dot com. That is the chain of trust."))
A(S(custom("DNSSEC: the chain of trust", p_dnssec(3)),
    "Link three. The google dot com zone signs its own records, so the answer for www dot google dot com comes with a signature."))
A(S(custom("DNSSEC: the chain of trust", p_dnssec(4)),
    "The resolver now checks from the bottom up. Is the signature on the record valid for google dot com's key? Is that key vouched for by dot com? Is dot com's key vouched for by the root, whose key I already know? Three yeses, and the answer is accepted."))
A(S(custom("DNSSEC: the forged answer fails", p_dnssec(5)),
    "Now the attacker. His fake server returns an address, his own key, and a signature. In the picture, the arrow from dot com down to the fake server is crossed out by the big X. "
    "Dot com never vouched for his key, and he cannot forge dot com's signature, because he lacks its private key. The chain breaks, and the resolver throws the answer away. "
    "A forged reply, even one that wins the race, is useless. Note what DNSSEC does not do: it does not hide the data, and it does not stop denial of service."))
A(S(custom("DNSSEC state of affairs", p_state),
    "Slide sixty-six: how widely is DNSSEC used? The roots adopted it in two thousand and ten. A two thousand and sixteen study found that ninety percent of top-level domains had registered public keys, and eighty-three percent of recursive resolvers supported DNSSEC. "
    "But only about three quarters of a percent to one percent of second-level domains, like example dot com, had keys. By two thousand and twenty-one, about ninety-one point five percent of top-level domains, and in two thousand and twenty-five, ninety-three percent. "
    "So the top of the tree is signed, but the long tail is not."))
A(S(bullets("Summary of DNS (slide 68)", [
        "DNS is a hierarchical database, distributed across many servers, with caching for speed",
        "But DNS lacks authentication: you cannot tell if a reply is from the right source, or whether that source tells the truth",
        "A malicious source can insert extra (mis)information; a bystander can spoof; playing with cache lifetimes adds power",
        "Short-term patches vs the long-term solution, DNSSEC",
        "Open question on the slide: what does deploying DNSSEC involve?"], upto=None),
    "Slide sixty-eight sums up DNS. It is hierarchical, distributed, and cached. But it lacks authentication: you cannot tell whether a reply comes from the right source, or whether the right source is telling the truth. "
    "A malicious source can insert extra information, a bystander can spoof, and playing with caching lifetimes adds extra power to attacks. We saw short-term patches and the long-term solution, DNSSEC. "
    "The slide ends with a question: what does deploying DNSSEC involve?"))
A(S(bullets("Deploying DNSSEC (standard answer)", [
        "Every zone owner must generate keys and sign all records",
        "The parent zone must publish a fingerprint of the child's key, so every level must cooperate",
        "Keys must be replaced regularly without breaking validation",
        "Resolvers must check signatures; answers get bigger",
        "Many small domains never do it: that explains the 1 percent figure"], upto=None),
    "The slide leaves this question open, so here is the standard answer, flagged as not from the slides. Every zone owner has to generate keys and sign all records. The parent must publish a fingerprint of the child's key, so every level must cooperate. "
    "Keys must be replaced regularly without breaking the chain. Resolvers must verify signatures, and answers get bigger. Most small domain owners never bother, which explains why only about one percent of second-level domains have keys."))
SCENES += pause_question(
    "Which attack does DNSSEC NOT stop?",
    ["A forged reply that wins the race", "Poisoning a resolver's cache", "A denial-of-service flood on a DNS server", "A man in the middle editing an answer"], 2,
    "Signatures prove who wrote an answer and that it was not changed. They do not stop someone from flooding a server.",
    "Check yourself. Which attack does DNSSEC not stop?",
    "The answer is C, the flood. Signatures make forged or edited answers fail verification, but they do not make a server immune to being overloaded.")

# ---- IPv6
A(S(custom("IPv6: why a new IP?", p_addr),
    "Now the second part of the video: IPv6. In lecture four we learned that an IPv4 address has thirty-two bits. That gives two to the power of thirty-two addresses, about four point three billion. "
    "Lecture one mentioned that there were about thirty-four billion connected devices in two thousand and twenty-five. The numbers do not fit. Slide seventy-five gives the initial motivation: the thirty-two-bit address space is soon to be completely allocated. "
    "IPv6 uses one hundred and twenty-eight bits instead, which gives about three point four times ten to the power of thirty-eight addresses. Important for the exam: you may be asked for the main difference between IPv4 and IPv6, and for two reasons to prefer IPv6.",
    chapter="IPv6", exam="IPv6 vs IPv4, why prefer it: 2018 Moed A Q4.3; IPv4 shortage: 2023 Moed B Q4c"))
A(S(bullets("IPv6: additional motivation (slide 75)", [
        "A header format that helps speed up processing and forwarding",
        "Header changes that make quality of service (QoS) easier",
        "A fixed 40-byte header",
        "Plus the big one: far more addresses, so no need to hide many devices behind one address"], upto=None),
    "The slide lists extra motivations. A header format that helps speed up processing and forwarding. Changes that help quality of service, or QoS, which means giving different traffic different treatment. "
    "And a fixed forty-byte header. In my own words: the big win is simply many more addresses. A workaround for the shortage is NAT, which hides many devices behind one public address, but it has drawbacks: outsiders cannot easily reach those devices, and the NAT box becomes a bottleneck."))
A(S(custom("The IPv6 header", p_hdr(0)),
    "Here is the IPv6 header, laid out in rows of thirty-two bits. The fixed part is just eight bytes of fields: the version, a traffic class, a flow label, the payload length, the next header, and the hop limit. Then two big boxes: the source address and the destination address, one hundred and twenty-eight bits each. "
    "Add it up and you get exactly forty bytes, always. The slide only states the forty bytes; the field names are standard facts I add."))
A(S(custom("The IPv6 header vs IPv4", p_hdr(1)),
    "Why does a fixed header help routers? Compared with IPv4, several fields are gone. No header length, since the size is fixed. No header checksum, so a router does not recompute it at every hop. No fragmentation fields, so routers no longer split packets. "
    "Options moved to separate extension headers. The time to live became the hop limit, and the upper layer field is now called next header. A simpler header means faster forwarding, which is exactly what the slide promises.",
    exam="Two advantages of IPv6, and why adoption is hard"))
A(S(custom("Transition from IPv4 to IPv6: the problem", p_trans(0)),
    "Slide seventy-six asks the hard question. Not all routers can be upgraded simultaneously. There are no flag days, where everybody switches on the same morning. "
    "So how will a network operate with mixed IPv4 and IPv6 routers? The slide just says: So? A question mark. The answers I give now are standard ones, not from the slides. Important for the exam: you may be asked why IPv6 adoption is difficult. The answer is exactly this: no flag days, so two versions must coexist.",
    exam="Why IPv6 adoption is difficult"))
A(S(custom("Transition: dual stack", p_trans(1)),
    "Answer one: dual stack. A host or router runs both versions of IP at the same time, and talks to each neighbour in the version it understands. Most computers and phones today do this."))
A(S(custom("Transition: tunneling", p_trans(2)),
    "Answer two: tunneling. When an IPv6 packet must cross IPv4-only routers, the first IPv6 router wraps the entire IPv6 packet inside a normal IPv4 packet. "
    "The IPv4 routers see only an IPv4 packet, and carry it as ordinary payload. The last IPv6 router unwraps it. Remember slide seventeen, where the upper layer field tells IP what is inside? For IPv6 inside IPv4, that value is forty-one."))
A(S(custom("Transition: translation", p_trans(3)),
    "Answer three: translation. A gateway converts packets between the two formats, so an IPv6-only device can reach an IPv4-only server. It works, but it is the least elegant option, because the two versions are not identical."))
A(S(slide_image(L4, 77, "Share of users reaching Google over IPv6: almost nothing before about 2012, then a steady climb.", "IPv6 adoption (slide 77)"),
    "Slide seventy-seven shows the result so far, a chart from Google statistics: the percentage of users that reach Google over IPv6. It was almost zero until around twenty twelve, then rises roughly steadily, to about half by around twenty twenty-five. "
    "I cannot read exact values from the chart, so treat that as approximate. The message: the transition took more than a decade, and it is still not finished. That is also why IPv6 adoption is hard: benefits come only when many others have upgraded."))
A(S(custom("Riddle", p_riddle),
    "The lecture ends with a riddle: why can't the Internet be one big IP network? The slide gives no answer. Think about who owns the different parts of the Internet, and how large one routing table would have to be. We will come back to this when we study routing and BGP."))

# ---- Mix-ups, summary
A(S(bullets("Common mix-ups", [
        "Spoofing = forging a message. Cache poisoning = a forged answer stored in a cache. Poisoning is worse because it repeats for everyone until the TTL ends",
        "The Kaminsky trick is NOT guessing the ID faster. It is random sub-names (no waiting) plus a forged NS record (whole domain)",
        "Port randomization mitigates, it does not solve",
        "DNSSEC signs answers; it does not encrypt them and does not stop floods",
        "IPv6 does not make IPv4 disappear: the two coexist for years (dual stack, tunnels)"], upto=None),
    "Common mix-ups. Spoofing is forging a message; cache poisoning is a forged answer that gets stored, and it is worse because it repeats for everyone until the TTL ends. "
    "The Kaminsky trick is not about guessing the ID faster. It is random sub-names, which remove the waiting, plus a forged name server record, which gives the whole domain. "
    "Port randomization mitigates but does not solve. DNSSEC signs answers, but does not encrypt them or stop floods. And IPv6 does not make IPv4 disappear: the two coexist for years.",
    chapter="Summary"))
A(S(bullets("Summary", [
        "DNS has no authentication: UDP, a 16-bit ID, first answer wins",
        "Attacks: DoS (flood), spoofing and man in the middle, cache poisoning",
        "Kaminsky: random sub-names give unlimited races; a forged NS record steals the whole domain; no TTL wait",
        "Defences: port randomization (mitigates), DNSSEC chain of trust (long-term)",
        "IPv6: 128-bit addresses, fixed 40-byte header; the transition uses dual stack, tunnels and translation"]),
    "Let's summarize. DNS has no authentication: it uses UDP, a sixteen-bit ID, and the first answer wins. "
    "The attacks are denial of service, spoofing and the man in the middle, and cache poisoning. The Kaminsky attack uses random sub-names for unlimited races and a forged name server record to steal a whole domain, with no TTL wait. "
    "Defenses: port randomization, which mitigates, and DNSSEC with its chain of trust, which is the long-term fix. And IPv6 gives one hundred and twenty-eight-bit addresses and a fixed forty-byte header, with a slow transition through dual stack, tunnels and translation."))
A(S(bullets("Answer from memory before video 11", [
        "1. List the stages of the Kaminsky attack in order. Why does a random sub-name help the attacker?",
        "2. What does a DNSSEC chain of trust consist of, and why can a forged answer not pass it?",
        "3. Give two advantages of IPv6 over IPv4 and one reason adoption is slow.",
        "Then try the questions under this video on the course website."]),
    "Before video eleven, answer these from memory. One: list the stages of the Kaminsky attack, and explain why a random sub-name helps the attacker. "
    "Two: what is a DNSSEC chain of trust, and why can a forged answer not pass it? Three: give two advantages of IPv6 and one reason adoption is slow. "
    "Next time is a special video: the exam workshop. We solve Question one of a real exam, step by step, using everything from videos six to nine. See you there."))

QUESTIONS = [
    {"q": "Why can a DNS reply be forged so easily?",
     "options": ["DNS uses TCP, which can be hijacked", "DNS uses UDP with no handshake, and a reply is accepted if its 16-bit ID matches the query", "DNS servers have no passwords", "DNS messages are encrypted with a weak key"],
     "answer": 1, "explain": "A sender can write any source address in a UDP packet, and the resolver only checks that the reply matches its question and ID. There is no signature."},
    {"q": "An attacker forges a DNS answer and it is the first to arrive. What happens to the real answer that arrives a moment later?",
     "options": ["It overwrites the forged one", "Both are stored", "It is silently dropped", "The resolver asks again"],
     "answer": 2, "explain": "Slide 50: the first response wins and the second one is silently dropped on the floor."},
    {"q": "What makes cache poisoning worse than spoofing a single user?",
     "options": ["It needs no forged packet", "The poisoned answer is served to every client of the resolver until the TTL expires", "It breaks the root servers", "It works only on HTTPS sites"],
     "answer": 1, "explain": "The resolver's cache is shared, so one successful forgery is repeated for all its users (whole ISPs can be affected)."},
    {"q": "A blind attacker wants his forged reply to be accepted. Which is the only thing protecting a query in old DNS software?",
     "options": ["A 16-bit random transaction ID", "A password", "The source MAC address", "The TTL"],
     "answer": 0, "explain": "The ID is a 16-bit number copied from the query into the reply. The attacker has to guess it (about 1 in 65,536 per blind guess)."},
    {"q": "The attacker lost a race for www.google.com (TTL 1 hour). Why was the pre-2008 attack slow?",
     "options": ["The honest answer is cached, so he cannot start a new race for that name until the TTL expires", "He has no bandwidth", "UDP is slow", "DNS servers reject him"],
     "answer": 0, "explain": "Cached entries are answered without asking the server, so no race happens until the TTL runs out. Kaminsky removed the waiting.", "exam": True},
    {"q": "What is the key trick in the Kaminsky attack?",
     "options": ["Guessing IDs faster", "Querying random sub-names so each query is a new race, and forging an NS record for the whole domain", "Flooding the root", "Stealing the private key"],
     "answer": 1, "explain": "Random sub-names (1.google.com, 2.google.com, ...) are never cached, so there is no TTL wait. The forged NS record puts the attacker in charge of the entire domain. (Like 2020 Moed B, Q4.1.)", "exam": True},
    {"q": "Why does the forged Kaminsky response use the name www.badguy.google.com as the name server?",
     "options": ["Because a record for www.google.com is probably already cached, so a fake A record for it would be ignored", "Because it is shorter", "Because root servers require it", "Because the TTL is longer"],
     "answer": 0, "explain": "Slides 62-63: the good address of www.google.com is probably already in the cache. A fresh name under google.com gets stored and becomes the NS for the domain."},
    {"q": "Randomizing the UDP source port of DNS queries is described on the slides as:",
     "options": ["A complete solution", "A mitigation: the attacker must also guess the port, but the attack is still possible", "Useless", "A replacement for DNSSEC"],
     "answer": 1, "explain": "Slide 64: it mitigates but does not solve. The attacker has to guess ID and port. (A graded exam sheet lost a point for forgetting the port in a similar attack.)", "exam": True},
    {"q": "In DNSSEC, why can a fake server not give a valid answer for google.com?",
     "options": ["It has no IP address", "It cannot produce a signature that chains from its key up to the root key it cannot forge", "UDP blocks it", "The resolver ignores every unknown server"],
     "answer": 1, "explain": "The resolver knows the root key. Root vouches for .com, .com vouches for google.com, and google.com signs its records. The attacker lacks the private keys, so the chain breaks."},
    {"q": "Which of these is an IPv6 advantage listed or implied on the slides?",
     "options": ["A 40-byte fixed header and a 128-bit address space", "It encrypts all traffic", "It makes routing tables empty", "It removes the need for DNS"],
     "answer": 0, "explain": "Slide 75: 32-bit space running out, header helps speed processing and forwarding, helps QoS, fixed 40 bytes. (Like 2018 Moed A Q4.3; 2023 Moed B Q4c asks for two fixes of the IPv4 shortage and why each is not complete.)", "exam": True},
    {"q": "Describe all stages of the Kaminsky attack and say what it achieves.",
     "open": True,
     "explain": "Purpose: poison a resolver's cache so that the attacker controls a whole domain (e.g. google.com), without waiting for TTLs. Stages: (1) ask the resolver for a random uncached sub-name like 1.google.com; (2) resolver queries the real name server (race starts); (3) attacker floods forged replies with guessed IDs (and ports); (4) the forged reply contains answer plus authority 'google.com NS www.badguy.google.com' and additional 'www.badguy.google.com A 6.6.6.6'; (5) if it wins, the resolver caches the NS (attacker may set a huge TTL); if it loses, immediately try 2.google.com, so there is no wait; (6) afterwards all names under google.com are resolved by the attacker's server. Defence: port randomization (mitigation), DNSSEC (long-term). (Like 2020 Moed B, Q4.1.)", "exam": True},
    {"q": "Explain how DNSSEC's chain of trust stops a forged answer, and give two reasons IPv6 is preferable to IPv4 plus one reason adoption is difficult.",
     "open": True,
     "explain": "DNSSEC: the resolver trusts the root key; root signs/vouches for .com's key, .com for the domain's key, and the domain signs its records. A forged answer lacks a valid signature chained to the root, so it is rejected. IPv6: 128-bit addresses fix exhaustion; fixed 40-byte simpler header (no checksum, no fragmentation in routers) speeds forwarding and helps QoS. Adoption is hard because not all routers and hosts can upgrade at once (no flag days), so IPv4 and IPv6 must coexist (dual stack, tunnels, translation), and benefits come only when many others have upgraded. (Like 2018 Moed A Q4.3.)", "exam": True},
]

EXAM_FOCUS = [
    "Kaminsky attack: purpose and every stage (random sub-name, race, forged NS record, no TTL wait, whole domain).",
    "DNS spoofing and cache poisoning: what the attacker must guess (ID and port), why one forgery hits every user of a resolver.",
    "DNSSEC in two sentences: chain of trust from the root key, signatures that a forger cannot produce.",
    "IPv6 vs IPv4: 128-bit addresses, fixed 40-byte header, and why adoption is slow (no flag days, coexistence).",
]

EXAM_PRACTICE = [
    "2020 Moed B, Question 4, part 1: explain the purpose of the Kaminsky attack and all its stages (exam/67594_2020_1_2_1.pdf; no official solution in the folder).",
    "2023 Moed B, Question 4(a): a student reaches the real bank site via the university network but a fake site from home; explain what could cause it and how the fake site's owners did it (DNS cache poisoning) (exam/67594_2023_1_2_1.pdf; official solution: exam/exam - solved/Exam 2023B - solution (1).pdf).",
    "2023 Moed B, Question 4(c) (the third lettered part, Hebrew gimel): two mechanisms that cope with the IPv4 address shortage (e.g. NAT, IPv6) and why each does not solve it completely (same files as above).",
    "2018 Moed A, Question 4, part 3: main difference between IPv4 and IPv6, two reasons IPv6 is preferable, why adoption is difficult (exam/67594_2018_1_1_1.pdf).",
    "2025 Moed B, Question 4, part 1: DNS TTL and stale cached records (exam/67594_2025_1_2_1.pdf; official solution: exam/exam - solved/moed-b-sol.pdf).",
]

CHEATSHEET = [
    "Plain DNS: UDP, 16-bit transaction ID, first matching reply wins, no authentication.",
    "DoS: flood a server. Root floods barely noticed (cached everywhere); local resolver or authoritative server floods hurt more.",
    "Spoofing = forged message. Man in the middle can edit both directions. Cache poisoning = forged answer stored in the cache, served to everyone until TTL expires.",
    "Blind forgery succeeds with probability 1 in 65,536 per guess; many queries and replies raise it (birthday paradox).",
    "Pre-2008 problem: a lost race caches the honest answer, so the attacker waits for the TTL.",
    "Kaminsky: ask 1.google.com, 2.google.com ... (new race each time, no wait); forged reply adds 'google.com NS www.badguy.google.com' and 'www.badguy.google.com A 6.6.6.6'; whole domain poisoned.",
    "Port randomization: attacker must guess ID and port. Mitigates, does not solve.",
    "DNSSEC: root key trusted; each zone vouches for its child's key and signs its records; forged answers fail verification. Signs, does not encrypt, does not stop DoS.",
    "DNSSEC adoption: roots 2010; about 91 to 93 percent of TLDs, but only about 1 percent of second-level domains (2016).",
    "IPv6: 128-bit addresses, fixed 40-byte header; no flag days, so transition by dual stack, tunneling (upper layer 41), translation (standard, not on slides).",
]
