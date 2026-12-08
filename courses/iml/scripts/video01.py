from engine import *
import math, itertools
import numpy as np
from PIL import Image, ImageDraw

L0 = "Lecturs/iml_2026_27_week00_student.pdf"
L1 = "Lecturs/iml_2026_27_week01_student.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"

VIDEO = {
    "id": "v01-ml-prophets-risk-overfitting",
    "number": 1,
    "lecture": "0-1",
    "lecture_title": "What machine learning is, prophets and risk",
    "title": "What machine learning is: prophets, risk and overfitting",
    "subtitle": "Learning from examples instead of rules, the five-part learning recipe, the course rules, and the football prophets: true risk, empirical risk and why a lucky prophet fools us",
    "source": "Week 0, slides 1-15; Week 1, slides 1-14",
    "recitation": "Exercise 1, scenarios 1-2",
}


INF = float("inf")
HUMAN = CYAN      # h1, the better prophet
OTHER = PINK      # h2, the worse prophet
PANEL = PANEL2

def dot(d, c, lab, r=18, fs=22):
    x, y = c
    if lab == 1:
        d.ellipse([x - r, y - r, x + r, y + r], fill=CYAN, outline=CYAN)
        center_text(d, x, y - 1, "1", fs, BG, True)
    elif lab == 0:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=PINK, width=4)
        center_text(d, x, y - 1, "0", fs, PINK, True)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)

def dashed(d, p0, p1, color=ORANGE, width=3, dash=12, gap=8):
    L = math.dist(p0, p1)
    if L == 0: return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    s = 0
    while s < L:
        e = min(s + dash, L)
        d.line([(p0[0] + ux * s, p0[1] + uy * s), (p0[0] + ux * e, p0[1] + uy * e)], fill=color, width=width)
        s += dash + gap

def pill(d, xy, text, fill=PALE_PU, outline=PURPLE, color=PURPLE, size=32, bold=True):
    box(d, xy, text, fill=fill, outline=outline, size=size, color=color, bold=bold, radius=20)

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def tick(d, c, ok, r=22, width=6):
    """green check or red cross"""
    x, y = c
    col = GREEN if ok else RED
    if ok:
        d.line([(x - r * .6, y), (x - r * .15, y + r * .5), (x + r * .65, y - r * .5)], fill=col, width=width)
    else:
        d.line([(x - r * .5, y - r * .5), (x + r * .5, y + r * .5)], fill=col, width=width)
        d.line([(x - r * .5, y + r * .5), (x + r * .5, y - r * .5)], fill=col, width=width)

def prophet_fig(d, cx, cy, s=1.0, col=ORANGE, label=None, lab_col=INK):
    """a little robed prophet: halo, head, robe"""
    d.ellipse([cx - 34 * s, cy - 98 * s, cx + 34 * s, cy - 82 * s], outline=PURPLE, width=max(2, int(4 * s)))
    d.ellipse([cx - 28 * s, cy - 76 * s, cx + 28 * s, cy - 20 * s], fill=CARD, outline=col, width=max(2, int(4 * s)))
    d.polygon([(cx - 22 * s, cy - 18 * s), (cx + 22 * s, cy - 18 * s), (cx + 58 * s, cy + 70 * s), (cx - 58 * s, cy + 70 * s)], fill=CARD, outline=col)
    d.line([(cx, cy - 18 * s), (cx, cy + 70 * s)], fill=col, width=max(2, int(3 * s)))
    if label:
        center_text(d, cx, cy + 100 * s, label, int(32 * s), lab_col, True)

def hbar(d, x0, y, w, parts, h=46, size=26):
    """horizontal stacked bar; parts = [(fraction, fill, outline, text)]"""
    x = x0
    for fr, fill, outl, txt in parts:
        wd = w * fr
        if wd < 1: continue
        d.rectangle([x, y, x + wd, y + h], fill=fill, outline=outl, width=2)
        if txt and wd > 70: center_text(d, x + wd / 2, y + h / 2, txt, size, INK, True)
        x += wd


# ======================================================================
# exact probabilities (so every number on screen is correct)
# ======================================================================
def binom_pmf(n, p):
    k = np.arange(n + 1)
    lg = np.array([math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) for i in k])
    lp = lg + k * math.log(p) + (n - k) * math.log(1 - p)
    return np.exp(lp)

def pick_probs(n, p1, p2):
    """(P(h1 has fewer errors), P(tie), P(h2 has fewer errors)) for independent error counts"""
    a, b = binom_pmf(n, p1), binom_pmf(n, p2)
    cdf1 = np.cumsum(a)
    p_h1 = float(sum(b[j] * cdf1[j - 1] for j in range(1, n + 1)))   # X1 < X2
    tie = float(np.sum(a * b))
    return p_h1, tie, 1 - p_h1 - tie

CLOSE = {n: pick_probs(n, 0.20, 0.21) for n in (100, 1000, 10000)}

# ======================================================================
# diagrams: where we are, classical CS vs ML
# ======================================================================
def p_where(step):
    def p(d, im):
        names = [("Intro", "week 0"), ("Foundations", "weeks 1-2"), ("Classical", "weeks 2-4"), ("Linear", "weeks 4-6"),
                 ("Deep", "weeks 6-10"), ("Probabilistic", "weeks 10-12"), ("PCA", "week 12")]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, (n, wk) in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i in (0, 1)
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
            center_text(d, x, y + 68, wk, 26, GREY)
        center_text(d, 200 + (1720 - 200) / 12, 220, "we are here", 30, ORANGE, True)
        cards = [("Before this course", "You know how to write algorithms: a formal goal, then exact steps.", TEAL),
                 ("This video", "What machine learning is. Then the football prophets: risk, luck and overfitting.", ORANGE),
                 ("Next video", "ERM, bias, estimation error and how many examples are enough (PAC).", CYAN)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 470, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 495), t, font=font(44, True), fill=c)
            text_block(d, (x + 30, 580), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 680), (x + 595, 680), c, 5, 14)
    return p

def p_pipeline(step):
    items = ["1. Receive the problem", "2. Describe the objective formally", "3. Formulate it as a mathematical problem",
             "4. Write an algorithm: unambiguous steps", "5. Implement it in code"]
    cols = [CYAN, TEAL, GREEN, ORANGE, PINK]
    def p(d, im):
        text_block(d, (100, 160), "How computer science works, as you know it:", 38, INK, True)
        for i, t in enumerate(items[:step]):
            x = 80 + i * 360
            box(d, (x, 300, x + 330, 520), t, fill=CARD, outline=cols[i], size=32, width=4)
            if i: arrow(d, (x - 28, 410), (x - 4, 410), cols[i], 5, 14)
        if step >= 5:
            box(d, (200, 640, 1720, 860), "", fill=PALE_PU, outline=PURPLE, width=3)
            text_block(d, (240, 665), "Like a golem from the legend: a clay figure that does EXACTLY what it is told, step by step, no more, no less.\nThe computer needs unambiguous instructions. The only open question left to CS is: can we do it faster?", 36, INK, maxw=1440)
    return p

def p_mult_knap(step):
    def p(d, im):
        box(d, (100, 190, 930, 950), "", fill=CARD, outline=TEAL, width=4)
        d.text((140, 215), "Example 1: multiplication", font=font(40, True), fill=TEAL)
        text_block(d, (140, 290), "Problem: multiply a by b.\nObjective: the number a times b.\nMath problem: add a to itself b times.", 36, INK, maxw=760)
        formula(im, (515, 540), r"a\times b\ =\ \sum_{i=1}^{b}a", 72, "mm", maxw=760)
        formula(im, (515, 680), r"3\times 4\ =\ 3+3+3+3\ =\ 12", 64, "mm", maxw=760)
        text_block(d, (140, 830), "Easy loop. The CS mindset: can we do it more efficiently?", 34, GREY, maxw=760)
        if step >= 1:
            box(d, (990, 190, 1820, 950), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1030, 215), "Example 2: knapsack", font=font(40, True), fill=ORANGE)
            text_block(d, (1030, 290), "10 items, each with a value v and a weight w. Choose items to maximise the total value while the total weight stays at most 30. y is a 0/1 vector: y = 1 means take the item.", 32, INK, maxw=760)
            formula(im, (1405, 530), r"\arg\max_{y}\ \sum_{i=1}^{10}y_i v_i", 50, "mm", maxw=760)
            formula(im, (1405, 695), r"\mathrm{subject\ to}\ \ \sum_{i=1}^{10}y_i w_i\ \leq\ 30", 50, "mm", maxw=760)
        if step >= 2:
            formula(im, (1405, 830), r"\mathrm{try\ all\ subsets:}\ \ 2^{10}=1024", 56, "mm", maxw=760)
            text_block(d, (1030, 870), "Naive and slow, but fully specified. Again the CS question is only: faster?", 28, GREY, maxw=760)
    return p

