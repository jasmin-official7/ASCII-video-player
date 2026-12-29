"""CLI entry point for playing a video as ASCII art in the terminal."""

import argparse

from ascii_art.config import (
    DEFAULT_ASPECT_RATIO,
    DEFAULT_STYLE,
    DEFAULT_WIDTH,
    RAMPS,
)
from ascii_art.video_player import play_video
from ascii_art.window_player import play_video_window

DEFAULT_WINDOW_WIDTH = 140


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Play an MP4 video as ASCII art.")
    parser.add_argument(
        "video",
        nargs="?",
        default="samples/videos/video.mp4",
        help="Path to the input MP4 video (default: samples/videos/video.mp4)",
    )
    parser.add_argument(
        "--window",
        action="store_true",
        help="Open playback in a dedicated OpenCV popup window instead of the terminal",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=None,
        help=(
            f"Output width in characters (default: {DEFAULT_WIDTH} in terminal, "
            f"{DEFAULT_WINDOW_WIDTH} in popup window)"
        ),
    )
    parser.add_argument(
        "--style",
        choices=list(RAMPS.keys()),
        default=DEFAULT_STYLE,
        help=f"Character ramp style (default: {DEFAULT_STYLE})",
    )
    parser.add_argument(
        "--aspect",
        type=float,
        default=DEFAULT_ASPECT_RATIO,
        help=f"Height correction factor for terminal mode (default: {DEFAULT_ASPECT_RATIO})",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Render plain black-and-white ASCII instead of color",
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Loop playback until you quit (q/Esc in window, Ctrl+C in terminal)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ramp = RAMPS[args.style]

    if args.window:
        width = args.width if args.width is not None else DEFAULT_WINDOW_WIDTH
        play_video_window(
            video_path=args.video,
            width=width,
            ramp=ramp,
            color=not args.no_color,
            loop=args.loop,
        )
    else:
        width = args.width if args.width is not None else DEFAULT_WIDTH
        play_video(
            video_path=args.video,
            width=width,
            ramp=ramp,
            color=not args.no_color,
            aspect_ratio=args.aspect,
            loop=args.loop,
        )


if __name__ == "__main__":
    main()
