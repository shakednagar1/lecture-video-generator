"""Lecture video engine: turns a Python "scene" script into a narrated MP4 with chapters and captions.

A video script is a Python file that defines VIDEO (metadata) and SCENES (a list of Scene).
Each Scene has a visual (a function that draws on a PIL image) and narration text.

The engine works on one course folder at a time (see courses/iml, courses/networks). The folder is taken from
the COURSE_DIR environment variable, which generator/build.py and generator/preview.py set for you.
Per-course settings (name, voice, colour theme, where the source PDFs live) come from <course>/course.json.

Output: <course>/videos/<id>.mp4 and <id>.vtt, plus chapter/question data in <course>/course-data.js
"""
import asyncio, hashlib, json, os, re, subprocess, wave, math
from dataclasses import dataclass, field
from typing import Callable, Optional
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

COURSE_DIR = os.path.abspath(os.environ.get("COURSE_DIR", os.getcwd()))
_cfg_path = os.path.join(COURSE_DIR, "course.json")
CFG = json.load(open(_cfg_path, encoding="utf-8")) if os.path.exists(_cfg_path) else {}

W, H = 1920, 1080
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = CFG.get("voice", "en-US-AndrewNeural")
RATE = CFG.get("rate", "-5%")
ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(COURSE_DIR, "cache")      # narration audio cache and temporary frames (git-ignored)
NOTES_DIR = os.path.join(COURSE_DIR, CFG.get("sources", "sources"))  # original course PDFs (not in the repo)
COURSE_NAME = CFG.get("name", "Course")

# ---------- theme (dark) ----------
# Defaults are the IML theme; a course can override any colour in course.json -> "theme".
_T = CFG.get("theme", {})
def _c(name, default):
    return tuple(_T.get(name, default))
BG = _c("BG", (32, 26, 78))          # page background
CARD = _c("CARD", (52, 44, 118))     # card / box fill
INK = _c("INK", (255, 255, 255))     # main text
GREY = _c("GREY", (196, 190, 240))   # secondary text
DIM = _c("DIM", (110, 100, 170))     # inactive elements
NAVY = _c("NAVY", (253, 216, 53))    # primary accent: titles, outlines
PURPLE = NAVY                        # kept for older scripts: PURPLE is the title/accent colour
PALE_GR = _c("PALE_GR", (30, 92, 80))
EDGE = _c("EDGE", (96, 86, 170))
PALE_PK = _c("PALE_PK", (110, 40, 100))
PANEL2 = _c("PANEL2", (44, 38, 100))
CYAN = _c("CYAN", (56, 222, 255))
PINK = _c("PINK", (255, 121, 198))
ORANGE = _c("ORANGE", (255, 159, 67))
TEAL = _c("TEAL", (46, 230, 190))
RED = _c("RED", (255, 107, 107))
GREEN = _c("GREEN", (110, 240, 140))
LIGHT = CARD
PALE_OR = _c("PALE_OR", (92, 56, 70))    # tinted card: orange
PALE_TE = _c("PALE_TE", (30, 80, 110))   # tinted card: teal
PALE_RE = _c("PALE_RE", (100, 40, 80))   # tinted card: red
PALE_PU = _c("PALE_PU", (70, 56, 140))   # tinted card: purple

_fonts = {}
def font(size, bold=False, italic=False, mono=False):
    name = "consola.ttf" if mono else ("segoeuib.ttf" if bold else ("segoeuii.ttf" if italic else "segoeui.ttf"))
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(name, size)
    return _fonts[k]

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, xy, text, size=40, color=INK, bold=False, maxw=1700, spacing=1.3, italic=False, align="left"):
    f = font(size, bold, italic)
    x, y = xy
    for para in text.split("\n"):
        for line in wrap(d, para, f, maxw):
            if align == "center":
                d.text((x - d.textlength(line, font=f) / 2, y), line, font=f, fill=color)
            else:
                d.text((x, y), line, font=f, fill=color)
            y += int(size * spacing)
    return y

def center_text(d, cx, cy, text, size=36, color=INK, bold=False, maxw=None):
    f = font(size, bold)
    lines = [l for para in text.split("\n") for l in (wrap(d, para, f, maxw) if maxw else [para])]
    lh = int(size * 1.25)
    y = cy - lh * len(lines) / 2
    for line in lines:
        d.text((cx - d.textlength(line, font=f) / 2, y), line, font=f, fill=color)
        y += lh

