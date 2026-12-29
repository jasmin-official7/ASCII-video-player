"""Video playback loop for rendering MP4 frames live in the terminal."""

import os
import sys
import time

import cv2

from .config import (
    ANSI_CLEAR,
    ANSI_HIDE_CURSOR,
    ANSI_HOME,
    ANSI_RESET,
    ANSI_SHOW_CURSOR,
    DEFAULT_ASPECT_RATIO,
)
from .converter import frame_to_ascii


def _enable_terminal_features() -> None:
    """Enable ANSI escape codes on Windows and UTF-8 output for block characters."""
    if os.name == "nt":
        os.system("")  # Turns on VT100/TrueColor processing in Windows consoles.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def play_video(
    video_path: str,
    width: int,
    ramp: str,
    color: bool = True,
    aspect_ratio: float = DEFAULT_ASPECT_RATIO,
    loop: bool = False,
) -> None:
    """Read an MP4 with OpenCV and play it as ASCII art in the terminal."""
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0
    frame_duration = 1.0 / fps

    _enable_terminal_features()
    sys.stdout.write(ANSI_HIDE_CURSOR + ANSI_CLEAR)
    sys.stdout.flush()

    try:
        while True:
            start_time = time.perf_counter()
            frame_index = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Calculate when this frame is supposed to appear.
                target_time = start_time + frame_index * frame_duration
                now = time.perf_counter()

                # If rendering fell behind schedule, skip drawing this frame to stay in sync.
                if now > target_time + frame_duration:
                    frame_index += 1
                    continue

                ascii_frame = frame_to_ascii(
                    frame,
                    width=width,
                    ramp=ramp,
                    color=color,
                    aspect_ratio=aspect_ratio,
                )

                # Wait until the frame's exact timestamp before printing.
                wait = target_time - time.perf_counter()
                if wait > 0:
                    time.sleep(wait)

                # Move cursor to top-left and overwrite in place (no trailing newline = no scroll).
                sys.stdout.write(ANSI_HOME + ascii_frame)
                sys.stdout.flush()
                frame_index += 1

            if not loop:
                break
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        sys.stdout.write(ANSI_RESET + ANSI_SHOW_CURSOR + "\n")
        sys.stdout.flush()
