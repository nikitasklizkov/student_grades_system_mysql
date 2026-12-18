"""Модели данных предметной области учета успеваемости студентов."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Student:
    """Класс, представляющий сущность студента."""

    full_name: str
    group_name: str
    student_card: str
    student_id: Optional[int] = None

    def __str__(self) -> str:
        return f"{self.full_name} (группа {self.group_name}, № {self.student_card})"


@dataclass
class Discipline:
    """Класс, представляющий учебную дисциплину."""

    title: str
    hours: int
    teacher: str
    discipline_id: Optional[int] = None

    def __str__(self) -> str:
        return f"{self.title} ({self.hours} ч., преп. {self.teacher})"


@dataclass
class Grade:
    """Класс, представляющий запись об оценке студента по дисциплине."""

    student_id: int
    discipline_id: int
    score: int
    exam_date: str
    grade_id: Optional[int] = None
    student_name: str = ""
    group_name: str = ""
    discipline_title: str = ""

    def get_verbal_grade(self) -> str:
        """Возвращает словесное описание оценки."""
        mapping = {
            5: "Отлично",
            4: "Хорошо",
            3: "Удовлетворительно",
            2: "Неудовлетворительно",
        }
        return mapping.get(self.score, "Не определено")
