"""Графический пользовательский интерфейс на базе Tkinter."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from app.services import AcademicService
from app.validators import ValidationError


class StudentGradesApp:
    """Главное окно графического интерфейса системы учета успеваемости (MySQL)."""

    def __init__(self, root: tk.Tk, service: AcademicService) -> None:
        self.root = root
        self.service = service
        self.root.title("Система учета успеваемости студентов (MySQL) — ЧУПО «ВШП»")
        self.root.geometry("980x640")
        self.root.minsize(860, 560)

        self._setup_styles()
        self._build_ui()
        self.refresh_all()

    def _setup_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=[14, 6], font=("Segoe UI", 10, "bold"))
        style.configure("Header.TLabel", font=("Segoe UI", 13, "bold"), foreground="#1B365D")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _build_ui(self) -> None:
        header = ttk.Frame(self.root, padding=10)
        header.pack(fill=tk.X)
        ttk.Label(
            header,
            text="Система учета успеваемости студентов (Вариант №2 · MySQL)",
            style="Header.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Обновить данные", command=self.refresh_all).pack(side=tk.RIGHT)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.tab_students = ttk.Frame(self.notebook, padding=10)
        self.tab_disciplines = ttk.Frame(self.notebook, padding=10)
        self.tab_grades = ttk.Frame(self.notebook, padding=10)
        self.tab_stats = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_students, text="Студенты и средний балл")
        self.notebook.add(self.tab_disciplines, text="Дисциплины")
        self.notebook.add(self.tab_grades, text="Журнал оценок")
        self.notebook.add(self.tab_stats, text="Сводная статистика")

        self._build_students_tab()
        self._build_disciplines_tab()
        self._build_grades_tab()
        self._build_stats_tab()

    def _build_students_tab(self) -> None:
        form = ttk.LabelFrame(self.tab_students, text="Карточка студента", padding=8)
        form.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form, text="Ф.И.О.:").grid(row=0, column=0, padx=5, pady=4, sticky=tk.W)
        self.ent_st_name = ttk.Entry(form, width=32)
        self.ent_st_name.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(form, text="Группа:").grid(row=0, column=2, padx=5, pady=4, sticky=tk.W)
        self.ent_st_group = ttk.Entry(form, width=14)
        self.ent_st_group.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(form, text="№ зачетки:").grid(row=0, column=4, padx=5, pady=4, sticky=tk.W)
        self.ent_st_card = ttk.Entry(form, width=14)
        self.ent_st_card.grid(row=0, column=5, padx=5, pady=4)

        btns = ttk.Frame(form)
        btns.grid(row=0, column=6, padx=8)
        ttk.Button(btns, text="Добавить", command=self.add_student).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Обновить", command=self.update_student).pack(side=tk.LEFT, padx=3)
        ttk.Button(btns, text="Удалить", command=self.delete_student).pack(side=tk.LEFT, padx=3)

        filter_bar = ttk.Frame(self.tab_students)
        filter_bar.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(filter_bar, text="Поиск (Ф.И.О. / зачетка):").pack(side=tk.LEFT)
        self.ent_st_search = ttk.Entry(filter_bar, width=25)
        self.ent_st_search.pack(side=tk.LEFT, padx=5)
        self.ent_st_search.bind("<KeyRelease>", lambda _e: self.refresh_students())

        ttk.Label(filter_bar, text="Сортировка:").pack(side=tk.LEFT, padx=(10, 4))
        self.cmb_st_sort = ttk.Combobox(
            filter_bar,
            values=["По Ф.И.О.", "По группе", "По среднему баллу"],
            state="readonly",
            width=20,
        )
        self.cmb_st_sort.current(0)
        self.cmb_st_sort.pack(side=tk.LEFT)
        self.cmb_st_sort.bind("<<ComboboxSelected>>", lambda _e: self.refresh_students())

        cols = ("id", "full_name", "group", "card", "gpa", "status")
        self.tree_students = ttk.Treeview(self.tab_students, columns=cols, show="headings", height=15)
        headers = {
            "id": "ID",
            "full_name": "Ф.И.О. студента",
            "group": "Группа",
            "card": "№ зачетной книжки",
            "gpa": "Средний балл",
            "status": "Статус успеваемости",
        }
        widths = {"id": 50, "full_name": 280, "group": 100, "card": 140, "gpa": 110, "status": 220}
        for c in cols:
            self.tree_students.heading(c, text=headers[c])
            self.tree_students.column(
                c, width=widths[c], anchor=tk.CENTER if c in ("id", "group", "card", "gpa") else tk.W
            )
        self.tree_students.pack(fill=tk.BOTH, expand=True)
        self.tree_students.bind("<<TreeviewSelect>>", self._on_student_select)

    def _on_student_select(self, _event: tk.Event) -> None:
        sel = self.tree_students.selection()
        if not sel:
            return
        vals = self.tree_students.item(sel[0], "values")
        self.ent_st_name.delete(0, tk.END)
        self.ent_st_name.insert(0, vals[1])
        self.ent_st_group.delete(0, tk.END)
        self.ent_st_group.insert(0, vals[2])
        self.ent_st_card.delete(0, tk.END)
        self.ent_st_card.insert(0, vals[3])

    def add_student(self) -> None:
        try:
            self.service.create_student(
                self.ent_st_name.get(), self.ent_st_group.get(), self.ent_st_card.get()
            )
            self.refresh_all()
            messagebox.showinfo("Успех", "Студент успешно добавлен.")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def update_student(self) -> None:
        sel = self.tree_students.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите студента в таблице.")
            return
        st_id = int(self.tree_students.item(sel[0], "values")[0])
        try:
            self.service.edit_student(
                st_id, self.ent_st_name.get(), self.ent_st_group.get(), self.ent_st_card.get()
            )
            self.refresh_all()
            messagebox.showinfo("Успех", "Данные студента обновлены.")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def delete_student(self) -> None:
        sel = self.tree_students.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите студента для удаления.")
            return
        st_id = int(self.tree_students.item(sel[0], "values")[0])
        if messagebox.askyesno("Подтверждение", "Удалить студента и все его оценки?"):
            self.service.remove_student(st_id)
            self.refresh_all()

    def _build_disciplines_tab(self) -> None:
        form = ttk.LabelFrame(self.tab_disciplines, text="Новая дисциплина", padding=8)
        form.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form, text="Название:").grid(row=0, column=0, padx=5)
        self.ent_disc_title = ttk.Entry(form, width=30)
        self.ent_disc_title.grid(row=0, column=1, padx=5)

        ttk.Label(form, text="Часы:").grid(row=0, column=2, padx=5)
        self.ent_disc_hours = ttk.Entry(form, width=8)
        self.ent_disc_hours.grid(row=0, column=3, padx=5)

        ttk.Label(form, text="Преподаватель:").grid(row=0, column=4, padx=5)
        self.ent_disc_teacher = ttk.Entry(form, width=26)
        self.ent_disc_teacher.grid(row=0, column=5, padx=5)

        ttk.Button(form, text="Добавить", command=self.add_discipline).grid(row=0, column=6, padx=6)
        ttk.Button(form, text="Удалить", command=self.delete_discipline).grid(row=0, column=7, padx=4)

        cols = ("id", "title", "hours", "teacher")
        self.tree_disc = ttk.Treeview(self.tab_disciplines, columns=cols, show="headings", height=16)
        for c, h, w in [
            ("id", "ID", 60),
            ("title", "Название дисциплины", 360),
            ("hours", "Объем (часов)", 130),
            ("teacher", "Преподаватель", 280),
        ]:
            self.tree_disc.heading(c, text=h)
            self.tree_disc.column(c, width=w, anchor=tk.CENTER if c in ("id", "hours") else tk.W)
        self.tree_disc.pack(fill=tk.BOTH, expand=True)

    def add_discipline(self) -> None:
        try:
            hours = int(self.ent_disc_hours.get())
            self.service.create_discipline(
                self.ent_disc_title.get(), hours, self.ent_disc_teacher.get()
            )
            self.refresh_all()
            messagebox.showinfo("Успех", "Дисциплина добавлена.")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Поле 'Часы' должно содержать целое число.")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def delete_discipline(self) -> None:
        sel = self.tree_disc.selection()
        if not sel:
            return
        d_id = int(self.tree_disc.item(sel[0], "values")[0])
        if messagebox.askyesno("Подтверждение", "Удалить выбранную дисциплину?"):
            self.service.remove_discipline(d_id)
            self.refresh_all()

    def _build_grades_tab(self) -> None:
        form = ttk.LabelFrame(self.tab_grades, text="Выставление / редактирование оценки", padding=8)
        form.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form, text="Студент:").grid(row=0, column=0, padx=4)
        self.cmb_gr_student = ttk.Combobox(form, state="readonly", width=28)
        self.cmb_gr_student.grid(row=0, column=1, padx=4)

        ttk.Label(form, text="Дисциплина:").grid(row=0, column=2, padx=4)
        self.cmb_gr_disc = ttk.Combobox(form, state="readonly", width=26)
        self.cmb_gr_disc.grid(row=0, column=3, padx=4)

        ttk.Label(form, text="Оценка:").grid(row=0, column=4, padx=4)
        self.cmb_gr_score = ttk.Combobox(form, values=["5", "4", "3", "2"], state="readonly", width=5)
        self.cmb_gr_score.current(0)
        self.cmb_gr_score.grid(row=0, column=5, padx=4)

        ttk.Label(form, text="Дата:").grid(row=0, column=6, padx=4)
        self.ent_gr_date = ttk.Entry(form, width=12)
        self.ent_gr_date.insert(0, date.today().isoformat())
        self.ent_gr_date.grid(row=0, column=7, padx=4)

        ttk.Button(form, text="Выставить", command=self.add_grade).grid(row=1, column=0, columnspan=2, pady=6)
        ttk.Button(form, text="Изменить выбранную", command=self.edit_grade).grid(row=1, column=2, columnspan=2, pady=6)
        ttk.Button(form, text="Удалить оценку", command=self.delete_grade).grid(row=1, column=4, columnspan=2, pady=6)

        fbar = ttk.Frame(self.tab_grades)
        fbar.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(fbar, text="Фильтр по студенту:").pack(side=tk.LEFT)
        self.ent_gr_filter = ttk.Entry(fbar, width=22)
        self.ent_gr_filter.pack(side=tk.LEFT, padx=5)
        self.ent_gr_filter.bind("<KeyRelease>", lambda _e: self.refresh_grades())

        ttk.Label(fbar, text="Оценка:").pack(side=tk.LEFT, padx=(10, 4))
        self.cmb_gr_fscore = ttk.Combobox(fbar, values=["Все", "5", "4", "3", "2"], state="readonly", width=8)
        self.cmb_gr_fscore.current(0)
        self.cmb_gr_fscore.pack(side=tk.LEFT)
        self.cmb_gr_fscore.bind("<<ComboboxSelected>>", lambda _e: self.refresh_grades())

        cols = ("id", "student", "group", "discipline", "score", "verbal", "date")
        self.tree_grades = ttk.Treeview(self.tab_grades, columns=cols, show="headings", height=14)
        for c, h, w in [
            ("id", "ID", 45),
            ("student", "Студент", 230),
            ("group", "Группа", 90),
            ("discipline", "Дисциплина", 240),
            ("score", "Балл", 65),
            ("verbal", "Расшифровка", 140),
            ("date", "Дата сдачи", 110),
        ]:
            self.tree_grades.heading(c, text=h)
            self.tree_grades.column(c, width=w, anchor=tk.CENTER if c in ("id", "group", "score", "date") else tk.W)
        self.tree_grades.pack(fill=tk.BOTH, expand=True)

    def add_grade(self) -> None:
        st_str = self.cmb_gr_student.get()
        d_str = self.cmb_gr_disc.get()
        if not st_str or not d_str:
            messagebox.showwarning("Внимание", "Выберите студента и дисциплину.")
            return
        st_id = int(st_str.split(":")[0])
        d_id = int(d_str.split(":")[0])
        try:
            self.service.assign_grade(
                st_id, d_id, int(self.cmb_gr_score.get()), self.ent_gr_date.get()
            )
            self.refresh_all()
        except ValidationError as exc:
            messagebox.showerror("Ошибка", str(exc))

    def edit_grade(self) -> None:
        sel = self.tree_grades.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите оценку в журнале.")
            return
        g_id = int(self.tree_grades.item(sel[0], "values")[0])
        try:
            self.service.update_grade(g_id, int(self.cmb_gr_score.get()), self.ent_gr_date.get())
            self.refresh_all()
        except ValidationError as exc:
            messagebox.showerror("Ошибка", str(exc))

    def delete_grade(self) -> None:
        sel = self.tree_grades.selection()
        if not sel:
            return
        g_id = int(self.tree_grades.item(sel[0], "values")[0])
        self.service.remove_grade(g_id)
        self.refresh_all()

    def _build_stats_tab(self) -> None:
        ttk.Label(
            self.tab_stats,
            text="Средний балл и количество оценок по учебным группам",
            style="Header.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))
        cols = ("group", "count", "avg")
        self.tree_stats = ttk.Treeview(self.tab_stats, columns=cols, show="headings", height=12)
        for c, h, w in [
            ("group", "Учебная группа", 220),
            ("count", "Всего выставлено оценок", 220),
            ("avg", "Средний балл по группе", 220),
        ]:
            self.tree_stats.heading(c, text=h)
            self.tree_stats.column(c, width=w, anchor=tk.CENTER)
        self.tree_stats.pack(fill=tk.BOTH, expand=True)

    def refresh_students(self) -> None:
        sort_map = {"По Ф.И.О.": "name", "По группе": "group", "По среднему баллу": "avg_desc"}
        sort_key = sort_map.get(self.cmb_st_sort.get(), "name")
        students = self.service.list_students(search_query=self.ent_st_search.get(), sort_by=sort_key)
        for item in self.tree_students.get_children():
            self.tree_students.delete(item)
        for st in students:
            gpa = self.service.calculate_student_gpa(st.student_id or 0)
            status = self.service.get_academic_status(st.student_id or 0)
            self.tree_students.insert(
                "", tk.END, values=(st.student_id, st.full_name, st.group_name, st.student_card, f"{gpa:.2f}", status)
            )
        self.cmb_gr_student["values"] = [f"{s.student_id}: {s.full_name} ({s.group_name})" for s in students]

    def refresh_disciplines(self) -> None:
        discs = self.service.list_disciplines()
        for item in self.tree_disc.get_children():
            self.tree_disc.delete(item)
        for d in discs:
            self.tree_disc.insert("", tk.END, values=(d.discipline_id, d.title, d.hours, d.teacher))
        self.cmb_gr_disc["values"] = [f"{d.discipline_id}: {d.title}" for d in discs]

    def refresh_grades(self) -> None:
        f_score_raw = self.cmb_gr_fscore.get()
        f_score = None if f_score_raw == "Все" else int(f_score_raw)
        grades = self.service.list_grades(
            student_query=self.ent_gr_filter.get(), score_filter=f_score
        )
        for item in self.tree_grades.get_children():
            self.tree_grades.delete(item)
        for g in grades:
            self.tree_grades.insert(
                "",
                tk.END,
                values=(
                    g.grade_id,
                    g.student_name,
                    g.group_name,
                    g.discipline_title,
                    g.score,
                    g.get_verbal_grade(),
                    g.exam_date,
                ),
            )

    def refresh_stats(self) -> None:
        for item in self.tree_stats.get_children():
            self.tree_stats.delete(item)
        for grp, cnt, avg in self.service.db.get_group_statistics():
            self.tree_stats.insert("", tk.END, values=(grp, cnt, f"{avg:.2f}"))

    def refresh_all(self) -> None:
        self.refresh_students()
        self.refresh_disciplines()
        self.refresh_grades()
        self.refresh_stats()
