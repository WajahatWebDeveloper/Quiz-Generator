
import os
import json
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# DARK THEME CSS
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0B1020;
    color: #F1F5F9;
}

[data-testid="stHeader"] {
    background: #0B1020;
}

[data-testid="stSidebar"] {
    background: #11182B;
    border-right: 1px solid #26324A;
}

[data-testid="stSidebar"] * {
    color: #F1F5F9;
}

.main .block-container {
    padding-top: 2rem;
    max-width: 1100px;
}

h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 700 !important;
}

p, label, span {
    color: #CBD5E1;
}

.hero {
    background: linear-gradient(135deg, #191D3D, #25205A);
    border: 1px solid #383B78;
    border-radius: 20px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 38px;
    margin-bottom: 10px;
}

.hero p {
    color: #C4B5FD;
    font-size: 16px;
}

.stat-card {
    background: #151E33;
    border: 1px solid #293750;
    border-radius: 15px;
    padding: 22px;
    text-align: center;
}

.stat-card h2 {
    color: #A78BFA !important;
    font-size: 30px;
    margin: 5px 0;
}

.stat-card p {
    color: #94A3B8;
    font-size: 13px;
}

.question-card {
    background: #151E33;
    border: 1px solid #293750;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

div[data-baseweb="input"] input,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] textarea {
    background: #151E33 !important;
    color: white !important;
    border-color: #374151 !important;
}

.stRadio > label {
    color: #F1F5F9 !important;
}

.stRadio [role="radiogroup"] {
    background: #151E33;
    padding: 15px;
    border-radius: 12px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #6366F1, #9333EA);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 12px 22px;
    font-weight: 600;
    min-height: 45px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, #4F46E5, #7E22CE);
    border: none;
}

div[data-testid="stExpander"] {
    background: #151E33;
    border: 1px solid #293750;
    border-radius: 12px;
}

.result-hero {
    background: linear-gradient(135deg, #1E1B4B, #312E81);
    border: 1px solid #4F46E5;
    border-radius: 18px;
    padding: 30px;
    text-align: center;
    margin-bottom: 25px;
}

.result-hero h1 {
    color: #C4B5FD !important;
    font-size: 48px;
}

.success-text {
    color: #4ADE80 !important;
}

.error-text {
    color: #F87171 !important;
}

hr {
    border-color: #293750;
}

[data-testid="stProgressBar"] > div > div {
    background: #8B5CF6;
}

small {
    color: #94A3B8;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "quiz_questions": [],
    "quiz_topic": "",
    "quiz_submitted": False,
    "quiz_answers": {},
    "quiz_difficulty": "Medium",
    "quiz_score": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🧠 AI Quiz Generator")

    st.caption("Create quizzes with Artificial Intelligence")

    st.divider()

    st.markdown("### ⚙️ Settings")

    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        placeholder="Enter your Groq API key"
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

    st.markdown("### 📌 Features")

    st.markdown("""
    - AI Quiz Generation
    - Multiple Choice Questions
    - Different Difficulty Levels
    - Instant Results
    - Answer Explanations
    - Score Calculation
    """)

    st.divider()

    st.caption("Powered by Groq API")


# --------------------------------------------------
# GENERATE QUIZ
# --------------------------------------------------

def generate_quiz(topic, number, difficulty, api_key, model):

    client = Groq(api_key=api_key)

    prompt = f"""
    Create a multiple choice quiz about: {topic}

    Difficulty: {difficulty}
    Number of questions: {number}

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
                "answer": "Option A",
                "explanation": "Explanation of the correct answer"
            }}
        ]
    }}

    Rules:
    1. Generate exactly {number} questions.
    2. Every question must have exactly four options.
    3. Only one option must be correct.
    4. The answer must exactly match one of the options.
    5. Provide a clear explanation.
    6. Do not include markdown or text outside JSON.
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert quiz generator. Always return valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=7000
    )

    content = response.choices[0].message.content.strip()

    # Remove accidental markdown formatting
    if content.startswith("```"):
        content = content.replace("```json", "")
        content = content.replace("```", "").strip()

    data = json.loads(content)

    questions = data.get("questions", [])

    if len(questions) != number:
        raise ValueError(
            f"Expected {number} questions, but received {len(questions)}."
        )

    for question in questions:
        if not all(key in question for key in [
            "question", "options", "answer", "explanation"
        ]):
            raise ValueError("AI returned an incomplete question.")

        if len(question["options"]) != 4:
            raise ValueError("A question does not have exactly four options.")

        if question["answer"] not in question["options"]:
            raise ValueError("A correct answer does not match its options.")

    return questions


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🧠 AI Quiz Generator</h1>
    <p>Create personalized quizzes on any topic using Artificial Intelligence.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HOME / QUIZ GENERATION
# --------------------------------------------------

if not st.session_state.quiz_questions:

    st.markdown("## ✨ Create Your Quiz")

    st.write("Enter a topic and customize your quiz settings.")

    with st.form("quiz_generator_form"):

        topic = st.text_input(
            "Quiz Topic",
            placeholder="e.g. Python Programming, Science, History..."
        )

        col1, col2 = st.columns(2)

        with col1:
            number = st.selectbox(
                "Number of Questions",
                [5, 10, 15, 20]
            )

        with col2:
            difficulty = st.selectbox(
                "Difficulty Level",
                ["Easy", "Medium", "Hard"]
            )

        generate_button = st.form_submit_button(
            "🚀 Generate Quiz",
            use_container_width=True
        )

    if generate_button:

        if not api_key:
            st.error("Please enter your Groq API Key in the sidebar.")

        elif not topic.strip():
            st.warning("Please enter a quiz topic.")

        else:
            try:
                with st.spinner("🤖 AI is generating your quiz..."):

                    questions = generate_quiz(
                        topic,
                        number,
                        difficulty,
                        api_key,
                        model
                    )

                    st.session_state.quiz_questions = questions
                    st.session_state.quiz_topic = topic
                    st.session_state.quiz_difficulty = difficulty
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_score = 0

                st.rerun()

            except Exception as e:
                st.error(f"Quiz generation failed: {str(e)}")

    st.divider()

    st.markdown("## 💡 How It Works")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="stat-card">
            <h2>01</h2>
            <h3>Choose Topic</h3>
            <p>Enter any subject you want to practice.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="stat-card">
            <h2>02</h2>
            <h3>Generate Quiz</h3>
            <p>AI creates questions based on your topic.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="stat-card">
            <h2>03</h2>
            <h3>Check Results</h3>
            <p>Submit answers and review your score.</p>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# QUIZ SCREEN
# --------------------------------------------------

elif not st.session_state.quiz_submitted:

    st.markdown("## 📝 Your Quiz")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"**Topic:** {st.session_state.quiz_topic}")

    with col2:
        st.markdown(
            f"**Difficulty:** {st.session_state.quiz_difficulty}"
        )

    st.caption(
        f"Total Questions: {len(st.session_state.quiz_questions)}"
    )

    st.divider()

    with st.form("quiz_answer_form"):

        answers = {}

        for index, question in enumerate(
            st.session_state.quiz_questions
        ):

            st.markdown(
                f"### Question {index + 1}"
            )

            st.markdown(
                f'<div class="question-card">{question["question"]}</div>',
                unsafe_allow_html=True
            )

            selected = st.radio(
                "Select your answer:",
                question["options"],
                key=f"question_{index}",
                index=None
            )

            answers[index] = selected

            st.divider()

        submit_quiz = st.form_submit_button(
            "✅ Submit Quiz",
            use_container_width=True
        )

    if submit_quiz:

        unanswered = [
            index + 1
            for index, answer in answers.items()
            if answer is None
        ]

        if unanswered:

            st.warning(
                f"Please answer all questions. Unanswered: {', '.join(map(str, unanswered))}"
            )

        else:

            score = 0

            for index, question in enumerate(
                st.session_state.quiz_questions
            ):

                if answers[index] == question["answer"]:
                    score += 1

            st.session_state.quiz_answers = answers
            st.session_state.quiz_score = score
            st.session_state.quiz_submitted = True

            st.rerun()


# --------------------------------------------------
# RESULTS SCREEN
# --------------------------------------------------

else:

    questions = st.session_state.quiz_questions

    total = len(questions)
    score = st.session_state.quiz_score
    percentage = round((score / total) * 100) if total else 0

    correct = score
    incorrect = total - score

    st.markdown("""
    <div class="result-hero">
        <h1>🏆 Quiz Completed!</h1>
        <p>Here is your quiz performance.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        f"""
        <div style="text-align:center; margin-bottom:25px;">
            <h1 style="font-size:55px;color:#A78BFA !important;">
                {percentage}%
            </h1>
            <p>Your Final Score</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="stat-card">
                <h2>{correct}</h2>
                <p>Correct Answers</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="stat-card">
                <h2>{incorrect}</h2>
                <p>Incorrect Answers</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f"""
            <div class="stat-card">
                <h2>{total}</h2>
                <p>Total Questions</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### 📊 Performance")

    st.progress(percentage / 100)

    if percentage >= 80:
        st.success("Excellent work! You have a great understanding of this topic.")

    elif percentage >= 50:
        st.info("Good effort! Keep practicing to improve your score.")

    else:
        st.warning("Keep learning! Review the explanations below and try again.")

    st.divider()

    st.markdown("## 📖 Answer Review")

    for index, question in enumerate(questions):

        user_answer = st.session_state.quiz_answers.get(index)
        correct_answer = question["answer"]

        is_correct = user_answer == correct_answer

        with st.expander(
            f"Question {index + 1}: {'✅ Correct' if is_correct else '❌ Incorrect'}"
        ):

            st.markdown(f"**{question['question']}**")

            st.write(f"Your Answer: {user_answer}")

            st.write(f"Correct Answer: {correct_answer}")

            if is_correct:
                st.success("Your answer is correct!")
            else:
                st.error("Your answer is incorrect.")

            st.info(
                f"💡 Explanation: {question['explanation']}"
            )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "🔄 Generate New Quiz",
            use_container_width=True
        ):

            st.session_state.quiz_questions = []
            st.session_state.quiz_topic = ""
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0

            st.rerun()

    with col2:
        if st.button(
            "🏠 Back to Home",
            use_container_width=True
        ):

            st.session_state.quiz_questions = []
            st.session_state.quiz_topic = ""
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0

            st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<br>
<hr>
<div style="text-align:center; color:#64748B; padding:15px;">
    AI Quiz Generator · Powered by Groq API
</div>
""", unsafe_allow_html=True)
