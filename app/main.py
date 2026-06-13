from fastapi import FastAPI

from app.rag_engine import generate_support_answer
from app.report_generator import generate_daily_report
from app.schemas import (
    DailyReportRequest,
    DailyReportResponse,
    SupportAnswerRequest,
    SupportAnswerResponse,
)

app = FastAPI(
    title="SupportOps AI Agent",
    description="AI-powered Telegram support automation API",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/support/answer", response_model=SupportAnswerResponse)
def support_answer(payload: SupportAnswerRequest) -> SupportAnswerResponse:
    return generate_support_answer(
        user_id=payload.user_id,
        message=payload.message,
    )


@app.post("/reports/daily", response_model=DailyReportResponse)
def daily_report(payload: DailyReportRequest) -> DailyReportResponse:
    return generate_daily_report(payload)