def p_face(step):
    def p(d, im):
        text_block(d, (100, 160), "Face detection: given an image, does it contain a human face?", 40, INK, True)
        d.rounded_rectangle([100, 250, 1000, 900], radius=20, fill=PANEL, outline=EDGE, width=3)
        d.ellipse([260, 360, 480, 600], outline=GREY, width=5)
        d.ellipse([320, 440, 350, 470], fill=GREY); d.ellipse([400, 440, 430, 470], fill=GREY)
        d.arc([330, 490, 420, 560], 20, 160, fill=GREY, width=5)
        d.ellipse([640, 380, 840, 580], outline=GREY, width=5)
        d.ellipse([690, 450, 715, 475], fill=GREY); d.ellipse([765, 450, 790, 475], fill=GREY)
        d.line([(700, 520), (780, 520)], fill=GREY, width=5)
        d.rectangle([180, 650, 330, 850], outline=DIM, width=3); d.line([(520, 700), (900, 700)], fill=DIM, width=3)
        if step >= 1:
            for (a, b, c2, e, ok) in [(240, 340, 500, 620, True), (620, 360, 860, 600, True), (160, 640, 350, 870, False),
                                      (420, 620, 600, 800, False), (540, 270, 700, 400, False), (700, 600, 940, 860, False)]:
                d.rectangle([a, b, c2, e], outline=(GREEN if ok else RED), width=5)
            text_block(d, (110, 905), "A sliding-window detector proposes many boxes: some on faces, many wrong.", 28, GREY, maxw=880)
        box(d, (1080, 250, 1820, 360), "Mathematical objective:  ???", fill=PALE_RE, outline=RED, size=40)
        box(d, (1080, 390, 1820, 500), "Step-by-step algorithm:  ???", fill=PALE_RE, outline=RED, size=40)
        if step >= 2:
            text_block(d, (1080, 550), "Why you cannot write the rule by hand:", 34, ORANGE, True, maxw=740)
            text_block(d, (1100, 610), "lighting and shadows\nhead pose and size\nglasses, hats, hands over the face\nage and appearance\nbackground clutter", 34, INK, maxw=700)
    return p

def p_ml_vs_cs(step):
    def p(d, im):
        box(d, (100, 200, 930, 520), "", fill=CARD, outline=TEAL, width=4)
        d.text((140, 220), "Classical CS", font=font(42, True), fill=TEAL)
        box(d, (140, 320, 330, 420), "input", fill=PANEL, outline=EDGE, size=34)
        box(d, (400, 300, 700, 440), "algorithm\nWRITTEN BY A PERSON", fill=PALE_TE, outline=TEAL, size=30)
        box(d, (770, 320, 900, 420), "output", fill=PANEL, outline=EDGE, size=34)
        arrow(d, (332, 370), (398, 370), TEAL, 5, 14); arrow(d, (702, 370), (768, 370), TEAL, 5, 14)
        text_block(d, (140, 450), "The objective is a known function of the input.", 30, GREY, maxw=760)
        if step >= 1:
            box(d, (990, 200, 1820, 520), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1030, 220), "Machine learning", font=font(42, True), fill=ORANGE)
            box(d, (1030, 310, 1250, 430), "examples\n(input, answer)", fill=PANEL, outline=EDGE, size=28)
            box(d, (1310, 300, 1560, 440), "LEARNER\nfinds the rule", fill=PALE_OR, outline=ORANGE, size=30)
            box(d, (1620, 320, 1790, 420), "rule\n(model)", fill=PALE_PU, outline=PURPLE, size=28)
            arrow(d, (1252, 370), (1308, 370), ORANGE, 5, 14); arrow(d, (1562, 370), (1618, 370), ORANGE, 5, 14)
            text_block(d, (1030, 450), "The objective is only given by examples.", 30, GREY, maxw=760)
        if step >= 2:
            text_block(d, (100, 600), "ML in one sentence:", 40, ORANGE, True)
            text_block(d, (100, 670), "Instead of writing the algorithm, we show the computer examples and it learns the algorithm.", 44, INK, maxw=1700)
            text_block(d, (100, 800), "This is a very different way of solving problems from your courses Intro, DAST (data structures) and Algo.", 36, GREY, maxw=1700)
    return p

def p_when_table(step):
    rows = [("Computing a square root", "classical CS", "an exact, known function of x (for example Newton's method)", TEAL),
            ("A free-form chat system", "ML", "there is no formula for a good reply; it is learned from huge amounts of text", ORANGE),
            ("An ATM operating system", "classical CS", "exact rules for balance, PIN and dispensing, which must be guaranteed", TEAL),
            ("Optimal travelling salesman tour", "classical CS", "hard, but the objective (the shortest tour) is a known function", TEAL),
            ("Automatic X-ray diagnosis", "ML", "the right label is defined by examples labelled by experts", ORANGE)]
    def p(d, im):
        text_block(d, (100, 150), "Rule of thumb: objective only given by examples: ML.  Objective a known function: classical CS.", 32, GREY, maxw=1700)
        for i, (t, v, why, c) in enumerate(rows[:step]):
            y = 240 + i * 150
            box(d, (100, y, W - 100, y + 130), "", fill=CARD, outline=c, width=3)
            d.text((140, y + 14), t, font=font(38, True), fill=INK)
            box(d, (1380, y + 20, 1790, y + 100), v, fill=(PALE_TE if c == TEAL else PALE_OR), outline=c, size=34, bold=True, color=c)
            text_block(d, (140, y + 68), why, 28, GREY, maxw=1200)
    return p

def p_success(step):
    items = [("Chat assistants", "free-form text, learned from data", ORANGE), ("Medical imaging", "brain MRI and X-ray reading", CYAN),
             ("Protein folding", "AlphaFold-style structure prediction (Nobel prize)", GREEN), ("Voice assistants", "smart speakers that understand speech", PINK),
             ("Web search", "ranking and understanding queries", TEAL), ("Image generation", "pictures made from a text prompt", PURPLE)]
    def p(d, im):
        text_block(d, (100, 160), "Successes of ML. You probably know many of these.", 40, INK, True)
        for i, (t, s, c) in enumerate(items[:step]):
            r, k = divmod(i, 3)
            x, y = 100 + k * 600, 260 + r * 300
            box(d, (x, y, x + 560, y + 270), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, y + 25), t, font=font(40, True), fill=c)
            text_block(d, (x + 30, y + 110), s, 34, INK, maxw=500)
        if step >= 6:
            caption_box(d, "Said in the lecture: math solving works when the answer can be checked automatically; self-driving is advanced, but a mistake costs a lot.", 880, 990, 30)
    return p

def p_recipe(step):
    items = [("1  Data", "examples (x, y) drawn from an unknown distribution", "matches: details x, result y", CYAN),
             ("2  Hypothesis class", "the set of models we allow", "the pool of prophets", TEAL),
             ("3  Loss (risk)", "how we count the mistakes of a model", "a wrong prediction costs 1", GREEN),
             ("4  Learning algorithm", "pick the model with the fewest mistakes on the data (ERM)", "choose the prophet with the fewest errors", ORANGE),
             ("5  Evaluation", "mistakes on NEW data, not on the data we learned from", "test on matches the prophet never saw", PINK)]
    def p(d, im):
        text_block(d, (100, 150), "Every method in this course fills in these five items.", 36, INK, True)
        for i, (t, s, ex, c) in enumerate(items[:step]):
            y = 220 + i * 150
            box(d, (100, y, W - 100, y + 130), "", fill=CARD, outline=c, width=3)
            d.text((130, y + 12), t, font=font(38, True), fill=c)
            d.text((130, y + 70), s, font=font(30), fill=INK)
            d.text((1130, y + 40), "prophets:  " + ex, font=font(26, italic=True), fill=GREY)
    return p

def p_roadmap(step):
    stages = [("Intro", "week 0", "what ML is"), ("Foundations", "weeks 1-2", "prophets, risk, ERM, overfitting, PAC"),
              ("Classical", "weeks 2-4", "kNN, K-means, trees, ensembles"), ("Linear", "weeks 4-6", "gradient descent, logistic regression, SVM"),
              ("Deep", "weeks 6-10", "backprop, CNNs, RNNs, transformers"), ("Probabilistic", "weeks 10-12", "max likelihood, generative models"),
              ("PCA", "week 12", "unsupervised learning (week 13: review)")]
    def p(d, im):
        text_block(d, (100, 160), "Course roadmap: seven stages.", 38, INK, True)
        for i, (n, wk, what) in enumerate(stages[:step]):
            x = 100 + i * 255
            cur = i in (0, 1)
            box(d, (x, 300, x + 235, 640), "", fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), width=3)
            center_text(d, x + 117, 345, n, 32, (PURPLE if cur else INK), True, maxw=215)
            center_text(d, x + 117, 395, wk, 26, ORANGE)
            text_block(d, (x + 15, 440), what, 27, GREY, maxw=205)
        if step >= 7:
            caption_box(d, "Today: Intro and the start of Foundations. Mainly SUPERVISED learning (examples come with an answer y); a taste of generative models and self-supervised learning.", 740, 900, 32)
    return p

def p_grade(step):
    def p(d, im):
        text_block(d, (100, 160), "How the final grade is built", 40, INK, True)
        hbar(d, 160, 260, 1600, [(0.8, PALE_TE, CYAN, "Exam 80%"), (0.2, PALE_OR, ORANGE, "5 homework 20%")], 90, 34)
        if step >= 1:
            text_block(d, (160, 380), "Attendance can only help: 50 percent attendance moves 2.5 points, 85 percent moves 5 points (x) from the exam weight to the homework weight, if that raises your grade.", 32, INK, maxw=1600)
            formula(im, (960, 560), r"\mathrm{final}=\max\left(0.8E+0.2H,\ \ (0.8-x)E+(0.2+x)H\right)", 64, "mm", maxw=1700)
        if step >= 2:
            text_block(d, (160, 680), "E = exam grade, H = homework grade. Example: E = 60, H = 100, x = 0.05 (5 percent).", 32, GREY, maxw=1600)
            formula(im, (960, 800), r"0.8\cdot 60+0.2\cdot 100=68\qquad 0.75\cdot 60+0.25\cdot 100=70\ \ \Rightarrow\ \ \mathrm{final}=70", 56, "mm", maxw=1700)
    return p

