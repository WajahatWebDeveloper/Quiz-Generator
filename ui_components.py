
import html
import streamlit as st
import streamlit.components.v1 as components


def inject_clarvo_light_theme() -> None:
    st.markdown(
        """
        <style>
        /* =========================================
           CLARVO GLOBAL THEME
        ========================================= */

        html, body, :root, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"] {
            color-scheme: light !important;
            background: #F4F3FA !important;
            color: #121127 !important;
            font-family: Inter, -apple-system, BlinkMacSystemFont,
                "Segoe UI", Roboto, sans-serif !important;
        }

        .stApp {
            background:
                radial-gradient(
                    circle at 15% 10%,
                    rgba(117, 91, 230, 0.07),
                    transparent 30%
                ),
                #F4F3FA !important;
        }

        [data-testid="stHeader"] {
            background: rgba(244,243,250,0.75) !important;
            backdrop-filter: blur(15px);
        }

        /* =========================================
           FROSTED GLASS SIDEBAR
        ========================================= */

        [data-testid="stSidebar"] {
            background: rgba(255,255,255,0.78) !important;
            backdrop-filter: blur(24px) saturate(160%) !important;
            -webkit-backdrop-filter: blur(24px) saturate(160%) !important;
            border-right: 1px solid rgba(91,63,217,0.12) !important;
            box-shadow: 8px 0 35px rgba(42,34,91,0.045) !important;
        }

        [data-testid="stSidebar"] > div:first-child {
            background: rgba(255,255,255,0.72) !important;
            backdrop-filter: blur(24px) !important;
        }

        [data-testid="stSidebar"] .block-container {
            padding: 1.4rem 1rem 1.5rem !important;
        }

        [data-testid="stSidebar"] hr {
            border-color: rgba(91,63,217,0.12) !important;
        }

        /* =========================================
           GLOBAL TEXT
        ========================================= */

        h1, h2, h3, h4, h5, h6,
        p, span, li, label,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricValue"] div {
            color: #121127 !important;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #77748F !important;
        }

        /* =========================================
           BRAND HEADER
        ========================================= */

        .clarvo-brand-card {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px 8px 20px;
            margin-bottom: 18px;
            border-bottom: 1px solid rgba(91,63,217,0.12);
        }

        .clarvo-brand-icon {
            width: 44px;
            height: 44px;
            min-width: 44px;
            border-radius: 14px;
            background: linear-gradient(135deg,#7258F5,#4933C5);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-weight: 800;
            font-size: 21px;
            box-shadow: 0 7px 20px rgba(91,63,217,0.25);
        }

        .clarvo-status-row {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.76rem;
            color: #77748F !important;
            margin-bottom: 20px;
            padding-left: 8px;
        }

        .clarvo-dot-green {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #10B981;
            display: inline-block;
            box-shadow: 0 0 0 4px rgba(16,185,129,0.10);
        }

        .clarvo-nav-heading {
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1.3px;
            text-transform: uppercase;
            color: #8985A5 !important;
            margin: 20px 10px 9px;
        }

        /* =========================================
           SIDEBAR NAVIGATION
        ========================================= */

        [data-testid="stSidebar"] div[data-testid="stButton"] {
            margin: 4px 0;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button {
            width: 100%;
            min-height: 44px;
            text-align: left !important;
            justify-content: flex-start !important;
            background: transparent !important;
            color: #45415F !important;
            border: 1px solid transparent !important;
            border-radius: 13px !important;
            padding: 10px 14px !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            transition: all 0.22s ease !important;
            box-shadow: none !important;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button p,
        [data-testid="stSidebar"] div[data-testid="stButton"] > button span {
            color: #45415F !important;
            -webkit-text-fill-color: #45415F !important;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
            background: rgba(91,63,217,0.075) !important;
            border-color: rgba(91,63,217,0.10) !important;
            transform: translateX(3px);
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(110deg,#6548E8,#5135CB) !important;
            border: 1px solid rgba(255,255,255,0.2) !important;
            color: #FFFFFF !important;
            box-shadow: 0 7px 18px rgba(91,63,217,0.23) !important;
            transform: translateX(2px);
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] p,
        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] span {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] button,
        [data-testid="stSidebar"] button p {
            transition: all 0.22s ease !important;
        }

        /* =========================================
           MAIN CONTENT
        ========================================= */

        [data-testid="stMainBlockContainer"] {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
        }

        .clarvo-header-banner {
            background: rgba(255,255,255,0.82);
            border: 1px solid rgba(230,228,242,0.9);
            border-radius: 20px;
            padding: 1.6rem 1.8rem;
            margin-bottom: 1.3rem;
            box-shadow: 0 8px 28px rgba(21,19,43,0.045);
            backdrop-filter: blur(16px);
        }

        .clarvo-breadcrumb {
            font-size: 0.78rem;
            color: #8985A5 !important;
            margin-bottom: 0.4rem;
        }

        .clarvo-tag {
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            background: #EFECFB;
            color: #5B3FD9 !important;
            margin-bottom: 0.5rem;
        }

        .clarvo-card {
            background: rgba(255,255,255,0.88);
            border: 1px solid #E6E4F2;
            border-radius: 17px;
            padding: 1.2rem 1.3rem;
            box-shadow: 0 6px 20px rgba(21,19,43,0.04);
            transition: transform 0.2s ease,
                        border-color 0.2s ease,
                        box-shadow 0.2s ease;
            margin-bottom: 0.8rem;
        }

        .clarvo-card:hover {
            transform: translateY(-3px);
            border-color: #C7C1F2;
            box-shadow: 0 12px 28px rgba(91,63,217,0.09);
        }

        .clarvo-section-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #121127 !important;
            padding-bottom: 0.6rem;
            margin-bottom: 0.8rem;
            border-bottom: 1px solid #ECEAF6;
        }

        .clarvo-metric-label {
            font-size: 0.76rem;
            font-weight: 600;
            color: #77748F !important;
            margin-bottom: 0.3rem;
        }

        .clarvo-metric-val {
            font-size: 1.65rem;
            font-weight: 800;
            color: #121127 !important;
            line-height: 1.15;
        }

        .clarvo-metric-sub {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 700;
            color: #059669 !important;
            background: #ECFDF5;
            padding: 3px 9px;
            border-radius: 999px;
            margin-top: 0.45rem;
        }

        /* =========================================
           GOAL CARD
        ========================================= */

        .clarvo-goal-card {
            background: linear-gradient(145deg,#19162F,#242044);
            border: 1px solid #302B55;
            border-radius: 16px;
            padding: 15px 16px;
            color: #FFFFFF !important;
            margin-top: 16px;
            box-shadow: 0 10px 24px rgba(20,18,41,0.16);
        }

        .clarvo-goal-track {
            width: 100%;
            height: 6px;
            border-radius: 999px;
            background: rgba(255,255,255,0.14);
            overflow: hidden;
            margin-top: 10px;
        }

        .clarvo-goal-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(
                90deg,#7258F5,#38BDF8,#10B981
            );
        }

        /* =========================================
           DIFFICULTY BADGES
        ========================================= */

        .diff-badge {
            display: inline-block;
            padding: 3px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
        }

        .diff-easy {
            background: #ECFDF5;
            color: #059669 !important;
            border: 1px solid #A7F3D0;
        }

        .diff-medium {
            background: #FFFBEB;
            color: #D97706 !important;
            border: 1px solid #FDE68A;
        }

        .diff-hard {
            background: #FEF2F2;
            color: #DC2626 !important;
            border: 1px solid #FECACA;
        }

        /* =========================================
           FORMS AND INPUTS
        ========================================= */

        [data-testid="stForm"],
        [data-testid="stExpander"],
        [data-testid="stExpander"] > div,
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF !important;
            color: #121127 !important;
            border-color: #E6E4F2 !important;
            border-radius: 16px !important;
        }

        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-baseweb="input"],
        [data-baseweb="input"] > div,
        [data-baseweb="base-input"],
        [data-baseweb="textarea"],
        [data-baseweb="select"] > div {
            background: #FFFFFF !important;
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
            border-color: #DCD8F0 !important;
            border-radius: 10px !important;
        }

        /* =========================================
           TABS
        ========================================= */

        .stTabs [data-baseweb="tab-list"] {
            background: #FFFFFF !important;
            border: 1px solid #E6E4F2 !important;
            border-radius: 12px !important;
            padding: 4px !important;
            gap: 4px !important;
        }

        .stTabs [data-baseweb="tab"] {
            background: transparent !important;
            color: #64627E !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
        }

        .stTabs [aria-selected="true"] {
            background: #EFECFB !important;
            color: #5B3FD9 !important;
        }

        /* =========================================
           BUTTONS
        ========================================= */

        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {
            background: linear-gradient(110deg,#6548E8,#5135CB) !important;
            color: #FFFFFF !important;
            border: 1px solid #5B3FD9 !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
            box-shadow: 0 6px 16px rgba(91,63,217,0.20) !important;
            transition: all 0.2s ease !important;
        }

        .stButton > button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 9px 22px rgba(91,63,217,0.28) !important;
        }

        .stButton > button[kind="secondary"],
        .stFormSubmitButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {
            background: #FFFFFF !important;
            color: #121127 !important;
            border: 1px solid #DCD8F0 !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
        }

        /* =========================================
           CHARTS AND DATAFRAMES
        ========================================= */

        [data-testid="stVegaLiteChart"],
        [data-testid="stDataFrame"] {
            background: #FFFFFF !important;
            border-radius: 14px !important;
        }

        /* =========================================
           ALERTS
        ========================================= */

        [data-testid="stAlert"] {
            background: #FFFFFF !important;
            border: 1px solid #E6E4F2 !important;
            border-radius: 12px !important;
        }

        /* =========================================
           FOOTER
        ========================================= */

        .clarvo-footer {
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid #E6E4F2;
            color: #8985A5 !important;
            font-size: 0.82rem;
            text-align: center;
        }

        /* =========================================
           SCROLLBAR
        ========================================= */

        [data-testid="stSidebar"] ::-webkit-scrollbar {
            width: 5px;
        }

        [data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
            background: rgba(91,63,217,0.22);
            border-radius: 10px;
        }

        /* =========================================
           MOBILE RESPONSIVE
        ========================================= */

        @media (max-width: 768px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1rem !important;
            }

            .clarvo-header-banner {
                padding: 1.1rem;
                border-radius: 15px;
            }

            .clarvo-card {
                padding: 1rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_sidebar_header(
    brand_name: str = "Clarvo",
    subtitle: str = "Quiz Studio · Active"
) -> None:
    safe_brand = html.escape(str(brand_name))
    safe_subtitle = html.escape(str(subtitle))

    st.markdown(
        f"""
        <div class="clarvo-brand-card">
            <div class="clarvo-brand-icon">✦</div>
            <div>
                <div style="
                    font-weight:800;
                    font-size:1.15rem;
                    line-height:1.3;
                    color:#121127;
                ">{safe_brand}</div>

                <div style="
                    font-size:0.73rem;
                    color:#85819F;
                    margin-top:3px;
                ">AI Quiz Workspace</div>
            </div>
        </div>

        <div class="clarvo-status-row">
            <span class="clarvo-dot-green"></span>
            <span>{safe_subtitle}</span>
        </div>

        <div class="clarvo-nav-heading">WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_nav_menu(
    items: list[tuple[str, str]],
    active_key: str,
    key_prefix: str = "nav",
) -> str:
    selected = active_key

    for icon, label in items:
        is_active = label == active_key
        btn_type = "primary" if is_active else "secondary"

        if st.button(
            f"{icon}   {label}",
            key=f"{key_prefix}_{label}",
            type=btn_type,
            use_container_width=True,
        ):
            selected = label

    return selected


def render_clarvo_goal_card(
    label: str,
    current_val: int,
    target_val: int = 2000,
    unit: str = "pts",
) -> None:
    safe_target = max(1, target_val)
    pct = max(
        0,
        min(100, int((current_val / safe_target) * 100))
    )

    safe_label = html.escape(str(label))
    safe_unit = html.escape(str(unit))

    st.markdown(
        f"""
        <div class="clarvo-goal-card">
            <div style="
                font-size:0.78rem;
                color:#A5A3BD;
                font-weight:600;
            ">✦ {safe_label}</div>

            <div style="margin-top:6px;">
                <span style="
                    font-size:1.45rem;
                    font-weight:800;
                    color:#FFFFFF;
                ">{current_val:,}</span>

                <span style="
                    font-size:0.8rem;
                    color:#A5A3BD;
                "> / {safe_target:,} {safe_unit}</span>
            </div>

            <div class="clarvo-goal-track">
                <div class="clarvo-goal-fill"
                     style="width:{pct}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(
    label: str,
    value: str,
    subtext: str = ""
) -> None:
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_subtext = html.escape(str(subtext))

    sub_html = (
        f"<div class='clarvo-metric-sub'>{safe_subtext}</div>"
        if subtext else ""
    )

    st.markdown(
        f"""
        <div class="clarvo-card">
            <div class="clarvo-metric-label">
                {safe_label}
            </div>

            <div class="clarvo-metric-val">
                {safe_value}
            </div>

            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def difficulty_badge(difficulty: str) -> str:
    safe_difficulty = html.escape(str(difficulty))

    cls = {
        "Easy": "diff-easy",
        "Medium": "diff-medium",
        "Hard": "diff-hard",
    }.get(difficulty, "diff-medium")

    return (
        f"<span class='diff-badge {cls}'>"
        f"{safe_difficulty}</span>"
    )


def render_live_timer(
    remaining_seconds: int,
    total_seconds: int
) -> None:
    components.html(
        f"""
        <div id="clarvo-timer" style="
            font-family:Inter,system-ui,sans-serif;
            background:rgba(255,255,255,0.92);
            border:1px solid #DFDCF2;
            border-radius:14px;
            padding:12px 18px;
            display:flex;
            align-items:center;
            justify-content:space-between;
            color:#121127;
            box-shadow:0 6px 18px rgba(21,19,43,0.04);
        ">
            <div>
                <div style="
                    font-size:11px;
                    text-transform:uppercase;
                    letter-spacing:0.06em;
                    color:#64627E;
                    font-weight:700;
                ">Countdown Timer</div>

                <div id="clock" style="
                    font-size:24px;
                    font-weight:800;
                    color:#5B3FD9;
                ">--:--</div>
            </div>

            <div id="warn" style="
                font-size:13px;
                font-weight:600;
                color:#4B4963;
            ">
                Quiz auto-submits when time reaches 00:00
            </div>
        </div>

        <script>
            let rem = {max(0, int(remaining_seconds))};
            const total = {max(1, int(total_seconds))};

            const clockEl = document.getElementById("clock");
            const warnEl = document.getElementById("warn");
            const boxEl = document.getElementById("clarvo-timer");

            function fmt(s) {{
                const m = Math.floor(s / 60);
                const sec = s % 60;

                return String(m).padStart(2, "0")
                    + ":"
                    + String(sec).padStart(2, "0");
            }}

            function tick() {{
                clockEl.textContent = fmt(rem);

                if (rem <= 30 && rem > 0) {{
                    clockEl.style.color = "#DC2626";
                    boxEl.style.borderColor = "#FCA5A5";
                    warnEl.style.color = "#DC2626";
                    warnEl.textContent =
                        "⚠️ Under 30 seconds remaining!";
                }}
                else if (rem <= Math.floor(total * 0.25) && rem > 0) {{
                    clockEl.style.color = "#D97706";
                    warnEl.style.color = "#B45309";
                    warnEl.textContent = "⏳ Time is running low!";
                }}

                if (rem <= 0) {{
                    clockEl.textContent = "00:00";
                    warnEl.textContent =
                        "⏰ Time expired — auto-submitting...";

                    const btns =
                        window.parent.document.querySelectorAll("button");

                    for (const b of btns) {{
                        if (
                            b.innerText &&
                            b.innerText.includes("Submit Quiz")
                        ) {{
                            b.click();
                            break;
                        }}
                    }}

                    return;
                }}

                rem -= 1;
                setTimeout(tick, 1000);
            }}

            tick();
        </script>
        """,
        height=82,
    )


def build_share_url(slug: str) -> str:
    base = st.session_state.get("public_base_url") or ""
    safe_slug = str(slug).strip()

    if base:
        return f"{base.rstrip('/')}/?quiz={safe_slug}"

    return f"?quiz={safe_slug}"


def render_footer(
    platform_name: str = "Clarvo Quiz"
) -> None:
    safe_name = html.escape(str(platform_name))

    st.markdown(
        f"""
        <div class="clarvo-footer">
            <strong>{safe_name}</strong>
            &bull; AI Quiz Management System
            &bull; Groq &amp; Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )
