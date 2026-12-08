from engine import *

L1 = "lectures/1 Introduction to networking.pdf"

VIDEO = {
    "id": "v01-why-networking-is-hard",
    "number": 1,
    "lecture": 1,
    "lecture_title": "Introduction to networking",
    "title": "Why networking is hard",
    "subtitle": "What a network is, why sending data is slower than you think, and why the Internet only just works",
    "source": "Lecture 1, slides 5-37",
    "recitation": None,
}

# ---------------- diagrams ----------------
def p_course_map(d, im):
    layers = [("Application", "web, video, DNS", "Videos 9-10"),
              ("Transport", "reliable delivery (later)", "later lectures"),
              ("Network", "IP addresses, routing", "Videos 8, 12-15"),
              ("Link", "sharing a wire, switches", "Videos 5-7"),
              ("Physical", "bits on copper, fiber, radio", "")]
    text_block(d, (100, 150), "The Internet is built in layers. This course climbs them from the bottom up.", 38, GREY)
    y = 230
    for i, (name, what, vids) in enumerate(layers):
        fill = [PALE_OR, LIGHT, PALE_TE, PALE_PU, CARD][i]
        box(d, (300, y, 1150, y + 120), "", fill=fill, outline=NAVY)
        d.text((340, y + 18), name, font=font(46, True), fill=NAVY)
        d.text((340, y + 72), what, font=font(30), fill=GREY)
        if vids:
            d.text((1200, y + 40), vids, font=font(38, True), fill=ORANGE)
        y += 140
    box(d, (300, y + 10, 1150, y + 90), "Foundations: Videos 1-4 (this one first!)", fill=PALE_PU, outline=PURPLE, size=36, color=PURPLE, bold=True)

def p_story(step):
    def p(d, im):
        nodes = [("Your laptop", 190), ("WiFi access point", 498), ("Switch", 806), ("Router", 1114), ("The Internet (many routers)", 1422), ("Web server", 1730)]
        vids = ["", "Video 5", "Videos 6-7", "Video 8", "Videos 12-15", "Videos 9-10"]
        text_block(d, (100, 150), "Our running story: you type a web address and press Enter. What happens?", 40, INK, True)
        for i, (n, x) in enumerate(nodes):
            on = i <= step
            box(d, (x - 125, 420, x + 125, 580), n, fill=(LIGHT if on else (22, 30, 46)), outline=(NAVY if on else (51, 65, 85)), size=32, color=(INK if on else DIM), bold=on)
            if on and vids[i]:
                center_text(d, x, 630, vids[i], 30, ORANGE, True)
            if i < len(nodes) - 1:
                arrow(d, (x + 128, 500), (nodes[i + 1][1] - 128, 500), color=(NAVY if i < step else DIM), width=5, head=18)
        if step >= 5:
            text_block(d, (100, 760), "Every video in this course zooms in on one step of this journey.", 40, NAVY, True)
    return p

def p_birdseye(step):
    def p(d, im):
        d.ellipse([360, 190, 1560, 900], fill=(24, 38, 64), outline=(56, 90, 140), width=4)
        center_text(d, 960, 230, "The Network", 40, NAVY, True)
        N = {"a": (600, 420), "b": (860, 330), "c": (1120, 400), "d": (1330, 560), "e": (1050, 650), "f": (760, 700), "g": (560, 620), "h": (960, 500)}
        links = ["ab", "bc", "cd", "de", "ef", "fg", "ga", "ah", "bh", "ch", "eh", "fh"]
        for l in links:
            d.line([N[l[0]], N[l[1]]], fill=(56, 140, 200), width=5)
        for k, c in N.items():
            circle(d, c, 32, fill=CYAN, outline=NAVY)
        if step >= 1:
            hosts = [((200, 380), "a"), ((190, 700), "g"), ((1730, 470), "d"), ((1700, 800), "e"), ((420, 880), "f"), ((1200, 160), "c")]
            for (hx, hy), k in hosts:
                d.line([(hx, hy), N[k]], fill=(190, 90, 150), width=4)
                d.rectangle([hx - 34, hy - 34, hx + 34, hy + 34], fill=PINK, outline=(190, 70, 140), width=3)
        # legend
        lx = 60
        circle(d, (lx + 25, 960), 20, fill=CYAN); d.text((lx + 60, 940), "Node (router / switch)", font=font(30), fill=INK)
        d.line([(lx + 470, 960), (lx + 540, 960)], fill=(56, 140, 200), width=5); d.text((lx + 555, 940), "Link (fiber, copper, radio)", font=font(30), fill=INK)
        if step >= 1:
            d.rectangle([lx + 1040, 940, lx + 1080, 980], fill=PINK); d.text((lx + 1095, 940), "End user / host (laptop, phone, server)", font=font(30), fill=INK)
    return p

