import sys
import time

import cv2

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import utils.config as config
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
)
from utils.helpers import draw_text, draw_text_box, load_bgr, load_bgra


def show_setup_dialog():
    import tkinter as tk
    from tkinter import filedialog, messagebox
    from PIL import Image, ImageTk

    root = tk.Tk()
    root.title("Cài đặt Game")
    
    window_width = 700
    window_height = 440
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = int((screen_width - window_width) / 2)
    y = int((screen_height - window_height) / 2)
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    root.resizable(False, False)
    root.configure(bg="#f0f2f5")

    start_game = [False]

    # --- Header Frame (Giống game UI) ---
    header_frame = tk.Frame(root, bg="white", height=90)
    header_frame.pack(fill="x", side="top")
    header_frame.pack_propagate(False)

    logos_frame = tk.Frame(header_frame, bg="white")
    logos_frame.pack(side="left", padx=20, pady=20)

    def load_logo(path, size=50):
        try:
            img = Image.open(path)
            img = img.resize((size, size), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception:
            return None

    logo_vku = load_logo(config.VKU_LOGO_PATH)
    logo_faculty = load_logo(config.FACULTY_LOGO_PATH)
    logo_vic = load_logo(config.VIC_LOGO_PATH)

    for img in (logo_vku, logo_faculty, logo_vic):
        if img:
            lbl = tk.Label(logos_frame, image=img, bg="white")
            lbl.image = img
            lbl.pack(side="left", padx=8)

    tk.Label(header_frame, text="MOSQUITO QUIZ GAME", font=("Arial", 22, "bold"), fg="#2a1e12", bg="white").pack(side="right", padx=30)

    # --- Main Content Frame ---
    content_frame = tk.Frame(root, bg="#ffffff", bd=0, highlightbackground="#d1d5db", highlightthickness=1)
    content_frame.pack(fill="both", expand=True, padx=40, pady=(25, 10))

    tk.Label(content_frame, text="Thiết lập thông số trước khi chơi:", font=("Arial", 14, "bold"), bg="#ffffff", fg="#1f2937").grid(row=0, column=0, columnspan=3, padx=20, pady=20, sticky="w")

    font_label = ("Arial", 12)
    
    tk.Label(content_frame, text="Số câu hỏi mỗi vòng:", font=font_label, bg="#ffffff").grid(row=1, column=0, padx=20, pady=10, sticky="w")
    round_var = tk.StringVar(value=str(config.ROUND_SIZE))
    tk.Entry(content_frame, textvariable=round_var, width=10, font=font_label, bg="#f9fafb", relief="solid", bd=1).grid(row=1, column=1, sticky="w", pady=10)

    tk.Label(content_frame, text="Thời gian một câu (giây):", font=font_label, bg="#ffffff").grid(row=2, column=0, padx=20, pady=10, sticky="w")
    time_var = tk.StringVar(value=str(config.QUESTION_TIME_LIMIT))
    tk.Entry(content_frame, textvariable=time_var, width=10, font=font_label, bg="#f9fafb", relief="solid", bd=1).grid(row=2, column=1, sticky="w", pady=10)

    tk.Label(content_frame, text="Thư mục bộ đề:", font=font_label, bg="#ffffff").grid(row=3, column=0, padx=20, pady=10, sticky="w")
    
    current_folder = config.QUIZ_EASY_PATH.parent
    folder_var = tk.StringVar(value=str(current_folder))
    tk.Entry(content_frame, textvariable=folder_var, width=32, state="readonly", font=("Arial", 11)).grid(row=3, column=1, sticky="w", pady=10)

    def choose_folder():
        folder_selected = filedialog.askdirectory(initialdir=folder_var.get())
        if folder_selected:
            folder_var.set(folder_selected)

    tk.Button(content_frame, text=" Chọn thư mục ", command=choose_folder, bg="#3b82f6", fg="white", font=("Arial", 10, "bold"), relief="flat", cursor="hand2").grid(row=3, column=2, padx=10, pady=10)

    # --- Start Button ---
    def on_start():
        try:
            r_sz = int(round_var.get())
            t_limit = float(time_var.get())
            if r_sz <= 0 or t_limit <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Lỗi", "Số câu hỏi và thời gian phải là số dương hợp lệ!")
            return

        folder = Path(folder_var.get())
        required = ["easy.csv", "medium.csv", "hard.csv", "extreme.csv"]
        for req in required:
            if not (folder / req).exists():
                messagebox.showerror("Lỗi", f"Thư mục thiếu file {req}!")
                return
        
        config.ROUND_SIZE = r_sz
        config.QUESTION_TIME_LIMIT = t_limit
        for k in config.DIFFICULTY_TIME_LIMITS:
            config.DIFFICULTY_TIME_LIMITS[k] = t_limit
            
        config.QUIZ_EASY_PATH = folder / "easy.csv"
        config.QUIZ_MEDIUM_PATH = folder / "medium.csv"
        config.QUIZ_HARD_PATH = folder / "hard.csv"
        config.QUIZ_EXTREME_PATH = folder / "extreme.csv"
        
        start_game[0] = True
        root.destroy()

    def on_closing():
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)

    btn_start = tk.Button(root, text="BẮT ĐẦU GAME", command=on_start, bg="#10b981", fg="white", font=("Arial", 14, "bold"), relief="flat", cursor="hand2")
    btn_start.pack(side="bottom", fill="x", padx=40, pady=(0, 20), ipady=8)

    root.mainloop()
    return start_game[0]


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
    if not show_setup_dialog():
        print("[INFO] Đã hủy khởi động game.")
        return

    from game.game_manager import GameManager
    from game.hand_tracking import HandTracker, HandState
    from game.quiz import QuizManager
    from game.ui import UI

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

        # Replay / Restart with same difficulty
        if key in (ord('r'), ord('R')):
            # Cho phép khởi động lại kể cả khi đang lúc playing, feedback hoặc end
            if manager.state in {"playing", "feedback", "end"}:
                try:
                    manager.start_game(manager.difficulty)
                except Exception as e:
                    show_error_screen(str(e))
                    break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
