import sys
import time

import cv2

from game.game_manager import GameManager
from game.hand_tracking import HandTracker, HandState
from game.quiz import QuizManager
from game.ui import UI
from utils.config import (
    BACKGROUND_PATH,
    CAMERA_INDEX,
    FACULTY_LOGO_PATH,
    HEIGHT,
    MOSQUITO_PATH,
    VIC_LOGO_PATH,
    VKU_LOGO_PATH,
    WIDTH,
    WINDOW_NAME,
    CAMERA_CANDIDATES,
    CAMERA_INDEX
)
from utils.helpers import draw_text, draw_text_box, load_bgr, load_bgra


def load_assets():
    background = load_bgr(BACKGROUND_PATH)
    mosquito = load_bgra(MOSQUITO_PATH)

    if background is None:
        raise FileNotFoundError(f"Thiếu background: {BACKGROUND_PATH}")
    if mosquito is None:
        raise FileNotFoundError(f"Thiếu ảnh muỗi: {MOSQUITO_PATH}")

    background = cv2.resize(background, (WIDTH, HEIGHT))
    background = cv2.GaussianBlur(background, (5, 5), 0)

    def read_logo(path):
        img = load_bgr(path)
        if img is None:
            return None
        return img

    logos = (
        read_logo(VKU_LOGO_PATH),
        read_logo(FACULTY_LOGO_PATH),
        read_logo(VIC_LOGO_PATH),
    )
    return background, mosquito, logos


def show_error_screen(message):
    frame = 255 * (cv2.UMat(HEIGHT, WIDTH, cv2.CV_8UC3).get())
    frame[:] = (35, 35, 35)
    draw_text_box(frame, "Đã xảy ra lỗi", (350, 200, 580, 110), (255, 255, 255),
                  text_color=(20, 20, 20), border_color=(31, 112, 243), font_size=34)
    draw_text(frame, message, (170, 360), size=28, color=(245, 245, 245))
    draw_text(frame, "Nhấn phím bất kỳ để thoát", (390, 450), size=24, color=(31, 191, 247))
    cv2.imshow(WINDOW_NAME, frame)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def open_camera():
    preferred_indices = []
    for idx in (*CAMERA_CANDIDATES, CAMERA_INDEX):
        if idx not in preferred_indices:
            preferred_indices.append(idx)

    backend = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY

    for idx in preferred_indices:
        cap = cv2.VideoCapture(idx, backend)
        if not cap.isOpened():
            cap.release()
            continue

        ok, _ = cap.read()
        if ok:
            return cap, idx

        cap.release()

    return None, None

# Key → difficulty mapping
KEY_DIFFICULTY = {
    ord("d"): "easy",
    ord("D"): "easy",
    ord("t"): "medium",
    ord("T"): "medium",
    ord("k"): "hard",
    ord("K"): "hard",
    ord("x"): "extreme",
    ord("X"): "extreme",
}


def main():
    try:
        background, mosquito_img, logos = load_assets()
        quiz_manager = QuizManager()          # no path needed; uses difficulty
        hand_tracker = HandTracker()
        manager = GameManager(quiz_manager, mosquito_img)
        ui = UI(background, logos)
    except Exception as e:
        show_error_screen(str(e))
        return

    cap, opened_camera_index = open_camera()
    if cap is None:
        tried = []
        for idx in (*CAMERA_CANDIDATES, CAMERA_INDEX):
            if idx not in tried:
                tried.append(idx)
        show_error_screen(
            f"Không mở được camera. Đã thử các camera index: {tried}."
        )
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    print(f"[INFO] Dang su dung camera index: {opened_camera_index}")

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, WIDTH, HEIGHT)

    prev_time = time.time()
    empty_hand_state = HandState(cursor=None, is_fist=False, fist_edge=False, preview_frame=None)

    while True:
        ok, frame = cap.read()
        if not ok:
            frame = None

        hand_state = empty_hand_state
        if frame is not None:
            frame = cv2.flip(frame, 1)
            hand_state = hand_tracker.process(frame)

        now = time.time()
        dt = now - prev_time
        prev_time = now

        if manager.state in {"playing", "feedback"}:
            manager.update(dt, hand_state)

        game_frame = ui.render(manager, hand_state)
        cv2.imshow(WINDOW_NAME, game_frame)

        key = cv2.waitKey(1) & 0xFF

        # Quit
        if key in (27, ord("q"), ord("Q")):
            break

        # Start / restart with difficulty selection
        if key in KEY_DIFFICULTY:
            if manager.state in {"menu", "end"}:
                difficulty = KEY_DIFFICULTY[key]
                print(difficulty)
                try:
                    manager.start_game(difficulty)
                except Exception as e:
                    show_error_screen(str(e))
                    break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