# ======================================================================
# diagrams: prophets
# ======================================================================
def p_pool(step):
    def p(d, im):
        text_block(d, (100, 160), "You want to predict the result of a game. You have no idea how, but some prophets claim they can.", 36, INK, True, maxw=1700)
        xs = [350, 960, 1570]
        cols = [CYAN, PINK, ORANGE]
        for i, (x, c) in enumerate(zip(xs, cols)):
            prophet_fig(d, x, 520, 1.5, c, f"prophet h{i + 1}", c)
        if step >= 1:
            for i, (x, c) in enumerate(zip(xs, cols)):
                box(d, (x - 190, 700, x + 190, 790), ["Home team wins", "Away team wins", "Home team wins"][i], fill=PANEL, outline=c, size=32)
        if step >= 2:
            box(d, (200, 850, 1720, 970), "Task of the learning algorithm: choose the prophet that makes the FEWEST errors.", fill=PALE_PU, outline=PURPLE, size=40, bold=True, color=INK)
    return p

def p_single(step):
    sampleA = [1, 1, 0, 1, 1, 1, 1, 0, 1, 1]   # 2 errors
    sampleB = [1, 0, 1, 1, 0, 1, 0, 1, 0, 1]   # 4 errors
    def row(d, y, s, label):
        d.text((100, y + 8), label, font=font(30, True), fill=CYAN)
        for i, v in enumerate(s):
            x = 340 + i * 100
            d.rounded_rectangle([x, y, x + 80, y + 56], radius=10, fill=CARD, outline=(GREEN if v else RED), width=3)
            tick(d, (x + 40, y + 28), bool(v), 18, 5)
        e = sum(1 for v in s if v == 0)
        d.text((1380, y + 8), f"{e} errors of 10 = {e / 10:.1f}", font=font(32, True), fill=ORANGE)
    def p(d, im):
        text_block(d, (100, 160), "One prophet h. How often does he miss?", 38, INK, True)
        prophet_fig(d, 200, 400, 0.9, CYAN)
        box(d, (330, 290, 1820, 420), "", fill=PALE_RE, outline=RED, width=3)
        d.text((370, 308), "TRUE risk: his error rate over ALL games in the world (the population error).", font=font(34, True), fill=INK)
        d.text((370, 358), "In this example it is 0.3, but in real life we never know it.", font=font(30), fill=GREY)
        if step >= 1:
            row(d, 520, sampleA, "Sample A")
        if step >= 2:
            row(d, 640, sampleB, "Sample B")
        if step >= 3:
            caption_box(d, "Same prophet, true risk 0.3. Different samples give 0.2 and 0.4: the empirical risk is only an ESTIMATE.", 800, 900, 32)
    return p

def p_one_game(step):
    def p(d, im):
        box(d, (100, 190, 760, 310), "h1: a TRUE prophet, never errs", fill=PALE_TE, outline=CYAN, size=32)
        box(d, (100, 340, 760, 460), "h2: errs on 30 percent of the matches", fill=PALE_RE, outline=PINK, size=32)
        text_block(d, (100, 500), "Rule: choose the prophet that predicts the match correctly. We see ONE game.\nWhat is the chance that we choose h1?", 34, INK, maxw=660)
        if step >= 1:
            box(d, (900, 190, 1300, 280), "one game is played", fill=PANEL, outline=EDGE, size=32)
            arrow(d, (1050, 285), (1010, 385), PINK, 5, 16); arrow(d, (1150, 285), (1500, 385), GREY, 5, 16)
            center_text(d, 960, 335, "0.3", 34, PINK, True); center_text(d, 1400, 335, "0.7", 34, GREY, True)
            box(d, (800, 390, 1240, 540), "h2 is wrong\nonly h1 is right\nwe choose h1", fill=PALE_GR, outline=GREEN, size=30)
            box(d, (1330, 390, 1800, 540), "h2 is right\nboth are right\nTIE: no information", fill=PANEL, outline=GREY, size=30)
        if step >= 2:
            box(d, (800, 620, 1800, 740), "Clear win for h1 in 30 percent of the experiments.\nIn 70 percent we are blind.", fill=PALE_PU, outline=PURPLE, size=34)
        if step >= 3:
            formula(im, (1300, 850), r"\mathrm{with\ a\ coin\ flip\ on\ ties:}\ \ 0.3+0.7\cdot\frac{1}{2}=0.65", 56, "mm", maxw=1000)
    return p

def p_two_false(step):
    def p(d, im):
        text_block(d, (100, 160), "Two false prophets. h1 errs 10 percent of matches, h2 errs 15 percent (independently). One game.", 34, INK, True, maxw=1700)
        x0, y0, cw, ch = 460, 330, 400, 190
        center_text(d, x0 + cw, y0 - 40, "h2 on the game", 30, PINK, True)
        center_text(d, x0 + cw / 2, y0 - 5, "right (0.85)", 28, GREY); center_text(d, x0 + cw * 1.5, y0 - 5, "wrong (0.15)", 28, GREY)
        center_text(d, 230, y0 + ch + 25, "h1 on\nthe game", 30, CYAN, True)
        center_text(d, x0 - 100, y0 + 25 + ch * 0.5, "right (0.9)", 28, GREY); center_text(d, x0 - 100, y0 + 25 + ch * 1.5, "wrong (0.1)", 28, GREY)
        # (col, row): col 0 = h2 right, col 1 = h2 wrong; row 0 = h1 right, row 1 = h1 wrong
        cells = {(1, 0): ("0.9 x 0.15 = 0.135", "h1 right, h2 wrong:\nwe choose h1", GREEN, PALE_GR, 1),
                 (0, 1): ("0.1 x 0.85 = 0.085", "h1 wrong, h2 right:\nwe choose h2: OVERFITTING", RED, PALE_RE, 2),
                 (0, 0): ("0.9 x 0.85 = 0.765", "both right: TIE", GREY, PANEL, 3),
                 (1, 1): ("0.1 x 0.15 = 0.015", "both wrong: TIE", GREY, PANEL, 3)}
        for (cx, cy), (pr, txt, c, fl, need) in cells.items():
            show = step >= need
            x, y = x0 + cx * cw, y0 + 25 + cy * ch
            box(d, (x + 8, y + 8, x + cw - 8, y + ch - 8), "", fill=(fl if show else CARD), outline=(c if show else DIM), width=3)
            if show:
                center_text(d, x + cw / 2, y + 55, pr, 32, INK, True)
                center_text(d, x + cw / 2, y + 125, txt, 27, c, True, maxw=cw - 40)
        if step >= 3:
            caption_box(d, "13.5 percent: choose the better h1.   8.5 percent: choose the WORSE h2.   78 percent: tie.   Total: 100 percent.", 850, 940, 32)
    return p

def p_nmatch(step):
    ns = [1, 2, 10, 100]
    def p(d, im):
        text_block(d, (100, 160), "True prophet h1 against a false prophet h2 (errs 30 percent). n matches.", 36, INK, True, maxw=1700)
        text_block(d, (100, 220), "We choose h1 unless the false prophet makes NO error at all in the n matches:", 34, GREY, maxw=1700)
        for i, n in enumerate(ns[:step + 1]):
            x = 100 + i * 440
            box(d, (x, 330, x + 400, 700), "", fill=CARD, outline=(RED if n < 100 else GREEN), width=4)
            center_text(d, x + 200, 385, f"n = {n}", 44, ORANGE, True)
            formula(im, (x + 200, 480), r"0.7^{%d}" % n, 70, "mm", maxw=340)
            val = 0.7 ** n
            center_text(d, x + 200, 580, (f"= {val:.2f}" if n < 100 else "= 3.2 x 10^-16"), 36, INK, True)
            center_text(d, x + 200, 640, ("a false prophet can still fool us" if n < 100 else "he never survives"), 26, GREY, maxw=360)
        if step >= 3:
            formula(im, (960, 800), r"P(\mathrm{choose}\ h_1)\ =\ 1-0.7^{100}\ \approx\ 1-3.2\cdot 10^{-16}\ >\ 99.999\%", 60, "mm", maxw=1700)
            caption_box(d, "More matches improve learning drastically. To fail, the false prophet must be right all 100 times.", 880, 990, 32)
    return p

def p_close(step):
    def p(d, im):
        text_block(d, (100, 160), "Harder: true risks 20 percent (h1) and 21 percent (h2).  Which prophet does ERM choose?", 36, INK, True, maxw=1700)
        ns = [100, 1000, 10000]
        for i, n in enumerate(ns[:step]):
            y = 270 + i * 200
            h1, tie, h2 = CLOSE[n]
            d.text((100, y), f"n = {n:,} matches", font=font(36, True), fill=ORANGE)
            hbar(d, 100, y + 60, 1600, [(h1, PALE_GR, GREEN, f"h1: {h1 * 100:.1f}%"), (tie, PANEL, GREY, ""), (h2, PALE_RE, RED, f"h2: {h2 * 100:.1f}%")], 70, 30)
            d.text((100, y + 140), f"ties: {tie * 100:.1f} percent", font=font(26), fill=GREY)
        if step >= 4:
            caption_box(d, "The closer the prophets, the more matches we need: about 10,000 to separate 20 percent from 21 percent reliably.", 900, 990, 32)
    return p

CODE = ["import numpy as np",
        "rng = np.random.default_rng(0)",
        "risks = np.array([0.20, 0.21])   # true risks of h1, h2",
        "T = 100_000                      # number of experiments",
        "for n in [100, 1000, 10000]:     # matches per experiment",
        "    errs = rng.binomial(n, risks, size=(T, 2))   # errors of h1, h2",
        "    h1 = np.mean(errs[:, 0] < errs[:, 1])        # ERM picks h1",
        "    h2 = np.mean(errs[:, 0] > errs[:, 1])        # ERM picks h2",
        '    print(f"n={n}: h1 {h1:.1%}, h2 {h2:.1%}")']
OUT = ["n=100: h1 53.7%, h2 39.4%", "n=1000: h1 69.8%, h2 28.3%", "n=10000: h1 95.8%, h2 4.0%"]

