from engine import *
import math
import numpy as np
from PIL import Image, ImageDraw

L6 = "Lecturs/iml_2026_27_week06_student.pdf"
EXA = "exams/IML_2026_Moed_A.pdf"
EXAA = "exams/IML_2026_Moed_A_Answer.pdf"
EXB = "exams/IML_2026_Moed_B.pdf"
EXBA = "exams/IML_2026_Moed_B_Answer.pdf"

VIDEO = {
    "id": "v13-metrics-roc-auc",
    "number": 13,
    "lecture": 6,
    "lecture_title": "Metrics, neural networks and backpropagation",
    "title": "Performance metrics: confusion matrix, precision, recall, F1, ROC and AUC",
    "subtitle": "Positives and negatives, the confusion matrix, six patients, sensitivity, specificity, precision, recall, F1, why accuracy fails, and ROC and PR curves, AUC, and the lecturer's metric questions",
    "source": "Week 6, slides 5-17",
    "recitation": "none (exam questions from Moed A, Moed B and older exams)",
}

S = Scene
PANEL = PANEL2
POS, NEG = PINK, CYAN            # sick (positive) = pink, healthy (negative) = cyan
CTP, CFP, CFN, CTN = GREEN, RED, ORANGE, TEAL
FILL = {"TP": PALE_GR, "FP": PALE_RE, "FN": PALE_OR, "TN": PALE_TE}
COL = {"TP": CTP, "FP": CFP, "FN": CFN, "TN": CTN}

# ======================================================================
# generic drawing helpers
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

def card(d, xy, title=None, fill=CARD, outline=EDGE, tcolor=PURPLE, tsize=36, width=3):
    d.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=width)
    if title:
        d.text((xy[0] + 28, xy[1] + 14), title, font=font(tsize, True), fill=tcolor)