def p_net_vs_ds(d, im):
    d.ellipse([360, 560, 1560, 940], fill=(24, 38, 64), outline=(56, 90, 140), width=4)
    center_text(d, 960, 700, "Computer network", 46, NAVY, True)
    center_text(d, 960, 770, "the infrastructure that carries the data:\nlinks, switches, routers, protocols", 32, GREY)
    xs = [420, 720, 1020, 1320, 1560]
    for i, x in enumerate(xs):
        d.rectangle([x - 70, 260, x + 70, 380], fill=PINK, outline=(190, 70, 140), width=3)
        center_text(d, x, 320, ["laptop", "phone", "server", "smart TV", "car"][i], 28, "white", True)
        d.line([(x, 380), (min(max(x, 520), 1400), 600)], fill=(190, 90, 150), width=4)
    box(d, (260, 160, 1700, 230), "Distributed system: the hosts that use the network (they create the data)", fill=PALE_OR, outline=ORANGE, size=32)

def p_dash(d, im):
    box(d, (120, 360, 620, 700), "Video client\n(your player)", fill=LIGHT, size=44, bold=True)
    box(d, (1300, 360, 1800, 700), "Video server\n(stored video)", fill=PALE_TE, outline=TEAL, size=44, bold=True)
    arrow(d, (640, 450), (1280, 450), NAVY, 7, label="Request: next chunk at bitrate r", label_size=34)
    arrow(d, (1280, 610), (640, 610), TEAL, 7, label="Response: the video chunk", label_size=34, label_offset=(0, 40))
    text_block(d, (120, 790), "The video is cut into chunks of a few seconds. Before each chunk, the client picks a bitrate r (quality) that it thinks the network can carry right now.", 38, INK, maxw=1680)

def p_delays(k):
    names = [("Propagation", "time for a signal to travel the distance", "distance ÷ signal speed", ORANGE),
             ("Transmission", "time to push all the packet's bits onto the link", "packet size ÷ bandwidth", TEAL),
             ("Processing", "time a router spends reading the header", "small, per hop", PURPLE),
             ("Queueing", "time waiting behind other packets", "depends on congestion", RED)]
    def p(d, im):
        # picture: host -> link -> router with queue -> link
        box(d, (80, 220, 330, 400), "Sender", fill=LIGHT, size=40, bold=True)
        d.line([(330, 310), (950, 310)], fill=(100, 116, 139), width=10)
        box(d, (950, 200, 1300, 420), "", fill=PALE_PU, outline=PURPLE)
        center_text(d, 1125, 240, "Router", 36, PURPLE, True)
        for i in range(4):  # queue
            d.rectangle([985 + i * 55, 330, 1030 + i * 55, 385], fill=RED if k >= 4 else DIM)
        d.line([(1300, 310), (1840, 310)], fill=(100, 116, 139), width=10)
        # packet bits on first link
        if k >= 1:
            for i in range(6):
                d.rectangle([600 + i * 34, 290, 628 + i * 34, 330], fill=ORANGE)
            arrow(d, (360, 255), (930, 255), ORANGE, 4, head=16)
        if k >= 2:
            for i in range(4):
                d.rectangle([345 + i * 34, 290, 373 + i * 34, 330], fill=TEAL)
            d.text((340, 340), "bits entering", font=font(26), fill=TEAL)
        if k >= 3:
            d.ellipse([1215, 225, 1265, 275], outline=PURPLE, width=6)
        y = 460
        for i, (n, what, formula, col) in enumerate(names[:k]):
            active = i == k - 1
            box(d, (80, y, 1840, y + 112), "", fill=(CARD if active else (22, 30, 46)), outline=col, width=5 if active else 2)
            d.text((120, y + 15), f"{i+1}. {n} delay", font=font(42, True), fill=col)
            d.text((120, y + 64), what, font=font(32), fill=INK)
            d.text((1840 - 40 - d.textlength(formula, font=font(34, True)), y + 36), formula, font=font(34, True), fill=col)
            y += 125
    return p