def p_code(step):
    spans = {0: (0, 4), 1: (5, 5), 2: (6, 8), 3: (0, 8)}
    def p(d, im):
        text_block(d, (100, 160), "The same experiment in code (the slide's Python):", 36, INK, True)
        d.rounded_rectangle([100, 230, W - 100, 660], radius=18, fill=PANEL, outline=EDGE, width=3)
        lo, hi = spans[step]
        f = font(30, mono=True)
        for i, ln in enumerate(CODE):
            y = 250 + i * 44
            hl = lo <= i <= hi and step < 3
            if hl: d.rounded_rectangle([112, y - 4, W - 112, y + 40], radius=8, fill=PALE_PU)
            d.text((130, y), ln, font=f, fill=(INK if (hl or step >= 3) else DIM))
        if step >= 3:
            d.rounded_rectangle([100, 690, W - 100, 860], radius=18, fill=BG, outline=GREEN, width=3)
            for i, o in enumerate(OUT):
                d.text((130, 705 + i * 48), o, font=font(34, mono=True), fill=GREEN)
            text_block(d, (100, 890), "Ties are counted for neither prophet, so the two numbers do not add up to 100 percent.", 30, GREY, maxw=1700)
    return p

MAT = [[0, 0, 1, 0, 0, 0, 1, 1, 0, 1], [0, 0, 1, 1, 0, 1, 1, 0, 0, 1], [0, 0, 0, 1, 1, 0, 1, 1, 0, 0], [1, 0, 1, 0, 1, 0, 1, 1, 0, 1],
       [0, 0, 1, 0, 1, 0, 0, 1, 0, 1], [0, 0, 1, 0, 1, 0, 1, 1, 0, 0], [1, 0, 1, 0, 1, 0, 1, 1, 0, 1], [0, 0, 1, 1, 1, 1, 1, 1, 0, 1],
       [0, 0, 1, 0, 1, 0, 1, 1, 0, 1], [0, 0, 1, 0, 1, 0, 1, 1, 0, 0]]
COLSUM = [sum(r[c] for r in MAT) for c in range(10)]

def p_matrix(step):
    def p(d, im):
        text_block(d, (100, 150), "m = 10 prophets, 10 games. 1 = correct, 0 = wrong. (The slide shows part of a longer table.)", 32, INK, True)
        x0, y0, cw, rh = 330, 235, 100, 54
        for c in range(10):
            center_text(d, x0 + c * cw + cw / 2, y0 - 2, f"p{c}", 28, ORANGE, True)
        for r, row in enumerate(MAT):
            d.text((120, y0 + 20 + r * rh), f"game {r}", font=font(28), fill=GREY)
            for c, v in enumerate(row):
                x, y = x0 + c * cw, y0 + 20 + r * rh
                hl = step >= 1 and COLSUM[c] == max(COLSUM)
                d.rectangle([x + 4, y, x + cw - 4, y + rh - 6], fill=(PALE_GR if (v and hl) else (CARD if v else BG)), outline=(GREEN if hl else EDGE), width=(3 if hl else 1))
                center_text(d, x + cw / 2, y + rh / 2 - 3, str(v), 30, (INK if v else DIM), bool(v))
        if step >= 1:
            ys = y0 + 20 + 10 * rh + 8
            d.text((120, ys + 6), "correct", font=font(28, True), fill=CYAN)
            for c, s in enumerate(COLSUM):
                center_text(d, x0 + c * cw + cw / 2, ys + 22, f"{s}/10", 30, (GREEN if s == max(COLSUM) else GREY), True)
        if step >= 2:
            caption_box(d, "p2, p6 and p7 tie at 9 of 10 (empirical risk 0.1). With only 10 games we cannot tell which one is truly best.", 925, 1000, 30)
    return p

def p_lucky(step):
    def p(d, im):
        text_block(d, (100, 160), "Imagine 500 prophets who all just guess (true risk 0.5), and we test them on only 10 games.", 36, INK, True, maxw=1050)
        text_block(d, (100, 270), "One guessing prophet is right on all 10 games with probability", 34, GREY, maxw=1700)
        formula(im, (960, 390), r"\left(\frac{1}{2}\right)^{10}=\frac{1}{1024}\approx 0.001", 70, "mm", maxw=1000)
        if step >= 1:
            text_block(d, (100, 500), "With 500 of them, the chance that at least one looks perfect:", 34, GREY, maxw=1700)
            formula(im, (960, 620), r"1-\left(1-\frac{1}{1024}\right)^{500}\approx 0.39", 70, "mm", maxw=1000)
        if step >= 2:
            box(d, (150, 740, 1770, 900), "", fill=PALE_RE, outline=RED, width=3)
            text_block(d, (190, 760), "About 4 experiments out of 10 produce a prophet with empirical risk 0 and true risk 0.5. That is overfitting: low empirical risk, high true risk.", 36, INK, maxw=1540)
    return p

def p_exercise1(step):
    # scenario 1: true risks 0.2 and 0.4, one game; scenario 2: ten games
    def p(d, im):
        text_block(d, (100, 150), "Exercise 1: two prophets with true risks 0.2 (h1) and 0.4 (h2).", 36, INK, True)
        box(d, (100, 230, 930, 760), "", fill=CARD, outline=CYAN, width=4)
        d.text((140, 250), "Scenario 1: ONE training game", font=font(36, True), fill=CYAN)
        if step >= 1:
            hbar(d, 140, 330, 750, [(0.32, PALE_GR, GREEN, "h1 clear"), (0.56, PANEL, GREY, "tie 0.56"), (0.12, PALE_RE, RED, "")], 80, 28)
            text_block(d, (140, 440), "h1 right and h2 wrong: 0.8 x 0.4 = 0.32\nboth right: 0.8 x 0.6 = 0.48\nboth wrong: 0.2 x 0.4 = 0.08  (tie total 0.56)\nh1 wrong and h2 right: 0.2 x 0.6 = 0.12", 28, INK, maxw=760)
        if step >= 2:
            formula(im, (515, 690), r"P(\mathrm{choose}\ h_1)=0.32+\frac{0.56}{2}=0.60", 52, "mm", maxw=760)
        if step >= 3:
            box(d, (990, 230, 1820, 760), "", fill=CARD, outline=ORANGE, width=4)
            d.text((1030, 250), "Scenario 2: TEN training games", font=font(36, True), fill=ORANGE)
            a, t, b = CLOSE10
            hbar(d, 1030, 330, 750, [(a, PALE_GR, GREEN, f"h1 {a:.3f}"), (t, PANEL, GREY, ""), (b, PALE_RE, RED, "")], 80, 28)
            text_block(d, (1030, 440), f"X1 errors of h1 ~ Binomial(10, 0.2)\nX2 errors of h2 ~ Binomial(10, 0.4)\nP(X1 < X2) = {a:.4f}\nP(X1 = X2) = {t:.4f}   (ties)\nP(X1 > X2) = {b:.4f}", 28, INK, maxw=760)
            formula(im, (1405, 690), r"P(\mathrm{choose}\ h_1)=%.4f+\frac{%.4f}{2}=%.4f" % (a, t, a + t / 2), 46, "mm", maxw=760)
        if step >= 4:
            box(d, (100, 800, W - 100, 990), "", fill=PALE_PU, outline=PURPLE, width=3)
            text_block(d, (140, 820), "Expected estimation error (best prophet 0.2, wrong choice costs 0.2):  scenario 1: 0.4 x 0.2 = 0.08.   scenario 2: %.4f x 0.2 = %.4f.\nExpected test error:  0.2 + estimation error:  0.28 and %.4f.   More games, a better choice." % (1 - a - t / 2, (1 - a - t / 2) * 0.2, 0.2 + (1 - a - t / 2) * 0.2), 30, INK, maxw=1640)
    return p

CLOSE10 = pick_probs(10, 0.2, 0.4)

def p_defn(term, meaning, example=None):
    def p(d, im):
        box(d, (140, 230, 1300, 330), term, fill=PALE_PU, outline=PURPLE, size=54, color=PURPLE, bold=True)
        text_block(d, (180, 400), meaning, 50, INK, maxw=W - 360)
        if example:
            box(d, (140, 780, W - 140, 960), "", fill=PALE_TE, outline=TEAL)
            text_block(d, (180, 805), "Example: " + example, 38, TEAL, maxw=W - 400)
    return p

def p_policy(items):
    def p(d, im):
        y = 240
        for t in items:
            d.ellipse([100, y + 22, 116, y + 38], fill=PURPLE)
            y = text_block(d, (140, y), t, 42, INK, maxw=W - 300) + 22
    return p


# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lectures zero and one: what machine learning is, and the football prophets, who teach us risk and overfitting. You need only school-level probability, which I will refresh. Overfitting, and the difference between true and empirical risk, come back in almost every exam, so we will draw every step.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's questions", [
        "A computer can multiply any two numbers perfectly. Can it recognise a face in a photo?",
        "Nobody can write down the rules of a face. So how do we teach a computer anyway?  Answer: by examples.",
        "A football prophet predicts one match correctly. Should you trust him?",
        "  Answer in this video: no. The more prophets, and the fewer matches, the easier it is to be fooled by luck."]),
      "Today's questions. A computer multiplies perfectly, but can it recognise a face? Nobody can write the rules of a face, so we teach with examples: that is machine learning. And a football prophet predicts one match correctly. Should you trust him? No. With many prophets and few matches, somebody always looks great by luck. That is overfitting."),
    S(custom("Where we are", p_where(3)),
      "Where are we? Seven stages. Today we finish the introduction and start the foundations. This video explains what changes with machine learning, then introduces the football prophets. The next video gives them formal names: ERM, bias, estimation error and PAC learning."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/2): probability", [
        "A probability is a number from 0 to 1: the fraction of times something happens in many repeats. 0.3 means 30 percent.",
        "Complement: the chance that something does NOT happen is 1 minus its probability.",
        "Independent events: the chance that both happen is the product. Two fair coins both heads: 0.5 x 0.5 = 0.25.",
        "Average (expected value): add the values and divide by how many there are."]),
      "What you need first. A probability is a number between zero and one: the fraction of times something happens in many repeats. Zero point three means thirty percent. The chance that something does not happen is one minus its probability. For independent events, the chance that both happen is the product: two fair coins both land heads with probability zero point five times zero point five, which is zero point two five. An average is the sum divided by how many values there are.", chapter="What you need first"),
]
SCENES += derivation_steps("What you need first (2/2): notation", [
    (r"\sum_{i=1}^{4} a_i\ =\ a_1+a_2+a_3+a_4", "the big sigma means: add the terms, with i running from 1 to 4",
     "Two pieces of notation. The big sigma means add up. The i below it says where the counter starts, and the number above says where it stops. So the sum over i from one to four of a sub i is a one plus a two plus a three plus a four. With a sub i equal to i, that is ten."),
    (r"\frac{1}{n}\sum_{i=1}^{n} a_i", "the average of n numbers: add them all, divide by n",
     "Dividing by n turns a sum into an average. One over n times the sum over i from one to n of a sub i. The average of two, four and six is the sum, twelve, divided by three, which is four."),
    (r"\mathbf{1}[\,A\,]\ =\ \begin{cases}1 & A\ \mathrm{true}\\ 0 & A\ \mathrm{false}\end{cases}".replace(r"\begin{cases}1 & A\ \mathrm{true}\\ 0 & A\ \mathrm{false}\end{cases}", r"1\ \mathrm{if}\ A\ \mathrm{is\ true,\ else}\ 0"), "the indicator: a switch that is 1 when the statement is true and 0 when it is false",
     "The last piece is the indicator, a bold one with a statement in brackets. It is a switch: one if the statement is true, zero if false. Add up indicators of mistakes and you count the mistakes. We will use exactly this in a few minutes."),
], legend=[(r"\sum", "add up the terms"), (r"n", "how many numbers"), (r"\mathbf{1}[A]", "1 if A is true, else 0")], size=60)

# ---------------- Chapter 3: Classical CS vs ML ----------------
SCENES += [
    S(custom("Computer science so far", p_pipeline(3)),
      "Classical computer science follows a fixed path. First you receive a problem. Second, you describe the objective formally. Third, you turn it into a mathematical problem.",
      chapter="Classical CS vs ML"),
    S(custom("Computer science so far", p_pipeline(5)),
      "Fourth, you write an algorithm: unambiguous steps. Fifth, you implement it in code. The lecture compares the computer to a golem, the clay figure that does exactly what it is told."),
    S(custom("Example 1: multiplication", p_mult_knap(0)),
      "Example one: multiplication. The objective is a times b. As a math problem: add a to itself b times. For three times four, that is three plus three plus three plus three, which is twelve. An easy loop, and the computer scientist asks only: can we do it more efficiently?"),
    S(custom("Examples 1 and 2: multiplication and knapsack", p_mult_knap(1)),
      "Example two: knapsack. Ten items, each with a value and a weight, and a bag carrying at most thirty. Which items give the largest total value? Choose y one to y ten, each zero or one, where one means take the item, to maximise the sum of y i times v i, subject to the sum of y i times w i being at most thirty."),
    S(custom("Examples 1 and 2: multiplication and knapsack", p_mult_knap(2)),
      "A naive solution: try every combination. Ten yes-or-no choices give two to the power of ten, which is one thousand and twenty-four combinations. The objective is clear, and the only open question is speed. In both examples, the objective is a known function of the input."),
    S(custom("Face detection", p_face(0)),
      "Now face detection. Given an image, does it contain a human face? What is the mathematical objective? What is the algorithm? Nobody knows. The lecture says: it seems hopeless."),
    S(custom("Face detection", p_face(1)),
      "Some very smart people tried. A sliding window slides a box over the image and tests each box. Some boxes land on faces, and many land on shirts, arms and background."),
    S(custom("Face detection", p_face(2)),
      "Hand-written rules break. Lighting and shadows change every pixel. Faces come in different poses and sizes. Glasses, hats and hands hide parts of the face. People differ in age and appearance. No formula from pixels to the word face can be written by hand."),
    S(custom("Enter machine learning", p_ml_vs_cs(0)),
      "So we change the approach. In classical computer science, a person writes the algorithm, and the machine turns an input into an output."),
    S(custom("Enter machine learning", p_ml_vs_cs(1)),
      "In machine learning, we do not write the algorithm. We show examples: for face detection, many images with faces and many without, each with its answer. A learner finds a rule that separates them. That rule, called a model, is then used on new images."),
    S(custom("Enter machine learning", p_ml_vs_cs(2)),
      "In one sentence: instead of writing the algorithm, we show examples and the computer learns it. This is very different from your earlier courses, Intro, data structures and algorithms. The lecturer added that for hard optimisation problems one can also learn from good solutions, but that is a direction, not a proof."),
    S(custom("Classical CS or ML?", p_when_table(0)),
      "Rule of thumb: if the objective is only given by examples, use machine learning; if it is a known function of the input, use classical computer science. An exercise from the lecture: computing a square root, a free-form chat system, an ATM operating system, an optimal travelling salesman solver, and X-ray diagnosis. Pause and decide for each one.", pause=8.0),
    S(custom("Classical CS or ML?", p_when_table(2)),
      "A square root is an exact, known function, for example computed with Newton's method: classical computer science. A free-form chat system is machine learning: there is no formula for a good reply, so it is learned from huge amounts of text."),
    S(custom("Classical CS or ML?", p_when_table(5)),
      "An ATM operating system is classical: the rules for balance, PIN and dispensing are exact and must be guaranteed. The travelling salesman solver is classical too: hard, but the objective, the shortest tour, is a known function. X-ray diagnosis is machine learning, because the right label is defined by examples labelled by experts."),
    S(custom("Successes of machine learning", p_success(3)),
      "Machine learning has many success stories. Chat assistants that write free-form text. Medical imaging, such as reading brain scans. And protein structure prediction, the AlphaFold family, which earned a Nobel prize."),
    S(custom("Successes of machine learning", p_success(6)),
      "Also voice assistants, web search, and generated images. The lecturer added two remarks. Models can solve math problems when the answer can be checked automatically. And self-driving cars are advanced, but a mistake is costly, and regulation applies."),
]
SCENES += pause_question(
    "Which of these tasks is best solved with machine learning?",
    ["Sorting a list of numbers", "Finding the shortest route on a given map", "Deciding whether a photo contains a cat", "Computing 17 times 23"], 2,
    "Sorting, shortest routes and multiplication are known functions with exact algorithms. A cat has no formula: we learn it from labelled photos.",
    "Pause and think. Which of these is best solved with machine learning? Sorting a list, finding the shortest route on a given map, deciding whether a photo contains a cat, or computing seventeen times twenty-three?",
    "The answer is C, the cat. The other three are known functions with exact algorithms. For the cat there is no formula, so we learn it from labelled photos."
)

# ---------------- Chapter 4: The recipe and the course rules ----------------
SCENES += [
    S(bullets("What this course is", [
        "A practical approach: teach some of the most useful ideas in ML.",
        "Goal 1: understand the main ideas that make ML work.",
        "Goal 2: be able to choose the right method for a given problem.",
        "Goal 3: implement the methods in code to solve interesting problems.",
        "  Not covered deeply: statistical learning theory, and most of deep learning (see IDL and AML courses). The focus is supervised learning."]),
      "Now the course itself. It is practical, with three goals: understand the main ideas that make machine learning work, choose the right method for a problem, and implement it in code. We will not go deep into statistical learning theory. The focus is supervised learning, where every example comes with its answer, with a taste of generative and self-supervised learning. The courses IDL and AML go further.",
      chapter="The recipe and the course"),
    S(custom("The learning recipe", p_recipe(1)),
      "The backbone of the course: the learning recipe, five ingredients. Every method we study fills them in. Ingredient one: the data. Examples, each with an input x and an answer y, drawn from an unknown distribution. For our prophets: match details and the result."),
    S(custom("The learning recipe", p_recipe(2)),
      "Ingredient two: the hypothesis class, the set of models we allow. In our story, the pool of prophets."),
    S(custom("The learning recipe", p_recipe(3)),
      "Ingredient three: the loss, also called risk, which says how we count the mistakes of a model. A wrong prediction costs one."),
    S(custom("The learning recipe", p_recipe(4)),
      "Ingredient four: the learning algorithm. Pick the model with the fewest mistakes on the data. This is called empirical risk minimization, or ERM, and it is the core algorithm of the next video."),
    S(custom("The learning recipe", p_recipe(5)),
      "Ingredient five: evaluation. We measure mistakes on new data, not on the data we learned from. Forgetting this is the source of overfitting. For every new method, ask: what are its data, class, loss, algorithm and evaluation?"),
    S(custom("Course roadmap", p_roadmap(7)),
      "The roadmap. Week zero, the intro. Weeks one and two, foundations: prophets, risk, ERM, overfitting and PAC. Weeks two to four, classical methods: nearest neighbors, K-means, trees, ensembles. Weeks four to six, linear models. Weeks six to ten, deep learning. Weeks ten to twelve, probabilistic machine learning. Week twelve, PCA; week thirteen, review."),
    S(custom("Grading", p_grade(0)),
      "Course requirements. Lectures are highly recommended. You must submit five exercises, which are twenty percent of the grade, and there is an exam, which is eighty percent."),
    S(custom("Grading", p_grade(1)),
      "There is also an attendance bonus, called Magen. With about fifty percent attendance, two and a half points move from the exam weight to the homework weight, and with eighty-five percent, five points. The final grade is the maximum of the normal grade and the moved-weights grade, so attendance can only help."),
    S(custom("Grading", p_grade(2)),
      "A check. Exam sixty, homework one hundred, five points moved. Normal: forty-eight plus twenty is sixty-eight. With the bonus: zero point seven five times sixty is forty-five, plus zero point two five times one hundred is twenty-five, which is seventy. Final grade: seventy. Check-in is by app; signing in for someone else goes to the disciplinary committee. Free listeners may attend, but cannot ask questions or submit work."),
    S(custom("Course policies: what matters for the exam", p_policy([
        "The exam has NO formula sheet. Formulas and derivations must be remembered or re-derivable.",
        "If an exam question needs code, pseudocode is fine: the logic is graded, not the syntax.",
        "The exam includes specific questions that test your understanding of the homework.",
        "Homework is individual. You may discuss, but never submit a solution written by another student or by AI. AI may be used only to understand.",
        "Absences for reserve duty, medical or other justified reasons do not count against you. Communication goes through Moodle. Free listeners may attend but cannot ask questions or submit exercises or the exam."])),
      "Policies you must know. Important for the exam: there is no formula sheet, so formulas and derivations must be remembered or re-derived. If a question needs code, pseudocode is fine: the logic is graded, not the syntax. The exam also tests your understanding of the homework, so do it yourself. Homework is individual: discuss if you like, but never submit work by another student or by AI. A tip from the lecturer's exam cover: in any section you may write I do not know, and get twenty percent of that section's points. Never leave a section empty.",
      exam="No formula sheet; homework questions appear on the exam"),
]

