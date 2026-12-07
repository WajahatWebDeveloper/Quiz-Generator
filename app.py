cat << 'EOF' > setup_quiz_platform.sh
#!/usr/bin/env bash
set -e

mkdir -p ai_quiz_platform
cd ai_quiz_platform

cat << 'INNER_EOF' > .gitignore
.env
*.db
__pycache__/
*.pyc
.streamlit/
INNER_EOF

cat << 'INNER_EOF' > .env
GROQ_API_KEY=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
INNER_EOF

cat << 'INNER_EOF' > requirements.txt
streamlit>=1.38.0
groq>=0.11.0
python-dotenv>=1.0.0
reportlab>=4.2.0
pandas>=2.2.0
INNER_EOF

cat << 'INNER_EOF' > database.py
import json
import os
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


def init_db(seed_admin_hash: str) -> None:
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
                created_at TEXT NOT NULL
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                category TEXT NOT NULL DEFAULT 'General Knowledge',
                difficulty TEXT NOT NULL DEFAULT 'Medium' CHECK(difficulty IN ('Easy', 'Medium', 'Hard')),
                time_limit_seconds INTEGER NOT NULL DEFAULT 300,
                is_featured INTEGER NOT NULL DEFAULT 0,
                is_public INTEGER NOT NULL DEFAULT 1,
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
            CREATE TABLE IF NOT EXISTS platform_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            );
            """
        )

        now = datetime.utcnow().isoformat()

        default_settings = {
            "default_time_limit": "300",
            "allow_public_registration": "1",
            "points_per_correct": "100",
            "speed_bonus_max": "50",
        }
        for k, v in default_settings.items():
            cursor.execute(
                "INSERT OR IGNORE INTO platform_settings (setting_key, setting_value) VALUES (?, ?)",
                (k, v),
            )

        cursor.execute("SELECT id FROM users WHERE username = 'admin'")
        admin_row = cursor.fetchone()
        if not admin_row:
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, full_name, bio, role, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, 'admin', 1, ?)
                """,
                (
                    "admin",
                    "admin@aiquiz.local",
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
                    "title": "Python Core & Async Mastery",
                    "description": "Test your understanding of Python internals, decorators, generators, and asyncio.",
                    "category": "Programming",
                    "difficulty": "Medium",
                    "time_limit": 240,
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
                            "explanation": "Decorators are higher-order functions that take a callable and return a wrapped callable.",
                        },
                        {
                            "question": "Which keyword pauses a coroutine until an awaitable completes?",
                            "options": ["yield", "await", "defer", "pause"],
                            "answer": "await",
                            "explanation": "The 'await' expression suspends execution of the surrounding coroutine until the target resolves.",
                        },
                        {
                            "question": "What is the time complexity of average-case key lookup in a Python dict?",
                            "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
                            "answer": "O(1)",
                            "explanation": "Python dictionaries use open-addressed hash tables providing O(1) amortized lookup.",
                        },
                    ],
                },
                {
                    "title": "Artificial Intelligence & LLMs",
                    "description": "Explore transformers, attention mechanisms, tokenization, and inference optimization.",
                    "category": "Artificial Intelligence",
                    "difficulty": "Hard",
                    "time_limit": 300,
                    "is_featured": 1,
                    "questions": [
                        {
                            "question": "Which mechanism allows Transformers to weigh relationships across all tokens simultaneously?",
                            "options": [
                                "Self-Attention",
                                "Max Pooling",
                                "Backpropagation Through Time",
                                "K-Means Clustering",
                            ],
                            "answer": "Self-Attention",
                            "explanation": "Self-attention computes query-key dot products across every pair of tokens in a sequence.",
                        },
                        {
                            "question": "What does a lower 'temperature' parameter do during LLM text generation?",
                            "options": [
                                "Makes outputs more deterministic and focused on high-probability tokens",
                                "Increases GPU clock speed",
                                "Expands the model context window",
                                "Forces random token selection",
                            ],
                            "answer": "Makes outputs more deterministic and focused on high-probability tokens",
                            "explanation": "Low temperature sharpens the softmax probability distribution toward top-ranked tokens.",
                        },
                        {
                            "question": "What does RAG stand for in modern AI applications?",
                            "options": [
                                "Retrieval-Augmented Generation",
                                "Recurrent Attention Graph",
                                "Randomized Gradient Approximation",
                                "Rapid API Gateway",
                            ],
                            "answer": "Retrieval-Augmented Generation",
                            "explanation": "RAG injects retrieved external knowledge into the LLM prompt context before generation.",
                        },
                    ],
                },
                {
                    "title": "World Geography & Landmarks",
                    "description": "A fast-paced tour across continents, capitals, mountain ranges, and oceans.",
                    "category": "Geography",
                    "difficulty": "Easy",
                    "time_limit": 180,
                    "is_featured": 1,
                    "questions": [
                        {
                            "question": "Which river carries the largest volume of water in the world?",
                            "options": ["Amazon River", "Nile River", "Yangtze River", "Danube River"],
                            "answer": "Amazon River",
                            "explanation": "The Amazon discharges roughly 209,000 cubic meters of water per second.",
                        },
                        {
                            "question": "What is the capital city of Japan?",
                            "options": ["Tokyo", "Kyoto", "Osaka", "Sapporo"],
                            "answer": "Tokyo",
                            "explanation": "Tokyo has served as Japan's capital since 1868.",
                        },
                        {
                            "question": "Which desert is the largest hot desert on Earth?",
                            "options": ["Sahara Desert", "Gobi Desert", "Mojave Desert", "Atacama Desert"],
                            "answer": "Sahara Desert",
                            "explanation": "Spanning 9.2 million square kilometers across North Africa, the Sahara is the largest hot desert.",
                        },
                    ],
                },
            ]

            for qz in starter_quizzes:
                cursor.execute(
                    """
                    INSERT INTO quizzes (title, description, category, difficulty, time_limit_seconds, is_featured, is_public, created_by, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        qz["title"],
                        qz["description"],
                        qz["category"],
                        qz["difficulty"],
                        qz["time_limit"],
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


def create_user(username: str, email: str, password_hash: str, full_name: str = "") -> tuple[bool, str]:
    now = datetime.utcnow().isoformat()
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash, full_name, role, is_active, created_at)
                VALUES (?, ?, ?, ?, 'user', 1, ?)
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


def save_quiz_to_db(
    title: str,
    description: str,
    category: str,
    difficulty: str,
    time_limit_seconds: int,
    questions: list[dict[str, Any]],
    created_by: Optional[int] = None,
    is_featured: int = 0,
    is_public: int = 1,
) -> int:
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO quizzes (title, description, category, difficulty, time_limit_seconds, is_featured, is_public, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title.strip(),
                description.strip(),
                category.strip() or "General",
                difficulty,
                int(time_limit_seconds),
                int(is_featured),
                int(is_public),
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
        return quiz_id


def get_quizzes(
    search: str = "",
    category: str = "All",
    difficulty: str = "All",
    featured_only: bool = False,
    include_private: bool = False,
) -> list[dict[str, Any]]:
    query = """
        SELECT q.*,
               COUNT(DISTINCT qs.id) AS question_count,
               COUNT(DISTINCT qa.id) AS attempt_count,
               COALESCE(u.username, 'System') AS creator_name
        FROM quizzes q
        LEFT JOIN questions qs ON q.id = qs.quiz_id
        LEFT JOIN quiz_attempts qa ON q.id = qa.quiz_id
        LEFT JOIN users u ON q.created_by = u.id
        WHERE 1=1
    """
    params: list[Any] = []
    if not include_private:
        query += " AND q.is_public = 1"
    if featured_only:
        query += " AND q.is_featured = 1"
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


def get_quiz_with_questions(quiz_id: int) -> Optional[dict[str, Any]]:
    with get_connection() as conn:
        quiz_row = conn.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
        if not quiz_row:
            return None
        quiz = dict(quiz_row)
        q_rows = conn.execute("SELECT * FROM questions WHERE quiz_id = ? ORDER BY id ASC", (quiz_id,)).fetchall()
        questions = []
        for r in q_rows:
            questions.append(
                {
                    "id": r["id"],
                    "question": r["question_text"],
                    "options": json.loads(r["options_json"]),
                    "answer": r["correct_answer"],
                    "explanation": r["explanation"],
                }
            )
        quiz["questions"] = questions
        return quiz


def update_quiz_metadata(
    quiz_id: int,
    title: str,
    category: str,
    difficulty: str,
    time_limit_seconds: int,
    is_featured: int,
    is_public: int,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE quizzes
            SET title = ?, category = ?, difficulty = ?, time_limit_seconds = ?, is_featured = ?, is_public = ?
            WHERE id = ?
            """,
            (title.strip(), category.strip(), difficulty, int(time_limit_seconds), int(is_featured), int(is_public), quiz_id),
        )


