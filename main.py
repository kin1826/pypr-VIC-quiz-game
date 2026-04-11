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
    QUIZ_PATH,
    VIC_LOGO_PATH,
    VKU_LOGO_PATH,
    WIDTH,
    WINDOW_NAME,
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
    draw_text_box(frame, "Đã xảy ra lỗi", (350, 200, 580, 110), (255, 255, 255), text_color=(20,20,20), border_color=(31,112,243), font_size=14)
    draw_text(frame, message, (170, 360), size=18, color=(245,245,245))
    draw_text(frame, "Nhấn phím bất kỳ để thoát", (390, 450), size=14, color=(31,191,247))
    cv2.imshow(WINDOW_NAME, frame)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def main():
    try:
        background, mosquito_img, logos = load_assets()
        quiz_manager = QuizManager(QUIZ_PATH)
        hand_tracker = HandTracker()
        manager = GameManager(quiz_manager, mosquito_img)
        ui = UI(background, logos)
    except Exception as e:
        show_error_screen(str(e))
        return

    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)

    if not cap.isOpened():
        show_error_screen("Không mở được camera. Hãy kiểm tra webcam rồi chạy lại.")
        return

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
        if key in (27, ord("q"), ord("Q")):
            break
        if key == 32:
            if manager.state in {"menu", "end"}:
                try:
                    manager.start_game()
                except Exception as e:
                    show_error_screen(str(e))
                    break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
