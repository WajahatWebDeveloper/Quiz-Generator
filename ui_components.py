import streamlit as st
import streamlit.components.v1 as components


def inject_coralo_theme(mode: str = "dark") -> None:
    is_light = mode == "light"
    bg_app = "#F4F6FB" if is_light else "#0B0F1A"
    bg_grad = (
        "radial-gradient(circle at 12% 0%, #E0E7FF 0%, #F4F6FB 50%, #EEF2FF 100%)"
        if is_light
        else "radial-gradient(circle at 12% 0%, #1B2544 0%, #0B0F1A 50%, #070A12 100%)"
    )
    bg_sidebar = "#FFFFFF" if is_light else "#0F1526"
    bg_card = "#FFFFFF" if is_light else "#141C32"
    bg_card_hover = "#F8FAFC" if is_light else "#1B2642"
    text_main = "#0F172A" if is_light else "#F8FAFC"
    text_muted = "#475569" if is_light else "#94A3B8"
    border_col = "rgba(15, 23, 42, 0.10)" if is_light else "rgba(148, 163, 184, 0.16)"
    shadow_col = "0 10px 30px rgba(15, 23, 42, 0.06)" if is_light else "0 16px 38px rgba(0, 0, 0, 0.35)"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg_grad};
            color: {text_main};
        }}
        [data-testid="stSidebar"] {{
            background-color: {bg_sidebar};
            border-right: 1px solid {border_col};
        }}
        .coralo-hero {{
            background: linear-gradient(125deg, rgba(99, 102, 241, 0.18), rgba(16, 185, 129, 0.12));
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 20px;
            padding: 1.6rem 1.8rem;
            margin-bottom: 1.25rem;
            box-shadow: {shadow_col};
        }}
        .coralo-pill {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            background: rgba(99, 102, 241, 0.16);
            color: {"#4338CA" if is_light else "#C7D2FE"};
            border: 1px solid rgba(99, 102, 241, 0.32);
            margin-bottom: 0.5rem;
        }}
        .coralo-card {{
            background: {bg_card};
            border: 1px solid {border_col};
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: {shadow_col};
            transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
            margin-bottom: 0.75rem;
        }}
        .coralo-card:hover {{
            transform: translateY(-2px);
            background: {bg_card_hover};
            border-color: #6366F1;
        }}
        .coralo-metric-label {{
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {text_muted};
        }}
        .coralo-metric-val {{
            font-size: 1.65rem;
            font-weight: 800;
            color: {text_main};
            margin-top: 0.2rem;
        }}
        .coralo-metric-sub {{
            font-size: 0.78rem;
            color: #10B981;
            font-weight: 600;
            margin-top: 0.2rem;
        }}
        .diff-badge {{
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
        }}
        .diff-easy {{ background: rgba(16,185,129,0.16); color: #10B981; }}
        .diff-medium {{ background: rgba(245,158,11,0.16); color: #F59E0B; }}
        .diff-hard {{ background: rgba(239,68,68,0.16); color: #EF4444; }}
        .coralo-footer {{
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


def render_metric_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f"<div class='coralo-metric-sub'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="coralo-card">
            <div class="coralo-metric-label">{label}</div>
            <div class="coralo-metric-val">{value}</div>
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
        <div id="coralo-timer" style="
            font-family: system-ui, -apple-system, sans-serif;
            background: #141C32;
            border: 1px solid rgba(99, 102, 241, 0.5);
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
            const boxEl = document.getElementById("coralo-timer");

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


def render_footer(platform_name: str = "CoralQuiz AI") -> None:
    st.markdown(
        f"""
        <div class="coralo-footer">
            <strong>{platform_name}</strong> &bull; AI-Powered Quiz Management System &bull; Groq &amp; Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )
