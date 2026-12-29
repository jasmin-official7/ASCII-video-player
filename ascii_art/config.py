"""Shared defaults and character density ramps for ASCII conversion."""

# Character ramps ordered from darkest (least ink) to brightest (most ink).
# Designed for dark terminal backgrounds.
RAMPS = {
    "simple": " .:-=+*#%@",
    "detailed": " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "blocks": " ░▒▓█",
}

DEFAULT_STYLE = "simple"
DEFAULT_WIDTH = 120

DEFAULT_ASPECT_RATIO = 0.5

# ANSI escape codes for terminal rendering.
ANSI_RESET = "\033[0m"
ANSI_HOME = "\033[H"           # Move cursor to top-left (avoids flicker vs. clearing)
ANSI_CLEAR = "\033[2J"         # Clear screen once before playback starts
ANSI_HIDE_CURSOR = "\033[?25l"
ANSI_SHOW_CURSOR = "\033[?25h"
