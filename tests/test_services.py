"""Модульные тесты бизнес-логики с мок-объектом БД MySQL."""

import unittest
from unittest.mock import MagicMock
from app.database import DatabaseManager
from app.services import AcademicService
from app.validators import ValidationError


class TestAcademicServiceMySQL(unittest.TestCase):
    """Тесты сервисного слоя поверх MySQL DatabaseManager."""

    def setUp(self) -> None:
        self.mock_db = MagicMock(spec=DatabaseManager)
        self.mock_db.is_duplicate_error.side_effect = lambda e: "1062" in str(e)
        self.mock_db.is_foreign_key_error.side_effect = lambda e: "1452" in str(e)
        self.service = AcademicService(self.mock_db)

    def test_create_student_success(self) -> None:
        self.mock_db.add_student.return_value = 1
        st = self.service.create_student("Склизков Никита Алексеевич", "исп-21", "240102")
        self.assertEqual(st.student_id, 1)
        self.assertEqual(st.group_name, "ИСП-21")

    def test_duplicate_student_card_raises(self) -> None:
        self.mock_db.add_student.side_effect = RuntimeError("1062 Duplicate entry")
        with self.assertRaises(ValidationError):
            self.service.create_student("Иванов Иван Иванович", "ИСП-21", "1001")

    def test_gpa_and_status(self) -> None:
        self.mock_db.get_student_scores.return_value = [5, 5, 4]
        self.assertAlmostEqual(self.service.calculate_student_gpa(1), 4.67)
        self.assertEqual(self.service.get_academic_status(1), "Хорошист")

    def test_debt_status_on_grade_two(self) -> None:
        self.mock_db.get_student_scores.return_value = [5, 2]
        self.assertEqual(
            self.service.get_academic_status(2),
            "Есть академическая задолженность",
        )

    def test_excellent_status(self) -> None:
        self.mock_db.get_student_scores.return_value = [5, 5]
        self.assertEqual(self.service.calculate_student_gpa(3), 5.0)
        self.assertEqual(self.service.get_academic_status(3), "Отличник")

    def test_assign_grade_foreign_key_error(self) -> None:
        self.mock_db.add_grade.side_effect = RuntimeError("1452 foreign key constraint fails")
        with self.assertRaises(ValidationError):
            self.service.assign_grade(999, 1, 5, "2026-12-12")


if __name__ == "__main__":
    unittest.main()
