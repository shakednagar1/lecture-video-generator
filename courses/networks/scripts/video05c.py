from engine import *
from PIL import Image, ImageDraw
import math

R4 = "Recitations/Recitation 4.pdf"
E23B = "exam/67594_2023_1_2_1.pdf"
S23B = "exam/exam - solved/Exam 2023B - solution (1).pdf"
E20B = "exam/67594_2020_1_2_1.pdf"
E24A = "exam/67594_2024_2_1_1.pdf"

VIDEO = {
    "id": "v05c-error-detection",
    "number": 5.6,
    "label": "5c",
    "lecture": 2,
    "lecture_title": "Layers + broadcast",
    "title": "Error detection: parity, 2D parity, CRC and Luhn",
    "subtitle": "Why bits get damaged, detection versus correction, the repetition code, parity, 2D parity, CRC division and the Israeli ID check digit",
    "source": "Recitation 4, slides 33-50",
    "recitation": "Recitation 4",
}

GOODBG = (20, 70, 55)

# ---------------- helpers (local) ----------------
def table(d, x, y, colw, rows, size=34, rowh=None, head=PURPLE, colors=None):
    rowh = rowh or int(size * 1.9)
    for r, row in enumerate(rows):
        xx = x
        for c, cell in enumerate(row):
            col = head if r == 0 else (colors[c] if colors else INK)
            text_block(d, (xx + 12, y + 6), str(cell), size, col, bold=(r == 0), maxw=colw[c] - 24, spacing=1.15)
            xx += colw[c]
        y += rowh
        d.line([(x, y - 4), (x + sum(colw), y - 4)], fill=(51, 65, 85), width=2)
    return y

def cell(d, x, y, w, h, txt, fill=CARD, outline=(51, 65, 85), color=INK, size=44, bold=True, width=3):
    d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=width)
    center_text(d, x + w / 2, y + h / 2, str(txt), size, color, bold)

def bitrow(d, x, y, bits, cw=90, flips=(), parity=(), size=48, ch=None):
    ch = ch or cw
    for i, b in enumerate(bits):
        if i in flips:
            cell(d, x + i * cw, y, cw, ch, b, PALE_RE, RED, RED, size, width=4)
        elif i in parity:
            cell(d, x + i * cw, y, cw, ch, b, PALE_PU, PURPLE, PURPLE, size)
        else:
            cell(d, x + i * cw, y, cw, ch, b, CARD, (51, 65, 85), INK, size)
    return x + len(bits) * cw

def grid(d, x0, y0, mat, cs=110, flips=(), mark=(), check=False, fs=50):
    n, m = len(mat), len(mat[0])
    for r in range(n):
        for c in range(m):
            par = (r == n - 1) or (c == m - 1)
            if (r, c) in flips:
                cell(d, x0 + c * cs, y0 + r * cs, cs, cs, mat[r][c], PALE_RE, RED, RED, fs, width=4)
            elif (r, c) in mark:
                cell(d, x0 + c * cs, y0 + r * cs, cs, cs, mat[r][c], GOODBG, GREEN, GREEN, fs, width=5)
            else:
                cell(d, x0 + c * cs, y0 + r * cs, cs, cs, mat[r][c], PALE_PU if par else CARD, PURPLE if par else (51, 65, 85), PURPLE if par else INK, fs)
    badr, badc = [], []
    if check:
        for r in range(n):
            odd = sum(int(v) for v in mat[r]) % 2
            if odd: badr.append(r)
            center_text(d, x0 + m * cs + 70, y0 + r * cs + cs / 2, "ODD" if odd else "ok", 30, RED if odd else GREEN, bool(odd))
        for c in range(m):
            odd = sum(int(mat[r][c]) for r in range(n)) % 2
            if odd: badc.append(c)
            center_text(d, x0 + c * cs + cs / 2, y0 + n * cs + 30, "ODD" if odd else "ok", 30, RED if odd else GREEN, bool(odd))
    return badr, badc

def mat_from(s):
    return [list(r) for r in s.split("/")]

M4 = mat_from("1010/0011/1111/0110")   # 4x4: 3x3 data + parity row/col, even parity

def flipped(mat, cells):
    out = [r[:] for r in mat]
    for r, c in cells:
        out[r][c] = "1" if out[r][c] == "0" else "0"
    return out

def crc_rows(bits, g):
    """long division by XOR: returns list of (offset, result_string)."""
    b = list(map(int, bits)); gg = list(map(int, g)); r = len(g) - 1
    out = []
    for i in range(len(b) - r):
        if b[i]:
            for j in range(len(g)):
                b[i + j] ^= gg[j]
            out.append((i, "".join(map(str, b))))
    return out

# ---------------- diagrams ----------------
def p_noise(step):
    def p(d, im):
        box(d, (80, 400, 400, 560), "Sender", fill=LIGHT, outline=PURPLE, size=44, bold=True)
        box(d, (1520, 400, 1840, 560), "Receiver", fill=PALE_TE, outline=TEAL, size=44, bold=True)
        d.rectangle([520, 380, 1400, 580], fill=(22, 30, 46), outline=ORANGE, width=3)
        center_text(d, 960, 420, "the channel: cable, radio, fibre", 30, ORANGE, True)
        center_text(d, 960, 540, "noise, interference, a nearby microwave oven...", 28, GREY)
        arrow(d, (400, 480), (520, 480), PURPLE, 6)
        arrow(d, (1400, 480), (1520, 480), TEAL, 6)
        bitrow(d, 120, 250, "1011", 70, size=40)
        center_text(d, 260, 220, "bits sent", 28, GREY)
        if step >= 1:
            bitrow(d, 1560, 250, "1001", 70, flips=(2,), size=40)
            center_text(d, 1700, 220, "bits received", 28, GREY)
            star_x = 960
            d.polygon([(star_x - 30, 450), (star_x + 10, 450), (star_x - 10, 490), (star_x + 30, 490), (star_x - 20, 530), (star_x - 5, 495), (star_x - 40, 495)], fill=RED)
            text_block(d, (560, 650), "One bit was flipped on the way: the third bit turned from 1 into 0. The receiver does not know it.", 38, RED, True, maxw=1300)
        if step >= 2:
            box(d, (300, 800, 1620, 960), "Goal 1: DETECT that something is wrong.   Goal 2: CORRECT it, if possible.", fill=PALE_OR, outline=ORANGE, size=40, bold=True)
    return p

def p_detcor(d, im):
    box(d, (100, 200, 930, 700), "", fill=PALE_RE, outline=RED)
    center_text(d, 515, 250, "Error DETECTION", 48, RED, True)
    text_block(d, (140, 320), "We only learn: this packet is damaged.\nWhat then? Throw it away and ask for it again (retransmission).\nCheap: few extra bits.", 36, INK, maxw=750)
    box(d, (990, 200, 1820, 700), "", fill=PALE_TE, outline=TEAL)
    center_text(d, 1405, 250, "Error CORRECTION", 48, TEAL, True)
    text_block(d, (1030, 320), "We work out WHICH bits are wrong and fix them ourselves.\nNo retransmission needed.\nCostlier: more extra bits.", 36, INK, maxw=750)
    box(d, (100, 760, 1820, 940), "Everything in this video adds REDUNDANT bits: extra bits that carry no new information, but let us notice (or fix) changes.", fill=PALE_OR, outline=ORANGE, size=38, bold=True)

def p_overhead(d, im):
    text_block(d, (100, 170), "Redundancy costs space. We measure the cost with the overhead:", 40, INK, maxw=1700)
    bitrow(d, 200, 300, "10110011", 100, size=44)
    bitrow(d, 1000, 300, "01101", 100, parity=range(5), size=44)
    center_text(d, 600, 270, "N original bits", 32, GREY)
    center_text(d, 1250, 270, "redundant bits", 32, PURPLE)
    box(d, (200, 480, 1720, 640), "overhead  =  (actual - original) / original  =  redundant bits / original bits", fill=PALE_PU, outline=PURPLE, size=42, bold=True)
    text_block(d, (200, 700), "Example: 100 original bits and 20 extra bits.\nActual length 120. Overhead = (120 - 100) / 100 = 20 / 100 = 0.2.", 40, INK, maxw=1500)
    text_block(d, (200, 850), "Overhead 2 would mean twice as many extra bits as real data.", 38, ORANGE, True, maxw=1500)

