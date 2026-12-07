import streamlit as st
import streamlit.components.v1 as components


def inject_clarvo_theme(mode: str = "light") -> None:
    is_dark = mode == "dark"

    bg_app = "#0B0F19" if is_dark else "#F4F6FB"
    bg_sidebar = "#101626" if is_dark else "#FFFFFF"
    bg_card = "#151E33" if is_dark else "#FFFFFF"
    bg_card_hover = "#1B2642" if is_dark else "#F8FAFC"
    bg_pill_idle = "rgba(148, 163, 184, 0.08)" if is_dark else "#F1F5F9"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_muted = "#94A3B8" if is_dark else "#64748B"
    border_col = "rgba(148, 163, 184, 0.16)" if is_dark else "#E2E8F0"
    shadow_col = "0 12px 30px rgba(0, 0, 0, 0.35)" if is_dark else "0 6px 20px rgba(15, 23, 42, 0.04)"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {bg_app};
            color: {text_main};
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}

        [data-testid="stSidebar"] {{
            background-color: {bg_sidebar};
            border-right: 1px solid {border_col};
        }}

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {{
            gap: 6px;
        }}

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label {{
            border-radius: 12px;
            padding: 8px 14px;
            margin: 0;
            transition: all 0.16s ease;
            border: 1px solid transparent;
        }}

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:hover {{
            background-color: {bg_pill_idle};
            border-color: {border_col};
        }}

        .clarvo-brand-card {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 6px 4px 12px 4px;
            border-bottom: 1px solid {border_col};
            margin-bottom: 12px;
        }}

        .clarvo-brand-icon {{
            width: 38px;
            height: 38px;
            border-radius: 11px;
            background: linear-gradient(135deg, #4F46E5, #6D28D9);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #FFFFFF;
            font-weight: 800;
            font-size: 18px;
            box-shadow: 0 6px 14px rgba(79, 70, 229, 0.3);
        }}

        .clarvo-status-row {{
            display: flex;
            align-items: center;
            gap: 7px;
            font-size: 0.78rem;
            color: {text_muted};
            margin-bottom: 12px;
            padding-left: 4px;
        }}

        .clarvo-dot-green {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #10B981;
            display: inline-block;
        }}

        .clarvo-header-banner {{
            background: {bg_card};
            border: 1px solid {border_col};
            border-radius: 16px;
            padding: 1.4rem 1.6rem;
            margin-bottom: 1.2rem;
            box-shadow: {shadow_col};
        }}

        .clarvo-tag {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            background: rgba(79, 70, 229, 0.12);
            color: {"#A5B4FC" if is_dark else "#4F46E5"};
            margin-bottom: 0.45rem;
        }}

        .clarvo-card {{
            background: {bg_card};
            border: 1px solid {border_col};
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: {shadow_col};
            transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease;
            margin-bottom: 0.75rem;
        }}

        .clarvo-card:hover {{
            transform: translateY(-2px);
            background: {bg_card_hover};
            border-color: #4F46E5;
        }}

        .clarvo-metric-label {{
            font-size: 0.75rem;
            font-weight: 600;
            color: {text_muted};
            margin-bottom: 0.25rem;
        }}

        .clarvo-metric-val {{
            font-size: 1.6rem;
            font-weight: 800;
            color: {text_main};
            line-height: 1.15;
        }}

        .clarvo-metric-sub {{
            font-size: 0.76rem;
            font-weight: 600;
            color: #10B981;
            margin-top: 0.3rem;
        }}

        .clarvo-goal-card {{
            background: #111629;
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 16px;
            padding: 14px 16px;
            color: #F8FAFC;
            margin-top: 10px;
        }}

        .clarvo-goal-track {{
            width: 100%;
            height: 6px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.12);
            overflow: hidden;
            margin-top: 10px;
        }}

        .clarvo-goal-fill {{
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #4F46E5 0%, #38BDF8 55%, #10B981 100%);
        }}

        .diff-badge {{
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
        }}
        .diff-easy {{ background: rgba(16,185,129,0.14); color: #059669; }}
        .diff-medium {{ background: rgba(245,158,11,0.14); color: #D97706; }}
        .diff-hard {{ background: rgba(239,68,68,0.14); color: #DC2626; }}

        .clarvo-footer {{
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid {border_col};
            color: {text_muted};
            font-size: 0.82rem;
            text-align: center;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_sidebar_header(brand_name: str = "Clarvo", subtitle: str = "Quiz Studio · Active") -> None:
    st.markdown(
        f"""
        <div class="clarvo-brand-card">
            <div class="clarvo-brand-icon">◎</div>
            <div>
                <div style="font-weight:800;font-size:1.1rem;line-height:1.1;">{brand_name}</div>
                <div style="font-size:0.72rem;opacity:0.65;">AI Quiz Workspace</div>
            </div>
        </div>
        <div class="clarvo-status-row">
            <span class="clarvo-dot-green"></span>
            <span>{subtitle}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_goal_card(label: str, current_val: int, target_val: int = 2000) -> None:
    safe_target = max(1, target_val)
    pct = max(4, min(100, int((current_val / safe_target) * 100)))
    st.markdown(
        f"""
        <div class="clarvo-goal-card">
            <div style="font-size:0.78rem;color:#94A3B8;font-weight:600;">◎ {label}</div>
            <div style="margin-top:4px;">
                <span style="font-size:1.45rem;font-weight:800;color:#FFFFFF;">{current_val:,}</span>
                <span style="font-size:0.8rem;color:#94A3B8;"> / {safe_target:,} pts</span>
            </div>
            <div class="clarvo-goal-track">
                <div class="clarvo-goal-fill" style="width:{pct}%;"></div>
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
            background: #111629;
            border: 1px solid rgba(79, 70, 229, 0.5);
            border-radius: 14px;
            padding: 12px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #F8FAFC;
        ">
            <div>
                <div style="font-size:11px;text-transform:uppercase;letter-spacing:0.06em;color:#94A3B8;">Countdown Timer</div>
                <div id="clock" style="font-size:24px;font-weight:800;color:#10B981;">--:--</div>
            </div>
            <div id="warn" style="font-size:13px;font-weight:600;color:#CBD5E1;">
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
                    clockEl.style.color = "#F87171";
                    boxEl.style.borderColor = "#EF4444";
                    warnEl.style.color = "#FCA5A5";
                    warnEl.textContent = "⚠️ Warning: Under 30 seconds remaining!";
                }} else if (rem <= Math.floor(total * 0.25) && rem > 0) {{
                    clockEl.style.color = "#FBBF24";
                    warnEl.style.color = "#FDE68A";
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
        height=80,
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
            <strong>{platform_name}</strong> &bull; AI Quiz Management System &bull; Groq &amp; Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )
