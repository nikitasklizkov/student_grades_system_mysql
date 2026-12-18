"""Модульные тесты для проверки валидации данных."""

import unittest
from app.validators import DataValidator, ValidationError


class TestDataValidator(unittest.TestCase):
    """Тесты класса DataValidator."""

    def test_validate_full_name_success(self) -> None:
        result = DataValidator.validate_full_name("  Склизков   Никита  Алексеевич ")
        self.assertEqual(result, "Склизков Никита Алексеевич")

    def test_validate_full_name_invalid(self) -> None:
        with self.assertRaises(ValidationError):
            DataValidator.validate_full_name("Аб12")

    def test_validate_score_bounds(self) -> None:
        self.assertEqual(DataValidator.validate_score(5), 5)
        with self.assertRaises(ValidationError):
            DataValidator.validate_score(6)
        with self.assertRaises(ValidationError):
            DataValidator.validate_score(1)

    def test_validate_date_format(self) -> None:
        self.assertEqual(DataValidator.validate_date("2026-12-12"), "2026-12-12")
        with self.assertRaises(ValidationError):
            DataValidator.validate_date("12.12.2026")


if __name__ == "__main__":
    unittest.main()
