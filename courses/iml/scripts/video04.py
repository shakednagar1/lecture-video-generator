from engine import *
import math
from PIL import Image, ImageDraw

L2 = "Lecturs/iml_2026_27_week02_student.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"


VIDEO = {
    "id": "v04-nearest-neighbours",
    "number": 4,
    "lecture": 2,
    "lecture_title": "Nearest neighbours and distances",
    "title": "Nearest neighbours: features, distances, kNN and choosing K",
    "subtitle": "The nearest-neighbour idea, turning the world into numbers, rescaling, the five distance functions, voting among K neighbours, choosing K, speed with FAISS, and exam practice",
    "source": "Week 2, slides 13-39",
    "recitation": "Recitation 2, slides 13-17 (supervised vs unsupervised, kNN definition, example, complexity, bias-variance); Exercise 2, kNN part",
}

CA, CB = CYAN, PINK       # two classes in the small diagrams
PANEL = PANEL2

# ======================================================================
# generic helpers
# ======================================================================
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

def marker(d, c, kind, r=20, text=None, fs=22):
    """kind: 'A' cyan filled, 'B' pink filled, 'new' orange ring, 'grey'."""
    x, y = c
    if kind == "A":
        d.ellipse([x - r, y - r, x + r, y + r], fill=CA, outline=CA)
    elif kind == "B":
        d.ellipse([x - r, y - r, x + r, y + r], fill=CB, outline=CB)
    elif kind == "C":
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN, outline=GREEN)
    elif kind == "new":
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=ORANGE, width=6)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)
    if text:
        center_text(d, x, y - 1, text, fs, BG if kind in ("A", "B", "C", "grey") else ORANGE, True)

def axes(d, rect, xlim, ylim, xt, yt, xl, yl, fs=24):
    x0, y0, x1, y1 = rect
    d.line([(x0, y1), (x1, y1)], fill=GREY, width=3)
    d.line([(x0, y0), (x0, y1)], fill=GREY, width=3)
    mx = lambda v: x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0)
    my = lambda v: y1 - (v - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0)
    for t in xt:
        d.line([(mx(t), y1), (mx(t), y1 + 8)], fill=GREY, width=2)
        center_text(d, mx(t), y1 + 28, str(t), fs, GREY)
    for t in yt:
        d.line([(x0 - 8, my(t)), (x0, my(t))], fill=GREY, width=2)
        d.text((x0 - 14 - d.textlength(str(t), font=font(fs)), my(t) - fs * 0.65), str(t), font=font(fs), fill=GREY)
    center_text(d, (x0 + x1) / 2, y1 + 66, xl, fs + 2, GREY)
    d.text((x0 + 14, y0 - 34), yl, font=font(fs + 2), fill=GREY)
    return mx, my

def code_panel(d, lines, hl=(), x=100, y=200, w=1100, size=34, notes=None):
    h = len(lines) * int(size * 1.5) + 40
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=PANEL, outline=EDGE, width=3)
    f = font(size, mono=True)
    yy = y + 22
    for i, ln in enumerate(lines):
        if i in hl:
            d.rounded_rectangle([x + 10, yy - 4, x + w - 10, yy + int(size * 1.5) - 8], radius=8, fill=PALE_PU)
        col = INK if (not hl or i in hl) else DIM
        d.text((x + 30, yy), ln, font=f, fill=col)
        yy += int(size * 1.5)
    return y + h

# ======================================================================
# diagrams
# ======================================================================
def p_where(step):
    def p(d, im):
        names = ["Intro", "Foundations", "Classical", "Linear", "Deep", "Probabilistic", "PCA"]
        x0, x1, y = 200, 1720, 300
        d.line([(x0, y), (x1, y)], fill=DIM, width=4)
        for i, n in enumerate(names):
            x = x0 + (x1 - x0) * i / 6
            cur = i == 2
            pill(d, (x - 105, y - 40, x + 105, y + 40), n, fill=(PALE_PU if cur else CARD), outline=(PURPLE if cur else EDGE), color=(PURPLE if cur else GREY), size=30, bold=cur)
        center_text(d, 200 + (1720 - 200) * 2 / 6, 220, "we are here", 28, ORANGE, True)
        cards = [("Week 1", "Prophets, risk, ERM, bias, estimation error and PAC. We judged hypotheses; we did not yet build any.", CYAN),
                 ("This video", "Our first real method: nearest neighbours. Predict by looking at the most similar training examples.", ORANGE),
                 ("Next video", "Other uses of distances: retrieval, anomaly detection, and K-means clustering.", TEAL)]
        for i, (t, s, c) in enumerate(cards[:step]):
            x = 100 + i * 600
            box(d, (x, 440, x + 560, 880), "", fill=CARD, outline=c, width=4)
            d.text((x + 30, 465), t, font=font(48, True), fill=c)
            text_block(d, (x + 30, 550), s, 38, INK, maxw=500)
            if i < step - 1: arrow(d, (x + 565, 660), (x + 595, 660), c, 5, 14)
    return p

def p_nn_steps(step):
    def p(d, im):
        items = [("1", "Collect a training set", "examples with their labels", CYAN),
                 ("2", "Find the most similar example", "to the new one (the target)", ORANGE),
                 ("3", "Copy its label", "that is the prediction", GREEN)]
        for i, (n, t, s, c) in enumerate(items[:step]):
            x = 100 + i * 600
            box(d, (x, 260, x + 540, 700), "", fill=CARD, outline=c, width=4)
            circle(d, (x + 80, 340), 42, fill=BG, outline=c, text=n, size=44)
            text_block(d, (x + 40, 420), t, 44, c, True, maxw=490)
            text_block(d, (x + 40, 580), s, 36, INK, maxw=490)
            if i < step - 1: arrow(d, (x + 545, 480), (x + 595, 480), c, 5, 14)
        if step >= 3:
            caption_box(d, "No training step at all: the data itself is the model. This is why it is called non-parametric.", y0=800, y1=900)
    return p

GAMES = [((1, 8), "Win", 10), ((12, 4), "Loss", 89), ((6, 7), "Draw", 8), ((2, 15), "Win", 40)]
GDIST = ["3.16", "9.43", "2.83", "6.32"]
GFORM = [r"\sqrt{(4-1)^2+(9-8)^2}=\sqrt{10}\approx3.16", r"\sqrt{(4-12)^2+(9-4)^2}=\sqrt{89}\approx9.43",
         r"\sqrt{(4-6)^2+(9-7)^2}=\sqrt{8}\approx2.83", r"\sqrt{(4-2)^2+(9-15)^2}=\sqrt{40}\approx6.32"]

def p_football(step):
    def p(d, im):
        mx, my = axes(d, (150, 260, 900, 730), (0, 14), (2, 16), [0, 2, 4, 6, 8, 10, 12, 14], [2, 4, 6, 8, 10, 12, 14, 16], "home team rank", "away team rank")
        newp = (mx(4), my(9))
        col = {"Win": CA, "Loss": CB, "Draw": GREEN}
        offs = [(0, 26), (24, -18), (0, 26), (24, -18)]
        ts = [0.5, 0.72, 0.5, 0.5]
        for i, ((h, a), res, _) in enumerate(GAMES):
            pt = (mx(h), my(a))
            if step > i:
                best = step >= 5 and i == 2
                dashed(d, newp, pt, GREEN if best else DIM, 5 if best else 3)
                lx = newp[0] + (pt[0] - newp[0]) * ts[i]; ly = newp[1] + (pt[1] - newp[1]) * ts[i]
                center_text(d, lx + 14, ly - 20, GDIST[i], 28, GREEN if best else GREY, best)
            marker(d, pt, "A" if res == "Win" else ("B" if res == "Loss" else "C"), 18)
            lab = f"{res} ({h},{a})"
            if offs[i][0] == 0:
                center_text(d, pt[0], pt[1] + offs[i][1] + 6, lab, 26, col[res])
            else:
                d.text((pt[0] + offs[i][0], pt[1] + offs[i][1]), lab, font=font(26), fill=col[res])
        marker(d, newp, "new", 20)
        d.text((newp[0] - 190, newp[1] - 50), "new game (4, 9)", font=font(28, True), fill=ORANGE)
        # table
        d.text((960, 215), "training game", font=font(26, True), fill=GREY)
        d.text((1190, 215), "distance to the new game (4, 9)", font=font(26, True), fill=GREY)
        for i, ((h, a), res, _) in enumerate(GAMES):
            y = 260 + i * 130
            hit = step >= 5 and i == 2
            box(d, (960, y, 1840, y + 112), "", fill=(PALE_GR if hit else CARD), outline=(GREEN if hit else EDGE), width=4 if hit else 2)
            d.text((985, y + 30), f"({h}, {a})  {res}", font=font(34, True), fill=col[res])
            if step > i:
                formula(im, (1230, y + 56), GFORM[i], 40, "lm", maxw=590)
        if step >= 5:
            caption_box(d, "Smallest distance: the Draw game, 2.83. So 1NN predicts DRAW for the new game.", y0=820, y1=890, size=34)
        if step >= 6:
            caption_box(d, "Next nearest: Win at 3.16, then Win at 6.32. Keep that in mind: it matters for kNN later in this video.", y0=905, y1=985, size=32)
    return p

CODE = ["def classify(target_x, train_dataset):",
        "    y = -1",
        "    current_dist = 1e10",
        "    for train_x, train_y in train_dataset:",
        "        d = distance(train_x, target_x)",
        "        if d < current_dist:",
        "            current_dist = d",
        "            y = train_y",
        "    return y"]

def p_code(hl, note):
    def p(d, im):
        yb = code_panel(d, CODE, hl, x=100, y=200, w=1180, size=36)
        box(d, (1330, 200, 1840, 900), "", fill=CARD, outline=ORANGE, width=3)
        text_block(d, (1360, 225), note, 34, INK, maxw=450)
        if not hl:
            text_block(d, (100, yb + 30), "`distance` is a placeholder (the slide imports it from 'somewhere'). We choose it in the next chapters.", 30, GREY, maxw=1150)
    return p

# ---- Bob and Harry ----
def pitch(d, rect):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle(rect, radius=14, fill=PALE_GR, outline=GREEN, width=3)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=GREEN, width=2)
    d.ellipse([(x0 + x1) / 2 - 40, (y0 + y1) / 2 - 40, (x0 + x1) / 2 + 40, (y0 + y1) / 2 + 40], outline=GREEN, width=2)
    d.rectangle([x0, (y0 + y1) / 2 - 70, x0 + 60, (y0 + y1) / 2 + 70], outline=GREEN, width=2)

def p_bobharry(step):
    def p(d, im):
        rects = [(130, 250, 930, 650), (990, 250, 1790, 650)]
        for r, nm in zip(rects, ["Game A", "Game B"]):
            pitch(d, r)
            d.text((r[0], r[1] - 40), nm, font=font(32, True), fill=INK)
        # defenders: same formation in both games
        for r in rects:
            x0, y0, x1, y1 = r
            for k in range(4):
                c = (x0 + 190, y0 + 70 + k * 87)
                marker(d, c, "A", 16)
                if step == 1:
                    d.ellipse([c[0] - 30, c[1] - 30, c[0] + 30, c[1] + 30], outline=CYAN, width=5)
        # invader entry points: different
        if step >= 2:
            xa, ya = rects[0][0] + 80, rects[0][3]
            xb, yb = rects[1][2] - 80, rects[1][1]
            arrow(d, (xa, ya + 34), (xa, ya - 40), ORANGE, 6, 20)
            marker(d, (xa, ya - 70), "new", 16)
            arrow(d, (xb, yb - 34), (xb, yb + 40), ORANGE, 6, 20)
            marker(d, (xb, yb + 70), "new", 16)
        if step == 0:
            caption_box(d, "Two football games. How far apart are they? It depends on who you ask.", 730, 820, 38)
        if step == 1:
            caption_box(d, "Bob the coach cares about the defence. Same defensive line in A and B: the games are CLOSE.", 730, 820, 36)
        if step >= 2:
            caption_box(d, "Harry the hooligan cares about where he can run onto the pitch. A: bottom left. B: top right. FAR apart.", 730, 820, 34)
        if step >= 3:
            caption_box(d, "Same two games, two different distances. The right distance depends on the task.", 850, 940, 38)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene
SCENES = []

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      "Welcome to Introduction to Machine Learning. This is lecture two, video four: nearest neighbours. We build the first real method of the course: copy the answer of the most similar example, vote among K neighbours, choose K, look at speed, and practise on exams. Behind it sits the key question: how do you turn a thing in the world into numbers, and measure how close two things are? Nothing beyond week one is needed.",
      chapter="Welcome", pause=1.0),
    S(bullets("Today's question", [
        "In week 1 we judged prophets we were handed. Real prophets are hard to find.",
        "Can a computer be the prophet? Simplest idea: for a new case, find the most similar old case, and copy its answer.",
        "But what does 'similar' mean? A game, a patient, a photo: how do we measure the distance between them?",
        "  Answer in this video: represent each item as a list of numbers, then use a distance formula."]),
      "Today's question. In week one we chose between football prophets, but never built one. We want prophets we can write as code. The simplest idea: for a new case, find the most similar old case and copy its answer. But what does similar mean? How far apart are two football games, two patients, two photos? We answer with numbers and distance formulas."),
    S(custom("Where we are", p_where(3)),
      "Where are we? The foundations are done: prophets, risk, ERM, PAC. This is the classical methods stage, and the first real method. The next video reuses these distances for retrieval, anomaly detection and K-means. Our running examples are the football prophets and the patient with a temperature."),
]

# ---------------- Chapter 2: What you need first ----------------
SCENES += [
    S(bullets("What you need first (1/2): the supervised setting", [
        "Data: n examples (x_1, y_1), ..., (x_n, y_n). x = the input (what we see), y = the label (what we want to predict).",
        "Classification: y is a category (healthy / sick, win / draw / loss). Regression: y is a number (goals scored).",
        "Supervised learning = every example comes WITH its label. Unsupervised = only the x's, no labels (next video).",
        "The goal: a hypothesis h that predicts y for a NEW x it has never seen."]),
      "A refresh. In supervised learning the data is a set of examples. Each has an input x, what we see, like a game or a patient, and a label y, what we want to predict. A category label, like healthy or sick, is classification; a number, like goals, is regression. Unsupervised learning has only x's: next video. The goal is a hypothesis h that predicts y for a new x.",
      chapter="What you need first"),
    S(bullets("What you need first (2/2): week 1 vocabulary", [
        "Hypothesis class H: the pool we choose from. ERM picks the hypothesis with the smallest training error.",
        "True risk: error on fresh data. Empirical risk: error on our training set. Overfitting: low training error, high true error.",
        "Train / validation / test: train to fit, validation to choose between options, test ONCE at the end.",
        "Nearest neighbours needs no ERM step: there is nothing to fit. But it still has CHOICES to make, and we make them with the validation set."]),
      "From week one: the hypothesis class is the pool we choose from, and ERM picks the member with the smallest training error. True risk is the error on fresh data, empirical risk the error on the training set, and overfitting is low training error with high true error. We split data into train, validation and test: validation chooses between options, and the test set is used once, at the end. Nearest neighbours has no fitting step, but it has choices, made on validation."),
]

