# backend/services/arxiv_service.py
import arxiv
from dataclasses import dataclass


@dataclass
class ArxivPaper:
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    pdf_url: str
    categories: list[str]
    published: str


class ArxivService:
    def __init__(self):
        self.client = arxiv.Client()

    def search(self, query: str, max_results: int = 10) -> list[ArxivPaper]:
        """Search arXiv by keyword."""
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )
        results = []
        for r in self.client.results(search):
            results.append(self._parse(r))
        return results

    def get_by_id(self, arxiv_id: str) -> ArxivPaper:
        """Fetch a single paper by arXiv ID, e.g. '2301.00001'."""
        search = arxiv.Search(id_list=[arxiv_id])
        result = next(self.client.results(search))
        return self._parse(result)

    def _parse(self, result) -> ArxivPaper:
        return ArxivPaper(
            arxiv_id=result.get_short_id(),
            title=result.title,
            authors=[a.name for a in result.authors],
            abstract=result.summary,
            pdf_url=result.pdf_url,
            categories=result.categories,
            published=str(result.published),
        )
