"""Adaptive, stateful AI interview coach with rubric scoring and follow-ups."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Dict, List, Optional, Sequence


@dataclass
class Question:
    topic: str
    prompt: str
    is_gap_skill: bool = False
    is_followup: bool = False


@dataclass
class RubricScore:
    technical_accuracy: int  # 1..5
    depth: int               # 1..5
    clarity: int             # 1..5
    star_structure: int      # 1..5

    @property
    def average(self) -> float:
        return round((self.technical_accuracy + self.depth + self.clarity + self.star_structure) / 4.0, 2)


@dataclass
class InterviewTurn:
    question: Question
    answer: str
    score: RubricScore
    feedback: str


@dataclass
class InterviewReport:
    role: str
    turns: List[InterviewTurn] = field(default_factory=list)
    overall_score: float = 0.0
    weak_areas: List[str] = field(default_factory=list)
    recommended_drills: List[str] = field(default_factory=list)


class InterviewCoachAgent:
    """Generates role-tailored questions, scores answers on a rubric, and adapts follow-ups."""

    def __init__(self, role: str, resume_skills: Sequence[str], jd_skills: Sequence[str]) -> None:
        self.role = role
        self.resume_skills = [s.strip() for s in resume_skills if s.strip()]
        self.jd_skills = [s.strip() for s in jd_skills if s.strip()]
        self.turns: List[InterviewTurn] = []
        self._queue: List[Question] = self._build_question_queue()

    def _build_question_queue(self) -> List[Question]:
        resume_lower = {s.lower() for s in self.resume_skills}
        gaps = [s for s in self.jd_skills if s.lower() not in resume_lower]
        shared = [s for s in self.jd_skills if s.lower() in resume_lower]

        queue: List[Question] = []
        for skill in gaps:
            queue.append(
                Question(
                    topic=skill,
                    prompt=f"This {self.role} role requires {skill}. How would you design or debug a production system using {skill}?",
                    is_gap_skill=True,
                )
            )
        for skill in shared:
            queue.append(
                Question(
                    topic=skill,
                    prompt=f"Tell me about a challenging problem you solved with {skill}—what was the situation, action, and measurable result?",
                    is_gap_skill=False,
                )
            )
        return queue

    def next_question(self) -> Optional[Question]:
        return self._queue.pop(0) if self._queue else None

    @staticmethod
    def score_answer(question: Question, answer: str) -> RubricScore:
        words = re.findall(r"[a-zA-Z0-9_]+", answer.lower())
        word_count = len(words)
        topic_hit = question.topic.lower() in answer.lower()

        tech = 4 if topic_hit and word_count >= 15 else (3 if topic_hit or word_count >= 12 else 2)
        depth = 5 if word_count >= 40 else (4 if word_count >= 25 else (3 if word_count >= 12 else 2))
        clarity = 4 if word_count >= 10 else 2
        star_markers = sum(1 for k in ("situation", "task", "action", "result", "impact", "latency", "reduced", "improved") if k in answer.lower())
        star = min(5, 2 + star_markers)

        return RubricScore(
            technical_accuracy=tech,
            depth=depth,
            clarity=clarity,
            star_structure=star,
        )

    def submit_answer(self, question: Question, answer: str) -> InterviewTurn:
        score = self.score_answer(question, answer)
        needs_followup = (score.depth < 3 or score.technical_accuracy < 3) and not question.is_followup

        if needs_followup:
            feedback = f"Answer on {question.topic} needs more concrete technical depth. Follow-up queued."
            self._queue.insert(
                0,
                Question(
                    topic=question.topic,
                    prompt=f"Follow-up on {question.topic}: Can you walk through a specific architecture trade-off or failure mode?",
                    is_gap_skill=question.is_gap_skill,
                    is_followup=True,
                ),
            )
        else:
            feedback = f"Solid response on {question.topic} (avg={score.average}/5)."

        turn = InterviewTurn(question=question, answer=answer, score=score, feedback=feedback)
        self.turns.append(turn)
        return turn

    def generate_report(self) -> InterviewReport:
        if not self.turns:
            return InterviewReport(role=self.role)
        overall = round(sum(t.score.average for t in self.turns) / len(self.turns), 2)
        weak = sorted({t.question.topic for t in self.turns if t.score.average < 3.5})
        drills = [f"Practice 2 STAR + architecture answers for {w}" for w in weak]
        return InterviewReport(
            role=self.role,
            turns=list(self.turns),
            overall_score=overall,
            weak_areas=weak,
            recommended_drills=drills,
        )
