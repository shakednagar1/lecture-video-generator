# Lecture Video Generator

A Python pipeline that turns a course plan into **narrated lecture videos**. Each video gets drawn slides with LaTeX
formulas, a neural text-to-speech voice-over, captions and MP4 chapters. The pipeline also builds an **offline course
website** with quizzes, cheat sheets and flashcards.

I built it to study two courses of my Computer Science degree at the Hebrew University of Jerusalem, and used it to
produce two full video courses:

| Course | Videos | Total length | Chapters | Quiz questions |
|---|---|---|---|---|
| Introduction to Machine Learning | 22 | 14.0 hours | 197 | 300 (+475 flashcards) |
| Introduction to Communication Networks | 20 | 10.6 hours | 171 | 236 (+285 flashcards) |

![Overfitting slide from the IML course](docs/img/iml-overfitting.jpg)

| | |
|---|---|
| ![Linear models](docs/img/iml-linear-models.jpg) | ![Pause-and-think quiz](docs/img/iml-pause-question.jpg) |
| ![Spanning tree protocol, networks course](docs/img/networks-spanning-tree.jpg) | Every video has a title card, chapter stepper, "pause and think" questions, worked examples and an exam badge on the parts past exams ask about. |

## How it works

```
plan.json ──► scripts/videoNN.py ──► engine.py ───────────────────────────────► videos/<id>.mp4 + .vtt
 (what to     (scenes: a drawing      ├─ slides: PIL drawing + matplotlib LaTeX     (chapters, captions)
  cover)       function + narration)  ├─ narration: edge-tts, cached per sentence
                                      └─ ffmpeg: frames + audio, chapter metadata
                                                        │
                         build.py ◄─────────────────────┘
                            └─► data/<id>.json ──► course-data.js ──► Course.html (offline website)
```

1. **Plan.** `plan.json` lists the videos: topic, source slides, and the recitation that practises it.
2. **Script.** Each video is a Python file with a list of `Scene`s. A scene is a drawing function plus the sentence
   the narrator says over it. Scenes can start a chapter or carry an "important for the exam" badge. The file also
   holds the video's quiz, cheat sheet and flashcards.
3. **Render.** `generator/engine.py` draws every scene at 1920×1080 with Pillow. It renders formulas with
   matplotlib mathtext (colour-coded parts and step-by-step derivations) and has a library of helpers: boxes,
   arrows, bullet builds, definition cards, quiz cards and embedded PDF slides.
4. **Narrate.** The narration is synthesised with `edge-tts` (Microsoft neural voices). The audio is cached by a
   hash of the text, so rebuilding a video after an edit only synthesises the changed sentences. The audio length
   of each scene sets how long its slide stays on screen.
5. **Encode.** ffmpeg (through `imageio-ffmpeg`) joins the frames and audio into an MP4 with embedded chapter markers.
   It also writes a WebVTT caption file timed sentence by sentence.
6. **Publish.** `generator/build.py` records each built video in `data/` and regenerates `course-data.js`.
   `Course.html` is a dependency-free single page that plays the videos with chapters, captions, quizzes,
   cheat sheets, a glossary, a past-exam map and spaced-repetition flashcards. It saves progress in `localStorage`.

Per-course settings (name, voice, colour theme) live in `course.json`, so the same engine renders both courses in
their own visual themes.

## Authoring workflow (AI agents)

The video scripts (about 46,000 lines of scene code) were written by AI agents in **Claude Code**, working under the
briefs in [`docs/`](docs/):

- A **writer** agent drafts one script from my lecture notes, following [`AGENT_BRIEF.md`](docs/AGENT_BRIEF.md):
  structure, tone, diagram style and exam focus.
- A **reviewer** agent checks it against the source slides, following [`REVIEW_BRIEF.md`](docs/REVIEW_BRIEF.md):
  correctness of formulas and quiz answers, and layout.
- `preview.py` renders contact sheets of every slide without audio, so I could check the layout quickly before
  spending time on a full build.
- `build_all.py` builds videos one at a time, skips finished ones and retries when the network drops.

My part was designing the pipeline and the course structure, setting the visual and teaching style, writing the
briefs and running the write → review → preview → build loop.

## Running it

Requires Python 3.10+ and an internet connection (for the TTS voice).

```bash
pip install -r requirements.txt

# render contact sheets of one video's slides (no audio, fast)
python generator/preview.py courses/iml scripts/video09.py

# build one video (MP4 + captions) and update the course website
python generator/build.py courses/iml scripts/video09.py

# build every video that is not built yet
python generator/build_all.py courses/networks

# regenerate course-data.js only
python generator/build.py courses/iml --index
```

Then open `courses/iml/Course.html` in a browser.

The MP4 files are not committed. The original course PDFs are not redistributed either, so slides that embed an
original lecture page show a placeholder unless the PDF is placed in the course's `sources/` folder. The engine
uses Windows fonts (Segoe UI, Consolas).

## Repository layout

```
generator/        engine.py (rendering, TTS, encoding), build.py, build_all.py, preview.py
courses/iml/      the Machine Learning course: plan, scripts, captions, website
courses/networks/ the Communication Networks course
docs/             agent briefs and screenshots
```

## Tech stack

Python · Pillow · matplotlib (mathtext) · NumPy · edge-tts · ffmpeg / imageio-ffmpeg · PyMuPDF ·
vanilla HTML/CSS/JS · WebVTT · Claude Code (AI agents)
