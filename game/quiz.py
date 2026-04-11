import csv
import random
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from utils.config import QUESTION_IMAGES_DIR, ROUND_SIZE

@dataclass
class Question:
    question: str
    image_link: str
    answer_a: str
    answer_b: str
    answer_c: str
    answer_d: str
    correct: str

    def answer_by_key(self, key: str) -> str:
        mapping = {
            "A": self.answer_a,
            "B": self.answer_b,
            "C": self.answer_c,
            "D": self.answer_d,
        }
        return mapping[key]

class QuizManager:
    def __init__(self, csv_path: Path):
        self.csv_path = csv_path
        self._all_questions: List[Question] = []  # bộ gốc 120 câu
        self.questions: List[Question] = []        # câu chưa chơi
        self._index = 0

    def _load_from_csv(self):
        """Đọc CSV 1 lần, lưu vào _all_questions."""
        if self._all_questions:
            return  # đã đọc rồi, không đọc lại

        if not self.csv_path.exists():
            raise FileNotFoundError(f"Không tìm thấy file quiz: {self.csv_path}")

        questions = []
        last_decode_error = None
        for encoding in ("utf-8-sig", "utf-8", "cp1258"):
            try:
                with open(self.csv_path, "r", encoding=encoding, newline="") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        normalized = {k.strip(): (v or "").strip() for k, v in row.items()}
                        question = normalized.get("question", "")
                        image_link = self._resolve_image_link(normalized.get("image_link", ""))
                        a = normalized.get("answerA", normalized.get("A", ""))
                        b = normalized.get("answerB", normalized.get("B", ""))
                        c = normalized.get("answerC", normalized.get("C", ""))
                        d = normalized.get("answerD", normalized.get("D", ""))
                        correct = normalized.get("correct", "").upper()

                        if question and a and b and c and d and correct in {"A", "B", "C", "D"}:
                            questions.append(
                                Question(question, image_link, a, b, c, d, correct)
                            )
                break
            except UnicodeDecodeError as exc:
                last_decode_error = exc

        if not questions and last_decode_error is not None:
            raise ValueError(f"Không đọc được quiz.csv do lỗi encoding: {last_decode_error}")

        if not questions:
            raise ValueError("quiz.csv rỗng hoặc sai định dạng.")

        self._all_questions = questions

    def load(self):
        """Chuẩn bị câu hỏi cho ván mới.

        Lấy tiếp từ pool câu chưa chơi. Khi không đủ câu cho 1 ván,
        giữ lại câu còn dư + bổ sung từ bộ gốc (shuffle) để đủ.
        """
        self._load_from_csv()

        remaining = self.questions[self._index:]

        if len(remaining) < ROUND_SIZE:
            # Lấy những câu đã chơi rồi (trừ câu còn dư)
            remaining_set = {q.question for q in remaining}
            played = [q for q in self._all_questions if q.question not in remaining_set]
            random.shuffle(played)
            # Ghép: câu dư (chưa chơi) + câu đã chơi (shuffle lại)
            self.questions = remaining + played
            self._index = 0

    def _resolve_image_link(self, image_link: str) -> str:
        image_link = (image_link or "").strip()
        if not image_link or image_link.upper() in {"NULL", "NONE", "N/A", "NA", "-"}:
            return ""

        path = Path(image_link)
        if path.is_absolute():
            return str(path)

        normalized_rel_paths = [path]
        if len(path.parts) >= 2 and path.parts[0].lower() in {"image", "images"}:
            normalized_rel_paths.append(Path(path.name))

        candidates = [self.csv_path.parent / p for p in normalized_rel_paths]
        candidates.extend(QUESTION_IMAGES_DIR / p for p in normalized_rel_paths)
        candidates.append(QUESTION_IMAGES_DIR / path.name)
        candidates.append(self.csv_path.parent / "images" / path.name)
        candidates.append(self.csv_path.parent / "image" / path.name)
        for candidate in candidates:
            if candidate.exists():
                return str(candidate)

        # Keep deterministic default even when file does not exist yet.
        return str(QUESTION_IMAGES_DIR / path.name)

    def next_question(self) -> Optional[Question]:
        if self._index >= len(self.questions):
            return None
        q = self.questions[self._index]
        self._index += 1
        return q
