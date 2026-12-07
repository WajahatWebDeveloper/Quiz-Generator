import streamlit as st
import streamlit.components.v1 as components


def inject_dark_theme_css() -> None:
    st.markdown(
        """
        <style>
        /* Global Dark Theme Palette */
        :root {
            --bg-primary: #0B0F19;
            --bg-card: #131A2B;
            --bg-card-hover: #1A233A;
            --border-subtle: rgba(148, 163, 184, 0.16);
            --accent-primary: #6366F1;
            --accent-secondary: #8B5CF6;
            --accent-emerald: #10B981;
            --text-primary: #F8FAFC;
            --text-muted: #94A3B8;
        }

        .stApp {
            background: radial-gradient(circle at 15% 0%, #17203B 0%, #0B0F19 48%, #080B12 100%);
            color: var(--text-primary);
        }

        [data-testid="stSidebar"] {
            background-color: #0E1424;
            border-right: 1px solid var(--border-subtle);
        }

        /* Hero Banner */
        .hero-box {
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.22) 0%, rgba(139, 92, 246, 0.14) 55%, rgba(16, 185, 129, 0.10) 100%);
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 18px;
            padding: 2.2rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(99, 102, 241, 0.25);
            color: #C7D2FE;
            border: 1px solid rgba(99, 102, 241, 0.45);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            margin-bottom: 0.75rem;
        }
        .hero-title {
            font-size: 2.35rem;
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 0.65rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #C7D2FE 60%, #6EE7B7 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            color: #CBD5E1;
            font-size: 1.05rem;
            line-height: 1.6;
            max-width: 720px;
            margin: 0;
        }

        /* Metric & Feature Cards */
        .stat-card {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .stat-card:hover {
            transform: translateY(-2px);
            border-color: rgba(99, 102, 241, 0.5);
        }
        .stat-label {
            color: var(--text-muted);
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.3rem;
        }
        .stat-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #F8FAFC;
        }

        .quiz-card {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.2rem;
            margin-bottom: 0.8rem;
            transition: all 0.2s ease;
        }
        .quiz-card:hover {
            background: var(--bg-card-hover);
            border-color: rgba(99, 102, 241, 0.55);
        }
        .quiz-card-title {
            font-size: 1.12rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.35rem;
        }
        .quiz-card-desc {
            font-size: 0.9rem;
            color: #94A3B8;
            margin-bottom: 0.7rem;
        }

        /* Difficulty & Category Pills */
        .pill {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 6px;
        }
        .pill-easy { background: rgba(16, 185, 129, 0.16); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.35); }
        .pill-medium { background: rgba(245, 158, 11, 0.16); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.35); }
        .pill-hard { background: rgba(239, 68, 68, 0.16); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.35); }
        .pill-cat { background: rgba(99, 102, 241, 0.18); color: #C7D2FE; border: 1px solid rgba(99, 102, 241, 0.35); }

        /* Achievement Badge Card */
        .badge-card {
            background: linear-gradient(145deg, #161F33, #111827);
            border: 1px solid rgba(250, 204, 21, 0.35);
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.6rem;
        }

        /* Footer */
        .platform-footer {
            margin-top: 3rem;
            padding: 1.5rem 1rem;
            border-top: 1px solid var(--border-subtle);
            text-align: center;
            color: #64748B;
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f"<div style='color:#6EE7B7;font-size:0.78rem;margin-top:4px;'>{subtext}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def difficulty_pill_html(difficulty: str) -> str:
    cls = {"Easy": "pill-easy", "Medium": "pill-medium", "Hard": "pill-hard"}.get(difficulty, "pill-medium")
    return f"<span class='pill {cls}'>{difficulty}</span>"


def render_live_timer(remaining_seconds: int, total_seconds: int) -> None:
    """Render a real-time JS countdown bar with low-time warning and auto-submit trigger."""
    components.html(
        f"""
        <div id="timer-wrap" style="
            font-family: Inter, system-ui, sans-serif;
            background: #131A2B;
            border: 1px solid rgba(99, 102, 241, 0.45);
            border-radius: 12px;
            padding: 12px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            color: #F8FAFC;
        ">
            <div>
                <span style="font-size: 12px; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Time Remaining</span>
                <div id="clock" style="font-size: 24px; font-weight: 800; color: #6EE7B7;">--:--</div>
            </div>
            <div id="warn-msg" style="font-size: 13px; font-weight: 600; color: #94A3B8;">
                Stay focused — quiz auto-submits at 00:00
            </div>
        </div>
        <script>
            let rem = {max(0, int(remaining_seconds))};
            const total = {max(1, int(total_seconds))};
            const clockEl = document.getElementById("clock");
            const warnEl = document.getElementById("warn-msg");
            const wrapEl = document.getElementById("timer-wrap");

            function fmt(s) {{
                const m = Math.floor(s / 60);
                const sec = s % 60;
                return String(m).padStart(2, '0') + ":" + String(sec).padStart(2, '0');
            }}

            function tick() {{
                clockEl.textContent = fmt(rem);
                if (rem <= 30 && rem > 0) {{
                    clockEl.style.color = "#FCA5A5";
                    wrapEl.style.borderColor = "#EF4444";
                    warnEl.style.color = "#FCA5A5";
                    warnEl.textContent = "⚠️ Hurry! Less than 30 seconds left!";
                }} else if (rem <= Math.floor(total * 0.25) && rem > 0) {{
                    clockEl.style.color = "#FCD34D";
                    warnEl.style.color = "#FCD34D";
                    warnEl.textContent = "⏳ Time is running low!";
                }}
                if (rem <= 0) {{
                    clockEl.textContent = "00:00";
                    warnEl.textContent = "⏰ Time expired! Submitting your quiz...";
                    // Click the Streamlit Submit Quiz button automatically
                    const buttons = window.parent.document.querySelectorAll('button');
                    for (const btn of buttons) {{
                        if (btn.innerText && btn.innerText.includes("Submit Quiz")) {{
                            btn.click();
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


def render_footer() -> None:
    st.markdown(
        """
        <div class="platform-footer">
            <strong>AI Quiz Generator &amp; Management Platform</strong> &bull; Powered by Groq Free-Tier LLMs &amp; Streamlit<br/>
            Challenge Your Knowledge &bull; Track Progress &bull; Compete on the Global Leaderboard
        </div>
        """,
        unsafe_allow_html=True,
    )