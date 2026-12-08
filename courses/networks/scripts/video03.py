from engine import *

L2 = "lectures/2 layers+broadcast.pptx.pdf"

VIDEO = {
    "id": "v03-layers-and-protocols",
    "number": 3,
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Layers and protocols",
    "subtitle": "How the Internet is split into five layers, what a protocol is, and how data gets wrapped in headers on its way down the stack",
    "source": "Lecture 2, slides 2-33",
    "recitation": None,
}

DARKBOX = (22, 30, 46)
LAYERS = ["Application", "Transport", "Network", "Link", "Physical"]
LCOL = [PALE_OR, PALE_OR, PALE_TE, PALE_PU, CARD]
LOUT = [ORANGE, ORANGE, TEAL, PURPLE, GREY]

# ---------------- helpers ----------------
def mono(d, xy, t, size=30, fill=INK):
    d.text(xy, t, font=font(size, mono=True), fill=fill)

def stack(d, cx, top, w=340, h=96, gap=14, layers=range(5), dim=(), label=None, hl=None):
    """Draw layer boxes of one machine. Row index follows LAYERS."""
    for i in layers:
        y = top + i * (h + gap)
        on = i not in dim
        fill = LCOL[i] if on else DARKBOX
        out = (LOUT[i] if on else (51, 65, 85))
        if hl is not None and i == hl:
            out = INK
        box(d, (cx - w / 2, y, cx + w / 2, y + h), LAYERS[i], fill=fill, outline=out, size=34, color=(INK if on else DIM), bold=on,
            width=(6 if hl == i else 3))
    if label:
        center_text(d, cx, top - 36, label, 36, INK, True)

def row_y(top, i, h=96, gap=14):
    return top + i * (h + gap) + h / 2

# ---------------- diagrams ----------------
def p_modules(step):
    def p(d, im):
        # modules with interfaces
        mods = [("Application", PALE_OR, ORANGE), ("Library", PALE_TE, TEAL), ("Compiler / OS", PALE_PU, PURPLE), ("CPU hardware", CARD, GREY)]
        for i, (n, f, c) in enumerate(mods):
            y = 220 + i * 150
            box(d, (300, y, 860, y + 100), n, fill=f, outline=c, size=38, bold=True)
            if i < 3:
                d.line([(580, y + 100), (580, y + 150)], fill=INK, width=4)
                center_text(d, 760, y + 125, "interface", 26, GREY)
        if step >= 1:
            box(d, (980, 220, 1820, 420), "", fill=PALE_TE, outline=TEAL, width=3)
            d.text((1010, 232), "Well-defined interfaces", font=font(40, True), fill=TEAL)
            text_block(d, (1010, 292), "HIDE the implementation: you can change it freely and the change stays local.", 34, INK, maxw=780)
        if step >= 2:
            box(d, (980, 450, 1820, 640), "", fill=PALE_PU, outline=PURPLE, width=3)
            d.text((1010, 462), "Add new modules", font=font(40, True), fill=PURPLE)
            text_block(d, (1010, 522), "Extend functionality by plugging in a new module. This allows evolution and innovation.", 34, INK, maxw=780)
        if step >= 3:
            box(d, (980, 670, 1820, 880), "", fill=PALE_RE, outline=RED, width=3)
            d.text((1010, 682), "The catch", font=font(40, True), fill=RED)
            text_block(d, (1010, 742), "Hiding information can impair performance. Trade-off: ease of implementation vs speed.", 34, INK, maxw=780)
    return p

def p_net_modularity(d, im):
    text_block(d, (100, 170), "In a network the pieces are spread over many machines: hosts AND routers. So three design questions:", 40, INK, True, maxw=1700)
    items = [("1. How to break the system into modules?", "Layering", CYAN), ("2. Where is each module implemented?", "Hosts vs network (the end-to-end idea)", ORANGE),
             ("3. Where is the state stored?", "Fate-sharing", PINK)]
    y = 360
    for q, a, c in items:
        box(d, (100, y, 1100, y + 130), q, fill=CARD, outline=c, size=40, bold=True)
        arrow(d, (1120, y + 65), (1300, y + 65), c, 6)
        box(d, (1320, y, 1820, y + 130), a, fill=DARKBOX, outline=c, size=34)
        y += 170
    text_block(d, (100, 890), "Today: layering. The other two come later, when they are needed.", 36, GREY, maxw=1700)

def p_tasks(step):
    tasks = ["Electrons on a wire", "Bits on a wire", "Packets on a wire", "Deliver packets across the local network (LAN), using local addresses",
             "Deliver packets across many LANs, using global addresses", "Make sure the packets get there (handle loss)", "Do something with the data"]
    layer_of = [4, 4, 3, 3, 2, 1, 0]
    def p(d, im):
        text_block(d, (100, 150), "Tasks of a network, from the bottom up:", 38, GREY)
        y = 220
        for i, t in enumerate(tasks):
            shown = i < step
            col = (INK if shown else DIM)
            box(d, (100, y, 1100, y + 96), t, fill=(CARD if shown else DARKBOX), outline=((51, 65, 85) if not shown else LOUT[layer_of[i]]), size=32, color=col)
            y += 108
        if step >= 7:
            # right: layers
            pass
    return p

def p_task_layers(d, im):
    # tasks on the left, layers on the right
    rows = [("Do something with the data", 0), ("Make sure the packets get there", 1), ("Deliver across many LANs (global addresses)", 2),
            ("Deliver across the local network (local addresses)", 3), ("Bits on a wire", 4)]
    y = 200
    for t, li in rows:
        box(d, (100, y, 1020, y + 120), t, fill=CARD, outline=(51, 65, 85), size=34)
        arrow(d, (1040, y + 60), (1200, y + 60), LOUT[li], 6)
        box(d, (1220, y, 1820, y + 120), LAYERS[li] + " layer", fill=LCOL[li], outline=LOUT[li], size=38, bold=True)
        y += 140
    text_block(d, (100, 910), "Electrons on a wire and packets on a wire are covered by the neighbouring layers.", 32, GREY, maxw=1700)