# ---------------- Chapter 3: The nearest neighbour idea ----------------
SCENES += [
    S(bullets("Replacing prophets by computers", [
        "Prophets are not easy to find. We want prophets we can write as code.",
        "Everyday analogy: you move to a new city and want a restaurant. You ask the person whose taste is most like yours.",
        "  You do not build a theory of food. You copy the answer of the most similar person you know.",
        "That is the nearest neighbour method (NN)."]),
      "Real prophets are hard to find, so we want prophets we can code. An analogy: you move to a new city and need a restaurant. You do not build a theory of food. You ask the friend whose taste is most like yours, and copy their favourite. That is the nearest neighbour method, NN for short.", chapter="The nearest neighbour idea"),
    S(custom("Nearest neighbour (NN) in three steps", p_nn_steps(1)),
      "The method has three steps. Step one: collect a training set, which is a set of examples together with their labels."),
    S(custom("Nearest neighbour (NN) in three steps", p_nn_steps(2)),
      "Step two: for the new example, which we call the target, find the training example that is most similar to it."),
    S(custom("Nearest neighbour (NN) in three steps", p_nn_steps(3)),
      "Step three: use that example's label as the prediction. Notice what is missing: no training step, no formula with knobs. The data itself is the model. This is a non-parametric method, unlike the parametric models from week three. As the lecturer said, nearest neighbour is a selection algorithm that picks one labeling of the world, using the training points and a distance."),
    S(bullets("NN for predicting a football game", [
        "Goal: predict the result of a game (win, draw or loss for the home team).",
        "1. Collect previous games and their results.",
        "2. Find the previous game most similar to the target game.",
        "3. Use that game's result as the prediction.",
        "  Each game is described by two numbers: the home team's rank and the away team's rank."]),
      "The football version from the lecture. Step one: collect previous games and results. Step two: find the previous game most similar to the target game. Step three: use its result. We describe each game by two numbers: the rank of the home team and of the away team. Rank one is the best team."),
]
SCENES += [
    S(custom("Worked example: NN for one game", p_football(0)),
      "The worked example. The new game has home rank four and away rank nine. Four training games. Game one: home rank one against away rank eight, a win. Game two: twelve against four, a loss. Game three: six against seven, a draw. Game four: two against fifteen, a win. Each game is a point on the plot. Which is closest to the orange new game?"),
    S(custom("Worked example: NN for one game", p_football(1)),
      "We measure straight-line distance, the Euclidean distance. To game one, one comma eight: the home ranks differ by three, the away ranks by one. Three squared plus one squared is ten. The distance is the square root of ten, about three point one six."),
    S(custom("Worked example: NN for one game", p_football(2)),
      "Second game, twelve comma four: the differences are eight and five. Sixty-four plus twenty-five is eighty-nine, and the square root is about nine point four three. That is far."),
    S(custom("Worked example: NN for one game", p_football(3)),
      "Third game, six comma seven: the differences are two and two. Four plus four is eight, and the square root of eight is about two point eight three."),
    S(custom("Worked example: NN for one game", p_football(4)),
      "Fourth game, two comma fifteen: the differences are two and six. Four plus thirty-six is forty, and the square root is about six point three two."),
    S(custom("Worked example: NN for one game", p_football(5)),
      "The smallest distance is two point eight three, to the third game, which ended in a draw. So one nearest neighbour predicts a draw. That is the whole method."),
    S(custom("Worked example: NN for one game", p_football(6)),
      "One more fact from the slide. Sorted by distance: the draw, then a win at three point one six, then a win at six point three two. The single nearest neighbour says draw, but the next two say win. Hold on to that: it is why we will use more than one neighbour."),
]
SCENES += [
    S(custom("Code for implementing NN", p_code((), "A function that takes the new example and the training set, and returns a label.")),
      "The same method as code, from the lecture. The function takes the target, target x, and the training dataset, a list of pairs of features and labels. The function called distance is a placeholder that we will choose in this video. Let's go line by line."),
    S(custom("Code for implementing NN", p_code((1, 2), "Start with 'nothing found yet': label minus one, and a huge best distance, ten to the power of ten.")),
      "We start with nothing found. The label y is set to minus one, and the best distance so far, current dist, is a huge number, ten to the power ten. Any real distance will beat it."),
    S(custom("Code for implementing NN", p_code((3, 4, 5, 6, 7), "One pass over the training set: compute a distance; if it is the best so far, remember it and its label.")),
      "Then we loop over every training example. We compute its distance to the target. If that distance is smaller than the best so far, we remember both the new best distance and that example's label."),
    S(custom("Code for implementing NN", p_code((8,), "Return the label of the closest example. One pass, no sorting needed.")),
      "At the end we return the label of the closest example: one pass over the data, no sorting. Remember: for every prediction we look at all the training examples. That matters for speed later."),
]
SCENES += pause_question(
    "Training patients: 36.0 (healthy), 37.5 (healthy), 39.0 (sick). A new patient has temperature 38.0. What does 1NN predict?",
    ["Healthy, because 37.5 is the closest", "Sick, because 39.0 is the closest", "Sick, because 38.0 is above 37.5", "It cannot be decided"], 0,
    "Distances to 36.0, 37.5 and 39.0 are 2.0, 0.5 and 1.0. The smallest is 0.5, to a healthy patient.",
    "Here is a quick check. Three training patients: temperature thirty-six healthy, thirty-seven point five healthy, thirty-nine sick. A new patient has temperature thirty-eight. What does one nearest neighbour predict?",
    "Distances: to thirty-six it is two, to thirty-seven point five it is zero point five, to thirty-nine it is one. The smallest is zero point five, a healthy patient: healthy. Note that the sick thirty-nine patient is not the closest, even though a threshold at thirty-eight would have said sick.")


# ---------------- extra painters for chapters 4-6 ----------------
def p_pipeline(step):
    def p(d, im):
        if step >= 1:
            box(d, (100, 270, 520, 370), "item x1: game A", fill=CARD, outline=CYAN, size=34)
            box(d, (100, 510, 520, 610), "item x2: game B", fill=CARD, outline=CYAN, size=34)
        if step >= 2:
            arrow(d, (525, 320), (690, 440), ORANGE, 5, 18); arrow(d, (525, 560), (690, 480), ORANGE, 5, 18)
            box(d, (695, 400, 850, 520), "F", fill=PALE_OR, outline=ORANGE, size=64, color=ORANGE, bold=True)
            center_text(d, 772, 560, "feature extractor", 26, ORANGE)
        if step >= 3:
            arrow(d, (855, 430), (930, 320), GREEN, 5, 18); arrow(d, (855, 490), (930, 560), GREEN, 5, 18)
            box(d, (935, 270, 1380, 370), "", fill=PALE_GR, outline=GREEN, size=34)
            formula(im, (1157, 320), r"F(x_1)=(4,\ 9)", 52, "mm", maxw=420)
            box(d, (935, 510, 1380, 610), "", fill=PALE_GR, outline=GREEN, size=34)
            formula(im, (1157, 560), r"F(x_2)=(6,\ 7)", 52, "mm", maxw=420)
            center_text(d, 1157, 660, "vectors of numbers: (home rank, away rank)", 26, GREEN)
        if step >= 4:
            arrow(d, (1385, 330), (1460, 430), PINK, 5, 18); arrow(d, (1385, 550), (1460, 480), PINK, 5, 18)
            box(d, (1465, 400, 1620, 520), "D", fill=PALE_PK, outline=PINK, size=64, color=PINK, bold=True)
            center_text(d, 1542, 560, "geometric distance", 26, PINK)
            arrow(d, (1625, 460), (1690, 460), INK, 5, 18)
            box(d, (1695, 420, 1840, 500), "2.83", fill=CARD, outline=INK, size=44, bold=True)
        if step >= 5:
            formula(im, (960, 800), r"\mathrm{distance}(x_1,x_2)=D(F(x_1),\,F(x_2))", 64, "mm", maxw=1600)
            center_text(d, 960, 890, "Two choices to make: the representation F, and the distance D.", 34, ORANGE, True)
    return p

EXR = [("Classify the country of a phone from its GPS", "longitude, latitude, altitude", CYAN),
       ("Classify a fruit as a banana or an apple", "colour, shape", ORANGE),
       ("Predict whether a client will return a loan", "credit history, delays in payment", GREEN),
       ("Predict which candidate wins the elections", "previous poll results, rate of increase of popularity", PINK)]

def p_examples(start, upto):
    def p(d, im):
        text_block(d, (100, 170), "Objective  ->  the features we would choose", 34, GREY, True)
        for k, (o, f, c) in enumerate(EXR[start:upto]):
            y = 250 + k * 220
            box(d, (100, y, 900, y + 170), o, fill=CARD, outline=c, size=36, bold=True)
            arrow(d, (910, y + 85), (990, y + 85), c, 5, 16)
            box(d, (1000, y, 1840, y + 170), f, fill=PANEL, outline=c, size=36)
    return p

def p_scale(step):
    def p(d, im):
        for x0, ttl, col in [(100, "Raw units", RED), (980, "Rescaled to the range 0 to 1", GREEN)]:
            if x0 > 100 and step < 2: continue
            box(d, (x0, 225, x0 + 860, 880), "", fill=CARD, outline=col, width=4)
            d.text((x0 + 30, 235), ttl, font=font(40, True), fill=col)
        d.text((130, 300), "patient A:  36 degrees,  70000 grams", font=font(34), fill=INK)
        d.text((130, 350), "patient B:  39 degrees,  70500 grams", font=font(34), fill=INK)
        if step >= 1:
            d.text((130, 435), "gap in temperature: 3", font=font(34), fill=CYAN)
            d.text((130, 490), "gap in weight: 500", font=font(34), fill=ORANGE)
            formula(im, (540, 600), r"\sqrt{3^2+500^2}=\sqrt{250009}\approx500", 54, "mm", maxw=780)
            text_block(d, (130, 690), "The weight decides everything. The fever, which matters, is invisible.", 34, RED, True, maxw=790)
        if step >= 2:
            formula(im, (1410, 325), r"x'=\frac{x-x_{\min}}{x_{\max}-x_{\min}}", 54, "mm", maxw=780)
            d.text((1010, 400), "temperature: from 35 to 41 degrees", font=font(30), fill=GREY)
            d.text((1010, 445), "weight: from 50 to 100 kg (50000 to 100000 g)", font=font(30), fill=GREY)
            d.text((1010, 505), "gap in temperature: 3 / 6 = 0.5", font=font(34), fill=CYAN)
            d.text((1010, 560), "gap in weight: 500 / 50000 = 0.01", font=font(34), fill=ORANGE)
            formula(im, (1410, 650), r"\sqrt{0.5^2+0.01^2}=\sqrt{0.2501}\approx0.50", 54, "mm", maxw=780)
            text_block(d, (1010, 730), "Now the fever decides, and half a kilo is rightly ignored.", 34, GREEN, True, maxw=790)
        if step >= 3:
            caption_box(d, "Rescale every feature to a comparable range BEFORE computing distances.", y0=900, y1=985, size=36)
    return p

def p_dist_panels(upto):
    names = [("Euclidean (L2)", CYAN), ("Manhattan (L1)", ORANGE), ("Largest gap (L-infinity)", GREEN), ("Cosine", PINK)]
    def p(d, im):
        P1, P2 = (1, 1), (4, 3)
        d.text((100, 190), "Two points: P1 = (1, 1) in cyan and P2 = (4, 3) in pink.", font=font(30), fill=GREY)
        for i in range(upto):
            x0 = 100 + i * 440
            rect = (x0, 250, x0 + 410, 790)
            box(d, rect, "", fill=PANEL, outline=names[i][1], width=3)
            center_text(d, x0 + 205, 285, names[i][0], 28, names[i][1], True)
            ox, oy, u = x0 + 50, 710, 70
            m = lambda p_: (ox + p_[0] * u, oy - p_[1] * u)
            d.line([(ox, oy), (ox + 330, oy)], fill=DIM, width=2); d.line([(ox, oy), (ox, oy - 360)], fill=DIM, width=2)
            a, b = m(P1), m(P2)
            if i == 0:
                d.line([a, b], fill=CYAN, width=6)
                center_text(d, x0 + 205, 755, "straight line: sqrt(13) = 3.61", 26, CYAN)
            if i == 1:
                c = m((4, 1))
                d.line([a, c], fill=ORANGE, width=6); d.line([c, b], fill=ORANGE, width=6)
                center_text(d, (a[0] + c[0]) / 2, a[1] + 26, "3", 26, ORANGE, True); center_text(d, c[0] + 26, (c[1] + b[1]) / 2, "2", 26, ORANGE, True)
                center_text(d, x0 + 205, 755, "walk along the axes: 3 + 2 = 5", 26, ORANGE)
            if i == 2:
                c = m((4, 1))
                d.line([a, c], fill=GREEN, width=8); d.line([c, b], fill=DIM, width=3)
                center_text(d, (a[0] + c[0]) / 2, a[1] + 26, "3", 26, GREEN, True); center_text(d, c[0] + 26, (c[1] + b[1]) / 2, "2", 26, DIM)
                center_text(d, x0 + 205, 755, "only the biggest gap counts: 3", 26, GREEN)
            if i == 3:
                o = (ox, oy)
                arrow(d, o, a, PINK, 5, 16); arrow(d, o, b, PINK, 5, 16)
                d.arc([ox - 90, oy - 90, ox + 90, oy + 90], -45, -math.degrees(math.atan2(3, 4)), fill=ORANGE, width=4)
                center_text(d, ox + 125, oy - 52, "angle", 24, ORANGE)
                center_text(d, x0 + 205, 755, "only the angle counts", 26, PINK)
            marker(d, a, "A", 13); marker(d, b, "B", 13)
    return p