def p_jlm_ny(step):
    def p(d, im):
        circle(d, (300, 520), 26, fill=ORANGE, outline=ORANGE)
        center_text(d, 300, 600, "Jerusalem", 40, INK, True)
        circle(d, (1620, 520), 26, fill=NAVY, outline=NAVY)
        center_text(d, 1620, 600, "New York", 40, INK, True)
        d.line([(330, 520), (1590, 520)], fill=GREY, width=4)
        center_text(d, 960, 470, "9,164 km", 44, INK, True)
        center_text(d, 960, 300, "Light: 300,000 km per second", 40, GREY)
        if step >= 1:
            box(d, (430, 700, 1490, 820), "9,164 ÷ 300,000 = 0.03055 s  =  30.55 ms", fill=PALE_OR, outline=ORANGE, size=46, bold=True)
        if step >= 2:
            box(d, (430, 860, 1490, 980), "Real Internet packet: at least 70 ms one way", fill=PALE_RE, outline=RED, size=46, bold=True)
    return p

def p_rtt(d, im):
    d.line([(500, 200), (500, 900)], fill=NAVY, width=6); center_text(d, 500, 160, "Your PC (3 GHz)", 40, NAVY, True)
    d.line([(1420, 200), (1420, 900)], fill=TEAL, width=6); center_text(d, 1420, 160, "Server in New York", 40, TEAL, True)
    arrow(d, (500, 250), (1420, 520), ORANGE, 6); d.text((1000, 300), "request ≥ 70 ms", font=font(36, True), fill=ORANGE)
    arrow(d, (1420, 540), (500, 810), ORANGE, 6); d.text((1000, 700), "reply ≥ 70 ms", font=font(36, True), fill=ORANGE)
    d.line([(430, 250), (430, 810)], fill=RED, width=4)
    d.text((140, 500), "≥ 140 ms\nround trip", font=font(38, True), fill=RED)
    box(d, (240, 880, 1680, 980), "3,000,000,000 cycles/s × 0.14 s = 420,000,000 cycles of waiting", fill=PALE_RE, outline=RED, size=42, bold=True)

def p_requirements(d, im):
    rows = [("Transfer size", "elephants (huge downloads)", "mice (tiny messages)"),
            ("Latency", "sensitive (video call, game)", "tolerant (email)"),
            ("Jitter (delay changes)", "intolerant (live audio)", "tolerant (file copy)"),
            ("Lost packets", "must recover all (bank transfer)", "can skip some (live video)"),
            ("Direction", "two-way (chat)", "mostly one-way (streaming)")]
    y = 180
    d.text((100, y), "Requirement", font=font(38, True), fill=NAVY); d.text((620, y), "One extreme", font=font(38, True), fill=ORANGE); d.text((1260, y), "Other extreme", font=font(38, True), fill=TEAL)
    y += 80
    for r in rows:
        d.line([(100, y - 12), (1820, y - 12)], fill=(51, 65, 85), width=2)
        d.text((100, y), r[0], font=font(38, True), fill=INK); d.text((620, y), r[1], font=font(36), fill=INK); d.text((1260, y), r[2], font=font(36), fill=INK)
        y += 120
    box(d, (100, 900, 1820, 1010), "One network has to serve all of these at the same time.", fill=PALE_OR, outline=ORANGE, size=40, bold=True)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO), "Welcome to the course Introduction to Communication Networks. This is lecture one, introduction to networking, and this is video one: why networking is hard. "
      "You don't need any background for this video. Every term will be explained when it first appears.", chapter="Welcome", pause=1.0),
    S(custom("Where this course is going", p_course_map),
      "Here is a map of the whole course. The Internet is built in layers, like floors in a building. "
      "At the bottom, the physical layer moves raw bits over copper, fiber or radio. Above it, the link layer lets machines that share a wire or a WiFi network talk to each other. "
      "Above that, the network layer moves data across the whole world, using IP addresses and routing. Then comes transport, which makes delivery reliable, and finally the application layer, with things like the web and video. "
      "We will climb this building from the bottom up. But first, videos one to four build the foundations: what a network is, how data is shared, and the vocabulary everything else uses."),
]
for i, say in enumerate([
    "To tie everything together, we'll follow one story through the whole course. You open your laptop, type a web address, and press Enter.",
    "Your laptop first talks to the WiFi access point. How several devices share one radio channel without talking over each other is video five.",
    "The access point is connected to a switch, a box that forwards data inside your local network. Videos six and seven explain how a switch learns where everyone is.",
    "Then the data reaches a router, the gateway out of your local network. To get there, your laptop needs an IP address. That's video eight.",
    "Next the data crosses the Internet, hopping from router to router. How routers choose the path is videos twelve to fifteen.",
    "Finally it reaches the web server. And before any of this, your laptop had to turn the name of the website into an address, using a system called DNS, which is videos nine and ten. "
    "Keep this picture in mind. Every video zooms in on one step of this journey."]):
    SCENES.append(S(custom("Our running story", p_story(i)), say))

