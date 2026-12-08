"""Build several videos ONE AT A TIME (keeps the computer responsive), skipping ones already built.

Usage: python generator/build_all.py courses/iml [--force] scripts/video01.py scripts/video02.py ...
       python generator/build_all.py courses/iml          (all scripts that have no MP4 yet)
"""
import glob, importlib.util, os, subprocess, sys, time
GEN = os.path.dirname(os.path.abspath(__file__))
COURSE = os.path.abspath(sys.argv[1])
os.environ["COURSE_DIR"] = COURSE
sys.path.insert(0, GEN)
VIDEOS = os.path.join(COURSE, "videos")
args = [a for a in sys.argv[2:] if not a.startswith("--")]
force = "--force" in sys.argv
files = args or sorted(glob.glob(os.path.join(COURSE, "scripts", "video*.py")))
for f in files:
    path = f if os.path.isabs(f) else os.path.join(COURSE, f)
    s = importlib.util.spec_from_file_location("v", path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    vid = m.VIDEO["id"]
    done = os.path.exists(os.path.join(VIDEOS, vid + ".mp4")) and os.path.exists(os.path.join(COURSE, "data", vid + ".json"))
    if not force and done:  # the JSON is written only after a successful build
        print(f"skip {vid} (already built)", flush=True); continue
    t = time.time()
    for attempt in range(1, 6):  # the voice needs internet: if it drops, wait and try again
        r = subprocess.run([sys.executable, os.path.join(GEN, "build.py"), COURSE, path])
        if r.returncode == 0: break
        print(f"retry {vid} in {60 * attempt} s", flush=True)
        time.sleep(60 * attempt)
    print(f"{'OK ' if r.returncode == 0 else 'FAILED '}{vid} in {(time.time() - t) / 60:.1f} min", flush=True)
