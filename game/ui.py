import cv2
import numpy as np
from pathlib import Path


from utils.config import (
    DIFFICULTY_COLORS,
    DIFFICULTY_LABELS,
    FACULTY_LOGO_PATH,
    HEIGHT,
    PREVIEW_H,
    PREVIEW_W,
    THEME,
    VIC_LOGO_PATH,
    VKU_LOGO_PATH,
    WIDTH,
    QUESTION_IMAGES_DIR,
    ROUND_SIZE,
)

QR_CODE_PATH = Path(__file__).resolve().parent.parent / "data" / "images" / "qr_code.jpg"
QR_SIZE      = 130   # px — đủ lớn để quét, không che UI
QR_MARGIN    = 10    # px — khoảng cách từ cạnh màn hình

from utils.helpers import (
    alpha_blend,
    draw_glow_cursor,
    draw_multiline_text,
    draw_text,
    draw_text_box,
    load_bgr,
    load_bgra,
    resize_keep_ratio,
    rounded_panel,
)


class UI:
    def __init__(self, background, logos):
        self.background = background
        self.vku_logo, self.faculty_logo, self.vic_logo = logos
        self.question_image_cache = {}
        self._qr_cache = {}
        self._qr_img   = self._load_qr(QR_CODE_PATH, QR_SIZE)

    # ------------------------------------------------------------------
    # QR Code
    # ------------------------------------------------------------------

    def _load_qr(self, path, size: int):
        """Load, resize và cache QR code image."""
        key = str(path)
        if key in self._qr_cache:
            return self._qr_cache[key]
        img = load_bgr(Path(path))
        if img is not None:
            img = cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)
        self._qr_cache[key] = img
        return img

    def draw_qr(self, frame):
        """Vẽ QR code góc dưới bên phải, nền trắng để dễ quét."""
        qr = self._qr_img
        if qr is None:
            return

        x = WIDTH  - QR_SIZE - QR_MARGIN   # 1140
        y = HEIGHT - QR_SIZE - QR_MARGIN   # 580
        pad = 5

        # Nền trắng nổi bật
        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (x - pad, y - pad),
            (x + QR_SIZE + pad, y + QR_SIZE + pad),
            (255, 255, 255), -1,
        )
        cv2.addWeighted(overlay, 0.92, frame, 0.08, 0, frame)

        # Dán QR
        frame[y : y + QR_SIZE, x : x + QR_SIZE] = qr[:, :, :3]

        # Viền mỏng
        cv2.rectangle(
            frame,
            (x - pad, y - pad),
            (x + QR_SIZE + pad, y + QR_SIZE + pad),
            (180, 180, 180), 1, cv2.LINE_AA,
        )

    # ------------------------------------------------------------------
    # Base frame
    # ------------------------------------------------------------------

    def make_base(self):
        frame = self.background.copy()
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (WIDTH, 120), (255, 255, 255), -1)
        cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

        rounded_panel(frame, (22, 18, 210, 82), (255, 255, 255), radius=20, alpha=0.92)
        rounded_panel(frame, (WIDTH - 480, 18, 458, 82), (255, 255, 255), radius=20, alpha=0.92)
        rounded_panel(frame, (290, 18, 700, 82), (255, 255, 255), radius=20, alpha=0.92)
        return frame

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------

    def draw_header(self, frame, score, timer, difficulty="easy"):
        draw_text(frame, f"Thời gian: {int(timer)}s", (45, 44), size=28, color=THEME["blue"])
        draw_text(frame, f"Điểm: {score}", (WIDTH - 210, 44), size=30, color=THEME["orange"])

        # logos
        draw_text(frame, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG VIỆT HÀN", (320, 20, 50, 50), size=18, color=THEME["dark"])
        self._draw_logo_fit(frame, self.vku_logo,     (300, 47, 50, 50))
        self._draw_logo_fit(frame, self.faculty_logo, (390, 47, 50, 50))
        self._draw_logo_fit(frame, self.vic_logo,     (480, 47, 50, 50))
        
        # Tiêu đề
        draw_text(frame, "MOSQUITO QUIZ GAME", (580, 50), size=30, color=THEME["dark"])

        # Difficulty badge — shown only during gameplay
        self._draw_difficulty_badge(frame, difficulty)

    def _draw_difficulty_badge(self, frame, difficulty: str):
        label = DIFFICULTY_LABELS.get(difficulty, "")
        if not label:
            return
        color_bgr = DIFFICULTY_COLORS.get(difficulty, THEME["blue"])

        # Badge background pill  (bottom-left of header)
        bx, by, bw, bh = 22, 96, 160, 30
        overlay = frame.copy()
        cv2.rectangle(overlay, (bx, by), (bx + bw, by + bh), color_bgr, -1, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), color_bgr, 1, cv2.LINE_AA)

        draw_text(
            frame,
            f"Mức: {label}",
            (bx + bw // 2, by + bh // 2 + 1),
            size=18,
            color=(255, 255, 255),
            anchor="mm",
            stroke_width=1,
            stroke_color=(30, 30, 30),
        )

    # ------------------------------------------------------------------
    # Logo helper
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Question image
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Question panel
    # ------------------------------------------------------------------

    def draw_question(self, frame, question_text, round_index, image_path=""):
        x, y, w, h = (214, 132, 946, 124)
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
            f"Câu {round_index}/{ROUND_SIZE}: {question_text}",
            (x + padding, y + padding),
            w - (2 * padding) - reserve_w,
            size=30,
            color=THEME["dark"],
            line_gap=6,
        )

    # ------------------------------------------------------------------
    # Preview (webcam thumbnail)
    # ------------------------------------------------------------------

    def draw_preview(self, frame, preview_frame, is_fist):
        if preview_frame is None:
            return
        small = cv2.resize(preview_frame, (PREVIEW_W, PREVIEW_H))
        # Đặt camera dưới cột thời gian (top-left, ngay dưới header)
        x = 22
        y = 132
        frame[y:y + PREVIEW_H, x:x + PREVIEW_W] = small
        cv2.rectangle(frame, (x, y), (x + PREVIEW_W, y + PREVIEW_H), THEME["white"], 2, cv2.LINE_AA)
        state_text = "Nắm tay: CHỌN" if is_fist else "Bàn tay mở: DI CHUYỂN"
        draw_text(
            frame, state_text, (x + 4, y + PREVIEW_H + 4),
            size=18, color=THEME["white"], stroke_width=2, stroke_color=THEME["dark"],
        )

    # ------------------------------------------------------------------
    # Feedback banner
    # ------------------------------------------------------------------

    def draw_feedback(self, frame, message, color):
        rounded_panel(frame, (370, 600, 540, 68), (255, 255, 255), radius=18, alpha=0.9)
        draw_text(frame, message, (420, 615), size=28, color=color)

    # ------------------------------------------------------------------
    # Menu screen
    # ------------------------------------------------------------------

    def draw_menu(self, frame):
        # Title box
        draw_text_box(
            frame,
            "Mosquito Quiz Game\nĐập muỗi bằng cách đưa tay đến gần đáp án và nắm tay lại để chọn.",
            (240, 190, 800, 140),
            (255, 255, 255),
            text_color=THEME["dark"],
            border_color=THEME["blue"],
            font_size=28,
        )

        # Difficulty buttons — 4 nút ngang
        btn_configs = [
            ("D  -  DỄ",        (105, 360, 230, 66), DIFFICULTY_COLORS["easy"]),
            ("T  -  TRUNG BÌNH", (360, 360, 260, 66), DIFFICULTY_COLORS["medium"]),
            ("K  -  KHÓ",       (645, 360, 230, 66), DIFFICULTY_COLORS["hard"]),
            ("X  -  CỰC KHÓ",   (900, 360, 265, 66), DIFFICULTY_COLORS["extreme"]),
        ]

        for label, (bx, by, bw, bh), color in btn_configs:
            overlay = frame.copy()
            cv2.rectangle(overlay, (bx, by), (bx + bw, by + bh), color, -1, cv2.LINE_AA)
            cv2.addWeighted(overlay, 0.82, frame, 0.18, 0, frame)
            cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), color, 2, cv2.LINE_AA)
            draw_text(
                frame, label,
                (bx + bw // 2, by + bh // 2 + 2),
                size=24, color=(255, 255, 255), anchor="mm",
                stroke_width=2, stroke_color=(20, 20, 20),
            )

        draw_text(
            frame,
            "Nhấn  D / T / K / X  để chọn mức độ và bắt đầu chơi",
            (640, 456),
            size=30, color=THEME["orange"], anchor="mm",
            stroke_width=2, stroke_color=THEME["dark"],
        )
        draw_text(
            frame,
            "ESC hoặc Q để thoát",
            (640, 500),
            size=24, color=THEME["blue"], anchor="mm",
            stroke_width=2, stroke_color=THEME["white"],
        )

        # info note
        draw_text(
            frame,
            "Mỗi ván 5 câu  •  Tất cả mức: 20s/câu",
            (640, 546),
            size=22, color=THEME["dark"], anchor="mm",
        )

    # ------------------------------------------------------------------
    # End screen
    # ------------------------------------------------------------------

    def draw_end(self, frame, score, difficulty="easy"):
        rounded_panel(frame, (250, 190, 780, 270), (255, 255, 255), radius=22, alpha=0.94)
        diff_color = DIFFICULTY_COLORS.get(difficulty, THEME["blue"])
        cv2.rectangle(frame, (250, 190), (1030, 460), diff_color, 3, cv2.LINE_AA)

        draw_text(frame, "Kết thúc lượt chơi", (640, 242), size=52, color=THEME["dark"], anchor="mm")

        diff_label = DIFFICULTY_LABELS.get(difficulty, "")
        draw_text(
            frame, f"Mức độ: {diff_label}", (640, 300),
            size=30, color=diff_color, anchor="mm",
        )
        draw_text(frame, "Điểm cuối cùng", (640, 340), size=36, color=THEME["blue"], anchor="mm")
        draw_text(
            frame, str(score), (640, 410), size=74, color=THEME["orange"], anchor="mm",
            stroke_width=2, stroke_color=THEME["dark"],
        )

        draw_text(
            frame, "Nhấn  D / T / K / X  để chơi lại",
            (640, 498), size=34, color=THEME["orange"], anchor="mm",
            stroke_width=2, stroke_color=THEME["dark"],
        )
        draw_text(
            frame, "Nhấn R để chơi lại cùng mức độ",
            (640, 530), size=28, color=THEME["success"], anchor="mm",
            stroke_width=1, stroke_color=THEME["dark"],
        )
        draw_text(
            frame, "Nhấn ESC để thoát",
            (640, 570), size=26, color=THEME["blue"], anchor="mm",
            stroke_width=2, stroke_color=THEME["white"],
        )

    # ------------------------------------------------------------------
    # Main render
    # ------------------------------------------------------------------

    def render(self, manager, hand_state):
        frame = self.make_base()

        header_score = manager.final_score if manager.state == "end" else manager.score
        # Show badge only during active gameplay
        show_difficulty = manager.state in {"playing", "feedback", "end"}
        self.draw_header(
            frame, header_score, manager.remaining_time(),
            difficulty=manager.difficulty if show_difficulty else "",
        )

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
            self.draw_end(frame, manager.final_score, manager.difficulty)

        self.draw_preview(frame, hand_state.preview_frame, hand_state.is_fist)
        self.draw_qr(frame)
        draw_glow_cursor(frame, hand_state.cursor, THEME["orange"])
        return frame
