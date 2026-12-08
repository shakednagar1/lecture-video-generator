from engine import *
import math
from PIL import Image, ImageDraw

S = Scene

VIDEO = {'id': 'v17-exam-workshop',
 'number': 17,
 'lecture': '1-7',
 'lecture_title': 'Exam practice',
 'title': 'Exam workshop: how an exam in this course works, and where every question lives',
 'subtitle': "The rules, the 'I do not know' rule (20%), a time plan, the Hebrew command words, how answers are marked, typical mistakes, and a map "
             'from every question of Moed A and Moed B to the video that solves it',
 'source': '2026 Moed A and Moed B',
 'recitation': 'The matching questions in the exams folder'}

# ======================================================================
# helpers
# ======================================================================
EXB = "exams/IML_2026_Moed_B.pdf"

def tag(d, x, y, text, fill=PALE_TE, outline=CYAN, color=CYAN, size=30):
    w = int(d.textlength(text, font=font(size, True))) + 44
    box(d, (x, y, x + w, y + 54), text, fill=fill, outline=outline, size=size, color=color, bold=True, radius=20)
    return x + w + 20

def caption_box(d, text, y0=915, y1=1000, size=34):
    box(d, (100, y0, W - 100, y1), text, fill=PALE_OR, outline=ORANGE, size=size)

def p_later(qn, pts, asks, why, extra=None):
    def p(d, im):
        x = tag(d, 100, 135, f"Moed B Q{qn} · {pts} points")
        tag(d, x, 135, "Later lecture: added when it is taught", fill=PALE_RE, outline=PINK, color=PINK)
        box(d, (100, 215, 1100, 900), "", fill=CARD, outline=CYAN, width=3)
        d.text((130, 235), "What it asks", font=font(40, True), fill=CYAN)
        y = 305
        for a in asks:
            d.ellipse([135, y + 17, 149, y + 31], fill=CYAN)
            y = text_block(d, (170, y), a, 34, INK, maxw=890) + 16
        box(d, (1140, 215, 1820, 900), "", fill=CARD, outline=ORANGE, width=3)
        d.text((1170, 235), "How to prepare now", font=font(40, True), fill=ORANGE)
        text_block(d, (1170, 305), why, 34, INK, maxw=620)
        if extra:
            caption_box(d, extra, 915, 1000, 32)
    return p

# ---------------- map of an exam: 12 questions coloured by coverage ----------------
FULL, PART, LATER = "full", "part", "later"

STY = {FULL: (PALE_GR, GREEN), PART: (PALE_OR, ORANGE), LATER: (CARD, DIM)}

def p_map(data, lo=0, hi=12, title_note=None):
    def p(d, im):
        w, h, gap = 270, 340, 20
        for i, (q, pts, topic, vid, st) in enumerate(data):
            if not (lo <= i < hi): continue
            r, c = divmod(i - lo, 6)
            x0, y0 = 100 + c * (w + gap), 215 + r * (h + gap)
            fill, line = STY[st]
            box(d, (x0, y0, x0 + w, y0 + h), "", fill=fill, outline=line, width=4)
            d.text((x0 + 20, y0 + 14), f"Q{q}", font=font(46, True), fill=PURPLE)
            d.text((x0 + 150, y0 + 22), f"{pts} pts", font=font(34, True), fill=CYAN)
            text_block(d, (x0 + 20, y0 + 84), topic, 30, INK, maxw=w - 40, spacing=1.2)
            text_block(d, (x0 + 20, y0 + h - 82), vid, 30, line if st != LATER else GREY, bold=True, maxw=w - 40, spacing=1.15)
        tot = {k: sum(r[1] for r in data if r[4] == k) for k in (FULL, PART, LATER)}
        yl = 950
        for k, lab in ((FULL, f"solved in a video: {tot[FULL]} pts"), (PART, f"partly: {tot[PART]} pts"), (LATER, f"in later videos: {tot[LATER]} pts")):
            if tot[k] == 0: continue
            fill, line = STY[k]
            i = (FULL, PART, LATER).index(k)
            d.rounded_rectangle([100 + i * 560, yl, 140 + i * 560, yl + 36], radius=8, fill=fill, outline=line, width=3)
            d.text((156 + i * 560, yl - 2), lab, font=font(32), fill=INK)
    return p

# ---------------- time plan ----------------
def p_time(step):
    def p(d, im):
        x0, x1 = 100, W - 100
        d.text((100, 170), "3 hours = 180 minutes for 100 points", font=font(40, True), fill=INK)
        sx = x0 + (x1 - x0) * 150 / 180
        box(d, (x0, 240, sx, 340), "solve: 150 minutes  (1.5 minutes per point)", fill=PALE_TE, outline=CYAN, size=36, color=CYAN, bold=True)
        if step >= 1:
            box(d, (sx + 6, 240, x1, 340), "check: 30", fill=PALE_GR, outline=GREEN, size=34, color=GREEN, bold=True)
        if step >= 2:
            pts = [6, 6, 6, 11, 10, 6, 10, 10, 8, 9, 12, 6]
            d.text((100, 385), "Moed B: the minutes each question deserves (points times 1.5)", font=font(34), fill=GREY)
            x = x0
            for i, pt in enumerate(pts):
                wd = (x1 - x0) * pt / 100
                box(d, (x, 440, x + wd - 4, 560), "", fill=CARD, outline=ORANGE, width=3)
                center_text(d, x + wd / 2 - 2, 478, f"Q{i + 1}", 30, PURPLE, True)
                center_text(d, x + wd / 2 - 2, 524, f"{pt * 1.5:g}'", 28, INK)
                x += wd
        if step >= 3:
            box(d, (100, 610, 940, 900), "", fill=CARD, outline=TEAL, width=3)
            text_block(d, (130, 630), "Rules of thumb", 38, TEAL, True)
            text_block(d, (130, 700), "A 6-point question: about 9 minutes.\nA 12-point question: about 18 minutes.\nStuck for 2 minutes? Write one honest sentence, move on, come back.", 32, INK, maxw=780)
            box(d, (980, 610, 1820, 900), "", fill=CARD, outline=PINK, width=3)
            text_block(d, (1010, 630), "Why check time at all?", 38, PINK, True)
            text_block(d, (1010, 700), "Every part is worth only 2 to 6 points, and the answers are short. Points are won by covering ALL twelve questions, not by perfecting one.", 32, INK, maxw=780)
    return p