def box(d, xy, text="", fill=LIGHT, outline=EDGE, size=34, color=INK, bold=False, radius=18, width=3):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    if text:
        center_text(d, (x0 + x1) / 2, (y0 + y1) / 2, text, size, color, bold, maxw=(x1 - x0) - 20)

def arrow(d, p0, p1, color=NAVY, width=6, head=22, label=None, label_size=30, label_offset=(0, -40), both=False):
    d.line([p0, p1], fill=color, width=width)
    def tip(a, b):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        pts = [b, (b[0] - head * math.cos(ang - 0.45), b[1] - head * math.sin(ang - 0.45)),
               (b[0] - head * math.cos(ang + 0.45), b[1] - head * math.sin(ang + 0.45))]
        d.polygon(pts, fill=color)
    tip(p0, p1)
    if both: tip(p1, p0)
    if label:
        mx, my = (p0[0] + p1[0]) / 2 + label_offset[0], (p0[1] + p1[1]) / 2 + label_offset[1]
        center_text(d, mx, my, label, label_size, color)

def circle(d, c, r, fill=LIGHT, outline=PURPLE, width=3, text=None, size=28):
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill, outline=outline, width=width)
    if text: center_text(d, c[0], c[1], text, size)

# ---------- frame ----------
@dataclass
class Ctx:
    video: dict
    chapter: str
    chapters: list = field(default_factory=list)

def exam_badge(im, note):
    """Pink pill top-right: marks content that keeps appearing on past exams."""
    d = ImageDraw.Draw(im)
    label = "IMPORTANT FOR THE EXAM"
    f1, f2 = font(30, True), font(24)
    w = max(d.textlength(label, font=f1), d.textlength(note, font=f2) if note else 0) + 56
    x1, x0, y0 = W - 70, W - 70 - w, 100
    d.rounded_rectangle([x0, y0, x1, y0 + (100 if note else 58)], radius=18, fill=PALE_PK, outline=PINK, width=3)
    d.text((x0 + 28, y0 + 11), label, font=f1, fill=PINK)
    if note: d.text((x0 + 28, y0 + 56), note, font=f2, fill=INK)
    return im

def stepper(d, ctx, y=H - 50, small=True):
    """Chapter progress dots along the bottom, current chapter filled."""
    n = len(ctx.chapters)
    if n < 2: return
    x0, x1 = 760, W - 80
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    cur = ctx.chapters.index(ctx.chapter) if ctx.chapter in ctx.chapters else -1
    d.line([(x0, y), (x1, y)], fill=DIM, width=2)
    for i, x in enumerate(xs):
        r = 9 if i == cur else 6
        d.ellipse([x - r, y - r, x + r, y + r], fill=(PURPLE if i <= cur else BG), outline=(PURPLE if i <= cur else DIM), width=2)
    if cur >= 0:
        lbl = ctx.chapter
        d.text((80, y - 18), f"{cur + 1}/{n}  ·  {lbl}", font=font(26), fill=GREY)

def base(ctx: Ctx, title: Optional[str] = None):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((80, 48), title or ctx.chapter, font=font(48, True), fill=PURPLE)
    tag = f"{ctx.video.get('group', 'Lecture ' + str(ctx.video['lecture']))} · Video {ctx.video.get('label', ctx.video['number'])}"
    f = font(26)
    d.text((W - 80 - d.textlength(tag, font=f), 62), tag, font=f, fill=GREY)
    stepper(d, ctx)
    return im, d

# ---------- scene ----------
@dataclass
class Scene:
    draw: Callable  # (ctx) -> PIL.Image
    say: str
    chapter: Optional[str] = None  # starts a new chapter if set
    pause: float = 0.7  # silence after narration (seconds)
    exam: Optional[str] = None  # if set, show an "Important for the exam" badge with this short note

