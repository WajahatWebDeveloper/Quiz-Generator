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

# Initialize database & default admin account once
db.init_db(seed_admin_hash=auth.hash_password("Admin@123"))
ui.inject_dark_theme_css()

# Session Defaults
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
    """Initialize a timed quiz session with anti-duplicate submission nonce."""
    st.session_state["active_quiz"] = quiz_payload
    st.session_state["quiz_start_ts"] = time.time()
    st.session_state["quiz_nonce"] = quiz_engine.new_submission_nonce()
    st.session_state["last_result"] = None
    st.session_state["nav_page"] = "Take Quiz"
    st.rerun()


# -------------------- SIDEBAR NAVIGATION --------------------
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


# ==================== PAGE 1: PUBLIC QUIZ HOMEPAGE ====================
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


# ==================== PAGE 2: EXISTING AI QUIZ GENERATOR (UPGRADED) ====================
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


# ==================== PAGE 3: TIMED QUIZ RUNNER & RESULTS ====================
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

    # Render live JS timer if not yet graded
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

    # Auto-submit if server-side elapsed time exceeded limit or user clicked submit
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

        # Persist to DB if authenticated (preventing duplicate submission via nonce)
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
            st.session_state["quiz_nonce"] = None  # Invalidate nonce so refresh cannot double-submit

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

        # Download PDF Report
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


# ==================== PAGE 4: AUTHENTICATION (LOGIN / REGISTER / RESET) ====================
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


# ==================== PAGE 5: USER DASHBOARD, HISTORY & BADGES ====================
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


# ==================== PAGE 6: USER PROFILE MANAGEMENT ====================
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


# ==================== PAGE 7: GLOBAL LEADERBOARD ====================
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


# ==================== PAGE 8: ADMIN CONTROL PANEL ====================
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

    # 1. Manage Users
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

    # 2. Manage Quizzes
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

    # 3. All User Quiz History
    with t_history:
        all_att = db.get_all_attempts_admin(limit=200)
        if all_att:
            df_att = pd.DataFrame(all_att)[
                ["id", "username", "quiz_title", "score_percentage", "correct_answers", "total_questions", "points_earned", "time_taken_seconds", "completed_at"]
            ]
            st.dataframe(df_att, use_container_width=True)
        else:
            st.info("No quiz attempts recorded yet.")

    # 4. Platform & Leaderboard Settings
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


# ==================== ROUTER DISPATCH ====================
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
