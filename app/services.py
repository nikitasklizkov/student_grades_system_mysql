"""Модуль бизнес-логики системы учета успеваемости студентов."""

from typing import List, Optional
from app.database import DatabaseManager
from app.models import Student, Discipline, Grade
from app.validators import DataValidator, ValidationError


class AcademicService:
    """Сервисный класс для управления студентами, дисциплинами и расчетом успеваемости."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db = db_manager

    def create_student(self, full_name: str, group_name: str, student_card: str) -> Student:
        clean_name = DataValidator.validate_full_name(full_name)
        clean_group = DataValidator.validate_group_name(group_name)
        clean_card = DataValidator.validate_student_card(student_card)
        student = Student(full_name=clean_name, group_name=clean_group, student_card=clean_card)
        try:
            student.student_id = self.db.add_student(student)
        except Exception as exc:
            if self.db.is_duplicate_error(exc):
                raise ValidationError(
                    f"Студент с номером зачетной книжки '{clean_card}' уже существует."
                ) from exc
            raise
        return student

    def edit_student(self, student_id: int, full_name: str, group_name: str, student_card: str) -> bool:
        clean_name = DataValidator.validate_full_name(full_name)
        clean_group = DataValidator.validate_group_name(group_name)
        clean_card = DataValidator.validate_student_card(student_card)
        student = Student(
            student_id=student_id,
            full_name=clean_name,
            group_name=clean_group,
            student_card=clean_card,
        )
        try:
            return self.db.update_student(student)
        except Exception as exc:
            if self.db.is_duplicate_error(exc):
                raise ValidationError("Номер зачетной книжки занят другим студентом.") from exc
            raise

    def remove_student(self, student_id: int) -> bool:
        return self.db.delete_student(student_id)

    def list_students(
        self, search_query: str = "", group_filter: str = "", sort_by: str = "name"
    ) -> List[Student]:
        students = self.db.get_all_students()
        if search_query.strip():
            q = search_query.strip().lower()
            students = [
                s for s in students if q in s.full_name.lower() or q in s.student_card.lower()
            ]
        if group_filter.strip():
            gf = group_filter.strip().upper()
            students = [s for s in students if s.group_name == gf]
        if sort_by == "group":
            students.sort(key=lambda s: (s.group_name, s.full_name))
        elif sort_by == "avg_desc":
            students.sort(
                key=lambda s: self.calculate_student_gpa(s.student_id or 0), reverse=True
            )
        else:
            students.sort(key=lambda s: s.full_name)
        return students

    def create_discipline(self, title: str, hours: int, teacher: str) -> Discipline:
        clean_title = DataValidator.validate_discipline_title(title)
        clean_hours = DataValidator.validate_hours(hours)
        clean_teacher = DataValidator.validate_full_name(teacher)
        discipline = Discipline(title=clean_title, hours=clean_hours, teacher=clean_teacher)
        try:
            discipline.discipline_id = self.db.add_discipline(discipline)
        except Exception as exc:
            if self.db.is_duplicate_error(exc):
                raise ValidationError(f"Дисциплина '{clean_title}' уже добавлена.") from exc
            raise
        return discipline

    def list_disciplines(self) -> List[Discipline]:
        return self.db.get_all_disciplines()

    def remove_discipline(self, discipline_id: int) -> bool:
        return self.db.delete_discipline(discipline_id)

    def assign_grade(
        self, student_id: int, discipline_id: int, score: int, exam_date: str
    ) -> Grade:
        clean_score = DataValidator.validate_score(score)
        clean_date = DataValidator.validate_date(exam_date)
        grade = Grade(
            student_id=student_id,
            discipline_id=discipline_id,
            score=clean_score,
            exam_date=clean_date,
        )
        try:
            grade.grade_id = self.db.add_grade(grade)
        except Exception as exc:
            if self.db.is_foreign_key_error(exc):
                raise ValidationError("Указанный студент или дисциплина не найдены в БД.") from exc
            raise
        return grade

    def update_grade(self, grade_id: int, score: int, exam_date: str) -> bool:
        clean_score = DataValidator.validate_score(score)
        clean_date = DataValidator.validate_date(exam_date)
        return self.db.update_grade_score(grade_id, clean_score, clean_date)

    def remove_grade(self, grade_id: int) -> bool:
        return self.db.delete_grade(grade_id)

    def list_grades(
        self,
        student_query: str = "",
        discipline_filter: str = "",
        score_filter: Optional[int] = None,
        sort_by: str = "date_desc",
    ) -> List[Grade]:
        grades = self.db.get_all_grades()
        if student_query.strip():
            q = student_query.strip().lower()
            grades = [g for g in grades if q in g.student_name.lower()]
        if discipline_filter.strip():
            df = discipline_filter.strip().lower()
            grades = [g for g in grades if df in g.discipline_title.lower()]
        if score_filter is not None:
            grades = [g for g in grades if g.score == score_filter]

        if sort_by == "score_desc":
            grades.sort(key=lambda g: g.score, reverse=True)
        elif sort_by == "score_asc":
            grades.sort(key=lambda g: g.score)
        elif sort_by == "student":
            grades.sort(key=lambda g: g.student_name)
        return grades

    def calculate_student_gpa(self, student_id: int) -> float:
        """Вычисляет средний балл (GPA) студента с округлением до 2 знаков."""
        scores = self.db.get_student_scores(student_id)
        if not scores:
            return 0.0
        return round(sum(scores) / len(scores), 2)

    def get_academic_status(self, student_id: int) -> str:
        """Определяет академический статус студента на основе его оценок."""
        scores = self.db.get_student_scores(student_id)
        if not scores:
            return "Нет оценок"
        if 2 in scores:
            return "Есть академическая задолженность"
        gpa = self.calculate_student_gpa(student_id)
        if gpa == 5.0:
            return "Отличник"
        if gpa >= 4.0:
            return "Хорошист"
        return "Удовлетворительно"

    def seed_demo_data(self) -> None:
        """Заполняет базу демонстрационными данными, если она пуста."""
        if self.db.get_all_students():
            return
        s1 = self.create_student("Склизков Никита Алексеевич", "ИСП-21", "240102")
        s2 = self.create_student("Бокарев Валерий Вячеславович", "ИСП-21", "240101")
        s3 = self.create_student("Селиверстова Дарья Сергеевна", "ИСП-22", "240205")

        d1 = self.create_discipline("Разработка программных модулей", 144, "Ткачев Павел Сергеевич")
        d2 = self.create_discipline("Базы данных и SQL", 108, "Бакланов Алексей Игоревич")
        d3 = self.create_discipline("Алгоритмы и структуры данных", 96, "Иванова Елена Викторовна")

        assert s1.student_id and s2.student_id and s3.student_id
        assert d1.discipline_id and d2.discipline_id and d3.discipline_id

        self.assign_grade(s1.student_id, d1.discipline_id, 5, "2026-12-10")
        self.assign_grade(s1.student_id, d2.discipline_id, 5, "2026-12-11")
        self.assign_grade(s1.student_id, d3.discipline_id, 4, "2026-12-12")
        self.assign_grade(s2.student_id, d1.discipline_id, 4, "2026-12-10")
        self.assign_grade(s3.student_id, d2.discipline_id, 5, "2026-12-11")
