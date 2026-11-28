# Sudoku

A clean, static Sudoku game in six difficulty levels (Easy → Extreme). No build step, no dependencies.

## Features

- Unique-solution puzzles, generated in the browser (Web Worker) and graded by solving technique
- Mistake limit (3), score with speed bonus, timer with pause, undo, erase, notes, 3 or 7 hints (setting)
- High scores per difficulty: today, this week and all time (stored in the browser)
- Win pictures: a random public-domain painting from the Met Museum by default; players can enter any subreddit in settings (NSFW off by default; pictures can be turned off entirely), with Picsum as fallback
- Highlighting of row/column/box, identical numbers and duplicates
- Auto-save and resume, light/dark theme, keyboard support (1–9, arrows, Backspace, N, Ctrl+Z, Space)

## Run locally

Serve the folder over HTTP (the puzzle worker does not load from `file://`):

```bash
python -m http.server 8765
```

Then open http://localhost:8765.

## Deploy to GitHub Pages

1. Push this folder to a GitHub repository.
2. Go to **Settings → Pages**, choose **Deploy from a branch**, select `main` and `/ (root)`.
3. The game is served at `https://<user>.github.io/<repo>/`.

## Win pictures

By default the win pictures are public-domain highlight paintings from
[the Met Museum's open access API](https://metmuseum.github.io/). `tools/update_pictures.py` samples a fresh set
into `pictures.json`, and a GitHub Actions workflow (`.github/workflows/update-pictures.yml`) runs it daily.
(Until November 2026 they came from Reddit RSS feeds, which Reddit has since shut down.)

A subreddit a player types in settings is fetched live through [meme-api](https://meme-api.com), which only
knows a handful of current posts per subreddit, so its pictures repeat more often. To refresh by hand:

```bash
python tools/update_pictures.py
```
