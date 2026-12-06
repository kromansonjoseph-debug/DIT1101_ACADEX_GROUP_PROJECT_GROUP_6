from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


class AcademicEntity(ABC):
    @abstractmethod
    def get_identifier(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def validate(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def to_summary_dict(self) -> dict[str, Any]:
        raise NotImplementedError


class Evaluable(ABC):
    @abstractmethod
    def compute_points(self) -> float:
        raise NotImplementedError

    @abstractmethod
    def status_label(self) -> str:
        raise NotImplementedError


class Person(AcademicEntity):
    def __init__(self, full_name: str, email: str = ""):
        self.full_name = full_name
        self.email = email

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        cleaned = " ".join((value or "").strip().split())
        if len(cleaned) < 1:
            cleaned = "User"
        self._full_name = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = (value or "").strip().lower()

    def get_identifier(self) -> str:
        return self._email or self._full_name

    def validate(self) -> bool:
        return len(self._full_name) >= 1

    def to_summary_dict(self) -> dict[str, Any]:
        return {"full_name": self._full_name, "email": self._email}


class LecturerUser(Person):
    def __init__(self, full_name: str, email: str = "", role: str = "Lecturer"):
        super().__init__(full_name=full_name, email=email)
        self.role = role

    @property
    def role(self) -> str:
        return self._role

    @role.setter
    def role(self, value: str) -> None:
        clean = (value or "").strip()
        self._role = clean if clean in ("Lecturer", "Student") else "Lecturer"

    def to_summary_dict(self) -> dict[str, Any]:
        base = super().to_summary_dict()
        base["role"] = self._role
        return base


class StudentRecord(Person):
    def __init__(
        self,
        student_id: str,
        full_name: str,
        department: str = "",
        program: str = "",
        student_class: str = "",
        enrollment_year: int = 2026,
        email: str = "",
    ):
        super().__init__(full_name=full_name, email=email)
        self.student_id = student_id
        self.department = department
        self.program = program
        self.student_class = student_class
        self.enrollment_year = enrollment_year

    @property
    def student_id(self) -> str:
        return self._student_id

    @student_id.setter
    def student_id(self, value: str) -> None:
        self._student_id = (value or "").strip().upper()

    @property
    def enrollment_year(self) -> int:
        return self._enrollment_year

    @enrollment_year.setter
    def enrollment_year(self, value: int) -> None:
        self._enrollment_year = int(value)

    def get_identifier(self) -> str:
        return self._student_id

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "student_id": self._student_id,
            "full_name": self.full_name,
            "department": self.department,
            "program": self.program,
            "student_class": self.student_class,
            "enrollment_year": self._enrollment_year,
        }


class ModuleResult(AcademicEntity, Evaluable):
    GRADE_BOUNDARIES: tuple[tuple[float, str], ...] = (
        (80.0, "A+"),
        (75.0, "A"),
        (70.0, "B+"),
        (65.0, "B"),
        (60.0, "C+"),
        (55.0, "C"),
        (50.0, "D"),
        (0.0, "F"),
    )
    GRADE_POINTS: dict[str, float] = {
        "A+": 4.0,
        "A": 4.0,
        "B+": 3.5,
        "B": 3.0,
        "C+": 2.5,
        "C": 2.0,
        "D": 1.0,
        "F": 0.0,
    }

    def __init__(self, student_id: str, student_name: str, course_name: str, term: str, score: float):
        self.student_id = student_id
        self.student_name = (student_name or "").strip()
        self.course_name = course_name
        self.term = term
        self.score = score

    @staticmethod
    def calculate_grade(score: float) -> str:
        val = float(score)
        for threshold, letter in ModuleResult.GRADE_BOUNDARIES:
            if val >= threshold:
                return letter
        return "F"

    @staticmethod
    def grade_to_points(grade: str) -> float:
        return ModuleResult.GRADE_POINTS.get((grade or "").strip().upper(), 0.0)

    @property
    def course_name(self) -> str:
        return self._course_name

    @course_name.setter
    def course_name(self, value: str) -> None:
        clean = " ".join((value or "").strip().split())
        if not clean:
            raise ValueError("Course name cannot be empty.")
        self._course_name = clean

    @property
    def term(self) -> str:
        return self._term

    @term.setter
    def term(self, value: str) -> None:
        self._term = (value or "").strip() or "Semester 1"

    @property
    def score(self) -> float:
        return self._score

    @score.setter
    def score(self, value: float) -> None:
        sc = round(float(value), 2)
        if not (0.0 <= sc <= 100.0):
            raise ValueError("Score must be between 0 and 100.")
        self._score = sc
        self._grade = self.calculate_grade(sc)

    @property
    def grade(self) -> str:
        return self._grade

    def compute_points(self) -> float:
        return self.grade_to_points(self._grade)

    def status_label(self) -> str:
        return "Pass" if self._score >= 50.0 else "Resit"

    def get_identifier(self) -> str:
        return f"{self.student_id}:{self._course_name}:{self._term}"

    def validate(self) -> bool:
        return bool(self.student_id and self._course_name and 0.0 <= self._score <= 100.0)

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "student_id": self.student_id,
            "course_name": self._course_name,
            "term": self._term,
            "score": self._score,
            "grade": self._grade,
            "points": self.compute_points(),
            "status": self.status_label(),
        }


@dataclass
class GradeQuery:
    student_id: str
    course_name: str
    reason: str
    status: str = "Pending"


class AcademicRegistry:
    def __init__(self):
        self.students: dict[str, StudentRecord] = {}
        self.results: list[ModuleResult] = []
        self.queries: list[GradeQuery] = []