def p_luhn_intro(d, im):
    box(d, (300, 200, 1620, 330), "Teudat Zehut: 9 digits", fill=PALE_PU, outline=PURPLE, size=56, bold=True)
    for i in range(9):
        cell(d, 330 + i * 140, 400, 130, 130, str(i + 1) if i < 8 else "?", PALE_PU if i == 8 else CARD, PURPLE if i == 8 else (51, 65, 85), PURPLE if i == 8 else INK, 60)
    center_text(d, 330 + 4 * 140 + 65, 580, "8 digits chosen by the state", 34, GREY)
    center_text(d, 330 + 8 * 140 + 65, 580, "check digit", 34, PURPLE, True)
    text_block(d, (150, 680), "The last digit is not free. It is computed from the first eight, so a mistyped ID is very likely to be caught when you enter it in a form, before it is ever sent anywhere.", 40, INK, maxw=1620)
    text_block(d, (150, 850), "Same idea as everything else in this video: add a little redundancy, check it on arrival.", 38, TEAL, True, maxw=1620)

DIG = [1, 2, 3, 4, 5, 6, 7, 8]
WGT = [1, 2, 1, 2, 1, 2, 1, 2]
PROD = [a * b for a, b in zip(DIG, WGT)]
RED_ = [v if v < 10 else v // 10 + v % 10 for v in PROD]

def p_luhn(step):
    def p(d, im):
        x0, cw = 420, 150
        labels = ["digits", "weights", "product", "digit sum if > 9"]
        rows = [DIG, WGT, PROD, RED_]
        ys = [220, 340, 460, 580]
        for r in range(min(step + 1, 4)):
            center_text(d, 210, ys[r] + 50, labels[r], 34, ORANGE if r else INK, True)
            for i, v in enumerate(rows[r]):
                hl = (r == 3 and PROD[i] > 9) or (r == 2 and PROD[i] > 9)
                cell(d, x0 + i * cw, ys[r], cw - 10, 100, v, PALE_OR if hl else CARD, ORANGE if hl else (51, 65, 85), ORANGE if hl else INK, 44)
        if step >= 4:
            box(d, (100, 730, 1820, 810), "total = 1+4+3+8+5+3+7+7 = 38     last digit of total = 8", fill=PALE_PU, outline=PURPLE, size=40, bold=True)
        if step >= 5:
            box(d, (100, 840, 1820, 940), "check digit = (10 - 8) mod 10 = 2      full ID: 123456782", fill=GOODBG, outline=GREEN, size=44, bold=True, color=GREEN)
    return p

def p_luhn_check(step):
    def p(d, im):
        ids = "123456782" if step == 0 else "123456792"
        w = [1, 2, 1, 2, 1, 2, 1, 2, 1]
        for i, ch in enumerate(ids):
            bad = step == 1 and i == 6
            cell(d, 330 + i * 140, 220, 130, 120, ch, PALE_RE if bad else CARD, RED if bad else (51, 65, 85), RED if bad else INK, 56)
            center_text(d, 330 + i * 140 + 65, 375, "x" + str(w[i]), 30, GREY)
        if step == 0:
            text_block(d, (150, 470), "The receiver (a web form, a clerk's computer) recomputes: weights 1, 2, 1, 2... over all nine digits, digit sums where needed.\n38 from the first eight, plus the check digit 2 times 1 equals 40.\n40 is a multiple of ten, so the ID passes.", 40, INK, maxw=1620)
            box(d, (150, 800, 1770, 920), "Pass test: the total is divisible by 10", fill=GOODBG, outline=GREEN, size=46, bold=True, color=GREEN)
        else:
            text_block(d, (150, 470), "Someone mistypes the seventh digit: 7 becomes 9. That digit has weight 1, so the total grows by 2: 38 becomes 40, plus the check digit 2 gives 42.\n42 is not a multiple of ten, so the ID is rejected.", 40, INK, maxw=1620)
            box(d, (150, 800, 1770, 920), "Any single wrong digit changes the total, so it is always caught", fill=PALE_RE, outline=RED, size=44, bold=True, color=RED)
    return p

def p_rep(step):
    def p(d, im):
        center_text(d, 760, 190, "3-repetition code: send every bit three times", 38, INK, True)
        # encoder
        send = {0: ("0", "000", "000"), 1: ("0", "000", "010"), 2: ("0", "000", "011"), 3: ("0", "000", "111")}[step]
        box(d, (120, 300, 320, 420), "bit " + send[0], fill=LIGHT, outline=PURPLE, size=44, bold=True)
        arrow(d, (320, 360), (480, 360), PURPLE, 6)
        box(d, (480, 300, 640, 420), "Encoder", fill=PALE_PU, outline=PURPLE, size=34)
        arrow(d, (640, 360), (760, 360), PURPLE, 6)
        bitrow(d, 760, 300, send[1], 90, size=44, ch=120)
        arrow(d, (1040, 360), (1180, 360), ORANGE, 6, label="noise", label_offset=(0, -45))
        fl = tuple(i for i in range(3) if send[1][i] != send[2][i])
        bitrow(d, 1200, 300, send[2], 90, flips=fl, size=44, ch=120)
        msgs = {0: "No error. The receiver sees 000 and decodes 0.",
                1: "One flip: 010. Not a valid codeword. The majority is 0 (two zeros against one 1): CORRECTED to 0.",
                2: "Two flips: 011. Not valid, so the error is DETECTED. But if we correct by majority we get 1: WRONG.",
                3: "Three flips: 111. This is a valid codeword, so the receiver is fooled. NOT detected."}
        col = {0: GREEN, 1: GREEN, 2: ORANGE, 3: RED}[step]
        text_block(d, (120, 500), msgs[step], 40, col, True, maxw=1600)
        # valid codewords table
        center_text(d, 520, 760, "valid codewords", 30, GREY)
        for i, w in enumerate(["000", "111"]):
            cell(d, 360 + i * 170, 800, 160, 80, w, GOODBG, GREEN, GREEN, 42)
        center_text(d, 1250, 760, "invalid words: they sit next to a valid one", 30, GREY)
        for i, w in enumerate(["001", "010", "100", "011", "101", "110"]):
            cell(d, 850 + i * 150, 800, 140, 80, w, CARD, (51, 65, 85), INK if i < 3 else ORANGE, 38)
        d.text((850, 890), "1 away from 000", font=font(26), fill=INK)
        d.text((1300, 890), "1 away from 111", font=font(26), fill=ORANGE)
    return p

def p_rep_cost(d, im):
    bitrow(d, 300, 220, "1011", 110, size=48)
    center_text(d, 740, 190, "N = 4 original bits", 32, GREY)
    arrow(d, (800, 270), (900, 270), ORANGE, 6)
    bitrow(d, 940, 220, "1011", 75, size=36, ch=110)
    bitrow(d, 1250 - 10, 220, "1011", 75, parity=range(4), size=36, ch=110)
    box(d, (300, 420, 1620, 560), "Actual = 3N bits.   Overhead = 3N / N - 1 = 2", fill=PALE_PU, outline=PURPLE, size=48, bold=True)
    text_block(d, (200, 620), "Overhead 2 means: for every real bit we send two extra ones. Two thirds of the link is spent on repetition!", 40, INK, maxw=1500)
    text_block(d, (200, 780), "Can we pay less if we only need to catch ONE flipped bit?", 44, ORANGE, True, maxw=1500)

def p_parity(step):
    def p(d, im):
        data = "1001"
        center_text(d, 760, 185, "Even parity: add one bit so the number of 1s is even", 38, INK, True)
        bitrow(d, 200, 260, data, 110, size=52)
        center_text(d, 420, 235, "data: two 1s", 30, GREY)
        if step >= 1:
            bitrow(d, 640, 260, "0", 110, parity=(0,), size=52)
            center_text(d, 695, 235, "parity bit", 30, PURPLE, True)
            text_block(d, (200, 420), "Two 1s is already even, so the parity bit is 0. Codeword: 10010", 38, INK, maxw=1500)
        if step >= 2:
            center_text(d, 520, 520, "A bit flips on the way:", 34, ORANGE, True)
            bitrow(d, 200, 560, "10110", 110, flips=(2,), parity=(4,), size=52)
            text_block(d, (820, 570), "three 1s: ODD, so ERROR DETECTED. But which bit? Unknown: no correction.", 38, RED, True, maxw=1000)
        if step >= 3:
            center_text(d, 520, 740, "Two bits flip:", 34, ORANGE, True)
            bitrow(d, 200, 780, "11110", 110, flips=(1, 2), parity=(4,), size=52)
            text_block(d, (820, 790), "four 1s: even, looks fine. NOT detected!", 38, RED, True, maxw=1000)
    return p

def p_parity_facts(d, im):
    box(d, (100, 200, 1820, 330), "1D parity: cost = ONE extra bit. Overhead = (N+1)/N - 1 = 1/N", fill=PALE_PU, outline=PURPLE, size=46, bold=True)
    rows = [("Detects", "1 error (in fact any ODD number of flipped bits)", GREEN),
            ("Corrects", "nothing: we know SOMETHING is wrong, not where", RED),
            ("Misses", "any EVEN number of flips (2, 4, ...): the count of 1s stays even", ORANGE)]
    y = 400
    for a, b, c in rows:
        box(d, (100, y, 1820, y + 120), "", fill=CARD, outline=c)
        d.text((140, y + 30), a, font=font(46, True), fill=c)
        d.text((520, y + 35), b, font=font(38), fill=INK)
        y += 150
    text_block(d, (100, 880), "Where the bit sits is only a convention: the slide puts it first, the exam puts it last.", 34, GREY, maxw=1700)

def p_2d(step):
    def p(d, im):
        mat = M4
        if step == 0:
            text_block(d, (100, 170), "Arrange the data in a rectangle (i rows, j columns). Add a parity bit to every row and every column, plus one corner bit.", 38, INK, maxw=1700)
            grid(d, 300, 330, mat, 120)
            center_text(d, 300 + 3 * 120 + 60, 300, "row parities", 30, PURPLE, True)
            center_text(d, 160, 330 + 3 * 120 + 60, "column\nparities", 30, PURPLE, True)
            text_block(d, (1000, 400), "Data: 3 by 3 = 9 bits.\nExtra bits: 3 + 3 + 1 = 7.\nEven parity: every row and every column holds an even number of 1s.", 38, INK, maxw=800)
        elif step == 1:
            text_block(d, (100, 170), "Total length i x j + i + j + 1 bits (data rectangle, plus row bits, column bits and the corner).", 38, INK, maxw=1700)
            grid(d, 300, 330, mat, 120, check=True)
            text_block(d, (1100, 400), "Receiver checks all four rows and all four columns: every one is even. Nothing wrong.", 38, GREEN, True, maxw=700)
        elif step == 2:
            r = flipped(mat, [(1, 1)])
            text_block(d, (100, 170), "One bit flips in transit (red).", 40, RED, True, maxw=1700)
            grid(d, 300, 330, r, 120, flips=[(1, 1)], check=True)
            text_block(d, (1100, 400), "Row 2 is ODD and column 2 is ODD. The error must sit where they cross.", 38, ORANGE, True, maxw=700)
        elif step == 3:
            r = flipped(mat, [(1, 1)])
            text_block(d, (100, 170), "Flip that bit back: the packet is repaired.", 40, GREEN, True, maxw=1700)
            grid(d, 300, 330, mat, 120, mark=[(1, 1)], check=True)
            text_block(d, (1100, 400), "Single-bit errors are detected AND corrected, even when the flipped bit is a parity bit: it still sits where an odd row meets an odd column.", 36, GREEN, True, maxw=700)
    return p

def p_2d_err(kind):
    def p(d, im):
        if kind == "two_same_row":
            fl = [(0, 0), (0, 1)]
            msg = ("Two errors in ONE row: columns 1 and 2 are odd, but no row is odd. Detected, but we cannot tell which row: NOT correctable.", ORANGE)
        elif kind == "two_diff":
            fl = [(0, 0), (1, 1)]
            msg = ("Two errors in different rows and columns: rows 1, 2 and columns 1, 2 are odd. Four crossings are possible: (1,1) (2,2) or (1,2) (2,1). Detected, NOT correctable.", ORANGE)
        else:
            fl = [(0, 0), (0, 2), (2, 0), (2, 2)]
            msg = ("Four errors at the corners of a rectangle: every row and every column has two flips, so all parities stay even. NOT detected!", RED)
        r = flipped(M4, fl)
        grid(d, 220, 200, r, 110, flips=fl, check=True)
        text_block(d, (1000, 230), msg[0], 38, msg[1], True, maxw=800)
    return p

def p_2d_proof(d, im):
    text_block(d, (100, 170), "Why every 1, 2 or 3-bit error is detected:", 44, PURPLE, True, maxw=1700)
    items = [("1 error", "its row and its column are odd.", GREEN),
             ("2 errors", "same row: two columns turn odd. Same column: two rows turn odd. Otherwise: two rows AND two columns.", GREEN),
             ("3 errors", "split among rows as 3, or 2+1, or 1+1+1: some row always gets an ODD number of flips, so it breaks.", GREEN),
             ("4 errors", "can cancel out: the corners of a rectangle give two flips in each of two rows and two columns.", RED)]
    y = 270
    for a, b, c in items:
        box(d, (100, y, 1820, y + 150), "", fill=CARD, outline=c)
        d.text((140, y + 20), a, font=font(42, True), fill=c)
        text_block(d, (460, y + 18), b, 34, INK, maxw=1300)
        y += 175

def p_summary_table(d, im):
    rows = [("Code", "Overhead", "Corrects", "Detects"),
            ("Repetition (3 times)", "2", "1", "2"),
            ("1D parity", "1/N", "0", "1"),
            ("2D parity", "(i + j + 1)/N", "1", "3")]
    y = 220
    colw = [640, 420, 320, 320]
    for r, row in enumerate(rows):
        x = 200
        for c, v in enumerate(row):
            col = PURPLE if r == 0 else [INK, ORANGE, GREEN, TEAL][c]
            d.text((x + 10, y), v, font=font(44, True if (r == 0 or c == 0) else False), fill=col)
            x += colw[c]
        y += 110
        d.line([(200, y - 14), (200 + sum(colw), y - 14)], fill=(51, 65, 85), width=2)
    text_block(d, (200, 700), "N = number of data bits. 'Corrects' and 'Detects' are guarantees for the worst case. The repetition code can correct 1 OR detect 2: it cannot do both on the same packet.", 36, GREY, maxw=1500)

def p_overhead100(d, im):
    text_block(d, (100, 170), "Question from the slides: overhead of 2D parity for a 100-bit packet, a 10 by 10 square?", 40, INK, maxw=1700)
    box(d, (200, 330, 1720, 430), "Actual = 10 x 10 + 10 + 10 + 1 = 121 bits", fill=PALE_PU, outline=PURPLE, size=44, bold=True)
    box(d, (200, 470, 1720, 570), "Overhead = (121 - 100) / 100 = 21 / 100 = 0.21", fill=GOODBG, outline=GREEN, size=48, bold=True, color=GREEN)
    text_block(d, (200, 640), "Compare for 100 data bits:\n3-repetition: overhead 2, that is 200 extra bits.\n1D parity: 1 extra bit, overhead 0.01.\n2D parity: 21 extra bits, overhead 0.21.", 40, INK, maxw=1500)

def p_crc_flow(d, im):
    steps = ["Data D\n1101", "Append r zero bits\n1101 000", "Divide by G\n(XOR long division)", "Remainder R\n001", "Send D then R\n1101 001"]
    x = 90
    for i, s in enumerate(steps):
        fill = [CARD, PALE_PU, PALE_OR, PALE_TE, GOODBG][i]
        box(d, (x, 260, x + 300, 420), s, fill=fill, outline=PURPLE, size=32, bold=True)
        if i < 4:
            arrow(d, (x + 305, 340), (x + 355, 340), PURPLE, 5, head=16)
        x += 360
    box(d, (90, 520, 1830, 650), "Receiver: divide everything it received (D and R) by the same G. Remainder 0: accept. Remainder not 0: corruption detected.", fill=PALE_TE, outline=TEAL, size=38, bold=True)
    text_block(d, (90, 720), "r = number of CRC bits = degree of the generator G. Both sides must agree on G in advance. The CRC bits are overhead of r bits.", 38, INK, maxw=1700)
    text_block(d, (90, 840), "Treat the bits as one long binary number (a polynomial over GF(2)) and look at the remainder after dividing by G.", 38, GREY, maxw=1700)

def p_crc_poly(d, im):
    text_block(d, (100, 170), "A bit string is a polynomial: each bit is the coefficient of a power of x.", 40, INK, maxw=1700)
    for i, b in enumerate("1011"):
        cell(d, 500 + i * 160, 300, 150, 110, b, PALE_PU, PURPLE, PURPLE, 56)
    for i, t in enumerate(["x cubed", "x squared", "x", "1"]):
        center_text(d, 575 + i * 160, 450, t, 30, GREY)
    box(d, (300, 520, 1620, 620), "G(x) = x^3 + x + 1   corresponds to   G = 1011", fill=PALE_PU, outline=PURPLE, size=48, bold=True)
    text_block(d, (200, 650), "Degree 3, so r = 3 check bits.\nGF(2) arithmetic = ordinary binary arithmetic with NO carries: 0+0=0, 0+1=1, 1+1=0.\nAddition and subtraction are both XOR.", 40, INK, maxw=1500)
    text_block(d, (200, 925), "D x x cubed just means: shift D left by 3 places, i.e. append 000.", 36, TEAL, True, maxw=1500)

def p_div(bits, g, upto, label):
    rows = crc_rows(bits, g)
    n = len(bits)
    def p(d, im):
        sz, x0, y = 52, 560, 215
        fm = font(sz, True, mono=True)
        mw = fm.getlength('0')
        center_text(d, 260, 250, label, 34, GREY, True)
        d.text((x0, y), bits, font=fm, fill=INK)
        d.text((x0 + n * mw + 30, y), "<- " + ("dividend, G = " + g), font=font(32), fill=GREY)
        y += 78
        for k, (off, res) in enumerate(rows[:upto]):
            d.text((x0 + off * mw, y), g, font=fm, fill=ORANGE)
            d.text((x0 + n * mw + 30, y), f"XOR G at position {off + 1}", font=font(32), fill=ORANGE)
            y += 62
            d.line([(x0, y + 2), (x0 + n * mw - 4, y + 2)], fill=GREY, width=3)
            y += 12
            last = k == len(rows) - 1 and upto >= len(rows)
            d.text((x0, y), res, font=fm, fill=GREEN if last else INK)
            if last:
                rem = res[-(len(g) - 1):]
                d.rectangle([x0 + (n - len(rem)) * mw - 4, y - 4, x0 + n * mw, y + 66], outline=(GREEN if set(rem) != {"0"} or label.startswith("Receiver") else RED), width=4)
                d.text((x0 + n * mw + 30, y + 6), f"remainder = {rem}", font=font(36, True), fill=GREEN)
            y += 74
    return p

def p_crc_checks(d, im):
    rows = [("1101001", "none (sent)", "000", "accept", GREEN),
            ("1101000", "last bit flipped (slide)", "001", "ERROR found", RED),
            ("1001001", "second bit flipped", "111", "ERROR found", RED),
            ("1100001", "fourth bit flipped", "011", "ERROR found", RED),
            ("1010001", "three bits in a row flipped", "010", "ERROR found", RED),
            ("0110001", "error pattern equals G shifted", "000", "MISSED", ORANGE)]
    d.text((100, 200), "Received", font=font(32, True), fill=PURPLE); d.text((480, 200), "What happened", font=font(32, True), fill=PURPLE)
    d.text((1160, 200), "Remainder by 1011", font=font(32, True), fill=PURPLE); d.text((1560, 200), "Verdict", font=font(32, True), fill=PURPLE)
    y = 260
    for a, b, c, e, col in rows:
        d.text((100, y), a, font=font(40, True, mono=True), fill=INK)
        d.text((480, y + 4), b, font=font(34), fill=INK)
        d.text((1250, y), c, font=font(40, True, mono=True), fill=col)
        d.text((1560, y + 4), e, font=font(34, True), fill=col)
        d.line([(100, y + 66), (1820, y + 66)], fill=(51, 65, 85), width=2)
        y += 90
    text_block(d, (100, 830), "Every single-bit flip gives a nonzero remainder. The last row is a rare pattern that is an exact multiple of G: the only kind of error a CRC cannot see.", 34, GREY, maxw=1700)

def p_crc_power(d, im):
    box(d, (100, 190, 1820, 310), "A CRC with r check bits misses a random error with probability about 2^-r", fill=PALE_PU, outline=PURPLE, size=44, bold=True)
    rows = [("r = 3", "1 in 8", "our toy example"),
            ("r = 16", "1 in 65,536", "common in small links"),
            ("r = 32 (CRC-32)", "1 in about 4.3 billion", "Ethernet")]
    y = 370
    for a, b, c in rows:
        box(d, (100, y, 1820, y + 110), "", fill=CARD, outline=(51, 65, 85))
        d.text((140, y + 28), a, font=font(40, True), fill=ORANGE); d.text((650, y + 28), b, font=font(40), fill=INK); d.text((1250, y + 32), c, font=font(34), fill=GREY)
        y += 135
    text_block(d, (100, 790), "Beyond the slides: with a well-chosen G, a CRC also catches EVERY single-bit error and every burst of up to r bits in a row, which is the typical kind of damage on a real link.", 36, TEAL, maxw=1700)

def p_exam_q(step):
    def p(d, im):
        parts = [("1.  3-Repetition code", "1 0 1", [list("101")], {1}, "Valid codewords are 000 and 111. 101 is one flip away from 111 only (the middle bit). Error exists, fixable: majority is 1, so the original was 1 1 1.", GREEN),
                 ("2.  Parity bit", "1 0 1 0 | 1", [list("10101")], {4}, "Count the 1s in the whole word: three. Odd, but even parity needs an even count. Error exists, but NOT fixable: any of the five bits could be the wrong one.", ORANGE)]
        if step < 2:
            t, w, mats, par, msg, col = parts[step]
            center_text(d, 800, 215, t + "   (2 points)  assume at most ONE error", 38, PURPLE, True)
            bits = w.replace(" ", "").replace("|", "")
            fl = (1,) if step == 0 else ()
            bitrow(d, 960 - len(bits) * 60, 300, bits, 120, flips=fl, parity=((4,) if step == 1 else ()), size=56)
            text_block(d, (200, 520), msg, 42, col, True, maxw=1500)
            if step == 0:
                text_block(d, (200, 760), "Corrected word: 1 1 1", 46, GREEN, True)
                bitrow(d, 960 - 150, 830, "111", 100, size=50)
        else:
            center_text(d, 960, 215, "3.  2D parity   (2 points)   grey = parity bits", 40, PURPLE, True)
            m = mat_from("001/011/110")
            br, bc = grid(d, 150, 280, m, 110, check=True, fs=52)
            text_block(d, (700, 290), "Rows: row 1 is 0 0 | 1 = ODD. Rows 2 and 3 are even.\nColumns: column 1 is 0, 0, 1 = ODD. Columns 2, 3 are even.\nCrossing of row 1 and column 1: the top-left bit.", 38, INK, maxw=1100)
            text_block(d, (700, 560), "Corrected grid:", 40, GREEN, True)
            grid(d, 700, 620, mat_from("101/011/110"), 100, mark=[(0, 0)], fs=48)
    return p

def p_exam2020(step):
    def p(d, im):
        items = [("(a) 1 point: how does 2D parity work?", "Arrange the bits in a rectangle and add an even-parity bit to every row and every column. The receiver recomputes all parities: any odd row or column shows an error.", INK),
                 ("(b) 2 points: how many errors is it GUARANTEED to detect? Show a case where more is not detected.", "Three. All 1, 2 and 3-bit errors are caught. Four flips at the corners of a rectangle are not: every affected row and column gets two flips, so all parities stay even.", GREEN),
                 ("(c) 2 points: how many errors is it GUARANTEED to correct? Show a case where more cannot be corrected.", "One. The odd row and odd column point at one bit. With two flips (say in different rows and columns) there are four possible crossings, so we cannot tell which pair flipped; two flips in one row do not even tell us the row.", TEAL)]
        t, a, c = items[step]
        text_block(d, (120, 230), t, 40, PURPLE, True, maxw=1400)
        text_block(d, (120, 450), a, 40, c, maxw=1600)
        text_block(d, (120, 860), "My answers, derived from the slides. The folder holds no official solution for this exam.", 28, GREY, italic=True)
    return p

def p_exam2024(d, im):
    text_block(d, (100, 190), "2024 Moed A, Question 2 part A: Stop-and-Wait where the sender may attach 2D parity (M extra bytes) to each packet.", 36, INK, maxw=1150)
    box(d, (100, 330, 1820, 440), "Damage model: no bit damaged 1 - p;  exactly one bit 2p/3;  exactly two bits p/3;  more than two: 0", fill=CARD, outline=(51, 65, 85), size=36)
    box(d, (100, 470, 1820, 590), "WITHOUT 2D parity: the packet gets through only if no bit is damaged: success probability 1 - p", fill=PALE_RE, outline=RED, size=38)
    box(d, (100, 620, 1820, 780), "WITH 2D parity: no damage: fine.  One bit: CORRECTED, fine.  Two bits: DETECTED, so the receiver stays silent and the sender times out and retransmits.\nSuccess probability = (1 - p) + 2p/3 = 1 - p/3", fill=GOODBG, outline=GREEN, size=36, color=GREEN, bold=True)
    text_block(d, (100, 820), "Price: M extra bytes on every transmission (they always arrive undamaged, and there are no NACKs: a bad packet is just dropped). The goodput formulas belong to the Stop-and-Wait video; here the error-coding facts decide the model. Derived by me from the exam text; no official solution is in the folder.", 32, GREY, maxw=1700)

# ---------------- scenes ----------------
S = Scene
SCENES = [
    S(title_card(VIDEO),
      "This is video five C, the last part of recitation four. In the first half you learned how machines share one wire. This half is about what happens when the data arrives damaged. "
      "It is all about error detection: parity, two dimensional parity, C R C, and the check digit of the Israeli I D number.",
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Layer: link layer, just above the physical wires and radio",
        "Previous video (5b): CSMA/CD, Ethernet and WiFi, how nodes share a medium",
        "Hook: your laptop opens a web page over WiFi. A bit gets flipped by interference. Does anyone notice?",
        "Next video (5d): calculations practice"]),
      "Remember our running story: your laptop opens a web page. The data crosses WiFi, a cable, a switch. Radio is noisy, so now and then a one turns into a zero. Does anyone notice? "
      "That is today's question. We are still at the link layer. In video five B we saw how nodes share a medium. Here we see how the receiver checks that what arrived is what was sent. Video five D will then practise calculations."),
    S(custom("What you need first", p_noise(0)),
      "First, three simple ideas. A bit is a zero or a one, and every packet, photo or web page is just a long string of bits. "
      "The sender transmits them over a channel, which could be a copper cable, a fibre or radio waves. And we assume the receiver gets bits out the other end.",
      chapter="What you need first"),
    S(custom("Why do errors happen?", p_noise(1)),
      "But channels are imperfect. Noise, interference from other devices, weak signals: all can flip a bit. A one arrives as a zero, or the other way round. "
      "We call that a bit error, or a bit flip. In this video we assume a simple model: bits can be flipped, but nothing is added or lost. "
      "The receiver sees a packet that is just a string of bits, with no mark saying which ones are wrong."),
    S(custom("Two goals", p_noise(2)),
      "The lecture sets two tasks for any packet we receive. The first: detect that corruption occurred. The second: recover from it, which is called error correction, if that is possible. "
      "Let us see how these differ."),
    S(custom("Detection vs correction", p_detcor),
      "Detection only tells you that the packet is damaged. Then the usual reaction is to throw it away and ask for it again; that is retransmission, which a later lecture builds on. "
      "Correction goes further: it works out which bits are wrong and repairs them, with no retransmission. "
      "The trick behind both is redundancy: we add extra bits that carry no new information, but let us notice changes. Plain data cannot do this, because any string of bits is a possible message."),
    S(custom("The cost: overhead", p_overhead),
      "Redundancy costs space, so the slide asks: what would be the cost? We measure it with the overhead. Overhead is the actual length minus the original length, divided by the original length. "
      "That equals the number of redundant bits divided by the number of original bits. For example, a hundred data bits plus twenty extra bits is overhead zero point two. "
      "Keep this formula. Every code we meet has its own overhead, and we will compare them at the end."),
    # ---- Luhn
    S(custom("Teudat Zehut: a check digit", p_luhn_intro),
      "Before the packet codes, the recitation shows a code you meet in daily life: the Israeli identity number, the Teudat Zehut. It has nine digits. The first eight are chosen by the state. "
      "The ninth, the last, is a check digit. It is computed from the other eight, so it is redundant, and that is exactly what lets a website or a clerk notice a typing mistake.",
      chapter="Luhn: the Israeli ID"),
    S(slide_image(R4, 36, "The slide gives the algorithm as code (Luhn). We trace it by hand next.", "Teudat Zehut: the code on the slide"),
      "This slide shows the algorithm as Python code. This is called the Luhn algorithm. Read it in five steps. "
      "One: write the number with eight digits, adding leading zeros if it is shorter. Two: multiply the digits alternately by one and by two, starting with one. "
      "Three: if a product has two digits, add its digits together. Four: add up everything. Five: the check digit is ten minus the last digit of the total, and if that gives ten, take zero. "
      "In symbols: ten minus total mod ten, all mod ten. Let us run it by hand."),
]
for k, say in enumerate([
    "Take the first eight digits one two three four five six seven eight. These are our digits.",
    "The weights alternate one, two, one, two. The first digit is multiplied by one, the second by two, and so on.",
    "The products are: one, four, three, eight, five, twelve, seven, sixteen. Two of them, twelve and sixteen, have two digits.",
    "Replace each two digit product by the sum of its digits: twelve becomes one plus two, which is three. Sixteen becomes one plus six, which is seven. The row is now one, four, three, eight, five, three, seven, seven.",
    "Add them up: one plus four plus three plus eight plus five plus three plus seven plus seven equals thirty eight. The last digit of the total is eight.",
    "The check digit is ten minus eight, which is two. So the full I D is one two three four five six seven eight two. The extra mod ten matters when the total ends in zero: ten minus zero is ten, and mod ten turns it into zero."]):
    SCENES.append(S(custom("Luhn by hand: 12345678", p_luhn(k)), say))