# ---------------- Chapter 5: Prophets and risk ----------------
SCENES += [
    S(custom("The prophets", p_pool(0)),
      "The real story. You want to predict the result of a football game. The lecture uses basketball, but the mathematics is identical. You have no idea how, but some prophets claim they can.",
      chapter="Prophets and risk"),
    S(custom("The prophets", p_pool(1)),
      "Each prophet looks at the match details and announces a result: home team wins, or away team wins. Some are right more often than others."),
    S(custom("The prophets", p_pool(2)),
      "The task of the learning algorithm: choose the prophet that makes the fewest errors. Everything in this week is about how well we can do that, and about how we can be fooled."),
    S(custom("One prophet: how often does he miss?", p_single(0)),
      "Start with one prophet. How often does he miss? This error rate is called the risk. The true risk is his actual error rate over all games in the world, past and future, also called the population error. Say it is zero point three: he is wrong in thirty percent of all games. We almost never know it, so we must estimate it."),
    S(custom("One prophet: how often does he miss?", p_single(1)),
      "We estimate it by testing him on n matches and counting his mistakes. Sample A has ten matches, and he errs twice. The estimate is two out of ten, zero point two."),
    S(custom("One prophet: how often does he miss?", p_single(2)),
      "Sample B has ten different matches, and now he errs four times. The estimate is zero point four."),
    S(custom("One prophet: how often does he miss?", p_single(3)),
      "Same prophet, same true risk of zero point three, two different estimates. The estimate from a sample is the empirical risk, and it can differ from the true risk simply by chance. This imperfect estimate is the source of every problem in this video."),
]
_risk = derivation_steps("True risk and empirical risk", [
    (r"L_{\mathrm{true}}(h)=\mathbb{P}_{(x,y)\sim D}\,[\,h(x)\neq y\,]", "true risk: the probability of a mistake on a fresh example drawn from the world, D",
     "In formulas. The true risk of a prophet h, L true of h, is the probability that h errs on a fresh match x with true result y, drawn from the world's distribution D, all games of all times. We cannot compute it, because we do not know D."),
    (r"L_{\mathrm{emp}}(h)=\frac{1}{n}\sum_{i=1}^{n}\mathbf{1}\,[\,h(x_i)\neq y_i\,]", "empirical risk: the fraction of mistakes on the n matches we tested",
     "The empirical risk, L emp of h, is one over n times the sum over i from one to n of the indicator that h's prediction on match i differs from the true result y i: errors divided by games. Important for the exam: state both definitions and how they differ."),
    (r"L_{\mathrm{emp}}=\frac{1}{10}\,(0+0+1+0+0+0+0+1+0+0)=\frac{2}{10}=0.2", "sample A: 10 matches, errors on matches 3 and 8",
     "Sample A with numbers. Ten matches, a one for each of the two mistakes, zeros elsewhere. One over ten times two is zero point two. The true risk may be zero point three, but the empirical risk is zero point two."),
], legend=[(r"h", "a prophet (a predictor)"), (r"D", "distribution of all games"), (r"n", "number of tested matches"), (r"\mathbf{1}[\cdot]", "1 if true, else 0")], size=60)
_risk[1].exam = "Define true vs empirical risk"
SCENES += _risk


# ---------------- Chapter 6: Luck and overfitting ----------------
SCENES += [
    S(custom("Two prophets, one game", p_one_game(0)),
      "Now two prophets. Prophet h one is true: he never errs. Prophet h two is false: he errs on thirty percent of matches. The algorithm chooses the prophet that predicts correctly. But we see only one game. What is the chance that we choose h one?"),
    S(custom("Two prophets, one game", p_one_game(1)),
      "One game is played. With probability zero point three, h two is wrong, and only h one is right, so we choose h one. With probability zero point seven, h two is right too. A tie, and the game tells us nothing."),
    S(custom("Two prophets, one game", p_one_game(2)),
      "So the slide's answer: in thirty percent of experiments we clearly choose the true prophet, and in seventy percent we cannot tell. With one game, the learner is nearly blind."),
    S(custom("Two prophets, one game", p_one_game(3)),
      "A note on conventions. The slide counts only clear wins. If ties are broken by a coin flip, as the lecture does later, half of the seventy percent joins the thirty: zero point three plus zero point seven times a half, which is zero point six five. Always check the convention."),
    S(custom("Overfitting: first definition", p_defn(
                 "Overfitting",
                 "Choosing a prophet with LOW empirical risk but HIGH true risk. He did well on the matches we saw by luck, and in practice he makes many errors.",
                 "h2 is right on our one game by luck, and he still errs on 30 percent of all matches. We usually want to avoid overfitting.")),
      "A key word: overfitting. It means choosing a prophet with low empirical risk but high true risk. He looked good on the matches we saw, by luck, but in practice errs a lot. Important for the exam: overfitting appears in both of the lecturer's exams in disguise, for example why a deeper tree or a smaller K overfits more, and which of two fitted curves is overfitted. Every answer starts with the definition: low training error, high true error.",
      exam="Overfitting: Moed A Q2c, Q3b; older exams too"),
    S(custom("Two false prophets, one game", p_two_false(1)),
      "A harder case: no prophet is true. h one errs ten percent of the time, h two fifteen percent, independently. One game. First case: h one is right, probability zero point nine, and h two is wrong, probability zero point one five. Together, zero point one three five. We choose h one: a good outcome, thirteen and a half percent."),
    S(custom("Two false prophets, one game", p_two_false(2)),
      "Second case: h one is wrong, probability zero point one, and h two is right, probability zero point eight five. Together, zero point zero eight five. We choose h two, the worse prophet. This is overfitting: the algorithm picks a worse prophet because it was lucky on one game. Eight and a half percent."),
    S(custom("Two false prophets, one game", p_two_false(3)),
      "Third and fourth cases: both right, zero point nine times zero point eight five, which is zero point seven six five, or both wrong, zero point one times zero point one five, which is zero point zero one five. The prophets agree: a tie. Ties total zero point seven eight. Check: thirteen and a half plus eight and a half plus seventy-eight is one hundred percent."),
]
SCENES += pause_question(
    "Two false prophets: h1 errs 10 percent, h2 errs 15 percent, independently. One game. What is the probability that we choose the WORSE prophet h2 outright (no ties, no coin flip)?",
    ["13.5 percent", "8.5 percent", "15 percent", "78 percent"], 1,
    "Choosing h2 outright needs h1 wrong (0.1) and h2 right (0.85): 0.1 x 0.85 = 0.085, that is 8.5 percent.",
    "Pause and think. h one errs ten percent, h two fifteen percent, independently, one game. What is the probability that we choose the worse prophet, h two, outright, with no ties and no coin flip?",
    "The answer is B, eight and a half percent. We need h one to be wrong, probability zero point one, and h two to be right, probability zero point eight five. Zero point one times zero point eight five is zero point zero eight five."
)

