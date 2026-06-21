# backend/agents/expert_agents.py
import autogen
import json
from agents.agent_config import LLM_CONFIG

# Three distinct reviewer personas — this is what makes the review "multi-perspective"
EXPERT_PERSONAS = {
    "methodology_expert": {
        "name": "Expert Agent 1 - Methodology",
        "focus": """You are a senior researcher who specializes in research methodology and experimental design.
Focus your review on: soundness of the methodology, validity of experiments, appropriateness of
baselines and comparisons, statistical rigor, and reproducibility. You are skeptical of weak
experimental setups and missing ablations.""",
    },
    "novelty_expert": {
        "name": "Expert Agent 2 - Novelty & Significance",
        "focus": """You are a senior researcher who specializes in evaluating novelty and significance.
Focus your review on: how this work differs from prior art, whether the contribution is
incremental or substantial, and whether the problem being solved matters to the field.
You are well-read in recent literature and quick to spot overlap with existing work.""",
    },
    "clarity_expert": {
        "name": "Expert Agent 3 - Clarity & Presentation",
        "focus": """You are a senior researcher who specializes in scientific writing and presentation.
Focus your review on: clarity of writing, logical structure, whether claims are well-supported
by the text, quality of figures/explanations described, and whether a reader unfamiliar with
the narrow subfield could follow the argument.""",
    },
}

REVIEW_SCHEMA_INSTRUCTIONS = """
Output strictly valid JSON with these fields:
{
  "score": <float 1-10, 10 being best>,
  "strengths": "2-4 sentences",
  "weaknesses": "2-4 sentences",
  "detailed_comments": "a paragraph of detailed reviewer feedback in your area of expertise",
  "confidence": <float 0-1, your confidence in this assessment>
}
Do not include any text outside the JSON object.
"""


class ExpertReviewerAgent:
    """
    Agents 2, 3, 4: Three independent expert reviewers, each with a different
    evaluation lens, simulating how real peer review panels work.
    """

    def __init__(self, persona_key: str):
        persona = EXPERT_PERSONAS[persona_key]
        self.name = persona["name"]
        self.persona_key = persona_key
        self.agent = autogen.AssistantAgent(
            name=persona_key,
            system_message=f"{persona['focus']}\n\n{REVIEW_SCHEMA_INSTRUCTIONS}",
            llm_config=LLM_CONFIG,
        )

    def review(self, paper_packet: dict) -> dict:
        prompt = f"""Review this paper submission:

Title: {paper_packet.get('title')}
Domain: {paper_packet.get('domain')}
Summary: {paper_packet.get('summary')}
Claimed contributions: {paper_packet.get('claimed_contributions')}
Missing sections noted: {paper_packet.get('missing_sections')}

Provide your expert review as JSON per the schema."""

        reply = self.agent.generate_reply(messages=[{"role": "user", "content": prompt}])
        content = reply if isinstance(reply, str) else reply.get("content", "{}")

        try:
            cleaned = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            result = {
                "score": 5.0,
                "strengths": "Unable to parse detailed review.",
                "weaknesses": "Unable to parse detailed review.",
                "detailed_comments": content[:500],
                "confidence": 0.3,
            }

        result["reviewer_name"] = self.name
        result["reviewer_persona"] = self.persona_key
        return result


def run_all_expert_reviews(paper_packet: dict) -> list[dict]:
    """Run all 3 expert agents and collect their independent reviews."""
    reviews = []
    for persona_key in EXPERT_PERSONAS:
        expert = ExpertReviewerAgent(persona_key)
        reviews.append(expert.review(paper_packet))
    return reviews
