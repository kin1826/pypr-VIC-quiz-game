import math
from pathlib import Path
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from utils.config import FONT_PATH, THEME

def load_bgra(path: Path):
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    return img

def load_bgr(path: Path):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return img

def resize_keep_ratio(img, width=None, height=None):
    if img is None:
        return None
    h, w = img.shape[:2]
    if width is None and height is None:
        return img
    if width is not None:
        scale = width / w
        return cv2.resize(img, (int(w * scale), int(h * scale)))
    scale = height / h
    return cv2.resize(img, (int(w * scale), int(h * scale)))

def alpha_blend(frame, overlay, x, y):
    if overlay is None:
        return frame
    h, w = overlay.shape[:2]
    fh, fw = frame.shape[:2]
    if x >= fw or y >= fh or x + w <= 0 or y + h <= 0:
        return frame

    x1 = max(x, 0)
    y1 = max(y, 0)
    x2 = min(x + w, fw)
    y2 = min(y + h, fh)

    ox1 = x1 - x
    oy1 = y1 - y
    ox2 = ox1 + (x2 - x1)
    oy2 = oy1 + (y2 - y1)

    roi = frame[y1:y2, x1:x2]
    ov = overlay[oy1:oy2, ox1:ox2]

    if ov.shape[2] == 4:
        alpha = ov[:, :, 3:4] / 255.0
        roi[:] = (alpha * ov[:, :, :3] + (1 - alpha) * roi).astype(np.uint8)
    else:
        roi[:] = ov[:, :, :3]
    return frame

def get_font(size: int):
    candidates = [
        str(FONT_PATH),
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/tahoma.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        try:
            if Path(path).exists():
                return ImageFont.truetype(path, size=size)
        except Exception:
            pass
    return ImageFont.load_default()

def draw_text(
    frame,
    text,
    pos,
    size=28,
    color=(255, 255, 255),
    anchor=None,
    stroke_width=0,
    stroke_color=(0, 0, 0),
):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    draw = ImageDraw.Draw(pil_img)
    font = get_font(size)
    draw.text(
        pos,
        text,
        font=font,
        fill=(color[2], color[1], color[0]),
        anchor=anchor,
        stroke_width=stroke_width,
        stroke_fill=(stroke_color[2], stroke_color[1], stroke_color[0]),
    )
    out = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    frame[:] = out
    return frame

def draw_text_box(frame, text, rect, bg_color, text_color=(20,20,20), border_color=None, font_size=24, padding=16):
    x, y, w, h = rect
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + w, y + h), bg_color, -1, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.92, frame, 0.08, 0, frame)
    if border_color is not None:
        cv2.rectangle(frame, (x, y), (x + w, y + h), border_color, 2, cv2.LINE_AA)
    return draw_multiline_text(frame, text, (x + padding, y + padding), w - 2 * padding, font_size, text_color)

def draw_multiline_text(frame, text, pos, max_width, size=24, color=(255,255,255), line_gap=8):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    draw = ImageDraw.Draw(pil_img)
    font = get_font(size)

    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        bbox = draw.textbbox((0,0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    x, y = pos
    for line in lines:
        draw.text((x, y), line, font=font, fill=(color[2], color[1], color[0]))
        bbox = draw.textbbox((x, y), line, font=font)
        y += (bbox[3] - bbox[1]) + line_gap

    out = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    frame[:] = out
    return frame

def distance(p1: Optional[Tuple[float, float]], p2: Tuple[float, float]) -> float:
    if p1 is None:
        return 10**9
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def rounded_panel(frame, rect, color, radius=18, alpha=0.92):
    x, y, w, h = rect
    overlay = frame.copy()
    cv2.rectangle(overlay, (x + radius, y), (x + w - radius, y + h), color, -1)
    cv2.rectangle(overlay, (x, y + radius), (x + w, y + h - radius), color, -1)
    cv2.circle(overlay, (x + radius, y + radius), radius, color, -1)
    cv2.circle(overlay, (x + w - radius, y + radius), radius, color, -1)
    cv2.circle(overlay, (x + radius, y + h - radius), radius, color, -1)
    cv2.circle(overlay, (x + w - radius, y + h - radius), radius, color, -1)
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
    return frame

def draw_glow_cursor(frame, center, color=None):
    if center is None:
        return frame
    if color is None:
        color = THEME["orange"]
    x, y = int(center[0]), int(center[1])
    for r, a in [(36, 0.12), (26, 0.18), (18, 0.25)]:
        overlay = frame.copy()
        cv2.circle(overlay, (x, y), r, color, -1, cv2.LINE_AA)
        cv2.addWeighted(overlay, a, frame, 1 - a, 0, frame)
    cv2.circle(frame, (x, y), 10, color, -1, cv2.LINE_AA)
    cv2.circle(frame, (x, y), 18, (255, 255, 255), 2, cv2.LINE_AA)
    return frame