# ---------------- the 'I do not know' rule ----------------
def p_idk(step):
    def p(d, im):
        cards = [("Blank", "0 points", "of a 6 point section", RED, PALE_RE),
                 ("\"I do not know\" and nothing else", "1.2 points", "20 percent of 6", GREEN, PALE_GR),
                 ("A real attempt", "0 to 6 points", "partial credit for each correct idea", CYAN, PALE_TE)]
        for i, (a, b, c, col, fill) in enumerate(cards[:step + 1]):
            x0 = 100 + i * 585
            box(d, (x0, 220, x0 + 550, 700), "", fill=fill, outline=col, width=4)
            center_text(d, x0 + 275, 320, a, 38, col, True, maxw=490)
            center_text(d, x0 + 275, 470, b, 62, INK, True, maxw=490)
            center_text(d, x0 + 275, 590, c, 32, GREY, maxw=490)
        if step >= 3:
            caption_box(d, "If you write ANYTHING else next to \"I do not know\", the rule no longer applies. All 12 questions as \"I do not know\" would give 20 points for free: so never leave a section blank.", 740, 960, 36)
    return p

# ---------------- table of words ----------------
def rtl(t):
    """PIL draws left to right with no bidi: reverse Hebrew strings so they read right to left."""
    return t[::-1] if any("֐" <= c <= "׿" for c in t) else t

