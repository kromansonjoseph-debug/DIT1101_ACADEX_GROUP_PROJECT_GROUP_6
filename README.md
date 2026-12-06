Project title: Acadex Desktop Application
Group 4
JOSEPH LAWRENCE KROMANSON
JOSHUA MUSTAPHA BUNDUKA
SAMUEL VICTOR AMARA
RUTH JOHN 
CORDELIA WYSE

OOP Concepts, Data Structures & PyQt6 GUI
•	Classes & Objects: Domain entities (such as users, students, modules, and results) are modeled as Python classes with attributes and methods representing real academic records.
•	Data Structures: Uses Python lists, dictionaries, tuples, and structured record collections to group module entries, batch score payloads, transcript rows, and query summaries.
•	Encapsulation, Inheritance & Polymorphism: Separates UI views, authentication, persistence, and domain models across dedicated modules, with inheritance/polymorphism across portal roles or views and method overriding where specialized behavior is needed.
•	PyQt6 GUI Implementation: Built with PyQt6 to provide interactive screens for login, student registration, score entry, transcript viewing, grade queries, and pass/performance summaries.
•	PostgreSQL Integration: Connects Python to PostgreSQL using psycopg2 with parameterized SQL statements and transaction handling so GUI actions persist reliably in acadex_portal_db.

Alignment with Digital Public Goods (DPG) Standards
•	Digital Public Goods are open-source software, open data, open AI models, open standards, and open content that adhere to privacy and applicable laws, do no harm by design, and help advance sustainable development. Acadex aligns with DPG standards in several concrete ways:  
•	Open-Source Software & Reusable Architecture: Acadex is built on open-source technologies—Python, PyQt6, and PostgreSQL—rather than locked proprietary campus software. Separating domain models (models.py), authentication (authentication_service.py), database persistence (manager.py), and the desktop interface (portal_window.py) makes the codebase modular, readable, and adaptable for other departments or institutions.
•	Open Standards & Structured Data: By organizing acadex_portal_db in Third Normal Form (3NF) with clear relational constraints, views (vw_student_transcripts, vw_module_pass_summary), and standard SQL scripts (acadex_schema.sql), academic records avoid trapped spreadsheet formatting and can be queried or exported cleanly.
•	Privacy, Security & Accountability: Student and lecturer records are protected through role-based access control, parameterized psycopg2 queries that prevent SQL injection, database-level CHECK and foreign-key constraints, and an append-only audit_logs trail that records grade changes and system actions.
•	Do-No-Harm & Equitable Educational Access: A desktop application backed by a local or institutional PostgreSQL database can operate reliably in environments with intermittent or expensive internet connectivity—an important practical advantage in Sierra Leone. Centralizing scores, transcripts, and formal grade review queries also reduces clerical errors and gives students a clear channel to question grading discrepancies.
•	UN Sustainable Development Goals (SDGs) Supported
•	Acadex directly supports two UN Sustainable Development Goals:
•	SDG 4 — Quality Education (especially Target 4.3, 4.5, and 4.c):
•	More accurate and transparent academic tracking: Automating grade calculation and transcript generation reduces manual transcription mistakes across modules and terms.
•	Fairer student recourse: A structured grade_queries workflow gives students a transparent way to request a review when they believe a score or grade is inaccurate, supporting fairness and accountability in assessment.
•	Practical support for educators: Lecturers can register students, enter batch scores, and inspect module pass summaries (vw_module_pass_summary) in one place rather than reconciling scattered sheets.
•	SDG 16 — Peace, Justice, and Strong Institutions (especially Target 16.6):
Institutional record integrity and auditability: Combining relational integrity constraints with audit_logs creates a traceable record of who performed actions and when, strengthening institutional reliability and reducing tampering risks

Setup & Example Usage (Sample Input / Output)
1. Install Dependencies & Prepare Database: Install PyQt6 and psycopg2-binary, create acadex_portal_db in PostgreSQL, and run acadex_schema.sql.
pip install PyQt6 psycopg2-binary
python main.py


Sample Input / Output Workflow:
Workflow Step	Sample Input	Expected Output in GUI & Database
1. Role Login	Lecturer or Student credentials entered on the PyQt6 login screen.	Authenticates user role and opens the corresponding PyQt6 portal view.
2. Student / Score Entry	Student ID (e.g., GRP001), department/program, module, and score (e.g., 84).	Saves record via psycopg2 to PostgreSQL, computes grade, and updates the UI table.
3. Transcript & Grade Query	Selected student transcript view or submitted grade review reason.	Displays module grades, GPA metrics, or recorded grade query status cleanly.

Role Login: Enter lecturer or student credentials → authenticates the user and opens the matching PyQt6 portal view.
Student Registration: Enter a student ID (GRP003), name, enrollment year, department (FICT), and program (DIT) → saves via sp_register_student/3NF tables and refreshes the student list (or shows a validation/constraint error if invalid).
Batch Score Entry: Select a student, modules, term, and scores (0–100) → commits via psycopg2, triggers automatic grade calculation and audit_logs recording, and updates the UI (or rolls back on invalid scores).
Transcripts & Pass Summary: Open a student transcript or module summary view → reads from vw_student_transcripts and vw_module_pass_summary to display grades, GPA values, averages, and pass rates.
Grade Queries: A student submits a grade review reason → creates a Pending record in grade_queries; a lecturer updates its status (Reviewed/Resolved) → refreshes the review state.

Screenshots of Files
<img width="1920" height="1017" alt="1" src="https://github.com/user-attachments/assets/8cecb141-082d-424c-b342-c506562c1b20" />
<img width="1920" height="1020" alt="2" src="https://github.com/user-attachments/assets/ce2ceafe-0b24-4668-85c6-f7c64dff7d01" />
<img width="1920" height="1012" alt="3" src="https://github.com/user-attachments/assets/aa313051-9899-4dea-a77d-68090740d2f3" />
<img width="1915" height="1011" alt="4" src="https://github.com/user-attachments/assets/bb83fc60-9cb4-4fdf-b8aa-6a8d5605e007" />
<img width="1920" height="1017" alt="5" src="https://github.com/user-attachments/assets/493fb1bd-c69c-4940-9936-f414a46b904f" />
<img width="1920" height="1016" alt="6" src="https://github.com/user-attachments/assets/d1f3145a-9a75-4f37-babf-88a9070cd8c3" />
<img width="1920" height="1013" alt="7" src="https://github.com/user-attachments/assets/62005329-9040-4b6d-863a-0f65fafc6561" />
<img width="1920" height="1017" alt="8" src="https://github.com/user-attachments/assets/e883ff31-762d-41ec-9378-4cc6dbf91665" />
<img width="1918" height="1011" alt="9" src="https://github.com/user-attachments/assets/7e6c682d-0ec4-48f6-a256-5835a26e243f" />









