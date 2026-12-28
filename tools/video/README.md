# Vulqora product films

The current films are original narrated motion designs based on actual captures of Vulqora's public workspace using only synthetic sample data. They combine animated typography, camera motion, highlights, cursor demonstrations and verified local-lab results, with an original voice-over and instrumental score. There is no external footage.

## Rebuild locally

Requirements: Python 3, Pillow, NumPy, FFmpeg (including libx264), and Inter or DejaVu Sans fonts.

```sh
python -m pip install pillow numpy
python tools/video/render-film.py
```

The renderer uses the captured interface states in `film-captures/` and the final stereo narration/music mix in `film-audio.m4a`. It renders a 54-second tutorial and 38.2-second social cut as 1920 × 1080, 30 fps H.264/AAC MP4s, plus JPEG posters, in `docs/media/`. The English WebVTT caption files are stored alongside the films.

No generator account, API key or paid video editor is required to rebuild from these committed assets. The optional `VULQORA_FONT_DIR` environment variable points to a folder containing Inter_400Regular.ttf and Inter_700Bold.ttf; otherwise the renderer uses DejaVu Sans. Update the captures and target rectangles when the interface changes. Never capture real assessments or personal information.

The original caption-led silent renderer, `render.py`, and its captures are retained for reference. The website and repository documentation now point to the narrated editions.

- [Product walkthrough](https://vincentayorinde.github.io/Vulqora/#video-guide) — 0:54.
- [Announcement MP4](https://vincentayorinde.github.io/Vulqora/media/announcement-v2.mp4) — 0:38, suitable for X and LinkedIn.
- [Local guide](https://vincentayorinde.github.io/Vulqora/guide.html) — complete, copyable installation and lab commands.
