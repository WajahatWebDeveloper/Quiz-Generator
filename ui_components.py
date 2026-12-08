from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components


def inject_clarvo_light_theme() -> None:
    st.markdown(
        """
        <style>
        /* Lock Light-Only Clarvo Palette across root & Streamlit widgets */
        html, body, :root, .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stHeader"],
        [data-testid="stDecoration"] {
            color-scheme: light !important;
            background-color: #F4F3FA !important;
            color: #121127 !important;
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }

        [data-testid="stHeader"] {
            background-color: rgba(244, 243, 250, 0.88) !important;
            backdrop-filter: blur(10px);
            z-index: 999 !important;
        }

        /* ALWAYS SHOW Sidebar Open & Close Toggle Buttons */
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            pointer-events: auto !important;
            z-index: 1000 !important;
        }

        [data-testid="stSidebarCollapsedControl"] button,
        [data-testid="stExpandSidebarButton"] button,
        [data-testid="stSidebarCollapseButton"] button,
        [data-testid="collapsedControl"] button,
        button[kind="headerNoPadding"] {
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            visibility: visible !important;
            opacity: 1 !important;
            background-color: #FFFFFF !important;
            color: #5B3FD9 !important;
            border: 1px solid #DCD8F0 !important;
            border-radius: 10px !important;
            box-shadow: 0 4px 12px rgba(18, 17, 39, 0.08) !important;
            min-width: 36px !important;
            min-height: 36px !important;
            transition: all 0.16s ease !important;
        }

        [data-testid="stSidebarCollapsedControl"] button:hover,
        [data-testid="stExpandSidebarButton"] button:hover,
        [data-testid="stSidebarCollapseButton"] button:hover,
        [data-testid="collapsedControl"] button:hover,
        button[kind="headerNoPadding"]:hover {
            background-color: #EFECFB !important;
            border-color: #5B3FD9 !important;
        }

        [data-testid="stSidebarCollapsedControl"] svg,
        [data-testid="stExpandSidebarButton"] svg,
        [data-testid="stSidebarCollapseButton"] svg,
        [data-testid="collapsedControl"] svg,
        button[kind="headerNoPadding"] svg {
            fill: #5B3FD9 !important;
            color: #5B3FD9 !important;
        }

        /* Frosted-Glass Light Sidebar */
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div,
        [data-testid="stSidebarContent"] {
            background-color: rgba(255, 255, 255, 0.92) !important;
            backdrop-filter: blur(16px) saturate(140%);
            -webkit-backdrop-filter: blur(16px) saturate(140%);
            color: #121127 !important;
            border-right: 1px solid rgba(230, 228, 242, 0.95) !important;
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.2rem;
            padding-bottom: 1.2rem;
        }

        /* Hide ONLY Share / Deploy / Manage App chrome (Keep Sidebar Toggle Intact) */
        [data-testid="stToolbarActions"],
        [data-testid="stHeaderActionElements"],
        [data-testid="stDeployButton"],
        [data-testid="stAppDeployButton"],
        [data-testid="stMainMenu"],
        [data-testid="stStatusWidget"],
        [data-testid="manage-app-button"],
        .stDeployButton,
        div[class*="viewerBadge"],
        div[class*="manageApp"] {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
        }

        /* Headings, Labels, Metrics & Text */
        h1, h2, h3, h4, h5, h6, p, span, li, label, div,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricValue"] div,
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] span,
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] span {
            color: #121127 !important;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #64627E !important;
        }

        /* Inline code pills */
        code, pre code {
            background-color: #EFECFB !important;
            color: #4C32C2 !important;
            border: 1px solid #DDD6FE !important;
            border-radius: 6px !important;
            padding: 2px 6px !important;
            font-weight: 600 !important;
        }

        /* Forms, Expanders & Bordered Containers */
        [data-testid="stForm"],
        [data-testid="stExpander"],
        [data-testid="stExpander"] > div,
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: rgba(255, 255, 255, 0.94) !important;
            color: #121127 !important;
            border-color: #E6E4F2 !important;
            border-radius: 16px !important;
            box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04) !important;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E6E4F2 !important;
            border-radius: 12px !important;
            padding: 4px !important;
            gap: 4px !important;
        }

        .stTabs [data-baseweb="tab"] {
            background-color: transparent !important;
            color: #64627E !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
            transition: all 0.16s ease !important;
        }

        .stTabs [aria-selected="true"] {
            background-color: #EFECFB !important;
            color: #5B3FD9 !important;
        }

        /* Inputs & Selects */
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea,
        [data-testid="stNumberInput"] input,
        [data-testid="stTextInput"] > div > div,
        [data-testid="stNumberInput"] > div > div,
        [data-baseweb="input"],
        [data-baseweb="input"] > div,
        [data-baseweb="base-input"],
        [data-baseweb="textarea"],
        [data-baseweb="select"] > div,
        [data-baseweb="select"] span {
            background-color: #FFFFFF !important;
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
            border-color: #DCD8F0 !important;
            transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
        }

        [data-testid="stNumberInput"] button {
            background-color: #F4F3FA !important;
            color: #121127 !important;
            border-color: #DCD8F0 !important;
        }

        /* Charts, Dataframes & Alerts */
        [data-testid="stVegaLiteChart"],
        [data-testid="stVegaLiteChart"] > div,
        [data-testid="stVegaLiteChart"] canvas,
        [data-testid="stDataFrame"],
        [data-testid="stDataFrame"] > div {
            background-color: #FFFFFF !important;
            color: #121127 !important;
        }

        [data-testid="stAlert"],
        [data-testid="stAlert"] > div {
            background-color: #FFFFFF !important;
            border: 1px solid #E6E4F2 !important;
            border-radius: 12px !important;
            color: #121127 !important;
        }

        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] a {
            color: #121127 !important;
        }

        /* Sidebar Brand & Group Headers */
        .clarvo-brand-card {
            display: flex;
            align-items: center;
            gap: 11px;
            padding: 4px 4px 12px 4px;
            border-bottom: 1px solid #ECEAF6;
            margin-bottom: 10px;
        }

        .clarvo-brand-icon {
            width: 36px;
            height: 36px;
            border-radius: 11px;
            background: #5B3FD9;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-weight: 800;
            font-size: 16px;
            box-shadow: 0 8px 18px rgba(91, 63, 217, 0.25);
        }

        .clarvo-status-row {
            display: flex;
            align-items: center;
            gap: 7px;
            font-size: 0.76rem;
            color: #64627E !important;
            margin-bottom: 14px;
            padding-left: 4px;
        }

        .clarvo-dot-green {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #10B981;
            display: inline-block;
        }

        .clarvo-nav-group {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #7A7894 !important;
            margin: 12px 8px 6px 8px;
        }

        /* Sidebar Navigation Pills with Smooth Transitions */
        [data-testid="stSidebar"] div[data-testid="stButton"] > button {
            width: 100%;
            text-align: left !important;
            justify-content: flex-start !important;
            background-color: transparent !important;
            color: #373552 !important;
            border: 1px solid transparent !important;
            border-radius: 12px !important;
            padding: 0.54rem 0.85rem !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            transition: background-color 0.18s ease, color 0.18s ease, transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease !important;
            margin-bottom: 3px !important;
            box-shadow: none !important;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button p,
        [data-testid="stSidebar"] div[data-testid="stButton"] > button span {
            color: #373552 !important;
            -webkit-text-fill-color: #373552 !important;
            transition: color 0.18s ease !important;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
            background-color: #F2EFFC !important;
            color: #121127 !important;
            border-color: #E2DFF5 !important;
            transform: translateX(3px);
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover p,
        [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover span {
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {
            background: #5B3FD9 !important;
            color: #FFFFFF !important;
            border: 1px solid #5B3FD9 !important;
            box-shadow: 0 8px 18px rgba(91, 63, 217, 0.26) !important;
            transform: translateX(2px);
        }

        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] p,
        [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] span {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        /* Primary & Secondary Action Buttons */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {
            background: #5B3FD9 !important;
            color: #FFFFFF !important;
            border: 1px solid #5B3FD9 !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
            box-shadow: 0 6px 16px rgba(91, 63, 217, 0.22) !important;
            transition: all 0.16s ease !important;
        }

        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span,
        .stFormSubmitButton > button[kind="primary"] p,
        .stFormSubmitButton > button[kind="primary"] span,
        .stDownloadButton > button[kind="primary"] p,
        .stDownloadButton > button[kind="primary"] span {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {
            background: #4B31C4 !important;
            border-color: #4B31C4 !important;
            transform: translateY(-1px);
        }

        .stButton > button[kind="secondary"],
        .stFormSubmitButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {
            background: #FFFFFF !important;
            color: #121127 !important;
            border: 1px solid #DCD8F0 !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
            transition: all 0.16s ease !important;
        }

        .stButton > button[kind="secondary"] p,
        .stButton > button[kind="secondary"] span,
        .stFormSubmitButton > button[kind="secondary"] p,
        .stFormSubmitButton > button[kind="secondary"] span,
        .stDownloadButton > button[kind="secondary"] p,
        .stDownloadButton > button[kind="secondary"] span {
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
        }

        /* Frosted Light Dashboard Cards & Header */
        .clarvo-header-banner {
            background: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(12px);
            border: 1px solid #E6E4F2;
            border-radius: 18px;
            padding: 1.35rem 1.65rem;
            margin-bottom: 1.15rem;
            box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04);
        }

        .clarvo-header-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }

        .clarvo-user-pill {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            background: #F4F3FA;
            border: 1px solid #E6E4F2;
            border-radius: 999px;
            padding: 5px 12px 5px 5px;
        }

        .clarvo-avatar-img {
            width: 30px;
            height: 30px;
            border-radius: 50%;
            object-fit: cover;
            border: 1px solid #DCD8F0;
        }

        .clarvo-breadcrumb {
            font-size: 0.78rem;
            color: #7A7894 !important;
            margin-bottom: 0.3rem;
        }

        .clarvo-tag {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            background: #EFECFB;
            color: #5B3FD9 !important;
            -webkit-text-fill-color: #5B3FD9 !important;
            margin-bottom: 0.45rem;
        }

        .clarvo-card {
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid #E6E4F2;
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 6px 20px rgba(18, 17, 39, 0.04);
            transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
            margin-bottom: 0.75rem;
        }

        .clarvo-card:hover {
            transform: translateY(-2px);
            border-color: #C7C1F2;
            box-shadow: 0 12px 26px rgba(91, 63, 217, 0.08);
        }

        .clarvo-section-title {
            font-size: 1rem;
            font-weight: 700;
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
            padding-bottom: 0.55rem;
            margin-bottom: 0.7rem;
            border-bottom: 1px solid #ECEAF6;
        }

        .clarvo-metric-label {
            font-size: 0.76rem;
            font-weight: 600;
            color: #64627E !important;
            -webkit-text-fill-color: #64627E !important;
            margin-bottom: 0.3rem;
        }

        .clarvo-metric-val {
            font-size: 1.65rem;
            font-weight: 800;
            color: #121127 !important;
            -webkit-text-fill-color: #121127 !important;
            line-height: 1.15;
        }

        .clarvo-metric-sub {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 700;
            color: #5B3FD9 !important;
            -webkit-text-fill-color: #5B3FD9 !important;
            background: #EFECFB;
            padding: 2px 8px;
            border-radius: 999px;
            margin-top: 0.4rem;
        }

        /* Sidebar Goal Progress Card */
        .clarvo-goal-card {
            background: #FFFFFF;
            border: 1px solid #E6E4F2;
            border-radius: 16px;
            padding: 14px 16px;
            color: #121127 !important;
            margin-top: 14px;
            box-shadow: 0 6px 18px rgba(18, 17, 39, 0.04);
        }

        .clarvo-goal-track {
            width: 100%;
            height: 7px;
            border-radius: 999px;
            background: #EFECFB;
            overflow: hidden;
            margin-top: 10px;
        }

        .clarvo-goal-fill {
            height: 100%;
            border-radius: 999px;
            background: #5B3FD9;
            transition: width 0.25s ease;
        }

        .diff-badge {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
        }
        .diff-easy { background: #ECFDF5; color: #059669 !important; -webkit-text-fill-color: #059669 !important; border: 1px solid #A7F3D0; }
        .diff-medium { background: #FFFBEB; color: #D97706 !important; -webkit-text-fill-color: #D97706 !important; border: 1px solid #FDE68A; }
        .diff-hard { background: #FEF2F2; color: #DC2626 !important; -webkit-text-fill-color: #DC2626 !important; border: 1px solid #FECACA; }

        .clarvo-footer {
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid #E6E4F2;
            color: #7A7894 !important;
            font-size: 0.82rem;
            text-align: center;
        }

        @media (max-width: 768px) {
            .clarvo-header-banner {
                padding: 1.05rem 1.15rem;
                border-radius: 14px;
            }
            .clarvo-metric-val {
                font-size: 1.35rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_avatar_data_uri(name: str, avatar_url: str = "") -> str:
    clean_url = (avatar_url or "").strip()
    if clean_url.startswith(("http://", "https://", "data:image/")):
        return clean_url
    initials = "".join(part[0].upper() for part in (name or "U").strip().split()[:2]) or "U"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="32" fill="#EFECFB"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'font-family="Inter, Arial, sans-serif" font-size="24" font-weight="700" fill="#5B3FD9">{initials}</text>'
        f"</svg>"
    )
    return f"data:image/svg+xml;utf8,{quote(svg)}"


def render_clarvo_sidebar_header(brand_name: str = "Clarvo", subtitle: str = "Quiz Studio · Active") -> None:
    st.markdown(
        f"""
        <div class="clarvo-brand-card">
            <div class="clarvo-brand-icon">◎</div>
            <div>
                <div style="font-weight:800;font-size:1.08rem;line-height:1.15;color:#121127;-webkit-text-fill-color:#121127;">{brand_name}</div>
                <div style="font-size:0.72rem;color:#7A7894;-webkit-text-fill-color:#7A7894;">AI Quiz Workspace</div>
            </div>
        </div>
        <div class="clarvo-status-row">
            <span class="clarvo-dot-green"></span>
            <span style="color:#64627E;-webkit-text-fill-color:#64627E;">{subtitle}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_nav_groups(
    groups: list[tuple[str, list[tuple[str, str]]]],
    active_key: str,
    key_prefix: str = "nav",
) -> str:
    selected = active_key
    for group_title, items in groups:
        st.markdown(f"<div class='clarvo-nav-group'>{group_title}</div>", unsafe_allow_html=True)
        for icon, label in items:
            is_active = label == active_key
            btn_type = "primary" if is_active else "secondary"
            if st.button(f"{icon}   {label}", key=f"{key_prefix}_{label}", type=btn_type, use_container_width=True):
                selected = label
    return selected


def render_clarvo_goal_card(
    label: str,
    current_val: int,
    target_val: int = 2000,
    unit: str = "pts",
) -> None:
    safe_target = max(1, target_val)
    pct = max(4, min(100, int((current_val / safe_target) * 100)))
    st.markdown(
        f"""
        <div class="clarvo-goal-card">
            <div style="font-size:0.78rem;color:#64627E !important;-webkit-text-fill-color:#64627E !important;font-weight:700;">◎ {label}</div>
            <div style="margin-top:6px;">
                <span style="font-size:1.42rem;font-weight:800;color:#121127 !important;-webkit-text-fill-color:#121127 !important;">{current_val:,}</span>
                <span style="font-size:0.8rem;color:#64627E !important;-webkit-text-fill-color:#64627E !important;"> / {safe_target:,} {unit}</span>
            </div>
            <div class="clarvo-goal-track">
                <div class="clarvo-goal-fill" style="width:{pct}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard_header(
    breadcrumb: str,
    title: str,
    subtitle: str,
    display_name: str,
    role_label: str,
    avatar_url: str = "",
    badge_count: int = 0,
) -> None:
    avatar_src = build_avatar_data_uri(display_name, avatar_url)
    notif_text = f"🔔 {badge_count} alerts" if badge_count else "🔔 Up to date"
    st.markdown(
        f"""
        <div class="clarvo-header-banner">
            <div class="clarvo-breadcrumb">{breadcrumb}</div>
            <div class="clarvo-header-top">
                <div>
                    <h1 style="margin:0 0 0.25rem 0;color:#121127;">{title}</h1>
                    <p style="margin:0;color:#64627E;">{subtitle}</p>
                </div>
                <div class="clarvo-user-pill">
                    <img class="clarvo-avatar-img" src="{avatar_src}" alt="Profile avatar" />
                    <div>
                        <div style="font-size:0.84rem;font-weight:700;color:#121127;line-height:1.15;">{display_name}</div>
                        <div style="font-size:0.71rem;color:#64627E;">{role_label} &bull; {notif_text}</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f"<div class='clarvo-metric-sub'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="clarvo-card">
            <div class="clarvo-metric-label">{label}</div>
            <div class="clarvo-metric-val">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def difficulty_badge(difficulty: str) -> str:
    cls = {"Easy": "diff-easy", "Medium": "diff-medium", "Hard": "diff-hard"}.get(difficulty, "diff-medium")
    return f"<span class='diff-badge {cls}'>{difficulty}</span>"


def render_live_timer(remaining_seconds: int, total_seconds: int) -> None:
    components.html(
        f"""
        <div id="clarvo-timer" style="
            font-family: Inter, system-ui, -apple-system, sans-serif;
            background: #FFFFFF;
            border: 1px solid #DFDCF2;
            border-radius: 14px;
            padding: 12px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #121127;
            box-shadow: 0 6px 18px rgba(18, 17, 39, 0.04);
        ">
            <div>
                <div style="font-size:11px;text-transform:uppercase;letter-spacing:0.06em;color:#64627E;font-weight:700;">Countdown Timer</div>
                <div id="clock" style="font-size:24px;font-weight:800;color:#5B3FD9;">--:--</div>
            </div>
            <div id="warn" style="font-size:13px;font-weight:600;color:#4B4963;">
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
                return String(m).padStart(2, "0") + ":" + String(sec).padStart(2, "0");
            }}

            function tick() {{
                clockEl.textContent = fmt(rem);
                if (rem <= 30 && rem > 0) {{
                    clockEl.style.color = "#DC2626";
                    boxEl.style.borderColor = "#FCA5A5";
                    warnEl.style.color = "#DC2626";
                    warnEl.textContent = "⚠️ Warning: Under 30 seconds remaining!";
                }} else if (rem <= Math.floor(total * 0.25) && rem > 0) {{
                    clockEl.style.color = "#D97706";
                    warnEl.style.color = "#B45309";
                    warnEl.textContent = "⏳ Time is running low!";
                }}
                if (rem <= 0) {{
                    clockEl.textContent = "00:00";
                    warnEl.textContent = "⏰ Time expired — auto-submitting...";
                    const btns = window.parent.document.querySelectorAll("button");
                    for (const b of btns) {{
                        if (b.innerText && b.innerText.includes("Submit Quiz")) {{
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
    if base:
        return f"{base.rstrip('/')}/?quiz={slug}"
    return f"?quiz={slug}"


def render_footer(platform_name: str = "Clarvo Quiz") -> None:
    st.markdown(
        f"""
        <div class="clarvo-footer">
            <strong>{platform_name}</strong> &bull; AI Quiz Management System &bull; Clarvo Light Workspace
        </div>
        """,
        unsafe_allow_html=True,
    )