SCENES += [
    S(custom("Checking an ID", p_luhn_check(0)),
      "Now the receiver side. It repeats the calculation over all nine digits, with the check digit weighted by one. The total is forty, and a multiple of ten passes."),
    S(custom("A typo is caught", p_luhn_check(1)),
      "If someone mistypes one digit, the total changes, and it no longer ends in zero, so the ID is rejected. "
      "Because the multiplication by one or two followed by the digit sum maps different digits to different values, every single wrong digit is caught. This goes beyond the slide: most swaps of two neighbouring digits are also caught, with the one exception of zero and nine. "
      "Credit card numbers use the same trick. Notice what Luhn can do: detect, but not say which digit is wrong. And it has only ten possible check values, so some bigger errors slip through."),
]
SCENES += pause_question(
    "Compute the check digit for the seven-digit number 2468135 (pad to eight digits: 02468135).",
    ["3", "5", "7", "0"], 1,
    "Products: 0, 4, 4, 12->3, 8, 2, 3, 10->1. Sum 25, last digit 5, check = 10 - 5 = 5.",
    "Your turn. Compute the check digit for the number two four six eight one three five. It has seven digits, so pad a zero in front: zero two four six eight one three five. Weights one, two, one, two and so on.",
    "The answer is five. The products are zero, four, four, twelve, eight, two, three and ten. Twelve becomes three and ten becomes one. The total is twenty five, whose last digit is five, so the check digit is ten minus five, which is five.")
SCENES += [
    # ---- repetition
    S(custom("The repetition code", p_rep(0)),
      "Now to packets. Before smart ideas, the simplest one: the repetition code. Send every bit three times. Zero becomes zero zero zero, one becomes one one one. "
      "The only valid words, called codewords, are zero zero zero and one one one. The other six three bit words are not allowed.",
      chapter="Repetition code and 1D parity"),
    S(custom("One flip: corrected", p_rep(1)),
      "Suppose the channel flips one bit, and zero zero zero arrives as zero one zero. This is not a valid codeword, so we know there is an error. "
      "And it is only one step from zero zero zero but two steps from one one one, so the most likely original is zero. Take a majority vote: two zeros against one one. That corrects the error."),
    S(custom("Two flips", p_rep(2)),
      "What if two bits flip? Zero zero zero arrives as zero one one. Again it is not valid, so we detect an error. But the majority vote now says one, which is wrong. "
      "So the code can correct one error, or detect two errors, but not both at once. If you decide to correct, a double error fools you. If you only detect, you notice both."),
    S(custom("Three flips", p_rep(3)),
      "With three flips, zero zero zero becomes one one one. That is a valid codeword, so the receiver is fooled: it sees no error at all. "
      "That is the summary on the slide: the three repetition code corrects one error and detects two.",
      ),
    S(custom("What does it cost?", p_rep_cost),
      "And the cost? Tripling a packet changes its size from N bits to three N bits. The overhead is three N over N, minus one, which is two. "
      "So two thirds of everything we send is repetition. Quite expensive! The slide asks: can we reduce those two N extra bits, if we are guaranteed that at most one bit is corrupted? The answer: bit arithmetic to the rescue."),
    S(slide_image(R4, 41, "1D parity slide: the parity bit is shown in front. #Detects = 1, #Corrects = 0, overhead 1/N.", "1D parity: the slide"),
      "Here is the idea of one dimensional parity, or bit parity. Add one single bit that says whether the number of ones is odd or even. "
      "On the slide, one zero zero one has two ones, which is even, so the parity bit is zero. Zero zero zero one has one one, so the parity bit is one and the total becomes even. "
      "The receiver counts the ones. If the count is no longer even, something changed."),
    S(custom("Parity step by step", p_parity(1)),
      "In our own picture we put the parity bit at the end, as the exam does. The rule, called even parity, is: choose the extra bit so that the total number of ones is even. For one zero zero one, the number of ones is two, so the parity bit is zero. The codeword is one zero zero one zero."),
    S(custom("One flipped bit", p_parity(2)),
      "Now a bit flips on the way. The word one zero one one zero has three ones: odd. The receiver knows the packet is wrong. "
      "But which bit? Any of the five could be the culprit, so there is no way to fix it. Parity detects one error and corrects nothing.",
      ),
    S(custom("Two flipped bits", p_parity(3)),
      "And the weakness: if two bits flip, the number of ones is again even, and the receiver is happy. Parity misses every even number of flips. "
      "The slide puts it this way: the assumption that only one bit can change does not hold in practice. What happens when two bits change? Detection fails."),
    S(custom("1D parity: the facts", p_parity_facts),
      "The cost is a single bit per packet, so the overhead is one over N, very cheap. It detects one error, and really any odd number, corrects zero, and misses any even number. "
      "To overcome this, the lecture uses two dimensional parity."),
]
SCENES += pause_question(
    "Even parity is used. The receiver gets the word 1 1 1 1 0 (last bit = parity bit). What can it conclude?",
    ["No error happened", "An odd number of bits flipped", "Either no error, or an even number of bits flipped", "Exactly one error, in the last bit"], 2,
    "Four ones: even, so the check passes. But 2 or 4 flips would also pass.",
    "Quick check. Even parity is used and the receiver gets one one one one zero. The last bit is the parity bit. What can it conclude? A, no error happened. B, an odd number of bits flipped. C, either no error or an even number of flips. D, exactly one error in the last bit.",
    "The answer is C. There are four ones, which is even, so the check passes. That is consistent with no error, but also with two or four flips. Parity can never prove that the data is fine.")
