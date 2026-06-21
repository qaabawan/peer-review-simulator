# backend/services/twilio_service.py
import os
from twilio.rest import Client


class TwilioService:
    """
    Sends SMS notifications to authors when their paper's review decision is ready.
    If Twilio credentials are not configured, calls are silently skipped (no crash) -
    this keeps the system demoable even without a funded Twilio account.
    """

    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.from_number = os.getenv("TWILIO_FROM_NUMBER")
        self.enabled = bool(self.account_sid and self.auth_token and self.from_number)
        self.client = Client(self.account_sid, self.auth_token) if self.enabled else None

    def send_decision_notification(self, to_number: str, paper_title: str, recommendation: str) -> dict:
        if not self.enabled:
            return {"sent": False, "reason": "Twilio not configured (missing env vars)"}

        body = (
            f"Peer Review Update: Your paper \"{paper_title[:60]}\" "
            f"has a decision: {recommendation.replace('_', ' ').upper()}. "
            f"Check the dashboard for full reviewer feedback."
        )
        try:
            message = self.client.messages.create(
                body=body,
                from_=self.from_number,
                to=to_number,
            )
            return {"sent": True, "sid": message.sid}
        except Exception as e:
            return {"sent": False, "reason": str(e)}
