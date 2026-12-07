from datetime import datetime
from io import BytesIO
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _build_styles():
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "QuizTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "QuizSub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    q_style = ParagraphStyle(
        "QuestionText",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=10,
        spaceAfter=4,
    )
    opt_style = ParagraphStyle(
        "OptionText",
        parent=styles["Normal"],
        fontSize=10,
        leftIndent=16,
        textColor=colors.HexColor("#334155"),
        spaceAfter=2,
    )
    ans_style = ParagraphStyle(
        "AnswerText",
        parent=styles["Normal"],
        fontSize=9.5,
        leftIndent=16,
        textColor=colors.HexColor("#065F46"),
        spaceBefore=3,
        spaceAfter=8,
    )
    return title_style, subtitle_style, q_style, opt_style, ans_style


def generate_quiz_sheet_pdf(
    quiz_title: str,
    category: str,
    difficulty: str,
    questions: list[dict[str, Any]],
    include_answers: bool = True,
) -> bytes:
    """Generate a printable PDF of quiz questions (with optional answer key)."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    title_style, subtitle_style, q_style, opt_style, ans_style = _build_styles()
    story = []

    story.append(Paragraph(escape(quiz_title), title_style))
    meta = f"Category: {escape(category)}  |  Difficulty: {escape(difficulty)}  |  Questions: {len(questions)}  |  Generated: {datetime.utcnow().strftime('%Y-%m-%d')}"
    story.append(Paragraph(meta, subtitle_style))

    letters = ["A", "B", "C", "D"]
    for idx, q in enumerate(questions, start=1):
        story.append(Paragraph(f"<b>Q{idx}.</b> {escape(q['question'])}", q_style))
        for opt_idx, opt in enumerate(q.get("options", [])):
            prefix = letters[opt_idx] if opt_idx < 4 else "-"
            story.append(Paragraph(f"{prefix}. {escape(str(opt))}", opt_style))
        if include_answers:
            ans = escape(str(q.get("answer", "")))
            exp = escape(str(q.get("explanation", "")))
            story.append(Paragraph(f"<b>Correct Answer:</b> {ans}<br/><i>Explanation:</i> {exp}", ans_style))
        else:
            story.append(Spacer(1, 8))

    doc.build(story)
    return buf.getvalue()


def generate_attempt_report_pdf(attempt: dict[str, Any], username: str) -> bytes:
    """Generate a formal performance report PDF for a completed quiz attempt."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )
    title_style, subtitle_style, q_style, opt_style, ans_style = _build_styles()
    story = []

    story.append(Paragraph("AI Quiz Platform — Performance Report", title_style))
    story.append(
        Paragraph(
            f"Quiz: <b>{escape(attempt['quiz_title'])}</b>  |  Candidate: <b>{escape(username)}</b>  |  Completed: {escape(attempt['completed_at'][:19].replace('T', ' '))} UTC",
            subtitle_style,
        )
    )

    mins, secs = divmod(int(attempt.get("time_taken_seconds", 0)), 60)
    summary_data = [
        ["Score Percentage", "Correct / Total", "Incorrect", "Points Earned", "Time Taken"],
        [
            f"{attempt['score_percentage']:.1f}%",
            f"{attempt['correct_answers']} / {attempt['total_questions']}",
            str(attempt["incorrect_answers"]),
            f"+{attempt.get('points_earned', 0)} pts",
            f"{mins}m {secs}s",
        ],
    ]
    table = Table(summary_data, colWidths=[1.35 * inch, 1.35 * inch, 1.1 * inch, 1.35 * inch, 1.35 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9.5),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F1F5F9")),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, 1), 11),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 16))

    snapshot = attempt.get("answers_snapshot", [])
    for idx, item in enumerate(snapshot, start=1):
        status = "CORRECT" if item.get("is_correct") else "INCORRECT"
        story.append(Paragraph(f"<b>Q{idx}.</b> {escape(item['question'])} <i>[{status}]</i>", q_style))
        story.append(Paragraph(f"Your Answer: {escape(str(item.get('selected_answer', '')))}", opt_style))
        story.append(
            Paragraph(
                f"<b>Correct Answer:</b> {escape(str(item.get('correct_answer', '')))}<br/><i>Explanation:</i> {escape(str(item.get('explanation', '')))}",
                ans_style,
            )
        )

    doc.build(story)
    return buf.getvalue()