SCENES += [
    S(custom("The elephant in the room: what is 'distance'?", p_bobharry(0)),
      "We have a method, but it hides what the lecture calls the elephant in the room: how do we define the distance between two pieces of data? A good distance is low for similar things and high for different ones. But is there one right distance? Look at two football games.",
      chapter="Representations and features"),
    S(custom("The elephant in the room: what is 'distance'?", p_bobharry(1)),
      "Meet Bob, a football coach. He wants his team to win, and believes the result depends on the defence. For Bob, two games are close when the defensive positions are similar. Games A and B have the same defensive line: close."),
    S(custom("The elephant in the room: what is 'distance'?", p_bobharry(2)),
      "Now Harry, a hooligan. He wants to run onto the pitch and get on television, and believes that depends on where he can break in. In game A he would enter at the bottom left, in game B at the top right. For Harry, the same two games are far apart."),
    S(custom("The elephant in the room: what is 'distance'?", p_bobharry(3)),
      "Would Bob and Harry agree? No. The right distance depends on the task and the data. There is no single correct distance. Choosing it is part of designing the method and, as the lecturer said, these choices fix the hypothesis class: they are not part of the automatic learning."),
]
SCENES += [
    S(custom("The core idea: represent, then measure", p_pipeline(1)),
      "The lecture's core idea has two steps. First, represent each item by a vector of numbers. Then measure the geometric distance between the vectors. "
      "Take two items, game A and game B. They could be anything: games, patients, photos, documents."),
    S(custom("The core idea: represent, then measure", p_pipeline(2)),
      "We define a function, called F, that extracts a representation from each item. Think of F as a form with several boxes. A doctor measures a patient and fills the form in."),
    S(custom("The core idea: represent, then measure", p_pipeline(3)),
      "What comes out is a feature vector, a short list of numbers. For our football games, F just reads off the two ranks. Game A becomes four comma nine, and game B becomes six comma seven. "
      "Each number in the list is called a feature."),
    S(custom("The core idea: represent, then measure", p_pipeline(4)),
      "Now we can apply a geometric distance, called D, to the two vectors. This is the ordinary distance between two points, and for these two it gives two point eight three, the number we computed before."),
    S(custom("The core idea: represent, then measure", p_pipeline(5)),
      "In one line: the distance between two items is D applied to F of the first and F of the second. Two choices are ours: the representation F, and the distance D. "
      "The first is the subject of this chapter, and the second is the subject of the next."),
    S(slide_image(L2, 21, "Real example: words as vectors. Related words land close together, so geometric distance reflects meaning.", "Distances really can capture meaning", crop=(0.26, 0.55, 0.69, 0.99)),
      "A real example from the lecture. Each word has been turned into a vector, shown here on a plane. Kitchen words sit together, power tools together, lighting words together. Related words are close, so geometric distance reflects how related they are. Where do these vectors come from? Later in the course, when representations are learned automatically."),
    S(bullets("Good representations select the relevant features", [
        "How do we represent the world as numbers? A very deep question. It depends on the task and on the data point.",
        "A good representation keeps the features that matter for the task and drops the ones that do not.",
        "This week we choose features by hand. Later in the course they are learned automatically.",
        "  Choosing features by hand is an art: it takes work and intuition."]),
      "How do we represent the world as numbers? The lecture calls this the mammoth in the room: a deep question that depends on the task and the data. A good representation selects the most relevant features. This week we choose them by hand, an art that needs intuition. Later, a neural network will learn them."),
    S(custom("Examples: from objective to features (1/2)", p_examples(0, 2)),
      "Let's practise choosing features. Objective one: classify the country a phone is in. The natural features are the GPS longitude, latitude and altitude. "
      "Objective two: tell a banana from an apple. Good features are the colour and the shape."),
    S(custom("Examples: from objective to features (2/2)", p_examples(2, 4)),
      "Objective three: will a client pay back a loan? Features: credit history and payment delays. Objective four: which candidate will win an election? Features: previous polls and how fast the candidate's popularity is rising. In each case ask: what would a sensible person look at?"),
    S(bullets("A warning about features", [
        "Loan prediction: use credit rating and payment history. NOT skin colour or similar.",
        "A feature that worked in the past may only have worked because of past discrimination.",
        "Accuracy on past data is not the same as a desirable choice."]),
      "A short, important warning. For loans, the features should be credit rating and payment history, not skin colour. A feature can look useful in past data simply because of past discrimination, and your model would repeat it. Accuracy on the past is not the same as doing the right thing."),
    S(slide_image(L2, 23, "Hand-made features per country. Scales differ: 35653 users, entropy 0.53, area 9 million km^2.", "Features by hand: a real table", crop=(0.05, 0.5, 0.85, 0.97)),
      "A real research table with hand-designed features per country: number of users, photos, countries visited, an entropy, and the country's size. Look at the scales: one column in the tens of thousands, another around zero point five, the area in the millions. This problem leads to rescaling."),
]
SCENES += [
    S(custom("Rescale the features before measuring distance", p_scale(1)),
      "Why rescale? Two patients described by temperature in degrees and weight in grams. Patient A: thirty-six degrees and seventy thousand grams. Patient B: thirty-nine degrees and seventy thousand five hundred grams. The temperature differs by three, a real fever. The weight differs by five hundred grams, nothing. But the distance is the square root of three squared plus five hundred squared, about five hundred. The grams drown the fever.",
      exam="Lecturer: normalise features (important)"),
    S(custom("Rescale the features before measuring distance", p_scale(2)),
      "The fix: rescale each feature to a comparable range. Min-max scaling: subtract the smallest possible value and divide by the range. Temperature runs from thirty-five to forty-one, so the gap of three becomes zero point five. Weight runs from fifty to a hundred kilograms, so half a kilo becomes zero point zero one. Now the fever decides. Important for the exam: normalise features so a feature with large numbers does not dominate.",
      exam="Lecturer: normalise features (important)"),
    S(custom("Rescale the features before measuring distance", p_scale(3)),
      "In one sentence: rescale features to comparable ranges, so that a feature with huge numbers, like square kilometres, does not dominate. Another common choice: subtract the mean and divide by the standard deviation. Either way, it comes before any distance."),
]

# ---------------- Chapter 5: Distance functions ----------------
SCENES += [
    S(custom("Options for the distance D", p_dist_panels(1)),
      "The second choice: the distance D. Take P1 at one comma one and P2 at four comma three. The straight line between them is the Euclidean distance, L two. Analogy: a bird flying between two rooftops. The flight is the square root of three squared plus two squared, the square root of thirteen, about three point six one.",
      chapter="Distance functions"),
    S(custom("Options for the distance D", p_dist_panels(2)),
      "The second option is the Manhattan distance, L one. A taxi in a city of square blocks must drive along the streets: three blocks across and two up is five. You add the gaps along each axis."),
    S(custom("Options for the distance D", p_dist_panels(3)),
      "The third option, L infinity, looks only at the single biggest gap, here three. Analogy: a team is as slow as its slowest member. It reacts strongly when just one coordinate is far off."),
    S(custom("Options for the distance D", p_dist_panels(4)),
      "The fourth option is the cosine distance. It ignores how far the points are from the origin and compares only the directions of the two arrows. Analogy: two people pointing at the same star from different places agree on the direction, even if one stands far away."),
]
SCENES += derivation_steps("The five distance functions of the lecture", [
    (r"L_2:\ \ D(f_1,f_2)=\sqrt{\sum_s\,|f_1^s-f_2^s|^2}", "Euclidean: square each gap, add them, take the square root (the straight line)",
     "The formulas, one at a time. The vectors are f one and f two, and s runs over their coordinates. L two, Euclidean: square the gap in each coordinate, add, take the square root. Important for the exam: know all five distances and compute them by hand."),
    (r"L_1:\ \ D(f_1,f_2)=\sum_s\,|f_1^s-f_2^s|", "Manhattan: add up the absolute gaps (the taxi route)",
     "L one, the Manhattan distance: take the absolute value of each gap, which means drop the minus sign, and add them up."),
    (r"L_0:\ \ D(f_1,f_2)=\sum_s\,\mathbf{1}[\,f_1^s\neq f_2^s\,]", "count how many coordinates differ (how big the difference is does not matter)",
     "L zero: for each coordinate, count one if the two numbers are different and zero if they are the same. So it simply counts how many coordinates differ, whatever the size of the difference."),
    (r"L_\infty:\ \ D(f_1,f_2)=\max_s\,|f_1^s-f_2^s|", "the single biggest absolute gap",
     "L infinity: take the largest absolute gap over all coordinates. Only the worst coordinate counts."),
    (r"\mathrm{cosine}:\ \ D(f_1,f_2)=1-\frac{f_1}{\|f_1\|_2}\cdot\frac{f_2}{\|f_2\|_2}", "one minus the dot product of the two vectors after dividing each by its length",
     "And the cosine distance. We divide each vector by its length, written with double bars, so each becomes an arrow of length one. Their dot product is the cosine of the angle between them; subtract it from one. Same direction gives zero, and the further apart the directions, the bigger the distance."),
], legend=[(r"f_1^s", "the s-th number in the vector f1"), (r"\sum_s", "add over all coordinates s"), (r"|\cdot|", "absolute value (drop the sign)"), (r"\max_s", "the largest over all s"), (r"\|f\|_2", "length of f")], size=40, exam="Know all five by heart")
SCENES += derivation_steps("The Minkowski family: L1, L2 and L-infinity together", [
    (r"L_p:\ \ D(f_1,f_2)=(\sum_s\,|f_1^s-f_2^s|^{\,p})^{1/p}", "p = 1 gives Manhattan, p = 2 gives Euclidean, p = infinity gives the largest gap",
     "The lecture's figure calls this the Minkowski family. It is not a formula on the slide, but worth knowing: raise each absolute gap to the power p, add, and take the p-th root. With p equal to one you get Manhattan, with two Euclidean, and as p grows towards infinity the largest gap wins: L infinity. L zero is not a true norm, and cosine is a different idea."),
], legend=[(r"p", "a power: 1, 2, ... up to infinity")], size=56)
SCENES += [
    S(bullets("Worked example: distances between two vectors", [
        "f1 = (1, 2, 3) and f2 = (2, 2, 1). The gaps are (1, 0, 2) in absolute value.",
        "We compute all five distances, one by one."]),
      "Now the lecture's worked example. Take two vectors with three numbers each: f one equals one, two, three, and f two equals two, two, one. The absolute gaps, coordinate by coordinate, are one, zero, and two. We will compute all five distances."),
]
SCENES += derivation_steps("Worked example: f1 = (1, 2, 3), f2 = (2, 2, 1)", [
    (r"L_2=\sqrt{(1-2)^2+(2-2)^2+(3-1)^2}=\sqrt{1+0+4}=\sqrt{5}\approx2.24", "square the gaps 1, 0, 2; add to get 5; take the square root",
     "L two. The squared gaps are one, zero and four. They add up to five, and the square root of five is about two point two four."),
    (r"L_1=|1-2|+|2-2|+|3-1|=1+0+2=3", "add the absolute gaps",
     "L one: one plus zero plus two, which is three."),
    (r"L_0=\mathbf{1}[1\neq2]+\mathbf{1}[2\neq2]+\mathbf{1}[3\neq1]=1+0+1=2", "two coordinates differ",
     "L zero: the first coordinates differ, the second are equal, the third differ. So two coordinates differ, and L zero is two."),
    (r"L_\infty=\max(1,\,0,\,2)=2", "the biggest gap",
     "L infinity: the biggest of one, zero and two, which is two."),
    (r"f_1\cdot f_2=1\cdot2+2\cdot2+3\cdot1=9,\ \ \|f_1\|=\sqrt{14}\approx3.74,\ \ \|f_2\|=\sqrt{9}=3", "the dot product and the two lengths",
     "Cosine needs two ingredients. The dot product: one times two, plus two times two, plus three times one, is nine. The length of f one is the square root of one plus four plus nine, the square root of fourteen, about three point seven four. The length of f two is the square root of four plus four plus one: exactly three."),
    (r"\mathrm{cosine}=1-\frac{9}{\sqrt{14}\cdot3}\approx1-\frac{9}{11.22}\approx1-0.80=0.20", "close to 0: the two arrows point in nearly the same direction",
     "So the cosine distance is one minus nine, divided by the square root of fourteen times three. That is one minus nine over eleven point two two, which is one minus zero point eight, about zero point two. The two arrows point in nearly the same direction."),
], legend=[(r"f_1", "(1, 2, 3)"), (r"f_2", "(2, 2, 1)"), (r"f_1\cdot f_2", "dot product"), (r"\|f\|", "length of f")], size=46)
SCENES += derivation_steps("When cosine and L2 disagree: f3 = 2 x f1", [
    (r"\mathrm{cosine}(f_1,f_3)=1-\frac{28}{\sqrt{14}\cdot\sqrt{56}}=1-1=0", "same direction, so the cosine distance is exactly 0",
     "A second example. Take f three equal to two, four, six: exactly two times f one, same direction, twice as long. The dot product is twenty-eight; the lengths are the square root of fourteen and the square root of fifty-six. Twenty-eight over the square root of seven hundred eighty-four is one. So the cosine distance is zero."),
    (r"L_2(f_1,f_3)=\|f_3-f_1\|=\|f_1\|=\sqrt{14}\approx3.74", "but the straight-line distance is far from zero",
     "But the Euclidean distance between them is the length of f one: the square root of fourteen, about three point seven four. Cosine says identical, L two says far apart. Use cosine when only direction matters, as with word counts: a long and a short document on the same topic have the same direction but different lengths."),
], legend=[(r"f_3", "(2, 4, 6) = 2 x f1")], size=56)
SCENES += [
    S(bullets("Which distance should I use? (1/2)", [
        "L2: the default. Smooth, penalises big gaps more than small ones.",
        "L1: adds gaps linearly; one huge gap does not dominate as much.",
        "L-infinity: only the worst coordinate counts; sensitive to a single measurement error.",
        "L0: counts differing coordinates; almost never useful for continuous data, where nearly every pair differs everywhere.",
        "Cosine: direction only. Good for word counts and embeddings."], upto=3),
      "How do you choose? There is no universal answer, but there are rules of thumb. L two is the default. L one adds gaps linearly, so one huge gap does not dominate as much. L infinity looks only at the worst coordinate, so one measurement error can ruin it."),
    S(bullets("Which distance should I use? (2/2)", [
        "L2: the default. Smooth, penalises big gaps more than small ones.",
        "L1: adds gaps linearly; one huge gap does not dominate as much.",
        "L-infinity: only the worst coordinate counts; sensitive to a single measurement error.",
        "L0: counts differing coordinates; almost never useful for continuous data, where nearly every pair differs everywhere.",
        "Cosine: direction only. Good for word counts and embeddings."]),
      "L zero is almost never useful for continuous data: a new point differs from every training point in every coordinate, so it is equally far from all. Cosine is the choice when only direction matters, as with word counts. L zero is not a true norm, but the lecture lists it."),
]
SCENES += pause_question(
    "f = (0, 3, 4) and g = (0, 6, 8). Which statement is true?",
    ["Cosine distance is 0 and L2 distance is 5", "Cosine distance is 5 and L2 distance is 0", "Both distances are 0", "Both distances are 5"], 0,
    "g = 2f points in the same direction: cosine distance 0. L2 = length of (0,3,4) = sqrt(0+9+16) = 5.",
    "Pause and think. The vector f is zero, three, four, and g is zero, six, eight. Which statement is true about the cosine distance and the Euclidean distance between them?",
    "Look at g: it is exactly two times f, so the cosine distance is zero. The Euclidean distance is the length of the difference, the vector zero, three, four: five. The answer is A: cosine zero, L two equals five. The same pattern as f three in the lecture.")

