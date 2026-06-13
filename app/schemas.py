from pydantic import BaseModel, Field


class SupportAnswerRequest(BaseModel):
    user_id: str = Field(..., description="Telegram user ID or internal user ID")
    message: str = Field(..., description="User support message")


class SupportAnswerResponse(BaseModel):
    answer: str
    confidence: float
    category: str
    urgency: str
    should_escalate: bool
    sources: list[str] = Field(default_factory=list)
    retrieved_context: list[str] = Field(default_factory=list)
    support_status: str


class ConversationLogRow(BaseModel):
    created_at: str
    message: str
    answer: str | None = None
    category: str
    urgency: str
    confidence: float
    should_escalate: bool
    sources: str | list[str] | None = None


class DailyReportRequest(BaseModel):
    rows: list[ConversationLogRow]


class DailyReportResponse(BaseModel):
    markdown_report: str
    total_messages: int
    escalated_count: int