SCENES += [
    # ---- What is a network
    S(definition("The goal of a network", "Transmit data between end users.", "When you send a WhatsApp message, the network's whole job is to get those bytes from your phone to your friend's phone."),
      "Let's start with the most basic question: what is a network? The lecture gives the ultimate goal in one line: transmitting data between end users. Everything in this course is about doing that well: fast, reliably, cheaply, and securely.", chapter="What is a network?"),
    S(custom("A bird's eye view of a network", p_birdseye(0)),
      "Here is a bird's eye view. Inside the cloud are nodes, drawn as blue circles. Nodes are devices whose job is to pass data along, such as routers and switches. "
      "The lines between them are links: the physical connections, like optical fiber, copper cables, or wireless radio."),
    S(custom("A bird's eye view of a network", p_birdseye(1)),
      "Outside the cloud are the end users, drawn as purple squares. The course also calls them hosts, terminals or stations. These are the laptops, phones and servers that actually create and consume data. "
      "So, three words to remember: nodes, links, and hosts. Hosts sit at the edge, and nodes and links form the inside of the network."),
    S(custom("Network vs distributed system", p_net_vs_ds),
      "The lecture makes one more distinction. The computer network is the infrastructure and technology that carries data between hosts. "
      "The distributed system is the set of hosts that use the network. Notice that the network itself does not produce data. It only carries other people's data, apart from a little control data it uses to manage itself. "
      "In this course, we care about the network: the bottom part of this picture."),
]
SCENES += pause_question(
    "Your phone sends a photo to a friend. In network terms, what is the WiFi router in your home?",
    ["A host", "A node", "A link", "The distributed system"], 1,
    "It passes data along but doesn't create it, so it's a node.",
    "Quick check. Your phone sends a photo to a friend. In network terms, what is the WiFi router in your home? A host, a node, a link, or the distributed system?",
    "The answer is B, a node. The router doesn't create the photo; it only passes it along. Your phone and your friend's phone are the hosts, and the radio connection is a link.")

