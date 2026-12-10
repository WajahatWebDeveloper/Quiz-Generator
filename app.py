import os
import time
from datetime import datetime
from typing import Optional

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

import auth
import database as db
import pdf_exporter
import quiz_engine
import ui_components as ui

load_dotenv()

DEFAULT_GROQ_KEY = os.getenv("GROQ_API_KEY", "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")

st.set_page_config(
    page_title="Ai Quiz — AI Quiz Management Platform",
    page_icon="◎",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db(seed_admin_hash=auth.hash_password("Admin@123"), default_groq_key=DEFAULT_GROQ_KEY)
ui.inject_clarvo_light_theme()

st.session_state.setdefault("authenticated", False)
st.session_state.setdefault("current_user", None)
st.session_state.setdefault("user_section", "Overview")
st.session_state.setdefault("admin_section", "Overview")
st.session_state.setdefault("active_quiz", None)
st.session_state.setdefault("quiz_start_ts", None)
st.session_state.setdefault("quiz_nonce", None)
st.session_state.setdefault("last_result", None)
st.session_state.setdefault("pending_quiz_slug", None)
st.session_state.setdefault("public_base_url", os.getenv("APP_BASE_URL", ""))
st.session_state.setdefault("quick_search", "")

query_slug = st.query_params.get("quiz")
if query_slug and not st.session_state.get("active_quiz"):
    st.session_state["pending_quiz_slug"] = str(query_slug).strip()

user = auth.current_user()


def _brand_name() -> str:
    raw = db.get_setting("platform_name", "Ai Quiz") or "Ai Quiz"
    if "coralquiz" in raw.lower() or "clarvo" in raw.lower():
        return "Ai Quiz"
    return raw


def launch_quiz(quiz_payload: dict) -> None:
    st.session_state["active_quiz"] = quiz_payload
    st.session_state["quiz_start_ts"] = time.time()
    st.session_state["quiz_nonce"] = quiz_engine.new_submission_nonce()
    st.session_state["last_result"] = None
    st.query_params["quiz"] = quiz_payload["share_slug"]
    st.rerun()


def _build_registration_growth_payload(users_all: list[dict]) -> tuple[list[dict], list[dict]]:
    series_meta = [
        {"key": "signups", "label": "Signups", "color": "#1E1B3A"},
        {"key": "active", "label": "Active", "color": "#5445D6"},
        {"key": "learners", "label": "Learners", "color": "#6C9EF8"},
        {"key": "admins", "label": "Admins", "color": "#4CE0B3"},
    ]

    if not users_all:
        return [
            {"label": "Mon", "signups": 0, "active": 0, "learners": 0, "admins": 0},
            {"label": "Tue", "signups": 0, "active": 0, "learners": 0, "admins": 0},
            {"label": "Wed", "signups": 0, "active": 0, "learners": 0, "admins": 0},
            {"label": "Thu", "signups": 0, "active": 0, "learners": 0, "admins": 0},
        ], series_meta

    df_u = pd.DataFrame(users_all).copy()
    df_u["Period"] = df_u["created_at"].astype(str).str[:7]
    periods = sorted(df_u["Period"].dropna().unique().tolist())[-6:]

    groups = []
    for p in periods:
        sub = df_u[df_u["Period"] == p]
        signups = int(len(sub))
        active = int((sub.get("is_active", 1) == 1).sum())
        learners = int((sub.get("role", "user") == "user").sum())
        admins = int((sub.get("role", "user") == "admin").sum())
        try:
            dt_obj = datetime.strptime(p, "%Y-%m")
            lbl = dt_obj.strftime("%b")
        except Exception:
            lbl = p
        groups.append(
            {
                "label": lbl,
                "signups": signups,
                "active": active,
                "learners": learners,
                "admins": admins,
            }
        )

    return groups, series_meta


def _build_performance_points(attempts_all: list[dict]) -> list[dict]:
    if not attempts_all:
        return []
    df_a = pd.DataFrame(attempts_all).copy()
    grouped = df_a.groupby("quiz_title", as_index=False)["score_percentage"].mean()
    return [
        {"label": str(row["quiz_title"]), "value": round(float(row["score_percentage"]), 1)}
        for _, row in grouped.iterrows()
    ]


def _build_latest_users_feed(users_all: list[dict]) -> list[dict]:
    feed = []
    for u in (users_all or [])[:5]:
        name = u.get("full_name") or u.get("username") or "User"
        role_lbl = "Admin" if u.get("role") == "admin" else "Learner"
        feed.append(
            {
                "actor": name,
                "action": f"registered as {role_lbl} ({u.get('email', '')})",
                "timestamp": u.get("created_at", ""),
            }
        )
    return feed


def _build_completed_quizzes_feed(attempts_all: list[dict]) -> list[dict]:
    feed = []
    for att in (attempts_all or [])[:5]:
        actor = att.get("username") or "Learner"
        score_val = float(att.get("score_percentage", 0.0) or 0.0)
        q_title = att.get("quiz_title") or "Quiz"
        feed.append(
            {
                "icon": "fa-solid fa-circle-check",
                "actor": actor,
                "action": f"scored {score_val:.1f}% on {q_title}",
                "timestamp": att.get("completed_at", ""),
            }
        )
    return feed


def _build_created_quizzes_feed(quizzes_all: list[dict]) -> list[dict]:
    feed = []
    for qz in (quizzes_all or [])[:5]:
        title = qz.get("title") or "Quiz"
        cat = qz.get("category") or "General"
        diff = qz.get("difficulty") or "Medium"
        feed.append(
            {
                "icon": "fa-solid fa-wand-magic-sparkles",
                "actor": title,
                "action": f"created in {cat} ({diff})",
                "timestamp": qz.get("created_at", ""),
            }
        )
    return feed


def render_shared_quiz_gate(slug: str) -> None:
    quiz = db.get_quiz_with_questions_by_slug(slug)
    st.markdown(
        """
        <div class="clarvo-header-banner">
            <div class="clarvo-breadcrumb">Ai Quiz &rsaquo; Campaigns &rsaquo; Shared Quiz</div>
            <div class="clarvo-tag">DIRECT QUIZ LINK</div>
            <h2 style="margin:0;color:#121127;">Direct Quiz Access</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not quiz or not quiz["is_published"] or quiz["visibility"] == "Private":
        st.error("This shared quiz link is invalid, unpublished, or private.")
        if st.button("Go to Login / Register"):
            st.session_state["pending_quiz_slug"] = None
            st.query_params.clear()
            st.rerun()
        return

    with st.container(border=True):
        st.markdown(f"<div class='clarvo-section-title'>{quiz['title']}</div>", unsafe_allow_html=True)
        st.write(quiz["description"] or "Complete this quiz to test your knowledge.")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            ui.render_metric_card("Category", quiz["category"])
        with c2:
            ui.render_metric_card("Difficulty", quiz["difficulty"])
        with c3:
            ui.render_metric_card("Questions", str(len(quiz["questions"])))
        with c4:
            ui.render_metric_card("Time Limit", f"{max(1, quiz['time_limit_seconds'] // 60)} min")

    if not user:
        st.warning("Please **Sign In** or **Register** to start this quiz and save your attempt to your account.")
        render_auth_screen(redirect_slug=slug)
    else:
        b1, b2 = st.columns([1.5, 1])
        with b1:
            if st.button("▶ Start Quiz Now", type="primary", use_container_width=True):
                st.session_state["pending_quiz_slug"] = None
                launch_quiz(quiz)
        with b2:
            if st.button("Back to Dashboard", use_container_width=True):
                st.session_state["pending_quiz_slug"] = None
                st.query_params.clear()
                st.rerun()


def render_auth_screen(redirect_slug: Optional[str] = None) -> None:
    platform_name = _brand_name()
    st.markdown(
        f"""
        <div class="clarvo-header-banner">
            <div class="clarvo-breadcrumb">Ai Quiz &rsaquo; Authentication</div>
            <div class="clarvo-tag">AI QUIZ LIGHT WORKSPACE</div>
            <h1 style="margin:0 0 0.35rem 0;color:#121127;">{platform_name}</h1>
            <p style="margin:0;color:#6E6C88;">
                Sign in or create an account to open your User Dashboard, take timed AI quizzes,
                track score history, and compete on the leaderboard.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_login, tab_reg, tab_forgot = st.tabs(["Login", "Register", "Forgot Password"])

    with tab_login:
        with st.form("login_form"):
            st.markdown("<div class='clarvo-section-title'>Sign In to User Dashboard</div>", unsafe_allow_html=True)
            ident = st.text_input("Username or Email")
            pw = st.text_input("Password", type="password")
            if st.form_submit_button("Sign In", type="primary"):
                ok, msg, logged_user = auth.authenticate_user(ident, pw)
                if ok and logged_user:
                    auth.login_session(logged_user)
                    st.session_state["user_section"] = "Overview"
                    if redirect_slug:
                        target_q = db.get_quiz_with_questions_by_slug(redirect_slug)
                        st.session_state["pending_quiz_slug"] = None
                        if target_q and target_q["is_published"] and target_q["visibility"] != "Private":
                            launch_quiz(target_q)
                    st.rerun()
                else:
                    st.error(msg)

    with tab_reg:
        with st.form("register_form"):
            st.markdown("<div class='clarvo-section-title'>Create New Account</div>", unsafe_allow_html=True)
            full_name = st.text_input("Full Name")
            username = st.text_input("Username (3–24 chars: letters, numbers, underscores)")
            email = st.text_input("Email Address")
            pw1 = st.text_input("Password (min 6 chars)", type="password")
            pw2 = st.text_input("Confirm Password", type="password")
            if st.form_submit_button("Create Account", type="primary"):
                if pw1 != pw2:
                    st.error("Passwords do not match.")
                else:
                    ok, msg = auth.register_user(username, email, pw1, full_name)
                    if ok:
                        st.session_state["user_section"] = "Overview"
                        st.success(f"{msg} You can now sign in on the Login tab.")
                    else:
                        st.error(msg)

    with tab_forgot:
        with st.form("reset_req_form"):
            st.markdown("<div class='clarvo-section-title'>1. Request Recovery Token</div>", unsafe_allow_html=True)
            remail = st.text_input("Account Email")
            if st.form_submit_button("Generate Recovery Token"):
                ok, res = auth.initiate_password_reset(remail)
                if ok:
                    st.info(f"Recovery Token: **`{res}`** — enter this below with your new password.")
                else:
                    st.error(res)

        with st.form("reset_do_form"):
            st.markdown("<div class='clarvo-section-title'>2. Set New Password</div>", unsafe_allow_html=True)
            cemail = st.text_input("Email", key="rst_email")
            rtoken = st.text_input("Recovery Token", key="rst_tok")
            npw = st.text_input("New Password", type="password", key="rst_pw")
            if st.form_submit_button("Update Password", type="primary"):
                ok, msg = auth.complete_password_reset(cemail, rtoken, npw)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


def render_active_quiz_runner() -> None:
    quiz = st.session_state["active_quiz"]
    st.markdown(
        f"""
        <div class="clarvo-header-banner">
            <div class="clarvo-breadcrumb">Ai Quiz &rsaquo; Active Quiz</div>
            <div class="clarvo-tag">{quiz['category']} &bull; {quiz['difficulty']}</div>
            <h2 style="margin:0 0 0.3rem 0;color:#121127;">{quiz['title']}</h2>
            <p style="margin:0;color:#6E6C88;">{quiz.get('description', '')}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    time_limit = int(quiz.get("time_limit_seconds", 300))
    passing_pct = float(quiz.get("passing_percentage", 60.0))
    start_ts = st.session_state.get("quiz_start_ts") or time.time()
    elapsed = int(time.time() - start_ts)
    remaining = max(0, time_limit - elapsed)

    if not st.session_state.get("last_result"):
        ui.render_live_timer(remaining, time_limit)

    questions = quiz.get("questions", [])
    nonce = st.session_state.get("quiz_nonce") or "run"
    answers_map_key = f"quiz_answers_{nonce}"
    st.session_state.setdefault(answers_map_key, {})
    answers: dict[int, Optional[str]] = st.session_state[answers_map_key]

    for idx, q in enumerate(questions):
        q_options = [str(o) for o in (q.get("options") or [])]
        current_sel = answers.get(idx)

        ui.render_question_option_card(
            q_number=idx + 1,
            total_questions=len(questions),
            question_text=q.get("question", ""),
            options=q_options,
            selected_value=current_sel,
        )

        # Clean interactive choice buttons inside a compact row (no dropdown, no duplicate radio box)
        opt_cols = st.columns(len(q_options) + (1 if current_sel is not None else 0))
        for o_idx, opt_str in enumerate(q_options):
            is_picked = current_sel == opt_str
            short_lbl = f"Option {chr(65 + o_idx)}" + (" ✓" if is_picked else "")
            with opt_cols[o_idx]:
                if st.button(
                    short_lbl,
                    key=f"qopt_{nonce}_{idx}_{o_idx}",
                    type="primary" if is_picked else "secondary",
                    use_container_width=True,
                    help=opt_str,
                ):
                    answers[idx] = opt_str
                    st.rerun()

        if current_sel is not None:
            with opt_cols[-1]:
                if st.button("Reset", key=f"qclr_{nonce}_{idx}", type="secondary", use_container_width=True):
                    answers[idx] = None
                    st.rerun()

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
    c_sub, c_exit = st.columns([2, 1])
    with c_sub:
        submitted = st.button("Submit Quiz", type="primary", use_container_width=True)
    with c_exit:
        if st.button("Exit Quiz", type="secondary", use_container_width=True):
            st.session_state["active_quiz"] = None
            st.session_state["last_result"] = None
            st.query_params.clear()
            st.rerun()

    if (submitted or remaining == 0) and not st.session_state.get("last_result"):
        final_elapsed = int(time.time() - start_ts)
        timed_out = final_elapsed > time_limit
        graded = quiz_engine.grade_quiz(
            questions=questions,
            user_answers=answers,
            time_taken_seconds=min(final_elapsed, time_limit) if timed_out else final_elapsed,
            time_limit_seconds=time_limit,
            difficulty=quiz.get("difficulty", "Medium"),
            passing_percentage=passing_pct,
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
                passing_percentage=graded["passing_percentage"],
                passed=graded["passed"],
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

    res = st.session_state.get("last_result")
    if res:
        st.divider()
        if res["timed_out"]:
            st.warning("Time limit reached — quiz was automatically submitted.")
        if res["passed"]:
            st.success(f"PASSED ({res['score_percentage']:.1f}% vs {res['passing_percentage']:.1f}% passing threshold)")
        else:
            st.error(f"Score: {res['score_percentage']:.1f}% — Passing score required: {res['passing_percentage']:.1f}%")

        for b in res.get("unlocked_badges", []):
            st.toast(f"Badge Unlocked: {b}", icon="🏅")

        m1, m2, m3, m4 = st.columns(4)
        mins, secs = divmod(res["time_taken_seconds"], 60)
        with m1:
            ui.render_metric_card("Score", f"{res['score_percentage']:.1f}%")
        with m2:
            ui.render_metric_card("Correct", f"{res['correct_answers']} / {res['total_questions']}")
        with m3:
            ui.render_metric_card("Points Earned", f"+{res['points_earned']}")
        with m4:
            ui.render_metric_card("Time Taken", f"{mins}m {secs}s")

        pdf_bytes = pdf_exporter.generate_attempt_report_pdf(
            {
                "quiz_title": res["quiz_title"],
                "completed_at": res["completed_at"],
                "score_percentage": res["score_percentage"],
                "passed": res["passed"],
                "correct_answers": res["correct_answers"],
                "total_questions": res["total_questions"],
                "incorrect_answers": res["incorrect_answers"],
                "points_earned": res["points_earned"],
                "time_taken_seconds": res["time_taken_seconds"],
                "answers_snapshot": res["snapshot"],
            },
            username=user["username"] if user else "Learner",
        )
        st.download_button(
            "Download Attempt Report PDF",
            data=pdf_bytes,
            file_name=f"{res['quiz_title'].lower().replace(' ', '_')}_report.pdf",
            mime="application/pdf",
            type="primary",
        )

        review_feed = [
            {
                "icon": "fa-solid fa-circle-check" if item["is_correct"] else "fa-solid fa-circle-xmark",
                "actor": f"Q{idx}. {item['question']}",
                "action": f"— Your answer: {item['selected_answer']} (Correct: {item['correct_answer']})",
                "subtext": item.get("explanation") or ("Correct answer" if item["is_correct"] else "Incorrect answer"),
            }
            for idx, item in enumerate(res["snapshot"], 1)
        ]
        ui.render_activity_feed_card(
            title="Question-by-Question Review",
            items=review_feed,
            empty_text="No questions reviewed.",
            max_items=max(1, len(review_feed)),
        )


def _render_quiz_cards(quizzes: list[dict], key_ns: str) -> None:
    if not quizzes:
        st.info("No quizzes found matching your criteria.")
        return
    cols = st.columns(2)
    for idx, qz in enumerate(quizzes):
        with cols[idx % 2]:
            mins = max(1, qz["time_limit_seconds"] // 60)
            share_url = ui.build_share_url(qz["share_slug"])
            st.markdown(
                f"""
                <div class="clarvo-card">
                    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
                        <span class="clarvo-tag" style="margin:0;">{qz['category']} &bull; {qz['visibility']}</span>
                        {ui.difficulty_badge(qz['difficulty'])}
                    </div>
                    <div style="font-size:16px;font-weight:700;color:#121127;margin:4px 0 4px 0;">{qz['title']}</div>
                    <div style="font-size:13px;color:#6E6C88;margin:0 0 12px 0;line-height:1.4;">{qz.get('description') or 'Timed interactive quiz.'}</div>
                    <div style="border-top:1px solid #F1EFF9;padding-top:10px;font-size:12px;color:#8E8CA6;display:flex;gap:14px;">
                        <span><i class="fa-regular fa-circle-question"></i> {qz['question_count']} Questions</span>
                        <span><i class="fa-regular fa-clock"></i> {mins} min</span>
                        <span><i class="fa-solid fa-bullseye"></i> Pass {qz['passing_percentage']:.0f}%</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Start Quiz", key=f"{key_ns}_start_{qz['id']}", type="primary", use_container_width=True):
                    full = db.get_quiz_with_questions_by_id(qz["id"])
                    if full and full["questions"]:
                        launch_quiz(full)
                    else:
                        st.warning("This quiz has no questions.")
            with c2:
                full = db.get_quiz_with_questions_by_id(qz["id"])
                if full and full["questions"]:
                    pdf_data = pdf_exporter.generate_quiz_sheet_pdf(
                        full["title"], full["category"], full["difficulty"], full["questions"], include_answers=True
                    )
                    st.download_button(
                        "Download PDF",
                        data=pdf_data,
                        file_name=f"{full['share_slug']}_quiz.pdf",
                        mime="application/pdf",
                        key=f"{key_ns}_pdf_{qz['id']}",
                        use_container_width=True,
                    )
            with st.expander("Shareable Quiz Link"):
                st.code(share_url, language="text")


def _render_quick_search_bar(placeholder: str, target_section_attr: str, target_section_name: str, key_name: str) -> str:
    col_s, col_b = st.columns([4, 1])
    with col_s:
        val = st.text_input(
            "Quick Search",
            value=st.session_state.get("quick_search", ""),
            placeholder=placeholder,
            label_visibility="collapsed",
            key=key_name,
        )
        st.session_state["quick_search"] = val
    with col_b:
        if st.button("Search", key=f"{key_name}_btn", type="primary", use_container_width=True):
            st.session_state[target_section_attr] = target_section_name
            st.rerun()
    return val


def render_user_dashboard() -> None:
    attempts = db.get_user_attempts(user["id"])
    badges = db.get_user_achievements(user["id"])
    public_quizzes = db.get_quizzes(include_private=False, include_unpublished=False, public_catalog_only=True)

    total_taken = len(attempts)
    avg_score = round(sum(a["score_percentage"] for a in attempts) / total_taken, 1) if total_taken else 0.0
    best_score = round(max((a["score_percentage"] for a in attempts), default=0.0), 1)
    total_points = sum(a["points_earned"] for a in attempts)

    user_nodes = [
        {"key": "Overview", "fa_icon": "fa-solid fa-table-cells-large", "label": "Overview"},
        {"key": "Explore Quizzes", "fa_icon": "fa-solid fa-magnifying-glass", "label": "Explore Quizzes", "live_ring": True},
        {
            "key": "My Quizzes",
            "fa_icon": "fa-solid fa-wand-magic-sparkles",
            "label": "My Quizzes",
            "children": [
                {"key": "My Quizzes", "fa_icon": "fa-solid fa-sparkles", "label": "AI Generator & Mine"},
                {"key": "Quiz History", "fa_icon": "fa-solid fa-clock-rotate-left", "label": "Quiz History"},
            ],
        },
        {
            "key": "Leaderboard",
            "fa_icon": "fa-solid fa-trophy",
            "label": "Leaderboard",
            "badge": len(badges),
            "children": [
                {"key": "Leaderboard", "fa_icon": "fa-solid fa-medal", "label": "Rankings"},
                {"key": "Achievements", "fa_icon": "fa-solid fa-award", "label": "Achievements"},
                {"key": "Reports", "fa_icon": "fa-solid fa-chart-column", "label": "Reports"},
            ],
        },
        {
            "key": "Settings",
            "fa_icon": "fa-solid fa-gear",
            "label": "Settings",
            "children": [
                {"key": "My Profile", "fa_icon": "fa-solid fa-user", "label": "My Profile"},
                {"key": "Settings", "fa_icon": "fa-solid fa-sliders", "label": "Workspace Info"},
            ],
        },
        {"key": "Logout", "fa_icon": "fa-solid fa-right-from-bracket", "label": "Logout"},
    ]

    with st.sidebar:
        ui.render_clarvo_sidebar_header("Ai Quiz", f"@{user['username']} · User Dashboard")
        picked = ui.render_clarvo_tree_nav(
            user_nodes,
            active_key=st.session_state["user_section"],
            key_prefix="u_nav",
        )
        ui.render_clarvo_goal_card("Mastery goal", total_points, 2000, unit_suffix="pts")

    if picked == "Logout":
        auth.logout_session()
        st.rerun()

    if picked != st.session_state["user_section"]:
        st.session_state["user_section"] = picked
        st.rerun()

    display_name = user.get("full_name") or user["username"]
    ui.render_dashboard_header(
        breadcrumb=f"Ai Quiz &rsaquo; User Dashboard &rsaquo; {picked}",
        title=f"Welcome back, {display_name}" if picked == "Overview" else picked,
        subtitle=f"{total_taken} quizzes completed &bull; {total_points:,} mastery points &bull; {len(badges)} badges",
        display_name=display_name,
        role_label="User",
        avatar_url=user.get("avatar_url", ""),
        badge_count=len(badges),
    )

    search_query = _render_quick_search_bar(
        placeholder="Search quizzes or topics...",
        target_section_attr="user_section",
        target_section_name="Explore Quizzes",
        key_name="u_top_search",
    )

    if picked == "Overview":
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            ui.render_metric_card("Quizzes Attempted", str(total_taken), f"{len(badges)} badges")
        with m2:
            ui.render_metric_card("Average Score", f"{avg_score}%", "Overall accuracy")
        with m3:
            ui.render_metric_card("Best Score", f"{best_score}%", "Personal high")
        with m4:
            ui.render_metric_card("Total Points", f"{total_points:,}", "Goal 2,000 pts")

        ch1, ch2 = st.columns(2)
        with ch1:
            perf_pts = [
                {"label": f"#{i}", "value": round(float(a["score_percentage"]), 1)}
                for i, a in enumerate(reversed(attempts[-10:]), 1)
            ]
            ui.render_performance_area_card(
                points=perf_pts,
                title="Score Performance",
                subtitle="Score trend across recent attempts",
                pill_label="Trend",
                unit_suffix="%",
            )

        with ch2:
            if attempts:
                df_wk = pd.DataFrame(attempts)
                df_wk["Date"] = df_wk["completed_at"].str[:10]
                daily_pts = df_wk.groupby("Date")["points_earned"].sum().tail(6)
                groups_u = [{"label": str(k)[5:], "points": int(v)} for k, v in daily_pts.items()]
            else:
                groups_u = [
                    {"label": "Day 1", "points": 0},
                    {"label": "Day 2", "points": 0},
                    {"label": "Day 3", "points": 0},
                ]
            ui.render_registration_growth_card(
                groups=groups_u,
                series_meta=[{"key": "points", "label": "Points Earned", "color": "#5445D6"}],
                title="Daily Points Earned",
                subtitle="Mastery points collected by date",
                pill_label="Points",
            )

        a1, a2 = st.columns(2)
        with a1:
            u_act_items = [
                {
                    "icon": "fa-solid fa-circle-check",
                    "actor": act.get("quiz_title", "Quiz"),
                    "action": f"scored {float(act.get('score_percentage', 0.0)):.1f}% (+{int(act.get('points_earned', 0))} pts)",
                    "timestamp": act.get("completed_at", ""),
                }
                for act in attempts[:5]
            ]
            ui.render_activity_feed_card(title="Recent Quiz Activity", items=u_act_items, empty_text="No attempts yet.")

        with a2:
            u_badge_items = [
                {
                    "icon": "fa-solid fa-award",
                    "actor": b.get("badge_title", "Badge"),
                    "action": f"unlocked — {b.get('badge_description', '')}",
                    "timestamp": b.get("awarded_at", ""),
                }
                for b in badges[:5]
            ]
            ui.render_activity_feed_card(title="Recent Achievements", items=u_badge_items, empty_text="Complete quizzes to unlock badges.")

        st.markdown("<div class='clarvo-section-title' style='margin-top:0.5rem;'>Recommended Quizzes</div>", unsafe_allow_html=True)
        _render_quiz_cards(public_quizzes[:4], "u_rec")

    elif picked == "Explore Quizzes":
        f1, f2, f3 = st.columns([2, 1, 1])
        with f1:
            q_search = st.text_input("Search quizzes", value=search_query, placeholder="Title, topic, description...")
        with f2:
            q_cat = st.selectbox("Category", ["All"] + db.get_category_names())
        with f3:
            q_diff = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])
        filtered = db.get_quizzes(search=q_search, category=q_cat, difficulty=q_diff, include_private=False, public_catalog_only=True)
        _render_quiz_cards(filtered, "u_exp")

    elif picked == "My Quizzes":
        with st.form("user_gen_quiz_form"):
            st.markdown("<div class='clarvo-section-title'>Generate AI Quiz</div>", unsafe_allow_html=True)
            topic = st.text_input("Topic", placeholder="e.g., Data Structures, World History, SQL")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                count = st.slider("Questions", 1, 12, 5)
            with c2:
                diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
            with c3:
                cat = st.selectbox("Category", db.get_category_names() or ["General Knowledge"])
            with c4:
                mins = st.number_input("Time Limit (mins)", 1, 60, max(1, int(db.get_setting("default_time_limit", "300")) // 60))
            vis = st.selectbox("Visibility", ["Public", "Unlisted"])
            if st.form_submit_button("Generate & Save Quiz", type="primary"):
                if not topic.strip():
                    st.warning("Please enter a quiz topic.")
                else:
                    with st.spinner("Generating quiz with Groq..."):
                        try:
                            qs = quiz_engine.generate_ai_quiz(topic.strip(), count, diff)
                            _, slug = db.save_quiz_to_db(
                                title=f"{topic.strip().title()} Quiz",
                                description=f"{diff} quiz on {topic.strip()}.",
                                category=cat,
                                difficulty=diff,
                                time_limit_seconds=int(mins) * 60,
                                questions=qs,
                                created_by=user["id"],
                                passing_percentage=float(db.get_setting("default_passing_score", "60")),
                                visibility=vis,
                                is_published=1,
                            )
                            st.success(f"Quiz created! Share link: `{ui.build_share_url(slug)}`")
                            st.rerun()
                        except Exception as exc:
                            st.error(str(exc))

        st.markdown("<div class='clarvo-section-title' style='margin-top:0.5rem;'>Quizzes Created by You</div>", unsafe_allow_html=True)
        mine = db.get_quizzes(creator_id=user["id"], include_private=True, include_unpublished=True, public_catalog_only=False)
        _render_quiz_cards(mine, "u_mine")

    elif picked == "Quiz History":
        if not attempts:
            st.info("No quiz attempts recorded yet.")
        else:
            h1, h2, h3 = st.columns([2, 1, 1])
            with h1:
                h_q = st.text_input("Search attempt by quiz title", value=search_query)
            with h2:
                h_min = st.slider("Min Score %", 0, 100, 0)
            with h3:
                h_sort = st.selectbox("Sort", ["Newest", "Highest Score", "Fastest"])

            rows = [a for a in attempts if h_q.strip().lower() in a["quiz_title"].lower() and a["score_percentage"] >= h_min]
            if h_sort == "Highest Score":
                rows.sort(key=lambda x: x["score_percentage"], reverse=True)
            elif h_sort == "Fastest":
                rows.sort(key=lambda x: x["time_taken_seconds"])

            history_feed = [
                {
                    "icon": "fa-solid fa-circle-check" if att.get("passed") else "fa-solid fa-circle-xmark",
                    "actor": att["quiz_title"],
                    "action": f"scored {att['score_percentage']:.1f}% ({att['correct_answers']}/{att['total_questions']} correct, +{att['points_earned']} pts)",
                    "timestamp": att["completed_at"],
                }
                for att in rows[:10]
            ]
            ui.render_activity_feed_card(title="Attempt Summary", items=history_feed, empty_text="No matching attempts.", max_items=max(1, len(history_feed)))

            for att in rows:
                mins, secs = divmod(att["time_taken_seconds"], 60)
                verdict = "Passed" if att.get("passed") else "Failed"
                with st.expander(
                    f"{att['quiz_title']} — {att['score_percentage']:.1f}% ({verdict}) | {att['correct_answers']}/{att['total_questions']} | {mins}m {secs}s"
                ):
                    st.write(f"**Points Earned:** +{att['points_earned']} | **Timed Out:** {'Yes' if att['timed_out'] else 'No'}")
                    pdf_bytes = pdf_exporter.generate_attempt_report_pdf(att, user["username"])
                    st.download_button(
                        "Download Report PDF",
                        data=pdf_bytes,
                        file_name=f"history_{att['id']}.pdf",
                        mime="application/pdf",
                        key=f"hist_pdf_{att['id']}",
                    )
                    for i, item in enumerate(att["answers_snapshot"], 1):
                        mark = "✅" if item["is_correct"] else "❌"
                        st.markdown(f"**Q{i}. {item['question']}** {mark} — Yours: `{item['selected_answer']}` | Correct: `{item['correct_answer']}`\n\n_{item.get('explanation', '')}_")

    elif picked == "Leaderboard":
        period = st.radio("Period", ["All-Time", "Monthly", "Weekly"], horizontal=True)
        lb = db.get_leaderboard(period=period)
        if lb:
            lb_feed = [
                {
                    "actor": row["username"],
                    "action": f"ranked #{idx} with {row['total_points']:,} pts ({row['average_score']:.1f}% avg)",
                    "subtext": f"{row['quizzes_completed']} quizzes completed · {row['badge_count']} badges",
                }
                for idx, row in enumerate(lb[:10], 1)
            ]
            ui.render_activity_feed_card(title=f"{period} Top Learners", items=lb_feed, empty_text="No rankings yet.", max_items=max(1, len(lb_feed)))

            df_lb = pd.DataFrame(lb)[["username", "total_points", "quizzes_completed", "average_score", "badge_count"]].copy()
            df_lb.insert(0, "Rank", range(1, len(df_lb) + 1))
            df_lb.columns = ["Rank", "Username", "Points", "Completed", "Avg Score %", "Badges"]
            ui.render_clean_table(df_lb)
        else:
            st.info("No leaderboard entries for this period yet.")

    elif picked == "Achievements":
        if not badges:
            st.info("No badges earned yet. Complete quizzes and pass challenges to unlock badges.")
        else:
            all_badges_feed = [
                {
                    "icon": "fa-solid fa-award",
                    "actor": b["badge_title"],
                    "action": f"— {b['badge_description']}",
                    "timestamp": b["awarded_at"],
                }
                for b in badges
            ]
            ui.render_activity_feed_card(title="Unlocked Achievements", items=all_badges_feed, empty_text="No badges yet.", max_items=max(1, len(all_badges_feed)))

    elif picked == "Reports":
        if not attempts:
            st.info("Complete a quiz to generate PDF performance reports.")
        else:
            df_u_rep = pd.DataFrame(attempts)
            ui.render_clean_table(
                df_u_rep[["quiz_title", "score_percentage", "passed", "correct_answers", "total_questions", "points_earned", "completed_at"]]
            )
            latest = attempts[0]
            pdf_bytes = pdf_exporter.generate_attempt_report_pdf(latest, user["username"])
            st.download_button(
                "Download Latest Attempt Report PDF",
                data=pdf_bytes,
                file_name=f"latest_report_{user['username']}.pdf",
                mime="application/pdf",
                type="primary",
            )

    elif picked == "My Profile":
        with st.form("user_profile_form"):
            st.markdown("<div class='clarvo-section-title'>Edit Profile Details</div>", unsafe_allow_html=True)
            fname = st.text_input("Full Name", value=user.get("full_name", ""))
            email = st.text_input("Email", value=user.get("email", ""))
            avatar = st.text_input("Profile Picture URL", value=user.get("avatar_url", ""))
            bio = st.text_area("Bio", value=user.get("bio", ""))
            if st.form_submit_button("Save Profile", type="primary"):
                ok, msg = db.update_user_profile(user["id"], fname, email, bio, avatar)
                if ok:
                    auth.refresh_current_user()
                    st.success(msg)
                else:
                    st.error(msg)

    elif picked == "Settings":
        ui.render_activity_feed_card(
            title="Workspace Configuration",
            items=[
                {
                    "icon": "fa-solid fa-palette",
                    "actor": "Ai Quiz Light Workspace",
                    "action": "is active with soft off-white canvas and unified cards",
                    "subtext": "Theme · Active",
                }
            ],
            max_items=1,
        )

    ui.render_footer(_brand_name())


def render_admin_dashboard() -> None:
    if not auth.is_admin():
        st.error("Forbidden: Administrator access only.")
        st.stop()

    stats = db.get_platform_stats()
    users_all = db.get_all_users()
    quizzes_all = db.get_quizzes(include_private=True, include_unpublished=True, public_catalog_only=False)
    attempts_all = db.get_all_attempts_admin(limit=300)

    admin_nodes = [
        {"key": "Overview", "fa_icon": "fa-solid fa-table-cells-large", "label": "Overview"},
        {"key": "Explore Quizzes", "fa_icon": "fa-solid fa-magnifying-glass", "label": "Explore Quizzes", "live_ring": True},
        {"key": "Live Analytics", "fa_icon": "fa-solid fa-tower-broadcast", "label": "Live Analytics"},
        {
            "key": "Audience",
            "fa_icon": "fa-solid fa-user-group",
            "label": "Audience",
            "children": [
                {"key": "Audience", "fa_icon": "fa-solid fa-users", "label": "Registered Users"},
                {"key": "Manage Users", "fa_icon": "fa-solid fa-user-shield", "label": "Manage Users"},
                {"key": "User Plans", "fa_icon": "fa-solid fa-credit-card", "label": "User Plans"},
            ],
        },
        {
            "key": "Quiz Library",
            "fa_icon": "fa-solid fa-clapperboard",
            "label": "Quiz Library",
            "children": [
                {"key": "Quiz Library", "fa_icon": "fa-solid fa-book-open", "label": "All Quizzes"},
                {"key": "Create Quiz", "fa_icon": "fa-solid fa-wand-magic-sparkles", "label": "Create Quiz"},
                {"key": "Quiz Categories", "fa_icon": "fa-solid fa-tags", "label": "Categories"},
            ],
        },
        {
            "key": "Campaigns",
            "fa_icon": "fa-solid fa-crosshairs",
            "label": "Campaigns",
            "badge": len(quizzes_all),
            "children": [
                {"key": "Campaigns", "fa_icon": "fa-solid fa-link", "label": "Share Links"},
                {"key": "Quiz Attempts", "fa_icon": "fa-solid fa-file-lines", "label": "Quiz Attempts"},
            ],
        },
        {
            "key": "Reports",
            "fa_icon": "fa-solid fa-chart-column",
            "label": "Reports",
            "children": [
                {"key": "Reports", "fa_icon": "fa-solid fa-chart-line", "label": "Analytics & CSV"},
            ],
        },
        {
            "key": "Settings",
            "fa_icon": "fa-solid fa-gear",
            "label": "Settings",
            "children": [
                {"key": "Groq AI Settings", "fa_icon": "fa-solid fa-bolt", "label": "Groq AI Settings"},
                {"key": "Platform Settings", "fa_icon": "fa-solid fa-sliders", "label": "General Settings"},
            ],
        },
        {"key": "Logout", "fa_icon": "fa-solid fa-right-from-bracket", "label": "Logout"},
    ]

    with st.sidebar:
        ui.render_clarvo_sidebar_header("Ai Quiz", f"@{user['username']} · Admin Studio")
        picked = ui.render_clarvo_tree_nav(
            admin_nodes,
            active_key=st.session_state["admin_section"],
            key_prefix="a_nav",
        )
        ui.render_clarvo_goal_card("Attempt goal", stats["total_attempts"], 100, unit_suffix="runs")

    if picked == "Logout":
        auth.logout_session()
        st.rerun()

    if picked != st.session_state["admin_section"]:
        st.session_state["admin_section"] = picked
        st.rerun()

    display_name = user.get("full_name") or user["username"]
    ui.render_dashboard_header(
        breadcrumb=f"Ai Quiz &rsaquo; {picked}",
        title=f"Good afternoon, {display_name}" if picked == "Overview" else picked,
        subtitle=f"{stats['total_users']} users &bull; {stats['total_quizzes']} quizzes &bull; {stats['total_attempts']} attempts recorded",
        display_name=display_name,
        role_label="Administrator",
        avatar_url=user.get("avatar_url", ""),
        badge_count=len(attempts_all),
    )

    search_query = _render_quick_search_bar(
        placeholder="Search quizzes, users, or attempts...",
        target_section_attr="admin_section",
        target_section_name="Explore Quizzes",
        key_name="a_top_search",
    )

    if picked == "Explore Quizzes":
        f1, f2, f3 = st.columns([2, 1, 1])
        with f1:
            q_search = st.text_input("Search quizzes", value=search_query, placeholder="Title, topic, description...", key="a_exp_q")
        with f2:
            q_cat = st.selectbox("Category", ["All"] + db.get_category_names(), key="a_exp_cat")
        with f3:
            q_diff = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"], key="a_exp_diff")
        filtered = db.get_quizzes(
            search=q_search,
            category=q_cat,
            difficulty=q_diff,
            include_private=True,
            include_unpublished=True,
            public_catalog_only=False,
        )
        _render_quiz_cards(filtered, "a_exp")

    elif picked == "Overview":
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            ui.render_metric_card("Total Users", str(stats["total_users"]), f"{stats['active_users']} active")
        with c2:
            ui.render_metric_card("Active Users", str(stats["active_users"]), "Live accounts")
        with c3:
            ui.render_metric_card("Total Quizzes", str(stats["total_quizzes"]), "Catalog items")
        with c4:
            ui.render_metric_card("Total Attempts", str(stats["total_attempts"]), "All-time runs")
        with c5:
            ui.render_metric_card("Avg Performance", f"{stats['average_score']}%", "Mean score")

        g1, g2 = st.columns(2)
        with g1:
            groups_data, series_defs = _build_registration_growth_payload(users_all)
            ui.render_registration_growth_card(
                groups=groups_data,
                series_meta=series_defs,
                title="User Registration Growth",
                subtitle="Account signups by period",
                pill_label="Growth",
            )

        with g2:
            perf_points = _build_performance_points(attempts_all)
            ui.render_performance_area_card(
                points=perf_points,
                title="Quiz Performance Analytics",
                subtitle="Average score trend across quizzes",
                pill_label="Analytics",
            )

        r1, r2, r3 = st.columns(3)
        with r1:
            ui.render_activity_feed_card(
                title="Latest Registered Users",
                items=_build_latest_users_feed(users_all),
                empty_text="No registered users yet.",
            )

        with r2:
            ui.render_activity_feed_card(
                title="Recently Completed Quizzes",
                items=_build_completed_quizzes_feed(attempts_all),
                empty_text="No completed quizzes yet.",
            )

        with r3:
            ui.render_activity_feed_card(
                title="Recently Created Quizzes",
                items=_build_created_quizzes_feed(quizzes_all),
                empty_text="No quizzes created yet.",
            )

    elif picked == "Live Analytics":
        if attempts_all:
            df_live = pd.DataFrame(attempts_all)
            df_live["Date"] = df_live["completed_at"].str[:10]
            l1, l2 = st.columns(2)
            with l1:
                daily_cnt = df_live.groupby("Date")["id"].count().tail(6)
                groups_live = [{"label": str(k)[5:], "runs": int(v)} for k, v in daily_cnt.items()]
                ui.render_registration_growth_card(
                    groups=groups_live,
                    series_meta=[{"key": "runs", "label": "Quiz Runs", "color": "#5445D6"}],
                    title="Daily Quiz Participation",
                    subtitle="Completed quiz runs per day",
                    pill_label="Live",
                )
            with l2:
                pass_by_q = (df_live.groupby("quiz_title")["passed"].mean() * 100).round(1)
                pass_pts = [{"label": str(k), "value": float(v)} for k, v in pass_by_q.items()]
                ui.render_performance_area_card(
                    points=pass_pts,
                    title="Pass Rate by Quiz",
                    subtitle="Percentage of learners passing each quiz",
                    pill_label="Pass Rate",
                )

            ui.render_activity_feed_card(
                title="Live Attempt Stream",
                items=_build_completed_quizzes_feed(attempts_all),
                empty_text="No attempts yet.",
                max_items=8,
            )

            ui.render_clean_table(
                df_live[["id", "username", "quiz_title", "score_percentage", "passed", "points_earned", "completed_at"]].head(25)
            )
        else:
            st.info("No live attempt activity recorded yet.")

    elif picked in ("Audience", "Manage Users"):
        q_aud = st.text_input("Filter users by username, email, or name", value=search_query)
        filtered_users = [
            u for u in users_all
            if q_aud.strip().lower() in f"{u['username']} {u['email']} {u.get('full_name', '')}".lower()
        ] or users_all

        ui.render_clean_table(
            pd.DataFrame(filtered_users)[["id", "username", "email", "full_name", "role", "is_active", "quizzes_completed", "total_points"]]
        )
        u_map = {f"{u['id']} — {u['username']} ({u['role']})": u for u in users_all}
        sel_key = st.selectbox("Select User", list(u_map.keys()))
        target = u_map[sel_key]

        with st.form("admin_user_form"):
            st.markdown("<div class='clarvo-section-title'>Manage Selected User</div>", unsafe_allow_html=True)
            fname = st.text_input("Full Name", value=target["full_name"])
            role = st.selectbox("Role", ["user", "admin"], index=0 if target["role"] == "user" else 1)
            active = st.checkbox("Active", value=bool(target["is_active"]))
            b1, b2 = st.columns(2)
            with b1:
                if st.form_submit_button("Save User", type="primary"):
                    db.admin_update_user(target["id"], role, 1 if active else 0, fname)
                    st.success("User updated.")
                    st.rerun()
            with b2:
                if st.form_submit_button("Delete User"):
                    if target["id"] == user["id"]:
                        st.error("Cannot delete your own logged-in admin account.")
                    else:
                        db.admin_delete_user(target["id"])
                        st.warning("User deleted.")
                        st.rerun()

    elif picked == "Quiz Library":
        if not quizzes_all:
            st.info("No quizzes exist yet.")
            return

        lib_filter = st.text_input("Filter library by title or category", value=search_query)
        matching_quizzes = [
            q for q in quizzes_all
            if lib_filter.strip().lower() in f"{q['title']} {q['category']} {q['difficulty']}".lower()
        ] or quizzes_all

        q_map = {f"{q['id']} — {q['title']} [{q['visibility']} | {'Published' if q['is_published'] else 'Draft'}]": q for q in matching_quizzes}
        sel_q = st.selectbox("Select Quiz to Edit", list(q_map.keys()))
        full_q = db.get_quiz_with_questions_by_id(q_map[sel_q]["id"])
        if not full_q:
            return

        share_url = ui.build_share_url(full_q["share_slug"])
        with st.container(border=True):
            st.markdown("<div class='clarvo-section-title'>Permanent Shareable Link</div>", unsafe_allow_html=True)
            st.code(share_url, language="text")

        with st.form("admin_edit_quiz_full"):
            st.markdown("<div class='clarvo-section-title'>Edit Quiz & Questions</div>", unsafe_allow_html=True)
            title = st.text_input("Title", value=full_q["title"])
            desc = st.text_area("Description", value=full_q["description"])
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                cats = db.get_category_names()
                cat = st.selectbox("Category", cats, index=cats.index(full_q["category"]) if full_q["category"] in cats else 0)
            with c2:
                diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=["Easy", "Medium", "Hard"].index(full_q["difficulty"]))
            with c3:
                dur = st.number_input("Duration (seconds)", 30, 7200, int(full_q["time_limit_seconds"]))
            with c4:
                pass_pct = st.number_input("Passing %", 0.0, 100.0, float(full_q["passing_percentage"]))

            v1, v2, v3 = st.columns(3)
            with v1:
                vis = st.selectbox("Visibility", ["Public", "Unlisted", "Private"], index=["Public", "Unlisted", "Private"].index(full_q["visibility"]))
            with v2:
                pub = st.checkbox("Published", value=bool(full_q["is_published"]))
            with v3:
                feat = st.checkbox("Featured", value=bool(full_q["is_featured"]))

            st.markdown("#### Edit Questions & Answers")
            edited_questions = []
            for idx, q_item in enumerate(full_q["questions"]):
                with st.expander(f"Question {idx + 1}: {q_item['question'][:60]}"):
                    q_txt = st.text_input("Question Text", value=q_item["question"], key=f"eq_t_{full_q['id']}_{idx}")
                    opts = [
                        st.text_input(f"Option {o_i + 1}", value=q_item["options"][o_i], key=f"eq_o_{full_q['id']}_{idx}_{o_i}")
                        for o_i in range(4)
                    ]
                    ans_idx = opts.index(q_item["answer"]) if q_item["answer"] in opts else 0
                    ans_val = st.selectbox("Correct Answer", opts, index=min(ans_idx, 3), key=f"eq_a_{full_q['id']}_{idx}")
                    exp_val = st.text_input("Explanation", value=q_item.get("explanation", ""), key=f"eq_e_{full_q['id']}_{idx}")
                    edited_questions.append({"question": q_txt, "options": opts, "answer": ans_val, "explanation": exp_val})

            s1, s2 = st.columns(2)
            with s1:
                if st.form_submit_button("Save Quiz Changes", type="primary"):
                    db.update_quiz_full(
                        quiz_id=full_q["id"],
                        title=title,
                        description=desc,
                        category=cat,
                        difficulty=diff,
                        time_limit_seconds=int(dur),
                        passing_percentage=float(pass_pct),
                        visibility=vis,
                        is_published=1 if pub else 0,
                        is_featured=1 if feat else 0,
                        questions=edited_questions,
                    )
                    st.success("Quiz updated with share link preserved.")
                    st.rerun()
            with s2:
                if st.form_submit_button("Delete Quiz"):
                    db.delete_quiz(full_q["id"])
                    st.warning("Quiz deleted.")
                    st.rerun()

    elif picked == "Create Quiz":
        with st.form("admin_create_ai_quiz"):
            st.markdown("<div class='clarvo-section-title'>Create New AI Quiz</div>", unsafe_allow_html=True)
            topic = st.text_input("Quiz Topic", placeholder="e.g., Cloud Architecture, Operating Systems, Biology")
            desc = st.text_input("Description (optional)", placeholder="Short quiz overview")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                count = st.slider("Questions", 1, 15, 5)
            with c2:
                diff = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
            with c3:
                cat = st.selectbox("Category", db.get_category_names() or ["General Knowledge"])
            with c4:
                vis = st.selectbox("Visibility", ["Public", "Unlisted", "Private"])
            t1, t2, t3 = st.columns(3)
            with t1:
                dur_s = st.number_input("Duration (seconds)", 30, 7200, int(db.get_setting("default_time_limit", "300")))
            with t2:
                pass_p = st.number_input("Passing %", 0.0, 100.0, float(db.get_setting("default_passing_score", "60")))
            with t3:
                pub_now = st.checkbox("Publish Immediately", value=True)

            if st.form_submit_button("Generate & Save Quiz", type="primary"):
                if not topic.strip():
                    st.warning("Enter a topic.")
                else:
                    with st.spinner("Generating via Groq AI..."):
                        try:
                            qs = quiz_engine.generate_ai_quiz(topic.strip(), count, diff)
                            _, slug = db.save_quiz_to_db(
                                title=f"{topic.strip().title()} Quiz",
                                description=desc.strip() or f"{diff} quiz covering {topic.strip()}.",
                                category=cat,
                                difficulty=diff,
                                time_limit_seconds=int(dur_s),
                                questions=qs,
                                created_by=user["id"],
                                passing_percentage=float(pass_p),
                                visibility=vis,
                                is_published=1 if pub_now else 0,
                            )
                            st.success(f"Quiz saved! Shareable URL: `{ui.build_share_url(slug)}`")
                        except Exception as exc:
                            st.error(str(exc))

    elif picked == "Quiz Categories":
        cats_det = db.get_categories_detailed()
        if cats_det:
            cat_feed = [
                {
                    "icon": "fa-solid fa-tag",
                    "actor": c["name"],
                    "action": f"— {c.get('description') or 'Quiz category'}",
                    "subtext": f"{c['quiz_count']} quizzes in category",
                }
                for c in cats_det
            ]
            ui.render_activity_feed_card(title="Categories Overview", items=cat_feed, empty_text="No categories yet.", max_items=max(1, len(cat_feed)))
        with st.form("add_cat_form"):
            st.markdown("<div class='clarvo-section-title'>Add New Category</div>", unsafe_allow_html=True)
            cname = st.text_input("New Category Name")
            cdesc = st.text_input("Description")
            if st.form_submit_button("Add Category", type="primary"):
                ok, msg = db.add_category(cname, cdesc)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    elif picked == "Campaigns":
        camp_feed = [
            {
                "icon": "fa-solid fa-link",
                "actor": qz["title"],
                "action": f"({qz['visibility']} · {'Published' if qz['is_published'] else 'Draft'})",
                "subtext": ui.build_share_url(qz["share_slug"]),
            }
            for qz in quizzes_all
        ]
        ui.render_activity_feed_card(title="Active Share Links", items=camp_feed, empty_text="No quizzes available.", max_items=max(1, len(camp_feed)))
        for qz in quizzes_all:
            link = ui.build_share_url(qz["share_slug"])
            with st.expander(f"Copy Link — {qz['title']}"):
                st.code(link, language="text")

    elif picked == "User Plans":
        p1, p2 = st.columns(2)
        with p1:
            ui.render_metric_card("Standard Learner Plan", "Active", "Quizzes, history & leaderboard")
        with p2:
            ui.render_metric_card("Administrator Plan", "Full Access", "Groq AI, campaigns & user controls")
        ui.render_clean_table(
            pd.DataFrame(users_all)[["id", "username", "role", "is_active", "quizzes_completed", "total_points"]]
        )

    elif picked == "Quiz Attempts":
        if attempts_all:
            ui.render_clean_table(
                pd.DataFrame(attempts_all)[
                    ["id", "username", "quiz_title", "score_percentage", "passed", "correct_answers", "total_questions", "points_earned", "time_taken_seconds", "completed_at"]
                ]
            )
        else:
            st.info("No attempts recorded yet.")

    elif picked == "Reports":
        if attempts_all:
            df_r = pd.DataFrame(attempts_all)
            ui.render_metric_card("Overall Pass Rate", f"{df_r['passed'].mean() * 100:.1f}%", f"{len(df_r)} total attempts")
            q_counts = df_r.groupby("quiz_title")["id"].count()
            groups_rep = [{"label": str(k)[:10], "attempts": int(v)} for k, v in q_counts.items()]
            ui.render_registration_growth_card(
                groups=groups_rep,
                series_meta=[{"key": "attempts", "label": "Attempts", "color": "#5445D6"}],
                title="Attempts by Quiz",
                subtitle="Total submissions across quiz catalog",
                pill_label="Report",
            )
            st.download_button(
                "Export Attempts CSV",
                data=df_r.drop(columns=["answers_snapshot_json"]).to_csv(index=False),
                file_name="quiz_attempts_report.csv",
                mime="text/csv",
                type="primary",
            )
        else:
            st.info("No attempt data available for reporting.")

    elif picked == "Groq AI Settings":
        cfg = db.get_groq_settings()
        st.info(f"Stored Key Status: `{quiz_engine.mask_api_key(cfg.get('api_key', ''))}` (Never exposed to regular users)")

        with st.form("groq_settings_form"):
            st.markdown("<div class='clarvo-section-title'>Groq Model & API Configuration</div>", unsafe_allow_html=True)
            new_key = st.text_input(
                "Groq API Key (leave unchanged to keep current key, or enter new key)",
                value=cfg.get("api_key", ""),
                type="password",
            )
            models = quiz_engine.FREE_GROQ_MODELS
            cur_model = cfg.get("model", models[0])
            sel_model = st.selectbox("Model Selection", models, index=models.index(cur_model) if cur_model in models else 0)
            temp = st.slider("Temperature", 0.0, 1.5, float(cfg.get("temperature", 0.4)), 0.1)
            max_tok = st.number_input("Maximum Tokens", 256, 8192, int(cfg.get("max_tokens", 2048)), 128)
            sys_p = st.text_area("AI Instructions / System Prompt", value=cfg.get("system_prompt", ""), height=100)

            s_col, t_col = st.columns(2)
            with s_col:
                save_btn = st.form_submit_button("Save Settings", type="primary")
            with t_col:
                test_btn = st.form_submit_button("Test API Connection")

        if save_btn:
            db.save_groq_settings(new_key, sel_model, temp, int(max_tok), sys_p)
            st.success("Groq AI settings saved to database.")
            st.rerun()

        if test_btn:
            with st.spinner("Testing Groq API connection..."):
                ok, msg = quiz_engine.test_groq_connection(new_key, sel_model)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

    elif picked == "Platform Settings":
        with st.form("gen_settings_form"):
            st.markdown("<div class='clarvo-section-title'>General Platform Rules</div>", unsafe_allow_html=True)
            pname = st.text_input("Platform Name", value=_brand_name())
            base_url = st.text_input("Public Base URL (optional, e.g. https://yourapp.streamlit.app)", value=st.session_state.get("public_base_url", ""))
            def_tl = st.number_input("Default Quiz Timer (seconds)", 30, 7200, int(db.get_setting("default_time_limit", "300")))
            def_pass = st.number_input("Default Passing Score (%)", 0, 100, int(db.get_setting("default_passing_score", "60")))
            pts_c = st.number_input("Points per Correct Answer", 10, 1000, int(db.get_setting("points_per_correct", "100")))
            spd_b = st.number_input("Max Speed Bonus", 0, 500, int(db.get_setting("speed_bonus_max", "50")))
            reg_on = st.checkbox("Allow Public Registration", value=db.get_setting("allow_public_registration", "1") == "1")
            if st.form_submit_button("Save General Settings", type="primary"):
                db.set_setting("platform_name", pname)
                db.set_setting("default_time_limit", str(def_tl))
                db.set_setting("default_passing_score", str(def_pass))
                db.set_setting("points_per_correct", str(pts_c))
                db.set_setting("speed_bonus_max", str(spd_b))
                db.set_setting("allow_public_registration", "1" if reg_on else "0")
                st.session_state["public_base_url"] = base_url.strip()
                st.success("General settings saved.")

    ui.render_footer(_brand_name())


pending_slug = st.session_state.get("pending_quiz_slug")

if pending_slug and not st.session_state.get("active_quiz"):
    render_shared_quiz_gate(pending_slug)
elif not user:
    render_auth_screen()
elif st.session_state.get("active_quiz"):
    render_active_quiz_runner()
elif user["role"] == "admin":
    render_admin_dashboard()
else:
    render_user_dashboard()