# ---------------- Chapter 6: Wrap-up ----------------
SCENES += [
    S(bullets("The complete 1NN algorithm", [
        "1. Extract features from all the data, and RESCALE them to comparable ranges.",
        "2. Collect the training pairs (features, label).",
        "3. For a new example: compute the distance to every training example.",
        "  Sort by distance (or just keep the minimum). The prediction is the label of the nearest one.",
        "Choices that are ours: the features F, the rescaling, and the distance D."]),
      "The whole one nearest neighbour algorithm, as on the slide. Step one: extract features and rescale them. Step two: collect the training pairs of features and labels. Step three: for a new example, compute the distance to every training example and predict the label of the nearest. The slide says to sort, but a single minimum is enough, as in the code. Our choices: features, rescaling, distance.",
      chapter=None),
    None,
    None,
    None,
]


from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

L2 = "Lecturs/iml_2026_27_week02_student.pdf"
R2 = "Recitations/Recitation 2 - Convexity, KNN, KMeans.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"



CA, CB = CYAN, PINK
PANEL = PANEL2

# ======================================================================
# generic helpers (same style as part a)
# ======================================================================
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

def marker_b(d, c, kind, r=20, text=None, fs=22):
    x, y = c
    if kind == "A":
        d.ellipse([x - r, y - r, x + r, y + r], fill=CA, outline=CA)
    elif kind == "B":
        d.ellipse([x - r, y - r, x + r, y + r], fill=CB, outline=CB)
    elif kind == "new":
        d.ellipse([x - r, y - r, x + r, y + r], fill=BG, outline=ORANGE, width=6)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GREY, outline=GREY)
    if text:
        center_text(d, x, y - 1, text, fs, BG if kind in ("A", "B", "grey") else ORANGE, True)

def axes(d, rect, xlim, ylim, xt, yt, xl, yl, fs=24):
    x0, y0, x1, y1 = rect
    d.line([(x0, y1), (x1, y1)], fill=GREY, width=3)
    d.line([(x0, y0), (x0, y1)], fill=GREY, width=3)
    mx = lambda v: x0 + (v - xlim[0]) / (xlim[1] - xlim[0]) * (x1 - x0)
    my = lambda v: y1 - (v - ylim[0]) / (ylim[1] - ylim[0]) * (y1 - y0)
    for t in xt:
        d.line([(mx(t), y1), (mx(t), y1 + 8)], fill=GREY, width=2)
        center_text(d, mx(t), y1 + 28, str(t), fs, GREY)
    for t in yt:
        d.line([(x0 - 8, my(t)), (x0, my(t))], fill=GREY, width=2)
        d.text((x0 - 14 - d.textlength(str(t), font=font(fs)), my(t) - fs * 0.65), str(t), font=font(fs), fill=GREY)
    center_text(d, (x0 + x1) / 2, y1 + 66, xl, fs + 2, GREY)
    d.text((x0 + 14, y0 - 34), yl, font=font(fs + 2), fill=GREY)
    return mx, my

def code_panel_b(d, lines, hl=(), x=100, y=200, w=1100, size=34):
    h = len(lines) * int(size * 1.5) + 40
    d.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=PANEL, outline=EDGE, width=3)
    f = font(size, mono=True)
    yy = y + 22
    for i, ln in enumerate(lines):
        if i in hl:
            d.rounded_rectangle([x + 10, yy - 4, x + w - 10, yy + int(size * 1.5) - 8], radius=8, fill=PALE_PU)
        col = INK if (not hl or i in hl) else DIM
        d.text((x + 30, yy), ln, font=f, fill=col)
        yy += int(size * 1.5)
    return y + h

# ======================================================================
# diagram 1: 1NN, 3NN and 5NN with one wrong label (lecture slides 34-36, redrawn)
# ======================================================================
Q = (0.0, -1.0)
TRAIN = [((0.2, -0.6), "C", True),      # the wrong-label point: lies in the USA but is labelled Canada
         ((-0.9, -1.8), "U", False), ((1.0, -1.9), "U", False), ((-2.2, -2.4), "U", False), ((2.2, -2.6), "U", False),
         ((-1.2, 0.6), "C", False), ((1.3, 0.5), "C", False), ((0.0, 2.2), "C", False), ((-2.6, 1.6), "C", False), ((2.6, 1.8), "C", False)]
VOTES = {1: "Canada 1, US 0  ->  Canada   WRONG", 3: "Canada 1, US 2  ->  US   correct", 5: "Canada 3, US 2  ->  Canada   WRONG"}
KRAD = {1: 0.62, 3: 1.5, 5: 2.1}

def p_vote(step):
    def p(d, im):
        U = 105
        mx = lambda x: 560 + x * U
        my = lambda y: 560 - y * U
        d.rounded_rectangle([110, 230, 1010, 880], radius=14, fill=PANEL, outline=EDGE, width=2)
        dashed(d, (110, my(0)), (1010, my(0)), GREY, 3)
        d.text((130, my(0) - 40), "CANADA (north)", font=font(26, True), fill=CA)
        d.text((130, my(0) + 8), "USA (south)", font=font(26, True), fill=CB)
        k = [0, 1, 3, 5][step]
        if k:
            r = KRAD[k] * U
            d.ellipse([mx(Q[0]) - r, my(Q[1]) - r, mx(Q[0]) + r, my(Q[1]) + r], outline=ORANGE, width=5)
        for (x, y), lab, wrong in TRAIN:
            c = (mx(x), my(y))
            marker_b(d, c, "A" if lab == "C" else "B", 15)
            if wrong:
                d.ellipse([c[0] - 24, c[1] - 24, c[0] + 24, c[1] + 24], outline=NAVY, width=5)
        marker_b(d, (mx(Q[0]), my(Q[1])), "new", 17)
        d.text((mx(Q[0]) - 150, my(Q[1]) + 18), "new phone", font=font(26, True), fill=ORANGE)
        wx, wy = mx(0.2), my(-0.6)
        d.text((wx + 34, wy - 56), "wrong label", font=font(24, True), fill=NAVY)
        # vote panel
        box(d, (1070, 230, 1840, 880), "", fill=CARD, outline=EDGE, width=2)
        d.text((1100, 245), "What the vote says", font=font(34, True), fill=GREY)
        yy = 310
        for kk in (1, 3, 5):
            if step >= [1, 3, 5].index(kk) + 1:
                ok = kk == 3
                box(d, (1100, yy, 1810, yy + 150), "", fill=(PALE_GR if ok else PALE_RE), outline=(GREEN if ok else RED), width=3)
                d.text((1125, yy + 12), f"K = {kk}", font=font(36, True), fill=ORANGE)
                text_block(d, (1125, yy + 62), VOTES[kk], 30, INK, maxw=660)
                yy += 170
    return p

# ======================================================================
# diagram 2: decision regions of kNN for K = 1, 15, 80 (= N), real simulation
# ======================================================================
def _data(seed=2, n0=45, n1=35, nv=300):
    r = np.random.RandomState(seed)
    X0 = r.randn(n0, 2) * 0.95
    X1 = r.randn(n1, 2) * 0.95 + np.array([1.7, 1.3])
    V0 = r.randn(nv, 2) * 0.95
    V1 = r.randn(nv, 2) * 0.95 + np.array([1.7, 1.3])
    X = np.vstack([X0, X1]); y = np.r_[np.zeros(n0), np.ones(n1)]
    V = np.vstack([V0, V1]); yv = np.r_[np.zeros(nv), np.ones(nv)]
    return X, y, V, yv

XT, YT, XV, YV = _data()

