import random
import time
from typing import List, Optional

from game.mosquito import Mosquito
from game.quiz import QuizManager, Question
from utils.config import (
    DIFFICULTY_TIME_LIMITS,
    FEEDBACK_DURATION,
    HIT_DISTANCE,
    QUESTION_TIME_LIMIT,
    ROUND_SIZE,
    SCORE_CORRECT,
    SCORE_TIMEOUT,
    SCORE_WRONG,
    WIDTH,
)
from utils.helpers import distance


class GameManager:
    def __init__(self, quiz_manager: QuizManager, mosquito_image):
        self.quiz_manager = quiz_manager
        self.mosquito_image = mosquito_image
        self.state = "menu"  # menu, playing, feedback, end
        self.difficulty = "easy"        # current difficulty
        self.score = 0
        self.round_index = 0
        self.current_question: Optional[Question] = None
        self.mosquitoes: List[Mosquito] = []
        self.question_started_at = 0.0
        self.feedback_started_at = 0.0
        self.feedback_message = ""
        self.feedback_color = (255, 255, 255)
        self.last_result = None
        self.final_score = 0

    # ------------------------------------------------------------------
    # Time limit per difficulty
    # ------------------------------------------------------------------

    @property
    def question_time_limit(self) -> float:
        return DIFFICULTY_TIME_LIMITS.get(self.difficulty, QUESTION_TIME_LIMIT)

    # ------------------------------------------------------------------
    # Game flow
    # ------------------------------------------------------------------

    def start_game(self, difficulty: str = "easy"):
        self.difficulty = difficulty
        self.state = "playing"
        self.score = 0
        self.final_score = 0
        self.round_index = 0
        self.quiz_manager.load(difficulty)
        self._next_question()

    def _spawn_mosquitoes(self, question: Question):
        xs = [190, 450, 780, 1050]
        ys = [265, 385, 285, 395]
        keys = ["A", "B", "C", "D"]
        random.shuffle(ys)
        return [
            Mosquito(xs[i], ys[i], keys[i], question.answer_by_key(keys[i]), self.mosquito_image)
            for i in range(4)
        ]

    def _next_question(self):
        if self.round_index >= ROUND_SIZE:
            self.final_score = self.score
            self.score = 0
            self.state = "end"
            self.mosquitoes = []
            return

        q = self.quiz_manager.next_question()
        if q is None:
            self.final_score = self.score
            self.score = 0
            self.state = "end"
            self.mosquitoes = []
            return

        self.current_question = q
        self.mosquitoes = self._spawn_mosquitoes(q)
        self.question_started_at = time.time()
        self.round_index += 1
        self.last_result = None
        self.feedback_message = ""
        self.feedback_color = (255, 255, 255)

    def update(self, dt, hand_state):
        if self.state == "playing":
            for m in self.mosquitoes:
                m.update(dt)

            elapsed = time.time() - self.question_started_at
            if elapsed >= self.question_time_limit:
                self.score += SCORE_TIMEOUT
                self.last_result = "timeokut"
                if SCORE_TIMEOUT == 0:
                    self.feedback_message = "Hết giờ! Không cộng điểm."
                elif SCORE_TIMEOUT > 0:
                    self.feedback_message = f"Hết giờ! +{SCORE_TIMEOUT} điểm"
                else:
                    self.feedback_message = f"Hết giờ! {SCORE_TIMEOUT} điểm"
                self.feedback_color = (31, 191, 247)
                self.state = "feedback"
                self.feedback_started_at = time.time()
                return

            if hand_state.fist_edge and hand_state.cursor is not None:
                for m in self.mosquitoes:
                    if distance(hand_state.cursor, m.center()) <= HIT_DISTANCE:
                        self._answer(m.key)
                        m.trigger_flash()
                        break

        elif self.state == "feedback":
            if time.time() - self.feedback_started_at >= FEEDBACK_DURATION:
                self.state = "playing"
                self._next_question()

    def _answer(self, key: str):
        correct = self.current_question.correct
        if key == correct:
            self.score += SCORE_CORRECT
            self.last_result = "correct"
            self.feedback_message = f"Chính xác! +{SCORE_CORRECT} điểm"
            self.feedback_color = (66, 184, 131)
        else:
            self.score += SCORE_WRONG
            if self.score < 0:
                self.score = 0
            self.last_result = "wrong"
            self.feedback_message = f"Sai rồi! {SCORE_WRONG} điểm"
            self.feedback_color = (79, 89, 231)

        self.state = "feedback"
        self.feedback_started_at = time.time()

    def remaining_time(self):
        if self.state != "playing":
            return self.question_time_limit
        return max(0.0, self.question_time_limit - (time.time() - self.question_started_at))
