import sys
from pathlib import Path

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent

    return base_path / relative_path

ASSETS_DIR = resource_path("assets")
DATA_DIR = resource_path("data")

BACKGROUND_PATH = ASSETS_DIR / "background.png"
MOSQUITO_PATH = ASSETS_DIR / "mosquito.png"
QUIZ_PATH = DATA_DIR / "quiz.csv"
WINDOW_NAME = "Mosquito Quiz Game"
WIDTH = 1280
HEIGHT = 720
CAMERA_CANDIDATES = (1, 2, 0)
CAMERA_INDEX = 0
TARGET_FPS = 30

ROUND_SIZE = 5
QUESTION_TIME_LIMIT = 20.0
FEEDBACK_DURATION = 1.2

SCORE_CORRECT = 10
SCORE_WRONG = -5
SCORE_TIMEOUT = 0

BACKGROUND_PATH = ASSETS_DIR / "background.png"
MOSQUITO_PATH = ASSETS_DIR / "mosquito.png"
HAND_MODEL_PATH = ASSETS_DIR / "hand_landmarker.task"
VIC_LOGO_PATH = ASSETS_DIR / "vic_logo.jpg"
FACULTY_LOGO_PATH = ASSETS_DIR / "faculty_logo.png"
VKU_LOGO_PATH = ASSETS_DIR / "vku_logo_1.jpg"
FONT_PATH = ASSETS_DIR / "font.ttf"
QUIZ_PATH = DATA_DIR / "question.csv"
QUIZ_EASY_PATH    = DATA_DIR / "easy.csv"
QUIZ_MEDIUM_PATH  = DATA_DIR / "medium.csv"
QUIZ_HARD_PATH    = DATA_DIR / "hard.csv"
QUIZ_EXTREME_PATH = DATA_DIR / "extreme.csv"
QUESTION_IMAGES_DIR = DATA_DIR / "images"

# Difficulty settings  (thứ tự hiển thị trên menu)
DIFFICULTY_ORDER = ["easy", "medium", "hard", "extreme"]

DIFFICULTY_LABELS = {
    "easy":    "DỄ",
    "medium":  "TRUNG BÌNH",
    "hard":    "KHÓ",
    "extreme": "CỰC KHÓ",
}
DIFFICULTY_COLORS = {
    # BGR
    "easy":    (50, 180, 80),
    "medium":  (33, 160, 243),
    "hard":    (60, 60, 220),
    "extreme": (30, 30, 180),
}
DIFFICULTY_TIME_LIMITS = {
    "easy":    20.0,
    "medium":  20.0,
    "hard":    20.0,
    "extreme": 20.0,
}

THEME = {
    "blue": (172, 91, 0),      # BGR for OpenCV
    "orange": (33, 112, 243),
    "white": (245, 245, 245),
    "dark": (42, 30, 18),
    "panel": (255, 255, 255),
    "soft": (248, 240, 230),
    "success": (66, 184, 131),
    "danger": (79, 89, 231),
    "warning": (31, 191, 247),
    "shadow": (70, 70, 70),
}

HAND_SMOOTH_ALPHA = 0.75
HIT_DISTANCE = 72
CURSOR_RADIUS = 18

# Vùng tay nhận diện (normalized 0-1): chỉ cần di tay trong vùng nhỏ giữa camera
# là cursor chạy khắp màn hình game. Giá trị nhỏ hơn = nhạy hơn, ít cần giơ tay xa.
HAND_ZONE_X_MIN = 0.25   # rìa trái vùng nhận diện
HAND_ZONE_X_MAX = 0.75   # rìa phải vùng nhận diện
HAND_ZONE_Y_MIN = 0.25   # rìa trên vùng nhận diện
HAND_ZONE_Y_MAX = 0.75   # rìa dưới vùng nhận diện

PREVIEW_W = 180
PREVIEW_H = 105

MOSQUITO_BASE_SIZE = 86
MOSQUITO_SPEED_MIN = 2.0
MOSQUITO_SPEED_MAX = 3.8
MOSQUITO_JITTER = 0.28
