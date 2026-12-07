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
    """Generate structured MCQ questions using Groq's free-tier models."""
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

    # Validate structure so broken items never crash the UI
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
    """Generate a one-time submission token to prevent duplicate leaderboard entries."""
    return secrets.token_hex(12)


def grade_quiz(
    questions: list[dict[str, Any]],
    user_answers: dict[int, str],
    time_taken_seconds: int,
    time_limit_seconds: int,
    difficulty: str = "Medium",
) -> dict[str, Any]:
    """Evaluate answers, compute score percentage, speed bonus, and detailed breakdown."""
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

    # Points Calculation (configurable by admin)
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