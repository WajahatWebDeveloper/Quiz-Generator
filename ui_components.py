from datetime import datetime
import html as _html
import math
from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components


def _compact_html(html_str: str) -> str:
    return "\n".join(line.strip() for line in html_str.splitlines() if line.strip())


def _initials_badge_text(text: str) -> str:
    parts = [p for p in (text or "").replace("_", " ").replace("-", " ").split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


def _format_relative_stamp(iso_str: str) -> str:
    if not iso_str:
        return "Just now"
    raw = str(iso_str).strip()
    try:
        cleaned = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is not None:
            dt = dt.astimezone().replace(tzinfo=None)
        now = datetime.now()
        diff = now - dt
        secs = int(diff.total_seconds())
        if secs < 60:
            return "Just now"
        mins = secs // 60
        if mins < 60:
            return f"{mins} min ago"
        hrs = mins // 60
        if hrs < 24:
            return f"{hrs} h ago"
        days = hrs // 24
        if days == 1:
            return f"Yesterday, {dt.strftime('%H:%M')}"
        if days < 7:
            return f"{days} d ago"
        return dt.strftime("%b %d, %H:%M")
    except Exception:
        return raw[:16].replace("T", " ")


def inject_clarvo_light_theme() -> None:
    raw_css = """
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <style>
    html, body, :root, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"], [data-testid="stDecoration"] {
        color-scheme: light !important;
        background-color: #F4F3FA !important;
        color: #121127 !important;
        font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    }
    [data-testid="stHeader"] {
        background-color: rgba(244, 243, 250, 0.92) !important;
        backdrop-filter: blur(10px);
        z-index: 999 !important;
    }
    [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        pointer-events: auto !important;
        z-index: 1000 !important;
    }
    [data-testid="stSidebarCollapsedControl"] button, [data-testid="stExpandSidebarButton"] button, [data-testid="stSidebarCollapseButton"] button, [data-testid="collapsedControl"] button, button[kind="headerNoPadding"] {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        visibility: visible !important;
        opacity: 1 !important;
        background-color: #FFFFFF !important;
        color: #121127 !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 12px !important;
        min-width: 34px !important;
        min-height: 34px !important;
        box-shadow: 0 2px 8px rgba(18, 17, 39, 0.04) !important;
    }
    [data-testid="stSidebarCollapsedControl"] svg, [data-testid="stExpandSidebarButton"] svg, [data-testid="stSidebarCollapseButton"] svg, [data-testid="collapsedControl"] svg, button[kind="headerNoPadding"] svg {
        fill: #121127 !important;
        color: #121127 !important;
    }
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div, [data-testid="stSidebarContent"] {
        background-color: #F8F7FC !important;
        color: #121127 !important;
        border-right: 1px solid #E6E4F2 !important;
    }
    [data-testid="stSidebar"] .block-container {
        padding-top: 1.15rem;
        padding-bottom: 1.15rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }
    [data-testid="stToolbarActions"], [data-testid="stHeaderActionElements"], [data-testid="stDeployButton"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"], .stDeployButton, div[class*="viewerBadge"], div[class*="manageApp"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }
    h1, h2, h3, h4, h5, h6, p, span, li, label, [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, [data-testid="stWidgetLabel"] label, [data-testid="stWidgetLabel"] p, [data-testid="stMetricLabel"] p, [data-testid="stMetricValue"] div, [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] span, [data-testid="stRadio"] label, [data-testid="stRadio"] span {
        color: #121127 !important;
    }
    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
        color: #8E8CA6 !important;
    }
    [data-testid="stToast"],
    [data-testid="stToast"] > div,
    div[data-baseweb="toast"] {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border: 1px solid #D6D1F5 !important;
        border-radius: 16px !important;
        box-shadow: 0 12px 28px rgba(18, 17, 39, 0.12) !important;
    }
    [data-testid="stToast"] *,
    div[data-baseweb="toast"] * {
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    [data-testid="stToast"] button,
    div[data-baseweb="toast"] button {
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: #6E6C88 !important;
    }
    code, pre, pre code, [data-testid="stCode"], [data-testid="stCode"] > div, [data-testid="stCodeBlock"], [data-testid="stCodeBlock"] > div {
        background-color: #F8F7FC !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 10px !important;
    }
    code {
        padding: 2px 7px !important;
        font-weight: 600 !important;
    }
    pre {
        padding: 12px 14px !important;
    }
    [data-testid="stForm"], [data-testid="stExpander"], [data-testid="stExpander"] > div, [data-testid="stExpanderDetails"], [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 20px !important;
        box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04) !important;
    }
    [data-testid="stExpander"] summary {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        padding: 0.78rem 1.05rem !important;
        font-weight: 600 !important;
        border-radius: 18px !important;
    }
    [data-testid="stExpander"] summary svg {
        fill: #121127 !important;
        color: #121127 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 16px !important;
        padding: 5px !important;
        gap: 6px !important;
        box-shadow: 0 4px 14px rgba(18, 17, 39, 0.03) !important;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        color: #6E6C88 !important;
        border-radius: 11px !important;
        font-weight: 600 !important;
        padding: 8px 16px !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #EFECFB !important;
        color: #5445D6 !important;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] > div > div,
    [data-testid="stNumberInput"] > div > div,
    [data-baseweb="input"],
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"],
    [data-baseweb="textarea"],
    [data-baseweb="textarea"] > div,
    [data-baseweb="select"],
    [data-baseweb="select"] > div,
    [data-baseweb="select"] > div > div,
    [data-baseweb="select"] span,
    [data-baseweb="select"] input,
    div[data-baseweb="input"] input,
    div[data-baseweb="base-input"] input {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border-color: #E6E4F2 !important;
        border-radius: 12px !important;
    }
    [data-baseweb="select"] svg {
        fill: #121127 !important;
        color: #121127 !important;
    }
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [data-baseweb="menu"] > div,
    ul[data-testid="stSelectboxVirtualDropdown"],
    ul[role="listbox"],
    div[role="listbox"] {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 14px !important;
        box-shadow: 0 12px 28px rgba(18, 17, 39, 0.10) !important;
    }
    li[role="option"],
    div[role="option"],
    [data-baseweb="menu"] li,
    [data-baseweb="menu"] ul li,
    ul[role="listbox"] li {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    li[role="option"] *,
    div[role="option"] *,
    [data-baseweb="menu"] li * {
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    li[role="option"]:hover,
    li[role="option"][aria-selected="true"],
    div[role="option"]:hover,
    div[role="option"][aria-selected="true"],
    [data-baseweb="menu"] li:hover {
        background-color: #EFECFB !important;
        color: #5445D6 !important;
        -webkit-text-fill-color: #5445D6 !important;
    }
    li[role="option"]:hover *,
    li[role="option"][aria-selected="true"] *,
    [data-baseweb="menu"] li:hover * {
        color: #5445D6 !important;
        -webkit-text-fill-color: #5445D6 !important;
    }
    [data-testid="stNumberInput"] button {
        background-color: #F4F3FA !important;
        color: #121127 !important;
        border-color: #E6E4F2 !important;
    }
    [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] > div,
    [data-testid="stDataFrame"] > div > div,
    [data-testid="stDataFrame"] iframe,
    [data-testid="stTable"],
    [data-testid="stTable"] table {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 18px !important;
        box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04) !important;
        --gdg-bg-cell: #FFFFFF !important;
        --gdg-bg-cell-medium: #FAF9FE !important;
        --gdg-bg-header: #F8F7FC !important;
        --gdg-bg-header-has-focus: #EFECFB !important;
        --gdg-bg-header-hovered: #F1EFF9 !important;
        --gdg-text-dark: #121127 !important;
        --gdg-text-medium: #4B4963 !important;
        --gdg-text-light: #6E6C88 !important;
        --gdg-text-header: #4B4963 !important;
        --gdg-border-color: #ECEAF6 !important;
        --gdg-horizontal-border-color: #ECEAF6 !important;
        --gdg-accent-light: #EFECFB !important;
        --gdg-accent-bg: #EFECFB !important;
        --gdg-accent-fg: #5445D6 !important;
    }
    [data-testid="stDataFrame"] canvas,
    [data-testid="stDataFrame"] [role="grid"],
    [data-testid="stDataFrame"] [role="columnheader"],
    [data-testid="stDataFrame"] [role="gridcell"] {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    [data-testid="stDataFrame"] [role="columnheader"] {
        background-color: #F8F7FC !important;
        color: #4B4963 !important;
        -webkit-text-fill-color: #4B4963 !important;
        font-weight: 700 !important;
        border-bottom: 1px solid #E6E4F2 !important;
    }
    [data-testid="stDataFrame"] [role="gridcell"] {
        border-bottom: 1px solid #F1EFF9 !important;
    }
    [data-testid="stTable"] thead th {
        background-color: #F8F7FC !important;
        color: #4B4963 !important;
        -webkit-text-fill-color: #4B4963 !important;
        border-bottom: 1px solid #E6E4F2 !important;
    }
    [data-testid="stTable"] tbody td {
        background-color: #FFFFFF !important;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        border-bottom: 1px solid #F1EFF9 !important;
    }
    [data-testid="stVegaLiteChart"], [data-testid="stVegaLiteChart"] > div, [data-testid="stVegaLiteChart"] canvas {
        background-color: #FFFFFF !important;
        color: #121127 !important;
    }
    [data-testid="stAlert"], [data-testid="stAlert"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #E6E4F2 !important;
        border-radius: 16px !important;
        color: #121127 !important;
        box-shadow: 0 6px 18px rgba(18, 17, 39, 0.03) !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] span, [data-testid="stAlert"] a {
        color: #121127 !important;
    }
    hr {
        border: none !important;
        border-top: 1px solid #ECEAF6 !important;
        margin: 1.25rem 0 !important;
    }
    .clarvo-brand-row {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 2px 4px 6px 4px;
    }
    .clarvo-brand-badge {
        width: 36px;
        height: 36px;
        border-radius: 11px;
        background: #5445D6;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800;
        font-size: 16px;
        box-shadow: 0 6px 14px rgba(84, 69, 214, 0.22);
    }
    .clarvo-brand-title {
        font-weight: 800;
        font-size: 1.18rem;
        line-height: 1.15;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    .clarvo-sub-status {
        display: flex;
        align-items: center;
        gap: 7px;
        font-size: 0.78rem;
        color: #8E8CA6 !important;
        -webkit-text-fill-color: #8E8CA6 !important;
        padding: 0 6px 12px 6px;
        margin-bottom: 4px;
    }
    .clarvo-live-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #10B981;
        display: inline-block;
        flex-shrink: 0;
    }
    [data-testid="stSidebar"] div[data-testid="stButton"] > button, [data-testid="stSidebar"] button {
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        text-align: left !important;
        background-color: transparent !important;
        color: #2B2942 !important;
        border: 1px solid transparent !important;
        border-radius: 14px !important;
        padding: 0.58rem 0.9rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        transition: background-color 0.16s ease, color 0.16s ease, transform 0.14s ease !important;
        margin-bottom: 2px !important;
        box-shadow: none !important;
    }
    [data-testid="stSidebar"] div[data-testid="stButton"] > button > div, [data-testid="stSidebar"] div[data-testid="stButton"] > button p, [data-testid="stSidebar"] div[data-testid="stButton"] > button span {
        width: 100% !important;
        text-align: left !important;
        justify-content: flex-start !important;
        color: #2B2942 !important;
        -webkit-text-fill-color: #2B2942 !important;
    }
    [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
        background-color: #ECEAF7 !important;
        color: #121127 !important;
        transform: translateX(2px);
    }
    [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] {
        background: #5445D6 !important;
        color: #FFFFFF !important;
        border: 1px solid #5445D6 !important;
        border-radius: 15px !important;
        box-shadow: 0 8px 18px rgba(84, 69, 214, 0.22) !important;
    }
    [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] > div, [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] p, [data-testid="stSidebar"] div[data-testid="stButton"] > button[kind="primary"] span {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    .clarvo-sub-spacer {
        padding-left: 14px;
        border-left: 2px solid #E6E4F2;
        margin-left: 12px;
        margin-top: 2px;
        margin-bottom: 6px;
    }
    .clarvo-pill-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 24px;
        height: 24px;
        padding: 0 8px;
        border-radius: 8px;
        background: #ECEAF7;
        color: #2B2942 !important;
        -webkit-text-fill-color: #2B2942 !important;
        font-size: 0.76rem;
        font-weight: 700;
        margin-top: 7px;
    }
    .clarvo-ring-dot {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        border: 3px solid #10B981;
        margin-top: 12px;
    }
    [data-testid="stMain"] button[kind="primary"],
    [data-testid="stMain"] .stButton > button[kind="primary"],
    [data-testid="stMain"] .stFormSubmitButton > button[kind="primary"],
    [data-testid="stMain"] .stDownloadButton > button[kind="primary"] {
        background: #141229 !important;
        color: #FFFFFF !important;
        border: 1px solid #141229 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.56rem 1.15rem !important;
        min-height: 42px !important;
        box-shadow: 0 6px 16px rgba(20, 18, 41, 0.14) !important;
        transition: all 0.15s ease !important;
    }
    [data-testid="stMain"] button[kind="primary"]:hover,
    [data-testid="stMain"] .stButton > button[kind="primary"]:hover,
    [data-testid="stMain"] .stFormSubmitButton > button[kind="primary"]:hover,
    [data-testid="stMain"] .stDownloadButton > button[kind="primary"]:hover {
        background: #5445D6 !important;
        border-color: #5445D6 !important;
        color: #FFFFFF !important;
    }
    [data-testid="stMain"] button[kind="primary"] p,
    [data-testid="stMain"] button[kind="primary"] span,
    [data-testid="stMain"] button[kind="primary"] div {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    [data-testid="stMain"] button[kind="secondary"],
    [data-testid="stMain"] .stButton > button:not([kind="primary"]),
    [data-testid="stMain"] .stFormSubmitButton > button:not([kind="primary"]),
    [data-testid="stMain"] .stDownloadButton > button:not([kind="primary"]) {
        background: #FFFFFF !important;
        color: #121127 !important;
        border: 1px solid #DFDDF0 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.56rem 1.15rem !important;
        min-height: 42px !important;
        box-shadow: 0 2px 8px rgba(18, 17, 39, 0.03) !important;
        transition: all 0.15s ease !important;
    }
    [data-testid="stMain"] button[kind="secondary"] p,
    [data-testid="stMain"] button[kind="secondary"] span,
    [data-testid="stMain"] button[kind="secondary"] div,
    [data-testid="stMain"] .stFormSubmitButton > button:not([kind="primary"]) p,
    [data-testid="stMain"] .stFormSubmitButton > button:not([kind="primary"]) span,
    [data-testid="stMain"] .stFormSubmitButton > button:not([kind="primary"]) div {
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
    }
    [data-testid="stMain"] button:not([kind="primary"]):hover {
        background: #F8F7FC !important;
        border-color: #5445D6 !important;
        color: #5445D6 !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-card, [data-testid="stSidebar"] .clarvo-goal-card div, [data-testid="stSidebar"] .clarvo-goal-card span, [data-testid="stSidebar"] .clarvo-goal-card i {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-card {
        background: #141229 !important;
        border: 1px solid #262346 !important;
        border-radius: 20px !important;
        padding: 16px 18px !important;
        margin-top: 16px !important;
        box-shadow: 0 12px 26px rgba(20, 18, 41, 0.16) !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-label {
        font-size: 0.8rem !important;
        color: #B7B5CC !important;
        -webkit-text-fill-color: #B7B5CC !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-num {
        font-size: 1.55rem !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-target {
        font-size: 0.82rem !important;
        color: #9593AD !important;
        -webkit-text-fill-color: #9593AD !important;
    }
    [data-testid="stSidebar"] .clarvo-goal-track {
        width: 100%;
        height: 6px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.14);
        overflow: hidden;
        margin-top: 12px;
    }
    [data-testid="stSidebar"] .clarvo-goal-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #5445D6 0%, #38BDF8 55%, #10B981 100%);
        transition: width 0.25s ease;
    }
    .clarvo-header-banner {
        background: #FFFFFF;
        border: 1px solid #E6E4F2;
        border-radius: 20px;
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
        background: #F8F7FC;
        border: 1px solid #E6E4F2;
        border-radius: 999px;
        padding: 5px 14px 5px 5px;
    }
    .clarvo-avatar-img {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        object-fit: cover;
        border: 1px solid #E6E4F2;
    }
    .clarvo-breadcrumb {
        font-size: 0.78rem;
        color: #8E8CA6 !important;
        margin-bottom: 0.3rem;
    }
    .clarvo-tag {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        background: #EFECFB;
        color: #5445D6 !important;
        -webkit-text-fill-color: #5445D6 !important;
        margin-bottom: 0.45rem;
    }
    .clarvo-card {
        background: #FFFFFF;
        border: 1px solid #E6E4F2;
        border-radius: 20px;
        padding: 1.2rem 1.35rem;
        box-shadow: 0 8px 24px rgba(18, 17, 39, 0.04);
        transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
        margin-bottom: 0.75rem;
    }
    .clarvo-card:hover {
        transform: translateY(-2px);
        border-color: #D2CCF5;
        box-shadow: 0 12px 28px rgba(84, 69, 214, 0.07);
    }
    .clarvo-section-title {
        font-size: 16px;
        font-weight: 700;
        color: #121127 !important;
        -webkit-text-fill-color: #121127 !important;
        padding-bottom: 0.65rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid #F1EFF9;
    }
    .clarvo-metric-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #6E6C88 !important;
        -webkit-text-fill-color: #6E6C88 !important;
        margin-bottom: 0.35rem;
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
        font-weight: 600;
        color: #5445D6 !important;
        -webkit-text-fill-color: #5445D6 !important;
        background: #EFECFB;
        padding: 2px 9px;
        border-radius: 999px;
        margin-top: 0.45rem;
    }
    .diff-badge {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
    }
    .diff-easy { background: #CFECE4; color: #1F6F5C !important; -webkit-text-fill-color: #1F6F5C !important; }
    .diff-medium { background: #F3E5BE; color: #7A5812 !important; -webkit-text-fill-color: #7A5812 !important; }
    .diff-hard { background: #F6DDD2; color: #8C4A2E !important; -webkit-text-fill-color: #8C4A2E !important; }
    .clarvo-footer {
        margin-top: 2.5rem;
        padding-top: 1rem;
        border-top: 1px solid #ECEAF6;
        color: #8E8CA6 !important;
        font-size: 0.82rem;
        text-align: center;
    }
    </style>
    """
    st.markdown(_compact_html(raw_css), unsafe_allow_html=True)

    components.html(
        """<script>(function(){const doc=window.parent.document;const styleId="clarvo-light-grid-patch";if(!doc.getElementById(styleId)){const s=doc.createElement("style");s.id=styleId;s.textContent='[data-testid="stToast"],[data-testid="stToast"]>div,div[data-baseweb="toast"]{background-color:#FFFFFF!important;color:#121127!important;-webkit-text-fill-color:#121127!important;border:1px solid #D6D1F5!important;border-radius:16px!important;box-shadow:0 12px 28px rgba(18,17,39,0.12)!important;}[data-testid="stToast"] *,div[data-baseweb="toast"] *{color:#121127!important;-webkit-text-fill-color:#121127!important;}[data-testid="stDataFrame"],[data-testid="stDataFrame"]>div,[data-testid="stDataFrame"] iframe{background-color:#FFFFFF!important;color:#121127!important;border-color:#E6E4F2!important;}[data-baseweb="popover"],[data-baseweb="popover"]>div,[data-baseweb="menu"],ul[role="listbox"],li[role="option"]{background-color:#FFFFFF!important;color:#121127!important;-webkit-text-fill-color:#121127!important;}li[role="option"]:hover,li[role="option"][aria-selected="true"]{background-color:#EFECFB!important;color:#5445D6!important;-webkit-text-fill-color:#5445D6!important;}';doc.head.appendChild(s);}})();</script>""",
        height=0,
    )


def render_clean_table(df: "pd.DataFrame") -> None:
    if df is None or df.empty:
        st.info("No rows to display.")
        return

    headers_html = "".join(
        f"<th style='padding:11px 14px;text-align:left;font-size:12px;font-weight:700;color:#4B4963;background:#F8F7FC;border-bottom:1px solid #E6E4F2;white-space:nowrap;'>{col}</th>"
        for col in df.columns
    )

    body_rows = []
    for _, row in df.iterrows():
        cells = "".join(
            f"<td style='padding:11px 14px;font-size:13px;color:#121127;background:#FFFFFF;border-bottom:1px solid #F1EFF9;white-space:nowrap;'>{val}</td>"
            for val in row
        )
        body_rows.append(f"<tr>{cells}</tr>")

    table_html = (
        "<div style='background:#FFFFFF;border:1px solid #E6E4F2;border-radius:18px;overflow-x:auto;box-shadow:0 8px 24px rgba(18,17,39,0.04);margin-bottom:12px;'>"
        "<table style='width:100%;border-collapse:collapse;font-family:Inter,-apple-system,BlinkMacSystemFont,\"Segoe UI\",Roboto,sans-serif;'>"
        f"<thead><tr>{headers_html}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table></div>"
    )
    st.markdown(_compact_html(table_html), unsafe_allow_html=True)


def build_avatar_data_uri(name: str, avatar_url: str = "") -> str:
    clean_url = (avatar_url or "").strip()
    if clean_url.startswith(("http://", "https://", "data:image/")):
        return clean_url
    initials = "".join(part[0].upper() for part in (name or "U").strip().split()[:2]) or "U"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="32" fill="#F3E5BE"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'font-family="Inter, Arial, sans-serif" font-size="24" font-weight="700" fill="#7A5812">{initials}</text>'
        f"</svg>"
    )
    return f"data:image/svg+xml;utf8,{quote(svg)}"


