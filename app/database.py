"""Модуль доступа к базе данных MySQL."""

from typing import Any, List, Tuple
from app.config import MySQLConfig
from app.models import Student, Discipline, Grade


class MySQLDatabaseError(Exception):
    """Исключение при ошибках работы с базой данных MySQL."""


class DatabaseManager:
    """Класс для управления подключением и CRUD-операциями в MySQL (InnoDB)."""

    def __init__(self, config: MySQLConfig) -> None:
        self.config = config
        self._driver = self._detect_driver()
        self._ensure_database_and_tables()

    @staticmethod
    def _detect_driver() -> str:
        try:
            import mysql.connector  # noqa: F401
            return "mysql.connector"
        except ImportError:
            pass
        try:
            import pymysql  # noqa: F401
            return "pymysql"
        except ImportError as exc:
            raise MySQLDatabaseError(
                "Не установлен драйвер MySQL. Установите: pip install mysql-connector-python или pymysql"
            ) from exc

    def _get_connection(self, include_database: bool = True) -> Any:
        db_name = self.config.database if include_database else None
        if self._driver == "mysql.connector":
            import mysql.connector
            kwargs = {
                "host": self.config.host,
                "port": self.config.port,
                "user": self.config.user,
                "password": self.config.password,
                "charset": self.config.charset,
                "autocommit": False,
            }
            if db_name:
                kwargs["database"] = db_name
            return mysql.connector.connect(**kwargs)

        import pymysql
        kwargs = {
            "host": self.config.host,
            "port": self.config.port,
            "user": self.config.user,
            "password": self.config.password,
            "charset": self.config.charset,
            "autocommit": False,
        }
        if db_name:
            kwargs["database"] = db_name
        return pymysql.connect(**kwargs)

    def _ensure_database_and_tables(self) -> None:
        """Создает БД (при необходимости) и связанные таблицы InnoDB."""
        conn_init = self._get_connection(include_database=False)
        try:
            cur_init = conn_init.cursor()
            cur_init.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.config.database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            conn_init.commit()
            cur_init.close()
        finally:
            conn_init.close()

        conn = self._get_connection(include_database=True)
        try:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    full_name VARCHAR(150) NOT NULL,
                    group_name VARCHAR(20) NOT NULL,
                    student_card VARCHAR(20) NOT NULL UNIQUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS disciplines (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(150) NOT NULL UNIQUE,
                    hours INT NOT NULL CHECK (hours > 0),
                    teacher VARCHAR(150) NOT NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS grades (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id INT NOT NULL,
                    discipline_id INT NOT NULL,
                    score INT NOT NULL CHECK (score BETWEEN 2 AND 5),
                    exam_date DATE NOT NULL,
                    CONSTRAINT fk_grades_student
                        FOREIGN KEY (student_id) REFERENCES students(id)
                        ON DELETE CASCADE ON UPDATE CASCADE,
                    CONSTRAINT fk_grades_discipline
                        FOREIGN KEY (discipline_id) REFERENCES disciplines(id)
                        ON DELETE CASCADE ON UPDATE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
            )
            conn.commit()
            cur.close()
        finally:
            conn.close()

    @staticmethod
    def is_duplicate_error(exc: Exception) -> bool:
        msg = str(exc).lower()
        code = getattr(exc, "errno", None)
        return code == 1062 or "duplicate entry" in msg

    @staticmethod
    def is_foreign_key_error(exc: Exception) -> bool:
        msg = str(exc).lower()
        code = getattr(exc, "errno", None)
        return code in (1451, 1452) or "foreign key constraint fails" in msg

    # --- CRUD для студентов ---
    def add_student(self, student: Student) -> int:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO students (full_name, group_name, student_card) VALUES (%s, %s, %s)",
                (student.full_name, student.group_name, student.student_card),
            )
            last_id = int(cur.lastrowid)
            conn.commit()
            cur.close()
            return last_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_all_students(self) -> List[Student]:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT id, full_name, group_name, student_card FROM students ORDER BY full_name"
            )
            rows = cur.fetchall()
            cur.close()
            return [
                Student(
                    student_id=int(row[0]),
                    full_name=str(row[1]),
                    group_name=str(row[2]),
                    student_card=str(row[3]),
                )
                for row in rows
            ]
        finally:
            conn.close()

    def update_student(self, student: Student) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                UPDATE students
                SET full_name = %s, group_name = %s, student_card = %s
                WHERE id = %s
                """,
                (student.full_name, student.group_name, student.student_card, student.student_id),
            )
            updated = cur.rowcount > 0
            conn.commit()
            cur.close()
            return updated
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def delete_student(self, student_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM students WHERE id = %s", (student_id,))
            deleted = cur.rowcount > 0
            conn.commit()
            cur.close()
            return deleted
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # --- CRUD для дисциплин ---
    def add_discipline(self, discipline: Discipline) -> int:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO disciplines (title, hours, teacher) VALUES (%s, %s, %s)",
                (discipline.title, discipline.hours, discipline.teacher),
            )
            last_id = int(cur.lastrowid)
            conn.commit()
            cur.close()
            return last_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_all_disciplines(self) -> List[Discipline]:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT id, title, hours, teacher FROM disciplines ORDER BY title"
            )
            rows = cur.fetchall()
            cur.close()
            return [
                Discipline(
                    discipline_id=int(row[0]),
                    title=str(row[1]),
                    hours=int(row[2]),
                    teacher=str(row[3]),
                )
                for row in rows
            ]
        finally:
            conn.close()

    def delete_discipline(self, discipline_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM disciplines WHERE id = %s", (discipline_id,))
            deleted = cur.rowcount > 0
            conn.commit()
            cur.close()
            return deleted
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # --- CRUD для оценок ---
    def add_grade(self, grade: Grade) -> int:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO grades (student_id, discipline_id, score, exam_date)
                VALUES (%s, %s, %s, %s)
                """,
                (grade.student_id, grade.discipline_id, grade.score, grade.exam_date),
            )
            last_id = int(cur.lastrowid)
            conn.commit()
            cur.close()
            return last_id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_all_grades(self) -> List[Grade]:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT g.id, g.student_id, g.discipline_id, g.score,
                       DATE_FORMAT(g.exam_date, '%Y-%m-%d') AS exam_date,
                       s.full_name AS student_name, s.group_name,
                       d.title AS discipline_title
                FROM grades g
                JOIN students s ON g.student_id = s.id
                JOIN disciplines d ON g.discipline_id = d.id
                ORDER BY g.exam_date DESC, s.full_name ASC
                """
            )
            rows = cur.fetchall()
            cur.close()
            return [
                Grade(
                    grade_id=int(row[0]),
                    student_id=int(row[1]),
                    discipline_id=int(row[2]),
                    score=int(row[3]),
                    exam_date=str(row[4]),
                    student_name=str(row[5]),
                    group_name=str(row[6]),
                    discipline_title=str(row[7]),
                )
                for row in rows
            ]
        finally:
            conn.close()

    def update_grade_score(self, grade_id: int, new_score: int, new_date: str) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE grades SET score = %s, exam_date = %s WHERE id = %s",
                (new_score, new_date, grade_id),
            )
            updated = cur.rowcount > 0
            conn.commit()
            cur.close()
            return updated
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def delete_grade(self, grade_id: int) -> bool:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM grades WHERE id = %s", (grade_id,))
            deleted = cur.rowcount > 0
            conn.commit()
            cur.close()
            return deleted
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_student_scores(self, student_id: int) -> List[int]:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT score FROM grades WHERE student_id = %s", (student_id,))
            rows = cur.fetchall()
            cur.close()
            return [int(row[0]) for row in rows]
        finally:
            conn.close()

    def get_group_statistics(self) -> List[Tuple[str, int, float]]:
        conn = self._get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT s.group_name, COUNT(g.id) AS total_grades,
                       COALESCE(ROUND(AVG(g.score), 2), 0.0) AS avg_score
                FROM students s
                LEFT JOIN grades g ON s.id = g.student_id
                GROUP BY s.group_name
                ORDER BY avg_score DESC
                """
            )
            rows = cur.fetchall()
            cur.close()
            return [(str(row[0]), int(row[1]), float(row[2])) for row in rows]
        finally:
            conn.close()
