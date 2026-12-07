import json
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")
st.title("🧠 AI Quiz Generator")
st.caption("Powered by Groq's free tier")

# Get API key from environment or sidebar input
env_key = os.getenv("GROQ_API_KEY", "")
api_key = st.sidebar.text_input(
    "Groq API Key",
    value=env_key,
    type="password",
    help="Get a free API key at console.groq.com",
)
model_name = st.sidebar.selectbox(
    "Model (Free Tier)",
    options=["openai/gpt-oss-20b", "llama-3.3-70b-versatile", "qwen/qwen3-32b"],
    index=0,
)

if not api_key:
    st.info("Enter your `GROQ_API_KEY` in the sidebar or a `.env` file to generate quizzes.")
    st.stop()

client = Groq(api_key=api_key)

with st.form("quiz_form"):
    topic = st.text_input("Quiz Topic", placeholder="e.g., Python decorators, World War II, Photosynthesis")
    col1, col2 = st.columns(2)
    with col1:
        num_questions = st.slider("Number of Questions", min_value=1, max_value=10, value=5)
    with col2:
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
    submitted = st.form_submit_button("Generate Quiz", type="primary")


def generate_quiz(quiz_topic: str, count: int, level: str, model: str) -> list[dict]:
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
    return data.get("questions", [])


if submitted:
    if not topic.strip():
        st.warning("Please enter a quiz topic first.")
    else:
        with st.spinner("Generating questions..."):
            try:
                questions = generate_quiz(topic.strip(), num_questions, difficulty, model_name)
                st.session_state["quiz_questions"] = questions
                st.session_state["quiz_topic"] = topic.strip()
            except Exception as exc:
                st.error(f"Could not generate quiz: {exc}")

questions = st.session_state.get("quiz_questions", [])
if questions:
    st.divider()
    st.subheader(f"Quiz: {st.session_state.get('quiz_topic', '')}")

    user_answers = {}
    for idx, item in enumerate(questions):
        q_text = item.get("question", f"Question {idx + 1}")
        options = item.get("options", [])
        if len(options) == 4:
            user_answers[idx] = st.radio(
                f"**Q{idx + 1}. {q_text}**",
                options=options,
                index=None,
                key=f"q_{idx}",
            )

    if st.button("Check Answers"):
        score = 0
        for idx, item in enumerate(questions):
            correct = item.get("answer")
            explanation = item.get("explanation", "")
            picked = user_answers.get(idx)
            if picked == correct:
                score += 1
                st.success(f"Q{idx + 1}: Correct! {explanation}")
            else:
                st.error(f"Q{idx + 1}: Incorrect (Answer: {correct}). {explanation}")
        st.info(f"**Final Score:** {score} / {len(questions)}")
