
# -----------------------------
# Professional Results Dashboard
# -----------------------------
else:
    score = st.session_state.quiz_score
    total = len(questions)
    incorrect = total - score
    percentage = round((score / total) * 100) if total else 0

    if percentage >= 80:
        result_title = "Excellent Performance!"
        result_message = "Outstanding work! You have mastered this topic."
        result_icon = "🏆"
    elif percentage >= 50:
        result_title = "Good Job!"
        result_message = "You're making progress. Keep practicing!"
        result_icon = "👏"
    else:
        result_title = "Keep Learning!"
        result_message = "Every attempt makes you better. Try again!"
        result_icon = "💪"

    st.markdown("""
    <style>
    .result-hero {
        background: linear-gradient(135deg, #312e81, #6366f1);
        color: white;
        padding: 35px 20px;
        border-radius: 20px;
        text-align: center;
        margin: 15px 0 25px;
    }
    .result-hero h1 {
        color: white;
        font-size: 30px;
        margin-bottom: 5px;
    }
    .result-score {
        font-size: 65px;
        font-weight: 800;
        line-height: 1.2;
        margin: 12px 0;
    }
    .result-message {
        color: #e0e7ff;
        font-size: 15px;
    }
    .stat-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px 10px;
        text-align: center;
    }
    .stat-number {
        font-size: 28px;
        font-weight: 800;
    }
    .stat-label {
        color: #64748b;
        font-size: 13px;
    }
    .review-card {
        padding: 15px;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # Hero section
    st.markdown(f"""
    <div class="result-hero">
        <div style="font-size:45px">{result_icon}</div>
        <h1>{result_title}</h1>
        <div class="result-score">{percentage}%</div>
        <div class="result-message">{result_message}</div>
    </div>
    """, unsafe_allow_html=True)

    # Statistics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size:25px">✅</div>
            <div class="stat-number" style="color:#16a34a">{score}</div>
            <div class="stat-label">Correct</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size:25px">❌</div>
            <div class="stat-number" style="color:#dc2626">{incorrect}</div>
            <div class="stat-label">Incorrect</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div style="font-size:25px">📝</div>
            <div class="stat-number">{total}</div>
            <div class="stat-label">Total Questions</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.progress(percentage / 100)
    st.caption(f"You answered {score} out of {total} questions correctly.")

    st.divider()

    # Answer review
    st.subheader("📋 Review Your Answers")

    for index, item in enumerate(questions):
        picked = st.session_state.user_answers.get(index)
        correct = item["answer"]
        is_correct = picked == correct

        with st.expander(
            f"{'✅' if is_correct else '❌'} Question {index + 1}",
            expanded=False
        ):
            st.markdown(f"**{item['question']}**")

            if is_correct:
                st.success(f"Your answer: {picked}")
            else:
                st.error(f"Your answer: {picked}")
                st.success(f"Correct answer: {correct}")

            st.info(f"💡 {item.get('explanation', '')}")

    st.divider()

    # Actions
    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "🔄 Generate New Quiz",
            type="primary",
            use_container_width=True
        ):
            st.session_state.quiz_questions = []
            st.session_state.quiz_topic = ""
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0
            st.session_state.user_answers = {}

            for i in range(20):
                st.session_state.pop(f"answer_{i}", None)

            st.rerun()

    with col2:
        if st.button("🏠 Back to Quiz", use_container_width=True):
            st.session_state.quiz_questions = []
            st.session_state.quiz_topic = ""
            st.session_state.quiz_submitted = False
            st.session_state.quiz_score = 0
            st.session_state.user_answers = {}
            st.rerun()