def delete_quiz(quiz_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM quizzes WHERE id = ?", (quiz_id,))


def get_distinct_categories() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute("SELECT DISTINCT category FROM quizzes ORDER BY category ASC").fetchall()
        return [r["category"] for r in rows if r["category"]]


def record_quiz_attempt(
    user_id: int,
    quiz_id: Optional[int],
    quiz_title: str,
    total_questions: int,
    correct_answers: int,
    incorrect_answers: int,
    score_percentage: float,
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
                incorrect_answers, score_percentage, points_earned, time_taken_seconds,
                time_limit_seconds, timed_out, answers_snapshot_json, completed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                quiz_id,
                quiz_title,
                total_questions,
                correct_answers,
                incorrect_answers,
                round(score_percentage, 2),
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

        completed = agg["completed"]
        total_pts = agg["total_pts"]
        avg_pct = round(agg["avg_pct"], 2)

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
            (user_id, total_pts, completed, avg_pct, now),
        )

        candidate_badges = []
        if completed >= 1:
            candidate_badges.append(("FIRST_STEP", "First Steps", "Completed your very first quiz on the platform."))
        if score_percentage == 100.0 and total_questions >= 3:
            candidate_badges.append(("PERFECTIONIST", "Perfectionist", "Scored 100% on a quiz with at least 3 questions."))
        if completed >= 5:
            candidate_badges.append(("QUIZ_EXPLORER", "Quiz Explorer", "Completed 5 or more quizzes."))
        if completed >= 10:
            candidate_badges.append(("KNOWLEDGE_TITAN", "Knowledge Titan", "Completed 10 or more quizzes."))
        if not timed_out and time_limit_seconds > 0 and time_taken_seconds <= (time_limit_seconds * 0.4) and score_percentage >= 80:
            candidate_badges.append(("SPEED_DEMON", "Speed Demon", "Finished with 80%+ score in under 40% of the time limit."))
        if total_pts >= 2000:
            candidate_badges.append(("POINT_MASTER", "Point Master", "Accumulated 2,000+ career leaderboard points."))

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
            """
            SELECT * FROM quiz_attempts
            WHERE user_id = ?
            ORDER BY completed_at DESC
            """,
            (user_id,),
        ).fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d["answers_snapshot"] = json.loads(d["answers_snapshot_json"])
            results.append(d)
        return results


def get_user_achievements(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM achievements WHERE user_id = ? ORDER BY awarded_at DESC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_leaderboard(period: str = "All-Time", limit: int = 25) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if period == "All-Time":
            rows = conn.execute(
                """
                SELECT u.id AS user_id, u.username, u.full_name, u.avatar_url,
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
                SELECT u.id AS user_id, u.username, u.full_name, u.avatar_url,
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


def get_all_attempts_admin(limit: int = 100) -> list[dict[str, Any]]:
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
INNER_EOF

cat << 'INNER_EOF' > auth.py
import hashlib
import hmac
import re
import secrets
from typing import Any, Optional

import streamlit as st

import database as db


def hash_password(password: str, salt: Optional[str] = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, hex_digest = stored_hash.split("$", 1)
        candidate = hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(candidate, hex_digest)
    except ValueError:
        return False


def validate_registration_inputs(username: str, email: str, password: str) -> tuple[bool, str]:
    if not re.match(r"^[a-zA-Z0-9_]{3,24}$", username.strip()):
        return False, "Username must be 3–24 characters (letters, numbers, underscores only)."
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""


def register_user(username: str, email: str, password: str, full_name: str = "") -> tuple[bool, str]:
    if db.get_setting("allow_public_registration", "1") != "1":
        return False, "New user registrations are currently disabled by the administrator."
    ok, msg = validate_registration_inputs(username, email, password)
    if not ok:
        return False, msg
    pw_hash = hash_password(password)
    return db.create_user(username, email, pw_hash, full_name)


def authenticate_user(identifier: str, password: str) -> tuple[bool, str, Optional[dict[str, Any]]]:
    if not identifier.strip() or not password:
        return False, "Please enter both username/email and password.", None
    user = db.get_user_by_identifier(identifier)
    if not user or not verify_password(password, user["password_hash"]):
        return False, "Invalid username/email or password.", None
    if not user["is_active"]:
        return False, "This account has been deactivated. Contact an administrator.", None
    return True, f"Welcome back, {user['username']}!", user


def login_session(user: dict[str, Any]) -> None:
    st.session_state["authenticated"] = True
    st.session_state["current_user"] = {
        "id": user["id"],
        "username": user["username"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "avatar_url": user["avatar_url"],
        "bio": user["bio"],
    }


def refresh_current_user() -> Optional[dict[str, Any]]:
    user = st.session_state.get("current_user")
    if not user:
        return None
    fresh = db.get_user_by_id(user["id"])
    if not fresh or not fresh["is_active"]:
        logout_session()
        return None
    login_session(fresh)
    return st.session_state["current_user"]


def logout_session() -> None:
    st.session_state["authenticated"] = False
    st.session_state["current_user"] = None


def current_user() -> Optional[dict[str, Any]]:
    if st.session_state.get("authenticated") and st.session_state.get("current_user"):
        return st.session_state["current_user"]
    return None


def is_admin() -> bool:
    user = current_user()
    return bool(user and user.get("role") == "admin")


def initiate_password_reset(email: str) -> tuple[bool, str]:
    token = secrets.token_hex(4).upper()
    updated = db.set_reset_token(email, token)
    if not updated:
        return False, "No account found with that email address."
    return True, token


def complete_password_reset(email: str, token: str, new_password: str) -> tuple[bool, str]:
    if len(new_password) < 6:
        return False, "New password must be at least 6 characters long."
    new_hash = hash_password(new_password)
    if db.reset_password_with_token(email, token, new_hash):
        return True, "Password updated! You can now log in with your new password."
    return False, "Invalid email or recovery token."
INNER_EOF

cat << 'INNER_EOF' > quiz_engine.py
import json
import secrets
from typing import Any

from groq import Groq

import database as db

FREE_GROQ_MODELS = [
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "qwen/qwen3-32b",
]


def generate_ai_quiz(
    api_key: str,
    quiz_topic: str,
    count: int,
    level: str,
    model: str = "openai/gpt-oss-20b",
) -> list[dict[str, Any]]:
    client = Groq(api_key=api_key)
    prompt = f"""Create {count} {level.lower()}-level multiple-choice quiz questions about: {quiz_topic}.
Return ONLY valid JSON matching this exact schema:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Exact matching string from options",
      "explanation": "Brief 1-2 sentence explanation"
    }}
  ]
}}"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a concise quiz generator that outputs strict JSON."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    raw_content = response.choices[0].message.content or "{}"
    data = json.loads(raw_content)
    questions = data.get("questions", [])

    cleaned: list[dict[str, Any]] = []
    for item in questions:
        options = item.get("options", [])
        answer = item.get("answer", "")
        if isinstance(options, list) and len(options) == 4 and answer in options:
            cleaned.append(
                {
                    "question": str(item.get("question", "")).strip(),
                    "options": [str(o).strip() for o in options],
                    "answer": str(answer).strip(),
                    "explanation": str(item.get("explanation", "")).strip(),
                }
            )
    if not cleaned:
        raise ValueError("The model returned no valid 4-option questions. Please try again.")
    return cleaned


