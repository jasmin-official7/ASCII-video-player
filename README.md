<div align="center">

# ASCII video player

### Real-Time Colored ASCII & Unicode Block Video Player

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)](https://opencv.org/)
[![NumPy](https://img.shields.io/badge/NumPy-1.24%2B-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org/)
[![Output](https://img.shields.io/badge/Output-Terminal%20%2B%20Window-0EA5E9?style=for-the-badge&logo=windowsterminal&logoColor=white)](#usage)
[![Styles](https://img.shields.io/badge/Styles-ASCII%20%26%20Blocks-F59E0B?style=for-the-badge)](#preview)

**Play MP4 videos as live TrueColor ASCII or Unicode block art (`░▒▓█`) in your terminal or a dedicated OpenCV window.**

[Features](#features) • [Preview](#preview) • [Project Structure](#project-structure) • [Setup](#setup) • [Usage](#usage) • [How It Works](#how-it-works)

</div>

---

## Features

- **Two playback modes:**
  - **Terminal mode:** TrueColor ANSI rendering with smooth in-place updates (no screen flicker).
  - **Popup window mode (`--window`):** Dedicated `cv2.imshow` window powered by a pre-rendered glyph atlas and C++ `cv2.multiply` (~4 ms/frame on a 1120×500 grid).
- **Three character styles:** `simple` (` .:-=+*#%@`), `detailed` (70-character ramp), and Unicode `blocks` (` ░▒▓█`).
- **Color or Black & White:** TrueColor by default, or pass `--no-color`.
- **Accurate FPS pacing:** Reads the video's real FPS and automatically skips late frames so playback stays in sync.
- **Zero disk bloat:** Every frame is generated live in RAM and discarded immediately—no temporary files are written to disk.

## Preview

| Simple ASCII (`--style simple`) | Unicode Blocks (`--style blocks`) |
|---|---|
| ![Simple ASCII preview](assets/sample_ascii.png) | ![Unicode blocks preview](assets/sample_block.png) |

## Project Structure

```text
ascii-art-player/
├── ascii_art/
│   ├── __init__.py         # Package marker
│   ├── config.py           # Character ramps, defaults & ANSI escape codes
│   ├── converter.py        # Core resize, brightness mapping & ANSI conversion
│   ├── video_player.py     # Terminal playback loop & FPS timing
│   └── window_player.py    # OpenCV popup window & glyph-atlas renderer
├── assets/
│   ├── sample_ascii.png    # Preview screenshot (simple style)
│   └── sample_block.png    # Preview screenshot (blocks style)
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies (opencv-python, numpy)
├── .gitignore              # Excludes .venv, cache, samples & output
└── README.md
```

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/jasmin-official7/ASCII-video-player.git
   cd ascii-art-player
   ```

2. **Create and activate a virtual environment:**

   *Windows (PowerShell):*
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   *macOS / Linux:*
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add a sample video:**
   Place any `.mp4` file at `samples/videos/video.mp4` (or pass a custom file path when running).

## Usage

```bash
# Default: TrueColor playback in the terminal
python main.py

# Dedicated OpenCV popup window (sharper, recommended)
python main.py --window

# Block style looping continuously
python main.py --window --style blocks --loop

# Higher resolution with the detailed character ramp
python main.py --window --style detailed --width 180

# Black & white terminal mode
python main.py --no-color

# Play any custom video path
python main.py path/to/your_clip.mp4 --window

# Portrait / vertical video (smaller width so the window fits your screen)
python main.py path/to/reel.mp4 --window --width 55 --style blocks --loop
```

### Portrait / Vertical Videos (9:16)

Because portrait videos are nearly twice as tall as they are wide, the default `--width 140` in popup window mode creates a very tall window (~1,990 px high). Pass a smaller `--width` so it fits comfortably on screen:

| Mode | Command | Approximate Size |
|---|---|---|
| Popup (compact) | `python main.py video.mp4 --window --width 45` | ~360 × 640 px |
| Popup (recommended) | `python main.py video.mp4 --window --width 55` | ~440 × 780 px |
| Popup (large screen) | `python main.py video.mp4 --window --width 65` | ~520 × 920 px |
| Terminal | `python main.py video.mp4 --width 45` | ~45 cols (adjust `40–55` to fit) |

### CLI Options

| Option | Description | Default |
|---|---|---|
| `video` | Path to the input `.mp4` file | `samples/videos/video.mp4` |
| `--window` | Open playback in an OpenCV popup window | Off (terminal mode) |
| `--width` | Output width in characters | `120` (terminal) / `140` (window) |
| `--style` | Character ramp: `simple`, `detailed`, or `blocks` | `simple` |
| `--aspect` | Height correction factor for terminal fonts | `0.5` |
| `--no-color` | Render plain black-and-white ASCII | Off (color enabled) |
| `--loop` | Loop playback until you quit | Off |

## Controls

- **Popup window:** `Space` to pause/resume • `Q`, `Esc`, or the close button to quit.
- **Terminal:** `Ctrl+C` to stop playback cleanly.

## How It Works

1. **Resize with aspect-ratio correction:** Shrinks each frame using `cv2.INTER_AREA` while accounting for non-square character shapes (`~0.5` in terminal, exact `cell_w / cell_h` in window mode).
2. **Brightness → Character mapping:** Converts the resized frame to grayscale and maps pixel brightness (`0–255`) into ramp indices using vectorized `uint16` NumPy math.
3. **Color & rendering:**
   - Terminal mode converts OpenCV's **BGR** pixels to **RGB** TrueColor ANSI codes, skipping codes on spaces and consecutive matching colors.
   - Window mode stitches a pre-rendered 1-channel glyph mask and combines it with the nearest-neighbor color image via `cv2.multiply`.
4. **Timed playback:** Tracks elapsed time with `time.perf_counter()` against `1 / FPS`, sleeping when ahead and skipping late frames when behind.

## Future Ideas

- PNG / JPEG / animated WebP support
- Half-block (`▀`) terminal rendering to double vertical resolution
- `--invert` (for light backgrounds) and `--speed` flags
- Export ASCII output to a new `.mp4` with original audio via `ffmpeg`
