import math
import random

import cv2
import numpy as np

from utils.config import HEIGHT, MOSQUITO_BASE_SIZE, MOSQUITO_JITTER, MOSQUITO_SPEED_MAX, MOSQUITO_SPEED_MIN, WIDTH
from utils.helpers import alpha_blend, draw_multiline_text, rounded_panel

class Mosquito:
    def __init__(self, x, y, key, answer_text, image):
        self.x = float(x)
        self.y = float(y)
        self.key = key
        self.answer_text = answer_text
        self.image = image
        self.angle = random.uniform(-12, 12)
        self.angle_vel = random.uniform(-1.5, 1.5)
        self.vx = random.choice([-1, 1]) * random.uniform(MOSQUITO_SPEED_MIN, MOSQUITO_SPEED_MAX)
        self.vy = random.choice([-1, 1]) * random.uniform(MOSQUITO_SPEED_MIN, MOSQUITO_SPEED_MAX)
        self.size = MOSQUITO_BASE_SIZE + random.randint(-10, 10)
        self.hit_flash = 0.0
        self.is_alive = True
        self.flap_phase = random.uniform(0, math.pi * 2)

    def center(self):
        return (self.x, self.y)

    def update(self, dt):
        self.vx += random.uniform(-MOSQUITO_JITTER, MOSQUITO_JITTER)
        self.vy += random.uniform(-MOSQUITO_JITTER, MOSQUITO_JITTER)

        speed = math.hypot(self.vx, self.vy)
        if speed > MOSQUITO_SPEED_MAX + 0.6:
            scale = (MOSQUITO_SPEED_MAX + 0.6) / max(speed, 1e-6)
            self.vx *= scale
            self.vy *= scale

        self.x += self.vx
        self.y += self.vy

        pad = self.size // 2 + 10
        if self.x < pad or self.x > WIDTH - pad:
            self.vx *= -1
            self.x = max(pad, min(WIDTH - pad, self.x))
        if self.y < 170 or self.y > HEIGHT - 90:
            self.vy *= -1
            self.y = max(170, min(HEIGHT - 90, self.y))

        self.angle += self.angle_vel
        self.flap_phase += dt * 10
        self.hit_flash = max(0.0, self.hit_flash - dt * 2.4)

    def trigger_flash(self):
        self.hit_flash = 1.0

    def draw(self, frame):
        if self.image is None:
            return

        scale_pulse = 1.0 + 0.06 * math.sin(self.flap_phase)
        size = max(38, int(self.size * scale_pulse))
        sprite = cv2.resize(self.image, (size, size), interpolation=cv2.INTER_AREA)

        # rotate around center
        h, w = sprite.shape[:2]
        M = cv2.getRotationMatrix2D((w // 2, h // 2), self.angle, 1.0)
        rotated = cv2.warpAffine(
            sprite,
            M,
            (w, h),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0, 0),
        )

        x = int(self.x - size // 2)
        y = int(self.y - size // 2)
        alpha_blend(frame, rotated, x, y)

        if self.hit_flash > 0:
            overlay = frame.copy()
            cv2.circle(overlay, (int(self.x), int(self.y)), int(size * 0.45), (255, 255, 255), -1, cv2.LINE_AA)
            cv2.addWeighted(overlay, min(0.25, self.hit_flash * 0.25), frame, 1 - min(0.25, self.hit_flash * 0.25), 0, frame)

        label = f"{self.key}. {self.answer_text}"
        box_w = 360
        box_h = 84
        bx = int(self.x - box_w / 2)
        by = int(self.y + size / 2 + 8)
        bx = max(10, min(frame.shape[1] - box_w - 10, bx))
        by = max(10, min(frame.shape[0] - box_h - 10, by))

        # Rounded 2-layer panel: outer border color + inner white body.
        rounded_panel(frame, (bx, by, box_w, box_h), (25, 95, 170), radius=16, alpha=0.92)
        rounded_panel(frame, (bx + 3, by + 3, box_w - 6, box_h - 6), (255, 255, 255), radius=14, alpha=0.94)
        draw_multiline_text(frame, label, (bx + 16, by + 14), box_w - 32, size=28, color=(28, 20, 48), line_gap=6)