def p_letter(step):
    def p(d, im):
        # left: sender side, right: receiver side
        roles = [("CEO", "Letter", "semantic content", CYAN), ("Aide", "Envelope", "identity: CEO B's name", ORANGE), ("FedEx", "FedEx envelope", "location: street address", PINK)]
        for side, cx in [("A", 360), ("B", 1560)]:
            center_text(d, cx, 175, "Company " + side, 38, INK, True)
            for i, (r, obj, what, c) in enumerate(roles):
                y = 230 + i * 170
                on = (i < step) or step >= 4
                box(d, (cx - 190, y, cx + 190, y + 130), "", fill=(CARD if on else DARKBOX), outline=(c if on else (51, 65, 85)), width=4)
                d.text((cx - 170, y + 10), r, font=font(40, True), fill=(c if on else DIM))
                d.text((cx - 170, y + 62), obj, font=font(30), fill=(INK if on else DIM))
        # arrows down on the left, up on the right
        if step >= 4:
            for cx, dirn in [(360, 1), (1560, -1)]:
                arrow(d, (cx - 230, 270 if dirn == 1 else 560), (cx - 230, 560 if dirn == 1 else 270), RED, 5)
            arrow(d, (550, 580), (1370, 580), RED, 7, label="FedEx truck", label_size=32)
        if step >= 1:
            labels = {1: "The CEO writes a letter and hands it to the aide.", 2: "The aide puts it in an envelope with CEO B's name.",
                      3: "FedEx puts that in a bigger envelope with the street address and drives it away.", 4: "At the other end everything is unwrapped in reverse."}
            text_block(d, (100, 800), labels[min(step, 4)], 38, INK, maxw=1700)
        if step >= 5:
            box(d, (100, 900, 1820, 990), "Peers (CEO to CEO, aide to aide, FedEx to FedEx) understand each other. Nobody else does.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_five_layers(step):
    # step controls how many layers shown (bottom up) 0..5
    info = [("Application", "do something useful with the data", "HTTP, SMTP, DNS"), ("Transport", "ensure packets get there", "TCP, UDP"),
            ("Network", "deliver across many LANs, global addresses", "IP"), ("Link", "deliver across the local network, local addresses", "Ethernet, WiFi"),
            ("Physical", "bits on the wire", "copper, fiber, radio")]
    def p(d, im):
        for i, (n, what, ex) in enumerate(info):
            shown = i >= 5 - step
            y = 200 + i * 150
            box(d, (120, y, 1100, y + 130), "", fill=(LCOL[i] if shown else DARKBOX), outline=(LOUT[i] if shown else (51, 65, 85)), width=4)
            d.text((150, y + 10), f"{5 - i}. {n}", font=font(44, True), fill=(LOUT[i] if shown else DIM))
            d.text((150, y + 72), what, font=font(32), fill=(INK if shown else DIM))
            if shown:
                d.text((1140, y + 45), ex, font=font(36, True), fill=GREY)
    return p

def p_three_stacks(step):
    # step 0: stacks; 1: logical; 2: physical path
    def p(d, im):
        A, R, B = 330, 960, 1590
        top = 230
        stack(d, A, top, label="Host A")
        stack(d, B, top, label="Host B")
        stack(d, R, top, layers=(2, 3, 4), label="Router")
        if step == 0:
            text_block(d, (100, 910), "The top two layers (application, transport) exist only at hosts. A router only has the bottom three.", 34, INK, maxw=1700)
        if step == 1:
            # logical peer arrows
            for i in (0, 1):
                y = row_y(top, i)
                arrow(d, (A + 175, y), (B - 175, y), TEAL, 5, 20, both=True)
            for i in (2, 3, 4):
                y = row_y(top, i)
                arrow(d, (A + 175, y), (R - 175, y), TEAL, 5, 20, both=True)
                arrow(d, (R + 175, y), (B - 175, y), TEAL, 5, 20, both=True)
            text_block(d, (100, 910), "Logical communication: each layer talks to its peer, as if there were a direct line. Application to application, transport to transport, and network, link, physical hop by hop.", 32, INK, maxw=1700)
        if step == 2:
            col = CYAN
            ya = row_y(top, 0) - 30
            yb = top + 4 * 110 + 96 + 9
            yn = row_y(top, 2) - 34
            d.line([(A - 120, ya), (A - 120, yb), (R - 120, yb), (R - 120, yn), (R + 120, yn), (R + 120, yb), (B - 120, yb), (B - 120, ya)], fill=col, width=10)
            text_block(d, (100, 910), "Physical communication: data goes DOWN the stack at A, along the physical link to the router, UP to the network layer, DOWN again, across to B, and UP to the application.", 32, INK, maxw=1700)
    return p

def p_protocol_def(d, im):
    box(d, (100, 190, 1820, 330), "A protocol is an agreement on how to communicate: to exchange data and to coordinate the sharing of resources.", fill=PALE_PU, outline=PURPLE, size=40, bold=True)
    box(d, (100, 380, 900, 640), "", fill=CARD, outline=CYAN, width=4)
    d.text((140, 395), "Syntax", font=font(48, True), fill=CYAN)
    text_block(d, (140, 465), "How the protocol is structured: the format, and the order in which messages are sent and received.", 36, INK, maxw=720)
    box(d, (1020, 380, 1820, 640), "", fill=CARD, outline=ORANGE, width=4)
    d.text((1060, 395), "Semantics", font=font(48, True), fill=ORANGE)
    text_block(d, (1060, 465), "What the bits mean: how to respond to the various messages and events.", 36, INK, maxw=720)
    text_block(d, (100, 700), "Everyday example: answering the phone.", 40, INK, True)
    text_block(d, (100, 770), "Syntax: you say \"hello\" first, then the caller says who they are.\nSemantics: \"hello\" means \"I am ready, you may talk\".", 38, INK, maxw=1700)

def p_life_protocols(d, im):
    items = [("Asking a question in class", "raise your hand, wait to be called on"), ("Turn-taking in conversation", "a pause signals that the next person may answer"),
             ("Boarding an airplane", "different countries use different protocols!"), ("Answering the phone", "\"hello\" is the signal for the other side to speak")]
    y = 200
    for t, b in items:
        box(d, (100, y, 1820, y + 150), "", fill=CARD, outline=PURPLE, width=3)
        d.text((140, y + 15), t, font=font(44, True), fill=PURPLE)
        d.text((140, y + 80), b, font=font(36), fill=INK)
        y += 175

def p_http(step):
    def p(d, im):
        box(d, (100, 180, 940, 780), "", fill=DARKBOX, outline=CYAN, width=3)
        d.text((130, 190), "REQUEST (client to server)", font=font(32, True), fill=CYAN)
        req = ["GET /courses/archive/spring06/", "    cos461/ HTTP/1.1", "Host: www.cs.princeton.edu", "User-Agent: Mozilla/4.03", "", "(blank line = end of request)"]
        for i, l in enumerate(req):
            mono(d, (130, 250 + i * 48), l, 28, (GREY if "blank" in l else INK))
        box(d, (980, 180, 1820, 780), "", fill=DARKBOX, outline=ORANGE, width=3)
        d.text((1010, 190), "RESPONSE (server to client)", font=font(32, True), fill=ORANGE)
        resp = ["HTTP/1.1 200 OK", "Date: Mon, 6 Feb 2006 13:09:03 GMT", "Server: Netscape-Enterprise/3.5.1", "Last-Modified: Mon, 6 Feb 2006 11:12:23 GMT", "Content-Length: 21", "", "Site under construction"]
        for i, l in enumerate(resp):
            mono(d, (1010, 250 + i * 48), l, 26, (GREEN if i == 6 else INK))
        if step >= 1:
            text_block(d, (100, 810), "Syntax: a fixed structure of text lines, ending with a blank line. Semantics: GET means \"send me this page\"; 200 OK means \"success, here it is\". The last line is the body.", 34, INK, maxw=1700)
    return p

def p_ip_header(step):
    fields = [[("Version 4b", 4), ("Header len 4b", 4), ("Type of service (TOS) 8b", 8), ("Total length (bytes) 16b", 16)],
              [("Identification 16b", 16), ("Flags 3b", 3), ("Fragment offset 13b", 13)],
              [("Time to live (TTL) 8b", 8), ("Protocol 8b", 8), ("Header checksum 16b", 16)],
              [("Source IP address 32b", 32)], [("Destination IP address 32b", 32)]]
    def p(d, im):
        x0, y0, bw, rh = 120, 220, 47, 80
        for k in range(0, 33, 8):
            d.text((x0 + k * bw - 8, y0 - 44), str(k), font=font(24), fill=GREY)
        d.text((x0 + 16 * bw - 70, y0 - 78), "32 bits per row", font=font(26), fill=GREY)
        hl = {"Total length (bytes) 16b", "Protocol 8b", "Source IP address 32b", "Destination IP address 32b"}
        for r, row in enumerate(fields):
            x = x0
            for name, w in row:
                on = (step >= 1 and name in hl)
                box(d, (x, y0 + r * rh, x + w * bw, y0 + r * rh + rh - 4), name, fill=(PALE_PU if on else CARD), outline=(PURPLE if on else (71, 85, 105)), size=22 if w < 8 else 26, color=INK, radius=6, width=2)
                x += w * bw
        yy = y0 + 5 * rh
        box(d, (x0, yy, x0 + 32 * bw, yy + 60), "Options (if any)", fill=DARKBOX, outline=DIM, size=28, color=GREY, radius=6)
        box(d, (x0, yy + 64, x0 + 32 * bw, yy + 200), "Payload (the data: for example a TCP segment)", fill=PALE_TE, outline=TEAL, size=34, radius=6)
        d.line([(x0 + 32 * bw + 30, y0), (x0 + 32 * bw + 30, y0 + 5 * rh - 4)], fill=ORANGE, width=5)
        d.text((x0 + 32 * bw + 50, y0 + 150), "20-byte\nheader", font=font(40, True), fill=ORANGE)
    return p

def p_ip_notes(d, im):
    text_block(d, (100, 180), "Reading the IP header: syntax and semantics again", 44, PURPLE, True)
    items = [("Syntax", "Fixed layout: every field has a known size and position. 5 rows of 32 bits = 20 bytes, then optional extras, then the payload."),
             ("Semantics", "Source and destination IP address say who sent it and where it must go. Total length says how big the packet is. Protocol says what is inside (for example TCP or UDP). TTL limits how long a packet may wander.")]
    y = 270
    for t, b in items:
        box(d, (100, y, 1820, y + 270), "", fill=CARD, outline=PURPLE, width=3)
        d.text((140, y + 15), t, font=font(44, True), fill=CYAN)
        text_block(d, (140, y + 85), b, 36, INK, maxw=1620)
        y += 300
    text_block(d, (100, 880, ), "You do not need to memorize the whole header. Know the idea, and the four highlighted fields.", 36, ORANGE, maxw=1700)

def p_standards(d, im):
    box(d, (100, 190, 1820, 380), "", fill=PALE_PU, outline=PURPLE, width=4)
    d.text((140, 205), "Everyone must follow the same protocol", font=font(44, True), fill=PURPLE)
    text_block(d, (140, 275), "Tiny changes can make a big difference, or stop it working altogether. That is why we have standards. There can still be many implementations of one protocol.", 36, INK, maxw=1620)
    box(d, (100, 430, 900, 780), "", fill=CARD, outline=CYAN, width=3)
    d.text((140, 445), "IETF", font=font(48, True), fill=CYAN)
    text_block(d, (140, 515), "Internet Engineering Task Force. Working groups, each focused on one specific issue. www.ietf.org", 34, INK, maxw=720)
    box(d, (1020, 430, 1820, 780), "", fill=CARD, outline=ORANGE, width=3)
    d.text((1060, 445), "RFC", font=font(48, True), fill=ORANGE)
    text_block(d, (1060, 515), "\"Request For Comments\": the documents the IETF produces. They are archived at www.rfc-editor.org", 34, INK, maxw=720)
    text_block(d, (100, 830), "Whenever you wonder exactly how a protocol works, the RFC is the official answer.", 38, GREEN, True, maxw=1700)

def p_ip_suite(step):
    def p(d, im):
        # Host - Router - Router - Host
        xs = [200, 700, 1220, 1720]
        names = ["Host", "Router", "Router", "Host"]
        stk = [["HTTP", "TCP", "IP", "Ethernet"], None, None, ["HTTP", "TCP", "IP", "Ethernet"]]
        cols = [RED, ORANGE, ORANGE, TEAL]
        top = 250
        colr = [(73, 40, 52), (58, 42, 30), (58, 42, 30), (22, 56, 62)]
        for k, x in enumerate(xs):
            center_text(d, x, 190, names[k], 36, INK, True)
            if k in (0, 3):
                for i, n in enumerate(["HTTP", "TCP", "IP", "Ethernet"]):
                    c = [RED, ORANGE, PURPLE, GREEN][i]
                    box(d, (x - 130, top + i * 115, x + 130, top + i * 115 + 95), n, fill=CARD, outline=c, size=34, bold=True)
            else:
                box(d, (x - 160, top + 230, x + 160, top + 325), "IP", fill=CARD, outline=PURPLE, size=34, bold=True)
                ifs = ["Ethernet", "SONET"] if k == 1 else ["SONET", "Ethernet"]
                for j, n in enumerate(ifs):
                    box(d, (x - 160 + j * 165, top + 345, x - 160 + j * 165 + 155, top + 440), n, fill=CARD, outline=GREEN, size=26, bold=True)
        if step >= 1:
            # links
            for a, b in [(0, 1), (1, 2), (2, 3)]:
                d.line([(xs[a], 730), (xs[b], 730)], fill=(100, 116, 139), width=6)
            d.line([(xs[0], 695), (xs[0], 730)], fill=(100, 116, 139), width=6); d.line([(xs[3], 695), (xs[3], 730)], fill=(100, 116, 139), width=6)
        if step >= 2:
            arrow(d, (xs[0] + 140, top + 47), (xs[3] - 140, top + 47), RED, 4, 16, both=True)
            d.text((960, top + 5), "HTTP message", font=font(30, True), fill=RED)
            arrow(d, (xs[0] + 140, top + 162), (xs[3] - 140, top + 162), ORANGE, 4, 16, both=True)
            d.text((960, top + 120), "TCP segment", font=font(30, True), fill=ORANGE)
        if step >= 3:
            for a, b in [(0, 1), (1, 2), (2, 3)]:
                y = top + 277
                arrow(d, (xs[a] + 135, y), (xs[b] - 165, y), PURPLE, 4, 16, both=True)
            d.text((350, top + 300), "IP packet", font=font(28, True), fill=PURPLE); d.text((880, top + 300), "IP packet", font=font(28, True), fill=PURPLE); d.text((1400, top + 300), "IP packet", font=font(28, True), fill=PURPLE)
        msgs = {0: "A host runs all the layers. A router runs only the bottom ones.", 1: "Different links can use different technologies: Ethernet here, SONET there.",
                2: "HTTP and TCP exist only at the end hosts. The HTTP message and TCP segment travel end to end.",
                3: "IP appears at every hop: an IP packet is passed host to router, router to router, router to host."}
        text_block(d, (100, 800), msgs[step], 36, INK, maxw=1700)
    return p

def p_encap(step):
    # step 0: app data; 1 + TCP; 2 + IP; 3 + Ethernet; 4 bytes
    def p(d, im):
        x0, y0, h = 160, 260, 130
        parts = [("Ethernet\nheader", 280, GREEN, "14 B"), ("IP header", 340, PURPLE, "20 B"), ("TCP\nheader", 340, ORANGE, "20 B"), ("Application data (HTTP: GET index.html)", 520, CYAN, "")]
        names = ["Link layer (adds src/dst MAC)", "Network layer (adds src/dst IP)", "Transport layer (adds ports / connection ID)", "Application layer: the message"]
        # build from inside out
        start = 3 - min(step, 3)
        x = x0
        d.text((x0, 170), "What goes onto the wire:", font=font(34, True), fill=GREY)
        for i in range(start, 4):
            n, w, c, b = parts[i]
            box(d, (x, y0, x + w, y0 + h), n, fill=CARD, outline=c, size=30 if i < 3 else 32, bold=True, width=4)
            if b and step >= 4:
                center_text(d, x + w / 2, y0 + h + 30, b, 32, c, True)
            x += w
        total_w = x - x0
        # layer labels
        yy = 480
        for k in range(min(step, 3) + 1):
            i = 3 - k
            n, w, c, b = parts[i]
            d.text((x0, yy), names[i], font=font(34, k == min(step, 3)), fill=(c if k == min(step, 3) else GREY))
            yy += 56
        if step >= 4:
            box(d, (x0, 780, 1820, 960), "", fill=PALE_RE, outline=RED, width=4)
            d.text((x0 + 30, 795), "Common case: 20 (TCP) + 20 (IP) + 14 (Ethernet) = 54 bytes of overhead per packet", font=font(36, True), fill=RED)
            text_block(d, (x0 + 30, 860), "Small request of 100 bytes: 154 bytes sent, 35 % overhead. Full data of 1,000 bytes: 1,054 bytes, about 5 % overhead.", 32, INK, maxw=1560)
    return p

def p_encap_updown(step):
    def p(d, im):
        A, B = 380, 1540
        center_text(d, A, 175, "Sender (User A)", 36, INK, True); center_text(d, B, 175, "Receiver (User B)", 36, INK, True)
        names = [("Application", CYAN), ("Transport", ORANGE), ("Network", PURPLE), ("Link", GREEN)]
        widths = [220, 290, 360, 430]
        for i, (n, c) in enumerate(names):
            y = 230 + i * 130
            box(d, (A - 160, y, A + 160, y + 100), n, fill=CARD, outline=c, size=34, bold=True)
            box(d, (B - 160, y, B + 160, y + 100), n, fill=CARD, outline=c, size=34, bold=True)
            # message growing in middle
            if (step == 0 and i == 0) or (step >= 1 and i <= step - 0 and True):
                pass
        # messages shown in the middle as stacked bars with growing headers
        labels = ["Appl: Get index.html", "Transport: + connection ID", "Net: + source/dest IP", "Link: + source/dest MAC"]
        for i in range(4):
            y = 245 + i * 130
            if i <= step:
                x = 960 - widths[i] / 2 - 20
                # headers
                hx = x
                heads = [(GREEN, 70 if i >= 3 else 0), (PURPLE, 70 if i >= 2 else 0), (ORANGE, 70 if i >= 1 else 0)]
                for col, w in heads:
                    if w:
                        d.rectangle([hx, y, hx + w, y + 70], fill=col)
                        hx += w
                d.rectangle([hx, y, hx + 170, y + 70], fill=CYAN)
                d.text((hx + 8, y + 18), "data", font=font(28, True), fill=BG)
                d.text((560, y + 80), labels[i], font=font(26), fill=GREY)
        if step >= 3:
            arrow(d, (A, 700), (A, 790), RED, 6); arrow(d, (A + 20, 810), (B - 20, 810), RED, 6); arrow(d, (B, 790), (B, 700), RED, 6)
            d.text((A - 330, 735), "down: wrap", font=font(30, True), fill=RED); d.text((B + 60, 735), "up: unwrap", font=font(30, True), fill=RED)
            text_block(d, (100, 880), "Each layer adds its own header on the way down (headers are added in front), and the matching layer at the receiver removes it on the way up.", 34, INK, maxw=1700)
    return p

def p_sip(d, im):
    box(d, (100, 190, 600, 330), "SERVICE", fill=PALE_PU, outline=PURPLE, size=44, color=PURPLE, bold=True)
    text_block(d, (640, 200), "What the layer does.", 42, INK)
    text_block(d, (640, 260), "(What it offers to the layer above.)", 32, GREY)
    box(d, (100, 380, 600, 520), "INTERFACE", fill=PALE_TE, outline=TEAL, size=44, color=TEAL, bold=True)
    text_block(d, (640, 390), "How to ask for the service: the way the layer above uses it.", 42, INK, maxw=1150)
    box(d, (100, 570, 600, 710), "PROTOCOL", fill=PALE_OR, outline=ORANGE, size=44, color=ORANGE, bold=True)
    text_block(d, (640, 575), "How PEERS talk to each other: the rules and formats between machines. It does NOT say how a single machine implements the layer.", 40, INK, maxw=1150)
    box(d, (100, 770, 1820, 960), "", fill=CARD, outline=GREY, width=3)
    text_block(d, (140, 790), "A layer may have many implementations, as long as they follow the same protocol and interface. That is what allows innovation. Analogy: any driver (interface) can use any car (implementation), while all cars obey the same traffic rules (protocol).", 34, INK, maxw=1620)

def p_layer_card(idx, svc, interface, proto, ex, note=None, col=None):
    def p(d, im):
        c = LOUT[idx]
        box(d, (100, 180, 1820, 300), f"Layer {5 - idx}: {LAYERS[idx]}", fill=LCOL[idx], outline=c, size=56, color=INK, bold=True)
        rows = [("Service", svc), ("Interface", interface), ("Protocols responsible for", proto), ("Examples", ex)]
        y = 340
        for t, b in rows:
            d.text((120, y), t, font=font(36, True), fill=c)
            y = text_block(d, (120, y + 48), b, 34, INK, maxw=1650) + 22
        if note:
            box(d, (100, 900, 1820, 990), note, fill=PALE_RE if "NOT" in note.upper() else PALE_OR, outline=(RED if "NOT" in note.upper() else ORANGE), size=36, bold=True)
    return p

def p_waist(d, im):
    # left: protocol graph, right: hourglass
    top = ["SMTP", "HTTP", "DNS", "NTP"]
    xs = [180, 340, 500, 660]
    for x, n in zip(xs, top):
        box(d, (x - 70, 200, x + 70, 270), n, fill=PALE_OR, outline=ORANGE, size=28, bold=True)
    box(d, (250, 330, 430, 400), "TCP", fill=PALE_OR, outline=ORANGE, size=32, bold=True)
    box(d, (570, 330, 750, 400), "UDP", fill=PALE_OR, outline=ORANGE, size=32, bold=True)
    for x, tx in [(180, 340), (340, 340), (500, 660), (660, 660)]:
        d.line([(x, 270), (tx, 330)], fill=GREY, width=3)
    box(d, (180, 470, 750, 560), "IP", fill=PALE_TE, outline=TEAL, size=44, color=TEAL, bold=True, width=5)
    for tx in (340, 660):
        d.line([(tx, 400), (tx, 470)], fill=GREY, width=3)
    for x, n in zip([240, 465, 690], ["Ethernet", "SONET", "802.11"]):
        box(d, (x - 100, 650, x + 100, 720), n, fill=PALE_PU, outline=PURPLE, size=30, bold=True)
        d.line([(465, 560), (x, 650)], fill=GREY, width=3)
    for x, n in zip([240, 465, 690], ["Copper", "Fiber", "Radio"]):
        box(d, (x - 100, 800, x + 100, 870), n, fill=CARD, outline=GREY, size=30)
    d.line([(240, 720), (240, 800)], fill=GREY, width=3); d.line([(240, 720), (465, 800)], fill=GREY, width=3)
    d.line([(465, 720), (465, 800)], fill=GREY, width=3); d.line([(690, 720), (690, 800)], fill=GREY, width=3)
    # hourglass
    cx = 1400
    d.polygon([(cx - 330, 200), (cx + 330, 200), (cx + 40, 520), (cx - 40, 520)], fill=PALE_OR, outline=ORANGE)
    d.polygon([(cx - 40, 520), (cx + 40, 520), (cx + 330, 860), (cx - 330, 860)], fill=PALE_PU, outline=PURPLE)
    center_text(d, cx, 300, "Applications,\nTransport", 38, INK, True)
    center_text(d, cx, 780, "Link,\nPhysical", 38, INK, True)
    center_text(d, cx, 520, "IP", 40, TEAL, True)
    d.text((cx + 70, 480), "the waist", font=font(30, True), fill=TEAL)
    arrow(d, (800, 515), (cx - 100, 515), TEAL, 5)

def p_roadmap(d, im):
    labels = [("Application", "not the focus of this course", GREY, DIM), ("Transport", "to be revisited later", ORANGE, ORANGE),
              ("Network", "needed to interconnect LANs: a focus", TEAL, TEAL), ("Link", "our FIRST focus", PURPLE, PURPLE), ("Physical", "not the focus of this course", GREY, DIM)]
    for i, (n, what, c, oc) in enumerate(labels):
        y = 200 + i * 145
        focus = i in (2, 3)
        fill = LCOL[i] if (focus or i == 1) else DARKBOX
        box(d, (140, y, 800, y + 120), n, fill=fill, outline=oc, size=42, color=(INK if (focus or i == 1) else GREY), bold=True, width=(6 if focus else 3))
        arrow(d, (1330, y + 60), (830, y + 60), c, 6)
        text_block(d, (1360, y + 28), what, 34, c, True, maxw=520)
    text_block(d, (140, 940), "(Lecture 2, slide 32.)", 26, GREY)

def p_roadmap_now(d, im):
    d.text((140, 190), "Right now (slide 33): our focus is the data link layer", font=font(42, True), fill=PURPLE)
    for k, (n, on) in enumerate([("Application", False), ("Data link", True), ("Physical", False)]):
        y = 290 + k * 170
        box(d, (400, y, 1100, y + 130), n, fill=(PALE_PU if on else DARKBOX), outline=(PURPLE if on else DIM), size=44, color=(INK if on else DIM), bold=on, width=(6 if on else 2))
    text_block(d, (1180, 400), "Next videos: how machines share a wire or radio channel (MAC protocols), then LAN addresses, Ethernet and switches.", 36, INK, maxw=640)
    text_block(d, (140, 840), "The layers above and below are used as black boxes for now.", 38, GREY, maxw=1600)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO), "Welcome back. This is video three, and the start of lecture two: layers and protocols. "
      "Here we learn how the Internet is organized, and the vocabulary of layers and protocols that every later video uses.", chapter="Welcome", pause=1.0),
    S(bullets("The question for this video", [
        "Your laptop opens a web page. Dozens of different jobs must be done.",
        "How do we organize them so that they stay manageable?",
        "Why does a router know less than your laptop?"]),
      "Here's the hook. When your laptop opens a web page, dozens of different jobs have to be done: turning bits into signals, finding a path across the world, fixing lost data, and finally showing the page. "
      "How do we organize all of this so that it stays manageable? And why does a router know less than your laptop? This video answers both."),
    S(bullets("Where we are", [
        "Video 1: what a network is, and the four packet delays",
        "Video 2: circuit vs packet switching. The Internet sends packets.",
        "Now: how those packets are organized into layers and protocols.",
        "After this: we start climbing the layers, from the link layer upward."]),
      "Where are we? In video one we saw what a network is, and the four delays. In video two we saw that the Internet uses packet switching: data is chopped into packets, each with a header and a payload. "
      "Now we look at how all the work around those packets is organized into layers. After this video, we start climbing the layers, beginning near the bottom."),
    S(bullets("What you need first", [
        "Packet = header (instructions) + payload (data)",
        "Host = an end device. Node = router or switch passing data along.",
        "Packets are routed independently, using the destination address in the header.",
        "Every kind of delay matters, but today is about structure, not numbers."]),
      "A quick recap of what you need. A packet is a header, with instructions for the network, followed by a payload, the data. A host is an end device, and a node, like a router or switch, passes data along. "
      "Packets are routed independently, using the destination address in the header. Today is about structure rather than numbers, though we will see one real calculation of header overhead."),
]

