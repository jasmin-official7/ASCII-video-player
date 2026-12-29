"""Popup-window video player using OpenCV (`cv2.imshow`) and vectorized glyphs."""

import os
import time

import cv2
import numpy as np

from .converter import compute_ascii_grid

# Fallback grayscale density patterns for Unicode block characters,
# since OpenCV's built-in `putText` only supports basic ASCII glyphs.
_BLOCK_DENSITY = {
    " ": 0.0,
    "░": 0.30,
    "▒": 0.55,
    "▓": 0.80,
    "█": 1.0,
}


def build_glyph_atlas(
    ramp: str,
    cell_w: int = 8,
    cell_h: int = 10,
) -> np.ndarray:
    """Pre-render every character in `ramp` into a uint8 mask array.

    Shape returned: `(len(ramp), cell_h, cell_w)` with values in `[0, 255]`.
    Pre-rendering once lets NumPy + OpenCV assemble an entire video frame in
    a few milliseconds instead of calling `cv2.putText` thousands of times.
    """
    atlas = np.zeros((len(ramp), cell_h, cell_w), dtype=np.uint8)

    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.34
    thickness = 1

    for idx, ch in enumerate(ramp):
        if ch in _BLOCK_DENSITY:
            density = _BLOCK_DENSITY[ch]
            if density > 0:
                # Leave a subtle 1px gap on dark/medium blocks for crisp retro texture.
                canvas = np.full((cell_h, cell_w), density * 255.0, dtype=np.float32)
                if density < 1.0:
                    canvas[-1, :] *= 0.35
                    canvas[:, -1] *= 0.35
                atlas[idx] = canvas.astype(np.uint8)
            continue

        canvas = np.zeros((cell_h, cell_w), dtype=np.uint8)
        (text_w, text_h), _ = cv2.getTextSize(ch, font, font_scale, thickness)
        x = max(0, (cell_w - text_w) // 2)
        y = min(cell_h - 1, (cell_h + text_h) // 2)
        cv2.putText(canvas, ch, (x, y), font, font_scale, 255, thickness, cv2.LINE_AA)
        atlas[idx] = canvas

    return atlas


def render_ascii_image(
    frame: np.ndarray,
    width: int,
    ramp: str,
    atlas: np.ndarray,
    color: bool = True,
) -> np.ndarray:
    """Render a BGR OpenCV frame into a crisp BGR image of ASCII characters."""
    cell_h, cell_w = atlas.shape[1], atlas.shape[2]
    # Keep the final rendered image at the exact same aspect ratio as the original video.
    aspect_ratio = cell_w / cell_h

    resized_bgr, indices = compute_ascii_grid(
        frame, width=width, ramp=ramp, aspect_ratio=aspect_ratio
    )
    rows, cols = indices.shape
    out_w, out_h = cols * cell_w, rows * cell_h

    # Assemble 1-channel glyph mask for the whole frame: (out_h, out_w)
    mask = atlas[indices].transpose(0, 2, 1, 3).reshape(out_h, out_w)

    if not color:
        return cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

    # Expand each pixel color to fill its character cell, then multiply by the glyph mask.
    # OpenCV `imshow` uses BGR directly (unlike terminal ANSI which needs RGB).
    color_blocks = cv2.resize(resized_bgr, (out_w, out_h), interpolation=cv2.INTER_NEAREST)
    mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    return cv2.multiply(color_blocks, mask_3ch, scale=1.0 / 255.0)


def play_video_window(
    video_path: str,
    width: int,
    ramp: str,
    color: bool = True,
    loop: bool = False,
    cell_w: int = 8,
    cell_h: int = 10,
) -> None:
    """Play an MP4 as ASCII art inside a dedicated OpenCV popup window.

    Controls:
      - Space : pause / resume
      - q / Esc (or close button) : quit
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0
    frame_duration = 1.0 / fps

    atlas = build_glyph_atlas(ramp, cell_w=cell_w, cell_h=cell_h)
    window_name = "ASCII Art Player (Space: Pause | Q/Esc: Quit)"
    cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)

    paused = False
    quit_requested = False

    try:
        while not quit_requested:
            start_time = time.perf_counter()
            frame_index = 0

            while not quit_requested:
                # Handle pause cleanly without advancing frames.
                if paused:
                    key = cv2.waitKey(30) & 0xFF
                    if key in (ord("q"), 27):
                        quit_requested = True
                    elif key == ord(" "):
                        paused = False
                        # Reset clock so playback resumes smoothly instead of skipping.
                        start_time = time.perf_counter() - frame_index * frame_duration
                    if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                        quit_requested = True
                    continue

                ret, frame = cap.read()
                if not ret:
                    break

                target_time = start_time + frame_index * frame_duration
                now = time.perf_counter()
                if now > target_time + frame_duration:
                    frame_index += 1
                    continue

                ascii_img = render_ascii_image(
                    frame,
                    width=width,
                    ramp=ramp,
                    atlas=atlas,
                    color=color,
                )
                cv2.imshow(window_name, ascii_img)

                wait_ms = max(1, int((target_time - time.perf_counter()) * 1000))
                key = cv2.waitKey(wait_ms) & 0xFF
                if key in (ord("q"), 27):
                    quit_requested = True
                elif key == ord(" "):
                    paused = True
                if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                    quit_requested = True

                frame_index += 1

            if not loop or quit_requested:
                break
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    finally:
        cap.release()
        cv2.destroyAllWindows()
