"""Core logic that turns a single OpenCV image frame into ASCII text."""

import cv2
import numpy as np

from .config import ANSI_RESET, DEFAULT_ASPECT_RATIO


def resize_frame(
    frame: np.ndarray,
    width: int,
    aspect_ratio: float = DEFAULT_ASPECT_RATIO,
) -> np.ndarray:
    """Resize a frame to fit `width` terminal columns with aspect correction."""
    original_height, original_width = frame.shape[:2]
    new_height = max(1, int(width * (original_height / original_width) * aspect_ratio))
    return cv2.resize(frame, (width, new_height), interpolation=cv2.INTER_AREA)


def compute_ascii_grid(
    frame: np.ndarray,
    width: int,
    ramp: str,
    aspect_ratio: float = DEFAULT_ASPECT_RATIO,
) -> tuple[np.ndarray, np.ndarray]:
    """Resize a BGR frame and map each pixel's brightness to a ramp index.

    Returns `(resized_bgr, indices)` so both terminal and popup-window
    renderers can reuse the exact same brightness-mapping logic.
    """
    resized = resize_frame(frame, width=width, aspect_ratio=aspect_ratio)

    # Brightness (0 = black, 255 = white) determines WHICH character to pick.
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # Map brightness [0..255] -> ramp index [0..len(ramp)-1] using NumPy
    max_index = len(ramp) - 1
    indices = (gray.astype(np.uint16) * max_index) // 255
    return resized, indices


def frame_to_ascii(
    frame: np.ndarray,
    width: int,
    ramp: str,
    color: bool = True,
    aspect_ratio: float = DEFAULT_ASPECT_RATIO,
) -> str:
    """Convert a BGR OpenCV frame into a printable (optionally colored) ASCII string."""
    resized, indices = compute_ascii_grid(
        frame, width=width, ramp=ramp, aspect_ratio=aspect_ratio
    )

    # 2. Black & white mode: return plain characters directly.
    if not color:
        ramp_chars = np.array(list(ramp))
        char_grid = ramp_chars[indices]
        return "\n".join("".join(row) for row in char_grid)

    # 3. Color mode: OpenCV stores pixels as BGR, so convert to RGB for ANSI colors.
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    height, cols = indices.shape

    lines = []
    for y in range(height):
        row_chars = []
        last_color = None
        for x in range(cols):
            char = ramp[indices[y, x]]
            if char == " ":
                # Spaces don't need a color code; reset only if previous char was colored.
                if last_color is not None:
                    row_chars.append(ANSI_RESET)
                    last_color = None
                row_chars.append(" ")
                continue

            r, g, b = int(rgb[y, x, 0]), int(rgb[y, x, 1]), int(rgb[y, x, 2])
            pixel_color = (r, g, b)

            # Skip repeating the exact same escape code for neighboring same-color pixels.
            if pixel_color != last_color:
                row_chars.append(f"\033[38;2;{r};{g};{b}m")
                last_color = pixel_color
            row_chars.append(char)

        if last_color is not None:
            row_chars.append(ANSI_RESET)
        lines.append("".join(row_chars))

    return "\n".join(lines)
