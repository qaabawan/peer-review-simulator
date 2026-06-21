# backend/models/models.py
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    arxiv_id = Column(String, nullable=True)
    title = Column(String, nullable=False)
    authors = Column(JSON, default=list)
    abstract = Column(Text)
    full_text = Column(Text, nullable=True)
    domain = Column(String, default="general")
    status = Column(String, default="submitted")  # submitted, under_review, reviewed, decided
    author_phone = Column(String, nullable=True)  # for Twilio SMS notification
    fhir_resource = Column(JSON, nullable=True)  # optional clinical data excerpt for FHIR validation
    fhir_validation_result = Column(JSON, nullable=True)
    calendar_event_link = Column(String, nullable=True)
    sms_notification_status = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    reviews = relationship("Review", back_populates="paper", cascade="all, delete-orphan")
    decision = relationship("Decision", back_populates="paper", uselist=False, cascade="all, delete-orphan")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"))
    reviewer_name = Column(String)  # e.g. "Expert Agent 1 - Methodology"
    reviewer_persona = Column(String)  # e.g. "methodology_expert"
    score = Column(Float)  # 1-10
    strengths = Column(Text)
    weaknesses = Column(Text)
    detailed_comments = Column(Text)
    confidence = Column(Float, default=0.7)
    created_at = Column(DateTime, default=datetime.utcnow)

    paper = relationship("Paper", back_populates="reviews")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), unique=True)
    recommendation = Column(String)  # accept, reject, minor_revision, major_revision
    aggregated_score = Column(Float)
    consolidated_summary = Column(Text)
    response_letter = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    paper = relationship("Paper", back_populates="decision")
