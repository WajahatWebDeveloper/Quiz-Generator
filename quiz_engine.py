import json
import secrets
from typing import Any, Optional

from groq import Groq

import database as db

FREE_GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-20b",
    "qwen/qwen3-32b",
    "llama-3.1-8b-instant",
]


def mask_api_key(key: str) -> str:
    clean = (key or "").strip()
    if not clean:
        return "Not configured"
    if len(clean) <= 10:
        return "*" * len(clean)
    return f"{clean[:6]}{'*' * (len(clean) - 10)}{clean[-4:]}"


def test_groq_connection(api_key: str, model: str) -> tuple[bool, str]:
    if not api_key or not api_key.strip():
        return False, "Groq API Key is empty."
    try:
        client = Groq(api_key=api_key.strip())
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Reply with OK"}],
            max_tokens=10,
            temperature=0.0,
        )
        content = (resp.choices[0].message.content or "").strip()
        return True, f"Connected successfully to `{model}` (Response: `{content}`)."
    except Exception as exc:
        return False, f"Connection failed: {exc}"


def generate_ai_quiz(
    quiz_topic: str,
    count: int,
    level: str,
    override_api_key: Optional[str] = None,
    override_model: Optional[str] = None,
) -> list[dict[str, Any]]:
    cfg = db.get_groq_settings()
    api_key = (override_api_key or cfg.get("api_key") or "").strip()
    model = (override_model or cfg.get("model") or "llama-3.3-70b-versatile").strip()
    temperature = float(cfg.get("temperature", 0.4))
    max_tokens = int(cfg.get("max_tokens", 2048))
    sys_prompt = cfg.get(
        "system_prompt",
        "You are a concise, accurate quiz generator that outputs strict valid JSON.",
    )

    if not api_key:
        raise ValueError("No Groq API key configured. Please save one in Admin -> Groq AI Settings.")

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
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=temperature,
        max_tokens=max_tokens,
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
    passing_percentage: float = 60.0,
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
    score_pct = round((correct / total * 100.0) if total > 0 else 0.0, 2)
    passed = score_pct >= float(passing_percentage)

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
        "score_percentage": score_pct,
        "passing_percentage": float(passing_percentage),
        "passed": passed,
        "points_earned": base_points + speed_bonus,
        "time_taken_seconds": max(1, int(time_taken_seconds)),
        "snapshot": snapshot,
    }
