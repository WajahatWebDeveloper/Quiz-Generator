
import os
import json
import random
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

defaults = {
    "quiz_questions": [],
    "quiz_topic": "",
    "quiz_submitted": False,
    "quiz_score": 0,
    "user_answers": {},
    "quiz_difficulty": "Medium",
    "quiz_started": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background: #f6f7fb;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #24243e;
    text-align: center;
}
.subtitle {
    text-align: center;
    color: #777;
    margin-bottom: 30px;
}
.result-card {
    background: linear-gradient(135deg, #5146e5, #8065ed);
    padding: 35px;
    border-radius: 22px;
    color: white;
    text-align: center;
    margin-bottom: 25px;
}
.result-card h1 {
    color: white;
    font-size: 58px;
    margin: 5px 0;
}
.stat-card {
    background: white;
    padding: 22px;
    border-radius: 15px;
    text-align: center;
    border: 1px solid #ececf3;
}
.stat-number {
    font-size: 30px;
    font-weight: 800;
    color: #282747;
}
.stat-label {
    color: #777;
    font-size: 14px;
}
.question-card {
    background: white;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #e8e8ef;
    margin: 10px 0;
}
.correct-answer {
    color: #16834a;
    font-weight: 700;
}
.wrong-answer {
    color: #d93636;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">🧠 AI Quiz Generator</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Create smart quizzes with artificial intelligence</div>',
    unsafe_allow_html=True
)

# ---------------- API SETTINGS ----------------

with st.sidebar:
    st.title("⚙️ Settings")

    api_key = os.getenv("GROQ_API_KEY", "")

    if not api_key:
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            help="Get your free API key from console.groq.com"
        )

    model = st.selectbox(
        "AI Model",
        [
            "openai/gpt-oss-20b",
            "llama-3.3-70b-versatile",
            "qwen/qwen3-32b"
        ]
    )

    st.divider()
    st.caption("Powered by Groq API")

# ---------------- QUIZ GENERATION ----------------

