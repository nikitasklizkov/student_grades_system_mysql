# Система учета успеваемости студентов на MySQL (УП.01 — Вариант №2)

## Описание проекта
Настольное приложение на языке Python с графическим интерфейсом (`Tkinter`) и реляционной СУБД **MySQL** (`InnoDB`), предназначенное для учета студентов, дисциплин, оценок и расчета среднего балла (GPA).

## Подготовка базы данных MySQL
1. Убедитесь, что запущен сервер MySQL (`mysql-server` / XAMPP / OpenServer / Docker).
2. При необходимости выполните скрипт `sql/schema.sql` или запустите `python main.py` — приложение автоматически создаст БД `student_grades_db` и таблицы `students`, `disciplines`, `grades`.
3. Настройте переменные окружения (при необходимости):
```bash
# Windows (PowerShell):
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_password"
$env:MYSQL_DATABASE="student_grades_db"
```

## Установка и запуск
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Запуск автоматизированных тестов
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

## Автор
- **Студент:** Склизков Никита Алексеевич
- **Специальность:** 09.02.07 «Информационные системы и программирование»
- **Учебное заведение:** ЧУПО «Высшая школа предпринимательства» (УП.01, Вариант №2)