SCENES += [
    # ---- Video streaming
    S(slide_image(L1, 8, "Simple scenario: a server stores a video, a client wants to watch it, the Internet is in between.", "Why is this hard? Watching a video"),
      "Why is networking fascinating, and hard? The lecture starts with something you do every day: streaming video. A server stores the video, you are the client, and the Internet sits in between. Sounds simple.",
      chapter="Why it's hard: streaming video"),
    S(slide_image(L1, 9, "Users start leaving if the video doesn't start within 2 seconds.", "Why is this hard? Watching a video"),
      "But users are impatient. Measurements found that people start leaving if a video doesn't start playing within about two seconds. So the network has to deliver data fast, and keep delivering it, or you get that spinning wheel."),
    S(custom("DASH: Dynamic Adaptive Streaming over HTTP", p_dash),
      "The standard solution is called DASH, Dynamic Adaptive Streaming over HTTP. The video is cut into short chunks of a few seconds. "
      "Before each chunk, your player asks the server for the next chunk at a bitrate r. Bitrate means how many bits per second the video needs; a higher bitrate means better quality. "
      "If the network seems fast, the player asks for high quality. If it seems slow, it asks for lower quality, so the video doesn't freeze."),
    S(definition("Bandwidth", "How many bits per second a link can carry. Think of it as the width of a pipe.", "A 100 Mbps home connection can carry up to 100 million bits per second.", "Two words you need"),
      "Two words you'll need constantly. Bandwidth is how many bits per second a link can carry. Think of it as the width of a pipe. "
      "The bitrate of the video is how many bits per second the video needs. For smooth playback, the video's bitrate must stay below the available bandwidth."),
    S(slide_image(L1, 13, "Bandwidth changes faster than the sender can adapt.", "Why adapting is hard"),
      "So why is adaptation hard? On a phone, the bandwidth of the wireless link changes all the time: you walk behind a wall, other people start downloading, you switch cell towers. "
      "Sometimes the video's bitrate is far below what the network could carry, and you wonder why quality is low. A second later, bandwidth collapses and the server can't adapt fast enough. "
      "The network is a moving target. That's the lecture's term Quality of Experience, or QoE: the network should give the user the level of performance their application needs."),
    S(slide_image(L1, 14, "Sending 100 GB: sometimes flying the disks is faster than the Internet.", "A surprising measurement"),
      "Here's a surprising chart from the lecture. Researchers compared sending 100 gigabytes of data over the Internet, in green, with copying it onto disks and taking a flight, in yellow. "
      "From Utah to Berlin, the Internet took almost three days. The flight took about fourteen hours. From Georgia to Ljubljana, the Internet needed over a week. "
      "For a few routes the Internet did win, but the point stands: moving big data over the Internet is often much slower than you'd expect."),
]
SCENES += [
    # ---- Only just works
    S(slide_image(L1, 16, "Apps and hardware keep innovating. The core protocols in the middle barely change.", "The Internet only just works"),
      "The lecture says the Internet only just works. It is more important than ever, for banking, video, social media and search, but it is surprisingly fragile: performance is often not optimal, it is not secure, and it is unpredictable. "
      "Look at this picture. On top, applications like YouTube and Facebook innovate constantly. At the bottom, the hardware, the routers and links, also improves constantly. "
      "But in the middle are the Internet protocols, the rules for routing, naming and congestion control, with names like TCP, IP, BGP, DNS and OSPF. That layer is stagnant. It has barely changed in decades. "
      "Everything rests on it, like the old picture of the world resting on elephants standing on a turtle. You'll meet many of these protocols in this course.",
      chapter="The Internet only just works"),
    S(bullets("Wanted: better Internet protocols", [
        "Slow change is finally on the horizon",
        "Progress on old goals, like securing the Internet",
        "Open question: what should future Internet protocols look like?",
        "  To answer it, you first need to understand how today's protocols work. That's this course."]),
      "The good news: change is slowly coming, including real progress on old goals like securing the Internet. And the big open question is what future protocols should look like. "
      "To answer that, you first need to understand how today's protocols work, which is exactly what this course does."),
]
SCENES += [
    # ---- Speed of light
    S(custom("A riddle", p_jlm_ny(0)),
      "Now a riddle from the lecture. How long does light take to travel from Jerusalem to New York? The distance is nine thousand one hundred and sixty-four kilometers, and light travels at three hundred thousand kilometers per second. "
      "Try to work it out before I continue.", chapter="The speed-of-light riddle", pause=4.0),
    S(custom("A riddle", p_jlm_ny(1)),
      "Divide the distance by the speed: nine thousand one hundred and sixty-four divided by three hundred thousand is about zero point zero three zero five five seconds, or thirty point five five milliseconds. A millisecond is one thousandth of a second."),
    S(custom("A riddle", p_jlm_ny(2)),
      "So how long does an Internet packet take? A packet is a small chunk of data, at most a few thousand bytes, that travels through the network on its own. "
      "It can never beat the speed of light, so it takes at least thirty point five five milliseconds. But in practice it takes at least seventy milliseconds. Even inside Israel, it's at least ten milliseconds. Why more than double?"),
]
delay_says = [
    "There are four reasons, and they are four kinds of delay you will use in calculations for the rest of the course. "
    "First, propagation delay: the time for the signal to travel the distance. It's the distance divided by the signal's speed. And in optical fiber, light only travels at about two thirds of its speed in a vacuum. The route is also not a straight line.",
    "Second, transmission delay: the time to push all of the packet's bits onto the link. It's the packet size divided by the link's bandwidth. "
    "Picture cars entering a highway through a toll booth: transmission is how long it takes the whole convoy to get through the booth. Propagation is how long the drive takes after that. A bigger packet, or a slower link, means a longer transmission delay.",
    "Third, processing delay. Each node the packet passes through, which we call a hop, has to read the packet's header and decide where to send it next. That takes a little time at every hop.",
    "Fourth, queueing delay. Many packets compete for the same links. When a link is busy, packets wait in line in the router's memory, in a queue. This is called congestion, and it's the least predictable of the four delays.",
]
delay_says[-1] += (" Important for the exam: these delays are the building blocks of the timing questions that appear on almost every exam, "
                   "such as how long Stop-and-Wait takes to deliver a file. Make sure you can compute each one.")
