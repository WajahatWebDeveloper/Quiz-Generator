
import json
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="centered"
)

# -----------------------------
# Session State
# -----------------------------
defaults = {
    "quiz_questions": [],
    "quiz_topic": "",
    "quiz_submitted": False,
    "quiz_score": 0,
    "user_answers": {},
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# -----------------------------
# Styling
# -----------------------------
st.markdown("""
<style>
    .main {
        max-width: 900px;
        padding-top: 2rem;
    }
    .hero {
        text-align: center;
        padding: 25px 10px;
        border-radius: 16px;
        background: linear-gradient(135deg, #eef2ff, #f5f3ff);
        margin-bottom: 25px;
    }
    .hero h1 {
        color: #3730a3;
        font-size: 36px;
    }
    .hero p {
        color: #64748b;
        font-size: 16px;
    }
    div.stButton > button[kind="primary"] {
        background: #4f46e5;
        border-color: #4f46e5;
        border-radius: 10px;
        font-weight: 600;
        min-height: 45px;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Header
# -----------------------------
st.markdown("""
<div class="hero">
    <h1>🧠 AI Quiz Generator</h1>
    <p>Create interactive quizzes on any topic using artificial intelligence.</p>
</div>
""", unsafe_allow_html=True)


# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    st.header("⚙️ Settings")

    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get your free API key from console.groq.com"
    )

    model_name = st.selectbox(
        "AI Model",
        [
            "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile",
            "qwen/qwen3-32b"
        ]
    )

    st.divider()
    st.caption("Powered by Groq")


# -----------------------------
# Generate Quiz Function
# -----------------------------
def generate_quiz(topic, count, difficulty, model, key):
    client = Groq(api_key=key)

    prompt = f"""
Create exactly {count} multiple-choice quiz questions.

Topic: {topic}
Difficulty: {difficulty}

Return ONLY valid JSON using this structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "answer": "Exact correct option",
            "explanation": "Short explanation"
        }}
    ]
}}

Rules:
- Generate exactly {count} questions.
- Every question must have exactly four unique options.
- The answer must exactly match one of the four options.
- Do not include markdown or text outside the JSON.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert quiz creator. Always return valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.4
    )

    raw = response.choices[0].message.content
    data = json.loads(raw or "{}")

    questions = data.get("questions", [])

    if len(questions) != count:
        raise ValueError(
            f"The AI returned {len(questions)} questions instead of {count}. Please try again."
        )

    validated = []

    for index, question in enumerate(questions):
        options = question.get("options", [])
        answer = question.get("answer", "")

        if (
            not question.get("question")
            or len(options) != 4
            or len(set(options)) != 4
            or answer not in options
        ):
            raise ValueError(
                f"Question {index + 1} has an invalid format. Please generate again."
            )

        validated.append({
            "question": question["question"],
            "options": options,
            "answer": answer,
            "explanation": question.get("explanation", "")
        })

    return validated


# -----------------------------
# Quiz Form
# -----------------------------
st.subheader("Create Your Quiz")

with st.form("quiz_form"):
    topic = st.text_input(
        "What would you like to learn?",
        placeholder="e.g. Python, Science, History, Mathematics"
    )

    col1, col2 = st.columns(2)

    with col1:
        num_questions = st.select_slider(
            "Number of Questions",
            options=[5, 10, 15, 20],
            value=5
        )

    with col2:
        difficulty = st.selectbox(
            "Difficulty Level",
            ["Easy", "Medium", "Hard"],
            index=1
        )

    generate = st.form_submit_button(
        "✨ Generate Quiz",
        type="primary",
        use_container_width=True
    )


if generate:
    if not api_key.strip():
        st.warning("Please enter your Groq API key in the sidebar.")

    elif not topic.strip():
        st.warning("Please enter a quiz topic.")

    else:
        try:
            with st.spinner("🤖 AI is preparing your quiz..."):
                questions = generate_quiz(
                    topic.strip(),
                    num_questions,
                    difficulty,
                    model_name,
                    api_key.strip()
                )

            st.session_state.quiz_questions = questions
            st.session_state.quiz_topic = topic.strip()
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0
            st.session_state.user_answers = {}

            # Clear old question widget values
            for i in range(20):
                st.session_state.pop(f"answer_{i}", None)

            st.rerun()

        except Exception as error:
            st.error(f"Quiz generation failed: {error}")


# -----------------------------
# Display Quiz
# -----------------------------
questions = st.session_state.quiz_questions

if questions:
    st.divider()

    st.subheader(f"📝 {st.session_state.quiz_topic}")

    st.caption(f"{len(questions)} Questions")

    if not st.session_state.quiz_submitted:

        with st.form("answer_form"):

            answers = {}

            for index, item in enumerate(questions):
                st.markdown(f"**Question {index + 1}**")
                st.write(item["question"])

                answers[index] = st.radio(
                    "Select your answer:",
                    item["options"],
                    index=None,
                    key=f"answer_{index}",
                    label_visibility="collapsed"
                )

                st.divider()

            submitted = st.form_submit_button(
                "Submit Answers",
                type="primary",
                use_container_width=True
            )

        if submitted:
            unanswered = [
                index + 1
                for index, answer in answers.items()
                if answer is None
            ]

            if unanswered:
                st.warning(
                    "Please answer all questions before submitting. "
                    f"Missing: {', '.join(map(str, unanswered))}"
                )
            else:
                score = sum(
                    1 for index, item in enumerate(questions)
                    if answers[index] == item["answer"]
                )

                st.session_state.user_answers = answers
                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True

                st.rerun()

    # -----------------------------
    # Results
    # -----------------------------
    else:
        score = st.session_state.quiz_score
        total = len(questions)
        percentage = round((score / total) * 100)

        st.subheader("🏆 Your Quiz Results")

        col1, col2, col3 = st.columns(3)

        col1.metric("Score", f"{score}/{total}")
        col2.metric("Percentage", f"{percentage}%")
        col3.metric("Correct", score)

        st.progress(percentage / 100)

        if percentage >= 80:
            st.success("Excellent work! You did a great job.")
        elif percentage >= 50:
            st.info("Good effort! Keep practicing.")
        else:
            st.warning("Keep learning. You'll improve with practice!")

        st.divider()
        st.subheader("Answer Review")

        for index, item in enumerate(questions):
            picked = st.session_state.user_answers.get(index)
            correct = item["answer"]

            st.markdown(f"**Q{index + 1}. {item['question']}**")

            if picked == correct:
                st.success(f"Correct: {picked}")
            else:
                st.error(f"Your answer: {picked}")
                st.info(f"Correct answer: {correct}")

            st.caption(f"Explanation: {item['explanation']}")
            st.divider()

        if st.button("🔄 Generate New Quiz", use_container_width=True):
            st.session_state.quiz_questions = []
            st.session_state.quiz_topic = ""
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0
            st.session_state.user_answers = {}

            for i in range(20):
                st.session_state.pop(f"answer_{i}", None)

            st.rerun()

