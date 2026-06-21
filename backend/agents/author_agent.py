# backend/agents/author_agent.py
import autogen
from agents.agent_config import LLM_CONFIG


class AuthorAgent:
    """
    Agent 7 (Author Agent): Drafts a professional response/decision letter
    to the paper's authors, summarizing the review outcome constructively.
    """

    def __init__(self):
        self.agent = autogen.AssistantAgent(
            name="AuthorAgent",
            system_message="""You are the Author Agent in an academic peer review system.
Your job: write a professional, constructive decision letter to the paper's authors,
in the voice of a journal/conference program committee.

The letter should:
- State the decision clearly at the top
- Thank authors for their submission
- Summarize reviewer feedback constructively (even if rejecting)
- List specific actionable points if revision is requested
- Maintain an encouraging, professional academic tone throughout
- Be 250-400 words

Output plain text only (the letter itself), no JSON, no markdown headers.""",
            llm_config=LLM_CONFIG,
        )

    def generate_letter(self, paper_title: str, decision: dict, aggregated_review: dict) -> str:
        prompt = f"""Paper title: {paper_title}
Decision: {decision.get('recommendation')}
Decision rationale: {decision.get('rationale')}
Conditions to address: {decision.get('key_conditions')}

Review consensus strengths: {aggregated_review.get('consensus_strengths')}
Review consensus weaknesses: {aggregated_review.get('consensus_weaknesses')}

Write the decision letter to the authors."""

        reply = self.agent.generate_reply(messages=[{"role": "user", "content": prompt}])
        content = reply if isinstance(reply, str) else reply.get("content", "")
        return content.strip()
