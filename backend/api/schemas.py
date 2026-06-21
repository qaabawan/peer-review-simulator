# backend/api/schemas.py
from pydantic import BaseModel
from typing import Optional


class PaperSubmitRequest(BaseModel):
    title: str
    abstract: str
    authors: list[str] = []
    full_text: Optional[str] = ""
    domain: Optional[str] = "general"
    author_phone: Optional[str] = None  # for Twilio SMS notification, e.g. "+923001234567"
    fhir_resource: Optional[dict] = None  # optional clinical data excerpt for FHIR validation


class ArxivImportRequest(BaseModel):
    arxiv_id: str


class ReviewOut(BaseModel):
    reviewer_name: str
    reviewer_persona: str
    score: float
    strengths: str
    weaknesses: str
    detailed_comments: str
    confidence: float

    class Config:
        from_attributes = True


class DecisionOut(BaseModel):
    recommendation: str
    aggregated_score: float
    consolidated_summary: str
    response_letter: Optional[str]

    class Config:
        from_attributes = True


class PaperOut(BaseModel):
    id: int
    title: str
    authors: list
    abstract: str
    domain: str
    status: str
    calendar_event_link: Optional[str] = None
    fhir_validation_result: Optional[dict] = None
    sms_notification_status: Optional[dict] = None
    reviews: list[ReviewOut] = []
    decision: Optional[DecisionOut] = None

    class Config:
        from_attributes = True
