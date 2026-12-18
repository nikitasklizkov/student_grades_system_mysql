"""Модуль валидации входных данных."""

import re
from datetime import datetime


class ValidationError(ValueError):
    """Пользовательское исключение при нарушении правил валидации."""


class DataValidator:
    """Класс с методами проверки корректности вводимых данных."""

    @staticmethod
    def validate_full_name(full_name: str) -> str:
        cleaned = " ".join(full_name.strip().split())
        if len(cleaned) < 5:
            raise ValidationError("Ф.И.О. должно содержать не менее 5 символов.")
        if not re.match(r"^[А-ЯЁа-яёA-Za-z\s\-]+$", cleaned):
            raise ValidationError("Ф.И.О. может содержать только буквы, пробелы и дефис.")
        return cleaned

    @staticmethod
    def validate_group_name(group_name: str) -> str:
        cleaned = group_name.strip().upper()
        if not cleaned or len(cleaned) > 20:
            raise ValidationError("Название группы должно содержать от 1 до 20 символов.")
        return cleaned

    @staticmethod
    def validate_student_card(card: str) -> str:
        cleaned = card.strip()
        if not re.match(r"^[A-Za-zА-Яа-я0-9\-]{3,15}$", cleaned):
            raise ValidationError("Номер зачетной книжки должен содержать 3–15 букв/цифр.")
        return cleaned

    @staticmethod
    def validate_discipline_title(title: str) -> str:
        cleaned = " ".join(title.strip().split())
        if len(cleaned) < 2:
            raise ValidationError("Название дисциплины должно содержать не менее 2 символов.")
        return cleaned

    @staticmethod
    def validate_hours(hours: int) -> int:
        if not isinstance(hours, int) or hours <= 0 or hours > 1000:
            raise ValidationError("Количество часов должно быть целым числом от 1 до 1000.")
        return hours

    @staticmethod
    def validate_score(score: int) -> int:
        if score not in (2, 3, 4, 5):
            raise ValidationError("Оценка должна быть целым числом от 2 до 5.")
        return score

    @staticmethod
    def validate_date(date_str: str) -> str:
        cleaned = date_str.strip()
        try:
            datetime.strptime(cleaned, "%Y-%m-%d")
        except ValueError as exc:
            raise ValidationError("Дата должна быть в формате ГГГГ-ММ-ДД.") from exc
        return cleaned
