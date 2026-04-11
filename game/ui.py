import cv2
import numpy as np
from pathlib import Path


from utils.config import (
    FACULTY_LOGO_PATH,
    HEIGHT,
    PREVIEW_H,
    PREVIEW_W,
    THEME,
    VIC_LOGO_PATH,
    VKU_LOGO_PATH,
    WIDTH,
    QUESTION_IMAGES_DIR
)
from utils.helpers import alpha_blend, draw_glow_cursor, draw_multiline_text, draw_text, draw_text_box, load_bgr, load_bgra, resize_keep_ratio, rounded_panel

class UI:
    def __init__(self, background, logos):
        self.background = background
        self.vku_logo, self.faculty_logo, self.vic_logo = logos
        self.question_image_cache = {}

    def make_base(self):
        frame = self.background.copy()
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (WIDTH, 120), (255, 255, 255), -1)
        cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

        rounded_panel(frame, (22, 18, 210, 82), (255, 255, 255), radius=20, alpha=0.92)
        rounded_panel(frame, (WIDTH - 480, 18, 458, 82), (255, 255, 255), radius=20, alpha=0.92)
        rounded_panel(frame, (290, 18, 700, 82), (255, 255, 255), radius=20, alpha=0.92)
        return frame

    def draw_header(self, frame, score, timer):
        draw_text(frame, f"Thời gian: {int(timer)}s", (45, 44), size=28, color=THEME["blue"])
        draw_text(frame, f"Điểm: {score}", (WIDTH - 210, 44), size=30, color=THEME["orange"])
        draw_text(frame, "MOSQUITO QUIZ GAME", (360, 42), size=30, color=THEME["dark"])

        # logos
        self._draw_logo_fit(frame, self.vku_logo, (WIDTH - 360, 18, 80, 80))
        self._draw_logo_fit(frame, self.faculty_logo, (WIDTH - 450, 18, 80, 80))
        self._draw_logo_fit(frame, self.vic_logo, (250, 18, 80, 80))

    def _draw_logo_fit(self, frame, logo, rect):
        if logo is None:
            return

        x, y, w, h = rect
        lh, lw = logo.shape[:2]
        if lw <= 0 or lh <= 0:
            return

        scale = min(w / lw, h / lh)
        nw = max(1, int(lw * scale))
        nh = max(1, int(lh * scale))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
        resized = cv2.resize(logo, (nw, nh), interpolation=interpolation)

        ox = x + (w - nw) // 2
        oy = y + (h - nh) // 2
        frame[oy:oy + nh, ox:ox + nw] = resized[:, :, :3]

    # def _load_question_image(self, image_path):
    #     if not image_path:
    #         return None
    #     key = str(image_path)
    #     if key in self.question_image_cache:
    #         return self.question_image_cache[key]

    #     img = load_bgr(Path(key))
    #     self.question_image_cache[key] = img
    #     return img

    def _load_question_image(self, image_path):
        if not image_path:
            return None

        key = str(image_path)

        if key in self.question_image_cache:
            return self.question_image_cache[key]

        full_path = QUESTION_IMAGES_DIR / key

        if not full_path.exists():
            print("Image not found:", full_path)
            return None

        img = load_bgr(full_path)
        self.question_image_cache[key] = img
        return img

    def _fit_image(self, image, max_w, max_h):
        if image is None:
            return None
        ih, iw = image.shape[:2]
        if iw <= 0 or ih <= 0:
            return None

        scale = min(max_w / iw, max_h / ih)
        nw = max(1, int(iw * scale))
        nh = max(1, int(ih * scale))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
        return cv2.resize(image, (nw, nh), interpolation=interpolation)

    def draw_question(self, frame, question_text, round_index, image_path=""):
        x, y, w, h = (120, 128, 1040, 124)
        padding = 16
        image = self._load_question_image(image_path)

        overlay = frame.copy()
        cv2.rectangle(overlay, (x, y), (x + w, y + h), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.92, frame, 0.08, 0, frame)
        cv2.rectangle(frame, (x, y), (x + w, y + h), THEME["blue"], 2, cv2.LINE_AA)

        reserve_w = 0
        if image is not None:
            reserve_w = 236
            thumb = self._fit_image(image, max_w=reserve_w - 14, max_h=h - 14)
            if thumb is not None:
                th, tw = thumb.shape[:2]
                tx = x + w - tw - 8
                ty = y + (h - th) // 2
                frame[ty:ty + th, tx:tx + tw] = thumb[:, :, :3]

        draw_multiline_text(
            frame,
            f"Câu {round_index}/5: {question_text}",
            (x + padding, y + padding),
            w - (2 * padding) - reserve_w,
            size=30,
            color=THEME["dark"],
            line_gap=6,
        )

    def draw_preview(self, frame, preview_frame, is_fist):
        if preview_frame is None:
            return
        small = cv2.resize(preview_frame, (PREVIEW_W, PREVIEW_H))
        x = 24
        y = HEIGHT - PREVIEW_H - 24
        frame[y:y + PREVIEW_H, x:x + PREVIEW_W] = small
        cv2.rectangle(frame, (x, y), (x + PREVIEW_W, y + PREVIEW_H), THEME["white"], 2, cv2.LINE_AA)
        state_text = "Nắm tay: CHỌN" if is_fist else "Bàn tay mở: DI CHUYỂN"
        draw_text(frame, state_text, (x + 8, y - 28), size=22, color=THEME["white"], stroke_width=2, stroke_color=THEME["dark"])

    def draw_feedback(self, frame, message, color):
        rounded_panel(frame, (370, 600, 540, 68), (255, 255, 255), radius=18, alpha=0.9)
        draw_text(frame, message, (420, 615), size=28, color=color)

    def draw_menu(self, frame):
        draw_text_box(
            frame,
            "Mosquito Quiz Game\nĐập muỗi bằng cách đưa tay đến gần đáp án và chỉ nắm tay lại để chọn.",
            (240, 230, 800, 160),
            (255, 255, 255),
            text_color=THEME["dark"],
            border_color=THEME["blue"],
            font_size=30,
        )
        draw_text(frame, "Nhấn SPACE để bắt đầu", (430, 430), size=36, color=THEME["orange"], stroke_width=2, stroke_color=THEME["dark"])
        draw_text(frame, "ESC hoặc Q để thoát", (455, 480), size=24, color=THEME["blue"], stroke_width=2, stroke_color=THEME["white"])

    def draw_end(self, frame, score):
        rounded_panel(frame, (250, 200, 780, 250), (255, 255, 255), radius=22, alpha=0.94)
        cv2.rectangle(frame, (250, 200), (1030, 450), THEME["orange"], 3, cv2.LINE_AA)

        draw_text(
            frame,
            "Kết thúc lượt chơi",
            (640, 252),
            size=52,
            color=THEME["dark"],
            anchor="mm",
        )
        draw_text(
            frame,
            "Điểm cuối cùng",
            (640, 320),
            size=36,
            color=THEME["blue"],
            anchor="mm",
        )
        draw_text(
            frame,
            str(score),
            (640, 395),
            size=74,
            color=THEME["orange"],
            anchor="mm",
            stroke_width=2,
            stroke_color=THEME["dark"],
        )

        draw_text(frame, "Nhấn SPACE để chơi lại", (425, 500), size=38, color=THEME["orange"], stroke_width=2, stroke_color=THEME["dark"])
        draw_text(frame, "Nhấn ESC để thoát", (470, 548), size=26, color=THEME["blue"], stroke_width=2, stroke_color=THEME["white"])

    def render(self, manager, hand_state):
        frame = self.make_base()
        header_score = manager.final_score if manager.state == "end" else manager.score
        self.draw_header(frame, header_score, manager.remaining_time())

        if manager.state == "menu":
            self.draw_menu(frame)
        elif manager.state in {"playing", "feedback"}:
            if manager.current_question:
                self.draw_question(
                    frame,
                    manager.current_question.question,
                    manager.round_index,
                    manager.current_question.image_link,
                )
            for m in manager.mosquitoes:
                m.draw(frame)
            if manager.state == "feedback":
                self.draw_feedback(frame, manager.feedback_message, manager.feedback_color)
        elif manager.state == "end":
            self.draw_end(frame, manager.final_score)

        self.draw_preview(frame, hand_state.preview_frame, hand_state.is_fist)
        draw_glow_cursor(frame, hand_state.cursor, THEME["orange"])
        return frame