SCENES += [
    # ---------- modularity ----------
    S(bullets("Analogy: building with LEGO", [
        "Each brick has a standard connector.",
        "You can swap a brick without rebuilding the model.",
        "You can add new kinds of bricks.",
        "Nobody needs to know how a brick is made."]),
      "Let's start with an analogy: building with LEGO bricks. Each brick has a standard connector. You can swap one brick without rebuilding the whole model, you can add new kinds of bricks, and nobody needs to know how a brick is made inside. "
      "That is the idea of modularity.", chapter="Modularity"),
    S(custom("Modularity in computer systems", p_modules(0)),
      "In computer systems, modularity means partitioning the system into modules and abstractions. Here a program uses a library, which sits on a compiler and operating system, which sit on the CPU hardware. "
      "Between each pair there is an interface. A library, for example, encapsulates a set of functionality, and a programming language with its compiler hides how the particular CPU works."),
    S(custom("Modularity in computer systems", p_modules(1)),
      "Well-defined interfaces give flexibility, because they hide the implementation. You can change an implementation freely, and the change stays limited in scope, because everything above only depends on the interface."),
    S(custom("Modularity in computer systems", p_modules(2)),
      "You can also extend the functionality by adding new modules. This allows continuing evolution and innovation, without rebuilding everything."),
    S(custom("Modularity in computer systems", p_modules(3)),
      "But there is a catch. Hiding information can impair performance. A module that doesn't know what is going on below it can't optimize for it. So there's a trade-off between ease of implementation and performance."),
    S(custom("Modularity in networks", p_net_modularity),
      "A network is modular in the same way, with one big difference: the implementation is distributed across many machines, both hosts and routers. So we must decide three things. "
      "First, how to break the system into modules. The answer is layering, and it is today's topic. Second, where each module is implemented: in the hosts or inside the network. "
      "Third, where the state is stored, which is called fate-sharing. We will come back to the last two when they matter."),
]