# ---------------- Chapter 7: More matches, more prophets ----------------
SCENES += [
    S(bullets("How can we do better?", [
        "With one game the odds are not great.",
        "Idea: estimate each prophet's risk better, by evaluating on n matches instead of 1.",
        "The harder the task (similar true risks, many prophets), the more matches we need."]),
      "The odds are not great with one game. The lecture's answer: estimate each prophet's risk better, by testing on n matches, not on one.",
      chapter="More matches, more prophets"),
    S(custom("Two prophets, n matches", p_nmatch(0)),
      "Back to the true prophet h one and the false prophet h two, who errs thirty percent. We choose h one unless the false prophet makes no error at all. With one match, the false prophet is right with probability zero point seven: he fools us seventy percent of the time."),
    S(custom("Two prophets, n matches", p_nmatch(1)),
      "With two matches, he must be right twice. Zero point seven times zero point seven is zero point four nine."),
    S(custom("Two prophets, n matches", p_nmatch(2)),
      "With ten matches, zero point seven to the power of ten is only about zero point zero two eight. Less than three percent."),
    S(custom("Two prophets, n matches", p_nmatch(3)),
      "With one hundred matches, zero point seven to the power of one hundred is about three times ten to the minus sixteen. So the chance that we choose the true prophet is more than ninety-nine point nine nine nine percent. The lecture's conclusion: more matches drastically improve learning."),
    S(custom("Two close prophets", p_close(1)),
      "It is harder when true risks are similar: twenty percent for h one, twenty-one percent for h two. With a hundred matches, ERM chooses h one only about fifty-three percent of the time, and the worse h two about forty percent; the rest are ties. These are exact binomial values."),
    S(custom("Two close prophets", p_close(2)),
      "With a thousand matches, h one is chosen about seventy percent of the time."),
    S(custom("Two close prophets", p_close(3)),
      "With ten thousand matches, about ninety-six percent. We need around ten thousand matches to separate twenty percent from twenty-one percent reliably."),
    S(custom("Two close prophets", p_close(4)),
      "The closer the prophets are, the more matches we need. Later we will not insist on the very best prophet, only one that is not much worse. That is the approximately in approximately correct, next video."),
    S(custom("The same experiment in code", p_code(0)),
      "The slide runs the same experiment in Python, as does the homework. The array risks holds the true risks of h one and h two. T is the number of experiments, one hundred thousand. For each n, we run all experiments at once."),
    S(custom("The same experiment in code", p_code(1)),
      "The function binomial draws, for each prophet in each experiment, the number of errors among n games. Each of the T rows is one experiment: the errors of h one and of h two."),
    S(custom("The same experiment in code", p_code(2)),
      "ERM picks the prophet with fewer errors. The first mean is the fraction of experiments in which h one has strictly fewer errors than h two. The second is the reverse. Ties count for neither."),
    S(custom("The same experiment in code", p_code(3)),
      "The output matches our exact numbers up to simulation noise: about fifty-four and thirty-nine percent for a hundred matches, seventy and twenty-eight for a thousand, ninety-six and four for ten thousand."),
    S(custom("m false prophets, n matches", p_matrix(0)),
      "Now many prophets. With more than two, finding the lowest true risk is harder. In the slide's table each row is a game, each column is a prophet, and a one means the prophet was correct. Here: ten prophets, ten games."),
    S(custom("m false prophets, n matches", p_matrix(1)),
      "Count the ones in each column. Prophet zero is correct twice, prophet one never, prophet two nine times, prophet three three times, and so on. The best columns, p two, p six and p seven, are all correct nine times out of ten."),
    S(custom("m false prophets, n matches", p_matrix(2)),
      "Three prophets tie at nine out of ten, an empirical risk of zero point one, and ERM must break a three-way tie. With ten games it is far from clear which is truly best. With many prophets, some look good purely by chance."),
    S(custom("Many prophets, few matches", p_lucky(0)),
      "Let's make the danger concrete. Take five hundred prophets who all just guess, so every true risk is zero point five, and test them on ten games. One guessing prophet is right on all ten games with probability one half to the power of ten, one over one thousand and twenty-four."),
    S(custom("Many prophets, few matches", p_lucky(1)),
      "With five hundred of them, the chance that at least one looks perfect is one minus the chance that none does: one minus, one minus one over one thousand and twenty-four, to the power of five hundred. About zero point three nine."),
    S(custom("Many prophets, few matches", p_lucky(2)),
      "So in about four experiments out of ten, ERM proudly picks a prophet with empirical risk zero and true risk zero point five. That is overfitting. Important for the exam: more prophets, or fewer examples, means more overfitting; more examples means less. The lecturer's exams use exactly this reasoning.",
      exam="More hypotheses / fewer examples: more overfitting"),
]

# ---------------- Chapter 8 (same chapter group): practice ----------------
SCENES += [
    S(custom("Practice: Exercise 1, scenarios 1 and 2", p_exercise1(0)),
      "Practice. The prophets simulation in Exercise one uses this machinery. I reconstruct the questions from the code skeleton, because the assignment sheet was not available. Two prophets, true risks zero point two and zero point four. In scenario one, ERM sees one training game; in scenario two, ten games. We compute the theory, so you can check your simulation.",
      chapter="Practice and wrap-up"),
    S(custom("Practice: Exercise 1, scenarios 1 and 2", p_exercise1(1)),
      "Scenario one. h one is right with probability zero point eight, h two with zero point six. h one right and h two wrong: zero point eight times zero point four, zero point three two, a clear win. Both right: zero point four eight. Both wrong: zero point zero eight. Those make the tie, zero point five six. h one wrong and h two right: zero point one two."),
    S(custom("Practice: Exercise 1, scenarios 1 and 2", p_exercise1(2)),
      "With ties broken by a fair coin, ERM chooses the better prophet with probability zero point three two plus half of zero point five six: zero point three two plus zero point two eight, which is zero point six. So ERM picks the worse prophet forty percent of the time."),
    S(custom("Practice: Exercise 1, scenarios 1 and 2", p_exercise1(3)),
      "Scenario two, ten games. The errors of h one are binomial with ten trials and chance zero point two; for h two, zero point four. ERM chooses h one when its count is smaller. Summing over all pairs of counts, h one has fewer errors with probability about zero point seven seven five six, and a tie has probability about zero point one one nine three, half of which goes to h one. So ERM chooses the better prophet with probability about zero point eight three five."),
    S(custom("Practice: Exercise 1, scenarios 1 and 2", p_exercise1(4)),
      "What the exercise reports. Estimation error, defined next video, is the true risk of the chosen prophet minus the best true risk, here zero point two. In scenario one, ERM picks the worse prophet forty percent of the time, so the expected estimation error is zero point zero eight, and the expected test error is zero point two eight. In scenario two, the expected estimation error drops to about zero point zero three three."),
]
SCENES += [
    S(bullets("Common mix-ups", [
        "True risk is NOT the error on our sample. It is the error over ALL games, and we cannot compute it. Empirical risk is the error on the n matches we tested.",
        "A prophet who is right on every tested match is NOT necessarily a good prophet: with many prophets or few matches, luck wins.",
        "More matches help; more prophets (with the same matches) hurt: more chances to find a lucky fraud.",
        "'Choose h1' means different things on different slides: clear wins only (slides 7, 9), or ties split by a coin flip (slide 21). Check the convention.",
        "Probabilities and percent: use fractions (0.3), not percent, inside formulas."]),
      "Common mix-ups. One: true risk is not the error on our sample; that is the empirical risk. Two: a prophet right on every tested match is not necessarily good; with many prophets or few matches, luck wins. Three: more matches help, but more prophets with the same matches hurt. Four: check whether choose h one uses a coin flip on ties. Five: inside formulas use fractions like zero point three, not percent."),
    S(bullets("Summary", [
        "Classical CS: objective known, write the algorithm. ML: objective only by examples, learn the algorithm.",
        "Learning recipe: data, hypothesis class, loss, learning algorithm (ERM), evaluation on new data.",
        "True risk = error over all games (unknown). Empirical risk = fraction of mistakes on n tested matches (an estimate).",
        "Overfitting: low empirical risk but high true risk. Caused by luck: more prophets and fewer matches make it more likely.",
        "More matches drastically help: 0.7^100 is about 3 x 10^-16; close prophets (20 vs 21 percent) need about 10,000 matches."]),
      "Summary. Classical computer science writes the algorithm for a known objective; machine learning learns it from examples. The recipe: data, hypothesis class, loss, ERM, and evaluation on new data. True risk is the error over all games, which we cannot compute; empirical risk is the fraction of mistakes on tested matches, an estimate. Overfitting is a low empirical risk with a high true risk, caused by luck, and more likely with more prophets and fewer matches. More matches help a lot, but close prophets need many."),
    S(bullets("Answer from memory before video 2", [
        "1. What is the difference between the true risk and the empirical risk of a prophet? Which can we compute?",
        "2. What is overfitting? Why do more prophets and fewer matches make it more likely?",
        "3. Two prophets with true risks 0.2 and 0.4 see ONE game. How do you compute the chance that ERM chooses the better one (ties by coin flip)?"]),
      "Answer three questions from memory. One: what is the difference between true and empirical risk, and which can we compute? Two: what is overfitting, and why do more prophets and fewer matches make it more likely? Three: two prophets with true risks zero point two and zero point four see one game. How do you compute the chance that ERM chooses the better one, with ties broken by a coin flip? See you in video two."),
]


