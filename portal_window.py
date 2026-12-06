from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from auth_service import is_valid_account_email, preview_email_status
from charts import (
    BarChartWidget,
    DonutChartWidget,
    ModulePassCirclesWidget,
    RegisteredStudentsBarWidget,
)
from manager import ExamManager
from models import (
    AcademicRegistry,
    GradeQuery,
    LecturerUser,
    ModuleResult,
)


class PortalWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Acadex — Digital Exam & Results Management System")
        self.resize(1220, 780)

        self.manager = ExamManager()
        self.registry = AcademicRegistry()
        self.current_user: LecturerUser | None = None
        self.current_role: str = "Lecturer"
        self.current_email: str = ""
        self.module_entry_rows: list[tuple[QLineEdit, QDoubleSpinBox]] = []

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self._build_auth_screen()
        self._build_hub_screen()
        self._build_dashboard_screen()
        self._build_students_screen()
        self._build_results_screen()
        self._build_queries_screen()
        self._build_gpa_planner_screen()
        self._build_audit_screen()

        self.stack.setCurrentWidget(self.auth_screen)

    def _build_auth_screen(self) -> None:
        self.auth_screen = QWidget()
        outer = QVBoxLayout(self.auth_screen)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("PanelCard")
        card.setFixedWidth(480)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(26, 26, 26, 26)
        layout.setSpacing(12)

        title = QLabel("Acadex Exam & Results Portal")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Enter your email and password to open the portal immediately.")
        subtitle.setObjectName("MutedText")
        subtitle.setWordWrap(True)

        self.auth_mode_combo = QComboBox()
        self.auth_mode_combo.addItems(["Login", "Sign Up"])
        self.auth_mode_combo.currentTextChanged.connect(self._toggle_signup_fields)

        self.auth_role_combo = QComboBox()
        self.auth_role_combo.addItems(["Lecturer", "Student"])

        self.signup_surname_input = QLineEdit()
        self.signup_surname_input.setPlaceholderText("Surname (e.g., Kromanson)")

        self.signup_firstname_input = QLineEdit()
        self.signup_firstname_input.setPlaceholderText("First Name (e.g., Joseph)")

        self.auth_email_input = QLineEdit()
        self.auth_email_input.setPlaceholderText("Email (e.g., lecturer@acadex.edu)")
        self.auth_email_input.textChanged.connect(self._on_email_text_changed)
        self.auth_email_input.returnPressed.connect(self._handle_auth)

        self.email_status_lbl = QLabel("Enter any email and password to enter immediately.")
        self.email_status_lbl.setObjectName("MutedText")
        self.email_status_lbl.setWordWrap(True)

        pw_row = QHBoxLayout()
        pw_row.setSpacing(6)
        self.auth_password_input = QLineEdit()
        self.auth_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.auth_password_input.setPlaceholderText("Password")
        self.auth_password_input.returnPressed.connect(self._handle_auth)

        self.toggle_pw_btn = QPushButton("👁")
        self.toggle_pw_btn.setObjectName("SecondaryBtn")
        self.toggle_pw_btn.setFixedWidth(44)
        self.toggle_pw_btn.setToolTip("Show / Hide Password")
        self.toggle_pw_btn.setCheckable(True)
        self.toggle_pw_btn.toggled.connect(self._toggle_password_visibility)

        pw_row.addWidget(self.auth_password_input, 1)
        pw_row.addWidget(self.toggle_pw_btn)

        self.auth_submit_btn = QPushButton("Open Portal")
        self.auth_submit_btn.clicked.connect(self._handle_auth)

        form = QFormLayout()
        form.setSpacing(9)
        form.addRow("Action:", self.auth_mode_combo)
        form.addRow("Role:", self.auth_role_combo)

        self.lbl_surname = QLabel("Surname:")
        self.lbl_firstname = QLabel("First Name:")
        form.addRow(self.lbl_surname, self.signup_surname_input)
        form.addRow(self.lbl_firstname, self.signup_firstname_input)
        form.addRow("Email:", self.auth_email_input)
        form.addRow("", self.email_status_lbl)
        form.addRow("Password:", pw_row)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addLayout(form)
        layout.addWidget(self.auth_submit_btn)

        outer.addWidget(card)
        self._toggle_signup_fields("Login")
        self.stack.addWidget(self.auth_screen)

    def _toggle_password_visibility(self, checked: bool) -> None:
        if checked:
            self.auth_password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_pw_btn.setText("🙈")
        else:
            self.auth_password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_pw_btn.setText("👁")

    def _on_email_text_changed(self, text: str) -> None:
        state, message = preview_email_status(text)
        color_map = {
            "idle": "#9ca3af",
            "valid": "#34d399",
            "warning": "#fbbf24",
            "invalid": "#fb7185",
        }
        self.email_status_lbl.setStyleSheet(f"color: {color_map.get(state, '#9ca3af')}; font-size: 9.5pt;")
        self.email_status_lbl.setText(message)

    def _toggle_signup_fields(self, mode: str) -> None:
        is_signup = mode == "Sign Up"
        self.lbl_surname.setVisible(is_signup)
        self.signup_surname_input.setVisible(is_signup)
        self.lbl_firstname.setVisible(is_signup)
        self.signup_firstname_input.setVisible(is_signup)

    def _handle_auth(self) -> None:
        role = self.auth_role_combo.currentText()
        email = self.auth_email_input.text().strip().lower()
        password = self.auth_password_input.text()

        valid_acc, acc_msg = is_valid_account_email(email)
        if not valid_acc:
            QMessageBox.warning(self, "Email Required", acc_msg)
            return
        if not password:
            QMessageBox.warning(self, "Password Required", "Enter a password to continue.")
            return

        surname = self.signup_surname_input.text().strip()
        firstname = self.signup_firstname_input.text().strip()
        full_name = f"{surname} {firstname}".strip() or email.split("@", 1)[0]

        user_info = self.manager.enter_portal(email=email, full_name=full_name, role=role)
        self.current_role = role
        self.current_email = user_info["email"]
        self.current_user = LecturerUser(full_name=user_info["full_name"], email=user_info["email"], role=role)
        self._sync_hub_permissions()
        self.refresh_all_data()
        self.stack.setCurrentWidget(self.hub_screen)

    def _build_hub_screen(self) -> None:
        self.hub_screen = QWidget()
        layout = QVBoxLayout(self.hub_screen)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        top = QHBoxLayout()
        self.hub_welcome_lbl = QLabel("Acadex Command Hub")
        self.hub_welcome_lbl.setObjectName("PageTitle")
        logout_btn = QPushButton("Logout")
        logout_btn.setObjectName("SecondaryBtn")
        logout_btn.clicked.connect(self._logout)
        top.addWidget(self.hub_welcome_lbl)
        top.addStretch()
        top.addWidget(logout_btn)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.hub_kpi_students = self._make_kpi_card("Registered Students", "0", "#38bdf8")
        self.hub_kpi_modules = self._make_kpi_card("Modules Offered", "0", "#a78bfa")
        self.hub_kpi_avg = self._make_kpi_card("Average Score", "0.0%", "#34d399")
        self.hub_kpi_pass = self._make_kpi_card("Overall Pass Rate", "0%", "#fbbf24")
        for c in (self.hub_kpi_students, self.hub_kpi_modules, self.hub_kpi_avg, self.hub_kpi_pass):
            kpi_row.addWidget(c)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)

        c1 = QFrame()
        c1.setObjectName("ChartCard")
        v1 = QVBoxLayout(c1)
        self.hub_module_circles = ModulePassCirclesWidget()
        v1.addWidget(self.hub_module_circles)

        c2 = QFrame()
        c2.setObjectName("ChartCard")
        v2 = QVBoxLayout(c2)
        self.hub_reg_bars = RegisteredStudentsBarWidget()
        v2.addWidget(self.hub_reg_bars)

        charts_row.addWidget(c1, 3)
        charts_row.addWidget(c2, 2)

        nav_card = QFrame()
        nav_card.setObjectName("PanelCard")
        nav_layout = QVBoxLayout(nav_card)
        nav_layout.setContentsMargins(16, 14, 16, 14)
        nav_lbl = QLabel("Portal Modules")
        nav_lbl.setObjectName("SectionTitle")
        nav_layout.addWidget(nav_lbl)

        grid = QGridLayout()
        grid.setSpacing(12)

        self.btn_dash = QPushButton("Lecturer Analytics Dashboard")
        self.btn_dash.setObjectName("NavCardTeal")
        self.btn_dash.setMinimumHeight(54)
        self.btn_dash.clicked.connect(lambda: self.stack.setCurrentWidget(self.dash_screen))

        self.btn_students = QPushButton("Students & Registration")
        self.btn_students.setObjectName("NavCardEmerald")
        self.btn_students.setMinimumHeight(54)
        self.btn_students.clicked.connect(lambda: self.stack.setCurrentWidget(self.students_screen))

        self.btn_results = QPushButton("Results & Transcripts")
        self.btn_results.setObjectName("NavCardBlue")
        self.btn_results.setMinimumHeight(54)
        self.btn_results.clicked.connect(lambda: self.stack.setCurrentWidget(self.results_screen))

        self.btn_queries = QPushButton("Grade Queries")
        self.btn_queries.setObjectName("NavCardAmber")
        self.btn_queries.setMinimumHeight(54)
        self.btn_queries.clicked.connect(lambda: self.stack.setCurrentWidget(self.queries_screen))

        self.btn_gpa = QPushButton("GPA Planner")
        self.btn_gpa.setObjectName("NavCardViolet")
        self.btn_gpa.setMinimumHeight(54)
        self.btn_gpa.clicked.connect(lambda: self.stack.setCurrentWidget(self.gpa_screen))

        self.btn_audit = QPushButton("Audit Trail")
        self.btn_audit.setObjectName("NavCardRose")
        self.btn_audit.setMinimumHeight(54)
        self.btn_audit.clicked.connect(lambda: self.stack.setCurrentWidget(self.audit_screen))

        grid.addWidget(self.btn_dash, 0, 0)
        grid.addWidget(self.btn_students, 0, 1)
        grid.addWidget(self.btn_results, 0, 2)
        grid.addWidget(self.btn_queries, 1, 0)
        grid.addWidget(self.btn_gpa, 1, 1)
        grid.addWidget(self.btn_audit, 1, 2)

        nav_layout.addLayout(grid)

        layout.addLayout(top)
        layout.addLayout(kpi_row)
        layout.addLayout(charts_row, 1)
        layout.addWidget(nav_card)
        self.stack.addWidget(self.hub_screen)

    def _sync_hub_permissions(self) -> None:
        name = self.current_user.full_name if self.current_user else self.current_email
        self.hub_welcome_lbl.setText(f"Acadex Hub — {name} ({self.current_role})")
        is_lecturer = self.current_role == "Lecturer"
        self.btn_dash.setVisible(is_lecturer)
        self.btn_audit.setVisible(is_lecturer)
        self.grade_entry_box.setVisible(is_lecturer)

    def _logout(self) -> None:
        self.current_user = None
        self.current_email = ""
        self.auth_password_input.clear()
        self.toggle_pw_btn.setChecked(False)
        self.stack.setCurrentWidget(self.auth_screen)

    def _build_dashboard_screen(self) -> None:
        self.dash_screen = QWidget()
        layout = QVBoxLayout(self.dash_screen)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        hdr = QHBoxLayout()
        t = QLabel("Lecturer Analytics Dashboard — Modules, Pass Rates & Students")
        t.setObjectName("PageTitle")
        refresh_btn = QPushButton("Refresh Data")
        refresh_btn.clicked.connect(self.refresh_all_data)
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(refresh_btn)
        hdr.addWidget(back_btn)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.kpi_students = self._make_kpi_card("Registered Students", "0", "#38bdf8")
        self.kpi_modules = self._make_kpi_card("Modules Offered", "0", "#a78bfa")
        self.kpi_avg = self._make_kpi_card("Average Score", "0.0%", "#34d399")
        self.kpi_resits = self._make_kpi_card("Resits / Weak", "0", "#fb7185")
        for c in (self.kpi_students, self.kpi_modules, self.kpi_avg, self.kpi_resits):
            kpi_row.addWidget(c)

        top_charts = QHBoxLayout()
        top_charts.setSpacing(12)

        card_mod = QFrame()
        card_mod.setObjectName("ChartCard")
        lm = QVBoxLayout(card_mod)
        self.dash_module_circles = ModulePassCirclesWidget()
        lm.addWidget(self.dash_module_circles)

        card_donut = QFrame()
        card_donut.setObjectName("ChartCard")
        ld = QVBoxLayout(card_donut)
        self.donut_chart = DonutChartWidget()
        ld.addWidget(self.donut_chart)

        top_charts.addWidget(card_mod, 2)
        top_charts.addWidget(card_donut, 1)

        bot_charts = QHBoxLayout()
        bot_charts.setSpacing(12)

        card_reg = QFrame()
        card_reg.setObjectName("ChartCard")
        lr = QVBoxLayout(card_reg)
        self.dash_reg_bars = RegisteredStudentsBarWidget()
        lr.addWidget(self.dash_reg_bars)

        card_grades = QFrame()
        card_grades.setObjectName("ChartCard")
        lg = QVBoxLayout(card_grades)
        self.bar_chart = BarChartWidget()
        lg.addWidget(self.bar_chart)

        bot_charts.addWidget(card_reg, 1)
        bot_charts.addWidget(card_grades, 1)

        layout.addLayout(hdr)
        layout.addLayout(kpi_row)
        layout.addLayout(top_charts, 1)
        layout.addLayout(bot_charts, 1)
        self.stack.addWidget(self.dash_screen)

    def _make_kpi_card(self, label_text: str, initial_val: str, accent_hex: str = "#34d399") -> QFrame:
        card = QFrame()
        card.setObjectName("KpiCard")
        v = QVBoxLayout(card)
        lbl = QLabel(label_text)
        lbl.setObjectName("MutedText")
        val = QLabel(initial_val)
        val.setStyleSheet(f"font-size: 18pt; font-weight: bold; color: {accent_hex};")
        v.addWidget(lbl)
        v.addWidget(val)
        card._val_label = val  # type: ignore[attr-defined]
        return card

    def _build_students_screen(self) -> None:
        self.students_screen = QWidget()
        layout = QVBoxLayout(self.students_screen)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        hdr = QHBoxLayout()
        t = QLabel("Student Registration & Records")
        t.setObjectName("PageTitle")
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(back_btn)

        form_card = QFrame()
        form_card.setObjectName("PanelCard")
        form = QFormLayout(form_card)

        self.stu_id_input = QLineEdit()
        self.stu_id_input.setPlaceholderText("Auto-generated (e.g., GRP001) or enter existing GRP### to update")

        self.stu_surname_input = QLineEdit()
        self.stu_surname_input.setPlaceholderText("Surname")

        self.stu_firstname_input = QLineEdit()
        self.stu_firstname_input.setPlaceholderText("First Name")

        self.stu_dept_input = QLineEdit()
        self.stu_dept_input.setPlaceholderText("Department (e.g., ICT)")

        self.stu_prog_input = QLineEdit()
        self.stu_prog_input.setPlaceholderText("Program (e.g., BSc IT)")

        self.stu_class_input = QLineEdit()
        self.stu_class_input.setPlaceholderText("Class (e.g., Year 2 Group A)")

        self.stu_year_input = QSpinBox()
        self.stu_year_input.setRange(2000, 2099)
        self.stu_year_input.setValue(2026)

        form.addRow("Student ID:", self.stu_id_input)
        form.addRow("Surname:", self.stu_surname_input)
        form.addRow("First Name:", self.stu_firstname_input)
        form.addRow("Department:", self.stu_dept_input)
        form.addRow("Program:", self.stu_prog_input)
        form.addRow("Class:", self.stu_class_input)
        form.addRow("Enrollment Year:", self.stu_year_input)

        btn_row = QHBoxLayout()
        save_stu_btn = QPushButton("Save / Update Student")
        save_stu_btn.clicked.connect(self._handle_save_student)
        clear_stu_btn = QPushButton("Clear Fields")
        clear_stu_btn.setObjectName("SecondaryBtn")
        clear_stu_btn.clicked.connect(self._clear_student_form)
        btn_row.addWidget(save_stu_btn)
        btn_row.addWidget(clear_stu_btn)
        btn_row.addStretch()

        self.students_table = QTableWidget(0, 6)
        self.students_table.setHorizontalHeaderLabels(["Student ID", "Full Name", "Department", "Program", "Class", "Year"])
        self.students_table.cellClicked.connect(self._on_student_row_clicked)

        layout.addLayout(hdr)
        layout.addWidget(form_card)
        layout.addLayout(btn_row)
        layout.addWidget(self.students_table)
        self.stack.addWidget(self.students_screen)

    def _clear_student_form(self) -> None:
        self.stu_id_input.clear()
        self.stu_surname_input.clear()
        self.stu_firstname_input.clear()
        self.stu_dept_input.clear()
        self.stu_prog_input.clear()
        self.stu_class_input.clear()
        self.stu_year_input.setValue(2026)

    def _on_student_row_clicked(self, row: int, _col: int) -> None:
        sid = self.students_table.item(row, 0).text() if self.students_table.item(row, 0) else ""
        full_name = self.students_table.item(row, 1).text() if self.students_table.item(row, 1) else ""
        dept = self.students_table.item(row, 2).text() if self.students_table.item(row, 2) else ""
        prog = self.students_table.item(row, 3).text() if self.students_table.item(row, 3) else ""
        cls = self.students_table.item(row, 4).text() if self.students_table.item(row, 4) else ""
        yr = self.students_table.item(row, 5).text() if self.students_table.item(row, 5) else "2026"

        parts = full_name.strip().split(maxsplit=1)
        self.stu_id_input.setText(sid)
        self.stu_surname_input.setText(parts[0] if len(parts) >= 1 else "")
        self.stu_firstname_input.setText(parts[1] if len(parts) >= 2 else "")
        self.stu_dept_input.setText(dept)
        self.stu_prog_input.setText(prog)
        self.stu_class_input.setText(cls)
        self.stu_year_input.setValue(int(yr) if yr.isdigit() else 2026)

    def _handle_save_student(self) -> None:
        surname = self.stu_surname_input.text().strip()
        firstname = self.stu_firstname_input.text().strip()
        dept = self.stu_dept_input.text().strip()
        prog = self.stu_prog_input.text().strip()
        cls = self.stu_class_input.text().strip()
        yr = int(self.stu_year_input.value())
        given_id = self.stu_id_input.text().strip().upper()

        if not surname or not firstname:
            QMessageBox.warning(self, "Validation Error", "Both Surname and First Name are required.")
            return
        if not dept or not prog:
            QMessageBox.warning(self, "Validation Error", "Department and Program are required.")
            return

        full_name = f"{surname} {firstname}".strip()
        try:
            saved_id = self.manager.upsert_student(
                student_id=given_id or None,
                full_name=full_name,
                department=dept,
                program=prog,
                student_class=cls,
                enrollment_year=yr,
                actor_email=self.current_email,
            )
            QMessageBox.information(self, "Saved", f"Student record saved under ID: {saved_id}")
            self.refresh_all_data()
        except Exception as exc:
            QMessageBox.critical(self, "Database Error", f"Failed to save student:\n{exc}")

    def _build_results_screen(self) -> None:
        self.results_screen = QWidget()
        layout = QVBoxLayout(self.results_screen)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        hdr = QHBoxLayout()
        t = QLabel("Module Results & Transcripts")
        t.setObjectName("PageTitle")
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(back_btn)

        # Student ID & Semester bar (shared for Lookup, Export, and Multi-Module Entry)
        top_bar = QFrame()
        top_bar.setObjectName("PanelCard")
        tb_layout = QHBoxLayout(top_bar)
        tb_layout.setContentsMargins(14, 10, 14, 10)

        self.res_student_id = QLineEdit()
        self.res_student_id.setPlaceholderText("Student ID (e.g., GRP001)")
        self.res_student_id.setMaximumWidth(210)

        self.res_term = QComboBox()
        self.res_term.setEditable(True)
        self.res_term.addItems([f"Semester {i}" for i in range(1, 11)] + ["Full Year"])
        self.res_term.setMinimumWidth(150)

        lookup_btn = QPushButton("Lookup Transcript")
        lookup_btn.setObjectName("SecondaryBtn")
        lookup_btn.clicked.connect(self._handle_lookup_transcript)

        export_btn = QPushButton("Export Transcript (.txt)")
        export_btn.setObjectName("SecondaryBtn")
        export_btn.clicked.connect(self._handle_export_slip)

        tb_layout.addWidget(QLabel("Student ID:"))
        tb_layout.addWidget(self.res_student_id)
        tb_layout.addWidget(QLabel("Semester:"))
        tb_layout.addWidget(self.res_term)
        tb_layout.addWidget(lookup_btn)
        tb_layout.addWidget(export_btn)
        tb_layout.addStretch()

        # Multi-module grade input panel (7 default rows + Add More Modules button)
        self.grade_entry_box = QFrame()
        self.grade_entry_box.setObjectName("PanelCard")
        ge_layout = QVBoxLayout(self.grade_entry_box)
        ge_layout.setContentsMargins(14, 12, 14, 12)
        ge_layout.setSpacing(8)

        ge_hdr = QHBoxLayout()
        ge_title = QLabel("Batch Module Grade Entry (7 Modules Default — Add More Anytime)")
        ge_title.setObjectName("SectionTitle")

        add_mod_btn = QPushButton("+ Add More Modules")
        add_mod_btn.setObjectName("SecondaryBtn")
        add_mod_btn.clicked.connect(lambda: self._add_module_entry_row())

        clear_mod_btn = QPushButton("Clear Rows")
        clear_mod_btn.setObjectName("SecondaryBtn")
        clear_mod_btn.clicked.connect(self._clear_module_entry_rows)

        save_all_grades_btn = QPushButton("Save All Entered Grades")
        save_all_grades_btn.clicked.connect(self._handle_save_grade)

        ge_hdr.addWidget(ge_title)
        ge_hdr.addStretch()
        ge_hdr.addWidget(add_mod_btn)
        ge_hdr.addWidget(clear_mod_btn)
        ge_hdr.addWidget(save_all_grades_btn)

        mod_scroll = QScrollArea()
        mod_scroll.setWidgetResizable(True)
        mod_scroll.setMinimumHeight(185)
        mod_scroll.setMaximumHeight(240)
        mod_container = QWidget()
        self.modules_form_layout = QGridLayout(mod_container)
        self.modules_form_layout.setSpacing(8)
        mod_scroll.setWidget(mod_container)

        self.module_entry_rows.clear()
        for _ in range(7):
            self._add_module_entry_row()

        ge_layout.addLayout(ge_hdr)
        ge_layout.addWidget(mod_scroll)

        # Transcript output table
        transcript_card = QFrame()
        transcript_card.setObjectName("PanelCard")
        tr_layout = QVBoxLayout(transcript_card)
        tr_layout.setContentsMargins(14, 12, 14, 12)

        self.gpa_summary_lbl = QLabel("Cumulative GPA: N/A")
        self.gpa_summary_lbl.setObjectName("SectionTitle")
        self.results_table = QTableWidget(0, 5)
        self.results_table.setHorizontalHeaderLabels(["Student ID", "Module", "Semester", "Score", "Grade"])

        tr_layout.addWidget(self.gpa_summary_lbl)
        tr_layout.addWidget(self.results_table)

        layout.addLayout(hdr)
        layout.addWidget(top_bar)
        layout.addWidget(self.grade_entry_box)
        layout.addWidget(transcript_card, 1)
        self.stack.addWidget(self.results_screen)

    def _add_module_entry_row(self) -> None:
        idx = len(self.module_entry_rows)
        col_pair = idx % 2
        grid_row = idx // 2

        course_edit = QLineEdit()
        course_edit.setPlaceholderText(f"Module {idx + 1} Name (e.g., Database Systems)")

        score_spin = QDoubleSpinBox()
        score_spin.setRange(0.0, 100.0)
        score_spin.setDecimals(2)
        score_spin.setValue(0.0)
        score_spin.setPrefix("Score: ")
        score_spin.setMinimumWidth(115)

        cell_box = QHBoxLayout()
        cell_box.setSpacing(6)
        num_lbl = QLabel(f"#{idx + 1}")
        num_lbl.setObjectName("MutedText")
        num_lbl.setFixedWidth(24)
        cell_box.addWidget(num_lbl)
        cell_box.addWidget(course_edit, 1)
        cell_box.addWidget(score_spin)

        wrapper = QWidget()
        wrapper.setLayout(cell_box)
        self.modules_form_layout.addWidget(wrapper, grid_row, col_pair)
        self.module_entry_rows.append((course_edit, score_spin))

    def _clear_module_entry_rows(self) -> None:
        for course_edit, score_spin in self.module_entry_rows:
            course_edit.clear()
            score_spin.setValue(0.0)

    def _build_queries_screen(self) -> None:
        self.queries_screen = QWidget()
        layout = QVBoxLayout(self.queries_screen)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        hdr = QHBoxLayout()
        t = QLabel("Grade Queries & Review Requests")
        t.setObjectName("PageTitle")
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(back_btn)

        query_card = QFrame()
        query_card.setObjectName("PanelCard")
        q_form = QFormLayout(query_card)
        self.query_sid_input = QLineEdit()
        self.query_sid_input.setPlaceholderText("Student ID (e.g., GRP001)")
        self.query_course_input = QLineEdit()
        self.query_course_input.setPlaceholderText("Module to review")
        self.query_reason_input = QTextEdit()
        self.query_reason_input.setMaximumHeight(90)
        self.query_reason_input.setPlaceholderText("Reason for grade review...")
        submit_query_btn = QPushButton("Submit Grade Query")
        submit_query_btn.clicked.connect(self._handle_submit_query)

        q_form.addRow("Student ID:", self.query_sid_input)
        q_form.addRow("Module:", self.query_course_input)
        q_form.addRow("Reason:", self.query_reason_input)
        q_form.addRow("", submit_query_btn)

        self.queries_table = QTableWidget(0, 5)
        self.queries_table.setHorizontalHeaderLabels(["Query ID", "Student ID", "Module", "Reason", "Status"])

        layout.addLayout(hdr)
        layout.addWidget(query_card)
        layout.addWidget(self.queries_table)
        self.stack.addWidget(self.queries_screen)

    def _build_gpa_planner_screen(self) -> None:
        self.gpa_screen = QWidget()
        layout = QVBoxLayout(self.gpa_screen)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        hdr = QHBoxLayout()
        t = QLabel("Target GPA Planner")
        t.setObjectName("PageTitle")
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(back_btn)

        planner_card = QFrame()
        planner_card.setObjectName("PanelCard")
        p_form = QFormLayout(planner_card)
        self.gpa_sid_input = QLineEdit()
        self.gpa_sid_input.setPlaceholderText("Optional Student ID (e.g., GRP001) to include existing grades")
        self.target_gpa_spin = QDoubleSpinBox()
        self.target_gpa_spin.setRange(0.0, 4.0)
        self.target_gpa_spin.setSingleStep(0.1)
        self.target_gpa_spin.setValue(3.5)
        self.rem_modules_spin = QSpinBox()
        self.rem_modules_spin.setRange(1, 20)
        self.rem_modules_spin.setValue(2)
        calc_gpa_btn = QPushButton("Calculate Target")
        calc_gpa_btn.clicked.connect(self._handle_gpa_plan)
        self.gpa_plan_lbl = QLabel("Required points per remaining module: —")
        self.gpa_plan_lbl.setObjectName("SectionTitle")

        p_form.addRow("Student ID:", self.gpa_sid_input)
        p_form.addRow("Target GPA:", self.target_gpa_spin)
        p_form.addRow("Remaining Modules:", self.rem_modules_spin)
        p_form.addRow("", calc_gpa_btn)
        p_form.addRow("Plan:", self.gpa_plan_lbl)

        layout.addLayout(hdr)
        layout.addWidget(planner_card)
        layout.addStretch()
        self.stack.addWidget(self.gpa_screen)

    def _handle_save_grade(self) -> None:
        sid = self.res_student_id.text().strip().upper()
        term = self.res_term.currentText().strip() or "Semester 1"

        if not sid:
            QMessageBox.warning(self, "Missing Student ID", "Enter the Student ID (e.g., GRP001) first.")
            return

        entries: list[tuple[str, float]] = []
        for course_edit, score_spin in self.module_entry_rows:
            cname = " ".join(course_edit.text().strip().split())
            if cname:
                res_obj = ModuleResult(
                    student_id=sid,
                    student_name="",
                    course_name=cname,
                    term=term,
                    score=float(score_spin.value()),
                )
                entries.append((res_obj.course_name, res_obj.score))

        if not entries:
            QMessageBox.warning(self, "No Modules Entered", "Enter at least one Module Name and Score to save.")
            return

        try:
            saved = self.manager.save_module_grades(
                student_id=sid,
                entries=entries,
                term=term,
                actor_email=self.current_email,
            )
            QMessageBox.information(
                self,
                "Grades Saved",
                f"Saved {saved} module grade(s) for {sid} ({term}).",
            )
            self._clear_module_entry_rows()
            self.refresh_all_data()
            self._populate_results_table(sid)
        except Exception as exc:
            QMessageBox.critical(self, "Error Saving Grades", f"Could not save grades to database:\n{exc}")

    def _handle_lookup_transcript(self) -> None:
        sid = self.res_student_id.text().strip().upper()
        if not sid:
            QMessageBox.warning(self, "Student ID Required", "Enter a Student ID to look up results.")
            return
        try:
            self._populate_results_table(sid)
        except Exception as exc:
            QMessageBox.critical(self, "Lookup Error", str(exc))

    def _populate_results_table(self, student_id: str) -> None:
        rows = self.manager.get_student_results(student_id)
        self.results_table.setRowCount(0)
        points_list: list[float] = []
        for r in rows:
            idx = self.results_table.rowCount()
            self.results_table.insertRow(idx)
            self.results_table.setItem(idx, 0, QTableWidgetItem(r["student_id"]))
            self.results_table.setItem(idx, 1, QTableWidgetItem(r["course_name"]))
            self.results_table.setItem(idx, 2, QTableWidgetItem(r["term"]))
            self.results_table.setItem(idx, 3, QTableWidgetItem(f"{float(r['score']):.2f}"))
            self.results_table.setItem(idx, 4, QTableWidgetItem(r["grade"]))
            points_list.append(ModuleResult.grade_to_points(r["grade"]))

        if points_list:
            gpa = sum(points_list) / len(points_list)
            self.gpa_summary_lbl.setText(f"Student {student_id} — Cumulative GPA: {gpa:.2f} / 4.00 ({len(points_list)} module(s))")
        else:
            self.gpa_summary_lbl.setText(f"Student {student_id} — No recorded module grades found.")

    def _handle_export_slip(self) -> None:
        sid = self.res_student_id.text().strip().upper()
        if not sid:
            QMessageBox.warning(self, "Student ID Required", "Enter a Student ID first.")
            return
        rows = self.manager.get_student_results(sid)
        if not rows:
            QMessageBox.information(self, "No Results", "No module results available to export.")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Export Transcript", f"{sid}_transcript.txt", "Text Files (*.txt)")
        if not path:
            return

        lines = [f"ACADEX OFFICIAL TRANSCRIPT — {sid}", "=" * 48]
        pts = []
        for r in rows:
            lines.append(f"{r['course_name']} ({r['term']}): {float(r['score']):.2f} [{r['grade']}]")
            pts.append(ModuleResult.grade_to_points(r["grade"]))
        gpa = sum(pts) / len(pts) if pts else 0.0
        lines.extend(["=" * 48, f"Cumulative GPA: {gpa:.2f} / 4.00"])

        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        QMessageBox.information(self, "Exported", f"Transcript saved to:\n{path}")

    def _handle_submit_query(self) -> None:
        sid = (self.query_sid_input.text() or self.res_student_id.text()).strip().upper()
        course = self.query_course_input.text().strip()
        reason = self.query_reason_input.toPlainText().strip()
        if not sid or not course or not reason:
            QMessageBox.warning(self, "Incomplete Query", "Provide Student ID, Module, and Reason.")
            return
        try:
            q_obj = GradeQuery(student_id=sid, course_name=course, reason=reason)
            self.manager.submit_grade_query(q_obj, actor_email=self.current_email)
            self.query_course_input.clear()
            self.query_reason_input.clear()
            self.refresh_all_data()
            QMessageBox.information(self, "Query Submitted", "Your grade review query has been recorded.")
        except Exception as exc:
            QMessageBox.critical(self, "Query Error", str(exc))

    def _handle_gpa_plan(self) -> None:
        sid = (self.gpa_sid_input.text() or self.res_student_id.text()).strip().upper()
        target = float(self.target_gpa_spin.value())
        rem = int(self.rem_modules_spin.value())
        existing = [ModuleResult.grade_to_points(r["grade"]) for r in self.manager.get_student_results(sid)] if sid else []
        total_modules = len(existing) + rem
        avg_needed = ((target * total_modules) - sum(existing)) / rem

        if avg_needed > 4.0:
            self.gpa_plan_lbl.setText(f"Needs {avg_needed:.2f} GPA/module (above 4.00 scale)")
        elif avg_needed <= 0.0:
            self.gpa_plan_lbl.setText("Target GPA already achieved")
        else:
            self.gpa_plan_lbl.setText(f"Average {avg_needed:.2f} grade points across {rem} module(s)")

    def _build_audit_screen(self) -> None:
        self.audit_screen = QWidget()
        layout = QVBoxLayout(self.audit_screen)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        hdr = QHBoxLayout()
        t = QLabel("System Audit Trail")
        t.setObjectName("PageTitle")
        back_btn = QPushButton("Back to Hub")
        back_btn.setObjectName("SecondaryBtn")
        back_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.hub_screen))
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(back_btn)

        self.audit_table = QTableWidget(0, 4)
        self.audit_table.setHorizontalHeaderLabels(["Timestamp", "Actor", "Action", "Details"])

        layout.addLayout(hdr)
        layout.addWidget(self.audit_table)
        self.stack.addWidget(self.audit_screen)

    def refresh_all_data(self) -> None:
        try:
            students = self.manager.get_all_students()
            self.students_table.setRowCount(0)
            dept_counts: dict[str, int] = {}

            for s in students:
                idx = self.students_table.rowCount()
                self.students_table.insertRow(idx)
                self.students_table.setItem(idx, 0, QTableWidgetItem(s["student_id"]))
                self.students_table.setItem(idx, 1, QTableWidgetItem(s["full_name"]))
                self.students_table.setItem(idx, 2, QTableWidgetItem(s["department"]))
                self.students_table.setItem(idx, 3, QTableWidgetItem(s["program"]))
                self.students_table.setItem(idx, 4, QTableWidgetItem(s["student_class"]))
                self.students_table.setItem(idx, 5, QTableWidgetItem(str(s["enrollment_year"])))
                dept_key = str(s["department"] or s["enrollment_year"])
                dept_counts[dept_key] = dept_counts.get(dept_key, 0) + 1

            all_results = self.manager.get_all_results()
            grade_counts = {"A+": 0, "A": 0, "B+": 0, "B": 0, "C+": 0, "C": 0, "D": 0, "F": 0}
            mod_totals: dict[str, list[int]] = {}
            passed = 0
            resits = 0
            scores: list[float] = []

            for r in all_results:
                sc = float(r["score"])
                gr = r["grade"]
                cname = str(r.get("course_name", "Module"))
                scores.append(sc)
                if gr in grade_counts:
                    grade_counts[gr] += 1
                mod_totals.setdefault(cname, [0, 0])
                mod_totals[cname][1] += 1
                if sc >= 50.0:
                    passed += 1
                    mod_totals[cname][0] += 1
                else:
                    resits += 1

            try:
                for mname in self.manager.get_all_modules():
                    mod_totals.setdefault(mname, [0, 0])
            except Exception:
                pass

            module_stats: list[tuple[str, float, int]] = []
            for mname, (p_cnt, t_cnt) in mod_totals.items():
                rate = (p_cnt / t_cnt * 100.0) if t_cnt > 0 else 0.0
                module_stats.append((mname, rate, t_cnt))

            avg_score = (sum(scores) / len(scores)) if scores else 0.0
            overall_pass_pct = (passed / len(all_results) * 100.0) if all_results else 0.0

            self.hub_kpi_students._val_label.setText(str(len(students)))  # type: ignore[attr-defined]
            self.hub_kpi_modules._val_label.setText(str(len(module_stats)))  # type: ignore[attr-defined]
            self.hub_kpi_avg._val_label.setText(f"{avg_score:.1f}%")  # type: ignore[attr-defined]
            self.hub_kpi_pass._val_label.setText(f"{overall_pass_pct:.0f}%")  # type: ignore[attr-defined]

            self.kpi_students._val_label.setText(str(len(students)))  # type: ignore[attr-defined]
            self.kpi_modules._val_label.setText(str(len(module_stats)))  # type: ignore[attr-defined]
            self.kpi_avg._val_label.setText(f"{avg_score:.1f}%")  # type: ignore[attr-defined]
            self.kpi_resits._val_label.setText(str(resits))  # type: ignore[attr-defined]

            reg_bar_items = sorted(dept_counts.items(), key=lambda x: x[1], reverse=True)
            self.hub_module_circles.set_data(module_stats)
            self.hub_reg_bars.set_data(reg_bar_items)

            self.dash_module_circles.set_data(module_stats)
            self.donut_chart.set_data(passed=passed, resits=resits)
            self.dash_reg_bars.set_data(reg_bar_items)
            self.bar_chart.set_data(grade_counts)

            queries = self.manager.get_all_queries()
            self.queries_table.setRowCount(0)
            for q in queries:
                idx = self.queries_table.rowCount()
                self.queries_table.insertRow(idx)
                self.queries_table.setItem(idx, 0, QTableWidgetItem(str(q.get("query_id", ""))))
                self.queries_table.setItem(idx, 1, QTableWidgetItem(str(q.get("student_id", ""))))
                self.queries_table.setItem(idx, 2, QTableWidgetItem(str(q.get("course_name", ""))))
                self.queries_table.setItem(idx, 3, QTableWidgetItem(str(q.get("reason", ""))))
                self.queries_table.setItem(idx, 4, QTableWidgetItem(str(q.get("status", ""))))

            logs = self.manager.get_audit_logs()
            self.audit_table.setRowCount(0)
            for row in logs:
                idx = self.audit_table.rowCount()
                self.audit_table.insertRow(idx)
                self.audit_table.setItem(idx, 0, QTableWidgetItem(str(row.get("created_at", ""))))
                self.audit_table.setItem(idx, 1, QTableWidgetItem(str(row.get("actor_email", ""))))
                self.audit_table.setItem(idx, 2, QTableWidgetItem(str(row.get("action", ""))))
                self.audit_table.setItem(idx, 3, QTableWidgetItem(str(row.get("details", ""))))
        except Exception as exc:
            QMessageBox.warning(self, "Database Notice", f"Connected to UI, but PostgreSQL returned:\n{exc}")