def knn_pred(Xtr, ytr, Q_, k):
    D = ((Q_[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    idx = np.argsort(D, 1)[:, :k]
    return (ytr[idx].mean(1) > 0.5).astype(float)

_curve = {}
def curve():
    if not _curve:
        ks = list(range(1, 80, 2)) + [80]
        D = ((XV[:, None, :] - XT[None, :, :]) ** 2).sum(-1); idv = np.argsort(D, 1)
        D2 = ((XT[:, None, :] - XT[None, :, :]) ** 2).sum(-1); idt = np.argsort(D2, 1)
        tr = [float(((YT[idt[:, :k]].mean(1) > 0.5) != YT).mean()) for k in ks]
        va = [float(((YT[idv[:, :k]].mean(1) > 0.5) != YV).mean()) for k in ks]
        _curve.update(ks=ks, tr=tr, va=va)
    return _curve

def p_regions(upto):
    ks = [1, 15, 80]
    names = ["K = 1", "K = 15", "K = 80 = N (all points)"]
    sub = ["jagged, follows every point, even the noise", "smooth boundary, ignores single points", "the same answer everywhere: the majority class"]
    def p(d, im):
        xl, yl = (-3.2, 5.2), (-2.8, 4.4)
        for i in range(upto):
            x0 = 100 + i * 590
            w, h = 560, 520
            rect = (x0, 250, x0 + w, 250 + h)
            gx, gy = 28, 26
            xs = np.linspace(xl[0], xl[1], gx); ys = np.linspace(yl[0], yl[1], gy)
            GX, GY = np.meshgrid(xs, ys)
            pr = knn_pred(XT, YT, np.c_[GX.ravel(), GY.ravel()], ks[i]).reshape(gy, gx)
            sw, sh = w / gx, h / gy
            for a in range(gy):
                for b in range(gx):
                    yy0 = rect[3] - (a + 1) * sh
                    d.rectangle([rect[0] + b * sw, yy0, rect[0] + (b + 1) * sw + 1, yy0 + sh + 1], fill=(PALE_TE if pr[a, b] == 1 else PALE_PK))
            d.rectangle(rect, outline=EDGE, width=3)
            mp = lambda p_: (rect[0] + (p_[0] - xl[0]) / (xl[1] - xl[0]) * w, rect[3] - (p_[1] - yl[0]) / (yl[1] - yl[0]) * h)
            for pt, yv in zip(XT, YT):
                if xl[0] <= pt[0] <= xl[1] and yl[0] <= pt[1] <= yl[1]:
                    marker_b(d, mp(pt), "A" if yv == 1 else "B", 8)
            center_text(d, x0 + w / 2, 225, names[i], 34, ORANGE, True)
            te = float(((knn_pred(XT, YT, XT, ks[i])) != YT).mean())
            center_text(d, x0 + w / 2, 800, f"training error: {te * 100:.0f}%", 32, INK, True)
            text_block(d, (x0 + w / 2, 845), sub[i], 28, GREY, maxw=540, align="center")
        d.text((100, 180), "Cyan: class 1 (35 points).  Pink: class 0 (45 points).  Shaded: what kNN predicts there.", font=font(26), fill=GREY)
    return p

def p_curve(step):
    def p(d, im):
        c = curve()
        rect = (170, 260, 1300, 800)
        mx, my = axes(d, rect, (0, 80), (0, 0.55), [1, 10, 20, 30, 40, 50, 60, 70, 80], [0, 0.1, 0.2, 0.3, 0.4, 0.5], "K (number of neighbours)", "error")
        pts = lambda ys: [(mx(k), my(v)) for k, v in zip(c["ks"], ys)]
        d.line(pts(c["tr"]), fill=CA, width=5)
        d.text((1320, 300), "training error", font=font(32, True), fill=CA)
        d.text((1320, 345), "(on the data we fit)", font=font(26), fill=GREY)
        if step >= 1:
            d.line(pts(c["va"]), fill=ORANGE, width=5)
            d.text((1320, 420), "validation error", font=font(32, True), fill=ORANGE)
            d.text((1320, 465), "(on separate data)", font=font(26), fill=GREY)
        if step >= 2:
            bi = int(np.argmin(c["va"][:-1])); bk = c["ks"][bi]
            bx, by = mx(bk), my(c["va"][bi])
            d.ellipse([bx - 14, by - 14, bx + 14, by + 14], outline=GREEN, width=5)
            d.text((bx - 60, by - 90), f"best K = {bk}", font=font(30, True), fill=GREEN)
            d.text((1320, 560), "K = 1: training error 0,", font=font(28), fill=INK)
            d.text((1320, 600), "but validation error high:", font=font(28), fill=INK)
            d.text((1320, 640), "OVERFITTING (too flexible)", font=font(28, True), fill=PINK)
            d.text((1320, 700), "K = N: error 50%:", font=font(28), fill=INK)
            d.text((1320, 740), "UNDERFITTING (too rigid)", font=font(28, True), fill=PINK)
        if step >= 3:
            caption_box(d, "Choose K with the lowest VALIDATION error. Then use the test set once, at the end.", y0=905, y1=990, size=34)
    return p

# ======================================================================
# diagram 3: Recitation 2 slide 15, kNN with two distances
# ======================================================================
RPTS = [("x1", (-1, 0), "A"), ("x2", (3, 3), "A"), ("x3", (-3, 2), "B"), ("x4", (5, 0), "B")]
EU = [r"\sqrt{1^2+0^2}=1", r"\sqrt{3^2+3^2}=\sqrt{18}\approx4.24", r"\sqrt{3^2+2^2}=\sqrt{13}\approx3.61", r"\sqrt{5^2+0^2}=5"]
MA = [r"|{-1}|+|0|=1", r"3+3=6", r"3+2=5", r"5+0=5"]

def p_rec15(step):
    def p(d, im):
        rect = (150, 250, 780, 880)
        u = 630 / 12
        mx = lambda v: rect[0] + (v + 6) * u
        my = lambda v: rect[3] - (v + 6) * u
        d.rectangle(rect, fill=PANEL, outline=EDGE, width=2)
        for t in range(-6, 7, 2):
            d.line([(mx(t), rect[1]), (mx(t), rect[3])], fill=BG, width=1); d.line([(rect[0], my(t)), (rect[2], my(t))], fill=BG, width=1)
        d.line([(mx(0), rect[1]), (mx(0), rect[3])], fill=DIM, width=2); d.line([(rect[0], my(0)), (rect[2], my(0))], fill=DIM, width=2)
        if step in (2, 4):
            if step == 2:
                r = math.sqrt(18) * u
                d.ellipse([mx(0) - r, my(0) - r, mx(0) + r, my(0) + r], outline=ORANGE, width=4)
            else:
                r = 5 * u
                d.polygon([(mx(0), my(0) - r), (mx(0) + r, my(0)), (mx(0), my(0) + r), (mx(0) - r, my(0))], outline=ORANGE, fill=None, width=4)
                d.line([(mx(0), my(0) - r), (mx(0) + r, my(0)), (mx(0), my(0) + r), (mx(0) - r, my(0)), (mx(0), my(0) - r)], fill=ORANGE, width=4)
        for nm, (a, b), c in RPTS:
            marker_b(d, (mx(a), my(b)), c, 14)
            d.text((mx(a) + 18, my(b) - 38), f"{nm} ({a},{b})", font=font(24), fill=(CA if c == "A" else CB))
        marker_b(d, (mx(0), my(0)), "new", 15)
        d.text((mx(0) + 18, my(0) + 12), "new (0,0)", font=font(24, True), fill=ORANGE)
        d.text((150, 205), "Class A = cyan, class B = pink.  K = 3.", font=font(26), fill=GREY)
        # right panel
        box(d, (840, 250, 1840, 880), "", fill=CARD, outline=EDGE, width=2)
        if step == 0:
            text_block(d, (880, 280), "Four training points:", 38, ORANGE, True)
            text_block(d, (880, 350), "x1 = (-1, 0)  class A\nx2 = (3, 3)  class A\nx3 = (-3, 2)  class B\nx4 = (5, 0)  class B\n\nNew point (0, 0). Classify it with K = 3.\nDoes the answer depend on the distance?", 36, INK, maxw=920)
        if step in (1, 2):
            d.text((880, 270), "Euclidean (L2) distances", font=font(38, True), fill=CYAN)
            for i, (nm, _, c) in enumerate(RPTS):
                d.text((880, 345 + i * 100), f"{nm}  ({c})", font=font(34, True), fill=(CA if c == "A" else CB))
                formula(im, (1100, 372 + i * 100), EU[i], 42, "lm", maxw=700)
        if step == 2:
            box(d, (880, 760, 1800, 850), "3 nearest: x1 (A), x3 (B), x2 (A).  Votes: A 2, B 1.  Predict A.", fill=PALE_GR, outline=GREEN, size=32)
        if step in (3, 4):
            d.text((880, 270), "Manhattan (L1) distances", font=font(38, True), fill=ORANGE)
            for i, (nm, _, c) in enumerate(RPTS):
                d.text((880, 345 + i * 100), f"{nm}  ({c})", font=font(34, True), fill=(CA if c == "A" else CB))
                formula(im, (1100, 372 + i * 100), MA[i], 42, "lm", maxw=700)
        if step == 4:
            box(d, (880, 760, 1800, 850), "3 nearest: x1 (A, 1), x3 (B, 5), x4 (B, 5).  Votes: B 2, A 1.  Predict B.", fill=PALE_RE, outline=PINK, size=32)
        if step == 5:
            text_block(d, (880, 280), "Same data, same K = 3:", 40, ORANGE, True)
            text_block(d, (880, 360), "Euclidean distance  ->  class A\nManhattan distance  ->  class B\n\nThe prediction changes with the distance function. The distance is a hyper-parameter, just like K.", 38, INK, maxw=920)
            text_block(d, (880, 640), "Notice: x3 and x4 tie at Manhattan distance 5, and both are inside the 3 nearest, so the tie did not matter here. With a tie for the LAST place, you would need a tie-breaking rule.", 30, GREY, maxw=920)
    return p

# ======================================================================
# diagram 4: unit balls of L1, L2, L-infinity (for Exercise 2)
# ======================================================================
def p_balls(step):
    def p(d, im):
        specs = [("L1 (Manhattan)", ORANGE, "diamond"), ("L2 (Euclidean)", CYAN, "circle"), ("L-infinity", GREEN, "square")]
        for i, (nm, c, sh) in enumerate(specs[:step]):
            cx, cy, r = 330 + i * 630, 520, 190
            box(d, (cx - 280, 250, cx + 280, 800), "", fill=PANEL, outline=c, width=3)
            center_text(d, cx, 290, nm, 34, c, True)
            if sh == "diamond":
                d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=CARD, outline=c, width=5)
            elif sh == "circle":
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CARD, outline=c, width=5)
            else:
                d.rectangle([cx - r, cy - r, cx + r, cy + r], fill=CARD, outline=c, width=5)
            marker_b(d, (cx, cy), "new", 12)
            center_text(d, cx, 760, "all points at distance 1", 26, GREY)
        if step >= 3:
            caption_box(d, "kNN with L1 uses diamond-shaped neighbourhoods, with L2 round ones: the decision borders differ.", y0=850, y1=935, size=32)
    return p

# ======================================================================
# diagram 5: tree vs kNN table (2026 Moed A, Q2)
# ======================================================================
TK = [("(a) Which model trains faster?", "Decision tree", "Builds many nodes. At each node it scans every feature of every example and scores each possible split (entropy or accuracy).", False,
       "k-NN", "Training is just STORING the data. There is nothing to compute.", True),
      ("(b) Which predicts faster for a new x?", "Decision tree", "Walks down at most k nodes, one 'feature above or below a threshold?' check per node, and stops at a leaf.", True,
       "k-NN", "Computes the distance to ALL N points: order N times d. Then picks the k smallest and votes. Far more than k operations.", False),
      ("(c) What happens to overfitting if k grows a lot?", "Decision tree (k = depth)", "Much MORE expressive: fits the training set easily. HIGH risk of overfitting.", False,
       "k-NN (k = neighbours)", "Looks at MORE neighbours: smoother, less sensitive to single points. LOWER risk (higher bias, lower variance).", True)]

def p_treeknn(upto):
    def p(d, im):
        d.text((560, 212), "Decision tree, max depth k", font=font(28, True), fill=ORANGE)
        d.text((1210, 212), "k-NN, k neighbours (brute force)", font=font(28, True), fill=CYAN)
        for i in range(upto):
            y = 255 + i * 220
            q, tn, tt, tw, kn, kt, kw = TK[i]
            text_block(d, (100, y + 20), q, 30, INK, True, maxw=400)
            box(d, (540, y, 1170, y + 200), "", fill=(PALE_GR if tw else CARD), outline=(GREEN if tw else EDGE), width=4 if tw else 2)
            text_block(d, (560, y + 14), tt, 28, INK, maxw=590)
            box(d, (1190, y, 1820, y + 200), "", fill=(PALE_GR if kw else CARD), outline=(GREEN if kw else EDGE), width=4 if kw else 2)
            text_block(d, (1210, y + 14), kt, 28, INK, maxw=590)
    return p

# ======================================================================
# diagram 6: 2022 Moed B Q10, leave-one-out on 12 points
# ======================================================================
LOO = [(-1, 3, 0), (0, 3, 1), (1, 3, 0), (-1, 2, 1), (0, 2, 0), (-1, 1, 0), (3, 1, 1), (2, 0, 1), (3, 0, 0), (1, -1, 1), (2, -1, 0), (3, -1, 1)]

def p_loo(step):
    def p(d, im):
        rect = (200, 260, 1000, 860)
        mx, my = axes(d, rect, (-1.8, 3.8), (-1.8, 3.8), [-1, 0, 1, 2, 3], [-1, 0, 1, 2, 3], "x1", "x2")
        P = np.array([[a, b] for a, b, _ in LOO], float)
        if step >= 1:
            for i in range(12):
                dd = np.linalg.norm(P - P[i], axis=1); dd[i] = 1e9
                for j in range(12):
                    if dd[j] <= dd.min() + 1e-9:
                        dashed(d, (mx(P[i][0]), my(P[i][1])), (mx(P[j][0]), my(P[j][1])), ORANGE, 3, 8, 6)
        for a, b, c in LOO:
            if c == 1:
                marker_b(d, (mx(a), my(b)), "A", 17, "+", 26)
            else:
                d.ellipse([mx(a) - 17, my(b) - 17, mx(a) + 17, my(b) + 17], fill=BG, outline=CB, width=5)
        box(d, (1060, 260, 1840, 860), "", fill=CARD, outline=EDGE, width=2)
        text_block(d, (1090, 280), "12 points, 12-fold CV = leave one out.", 34, ORANGE, True, maxw=720)
        text_block(d, (1090, 380), "+ : 6 points     o : 6 points", 32, INK, maxw=720)
        if step >= 1:
            text_block(d, (1090, 450), "K = 1: hide a point, copy the label of its nearest neighbour(s). Every nearest neighbour is at distance 1 and has the OPPOSITE label.", 32, INK, maxw=720)
        if step >= 2:
            box(d, (1090, 700, 1810, 830), "12 mistakes out of 12\nCV loss = 1.00", fill=PALE_RE, outline=PINK, size=40, bold=True)
    return p

FA = ["import numpy as np",
      "import faiss",
      "d = 5          # number of features",
      "k = 3          # number of nearest neighbors",
      "x_train = np.random.rand(100, d).astype('float32')   # faiss needs float32",
      "y_train = np.random.randint(0, 2, 100)               # labels (0 or 1)",
      "index = faiss.IndexFlatL2(d)       # build the index",
      "index.add(x_train)                 # add training data to index",
      "x_test = np.random.rand(10, d).astype('float32')",
      "distances, idx = index.search(x_test, k)             # search for knn",
      "y_pred = [np.bincount(y_train[i]).argmax() for i in idx]   # majority label"]

def p_faiss(hl, note):
    def p(d, im):
        yb = code_panel_b(d, FA, hl, x=100, y=190, w=1720, size=30)
        box(d, (100, yb + 25, 1820, 980), "", fill=CARD, outline=ORANGE, width=3)
        text_block(d, (130, yb + 45), note, 32, INK, maxw=1650)
    return p

# ======================================================================
# SCENES
# ======================================================================
S = Scene

# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    None,
    None,
]

# ---------------- Chapter 2: From 1NN to kNN ----------------
SCENES += [
    S(slide_image(L2, 30, "Task: country of a phone from its GPS. Blue squares: labelled training phones.", "NN in action: country from GPS"),
      "The lecture's illustration. The task: from the GPS coordinates of a phone, say which country it is in. The features are longitude and latitude. The blue squares are training phones with country labels; notice how many lie over Canada and the United States, and how few elsewhere.",
      chapter="From 1NN to kNN"),
    S(slide_image(L2, 33, "The new phone takes the label of its nearest training phone (circled): USA.", "NN in action: the nearest phone decides"),
      "Now a new phone appears, near the border. We find the nearest training phone, which is circled in the zoomed picture. It lies just south of the border, so one nearest neighbour predicts the United States. Here that is right."),
    S(custom("When 1NN goes wrong: one bad label", p_vote(0)),
      "But one nearest neighbour is fragile. Suppose one training phone has a wrong label: it sits in the USA, but is labelled Canada. This is our own redrawing of the lecture's example. The dashed line is the border, the wrong-label phone has the yellow ring, and the new phone, the orange ring, is in the USA."),
    S(custom("When 1NN goes wrong: one bad label", p_vote(1)),
      "With K equal to one, we copy the label of the single nearest phone. That is the wrong-label phone, so we predict Canada. Wrong, and all because of one noisy label."),
    S(custom("When 1NN goes wrong: one bad label", p_vote(2)),
      "So ask more neighbours and let them vote. With K equal to three, the three nearest are the wrong-label phone, which says Canada, and two genuine phones in the USA. The vote is two to one for the USA. Correct: the vote fixed the bad label."),
    S(custom("When 1NN goes wrong: one bad label", p_vote(3)),
      "But with K equal to five, the circle also reaches two phones north of the border: Canada three, US two. Wrong again. So a larger K is not always better; it depends on the density of the data and how many labels are wrong. This is the example on slides thirty-five and thirty-six."),
]
SCENES += [
    S(bullets("K nearest neighbours (kNN)", [
        "The nearest neighbour can be wrong, for example because of a wrong label. So use several, K of them.",
        "1. Compute the distance from the target to every training example.",
        "2. Sort ascending (or just select the K smallest).  3. Retrieve the K nearest.",
        "4. Classification: predict the MAJORITY label.  Regression (e.g. goals scored): AVERAGE the K labels.",
        "Two hyper-parameters (settings we choose): K and the distance d."]),
      "The method. Compute the distance to all training examples and take the K nearest. Classification: predict the majority label. Regression, where the label is a number such as goals: predict the average of the K labels. A hyper-parameter is a setting we choose, not one the method learns; here there are two: K and the distance. We use plain majority, though one could weight closer neighbours more."),
]
SCENES += derivation_steps("kNN in formulas", [
    (r"N_K(x)=\{\,j:\ x_j\ \mathrm{is\ among\ the}\ K\ \mathrm{nearest\ to}\ x\,\}", "the set of indices of the K training examples closest to the new example x",
     "In symbols. Call N sub K of x the set of the K training examples nearest to the new example x. The letter j is just an index that numbers the training examples."),
    (r"\hat{y}=\mathrm{mode}\{\,y_j:\ j\in N_K(x)\,\}", "classification: the most common label among the neighbours",
     "For classification, the prediction, written y hat, is the mode of the neighbours' labels: the most common one. For example, three neighbours with labels win, draw, win give a prediction of win."),
    (r"\hat{y}=\frac{1}{K}\sum_{j\in N_K(x)}y_j", "regression: the average of the neighbours' numbers",
     "For regression, the prediction is the average: add up the K labels and divide by K. If the three neighbours scored two, three and one goals, the prediction is two goals."),
], legend=[(r"x", "the new example"), (r"K", "number of neighbours"), (r"N_K(x)", "indices of the K nearest"), (r"\hat{y}", "the prediction")], size=60)
SCENES += [
    S(bullets("Back to the football game: 1NN vs 3NN", [
        "New game (4, 9). Sorted distances: Draw at 2.83, Win at 3.16, Win at 6.32.",
        "K = 1: the nearest is a Draw, so predict Draw.",
        "K = 3: the three nearest are Draw, Win, Win. Majority: WIN.",
        "  1NN and 3NN disagree. Which K is right? We need a way to choose (next chapter)."]),
      "Back to the football game. The three nearest games were a draw at two point eight three, a win at three point one six, and a win at six point three two. With K equal to one we predict a draw; with K equal to three, draw one and win two, a win. The two values of K disagree. We need a principled way to choose K: the next chapter."),
]
SCENES += [
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(0)),
      "A worked example from Recitation two, showing that the distance matters. Four training points: x one at minus one comma zero and x two at three comma three, class A in cyan; x three at minus three comma two and x four at five comma zero, class B in pink. Classify the new point at the origin with K equal to three, first with Euclidean, then Manhattan distance."),
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(1)),
      "Euclidean first. To x one: one. To x two: three squared plus three squared is eighteen, about four point two four. To x three: three squared plus two squared is thirteen, about three point six one. To x four: exactly five."),
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(2)),
      "Sorted: x one at one, x three at three point six one, x two at four point two four. Those are the three nearest, inside the orange circle. Their labels: A, B, A. Two votes for A, one for B, so the prediction is class A."),
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(3)),
      "Now Manhattan, adding the absolute gaps. X one: one plus zero, which is one. X two: three plus three, six. X three: three plus two, five. X four: five plus zero, five."),
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(4)),
      "The three nearest are now x one at one, and x three and x four, both tied at five. X two, at six, is out. The Manhattan neighbourhood is a diamond, not a circle. Labels: A, B, B. Two votes for B, so the prediction is class B."),
    S(custom("Recitation 2 example: kNN with two distances", p_rec15(5)),
      "So the same data and the same K gave class A with Euclidean and class B with Manhattan. The prediction changes with the distance, which is why the distance is a hyper-parameter, like K. One detail: x three and x four tied at distance five, but both were inside the three nearest, so the tie did not matter. A tie at the last place needs a tie-breaking rule."),
]
SCENES += pause_question(
    "Training points on a line: 1 (A), 2 (A), 3 (B), 4 (B), 5 (B). A new point is at 2.4. What does 3NN predict?",
    ["A", "B", "A and B tie", "Cannot be decided"], 0,
    "Distances: 0.4 (x=2, A), 0.6 (x=3, B), 1.4 (x=1, A), 1.6 (x=4, B). The 3 nearest are 2, 3 and 1: labels A, B, A. Majority A.",
    "Your turn. Training points on a line: one and two are class A, three, four and five are class B. A new point sits at two point four. What does three nearest neighbours predict?",
    "Distances: to two, zero point four; to three, zero point six; to one, one point four; to four, one point six. The three nearest are two, three and one, with labels A, B, A: class A. If the new point were at two point six, the three nearest would be three, two and four, and the answer would flip to B.")

