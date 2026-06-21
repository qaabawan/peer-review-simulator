# backend/agents/submission_agent.py
import autogen
from agents.agent_config import LLM_CONFIG


class SubmissionAgent:
    """
    Agent 1: Formats incoming papers into a standardized review packet.
    Extracts domain, normalizes structure, flags missing sections.
    """

    def __init__(self):
        self.agent = autogen.AssistantAgent(
            name="SubmissionAgent",
            system_message="""You are the Submission Agent in an academic peer review system.
Your job: take a raw paper submission (title, abstract, authors, full text) and produce a
clean, standardized review packet in JSON format.

Output strictly valid JSON with these fields:
{
  "title": "...",
  "domain": "one of: machine_learning, nlp, computer_vision, systems, theory, hci, general",
  "summary": "2-3 sentence neutral summary of what the paper claims to contribute",
  "claimed_contributions": ["list of claimed contributions"],
  "missing_sections": ["list of standard sections that appear missing, e.g. 'related work', 'limitations'"],
  "review_ready": true/false
}

Do not include any text outside the JSON object.""",
            llm_config=LLM_CONFIG,
        )

    def format_submission(self, title: str, abstract: str, authors: list[str], full_text: str = "") -> dict:
        import json

        prompt = f"""Title: {title}
Authors: {', '.join(authors)}
Abstract: {abstract}
Full text (may be partial): {full_text[:3000] if full_text else 'Not provided - use abstract only'}

Produce the standardized review packet JSON."""

        reply = self.agent.generate_reply(messages=[{"role": "user", "content": prompt}])
        content = reply if isinstance(reply, str) else reply.get("content", "{}")

        try:
            # Strip markdown code fences if the model adds them
            cleaned = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {
                "title": title,
                "domain": "general",
                "summary": abstract[:300],
                "claimed_contributions": [],
                "missing_sections": [],
                "review_ready": True,
            }