def p_terms(rows, heads=("Hebrew (as printed)", "English", "What to do")):
    def p(d, im):
        d.text((120, 170), heads[0], font=font(30), fill=GREY)
        d.text((620, 170), heads[1], font=font(30), fill=GREY)
        d.text((1080, 170), heads[2], font=font(30), fill=GREY)
        y = 220
        step = min(112, (985 - 220) // len(rows))
        for he, en, note in rows:
            box(d, (100, y, W - 100, y + step - 12), "", fill=CARD, outline=EDGE, width=2)
            d.text((125, y + step / 2 - 30), rtl(he), font=font(40, True), fill=CYAN)
            d.text((620, y + step / 2 - 28), en, font=font(34, True), fill=INK)
            text_block(d, (1080, y + step / 2 - 30), note, 28, GREY, maxw=720, spacing=1.15)
            y += step
    return p

EXI = "The lecturer exam rules, both Moeds"

MOED_B = [
    (1, 6, "K-means, one step", "video 5", FULL),
    (2, 6, "Vanishing and exploding gradients in an RNN", "video 19a", FULL),
    (3, 6, "Dropout and stochastic depth", "later video", LATER),
    (4, 11, "KL divergence, Gaussian fit", "later video", LATER),
    (5, 10, "VC dimension of all functions, monotonicity", "video 6", FULL),
    (6, 6, "Random forest, feature subsets", "video 8", FULL),
    (7, 10, "Logistic regression: loss, softmax, probability", "video 11", FULL),
    (8, 10, "CNN shapes, parameters, receptive field", "video 16b", FULL),
    (9, 8, "Self-attention, positional encoding", "video 19b", FULL),
    (10, 9, "Precision, recall, F1, threshold", "video 13", FULL),
    (11, 12, "Ridge closed form and SGD", "videos 10, 11", FULL),
    (12, 6, "Mini-batch SGD, learning rate", "video 11", FULL),
]

MOED_A = [
    (1, 7, "VC dimension of unit squares", "video 6", FULL),
    (2, 6, "Decision tree vs k-NN", "videos 4, 7", FULL),
    (3, 7, "Ridge: which lambda, bias vs variance", "video 10", FULL),
    (4, 10, "Backpropagation on a graph", "video 14b", FULL),
    (5, 6, "1D convolution, parameter count", "video 16a", FULL),
    (6, 11, "Windowed self-attention", "video 19b", FULL),
    (7, 8, "Batch, layer, instance normalization", "later video", LATER),
    (8, 6, "Logistic regression vs hard SVM, imbalance", "videos 12, 13", FULL),
    (9, 12, "Masked attention, autoregressive models", "video 19b", FULL),
    (10, 9, "PCA", "later video", LATER),
    (11, 9, "Greedy and top-K text generation", "later video", LATER),
    (12, 9, "Momentum, Adam, AdamW", "later video", LATER),
]

# ======================================================================
SCENES = []

SCENES += [
    S(title_card(VIDEO),
      "Welcome back. This is video seventeen, the exam workshop. You have now seen weeks one to seven. Here we learn how an exam in this course works: the rules, the I do not know rule, a time plan, the Hebrew command words, how answers are marked, and a map from every question of both 2026 exams to the video that solves it. Each question is solved step by step in its topic video, so here we do not solve them again.",
      chapter="Welcome", pause=1.0),
    S(bullets("Where we are", [
        "Weeks 1 to 7 are done. Every exam question you can already answer has a full walkthrough in its topic video.",
        "This video: the rules, the 'I do not know' rule, the time plan, the Hebrew exam words, marking and typical mistakes.",
        "Then the maps: Moed B and Moed A, each question with the video that solves it.",
        "Next: video 18, new exam-style calculation problems."]),
      "Where we are. Weeks one to seven are done, and every exam question you can already answer has a full walkthrough in its topic video. This video is the exam guide: the rules, the time plan, the Hebrew words, marking and typical mistakes, and then the maps from questions to videos. Next comes video eighteen, with new calculation problems."),
    S(slide_image(EXB, 1, "The instructions page of the lecturer's Moed B (Hebrew on top, English below). Read the English half: every question is repeated in English.", "How an exam in this course works", crop=(0.05, 0.10, 0.95, 0.93)),
      "This is the first page of the exam, the instructions. Hebrew on top, English below. Important for the exam: read these rules now, because they change how you should write. "
      "Three hours. Twelve questions, one hundred points. No aids except a calculator. So there is no formula sheet, and you must know the formulas by heart.",
      chapter="How the exam works", exam=EXI),
    S(bullets("The rules, in short", [
        "3 hours, 12 questions, 100 points; the points of each question are printed at its start.",
        "Calculator only. No formula sheet, no notes.",
        "Answers must be CLEAR AND CONCISE. Convoluted answers lose points.",
        "Moed B adds: JUSTIFY each answer.",
        "Write in the exam notebook. Nothing written on the question sheet is graded.",
        "Answer in English or in Hebrew. Black or blue pen: the scan is black and white, so never rely on colours."],
        ),
      "The rules in short. The points are printed at the start of each question. Calculator only. Answers must be clear and concise: a long, convoluted answer loses points. Moed B adds: justify each answer, so even a one-word answer needs a reason. You write in the exam notebook; nothing on the question sheet is graded. You may answer in English or Hebrew, in black or blue pen: the scan is black and white, so do not rely on colours.",
      exam=EXI),
    S(custom("The 'I do not know' rule", p_idk(0)),
      "Now the rule that surprises people. In each section, one lettered part of a question, you may write the words I do not know, and nothing else. You get twenty percent of the section's points. Leaving it blank gives zero.",
      exam=EXI),
    S(custom("The 'I do not know' rule", p_idk(1)),
      "For a six point section, that is one point two: a consolation prize, but free.", exam=EXI),
    S(custom("The 'I do not know' rule", p_idk(2)),
      "A real attempt can earn anything from zero to six, with partial credit for each correct idea. So one honest, correct sentence is almost always better than the I do not know line.", exam=EXI),
    S(custom("The 'I do not know' rule", p_idk(3)),
      "One warning: if you add any text next to I do not know, the rule no longer applies. And twelve questions answered only with I do not know would give twenty points, so never leave a section completely empty.",
      exam=EXI),
]

SCENES += pause_question(
    "In Moed B, a 3-point section looks impossible and you cannot think of anything. What is the best move?",
    ["Leave it blank and use the time elsewhere", "Write \"I do not know\" and nothing else: 20% = 0.6 points", "Write \"I do not know\" and then guess an answer next to it", "Write a page of everything you know about the topic"],
    1,
    "Blank gives 0. \"I do not know\" alone gives 20%. Adding text breaks the rule. But if you can write one correct sentence, that is usually better.",
    "Here is a first question. A three point section looks impossible. What is the best move?",
    "The best move is B: write I do not know and nothing else. It gives twenty percent, which is point six of a point, instead of zero. Answer C breaks the rule, because you may write nothing else. Answer D wastes time, and concise answers are what the grader wants. "
    "If you can think of one correct sentence, write it instead.")

SCENES += [
    S(custom("A time plan for three hours", p_time(0)),
      "Now a time plan: my suggestion, not an official rule. Three hours is one hundred eighty minutes for one hundred points. At one and a half minutes per point, you spend one hundred fifty minutes solving.", chapter="Time plan and question types"),
    S(custom("A time plan for three hours", p_time(1)),
      "That leaves thirty minutes to read every answer again: check the arithmetic, that every part is answered, and that you justified."),
    S(custom("A time plan for three hours", p_time(2)),
      "Points tell you how long to stay: nine minutes for a six point question, eighteen for a twelve point one. A part is worth two to six points, so it needs a decisive sentence, not an essay."),
    S(custom("A time plan for three hours", p_time(3)),
      "Two rules of thumb. Stuck for two minutes? Write one honest sentence and move on. And collect the sure points first: in Moed B the calculations, K-means, the sigmoid, the CNN shapes, are the fastest. Cover all twelve questions before you perfect any one."),
    S(bullets("The kinds of question the lecturer asks", [
        "Short conceptual: 'explain why', 'what is', in 2 to 4 sentences naming the mechanism. The majority.",
        "Calculations by hand with small numbers: K-means step, sigmoid, conv sizes, parameter count, backprop numbers.",
        "Compare two models: tree versus kNN, logistic versus SVM, ridge closed form versus SGD.",
        "Prove or derive: VC dimension, ridge closed form, a one-example gradient.",
        "Fill in a diagram or read a plot; propose a procedure (choose lambda with train, validation, test); definitions."],
        ),
      "What kinds of question does the lecturer ask? Mostly short conceptual questions: explain why, in two to four sentences that name the mechanism. Then calculations by hand with small numbers, comparisons of two models, and prove or derive questions, such as a VC dimension or the ridge closed form. And a few diagram questions, procedures and definitions. So know the mechanisms in words, and practise the small calculations.",
      exam="2026 Moed A and B: question styles"),
    S(custom("Hebrew exam words (1/2)", p_terms([
        ("נמקו", "justify", "Give the reason. Moed B: required for EVERY answer."),
        ("הסבירו", "explain", "Name the mechanism, 2 to 4 sentences."),
        ("חשבו", "compute / calculate", "Show the steps and the arithmetic."),
        ("הוכיחו או הפריכו", "prove or disprove", "Decide true or false, then prove it or give a counterexample."),
        ("תארו", "describe", "Say what happens, in words."),
        ("ציינו", "state / mention", "List the items asked for."),
        ("שרטטו סקיצה", "sketch", "Draw a rough picture with the key features."),
    ])),
      "Now the Hebrew exam words. Every question is printed in Hebrew and then repeated in English, so you can always read the English copy, but it helps to recognise the command words. The table shows each word as printed, with its meaning: justify, explain, compute, prove or disprove, describe, state, and sketch. Justify is the word to expect in every Moed B answer, so always add the reason. The word for briefly also appears: it means a short answer is expected.",
      exam=EXI, chapter="Hebrew exam words"),
    S(custom("Hebrew exam words (2/2)", p_terms([
        ("סעיף", "section (a lettered part)", "The unit of points, and of 'I do not know'."),
        ("ניקוד", "scoring / points", "Printed at the start of each question and part."),
        ("איני יודע/ת", "'I do not know'", "Write only this: 20% of the section."),
        ("מועד א", "Moed A", "The first sitting."),
        ("מועד ב", "Moed B", "The second sitting."),
        ("חומר עזר", "auxiliary material (aids)", "Not allowed, except a calculator."),
        ("מחברת הבחינה", "the exam notebook", "Answers go here; the question sheet is not graded."),
        ("Dropout, Uniform", "technical terms", "Written in English even inside the Hebrew text."),
    ])),
      "More words. A section is a lettered part of a question: the unit of points, and of the I do not know rule. Then scoring; the I do not know line itself, written with a slash so it fits a man or a woman; Moed A and Moed B, the first and second sitting; auxiliary material, meaning aids, which are not allowed except a calculator; and the exam notebook, where all answers go. Notice the last row: technical terms like Dropout, Uniform and Self-Attention are written in English even inside the Hebrew text."),
    S(slide_image(EXB, 3, "Moed B Question 2: the Hebrew copy first, then the English copy. In the English copy the parts are labelled b and c; in Hebrew they are a and b: they are parts a and b.", "The exam as you will see it", crop=(0.05, 0.06, 0.95, 0.78)),
      "This is how a question looks: the Hebrew copy first, with the English words Non-Linear RNN inside it, then the same text in English. Notice a typo: the English copy labels the parts b and c, while the Hebrew says a and b. They are parts a and b, three points each. If something looks inconsistent, answer the question as asked, and state your assumption in one line."),
    S(bullets("What earns points", [
        "Each part is worth 2 to 6 points: one decisive sentence plus the reason. Official answers are short numbered lists.",
        "Name the key line: the mean (K-means), the product of factors (vanishing), 'set the gradient to zero' (ridge), 'inclusion' (VC monotonicity).",
        "Calculations: show the rule and the numbers. Partial credit survives an arithmetic slip; a wrong later number that follows from an earlier slip is usually accepted.",
        "State your assumptions. Moed A Q5 accepted two conventions (padding on both sides; a bias per channel) because both were clearly stated.",
        "Proofs: numbered steps, each justified. Moed B: justify EVERY answer."],
        ),
      "Marking, from the official answers. Each part is worth two to six points, so write one decisive sentence plus the reason: the official answers are short numbered lists. Name the key line: the mean in K-means, the product of many factors for vanishing gradients, set the gradient to zero for ridge, the inclusion for VC monotonicity. In calculations show the rule and the numbers, so a slip costs one point, not the whole part. State your assumptions: Moed A question five accepted two conventions because both were clearly stated. And in Moed B, justify every answer.",
      chapter="Marking and typical mistakes", exam="How the official answers are marked"),
    S(bullets("Typical mistakes", [
        "VC dimension: writing only 'the answer is 3', or giving only one direction. Lower bound = ONE shattered set; upper bound = EVERY set of d+1 fails. Trying to disprove a true statement.",
        "Ridge: forgetting the identity I in (X^T X + lambda I); mixing which lambda goes with which plot (big lambda = smooth = high bias).",
        "CNN: counting parameters for pooling (it has none); forgetting the bias; forgetting that channels = number of filters.",
        "Moed A Q2: k means tree DEPTH in one model (bigger = more overfitting) and number of NEIGHBOURS in the other (bigger = less overfitting).",
        "Imbalance: quoting accuracy; use recall, precision or F1. Writing 'I do not know' AND extra text. Long convoluted answers."],
        ),
      "Typical mistakes. VC questions: writing only the number, or only one direction, or trying to disprove a true statement. Ridge: forgetting the identity matrix, or swapping the two lambdas on the plots: a big lambda gives a smooth curve with high bias. CNN: counting parameters for pooling, which has none, forgetting the bias, or forgetting that the channels equal the number of filters. Moed A question two: the same letter k means tree depth in one model, where bigger overfits more, and the number of neighbours in the other, where bigger overfits less. For imbalance, never quote accuracy. And never write I do not know plus extra text."),
    S(bullets("Two exam habits", [
        "'With reference to the equation' means WRITE the equation, for example s_t = sigma(W_C x_t + W_D s_(t-1)), and point at the term (W_D).",
        "Do not confuse the eigenvalue lambda of the vanishing-gradient question with the regularization lambda of ridge."]),
      "Two more habits. When a question says with reference to the state update equation, write the equation, s t equals sigma of W C x t plus W D s t minus one, and point at W D. And do not confuse the eigenvalue lambda of the vanishing gradient question with the regularization lambda of ridge."),
    S(custom("Moed B on one page", p_map(MOED_B)),
      "Here is Moed B on one page: twelve questions, one hundred points, each with the video that solves it. Question one, one K-means step: video five. Question two, vanishing and exploding gradients in a recurrent network: video nineteen a. Question five, the VC dimension: video six. Question six, random forests: video eight. Questions seven and twelve, logistic regression, softmax and mini-batch SGD: video eleven. Question eight, CNN shapes, parameters and receptive field: video sixteen b. Question nine, self-attention and positional encoding: video nineteen b. Question ten, precision, recall and F one: video thirteen. Question eleven, the ridge closed form and SGD: videos ten and eleven. Questions three and four, seventeen points, are on later lectures.",
      exam="2026 Moed B: 12 questions, 100 pts", chapter="Map: question to video"),
    S(bullets("Moed B: the key line to write", [
        "Q1: nearest centroid, update to the mean.  Q2: the same W_D every step = a power of W_D; eigenvalues < 1 vanish, > 1 explode.",
        "Q5: all functions give infinity; H1 inside H2 keeps the shattered set.  Q6: no feature subsets: more correlated trees, more error.",
        "Q7: cross-entropy; accuracy from logits = argmax; sigmoid(1.4) = 0.802.  Q8: 32x32x16, 16x16x16, 448 params, pool 0, RF 5x5.",
        "Q10: recall, F1 not accuracy; lower threshold: recall up, precision down.",
        "Q11: gradient 0, (X^T X + lambda I) w = X^T y, O(d^3).  Q12: mini-batch: memory, speed, noise; learning rate too high."]),
      "The key line of each Moed B question you can already answer. Question one: assign to the nearest centroid, update to the mean. Question two: the same matrix W D at every step, so a power of it; eigenvalues below one vanish, above one explode. Question five: all functions give infinity, and a bigger class keeps the shattered set. Question six: without feature subsets the trees are more correlated, and the error grows. Question seven: cross entropy, accuracy from the argmax of the logits, and sigmoid of one point four is zero point eight zero two. Question eight: thirty-two by thirty-two by sixteen, then sixteen by sixteen by sixteen, four hundred forty-eight parameters, pooling none, receptive field five by five. Question ten: recall, F one, and a lower threshold raises recall. Question eleven: gradient zero, and the closed form costs d cubed. Question twelve: memory, speed, noise, and a learning rate that is too high."),
    S(custom("Moed A on one page", p_map(MOED_A)),
      "And Moed A. Question one, the VC dimension of unit squares: video six. Question two, a decision tree against k nearest neighbours: videos four and seven. Question three, ridge with two lambdas, bias and variance: video ten. Question four, backpropagation on a graph: video fourteen b. Question five, one-dimensional convolution and a parameter count: video sixteen a. Questions six and nine, windowed and masked self-attention: video nineteen b. Question eight, logistic regression against a hard SVM, and imbalance: videos twelve and thirteen. Questions seven, ten, eleven and twelve, thirty-five points, come in later videos: normalization layers, PCA, text generation, and momentum with Adam.",
      exam="2026 Moed A: 12 questions, 100 pts"),
    S(bullets("Moed A: the key line to write", [
        "Q1: the VC dimension of unit squares is 3.   Q2: kNN trains faster, the tree predicts faster; a deeper tree overfits more, a larger k overfits less.",
        "Q3: the smooth plot is large lambda (10): high bias; the wiggly one is lambda 0.0005: high variance; choose lambda on a validation set.",
        "Q4: backprop: plus copies the gradient, multiply swaps the inputs.   Q5: y = [2, -3, 2, -3] and 6420 parameters.",
        "Q8: a far, deep point does not change the hard SVM, but changes logistic regression; accuracy fails on rare diseases.",
        "Q6 and Q9: attention (video 19b).   Q7, Q10, Q11, Q12: later videos."]),
      "And the key lines of Moed A. Question one: the VC dimension of unit squares is three. Question two: kNN trains faster, the tree predicts faster, a deeper tree overfits more, and a larger k overfits less. Question three: the smooth plot is the large lambda, ten, with high bias; the wiggly one is lambda zero point zero zero zero five, with high variance; choose lambda on a validation set. Question four: backpropagation, where plus copies and multiply swaps. Question five: two, minus three, two, minus three, and six thousand four hundred and twenty parameters. Question eight: a far point deep inside its class leaves the hard SVM unchanged but moves logistic regression, and accuracy fails on rare diseases. Questions six and nine are attention, in video nineteen b, and the rest come later."),
    S(custom("Moed B Q3: dropout and stochastic depth", p_later(3, 6, [
        "(a) 3 pts. Dropout: (1) what the layer does to its input during training; (2) the intuition: why it reduces overfitting and helps generalization.",
        "(b) 3 pts. Stochastic depth: (1) define the method; (2) how it helps to train very deep networks; the difference between training and test.",
    ], "Dropout and stochastic depth are regularization tricks for deep networks, and they will be taught in a later lecture. The prerequisite you already have: residual (skip) connections from video 15. Stochastic depth works on networks with skip connections.", extra="Points: 3 + 3. Short conceptual answers, in the style of Q6 and Q12. We will add the full answer when the lecture comes.")),
      "Moed B question three, six points, is on a later lecture. Part a, three points: dropout. What does a dropout layer do to its input during training, and why does it prevent overfitting? Part b, three points: stochastic depth. Define it, explain how it helps to train very deep networks, and explain the difference between training and test. The one prerequisite you have is the skip connection from video fifteen. The full answer comes with those lectures."),
    S(custom("Moed B Q4: KL divergence", p_later(4, 11, [
        "A target q is Uniform on [a, b]. We approximate it by a Gaussian p with parameters mu and sigma squared, minimizing the KL divergence KL(q || p).",
        "(a) 5 pts. Write the integral to minimize as a function of mu and sigma squared (you may drop constants).",
        "(b) 3 pts. Find the optimal mu, in terms of a and b. Justify.",
        "(c) 3 pts. Find the optimal sigma squared, in terms of a and b. Justify.",
    ], "A calculus question: you write an integral, take a derivative, set it to zero. Derivatives and the chain rule are video 3; setting a gradient to zero is what we did for ridge in video 10. The KL divergence itself comes in a later lecture.", extra="Q4 is the biggest question of Moed B (11 pts). Official results: mu = (a + b) / 2 (the mean of the uniform) and sigma squared = (b - a)^2 / 12 (its variance). The full derivation is added with that lecture.")),
      "Question four is the biggest of Moed B: eleven points. A target q is uniform on the interval from a to b. We approximate it by a Gaussian with parameters mu and sigma squared, minimizing the KL divergence of q from p. Part a, five points: write the integral to minimize, dropping constants. Part b, three points: the best mu. Part c, three points: the best sigma squared, both in terms of a and b. It is a calculus question: derivatives set to zero, as in ridge. The KL divergence comes in a later lecture, with the full derivation."),
    S(bullets("How to use these two exams", [
        "Now: sit Moed B Q1, Q2, Q5 to Q8, Q10 to Q12 and Moed A Q1 to Q5 and Q8 without notes, at 1.5 minutes per point, after you have watched their videos.",
        "Compare your answer to the official answer (exams/*_Answer.pdf): did you name the key line? Did you justify?",
        "Later: Moed B Q3, Q4 and Moed A Q7, Q10, Q11, Q12 get their walkthroughs in later videos.",
        "Then: video 18 gives fresh exam-style calculation problems with the same structure."]),
      "How to use these two exams. Sit the questions you have already watched without notes, with the time plan of one and a half minutes per point. Then compare with the official answer: did you name the key line, did you justify? The questions on later lectures get their walkthroughs in later videos. And video eighteen gives you fresh exam style calculation problems with the same structure."),
    S(bullets("Summary", [
        "The lecturer's exam: 3 hours, 12 questions, calculator only, clear and concise answers, justify each answer (Moed B), English or Hebrew.",
        "'I do not know' alone = 20% of the section. Never leave a section blank. Plan 1.5 minutes per point, 30 minutes to check.",
        "Hebrew command words: justify, explain, compute, prove or disprove, describe, sketch. Read the English copy too.",
        "Marking: key line + numbers + reason; state assumptions. Mistakes: one VC direction, forgetting I, pooling parameters, accuracy on imbalance.",
        "Every Moed B and Moed A question has its video on the maps. Later videos: Moed B Q3, Q4 and Moed A Q7, Q10, Q11, Q12."]),
      "Let's summarize. The lecturer's exam: three hours, twelve questions, calculator only, clear and concise answers, justify each answer, English or Hebrew. The I do not know line alone gives twenty percent, so never leave a section blank. Plan one and a half minutes per point and keep thirty minutes to check. Learn the Hebrew command words. Marking rewards the key line, the numbers and the reason, and your stated assumptions. The typical mistakes: one direction of a VC proof, forgetting the identity in ridge, parameters for pooling, and accuracy on imbalanced data. And the maps tell you where each question lives.", chapter="Summary"),
    S(bullets("Answer from memory before video 18", [
        "1. What does the 'I do not know' rule give, and what must you NOT do with it?",
        "2. Plan the three hours: solving and checking minutes, and the time for a 6-point and a 12-point question.",
        "3. Name the video for Moed B Q1, Q5, Q8, Q11 and Moed A Q1, Q4, Q5, and say what each asks.",
        "Then sit Moed B Q1, Q5 and Q6 alone, timed (about 9 minutes for a 6 point question), and compare with the official answers."]),
      "Before video eighteen, close your notes and answer three questions. One: what does the I do not know rule give, and what must you not do with it? Two: plan the three hours: the solving and checking minutes, and the time for a six point and a twelve point question. Three: name the video for Moed B questions one, five, eight and eleven, and Moed A questions one, four and five, and say what each asks. Then sit Moed B questions one, five and six alone, timed, and compare with the official answers. In the next video, new calculation problems."),
]

# ======================================================================
QUESTIONS = [{'q': "In an exam in this course you cannot solve a section. Which line gives you 20% of that section's points?",
  'options': ['Leaving it blank', 'Writing "I do not know" and nothing else', 'Writing "I do not know" followed by a guess', 'Writing a long answer'],
  'answer': 1,
  'explain': 'Only "I do not know" with no additional text gives 20%. Blank gives 0, and extra text breaks the rule. (Rule printed in both the lecturer '
             '2026 exams.)',
  'exam': True},
 {'q': "Which of these is NOT allowed or required in the lecturer's 2026 exams?",
  'options': ['A calculator', 'Answering in English or Hebrew', 'A formula sheet', 'Writing answers in the exam notebook'],
  'answer': 2,
  'explain': 'No auxiliary material except a calculator: there is no formula sheet, so you must know the formulas. Nothing written on the question '
             'sheet is graded.',
  'exam': True},
 {'q': 'Moed B adds a rule to the instructions of Moed A. Which one?',
  'options': ['Justify each answer', 'Use only English', 'Answers must be long', 'Two questions only'],
  'answer': 0,
  'explain': "Moed B: 'justify each answer'. Even a one-word answer needs a reason. (Both exams also say: clear and concise.)",
  'exam': True},
 {'q': 'An exam is 3 hours for 100 points. With a plan of 150 minutes solving and 30 minutes checking, about how long for a 12-point question?',
  'options': ['6 minutes', '18 minutes', '36 minutes', '60 minutes'],
  'answer': 1,
  'explain': '150 minutes / 100 points = 1.5 minutes per point, so 12 points is about 18 minutes. (A suggested plan, not an official rule.)'},
 {'q': 'Moed B Q2(b): why do gradients vanish or explode in an RNN?',
  'options': ['The loss function is not convex',
              'The same matrix W_D is multiplied in at every time step, so BPTT gives a power of W_D: eigenvalues below 1 vanish, above 1 explode',
              'The learning rate is too small',
              'There are too many training examples'],
  'answer': 1,
  'explain': '(Like 2026 Moed B, Q2b.) Parameter sharing plus the chain rule gives a product of L factors, about (W_D)^L.',
  'exam': True},
 {'q': 'Moed B Q5.1: for X = R^d and Y = {-1, +1}, what is the VC dimension of the class of ALL functions?',
  'options': ['d', 'd + 1', '2^d', 'infinity'],
  'answer': 3,
  'explain': '(2026 Moed B, Q5.1.) Every labeling of every finite set is realized by some function, so sets of any size are shattered.',
  'exam': True},
 {'q': 'Prove or disprove (Moed B Q5.2 style): H1 is contained in H2 and VCdim(H1) = d. Then VCdim(H2) >= d.',
  'open': True,
  'explain': '(Like 2026 Moed B, Q5.2.) True. H1 shatters some set C of d points, so every label vector on C is produced by some h in H1. '
             'Since H1 is contained in H2, the same h is in H2. So H2 shatters C and VCdim(H2) >= d. Do not look for a counterexample.',
  'exam': True},
 {'q': 'Moed B Q7-style: z = 0.5 x 4 + 1.2 x 2 - 3. What is P(spam) = sigmoid(z), roughly?',
  'options': ['0.50', '0.80', '0.20', '0.99'],
  'answer': 1,
  'explain': '(Like 2026 Moed B, Q7.3.) z = 1.4, e^(-1.4) = 0.2466, probability 1 / 1.2466 = 0.802.',
  'exam': True},
 {'q': 'Moed B Q7.2: a 10-class logistic regression printed its logits but crashed before the softmax. Can he compute the accuracy?',
  'options': ['Yes: softmax is monotonic, so the argmax of the logits is the predicted class',
              'No: the probabilities are needed',
              'Only for two classes',
              'Only after normalizing the logits'],
  'answer': 0,
  'explain': '(2026 Moed B, Q7.2.) Softmax never changes the order of the numbers; accuracy only needs the predicted class.',
  'exam': True},
 {'q': 'Moed B Q10(c): the threshold of a probabilistic classifier is lowered from 0.5 to 0.1. What generally happens?',
  'options': ['Recall goes up, precision goes down', 'Recall goes down, precision goes up', 'Both go up', 'Both are unchanged'],
  'answer': 0,
  'explain': '(2026 Moed B, Q10c.) More examples are called positive: more true positives (recall up), but many more false positives '
             "(precision down). Say 'generally'.",
  'exam': True},
 {'q': "Moed B Q10(b): 1% of the population is sick and a model says 'healthy' for everybody. What are its accuracy and F1?",
  'options': ['Accuracy 99%, F1 0', 'Accuracy 1%, F1 99%', 'Accuracy 99%, F1 99%', 'Accuracy 50%, F1 50%'],
  'answer': 0,
  'explain': '(Like 2026 Moed B, Q10b and Moed A Q8b.) TP = 0, so recall = 0 and F1 = 0, while accuracy is 99%.',
  'exam': True},
 {'q': 'Moed B Q11(b): with millions of features, why is the ridge closed form impractical?',
  'options': ['Inverting the d x d matrix costs O(d^3) time and O(d^2) memory',
              'Ridge has no closed form',
              'lambda must be zero',
              'X^T X is not symmetric'],
  'answer': 0,
  'explain': '(2026 Moed B, Q11b.) SGD costs O(d) per step and never inverts a matrix.',
  'exam': True},
 {'q': 'Moed A Q8(a): a point far from the boundary, deep inside its class, is added and both models are retrained. Which one does not change?',
  'options': ['Hard SVM: only the support vectors matter',
              'Logistic regression: it ignores far points',
              'Both change a lot',
              'Neither changes at all'],
  'answer': 0,
  'explain': '(2026 Moed A, Q8a.) A far correct point has hinge loss 0 and is not a support vector. Logistic regression sums the loss over all '
             'points, so it may shift slightly.',
  'exam': True},
 {'q': 'Write the answer to Moed B Q10(a) and (c): a model detects a fatal, contagious disease present in 1% of the population. Which metric do you '
       'maximize, and what happens when you lower the threshold from 0.5 to 0.1?',
  'open': True,
  'explain': '(Like 2026 Moed B, Q10.) Maximize recall: a missed sick person (false negative) is extremely costly, and we accept more false '
             "alarms (lower precision). Lowering the threshold makes 'sick' easier to predict: recall goes up (more TP, fewer FN), precision goes "
             'down (many more healthy people flagged: FP up).',
  'exam': True}]

EXAM_FOCUS = ["The rules: calculator only, no formula sheet, clear and concise, justify each answer (Moed B), the 'I do not know' line gives 20% only if nothing "
 'else is written.',
 'A time plan: about 1.5 minutes per point, 30 minutes to check; cover all twelve questions before perfecting any.',
 'Write each answer as: the key line, the numbers, the reason. Proofs in numbered steps; state your assumptions.',
 'How answers are marked: key line, numbers, reason; proofs in numbered steps; state assumptions; justify every answer in Moed B.',
 'Typical mistakes: VC with only one direction, forgetting the identity in lambda I, counting parameters for pooling, quoting accuracy on imbalanced '
 "data, writing 'I do not know' plus text.",
 'The map: every Moed B and Moed A question has a topic video (Moed B Q3, Q4 and Moed A Q7, Q10, Q11, Q12 come in later videos).']

EXAM_PRACTICE = ['2026 Moed B, Question 1 (K-means) (exams/IML_2026_Moed_B.pdf, page 2); official answer: exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed B, Question 2 (vanishing and exploding gradients in an RNN: part a and the general argument of part b) '
 '(exams/IML_2026_Moed_B.pdf, page 3); official answer: exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed B, Question 5 (VC dimension) and Question 6 (random forest) (exams/IML_2026_Moed_B.pdf); official answer: '
 'exams/IML_2026_Moed_B_Answer.pdf',
 '2026 Moed B, Questions 7, 8, 10, 11 and 12 (exams/IML_2026_Moed_B.pdf); official answer: exams/IML_2026_Moed_B_Answer.pdf. Sit them '
 'in one sitting, timed at 1.5 minutes per point (about 90 minutes).',
 '2026 Moed A, Questions 1 to 5 and 8 (exams/IML_2026_Moed_A.pdf); official answer: exams/IML_2026_Moed_A_Answer.pdf',
 'Later (not yet taught): 2026 Moed B Questions 3 and 4 (dropout, stochastic depth, KL divergence); Moed A Questions 7, 10, 11 and 12 '
 '(exams/IML_2026_Moed_A.pdf).']

RECITATION_PRACTICE = ['Recitation 4, slides 18-26: VC dimension proofs (shattering and impossible labelings), the style of Moed B Q5 and Moed A Q1.',
 'Recitation 2 (or the K-means exercise in Ex/): one K-means step by hand on a small 1D set, the style of Moed B Q1.',
 'Write out by hand, closed book, the notebook answers of this video for Moed B Q1, Q2, Q5 and Q6, then compare with the official answers.',
 'Recitation 1 (math toolkit): gradient of a squared norm, the tool behind Moed B Q11(a) and (c).',
 'Recitation 7, slides 5-25: backpropagation by hand, the style of Moed A Q4.',
 'Write out by hand, closed book, the notebook answers of this video for Moed B Q7, Q10 and Q11, then compare with the official answers.']

CHEATSHEET = ['Rules: 3 hours, 12 questions, 100 points, calculator only, no formula sheet. Clear and concise; Moed B: justify each answer. English or Hebrew.',
 "'I do not know' alone in a section = 20% of its points. Blank = 0. Extra text next to it cancels the rule.",
 'Time plan: 1.5 min per point (150 min), 30 min to check. 6 points = 9 min, 12 points = 18 min.',
 'Hebrew command words: נמקו justify, הסבירו explain, חשבו compute, הוכיחו או הפריכו prove or disprove, תארו describe, ציינו state, סעיף section, '
 'ניקוד points.',
 'Marking: key line + the numbers + the reason; 2 to 6 points per part; proofs in numbered steps; state assumptions; Moed B: justify every answer.',
 "Typical mistakes: one VC direction only; forgetting I; pooling parameters; accuracy on imbalanced data; 'I do not know' plus text.",
 'Moed B map: Q1 K-means (video 5), Q2 RNN gradients (19a), Q3 dropout and Q4 KL (later), Q5 VC (6), Q6 forest (8), Q7 and Q12 logistic and SGD '
 '(11), Q8 CNN (16b), Q9 attention (19b), Q10 metrics (13), Q11 ridge (10, 11).',
 'Moed A map: Q1 VC squares (6), Q2 tree vs kNN (4, 7), Q3 ridge (10), Q4 backprop (14b), Q5 1D conv (16a), Q6 and Q9 attention (19b), Q8 logistic '
 'vs SVM (12, 13); later: Q7 normalization, Q10 PCA, Q11 text generation, Q12 optimizers.',
 'Habits: with reference to the equation means write the equation; the eigenvalue lambda is not the ridge lambda.']

FLASHCARDS = [{'front': "What does 'I do not know' give in an exam in this course?",
  'back': 'Writing "I do not know" and NOTHING else in a section gives 20% of that section\'s points. Blank gives 0. Extra text cancels the rule.',
  'exam': True},
 {'front': 'The lecturer exam format?',
  'back': '3 hours, 12 questions, 100 points, calculator only (no formula sheet). Clear and concise answers. Moed B: justify each answer. English or '
          'Hebrew, notebook only.',
  'exam': True},
 {'front': 'Time plan for a 3-hour, 100-point exam?',
  'back': 'About 1.5 minutes per point = 150 minutes, plus 30 minutes to check. 6 points about 9 min, 12 points about 18 min. Stuck 2 minutes: write '
          'one sentence and move on.',
  'exam': False},
 {'front': 'Hebrew exam words: נמקו, הסבירו, חשבו, הוכיחו או הפריכו?',
  'back': 'justify, explain, compute, prove or disprove. (Also תארו describe, ציינו state, שרטטו סקיצה sketch, סעיף section, ניקוד points.)',
  'exam': False},
 {'front': 'Why read the English copy of a question?',
  'back': 'Every question is printed in Hebrew and then repeated in English. Technical terms (Dropout, Uniform, Self-Attention) are in English '
          'anyway. Typos exist (Moed B Q2 labels the parts b, c in English: they are a, b).',
  'exam': False},
 {'front': 'Moed B Q1: K-means, X = {2,3,8,12}, c1 = 2, c2 = 10?',
  'back': 'Clusters {2,3} and {8,12}. New centroids: means 2.5 and 10. L2 gives the mean update. Converged.',
  'exam': True},
 {'front': 'Moed B Q2: why do gradients vanish or explode in an RNN?',
  'back': 'The same W_D is used at every step (parameter sharing); BPTT multiplies L factors, about (W_D)^L. Eigenvalues < 1: goes to 0 (vanishing). '
          '> 1: goes to infinity (exploding).',
  'exam': True},
 {'front': 'Moed B Q2(a): define vanishing and exploding gradients.',
  'back': 'Vanishing: the gradient tends to 0 going backward, the early parts stop learning. Exploding: the gradient becomes huge or NaN, updates '
          'are aggressive and unstable.',
  'exam': True},
 {'front': 'Moed B Q5: VC dimension of all functions; H1 subset of H2?',
  'back': 'Infinity (every labeling of any finite set). True: VCdim(H2) >= VCdim(H1); the d-set shattered by H1 is shattered by H2.',
  'exam': True},
 {'front': 'Moed B Q6: remove feature subsampling in a random forest?',
  'back': 'Correlation between trees increases, generalization error increases (averaging less effective). The other decorrelating factor: bagging.',
  'exam': True},
 {'front': 'Moed B Q7: three answers?',
  'back': 'Cross-entropy loss. Yes, accuracy from logits: softmax is monotonic, take argmax. z = 0.5*4 + 1.2*2 - 3 = 1.4, P = sigmoid(1.4) = 0.802.',
  'exam': True},
 {'front': 'Moed B Q8: shapes and parameters?',
  'back': 'Conv: 32x32x16; pool: 16x16x16. Parameters: 16 x (3*3*3 + 1) = 448, pooling 0. Receptive field of two 3x3 layers: 5x5.',
  'exam': True},
 {'front': 'Moed B Q10: metrics for a rare fatal disease?',
  'back': 'Maximize recall (a missed sick person is costly). F1 over accuracy (all-healthy has 99% accuracy but recall 0, F1 0). Lower threshold: '
          'recall up, precision down.',
  'exam': True},
 {'front': 'Moed B Q11(a): derive the ridge solution.',
  'back': 'grad = 2X^T(Xw - y) + 2 lambda w = 0, so X^T X w - X^T y + lambda w = 0; factor (X^T X + lambda I) w = X^T y (do not forget the I); w = '
          '(X^T X + lambda I)^(-1) X^T y.',
  'exam': True},
 {'front': 'Moed B Q11(b, c): closed form versus SGD?',
  'back': 'Closed form inverts a d x d matrix: O(d^3) time, O(d^2) memory. SGD costs O(d) per step: w <- w - eta [2 (x_i^T w - y_i) x_i + 2 lambda '
          'w].',
  'exam': True},
 {'front': 'Moed B Q12: mini-batch and a fluctuating loss?',
  'back': 'Advantages: memory, faster updates, helpful noise. Loss falls then jumps: learning rate too high; decrease it, e.g. with a scheduler.',
  'exam': True},
 {'front': "What earns points in the lecturer's marking?",
  'back': 'The key line, the numbers and the reason; each part is 2 to 6 points; proofs in numbered steps; clearly stated assumptions are accepted '
          '(Moed A Q5); Moed B: justify every answer.',
  'exam': True},
 {'front': "Typical mistakes in the lecturer's exam questions?",
  'back': 'VC: one direction only. Ridge: forgetting I, swapping the lambdas. CNN: parameters for pooling, forgetting the bias. Moed A Q2: k = depth '
          'vs k = neighbours go opposite ways. Accuracy on imbalanced data.',
  'exam': True},
 {'front': 'Which video solves each Moed B question?',
  'back': 'Q1 K-means: video 5. Q2 RNN gradients: 19a. Q5 VC: 6. Q6 forest: 8. Q7 and Q12: 11. Q8 CNN: 16b. Q9 attention: 19b. Q10 metrics: 13. Q11 '
          'ridge: 10 and 11. Later: Q3 dropout and stochastic depth, Q4 KL divergence.',
  'exam': True},
 {'front': 'Which video solves each Moed A question?',
  'back': 'Q1 VC squares: 6. Q2 tree vs kNN: 4 and 7. Q3 ridge: 10. Q4 backprop: 14b. Q5 1D conv: 16a. Q6 and Q9 attention: 19b. Q8 logistic vs SVM: '
          '12 and 13. Later: Q7 normalization, Q10 PCA, Q11 text generation, Q12 momentum and Adam.',
  'exam': True}]