def render_clarvo_sidebar_header(brand_name: str = "Ai Quiz", status_text: str = "Quiz Studio · Active") -> None:
    st.markdown(
        _compact_html(
            f"""
            <div class="clarvo-brand-row">
                <div class="clarvo-brand-badge"><i class="fa-solid fa-gauge-high"></i></div>
                <div class="clarvo-brand-title">{brand_name}</div>
            </div>
            <div class="clarvo-sub-status">
                <span class="clarvo-live-dot"></span>
                <span>{status_text}</span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_clarvo_tree_nav(
    nodes: list[dict],
    active_key: str,
    key_prefix: str = "nav",
) -> str:
    selected = active_key
    for node in nodes:
        n_key = node["key"]
        n_label = node["label"]
        children = node.get("children") or []
        badge = node.get("badge")
        live_ring = bool(node.get("live_ring"))

        exp_state_key = f"{key_prefix}_exp_{n_key}"
        child_keys = {c["key"] for c in children}
        if active_key in child_keys:
            st.session_state[exp_state_key] = True
        st.session_state.setdefault(exp_state_key, False)

        is_active = (active_key == n_key) and not children
        btn_type = "primary" if is_active else "secondary"
        btn_label = f"  {n_label}"

        if children:
            is_open = bool(st.session_state[exp_state_key])
            if badge is not None:
                c_main, c_meta = st.columns([4.6, 0.9])
                with c_main:
                    if st.button(btn_label, key=f"{key_prefix}_grp_{n_key}", type=btn_type, use_container_width=True):
                        st.session_state[exp_state_key] = not is_open
                        st.rerun()
                with c_meta:
                    st.markdown(f"<div class='clarvo-pill-badge'>{badge}</div>", unsafe_allow_html=True)
            else:
                if st.button(btn_label, key=f"{key_prefix}_grp_{n_key}", type=btn_type, use_container_width=True):
                    st.session_state[exp_state_key] = not is_open
                    st.rerun()

            if is_open:
                st.markdown("<div class='clarvo-sub-spacer'>", unsafe_allow_html=True)
                for child in children:
                    c_key = child["key"]
                    c_label = child["label"]
                    c_active = c_key == active_key
                    if st.button(
                        f"  {c_label}",
                        key=f"{key_prefix}_sub_{c_key}",
                        type="primary" if c_active else "secondary",
                        use_container_width=True,
                    ):
                        selected = c_key
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            if live_ring or badge is not None:
                c_main, c_meta = st.columns([4.7, 0.8])
                with c_main:
                    if st.button(btn_label, key=f"{key_prefix}_item_{n_key}", type=btn_type, use_container_width=True):
                        selected = n_key
                with c_meta:
                    if live_ring:
                        st.markdown("<div style='text-align:center;'><span class='clarvo-ring-dot'></span></div>", unsafe_allow_html=True)
                    elif badge is not None:
                        st.markdown(f"<div class='clarvo-pill-badge'>{badge}</div>", unsafe_allow_html=True)
            else:
                if st.button(btn_label, key=f"{key_prefix}_item_{n_key}", type=btn_type, use_container_width=True):
                    selected = n_key

    icon_map = {}
    for node in nodes:
        icon_map[node["label"]] = node.get("fa_icon") or "fa-solid fa-circle"
        for child in (node.get("children") or []):
            icon_map[child["label"]] = child.get("fa_icon") or "fa-solid fa-angle-right"

    items_js = ", ".join(f'"{k}": "{v}"' for k, v in icon_map.items())
    components.html(
        f"""<script>(function(){{const icons={{{items_js}}};const doc=window.parent.document;doc.querySelectorAll('[data-testid="stSidebar"] button').forEach(btn=>{{const p=btn.querySelector('p');if(!p)return;const txt=p.innerText.trim();const cls=icons[txt];if(!cls)return;if(!p.querySelector('i.fa-clarvo-nav')){{const i=doc.createElement('i');i.className=cls+' fa-clarvo-nav';i.style.marginRight='10px';i.style.width='16px';i.style.textAlign='center';p.prepend(i);}}}});}})();</script>""",
        height=0,
    )

    return selected


def render_clarvo_goal_card(
    label: str,
    current_val: int,
    target_val: int = 2000,
    unit_suffix: str = "pts",
) -> None:
    safe_target = max(1, target_val)
    pct = max(4, min(100, int((current_val / safe_target) * 100)))
    st.markdown(
        _compact_html(
            f"""
            <div class="clarvo-goal-card">
                <div class="clarvo-goal-label"><i class="fa-solid fa-bullseye" style="margin-right:7px;"></i>{label}</div>
                <div style="margin-top:8px;">
                    <span class="clarvo-goal-num">{current_val:,}</span>
                    <span class="clarvo-goal-target"> / {safe_target:,} {unit_suffix}</span>
                </div>
                <div class="clarvo-goal-track">
                    <div class="clarvo-goal-fill" style="width:{pct}%;"></div>
                </div>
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
    q_index: int = 0,
    nonce: str = "run",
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
            <div class="quiz-opt-circle" style="
                width:22px;height:22px;border-radius:50%;
                background:#141229;border:2px solid #141229;
                display:flex;align-items:center;justify-content:center;
                flex-shrink:0;margin-top:1px;
            ">
                <i class="fa-solid fa-check quiz-opt-check" style="font-size:10px;color:#FFFFFF;display:flex;"></i>
            </div>
            """
            label_weight = "700"
            label_color = "#121127"
            sel_attr = "1"
        else:
            circle_html = """
            <div class="quiz-opt-circle" style="
                width:22px;height:22px;border-radius:50%;
                background:#FFFFFF;border:1.8px solid #D4D2E3;
                display:flex;align-items:center;justify-content:center;
                flex-shrink:0;margin-top:1px;
            ">
                <i class="fa-solid fa-check quiz-opt-check" style="font-size:10px;color:#FFFFFF;display:none;"></i>
            </div>
            """
            label_weight = "500"
            label_color = "#2B2942"
            sel_attr = "0"

        rows_html.append(
            f"""
            <div
                class="quiz-opt-row"
                data-selected="{sel_attr}"
                data-q-idx="{int(q_index)}"
                data-opt-idx="{int(idx)}"
                data-nonce="{_html.escape(str(nonce))}"
                style="
                    display:flex;align-items:flex-start;gap:12px;
                    padding:12px 6px;width:100%;box-sizing:border-box;
                    cursor:pointer;border-radius:10px;{border_css}
                "
            >
                {circle_html}
                <div class="quiz-opt-text" style="
                    font-size:14px;font-weight:{label_weight};color:{label_color};
                    line-height:1.4;word-break:break-word;overflow-wrap:anywhere;flex:1;
                ">{safe_opt}</div>
            </div>
            """
        )

    card_dom_id = f"qcard_{_html.escape(str(nonce))}_{int(q_index)}"

    html_block = f"""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous" referrerpolicy="no-referrer" />
    <div id="{card_dom_id}" style="
        background:#FFFFFF;
        border:1px solid #E6E4F2;
        border-radius:20px;
        padding:20px 24px 16px 24px;
        box-shadow:0 8px 24px rgba(18,17,39,0.04);
        font-family:Inter,-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
        width:100%;
        box-sizing:border-box;
        margin-bottom:10px;
    ">
        <div style="font-size:16px;font-weight:700;color:#121127;line-height:1.3;">Question {int(q_number)} of {int(total_questions)}</div>
        <div style="font-size:12.5px;color:#8E8CA6;margin-top:2px;margin-bottom:12px;">Choose one answer</div>
        <div style="font-size:14.5px;font-weight:600;color:#121127;padding-bottom:10px;border-bottom:1px solid #F1EFF9;line-height:1.45;">
            {safe_q_text}
        </div>
        {''.join(rows_html)}
    </div>
    <script>
    (function() {{
        const root = document.getElementById("{card_dom_id}");
        if (!root) return;
        const rows = Array.from(root.querySelectorAll(".quiz-opt-row"));

        function paintSelection(activeRow) {{
            rows.forEach(r => {{
                const isAct = r === activeRow;
                const circ = r.querySelector(".quiz-opt-circle");
                const chk = r.querySelector(".quiz-opt-check");
                const txt = r.querySelector(".quiz-opt-text");
                r.setAttribute("data-selected", isAct ? "1" : "0");
                if (circ) {{
                    circ.style.background = isAct ? "#141229" : "#FFFFFF";
                    circ.style.border = isAct ? "2px solid #141229" : "1.8px solid #D4D2E3";
                }}
                if (chk) {{
                    chk.style.display = isAct ? "flex" : "none";
                }}
                if (txt) {{
                    txt.style.fontWeight = isAct ? "700" : "500";
                    txt.style.color = isAct ? "#121127" : "#2B2942";
                }}
            }});
        }}

        rows.forEach(row => {{
            row.addEventListener("mouseenter", () => {{
                if (row.getAttribute("data-selected") !== "1") {{
                    row.style.background = "#FAF9FE";
                }}
            }});
            row.addEventListener("mouseleave", () => {{
                row.style.background = "transparent";
            }});
            row.addEventListener("click", () => {{
                paintSelection(row);
                try {{
                    const qIdx = row.getAttribute("data-q-idx");
                    const oIdx = row.getAttribute("data-opt-idx");
                    const nVal = row.getAttribute("data-nonce");
                    const parentWin = window.parent;
                    const url = new URL(parentWin.location.href);
                    url.searchParams.set("ans_q", qIdx);
                    url.searchParams.set("ans_o", oIdx);
                    url.searchParams.set("ans_n", nVal);
                    parentWin.history.replaceState({{}}, "", url.toString());
                }} catch (_) {{}}
            }});
        }});
    }})();
    </script>
    """

    row_h = 56 * len(safe_opts) + 155 + (max(0, len(safe_q_text) - 65) // 60) * 24
    components.html(_compact_html(html_block), height=max(295, row_h))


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
        rows_html = f'<div style="padding:18px 0;font-size:13px;color:#8E8CA6;">{_html.escape(str(empty_text))}</div>'
        computed_h = int(height_px) if height_px is not None else 170
    else:
        rendered_rows = []
        estimated_total_h = 74

        for idx, item in enumerate(visible_items):
            actor_raw = str((item or {}).get("actor", "Item"))
            action_raw = str((item or {}).get("action", ""))
            custom_sub = str((item or {}).get("subtext", "")).strip()
            stamp_raw = custom_sub if custom_sub else _format_relative_stamp(str((item or {}).get("timestamp", "")))
            icon_cls = str((item or {}).get("icon") or default_icon or "").strip()
            bg_col, fg_col = palette[idx % len(palette)]
            border_css = "border-bottom:1px solid #F1EFF9;" if idx < len(visible_items) - 1 else ""

            actor_esc = _html.escape(actor_raw)
            action_esc = _html.escape(action_raw)
            stamp_esc = _html.escape(stamp_raw)

            if icon_cls:
                badge_inner = f'<i class="{_html.escape(icon_cls)}" style="font-size:14px;color:{fg_col};"></i>'
            else:
                badge_inner = _html.escape(_initials_badge_text(actor_raw))

            main_line_len = len(actor_raw) + len(action_raw)
            sub_line_len = len(stamp_raw)
            main_lines = max(1, math.ceil(main_line_len / 115.0))
            sub_lines = max(1, math.ceil(sub_line_len / 130.0))
            row_h = 34 + (main_lines * 21) + (sub_lines * 17)
            estimated_total_h += row_h

            rendered_rows.append(
                f"""
                <div style="display:flex;flex-direction:row;align-items:flex-start;justify-content:flex-start;gap:14px;padding:13px 0;width:100%;max-width:100%;box-sizing:border-box;{border_css}">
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
                    <div style="flex:1 1 auto;min-width:0;max-width:100%;">
                        <div style="font-size:13.5px;line-height:1.45;color:#121127;white-space:normal;word-break:normal;overflow-wrap:break-word;">
                            <span style="font-weight:700;color:#121127;">{actor_esc}</span>
                            <span style="font-weight:400;color:#4B4963;"> {action_esc}</span>
                        </div>
                        <div style="font-size:12px;color:#8E8CA6;margin-top:4px;line-height:1.35;white-space:normal;word-break:normal;overflow-wrap:break-word;">{stamp_esc}</div>
                    </div>
                </div>
                """
            )
        rows_html = "".join(rendered_rows)
        if height_px is not None:
            computed_h = max(int(height_px), estimated_total_h + 24)
        else:
            computed_h = max(210, estimated_total_h + 32)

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
        max-width:100%;
        box-sizing:border-box;
        margin-bottom:8px;
    ">
        <div style="font-size:16px;font-weight:700;color:#121127;margin-bottom:8px;line-height:1.3;width:100%;">{_html.escape(str(title))}</div>
        <div style="display:flex;flex-direction:column;width:100%;">{rows_html}</div>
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
