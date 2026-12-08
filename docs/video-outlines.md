# Videos: slides and scripts

Planning material for recording; not a graded item. Each video has a different audience:
- **Video 1:** your instructor, on *process*.
- **Video 2:** a technical reviewer, on *how it works and how it's checked*.
- **Video 3:** the committee, on *the decision*.

Every video opens with the two statements; each script starts with them. Face on camera; YouTube Unlisted or Public; captions on.

| Video | Target | YouTube limit | Script |
|---|---|---|---|
| 1. How I built it with AI | ~5:00 | 6:00 | [`videos/video-1-script.md`](videos/video-1-script.md) |
| 2. Technical overview | ~5:00 | 10:00 | [`videos/video-2-script.md`](videos/video-2-script.md) |
| 3. Committee presentation | ~7:00 | 8:00 | [`videos/video-3-script.md`](videos/video-3-script.md) |

The slide decks (`docs/videos/video-1/2/3-slides.pptx`, with each script in the speaker notes) are kept on my computer only and are not in the repository (`.gitignore`: `*.pptx`).

**Video 3 must open with the system running live.** Start the app beforehand so it loads quickly:

```powershell
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Start recording on the app, say the two statements over it, do the demo (the script lists each step, including the $195 what-if), then switch to the slides at slide 2. Slide 1 is only your cue card. Keep the GenAI key out of view.

The scripts are drafts to read in your own voice; change any wording. The decision lines in Video 3 are your own memo words. After recording, put each video's link, duration and section timestamps in `MANIFEST.md`, and the corrected YouTube transcripts in `docs/transcript-video-1.txt`, `-2.txt` and `-3.txt`.