SCENES += [
    S(custom("The tasks of a network", p_tasks(3)),
      "Let's list what a network has to do, from the bottom up. Electrons move on a wire. Bits are sent on a wire. Packets are sent on a wire. Next, we need to deliver packets across the local network, a LAN, using local addresses. "
      "Then deliver packets across multiple LANs, using global addresses. Then make sure the packets actually get there, for example by handling loss. And finally, do something useful with the data.",
      chapter="Layering"),
    S(custom("The tasks of a network", p_tasks(7)),
      "That is seven tasks. How should we organize them? The answer is to put them into layers. Layering is a particularly strict form of modularity: "
      "a layer interacts only with the interface of the layer above it and the layer below it, and with nothing else."),
    S(custom("Layering in the real world", p_letter(1)),
      "Before the layers of the Internet, here is a real-world analogy from the lecture. A CEO of one company wants to send a letter to the CEO of another company. The CEO writes the letter and hands it to an administrative aide.",
      ),
    S(custom("Layering in the real world", p_letter(2)),
      "The aide puts the letter in an envelope with the other CEO's name on it, and takes it to FedEx."),
    S(custom("Layering in the real world", p_letter(3)),
      "The FedEx office puts that envelope inside a larger FedEx envelope, writes the name and street address of the other company, and puts the package on a delivery truck."),
    S(custom("Layering in the real world", p_letter(4)),
      "At the other company, the process is undone in reverse. The receiving FedEx removes its envelope, the aide removes the CEO's envelope, and the CEO reads the letter."),
    S(custom("Layering in the real world", p_letter(5)),
      "Notice the key points. On each side, the peers understand the same things: the CEOs understand the letter's content, the aides understand names, FedEx understands street addresses. Nobody else understands them. "
      "The CEO never touches the truck, and the truck driver never reads the letter. And the lowest level has the most packaging. Keep this picture: it is encapsulation, which we meet again later in this video."),
    S(custom("From tasks to layers", p_task_layers),
      "Now map the tasks to layers. Bits on a wire is the physical layer. Delivering packets across the local network, with local addresses, is the link layer. Delivering across multiple LANs with global addresses is the network layer. "
      "Making sure the packets get there is the transport layer. And doing something with the data is the application layer. Electrons on a wire, and packets on a wire, are covered by the neighbouring layers."),
    S(custom("The five layers", p_five_layers(5)),
      "Here are the five layers together, with examples. Layer five, application: for example HTTP, the web protocol. Layer four, transport: TCP and UDP. Layer three, network: IP. "
      "Layer two, link: Ethernet and WiFi. Layer one, physical: copper, fiber and radio. Notice the numbering: physical is layer one, at the bottom, and application is layer five, at the top."),
]
SCENES += pause_question(
    "In the letter analogy, which item is closest to the NETWORK layer's global, location-based address?",
    ["The CEO writing the letter", "FedEx writing the street address on the outer envelope", "The truck's engine", "The aide's filing cabinet"], 1,
    "The street address on the FedEx envelope is the location. The lecture labels the three levels: letter = semantic content, envelope = identity, FedEx envelope = location. The analogy is loose, but this is the closest match to a global address.",
    "Quick check. In the letter analogy, which item is closest to the global, location-based address of the network layer? The CEO writing the letter, FedEx writing the street address on the outer envelope, the truck's engine, or the aide's filing cabinet?",
    "The answer is B. FedEx puts the street address, a location that works anywhere in the world, on the outer envelope. The lecture calls this level location, while the letter is the content and the inner envelope is identity. The analogy is only a rough guide.")