for k, say in enumerate(delay_says):
    SCENES.append(S(custom("Where does the time go? Four kinds of delay", p_delays(k + 1)), say,
                    exam=("Timing questions (Stop-and-Wait) on almost every exam" if k == 3 else None)))
SCENES += pause_question(
    "You upgrade your home Internet from 10 Mbps to 1000 Mbps. Which delay gets smaller?",
    ["Propagation delay", "Transmission delay", "Neither", "Both"], 1,
    "More bandwidth means bits go onto the wire faster. The distance and the speed of light don't change.",
    "Check yourself. You upgrade your home Internet from ten megabits per second to a thousand. Which delay gets smaller: propagation, transmission, neither, or both?",
    "The answer is B, transmission delay. More bandwidth means the bits go onto the wire faster. But the signal still has to travel the same distance at the same speed, so propagation delay doesn't change. "
    "This is the most common mix-up in the whole course: bandwidth is not speed of travel.")
SCENES += [
    S(custom("Why this matters: a computer waits forever", p_rtt),
      "Why does this matter? The lecture asks: how many cycles does your computer run before it can possibly get a reply from a web server in New York? "
      "A round trip, there and back, takes at least a hundred and forty milliseconds. A typical processor runs at three gigahertz, three billion cycles per second. "
      "Three billion times zero point one four is four hundred and twenty million cycles. For a computer, that is forever."),
    S(bullets("The lesson: communication is asynchronous", [
        "Any reply you receive describes the past",
        "  By the time the answer arrives, things may have changed",
        "Even two directly connected machines: 0.2 ms = 600,000 cycles",
        "So programs must not sit and wait: they send, carry on, and handle the reply when it arrives",
        "Grand challenge: networking at the speed of light"]),
      "The lesson is that communication is fundamentally asynchronous. Any feedback you get from the other side is already out of date by the time it arrives. "
      "Even two machines connected directly by a cable have a delay of about point two milliseconds, which is six hundred thousand cycles. "
      "So networked programs can't just sit and wait. They send, continue working, and handle the reply when it comes. And researchers treat getting closer to the speed of light as a grand challenge."),
]
SCENES += [
    # ---- sizes & diversity
    S(slide_image(L1, 29, "From a home network of 3 devices to an Internet of about 6 billion users.", "Networks come in every size"),
      "Networks come in every size. At one end is a small home or office network: two computers and a printer. At the other end is the Internet: in 2025, about six point one billion users in the world, and eight point seven million in Israel. "
      "That's about seventy-four percent of the world's population, and over ninety-five percent in North America and northern Europe.",
      chapter="Networks of every size"),
    S(definition("Internet of Things (IoT)", "Everyday physical objects with electronics, software, sensors and a network connection, so they can exchange data over the Internet.",
                 "Smart fridges, door locks, thermostats, connected cars, smart streetlights, even tagged cows on a farm.", "Not just computers anymore"),
      "And it's not just computers anymore. The Internet of Things means everyday objects with sensors, software and a network connection: smart fridges, door locks, thermostats, connected cars, even tagged cows. "
      "Each one is uniquely identifiable, but they all work over the same Internet."),
    S(slide_image(L1, 33, "Connected devices: about 14 billion in 2015, about 34 billion in 2025. IoT overtook phones and PCs around 2021.", "IoT growth"),
      "This chart shows how fast this is growing. In 2015 there were about fourteen billion connected devices, and by 2025 about thirty-four billion, roughly ten percent growth every year. "
      "Around 2021, IoT devices, in red, overtook phones, tablets and computers. That means more devices, more traffic, and more variety for the network to handle."),
    S(custom("Every application wants something different", p_requirements),
      "Variety is the real problem. The devices differ: phones, supercomputers, cars, sensors. The network hardware differs: fiber, copper, WiFi cards, routers, telephone switches. "
      "And applications want completely different things. Some transfers are huge, which the lecture calls elephants; others are tiny messages, called mice. "
      "A video call needs low delay, while email doesn't care. Live audio hates jitter, which means delay that keeps changing. A bank transfer can't lose a single packet, while live video can skip a few. "
      "And one network has to serve all of these at the same time. That's why networking is hard."),
]
SCENES += pause_question(
    "Which application is MOST sensitive to delay and jitter?",
    ["Downloading a 50 GB game overnight", "Sending an email", "A live video call", "A weekly backup to the cloud"], 2,
    "Conversation breaks down if delay is high or keeps changing. The others just finish a bit later.",
    "One more check. Which application is most sensitive to delay and jitter: an overnight game download, an email, a live video call, or a weekly cloud backup?",
    "The answer is C, the live video call. If the delay is long, or keeps changing, the conversation breaks down. The download, the email and the backup just finish a little later, and nobody notices.")

