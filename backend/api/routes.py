# backend/api/routes.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session, joinedload
from database import get_db
from models.models import Paper
from api.schemas import PaperSubmitRequest, ArxivImportRequest, PaperOut
from agents.pipeline import run_review_pipeline
from services.arxiv_service import ArxivService

router = APIRouter()
arxiv_service = ArxivService()


@router.post("/papers/submit", response_model=PaperOut)
def submit_paper(payload: PaperSubmitRequest, db: Session = Depends(get_db)):
    """Submit a new paper and immediately run it through the full agent pipeline."""
    paper = Paper(
        title=payload.title,
        abstract=payload.abstract,
        authors=payload.authors,
        full_text=payload.full_text,
        domain=payload.domain,
        author_phone=payload.author_phone,
        fhir_resource=payload.fhir_resource,
        status="submitted",
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)

    # Run synchronously so the response includes full results.
    # For production with many concurrent submissions, move this to a background task/queue.
    run_review_pipeline(paper, db)

    db.refresh(paper)
    return paper


@router.post("/papers/import-arxiv", response_model=PaperOut)
def import_from_arxiv(payload: ArxivImportRequest, db: Session = Depends(get_db)):
    """Import a paper directly from arXiv by ID and run the review pipeline."""
    try:
        arxiv_paper = arxiv_service.get_by_id(payload.arxiv_id)
    except StopIteration:
        raise HTTPException(status_code=404, detail="arXiv paper not found")

    paper = Paper(
        arxiv_id=arxiv_paper.arxiv_id,
        title=arxiv_paper.title,
        abstract=arxiv_paper.abstract,
        authors=arxiv_paper.authors,
        domain="general",
        status="submitted",
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)

    run_review_pipeline(paper, db)

    db.refresh(paper)
    return paper


@router.get("/papers", response_model=list[PaperOut])
def list_papers(db: Session = Depends(get_db)):
    papers = db.query(Paper).options(
        joinedload(Paper.reviews), joinedload(Paper.decision)
    ).order_by(Paper.created_at.desc()).all()
    return papers


@router.get("/papers/{paper_id}", response_model=PaperOut)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(Paper).options(
        joinedload(Paper.reviews), joinedload(Paper.decision)
    ).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@router.get("/arxiv/search")
def search_arxiv(query: str, max_results: int = 5):
    results = arxiv_service.search(query, max_results)
    return [r.__dict__ for r in results]