SCENES += [
    # ---------- who does what
    S(custom("Who does what: hosts and routers", p_three_stacks(0)),
      "Now let's see which machines run which layers. Here are two hosts, A and B, with a router in the middle. Both hosts have the full stack of five layers. "
      "The router only has the bottom three: network, link and physical. The top two layers, application and transport, are implemented only at hosts. The router has no idea what web page you are loading.",
      chapter="Who does what"),
    S(custom("Logical communication", p_three_stacks(1)),
      "Logically, each layer talks to its peer, the same layer on the other machine, as if there was a direct line between them. The application at A talks to the application at B, and the transport at A talks to the transport at B, end to end. "
      "The lower three layers talk hop by hop: host to router, then router to host. These dotted lines are the protocols. "
      "The word logical is important: it is what each layer believes is happening, not what really happens to the bits."),
    S(custom("Physical communication", p_three_stacks(2)),
      "Here is what really happens. Data goes down the stack at host A, all the way to the physical layer. It travels over the physical link to the router, goes up to the router's network layer, so the router can decide where to send it, then down again, across the next link to host B, and up through B's stack to its application. "
      "Only the bottom layer ever touches the wire. Everything else is logical communication built on top of it."),
]
SCENES += pause_question(
    "A router forwards a web page request from your laptop to a web server. Which layers does the router look at?",
    ["Application, transport, network, link and physical", "Only application and transport", "Only network, link and physical", "Only physical"], 2,
    "The router implements only the bottom three layers. It never looks inside at transport or application.",
    "Pause and think. A router forwards a web page request from your laptop to a web server. Which layers does the router run?",
    "The answer is C: network, link and physical. The router reads the IP header to decide where to forward, but it has no transport or application layer. Those exist only at the end hosts.")

SCENES += [
    # ---------- protocols
    S(bullets("Analogy: a protocol is etiquette", [
        "Answering a phone: you say \"hello\" first.",
        "Everyone knows the rules, so conversation works.",
        "Break the rules, and it breaks."]),
      "Next: protocols. The everyday analogy is etiquette. When you answer a phone, you say hello first, and then the caller identifies themselves. Everyone knows these rules, so conversations work. "
      "If somebody broke them, by saying nothing for example, the conversation would break.", chapter="Protocols"),
    S(custom("What is a protocol?", p_protocol_def),
      "A protocol is an agreement on how to communicate: to exchange data, and to coordinate the sharing of resources. A protocol specifies two things. "
      "Syntax: how the protocol is structured, meaning the format and the order in which messages are sent and received. And semantics: what the bits mean, and how to respond to the various messages and events. "
      "The phone call example: the syntax is saying hello first, and the semantics is that hello means I'm ready, you can talk."),
    S(custom("Protocols in everyday life", p_life_protocols),
      "Protocols are everywhere in life. Asking a question in class: you raise your hand and wait to be called on. Turn-taking in a conversation: a pause signals that the next person may answer. "
      "Boarding and exiting an airplane: and not all countries use the same protocol. Answering the phone: starting with hello is the signal for the other party to talk."),
    S(custom("Example: HTTP", p_http(0)),
      "Now a real example: HTTP, the protocol of the web. On the left, the client sends a request. The first line says GET, then the page it wants, and the protocol version. Then come lines with extra information, like the host name and the client software. "
      "The request ends with a blank line. On the right, the server replies: HTTP slash one point one, two hundred OK, then some header lines such as the date and the length, then a blank line, and finally the content itself."),
    S(custom("Example: HTTP", p_http(1)),
      "Look at it through our two words. The syntax is the fixed structure: lines of text, in a specific order, ending with a blank line. The semantics is the meaning: GET means please send me this page, and two hundred OK means success, here it is. "
      "Both sides must agree on both."),
    S(custom("Example: the IP packet", p_ip_header(0)),
      "Here is a more compact protocol, the IP packet header. Each row is thirty-two bits wide. The first row has a four-bit version, a four-bit header length, an eight-bit type of service, and a sixteen-bit total length in bytes. "
      "The second row is about fragmentation. The third has the time to live, the protocol number, and a header checksum. Then the thirty-two bit source address, and the thirty-two bit destination address. "
      "That's five rows of four bytes: a twenty-byte header, followed by optional extras and the payload."),
    S(custom("Example: the IP packet", p_ip_header(1)),
      "Four fields are highlighted. Total length says how big the packet is. Protocol says what is inside the payload, for example TCP or UDP. And the source and destination IP addresses say who sent it and where it must go. "
      "You don't need to memorize the whole header, but you should know what these highlighted fields are for."),
    S(custom("Syntax and semantics of the IP header", p_ip_notes),
      "The same two ideas apply. The syntax of the IP header is its fixed layout: every field has a known size and position, so any router can read it. The semantics are what each field means and what to do with it. "
      "For example, the destination address tells the router where the packet must go, and the time to live limits how long a packet may wander in the network."),
    S(custom("Standards: IETF and RFCs", p_standards),
      "Why do protocols need to be written down? Because everyone must follow the same protocol. Even very small modifications can make a big difference, or stop it working at all. That is why we have standards. "
      "There can still be many different implementations of the same protocol. The standards body of the Internet is the Internet Engineering Task Force, the IETF. It is built from working groups, each focused on a specific issue. "
      "It produces documents called Requests For Comments, or RFCs, which are archived at rfc-editor dot org."),
]

