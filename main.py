"""Точка входа в приложение «Система учета успеваемости студентов» (MySQL)."""

import tkinter as tk
from tkinter import messagebox
from app.config import MySQLConfig
from app.database import DatabaseManager, MySQLDatabaseError
from app.services import AcademicService
from app.interface import StudentGradesApp


def main() -> None:
    """Инициализирует подключение к MySQL, сервисный слой и запускает GUI."""
    config = MySQLConfig()
    try:
        db_manager = DatabaseManager(config)
        service = AcademicService(db_manager)
        service.seed_demo_data()
    except MySQLDatabaseError as exc:
        root_err = tk.Tk()
        root_err.withdraw()
        messagebox.showerror("Ошибка подключения к MySQL", str(exc))
        return

    root = tk.Tk()
    StudentGradesApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
