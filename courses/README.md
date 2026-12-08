# Example courses

Each folder is one complete course built with the generator:

| Folder | Course | Videos | Length |
|---|---|---|---|
| `iml/` | Introduction to Machine Learning | 22 | 14.0 h |
| `networks/` | Introduction to Communication Networks | 20 | 10.6 h |

Layout of a course folder:

- `course.json`: course name, narration voice and colour theme.
- `plan.json`: the planned videos (number, title, source slides, matching recitation).
- `extras.json` (and `flashcards.json`): glossary, past-exam table and extra flashcards for the website.
- `scripts/videoNN.py`: one script per video (`VIDEO`, `SCENES`, `QUESTIONS`, `CHEATSHEET`, `FLASHCARDS`...).
- `data/*.json`: what each built video registered (duration, chapters, caption cues, quiz).
- `videos/*.vtt`: the generated captions. The MP4 files themselves are not committed (about 1.2 GB in total).
- `Course.html` + `course-data.js`: the offline course website.

The original course PDFs (lectures, recitations, exams) are not redistributed. Scenes that show an original slide
render a placeholder when the PDF is missing from `sources/`.
