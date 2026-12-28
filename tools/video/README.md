# Vulqora films

Original, caption-led product walkthrough and announcement, using recorded screenshots of the public Vulqora interface (synthetic sample data). The films contain no copyrighted music, narration, external footage or third-party video-generation service.

## Rebuild for free

Install Python 3.11+, FFmpeg and Pillow. The renderer uses Inter when available; DejaVu Sans is the fallback. Set VULQORA_FONT_DIR to a directory containing Inter_400Regular.ttf and Inter_700Bold.ttf to match the original typography.

```sh
python -m pip install Pillow
python tools/video/render.py --film both
```

Outputs are written to docs/media/: MP4 files (1920×1080, 24 fps), JPEG posters and WebVTT captions. Pass `--film announcement` or `--film tutorial` to render just one. No API credentials, paid editor, plugin or internet connection are needed once the dependencies are installed.

Change the scene descriptions, titles, durations and screenshot crops in render.py as the product evolves. Recapture the screenshots in captures/ from the synthetic demo only; never include a real assessment or personal information. The local lab commands shown in the tutorial are the same as those in the local guide.

## Use and share

- [Product walkthrough](https://vincentayorinde.github.io/Vulqora/#video-guide) — 1:42.
- [Announcement MP4](https://vincentayorinde.github.io/Vulqora/media/announcement.mp4) — 0:29, suitable for X and LinkedIn.
- Both films are silent by design; important information is visible in the frame, and captions are included as separate WebVTT tracks.

The source and original captures are distributed under the repository's Apache-2.0 licence.
