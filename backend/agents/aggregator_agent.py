# backend/agents/aggregator_agent.py
import autogen
import json
from agents.agent_config import LLM_CONFIG


class AggregatorAgent:
    """
    Agent 5: Consolidates 3 independent expert reviews into a single coherent
    summary, resolving disagreements and surfacing consensus points.
    """

    def __init__(self):
        self.agent = autogen.AssistantAgent(
            name="AggregatorAgent",
            system_message="""You are the Aggregator Agent in an academic peer review system.
You receive 3 independent expert reviews of the same paper (methodology, novelty, clarity
perspectives) and must consolidate them into one coherent summary.

Output strictly valid JSON with these fields:
{
  "aggregated_score": <float 1-10, weighted average accounting for reviewer confidence>,
  "consensus_strengths": "synthesized strengths all/most reviewers agree on",
  "consensus_weaknesses": "synthesized weaknesses all/most reviewers agree on",
  "disagreements": "note any significant disagreement between reviewers, or 'None' if reviewers agree",
  "consolidated_summary": "a balanced paragraph summarizing the overall review consensus"
}
Do not include any text outside the JSON object.""",
            llm_config=LLM_CONFIG,
        )

    def aggregate(self, reviews: list[dict]) -> dict:
        reviews_text = "\n\n".join([
            f"--- {r['reviewer_name']} ---\n"
            f"Score: {r['score']}/10 (confidence: {r.get('confidence', 0.7)})\n"
            f"Strengths: {r['strengths']}\n"
            f"Weaknesses: {r['weaknesses']}\n"
            f"Comments: {r['detailed_comments']}"
            for r in reviews
        ])

        prompt = f"Here are the 3 expert reviews:\n\n{reviews_text}\n\nConsolidate these into the JSON schema."

        reply = self.agent.generate_reply(messages=[{"role": "user", "content": prompt}])
        content = reply if isinstance(reply, str) else reply.get("content", "{}")

        try:
            cleaned = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError:
            avg_score = sum(r["score"] for r in reviews) / len(reviews)
            return {
                "aggregated_score": round(avg_score, 1),
                "consensus_strengths": "See individual reviews.",
                "consensus_weaknesses": "See individual reviews.",
                "disagreements": "Could not parse aggregation.",
                "consolidated_summary": content[:500],
            }