# ---------------- Chapter 3: Choosing K ----------------
SCENES += [
    S(bullets("Choosing K: the trade-off", [
        "Small K: needs less data, but is sensitive to false labels and noise. It follows every little bump.",
        "Large K: needs a lot of data, but is less sensitive to false labels. It smooths everything out.",
        "K = N (all training examples): ALWAYS predicts the most common label, whatever the new point is.",
        "  For 2 classes, an odd K avoids ties in the vote."]),
      "How do we choose K? A trade-off. Asking one friend for advice is quick, but if he is having a bad day, you get bad advice: a small K, sensitive to noise. Asking a hundred people smooths that out, but they may know nothing about you: a large K needs lots of data. Ask everyone in the country and you always get the same answer: K equal to N, the most common label. For two classes, an odd K avoids ties.",
      chapter="Choosing K"),
    S(custom("What K does to the decision regions", p_regions(1)),
      "A simulation. Two classes in the plane, pink with forty-five points and cyan with thirty-five, overlapping. The shading shows what kNN predicts at each location. With K equal to one the training error is zero, since each point is its own nearest neighbour, but the boundary is jagged, with islands around single points. It follows the noise: a flexible model, low bias, high variance."),
    S(custom("What K does to the decision regions", p_regions(2)),
      "With K equal to fifteen, the boundary is smooth. A single odd point no longer carries its own island. The training error is higher than before, but the model is much more stable."),
    S(custom("What K does to the decision regions", p_regions(3)),
      "With K equal to eighty, all the training points, the prediction is the same everywhere: the majority class, pink. Training error is thirty-five out of eighty, forty-four percent. A rigid model: high bias, low variance. This is the picture from Recitation two, slide seventeen, with K equal to one, four and two hundred."),
]
SCENES += [
    S(custom("Choosing K with a validation set", p_curve(0)),
      "How do we pick K? Not by training error. The cyan curve, the training error, is zero at K equal to one and only gets worse as K grows. Choosing by it, we would always pick K equal to one."),
    S(custom("Choosing K with a validation set", p_curve(1)),
      "Now add the validation error, the orange curve: the error on a separate set of examples that were not used for the lookup. It starts high at K equal to one, falls as K grows, stays low for a long stretch, and then shoots up to fifty percent when K gets too large."),
    S(custom("Choosing K with a validation set", p_curve(2)),
      "The best K is where the validation error is lowest. Too small: overfitting, perfect on training, poor on new data. Too large: underfitting. Important for the exam: a bigger K means higher bias and lower variance, so less overfitting. For a decision tree, a bigger depth means MORE overfitting. The direction is opposite, and the lecturer asked exactly this.", exam="Bigger K: higher bias, lower variance (kNN)"),
    S(custom("Choosing K with a validation set", p_curve(3)),
      "In week one language: each value of K is a prophet. We try each, measure the validation error, and pick the best: ERM on the validation set. The same rule applies to the distance and the features: compare on validation, never tune on the test set. Use the test set once, at the end, to estimate the true risk."),
]
SCENES += pause_question(
    "You train kNN with K = 1, 5 and 25. Training errors: 0%, 8%, 14%. Validation errors: 20%, 12%, 15%. Which K do you choose?",
    ["K = 1: lowest training error", "K = 5: lowest validation error", "K = 25: smoothest boundary", "Average the three"], 1,
    "Choose by VALIDATION error: 12% at K = 5. K = 1 has zero training error but is overfitted (20% on validation).",
    "Pause and think. You train kNN with K equal to one, five and twenty-five. Training errors are zero, eight and fourteen percent. Validation errors are twenty, twelve and fifteen percent. Which K do you choose?",
    "Choose K equal to five, the lowest validation error, twelve percent. K equal to one has the lowest training error, zero, but that is exactly what overfitting looks like: twenty percent on validation. "
    "Training error is always best at K equal to one, so it can never be used to choose K.")

# ---------------- Chapter 4: Speed and FAISS ----------------
SCENES += [
    S(bullets("How slow is kNN? (1/2)", [
        "Training: none. We just store the m examples (n features each): memory O(m n).",
        "Predicting ONE new example: m distances, each costs n steps: O(m n). Selecting the K smallest adds only about O(m) (QuickSelect).",
        "With 1 billion training examples, EVERY prediction touches 1 billion points."], upto=3),
      "Next, speed. kNN can be slow. There is no training: we just store the data. But every prediction computes the distance to every training example: with m examples of n features, m times n operations. Picking the K smallest costs only about m more, with QuickSelect, so the total is order m times n, O of N per query in the lecture's notation. With a billion training examples, every prediction touches a billion points.",
      chapter="Speed, FAISS and Exercise 2"),
    S(bullets("How slow is kNN? (2/2)", [
        "Training: none. We just store the m examples (n features each): memory O(m n).",
        "Predicting ONE new example: m distances, each costs n steps: O(m n). Selecting the K smallest adds only about O(m) (QuickSelect).",
        "With 1 billion training examples, EVERY prediction touches 1 billion points.",
        "Easy to explain (show the neighbours); but in many dimensions almost all points are equally far, so 'nearest' loses meaning.",
        "Variations: weighted kNN (closer neighbours count more), weighted features."]),
      "On the plus side, kNN is easy to explain: you can show the neighbours that decided. On the minus side, in very many dimensions almost all points are equally far, so nearest loses its meaning. A common variation is weighted kNN: closer neighbours count more, or features are weighted."),
    S(custom("kNN using FAISS (slide 39)", p_faiss((), "FAISS is a very fast library for nearest-neighbour search. This code shows the whole kNN pipeline in a few lines.")),
      "To cope with speed, the lecture points to FAISS, a very fast library for nearest-neighbour search. Here is the slide's code. A note from the lecture: the code was not covered in class, so treat it as an example of the interface, not something to memorise."),
    S(custom("kNN using FAISS (slide 39)", p_faiss((2, 3, 4, 5), "100 random training points with 5 features, and random 0/1 labels. FAISS needs the data as 32-bit floats. (Random data and labels: the predictions mean nothing, the code only shows the API.)")),
      "First the data: one hundred training points with five features each, random labels zero or one, and k equal to three. FAISS needs the numbers as thirty-two-bit floats. The data is random, so the predictions are meaningless. We only want to see the interface."),
    S(custom("kNN using FAISS (slide 39)", p_faiss((6, 7), "Build an index of type IndexFlatL2 (exact search with the L2 distance) and add the training points to it. This is the 'training' step: it just stores the data.")),
      "Next, build an index. IndexFlatL2 means an exact search using the L2 distance. Then add the training points to it. This is the training step, and it only stores the data."),
    S(custom("kNN using FAISS (slide 39)", p_faiss((8, 9, 10), "search returns, for each of the 10 test points, the indices of its 3 nearest training points (idx, shape 10 x 3) and their distances. bincount(...).argmax() counts the labels and returns the most frequent: the majority vote.")),
      "Finally, search. For each of ten test points it returns the indices of its three nearest training points, and their distances. Then bincount counts each label and argmax picks the most frequent: the majority vote. One detail the slide omits: this flat index is still an exact scan of all points, heavily optimised, and GPU-capable. FAISS also has much faster approximate indexes. The distances it returns are squared L two."),
]

# ---------------- Chapter 5: Exercise 2, kNN ----------------
SCENES += [
    S(bullets("Exercise 2, Part 5: kNN on US cities", [
        "Data: about 30 thousand US cities. Features: longitude and latitude (d = 2). Label: the state (about 50 classes).",
        "Files: train.csv, validation.csv, test.csv (and AD_test.csv for anomaly detection, next video).",
        "Task 5.1: implement KNNClassifier. Distance to every training point, sort, take the first k, count classes, predict the most common.",
        "Support L1 and L2, search with faiss. Run k in {1, 10, 100, 1000, 3000} x {L1, L2}: a 5 x 2 table of test accuracies.",
        "Save all 10 models: later you choose between them (with the VALIDATION set)."]),
      "The kNN part of Exercise two. About thirty thousand US cities, with longitude and latitude as features and the state, about fifty classes, as label. In task five point one you implement kNN as we saw: all distances, sort, first k, count classes, predict the most common. It must support L one and L two and use faiss. Run five values of k with two distances and report a five by two table of test accuracies. Save all ten models: later you choose by validation, not by test.",
      chapter=None),
    S(bullets("Exercise 2, Part 5: the questions", [
        "5.2 Q1: what is the trend as k grows? Does it differ between L1 and L2?",
        "  Expect: tiny k follows noise (low bias, high variance); k = 3000 averages over far more than one state (about 600 cities per state on average).",
        "5.2 Q2: plot the decision regions for L2 with the best k, L2 with the worst k, and L1 with the best k.",
        "  (a) How do the best and worst k divide the space, and why is the best one more accurate?  (b) How does L1 change the regions?",
        "5.3-5.4 use the same kNN distances for ANOMALY DETECTION: that is the next video."]),
      "The questions follow our chapters. Question one: the trend as k grows. A tiny k follows noise, a huge k oversmooths. With thirty thousand cities and fifty states, a state has about six hundred cities on average, so k equal to three thousand reaches across many states. Question two: plot decision regions and compare. A small k gives jagged, patchy regions; the best k, smoother ones. For L one versus L two, remember this."),
    S(custom("Why L1 and L2 give different regions", p_balls(1)),
      "Look at the set of points at distance exactly one from the centre. For L one, the Manhattan distance, it is a diamond.",
      chapter=None),
    S(custom("Why L1 and L2 give different regions", p_balls(2)),
      "For L two, the Euclidean distance, it is a circle."),
    S(custom("Why L1 and L2 give different regions", p_balls(3)),
      "kNN gathers neighbours in these shapes, so the neighbour sets differ, and so do the decision borders. L one tends to give borders that lean along the axes. In this exercise, explain every plot and every number in the report. The anomaly detection part, which also uses kNN distances, comes in the next video."),
]

# ---------------- Chapter 6: Exam workshop ----------------
EXQ = "2026 Moed A, Q2 (6 pts)"
SCENES += [
    S(slide_image(EXA, 3, "2026 Moed A, Question 2 (6 points). Each part is worth 2 points: one decisive sentence plus the reason.", "Exam workshop: decision tree vs k-NN", crop=(0.08, 0.325, 0.95, 0.645), zoom_box=(120, 240, W - 120, 1010)),
      "The lecturer's 2026 Moed A, question two, six points. Important for the exam: it is exactly what this video taught. A big dataset of N examples with d features. Choose between a decision tree of maximum depth k and k nearest neighbours with parameter k, brute force. N and d are much larger than k. Part a: which trains faster? Part b: which predicts faster? Part c: if you increase k significantly, how does the risk of overfitting change in each model? Justify.",
      chapter="Exam workshop", exam=EXQ),
    S(custom("Exam workshop: (a) training time", p_treeknn(1)),
      "Part a: training time. kNN trains faster: its training is only storing the data. A decision tree must build many nodes, and at each node it goes over all features of every example and computes the entropy, or accuracy, of each possible split. That is a lot of work."),
    S(custom("Exam workshop: (b) prediction time", p_treeknn(2)),
      "Part b: prediction time, the other way round. The tree is faster: a new example passes through at most k nodes, checking one feature against a threshold at each. kNN computes the distance to all N points, order N times d, then picks the k smallest and votes. That is much more than k operations."),
    S(custom("Exam workshop: (c) overfitting", p_treeknn(3)),
      "Part c is the trap. The same letter k means two things, pulling in opposite directions. In the tree, k is the depth: a deeper tree is far more expressive and fits the training set easily: high risk of overfitting. In kNN, k is the number of neighbours: more neighbours mean a smoother, less expressive model. Higher bias, lower variance: lower risk of overfitting. Two decisive sentences, and you get the points.",
      exam=EXQ),
]
SCENES += pause_question(
    "(Like 2019 Moed B, Q9.) kNN classifier. Which statement is true?",
    ["The variance of the classifier increases when k increases", "The training error increases when k increases", "The bias increases when k increases", "None of the statements is true"], 2,
    "Larger k averages over more neighbours: variance goes DOWN, bias goes UP. (a) is false. (b) is true on average but not always monotone, so (c) is the best answer.",
    "Now an older exam, twenty nineteen Moed B, question nine. For a k nearest neighbours classifier, which statement is true? The variance increases when k increases; the training error increases when k increases; the bias increases when k increases; or none is true.",
    "The answer is that the bias increases when k increases. A larger k averages over more neighbours, so the variance goes down and the bias goes up; option a is false. Option b is true on average, since k equal to one has zero training error, but not guaranteed at every step, so c is the cleanest answer. That is our answer; the official key is not available.")