SCENES += [
    # ---- 2D parity
    S(custom("2D parity: the layout", p_2d(0)),
      "Two dimensional parity arranges the data in a rectangle with i rows and j columns. Then it adds a parity bit for every row and for every column. "
      "In the drawing the purple bits are the parity bits: three data rows and three data columns, plus one corner bit. Every row and every column now has an even number of ones.",
      chapter="2D parity"),
    S(slide_image(R4, 43, "2D parity layout: i x j data, i + j parity bits, plus one corner bit.", "2D parity: the slide"),
      "This is the slide's version. The data d one one up to d i j, is extended by one extra column and one extra row. "
      "So the packet has i times j plus i plus j plus one bits. For our three by three data, that is nine plus three plus three plus one, which is sixteen."),
    S(custom("The receiver checks every row and column", p_2d(1)),
      "The receiver arranges what it got into the same rectangle and checks all rows and all columns. If everything is even, no error is reported."),
    S(custom("One error: found", p_2d(2)),
      "Now one bit flips, shown in red. Row two now has an odd number of ones, and column two too. The only bit that lies in both is the red one. So we do not just detect the error, we know where it is.",
      exam="2D parity: detect and correct (2020 Moed B Q4.4, 2023 Moed B Q4)"),
    S(custom("One error: fixed", p_2d(3)),
      "To correct, flip that bit back. That is the key advantage over one dimensional parity. This works even when the flipped bit is one of the parity bits, the corner included: it too sits where an odd row meets an odd column of the full grid."),
    S(slide_image(R4, 44, "Top: one flip, found at the crossing. Bottom: three flips, detected, not pinpointed.", "2D parity: slide example"),
      "This slide shows the encoder and a received block. In the top example one bit flips, here a parity bit. Its row and its column both turn odd, and the receiver can pinpoint it. In the bottom example, three bits flip. The receiver still sees odd rows and columns, so the damage is detected, but they no longer point at a single bit."),
    S(slide_image(R4, 46, "Odd row and odd column cross at the bad bit. dimension/2 = 1 bit (2 dimensions).", "2D parity: recovering"),
      "The slide asks: can we recover lost data? Yes. How much? A single bit. The red dashed lines show the odd row and odd column meeting at the wrong bit. "
      "The slide says we can recover dimension divided by two bits, and in our case that is one. In plain words: with two dimensions, rows and columns, you can correct one bit. Remember: one flipped bit can be corrected."),
    S(slide_image(R4, 45, "All 1-bit, 2-bit and 3-bit errors are detected, some 4-bit errors are not.", "2D parity: how many errors are detected?"),
      "How many errors can be detected? All one bit, two bit and three bit errors. Some four bit errors go undetected, like the one on this slide, a rectangle of flipped bits.",
      exam="Max errors detected (3), 4-bit counterexample: 2020 Moed B Q4.4"),
    S(custom("Why 1, 2, 3 are always caught", p_2d_proof),
      "Why? One error breaks its row and its column. Two errors in the same row break two columns; in the same column, two rows; otherwise two rows and two columns. "
      "Three errors cannot be spread over rows so that every row gets an even number: three splits as three, two plus one, or one plus one plus one, and each has an odd part. So some row breaks. Four errors can cancel, as we see next."),
    S(custom("Four errors that cancel", p_2d_err("rect")),
      "Here are four flips at the corners of a rectangle. Each of the two rows has two flips, each of the two columns has two flips. Two flips keep parity even, so every row and column still looks fine. Undetected! This is exactly what the exam asks you to show."),
    S(custom("Two errors: detected, not fixed", p_2d_err("two_diff")),
      "Two errors cannot be corrected. Suppose they are in different rows and different columns. Two rows and two columns are odd, which gives four crossings. We cannot tell if the errors are the main diagonal or the other one. So: detected, not corrected."),
    S(custom("Two errors in one row", p_2d_err("two_same_row")),
      "If both errors are in one row, two columns are odd but no row is odd. We know two columns are wrong, but not in which row. Again, detected but not correctable. "
      "A warning: with three or more errors the receiver might wrongly 'correct' a good bit, because correction assumes at most one error."),
    S(custom("Cost of 2D parity", p_overhead100),
      "Now the slide's question: what is the overhead for a hundred bit packet, ten by ten? The packet becomes ten times ten plus ten plus ten plus one, which is a hundred and twenty one bits. "
      "Overhead is a hundred and twenty one minus a hundred, over a hundred: zero point two one. In general it is i plus j plus one over i times j, which gets small for big rectangles."),
]
SCENES += pause_question(
    "In a 3x3 data block with row, column and corner parity (16 bits total), after transmission row 3 and column 2 are odd, all others even. What is the situation?",
    ["The bit at row 3, column 2 flipped: it can be corrected", "Two bits flipped, not correctable", "The corner bit is wrong", "No error"], 0,
    "One odd row and one odd column cross at one bit. Flip it back.",
    "Another check. In a three by three data block with row, column and corner parity, row three and column two are odd, and all other rows and columns are even. What is going on? A, the bit at row three, column two flipped, and can be corrected. B, two bits flipped. C, the corner bit is wrong. D, no error.",
    "The answer is A. One odd row and one odd column cross in exactly one place, and the single flipped bit is there. Flip it back to repair the packet.")