SCENES += [
    # ---- wrap-up
    S(bullets("Summary", [
        "A network carries data between hosts, using nodes (routers, switches) and links",
        "Bandwidth = bits per second a link carries. It is NOT how fast a signal travels",
        "Packet delay = propagation + transmission + processing + queueing",
        "A round trip is ages for a computer, so communication is asynchronous",
        "The Internet only just works: apps and hardware innovate, but the core protocols stagnate",
        "Networks range from 3 devices to billions, with very different needs"]),
      "Let's summarize. A network carries data between hosts, using nodes, like routers and switches, connected by links. "
      "Bandwidth is the number of bits per second a link carries, and it is not the speed at which a signal travels. "
      "The delay of a packet is made of four parts: propagation, transmission, processing and queueing. "
      "Even the speed of light makes a round trip take ages for a computer, so communication is asynchronous. "
      "The Internet only just works: applications and hardware keep innovating, but the core protocols barely change. "
      "And networks range from three devices to billions, serving applications with very different needs.", chapter="Summary"),
    S(bullets("Answer from memory before video 2", [
        "1. Name the four kinds of packet delay. Which one does more bandwidth reduce?",
        "2. What's the difference between a host and a node? Give an example of each.",
        "3. Why does a video player use DASH instead of one fixed quality?",
        "Then try the questions under this video on the course website."]),
      "Before you start video two, close your notes and answer these three questions from memory. Saying them out loud works best. "
      "Then try the understanding questions under this video on the course website. "
      "In the next video, we'll compare the two big ideas for building a network: the telephone network's circuit switching, and the Internet's packet switching. See you there."),
]

