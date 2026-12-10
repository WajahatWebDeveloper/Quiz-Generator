import base64
import html as _html
import re
from datetime import datetime, timezone

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


def _compact_html(raw: str) -> str:
    return re.sub(r">\s+<", "><", raw.strip())


def _initials_badge_text(name: str) -> str:
    parts = [p for p in re.split(r"[\s@._-]+", (name or "U").strip()) if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return (parts[0][:2] if parts else "U").upper()


def _format_relative_stamp(iso_str: str) -> str:
    if not iso_str:
        return "Recently"
    try:
        clean = str(iso_str).replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        diff_sec = max(0, int((now - dt).total_seconds()))
        if diff_sec < 60:
            return "Just now"
        if diff_sec < 3600:
            return f"{diff_sec // 60}m ago"
        if diff_sec < 86400:
            return f"{diff_sec // 3600}h ago"
        if diff_sec < 604800:
            return f"{diff_sec // 86400}d ago"
        return dt.strftime("%b %d, %Y")
    except Exception:
        return str(iso_str)[:16]


def build_avatar_data_uri(name: str, avatar_url: str = "") -> str:
    if avatar_url and str(avatar_url).strip().startswith(("http://", "https://", "data:image/")):
        return str(avatar_url).strip()
    initials = _initials_badge_text(name or "User")
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#1E1B3A"/><stop offset="100%" stop-color="#5445D6"/>'
        "</linearGradient></defs>"
        '<rect width="80" height="80" rx="40" fill="url(#g)"/>'
        f'<text x="50%" y="53%" dominant-baseline="middle" text-anchor="middle" '
        'fill="#FFFFFF" font-family="Inter,Arial,sans-serif" font-size="28" font-weight="700">'
        f"{initials}</text></svg>"
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inject_clarvo_light_theme() -> None:
    st.markdown(
        """
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

            :root {
                --bg-canvas: #F4F5FA;
                --bg-card: #FFFFFF;
                --border-soft: #E6E4F2;
                --text-primary: #121127;
                --text-secondary: #6E6C88;
                --text-muted: #8E8CA6;
                --accent-dark: #141229;
                --accent-indigo: #5445D6;
            }

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            }

            .stApp {
                background-color: var(--bg-canvas);
                color: var(--text-primary);
            }

            section[data-testid="stSidebar"] {
                background-color: #FFFFFF;
                border-right: 1px solid var(--border-soft);
            }

            .clarvo-header-banner {
                background: #FFFFFF;
                border: 1px solid var(--border-soft);
                border-radius: 20px;
                padding: 20px 24px;
                box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04);
                margin-bottom: 14px;
            }

            .clarvo-breadcrumb {
                font-size: 12px;
                font-weight: 500;
                color: var(--text-muted);
                margin-bottom: 6px;
            }

            .clarvo-header-top {
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 16px;
                flex-wrap: wrap;
            }

            .clarvo-user-pill {
                display: flex;
                align-items: center;
                gap: 11px;
                background: #F8F7FC;
                border: 1px solid var(--border-soft);
                border-radius: 999px;
                padding: 6px 14px 6px 6px;
            }

            .clarvo-avatar-img {
                width: 36px;
                height: 36px;
                border-radius: 50%;
                object-fit: cover;
            }

            .clarvo-card {
                background: #FFFFFF;
                border: 1px solid var(--border-soft);
                border-radius: 20px;
                padding: 18px 20px;
                box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04);
                margin-bottom: 12px;
            }

            .clarvo-metric-label {
                font-size: 12px;
                font-weight: 600;
                color: var(--text-muted);
                margin-bottom: 6px;
            }

            .clarvo-metric-val {
                font-size: 24px;
                font-weight: 800;
                color: var(--text-primary);
                line-height: 1.15;
            }

            .clarvo-metric-sub {
                font-size: 12px;
                color: var(--text-secondary);
                margin-top: 5px;
            }

            .clarvo-section-title {
                font-size: 16px;
                font-weight: 700;
                color: var(--text-primary);
                margin-bottom: 10px;
            }

            .clarvo-tag {
                display: inline-block;
                background: #F1EFF9;
                color: #5445D6;
                font-size: 11px;
                font-weight: 700;
                padding: 4px 10px;
                border-radius: 999px;
                margin-bottom: 8px;
            }

            .diff-badge {
                font-size: 11px;
                font-weight: 700;
                padding: 3px 10px;
                border-radius: 999px;
            }

            .diff-easy {
                background: #DCFCE7;
                color: #166534;
            }

            .diff-medium {
                background: #FEF3C7;
                color: #92400E;
            }

            .diff-hard {
                background: #FEE2E2;
                color: #991B1B;
            }

            .clarvo-footer {
                margin-top: 28px;
                padding: 14px 18px;
                text-align: center;
                font-size: 12px;
                color: var(--text-muted);
                border-top: 1px solid var(--border-soft);
            }

            /* Unified Question Header + Clean Radio Options */
            .quiz-q-header-box {
                background: #FFFFFF;
                border: 1px solid #E6E4F2;
                border-bottom: none;
                border-radius: 20px 20px 0 0;
                padding: 20px 24px 14px 24px;
                box-shadow: 0 8px 24px rgba(18, 17, 39, 0.03);
                margin-top: 14px;
            }

            .quiz-q-counter {
                font-size: 16px;
                font-weight: 700;
                color: #121127;
                line-height: 1.3;
            }

            .quiz-q-sub {
                font-size: 12.5px;
                color: #8E8CA6;
                margin-top: 2px;
                margin-bottom: 12px;
            }

            .quiz-q-prompt {
                font-size: 15px;
                font-weight: 600;
                color: #121127;
                padding-bottom: 12px;
                border-bottom: 1px solid #F1EFF9;
                line-height: 1.45;
            }

            div[data-testid="stRadio"] > div[role="radiogroup"] {
                background: #FFFFFF;
                border: 1px solid #E6E4F2;
                border-top: none;
                border-radius: 0 0 20px 20px;
                padding: 6px 20px 16px 20px;
                box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04);
                margin-bottom: 16px;
                gap: 6px;
            }

            div[data-testid="stRadio"] > div[role="radiogroup"] > label {
                background: #FAF9FE;
                border: 1px solid #ECEAF6;
                border-radius: 12px;
                padding: 11px 14px;
                margin: 0;
                transition: all 0.15s ease;
                cursor: pointer;
            }

            div[data-testid="stRadio"] > div[role="radiogroup"] > label:hover {
                background: #F3F1FC;
                border-color: #C7C2F2;
            }

            div[data-testid="stRadio"] > div[role="radiogroup"] > label p {
                font-size: 14px !important;
                font-weight: 500 !important;
                color: #1E1C36 !important;
                line-height: 1.4 !important;
            }

            /* Action & Navigation Buttons */
            .stButton > button[kind="primary"] {
                background: #141229 !important;
                color: #FFFFFF !important;
                border: 1px solid #141229 !important;
                border-radius: 12px !important;
                font-weight: 600 !important;
                padding: 0.58rem 1.15rem !important;
                box-shadow: 0 4px 12px rgba(20, 18, 41, 0.12) !important;
                transition: all 0.15s ease !important;
            }

            .stButton > button[kind="primary"]:hover {
                background: #5445D6 !important;
                border-color: #5445D6 !important;
                color: #FFFFFF !important;
            }

            .stButton > button[kind="secondary"],
            .stDownloadButton > button {
                background: #FFFFFF !important;
                color: #121127 !important;
                border: 1px solid #DFDDF0 !important;
                border-radius: 12px !important;
                font-weight: 600 !important;
                padding: 0.58rem 1.15rem !important;
                box-shadow: 0 2px 8px rgba(18, 17, 39, 0.03) !important;
                transition: all 0.15s ease !important;
            }

            .stButton > button[kind="secondary"]:hover,
            .stDownloadButton > button:hover {
                background: #F8F7FC !important;
                border-color: #5445D6 !important;
                color: #5445D6 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_clarvo_sidebar_header(brand_title: str, subtitle: str) -> None:
    st.markdown(
        _compact_html(
            f"""
            <div style="
                display:flex;align-items:center;gap:12px;
                padding:10px 8px 16px 8px;
                border-bottom:1px solid #F1EFF9;
                margin-bottom:12px;
            ">
                <div style="
                    width:38px;height:38px;border-radius:12px;
                    background:#141229;color:#FFFFFF;
                    display:flex;align-items:center;justify-content:center;
                    font-size:16px;font-weight:800;flex-shrink:0;
                "><i class="fa-solid fa-bolt"></i></div>
                <div style="min-width:0;">
                    <div style="font-size:16px;font-weight:800;color:#121127;line-height:1.2;">{brand_title}</div>
                    <div style="font-size:11.5px;color:#8E8CA6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{subtitle}</div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_clarvo_tree_nav(nodes: list[dict], active_key: str, key_prefix: str = "nav") -> str:
    selected = active_key
    for idx, node in enumerate(nodes):
        n_key = node["key"]
        n_label = node["label"]
        children = node.get("children") or []
        badge = node.get("badge")
        display_lbl = f"{n_label} ({badge})" if badge is not None else n_label

        if not children:
            btn_type = "primary" if active_key == n_key else "secondary"
            if st.button(display_lbl, key=f"{key_prefix}_{idx}_{n_key}", type=btn_type, use_container_width=True):
                selected = n_key
        else:
            child_keys = [c["key"] for c in children]
            is_open = active_key in child_keys or active_key == n_key
            with st.expander(display_lbl, expanded=is_open):
                for c_idx, child in enumerate(children):
                    c_key = child["key"]
                    c_lbl = child["label"]
                    c_type = "primary" if active_key == c_key else "secondary"
                    if st.button(c_lbl, key=f"{key_prefix}_{idx}_{c_idx}_{c_key}", type=c_type, use_container_width=True):
                        selected = c_key
    return selected


def render_clarvo_goal_card(title: str, current_val: int, target_val: int, unit_suffix: str = "pts") -> None:
    safe_target = max(1, int(target_val or 1))
    safe_curr = max(0, int(current_val or 0))
    pct = min(100, int(round((safe_curr / safe_target) * 100)))
    st.markdown(
        _compact_html(
            f"""
            <div style="
                background:#F8F7FC;
                border:1px solid #E6E4F2;
                border-radius:16px;
                padding:14px 16px;
                margin-top:16px;
            ">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <span style="font-size:12px;font-weight:700;color:#121127;">{title}</span>
                    <span style="font-size:11.5px;font-weight:700;color:#5445D6;">{pct}%</span>
                </div>
                <div style="width:100%;height:7px;background:#E6E4F2;border-radius:999px;overflow:hidden;">
                    <div style="width:{pct}%;height:100%;background:#141229;border-radius:999px;"></div>
                </div>
                <div style="font-size:11.5px;color:#8E8CA6;margin-top:6px;">
                    {safe_curr:,} / {safe_target:,} {unit_suffix}
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_clean_table(df: pd.DataFrame) -> None:
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_question_header_card(
    q_number: int,
    total_questions: int,
    question_text: str,
) -> None:
    safe_q_text = _html.escape(str(question_text or ""))
    st.markdown(
        _compact_html(
            f"""
            <div class="quiz-q-header-box">
                <div class="quiz-q-counter">Question {int(q_number)} of {int(total_questions)}</div>
                <div class="quiz-q-sub">Choose one answer</div>
                <div class="quiz-q-prompt">{safe_q_text}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_question_option_card(
    q_number: int,
    total_questions: int,
    question_text: str,
    options: list[str],
    selected_value: str | None = None,
) -> None:
    safe_opts = [str(o) for o in (options or [])]
    safe_q_text = _html.escape(str(question_text or ""))
    sel_str = str(selected_value) if selected_value is not None else None

    rows_html = []
    for idx, opt in enumerate(safe_opts):
        is_sel = sel_str is not None and opt == sel_str
        safe_opt = _html.escape(opt)
        border_css = "border-bottom:1px solid #F1EFF9;" if idx < len(safe_opts) - 1 else ""

        if is_sel:
            circle_html = """
            <div style="
                width:22px;height:22px;border-radius:50%;
                background:#141229;border:2px solid #141229;
                display:flex;align-items:center;justify-content:center;
                flex-shrink:0;margin-top:1px;
            ">
                <i class="fa-solid fa-check" style="font-size:10px;color:#FFFFFF;"></i>
            </div>
            """
            label_weight = "700"
            label_color = "#121127"
        else:
            circle_html = """
            <div style="
                width:22px;height:22px;border-radius:50%;
                background:#FFFFFF;border:1.8px solid #D4D2E3;
                flex-shrink:0;margin-top:1px;
            "></div>
            """
            label_weight = "500"
            label_color = "#2B2942"

        rows_html.append(
            f"""
            <div style="
                display:flex;align-items:flex-start;gap:12px;
                padding:11px 4px;width:100%;box-sizing:border-box;{border_css}
            ">
                {circle_html}
                <div style="
                    font-size:14px;font-weight:{label_weight};color:{label_color};
                    line-height:1.4;word-break:break-word;overflow-wrap:anywhere;flex:1;
                ">{safe_opt}</div>
            </div>
            """
        )

    html_block = f"""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <div style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 24px 16px 24px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        width:100%;
        box-sizing:border-box;
        margin-bottom:8px;
    ">
        <div style="font-size:16px;font-weight:700;color:#121127;line-height:1.3;">Question {int(q_number)} of {int(total_questions)}</div>
        <div style="font-size:12.5px;color:#8E8CA6;margin-top:2px;margin-bottom:12px;">Choose one answer</div>
        <div style="font-size:14.5px;font-weight:600;color:#121127;padding-bottom:10px;border-bottom:1px solid #F1EFF9;line-height:1.45;">
            {safe_q_text}
        </div>
        {''.join(rows_html)}
    </div>
    """

    row_h = 56 * len(safe_opts) + 150 + (max(0, len(safe_q_text) - 65) // 60) * 24
    components.html(_compact_html(html_block), height=max(290, row_h))


def render_activity_feed_card(
    title: str,
    items: list[dict] | None = None,
    empty_text: str = "No recent activity yet.",
    max_items: int = 5,
    height_px: int | None = None,
    default_icon: str = "",
) -> None:
    palette = [
        ("#F3E5BE", "#7A5812"),
        ("#E5E7EB", "#4B5563"),
        ("#CFECE4", "#1F6F5C"),
        ("#E3EBD3", "#4F692A"),
        ("#F6DDD2", "#8C4A2E"),
    ]

    safe_max = max(1, int(max_items or 5))
    visible_items = list(items or [])[:safe_max]

    if not visible_items:
        rows_html = f'<div style="padding:18px 0;font-size:13px;color:#8E8CA6;">{empty_text}</div>'
        computed_h = int(height_px) if height_px is not None else 170
    else:
        rendered_rows = []
        estimated_total_h = 84

        for idx, item in enumerate(visible_items):
            actor = str((item or {}).get("actor", "Item"))
            action = str((item or {}).get("action", ""))
            custom_sub = str((item or {}).get("subtext", "")).strip()
            stamp = custom_sub if custom_sub else _format_relative_stamp(str((item or {}).get("timestamp", "")))
            icon_cls = str((item or {}).get("icon") or default_icon or "").strip()
            bg_col, fg_col = palette[idx % len(palette)]
            border_css = "border-bottom:1px solid #F1EFF9;" if idx < len(visible_items) - 1 else ""

            if icon_cls:
                badge_inner = f'<i class="{icon_cls}" style="font-size:14px;color:{fg_col};"></i>'
            else:
                badge_inner = _initials_badge_text(actor)

            combined_len = len(actor) + len(action) + len(stamp)
            row_h = 72 + (max(0, (combined_len - 85) // 75) * 20)
            estimated_total_h += row_h

            rendered_rows.append(
                f"""
                <div style="display:flex;align-items:flex-start;gap:14px;padding:13px 0;width:100%;box-sizing:border-box;{border_css}">
                    <div style="
                        width:36px;
                        height:36px;
                        border-radius:50%;
                        background:{bg_col};
                        color:{fg_col};
                        font-size:12px;
                        font-weight:700;
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        flex-shrink:0;
                        margin-top:2px;
                        letter-spacing:0.02em;
                    ">{badge_inner}</div>
                    <div style="min-width:0;flex:1;">
                        <div style="font-size:13.5px;line-height:1.45;color:#121127;word-break:break-word;overflow-wrap:anywhere;">
                            <span style="font-weight:700;color:#121127;">{actor}</span>
                            <span style="font-weight:400;color:#4B4963;"> {action}</span>
                        </div>
                        <div style="font-size:12px;color:#8E8CA6;margin-top:4px;line-height:1.35;word-break:break-word;">{stamp}</div>
                    </div>
                </div>
                """
            )
        rows_html = "".join(rendered_rows)
        if height_px is not None:
            computed_h = int(height_px)
        else:
            computed_h = max(240, estimated_total_h + 36)

    html_block = f"""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <div style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 22px 16px 22px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        width:100%;
        box-sizing:border-box;
        margin-bottom:8px;
    ">
        <div style="font-size:16px;font-weight:700;color:#121127;margin-bottom:8px;line-height:1.3;">{title}</div>
        {rows_html}
    </div>
    """

    components.html(_compact_html(html_block), height=computed_h)


def render_registration_growth_card(
    groups: list[dict],
    series_meta: list[dict],
    title: str = "User Registration Growth",
    subtitle: str = "Account signups by period",
    pill_label: str = "Growth",
) -> None:
    max_val = 1
    for g in groups:
        for s in series_meta:
            v = float(g.get(s["key"], 0) or 0)
            if v > max_val:
                max_val = v

    if max_val <= 4:
        nice_max = 4
    elif max_val <= 10:
        nice_max = 10
    else:
        nice_max = int(((max_val + 3) // 4) * 4)

    ticks = [nice_max, nice_max * 0.75, nice_max * 0.5, nice_max * 0.25, 0]

    def _fmt_tick(val: float) -> str:
        if float(val).is_integer():
            return str(int(val))
        return f"{val:.1f}"

    grid_rows_html = []
    for t in ticks:
        grid_rows_html.append(
            f"""
            <div style="display:flex;align-items:center;gap:10px;height:36px;">
                <div style="width:36px;text-align:right;font-size:11px;font-weight:500;color:#8E8CA6;flex-shrink:0;">{_fmt_tick(t)}</div>
                <div style="flex:1;border-bottom:1px solid #F1EFF9;height:100%;"></div>
            </div>
            """
        )

    bar_area_px = 148
    group_cols_html = []
    for g in groups:
        bars_html = []
        for s in series_meta:
            val = float(g.get(s["key"], 0) or 0)
            ratio = max(0.0, min(1.0, val / float(nice_max)))
            h_px = int(round(ratio * bar_area_px))
            if val > 0 and h_px < 10:
                h_px = 10
            bars_html.append(
                f"""
                <div title="{s['label']}: {int(val) if val.is_integer() else val}" style="
                    width:8px;
                    height:{h_px}px;
                    background:{s['color']};
                    border-radius:999px;
                    transition:height 0.25s ease;
                "></div>
                """
            )
        group_cols_html.append(
            f"""
            <div style="display:flex;flex-direction:column;align-items:center;flex:1;min-width:44px;">
                <div style="height:{bar_area_px}px;display:flex;align-items:flex-end;justify-content:center;gap:6px;width:100%;">
                    {''.join(bars_html)}
                </div>
                <div style="margin-top:8px;font-size:11.5px;font-weight:500;color:#6E6C88;white-space:nowrap;">{g['label']}</div>
            </div>
            """
        )

    legend_html = "".join(
        f"""
        <div style="display:inline-flex;align-items:center;gap:7px;font-size:12px;font-weight:500;color:#4B4963;">
            <span style="width:9px;height:9px;border-radius:50%;background:{s['color']};display:inline-block;"></span>
            <span>{s['label']}</span>
        </div>
        """
        for s in series_meta
    )

    html_block = f"""
    <div style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 22px 18px 22px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        margin-bottom:4px;
    ">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:18px;">
            <div>
                <div style="font-size:16px;font-weight:700;color:#121127;line-height:1.25;">{title}</div>
                <div style="font-size:12.5px;color:#8E8CA6;margin-top:3px;">{subtitle}</div>
            </div>
            <div style="
                background:#FFFFFF;
                border:1px solid #E6E4F2;
                border-radius:11px;
                padding:6px 13px;
                font-size:12px;
                font-weight:600;
                color:#121127;
                box-shadow:0 2px 6px rgba(18,17,39,0.03);
                white-space:nowrap;
            ">{pill_label}</div>
        </div>

        <div style="position:relative;padding-bottom:6px;">
            <div style="display:flex;flex-direction:column;">
                {''.join(grid_rows_html)}
            </div>
            <div style="
                position:absolute;
                top:18px;
                left:46px;
                right:0;
                display:flex;
                align-items:flex-end;
                justify-content:space-around;
                gap:8px;
            ">
                {''.join(group_cols_html)}
            </div>
        </div>

        <div style="display:flex;align-items:center;flex-wrap:wrap;gap:18px;margin-top:16px;padding-top:4px;">
            {legend_html}
        </div>
    </div>
    """

    components.html(_compact_html(html_block), height=325)


def render_performance_area_card(
    points: list[dict],
    title: str = "Quiz Performance Analytics",
    subtitle: str = "Average score trend across quizzes",
    pill_label: str = "Analytics",
    unit_suffix: str = "%",
) -> None:
    if not points:
        points = [
            {"label": "Point 1", "value": 0.0},
            {"label": "Point 2", "value": 0.0},
            {"label": "Point 3", "value": 0.0},
        ]

    if len(points) == 1:
        points = [{"label": "Start", "value": points[0]["value"]}, points[0]]

    max_v = max(float(p.get("value", 0) or 0) for p in points)
    if unit_suffix == "%":
        y_max = 50.0 if (0 < max_v <= 50) else 100.0
    else:
        y_max = max(4.0, float(((int(max_v) + 3) // 4) * 4))

    y_ticks = [y_max, y_max * 0.75, y_max * 0.5, y_max * 0.25, 0.0]

    def _fmt_y(val: float) -> str:
        if float(val).is_integer():
            return f"{int(val)}{unit_suffix}"
        return f"{val:.0f}{unit_suffix}"

    svg_w = 680
    svg_h = 185
    pad_l = 44
    pad_r = 16
    pad_t = 14
    pad_b = 26
    plot_w = svg_w - pad_l - pad_r
    plot_h = svg_h - pad_t - pad_b

    coords = []
    n_pts = len(points)
    for idx, p in enumerate(points):
        val = max(0.0, min(y_max, float(p.get("value", 0) or 0)))
        x = pad_l + (plot_w * (idx / max(1, n_pts - 1)))
        y = pad_t + plot_h - ((val / max(1.0, y_max)) * plot_h)
        coords.append((x, y, str(p.get("label", "")), val))

    def _build_smooth_path(pts: list[tuple[float, float, str, float]]) -> str:
        if len(pts) == 2:
            x0, y0, _, _ = pts[0]
            x1, y1, _, _ = pts[1]
            cx = (x0 + x1) / 2.0
            return f"M {x0:.1f} {y0:.1f} C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"
        d = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
        for i in range(len(pts) - 1):
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(len(pts) - 1, i + 2)]
            cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
            cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
            cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
            cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
            d.append(f"C {cp1x:.1f} {cp1y:.1f}, {cp2x:.1f} {cp2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")
        return " ".join(d)

    line_d = _build_smooth_path(coords)
    base_y = pad_t + plot_h
    area_d = f"{line_d} L {coords[-1][0]:.1f} {base_y:.1f} L {coords[0][0]:.1f} {base_y:.1f} Z"

    grid_svg = []
    for tick in y_ticks:
        ty = pad_t + plot_h - ((tick / max(1.0, y_max)) * plot_h)
        grid_svg.append(
            f'<line x1="{pad_l}" y1="{ty:.1f}" x2="{svg_w - pad_r}" y2="{ty:.1f}" stroke="#F1EFF9" stroke-width="1" />'
            f'<text x="{pad_l - 8}" y="{ty + 3.5:.1f}" text-anchor="end" fill="#8E8CA6" font-size="10.5" font-weight="500">{_fmt_y(tick)}</text>'
        )

    step = max(1, (n_pts + 5) // 6)
    x_labels_svg = []
    for idx in range(0, n_pts, step):
        x, _, lbl, _ = coords[idx]
        short_lbl = lbl[:12] + ("…" if len(lbl) > 12 else "")
        x_labels_svg.append(
            f'<text x="{x:.1f}" y="{svg_h - 6}" text-anchor="middle" fill="#6E6C88" font-size="10.5" font-weight="500">{short_lbl}</text>'
        )
    if (n_pts - 1) % step != 0:
        x_last, _, lbl_last, _ = coords[-1]
        short_last = lbl_last[:12] + ("…" if len(lbl_last) > 12 else "")
        x_labels_svg.append(
            f'<text x="{x_last:.1f}" y="{svg_h - 6}" text-anchor="middle" fill="#6E6C88" font-size="10.5" font-weight="500">{short_last}</text>'
        )

    html_block = f"""
    <div style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 22px 16px 22px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        margin-bottom:4px;
    ">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:12px;">
            <div>
                <div style="font-size:16px;font-weight:700;color:#121127;line-height:1.25;">{title}</div>
                <div style="font-size:12.5px;color:#8E8CA6;margin-top:3px;">{subtitle}</div>
            </div>
            <div style="
                background:#FFFFFF;
                border:1px solid #E6E4F2;
                border-radius:11px;
                padding:5px 12px;
                font-size:12px;
                font-weight:600;
                color:#121127;
                box-shadow:0 2px 6px rgba(18,17,39,0.03);
                white-space:nowrap;
            ">{pill_label}</div>
        </div>

        <svg viewBox="0 0 {svg_w} {svg_h}" style="width:100%;height:220px;display:block;overflow:visible;">
            <defs>
                <linearGradient id="clarvoStrokeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#1E1B3A" />
                    <stop offset="52%" stop-color="#5445D6" />
                    <stop offset="100%" stop-color="#2EC4B6" />
                </linearGradient>
                <linearGradient id="clarvoAreaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#6C63FF" stop-opacity="0.22" />
                    <stop offset="65%" stop-color="#A5E8E0" stop-opacity="0.14" />
                    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.0" />
                </linearGradient>
            </defs>
            {''.join(grid_svg)}
            <path d="{area_d}" fill="url(#clarvoAreaGrad)" />
            <path d="{line_d}" fill="none" stroke="url(#clarvoStrokeGrad)" stroke-width="2.6" stroke-linecap="round" />
            {''.join(x_labels_svg)}
        </svg>
    </div>
    """

    components.html(_compact_html(html_block), height=305)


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
    notif_text = f"{badge_count} alerts" if badge_count else "Up to date"
    st.markdown(
        _compact_html(
            f"""
            <div class="clarvo-header-banner">
                <div class="clarvo-breadcrumb">{breadcrumb}</div>
                <div class="clarvo-header-top">
                    <div>
                        <h1 style="margin:0 0 0.25rem 0;color:#121127;font-size:1.55rem;">{title}</h1>
                        <p style="margin:0;color:#6E6C88;font-size:0.9rem;">{subtitle}</p>
                    </div>
                    <div class="clarvo-user-pill">
                        <img class="clarvo-avatar-img" src="{avatar_src}" alt="Profile avatar" />
                        <div>
                            <div style="font-size:0.84rem;font-weight:700;color:#121127;line-height:1.15;">{display_name}</div>
                            <div style="font-size:0.71rem;color:#8E8CA6;">{role_label} &bull; <i class="fa-regular fa-bell"></i> {notif_text}</div>
                        </div>
                    </div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str, subtext: str = "") -> None:
    sub_html = f"<div class='clarvo-metric-sub'>{subtext}</div>" if subtext else ""
    st.markdown(
        _compact_html(
            f"""
            <div class="clarvo-card">
                <div class="clarvo-metric-label">{label}</div>
                <div class="clarvo-metric-val">{value}</div>
                {sub_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def difficulty_badge(difficulty: str) -> str:
    cls = {"Easy": "diff-easy", "Medium": "diff-medium", "Hard": "diff-hard"}.get(difficulty, "diff-medium")
    return f"<span class='diff-badge {cls}'>{difficulty}</span>"


def render_live_timer(remaining_seconds: int, total_seconds: int) -> None:
    components.html(
        f"""<div id="clarvo-timer" style="font-family:Inter,system-ui,-apple-system,sans-serif;background:#FFFFFF;border:1px solid #E6E4F2;border-radius:20px;padding:14px 20px;display:flex;align-items:center;justify-content:space-between;color:#121127;box-shadow:0 8px 24px rgba(18,17,39,0.04);"><div><div style="font-size:11px;text-transform:uppercase;letter-spacing:0.06em;color:#8E8CA6;font-weight:700;">Countdown Timer</div><div id="clock" style="font-size:24px;font-weight:800;color:#5445D6;">--:--</div></div><div id="warn" style="font-size:13px;font-weight:500;color:#4B4963;">Quiz auto-submits when time reaches 00:00</div></div><script>let rem={max(0,int(remaining_seconds))};const total={max(1,int(total_seconds))};const clockEl=document.getElementById("clock");const warnEl=document.getElementById("warn");const boxEl=document.getElementById("clarvo-timer");function fmt(s){{const m=Math.floor(s/60);const sec=s%60;return String(m).padStart(2,"0")+":"+String(sec).padStart(2,"0");}}function tick(){{clockEl.textContent=fmt(rem);if(rem<=30&&rem>0){{clockEl.style.color="#DC2626";boxEl.style.borderColor="#FCA5A5";warnEl.style.color="#DC2626";warnEl.textContent="Warning: Under 30 seconds remaining!";}}else if(rem<=Math.floor(total*0.25)&&rem>0){{clockEl.style.color="#D97706";warnEl.style.color="#B45309";warnEl.textContent="Time is running low!";}}if(rem<=0){{clockEl.textContent="00:00";warnEl.textContent="Time expired — auto-submitting...";const btns=window.parent.document.querySelectorAll("button");for(const b of btns){{if(b.innerText&&b.innerText.includes("Submit Quiz")){{b.click();break;}}}}return;}}rem-=1;setTimeout(tick,1000);}}tick();</script>""",
        height=88,
    )


def build_share_url(slug: str) -> str:
    base = st.session_state.get("public_base_url") or ""
    if base:
        return f"{base.rstrip('/')}/?quiz={slug}"
    return f"?quiz={slug}"


def render_footer(platform_name: str = "Ai Quiz") -> None:
    clean_name = platform_name if platform_name and "coralquiz" not in platform_name.lower() else "Ai Quiz"
    st.markdown(
        _compact_html(
            f"""
            <div class="clarvo-footer">
                <strong>{clean_name}</strong> &bull; AI Quiz Management System &bull; Ai Quiz Light Workspace
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