SCENES += [
    # ---------- IP suite & encapsulation
    S(custom("The IP suite: hosts and routers", p_ip_suite(0)),
      "Now let's put the layers on a real path. This is the IP suite. At the far left and right are two end hosts, each with a stack: HTTP, then TCP, then IP, then an Ethernet interface. "
      "In between are two routers. A router has only IP, plus the interfaces for its links.",
      chapter="Encapsulation"),
    S(custom("The IP suite: hosts and routers", p_ip_suite(1)),
      "The black lines are the physical links. Notice that different links can use different technologies: Ethernet on the first link, a different technology called SONET between the routers, and Ethernet again at the end. "
      "IP hides these differences from the layers above."),
    S(custom("The IP suite: hosts and routers", p_ip_suite(2)),
      "At the top, HTTP and TCP exist only at the end hosts. The HTTP message and the TCP segment travel end to end, from one host to the other. A segment is the name of a transport-layer unit of data."),
    S(custom("The IP suite: hosts and routers", p_ip_suite(3)),
      "But IP appears at every hop. An IP packet is passed from the host to the first router, then router to router, then router to the host. At each router, the packet comes up to the IP layer so the router can decide where to forward it, "
      "and then goes down again over the next link. Each layer's data unit has its own name: HTTP message, TCP segment, IP packet."),
    S(custom("Layer encapsulation", p_encap(0)),
      "Now, how does each layer's data fit into the others? The answer is encapsulation. Start with the application: user A wants a web page, so the application creates a message like: get index dot html. This is the innermost part.",
      exam=None),
    S(custom("Layer encapsulation", p_encap(1)),
      "The transport layer prepends its own header, with, among other things, a connection identifier. The application message is now the payload of a transport segment."),
    S(custom("Layer encapsulation", p_encap(2)),
      "The network layer prepends the IP header, with the source and destination IP addresses. The transport segment is now the payload of an IP packet."),
    S(custom("Layer encapsulation", p_encap(3)),
      "Finally the link layer prepends its header, with the source and destination link addresses, which we call MAC addresses. This is the frame that actually goes on the wire. "
      "Important for the exam: the headers are what make the message table in Question one of every exam work. For each message, you must know which source and destination IP addresses appear in it and, in exams from twenty nineteen on, which source and destination MAC addresses too. "
      "The MAC addresses change at every hop, while the IP addresses stay the same end to end. We will practice this in later videos.",
      exam="Q1 message tables: IP, and MAC from 2019 on"),
    S(custom("The cost: header overhead", p_encap(4)),
      "Wrapping has a cost. In the common case, a TCP header is twenty bytes, an IP header is twenty bytes, and an Ethernet header is fourteen bytes. Together that is fifty-four bytes of overhead on every packet. "
      "A tiny example: if the data is a hundred bytes, we send one hundred and fifty-four bytes, and about thirty-five percent of what we send is overhead. If the data is a thousand bytes, we send one thousand and fifty-four, about five percent. "
      "Big packets are more efficient than small ones."),
    S(custom("Encapsulation: down and up", p_encap_updown(0)),
      "Let's trace the whole journey once more. On the left is the sender, and on the right the receiver. The sender's application creates the message, drawn here as the data block."),
    S(custom("Encapsulation: down and up", p_encap_updown(1)),
      "As the message goes down to the transport layer, a transport header is added in front."),
    S(custom("Encapsulation: down and up", p_encap_updown(2)),
      "Then the network layer adds its header in front of that."),
    S(custom("Encapsulation: down and up", p_encap_updown(3)),
      "And the link layer adds its header. The result is sent across the physical network. At the receiver, each layer removes the header meant for it, and passes the rest upward, until the application receives the original message. "
      "So going down, headers are added. Going up, headers are removed."),
]
SCENES += pause_question(
    "A host sends 200 bytes of application data over TCP, IP and Ethernet, with the common header sizes. How many bytes go on the wire (ignoring anything else)?",
    ["220", "254", "200", "274"], 1,
    "200 + 20 (TCP) + 20 (IP) + 14 (Ethernet) = 254 bytes.",
    "Let's calculate. A host sends two hundred bytes of application data over TCP, IP and Ethernet, with the common header sizes. How many bytes go on the wire? Two hundred and twenty, two hundred and fifty-four, two hundred, or two hundred and seventy-four?",
    "The answer is B, two hundred and fifty-four bytes. Two hundred of data, plus twenty for the TCP header, twenty for the IP header, and fourteen for the Ethernet header.")