# ---------- visual builders ----------
def title_card(video):
    def f(ctx):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        text_block(d, (W / 2, 170), COURSE_NAME, 32, GREY, align="center")
        pill = f"{video.get('group', 'Lecture ' + str(video['lecture']))}  ·  {video['lecture_title']}"
        fp = font(40, True); pw = d.textlength(pill, font=fp)
        d.rounded_rectangle([W / 2 - pw / 2 - 36, 240, W / 2 + pw / 2 + 36, 316], radius=38, fill=PALE_PU, outline=PURPLE, width=3)
        d.text((W / 2 - pw / 2, 252), pill, font=fp, fill=PURPLE)
        text_block(d, (W / 2, 380), f"Video {video.get('label', video['number'])}", 44, CYAN, True, align="center")
        tsize = 92 if d.textlength(video["title"], font=font(92, True)) <= 1650 else 68
        ty = text_block(d, (W / 2, 440), video["title"], tsize, INK, True, maxw=1700, spacing=1.15, align="center")
        text_block(d, (W / 2, max(600, ty + 25)), video.get("subtitle", ""), 34, GREY, maxw=1400, align="center")
        # big chapter stepper
        n = len(ctx.chapters)
        if n > 1:
            x0, x1, y = 260, W - 260, 820
            d.line([(x0, y), (x1, y)], fill=DIM, width=3)
            for i, c in enumerate(ctx.chapters):
                x = x0 + (x1 - x0) * i / (n - 1)
                d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(PURPLE if i == 0 else BG), outline=(PURPLE if i == 0 else GREY), width=3)
                center_text(d, x, y, str(i + 1), 24, (BG if i == 0 else GREY), True)
                gap = (x1 - x0) / (n - 1)
                stagger = gap < 240 and i % 2 == 1  # alternate label rows so neighbours never collide
                center_text(d, x, y + (118 if stagger else 62), c, 22, (PURPLE if i == 0 else GREY), i == 0, maxw=min(230, 2 * gap - 20 if gap < 240 else gap - 16))
        return im
    return f