def new_submission_nonce() -> str:
    return secrets.token_hex(12)


def grade_quiz(
    questions: list[dict[str, Any]],
    user_answers: dict[int, str],
    time_taken_seconds: int,
    time_limit_seconds: int,
    difficulty: str = "Medium",
) -> dict[str, Any]:
    total = len(questions)
    correct = 0
    snapshot: list[dict[str, Any]] = []

    for idx, q in enumerate(questions):
        correct_ans = q["answer"]
        picked = user_answers.get(idx)
        is_right = picked == correct_ans
        if is_right:
            correct += 1
        snapshot.append(
            {
                "question": q["question"],
                "options": q["options"],
                "selected_answer": picked if picked else "No answer selected",
                "correct_answer": correct_ans,
                "is_correct": is_right,
                "explanation": q.get("explanation", ""),
            }
        )

    incorrect = total - correct
    score_pct = (correct / total * 100.0) if total > 0 else 0.0

    pts_per_correct = int(db.get_setting("points_per_correct", "100"))
    speed_bonus_max = int(db.get_setting("speed_bonus_max", "50"))
    diff_multiplier = {"Easy": 1.0, "Medium": 1.25, "Hard": 1.5}.get(difficulty, 1.0)

    base_points = int(correct * pts_per_correct * diff_multiplier)
    speed_bonus = 0
    if correct > 0 and time_limit_seconds > 0 and time_taken_seconds < time_limit_seconds:
        remaining_ratio = max(0.0, (time_limit_seconds - time_taken_seconds) / time_limit_seconds)
        speed_bonus = int(speed_bonus_max * remaining_ratio * (correct / total))

    return {
        "total_questions": total,
        "correct_answers": correct,
        "incorrect_answers": incorrect,
        "score_percentage": round(score_pct, 2),
        "points_earned": base_points + speed_bonus,
        "time_taken_seconds": max(1, int(time_taken_seconds)),
        "snapshot": snapshot,
    }
INNER_EOF

cat << 'INNER_EOF' > pdf_exporter.py
from datetime import datetime
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _build_styles():
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "QuizTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "QuizSub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    q_style = ParagraphStyle(
        "QuestionText",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=10,
        spaceAfter=4,
    )
    opt_style = ParagraphStyle(
        "OptionText",
        parent=styles["Normal"],
        fontSize=10,
        leftIndent=16,
        textColor=colors.HexColor("#334155"),
        spaceAfter=2,
    )
    ans_style = ParagraphStyle(
        "AnswerText",
        parent=styles["Normal"],
        fontSize=9.5,
        leftIndent=16,
        textColor=colors.HexColor("#065F46"),
        spaceBefore=3,
        spaceAfter=8,
    )
    return title_style, subtitle_style, q_style, opt_style, ans_style


def generate_quiz_sheet_pdf(
    quiz_title: str,
    category: str,
    difficulty: str,
    questions: list[dict[str, Any]],
    include_answers: bool = True,
) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    title_style, subtitle_style, q_style, opt_style, ans_style = _build_styles()
    story = []

    story.append(Paragraph(escape(quiz_title), title_style))
    meta = f"Category: {escape(category)}  |  Difficulty: {escape(difficulty)}  |  Questions: {len(questions)}  |  Generated: {datetime.utcnow().strftime('%Y-%m-%d')}"
    story.append(Paragraph(meta, subtitle_style))

    letters = ["A", "B", "C", "D"]
    for idx, q in enumerate(questions, start=1):
        story.append(Paragraph(f"<b>Q{idx}.</b> {escape(q['question'])}", q_style))
        for opt_idx, opt in enumerate(q.get("options", [])):
            prefix = letters[opt_idx] if opt_idx < 4 else "-"
            story.append(Paragraph(f"{prefix}. {escape(str(opt))}", opt_style))
        if include_answers:
            ans = escape(str(q.get("answer", "")))
            exp = escape(str(q.get("explanation", "")))
            story.append(Paragraph(f"<b>Correct Answer:</b> {ans}<br/><i>Explanation:</i> {exp}", ans_style))
        else:
            story.append(Spacer(1, 8))

    doc.build(story)
    return buf.getvalue()


def generate_attempt_report_pdf(attempt: dict[str, Any], username: str) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    title_style, subtitle_style, q_style, opt_style, ans_style = _build_styles()
    story = []

    story.append(Paragraph("AI Quiz Platform — Performance Report", title_style))
    story.append(
        Paragraph(
            f"Quiz: <b>{escape(attempt['quiz_title'])}</b>  |  Candidate: <b>{escape(username)}</b>  |  Completed: {escape(attempt['completed_at'][:19].replace('T', ' '))} UTC",
            subtitle_style,
        )
    )

    mins, secs = divmod(int(attempt.get("time_taken_seconds", 0)), 60)
    summary_data = [
        ["Score Percentage", "Correct / Total", "Incorrect", "Points Earned", "Time Taken"],
        [
            f"{attempt['score_percentage']:.1f}%",
            f"{attempt['correct_answers']} / {attempt['total_questions']}",
            str(attempt["incorrect_answers"]),
            f"+{attempt.get('points_earned', 0)} pts",
            f"{mins}m {secs}s",
        ],
    ]
    table = Table(summary_data, colWidths=[1.35 * inch, 1.35 * inch, 1.1 * inch, 1.35 * inch, 1.35 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9.5),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 11),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 16))

    snapshot = attempt.get("answers_snapshot", [])
    for idx, item in enumerate(snapshot, start=1):
        status = "CORRECT" if item.get("is_correct") else "INCORRECT"
        story.append(Paragraph(f"<b>Q{idx}.</b> {escape(item['question'])} <i>[{status}]</i>", q_style))
        story.append(Paragraph(f"Your Answer: {escape(str(item.get('selected_answer', '')))}", opt_style))
        story.append(
            Paragraph(
                f"<b>Correct Answer:</b> {escape(str(item.get('correct_answer', '')))}<br/><i>Explanation:</i> {escape(str(item.get('explanation', '')))}",
                ans_style,
            )
        )

    doc.build(story)
    return buf.getvalue()
INNER_EOF

cat << 'INNER_EOF' > ui_components.py
import streamlit as st
import streamlit.components.v1 as components


