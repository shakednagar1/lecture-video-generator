"""Render contact sheets for a script without building audio or video.

Usage: python generator/preview.py courses/iml scripts/videoNN.py
Writes <course>/cache/previewNN/sheet*.png (12 scenes per sheet) and prints scene count, words and estimated minutes.
"""
import importlib.util, os, re, sys
GEN = os.path.dirname(os.path.abspath(__file__))
os.environ["COURSE_DIR"] = HERE = os.path.abspath(sys.argv[1])
sys.path.insert(0, GEN)
from engine import Ctx, exam_badge
from PIL import Image

path = sys.argv[2] if os.path.exists(sys.argv[2]) else os.path.join(HERE, sys.argv[2])
s = importlib.util.spec_from_file_location("v", path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
nn = os.path.splitext(os.path.basename(path))[0].replace("video", "")
out = os.path.join(HERE, "cache", f"preview{nn}")
os.makedirs(out, exist_ok=True)
chs = [x.chapter for x in m.SCENES if x.chapter]
ctx = Ctx(m.VIDEO, chs[0] if chs else "", chs)
frames = []
for x in m.SCENES:
    if x.chapter: ctx.chapter = x.chapter
    im = x.draw(ctx)
    if x.exam is not None: exam_badge(im, x.exam)
    frames.append(im)
for k in range(0, len(frames), 12):
    sh = Image.new("RGB", (1920, 1440), "black")
    for j, im in enumerate(frames[k:k + 12]):
        sh.paste(im.resize((640, 360)), ((j % 3) * 640, (j // 3) * 360))
    sh.save(os.path.join(out, f"sheet{k // 12}.png"))
words = sum(len(x.say.split()) for x in m.SCENES)
print(f"{len(frames)} scenes, {words} words, about {words / 140:.0f} min, {len(chs)} chapters -> {out}")
