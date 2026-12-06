from __future__ import annotations

import os
import re
from typing import Any

import psycopg2
from psycopg2.extras import RealDictCursor

from models import GradeQuery, ModuleResult


class ExamManager:
    def __init__(self):
        self.host = os.getenv("PGHOST", "localhost")
        self.port = int(os.getenv("PGPORT", "5432"))
        self.dbname = os.getenv("PGDATABASE", "acadex_portal_db")
        self.user = os.getenv("PGUSER", "postgres")
        self.password = os.getenv("PGPASSWORD", "")

    def _connect(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password,
            connect_timeout=5,
        )

    @staticmethod
    def _normalize_sid(student_id: str) -> str:
        sid = (student_id or "").strip().upper()
        if not re.match(r"^GRP[0-9]+$", sid):
            raise ValueError("Student ID must follow format GRP### (e.g., GRP001).")
        return sid

    def enter_portal(self, email: str, full_name: str, role: str) -> dict[str, str]:
        clean_email = (email or "").strip().lower()
        clean_name = " ".join((full_name or "").strip().split()) or clean_email.split("@", 1)[0]
        try:
            conn = self._connect()
            try:
                with conn.cursor() as cur:
                    self._log_audit(cur, clean_email, "DIRECT_ENTRY", f"Entered portal as {role} ({clean_name})")
                conn.commit()
            except Exception:
                conn.rollback()
            finally:
                conn.close()
        except Exception:
            pass
        return {"email": clean_email, "full_name": clean_name, "role": role}

    def _next_student_id(self, cur) -> str:
        cur.execute("SELECT student_id FROM students;")
        max_num = 0
        for (sid,) in cur.fetchall():
            m = re.match(r"^GRP0*([0-9]+)$", str(sid or "").strip().upper())
            if m:
                val = int(m.group(1))
                if val > max_num:
                    max_num = val
        return f"GRP{max_num + 1:03d}"

    def _get_or_create_department(self, cur, dept_name: str) -> int:
        clean = " ".join((dept_name or "").strip().split())
        if not clean:
            raise ValueError("Department name is required.")
        cur.execute(
            """
            INSERT INTO departments (department_name)
            VALUES (%s)
            ON CONFLICT (department_name) DO UPDATE SET department_name = EXCLUDED.department_name
            RETURNING department_id;
            """,
            (clean,),
        )
        return int(cur.fetchone()[0])

    def _get_or_create_program(self, cur, dept_id: int, prog_name: str) -> int:
        clean = " ".join((prog_name or "").strip().split())
        if not clean:
            raise ValueError("Program name is required.")
        cur.execute("SELECT program_id FROM programs WHERE program_name = %s;", (clean,))
        row = cur.fetchone()
        if row:
            cur.execute("UPDATE programs SET department_id = %s WHERE program_id = %s;", (dept_id, row[0]))
            return int(row[0])
        cur.execute(
            """
            INSERT INTO programs (department_id, program_name)
            VALUES (%s, %s)
            RETURNING program_id;
            """,
            (dept_id, clean),
        )
        return int(cur.fetchone()[0])

    def upsert_student(
        self,
        student_id: str | None,
        full_name: str,
        department: str,
        program: str,
        student_class: str,
        enrollment_year: int,
        actor_email: str = "system",
    ) -> str:
        clean_name = " ".join((full_name or "").strip().split())
        if len(clean_name) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        clean_class = " ".join((student_class or "").strip().split())
        yr = int(enrollment_year)
        if not (2000 <= yr <= 2099):
            raise ValueError("Enrollment year must be between 2000 and 2099.")

        conn = self._connect()
        try:
            with conn.cursor() as cur:
                dept_id = self._get_or_create_department(cur, department)
                prog_id = self._get_or_create_program(cur, dept_id, program)

                if student_id and student_id.strip():
                    sid = self._normalize_sid(student_id)
                    cur.execute(
                        """
                        INSERT INTO students (student_id, full_name, department_id, program_id, student_class, enrollment_year)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        ON CONFLICT (student_id) DO UPDATE SET
                            full_name = EXCLUDED.full_name,
                            department_id = EXCLUDED.department_id,
                            program_id = EXCLUDED.program_id,
                            student_class = EXCLUDED.student_class,
                            enrollment_year = EXCLUDED.enrollment_year,
                            updated_at = NOW();
                        """,
                        (sid, clean_name, dept_id, prog_id, clean_class, yr),
                    )
                    action = "STUDENT_UPDATED"
                else:
                    sid = self._next_student_id(cur)
                    cur.execute(
                        """
                        INSERT INTO students (student_id, full_name, department_id, program_id, student_class, enrollment_year)
                        VALUES (%s, %s, %s, %s, %s, %s);
                        """,
                        (sid, clean_name, dept_id, prog_id, clean_class, yr),
                    )
                    action = "STUDENT_CREATED"

                self._log_audit(
                    cur,
                    actor_email or "system",
                    action,
                    f"{sid} | {clean_name} | {department.strip()} | {program.strip()} | {yr}",
                )
            conn.commit()
            return sid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_all_students(self) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        s.student_id,
                        s.full_name,
                        COALESCE(d.department_name, '') AS department,
                        COALESCE(p.program_name, '') AS program,
                        s.student_class,
                        s.enrollment_year
                    FROM students s
                    LEFT JOIN departments d ON s.department_id = d.department_id
                    LEFT JOIN programs p ON s.program_id = p.program_id
                    ORDER BY s.student_id ASC;
                    """
                )
                return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_all_modules(self) -> list[str]:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT course_name FROM modules ORDER BY course_name ASC;")
                return [str(r[0]) for r in cur.fetchall()]
        finally:
            conn.close()

    def save_module_grades(
        self,
        student_id: str,
        entries: list[tuple[str, float]],
        term: str,
        actor_email: str = "system",
    ) -> int:
        sid = self._normalize_sid(student_id)
        clean_term = " ".join((term or "").strip().split()) or "Semester 1"
        if not clean_term:
            raise ValueError("Semester / term cannot be empty.")

        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM students WHERE student_id = %s;", (sid,))
                if not cur.fetchone():
                    raise ValueError(f"Student '{sid}' does not exist. Register the student first.")

                saved = 0
                for course_name, score in entries:
                    clean_course = " ".join((course_name or "").strip().split())
                    if not clean_course:
                        raise ValueError("Module name cannot be empty.")

                    numeric_score = round(float(score), 2)
                    if not (0.0 <= numeric_score <= 100.0):
                        raise ValueError(f"Score {numeric_score} out of range (0-100).")

                    letter_grade = ModuleResult.calculate_grade(numeric_score)

                    cur.execute(
                        """
                        INSERT INTO modules (course_name)
                        VALUES (%s)
                        ON CONFLICT (course_name) DO UPDATE SET course_name = EXCLUDED.course_name
                        RETURNING module_id;
                        """,
                        (clean_course,),
                    )
                    module_id = int(cur.fetchone()[0])

                    cur.execute(
                        """
                        INSERT INTO module_results (student_id, module_id, term, score, grade)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (student_id, module_id, term) DO UPDATE SET
                            score = EXCLUDED.score,
                            grade = EXCLUDED.grade,
                            updated_at = NOW();
                        """,
                        (sid, module_id, clean_term, numeric_score, letter_grade),
                    )
                    self._log_audit(
                        cur,
                        actor_email or "system",
                        "GRADE_SAVED",
                        f"{sid} | {clean_course} ({clean_term}) = {numeric_score:.2f} [{letter_grade}]",
                    )
                    saved += 1

            conn.commit()
            return saved
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_student_results(self, student_id: str) -> list[dict[str, Any]]:
        sid = self._normalize_sid(student_id)
        conn = self._connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        mr.student_id,
                        m.course_name,
                        mr.term,
                        mr.score,
                        mr.grade
                    FROM module_results mr
                    JOIN modules m ON mr.module_id = m.module_id
                    WHERE mr.student_id = %s
                    ORDER BY mr.term ASC, m.course_name ASC;
                    """,
                    (sid,),
                )
                return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_all_results(self) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        mr.student_id,
                        m.course_name,
                        mr.term,
                        mr.score,
                        mr.grade
                    FROM module_results mr
                    JOIN modules m ON mr.module_id = m.module_id
                    ORDER BY mr.result_id DESC;
                    """
                )
                return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def submit_grade_query(self, query_obj: GradeQuery, actor_email: str = "system") -> int:
        sid = self._normalize_sid(query_obj.student_id)
        course = " ".join((query_obj.course_name or "").strip().split())
        reason = (query_obj.reason or "").strip()
        if not course or not reason:
            raise ValueError("Module name and reason are required for a grade query.")

        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM students WHERE student_id = %s;", (sid,))
                if not cur.fetchone():
                    raise ValueError(f"Student '{sid}' does not exist.")

                cur.execute("SELECT module_id FROM modules WHERE lower(course_name) = lower(%s);", (course,))
                mrow = cur.fetchone()
                module_id = int(mrow[0]) if mrow else None

                cur.execute(
                    """
                    INSERT INTO grade_queries (student_id, module_id, reason, status)
                    VALUES (%s, %s, %s, %s)
                    RETURNING query_id;
                    """,
                    (sid, module_id, reason, query_obj.status or "Pending"),
                )
                qid = int(cur.fetchone()[0])
                self._log_audit(cur, actor_email or "system", "GRADE_QUERY", f"{sid} | {course} | {reason}")
            conn.commit()
            return qid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_all_queries(self) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        gq.query_id,
                        gq.student_id,
                        COALESCE(m.course_name, 'General') AS course_name,
                        gq.reason,
                        gq.status,
                        gq.created_at
                    FROM grade_queries gq
                    LEFT JOIN modules m ON gq.module_id = m.module_id
                    ORDER BY gq.query_id DESC;
                    """
                )
                return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def get_audit_logs(self, limit: int = 100) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT actor_email, action, details, created_at
                    FROM audit_logs
                    ORDER BY log_id DESC
                    LIMIT %s;
                    """,
                    (int(limit),),
                )
                return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def _log_audit(cur, actor_email: str, action: str, details: str) -> None:
        cur.execute(
            """
            INSERT INTO audit_logs (actor_email, action, details)
            VALUES (%s, %s, %s);
            """,
            (actor_email or "system", action, details),
        )