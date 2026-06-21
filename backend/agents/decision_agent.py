# backend/agents/decision_agent.py
import autogen
import json
from agents.agent_config import DECISION_LLM_CONFIG


class DecisionAgent:
    """
    Agent 6 (Decision): Makes the final accept/reject/revision recommendation
    based on the aggregated review. Uses low temperature for consistency.
    """

    DECISION_THRESHOLDS = """
Use these general thresholds as guidance (not strict rules - use judgment):
- aggregated_score >= 8.0: likely accept
- aggregated_score >= 6.5 and < 8.0: minor_revision
- aggregated_score >= 5.0 and < 6.5: major_revision
- aggregated_score < 5.0: likely reject
Also weigh: presence of major disagreements (push toward revision rather than reject),
and consensus weaknesses (e.g. weak baselines should lower confidence even with decent score).
"""

    def __init__(self):
        self.agent = autogen.AssistantAgent(
            name="DecisionAgent",
            system_message=f"""You are the Decision Agent in an academic peer review system, acting
as the Area Chair. You receive the aggregated review summary and must make a final recommendation.

{self.DECISION_THRESHOLDS}

Output strictly valid JSON with these fields:
{{
  "recommendation": "one of: accept, minor_revision, major_revision, reject",
  "rationale": "2-3 sentences explaining the decision, referencing the review consensus",
  "key_conditions": ["list of specific conditions the authors must address, empty list if accept"]
}}
Do not include any text outside the JSON object.""",
            llm_config=DECISION_LLM_CONFIG,
        )

    def decide(self, aggregated_review: dict) -> dict:
        prompt = f"""Aggregated review summary:

Score: {aggregated_review.get('aggregated_score')}/10
Consensus strengths: {aggregated_review.get('consensus_strengths')}
Consensus weaknesses: {aggregated_review.get('consensus_weaknesses')}
Disagreements: {aggregated_review.get('disagreements')}
Summary: {aggregated_review.get('consolidated_summary')}

Provide your final decision as JSON per the schema."""

        reply = self.agent.generate_reply(messages=[{"role": "user", "content": prompt}])
        content = reply if isinstance(reply, str) else reply.get("content", "{}")

        try:
            cleaned = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError:
            score = aggregated_review.get("aggregated_score", 5.0)
            rec = "accept" if score >= 8 else "minor_revision" if score >= 6.5 else "major_revision" if score >= 5 else "reject"
            return {
                "recommendation": rec,
                "rationale": content[:300],
                "key_conditions": [],
            }
