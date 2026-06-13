from app.schemas import DailyReportRequest, DailyReportResponse


def generate_daily_report(payload: DailyReportRequest) -> DailyReportResponse:
    total_messages = len(payload.rows)
    escalated_count = sum(1 for row in payload.rows if row.should_escalate)
    resolved_count = total_messages - escalated_count

    markdown_report = f"""# Daily Support Report

Total messages: {total_messages}
Resolved by AI: {resolved_count}
Escalated: {escalated_count}

This is a placeholder report. Detailed analytics will be added later.
"""

    return DailyReportResponse(
        markdown_report=markdown_report,
        total_messages=total_messages,
        escalated_count=escalated_count,
    )