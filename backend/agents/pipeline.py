# backend/agents/pipeline.py
import asyncio
from sqlalchemy.orm import Session
from models.models import Paper, Review, Decision
from agents.submission_agent import SubmissionAgent
from agents.expert_agents import run_all_expert_reviews
from agents.aggregator_agent import AggregatorAgent
from agents.decision_agent import DecisionAgent
from agents.author_agent import AuthorAgent
from services.twilio_service import TwilioService
from services.calendar_service import CalendarService
from services.fhir_service import FHIRValidationService


def run_review_pipeline(paper: Paper, db: Session) -> dict:
    """
    Runs the full agent pipeline on a paper:
    Submission -> [optional FHIR validation if clinical domain] -> 3x Expert ->
    Aggregator -> Decision -> Author -> [Calendar deadline event] -> [Twilio SMS notification]
    Saves results to DB at each stage so progress is never lost.
    """

    # Stage 0: Create a review-cycle deadline event on the calendar as soon as
    # the paper enters the system (this happens regardless of domain).
    calendar_service = CalendarService()
    cal_result = calendar_service.create_review_deadline_event(paper.title, paper.id)
    if cal_result.get("created"):
        paper.calendar_event_link = cal_result.get("event_link")
    db.commit()

    # Stage 1: Submission Agent formats the paper
    paper.status = "under_review"
    db.commit()

    submission_agent = SubmissionAgent()
    packet = submission_agent.format_submission(
        title=paper.title,
        abstract=paper.abstract,
        authors=paper.authors or [],
        full_text=paper.full_text or "",
    )

    # Stage 1b: If this is a clinical/medical paper and authors attached a
    # structured data excerpt, run it through Epic FHIR shape validation.
    if packet.get("domain") in ("clinical", "medical") and paper.fhir_resource:
        fhir_service = FHIRValidationService()
        fhir_result = fhir_service.validate_fhir_resource_shape(paper.fhir_resource)
        paper.fhir_validation_result = fhir_result
        asyncio.run(fhir_service.close())
        db.commit()

    # Stage 2: 3 Expert Agents review independently
    expert_reviews = run_all_expert_reviews(packet)

    for r in expert_reviews:
        review_row = Review(
            paper_id=paper.id,
            reviewer_name=r["reviewer_name"],
            reviewer_persona=r["reviewer_persona"],
            score=r["score"],
            strengths=r["strengths"],
            weaknesses=r["weaknesses"],
            detailed_comments=r["detailed_comments"],
            confidence=r.get("confidence", 0.7),
        )
        db.add(review_row)
    db.commit()

    # Stage 3: Aggregator Agent consolidates
    aggregator = AggregatorAgent()
    aggregated = aggregator.aggregate(expert_reviews)

    # Stage 4: Decision Agent recommends
    decision_agent = DecisionAgent()
    decision_result = decision_agent.decide(aggregated)

    # Stage 5: Author Agent writes response letter
    author_agent = AuthorAgent()
    letter = author_agent.generate_letter(paper.title, decision_result, aggregated)

    decision_row = Decision(
        paper_id=paper.id,
        recommendation=decision_result["recommendation"],
        aggregated_score=aggregated["aggregated_score"],
        consolidated_summary=aggregated["consolidated_summary"],
        response_letter=letter,
    )
    db.add(decision_row)

    paper.status = "decided"
    db.commit()
    db.refresh(paper)

    # Stage 6: Notify the author via SMS that their decision is ready.
    if paper.author_phone:
        twilio_service = TwilioService()
        sms_result = twilio_service.send_decision_notification(
            to_number=paper.author_phone,
            paper_title=paper.title,
            recommendation=decision_result["recommendation"],
        )
        paper.sms_notification_status = sms_result
        db.commit()

    return {
        "paper_id": paper.id,
        "packet": packet,
        "expert_reviews": expert_reviews,
        "aggregated": aggregated,
        "decision": decision_result,
        "letter": letter,
        "calendar_event": cal_result,
        "fhir_validation": paper.fhir_validation_result,
        "sms_notification": paper.sms_notification_status,
    }
