import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Optional

DB_PATH = os.getenv("SQLITE_DB_PATH", "quiz_platform.db")


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _generate_unique_slug(cursor: sqlite3.Cursor, length: int = 9) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789"
    while True:
        slug = "".join(secrets.choice(alphabet) for _ in range(length))
        row = cursor.execute("SELECT id FROM quizzes WHERE share_slug = ?", (slug,)).fetchone()
        if not row:
            return slug


def init_db(seed_admin_hash: str, default_groq_key: str = "") -> None:
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT DEFAULT '',
                bio TEXT DEFAULT '',
                avatar_url TEXT DEFAULT '',
                role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('user', 'admin')),
                is_active INTEGER NOT NULL DEFAULT 1,
                reset_token TEXT DEFAULT NULL,
                theme_pref TEXT DEFAULT 'dark',
                created_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                share_slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                category TEXT NOT NULL DEFAULT 'General Knowledge',
                difficulty TEXT NOT NULL DEFAULT 'Medium' CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
                time_limit_seconds INTEGER NOT NULL DEFAULT 300,
                passing_percentage REAL NOT NULL DEFAULT 60.0,
                visibility TEXT NOT NULL DEFAULT 'Public' CHECK(visibility IN ('Public', 'Private', 'Unlisted')),
                is_published INTEGER NOT NULL DEFAULT 1,
                is_featured INTEGER NOT NULL DEFAULT 0,
                created_by INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                options_json TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT DEFAULT '',
                FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                quiz_id INTEGER,
                quiz_title TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                correct_answers INTEGER NOT NULL,
                incorrect_answers INTEGER NOT NULL,
                score_percentage REAL NOT NULL,
                passing_percentage REAL NOT NULL DEFAULT 60.0,
                passed INTEGER NOT NULL DEFAULT 0,
                points_earned INTEGER NOT NULL DEFAULT 0,
                time_taken_seconds INTEGER NOT NULL DEFAULT 0,
                time_limit_seconds INTEGER NOT NULL DEFAULT 0,
                timed_out INTEGER NOT NULL DEFAULT 0,
                answers_snapshot_json TEXT NOT NULL,
                completed_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE SET NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS user_scores (
                user_id INTEGER PRIMARY KEY,
                total_points INTEGER NOT NULL DEFAULT 0,
                quizzes_completed INTEGER NOT NULL DEFAULT 0,
                average_score REAL NOT NULL DEFAULT 0.0,
                last_updated TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                badge_code TEXT NOT NULL,
                badge_title TEXT NOT NULL,
                badge_description TEXT NOT NULL,
                awarded_at TEXT NOT NULL,
                UNIQUE(user_id, badge_code),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS groq_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                api_key TEXT NOT NULL DEFAULT '',
                model TEXT NOT NULL DEFAULT 'openai/gpt-oss-20b',
                temperature REAL NOT NULL DEFAULT 0.4,
                max_tokens INTEGER NOT NULL DEFAULT 2048,
                system_prompt TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS platform_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            );
            """
        )

        # Safe column migrations for existing DBs
        for alter_sql in [
            "ALTER TABLE users ADD COLUMN theme_pref TEXT DEFAULT 'dark'",
            "ALTER TABLE quizzes ADD COLUMN share_slug TEXT",
            "ALTER TABLE quizzes ADD COLUMN passing_percentage REAL NOT NULL DEFAULT 60.0",
            "ALTER TABLE quizzes ADD COLUMN visibility TEXT NOT NULL DEFAULT 'Public'",
            "ALTER TABLE quizzes ADD COLUMN is_published INTEGER NOT NULL DEFAULT 1",
            "ALTER TABLE quiz_attempts ADD COLUMN passing_percentage REAL NOT NULL DEFAULT 60.0",
            "ALTER TABLE quiz_attempts ADD COLUMN passed INTEGER NOT NULL DEFAULT 0",
        ]:
            try:
                cursor.execute(alter_sql)
            except sqlite3.OperationalError:
                pass

        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_quizzes_share_slug ON quizzes(share_slug)")
        rows_missing_slug = cursor.execute(
            "SELECT id FROM quizzes WHERE share_slug IS NULL OR TRIM(share_slug) = ''"
        ).fetchall()
        for r in rows_missing_slug:
            new_slug = _generate_unique_slug(cursor)
            cursor.execute("UPDATE quizzes SET share_slug = ? WHERE id = ?", (new_slug, r["id"]))

        now = datetime.utcnow().isoformat()

        for cat_name, cat_desc in [
            ("Programming", "Software engineering, Python, algorithms, and systems"),
            ("Artificial Intelligence", "LLMs, machine learning, neural networks, and data"),
            ("Science & Tech", "Physics, chemistry, biology, and modern technology"),
            ("General Knowledge", "History, geography, culture, and everyday facts"),
        ]:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, description, created_at) VALUES (?, ?, ?)",
                (cat_name, cat_desc, now),
            )

        for k, v in {
            "default_time_limit": "300",
            "default_passing_score": "60",
            "allow_public_registration": "1",
            "points_per_correct": "100",
            "speed_bonus_max": "50",
            "platform_name": "CoralQuiz AI",
        }.items():
            cursor.execute(
                "INSERT OR IGNORE INTO platform_settings (setting_key, setting_value) VALUES (?, ?)",
                (k, v),
            )

        env_or_default_key = os.getenv("GROQ_API_KEY") or default_groq_key
        cursor.execute("SELECT id FROM groq_settings WHERE id = 1")
        if not cursor.fetchone():
            cursor.execute(
                """
                INSERT INTO groq_settings (id, api_key, model, temperature, max_tokens, system_prompt, updated_at)
                VALUES (1, ?, 'openai/gpt-oss-20b', 0.4, 2048, ?, ?)
                """,
                (
                    env_or_default_key,
                    "You are a concise, accurate quiz generator that outputs strict valid JSON with 4 multiple-choice options per question.",
                    now,
                ),
            )
        elif env_or_default_key:
            cursor.execute(
                "UPDATE groq_settings SET api_key = ? WHERE id = 1 AND (api_key IS NULL OR api_key = '')",
                (env_or_default_key,),
            )

        cursor.execute("SELECT id FROM users WHERE username = 'admin'")
        admin_row = cursor.fetchone()
        if not admin_row:
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, full_name, bio, role, is_active, theme_pref, created_at)
                VALUES (?, ?, ?, ?, ?, 'admin', 1, 'dark', ?)
                """,
                (
                    "admin",
                    "admin@quizplatform.local",
                    seed_admin_hash,
                    "Platform Administrator",
                    "System Administrator for AI Quiz Platform.",
                    now,
                ),
            )
            admin_id = cursor.lastrowid
            cursor.execute(
                "INSERT OR IGNORE INTO user_scores (user_id, total_points, quizzes_completed, average_score, last_updated) VALUES (?, 0, 0, 0.0, ?)",
                (admin_id, now),
            )
        else:
            admin_id = admin_row["id"]

        cursor.execute("SELECT COUNT(*) AS cnt FROM quizzes")
        if cursor.fetchone()["cnt"] == 0:
            starter_quizzes = [
                {
                    "share_slug": "pyasync01",
                    "title": "Python Core & Async Mastery",
                    "description": "Test your understanding of Python internals, decorators, generators, and asyncio.",
                    "category": "Programming",
                    "difficulty": "Medium",
                    "time_limit": 240,
                    "passing_percentage": 66.0,
                    "visibility": "Public",
                    "is_featured": 1,
                    "questions": [
                        {
                            "question": "What does a Python decorator fundamentally do?",
                            "options": [
                                "Wraps a function to extend its behavior without modifying its source code",
                                "Compiles Python bytecode into C++ binaries",
                                "Deletes unused global variables automatically",
                                "Creates a new background OS thread",
                            ],
                            "answer": "Wraps a function to extend its behavior without modifying its source code",
                            "explanation": "Decorators wrap a callable and return a function with extended behavior.",
                        },
                        {
                            "question": "Which keyword pauses a coroutine until an awaitable completes?",
                            "options": ["yield", "await", "defer", "pause"],
                            "answer": "await",
                            "explanation": "The 'await' keyword suspends execution of the coroutine until the awaitable finishes.",
                        },
                        {
                            "question": "What is the average-case lookup time complexity of a Python dict?",
                            "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
                            "answer": "O(1)",
                            "explanation": "Python dicts use hash tables providing O(1) average lookup time.",
                        },
                    ],
                },
                {
                    "share_slug": "aillm2026",
                    "title": "Artificial Intelligence & LLMs",
                    "description": "Explore transformers, attention mechanisms, prompting, and inference optimization.",
                    "category": "Artificial Intelligence",
                    "difficulty": "Hard",
                    "time_limit": 300,
                    "passing_percentage": 66.0,
                    "visibility": "Public",
                    "is_featured": 1,
                    "questions": [
                        {
                            "question": "Which mechanism allows Transformers to weigh relationships across tokens in parallel?",
                            "options": [
                                "Self-Attention",
                                "Max Pooling",
                                "Backpropagation Through Time",
                                "K-Means Clustering",
                            ],
                            "answer": "Self-Attention",
                            "explanation": "Self-attention computes token-to-token relevance scores across the sequence.",
                        },
                        {
                            "question": "What does a lower 'temperature' do during LLM generation?",
                            "options": [
                                "Makes outputs more deterministic and focused on high-probability tokens",
                                "Increases GPU clock speed",
                                "Expands the model context window",
                                "Forces random token selection",
                            ],
                            "answer": "Makes outputs more deterministic and focused on high-probability tokens",
                            "explanation": "Lower temperature sharpens token probability distributions.",
                        },
                        {
                            "question": "What does RAG stand for in AI applications?",
                            "options": [
                                "Retrieval-Augmented Generation",
                                "Recurrent Attention Graph",
                                "Randomized Gradient Approximation",
                                "Rapid API Gateway",
                            ],
                            "answer": "Retrieval-Augmented Generation",
                            "explanation": "RAG retrieves relevant context documents and grounds model responses.",
                        },
                    ],
                },
            ]

            for qz in starter_quizzes:
                cursor.execute(
                    """
                    INSERT INTO quizzes (
                        share_slug, title, description, category, difficulty,
                        time_limit_seconds, passing_percentage, visibility,
                        is_published, is_featured, created_by, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
                    """,
                    (
                        qz["share_slug"],
                        qz["title"],
                        qz["description"],
                        qz["category"],
                        qz["difficulty"],
                        qz["time_limit"],
                        qz["passing_percentage"],
                        qz["visibility"],
                        qz["is_featured"],
                        admin_id,
                        now,
                    ),
                )
                quiz_id = cursor.lastrowid
                for item in qz["questions"]:
                    cursor.execute(
                        """
                        INSERT INTO questions (quiz_id, question_text, options_json, correct_answer, explanation)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            quiz_id,
                            item["question"],
                            json.dumps(item["options"]),
                            item["answer"],
                            item["explanation"],
                        ),
                    )


# -------------------- GROQ SETTINGS --------------------

def get_groq_settings() -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM groq_settings WHERE id = 1").fetchone()
        if row:
            return dict(row)
        return {
            "id": 1,
            "api_key": os.getenv("GROQ_API_KEY", ""),
            "model": "openai/gpt-oss-20b",
            "temperature": 0.4,
            "max_tokens": 2048,
            "system_prompt": "You are a concise, accurate quiz generator that outputs strict valid JSON.",
            "updated_at": datetime.utcnow().isoformat(),
        }


def save_groq_settings(
    api_key: str,
    model: str,
    temperature: float,
    max_tokens: int,
    system_prompt: str,
) -> None:
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO groq_settings (id, api_key, model, temperature, max_tokens, system_prompt, updated_at)
            VALUES (1, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                api_key = excluded.api_key,
                model = excluded.model,
                temperature = excluded.temperature,
                max_tokens = excluded.max_tokens,
                system_prompt = excluded.system_prompt,
                updated_at = excluded.updated_at
            """,
            (api_key.strip(), model.strip(), float(temperature), int(max_tokens), system_prompt.strip(), now),
        )