def bullets(title, items, upto=None, note=None, highlight_last=True):
    """items: list of str (may start with '  ' for sub-bullet). Show first `upto` items."""
    def f(ctx):
        im, d = base(ctx, title)
        y = 190
        n = len(items) if upto is None else upto
        for i, it in enumerate(items[:n]):
            sub = it.startswith("  ")
            txt = it.strip()
            x = 160 if sub else 100
            size = 40 if sub else 48
            active = highlight_last and upto is not None and i == n - 1
            col = INK if (active or upto is None) else GREY
            dot = PURPLE if active or upto is None else DIM
            d.ellipse([x, y + size * 0.45, x + 16, y + size * 0.45 + 16], fill=dot) if not sub else d.rectangle([x, y + size * 0.5, x + 14, y + size * 0.5 + 6], fill=dot)
            y = text_block(d, (x + 40, y), txt, size, col, bold=(active and not sub), maxw=W - x - 200) + 18
        if note:
            box(d, (100, 880, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=36)
        return im
    return f

def bullet_steps(title, pairs, note=None):
    """pairs: list of (bullet_text, narration). Returns scenes revealing one bullet at a time."""
    items = [p[0] for p in pairs]
    return [Scene(bullets(title, items, i + 1, note if i == len(items) - 1 else None), p[1]) for i, p in enumerate(pairs)]

def definition(term, meaning, example=None, title="Definition"):
    def f(ctx):
        im, d = base(ctx, title)
        box(d, (140, 190, W - 140, 300), term, fill=PALE_PU, outline=PURPLE, size=54, color=PURPLE, bold=True)
        text_block(d, (180, 370), meaning, 50, INK, maxw=W - 360)
        if example:
            box(d, (140, 780, W - 140, 960), "", fill=PALE_TE, outline=TEAL)
            text_block(d, (180, 805), "Example: " + example, 38, TEAL, maxw=W - 400)
        return im
    return f

def question_card(q, options=None, answer=None, explain=None):
    def f(ctx):
        im, d = base(ctx, "Pause and think")
        box(d, (120, 150, W - 120, 380), "", fill=PALE_PU, outline=PURPLE)
        text_block(d, (170, 180), q, 50, INK, bold=True, maxw=W - 340)
        y = 430
        for i, o in enumerate(options or []):
            ok = answer is not None and i == answer
            fill = PALE_GR if ok else (CARD if answer is None else PANEL2)
            outl = GREEN if ok else EDGE
            box(d, (160, y, W - 160, y + 90), "", fill=fill, outline=outl, width=4 if ok else 2)
            d.text((190, y + 20), f"{'ABCD'[i]})  {o}", font=font(40, ok), fill=(GREEN if ok else (INK if answer is None else DIM)))
            y += 110
        if answer is not None and explain:
            text_block(d, (160, y + 10), explain, 38, GREEN, maxw=W - 320)
        return im
    return f

def pause_question(q, options, answer, explain, say_q, say_a, think=5.0):
    return [Scene(question_card(q, options), say_q + " Pause the video if you need more time.", pause=think),
            Scene(question_card(q, options, answer, explain), say_a)]

_pdf_cache = {}
def slide_image(pdf_rel, page, caption=None, title=None, crop=None, zoom_box=(120, 140, W - 120, 1010)):
    """Show a page from the original lecture PDF (page is 1-based)."""
    def f(ctx):
        import pymupdf
        im, d = base(ctx, title)
        path = os.path.join(NOTES_DIR, pdf_rel)
        key = (path, page)
        if key not in _pdf_cache and not os.path.exists(path):
            # The original course PDFs are not redistributed: draw a placeholder instead of failing.
            box(d, (120, 300, W - 120, 800), f"[ {os.path.basename(pdf_rel)}, page {page} ]. Original course slide, not included in this repository",
                fill=CARD, outline=EDGE, size=36, color=GREY)
            if caption:
                box(d, (120, 930, W - 120, 1010), caption, fill=PALE_OR, outline=ORANGE, size=32, color=INK)
            return im
        if key not in _pdf_cache:
            doc = pymupdf.open(path)
            pix = doc[page - 1].get_pixmap(dpi=160)
            _pdf_cache[key] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        src = _pdf_cache[key]
        if crop:
            w, h = src.size
            src = src.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
        x0, y0, x1, y1 = zoom_box
        if caption: y1 -= 120
        s = min((x1 - x0) / src.width, (y1 - y0) / src.height)
        img = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
        px, py = int((x0 + x1 - img.width) / 2), int(y0 + (y1 - y0 - img.height) / 2)
        d.rounded_rectangle([px - 8, py - 8, px + img.width + 8, py + img.height + 8], radius=12, fill=CARD, outline=EDGE, width=2)
        im.paste(img, (px, py))
        src = pdf_rel.replace("\\", "/").lower()
        is_exam, is_ex = src.startswith("exam"), src.startswith(("ex/", "exercises"))
        origin = ("From the official solution" if is_exam and ("answer" in src or "solved" in src) else "From the past exam" if is_exam else
                  "From the recitation slides" if src.startswith("recitations") else "From the exercise sheet" if is_ex else "From the lecture slides")
        d.text((px, py + img.height + 8), f"{origin} ({'page' if is_exam or is_ex else 'slide'} {page})", font=font(22, italic=True), fill=GREY)
        if caption:
            box(d, (120, 930, W - 120, 1010), caption, fill=PALE_OR, outline=ORANGE, size=32, color=INK)
        return im
    return f

# ---------- formulas (LaTeX-style, rendered with matplotlib mathtext, Computer Modern font) ----------
_math_cache = {}
def math_img(segments, size=60):
    """Render a formula to a transparent RGBA image.
    segments: a LaTeX string (no $ needed), or a list of (latex, colour) pieces drawn left to right on one baseline,
    so parts of a formula can be coloured. size is roughly the line height in pixels.
    Words inside a formula: use \\mathrm{word} or \\text-free forms like \\mathrm{if}."""
    if isinstance(segments, str):
        segments = [(segments, INK)]
    key = (tuple((a, tuple(b)) for a, b in segments), size)
    if key in _math_cache:
        return _math_cache[key]
    import io, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["mathtext.fontset"] = "cm"
    fig = plt.figure(figsize=(40, 8), dpi=100)
    r = fig.canvas.get_renderer()
    x = 20
    for tex, col in segments:
        tex = tex if tex.startswith("$") else f"${tex}$"
        t = fig.text(x / 4000, 0.5, tex, fontsize=size * 0.72, color=tuple(c / 255 for c in col), va="baseline", ha="left")
        x = t.get_window_extent(renderer=r).x1 + size * 0.12
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    buf.seek(0)
    img = Image.open(buf).convert("RGBA"); img.load()
    _math_cache[key] = img
    return img

def formula(im, xy, segments, size=60, anchor="lt", maxw=None):
    """Paste a formula onto im. anchor: 2 letters, horizontal l/m/r + vertical t/m/b ('mm' = centred).
    maxw: shrink the formula to fit this width. Returns (x0, y0, x1, y1) of the pasted formula."""
    img = math_img(segments, size)
    if maxw and img.width > maxw:
        s = maxw / img.width
        img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    x, y = xy
    if anchor[0] == "m": x -= img.width / 2
    elif anchor[0] == "r": x -= img.width
    if anchor[1] == "m": y -= img.height / 2
    elif anchor[1] == "b": y -= img.height
    x, y = int(x), int(y)
    im.paste(img, (x, y), img)
    return (x, y, x + img.width, y + img.height)

def _greyed(segments):
    if isinstance(segments, str):
        return [(segments, GREY)]
    return [(a, GREY) for a, _ in segments]

def derivation(title, steps, upto=None, legend=None, note=None, size=56, legend_title="What each symbol means"):
    """A step-by-step derivation. steps: list of (formula, comment). Shows the first `upto` steps; the newest one is
    bright (with a purple marker), older ones grey. legend: optional list of (symbol_latex, meaning) drawn as a card
    on the right. Keep to about 6 steps per screen; start a new screen for longer derivations."""
    def f(ctx):
        im, d = base(ctx, title)
        n = len(steps) if upto is None else upto
        right = 1180 if legend else W - 100
        y = 180
        gap = max(24, min(56, int((760 - n * (size + 50)) / max(n, 1))))
        for i, (fx, comment) in enumerate(steps[:n]):
            active = upto is None or i == n - 1
            b = formula(im, (140, y), fx if active else _greyed(fx), size, maxw=right - 170)
            if active and upto is not None:
                d.rounded_rectangle([112, b[1] - 8, 120, b[3] + 8], radius=4, fill=PURPLE)
            y = b[3] + 6
            if comment:
                y = text_block(d, (140, y), comment, 28, (CYAN if active else DIM), maxw=right - 170, spacing=1.2)
            y += gap
        if legend:
            row = max(80, int(size * 0.75) + 40)
            h = 80 + row * len(legend)
            d.rounded_rectangle([1220, 225, W - 90, min(990, 225 + h)], radius=18, fill=CARD, outline=EDGE, width=2)
            d.text((1250, 241), legend_title, font=font(28, True), fill=PURPLE)
            ly = 297
            for sym, meaning in legend:
                formula(im, (1250, ly), [(sym, ORANGE)], int(size * 0.75), maxw=170)
                text_block(d, (1440, ly + 2), meaning, 28, INK, maxw=W - 1440 - 110, spacing=1.15)
                ly += row
        if note:
            box(d, (100, 900, W - 100, 1000), note, fill=PALE_OR, outline=ORANGE, size=34)
        return im
    return f

def derivation_steps(title, triples, legend=None, note=None, size=56, exam=None):
    """triples: list of (formula, comment, narration). One scene per step, revealing the derivation line by line."""
    steps = [(t[0], t[1]) for t in triples]
    return [Scene(derivation(title, steps, i + 1, legend, note if i == len(steps) - 1 else None, size), t[2], exam=exam)
            for i, t in enumerate(triples)]

def custom(title, painter):
    """painter(d, im) draws the diagram below the header."""
    def f(ctx):
        im, d = base(ctx, title)
        painter(d, im)
        return im
    return f

# ---------- build ----------
def _h(s):
    return hashlib.sha1((VOICE + RATE + s).encode()).hexdigest()[:16]

async def _tts_all(texts):
    import edge_tts
    os.makedirs(CACHE, exist_ok=True)
    sem = asyncio.Semaphore(2)  # gentle on the free voice service (too many parallel requests get refused)
    async def one(t):
        mp3 = os.path.join(CACHE, _h(t) + ".mp3")
        if os.path.exists(mp3) and os.path.getsize(mp3) > 0:
            return
        async with sem:
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(t, VOICE, rate=RATE).save(mp3)
                    return
                except Exception as e:
                    await asyncio.sleep(2 * (attempt + 1))
            # fallback: the service sometimes rejects a long text; synthesize sentence by sentence
            parts = []
            for k, sent in enumerate(_sentences(t)):
                pp = mp3 + f".part{k}"
                await edge_tts.Communicate(sent, VOICE, rate=RATE).save(pp)
                parts.append(pp)
            with open(mp3, "wb") as out:
                for pp in parts:
                    out.write(open(pp, "rb").read()); os.remove(pp)
    await asyncio.gather(*(one(t) for t in texts))

def _to_wav(mp3, wav):
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", mp3, "-ar", "24000", "-ac", "1", wav], check=True)

def _sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]