def inject_dark_theme_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg-primary: #0B0F19;
            --bg-card: #131A2B;
            --bg-card-hover: #1A233A;
            --border-subtle: rgba(148, 163, 184, 0.16);
            --accent-primary: #6366F1;
            --accent-secondary: #8B5CF6;
            --accent-emerald: #10B981;
            --text-primary: #F8FAFC;
            --text-muted: #94A3B8;
        }

        .stApp {
            background: radial-gradient(circle at 15% 0%, #17203B 0%, #0B0F19 48%, #080B12 100%);
            color: var(--text-primary);
        }

        [data-testid="stSidebar"] {
            background-color: #0E1424;
            border-right: 1px solid var(--border-subtle);
        }

        .hero-box {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.22) 0%, rgba(139, 92, 246, 0.14) 55%, rgba(16, 185, 129, 0.10) 100%);
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 18px;
            padding: 2.2rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(99, 102, 241, 0.25);
            color: #C7D2FE;
            border: 1px solid rgba(99, 102, 241, 0.45);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            margin-bottom: 0.75rem;
        }
        .hero-title {
            font-size: 2.35rem;
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 0.65rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #C7D2FE 60%, #6EE7B7 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            color: #CBD5E1;
            font-size: 1.05rem;
            line-height: 1.6;
            max-width: 720px;
            margin: 0;
        }

        .stat-card {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            border-color: rgba(99, 102, 241, 0.5);
        }
        .stat-label {
            color: var(--text-muted);
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.3rem;
        }
        .stat-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #F8FAFC;
        }

        .quiz-card {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.2rem;
            margin-bottom: 0.8rem;
            transition: all 0.2s ease;
        }
        .quiz-card:hover {
            background: var(--bg-card-hover);
            border-color: rgba(99, 102, 241, 0.55);
        }
        .quiz-card-title {
            font-size: 1.12rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.35rem;
        }
        .quiz-card-desc {
            font-size: 0.9rem;
            color: #94A3B8;
            margin-bottom: 0.7rem;
        }

        .pill {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 6px;
        }
        .pill-easy { background: rgba(16, 185, 129, 0.16); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.35); }
        .pill-medium { background: rgba(245, 158, 11, 0.16); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.35); }
        .pill-hard { background: rgba(239, 68, 68, 0.16); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.35); }
        .pill-cat { background: rgba(99, 102, 241, 0.18); color: #C7D2FE; border: 1px solid rgba(99, 102, 241, 0.35); }

        .badge-card {
            background: linear-gradient(145deg, #161F33, #111827);
            border: 1px solid rgba(250, 204, 21, 0.35);
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.6rem;
        }

        .platform-footer {
            margin-top: 3rem;
            padding: 1.5rem 1rem;
            border-top: 1px solid var(--border-subtle);
            text-align: center;
            color: #64748B;
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f"<div style='color:#6EE7B7;font-size:0.78rem;margin-top:4px;'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def difficulty_pill_html(difficulty: str) -> str:
    cls = {"Easy": "pill-easy", "Medium": "pill-medium", "Hard": "pill-hard"}.get(difficulty, "pill-medium")
    return f"<span class='pill {cls}'>{difficulty}</span>"


def render_live_timer(remaining_seconds: int, total_seconds: int) -> None:
    components.html(
        f"""
        <div id="timer-wrap" style="
            font-family: Inter, system-ui, sans-serif;
            background: #131A2B;
            border: 1px solid rgba(99, 102, 241, 0.45);
            border-radius: 12px;
            padding: 12px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #F8FAFC;
        ">
            <div>
                <span style="font-size: 12px; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Time Remaining</span>
                <div id="clock" style="font-size: 24px; font-weight: 800; color: #6EE7B7;">--:--</div>
            </div>
            <div id="warn-msg" style="font-size: 13px; font-weight: 600; color: #94A3B8;">
                Stay focused — quiz auto-submits at 00:00
            </div>
        </div>
        <script>
            let rem = {max(0, int(remaining_seconds))};
            const total = {max(1, int(total_seconds))};
            const clockEl = document.getElementById("clock");
            const warnEl = document.getElementById("warn-msg");
            const wrapEl = document.getElementById("timer-wrap");

            function fmt(s) {{
                const m = Math.floor(s / 60);
                const sec = s % 60;
                return String(m).padStart(2, '0') + ":" + String(sec).padStart(2, '0');
            }}

            function tick() {{
                clockEl.textContent = fmt(rem);
                if (rem <= 30 && rem > 0) {{
                    clockEl.style.color = "#FCA5A5";
                    wrapEl.style.borderColor = "#EF4444";
                    warnEl.style.color = "#FCA5A5";
                    warnEl.textContent = "⚠️ Hurry! Less than 30 seconds left!";
                }} else if (rem <= Math.floor(total * 0.25) && rem > 0) {{
                    clockEl.style.color = "#FCD34D";
                    warnEl.style.color = "#FCD34D";
                    warnEl.textContent = "⏳ Time is running low!";
                }}
                if (rem <= 0) {{
                    clockEl.textContent = "00:00";
                    warnEl.textContent = "⏰ Time expired! Submitting your quiz...";
                    const buttons = window.parent.document.querySelectorAll('button');
                    for (const btn of buttons) {{
                        if (btn.innerText && btn.innerText.includes("Submit Quiz")) {{
                            btn.click();
                            break;
                        }}
                    }}
                    return;
                }}
                rem -= 1;
                setTimeout(tick, 1000);
            }}
            tick();
        </script>
        """,
        height=82,
    )


def render_footer() -> None:
    st.markdown(
        """
        <div class="platform-footer">
            <strong>AI Quiz Generator &amp; Management Platform</strong> &bull; Powered by Groq Free-Tier LLMs &amp; Streamlit<br/>
            Challenge Your Knowledge &bull; Track Progress &bull; Compete on the Global Leaderboard
        </div>
        """,
        unsafe_allow_html=True,
    )
INNER_EOF

cat << 'INNER_EOF' > app.py
import os
import time
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import auth
import database as db
import pdf_exporter
import quiz_engine
import ui_components as ui

load_dotenv()

st.set_page_config(
    page_title="AI Quiz Generator | Challenge Your Knowledge",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db(seed_admin_hash=auth.hash_password("Admin@123"))
ui.inject_dark_theme_css()

st.session_state.setdefault("authenticated", False)
st.session_state.setdefault("current_user", None)
st.session_state.setdefault("nav_page", "Home")
st.session_state.setdefault("active_quiz", None)
st.session_state.setdefault("quiz_start_ts", None)
st.session_state.setdefault("quiz_nonce", None)
st.session_state.setdefault("last_result", None)


def navigate_to(page_name: str) -> None:
    st.session_state["nav_page"] = page_name
    st.rerun()


def start_quiz_session(quiz_payload: dict) -> None:
    st.session_state["active_quiz"] = quiz_payload
    st.session_state["quiz_start_ts"] = time.time()
    st.session_state["quiz_nonce"] = quiz_engine.new_submission_nonce()
    st.session_state["last_result"] = None
    st.session_state["nav_page"] = "Take Quiz"
    st.rerun()


user = auth.refresh_current_user()

with st.sidebar:
    st.markdown("## 🧠 AI Quiz Platform")
    if user:
        st.success(f"Signed in as **{user['username']}** ({user['role'].upper()})")
    else:
        st.caption("Guest Mode — Sign in to save history & climb the leaderboard")

    nav_options = ["Home", "AI Quiz Generator", "Leaderboard"]
    if user:
        nav_options.extend(["My Dashboard & History", "Profile Settings"])
        if user["role"] == "admin":
            nav_options.append("Admin Panel")
    else:
        nav_options.append("Login / Register")

    if st.session_state.get("active_quiz"):
        nav_options.insert(1, "Take Quiz")

    current_nav = st.session_state["nav_page"]
    if current_nav not in nav_options:
        current_nav = "Home"

    selected_nav = st.radio("Navigation", options=nav_options, index=nav_options.index(current_nav))
    if selected_nav != st.session_state["nav_page"]:
        st.session_state["nav_page"] = selected_nav
        st.rerun()

    st.divider()
    st.markdown("#### ⚡ Groq AI Settings")
    default_groq = os.getenv("GROQ_API_KEY", "")
    if not default_groq and "GROQ_API_KEY" in st.secrets:
        default_groq = st.secrets["GROQ_API_KEY"]
    if not default_groq:
        default_groq = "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"

    groq_api_key = st.text_input(
        "Groq API Key",
        value=st.session_state.get("groq_api_key") or default_groq,
        type="password",
        help="Free API key from console.groq.com",
    )
    st.session_state["groq_api_key"] = groq_api_key

    selected_model = st.selectbox(
        "Free-Tier Model",
        options=quiz_engine.FREE_GROQ_MODELS,
        index=0,
    )
    st.session_state["groq_model"] = selected_model

    if user:
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            auth.logout_session()
            st.session_state["nav_page"] = "Home"
            st.rerun()


def render_home_page() -> None:
    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-badge">AI-POWERED QUIZ MANAGEMENT PLATFORM</div>
            <h1 class="hero-title">Challenge Your Knowledge</h1>
            <p class="hero-subtitle">
                Generate custom AI quizzes in seconds with Groq LLMs, race against configurable countdown timers,
                export printable PDF study reports, and compete on the global leaderboard.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.2, 1.2, 2.6])
    with cta1:
        if st.button("🚀 Start AI Quiz Generator", type="primary", use_container_width=True):
            navigate_to("AI Quiz Generator")
    with cta2:
        if not user:
            if st.button("🔐 Login / Register", use_container_width=True):
                navigate_to("Login / Register")
        else:
            if st.button("📊 My Dashboard", use_container_width=True):
                navigate_to("My Dashboard & History")

    st.write("")
    stats = db.get_platform_stats()
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        ui.render_stat_card("Total Quizzes", str(stats["total_quizzes"]), "Curated & AI-Generated")
    with s2:
        ui.render_stat_card("Registered Users", str(stats["total_users"]), f"{stats['active_users']} active")
    with s3:
        ui.render_stat_card("Quiz Attempts", str(stats["total_attempts"]), "Tracked globally")
    with s4:
        ui.render_stat_card("Avg Platform Score", f"{stats['average_score']}%", "Across all submissions")

    st.divider()
    st.subheader("🔍 Explore Quizzes")

    f1, f2, f3 = st.columns([2.2, 1.2, 1.2])
    with f1:
        search_q = st.text_input("Search by title, topic, or keyword", placeholder="e.g., Python, AI, Geography...")
    with f2:
        categories = ["All"] + db.get_distinct_categories()
        cat_filter = st.selectbox("Category", categories)
    with f3:
        diff_filter = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])

    all_quizzes = db.get_quizzes(search=search_q, category=cat_filter, difficulty=diff_filter)

    tab_featured, tab_popular, tab_latest = st.tabs(["⭐ Featured Quizzes", "🔥 Popular Quizzes", "🆕 Latest Quizzes"])

    def render_quiz_grid(quiz_list: list[dict], key_prefix: str) -> None:
        if not quiz_list:
            st.info("No quizzes match your current filters. Try generating one with the AI Quiz Generator!")
            return
        cols = st.columns(2)
        for idx, qz in enumerate(quiz_list):
            with cols[idx % 2]:
                mins = max(1, qz["time_limit_seconds"] // 60)
                st.markdown(
                    f"""
                    <div class="quiz-card">
                        <div class="quiz-card-title">{qz['title']}</div>
                        <div class="quiz-card-desc">{qz['description'] or 'Test your mastery in this timed challenge.'}</div>
                        <div>
                            <span class="pill pill-cat">{qz['category']}</span>
                            {ui.difficulty_pill_html(qz['difficulty'])}
                            <span style="color:#94A3B8;font-size:0.8rem;">❓ {qz['question_count']} Qs &bull; ⏱️ {mins}m &bull; 🎯 {qz['attempt_count']} plays</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("▶ Start Quiz", key=f"{key_prefix}_start_{qz['id']}", use_container_width=True):
                        full_quiz = db.get_quiz_with_questions(qz["id"])
                        if full_quiz and full_quiz["questions"]:
                            start_quiz_session(full_quiz)
                        else:
                            st.warning("This quiz has no questions yet.")
                with b2:
                    full_quiz = db.get_quiz_with_questions(qz["id"])
                    if full_quiz and full_quiz["questions"]:
                        pdf_bytes = pdf_exporter.generate_quiz_sheet_pdf(
                            full_quiz["title"],
                            full_quiz["category"],
                            full_quiz["difficulty"],
                            full_quiz["questions"],
                            include_answers=False,
                        )
                        st.download_button(
                            "📄 Worksheet PDF",
                            data=pdf_bytes,
                            file_name=f"{qz['title'].lower().replace(' ', '_')}_worksheet.pdf",
                            mime="application/pdf",
                            key=f"{key_prefix}_pdf_{qz['id']}",
                            use_container_width=True,
                        )

    with tab_featured:
        featured = [q for q in all_quizzes if q["is_featured"] == 1] or all_quizzes[:4]
        render_quiz_grid(featured, "feat")

    with tab_popular:
        popular = sorted(all_quizzes, key=lambda x: x["attempt_count"], reverse=True)
        render_quiz_grid(popular, "pop")

    with tab_latest:
        latest = sorted(all_quizzes, key=lambda x: x["created_at"], reverse=True)
        render_quiz_grid(latest, "lat")

    st.divider()
    st.subheader("🏆 Top Leaderboard Preview")
    leaders = db.get_leaderboard(period="All-Time", limit=5)
    if leaders:
        df_lead = pd.DataFrame(leaders)[["username", "total_points", "quizzes_completed", "average_score", "badge_count"]]
        df_lead.index = range(1, len(df_lead) + 1)
        df_lead.columns = ["Player", "Total Points", "Quizzes Completed", "Avg Score (%)", "Badges"]
        st.dataframe(df_lead, use_container_width=True)
    else:
        st.info("No ranked attempts yet. Complete a quiz while logged in to claim #1!")

    ui.render_footer()


def render_ai_generator_page() -> None:
    st.title("🧠 AI Quiz Generator")
    st.caption("Generate custom multiple-choice quizzes using Groq's free-tier models, play timed, save to library, or export as PDF.")

    if not st.session_state.get("groq_api_key"):
        st.warning("Enter your `GROQ_API_KEY` in the left sidebar (or `.env`) to generate AI quizzes.")
        return

    with st.form("ai_gen_form"):
        topic = st.text_input("Quiz Topic", placeholder="e.g., Python decorators, World War II, Photosynthesis")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            num_questions = st.slider("Questions", min_value=1, max_value=15, value=5)
        with c2:
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
        with c3:
            category = st.text_input("Category", value="AI Generated")
        with c4:
            default_mins = max(1, int(db.get_setting("default_time_limit", "300")) // 60)
            time_limit_mins = st.number_input("Time Limit (mins)", min_value=1, max_value=60, value=default_mins)

        save_to_library = st.checkbox("Publish quiz to public Quiz Library", value=True)
        submitted = st.form_submit_button("✨ Generate Quiz", type="primary")

    if submitted:
        if not topic.strip():
            st.warning("Please enter a quiz topic first.")
        else:
            with st.spinner("Generating questions via Groq..."):
                try:
                    questions = quiz_engine.generate_ai_quiz(
                        api_key=st.session_state["groq_api_key"],
                        quiz_topic=topic.strip(),
                        count=num_questions,
                        level=difficulty,
                        model=st.session_state.get("groq_model", "openai/gpt-oss-20b"),
                    )
                    quiz_title = f"{topic.strip().title()} Quiz"
                    saved_id = None
                    if save_to_library:
                        saved_id = db.save_quiz_to_db(
                            title=quiz_title,
                            description=f"AI-generated {difficulty} quiz covering {topic.strip()}.",
                            category=category.strip() or "AI Generated",
                            difficulty=difficulty,
                            time_limit_seconds=int(time_limit_mins) * 60,
                            questions=questions,
                            created_by=user["id"] if user else None,
                            is_featured=0,
                            is_public=1,
                        )
                    st.session_state["generated_preview"] = {
                        "id": saved_id,
                        "title": quiz_title,
                        "category": category.strip() or "AI Generated",
                        "difficulty": difficulty,
                        "time_limit_seconds": int(time_limit_mins) * 60,
                        "questions": questions,
                    }
                    st.success(f"Generated {len(questions)} questions for **{quiz_title}**!")
                except Exception as exc:
                    st.error(f"Could not generate quiz: {exc}")

    preview = st.session_state.get("generated_preview")
    if preview:
        st.divider()
        st.subheader(f"Ready: {preview['title']}")
        a1, a2, a3 = st.columns(3)
        with a1:
            if st.button("⏱️ Start Timed Quiz Now", type="primary", use_container_width=True):
                start_quiz_session(preview)
        with a2:
            pdf_with_ans = pdf_exporter.generate_quiz_sheet_pdf(
                preview["title"],
                preview["category"],
                preview["difficulty"],
                preview["questions"],
                include_answers=True,
            )
            st.download_button(
                "📥 Download PDF (With Answers)",
                data=pdf_with_ans,
                file_name=f"{preview['title'].lower().replace(' ', '_')}_answer_key.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        with a3:
            pdf_blank = pdf_exporter.generate_quiz_sheet_pdf(
                preview["title"],
                preview["category"],
                preview["difficulty"],
                preview["questions"],
                include_answers=False,
            )
            st.download_button(
                "📄 Download PDF (Blank Sheet)",
                data=pdf_blank,
                file_name=f"{preview['title'].lower().replace(' ', '_')}_blank.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        with st.expander("Preview Generated Questions"):
            for i, q in enumerate(preview["questions"], 1):
                st.markdown(f"**Q{i}. {q['question']}**")
                for opt in q["options"]:
                    st.write(f"- {opt}")
                st.caption(f"Answer: {q['answer']} — {q.get('explanation', '')}")

    ui.render_footer()


def render_take_quiz_page() -> None:
    quiz = st.session_state.get("active_quiz")
    if not quiz:
        st.info("Select a quiz from the Homepage or generate one first.")
        return

    st.title(f"📝 {quiz['title']}")
    st.markdown(
        f"<span class='pill pill-cat'>{quiz.get('category', 'General')}</span> {ui.difficulty_pill_html(quiz.get('difficulty', 'Medium'))}",
        unsafe_allow_html=True,
    )

    if not user:
        st.warning("Guest Mode: You can take this quiz, but **log in or register** to save history, earn points, and appear on the leaderboard.")

    time_limit = int(quiz.get("time_limit_seconds", 300))
    start_ts = st.session_state.get("quiz_start_ts") or time.time()
    elapsed = int(time.time() - start_ts)
    remaining = max(0, time_limit - elapsed)

    if not st.session_state.get("last_result"):
        ui.render_live_timer(remaining_seconds=remaining, total_seconds=time_limit)

    questions = quiz.get("questions", [])
    user_answers: dict[int, str] = {}

    for idx, item in enumerate(questions):
        st.markdown(f"**Q{idx + 1}. {item['question']}**")
        user_answers[idx] = st.radio(
            f"Select answer for Q{idx + 1}",
            options=item["options"],
            index=None,
            key=f"active_q_{st.session_state['quiz_nonce']}_{idx}",
            label_visibility="collapsed",
        )
        st.write("")

    col_sub, col_cancel = st.columns([2, 1])
    with col_sub:
        submit_clicked = st.button("✅ Submit Quiz", type="primary", use_container_width=True)
    with col_cancel:
        if st.button("✖ Exit Quiz", use_container_width=True):
            st.session_state["active_quiz"] = None
            st.session_state["last_result"] = None
            navigate_to("Home")

    if (submit_clicked or remaining == 0) and not st.session_state.get("last_result"):
        final_elapsed = int(time.time() - start_ts)
        timed_out = final_elapsed > time_limit
        graded = quiz_engine.grade_quiz(
            questions=questions,
            user_answers=user_answers,
            time_taken_seconds=min(final_elapsed, time_limit) if timed_out else final_elapsed,
            time_limit_seconds=time_limit,
            difficulty=quiz.get("difficulty", "Medium"),
        )
        graded["timed_out"] = timed_out
        graded["quiz_title"] = quiz["title"]
        graded["completed_at"] = datetime.utcnow().isoformat()
        graded["unlocked_badges"] = []

        if user and st.session_state.get("quiz_nonce"):
            _, badges = db.record_quiz_attempt(
                user_id=user["id"],
                quiz_id=quiz.get("id"),
                quiz_title=quiz["title"],
                total_questions=graded["total_questions"],
                correct_answers=graded["correct_answers"],
                incorrect_answers=graded["incorrect_answers"],
                score_percentage=graded["score_percentage"],
                points_earned=graded["points_earned"],
                time_taken_seconds=graded["time_taken_seconds"],
                time_limit_seconds=time_limit,
                timed_out=timed_out,
                answers_snapshot=graded["snapshot"],
            )
            graded["unlocked_badges"] = badges
            st.session_state["quiz_nonce"] = None

        st.session_state["last_result"] = graded
        st.rerun()

    result = st.session_state.get("last_result")
    if result:
        st.divider()
        st.subheader("🎉 Quiz Performance Summary")
        if result["timed_out"]:
            st.warning("Time expired! Your quiz was automatically submitted.")
        for b in result.get("unlocked_badges", []):
            st.toast(f"🏅 Achievement Unlocked: {b}!", icon="🏅")
            st.success(f"🏅 New Badge Unlocked: **{b}**")

        r1, r2, r3, r4 = st.columns(4)
        mins, secs = divmod(result["time_taken_seconds"], 60)
        with r1:
            ui.render_stat_card("Score", f"{result['score_percentage']:.1f}%")
        with r2:
            ui.render_stat_card("Correct", f"{result['correct_answers']} / {result['total_questions']}")
        with r3:
            ui.render_stat_card("Points Earned", f"+{result['points_earned']}")
        with r4:
            ui.render_stat_card("Time Taken", f"{mins}m {secs}s")

        report_pdf = pdf_exporter.generate_attempt_report_pdf(
            {
                "quiz_title": result["quiz_title"],
                "completed_at": result["completed_at"],
                "score_percentage": result["score_percentage"],
                "correct_answers": result["correct_answers"],
                "total_questions": result["total_questions"],
                "incorrect_answers": result["incorrect_answers"],
                "points_earned": result["points_earned"],
                "time_taken_seconds": result["time_taken_seconds"],
                "answers_snapshot": result["snapshot"],
            },
            username=user["username"] if user else "Guest User",
        )
        st.download_button(
            "📥 Download Performance Report (PDF)",
            data=report_pdf,
            file_name=f"{result['quiz_title'].lower().replace(' ', '_')}_report.pdf",
            mime="application/pdf",
            type="primary",
        )

        st.subheader("Detailed Answer Review")
        for idx, item in enumerate(result["snapshot"], 1):
            if item["is_correct"]:
                st.success(f"**Q{idx}. {item['question']}**\n\nYour Answer: **{item['selected_answer']}** ✅\n\n_{item['explanation']}_")
            else:
                st.error(
                    f"**Q{idx}. {item['question']}**\n\nYour Answer: **{item['selected_answer']}** ❌ | Correct Answer: **{item['correct_answer']}**\n\n_{item['explanation']}_"
                )


def render_auth_page() -> None:
    st.title("🔐 Account Access")
    tab_login, tab_reg, tab_reset = st.tabs(["Login", "Create Account", "Forgot Password"])

    with tab_login:
        with st.form("login_form"):
            ident = st.text_input("Username or Email")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary"):
                ok, msg, u = auth.authenticate_user(ident, pw)
                if ok and u:
                    auth.login_session(u)
                    st.success(msg)
                    navigate_to("My Dashboard & History")
                else:
                    st.error(msg)
        st.caption("Default Demo Admin Credentials: `admin` / `Admin@123`")

    with tab_reg:
        with st.form("register_form"):
            full_name = st.text_input("Full Name")
            username = st.text_input("Username (letters, numbers, underscores)")
            email = st.text_input("Email Address")
            pw1 = st.text_input("Password (min 6 characters)", type="password")
            pw2 = st.text_input("Confirm Password", type="password")
            if st.form_submit_button("Create Account", type="primary"):
                if pw1 != pw2:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = auth.register_user(username, email, pw1, full_name)
                    if ok:
                        st.success(msg + " Please switch to the Login tab.")
                    else:
                        st.error(msg)

    with tab_reset:
        st.markdown("#### Step 1: Request a Recovery Token")
        with st.form("req_reset_form"):
            reset_email = st.text_input("Registered Email Address")
            if st.form_submit_button("Generate Recovery Token"):
                ok, token_or_msg = auth.initiate_password_reset(reset_email)
                if ok:
                    st.info(f"Your password recovery token is: **`{token_or_msg}`** (Use this below to set a new password).")
                else:
                    st.error(token_or_msg)

        st.markdown("#### Step 2: Set New Password")
        with st.form("complete_reset_form"):
            conf_email = st.text_input("Email Address")
            token_in = st.text_input("Recovery Token")
            new_pw = st.text_input("New Password", type="password")
            if st.form_submit_button("Reset Password", type="primary"):
                ok, msg = auth.complete_password_reset(conf_email, token_in, new_pw)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


def render_user_dashboard_page() -> None:
    if not user:
        navigate_to("Login / Register")
        return

    st.title(f"📊 {user['full_name'] or user['username']}'s Dashboard")
    attempts = db.get_user_attempts(user["id"])
    badges = db.get_user_achievements(user["id"])

    total_taken = len(attempts)
    avg_score = round(sum(a["score_percentage"] for a in attempts) / total_taken, 1) if total_taken else 0.0
    total_points = sum(a["points_earned"] for a in attempts)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        ui.render_stat_card("Quizzes Completed", str(total_taken))
    with c2:
        ui.render_stat_card("Average Score", f"{avg_score}%")
    with c3:
        ui.render_stat_card("Career Points", f"{total_points:,}")
    with c4:
        ui.render_stat_card("Badges Earned", str(len(badges)))

    if attempts:
        st.subheader("📈 Score Progression")
        chart_df = pd.DataFrame(reversed(attempts))[["completed_at", "score_percentage", "quiz_title"]]
        chart_df["Attempt"] = range(1, len(chart_df) + 1)
        st.line_chart(chart_df.set_index("Attempt")["score_percentage"], height=220)

    tab_hist, tab_badges = st.tabs(["📜 Quiz History & Review", "🏅 Achievements & Badges"])

    with tab_hist:
        if not attempts:
            st.info("You haven't completed any quizzes yet. Head to the Homepage or AI Quiz Generator to start!")
        else:
            hc1, hc2, hc3 = st.columns([2, 1, 1])
            with hc1:
                hist_search = st.text_input("Filter history by quiz title", key="hist_search")
            with hc2:
                min_score = st.slider("Minimum Score (%)", 0, 100, 0)
            with hc3:
                sort_by = st.selectbox("Sort By", ["Newest First", "Highest Score", "Fastest Time"])

            filtered = [
                a
                for a in attempts
                if hist_search.strip().lower() in a["quiz_title"].lower() and a["score_percentage"] >= min_score
            ]
            if sort_by == "Highest Score":
                filtered.sort(key=lambda x: x["score_percentage"], reverse=True)
            elif sort_by == "Fastest Time":
                filtered.sort(key=lambda x: x["time_taken_seconds"])

            for att in filtered:
                mins, secs = divmod(att["time_taken_seconds"], 60)
                dt_label = att["completed_at"][:16].replace("T", " ")
                with st.expander(
                    f"{att['quiz_title']} — {att['score_percentage']:.1f}% ({att['correct_answers']}/{att['total_questions']}) | {dt_label} UTC"
                ):
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Correct", att["correct_answers"])
                    m2.metric("Incorrect", att["incorrect_answers"])
                    m3.metric("Time Taken", f"{mins}m {secs}s")
                    m4.metric("Points", f"+{att['points_earned']}")

                    pdf_data = pdf_exporter.generate_attempt_report_pdf(att, user["username"])
                    st.download_button(
                        "📥 Download Attempt PDF Report",
                        data=pdf_data,
                        file_name=f"attempt_{att['id']}_{att['quiz_title'].lower().replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        key=f"dl_att_{att['id']}",
                    )

                    for idx, q_item in enumerate(att["answers_snapshot"], 1):
                        icon = "✅" if q_item["is_correct"] else "❌"
                        st.markdown(
                            f"**Q{idx}. {q_item['question']}** {icon}\n"
                            f"- Your Answer: `{q_item['selected_answer']}` | Correct: `{q_item['correct_answer']}`\n"
                            f"- _{q_item.get('explanation', '')}_"
                        )

    with tab_badges:
        if not badges:
            st.info("Complete quizzes with high accuracy and speed to unlock achievement badges!")
        else:
            b_cols = st.columns(2)
            for idx, b in enumerate(badges):
                with b_cols[idx % 2]:
                    st.markdown(
                        f"""
                        <div class="badge-card">
                            <div style="font-weight:700;color:#FDE047;font-size:1.05rem;">🏅 {b['badge_title']}</div>
                            <div style="color:#CBD5E1;font-size:0.88rem;margin-top:4px;">{b['badge_description']}</div>
                            <div style="color:#64748B;font-size:0.75rem;margin-top:6px;">Unlocked: {b['awarded_at'][:10]}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )


def render_profile_page() -> None:
    if not user:
        navigate_to("Login / Register")
        return

    st.title("👤 Profile Management")
    col_av, col_form = st.columns([1, 2.5])
    with col_av:
        avatar = user.get("avatar_url") or f"https://api.dicebear.com/7.x/identicon/svg?seed={user['username']}"
        st.image(avatar, width=140)
        st.markdown(f"**@{user['username']}**")
        st.caption(f"Role: {user['role'].upper()}")

    with col_form:
        with st.form("profile_update_form"):
            full_name = st.text_input("Full Name", value=user.get("full_name", ""))
            email = st.text_input("Email Address", value=user.get("email", ""))
            avatar_url = st.text_input("Profile Picture URL (optional)", value=user.get("avatar_url", ""))
            bio = st.text_area("Short Bio", value=user.get("bio", ""))
            if st.form_submit_button("Save Profile Changes", type="primary"):
                ok, msg = db.update_user_profile(user["id"], full_name, email, bio, avatar_url)
                if ok:
                    auth.refresh_current_user()
                    st.success(msg)
                else:
                    st.error(msg)


def render_leaderboard_page() -> None:
    st.title("🏆 Global Leaderboard")
    period = st.radio("Ranking Period", ["All-Time", "Monthly", "Weekly"], horizontal=True)
    rows = db.get_leaderboard(period=period, limit=50)

    if not rows:
        st.info(f"No quiz completions recorded for {period} yet.")
        return

    top3 = rows[:3]
    medals = ["🥇 1st Place", "🥈 2nd Place", "🥉 3rd Place"]
    cols = st.columns(len(top3))
    for i, player in enumerate(top3):
        with cols[i]:
            ui.render_stat_card(
                medals[i],
                player["username"],
                f"{player['total_points']:,} pts • {player['average_score']}% avg ({player['quizzes_completed']} quizzes)",
            )

    st.write("")
    df = pd.DataFrame(rows)[["username", "total_points", "quizzes_completed", "average_score", "badge_count"]]
    df.index = range(1, len(df) + 1)
    df.columns = ["Username", "Total Points", "Quizzes Completed", "Average Score (%)", "Badges"]
    st.dataframe(df, use_container_width=True)


def render_admin_panel() -> None:
    if not auth.is_admin():
        st.error("Access Denied: Administrator privileges are required.")
        return

    st.title("🛡️ Admin Control Panel")
    stats = db.get_platform_stats()

    a1, a2, a3, a4, a5 = st.columns(5)
    with a1:
        ui.render_stat_card("Total Users", str(stats["total_users"]))
    with a2:
        ui.render_stat_card("Active Users", str(stats["active_users"]))
    with a3:
        ui.render_stat_card("Total Quizzes", str(stats["total_quizzes"]))
    with a4:
        ui.render_stat_card("Total Attempts", str(stats["total_attempts"]))
    with a5:
        ui.render_stat_card("Avg Score", f"{stats['average_score']}%")

    st.write("")
    t_users, t_quizzes, t_history, t_settings = st.tabs(
        ["👥 Manage Users", "📚 Manage Quizzes", "📊 All User History", "⚙️ Leaderboard & Settings"]
    )

    with t_users:
        users_list = db.get_all_users()
        st.dataframe(
            pd.DataFrame(users_list)[
                ["id", "username", "email", "role", "is_active", "quizzes_completed", "total_points", "average_score"]
            ],
            use_container_width=True,
        )
        st.markdown("#### Edit / Activate / Delete User")
        user_map = {f"{u['id']} — {u['username']} ({u['role']})": u for u in users_list}
        sel_u_label = st.selectbox("Select User", list(user_map.keys()))
        target_u = user_map[sel_u_label]

        with st.form("admin_edit_user_form"):
            new_fname = st.text_input("Full Name", value=target_u["full_name"])
            new_role = st.selectbox("Role", ["user", "admin"], index=0 if target_u["role"] == "user" else 1)
            new_active = st.checkbox("Account Active", value=bool(target_u["is_active"]))
            c_save, c_del = st.columns(2)
            with c_save:
                if st.form_submit_button("Update User", type="primary"):
                    db.admin_update_user(target_u["id"], new_role, 1 if new_active else 0, new_fname)
                    st.success("User updated.")
                    st.rerun()
            with c_del:
                if st.form_submit_button("Delete User"):
                    if target_u["id"] == user["id"]:
                        st.error("You cannot delete your own active admin account.")
                    else:
                        db.admin_delete_user(target_u["id"])
                        st.warning("User deleted.")
                        st.rerun()

    with t_quizzes:
        quizzes_all = db.get_quizzes(include_private=True)
        if quizzes_all:
            st.dataframe(
                pd.DataFrame(quizzes_all)[
                    ["id", "title", "category", "difficulty", "time_limit_seconds", "question_count", "attempt_count", "is_featured", "is_public"]
                ],
                use_container_width=True,
            )
            q_map = {f"{q['id']} — {q['title']}": q for q in quizzes_all}
            sel_q_label = st.selectbox("Select Quiz to Configure", list(q_map.keys()))
            target_q = q_map[sel_q_label]

            with st.form("admin_edit_quiz_form"):
                q_title = st.text_input("Quiz Title", value=target_q["title"])
                qc1, qc2, qc3 = st.columns(3)
                with qc1:
                    q_cat = st.text_input("Category", value=target_q["category"])
                with qc2:
                    q_diff = st.selectbox(
                        "Difficulty",
                        ["Easy", "Medium", "Hard"],
                        index=["Easy", "Medium", "Hard"].index(target_q["difficulty"]),
                    )
                with qc3:
                    q_time = st.number_input(
                        "Time Limit (seconds)",
                        min_value=30,
                        max_value=7200,
                        value=int(target_q["time_limit_seconds"]),
                    )
                q_feat = st.checkbox("Featured on Homepage", value=bool(target_q["is_featured"]))
                q_pub = st.checkbox("Publicly Visible", value=bool(target_q["is_public"]))

                b_upd, b_rem = st.columns(2)
                with b_upd:
                    if st.form_submit_button("Save Quiz Settings", type="primary"):
                        db.update_quiz_metadata(
                            target_q["id"],
                            q_title,
                            q_cat,
                            q_diff,
                            int(q_time),
                            1 if q_feat else 0,
                            1 if q_pub else 0,
                        )
                        st.success("Quiz updated.")
                        st.rerun()
                with b_rem:
                    if st.form_submit_button("Delete Quiz"):
                        db.delete_quiz(target_q["id"])
                        st.warning("Quiz deleted.")
                        st.rerun()

    with t_history:
        all_att = db.get_all_attempts_admin(limit=200)
        if all_att:
            df_att = pd.DataFrame(all_att)[
                ["id", "username", "quiz_title", "score_percentage", "correct_answers", "total_questions", "points_earned", "time_taken_seconds", "completed_at"]
            ]
            st.dataframe(df_att, use_container_width=True)
        else:
            st.info("No quiz attempts recorded yet.")

    with t_settings:
        with st.form("platform_settings_form"):
            def_tl = st.number_input(
                "Default Quiz Timer (seconds)",
                min_value=30,
                max_value=7200,
                value=int(db.get_setting("default_time_limit", "300")),
            )
            pts_c = st.number_input(
                "Base Points per Correct Answer",
                min_value=10,
                max_value=1000,
                value=int(db.get_setting("points_per_correct", "100")),
            )
            spd_b = st.number_input(
                "Max Speed Bonus Points",
                min_value=0,
                max_value=500,
                value=int(db.get_setting("speed_bonus_max", "50")),
            )
            allow_reg = st.checkbox(
                "Allow Public User Registration",
                value=db.get_setting("allow_public_registration", "1") == "1",
            )
            if st.form_submit_button("Save Platform Settings", type="primary"):
                db.set_setting("default_time_limit", str(def_tl))
                db.set_setting("points_per_correct", str(pts_c))
                db.set_setting("speed_bonus_max", str(spd_b))
                db.set_setting("allow_public_registration", "1" if allow_reg else "0")
                st.success("Platform settings saved.")

        st.divider()
        st.markdown("#### Danger Zone")
        if st.button("🔄 Reset All Leaderboard Points"):
            db.reset_leaderboard_scores()
            st.warning("All leaderboard scores have been reset to 0.")


page = st.session_state["nav_page"]

if page == "Home":
    render_home_page()
elif page == "AI Quiz Generator":
    render_ai_generator_page()
elif page == "Take Quiz":
    render_take_quiz_page()
elif page == "Login / Register":
    render_auth_page()
elif page == "My Dashboard & History":
    render_user_dashboard_page()
elif page == "Profile Settings":
    render_profile_page()
elif page == "Leaderboard":
    render_leaderboard_page()
elif page == "Admin Panel":
    render_admin_panel()
INNER_EOF

echo "✅ Project created in ./ai_quiz_platform"
echo "Run:"
echo "  cd ai_quiz_platform && pip install -r requirements.txt && streamlit run app.py"
EOF
chmod +x setup_quiz_platform.sh && ./setup_quiz_platform.sh