# ---------- the confusion matrix ----------
def matrix(d, x0, y0, cw=250, ch=150, vals=None, hl=(), dim=(), size=44):
    """2x2 confusion matrix. rows = actual (positive, negative), columns = predicted (positive, negative).
    vals: dict cell -> text shown under the cell name. hl: cells outlined thick. dim: cells greyed out."""
    f = 28
    center_text(d, x0 + cw, y0 - 62, "Predicted", f, GREY, True)
    center_text(d, x0 + cw // 2, y0 - 22, "positive", f, POS, True)
    center_text(d, x0 + cw + cw // 2, y0 - 22, "negative", f, NEG, True)
    center_text(d, x0 - 80, y0 + ch - 24, "Actual", f, GREY, True)
    center_text(d, x0 - 80, y0 + ch // 2, "positive", f, POS, True)
    center_text(d, x0 - 80, y0 + ch + ch // 2, "negative", f, NEG, True)
    for nm, r, c in [("TP", 0, 0), ("FN", 0, 1), ("FP", 1, 0), ("TN", 1, 1)]:
        xy = (x0 + c * cw + 4, y0 + r * ch + 4, x0 + c * cw + cw - 4, y0 + r * ch + ch - 4)
        isdim, isacc = nm in dim, nm in hl
        d.rounded_rectangle(xy, radius=16, fill=(PANEL if isdim else FILL[nm]), outline=(DIM if isdim else COL[nm]), width=(8 if isacc else 3))
        col = DIM if isdim else COL[nm]
        t = vals.get(nm) if vals else None
        cx = (xy[0] + xy[2]) / 2
        if t is None:
            center_text(d, cx, (xy[1] + xy[3]) / 2, nm, size, col, True)
        else:
            center_text(d, cx, xy[1] + ch * 0.30, nm, int(size * 0.7), col, True)
            center_text(d, cx, xy[1] + ch * 0.70, t, size, (DIM if isdim else INK), True)

# ---------- patients on a score line ----------
PAT = [(0.2, "H"), (0.4, "H"), (0.6, "S"), (0.7, "H"), (0.8, "S"), (0.9, "S")]

def pat_dot(d, c, kind, r=30, fs=30):
    x, y = c
    col = POS if kind == "S" else NEG
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=col)
    center_text(d, x, y - 1, kind, fs, BG, True)

def score_line(d, x0=200, x1=1720, y=500, thr=None, show_n=6, called=False, marks=False, extra_thr=(), r=32, ticks_thr=()):
    """score axis 0..1 with the patients. thr: the threshold bar (green). called: shade the 'called sick' side.
    marks: tick or cross under each patient for the decision at that threshold."""
    px = lambda v: x0 + v * (x1 - x0)
    if thr is not None and called:
        d.rounded_rectangle([px(thr), y - 95, x1 + 40, y + 95], radius=16, fill=PALE_PU)
        center_text(d, (px(thr) + x1 + 40) / 2, y - 130, "called sick", 34, POS, True)
        center_text(d, (x0 - 40 + px(thr)) / 2, y - 130, "called healthy", 34, NEG, True)
    d.line([(x0 - 40, y), (x1 + 40, y)], fill=DIM, width=5)
    for v in (0, 0.25, 0.5, 0.75, 1):
        d.line([(px(v), y + 36), (px(v), y + 48)], fill=GREY, width=3)
        center_text(d, px(v), y + 118, f"{v:g}", 26, GREY)
    center_text(d, (x0 + x1) / 2, y + 168, "model score s(x) = probability of sick", 28, GREY)
    for v in extra_thr:
        d.line([(px(v), y - 80), (px(v), y + 80)], fill=RED, width=4)
    if thr is not None:
        d.line([(px(thr), y - 100), (px(thr), y + 100)], fill=GREEN, width=8)
    for v, k in PAT[:show_n]:
        pat_dot(d, (px(v), y), k, r)
        if marks and thr is not None:
            ok = (v >= thr) == (k == "S")
            if ok:
                d.line([(px(v) - 14, y + 78), (px(v) - 3, y + 92), (px(v) + 16, y + 62)], fill=GREEN, width=6)
            else:
                d.line([(px(v) - 13, y + 62), (px(v) + 13, y + 92)], fill=RED, width=7)
                d.line([(px(v) - 13, y + 92), (px(v) + 13, y + 62)], fill=RED, width=7)

def legend_SH(d, x=120, y=185):
    pat_dot(d, (x + 22, y), "S", 20, fs=22); d.text((x + 56, y - 17), "sick patient = positive", font=font(28), fill=INK)
    pat_dot(d, (x + 480, y), "H", 20, fs=22); d.text((x + 514, y - 17), "healthy patient = negative", font=font(28), fill=INK)

# ---------- axes for ROC / PR ----------
def axes(d, rect, xlabel, ylabel, thirds=True, title=None, grid=True):
    x0, y0, x1, y1 = rect
    d.rectangle(rect, fill=PANEL, outline=EDGE, width=2)
    vals = [0, 1 / 3, 2 / 3, 1] if thirds else [0, 0.25, 0.5, 0.75, 1]
    labs = ["0", "1/3", "2/3", "1"] if thirds else ["0", "0.25", "0.5", "0.75", "1"]
    for v, l in zip(vals, labs):
        gx = x0 + v * (x1 - x0); gy = y1 - v * (y1 - y0)
        if grid:
            d.line([(gx, y0), (gx, y1)], fill=EDGE, width=1)
            d.line([(x0, gy), (x1, gy)], fill=EDGE, width=1)
        center_text(d, gx, y1 + 26, l, 26, GREY)
        d.text((x0 - 12 - d.textlength(l, font=font(26)), gy - 16), l, font=font(26), fill=GREY)
    center_text(d, (x0 + x1) / 2, y1 + 66, xlabel, 30, INK, True)
    d.text((x0 - 10, y0 - 46), ylabel, font=font(30, True), fill=INK)
    if title:
        center_text(d, (x0 + x1) / 2, y0 - 70, title, 30, PURPLE, True)
    return lambda a, b: (x0 + a * (x1 - x0), y1 - b * (y1 - y0))

def curve(d, mp, pts, color=CYAN, width=6, dots=True, r=10):
    d.line([mp(*p) for p in pts], fill=color, width=width, joint="curve")
    if dots:
        for p in pts:
            a, b = mp(*p)
            d.ellipse([a - r, b - r, a + r, b + r], fill=color, outline=BG, width=2)

# ======================================================================
# numbers: everything for the six patients is computed here so the diagrams are always right
# ======================================================================
def counts(thr):
    tp = sum(1 for v, k in PAT if k == "S" and v >= thr)
    fp = sum(1 for v, k in PAT if k == "H" and v >= thr)
    fn = sum(1 for v, k in PAT if k == "S" and v < thr)
    tn = sum(1 for v, k in PAT if k == "H" and v < thr)
    return tp, fp, fn, tn

THRS = [0.95, 0.85, 0.75, 0.65, 0.5, 0.3, 0.1]
ROC_PTS = []
for _t in THRS:
    _tp, _fp, _fn, _tn = counts(_t)
    ROC_PTS.append((_fp / 3, _tp / 3))
assert counts(0.5) == (3, 1, 0, 2)
assert [(round(a * 3), round(b * 3)) for a, b in ROC_PTS] == [(0, 0), (0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (3, 3)]

SCENES = []

def bullets_y(title, items, y0=235):
    """like engine.bullets, but starts lower so an exam badge (top right, y 100-200) never touches the text"""
    def f(ctx):
        im, d = base(ctx, title)
        y = y0
        for it in items:
            d.ellipse([100, y + 22, 116, y + 38], fill=PURPLE)
            y = text_block(d, (140, y), it, 44, INK, maxw=W - 340) + 16
        return im
    return f

def table(d, x0, y0, widths, rows, header=None, rh=84, size=32, hl_rows=(), colors=None):
    """simple table: rows = list of list of str."""
    y = y0
    if header:
        x = x0
        for w, h in zip(widths, header):
            d.rounded_rectangle([x, y, x + w - 6, y + rh - 10], radius=12, fill=PALE_PU, outline=PURPLE, width=2)
            center_text(d, x + w / 2 - 3, y + rh / 2 - 5, h, size - 2, PURPLE, True, maxw=w - 20)
            x += w
        y += rh
    for ri, r in enumerate(rows):
        x = x0
        for ci, (w, t) in enumerate(zip(widths, r)):
            fill = PALE_GR if ri in hl_rows else CARD
            d.rounded_rectangle([x, y, x + w - 6, y + rh - 10], radius=12, fill=fill, outline=EDGE, width=2)
            col = (colors[ci] if colors else INK)
            center_text(d, x + w / 2 - 3, y + rh / 2 - 5, t, size, col, ci == 0, maxw=w - 20)
            x += w
        y += rh
    return y

def p_table_six(d, im):
    rows = [["Accuracy", "(TP + TN) / all", "5/6 = 0.83"], ["Recall = sensitivity = TPR", "TP / (TP + FN)", "3/3 = 1"],
            ["False positive rate", "FP / (FP + TN)", "1/3"], ["Specificity", "TN / (TN + FP)", "2/3"],
            ["Precision", "TP / (TP + FP)", "3/4 = 0.75"], ["F1", "2 P R / (P + R)", "6/7 = 0.857"]]
    table(d, 160, 240, [620, 520, 360], rows, ["metric", "formula", "six patients"], rh=100, size=36, colors=[CYAN, INK, GREEN])


# ---------------- Chapter 1: Welcome ----------------
SCENES += [
    S(title_card(VIDEO),
      'Welcome back. This is lecture six, video thirteen: performance metrics. So far we judged a classifier with one number, '
      'its accuracy. Here you will see why that number can lie, and learn the real tools: the confusion matrix, precision, '
      'recall, the ROC curve and the area under it.',
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Hook: a model reports 99 percent accuracy on a rare disease. Is it a good model? By the end of this video you will know why the answer can be NO.",
        "Week 6 of the course: we are in the 'linear models' part. Last week: logistic regression, softmax, SGD and the SVM (video 12).",
        "This video: the confusion matrix and the metrics built from it (slides 5-12), then ROC and PR curves and AUC (slides 13-17). Next, video 14a: neural networks.",
        "The lecturer asked about this topic in BOTH his 2026 exams: Moed A Q8b and Moed B Q10. We solve them in the exam workshops."]),
      'Here is the hook. A model reports ninety nine percent accuracy on a rare disease. Is it a good model? By the end you '
      'will see that it can be a terrible one. We are in week six, still in the linear models part. Last week gave us '
      'logistic regression and the support vector machine. Now we ask: how good is a classifier, really? First the confusion '
      'matrix and the metrics built from it, then the curves, then video fourteen, neural networks. The lecturer asked about this '
      'topic in both of his twenty twenty six exams, and we solve both.'),
]

# ---------------- Chapter 2: What you need first ----------------
def p_pipeline(step):
    def p(d, im):
        items = [("patient", "temperature 39", CYAN), ("model", "score s(x)\n= probability of sick", ORANGE), ("threshold", "score at least 0.5?", GREEN), ("decision", "called sick\nor healthy", PINK)]
        x = 130
        for i, (t, sub, c) in enumerate(items[:step]):
            box(d, (x, 330, x + 340, 520), "", fill=CARD, outline=c, width=4)
            center_text(d, x + 170, 372, t, 38, c, True)
            center_text(d, x + 170, 452, sub, 28, INK)
            if i < 3 and step > i + 1:
                arrow(d, (x + 345, 425), (x + 440, 425), color=GREY, width=5)
            x += 450
        if step >= 4:
            caption_box(d, "A model is only half the story: a score PLUS a threshold gives the decisions that we then count.", 760, 880, 34)
    return p

SCENES += [
    S(bullets("What you need first", [
        "Accuracy = the share of test examples the model gets right. It is one minus the 0-1 loss (week 1).",
        "Logistic regression (week 5) does not just say 'sick' or 'healthy'. It outputs a score between 0 and 1: the probability of sick.",
        "A threshold turns the score into a decision. The usual choice: call it sick if the score is at least 0.5.",
        "We always measure on a TEST set the model never saw (week 1-2)."],
        ),
      'First, what you need. Accuracy is the share of test examples the model gets right: one minus the zero one loss from '
      'week one. Logistic regression outputs a score between zero and one, the probability of sick. A threshold turns the '
      'score into a decision; the usual choice is sick if the score is at least zero point five. And we always measure on a '
      'test set the model never saw.',
      ),
    S(custom("The pipeline: score, threshold, decision", p_pipeline(1)),
      "Remember our running example, the patient with a temperature. The patient comes in, with a temperature of thirty nine degrees."),
    S(custom("The pipeline: score, threshold, decision", p_pipeline(2)),
      "The model turns this into a score: the probability that the patient is sick. A high score means more likely sick."),
    S(custom("The pipeline: score, threshold, decision", p_pipeline(3)),
      "Then we compare the score to a threshold. Here, zero point five, but this is a choice that WE make, not something the model learned."),
    S(custom("The pipeline: score, threshold, decision", p_pipeline(4)),
      'The result is a decision: sick or healthy. The threshold is a knob: turning it changes the decisions without changing '
      'the model. This knob is why the whole video exists. And remember the football prophets: judged only by how often they '
      'are right. Today we learn that this hides a lot.'),
]

# ---------------- Chapter 3: Setup and the confusion matrix ----------------
def p_alarm(step):
    def p(d, im):
        x0, y0, cw, ch = 520, 330, 430, 200
        matrix(d, x0, y0, cw, ch, vals={"TP": "alarm, real fire", "FN": "silent, real fire", "FP": "alarm, no fire", "TN": "silent, no fire"} if step >= 1 else None,
               hl=(), dim=() if step >= 1 else ("TP", "FN", "FP", "TN"), size=32)
        if step == 0:
            box(d, (x0 - 330, 790, x0 + 2 * cw + 200, 920), "Positive = what we are hunting for (the fire, the sick patient). Negative = everything else.", fill=PALE_PU, outline=PURPLE, size=34)
        if step >= 2:
            box(d, (x0 - 330, 790, x0 + 2 * cw + 200, 930), "The two kinds of MISTAKE are very different: a missed fire (FN) is dangerous. A false alarm (FP) is annoying.", fill=PALE_OR, outline=ORANGE, size=34)
    return p

def p_matrix_build(step):
    def p(d, im):
        x0, y0, cw, ch = 560, 330, 340, 190
        dim = {0: ("TP", "FN", "FP", "TN"), 1: ("FN", "FP"), 2: (), 3: ()}[step]
        hl = {0: (), 1: ("TP", "TN"), 2: ("FP", "FN"), 3: ()}[step]
        matrix(d, x0, y0, cw, ch, hl=hl, dim=dim, size=52)
        d.text((1360, 345), "TP true positive", font=font(32, True), fill=CTP)
        d.text((1360, 395), "sick, and called sick", font=font(28), fill=INK)
        d.text((1360, 460), "FN false negative", font=font(32, True), fill=CFN)
        d.text((1360, 510), "sick, called healthy", font=font(28), fill=INK)
        d.text((1360, 575), "FP false positive", font=font(32, True), fill=CFP)
        d.text((1360, 625), "healthy, called sick", font=font(28), fill=INK)
        d.text((1360, 690), "TN true negative", font=font(32, True), fill=CTN)
        d.text((1360, 740), "healthy, called healthy", font=font(28), fill=INK)
        if step == 1:
            caption_box(d, "Green and teal: the model was RIGHT.", 880, 980, 36)
        if step == 2:
            caption_box(d, "Orange and red: the model was WRONG, in two different ways.", 880, 980, 36)
        if step == 3:
            caption_box(d, "Name trick: the SECOND word is what the model said. The FIRST word says if it was right (true) or wrong (false).", 860, 990, 34)
    return p

SCENES += [
    S(bullets("Setup: positives, negatives, scores", [
        "Two classes: positive (+) and negative (-). Positive is the class we care about finding: the sick patient, the fraud, the intruder.",
        "The model computes a score s(x) for every sample. High score = more likely positive.",
        "Decision: score above the threshold means predict positive.",
        "The score need not be a probability: any model where higher means more likely positive works. Even for logistic regression we may move the threshold, say from 0.5 to 0.7.",
        "Binary classification only: in this video there are exactly two classes."],
        ),
      'Now the setup, from slide six. Two classes, positive and negative. Positive does not mean good: it means the class we '
      'hunt for, like the sick patient, the fraudulent cheque, the intruder in the camera. The model gives every sample a '
      'score, higher for more likely positives. If the score is above the threshold, we predict positive. The score need not '
      'be a probability. And even for logistic regression you may move the threshold, say from zero point five to zero point '
      'seven, and get different decisions. Here there are exactly two classes.',
      chapter="Confusion matrix"),
    S(custom("Analogy: a smoke alarm", p_alarm(0)),
      "An everyday analogy: a smoke alarm. The thing we hunt for, the positive, is a real fire. Everything else is negative. The alarm makes a decision, and there are four possible situations.",
      ),
    S(custom("Analogy: a smoke alarm", p_alarm(1)),
      "The alarm rings and there is a real fire: good. The alarm is silent and there is no fire: good. The alarm is silent while the house burns: a disaster. And the alarm rings for burnt toast: annoying, but harmless."),
    S(custom("Analogy: a smoke alarm", p_alarm(2)),
      "So there are two ways to be wrong, and they are not equally bad. This is exactly why one number, accuracy, which treats both mistakes the same, is not enough. Let us name the four cells properly."),
    S(custom("The confusion matrix", p_matrix_build(0)),
      "The confusion matrix, from slide seven. On the test set, we count how many samples fall in each of four bins. The rows are the actual class, and the columns are what the model predicted."),
    S(custom("The confusion matrix", p_matrix_build(1)),
      "Top left, true positive, written T P: the patient is sick and the model said sick. Bottom right, true negative, T N: healthy, and called healthy. These two cells are the correct answers."),
    S(custom("The confusion matrix", p_matrix_build(2)),
      "Top right, false negative, F N: the patient is sick, but the model said healthy. We missed a sick person. Bottom left, false positive, F P: the patient is healthy, but the model said sick. A false alarm. Statisticians also call a false positive a type one error, and a false negative a type two error."),
    S(custom("The confusion matrix", p_matrix_build(3)),
      'A trick to never mix them up. The second word is what the model said: positive or negative. The first word says '
      'whether the model was right: true or false. So a false negative means the model said negative, and was wrong. Accuracy '
      'is simply the correct cells over everything: T P plus T N, divided by the total.',
      exam="Fill a confusion matrix, from the list of skills on slide 49"),
]

# ---------------- Chapter 4: Six patients and the metrics ----------------
SIX = "Worked example: six patients"

def p_six(step):
    def p(d, im):
        legend_SH(d)
        if step == 0:
            score_line(d, y=520)
            caption_box(d, "Six patients. The model gives each a score. We see the true label S or H, which the model does not.", 840, 960, 34)
        elif step == 1:
            score_line(d, y=520, thr=0.5, called=True)
            center_text(d, 0.5 * 1520 + 200, 400, "threshold 0.5", 32, GREEN, True)
            caption_box(d, "Four patients are called sick: scores 0.6, 0.7, 0.8, 0.9. Two are called healthy: 0.2 and 0.4.", 840, 960, 34)
        elif step == 2:
            score_line(d, y=520, thr=0.5, called=True, marks=True)
            center_text(d, 0.5 * 1520 + 200, 400, "threshold 0.5", 32, GREEN, True)
            caption_box(d, "Five correct (ticks). One mistake (cross): the healthy patient with score 0.7 is called sick, a false alarm.", 840, 960, 34)
    return p

def p_six_matrix(step):
    def p(d, im):
        legend_SH(d)
        tp, fp, fn, tn = counts(0.5)
        score_line(d, x0=200, x1=1100, y=330, thr=0.5, called=False, marks=True, r=26)
        vals = {"TP": str(tp), "FN": str(fn), "FP": str(fp), "TN": str(tn)}
        matrix(d, 330, 600, 260, 150, vals=vals, hl=("FP",) if step else (), size=52)
        d.text((900, 620), "TP = 3: S at 0.6, 0.8, 0.9", font=font(30), fill=CTP)
        d.text((900, 680), "FN = 0: no sick patient missed", font=font(30), fill=CFN)
        d.text((900, 740), "FP = 1: the healthy patient at 0.7", font=font(30), fill=CFP)
        d.text((900, 800), "TN = 2: H at 0.2 and 0.4", font=font(30), fill=CTN)
        if step:
            caption_box(d, "Total 3 + 0 + 1 + 2 = 6 patients. Keep these four numbers: every metric below is made from them.", 915, 995, 32)
    return p

def p_metric(title, hl, formula_tex, plug_tex, result, words, dim=(), analogy=None):
    def p(d, im):
        matrix(d, 360, 330, 230, 140, vals={"TP": "3", "FN": "0", "FP": "1", "TN": "2"}, hl=hl, dim=dim, size=42)
        formula(im, (900, 260), formula_tex, 70, maxw=950)
        formula(im, (900, 460), plug_tex, 62, maxw=950)
        text_block(d, (900, 640), result, 38, GREEN, True, maxw=900)
        text_block(d, (140, 700), words, 34, INK, maxw=700)
        if analogy:
            box(d, (100, 880, W - 100, 990), analogy, fill=PALE_PU, outline=PURPLE, size=32)
    return p

SCENES += [
    S(custom(SIX, p_six(0)),
      "Now the lecture's worked example, slide eight: six patients, our running sick or healthy example. Each dot is a "
      'patient, placed at the score the model gave. The letter is the truth, which the model does not know: S for sick, H for '
      'healthy. From left to right the scores are zero point two, zero point four, zero point six, zero point seven, zero '
      'point eight and zero point nine. The healthy patients are at zero point two, zero point four and zero point seven. The '
      'sick ones are at zero point six, zero point eight and zero point nine.',
      chapter="Six patients and the metrics"),
    S(custom(SIX, p_six(1)),
      'Threshold zero point five. Everything to the right is called sick: four patients, with scores zero point six, zero '
      'point seven, zero point eight and zero point nine. The two on the left, at zero point two and zero point four, are '
      'called healthy.'),
    S(custom(SIX, p_six(2)),
      'Compare with the truth. Five patients are right, shown with a tick. One is wrong: the healthy patient at zero point '
      'seven was called sick, a false alarm. Now count in the matrix.'),
    S(custom(SIX, p_six_matrix(0)),
      "Sick and called sick: three patients, so T P is three. Sick but called healthy: nobody, so F N is zero. Healthy but called sick: one patient, the one at zero point seven, so F P is one. Healthy and called healthy: two patients, so T N is two."),
    S(custom(SIX, p_six_matrix(1)),
      'Three plus zero plus one plus two is six patients. Keep these four numbers: T P three, F N zero, F P one, T N two. '
      'Every metric on the next slides is built from them, and we compute each one on this example.'),
    S(custom("Metric 1: accuracy", p_metric("", ("TP", "TN"), r"\mathrm{Accuracy}=\frac{TP+TN}{TP+TN+FP+FN}", r"=\frac{3+2}{6}=\frac{5}{6}\approx 0.83", "Accuracy = 5/6 = 0.83",
                                           "Share of ALL patients that were classified correctly: the two correct cells over the total.")),
      'Metric one, accuracy: correct cells over everything. T P plus T N is three plus two, five, out of six patients. Five '
      'sixths, about zero point eight three. The football prophet again: the share of predictions that came true. It is the '
      'only metric we used before today.'),
    S(custom("Metric 2: recall, sensitivity, TPR", p_metric("", ("TP", "FN"), r"\mathrm{Recall}=\mathrm{TPR}=\mathrm{Sensitivity}=\frac{TP}{TP+FN}", r"=\frac{3}{3+0}=1", "Recall = 3/3 = 1 (100%)",
                                                       "Look at the top row only: all the ACTUALLY sick patients. What share did we find?",
                                                       dim=("FP", "TN"), analogy="Analogy: a fisherman's net. Recall asks: of all the fish in the lake, how many ended up in the net?")),
      'Metric two: the true positive rate, T P R, also called recall, also called sensitivity. Three names, one thing. Look '
      'only at the top row, the patients who are actually sick. What share did we find? T P divided by T P plus F N. Here '
      "three out of three: one, a hundred percent. Analogy: a fisherman's net. Of all the fish in the lake, how many did the "
      'net catch? We found every sick patient.'),
    S(custom("Metric 3: false positive rate", p_metric("", ("FP", "TN"), r"\mathrm{FPR}=\frac{FP}{FP+TN}", r"=\frac{1}{1+2}=\frac{1}{3}", "FPR = 1/3",
                                                        "Look at the bottom row only: all the ACTUALLY healthy patients. What share did we wrongly call sick?",
                                                        dim=("TP", "FN"), analogy="Analogy: of all the healthy people at the airport, the share that the metal detector wrongly beeps at.")),
      'Metric three, the false positive rate, F P R. Now the bottom row, the actually healthy patients. What share did we '
      'wrongly call sick? F P divided by F P plus T N: one out of three. Airport analogy: of all the innocent passengers, the '
      'share the detector wrongly beeps at.'),
    S(custom("Metric 4: specificity", p_metric("", ("TN", "FP"), r"\mathrm{Specificity}=\frac{TN}{TN+FP}\qquad \mathrm{FPR}=1-\mathrm{Specificity}", r"=\frac{2}{2+1}=\frac{2}{3}", "Specificity = 2/3, and 1 - 2/3 = 1/3 = FPR",
                                                         "The same bottom row, but we count the healthy patients we got RIGHT.",
                                                         dim=("TP", "FN"))),
      'Metric four, specificity. Same bottom row, but now we count the ones we got right: T N divided by T N plus F P. Two '
      'out of three. So specificity and the false positive rate add up to one: F P R is one minus specificity, here one third '
      'plus two thirds. Sensitivity is how good we are on the positives, specificity on the negatives.'),
    S(custom("Metric 5: precision", p_metric("", ("TP", "FP"), r"\mathrm{Precision}=\frac{TP}{TP+FP}", r"=\frac{3}{3+1}=\frac{3}{4}=0.75", "Precision = 3/4 = 0.75",
                                              "Look at the LEFT column: everyone the model CALLED sick. What share really is sick?",
                                              dim=("FN", "TN"), analogy="Analogy: the net again. Precision asks: of everything in the net, how much is fish and not old boots?")),
      'Metric five, precision. Now a column, not a row: the left column, everybody the model called sick. What share really '
      'is sick? T P divided by T P plus F P: three out of four, zero point seven five. In the net analogy: of everything in '
      'the net, how much is fish and how much is old boots? Recall asks about the actual sick. Precision asks about the '
      'predicted sick.'),
    S(custom("Metric 6: F1", p_metric("", ("TP",), r"F_1=\frac{2\cdot\mathrm{Precision}\cdot\mathrm{Recall}}{\mathrm{Precision}+\mathrm{Recall}}", r"=\frac{2\cdot 0.75\cdot 1}{0.75+1}=\frac{1.5}{1.75}=\frac{6}{7}\approx 0.857", "F1 = 6/7 = 0.857",
                                       "One number that combines precision and recall. It is their harmonic mean.",
                                       analogy="Harmonic mean punishes imbalance: precision 1 and recall 0.01 give a plain average of 0.505, but F1 = 0.02. Both must be high.")),
      'Metric six, the F one score. We want both precision and recall high, and F one combines them. It is their harmonic '
      'mean: two times precision times recall, divided by precision plus recall. Here, two times zero point seven five times '
      'one is one point five, divided by one point seven five: six sevenths, about zero point eight five seven. Why harmonic '
      'and not a simple average? It punishes imbalance. If precision is one but recall is only zero point zero one, the plain '
      'average is about zero point five, which sounds fine, but F one is only about zero point zero two. A model must be good '
      'at both.'),
    S(custom("The six patients: all metrics", lambda d, im: p_table_six(d, im)),
      'The whole table for the six patients. Accuracy five sixths. Recall, also called sensitivity or T P R, one. False '
      'positive rate one third. Specificity two thirds. Precision three quarters. F one six sevenths. Remember the pairs: '
      'recall is the top row, F P R and specificity are the bottom row, and precision is the odd one out, a column.',
      exam="Compute precision, recall, F1 from a confusion matrix: a listed exam skill (slide 49)"),
]

# ---------------- Chapter 5: Why accuracy is not enough ----------------
def metrics_panel(d, rows, n, x0=860, y0=290, bad=()):
    widths = [250, 230, 150, 400]
    table(d, x0, y0, widths, [], ["metric", "calc", "value", "reading"], rh=70, size=28)
    y = y0 + 70
    for i, r in enumerate(rows[:n]):
        x = x0
        for ci, (w, t) in enumerate(zip(widths, r)):
            isbad = i in bad
            d.rounded_rectangle([x, y, x + w - 6, y + 100], radius=12, fill=(PALE_RE if isbad else CARD), outline=(RED if isbad else EDGE), width=(4 if i == n - 1 else 2))
            col = CYAN if ci == 0 else (GREEN if (ci >= 2 and not isbad) else (RED if ci >= 2 else INK))
            center_text(d, x + w / 2 - 3, y + 48, t, 28 if ci != 2 else 32, col, ci in (0, 2), maxw=w - 16)
            x += w
        y += 106

ACC_ROWS = [["Accuracy", "99 / 100", "99%", "looks excellent"], ["Sensitivity", "99 / 99", "100%", "all positives found"],
            ["Specificity", "0 / 1", "0%", "no negative found"], ["Precision", "99 / 100", "99%", "its calls are right"]]
DET_ROWS = [["Accuracy", "9,802 / 10,000", "98%", "looks excellent"], ["Sensitivity", "1 / 100", "1%", "99 of 100 sick missed"],
            ["Specificity", "9,801 / 9,900", "99%", "looks excellent"], ["Precision", "1 / 100", "1%", "99% of alarms false"]]

def p_acc_fail(step):
    def p(d, im):
        matrix(d, 330, 360, 230, 150, vals={"TP": "99", "FN": "0", "FP": "1", "TN": "0"}, size=46)
        if step == 0:
            text_block(d, (860, 330), "Test set of 100 samples:\n99 positive, 1 negative.\nA lazy predictor says POSITIVE for everybody.", 38, INK, maxw=900)
            caption_box(d, "Everybody called positive: all 99 positives are found (TP = 99), and the one negative is a false alarm (FP = 1).", 700, 830, 34)
        else:
            metrics_panel(d, ACC_ROWS, step, bad=(2,))
        if step == 4:
            caption_box(d, "Moral: accuracy hides that the classifier is useless on the negative class. Sensitivity and specificity report the two classes separately.", 850, 980, 34)
    return p

def p_detect(step):
    def p(d, im):
        matrix(d, 330, 360, 250, 150, vals={"TP": "1", "FN": "99", "FP": "99", "TN": "9,801"}, size=44)
        if step == 0:
            text_block(d, (860, 320), "10,000 samples: 100 positive (1%), 9,900 negative.\nThe predictor guesses at random: it says positive for 1% and negative for 99%, whatever the sample.", 34, INK, maxw=960)
            text_block(d, (860, 520), "TP = 1% of the 100 positives = 1\nFN = 99% of 100 = 99\nFP = 1% of the 9,900 negatives = 99\nTN = 99% of 9,900 = 9,801", 34, CYAN, maxw=960)
            caption_box(d, "A coin-flip-like detector. Check: 1 + 99 + 99 + 9,801 = 10,000.", 800, 920, 34)
        else:
            metrics_panel(d, DET_ROWS, step, bad=(1, 3))
        if step == 4:
            caption_box(d, "Moral: accuracy and specificity look great, while the detector finds almost nothing. Use precision and recall for detection.", 850, 980, 34)
    return p

def box_row(d, x0, y0, cw, ch, r, color, label=None):
    d.rounded_rectangle([x0 - 6, y0 + r * ch - 2, x0 + 2 * cw + 6, y0 + (r + 1) * ch + 2], radius=18, outline=color, width=8)

def box_col(d, x0, y0, cw, ch, c, color):
    d.rounded_rectangle([x0 + c * cw - 2, y0 - 6, x0 + (c + 1) * cw + 2, y0 + 2 * ch + 6], radius=18, outline=color, width=8)

def p_pairs(step):
    def p(d, im):
        x0, y0, cw, ch = 260, 340, 250, 150
        if step == 0:
            matrix(d, x0, y0, cw, ch, size=48)
            box_row(d, x0, y0, cw, ch, 0, RED)
            box_row(d, x0, y0, cw, ch, 1, CYAN)
            text_block(d, (900, 330), "Sensitivity-specificity", 42, PURPLE, True, maxw=900)
            text_block(d, (900, 400), "Sensitivity (red row): found / all actual positives.\nSpecificity (blue row): found / all actual negatives.", 34, INK, maxw=900)
            text_block(d, (900, 560), "Symmetric between + and -: one rate for EACH class. Swap the names of the classes and you get the same two numbers, swapped.", 34, GREY, maxw=900)
            caption_box(d, "Natural when the two classes are about balanced, and both matter.", 820, 930, 34)
        else:
            matrix(d, x0, y0, cw, ch, size=48, dim=("TN",))
            box_row(d, x0, y0, cw, ch, 0, RED)
            box_col(d, x0, y0, cw, ch, 0, GREEN)
            text_block(d, (900, 330), "Precision-recall", 42, PURPLE, True, maxw=900)
            text_block(d, (900, 400), "Recall (red row): TP / (TP + FN).\nPrecision (green column): TP / (TP + FP).", 34, INK, maxw=900)
            text_block(d, (900, 560), "Cares only about detecting the positives. The true negatives (greyed out) never appear in either formula.", 34, GREY, maxw=900)
            caption_box(d, "Use it for DETECTION, when positives are rare: a needle in a haystack.", 820, 930, 34)
    return p

SCENES += [
    S(custom("Accuracy is not enough: a lazy predictor", p_acc_fail(0)),
      'Why accuracy alone is not enough: slide ten. A test set of a hundred samples, ninety nine positive and one negative. A '
      'lazy predictor says positive for everybody. All ninety nine positives are found, so T P is ninety nine. The single '
      'negative is called positive, so F P is one. The other cells are zero. Everyday version: a desert weather forecaster '
      'who says sunny every day is almost always right, and useless.',
      chapter="Why accuracy is not enough"),
    S(custom("Accuracy is not enough: a lazy predictor", p_acc_fail(1)),
      "Accuracy: ninety nine correct out of a hundred. Ninety nine percent. It looks excellent.",
      exam="Accuracy fails on imbalanced data (Moed A Q8b, Moed B Q10b)"),
    S(custom("Accuracy is not enough: a lazy predictor", p_acc_fail(2)),
      "Sensitivity: ninety nine out of ninety nine positives found. A hundred percent. Also great.",
      exam="Accuracy fails on imbalanced data (Moed A Q8b, Moed B Q10b)"),
    S(custom("Accuracy is not enough: a lazy predictor", p_acc_fail(3)),
      "Specificity: zero out of one. Zero percent! Not a single negative was found. And here is the metric that exposes the trivial predictor.",
      exam="Accuracy fails on imbalanced data (Moed A Q8b, Moed B Q10b)"),
    S(custom("Accuracy is not enough: a lazy predictor", p_acc_fail(4)),
      'Precision is ninety nine percent too. The moral: accuracy hides that the classifier is useless on the negative class. '
      'Sensitivity and specificity reported separately show each class, and the problem appears at once.',
      exam="Accuracy fails on imbalanced data (Moed A Q8b, Moed B Q10b)"),
    S(custom("Detection: a needle in a haystack", p_detect(0)),
      'Slide eleven shows the case that matters most: detection, finding rare positives. Ten thousand samples, of which one '
      'percent, a hundred, are positive. A predictor guesses at random: it says positive with probability one percent. It '
      'finds one percent of the hundred positives: T P is one, F N is ninety nine. It also flags one percent of the nine '
      'thousand nine hundred negatives: F P is ninety nine, T N is nine thousand eight hundred and one.',
      ),
    S(custom("Detection: a needle in a haystack", p_detect(1)),
      "Accuracy: the correct cells are one plus nine thousand eight hundred and one, which is nine thousand eight hundred and two, out of ten thousand. Ninety eight percent. Looks excellent."),
    S(custom("Detection: a needle in a haystack", p_detect(2)),
      "Sensitivity: one out of a hundred. One percent! This detector missed ninety nine of the hundred sick people."),
    S(custom("Detection: a needle in a haystack", p_detect(3)),
      "Specificity: nine thousand eight hundred and one out of nine thousand nine hundred. Ninety nine percent. Looks excellent again, because most samples are negative and nearly all of them are called negative."),
    S(custom("Detection: a needle in a haystack", p_detect(4)),
      'Precision: one out of a hundred alarms; ninety nine percent of the alarms are false. So accuracy and specificity look '
      'great while the detector finds almost nothing. Sensitivity and precision expose it: both are low.',
      exam="Rare positives: accuracy 98% but recall 1% (Moed A Q8b, Moed B Q10)"),
    S(custom("Two pairs of metrics", p_pairs(0)),
      'Slide twelve organises this: two natural pairs of metrics. First, sensitivity and specificity. Sensitivity is the red '
      'row, the share of actual positives found. Specificity is the blue row, the share of actual negatives found. It is '
      'symmetric: one rate per class. The lecturer said to use it when the data is relatively balanced.'),
    S(custom("Two pairs of metrics", p_pairs(1)),
      'Second pair: precision and recall. Recall is the red row. Precision is the green column: of everything called '
      'positive, how much is truly positive. Look at the greyed cell: the true negatives appear in neither formula. This pair '
      'cares only about detecting positives. The lecturer said: use it for detection, when positives are rare, a needle in a '
      'haystack.'),
]
SCENES += bullet_steps("Which metric when?", [
    ("Balanced classes, both matter: sensitivity and specificity (a rate for each class).",
     "So, which metric when? If the classes are balanced and both matter, use sensitivity and specificity: one rate for each class."),
    ("Rare positives, we want to FIND them: precision and recall (ignore the true negatives).",
     "If the positives are rare and we want to find them, use precision and recall. They ignore the huge number of true negatives."),
    ("One number for the pair precision-recall: F1. Always pair accuracy with a second look at both classes.",
     "If you need a single number for that pair, use F one. And whatever you do, never trust accuracy alone when one class is much bigger than the other."),
])
SCENES += pause_question(
    "On a test set, a model gets TP = 8, FN = 4, FP = 2, TN = 86. What are its recall and precision?",
    ["recall 0.67, precision 0.80", "recall 0.80, precision 0.67", "recall 0.98, precision 0.80", "recall 0.67, precision 0.98"], 0,
    "Recall = TP/(TP+FN) = 8/12 = 0.67. Precision = TP/(TP+FP) = 8/10 = 0.80. (Accuracy would be 94/100 = 94 percent, hiding the 4 missed sick people.)",
    "Pause and think. T P is eight, F N is four, F P is two and T N is eighty six. Compute the recall, and the precision.",
    'The answer is A. Recall is T P over T P plus F N: eight over twelve, zero point six seven. Precision is eight over '
    'ten, zero point eight. The accuracy would be ninety four percent, which looks great and hides that a third of the sick '
    'people were missed.')

# ---------------- Chapter 6: Exam workshop (part a) ----------------
EXQ8 = "2026 Moed A, Q8b (3 pts)"
EXQ10 = "2026 Moed B, Q10 (9 pts)"

def p_two_models(step):
    def p(d, im):
        # 10,000 patients, 100 sick. model P = always healthy; model Q = a real detector. Both 99% accuracy.
        center_text(d, 560, 215, "Model P: says 'healthy' to everybody", 36, ORANGE, True)
        center_text(d, 1360, 215, "Model Q: a real detector", 36, CYAN, True)
        matrix(d, 360, 330, 200, 130, vals={"TP": "0", "FN": "100", "FP": "0", "TN": "9,900"}, size=40)
        matrix(d, 1160, 330, 200, 130, vals={"TP": "90", "FN": "10", "FP": "90", "TN": "9,810"}, size=40)
        rows = [("Accuracy", "9,900/10,000 = 99%", "(90+9,810)/10,000 = 99%"),
                ("Recall", "0/100 = 0%", "90/100 = 90%"),
                ("Precision", "0/0, undefined", "90/180 = 50%"),
                ("F1", "0", "2(0.5)(0.9)/1.4 = 0.64")]
        for i, (m, a, b) in enumerate(rows[:step]):
            y = 620 + i * 70
            d.text((100, y), m, font=font(34, True), fill=CYAN)
            col = GREEN if i == 0 else RED
            d.text((400, y), a, font=font(32), fill=(GREEN if i == 0 else RED))
            d.text((1200, y), b, font=font(32), fill=GREEN)
        if step >= 4:
            caption_box(d, "Both models score 99% accuracy. Only recall, precision and F1 reveal that P is useless.", 910, 1000, 34)
    return p

def p_trivial(d, im):
    matrix(d, 360, 340, 250, 150, vals={"TP": "0", "FN": "100", "FP": "0", "TN": "9,900"}, size=46)
    text_block(d, (1000, 330), "10,000 people, 1% sick = 100 sick.", 38, INK, True, maxw=850)
    text_block(d, (1000, 410), "'Everybody is healthy' finds no sick person: TP = 0.", 36, INK, maxw=850)
    text_block(d, (1000, 520), "Accuracy = 9,900 / 10,000 = 99%.\nRecall = 0 / 100 = 0.\nF1 = 0.", 38, GREEN, True, maxw=850)
    caption_box(d, "Accuracy 99% = excellent on paper. Recall 0 = it never finds the disease.", 760, 880, 36)

SCENES += [
    S(slide_image(EXA, 12, "2026 Moed A, Question 8b: both models reach 99% accuracy, but the disease is very rare.", "Exam workshop: Moed A, Question 8b", crop=(0.08, 0.352, 0.92, 0.625), zoom_box=(120, 200, W - 120, 1010)),
      "Now the lecturer's exam questions. First, Moed A, question eight, part b, three points. A doctor trained two models to detect "
      'a disease. Both reached ninety nine percent accuracy on the test set, but the disease is very rare. Explain why '
      'accuracy is unreliable here, and give a more suitable metric. Part a, about support vector machines, was solved in '
      'video twelve.',
      chapter="Exam workshop: metrics", exam=EXQ8),
    S(custom("Moed A Q8b: the model answer, in numbers", p_trivial),
      'The reasoning in numbers. Ten thousand people are tested, and one percent, a hundred, are sick. A model that says '
      'healthy to everybody never finds a sick person: T P is zero. Its accuracy is nine thousand nine hundred over ten '
      'thousand: ninety nine percent. Excellent on paper. But its recall is zero out of a hundred, and its F one is zero. The '
      'disease is never detected.',
      exam=EXQ8),
    S(custom("Moed A Q8b: the same accuracy, very different models", p_two_models(5 if False else 0)),
      'The problem is deeper than one lazy model. Take two models with the same ninety nine percent accuracy. Model P says '
      'healthy to everybody. Model Q is a real detector: it finds ninety of the hundred sick people, with ninety false '
      'alarms. Compare them, metric by metric.'),
    S(custom("Moed A Q8b: the same accuracy, very different models", p_two_models(1)),
      "Accuracy: P gets nine thousand nine hundred right. Q gets ninety plus nine thousand eight hundred and ten, which is nine thousand nine hundred. Both ninety nine percent. Accuracy cannot tell them apart."),
    S(custom("Moed A Q8b: the same accuracy, very different models", p_two_models(2)),
      "Recall: P finds nobody, recall zero. Q finds ninety out of a hundred, recall ninety percent."),
    S(custom("Moed A Q8b: the same accuracy, very different models", p_two_models(3)),
      "Precision: for P, nobody is called sick, so it is zero divided by zero, undefined. For Q, ninety true alarms out of a hundred and eighty alarms: fifty percent."),
    S(custom("Moed A Q8b: the same accuracy, very different models", p_two_models(4)),
      'F one: zero for P, about zero point six four for Q. Now the models clearly differ. Accuracy is blind because the '
      'healthy majority dominates the count. Recall, precision and F one look only at the positive class.'),
    S(bullets_y("Moed A Q8b: what to write for full marks", [
        "Accuracy is unreliable on imbalanced data: a trivial model that always says 'healthy' gets 99% accuracy (if 99% are healthy) but never detects the disease.",
        "The majority class dominates the count of correct answers, so the rare class (the sick) hardly changes accuracy.",
        "Better metrics: recall (sensitivity), precision, or F1. They focus on the positive (sick) class.",
        "Also acceptable: sensitivity with specificity, or the PR curve / its area (later in this video)."],
        ),
      'What to write, following the official answer. One: with imbalanced data a trivial model that labels everyone healthy '
      'reaches very high accuracy, ninety nine percent if one percent are sick, yet is useless for detection. Two: the '
      'majority class dominates the count. Three: name a better metric. The official answer lists recall, which is '
      'sensitivity, precision, or F one. Sensitivity with specificity, or the precision recall curve, would also do. Three '
      'points: the reason, and a metric.',
      exam=EXQ8),
    S(slide_image(EXB, 12, "2026 Moed B, Question 10 (9 points): a model that detects a rare disease present in 1% of the population.", "Exam workshop: Moed B, Question 10", crop=(0.08, 0.455, 0.92, 0.865), zoom_box=(120, 190, W - 120, 1010)),
      'Now Moed B, question ten, nine points. A model detects a rare disease present in one percent of the population. Part '
      'a: the disease is fatal and highly contagious; which of precision and recall do we maximize at the expense of the '
      'other, and why? Part b: why does F one give a more reliable picture than accuracy? Part c is about lowering the '
      'threshold from zero point five to zero point one; we answer it later in this video, after the curves. Now parts a and '
      'b.',
      exam=EXQ10),
]

def p_10a(step):
    def p(d, im):
        box(d, (100, 190, W - 100, 290), "Fatal AND contagious: which do we maximise, precision or recall?", fill=PALE_PU, outline=PURPLE, size=40, color=PURPLE, bold=True)
        card(d, (100, 330, 940, 700), "Recall wins", fill=PALE_GR, outline=GREEN, tcolor=GREEN)
        text_block(d, (130, 395), "Recall = TP/(TP+FN).\nMaximising it means FN (missed sick people) goes down.\nA missed patient is released into society and infects others, and may die.", 34, INK, maxw=780)
        if step >= 1:
            card(d, (980, 330, W - 100, 700), "What we pay: precision", fill=PALE_OR, outline=ORANGE, tcolor=ORANGE)
            text_block(d, (1010, 395), "Precision = TP/(TP+FP).\nWe raise many false alarms: healthy people are tested or isolated for nothing.\nAnnoying, but not fatal.", 34, INK, maxw=830)
        if step >= 2:
            caption_box(d, "Answer: maximise RECALL (sensitivity), at the expense of precision. A false negative is far more costly than a false positive.", 760, 900, 34)
    return p

SCENES += [
    S(custom("Moed B Q10a: recall or precision?", p_10a(0)),
      'Part a. Think about the two kinds of mistakes. A false negative is a sick person called healthy. Recall, T P over T P '
      'plus F N, counts exactly those. A missed patient goes home, infects others, and may die. So we want recall as high as '
      'possible.',
      exam=EXQ10),
    S(custom("Moed B Q10a: recall or precision?", p_10a(1)),
      'What do we pay? Precision, which counts false positives. To catch everybody we accept many false alarms: healthy '
      'people tested or isolated for nothing. Annoying, but nobody dies of it.'),
    S(custom("Moed B Q10a: recall or precision?", p_10a(2)),
      'So: maximise recall, also called sensitivity, at the expense of precision, because a false negative is far more costly '
      'than a false positive. The official answer: we prefer a false alarm, to make sure we catch every sick person. Careful: '
      'for a harmless condition with an expensive treatment, the answer would flip. Always argue from which mistake costs '
      'more.',
      exam=EXQ10),
]

def p_10b(d, im):
    card(d, (100, 190, 940, 620), "Accuracy", fill=PALE_RE, outline=RED, tcolor=RED)
    text_block(d, (130, 255), "All-healthy model, 1% sick:\nTP = 0, FN = 1%, FP = 0, TN = 99%.\nAccuracy = 99%: looks perfect.", 36, INK, maxw=780)
    card(d, (980, 190, W - 100, 620), "F1 = 2PR / (P + R)", fill=PALE_GR, outline=GREEN, tcolor=GREEN)
    text_block(d, (1010, 255), "The same model:\nTP = 0, so recall = 0 and F1 = 0.\nThe harmonic mean is small unless BOTH precision and recall are high.", 36, INK, maxw=770)
    caption_box(d, "F1 ignores true negatives and forces the model to find the rare sick examples without too many false alarms.", 680, 810, 34)

SCENES += [
    S(custom("Moed B Q10b: why F1 beats accuracy", p_10b),
      'Part b. With ninety nine percent healthy people, the all healthy model has ninety nine percent accuracy but is '
      'useless: T P is zero, so recall is zero and F one is zero. F one is the harmonic mean of precision and recall, so it '
      'is small unless both are high. It never counts the true negatives, so the healthy majority cannot inflate it. It '
      'forces the model to find the sick minority without many mistakes. That is the official answer in a nutshell.',
      exam=EXQ10),
]


# ---------------- Chapter 6: ROC and PR curves ----------------
def p_thr_matrices(step):
    def p(d, im):
        legend_SH(d)
        score_line(d, x0=200, x1=1720, y=300, r=26) if False else None
        for i, t in enumerate((0.85, 0.5, 0.1)):
            if i >= step: break
            tp, fp, fn, tn = counts(t)
            x0 = 250 + i * 560
            center_text(d, x0 + 160, 300, f"threshold {t:g}", 38, GREEN, True)
            matrix(d, x0, 430, 160, 110, vals={"TP": str(tp), "FN": str(fn), "FP": str(fp), "TN": str(tn)}, size=38)
            center_text(d, x0 + 160, 710, f"recall = {tp}/3", 32, INK)
            center_text(d, x0 + 160, 760, f"false alarms: {fp} of 3 healthy", 30, GREY)
            center_text(d, x0 + 160, 810, ["only the surest are called sick", "the middle choice", "almost everybody is called sick"][i], 30, ORANGE)
        if step >= 3:
            caption_box(d, "Same model, same patients, three different confusion matrices. Every metric depends on the threshold.", 870, 970, 36)
    return p

def p_every(k):
    def p(d, im):
        t = THRS[k]
        score_line(d, x0=200, x1=1720, y=290, thr=t, called=True, extra_thr=THRS[:k], r=28)
        center_text(d, 200 + t * 1520, 190, f"threshold {t:g}", 32, GREEN, True) if False else None
        tp, fp, fn, tn = counts(t)
        matrix(d, 340, 560, 190, 100, vals={"TP": str(tp), "FN": str(fn), "FP": str(fp), "TN": str(tn)}, size=36)
        tpr, fpr = tp / 3, fp / 3
        fr = lambda a: {0: "0", 1: "1/3", 2: "2/3", 3: "1"}[a]
        d.text((200, 790), f"threshold {t:g}: call sick if score >= {t:g}", font=font(32, True), fill=GREEN)
        d.text((200, 840), f"TPR = {tp}/3 = {fr(tp)}", font=font(34, True), fill=CTP)
        d.text((200, 885), f"FPR = {fp}/3 = {fr(fp)}", font=font(34, True), fill=CFP)
        mv = ["start at the corner (0,0): nobody is called sick", "up: a sick patient crossed", "up: a sick patient crossed",
              "right: a healthy patient crossed", "up: a sick patient crossed", "right: a healthy patient crossed", "right: a healthy patient crossed"][k]
        d.text((200, 930), "move: " + mv, font=font(30), fill=ORANGE)
        mp = axes(d, (1230, 520, 1640, 880), "FPR (false positive rate)", "TPR (recall)", title="ROC curve")
        curve(d, mp, ROC_PTS[:k + 1], CYAN, 6, True, 11)
        a, b = mp(*ROC_PTS[k]); d.ellipse([a - 15, b - 15, a + 15, b + 15], fill=GREEN, outline=BG, width=3)
        center_text(d, a + ((-46 if k == 6 else 46) if k in (4, 5, 6) else 55), b + (30 if k in (4, 5, 6) else 0), f"{t:g}", 28, GREEN, True)
    return p

def p_roc_full(step):
    def p(d, im):
        mp = axes(d, (330, 290, 880, 770), "FPR (false positive rate)", "TPR (recall)", title="ROC curve of the six patients")
        curve(d, mp, ROC_PTS, CYAN, 7, True, 12)
        for (x, y), t in zip(ROC_PTS, THRS):
            a, b = mp(x, y)
            center_text(d, a + (0 if t in (0.5, 0.3, 0.1) else 52), b + (30 if t in (0.5, 0.3, 0.1) else 0), f"{t:g}", 26, GREEN, True)
        text_block(d, (1000, 330), "A staircase from (0,0) to (1,1).", 40, INK, True, maxw=800)
        text_block(d, (1000, 420), "Each sick patient crossed: one step UP by 1/3 (more sick people found).", 34, CTP, maxw=800)
        text_block(d, (1000, 540), "Each healthy patient crossed: one step RIGHT by 1/3 (one more false alarm).", 34, CFP, maxw=800)
        text_block(d, (1000, 660), "The curve is built from the ORDER of the scores, never from the threshold values themselves.", 34, GREY, maxw=800)
        if step:
            caption_box(d, "With thousands of samples and very many thresholds, the staircase has tiny steps and looks like a smooth curve.", 880, 980, 32)
    return p

PR_PTS = []
for _t in THRS[1:]:
    _tp, _fp, _fn, _tn = counts(_t)
    PR_PTS.append((_tp / 3, _tp / (_tp + _fp)))

def p_pr(step):
    def p(d, im):
        rows = [["0.95", "none called sick", "0", "0/0 undefined"], ["0.85", "S.9", "1/3", "1"], ["0.75", "S.9 S.8", "2/3", "1"],
                ["0.65", "+ H.7", "2/3", "2/3"], ["0.5", "+ S.6", "1", "3/4"], ["0.3", "+ H.4", "1", "3/5"], ["0.1", "+ H.2", "1", "1/2"]]
        table(d, 100, 250, [140, 280, 150, 210], rows, ["thr.", "newly called sick", "recall", "precision"], rh=78, size=28, colors=[GREEN, INK, CTP, PINK])
        mp = axes(d, (1130, 330, 1640, 740), "recall", "precision", thirds=False, title="PR curve of the six patients")
        curve(d, mp, PR_PTS, PINK, 6, True, 11)
        for (x, y), t in zip(PR_PTS, THRS[1:]):
            a, b = mp(x, y)
            off = {0.85: (0, -28), 0.75: (0, -28), 0.65: (-50, 0), 0.5: (50, -4), 0.3: (50, 0), 0.1: (50, 12)}[t]
            center_text(d, a + off[0], b + off[1], f"{t:g}", 26, GREEN, True)
        if step:
            caption_box(d, "Recall only goes up as the threshold falls. Precision goes up and down: each healthy patient we add lowers it.", 880, 990, 32)
    return p

def roc_better(x, k=4.0): return 1 - (1 - x) ** k
def pr_curve_gen(r, top=1.0, base=0.3, k=3.0): return base + (top - base) * (1 - r ** k)

def p_read(step):
    def p(d, im):
        xs = [i / 50 for i in range(51)]
        m1 = axes(d, (200, 330, 800, 830), "FPR", "TPR", thirds=False, title="ROC curve", grid=False)
        m2 = axes(d, (1130, 330, 1730, 830), "recall", "precision", thirds=False, title="PR curve", grid=False)
        # random baselines
        d.line([m1(0, 0), m1(1, 1)], fill=RED, width=4)
        a, b = m2(0, 0.3), m2(1, 0.3)
        dashed(d, a, b, RED, 4)
        center_text(d, 560, 800, "random (a coin)", 26, RED, True) if False else None
        d.text((470, 715), "random: the diagonal", font=font(26, True), fill=RED)
        d.text((1150, 722), "random: the fraction of positives (30%)", font=font(26, True), fill=RED)
        # perfect points
        a, b = m1(0, 1); d.ellipse([a - 14, b - 14, a + 14, b + 14], fill=GREEN)
        d.text((a + 22, b - 14), "perfect", font=font(28, True), fill=GREEN)
        a, b = m2(1, 1); d.ellipse([a - 14, b - 14, a + 14, b + 14], fill=GREEN)
        d.text((a - 150, b - 12), "perfect", font=font(28, True), fill=GREEN)
        if step >= 1:
            d.line([m1(x, roc_better(x, 5)) for x in xs], fill=CYAN, width=6)
            d.line([m2(x, pr_curve_gen(x, 1.0, 0.3, 4)) for x in xs], fill=CYAN, width=6)
            d.text((300, 390), "better", font=font(30, True), fill=CYAN)
            d.text((1250, 428), "better", font=font(30, True), fill=CYAN)
        if step >= 2:
            d.line([m1(x, roc_better(x, 1.9)) for x in xs], fill=ORANGE, width=6)
            d.line([m2(x, pr_curve_gen(x, 0.75, 0.3, 1.4)) for x in xs], fill=ORANGE, width=6)
            d.text((560, 500), "worse", font=font(30, True), fill=ORANGE)
            d.text((1260, 560), "worse", font=font(30, True), fill=ORANGE)
        if step == 3:
            caption_box(d, "ROC: better = up and LEFT, ideal corner (0,1). PR: better = up and RIGHT, ideal corner (1,1).", 880, 980, 34)
    return p

def p_tradeoff(step):
    def p(d, im):
        xs = [i / 50 for i in range(51)]
        mp = axes(d, (250, 320, 850, 840), "FPR = 1 - specificity", "TPR = recall = sensitivity", thirds=False, title="ROC curve", grid=False)
        d.line([mp(x, roc_better(x, 3.2)) for x in xs], fill=CYAN, width=6)
        p1 = (0.2, roc_better(0.2, 3.2)); p2 = (0.6, roc_better(0.6, 3.2))
        P1, P2 = mp(0.2, 0.5), mp(0.6, 0.95)
        d.ellipse([P1[0] - 13, P1[1] - 13, P1[0] + 13, P1[1] + 13], fill=GREEN)
        d.text((P1[0] + 20, P1[1] + 10), "high threshold", font=font(28, True), fill=GREEN)
        if step >= 1:
            d.ellipse([P2[0] - 13, P2[1] - 13, P2[0] + 13, P2[1] + 13], fill=ORANGE)
            d.text((P2[0] - 270, P2[1] - 4), "low threshold", font=font(28, True), fill=ORANGE)
            arrow(d, (P1[0] + 14, P1[1] - 10), (P2[0] - 14, P2[1] + 14), color=PINK, width=5)
        text_block(d, (980, 330), "High threshold (hard to be called sick):", 36, GREEN, True, maxw=800)
        text_block(d, (980, 380), "FPR 0.2, so specificity 0.8. Recall (TPR) only 0.5.", 34, INK, maxw=800)
        if step >= 1:
            text_block(d, (980, 520), "Low threshold (easy to be called sick):", 36, ORANGE, True, maxw=800)
            text_block(d, (980, 570), "FPR 0.6, so specificity only 0.4. Recall rises to 0.95.", 34, INK, maxw=800)
            caption_box(d, "Lowering the threshold: recall goes UP, specificity goes DOWN. That is the price of the trade-off: to find more, accept more false alarms.", 860, 990, 32)
    return p

SCENES += [
    S(custom("The confusion matrix depends on the threshold", p_thr_matrices(1)),
      'Slide thirteen starts with a problem: everything so far depended on a threshold that WE chose. Same six patients. With '
      'a high threshold, zero point eight five, only the patient at zero point nine is called sick: one sick patient found, '
      'one out of three, no false alarms.',
      chapter="ROC and PR curves"),
    S(custom("The confusion matrix depends on the threshold", p_thr_matrices(2)),
      "With threshold zero point five, the one we used: all three sick patients are found, but one healthy patient raises a false alarm."),
    S(custom("The confusion matrix depends on the threshold", p_thr_matrices(3)),
      'With a very low threshold, zero point one, everybody is called sick: all three sick patients are found, but all three '
      'healthy ones are false alarms. Same model, same patients, three different matrices, so three different values of every '
      'metric.'),
    S(bullets_y("Curves: all thresholds at once", [
        "Idea: do not pick one threshold. Slide the threshold from high to low, compute a point at each position, and draw the curve.",
        "ROC curve (receiver operating characteristic): one point per threshold at (1 - specificity, sensitivity) = (FPR, TPR).",
        "PR curve (precision-recall): one point per threshold at (recall, precision).",
        "Both curves describe the MODEL; each point on a curve is one choice of the threshold."],
        ),
      'The solution is a curve that describes the model for all thresholds at once. We slide the threshold from high to low, '
      'and compute a point at each position. The R O C curve, receiver operating characteristic, plots one point per '
      'threshold: horizontally one minus specificity, the false positive rate; vertically sensitivity, the true positive '
      'rate. The P R curve plots recall horizontally and precision vertically. Each point is one choice of the threshold.',
      exam="ROC: TPR vs FPR over thresholds (2018 Moed A Q1, 2019 Moed A Q2)"),
    S(custom("Worked example: every threshold (1/7)", p_every(0)),
      'Slide fourteen, the worked example, same six patients. A patient is called sick if the score is at least the '
      'threshold, and we place one point per threshold. First, zero point nine five: higher than every score, so nobody is '
      'called sick. T P is zero, F P is zero, both rates zero. We start at the corner, zero zero.'),
    S(custom("Worked example: every threshold (2/7)", p_every(1)),
      'Threshold zero point eight five. The patient at zero point nine is called sick, and really is sick. T P is one, T P R '
      'is one third, F P is zero. Straight up, to zero, one third.'),
    S(custom("Worked example: every threshold (3/7)", p_every(2)),
      'Threshold zero point seven five. The patient at zero point eight is also sick and called sick. T P is two, T P R is '
      'two thirds, F P R still zero. Up again, to zero, two thirds.'),
    S(custom("Worked example: every threshold (4/7)", p_every(3)),
      'Threshold zero point six five. The patient at zero point seven is called sick, but is healthy: a false alarm. F P is '
      'one, so F P R is one third; T P R stays two thirds. Right, to one third, two thirds.'),
    S(custom("Worked example: every threshold (5/7)", p_every(4)),
      'Threshold zero point five, the one we used before. The patient at zero point six is sick: T P is three, T P R is one, '
      'F P R still one third. Up, to one third, one. This is our earlier example: three, zero, one, two.'),
    S(custom("Worked example: every threshold (6/7)", p_every(5)),
      "Threshold zero point three. The healthy patient at zero point four is now called sick. F P is two, so F P R is two thirds, and T P R stays one. Right, to two thirds, one."),
    S(custom("Worked example: every threshold (7/7)", p_every(6)),
      'Threshold zero point one. The last healthy patient, at zero point two, is called sick. F P is three, F P R is one, T P '
      'R is one. We arrive at the opposite corner, one, one: everybody is called sick.'),
    S(custom("The ROC staircase", p_roc_full(0)),
      'The whole curve: a staircase from zero zero to one one. Each time the threshold crosses a sick patient, the curve '
      'steps up by one third; each time it crosses a healthy patient, it steps right by one third. So the shape depends only '
      'on the order of the scores, not their exact values.'),
    S(custom("The ROC staircase", p_roc_full(1)),
      'With thousands of samples and dense thresholds, the steps become tiny and the staircase looks smooth. Here is the '
      "lecture's own figure for the same example."),
    S(slide_image(L6, 14, "The lecture's figure: the scores with the thresholds, and the ROC staircase.", "The lecture's worked example: every threshold"),
      'On the left, the six patients with the thresholds as red ticks, and the green tick at zero point five. Below, the '
      'staircase. It matches what we built.'),
    S(custom("The same six patients: the PR curve", p_pr(0)),
      'The lecture only drew the ROC curve, so let us also compute the P R points for the same data. At zero point nine five '
      'nobody is called positive, so precision is zero over zero: undefined, and we skip it. At zero point eight five: recall '
      'one third, precision one out of one. At zero point seven five: recall two thirds, precision two out of two, so one.'),
    S(custom("The same six patients: the PR curve", p_pr(1)),
      'At zero point six five the healthy patient joins: recall stays two thirds, precision falls to two out of three. At '
      'zero point five: recall one, precision three out of four. At zero point three: three out of five. At zero point one '
      'everybody is called sick: three out of six, one half. Recall never goes down as the threshold falls, but precision '
      "zigzags. That is why the lecturer's question says generally."),
    S(custom("Reading ROC and PR curves", p_read(0)),
      'Slide fifteen: reading the curves. On the left, the R O C plot: false positive rate across, true positive rate up. The '
      'perfect model sits at the top left: zero false alarms, all positives found. The red diagonal is a random model, a coin '
      'flip: if a coin says positive with probability p, then T P R and F P R both equal p. On the right, the P R plot. The '
      'perfect model sits at the top right, recall one and precision one. The random model is a horizontal line at the '
      'fraction of positives, here thirty percent, because with random answers precision stays the same at every threshold.',
      chapter=None),
    S(custom("Reading ROC and PR curves", p_read(1)),
      'A better model has a curve closer to the perfect corner. On R O C the blue curve bulges towards the top left. On P R '
      'it stays high and only falls at the end, to the random level at recall one.'),
    S(custom("Reading ROC and PR curves", p_read(2)),
      "A worse model, in orange, is lower: on the ROC plot closer to the diagonal, on the PR plot closer to the random line."),
    S(custom("Reading ROC and PR curves", p_read(3)),
      'Remember the directions. For R O C, better means up and left. For P R, better means up and right. A curve that '
      'dominates another along its entire length is better, whatever threshold you choose. If two curves cross, neither is '
      'better everywhere: choose by the region you care about.',
      exam="Reading ROC and PR curves, dominance and crossing (2018 Moed A Q1, 2024 Moed B Q7)"),
    S(custom("Moving along the curve: the trade-off", p_tradeoff(0)),
      'What does moving along the curve mean? An example from the lecturer. At a high threshold: false positive rate zero '
      'point two, so specificity zero point eight, and recall only zero point five. We find half of the sick patients, but '
      'rarely raise false alarms.'),
    S(custom("Moving along the curve: the trade-off", p_tradeoff(1)),
      'Now lower the threshold, to the other point. Recall rises to zero point nine five, but the false positive rate rises '
      'to zero point six, so specificity falls from zero point eight to zero point four. That is the trade-off: to raise '
      "recall you usually move right and absorb more false alarms. Important for the exam: The lecturer's Moed B question ten asks "
      'exactly what lowering the threshold does to precision and recall.',
      exam="Lowering the threshold: recall up, precision down (Moed B Q10c)"),
]

# ---------------- AUC ----------------
def p_auc(step):
    def p(d, im):
        xs = [i / 50 for i in range(51)]
        if step == 0:
            mp = axes(d, (330, 300, 900, 850), "FPR", "TPR", thirds=False, title="Area under the ROC curve", grid=False)
            pts = [mp(x, roc_better(x, 3.2)) for x in xs]
            d.polygon(pts + [mp(1, 0), mp(0, 0)], fill=PALE_GR)
            d.line(pts, fill=GREEN, width=6)
            d.line([mp(0, 0), mp(1, 1)], fill=INK, width=3)
            center_text(d, *mp(0.62, 0.38), "AUC", 54, GREEN, True)
            text_block(d, (1050, 330), "AUC = the area under the curve.", 42, INK, True, maxw=750)
            text_block(d, (1050, 420), "A one-number summary of the whole curve, for ROC (or for PR).", 34, GREY, maxw=750)
            text_block(d, (1050, 540), "Random model (the diagonal): AUC = 0.5.\nPerfect model: AUC = 1.\nIf one curve dominates another everywhere, it has the larger AUC.", 34, INK, maxw=750)
        else:
            mp = axes(d, (330, 300, 880, 850), "FPR", "TPR", title="Six patients: 8 of 9 squares", grid=True)
            for i in range(3):
                for j in range(3):
                    ok = not (i == 0 and j == 2)
                    a0, b0 = mp(i / 3, (j + 1) / 3); a1, b1 = mp((i + 1) / 3, j / 3)
                    d.rectangle([a0 + 2, b0 + 2, a1 - 2, b1 - 2], fill=(PALE_TE if ok else PANEL), outline=(CYAN if ok else RED), width=3)
            curve(d, mp, ROC_PTS, CYAN, 7, True, 11)
            text_block(d, (1030, 330), "Three columns, three rows: 9 squares, each of area 1/9.", 36, INK, maxw=800)
            text_block(d, (1030, 450), "8 squares lie under the staircase. The one empty square is above the 2/3 step, between FPR 0 and 1/3.", 36, GREEN, maxw=800)
            text_block(d, (1030, 640), "AUC = 8/9 = 0.89: almost an ideal model.", 40, GREEN, True, maxw=800)
    return p

def p_pairs_auc(d, im):
    sick = [("0.6", 0.6), ("0.8", 0.8), ("0.9", 0.9)]
    hl = [("0.2", 0.2), ("0.4", 0.4), ("0.7", 0.7)]
    x0, y0, cw, ch = 560, 430, 220, 110
    center_text(d, x0 + 1.5 * cw, y0 - 90, "healthy patient's score", 32, NEG, True)
    d.text((140, y0 + ch * 1.5 - 70), "sick\npatient's\nscore", font=font(32, True), fill=POS)
    for j, (lab, _) in enumerate(hl):
        center_text(d, x0 + j * cw + cw / 2, y0 - 30, lab, 32, NEG, True)
    for i, (lab, sv) in enumerate(sick):
        center_text(d, x0 - 40, y0 + i * ch + ch / 2, lab, 32, POS, True)
        for j, (lab2, hv) in enumerate(hl):
            ok = sv > hv
            d.rounded_rectangle([x0 + j * cw + 4, y0 + i * ch + 4, x0 + (j + 1) * cw - 4, y0 + (i + 1) * ch - 4], radius=14, fill=(PALE_GR if ok else PALE_RE), outline=(GREEN if ok else RED), width=3)
            center_text(d, x0 + j * cw + cw / 2, y0 + i * ch + ch / 2, "sick higher" if ok else "WRONG order", 26, GREEN if ok else RED, True)
    text_block(d, (1330, 400), "9 pairs (one sick, one healthy).", 36, INK, True, maxw=520)
    text_block(d, (1330, 500), "8 are in the right order. Only 0.6 (sick) vs 0.7 (healthy) is wrong.", 34, GREEN, maxw=520)
    text_block(d, (1330, 680), "AUC = 8/9 = the chance that a random sick patient scores higher than a random healthy one.", 34, ORANGE, maxw=520)

SCENES += [
    S(custom("AUC: area under the curve", p_auc(0)),
      'Slide sixteen: the area under the curve, A U C. A curve that dominates another is better, but curves often cross, and '
      'we want one number per model. The A U C is the area under the R O C curve, or under the P R curve. A random model, the '
      'diagonal, has area zero point five. A perfect model has area one. Better means larger.',
      chapter="AUC and other metrics"),
    S(custom("AUC: area under the curve", p_auc(1)),
      'For the six patients, the staircase sits on a three by three grid. Eight of the nine squares are under the staircase. '
      'The missing square is above the two thirds step, between false positive rate zero and one third. So the area is eight '
      'ninths.'),
]
SCENES += derivation_steps("AUC of the six patients: the area as rectangles", [
    (r"\mathrm{AUC}=\mathrm{width}\times\mathrm{height}\;+\;\mathrm{width}\times\mathrm{height}", "Cut the area under the staircase into two rectangles.",
     "Let us compute the area exactly. Cut the area under the staircase into two rectangles, and add them up: width times height, plus width times height."),
    (r"\mathrm{AUC}=\frac{1}{3}\cdot\frac{2}{3}+\frac{2}{3}\cdot 1", "Left rectangle: FPR from 0 to 1/3, height 2/3. Right rectangle: FPR from 1/3 to 1, height 1.",
     "The left rectangle spans false positive rate from zero to one third, and its height is two thirds. The right rectangle spans from one third to one, so its width is two thirds, and its height is one."),
    (r"\mathrm{AUC}=\frac{2}{9}+\frac{6}{9}=\frac{8}{9}\approx 0.89", "Add the fractions: 2/9 + 6/9 = 8/9.",
     "One third times two thirds is two ninths. Two thirds times one is six ninths. Together, eight ninths, about zero point eight nine. Matching the count of eight squares out of nine."),
], legend=[(r"\frac{1}{3}\cdot\frac{2}{3}", "left rectangle"), (r"\frac{2}{3}\cdot 1", "right rectangle")], size=54)
SCENES += [
    S(custom("AUC as a probability: counting pairs", p_pairs_auc),
      'A second way to understand it. Take every pair of one sick and one healthy patient: three times three, nine pairs. For '
      'each pair, did the model give the sick patient the higher score? Eight of the nine pairs are in the right order. Only '
      'one is wrong: the sick patient at zero point six scores below the healthy patient at zero point seven. So the A U C is '
      'eight ninths: the probability that a random sick patient scores higher than a random healthy one. A warning from the '
      'lecture notes: the slide shows an A U C example only for R O C, not P R, but the idea of area applies to both.',
      exam="AUC says nothing about the error at ONE threshold (2018 Moed A Q1)"),
]

# ---------------- Other detection metrics ----------------
def p_other(step):
    def p(d, im):
        xs = [i / 50 for i in range(51)]
        m1 = axes(d, (200, 330, 800, 830), "FPR", "TPR (recall)", thirds=False, title="ROC curve", grid=False)
        m2 = axes(d, (1130, 330, 1730, 830), "recall", "precision", thirds=False, title="PR curve", grid=False)
        d.line([m1(x, roc_better(x, 5)) for x in xs], fill=CYAN, width=6)
        d.line([m2(x, pr_curve_gen(x, 1.0, 0.3, 4)) for x in xs], fill=CYAN, width=6)
        if step >= 0:
            fx = 0.15
            a, b = m1(fx, 0), m1(fx, roc_better(fx, 5)); dashed(d, a, b, ORANGE, 4)
            c = m1(0, roc_better(fx, 5)); dashed(d, b, c, ORANGE, 4)
            d.ellipse([b[0] - 12, b[1] - 12, b[0] + 12, b[1] + 12], fill=ORANGE)
            d.text((m1(fx, 0.0)[0] + 12, 700), "fixed FPR (e.g. 1%, not to scale)", font=font(26, True), fill=ORANGE)
            d.text((m1(0.2, 0.55)[0] + 20, m1(0.2, 0.55)[1] + 50), "read the recall here", font=font(26, True), fill=GREEN)
        if step >= 1:
            rx = 0.85
            a, b = m2(rx, 0), m2(rx, pr_curve_gen(rx, 1.0, 0.3, 4)); dashed(d, a, b, ORANGE, 4)
            c = m2(0, pr_curve_gen(rx, 1.0, 0.3, 4)); dashed(d, b, c, ORANGE, 4)
            d.ellipse([b[0] - 12, b[1] - 12, b[0] + 12, b[1] + 12], fill=ORANGE)
            d.text((m2(rx, 0)[0] - 280, 700), "fixed recall (e.g. 99%)", font=font(26, True), fill=ORANGE)
            d.text((m2(0.1, 0.0)[0] + 10, m2(0.0, pr_curve_gen(0.85, 1.0, 0.3, 4))[1] - 44), "read the precision here", font=font(26, True), fill=GREEN)
    return p

SCENES += [
    S(custom("Other detection metrics: recall at fixed FPR", p_other(0)),
      'Slide seventeen: sometimes we need only one number at one operating point. First, recall at one percent false positive '
      'rate. The story: you cannot afford more than one percent false alarms, for example because each one costs a human an '
      'hour to check. Find the threshold where the false positive rate is one percent, and read the recall there. Higher is '
      'better.'),
    S(custom("Other detection metrics: precision at fixed recall", p_other(1)),
      'Second, precision at ninety nine percent recall. The story: you must catch at least ninety nine percent of the '
      'positives, as in fraud detection. Find the threshold where recall is ninety nine percent, and read the precision '
      'there. Typical detection tasks: the security camera watching for an intruder, and fraud on cheques. Both are rare '
      'events, so precision and recall are the right language.'),
]
SCENES += pause_question(
    "A model's ROC curve is exactly the diagonal from (0,0) to (1,1). What is the model like, and what is its AUC?",
    ["Perfect, AUC 1", "A random coin flip (score tells nothing), AUC 0.5", "Always wrong, AUC 0", "Cannot tell without the threshold"], 1,
    "On the diagonal TPR = FPR at every threshold: the model calls positives and negatives sick equally often, so its score carries no information. Area under the diagonal = 1/2.",
    "Pause and think. If the R O C curve is exactly the diagonal, what does the model do, and what is its area under the curve?",
    'The answer is B. On the diagonal the true positive rate equals the false positive rate at every threshold: sick '
    'patients are called sick just as often as healthy ones. The score tells nothing. It is a coin flip, and the area is '
    'one half.')

# ---------------- Exam workshop (part b) ----------------
EXQ10C = "2026 Moed B, Q10c (3 pts)"

def p_q10c(step):
    def p(d, im):
        legend_SH(d)
        if step == 0:
            for i, t in enumerate((0.5, 0.1)):
                tp, fp, fn, tn = counts(t)
                x0 = 330 + i * 800
                center_text(d, x0 + 250, 290, f"threshold {t:g}", 40, GREEN, True)
                matrix(d, x0, 410, 250, 140, vals={"TP": str(tp), "FN": str(fn), "FP": str(fp), "TN": str(tn)}, size=46)
                prec = {0.5: "precision = 3/4 = 0.75", 0.1: "precision = 3/6 = 0.5"}[t]
                center_text(d, x0 + 250, 730, f"recall = {tp}/3 = 1", 36, CTP, True)
                center_text(d, x0 + 250, 790, prec, 36, PINK, True)
            arrow(d, (740, 300), (1180, 300), color=ORANGE, width=6)
            center_text(d, 960, 262, "lower the threshold", 30, ORANGE, True)
            caption_box(d, "Lower threshold: more patients called sick. Recall stays 1 (it cannot fall), precision falls from 0.75 to 0.5.", 860, 970, 34)
        else:
            rows = [["0.85", "1/3", "1"], ["0.75", "2/3", "1"], ["0.65", "2/3", "2/3"], ["0.5", "1", "3/4"], ["0.3", "1", "3/5"], ["0.1", "1", "1/2"]]
            table(d, 330, 250, [260, 360, 360], rows, ["threshold (falling)", "recall", "precision"], rh=84, size=36, colors=[GREEN, CTP, PINK])
            text_block(d, (1420, 270), "Recall: only goes UP (or stays).", 34, CTP, True, maxw=440)
            text_block(d, (1420, 400), "Precision: generally goes DOWN, but not always: from 0.65 to 0.5 it rose from 2/3 to 3/4.", 34, PINK, True, maxw=440)
            text_block(d, (1420, 600), "That is why the exam says 'generally'.", 34, GREY, maxw=440)
    return p

SCENES += [
    S(custom("Moed B Q10c: lowering the threshold", p_q10c(0)),
      'Now part c of Moed B question ten. The model outputs the probability of disease, y hat. The default threshold is zero '
      'point five. If we lower it to zero point one, how does this generally affect precision and recall? Justify. On our six '
      'patients: at zero point five, T P three, F P one, precision three quarters, recall one. At zero point one everybody is '
      'called sick: T P is still three, F P is now three, so precision falls to three out of six, one half. Recall stays one.',
      chapter="Exam workshop: curves", exam=EXQ10C),
    S(custom("Moed B Q10c: lowering the threshold", p_q10c(1)),
      'All the thresholds of the worked example, as the threshold falls. Recall only goes up, or stays the same. Precision '
      'generally goes down, but not always: from zero point six five to zero point five it rose from two thirds to three '
      'quarters. That is why the exam says generally.',
      exam=EXQ10C),
    S(bullets_y("Moed B Q10c: what to write for full marks", [
        "Lowering the threshold from 0.5 to 0.1 makes the rule for 'sick' more lenient: more samples are classified positive.",
        "Recall goes UP (or stays the same): more real sick cases are found (TP up), fewer are missed (FN down).",
        "Precision goes DOWN (or stays the same): many more healthy people are classified sick (FP up a lot).",
        "We move along the ROC / PR curve: to the right on ROC (more false alarms), and up in recall."],
        ),
      'What to write. One: a lower threshold is more lenient, so more samples are called positive. Two: recall goes up or '
      'stays the same, because T P goes up and F N goes down. Three: precision goes down or stays the same, because many more '
      'healthy people are called sick, so F P rises a lot. You can add that this is a move along the R O C or P R curve. The '
      'official answer says exactly this: three points for the direction of each metric and the justification.',
      exam=EXQ10C),
]

# ---- older exams
def p_2018(step):
    def p(d, im):
        opts = [("A", "A model whose ROC curve passes through (0,1) can be always correct on positive examples with the right threshold.", "TRUE: (0,1) means TPR = 1 at FPR = 0.", GREEN),
                ("B", "If model A's curve is always above model B's, then A has a lower 0-1 loss for any threshold.", "Doubtful: thresholds of A and B are not comparable; dominance only says every point of B is matched or beaten by some point of A.", ORANGE),
                ("C", "If the AREA under A's curve is larger than B's, then A has a lower 0-1 loss for any threshold.", "FALSE: AUC is an average over all thresholds. Curves can cross, and 0-1 loss also depends on the class prior.", RED),
                ("D", "The diagonal ROC curve (y = x) is a random coin flip (Bernoulli) when we change the coin bias.", "TRUE: a coin with P(positive) = p gives TPR = FPR = p.", GREEN)]
        for i, (l, t, v, c) in enumerate(opts):
            y = 200 + i * 165
            box(d, (100, y, 1000, y + 145), "", fill=CARD, outline=(c if step >= 1 else EDGE), width=(5 if step >= 1 else 2))
            d.text((125, y + 12), l + ")", font=font(36, True), fill=CYAN)
            text_block(d, (190, y + 14), t, 28, INK, maxw=780, spacing=1.2)
            if step >= 1:
                text_block(d, (1040, y + 14), v, 28, c, True, maxw=800, spacing=1.2)
        if step >= 2:
            caption_box(d, "Answer C: a larger AUC says nothing about the error at one particular threshold. (Our solution: no official answer exists.)", 880, 990, 34)
    return p

SCENES += [
    S(custom("2018 Moed A Q1: which is FALSE?", p_2018(0)),
      'Now two older exam questions on curves. First, 2018 Moed A, question one: which statement about the R O C curve is '
      'false? A: a curve through the point zero one can be always correct on positives. B: if curve A is always above curve '
      'B, then A has a lower zero one loss for any threshold. C: the same, but for a larger area under the curve. D: the '
      'diagonal is a random coin flip.',
      exam="ROC and AUC statements (2018 Moed A Q1, no official answer)"),
    S(custom("2018 Moed A Q1: which is FALSE?", p_2018(1)),
      'Check them. A is true: the point zero one means a true positive rate of one with no false alarms. D is true: a coin '
      'saying positive with probability p gives T P R and F P R both equal to p, so you slide along the diagonal. C is false: '
      'the area is an average over all thresholds. Curves can cross, and the zero one loss also depends on the class '
      'proportions, so a larger area says nothing about a given threshold. B is doubtful for similar reasons: the thresholds '
      'of two models are not comparable.',
      exam="ROC and AUC statements (2018 Moed A Q1, no official answer)"),
    S(custom("2018 Moed A Q1: which is FALSE?", p_2018(2)),
      'So the answer is C. Important: this exam has no official solution; this is our own reasoning. Remember: curves and '
      'areas describe a model across all thresholds, not the error at one threshold.',
      exam="ROC and AUC statements (2018 Moed A Q1, no official answer)"),
]
SCENES += derivation_steps("2019 Moed A, Question 2: the engine alarm", [
    (r"\mathrm{TPR}(\mathrm{FPR})=1-(1-\mathrm{FPR})^{2},\quad \mathrm{FPR}=0.2", "Given: the ROC curve formula, tuned so that P(alarm | engine fine) = 0.2.",
     'Now 2019 Moed A, question two, ROC arithmetic. An engine alarm has the ROC curve T P R equals one minus, one minus F P '
     'R, squared. It is tuned so that the alarm rings for a healthy engine with probability zero point two: F P R is zero '
     'point two. Of a thousand flights, three hundred had an engine problem and seven hundred had none. What is the expected '
     'number of mistakes?'),
    (r"\mathrm{TPR}=1-(1-0.2)^{2}=1-0.64=0.36", "Plug FPR = 0.2 into the curve.",
     "Step one: plug the false positive rate into the curve. One minus zero point eight squared. Zero point eight squared is zero point six four, so the true positive rate is zero point three six."),
    (r"\mathrm{misses}=300\cdot(1-0.36)=192", "Misses = sick flights that did not raise the alarm.",
     "Step two: the misses, which are false negatives. Of the three hundred flights with a problem, a share of zero point six four are not detected. Three hundred times zero point six four is one hundred and ninety two."),
    (r"\mathrm{false\ alarms}=700\cdot 0.2=140", "False alarms = fine flights that raised the alarm.",
     "Step three: the false alarms. Of the seven hundred fine flights, a share of zero point two ring the alarm: seven hundred times zero point two is one hundred and forty."),
    (r"\mathrm{mistakes}=192+140=332", "Answer (a) 332.",
     'Total mistakes: one hundred and ninety two plus one hundred and forty, three hundred and thirty two. Answer a. The '
     'method: from a point on the R O C curve, rebuild the confusion matrix using the class sizes, then count the mistakes. '
     'No official solution for this older exam; this is our own.'),
], legend=[(r"\mathrm{TPR}", "true positive rate (recall)"), (r"\mathrm{FPR}", "false positive rate"), (r"300,\ 700", "flights with / without a problem")], size=52,
   exam="ROC arithmetic: rebuild the counts (2019 Moed A Q2)")
SCENES += [
    S(bullets_y("2024 Moed B Q7: PR curve", [
        "1. A classifier that ALWAYS has precision 1: set the threshold to 1, so it never predicts positive. TP = FP = 0 and by the exam's definition Pr = 1.",
        "2. Expected recall 1/2: predict positive with probability 1/2 at random (a fair coin), independent of x.",
        "3. To draw a PR curve we change the link function phi: FALSE. We change the decision threshold alpha; the link function stays.",
        "4. Random forest is better than logistic regression across the whole PR graph: FALSE. The curves cross: logistic regression is higher at high recall.",
        "5. Healthy = positive; at most 2 sick out of 10 marked healthy means precision at least 0.8: pick the model that reaches the largest recall at precision 0.8: logistic regression."],
        ),
      'The last older question: 2024 Moed B, question seven, on a precision recall curve. The classifier outputs a '
      'probability, and we predict positive if it is above a threshold alpha. One: how to always get precision one? Set alpha '
      'to one. Nobody is predicted positive, T P and F P are zero, and the exam defines precision as one in that case: the '
      'zero over zero case we met. Two: expected recall one half? Flip a fair coin for each sample. Three: do we change the '
      'link function between points of the curve? False, we change the threshold. Four: is the random forest better across '
      'the whole graph? False, the curves cross. Five: the hospital marks patients as healthy, healthy is the positive class, '
      'and accepts at most two sick out of ten marked healthy. That means precision of at least zero point eight. Choose the '
      'model with the largest recall at precision zero point eight: in the figure, logistic regression. Again our own '
      'solution, no official answer.',
      exam="PR curve: threshold vs link function, crossing curves, recall at precision 0.8 (2024 Moed B Q7)"),
]


# ---------------- Mix-ups and summary ----------------
SCENES += [
    S(bullets("Common mix-ups", [
        "Positive = the class we HUNT for, not 'good'. Recall (TPR) is about ACTUAL positives (a row); precision about PREDICTED positives (a column).",
        "FPR = 1 - specificity. 99% accuracy means nothing when 99% of the data is one class. Precision is 0/0 when nobody is called positive.",
        "A confusion matrix belongs to ONE threshold; a curve covers all thresholds.",
        "ROC: better = up and LEFT, random = diagonal. PR: better = up and RIGHT, random = horizontal at the fraction of positives.",
        "Larger AUC does NOT mean lower error at a given threshold. ROC uses TN and can look good for rare positives; PR ignores TN.",
        "Threshold falls: recall never falls; precision generally falls but can rise."],
        ),
      'Common mix-ups. One: positive is the class we hunt for, not the good one. Two: recall is about the actual positives, a '
      'row; precision is about the predicted positives, a column. People swap them. Three: the false positive rate is one '
      'minus specificity; ninety nine percent accuracy means nothing when ninety nine percent of the data is one class; '
      'precision is zero over zero when nobody is called positive. Four: a confusion matrix belongs to one threshold; a curve '
      'covers all thresholds. Five: on R O C, better is up and left and random is the diagonal; on P R, better is up and '
      'right and random is a horizontal line at the fraction of positives. Six: a larger area does not mean a lower error at '
      'a given threshold. Seven: R O C uses the true negatives, so with rare positives it can look good; P R ignores them. '
      'Eight: when the threshold falls, recall never falls, but precision generally falls and sometimes rises.',
      chapter="Mix-ups and summary"),
    S(bullets("Summary", [
        "Score + threshold. Recall = TP/(TP+FN), FPR = 1 - specificity, precision = TP/(TP+FP), F1 = harmonic mean.",
        "Six patients at threshold 0.5: accuracy 5/6, recall 1, FPR 1/3, specificity 2/3, precision 3/4, F1 6/7.",
        "Accuracy fails on imbalanced data. Sensitivity-specificity for balanced data, precision-recall for detection.",
        "A curve = ALL thresholds: ROC (FPR, TPR), PR (recall, precision). AUC of six patients = 8/9. Lower threshold: recall up, precision down.",
        "The lecturer: accuracy fails (A Q8b); fatal and contagious: maximise recall; F1 beats accuracy (B Q10a-b); lower threshold (B Q10c)."],
        ),
      'Summary. A classifier is a score plus a threshold. The confusion matrix counts T P, F N, F P and T N. Recall is T P '
      'over T P plus F N, the false positive rate is one minus specificity, precision is T P over T P plus F P, and F one is '
      'their harmonic mean. For the six patients at threshold zero point five: accuracy five sixths, recall one, false '
      'positive rate one third, precision three quarters, F one six sevenths. Accuracy fails on imbalanced data: use '
      'sensitivity and specificity for balanced data, precision and recall for detection. A curve covers all thresholds; the '
      "six patient R O C area is eight ninths; a lower threshold raises recall and generally lowers precision. In the lecturer's "
      'exams: why accuracy fails, maximise recall for a fatal contagious disease, F one beats accuracy, and what a lower '
      'threshold does.'),
    S(bullets("Answer from memory before video 14a", [
        "1. Draw the confusion matrix; write recall, precision and FPR. A model says 'healthy' to everybody and 1% are sick: accuracy, recall, F1?",
        "2. Build the ROC staircase for 0.2H, 0.4H, 0.6S, 0.7H, 0.8S, 0.9S and compute its AUC. Where is the perfect model on ROC and on PR?",
        "3. Fatal contagious disease: precision or recall? Does a larger AUC mean lower error at every threshold? Why not?",
        "Then try the questions on the course website, and the lecturer's 2026 Moed A Q8b and Moed B Q10 (a, b, c) on your own."]),
      'Before the next video, close your notes and answer from memory. One: draw the confusion matrix and write the formulas '
      'for recall, precision and the false positive rate. A model says healthy to everybody and one percent are sick: compute '
      'its accuracy, recall and F one. Two: build the R O C staircase for the six patients, compute its area, and say where '
      'the perfect model sits on R O C and on P R. Three: fatal contagious disease, precision or recall? And does a larger '
      'area for model A mean a lower error at every threshold? Why not? Next: neural networks and backpropagation. See you '
      'there.'),
]



QUESTIONS = [{'q': 'In a confusion matrix, what is a false negative (FN)?',
  'options': ['A healthy patient the model called sick',
              'A sick patient the model called healthy',
              'A sick patient the model called sick',
              'A healthy patient the model called healthy'],
  'answer': 1,
  'explain': 'The second word is what the model said (negative = healthy), the first word says it was wrong (false). So: actually sick, called '
             'healthy.'},
 {'q': 'Six patients, threshold 0.5: TP = 3, FN = 0, FP = 1, TN = 2. What is the precision?',
  'options': ['1', '3/4', '2/3', '5/6'],
  'answer': 1,
  'explain': 'Precision = TP/(TP+FP) = 3/(3+1) = 3/4. (Recall = 1, specificity = 2/3, accuracy = 5/6.)'},
 {'q': '99 of 100 test samples are positive and a predictor always says positive. Which of its metrics is 0?',
  'options': ['Accuracy', 'Sensitivity', 'Specificity', 'Precision'],
  'answer': 2,
  'explain': 'TN = 0 and FP = 1, so specificity = 0/1 = 0, while accuracy, sensitivity and precision are 99%, 100%, 99%.',
  'exam': True},
 {'q': "1% of 10,000 people are sick. A model says 'healthy' to everybody. What are its accuracy and recall?",
  'options': ['accuracy 99%, recall 0', 'accuracy 1%, recall 100%', 'accuracy 99%, recall 99%', 'accuracy 50%, recall 0'],
  'answer': 0,
  'explain': 'TN = 9,900 correct out of 10,000 = 99%. It finds no sick person: TP = 0, recall = 0. (Like 2026 Moed A Q8b and Moed B Q10b.)',
  'exam': True},
 {'q': 'A deadly, highly contagious disease. Which metric do we maximise, at the expense of the other?',
  'options': ['Precision', 'Recall (sensitivity)', 'Specificity', 'Accuracy'],
  'answer': 1,
  'explain': 'A false negative (a missed contagious patient) is far costlier than a false alarm, so maximise recall and accept lower precision. '
             '(Like 2026 Moed B, Q10a.)',
  'exam': True},
 {'open': True,
  'q': '2026 Moed A Q8b: two models both reach 99% accuracy on a test set, but the disease is very rare. Explain why accuracy is unreliable '
       'and give a better metric.',
  'explain': 'With imbalanced data (say 1% sick) a trivial model that labels everyone healthy already gets 99% accuracy and never detects the '
             'disease: the majority class dominates the count. A better metric is recall (sensitivity), precision or F1, which measure how well the '
             'rare sick class is found. (Official answer; 2026 Moed A Q8b.)',
  'exam': True},
 {'open': True,
  'q': '2026 Moed B Q10a-b: a rare disease (1%) that is fatal and contagious. Which of precision/recall do we maximise and why? Why does F1 '
       'give a more reliable picture than accuracy?',
  'explain': '(a) Recall: a false negative releases a sick contagious person, which is extremely costly; we accept false alarms (lower precision) to '
             'catch everyone. (b) The all-healthy model gets 99% accuracy but TP = 0, so recall = 0 and F1 = 0. F1 is the harmonic mean of precision '
             'and recall, ignores the true negatives and forces the model to find the minority class without many mistakes. (2026 Moed B Q10.)',
  'exam': True},
 {'q': 'Six patients (0.2H 0.4H 0.6S 0.7H 0.8S 0.9S). Threshold 0.65 (call sick if score >= 0.65). Which ROC point do we get?',
  'options': ['(0, 2/3)', '(1/3, 2/3)', '(1/3, 1)', '(2/3, 2/3)'],
  'answer': 1,
  'explain': 'Called sick: 0.7 (H), 0.8 (S), 0.9 (S). TP = 2 so TPR = 2/3. FP = 1 so FPR = 1/3. Point (1/3, 2/3).'},
 {'q': 'Where is the perfect model on the ROC plot and on the PR plot?',
  'options': ['ROC (0,1); PR (1,1)', 'ROC (1,0); PR (0,0)', 'ROC (0,0); PR (1,1)', 'ROC (1,1); PR (0,1)'],
  'answer': 0,
  'explain': 'ROC: no false alarms, all positives found = top left (0,1). PR: recall 1 and precision 1 = top right (1,1).'},
 {'q': 'The AUC of the six-patient ROC staircase is:',
  'options': ['1/2', '2/3', '8/9', '1'],
  'answer': 2,
  'explain': '1/3 x 2/3 + 2/3 x 1 = 2/9 + 6/9 = 8/9. Equivalently 8 of the 9 sick-healthy pairs are ordered correctly (only 0.6 sick vs 0.7 healthy '
             'is wrong).'},
 {'q': 'Model A has a larger ROC AUC than model B. Which statement is TRUE?',
  'options': ['A has lower 0-1 loss at every threshold',
              'A is better on average over thresholds, but the curves may cross, so not necessarily at a given threshold',
              'A has higher precision at every recall',
              'B must be a random model'],
  'answer': 1,
  'explain': 'AUC averages over all thresholds. Crossing curves and the class prior mean it says nothing about one threshold. (Like 2018 Moed A Q1, '
             'answer C false.)',
  'exam': True},
 {'q': 'We lower the decision threshold from 0.5 to 0.1. What generally happens?',
  'options': ['Recall up, precision down', 'Recall down, precision up', 'Both up', 'Both unchanged'],
  'answer': 0,
  'explain': 'More samples are called positive: TP up (or same), FN down, FP up. Recall rises or stays; precision generally falls. (Like 2026 '
             'Moed B, Q10c.)',
  'exam': True},
 {'open': True,
  'q': '2026 Moed B Q10c: the model outputs P(y=1|x). Default threshold 0.5. If we lower it to 0.1, how does this generally affect precision '
       'and recall? Justify.',
  'explain': 'Lowering the threshold is more lenient: more samples are classified positive. Recall goes up (or stays the same): more real sick cases '
             'are found (TP up), fewer are missed (FN down). Precision goes down (or stays the same): the lenient threshold misclassifies many more '
             'healthy people as sick (FP up). We move along the ROC/PR curve. (Official answer; 2026 Moed B Q10c.)',
  'exam': True}]

CHEATSHEET = [
    "Confusion matrix at ONE threshold: TP (sick, called sick), FN (sick, called healthy; type II), FP (healthy, called sick; type I), TN. Second word = what the model said. Accuracy = (TP+TN)/all.",
    "Recall = TPR = sensitivity = TP/(TP+FN) (top row). FPR = FP/(FP+TN) = 1 - specificity (bottom row). Precision = TP/(TP+FP) (left column). F1 = 2PR/(P+R), harmonic mean.",
    "Six patients (0.2H 0.4H 0.6S 0.7H 0.8S 0.9S), threshold 0.5: TP 3, FN 0, FP 1, TN 2: acc 5/6, recall 1, FPR 1/3, spec 2/3, prec 3/4, F1 6/7.",
    "99 pos + 1 neg, always 'positive': accuracy 99%, sensitivity 100%, precision 99%, specificity 0%. Detection 10,000 (100 pos), random 1%: TP 1, FN 99, FP 99, TN 9801: accuracy 98%, specificity 99%, sensitivity 1%, precision 1%.",
    "Sensitivity-specificity: symmetric, balanced data. Precision-recall: ignores TN, use for detection.",
    "The lecturer: accuracy fails on imbalanced data (Moed A Q8b); fatal and contagious: maximise recall; F1 beats accuracy (Moed B Q10a-b).",
    "ROC point = (FPR, TPR); PR point = (recall, precision). ROC: better = up and left, perfect (0,1), random = diagonal. PR: better = up and right, perfect (1,1), random = horizontal at the fraction of positives.",
    "Six patients, thresholds 0.95, 0.85, 0.75, 0.65, 0.5, 0.3, 0.1: ROC (0,0), (0,1/3), (0,2/3), (1/3,2/3), (1/3,1), (2/3,1), (1,1). Sick crossed = up 1/3, healthy crossed = right 1/3. PR points (recall, precision): (1/3,1), (2/3,1), (2/3,2/3), (1,3/4), (1,3/5), (1,1/2).",
    "AUC: random 0.5, perfect 1. Six patients: 1/3*2/3 + 2/3*1 = 8/9 = 8 of 9 sick-healthy pairs in the right order. Larger AUC does not imply lower error at a given threshold (curves can cross).",
    "Recall@1%FPR: read recall where FPR = 1%. Precision@99%recall: read precision where recall = 99%.",
    "Lower threshold: more positives, recall up (or same), precision generally down (can rise). 2026 Moed B Q10c.",
    "Engine alarm (2019A Q2): FPR 0.2, TPR = 1 - 0.8^2 = 0.36: misses 300*0.64 = 192, false alarms 700*0.2 = 140, total 332.",
]

EXAM_FOCUS = [
    "Explain why accuracy is unreliable on imbalanced data (trivial all-healthy model: 99% accuracy, recall 0) and name a better metric: recall, precision or F1. The lecturer asked this in both 2026 exams.",
    "Know the formulas for precision, recall (sensitivity, TPR), FPR, specificity and F1, and compute them from a confusion matrix.",
    "Argue which of precision and recall to maximise from the cost of each kind of mistake (fatal contagious disease: recall), and why F1 beats accuracy for rare positives.",
    "State what lowering the threshold does to precision and recall, with a justification (2026 Moed B Q10c): recall up or same, precision generally down.",
    "Read ROC and PR curves: where the perfect and random models are, what 'better' means, and that a larger AUC does not give a lower error at every threshold.",
    "Compute a ROC point and the AUC of a small staircase (six patients: 8/9), and rebuild counts from a ROC point and class sizes (2019 Moed A Q2: 332 mistakes).",
]

EXAM_PRACTICE = [
    "2026 Moed A, Question 8b: 99% accuracy on a very rare disease, why accuracy is unreliable, a better metric (exams/IML_2026_Moed_A.pdf, page 12); official answer: exams/IML_2026_Moed_A_Answer.pdf, page 7. Part 8a (SVM) is in video 12",
    "2026 Moed B, Question 10a-b: rare disease (1%), fatal and contagious: precision or recall, and why F1 is more reliable than accuracy (exams/IML_2026_Moed_B.pdf, page 12); official answer: exams/IML_2026_Moed_B_Answer.pdf, page 7.",
    "2026 Moed B, Question 10c: lowering the threshold from 0.5 to 0.1 (exams/IML_2026_Moed_B.pdf, page 12); official answer: exams/IML_2026_Moed_B_Answer.pdf, page 7.",
    "Week 6, slide 49 list of skills: fill a confusion matrix, compute precision, recall and F1, say why accuracy is not enough (exam hint from the lecture).",
    "Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2018 Moed A, Question 1: which statement about ROC curves is false (exams/67577_2018_2_1_1.pdf, page 1). Answer C.",
    "Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2019 Moed A, Question 2: engine alarm ROC arithmetic (exams/67577_2019_2_1_1.pdf, page 1). Answer (a) 332.",
    "Secondary (older exam, no official solution; our answer is in notes/exams_older.md): 2024 Moed B, Question 7: precision-recall curve and thresholds (exams/67577_2024_2_2_1.pdf, page 11; the PR figure is on page 12).",
]

RECITATION_PRACTICE = [
    "Lecture 6, slide 8: recompute the six-patient confusion matrix and all six metrics at threshold 0.5, then at threshold 0.65.",
    "Lecture 6, slide 10: fill the table for the always-positive predictor (99 positives, 1 negative) and say which metric exposes it.",
    "Lecture 6, slide 11: derive TP, FN, FP, TN for the random 1% detector on 10,000 samples, and compute the four metrics.",
    "Invent your own imbalanced example (for instance 2% fraud in 5,000 payments) and compare two models with equal accuracy but different recall.",
    "Lecture 6, slide 14: build the ROC staircase for the six patients, one threshold at a time, and also the PR points.",
    "Lecture 6, slide 16: compute the AUC of the six-patient staircase two ways (area of rectangles, and counting sick-healthy pairs).",
    "Lecture 6, slide 15: sketch the ROC and PR plots with the perfect, better, worse and random curves, and mark the random baseline on each.",
    "Lecture 6, slide 17: for a made-up ROC curve, read recall at 1% FPR; for a PR curve, read precision at 99% recall.",
]

FLASHCARDS = [{'front': 'Confusion matrix: define TP, FN, FP, TN.',
  'back': 'TP: sick, called sick. FN: sick, called healthy (missed; type II error). FP: healthy, called sick (false alarm; type I error). TN: '
          "healthy, called healthy. Second word = the model's answer, first word = true/false.",
  'exam': False},
 {'front': 'Recall (sensitivity, TPR): formula and meaning?',
  'back': 'TP/(TP+FN): of all ACTUAL positives, the share found (the top row of the matrix).',
  'exam': True},
 {'front': 'Precision: formula and meaning?',
  'back': 'TP/(TP+FP): of everything CALLED positive, the share that really is positive (the left column).',
  'exam': True},
 {'front': 'F1 score?', 'back': '2 P R / (P + R): harmonic mean of precision and recall. Small unless both are high. Ignores TN.', 'exam': True},
 {'front': 'Six patients (0.2H 0.4H 0.6S 0.7H 0.8S 0.9S), threshold 0.5: confusion matrix and metrics?',
  'back': 'TP 3, FN 0, FP 1, TN 2. Accuracy 5/6, recall 1, FPR 1/3, specificity 2/3, precision 3/4, F1 6/7.',
  'exam': False},
 {'front': 'Why is accuracy not enough? (2026 Moed A Q8b)',
  'back': 'On imbalanced data a trivial model (everyone healthy) gets 99% accuracy but TP = 0: recall 0, F1 0. Use recall, precision or F1.',
  'exam': True},
 {'front': 'Always-positive predictor on 99 positives + 1 negative: which metric exposes it?',
  'back': 'Specificity = 0/1 = 0 (accuracy 99%, sensitivity 100%, precision 99%).',
  'exam': False},
 {'front': 'Random 1% detector on 10,000 samples (100 positive): metrics?',
  'back': 'TP 1, FN 99, FP 99, TN 9,801: accuracy 98%, specificity 99%, sensitivity 1%, precision 1%.',
  'exam': False},
 {'front': 'Fatal, contagious rare disease: maximise precision or recall? (2026 Moed B Q10a)',
  'back': 'Recall: a false negative is extremely costly. Accept false alarms (lower precision).',
  'exam': True},
 {'front': 'Why does F1 beat accuracy for imbalanced data? (2026 Moed B Q10b)',
  'back': 'The all-healthy model has 99% accuracy but F1 = 0. F1 needs both precision and recall high and ignores the huge TN count.',
  'exam': True},
 {'front': 'When use sensitivity-specificity, and when precision-recall?',
  'back': 'Sensitivity-specificity: symmetric, relatively balanced classes. Precision-recall: detection, rare positives, ignores TN.',
  'exam': False},
 {'front': 'ROC curve: axes and points?',
  'back': 'x = FPR = 1 - specificity, y = TPR = recall = sensitivity. One point per threshold.',
  'exam': True},
 {'front': 'Where is the perfect model, and the random model, on ROC and on PR?',
  'back': 'ROC: perfect (0,1), random = the diagonal. PR: perfect (1,1), random = horizontal line at the fraction of positives.',
  'exam': True},
 {'front': 'Six patients: the ROC staircase?',
  'back': '(0,0), (0,1/3), (0,2/3), (1/3,2/3), (1/3,1), (2/3,1), (1,1). Sick crossed = up 1/3; healthy crossed = right 1/3.',
  'exam': False},
 {'front': 'AUC and its value for the six patients?',
  'back': 'Area under the ROC curve. Random 0.5, perfect 1. Six patients 1/3*2/3 + 2/3*1 = 8/9 (8 of 9 sick-healthy pairs in the right order).',
  'exam': True},
 {'front': 'Does a larger AUC mean lower error at every threshold?',
  'back': 'No: AUC averages over thresholds, curves can cross, and error also depends on the class prior. (2018 Moed A Q1.)',
  'exam': True},
 {'front': 'What happens when we lower the threshold from 0.5 to 0.1? (2026 Moed B Q10c)',
  'back': 'More samples called positive: recall up (or same), precision generally down (FP up). We move along the curve.',
  'exam': True},
 {'front': 'Recall@1%FPR and precision@99%recall?',
  'back': 'Recall at the threshold where FPR = 1% (at most 1% false alarms); precision at the threshold where recall = 99% (must catch 99% of '
          'positives).',
  'exam': False},
 {'front': 'Engine alarm: TPR = 1 - (1 - FPR)^2, FPR = 0.2, 300 of 1000 flights have a problem. Mistakes?',
  'back': 'TPR = 0.36; misses 300*0.64 = 192; false alarms 700*0.2 = 140; total 332 (2019 Moed A Q2).',
  'exam': True},
 {'front': 'PR curve at a threshold where nobody is called positive?',
  'back': 'Precision = 0/0, undefined (the 2024 Moed B Q7 exam defines it as 1, so a threshold of 1 gives precision 1).',
  'exam': False}]

SCENES[:] = [_s for _s in SCENES if _s is not None]

# ---- keep every scene's narration under about 115 words: split long ones at a sentence boundary (same picture, narration continues)
def _split_long(scenes, limit=115):
    import re as _re
    out = []
    for sc in scenes:
        words = len(sc.say.split())
        if words <= limit:
            out.append(sc)
            continue
        sents = _re.split(r"(?<=[.?!]) ", sc.say)
        acc, parts, cur = 0, [], []
        target = words / 2.0
        for st in sents:
            cur.append(st); acc += len(st.split())
            if acc >= target and len(parts) == 0:
                parts.append(" ".join(cur)); cur = []
        if cur:
            parts.append(" ".join(cur))
        for k, text in enumerate(parts):
            out.append(Scene(sc.draw, text, chapter=sc.chapter if k == 0 else None, pause=sc.pause if k == len(parts) - 1 else 0.4, exam=sc.exam))
    return out

SCENES[:] = _split_long(SCENES)