SCENES += [
    # ---- summary table
    S(custom("The three codes compared", p_summary_table),
      "Here is the slide's summary table. The repetition code: overhead two, corrects one, detects two. One dimensional parity: overhead one over N, corrects none, detects one. "
      "Two dimensional parity: overhead i plus j plus one over N, corrects one, detects three. "
      "The trade-off is clear: more extra bits buy stronger protection. Important for the exam: you must be able to say, for each of these codes, how many errors it detects and corrects, and show examples that break it.",
      chapter="The three codes compared", exam="Detect / correct limits of each code: 2020B, 2023B, 2024A"),
    S(slide_image(R4, 48, "Summary slide: overhead, #corrects, #detects for each code.", "Summary: the slide"),
      "This is the original slide. Be careful with the words: detects and corrects are worst case guarantees, for the largest number of flipped bits the code always handles."),
    # ---- CRC
    S(custom("CRC: the idea", p_crc_flow),
      "The codes so far are simple but weak. Real networks use the cyclic redundancy check, C R C. Ethernet uses C R C thirty two: a thirty two bit check value at the end of every frame. "
      "A C R C with r check bits adds r bits of overhead, and fails to notice an error with probability only about two to the power minus r. "
      "The idea: treat the packet bits as one huge binary number and divide it by a fixed number, the generator. The remainder is the C R C. The sender appends it; the receiver divides again and expects remainder zero.",
      chapter="CRC"),
    S(custom("Bits as a polynomial", p_crc_poly),
      "The slide writes the generator as a polynomial: G of x equals x cubed plus x plus one, which is the bit string one zero one one. "
      "The arithmetic is called G F two, which is simply binary with no carries: one plus one is zero. So addition and subtraction are both X O R. "
      "The degree of G is three, so we will add r equals three check bits. Multiplying the data by x cubed just appends three zeros."),
    S(slide_image(R4, 50, "Worked example from the slide: G = 1011, D = 1101, remainder 001, sent 1101001.", "CRC-3 example: the slide"),
      "Here is the slide's example. G is one zero one one. The data is one one zero one. Append three zeros: one one zero one zero zero zero. Divide by G; the remainder is zero zero one. "
      "The sender transmits one one zero one zero zero one. The receiver divides it by G and gets zero zero zero. And a flipped last bit gives remainder zero zero one. Let us do each division in detail."),
]
for k, say in enumerate([
    "Binary long division uses X O R instead of subtraction. Write the dividend: one one zero one zero zero zero. Line G up under its first bit. Both start with one, so we X O R: one one zero one with one zero one one gives zero one one zero. The rest of the bits stay as they were: zero one one zero zero zero zero.",
    "The leading bit is now zero, so we slide along to the first one, which is in position two. Line G up there: one one zero zero X O R one zero one one is zero one one one. The string becomes zero zero one one one zero zero.",
    "Again slide to the first one, now in position three. The four bits there are one one one zero. X O R one zero one one gives zero one zero one. The string is zero zero zero one zero one zero.",
    "The first one is now in position four. The last four bits are one zero one zero, X O R one zero one one gives zero zero zero one. The string is zero zero zero zero zero zero one. No more room for G, so we stop. The remainder is the last three bits: zero zero one."]):
    SCENES.append(S(custom("Sender: 1101000 divided by 1011", p_div("1101000", "1011", k + 1, "Sender")), say))
