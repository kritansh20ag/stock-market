"""PDF report generator for Trading Companion.

Generates a professional stock analysis report with:
- Stock overview and final decision
- 4 analyst reports (Technical, Fundamental, News, Sentiment)
- Debate transcript (Bull vs Bear vs Historian)
- Trade parameters (Entry, SL, Target, R:R)
"""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)


# Colors matching the frontend theme
TC_BG = colors.HexColor("#0d1117")
TC_CARD = colors.HexColor("#161b22")
TC_BORDER = colors.HexColor("#30363d")
TC_TEXT = colors.HexColor("#e6edf3")
TC_MUTED = colors.HexColor("#8b949e")
TC_BULL = colors.HexColor("#3fb950")
TC_BEAR = colors.HexColor("#f85149")
TC_HISTORIAN = colors.HexColor("#d29922")
TC_ACCENT = colors.HexColor("#58a6ff")
TC_WHITE = colors.white
TC_BLACK = colors.HexColor("#06080f")


def _create_styles():
    """Create custom paragraph styles for the PDF."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "TCTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=TC_TEXT,
        spaceAfter=4 * mm,
        fontName="Helvetica-Bold",
    ))

    styles.add(ParagraphStyle(
        "TCHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=TC_ACCENT,
        spaceBefore=8 * mm,
        spaceAfter=4 * mm,
        fontName="Helvetica-Bold",
    ))

    styles.add(ParagraphStyle(
        "TCSubheading",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=TC_TEXT,
        spaceBefore=4 * mm,
        spaceAfter=2 * mm,
        fontName="Helvetica-Bold",
    ))

    styles.add(ParagraphStyle(
        "TCBody",
        parent=styles["Normal"],
        fontSize=9,
        textColor=TC_MUTED,
        leading=14,
        fontName="Helvetica",
    ))

    styles.add(ParagraphStyle(
        "TCBull",
        parent=styles["Normal"],
        fontSize=9,
        textColor=TC_BULL,
        leading=14,
        fontName="Helvetica",
    ))

    styles.add(ParagraphStyle(
        "TCBear",
        parent=styles["Normal"],
        fontSize=9,
        textColor=TC_BEAR,
        leading=14,
        fontName="Helvetica",
    ))

    styles.add(ParagraphStyle(
        "TCHistorian",
        parent=styles["Normal"],
        fontSize=9,
        textColor=TC_HISTORIAN,
        leading=14,
        fontName="Helvetica",
    ))

    styles.add(ParagraphStyle(
        "TCSmall",
        parent=styles["Normal"],
        fontSize=7,
        textColor=colors.HexColor("#484f58"),
        fontName="Helvetica",
    ))

    return styles


def generate_analysis_pdf(task_data: dict) -> bytes:
    """Generate a PDF report from analysis results.

    Returns raw PDF bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    styles = _create_styles()
    story = []

    symbol = task_data.get("symbol", "UNKNOWN")
    clean_symbol = symbol.replace(".NS", "").replace(".BO", "")
    trade_date = task_data.get("trade_date", datetime.now().strftime("%Y-%m-%d"))
    decision = task_data.get("decision", {})

    # ── Header ─────────────────────────────────────────────────────

    story.append(Paragraph("TRADING COMPANION", styles["TCSmall"]))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(f"{clean_symbol} — Stock Analysis Report", styles["TCTitle"]))
    story.append(Paragraph(
        f"AI Multi-Agent Analysis | {trade_date} | Powered by Trading Companion",
        styles["TCSmall"],
    ))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=TC_BORDER))

    # ── Decision Summary ───────────────────────────────────────────

    story.append(Paragraph("VERDICT", styles["TCHeading"]))

    action = decision.get("action", "N/A")
    action_color = TC_BULL if action == "BUY" else TC_BEAR if action == "SELL" else TC_HISTORIAN

    verdict_data = [
        ["Action", "Entry", "Stop Loss", "Target 1", "Target 2", "R:R", "Confidence"],
        [
            action,
            f"₹{decision.get('entry', 'N/A'):,}" if isinstance(decision.get("entry"), (int, float)) else "N/A",
            f"₹{decision.get('stop_loss', 'N/A'):,}" if isinstance(decision.get("stop_loss"), (int, float)) else "N/A",
            f"₹{decision.get('target_1', 'N/A'):,}" if isinstance(decision.get("target_1"), (int, float)) else "N/A",
            f"₹{decision.get('target_2', 'N/A'):,}" if isinstance(decision.get("target_2"), (int, float)) else "N/A",
            str(decision.get("risk_reward", "N/A")),
            f"{decision.get('confidence', 'N/A')}/10",
        ],
    ]

    verdict_table = Table(verdict_data, colWidths=[22 * mm] * 7)
    verdict_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TC_CARD),
        ("TEXTCOLOR", (0, 0), (-1, 0), TC_MUTED),
        ("TEXTCOLOR", (0, 1), (0, 1), action_color),
        ("TEXTCOLOR", (1, 1), (-1, 1), TC_TEXT),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.5, TC_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
    ]))
    story.append(verdict_table)

    # ── Analyst Reports ────────────────────────────────────────────

    reports = task_data.get("analyst_reports", {})

    for report_type, label, style_name in [
        ("market", "Technical Analysis", "TCBody"),
        ("fundamentals", "Fundamental Analysis", "TCBody"),
        ("news", "News Analysis", "TCBody"),
        ("sentiment", "Sentiment Analysis", "TCBody"),
    ]:
        content = reports.get(report_type, "")
        if content:
            story.append(Paragraph(label.upper(), styles["TCHeading"]))
            # Truncate very long reports for PDF readability
            truncated = content[:2000] + ("..." if len(content) > 2000 else "")
            # Escape XML characters
            safe_content = (
                truncated.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            story.append(Paragraph(safe_content, styles[style_name]))

    # ── Debate Transcript ──────────────────────────────────────────

    debate = task_data.get("debate", {})
    full_history = debate.get("full_history", "")

    if full_history:
        story.append(Paragraph("INVESTMENT DEBATE", styles["TCHeading"]))

        for line in full_history.split("\n"):
            line = line.strip()
            if not line:
                continue

            safe_line = (
                line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            )

            if line.startswith("Bull"):
                story.append(Paragraph(f"🟢 {safe_line}", styles["TCBull"]))
            elif line.startswith("Bear"):
                story.append(Paragraph(f"🔴 {safe_line}", styles["TCBear"]))
            elif line.startswith("Market Historian"):
                story.append(Paragraph(f"🟡 {safe_line}", styles["TCHistorian"]))
            else:
                story.append(Paragraph(safe_line, styles["TCBody"]))

            story.append(Spacer(1, 2 * mm))

    # ── Judge Decision ─────────────────────────────────────────────

    judge_decision = debate.get("judge_decision", "")
    if judge_decision:
        story.append(Paragraph("RESEARCH MANAGER VERDICT", styles["TCHeading"]))
        safe_judge = (
            judge_decision[:3000]
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        story.append(Paragraph(safe_judge, styles["TCBody"]))

    # ── Footer ─────────────────────────────────────────────────────

    story.append(Spacer(1, 10 * mm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=TC_BORDER))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        f"Generated by Trading Companion on {datetime.now().strftime('%Y-%m-%d %H:%M')} | "
        f"This is not financial advice. AI analysis is for informational purposes only.",
        styles["TCSmall"],
    ))

    # Build PDF
    doc.build(story)
    return buffer.getvalue()
