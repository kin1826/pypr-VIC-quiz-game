import csv
import random
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from utils.config import (
    QUESTION_IMAGES_DIR,
    QUIZ_EASY_PATH,
    QUIZ_EXTREME_PATH,
    QUIZ_HARD_PATH,
    QUIZ_MEDIUM_PATH,
    ROUND_SIZE,
)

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


# Map difficulty → CSV path
DIFFICULTY_PATHS = {
    "easy":    QUIZ_EASY_PATH,
    "medium":  QUIZ_MEDIUM_PATH,
    "hard":    QUIZ_HARD_PATH,
    "extreme": QUIZ_EXTREME_PATH,
}


class QuizManager:
    def __init__(self):
        # Cache: difficulty → list of all questions loaded from CSV
        self._cache: dict[str, List[Question]] = {}
        # Current active pool (shuffled, unplayed questions)
        self.questions: List[Question] = []
        self._index = 0
        self.current_difficulty: str = "easy"

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_csv(self, difficulty: str) -> List[Question]:
        """Read CSV once for a given difficulty; cache result."""
        if difficulty in self._cache:
            return self._cache[difficulty]

        csv_path = DIFFICULTY_PATHS.get(difficulty, QUIZ_EASY_PATH)

        if not csv_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy file câu hỏi ({difficulty}): {csv_path}"
            )

        questions: List[Question] = []
        last_decode_error = None

        for encoding in ("utf-8-sig", "utf-8", "cp1258"):
            try:
                with open(csv_path, "r", encoding=encoding, newline="") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if not row or all(v is None for v in row.values()):
                            continue
                        normalized = {
                            (k or "").strip(): (v or "").strip() for k, v in row.items()
                        }
                        question   = normalized.get("question", "")
                        image_link = self._resolve_image_link(
                            normalized.get("image_link", ""), csv_path
                        )
                        a = normalized.get("answerA", normalized.get("A", ""))
                        b = normalized.get("answerB", normalized.get("B", ""))
                        c = normalized.get("answerC", normalized.get("C", ""))
                        d = normalized.get("answerD", normalized.get("D", ""))
                        correct = normalized.get("correct", "").upper()

                        if (
                            question
                            and a and b and c and d
                            and correct in {"A", "B", "C", "D"}
                        ):
                            questions.append(
                                Question(question, image_link, a, b, c, d, correct)
                            )
                break
            except UnicodeDecodeError as exc:
                last_decode_error = exc
                questions = []

        if not questions and last_decode_error is not None:
            raise ValueError(
                f"Không đọc được file ({difficulty}) do lỗi encoding: {last_decode_error}"
            )
        if not questions:
            raise ValueError(
                f"File câu hỏi ({difficulty}) rỗng hoặc sai định dạng."
            )

        self._cache[difficulty] = questions
        return questions

    def _resolve_image_link(self, image_link: str, csv_path: Path) -> str:
        image_link = (image_link or "").strip()
        if not image_link or image_link.upper() in {"NULL", "NONE", "N/A", "NA", "-"}:
            return ""

        path = Path(image_link)
        if path.is_absolute():
            return str(path)

        normalized_rel_paths = [path]
        if len(path.parts) >= 2 and path.parts[0].lower() in {"image", "images"}:
            normalized_rel_paths.append(Path(path.name))

        candidates = [csv_path.parent / p for p in normalized_rel_paths]
        candidates.extend(QUESTION_IMAGES_DIR / p for p in normalized_rel_paths)
        candidates.append(QUESTION_IMAGES_DIR / path.name)
        candidates.append(csv_path.parent / "images" / path.name)
        candidates.append(csv_path.parent / "image" / path.name)

        for candidate in candidates:
            if candidate.exists():
                return str(candidate)

        return str(QUESTION_IMAGES_DIR / path.name)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load(self, difficulty: str = "easy"):
        """Prepare questions for a new game round with the given difficulty."""
        self.current_difficulty = difficulty
        all_questions = self._load_csv(difficulty)

        # Luôn shuffle fresh mỗi lần bắt đầu game mới
        pool = list(all_questions)
        random.shuffle(pool)
        self.questions = pool
        self._index = 0

    def next_question(self) -> Optional[Question]:
        if self._index >= len(self.questions):
            return None
        q = self.questions[self._index]
        self._index += 1
        return q