def generate_quiz(topic, number, difficulty, model, api_key):

    client = Groq(api_key=api_key)

    prompt = f"""
    Generate {number} multiple-choice quiz questions about: {topic}.

    Difficulty: {difficulty}

    Return ONLY valid JSON in this exact format:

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
                "answer": "Correct option exactly as written",
                "explanation": "Explain why this answer is correct"
            }}
        ]
    }}

    Rules:
    - Generate exactly {number} questions.
    - Each question must have exactly four options.
    - Only one option must be correct.
    - The answer must exactly match one of the options.
    - Explanations should be clear and educational.
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert quiz creator. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)
    questions = result.get("questions", [])

    if len(questions) != number:
        raise ValueError("AI returned an incorrect number of questions. Please try again.")

    for question in questions:
        options = question.get("options", [])
        answer = question.get("answer")

        if (
            not question.get("question")
            or len(options) != 4
            or len(set(options)) != 4
            or answer not in options
            or not question.get("explanation")
        ):
            raise ValueError("AI returned an invalid question. Please generate again.")

    return questions


# ---------------- RESET QUIZ ----------------

def reset_quiz():
    st.session_state.quiz_questions = []
    st.session_state.quiz_topic = ""
    st.session_state.quiz_submitted = False
    st.session_state.quiz_score = 0
    st.session_state.user_answers = {}
    st.session_state.quiz_started = False


# ---------------- HOME / QUIZ GENERATOR ----------------

if not st.session_state.quiz_questions:

    st.markdown("## ✨ Create Your Quiz")
    st.write("Enter a topic and let AI generate your quiz.")

    with st.form("quiz_generator_form"):

        topic = st.text_input(
            "Quiz Topic",
            placeholder="Example: Python Programming, History, Science..."
        )

        col1, col2 = st.columns(2)

        with col1:
            number = st.selectbox(
                "Number of Questions",
                [5, 10, 15, 20]
            )

        with col2:
            difficulty = st.selectbox(
                "Difficulty",
                ["Easy", "Medium", "Hard"]
            )

        generate_button = st.form_submit_button(
            "🚀 Generate Quiz",
            use_container_width=True
        )

    if generate_button:

        if not topic.strip():
            st.warning("Please enter a quiz topic.")

        elif not api_key:
            st.error("Please enter your Groq API key in the sidebar.")

        else:
            try:
                with st.spinner("🤖 AI is creating your quiz..."):

                    questions = generate_quiz(
                        topic.strip(),
                        number,
                        difficulty,
                        model,
                        api_key
                    )

                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_topic = topic.strip()
                    st.session_state.quiz_difficulty = difficulty
                    st.session_state.quiz_started = True
                    st.session_state.quiz_submitted = False
                    st.session_state.user_answers = {}

                st.rerun()

            except Exception as e:
                st.error(f"Quiz generation failed: {e}")


# ---------------- QUIZ QUESTIONS ----------------

elif not st.session_state.quiz_submitted:

    st.markdown(f"## 📝 {st.session_state.quiz_topic}")
    st.caption(
        f"{len(st.session_state.quiz_questions)} Questions · "
        f"{st.session_state.quiz_difficulty} Difficulty"
    )

    with st.form("quiz_answer_form"):

        for index, question in enumerate(st.session_state.quiz_questions):

            st.markdown(
                f"### Question {index + 1}"
            )
            st.write(question["question"])

            answer = st.radio(
                "Select your answer:",
                question["options"],
                index=None,
                key=f"answer_{index}"
            )

            st.divider()

        submitted = st.form_submit_button(
            "Submit Quiz",
            use_container_width=True
        )

    if submitted:

        answers = {}
        score = 0

        for index, question in enumerate(st.session_state.quiz_questions):

            selected = st.session_state.get(f"answer_{index}")
            answers[index] = selected

            if selected == question["answer"]:
                score += 1

        st.session_state.user_answers = answers
        st.session_state.quiz_score = score
        st.session_state.quiz_submitted = True

        st.rerun()


# ---------------- RESULTS PAGE ----------------

else:

    questions = st.session_state.quiz_questions
    score = st.session_state.quiz_score
    total = len(questions)

    percentage = round((score / total) * 100) if total else 0
    incorrect = total - score

    if percentage >= 80:
        message = "Excellent Work! 🎉"
        description = "Outstanding performance. You really know your stuff!"
    elif percentage >= 60:
        message = "Good Job! 👏"
        description = "Nice effort! Keep practicing to improve your score."
    elif percentage >= 40:
        message = "Keep Learning! 💪"
        description = "You're making progress. Review your answers and try again."
    else:
        message = "Don't Give Up! 🌱"
        description = "Every attempt is a learning opportunity. Try again!"

    st.markdown(
        f"""
        <div class="result-card">
            <div style="font-size:18px; opacity:0.9;">
                QUIZ COMPLETED
            </div>
            <h1>{percentage}%</h1>
            <h2 style="color:white; margin:0;">{message}</h2>
            <p style="font-size:16px; margin-top:10px;">
                {description}
            </p>
            <p style="opacity:0.9;">
                Topic: {st.session_state.quiz_topic}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # SCORE CARDS

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number" style="color:#16a34a;">
                    {score}
                </div>
                <div class="stat-label">Correct Answers</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number" style="color:#dc2626;">
                    {incorrect}
                </div>
                <div class="stat-label">Incorrect Answers</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-number">
                    {total}
                </div>
                <div class="stat-label">Total Questions</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    st.markdown("### 📊 Your Performance")
    st.progress(percentage / 100)
    st.caption(f"You scored {score} out of {total} questions.")

    st.divider()

    # ANSWER REVIEW

    st.markdown("## 📚 Answer Review")

    for index, question in enumerate(questions):

        selected = st.session_state.user_answers.get(index)
        correct = question["answer"]
        is_correct = selected == correct

        with st.expander(
            f"Question {index + 1}: {'✅ Correct' if is_correct else '❌ Incorrect'}"
        ):

            st.markdown(f"**{question['question']}**")

            if selected:
                if is_correct:
                    st.success(f"Your Answer: {selected}")
                else:
                    st.error(f"Your Answer: {selected}")
            else:
                st.warning("You did not answer this question.")

            st.success(f"Correct Answer: {correct}")

            st.info(
                f"💡 Explanation: {question['explanation']}"
            )

    st.divider()

    # ACTION BUTTONS

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "🔄 Generate New Quiz",
            use_container_width=True
        ):
            reset_quiz()
            st.rerun()

    with col2:
        if st.button(
            "🏠 Back to Home",
            use_container_width=True
        ):
            reset_quiz()
            st.rerun()

    st.caption("Thanks for using AI Quiz Generator! ❤️")
