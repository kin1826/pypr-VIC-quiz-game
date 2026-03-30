from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple
import urllib.request

import cv2
import numpy as np
import mediapipe as mp

from utils.config import (
    HAND_MODEL_PATH,
    HAND_SMOOTH_ALPHA,
    HAND_ZONE_X_MIN, HAND_ZONE_X_MAX,
    HAND_ZONE_Y_MIN, HAND_ZONE_Y_MAX,
    WIDTH, HEIGHT,
)

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode
DrawingUtil = mp.tasks.vision.drawing_utils
HandConnections = mp.tasks.vision.HandLandmarksConnections

_MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"


def _ensure_model():
    """Download the hand_landmarker model if it does not exist."""
    model_path = Path(HAND_MODEL_PATH)
    if model_path.exists():
        return
    print(f"[HandTracker] Downloading hand_landmarker.task ...")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(_MODEL_URL, str(model_path))
    print(f"[HandTracker] Saved to {model_path}")


@dataclass
class HandState:
    cursor: Optional[Tuple[float, float]]
    is_fist: bool
    fist_edge: bool
    preview_frame: any


class HandTracker:
    def __init__(self):
        _ensure_model()
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(HAND_MODEL_PATH)),
            running_mode=RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.45,
            min_hand_presence_confidence=0.45,
            min_tracking_confidence=0.45,
        )
        self.landmarker = HandLandmarker.create_from_options(options)
        self.prev_fist = False
        self.smooth_cursor = None
        self._frame_ts = 0  # timestamp counter (ms) for VIDEO mode

    def _is_fist(self, landmarks) -> bool:
        """Check if the hand is making a fist gesture.

        landmarks: list of NormalizedLandmark from the new API.
        """
        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        folded = 0
        for tip, pip_ in zip(tips, pips):
            if landmarks[tip].y > landmarks[pip_].y:
                folded += 1
        return folded >= 3

    def _map_to_screen(self, norm_x: float, norm_y: float) -> Tuple[float, float]:
        """Map normalized hand coords (0-1) to game screen coords.

        Only uses the center zone of the camera so small hand movements
        cover the entire game screen.
        """
        zx = max(0.0, min(1.0, (norm_x - HAND_ZONE_X_MIN) / (HAND_ZONE_X_MAX - HAND_ZONE_X_MIN)))
        zy = max(0.0, min(1.0, (norm_y - HAND_ZONE_Y_MIN) / (HAND_ZONE_Y_MAX - HAND_ZONE_Y_MIN)))
        return zx * WIDTH, zy * HEIGHT

    def _draw_landmarks_on_preview(self, preview, landmarks):
        """Draw hand landmarks on the preview frame using the new API."""
        DrawingUtil.draw_landmarks(
            preview,
            landmarks,
            HandConnections.HAND_CONNECTIONS,
        )

    def process(self, frame):
        preview = frame.copy()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        self._frame_ts += 33  # ~30 fps
        result = self.landmarker.detect_for_video(mp_image, self._frame_ts)

        cursor = None
        is_fist = False

        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]

            # Draw landmarks on preview
            self._draw_landmarks_on_preview(preview, landmarks)

            # Landmark 9 = middle of the palm
            norm_x = landmarks[9].x
            norm_y = landmarks[9].y

            # Map from small hand zone to full game screen
            cx, cy = self._map_to_screen(norm_x, norm_y)

            if self.smooth_cursor is None:
                self.smooth_cursor = (cx, cy)
            else:
                sx, sy = self.smooth_cursor
                ax = HAND_SMOOTH_ALPHA
                self.smooth_cursor = (sx * (1 - ax) + cx * ax, sy * (1 - ax) + cy * ax)

            cursor = self.smooth_cursor
            is_fist = self._is_fist(landmarks)

        fist_edge = is_fist and not self.prev_fist
        self.prev_fist = is_fist

        return HandState(cursor=cursor, is_fist=is_fist, fist_edge=fist_edge, preview_frame=preview)

    def close(self):
        """Release resources."""
        self.landmarker.close()
