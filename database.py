import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Optional

DB_PATH = os.getenv("SQLITE_DB_PATH", "quiz_platform.db")


@contextmanager
def get_connection():
    """Yields a SQLite connection with Row factory and foreign keys enabled."""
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
    """Create all normalized platform tables and seed default admin & sample quizzes."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Users Table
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

        # 2. Quizzes Table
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

        # 3. Questions Table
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

        # 4. Quiz Attempts Table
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

        # 5. User Scores & Leaderboard Summary Table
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

        # 6. Achievements Table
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

        # 7. Platform Settings Table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS platform_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            );
            """
        )

        now = datetime.utcnow().isoformat()

        # Default Settings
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

        # Seed Default Admin Account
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

        # Seed Starter Featured Quizzes if DB has no quizzes yet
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
                            "explanation": "The Amazon discharges roughly 209,000 cubic meters of water per second—more than the next seven largest rivers combined.",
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


# -------------------- USER QUERIES --------------------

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


# -------------------- QUIZ & QUESTION QUERIES --------------------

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


# -------------------- ATTEMPTS, SCORES, LEADERBOARD & BADGES --------------------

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
    """Save attempt, recalculate user_scores, and unlock eligible achievement badges."""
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

        # Recalculate aggregate user score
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

        # Evaluate Badges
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
    """Return leaderboard filtered by 'Weekly', 'Monthly', or 'All-Time'."""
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


# -------------------- PLATFORM STATS & SETTINGS --------------------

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