SCENES += [
    S(bullets("2022 Moed A, Q14: kNN with zero training loss", [
        "kNN gets zero empirical (training) 0-1 loss, but the test performance is not perfect. Which is correct?",
        "1. A kNN classifier ALWAYS gets zero training risk.  FALSE (K > 1 can misclassify training points).",
        "2. Zero training error is possible ONLY with K = 1.  FALSE (well-separated classes work with larger K too).",
        "3. If every test point also appears in the training set, zero training loss gives zero test loss.  TRUE.",
        "4. Going from K = 1 to K = 2 always improves the test performance.  FALSE.",
        "  Answer: 3. A kNN rule is a fixed function of the point: the same point gets the same prediction."]),
      "Next, 2022 Moed A, question fourteen. A classifier reaches zero training loss but is not perfect on test. Claim one: kNN always gets zero training risk. False: with K above one, a training point can be outvoted. Claim two: only K equal to one can. False. Claim three: if every test point also appears in the training set, the test loss is zero. True: the prediction is a fixed function of the point. Claim four: going from K one to two always improves test performance. False. The answer is three.",
      exam="Older exams: K and training / test risk"),
    S(custom("2022 Moed B, Q10: leave-one-out, K = 1", p_loo(0)),
      "One more, 2022 Moed B, question ten. Twelve points in the plane, six plus and six circles. Euclidean kNN, ties broken in favour of plus. We want the twelve-fold cross-validation 0-1 loss with K equal to one. Twelve folds on twelve points means one point per fold: leave-one-out. Hide a point, predict it from the other eleven, count the mistakes."),
    S(custom("2022 Moed B, Q10: leave-one-out, K = 1", p_loo(1)),
      "Look at the dashed lines: each point is connected to its nearest neighbours, all at distance one. Each point's nearest neighbours carry the opposite label. The top plus at zero, three has circles on both sides and below. The circle at three, zero has three pluses around it, and so on."),
    S(custom("2022 Moed B, Q10: leave-one-out, K = 1", p_loo(2)),
      "So every hidden point is predicted wrongly: twelve mistakes out of twelve, cross-validation loss one point zero zero. The later parts ask which K minimises the loss. Our best answer is around five, with a loss near one half, but it depends on tie handling, which the exam does not state, so we trust only the K equal to one part. K equal to one is the WORST here, even with zero training error.",
      exam="Cross-validation of kNN by hand (2022 Moed B)"),
    S(bullets("2024 Moed B, Q4: kNN", [
        "1. 'A kNN classifier has a vector of parameters w in R^d.'  FALSE: kNN is non-parametric, it just stores the training set.",
        "2. The hyper-parameters of kNN:  K (number of neighbours) and the distance function (also: feature scaling, weighting).",
        "3. Given a scatter plot and a star: (a) the label 3NN returns = the majority of the 3 nearest points.  (b) To flip the prediction, change the label of one of the neighbours that voted for the winner.",
        "4. One way to reduce overfitting of kNN:  increase K (or remove noisy points, scale or select features, collect more data)."]),
      "Last exam question, 2024 Moed B, question four. Part one: does kNN have a parameter vector w in R d? False: it is non-parametric. Part two: its hyper-parameters are K and the distance function. Part three, from a picture: the three nearest points to the star are a plus, a circle and a plus, so plus; to flip it, change the label of one plus neighbour. Part four: increasing K reduces overfitting."),
]

# ---------------- Chapter 7: Wrap-up ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "There is no single correct distance. Forgetting to rescale lets a big-number feature decide. Cosine distance 0 = same direction, not identical. L0 counts differing coordinates.",
        "'Bigger K is always better'. No: K = N gives the majority label everywhere; K = 5 was wrong in the border example.",
        "Small K overfits; for a TREE, a large depth overfits: opposite directions.",
        "Choosing K by training error (always K = 1) or by test error. Use the VALIDATION set.",
        "'kNN trains slowly'. No: no training; the PREDICTION is slow (O(N d)). 'kNN has parameters w'. No: hyper-parameters K and the distance."]),
      "Common mix-ups. There is no single correct distance. Forgetting to rescale lets a big-number feature decide. Cosine zero means same direction, not identical. L zero only counts differing coordinates. A bigger K is not always better: K equal to N gives one label everywhere. Small K overfits, but large tree depth overfits: opposite directions. Choose K by validation, not training or test error. kNN does not train and has no weight vector: prediction is slow, and K and the distance are hyper-parameters.",
      chapter="Wrap-up"),
    S(bullets("Summary", [
        "NN: copy the label of the most similar example; no training, the data is the model. Features are rescaled; distances: L2, L1, L0, L-inf, cosine.",
        "kNN: find the K nearest training examples; classification = majority vote, regression = average of the labels.",
        "Small K: follows noise (low bias, high variance). Large K: smooth, rigid (high bias, low variance). K = N: majority label.",
        "Choose K and the distance on a VALIDATION set; test once at the end.",
        "No training, but each prediction costs O(N d). Use FAISS to speed it up.",
        "Exam pattern: kNN vs tree (training, prediction, overfitting), K and risk, cross-validation by hand."]),
      "Summary. Nearest neighbour copies the label of the most similar training example; kNN takes the K nearest and votes, or averages. There is no training: the data is the model. Items become rescaled feature vectors with a distance: L two, L one, L zero, L infinity or cosine. A small K follows noise; a large K is smooth and rigid; K equal to N predicts the majority label. Choose K and the distance on a validation set, and test once. Each prediction costs order N times d. Exams: kNN against trees, K and risk, cross-validation by hand."),
    S(bullets("Answer from memory before video 5", [
        "1. State the three steps of NN, why it has no training step, why features are rescaled, and the five distances for (1,2,3) and (2,2,1). Why does K = 1 have zero training error but can be a bad choice? What does K = N predict?",
        "2. k-NN vs a decision tree: which trains faster, which predicts faster, and what does a larger k do to overfitting in each?",
        "3. 1NN says Draw, 3NN says Win for the game (4, 9). Which K do you trust, and how do you decide?"]),
      "Before video five, from memory. One: the three steps of nearest neighbour, why there is no training, why features are rescaled, and the five distances for f one equals one, two, three and f two equals two, two, one. Two: why does K equal to one have zero training error yet can be a bad choice, and what does K equal to N predict? Three: compare kNN and a decision tree on training time, prediction time, and overfitting as k grows. Next video: retrieval, anomaly detection and K-means."),
]



SCENES = [s for s in SCENES if s is not None]

# ---- tails of the old parts (selected below) ----
_QUESTIONS_A = [
 {"q": "Which sequence describes the nearest neighbour (NN) method?",
  "options": ["Fit a formula with parameters, then predict with it",
              "Collect labelled examples, find the most similar one to the new example, copy its label",
              "Sort the data and choose a threshold",
              "Cluster the data and name the clusters"],
  "answer": 1,
  "explain": "NN keeps the training set, finds the training example closest to the target and returns its label. No parameters are fitted."},
 {"q": "Patients are described by (temperature in degrees, weight in grams). Without rescaling, which feature will almost completely decide the Euclidean distance?",
  "options": ["Temperature", "Weight", "Both equally", "Neither"],
  "answer": 1,
  "explain": "Weight differences are in the hundreds or thousands, temperature differences are around 1 to 3, so weight dominates the square root of the sum of squares. Rescaling fixes this.",
  "exam": True},
 {"q": "f1 = (1, 2, 3), f2 = (2, 2, 1). What is the L1 (Manhattan) distance?",
  "options": ["2", "3", "5", "sqrt(5)"],
  "answer": 1,
  "explain": "|1-2| + |2-2| + |3-1| = 1 + 0 + 2 = 3."},
 {"q": "f1 = (1, 2, 3) and f3 = (2, 4, 6). What is the cosine distance between them?",
  "options": ["0", "1", "3.74", "14"],
  "answer": 0,
  "explain": "f3 = 2 f1, same direction, so cosine similarity is 1 and the cosine distance is 0 (although the L2 distance is sqrt(14) = 3.74)."},
 {"q": "a = (0, 5, 1) and b = (3, 1, 2). What is the L-infinity distance?",
  "options": ["3", "4", "5", "8"],
  "answer": 1,
  "explain": "The absolute gaps are 3, 4 and 1. The largest is 4."},
 {"q": "a = (1, 2, 3, 4) and b = (1, 0, 3, 5). What is the L0 'distance'?",
  "options": ["0", "2", "3", "3.0"],
  "answer": 1,
  "explain": "L0 counts the coordinates that differ: the 2nd (2 vs 0) and the 4th (4 vs 5). The sizes of the differences do not matter."},
 {"q": "Bob (a coach) and Harry (a hooligan) disagree about how far apart two games are. What is the lesson?",
  "options": ["One of them is wrong", "The best distance depends on the task and the data", "Distances cannot be defined", "Always use Euclidean"],
  "answer": 1,
  "explain": "There is no single correct distance. The representation and the distance are chosen to fit the goal."},
 {"q": "When is the cosine distance a better choice than L2?",
  "options": ["When only the direction of the vectors matters, such as word counts of a long and a short document on the same topic",
              "When the features are all binary", "When there are fewer than 3 features", "Never, L2 is always better"],
  "answer": 0,
  "explain": "Cosine distance ignores vector length and compares directions only."},
 {"q": "Training games (home, away) with results: (1,8) Win, (12,4) Loss, (6,7) Draw, (2,15) Win. A new game is (4, 9). With Euclidean distance, what does 1NN predict?",
  "options": ["Win", "Loss", "Draw", "Win or Draw, tie"],
  "answer": 2,
  "explain": "Distances: sqrt(10) = 3.16, sqrt(89) = 9.43, sqrt(8) = 2.83, sqrt(40) = 6.32. The closest is (6,7), a Draw."},
 {"q": "Explain why the choice of distance depends on the task, with an example of your own.",
  "open": True,
  "explain": "A distance says what 'similar' means, and that depends on the goal. Example: two football games. A coach who thinks the result depends on the defence wants a distance based on defensive positions; a hooligan who wants to run onto the pitch wants a distance based on where he can get in. The same two games are close for one and far for the other. So we choose the features and the distance for the task."},
 {"q": "Why do we rescale features before computing distances? Give a small numeric example.",
  "open": True,
  "explain": "If one feature has much bigger numbers it dominates the distance and the others are ignored. Example: patients A (36 degrees, 70000 g) and B (39 degrees, 70500 g): raw L2 = sqrt(3^2 + 500^2) = about 500, the 3-degree fever is invisible. After min-max scaling (temperature range 6, weight range 50000 g): gaps 0.5 and 0.01, distance about 0.50, and now the fever decides. (Lecturer: normalising features is important.)",
  "exam": True},
]

_EXAM_FOCUS_A = [
    "Compute L2, L1, L0, L-infinity and cosine distances by hand for small vectors, and know when each is useful (cosine: direction only).",
    "Explain why features must be rescaled before measuring distances, with an example (the lecturer called normalisation important).",
    "Run 1NN by hand: compute the distance to every training example and copy the label of the nearest (the base for every kNN exam question later in this video).",
    "Distance and features depend on the task: representation and distance are choices, not facts.",
]

_EXAM_PRACTICE_A = [
    "2026 Moed A, Question 2 (exams/IML_2026_Moed_A.pdf, page 3, English half): decision tree vs k-NN runtime and overfitting; solved in this video. Official answer: exams/IML_2026_Moed_A_Answer.pdf (page 2, in Hebrew).",
    "2022 Moed A, Question 8 (version-1 file exams/67577_2022_2_1_1.pdf; no official solution, our answer is in notes/exams_older.md): a CrazyAlgorithm code that resembles k-NN with mutual neighbours. A stretch question: try it after video 4b, once you know kNN.",
    "Direct practice for this part: no exam asks for the distance formulas alone, so do the worked example (f1 = (1, 2, 3), f2 = (2, 2, 1)) from memory, then with new vectors of your own.",
]

_RECITATION_PRACTICE_A = [
    "Lecture 2, slide 28: recompute all five distances for f1 = (1, 2, 3), f2 = (2, 2, 1), and the cosine distance to f3 = (2, 4, 6).",
    "Lecture 2, slide 17: run 1NN for the new game (4, 9) using the Manhattan distance instead of the Euclidean one (distances 4, 13, 4, 8). Does the prediction change? Careful: two games tie for nearest, so say what a tie-breaking rule would do.",
    "Lecture 2, slide 25: for three new prediction tasks of your own, write down which features you would choose and which you would rescale.",
    "Recitation 2, slide 13: for each of 5 tasks of your own, say whether it is supervised classification, supervised regression or unsupervised.",
]

_CHEATSHEET_A = [
    "Nearest neighbour (NN): 1) collect labelled training examples, 2) find the training example most similar to the new one, 3) copy its label. No training: the data is the model (non-parametric).",
    "Representation: F(x) = feature vector (list of numbers). distance(x1, x2) = D(F(x1), F(x2)). Choices: F and D. Both depend on the task (Bob vs Harry).",
    "Rescale features to comparable ranges first (min-max: x' = (x - min) / (max - min), or z-score). Otherwise big-number features dominate.",
    "L2 = sqrt(sum_s |f1_s - f2_s|^2); L1 = sum_s |f1_s - f2_s|; L0 = number of coordinates that differ; L-inf = max_s |f1_s - f2_s|.",
    "Cosine distance = 1 - (f1 . f2) / (||f1|| ||f2||). Depends only on the angle. (1,2,3) and (2,4,6): cosine 0, L2 = sqrt(14) = 3.74.",
    "Minkowski: L_p = (sum |gap|^p)^(1/p); p = 1 Manhattan, p = 2 Euclidean, p = infinity largest gap. L0 is not a true norm.",
    "Worked example: f1 = (1,2,3), f2 = (2,2,1): L2 = sqrt5 = 2.24, L1 = 3, L0 = 2, L-inf = 2, cosine = 1 - 9/(sqrt14 * 3) = 0.20.",
    "Football example: new game (4,9); training (1,8) Win 3.16, (12,4) Loss 9.43, (6,7) Draw 2.83, (2,15) Win 6.32; 1NN = Draw.",
    "Hand-made features are an art and can encode bias (e.g. do not use skin colour for loans).",
]

