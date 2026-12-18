"""Конфигурация подключения к базе данных MySQL."""

import os
from dataclasses import dataclass


@dataclass
class MySQLConfig:
    """Параметры подключения к серверу MySQL."""

    host: str = os.getenv("MYSQL_HOST", "localhost")
    port: int = int(os.getenv("MYSQL_PORT", "3306"))
    user: str = os.getenv("MYSQL_USER", "root")
    password: str = os.getenv("MYSQL_PASSWORD", "123")
    database: str = os.getenv("MYSQL_DATABASE", "student_grades_db")
    charset: str = "utf8mb4"
