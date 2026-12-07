import streamlit as st
import streamlit.components.v1 as components


def inject_clarvo_dark_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 15% 0%, #1A2342 0%, #0B0F19 48%, #070A12 100%);
            color: #F8FAFC;
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }

        [data-testid="stSidebar"] {
            background-color: #0E1424;
            border-right: 1px solid rgba(148, 163, 184, 0.16);
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {
            gap: 6px;
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label {
            border-radius: 12px;
            padding: 8px 14px;
            margin: 0;
            color: #CBD5E1;
            transition: all 0.16s ease;
            border: 1px solid transparent;
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:hover {
            background-color: rgba(99, 102, 241, 0.14);
            border-color: rgba(99, 102, 241, 0.35);
            color: #FFFFFF;
        }

        .clarvo-brand-card {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 6px 4px 12px 4px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
            margin-bottom: 10px;
        }

        .clarvo-brand-icon {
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
            box-shadow: 0 6px 16px rgba(79, 70, 229, 0.38);
        }

        .clarvo-status-row {
            display: flex;
            align-items: center;
            gap: 7px;
            font-size: 0.78rem;
            color: #94A3B8;
            margin-bottom: 12px;
            padding-left: 4px;
        }

        .clarvo-dot-green {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #10B981;
            display: inline-block;
            box-shadow: 0 0 8px rgba(16, 185, 129, 0.7);
        }

        .clarvo-header-banner {
            background: linear-gradient(130deg, rgba(79, 70, 229, 0.22) 0%, rgba(20, 28, 50, 0.92) 55%, rgba(16, 185, 129, 0.10) 100%);
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 18px;
            padding: 1.5rem 1.75rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38);
        }

        .clarvo-tag {
            display: inline-block;
            padding: 3px 11px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            background: rgba(99, 102, 241, 0.22);
            color: #C7D2FE;
            border: 1px solid rgba(99, 102, 241, 0.4);
            margin-bottom: 0.5rem;
        }

        .clarvo-card {
            background: #141C32;
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.32);
            transition: transform 0.18s ease, border-color 0.18s ease, background 0.18s ease;
            margin-bottom: 0.75rem;
        }

        .clarvo-card:hover {
            transform: translateY(-2px);
            background: #1A2440;
            border-color: rgba(99, 102, 241, 0.58);
        }

        .clarvo-metric-label {
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
            margin-bottom: 0.25rem;
        }

        .clarvo-metric-val {
            font-size: 1.65rem;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.15;
        }

        .clarvo-metric-sub {
            font-size: 0.76rem;
            font-weight: 600;
            color: #34D399;
            margin-top: 0.3rem;
        }

        .clarvo-goal-card {
            background: #111629;
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 16px;
            padding: 14px 16px;
            color: #F8FAFC;
            margin-top: 10px;
        }

        .clarvo-goal-track {
            width: 100%;
            height: 6px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.12);
            overflow: hidden;
            margin-top: 10px;
        }

        .clarvo-goal-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #4F46E5 0%, #38BDF8 55%, #10B981 100%);
        }

        .diff-badge {
            display: inline-block;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
        }
        .diff-easy { background: rgba(16,185,129,0.16); color: #6EE7B7; border: 1px solid rgba(16,185,129,0.35); }
        .diff-medium { background: rgba(245,158,11,0.16); color: #FCD34D; border: 1px solid rgba(245,158,11,0.35); }
        .diff-hard { background: rgba(239,68,68,0.16); color: #FCA5A5; border: 1px solid rgba(239,68,68,0.35); }

        .clarvo-footer {
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1px solid rgba(148, 163, 184, 0.16);
            color: #64748B;
            font-size: 0.82rem;
            text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_sidebar_header(brand_name: str = "Clarvo", subtitle: str = "Quiz Studio · Dark Mode") -> None:
    st.markdown(
        f"""
        <div class="clarvo-brand-card">
            <div class="clarvo-brand-icon">◎</div>
            <div>
                <div style="font-weight:800;font-size:1.1rem;line-height:1.1;color:#F8FAFC;">{brand_name}</div>
                <div style="font-size:0.72rem;color:#94A3B8;">AI Quiz Workspace</div>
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