_FLASHCARDS_A = [
    {"front": "State the three steps of nearest neighbour (NN).", "back": "1) Collect a labelled training set. 2) Find the training example most similar to the target. 3) Use its label as the prediction.", "exam": True},
    {"front": "Why is NN called non-parametric, and what does it train?", "back": "There are no parameters to fit. It just stores the training data; the data is the model. All the work happens at prediction time.", "exam": False},
    {"front": "How do we turn items into a distance?", "back": "A feature extractor F maps each item to a vector, then distance(x1, x2) = D(F(x1), F(x2)) for a geometric distance D.", "exam": False},
    {"front": "Why does the best distance depend on the task? (Bob and Harry)", "back": "Bob, the coach, cares about the defence; Harry, the hooligan, cares about where he can enter the pitch. The same two games are close for one and far for the other.", "exam": False},
    {"front": "Why rescale features?", "back": "To bring them to comparable ranges so that a feature with huge numbers (km^2, grams) does not dominate the distance. The lecturer called it important.", "exam": True},
    {"front": "Formula and meaning of the L2 distance.", "back": "sqrt(sum_s |f1_s - f2_s|^2): the straight-line (Euclidean) distance.", "exam": True},
    {"front": "Formula and meaning of the L1 distance.", "back": "sum_s |f1_s - f2_s|: add the absolute gaps (Manhattan, taxi distance).", "exam": True},
    {"front": "What do L0 and L-infinity compute?", "back": "L0: the number of coordinates that differ. L-infinity: the largest absolute gap max_s |f1_s - f2_s|.", "exam": False},
    {"front": "Cosine distance: formula and when to use it?", "back": "1 - (f1/||f1||) . (f2/||f2||). Depends only on the direction; use it when length does not matter, such as word counts.", "exam": True},
    {"front": "f1 = (1,2,3), f2 = (2,2,1): the five distances?", "back": "L2 = sqrt5 = 2.24; L1 = 3; L0 = 2; L-infinity = 2; cosine = 1 - 9/(sqrt14 * 3) = 0.20.", "exam": False},
    {"front": "Which distances are special cases of Minkowski L_p?", "back": "L1 (p = 1), L2 (p = 2) and L-infinity (p = infinity). Minkowski: (sum |gap|^p)^(1/p).", "exam": False},
    {"front": "Why can hand-made features be dangerous?", "back": "A feature may work on past data only because of past discrimination (e.g. skin colour for loans) and then repeats the bias. Accuracy on the past is not the same as the right choice.", "exam": False},
]

_QUESTIONS_B = [
 {"q": "kNN classification with K = 3: the three nearest training examples have labels Win, Draw, Win. What is the prediction?",
  "options": ["Draw", "Win", "Loss", "Win or Draw, we cannot say"], "answer": 1,
  "explain": "Majority vote: Win 2, Draw 1. (Football example, slide 17: 1NN said Draw, 3NN says Win.)"},
 {"q": "Regression with K = 3: the three nearest neighbours scored 2, 3 and 1 goals. What does kNN regression predict?",
  "options": ["3", "1", "2", "6"], "answer": 2, "explain": "Average of the K labels: (2 + 3 + 1) / 3 = 2."},
 {"q": "Recitation 2, slide 15. Points x1 = (-1,0) A, x2 = (3,3) A, x3 = (-3,2) B, x4 = (5,0) B. New point (0,0), K = 3, MANHATTAN distance. What class?",
  "options": ["A", "B", "A and B tie", "Cannot be decided"], "answer": 1,
  "explain": "Manhattan distances: x1 = 1, x2 = 6, x3 = 5, x4 = 5. The three nearest are x1 (A), x3 (B), x4 (B): B wins 2 to 1. (With Euclidean the answer is A.)"},
 {"q": "What does kNN with K = N (all training examples) predict for any new point?",
  "options": ["The label of the nearest point", "The most common label in the training set", "A random label", "The average of the features"], "answer": 1,
  "explain": "All points vote, so the majority label wins regardless of where the new point is."},
 {"q": "As K increases in kNN, which is correct?", "options": ["bias goes down, variance goes up", "bias goes up, variance goes down", "both go up", "both go down"], "answer": 1,
  "explain": "Larger K averages over more neighbours: smoother, more rigid. Higher bias, lower variance, less overfitting. (Like 2019 Moed B, Q9, and 2026 Moed A, Q2c.)", "exam": True},
 {"q": "Which data should you use to choose K?", "options": ["The training set (lowest training error)", "The test set", "A separate validation set", "Any, they are the same"], "answer": 2,
  "explain": "K=1 always has the lowest training error (it overfits). The test set is for the final estimate only. Choose K, the distance and the features on a validation set.", "exam": True},
 {"q": "(Like 2026 Moed A, Q2.) N examples with d features, N >> k and d >> k. Which is faster to PREDICT one new point: a decision tree of depth k or brute-force k-NN?",
  "options": ["The decision tree: at most k threshold checks", "k-NN: it needs no training", "They cost the same", "k-NN, it only looks at k points"], "answer": 0,
  "explain": "The tree checks at most k features against thresholds. k-NN computes N distances in d dimensions: O(N d), far more than k operations.", "exam": True},
 {"q": "(Like 2024 Moed B, Q4.) True or false: a kNN classifier has a vector of parameters w in R^d.", "options": ["True", "False: it is non-parametric, with hyper-parameters K and the distance"], "answer": 1,
  "explain": "kNN just stores the training set. Its settings (K, the distance) are hyper-parameters, chosen on a validation set.", "exam": True},
 {"q": "(Like 2022 Moed B, Q10.) 12 points, 6 plus and 6 circles. Every point's nearest neighbours have the OPPOSITE label. What is the leave-one-out (12-fold) 0-1 loss of 1NN?",
  "options": ["0", "0.5", "1.0", "0.25"], "answer": 2, "explain": "Each hidden point is predicted with the wrong label: 12 mistakes in 12. The loss is 1.00.", "exam": True},
 {"q": "What does FAISS's IndexFlatL2 do?",
  "options": ["Approximate search, much less accurate", "Exact search of all training points with the L2 distance, heavily optimised", "Trains a model with parameters", "Only works for 2 features"], "answer": 1,
  "explain": "IndexFlatL2 is still an exact brute-force scan (returns squared L2 distances), just very fast and GPU-capable. FAISS also offers approximate indexes."},
 {"q": "(Like 2026 Moed A, Q2.) Compare a decision tree of depth k and brute-force k-NN with parameter k: training time, prediction time, and the effect of increasing k on overfitting.", "open": True,
  "explain": "Training: k-NN is faster (it only stores the data); the tree builds many nodes, scanning every feature of every example to score splits. Prediction: the tree is faster (at most k threshold checks); k-NN computes N distances in d dimensions, O(N d), then selects the k smallest and votes. Overfitting: a larger tree depth means a much more expressive tree and a HIGH risk of overfitting; a larger k in k-NN means a smoother, less expressive model (higher bias, lower variance) and a LOWER risk.", "exam": True},
 {"q": "Why can K = 1 not be chosen by training error? Describe what happens at K = 1 and at K = N, and how you do choose K.", "open": True,
  "explain": "At K = 1 every training point is its own nearest neighbour, so the training error is 0 even when K = 1 is a poor choice: it measures memorisation. K = 1 follows the noise (low bias, high variance); a wrong label directly causes a wrong prediction. At K = N the prediction is the majority label everywhere (high bias, low variance). We choose K (and the distance) by the lowest error on a separate validation set, and use the test set once, at the end."},
]

_EXAM_FOCUS_B = [
    "kNN vs a decision tree (2026 Moed A, Q2): no training vs expensive training; O(N d) prediction vs at most k checks; larger k reduces overfitting in kNN but depth increases it in a tree.",
    "Effect of K: small K = low bias, high variance (follows noise); large K = high bias, low variance; K = N = the majority label. Choose K and the distance on a validation set.",
    "kNN is non-parametric: hyper-parameters (K, the distance), no weight vector. Run kNN by hand (vote or average), also with L1 vs L2 (Recitation 2).",
    "Cross-validation of kNN by hand (2022 Moed B, Q10) and the claims about zero training error (2022 Moed A, Q14).",
]

_EXAM_PRACTICE_B = [
    "2026 Moed A, Question 2 (exams/IML_2026_Moed_A.pdf, page 3): decision tree vs k-NN, training time, prediction time and overfitting; official answer: exams/IML_2026_Moed_A_Answer.pdf (page 2, in Hebrew).",
    "2019 Moed B, Question 9 (exams/67577_2019_2_2_1.pdf): which kNN statement is true (our answer: bias increases with k; the official key is not available).",
    "2022 Moed A, Question 14 (version-1 file exams/67577_2022_2_1_1.pdf): kNN with zero training loss; answer 3. Stretch: Question 8 in the same file (the CrazyAlgorithm code: which algorithm does it resemble, a mutual-nearest-neighbours k-NN; our solution is in notes/exams_older.md).",
    "2022 Moed B, Question 10 (version-1 file exams/67577_2022_2_2_1.pdf): 12-fold cross-validation of kNN on 12 points. K = 1 gives loss 1.00; the other parts depend on tie-breaking.",
    "2024 Moed B, Question 4 (exams/67577_2024_2_2_1.pdf): kNN parameters, hyper-parameters, a 3NN vote from a picture, and a way to reduce overfitting. No official solutions exist for these older exams; our answers are in notes/exams_older.md.",
]

_RECITATION_PRACTICE_B = [
    "Recitation 2, slide 15: redo the example with K = 1 and K = 2 for both distances, and with the L-infinity distance for K = 3.",
    "Recitation 2, slide 17: for the three plots (K = 1, 4, 200) say which is overfitting and which is underfitting, and what K = 200 means for the whole data set.",
    "Exercise 2, Part 5.1-5.2 (Ex/all Ex2/Exercise_2_2026.pdf): implement KNNClassifier with faiss, run the 5 x 2 table of K and L1 / L2, and answer the questions about the trend and the decision regions.",
    "Lecture 2, slides 35-36: redraw the border example with 7 points and find K for which the vote is right and K for which it is wrong.",
]

_CHEATSHEET_B = [
    "kNN: distance to all training examples, take the K nearest. Classification: majority label. Regression: average of the K labels. Hyper-parameters: K and the distance. Non-parametric (no weight vector).",
    "Formulas: N_K(x) = indices of the K nearest; y_hat = mode{y_j : j in N_K(x)} (classification); y_hat = (1/K) sum_{j in N_K(x)} y_j (regression).",
    "K = 1: follows the noise (low bias, high variance, zero training error, sensitive to wrong labels). Large K: smooth (high bias, low variance). K = N: always the majority label. Odd K avoids ties for 2 classes.",
    "Choose K, the distance and the features on a VALIDATION set (each K is a prophet); the test set only once at the end. Training error always prefers K = 1.",
    "Complexity: training none (store data, O(mn) memory); prediction O(mn) per query (m distances in n dimensions, plus O(m) to select K); extra memory O(K). Easy to interpret; bad in very high dimensions.",
    "FAISS: faiss.IndexFlatL2(d); index.add(x_train); distances, idx = index.search(x_test, k). Exact brute force (squared L2), optimised; approximate indexes exist.",
    "Recitation 2 example: new (0,0), K = 3. Euclidean: x1 1 (A), x3 3.61 (B), x2 4.24 (A) -> A. Manhattan: x1 1 (A), x3 5 (B), x4 5 (B) -> B. The distance changes the answer.",
    "Football (4,9): sorted distances Draw 2.83, Win 3.16, Win 6.32. 1NN = Draw, 3NN = Win.",
    "2026 Moed A Q2: kNN trains faster (stores data); tree predicts faster (at most k checks vs O(N d)); larger k: tree overfits MORE, kNN overfits LESS.",
    "Exercise 2: 30K US cities (longitude, latitude), L1 and L2 with k in {1, 10, 100, 1000, 3000}: tiny k follows noise, k = 3000 oversmooths. L1 balls are diamonds, L2 balls are circles.",
]

_FLASHCARDS_B = [
    {"front": "The kNN rule (classification and regression)?", "back": "Find the K training examples nearest to the new one. Classification: predict the majority label. Regression: predict the average of the K labels.", "exam": True},
    {"front": "What are the hyper-parameters of kNN? Does it have parameters?", "back": "K and the distance function (also feature scaling / weighting). No parameters: it is non-parametric, it stores the training set (2024 Moed B Q4).", "exam": True},
    {"front": "What does K = N predict? What does K = 1 do?", "back": "K = N: the most common label in the training set, for every new point. K = 1: copies the nearest label: zero training error, sensitive to noise and wrong labels.", "exam": False},
    {"front": "Effect of increasing K on bias, variance and overfitting?", "back": "Bias up, variance down, less overfitting (smoother, more rigid). Opposite direction to a decision tree's depth.", "exam": True},
    {"front": "How do you choose K?", "back": "On a validation set: pick the K with the lowest validation error (each K is a prophet). Training error always prefers K = 1; the test set is used once at the end.", "exam": True},
    {"front": "kNN vs decision tree: training time and prediction time?", "back": "Training: kNN faster (it just stores the data). Prediction: tree faster (at most k threshold checks) vs kNN O(N d) distances. (2026 Moed A Q2)", "exam": True},
    {"front": "Why is kNN prediction slow, and what are the costs?", "back": "Each query computes the distance to all m training points in n dimensions: O(mn) (plus O(m) to select the K smallest). Training memory O(mn).", "exam": False},
    {"front": "Recitation 2 example: why does the answer change from A to B?", "back": "With Euclidean the 3 nearest are x1 (A), x3 (B), x2 (A) -> A. With Manhattan they are x1 (A), x3 (B), x4 (B) -> B. The distance is a hyper-parameter.", "exam": False},
    {"front": "What does FAISS's IndexFlatL2 do?", "back": "Exact brute-force nearest-neighbour search with the L2 distance, heavily optimised (GPU-capable). Returns squared distances and indices. Approximate indexes are faster.", "exam": False},
    {"front": "Why does a larger K not always help (border example)?", "back": "With one wrong label: K=1 wrong, K=3 right (US 2, Canada 1), K=5 wrong (Canada 3, US 2). It depends on data density and label noise.", "exam": False},
    {"front": "2022 Moed A Q14: can kNN with zero training loss still be imperfect on test? Which claim is true?", "back": "Yes. Only 'if every test point appears in the training set, the test loss is zero' is true: kNN is a fixed function of the point. K > 1 can still have training errors; larger K does not always improve test.", "exam": True},
    {"front": "Leave-one-out with K = 1 when every point's nearest neighbours have the opposite label?", "back": "Every point is misclassified: loss 1.00 (2022 Moed B Q10, 12 points).", "exam": False},
    {"front": "How do L1 and L2 differ in kNN (Exercise 2)?", "back": "L1 neighbourhoods are diamonds, L2 neighbourhoods are circles, so the neighbours chosen and the decision borders differ (L1 borders lean along the axes).", "exam": False},
]


QUESTIONS = [_QUESTIONS_A[i] for i in (1, 2, 3, 8, 10)] + [_QUESTIONS_B[i] for i in (2, 4, 5, 6, 7, 8, 10, 11)]
CHEATSHEET = [_CHEATSHEET_A[i] for i in (0, 1, 2, 3, 4, 5, 6)] + [_CHEATSHEET_B[i] for i in (0, 2, 3, 5, 6, 7, 8)]
EXAM_FOCUS = _EXAM_FOCUS_A + _EXAM_FOCUS_B
EXAM_PRACTICE = [_EXAM_PRACTICE_A[2]] + _EXAM_PRACTICE_B
RECITATION_PRACTICE = _RECITATION_PRACTICE_A + _RECITATION_PRACTICE_B
FLASHCARDS = [c for i, c in enumerate(_FLASHCARDS_A) if i not in (9, 10)] + [c for i, c in enumerate(_FLASHCARDS_B) if i not in (7, 9, 11)]