# -------------------- CATEGORIES --------------------

def get_categories_detailed() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT c.*, COUNT(q.id) AS quiz_count
            FROM categories c
            LEFT JOIN quizzes q ON q.category = c.name
            GROUP BY c.id
            ORDER BY c.name ASC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_category_names() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute("SELECT name FROM categories ORDER BY name ASC").fetchall()
        return [r["name"] for r in rows]


def add_category(name: str, description: str = "") -> tuple[bool, str]:
    clean = name.strip()
    if not clean:
        return False, "Category name cannot be empty."
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO categories (name, description, created_at) VALUES (?, ?, ?)",
                (clean, description.strip(), datetime.utcnow().isoformat()),
            )
        return True, f"Category '{clean}' created."
    except sqlite3.IntegrityError:
        return False, f"Category '{clean}' already exists."


def delete_category(cat_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM categories WHERE id = ?", (cat_id,))


# -------------------- USERS --------------------

def create_user(username: str, email: str, password_hash: str, full_name: str = "") -> tuple[bool, str]:
    now = datetime.utcnow().isoformat()
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, full_name, role, is_active, theme_pref, created_at)
                VALUES (?, ?, ?, ?, 'user', 1, 'dark', ?)
                """,
                (username.strip(), email.strip().lower(), password_hash, full_name.strip(), now),
            )
            user_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO user_scores (user_id, total_points, quizzes_completed, average_score, last_updated) VALUES (?, 0, 0, 0.0, ?)",
                (user_id, now),
            )
        return True, "Account created successfully."
    except sqlite3.IntegrityError as exc:
        err = str(exc).lower()
        if "username" in err:
            return False, "That username is already taken."
        if "email" in err:
            return False, "An account with that email already exists."
        return False, "Registration failed due to duplicate details."


def get_user_by_identifier(identifier: str) -> Optional[dict[str, Any]]:
    ident = identifier.strip()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE LOWER(username) = LOWER(?) OR LOWER(email) = LOWER(?)",
            (ident, ident),
        ).fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int) -> Optional[dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_user_profile(user_id: int, full_name: str, email: str, bio: str, avatar_url: str) -> tuple[bool, str]:
    try:
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE users
                SET full_name = ?, email = ?, bio = ?, avatar_url = ?
                WHERE id = ?
                """,
                (full_name.strip(), email.strip().lower(), bio.strip(), avatar_url.strip(), user_id),
            )
        return True, "Profile updated successfully."
    except sqlite3.IntegrityError:
        return False, "That email is already in use by another account."