def _ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"

def build(video, scenes, outdir):
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(CACHE, video["id"])
    os.makedirs(work, exist_ok=True)
    texts = [s.say for s in scenes]
    asyncio.run(_tts_all(texts))
    # audio
    full = os.path.join(work, "full.wav")
    rate = 24000
    out = wave.open(full, "wb"); out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
    durations, cues, chapters = [], [], []
    t = 0.0
    chapter = None
    ctx = Ctx(video, "", [sc.chapter for sc in scenes if sc.chapter])
    imglist = []
    for i, s in enumerate(scenes):
        wav = os.path.join(CACHE, _h(s.say) + ".wav")
        if not os.path.exists(wav):
            _to_wav(os.path.join(CACHE, _h(s.say) + ".mp3"), wav)
        w = wave.open(wav, "rb"); frames = w.readframes(w.getnframes()); w.close()
        pad = int(rate * s.pause)
        out.writeframes(frames + b"\x00\x00" * pad)
        speech = len(frames) / 2 / rate
        dur = speech + s.pause
        if s.chapter:
            chapter = s.chapter
            chapters.append({"title": s.chapter, "start": round(t, 2)})
        ctx.chapter = chapter or (ctx.chapters[0] if ctx.chapters else video["title"])
        png = os.path.join(work, f"s{i:03d}.png")
        frame = s.draw(ctx)
        if s.exam is not None: exam_badge(frame, s.exam)
        frame.save(png)
        imglist.append((png, dur))
        # captions: split by sentence, time by length
        sents = _sentences(s.say)
        total = sum(len(x) for x in sents) or 1
        tt = t
        for x in sents:
            dd = speech * len(x) / total
            cues.append((tt, tt + dd, x)); tt += dd
        t += dur
    out.close()
    # images concat list
    lst = os.path.join(work, "imgs.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        for p, dur in imglist:
            fh.write(f"file '{p.replace(os.sep, '/')}'\nduration {dur:.3f}\n")
        fh.write(f"file '{imglist[-1][0].replace(os.sep, '/')}'\n")
    # chapters metadata
    meta = os.path.join(work, "chapters.txt")
    with open(meta, "w", encoding="utf-8") as fh:
        fh.write(";FFMETADATA1\n")
        fh.write(f"title=Lecture {video['lecture']} - Video {video.get('label', video['number'])}: {video['title']}\n")
        for j, c in enumerate(chapters):
            end = chapters[j + 1]["start"] if j + 1 < len(chapters) else t
            fh.write(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(c['start']*1000)}\nEND={int(end*1000)}\ntitle={c['title']}\n")
    mp4 = os.path.join(outdir, video["id"] + ".mp4")
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", full, "-i", meta,
                    "-map", "0:v", "-map", "1:a", "-map_metadata", "2", "-map_chapters", "2",
                    "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage", "-crf", "26", "-threads", "3",  # limited so the computer stays responsive
                    "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    # captions
    with open(os.path.join(outdir, video["id"] + ".vtt"), "w", encoding="utf-8") as fh:
        fh.write("WEBVTT\n\n")
        for a, b, x in cues:
            fh.write(f"{_ts(a)} --> {_ts(b)}\n{x}\n\n")
    return {"duration": round(t, 1), "chapters": chapters, "cues": [[round(a, 2), round(b, 2), x] for a, b, x in cues], "file": f"videos/{video['id']}.mp4", "captions": f"videos/{video['id']}.vtt"}