SCENES += [
    S(custom("Sender: what is sent", p_crc_flow),
      "The remainder is R equals zero zero one. The sender replaces the three zeros by R: the coded message is one one zero one zero zero one. Subtracting the remainder makes the number exactly divisible by G, and that is why the receiver should find remainder zero."),
]
for k, say in enumerate([
    "Receiver side. The received bits are one one zero one zero zero one. First X O R with G on the leading four bits: zero one one zero, string zero one one zero zero zero one.",
    "Slide to position two: one one zero zero X O R one zero one one is zero one one one. String zero zero one one one zero one.",
    "Position three: one one one zero X O R one zero one one is zero one zero one. String zero zero zero one zero one one.",
    "Position four: one zero one one X O R one zero one one is zero zero zero zero. The final string is all zeros. Remainder zero zero zero: no error detected."]):
    SCENES.append(S(custom("Receiver: 1101001 divided by 1011", p_div("1101001", "1011", k + 1, "Receiver")), say))
SCENES += [
    S(custom("What about errors?", p_crc_checks),
      "Now corrupt the message. If the last bit flips, we get one one zero one zero zero zero, whose remainder is zero zero one: not zero, error detected. "
      "Try other flips. Every single bit flip gives a nonzero remainder here, and so does a burst of three flipped bits in a row. "
      "The last row shows the only thing a C R C cannot see: an error pattern that is itself a multiple of G. Adding one zero one one shifted to the data keeps the remainder at zero. Such patterns are rare, hence the probability two to the minus r."),
    S(custom("How strong is a CRC?", p_crc_power),
      "With three check bits we miss about one error in eight. With sixteen, one in sixty five thousand. With thirty two, as in Ethernet, about one in four point three billion. "
      "That is why a frame check of just four bytes protects a whole frame. Remember from video five B that a minimum Ethernet frame is sixty four bytes, and four of them are this C R C. "
      "Compared with parity: the overhead is small and fixed, while the protection is far greater. It only detects, though; Ethernet simply drops a bad frame."),
]
SCENES += pause_question(
    "In the CRC-3 example (G = 1011), the receiver divides the received word and gets remainder 000. What can we say?",
    ["The data is certainly correct", "No error detected, but a rare multiple-of-G error could hide", "The CRC bits are wrong", "G must be changed"], 1,
    "Remainder 0 means 'no error detected'. Only about 2^-r of random errors slip through.",
    "A check on CRC. In our example with G equal to one zero one one, the receiver divides and gets remainder zero zero zero. What can we say? A, the data is certainly correct. B, no error was detected, though a very rare pattern could still be hiding. C, the C R C bits are wrong. D, G must be changed.",
    "The answer is B. A zero remainder only means no error was detected. A rare error pattern that happens to be an exact multiple of G would pass. With r check bits that happens with probability about two to the minus r.")
SCENES += [
    # ---- exam
    S(slide_image(E23B, 8, "2023 Moed B Q4, part D (3 x 2 points): at most ONE error. Error? Fixable?", "Exam practice: 2023 Moed B"),
      "Let us do real exam questions. This one is from 2023 Moed B, Question four, the last part, six points in three parts of two points each. "
      "You are told that there is at most one error. For each code, say whether the received word contains an error, and if so whether you can fix it. The three words are: the three repetition code one zero one, the parity bit code one zero one zero one, and a three by three two D parity grid.",
      chapter="Exam practice", exam="2023 Moed B Q4: 3-rep, parity, 2D parity"),
    S(custom("Part 1: 3-repetition, 1 0 1", p_exam_q(0)),
      "Part one. One zero one is not a codeword, so there is an error. With at most one error it is one flip away from one one one, and two flips away from zero zero zero. So the middle bit flipped, and the corrected word is one one one. Majority vote gives the same."),
    S(custom("Part 2: parity bit, 1 0 1 0 | 1", p_exam_q(1)),
      "Part two. The code is one zero one zero, with parity bit one. The total number of ones is three, which is odd, so with even parity there is an error. Parity can only detect, so we cannot fix it: it could be any of the five bits."),
    S(custom("Part 3: 2D parity grid", p_exam_q(2)),
      "Part three. The grey bits are the last row and last column. Check the rows: row one is zero zero one, odd. Check the columns: column one is zero, zero, one, odd. The error is at their crossing, the top left bit. Flip it from zero to one. The corrected grid is one zero one, zero one one, one one zero.",
      ),
    S(slide_image(S23B, 14, "Official 2023 Moed B solution: 1 1 1 (middle bit); error, cannot be fixed; top-left bit wrong, fixed grid 101/011/110.", "The official solution"),
      "This is the official solution, page fourteen. For one: error in the middle bit, the repair is one one one. For two: there is an error, it cannot be fixed. For three: the error is in the top left bit, and the fixed grid is exactly what we found. All three match."),
    S(slide_image(E20B, 8, "2020 Moed B Q4 item 4: 2D parity. (a) how it works (b) max detected (c) max corrected.", "Exam practice: 2020 Moed B"),
      "A second question, from 2020 Moed B, Question four, item four. It is a short question about two D parity, in three parts. Try to answer before I do.", ),
]
for k, say in enumerate([
    "Part a, one point: explain how it works. Arrange the bits in a rectangle, add an even parity bit to each row and each column, and the receiver checks all of them.",
    "Part b, two points: the maximum number of errors it is guaranteed to detect is three. More than three cannot be guaranteed: four flips at the corners of a rectangle leave every row and column even.",
    "Part c, two points: the maximum number it is guaranteed to correct is one. With two errors, the odd rows and columns give four candidate crossings, so we cannot tell which bits to flip."]):
    SCENES.append(S(custom("2020 Moed B Q4.4: 2D parity", p_exam2020(k)), say))