def update_user_theme(user_id: int, theme_pref: str) -> None:
    if theme_pref in ("dark", "light"):
        with get_connection() as conn:
            conn.execute("UPDATE users SET theme_pref = ? WHERE id = ?", (theme_pref, user_id))


def set_reset_token(email: str, token: str) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE users SET reset_token = ? WHERE LOWER(email) = LOWER(?)",
            (token, email.strip()),
        )
        return cur.rowcount > 0


def reset_password_with_token(email: str, token: str, new_hash: str) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE users
            SET password_hash = ?, reset_token = NULL
            WHERE LOWER(email) = LOWER(?) AND reset_token = ? AND reset_token IS NOT NULL
            """,
            (new_hash, email.strip(), token.strip()),
        )
        return cur.rowcount > 0


def get_all_users() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT u.*, COALESCE(s.total_points, 0) AS total_points,
                   COALESCE(s.quizzes_completed, 0) AS quizzes_completed,
                   COALESCE(s.average_score, 0.0) AS average_score
            FROM users u
            LEFT JOIN user_scores s ON u.id = s.user_id
            ORDER BY u.created_at DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def admin_update_user(user_id: int, role: str, is_active: int, full_name: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET role = ?, is_active = ?, full_name = ? WHERE id = ?",
            (role, is_active, full_name.strip(), user_id),
        )


def admin_delete_user(user_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))


# -------------------- QUIZZES & QUESTIONS --------------------

def save_quiz_to_db(
    title: str,
    description: str,
    category: str,
    difficulty: str,
    time_limit_seconds: int,
    questions: list[dict[str, Any]],
    created_by: Optional[int] = None,
    passing_percentage: float = 60.0,
    visibility: str = "Public",
    is_published: int = 1,
    is_featured: int = 0,
) -> tuple[int, str]:
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO categories (name, description, created_at) VALUES (?, '', ?)",
            (category.strip() or "General Knowledge", now),
        )
        slug = _generate_unique_slug(cur)
        cur.execute(
            """
            INSERT INTO quizzes (
                share_slug, title, description, category, difficulty,
                time_limit_seconds, passing_percentage, visibility,
                is_published, is_featured, created_by, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                slug,
                title.strip(),
                description.strip(),
                category.strip() or "General Knowledge",
                difficulty,
                int(time_limit_seconds),
                float(passing_percentage),
                visibility if visibility in ("Public", "Private", "Unlisted") else "Public",
                int(is_published),
                int(is_featured),
                created_by,
                now,
            ),
        )
        quiz_id = cur.lastrowid
        for q in questions:
            cur.execute(
                """
                INSERT INTO questions (quiz_id, question_text, options_json, correct_answer, explanation)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    quiz_id,
                    q["question"],
                    json.dumps(q["options"]),
                    q["answer"],
                    q.get("explanation", ""),
                ),
            )
        return quiz_id, slug


def get_quizzes(
    search: str = "",
    category: str = "All",
    difficulty: str = "All",
    creator_id: Optional[int] = None,
    include_private: bool = False,
    include_unpublished: bool = False,
    public_catalog_only: bool = True,
) -> list[dict[str, Any]]:
    query = """
        SELECT q.*,
               COUNT(DISTINCT qs.id) AS question_count,
               COUNT(DISTINCT qa.id) AS attempt_count,
               COALESCE(AVG(qa.score_percentage), 0.0) AS avg_quiz_score,
               COALESCE(u.username, 'System') AS creator_name
        FROM quizzes q
        LEFT JOIN questions qs ON q.id = qs.quiz_id
        LEFT JOIN quiz_attempts qa ON q.id = qa.quiz_id
        LEFT JOIN users u ON q.created_by = u.id
        WHERE 1=1
    """
    params: list[Any] = []
    if not include_unpublished:
        query += " AND q.is_published = 1"
    if public_catalog_only and not include_private:
        query += " AND q.visibility = 'Public'"
    elif not include_private:
        query += " AND q.visibility IN ('Public', 'Unlisted')"
    if creator_id is not None:
        query += " AND q.created_by = ?"
        params.append(creator_id)
    if search.strip():
        query += " AND (LOWER(q.title) LIKE ? OR LOWER(q.description) LIKE ? OR LOWER(q.category) LIKE ?)"
        like = f"%{search.strip().lower()}%"
        params.extend([like, like, like])
    if category != "All":
        query += " AND q.category = ?"
        params.append(category)
    if difficulty != "All":
        query += " AND q.difficulty = ?"
        params.append(difficulty)

    query += " GROUP BY q.id ORDER BY q.is_featured DESC, q.created_at DESC"
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_quiz_with_questions_by_id(quiz_id: int) -> Optional[dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
        if not row:
            return None
        quiz = dict(row)
        q_rows = conn.execute("SELECT * FROM questions WHERE quiz_id = ? ORDER BY id ASC", (quiz_id,)).fetchall()
        quiz["questions"] = [
            {
                "id": r["id"],
                "question": r["question_text"],
                "options": json.loads(r["options_json"]),
                "answer": r["correct_answer"],
                "explanation": r["explanation"],
            }
            for r in q_rows
        ]
        return quiz


def get_quiz_with_questions_by_slug(slug: str) -> Optional[dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM quizzes WHERE share_slug = ?", (slug.strip(),)).fetchone()
        if not row:
            return None
        return get_quiz_with_questions_by_id(row["id"])


def update_quiz_full(
    quiz_id: int,
    title: str,
    description: str,
    category: str,
    difficulty: str,
    time_limit_seconds: int,
    passing_percentage: float,
    visibility: str,
    is_published: int,
    is_featured: int,
    questions: Optional[list[dict[str, Any]]] = None,
) -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE quizzes
            SET title = ?, description = ?, category = ?, difficulty = ?,
                time_limit_seconds = ?, passing_percentage = ?, visibility = ?,
                is_published = ?, is_featured = ?
            WHERE id = ?
            """,
            (
                title.strip(),
                description.strip(),
                category.strip(),
                difficulty,
                int(time_limit_seconds),
                float(passing_percentage),
                visibility,
                int(is_published),
                int(is_featured),
                quiz_id,
            ),
        )
        if questions is not None:
            cur.execute("DELETE FROM questions WHERE quiz_id = ?", (quiz_id,))
            for q in questions:
                cur.execute(
                    """
                    INSERT INTO questions (quiz_id, question_text, options_json, correct_answer, explanation)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        quiz_id,
                        q["question"].strip(),
                        json.dumps([str(o).strip() for o in q["options"]]),
                        q["answer"].strip(),
                        q.get("explanation", "").strip(),
                    ),
                )


def delete_quiz(quiz_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM quizzes WHERE id = ?", (quiz_id,))


# -------------------- ATTEMPTS, LEADERBOARD & BADGES --------------------

def record_quiz_attempt(
    user_id: int,
    quiz_id: Optional[int],
    quiz_title: str,
    total_questions: int,
    correct_answers: int,
    incorrect_answers: int,
    score_percentage: float,
    passing_percentage: float,
    passed: bool,
    points_earned: int,
    time_taken_seconds: int,
    time_limit_seconds: int,
    timed_out: bool,
    answers_snapshot: list[dict[str, Any]],
) -> tuple[int, list[str]]:
    now = datetime.utcnow().isoformat()
    unlocked_badges: list[str] = []

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO quiz_attempts (
                user_id, quiz_id, quiz_title, total_questions, correct_answers,
                incorrect_answers, score_percentage, passing_percentage, passed,
                points_earned, time_taken_seconds, time_limit_seconds,
                timed_out, answers_snapshot_json, completed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                quiz_id,
                quiz_title,
                total_questions,
                correct_answers,
                incorrect_answers,
                round(score_percentage, 2),
                round(passing_percentage, 2),
                1 if passed else 0,
                points_earned,
                time_taken_seconds,
                time_limit_seconds,
                1 if timed_out else 0,
                json.dumps(answers_snapshot),
                now,
            ),
        )
        attempt_id = cur.lastrowid

        agg = cur.execute(
            """
            SELECT COUNT(*) AS completed,
                   COALESCE(SUM(points_earned), 0) AS total_pts,
                   COALESCE(AVG(score_percentage), 0.0) AS avg_pct
            FROM quiz_attempts
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        cur.execute(
            """
            INSERT INTO user_scores (user_id, total_points, quizzes_completed, average_score, last_updated)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                total_points = excluded.total_points,
                quizzes_completed = excluded.quizzes_completed,
                average_score = excluded.average_score,
                last_updated = excluded.last_updated
            """,
            (user_id, agg["total_pts"], agg["completed"], round(agg["avg_pct"], 2), now),
        )

        candidate_badges = []
        if agg["completed"] >= 1:
            candidate_badges.append(("FIRST_STEP", "First Steps", "Completed your first quiz attempt."))
        if passed:
            candidate_badges.append(("PASS_MASTER", "Pass Master", "Passed a quiz meeting its target score."))
        if score_percentage == 100.0 and total_questions >= 3:
            candidate_badges.append(("PERFECTIONIST", "Perfectionist", "Scored 100% on a quiz with 3+ questions."))
        if agg["completed"] >= 5:
            candidate_badges.append(("QUIZ_EXPLORER", "Quiz Explorer", "Completed 5 or more quizzes."))
        if not timed_out and time_limit_seconds > 0 and time_taken_seconds <= int(time_limit_seconds * 0.4) and score_percentage >= 80:
            candidate_badges.append(("SPEED_DEMON", "Speed Demon", "Scored 80%+ in under 40% of the timer."))
        if agg["total_pts"] >= 1500:
            candidate_badges.append(("POINT_MASTER", "Point Master", "Earned 1,500+ total points."))

        for code, title, desc in candidate_badges:
            cur.execute(
                """
                INSERT OR IGNORE INTO achievements (user_id, badge_code, badge_title, badge_description, awarded_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (user_id, code, title, desc, now),
            )
            if cur.rowcount > 0:
                unlocked_badges.append(title)

    return attempt_id, unlocked_badges


def get_user_attempts(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM quiz_attempts WHERE user_id = ? ORDER BY completed_at DESC",
            (user_id,),
        ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["answers_snapshot"] = json.loads(d["answers_snapshot_json"])
            out.append(d)
        return out


def get_user_achievements(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM achievements WHERE user_id = ? ORDER BY awarded_at DESC", (user_id,)).fetchall()
        return [dict(r) for r in rows]


def get_leaderboard(period: str = "All-Time", limit: int = 50) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if period == "All-Time":
            rows = conn.execute(
                """
                SELECT u.id AS user_id, u.username, u.full_name,
                       s.total_points, s.quizzes_completed, s.average_score,
                       (SELECT COUNT(*) FROM achievements a WHERE a.user_id = u.id) AS badge_count
                FROM user_scores s
                JOIN users u ON u.id = s.user_id
                WHERE u.is_active = 1 AND s.quizzes_completed > 0
                ORDER BY s.total_points DESC, s.average_score DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            days = 7 if period == "Weekly" else 30
            cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
            rows = conn.execute(
                """
                SELECT u.id AS user_id, u.username, u.full_name,
                       COALESCE(SUM(qa.points_earned), 0) AS total_points,
                       COUNT(qa.id) AS quizzes_completed,
                       ROUND(COALESCE(AVG(qa.score_percentage), 0.0), 2) AS average_score,
                       (SELECT COUNT(*) FROM achievements a WHERE a.user_id = u.id) AS badge_count
                FROM users u
                JOIN quiz_attempts qa ON u.id = qa.user_id
                WHERE u.is_active = 1 AND qa.completed_at >= ?
                GROUP BY u.id
                ORDER BY total_points DESC, average_score DESC
                LIMIT ?
                """,
                (cutoff, limit),
            ).fetchall()
        return [dict(r) for r in rows]


def get_platform_stats() -> dict[str, Any]:
    with get_connection() as conn:
        total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        active_users = conn.execute("SELECT COUNT(*) FROM users WHERE is_active = 1").fetchone()[0]
        total_quizzes = conn.execute("SELECT COUNT(*) FROM quizzes").fetchone()[0]
        total_attempts = conn.execute("SELECT COUNT(*) FROM quiz_attempts").fetchone()[0]
        avg_score = conn.execute("SELECT COALESCE(AVG(score_percentage), 0.0) FROM quiz_attempts").fetchone()[0]
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_quizzes": total_quizzes,
            "total_attempts": total_attempts,
            "average_score": round(avg_score, 1),
        }


def get_all_attempts_admin(limit: int = 200) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT qa.*, u.username, u.email
            FROM quiz_attempts qa
            JOIN users u ON qa.user_id = u.id
            ORDER BY qa.completed_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_setting(key: str, default: str = "") -> str:
    with get_connection() as conn:
        row = conn.execute("SELECT setting_value FROM platform_settings WHERE setting_key = ?", (key,)).fetchone()
        return row["setting_value"] if row else default


def set_setting(key: str, value: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO platform_settings (setting_key, setting_value)
            VALUES (?, ?)
            ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value
            """,
            (key, str(value)),
        )


def reset_leaderboard_scores() -> None:
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute("UPDATE user_scores SET total_points = 0, quizzes_completed = 0, average_score = 0.0, last_updated = ?", (now,))