SCENES += [
    # ---------- the layers one by one
    S(custom("Characterizing a layer", p_sip),
      "Now let's study each layer more carefully. To describe a layer, we use three words. The service is what the layer does, what it offers to the layer above. The service interface is how to ask for that service. "
      "And the protocol is how the peers communicate: the rules and formats between network elements. A protocol does not say how a single machine implements the layer, only how the layer works between machines. "
      "A layer can have many implementations, and that is what allows innovation.",
      chapter="The layers one by one"),
    S(custom("Layer 1: Physical", p_layer_card(4, "Move bits between two systems connected by a single physical link.", "How to send and receive bits.",
                                               "The coding scheme that represents bits: voltage levels, how long a bit lasts.", "Optical, wireless.",
                                               note="Not the focus of this course")),
      "Layer one is the physical layer. Its service is to move bits between two systems connected by a single physical link. The interface is how to send and receive bits. "
      "The protocols here define the coding scheme, such as voltage levels and the duration of each bit. Examples: optical and wireless links. The lecture marks this layer, with these words: not the focus of this course. We just treat it as a pipe that carries bits."),
    S(custom("Layer 2: Link", p_layer_card(3, "Let hosts exchange message frames using abstract but local addresses, not just direct physical connections.", "Send frames to other local hosts on the same LAN; receive messages addressed to this host.",
                                           "Media Access Control (MAC): deciding who may use the shared medium.", "Ethernet, 802.11 (WiFi), Frame Relay, ATM.", note="Our first focus: the next videos start here")),
      "Layer two is the link layer, also called the data link layer. Its service is to let hosts exchange messages, called frames, using abstract but local addresses, instead of only direct physical connections. "
      "The interface is to send frames to other local hosts on the same LAN, and to receive messages addressed to this host. Its protocols are responsible for Media Access Control, or MAC. "
      "Examples are Ethernet, 802.11, which is WiFi, Frame Relay and ATM. The lecture says: we'll next start discussing the basics. This is where we start."),
    S(custom("Layer 3: Network", p_layer_card(2, "Deliver packets to specified destinations, using abstract global addresses. It works across multiple layer-2 networks.", "Send packets to specified internetwork destinations; receive packets destined for this end host.",
                                              "Routing.", "IP.", note="A main focus: needed to interconnect LANs")),
      "Layer three is the network layer, sometimes called the inter-network layer. Its service is to deliver packets to specified destinations using abstract global addresses. Inter-network means across multiple layer-two networks, for example from Ethernet, to WiFi, to Frame Relay, to ATM. "
      "The interface is to send packets to specified destinations anywhere, and receive packets for this host. The protocols are responsible for routing. The example is IP. And why only one example? That's the narrow waist, coming up soon."),
    S(custom("Layer 4: Transport", p_layer_card(1, "Communication between processes: it multiplexes communication between hosts, and perhaps offers reliable transport and rate adaptation.", "Send a message to a specific process at a given destination; the local process receives messages sent to it.",
                                                "Reliability, flow control, and packetization of large messages.", "TCP and UDP.", note="To be revisited later in the course")),
      "Layer four is the transport layer. Its service is communication between processes: it multiplexes the communication of different programs on a host, and perhaps offers reliable transport and rate adaptation. "
      "The interface is to send a message to a specific process at a given destination, and the local process receives the messages sent to it. The protocols handle reliability, flow control, and packetization of large messages. Examples: TCP and UDP. "
      "In the lecture's roadmap this layer is marked to be revisited: it comes back in later lectures."),
    S(custom("Layer 5: Application", p_layer_card(0, "Any service provided to the end user.", "Depends on the application.",
                                                  "Depend on the application.", "Skype, SMTP (email), HTTP (the web), Halo, BitTorrent...", note="Not the focus of this course")),
      "Layer five is the application layer. Its service is any service provided to the end user. The interface and the protocol depend on the application. Examples: Skype, SMTP for email, HTTP for the web, the game Halo, and BitTorrent. "
      "Like the physical layer, the lecture marks this layer as not the focus of this course."),
    S(custom("Protocol-to-layer matching", (lambda d, im: p_matching_fn(d, im))),
      "Let's practice with examples, because this is an exam question. Important for the exam: you may get a list of protocols and be asked which layer each belongs to. "
      "ALOHA, p-persistent CSMA, CSMA and Ethernet are link layer protocols, because they decide who may use the shared medium: the lecture says the link layer is responsible for Media Access Control. "
      "IP is network layer, and the lecture says the network layer is responsible for routing, so routing protocols like RIP and BGP are placed there too. TCP and UDP are transport. FTP, HTTP and SMTP are application layer.",
      exam="Match protocols to layers: 2017 Moed B, 2019 Moed A"),
    S(bullets("Matching: two cases that need care", [
        "SSL is not in this lecture. It is usually treated as an application layer protocol.",
        "Go-Back-N and Selective Repeat (reliable transfer) are not in lecture 2 either.",
        "Slide 28 lists reliability under TRANSPORT, so that is the natural answer.",
        "The link layer can also offer reliability (slide 38).",
        "Always add a short reason to your answer."]),
      "Two cases need care. SSL is not in this lecture; it is usually treated as an application layer protocol. "
      "And Go-Back-N and Selective Repeat, the reliable transfer protocols, are not in this lecture either. Slide twenty-eight lists reliability under the transport layer, so that is the natural answer, "
      "although the link layer can also offer reliability. Whatever you answer, add a short reason."),
]
SCENES += pause_question(
    "Which layer would you say each of these belongs to: Ethernet, IP, UDP?",
    ["Link, Network, Transport", "Network, Link, Transport", "Link, Transport, Network", "Physical, Network, Application"], 0,
    "Ethernet = link (2), IP = network (3), UDP = transport (4).",
    "Pause and think. Which layers do Ethernet, IP and UDP belong to, in that order?",
    "The answer is A. Ethernet is the link layer, IP is the network layer, and UDP is the transport layer.")

SCENES += [
    S(custom("The narrow waist of the Internet", p_waist),
      "Now a famous picture. On the left, at the top, are application protocols: SMTP, HTTP, DNS and NTP. Below them, TCP serves SMTP and HTTP, while UDP serves DNS and NTP. Both feed into one single box: IP. "
      "Below IP are different link technologies: Ethernet, SONET and 802.11. And below them, copper, fiber and radio. "
      "Notice the shape. It is an hourglass. There are many protocols above, many technologies below, but just one network-layer protocol in the middle: IP. This is called the narrow waist of the Internet.",
      ),
    S(bullets("Why a narrow waist?", [
        "Just ONE network-layer protocol: IP.",
        "Every application can run over every link technology, as long as both speak IP.",
        "New applications and new links can appear independently.",
        "Interoperability: everyone agrees on the waist.",
        "Cost: it is very hard to change IP itself (video 1: the stagnant middle)."]),
      "Why is this good? The narrow waist facilitates interoperability. Every application can run over every link technology, as long as both speak IP. New applications and new link technologies can appear independently, without asking each other. "
      "The cost is that the waist is very hard to change, which is the stagnant middle we saw in video one. That also answers the earlier question: why no other examples at layer three? Because there is basically only IP."),
]

SCENES += [
    # ---------- Roadmap
    S(slide_image(L2, 32, "Application, Physical: not the focus. Transport: to be revisited. Network, Datalink: needed to interconnect LANs.", "Roadmap: what this course focuses on", crop=(0.0, 0.28, 1.0, 0.85)),
      "Now the roadmap, and this answers a question you may have. This is the lecture's own slide. Two layers are marked not the focus of this course: the application layer, and the physical layer. "
      "The transport layer is marked to be revisited: we will come back to it. And the network and data link layers are marked as needed to interconnect LANs. These are the focus.",
      chapter="Roadmap"),
    S(custom("Roadmap: what we study", p_roadmap),
      "In plain words. The physical layer: just a pipe for bits, we won't study how bits are encoded on wires. The application layer: we won't teach how to build applications, though a few application protocols appear along the way as examples of what runs on top of the network. "
      "The transport layer: we will return to it later, for reliable delivery and congestion. And the link and network layers are the heart of the course: sharing a LAN, addresses, switches, then IP and routing."),
    S(custom("Roadmap: what we study", p_roadmap_now),
      "For now, the lecture's next slide says our focus is the data link layer. The following videos explain how machines share a wire or a radio channel, then how LAN addresses, Ethernet and switches work. "
      "The layers above and below are used as black boxes for now. That is the beauty of layering."),
]

SCENES += [
    S(bullets("Common mix-ups", [
        "Layer 1 is PHYSICAL (bottom), layer 5 is APPLICATION (top).",
        "Logical communication is NOT what physically happens. Bits only travel at the physical layer.",
        "Routers have only 3 layers: network, link, physical. They do not run transport or application.",
        "MAC addresses are link-layer, IP addresses are network-layer. MAC changes per hop, IP stays end to end.",
        "'Frame' here is a link-layer unit. In video 2 a TDM 'frame' meant a cycle of slots.",
        "A protocol is between PEERS (same layer on two machines). An interface is between ADJACENT layers on one machine."]),
      "A few common mix-ups. Layer one is the physical layer at the bottom, and layer five is the application at the top. Logical communication is not what physically happens: bits only travel at the physical layer. "
      "Routers have just three layers: network, link and physical. MAC addresses are link layer, and change at every hop, while IP addresses are network layer and stay the same end to end. "
      "A frame in this lecture is a link-layer unit, not the TDM frame of video two. And a protocol is between peers, the same layer on two machines, while an interface is between adjacent layers on one machine.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Modularity: interfaces hide implementation. Layering = strict modularity.",
        "Five layers: Physical, Link, Network, Transport, Application (bottom to top).",
        "Logical communication is peer to peer. Physical communication goes down, across, up.",
        "Protocol = syntax + semantics. Standards: IETF, RFCs.",
        "Encapsulation: headers added going down. TCP 20 + IP 20 + Ethernet 14 = 54 bytes.",
        "Narrow waist: one IP. Focus of this course: link and network layers (transport revisited later)."]),
      "Let's summarize. Modularity hides implementations behind interfaces, and layering is a strict form of it. There are five layers: physical, link, network, transport and application, from bottom to top. "
      "Communication is logical between peers, but physically it goes down, across and up. A protocol is syntax plus semantics, and standards come from the IETF as RFCs. "
      "Encapsulation adds a header per layer, in the common case fifty-four bytes of overhead. The Internet has a narrow waist: one IP. And the focus of this course is the link and network layers, with transport revisited later."),
    S(bullets("Answer from memory before video 4", [
        "1. Name the five layers, bottom to top. Which two exist only at hosts?",
        "2. What is the difference between syntax and semantics of a protocol? Give an example.",
        "3. What gets added at each layer when a message goes down the stack? How many bytes are the common headers?",
        "Then try the questions under this video on the course website."]),
      "Before video four, close your notes and answer these from memory. One: name the five layers from bottom to top, and say which two exist only at hosts. "
      "Two: what is the difference between the syntax and the semantics of a protocol? Give an example. "
      "Three: what is added at each layer as a message goes down the stack, and how many bytes are the common headers? "
      "In the next video we start the link layer: how many machines share one wire. See you there."),
]


