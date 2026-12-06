
CREATE DATABASE acadex_portal_db;

BEGIN;

CREATE TABLE IF NOT EXISTS departments (
    department_id   SERIAL PRIMARY KEY,
    department_name TEXT NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_department_name_not_empty CHECK (length(btrim(department_name)) > 0)
);

CREATE TABLE IF NOT EXISTS programs (
    program_id      SERIAL PRIMARY KEY,
    department_id   INTEGER NOT NULL REFERENCES departments(department_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    program_name    TEXT NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_program_name_not_empty CHECK (length(btrim(program_name)) > 0)
);

CREATE TABLE IF NOT EXISTS users (
    email           TEXT PRIMARY KEY,
    full_name       TEXT NOT NULL,
    role            TEXT NOT NULL,
    password_hash   TEXT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_user_email_format CHECK (email ~* '^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$'),
    CONSTRAINT chk_user_name_not_empty CHECK (length(btrim(full_name)) > 0),
    CONSTRAINT chk_user_role CHECK (role IN ('Student', 'Lecturer')),
    CONSTRAINT chk_password_hash_not_empty CHECK (length(btrim(password_hash)) > 0)
);

CREATE TABLE IF NOT EXISTS students (
    student_id      TEXT PRIMARY KEY,
    full_name       TEXT NOT NULL,
    department_id   INTEGER REFERENCES departments(department_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    program_id      INTEGER REFERENCES programs(program_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    student_class   TEXT NOT NULL DEFAULT '',
    enrollment_year INTEGER NOT NULL DEFAULT 2026,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_student_id_format CHECK (student_id ~ '^GRP[0-9]+$'),
    CONSTRAINT chk_student_name_not_empty CHECK (length(btrim(full_name)) > 0),
    CONSTRAINT chk_enrollment_year_range CHECK (enrollment_year BETWEEN 2000 AND 2099)
);

CREATE TABLE IF NOT EXISTS modules (
    module_id       SERIAL PRIMARY KEY,
    program_id      INTEGER REFERENCES programs(program_id) ON DELETE SET NULL ON UPDATE CASCADE,
    course_name     TEXT NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_course_name_not_empty CHECK (length(btrim(course_name)) > 0)
);

CREATE TABLE IF NOT EXISTS module_results (
    result_id       SERIAL PRIMARY KEY,
    student_id      TEXT NOT NULL REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    module_id       INTEGER NOT NULL REFERENCES modules(module_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    term            TEXT NOT NULL DEFAULT 'Semester 1',
    score           NUMERIC(5, 2) NOT NULL,
    grade           TEXT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_score_range CHECK (score >= 0.00 AND score <= 100.00),
    CONSTRAINT chk_term_valid CHECK (term IN ('Semester 1', 'Semester 2', 'Full Year')),
    CONSTRAINT chk_grade_valid CHECK (grade IN ('A+', 'A', 'B+', 'B', 'C+', 'C', 'D', 'F')),
    CONSTRAINT uq_student_module_term UNIQUE (student_id, module_id, term)
);

CREATE TABLE IF NOT EXISTS grade_queries (
    query_id        SERIAL PRIMARY KEY,
    student_id      TEXT NOT NULL REFERENCES students(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    module_id       INTEGER REFERENCES modules(module_id) ON DELETE SET NULL ON UPDATE CASCADE,
    reason          TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'Pending',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_query_reason_not_empty CHECK (length(btrim(reason)) > 0),
    CONSTRAINT chk_query_status CHECK (status IN ('Pending', 'Reviewed', 'Resolved'))
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id          SERIAL PRIMARY KEY,
    actor_email     TEXT NOT NULL DEFAULT 'system',
    action          TEXT NOT NULL,
    details         TEXT NOT NULL DEFAULT '',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE OR REPLACE FUNCTION fn_compute_letter_grade(p_score NUMERIC)
RETURNS TEXT LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
    IF p_score >= 80.00 THEN RETURN 'A+';
    ELSIF p_score >= 75.00 THEN RETURN 'A';
    ELSIF p_score >= 70.00 THEN RETURN 'B+';
    ELSIF p_score >= 65.00 THEN RETURN 'B';
    ELSIF p_score >= 60.00 THEN RETURN 'C+';
    ELSIF p_score >= 55.00 THEN RETURN 'C';
    ELSIF p_score >= 50.00 THEN RETURN 'D';
    ELSE RETURN 'F';
    END IF;
END;
$$;

CREATE OR REPLACE FUNCTION trg_fn_module_results_sync()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    NEW.score := ROUND(NEW.score, 2);
    NEW.grade := fn_compute_letter_grade(NEW.score);
    IF TG_OP = 'UPDATE' THEN
        NEW.updated_at := NOW();
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_module_results_sync ON module_results;
CREATE TRIGGER trg_module_results_sync
BEFORE INSERT OR UPDATE ON module_results
FOR EACH ROW EXECUTE FUNCTION trg_fn_module_results_sync();

CREATE OR REPLACE FUNCTION trg_fn_students_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        NEW.updated_at := NOW();
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_students_updated_at ON students;
CREATE TRIGGER trg_students_updated_at
BEFORE UPDATE ON students
FOR EACH ROW EXECUTE FUNCTION trg_fn_students_updated_at();

CREATE INDEX IF NOT EXISTS idx_students_department_id ON students(department_id);
CREATE INDEX IF NOT EXISTS idx_students_program_id ON students(program_id);
CREATE INDEX IF NOT EXISTS idx_module_results_student_id ON module_results(student_id);
CREATE INDEX IF NOT EXISTS idx_module_results_module_id ON module_results(module_id);
CREATE INDEX IF NOT EXISTS idx_grade_queries_student_id ON grade_queries(student_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at DESC);

CREATE OR REPLACE VIEW vw_student_transcripts AS
SELECT
    s.student_id,
    s.full_name,
    COALESCE(d.department_name, '') AS department_name,
    COALESCE(p.program_name, '') AS program_name,
    s.student_class,
    s.enrollment_year,
    m.course_name,
    mr.term,
    mr.score,
    mr.grade,
    CASE
        WHEN mr.grade = 'A+' THEN 4.00
        WHEN mr.grade = 'A'  THEN 4.00
        WHEN mr.grade = 'B+' THEN 3.50
        WHEN mr.grade = 'B'  THEN 3.00
        WHEN mr.grade = 'C+' THEN 2.50
        WHEN mr.grade = 'C'  THEN 2.00
        WHEN mr.grade = 'D'  THEN 1.00
        ELSE 0.00
    END AS grade_points
FROM students s
LEFT JOIN departments d ON s.department_id = d.department_id
LEFT JOIN programs p ON s.program_id = p.program_id
JOIN module_results mr ON s.student_id = mr.student_id
JOIN modules m ON mr.module_id = m.module_id;

COMMIT;

ALTER TABLE module_results DROP CONSTRAINT IF EXISTS chk_term_valid;
ALTER TABLE module_results ADD CONSTRAINT chk_term_valid CHECK (length(btrim(term)) > 0);