SCENES += [
    S(custom("2D parity inside a Stop-and-Wait question", p_exam2024),
      "Finally, an example of how the error codes hide inside another question. In 2024 Moed A, Question two, a Stop and Wait sender may add two D parity. "
      "The damage model: probability one minus p of no damage, two p over three of one bad bit, and p over three of two bad bits. The extra parity bytes themselves always arrive undamaged. Also, the receiver never sends a negative acknowledgement: a damaged packet is simply dropped. With two D parity, one bit errors are corrected and two bit errors are detected. So a packet succeeds with probability one minus p plus two p over three, which is one minus p over three. Without parity it is only one minus p. "
      "Everything else in that question is Stop and Wait timing, from later videos.",
      exam="2D parity in 2024 Moed A Q2"),
    S(bullets("Common mix-ups", [
        "Detect is not correct: parity and CRC only tell you that something is wrong",
        "Parity cannot find even numbers of flips: a clean parity check does not prove the data is fine",
        "The 3-repetition code corrects 1 OR detects 2, not both at once",
        "2D parity: all 1, 2 and 3-bit errors detected, but only ONE bit corrected",
        "Overhead is redundant bits divided by ORIGINAL bits, not by total bits",
        "A zero CRC remainder means 'no error detected', not 'no error'"]),
      "Here are the common mix-ups. Detecting is not correcting. Parity can miss an even number of flips. The repetition code corrects one or detects two, but not both together. Two D parity detects three errors but corrects only one. "
      "Overhead is divided by the original bits, not the total. And a zero remainder in a C R C only means no error was detected.",
      chapter="Summary"),
    S(bullets("Summary", [
        "Noise flips bits. Add redundancy to detect (and maybe correct) it. Overhead = redundant / original bits",
        "Luhn (Teudat Zehut): check digit = (10 - total mod 10) mod 10, weights 1,2,1,2...",
        "3-repetition: overhead 2, corrects 1 / detects 2. 1D parity: 1/N, detects 1, corrects 0",
        "2D parity: (i+j+1)/N, detects 3, corrects 1 (odd row and odd column cross at the bad bit)",
        "CRC: divide by generator G (XOR), append remainder; receiver expects 0; miss chance about 2^-r; Ethernet uses CRC-32"]),
      "Let us summarize. Noise flips bits, so we add redundancy to detect or correct errors, and overhead measures the price. "
      "The Luhn check digit protects the Israeli I D. The three repetition code has overhead two, corrects one, detects two. One D parity costs one bit, detects one, corrects none. "
      "Two D parity corrects one and detects three. And a C R C divides by a generator and appends the remainder, missing errors with probability about two to the minus r."),
    S(bullets("Answer from memory before video 5d", [
        "1. A 2D parity grid shows one odd row and one odd column. What does it tell you, and what if two bits are wrong?",
        "2. For the three codes (3-repetition, 1D parity, 2D parity): overhead, bits corrected, bits detected?",
        "3. Divide 1101000 by 1011 using XOR and get the remainder.",
        "Then try the questions under this video on the course website."]),
      "Before video five D, close your notes and answer these from memory. One: what does an odd row and an odd column tell you in two D parity, and what changes if two bits are wrong? "
      "Two: for each of the three codes, state the overhead and how many errors are corrected and detected. Three: redo the C R C division by hand. "
      "Then try the questions on the website. In video five D, we practise calculations on everything from the last few videos. See you there."),
]

QUESTIONS = [
    {"q": "Which statement best describes the difference between error detection and error correction?",
     "options": ["Detection repairs bits, correction only notices them", "Detection notices that something is wrong; correction also works out which bits to repair",
                 "They are the same", "Correction needs no extra bits"],
     "answer": 1, "explain": "Detection only says the packet is damaged (then retransmit). Correction identifies and fixes the bad bits, usually at a higher overhead."},
    {"q": "What is the overhead of the 3-repetition code?",
     "options": ["1", "2", "3", "1/N"],
     "answer": 1, "explain": "Actual = 3N, original = N: 3N/N - 1 = 2. (Slide 38.)"},
    {"q": "An even-parity word 1 0 0 1 1 arrives (last bit is parity). What can the receiver say?",
     "options": ["No error", "An odd number of bits flipped", "Exactly 2 bits flipped", "Cannot say anything"],
     "answer": 1, "explain": "Three ones: odd. With even parity, that means an odd number of bits flipped (at least one). It cannot say where."},
    {"q": "How many bit errors is 1D parity guaranteed to detect?",
     "options": ["0", "1", "2", "3"],
     "answer": 1, "explain": "One. In fact any odd number is detected, but 2 flips can cancel, so only 1 is guaranteed."},
    {"q": "The 3-repetition code receives 0 1 1. Using majority vote, the decoded bit is:",
     "options": ["0", "1", "Undetermined", "Error cannot be seen"],
     "answer": 1, "explain": "Majority is 1. But if 0 0 0 was sent (two flips), this is wrong: the code corrects 1 error OR detects 2, not both."},
    {"q": "In 2D parity, row 2 and column 3 are odd and nothing else is. What is the most likely cause?",
     "options": ["The bit at row 2, column 3 flipped", "Two bits flipped in row 2", "Four bits flipped", "A bug in the receiver"],
     "answer": 0, "explain": "One odd row and one odd column cross at one bit. Flip it back. (Like 2023 Moed B Q4, part 3.)", "exam": True},
    {"q": "Which error pattern can 2D parity NOT detect?",
     "options": ["Any single bit", "Two bits in the same row", "Four bits at the corners of a rectangle", "Three bits anywhere"],
     "answer": 2, "explain": "Each affected row and column gets two flips, so all parities stay even. (Like 2020 Moed B Q4.4.)", "exam": True},
    {"q": "What is the overhead of 2D parity for a 10 x 10 data block?",
     "options": ["0.01", "0.2", "0.21", "2.1"],
     "answer": 2, "explain": "Actual = 100 + 10 + 10 + 1 = 121; overhead = 21/100 = 0.21. (Slide 47.)"},
    {"q": "A CRC uses r = 32 check bits. About how often does it miss a random error?",
     "options": ["1 in 32", "1 in 2^32", "1 in 32 squared", "Never"],
     "answer": 1, "explain": "About 2^-r = 2^-32, roughly one in 4.3 billion. Ethernet uses CRC-32."},
    {"q": "The Teudat Zehut digits 1 2 3 4 5 6 7 8 give a total of 38 in the Luhn algorithm. The check digit is:",
     "options": ["8", "2", "38", "0"],
     "answer": 1, "explain": "Check = (10 - 38 mod 10) mod 10 = (10 - 8) mod 10 = 2. Full ID 123456782."},
    {"q": "Divide 1101000 by G = 1011 with XOR long division. What is the remainder, and what is sent?",
     "open": True,
     "explain": "Remainder 001. Sent codeword: 1101 001 = 1101001. The receiver divides 1101001 by 1011 and should get 000."},
    {"q": "2023 Moed B style: assuming at most one error, decide whether each word has an error and whether it can be fixed. (a) 3-repetition code 1 1 0  (b) parity bit code 0 1 1 1 0 (last = parity, even parity) (c) explain how 2D parity locates the error.",
     "open": True,
     "explain": "(a) Error, fixable: majority gives 1 1 1. (b) Three ones, odd: error, NOT fixable. (c) Check every row and column; the odd row and odd column cross at the flipped bit; flip it back. (Like 2023 Moed B Q4, last part.)", "exam": True},
]

EXAM_FOCUS = [
    "2D parity: how it works, detects ALL 1, 2 and 3-bit errors, a 4-bit undetected example (rectangle corners), corrects 1 bit, and why 2 errors cannot be corrected.",
    "3-repetition code and parity bit: given one error, say if it is detected and whether you can fix it (majority vote; parity cannot locate).",
    "Overhead = redundant bits / original bits for each code, and the success probability when 2D parity corrects 1-bit errors and detects 2-bit errors.",
]

EXAM_PRACTICE = [
    "2023 Moed B, Question 4, last part (3 x 2 points: 3-repetition, parity bit, 2D parity) (exam/67594_2023_1_2_1.pdf, page 8); official solution: exam/exam - solved/Exam 2023B - solution (1).pdf, page 14.",
    "2020 Moed B, Question 4, item 4: 2D parity, 5 points (exam/67594_2020_1_2_1.pdf, page 8). No official solution in the folder.",
    "2024 Moed A, Question 2 part A: Stop-and-Wait with optional 2D parity (exam/67594_2024_2_1_1.pdf, page 4). No official solution in the folder.",
]

CHEATSHEET = [
    "Redundant bits let us detect (and sometimes correct) flipped bits. Overhead = (actual - original)/original = redundant/original.",
    "3-repetition: send each bit 3 times. Overhead 2. Corrects 1 (majority) or detects 2. 3 flips = fooled.",
    "1D (even) parity: one extra bit makes the number of 1s even. Overhead 1/N. Detects 1 (any odd number), corrects 0. Misses even numbers of flips.",
    "2D parity: i x j data + i + j + 1 bits. Overhead (i+j+1)/(i*j). Odd row + odd column cross = the bad bit. Corrects 1, detects all 1/2/3-bit errors.",
    "2D parity miss: 4 flips at the corners of a rectangle. 2 errors: detected, not correctable (4 crossings, or no row odd).",
    "10x10 2D parity: 121 bits, overhead 0.21.",
    "CRC: append r zeros, XOR-divide by G (degree r), remainder R is appended. Receiver divides: 0 = no error detected. Miss chance about 2^-r. Ethernet: CRC-32.",
    "CRC-3 example: G=1011, D=1101: 1101000 / 1011 = remainder 001; send 1101001.",
    "Luhn (Israeli ID): 8 digits, weights 1,2,1,2..., digits of products summed, check = (10 - total mod 10) mod 10. 12345678 -> 2.",
    "2023B Q4 last part: 101 -> 111 (majority); 10101 parity: error, not fixable; 2D grid: top-left bit flipped.",
]