def p_matching_fn(d, im):
    rows = [("ALOHA, p-persistent CSMA, CSMA, Ethernet", "2  Link", PURPLE), ("IP, RIP, BGP (routing protocols)", "3  Network", TEAL),
            ("TCP, UDP  (also GBN, Selective Repeat: reliability, see note)", "4  Transport", ORANGE), ("FTP, HTTP, SMTP  (also SSL, see note)", "5  Application", ORANGE)]
    d.text((100, 230), "Protocol", font=font(36, True), fill=GREY); d.text((1160, 230), "Layer", font=font(36, True), fill=GREY)
    y = 290
    for a, b, c in rows:
        box(d, (100, y, 1820, y + 120), "", fill=CARD, outline=c, width=3)
        text_block(d, (130, y + 30), a, 36, INK, maxw=1000)
        d.text((1160, y + 30), b, font=font(44, True), fill=c)
        y += 140
    text_block(d, (100, y + 20), "Note: SSL, GBN and Selective Repeat are not in lecture 2. Reliability is listed under transport (slide 28), though the link layer can offer it too (slide 38). SSL is usually called application. RIP/BGP: routing, so network layer (slide 27). Give a short reason.", 30, GREY, maxw=1700)


QUESTIONS = [
    {"q": "Which of these is the correct order of the five layers, from bottom to top?",
     "options": ["Physical, Link, Network, Transport, Application", "Physical, Network, Link, Transport, Application", "Link, Physical, Network, Application, Transport", "Application, Transport, Network, Link, Physical"],
     "answer": 0, "explain": "Bottom to top: Physical (1), Link (2), Network (3), Transport (4), Application (5)."},
    {"q": "Which layers does a router implement?",
     "options": ["All five", "Network, link and physical", "Transport and application only", "Only the physical layer"],
     "answer": 1, "explain": "Routers only have the bottom three layers. Transport and application exist only at end hosts."},
    {"q": "What does 'logical communication' mean in layering?",
     "options": ["Bits really travel directly between same-layer peers", "Each layer behaves as if it talks directly to its peer on the other machine", "Communication that follows logic gates", "Communication without headers"],
     "answer": 1, "explain": "A layer's protocol is spoken between peers as if over a direct line, but physically the data goes down the stack, across the link, and up."},
    {"q": "A protocol specifies syntax and semantics. In the HTTP example, '200 OK' is an example of:",
     "options": ["Syntax only", "Semantics: it means the request succeeded", "A transport layer header", "A physical layer signal"],
     "answer": 1, "explain": "Semantics is what the message means and how to respond. The structure of the line itself is syntax."},
    {"q": "What are the common header sizes for TCP, IP and Ethernet, and the total overhead?",
     "options": ["10 + 10 + 10 = 30 bytes", "20 + 20 + 14 = 54 bytes", "20 + 20 + 20 = 60 bytes", "40 + 20 + 14 = 74 bytes"],
     "answer": 1, "explain": "TCP 20 bytes + IP 20 bytes + Ethernet 14 bytes = 54 bytes."},
    {"q": "Match the protocols to layers: which of these is a LINK layer protocol?",
     "options": ["IP", "TCP", "Ethernet", "HTTP"],
     "answer": 2, "explain": "Ethernet (and ALOHA, CSMA) are link layer protocols. IP is network, TCP transport, HTTP application. (Like 2017 Moed B Q4.4 and 2019 Moed A Q4.1.)", "exam": True},
    {"q": "Which layers does the lecture mark as 'not the focus of this course'?",
     "options": ["Link and network", "Application and physical", "Transport only", "None of them"],
     "answer": 1, "explain": "Lecture 2, slide 32: application and physical are not the focus; transport is to be revisited; network and data link are needed to interconnect LANs, and are the focus."},
    {"q": "Why is IP called the 'narrow waist' of the Internet?",
     "options": ["Because IP packets are very small", "Because there is just one network-layer protocol, with many protocols above and many technologies below", "Because IP uses little bandwidth", "Because routers have a thin shape"],
     "answer": 1, "explain": "The hourglass has many application/transport protocols on top, many link technologies below, and a single protocol, IP, in the middle. This enables interoperability."},
    {"q": "When a message goes DOWN the stack at the sender, what happens at each layer?",
     "options": ["The layer deletes the data", "The layer adds its own header in front of the data it receives from above", "The layer encrypts the data", "The layer sends the data back"],
     "answer": 1, "explain": "Encapsulation: each layer prepends its header; the receiver's matching layer removes it on the way up. (Underlies the message tables in Question 1 of every exam.)", "exam": True},
    {"q": "Hosts A and B each send 100 bytes of application data through TCP, IP and Ethernet. How many bytes of the frame are overhead, and what fraction (about) is overhead?",
     "options": ["54 bytes, about 35 %", "54 bytes, about 54 %", "34 bytes, about 25 %", "100 bytes, about 50 %"],
     "answer": 0, "explain": "Overhead = 20 + 20 + 14 = 54 bytes. Total = 154 bytes. 54 / 154 = about 35 %."},
    {"q": "Explain the difference between a service, an interface and a protocol of a layer. Give an example with the network layer.",
     "open": True,
     "explain": "Service: what the layer does for the layer above (network layer: deliver packets to destinations using global addresses). Interface: how the layer above asks for the service (send a packet to a given internetwork destination, receive packets for this host). Protocol: the rules and formats between PEERS on different machines (IP, with routing protocols). A layer can have many implementations as long as it follows the protocol and offers the interface."},
    {"q": "Explain logical vs physical communication using a web request from host A to host B through one router.",
     "open": True,
     "explain": "Logically, the application at A talks to the application at B and transport talks to transport, end to end, while network, link and physical talk hop by hop. Physically, the data goes down A's stack to the physical layer, over the link to the router, up to the router's network layer (to decide the next hop), down again, across to B's physical layer, and up B's stack to its application. The router runs only network, link and physical."},
]

EXAM_FOCUS = [
    "Protocol-to-layer matching: link = ALOHA, CSMA, Ethernet (Media Access Control); network = IP and routing protocols; transport = TCP, UDP (and reliability); application = HTTP, FTP, SMTP. SSL and GBN/SR are not in lecture 2: say your reason.",
    "Encapsulation: each layer adds a header going down; MAC addresses change per hop, IP addresses are end to end. This is the backbone of the Question 1 message table.",
    "Which layers hosts and routers have (routers: network, link, physical only).",
    "The roadmap: physical and application are not the focus; transport is revisited; link and network are the focus.",
]

EXAM_PRACTICE = [
    "2017 Moed B, Question 4, part 4 (exam/67594_2017_1_2_1.pdf): recall the five layers, then name the layer of ALOHA, FTP, SR, IP, p-persistent, Ethernet, GBN and SSL. No official solution for this exam is in the folder; use the reasoning in this video.",
    "2019 Moed A, Question 4, part 1 (exam/67594_2019_1_1_1.pdf): match CSMA, RIP, BGP and UDP to the layer where each is used, with a brief explanation. No official solution for this exam is in the folder.",
    "Question 1 message tables (src/dst MAC and IP columns), for example 2025 Moed A, Question 1 part 4 (exam/67594_2025_1_1_1.pdf, dated 5.2.2025); official solution: exam/exam - solved/moed-a-sol.pdf. Fully solvable only after the DHCP/ARP/DNS videos.",
]

CHEATSHEET = [
    "Layering = strict modularity: a layer talks only to the layers directly above and below, and to its peer.",
    "Five layers, bottom to top: 1 Physical, 2 Link, 3 Network, 4 Transport, 5 Application.",
    "Hosts run all five layers. Routers run only network, link, physical.",
    "Logical communication = peer to peer. Physical = down the stack, across the link, up.",
    "Protocol = syntax (format, order) + semantics (meaning, how to respond). Standards: IETF, documents called RFCs.",
    "IP header: 20 bytes (5 rows of 32 bits); key fields: total length, protocol, source IP, destination IP, TTL.",
    "Encapsulation: each layer prepends a header. HTTP message, TCP segment, IP packet, link frame.",
    "Common overhead: TCP 20 + IP 20 + Ethernet 14 = 54 bytes.",
    "Service = what, interface = how to ask, protocol = how peers talk.",
    "Narrow waist: many apps, many link technologies, ONE IP in the middle.",
    "Course focus: link and network layers; transport revisited; physical and application not the focus (slide 32).",
]