QUESTIONS = [
    {"q": "What is the ultimate goal of a computer network, according to the lecture?",
     "options": ["To store data safely", "To transmit data between end users", "To run applications for users", "To connect routers to each other"],
     "answer": 1, "explain": "The network's job is to carry data between end users (hosts). It doesn't produce data itself, apart from control messages."},
    {"q": "In a network diagram, which of these is a host (end user)?",
     "options": ["A router", "An optical fiber cable", "A web server", "A switch"],
     "answer": 2, "explain": "Hosts sit at the edge and create or consume data: laptops, phones, servers. Routers and switches are nodes, and cables are links."},
    {"q": "Light travels 300,000 km/s. Jerusalem to New York is 9,164 km. What is the one-way time for light?",
     "options": ["About 3 ms", "About 30.55 ms", "About 70 ms", "About 140 ms"],
     "answer": 1, "explain": "9,164 ÷ 300,000 = 0.03055 s = 30.55 ms. Real packets take at least 70 ms one way, and a round trip takes at least 140 ms."},
    {"q": "A link's bandwidth doubles. What happens to the propagation delay over it?",
     "options": ["It halves", "It doubles", "It stays the same", "It becomes zero"],
     "answer": 2, "explain": "Propagation delay = distance ÷ signal speed. Bandwidth affects transmission delay (packet size ÷ bandwidth), not propagation."},
    {"q": "Which delay depends on how many other packets are competing for the same link?",
     "options": ["Propagation delay", "Transmission delay", "Processing delay", "Queueing delay"],
     "answer": 3, "explain": "When links are busy (congestion), packets wait in router queues. That waiting is queueing delay."},
    {"q": "A 3 GHz computer waits for a 140 ms round trip. About how many cycles pass?",
     "options": ["420 thousand", "4.2 million", "420 million", "42 billion"],
     "answer": 2, "explain": "3,000,000,000 × 0.14 = 420,000,000 cycles. That's why networked programs must be asynchronous."},
    {"q": "In DASH video streaming, who decides the bitrate of the next chunk?",
     "options": ["The server, once at the start", "The client, before every chunk", "The routers along the path", "The user, manually"],
     "answer": 1, "explain": "The client requests each chunk at a bitrate r that it chooses based on how fast the network currently seems."},
    {"q": "Why does the lecture say the Internet 'only just works'?",
     "options": ["Because routers are too slow", "Because applications and hardware innovate, but the core protocols barely change",
                 "Because there are too few users", "Because fiber is slower than light"],
     "answer": 1, "explain": "The protocols in the middle (TCP/IP, BGP, DNS, OSPF...) are stagnant while everything above and below keeps changing, so the Internet is fragile, insecure and unpredictable."},
    {"q": "What is the difference between a computer network and a distributed system?",
     "open": True,
     "explain": "The computer network is the infrastructure and technology that carries data between hosts. The distributed system is the set of hosts that use the network. The network itself doesn't produce data, apart from control data."},
    {"q": "Explain in your own words why communication is 'fundamentally asynchronous'.",
     "open": True,
     "explain": "Even at the speed of light, a reply takes a very long time in computer terms (hundreds of millions of cycles), so any feedback describes the past. Programs can't wait for each answer: they send, continue, and handle replies when they arrive."},
]

EXAM_FOCUS = [
    "The four delays (propagation, transmission, processing, queueing): the base of the timing and Stop-and-Wait questions on almost every exam.",
    "Bandwidth vs propagation: know which delay each one affects.",
]

EXAM_PRACTICE = [
    "Delay and timing parts of the Stop-and-Wait questions: 2017 Moed B, 2019 Moed A, 2020 Moed B (exam folder). These also need later lectures, so come back to them after the transport videos.",
]

CHEATSHEET = [
    "Network = nodes (routers, switches) + links (fiber, copper, radio), carrying data between hosts (end users).",
    "Distributed system = the hosts using the network. The network doesn't create data, apart from control data.",
    "Bandwidth = bits per second a link carries. Bitrate = bits per second an application needs.",
    "Propagation delay = distance ÷ signal speed (about 2/3 of c in fiber).",
    "Transmission delay = packet size ÷ bandwidth.",
    "Processing delay = time per hop to read the header. Queueing delay = time waiting in router buffers (congestion).",
    "Jerusalem to New York: light 30.55 ms; a packet at least 70 ms one way, at least 140 ms round trip, which is 420M cycles at 3 GHz.",
    "DASH: the video is cut into chunks; the client picks bitrate r for each chunk. QoE = the performance the user needs.",
    "Elephants = huge transfers, mice = small messages. Jitter = variation in delay.",
]