QUESTIONS = [
    {"q": "Which task is best solved with machine learning rather than a classical algorithm?",
     "options": ["Sorting 1000 numbers", "Computing a shortest route on a known map", "Deciding whether a photo contains a face", "Multiplying two integers"],
     "answer": 2,
     "explain": "A face has no formula and no known algorithm, but we can show many labelled examples. The other three are known functions with exact algorithms (week 0, slide 8)."},
    {"q": "What is overfitting?",
     "options": ["The chosen prophet has high empirical risk and low true risk",
                 "The chosen prophet has low empirical risk but high true risk",
                 "The learning algorithm runs too slowly",
                 "We use too many test matches"],
     "answer": 1,
     "explain": "Overfitting means the chosen hypothesis looked good on the sample (low empirical risk) by luck, but has a high true risk: a large gap between the two. (Like 2026 Moed A, Q2c and Q3b.)",
     "exam": True},
    {"q": "A true prophet h1 (never errs) and a false prophet h2 (errs 30 percent) are tested on ONE game. In what fraction of experiments is h1 chosen outright, without a tie or coin flip?",
     "options": ["0.3", "0.7", "0.65", "1.0"],
     "answer": 0,
     "explain": "h1 is chosen outright only when h2 is wrong on the game: probability 0.3. In the other 0.7 both are right (a tie). With a coin flip on ties it would be 0.3 + 0.7/2 = 0.65."},
    {"q": "Two false prophets: h1 errs 10 percent, h2 errs 15 percent, independently, one game. What is the probability that h2 is chosen outright (h1 wrong, h2 right)?",
     "options": ["0.135", "0.085", "0.15", "0.78"],
     "answer": 1,
     "explain": "P(h1 wrong) x P(h2 right) = 0.1 x 0.85 = 0.085. For comparison h1 right and h2 wrong is 0.9 x 0.15 = 0.135, and the ties total 0.78; 0.135 + 0.085 + 0.78 = 1."},
    {"q": "A prophet errs on 3 of 12 test matches. His empirical risk is:",
     "options": ["3", "0.25", "0.3", "unknown until we know the true risk"],
     "answer": 1,
     "explain": "Empirical risk = (1/n) sum of the mistake indicators = 3/12 = 0.25. It is computed from the sample, unlike the true risk."},
    {"q": "Which statement about the true risk is correct?",
     "options": ["It is the error on the training matches", "It can always be computed exactly", "It is the probability of a mistake on a fresh example from D, and we usually cannot compute it", "It is always at least as large as the empirical risk"],
     "answer": 2,
     "explain": "L_true(h) = P over (x,y) from D of [h(x) != y]. It needs the unknown distribution D. It is not always larger than the empirical risk; for the chosen hypothesis it usually is, which is the generalization gap.",
     "exam": True},
    {"q": "You keep the number of test matches fixed and add more and more prophets to the pool. What happens to the chance that ERM picks a lucky, bad prophet?",
     "options": ["It decreases", "It increases", "It stays the same", "It becomes zero"],
     "answer": 1,
     "explain": "Each extra prophet is another chance to look good by luck. With 500 guessing prophets on 10 games, about 39 percent of experiments produce a prophet that looks perfect. More examples reduce this chance.",
     "exam": True},
    {"q": "Final grade = max(0.8 E + 0.2 H, (0.8 - x) E + (0.2 + x) H). With E = 50, H = 90 and x = 0.025, what is the final grade?",
     "options": ["58", "59", "60", "62"],
     "answer": 1,
     "explain": "Normal: 0.8 x 50 + 0.2 x 90 = 40 + 18 = 58. With the bonus: 0.775 x 50 + 0.225 x 90 = 38.75 + 20.25 = 59. The maximum is 59."},
    {"q": "Two prophets have true risks 0.20 and 0.21. Roughly how many matches does ERM need before it chooses the better prophet about 96 percent of the time?",
     "options": ["10", "100", "1000", "10000"],
     "answer": 3,
     "explain": "Exact values: n = 100 gives 53.5 percent, n = 1000 gives 70.1 percent, n = 10000 gives 95.9 percent. Close prophets need many matches."},
    {"q": "Explain in your own words why a prophet who predicted every one of 5 matches correctly may still be a bad choice. Use the words true risk, empirical risk and overfitting.",
     "open": True,
     "explain": "His empirical risk on the 5 matches is 0, but that is only an estimate of his true risk from a tiny sample. A prophet with a high true risk can be right 5 times by luck (a coin-flip prophet does it with probability 1/32), and if the pool is large, some prophet will almost certainly look perfect. Choosing him is overfitting: low empirical risk, high true risk. More matches, or a smaller pool, make the estimate trustworthy.",
     "exam": True},
    {"q": "Two prophets have true risks 0.2 (h1) and 0.4 (h2). ERM sees ONE game and breaks ties with a fair coin. Compute the probability that it chooses h1, and the expected estimation error.",
     "open": True,
     "explain": "h1 right and h2 wrong: 0.8 x 0.4 = 0.32 (clear win). Both right: 0.8 x 0.6 = 0.48, both wrong: 0.2 x 0.4 = 0.08, so a tie has probability 0.56. P(choose h1) = 0.32 + 0.56/2 = 0.60. h1 wrong and h2 right: 0.2 x 0.6 = 0.12, so P(choose h2) = 0.12 + 0.28 = 0.40. Estimation error when h2 is chosen is 0.4 - 0.2 = 0.2, so the expected estimation error is 0.4 x 0.2 = 0.08. (Exercise 1, scenario 1.)"},
]

CHEATSHEET = [
    "Classical CS: objective is a known function, write the algorithm. ML: objective only by examples, learn the algorithm from data.",
    "Learning recipe: (1) data (x,y) ~ D, (2) hypothesis class H, (3) loss, (4) learning algorithm = ERM (fewest mistakes on the data), (5) evaluation on NEW data.",
    "True risk L_true(h) = P_{(x,y)~D}[h(x) != y] (all games, unknown). Empirical risk L_emp(h) = (1/n) sum_{i=1..n} 1[h(x_i) != y_i] (the n tested matches).",
    "Overfitting: the chosen h has low empirical risk but high true risk (large generalization gap). More prophets or fewer matches: more overfitting.",
    "True prophet vs 30%-error prophet, 1 game: clear win 0.3, tie 0.7 (with coin flip: 0.3 + 0.7/2 = 0.65). With n games the false prophet survives only with 0.7^n (0.7^100 = 3.2e-16).",
    "Two false prophets (10% and 15%), 1 game: choose h1 0.135, choose h2 0.085, tie 0.78. Close prophets (20% vs 21%): n = 100 -> 53.5% / 39.6%, n = 10000 -> 95.9% / 3.9%.",
    "ERM with 500 guessing prophets and 10 games: P(some prophet is perfect) = 1 - (1 - 2^-10)^500 = 0.39.",
    "Course: exam 80%, homework 20%, NO formula sheet, pseudocode is fine, homework questions appear on the exam. Final = max(0.8E+0.2H, (0.8-x)E+(0.2+x)H).",
]

EXAM_FOCUS = [
    "Definitions: true (population) risk vs empirical risk, and overfitting as 'low empirical risk but high true risk'. Every later question on ERM, test sets and bias-variance starts here.",
    "Reasoning about luck: more hypotheses or fewer examples make overfitting more likely. The lecturer's exams ask this for kNN vs trees (Moed A Q2c) and for ridge curves (Moed A Q3).",
    "Computing by hand the chance ERM picks the better of two prophets (clear wins, ties, coin flip); it is on the slide 'What you should be able to do'.",
    "Course rules: no formula sheet, pseudocode allowed, homework questions can appear on the exam, and 'I do not know' earns 20 percent of a section.",
]

EXAM_PRACTICE = [
    "2026 Moed A, Question 2c (6 points in Q2): how does the risk of overfitting change for a decision tree and for k-NN when k is increased? (exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf",
    "2026 Moed A, Question 3: ridge curves A and B, which lambda, which curve has high bias and which overfits (exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf",
    "Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed B, Question 6, logistic regression whose training loss is much smaller than its validation loss (exams/67577_2019_2_2_1.pdf). Our answer: (b).",
]

RECITATION_PRACTICE = [
    "Exercise 1, Part 2, scenario 1 ('2 Prophets, 1 Game', true risks 0.2 and 0.4): predict by hand the chance ERM picks the better prophet (0.60), then run the simulation and compare.",
    "Exercise 1, Part 2, scenario 2 ('2 Prophets, 10 Games'): compute P(X1 < X2) + P(X1 = X2)/2 for X1 ~ Bin(10, 0.2) and X2 ~ Bin(10, 0.4) (about 0.835).",
    "Lecture 1 slide 9 by hand: two false prophets with 10 and 15 percent error, one game; list the four cases and their probabilities, and check that they sum to 1.",
]

FLASHCARDS = [
    {"front": "Classical CS versus machine learning: when to use which?", "back": "Objective only specified by examples: ML. Objective a known function of the input: classical CS (write the algorithm).", "exam": False},
    {"front": "The five ingredients of the learning recipe?", "back": "1 Data (x,y) ~ D; 2 hypothesis class; 3 loss (risk); 4 learning algorithm (ERM); 5 evaluation on new data.", "exam": False},
    {"front": "Define the true risk of a prophet h.", "back": "L_true(h) = P_{(x,y)~D}[h(x) != y]: the error rate over all games in the world (population error). Usually unknown.", "exam": True},
    {"front": "Define the empirical risk of h on n matches.", "back": "L_emp(h) = (1/n) sum_i 1[h(x_i) != y_i] = number of errors / number of matches. An estimate of the true risk.", "exam": True},
    {"front": "Define overfitting.", "back": "Choosing a hypothesis with low empirical risk but high true risk: it was lucky on the sample. Large generalization gap.", "exam": True},
    {"front": "Why do more prophets cause more overfitting?", "back": "Each extra prophet is another chance to do well on the sample by luck, so someone looks best by chance. More examples reduce it.", "exam": True},
    {"front": "True prophet vs a prophet that errs 30 percent, one game: P(choose the true one)?", "back": "0.3 for a clear win (h2 wrong); with a coin flip on ties, 0.3 + 0.7/2 = 0.65.", "exam": False},
    {"front": "Two false prophets (10 and 15 percent error), one game: the three outcomes?", "back": "Choose h1: 0.9 x 0.15 = 0.135. Choose h2: 0.1 x 0.85 = 0.085. Tie: 0.765 + 0.015 = 0.78.", "exam": False},
    {"front": "How fast does a false prophet (30 percent error) stop fooling us as matches increase?", "back": "He fools us only if he never errs: 0.7^n. For n = 100 this is 3.2 x 10^-16.", "exam": False},
    {"front": "Two prophets with 20 and 21 percent error: how many matches do we need?", "back": "About 10,000 (n = 100: 53%/40%, n = 1000: 70%/28%, n = 10000: 96%/4%).", "exam": False},
    {"front": "Course policy for the exam?", "back": "No formula sheet; pseudocode is fine; some questions test the homework; homework is individual and AI may only be used to understand.", "exam": True},
    {"front": "Grade formula with attendance bonus?", "back": "final = max(0.8 E + 0.2 H, (0.8 - x) E + (0.2 + x) H), x = 0.025 for 50 percent attendance, 0.05 for 85 percent.", "exam": False},
]



# Exercise 3 links (added from notes/exercise3.md)
RECITATION_PRACTICE = list(RECITATION_PRACTICE) + ["Exercise 3, 6.3 Q2 and 6.4 Q2/Q4: train/val/test curves, generalisation gap and overfitting"]
