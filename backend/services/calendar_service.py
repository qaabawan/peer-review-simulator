# backend/services/calendar_service.py
import os
import json
import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build


class CalendarService:
    """
    Creates a Google Calendar event marking the review-cycle deadline when a
    paper is submitted (e.g. "review due in 14 days"). Uses a service account
    so it can run unattended on the server (no per-user OAuth flow needed).
    If credentials aren't configured, calls are silently skipped.
    """

    SCOPES = ["https://www.googleapis.com/auth/calendar"]

    def __init__(self):
        self.calendar_id = os.getenv("GOOGLE_CALENDAR_ID", "primary")
        creds_json = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
        self.enabled = bool(creds_json)
        self.service = None

        if self.enabled:
            try:
                creds_info = json.loads(creds_json)
                credentials = service_account.Credentials.from_service_account_info(
                    creds_info, scopes=self.SCOPES
                )
                self.service = build("calendar", "v3", credentials=credentials)
            except Exception:
                self.enabled = False

    def create_review_deadline_event(self, paper_title: str, paper_id: int, days_until_due: int = 14) -> dict:
        if not self.enabled or not self.service:
            return {"created": False, "reason": "Google Calendar not configured (missing service account)"}

        start = datetime.datetime.utcnow() + datetime.timedelta(days=days_until_due)
        end = start + datetime.timedelta(hours=1)

        event = {
            "summary": f"Review deadline: {paper_title[:80]}",
            "description": f"Peer review cycle deadline for submission #{paper_id}.",
            "start": {"dateTime": start.isoformat() + "Z", "timeZone": "UTC"},
            "end": {"dateTime": end.isoformat() + "Z", "timeZone": "UTC"},
            "reminders": {"useDefault": True},
        }

        try:
            created_event = self.service.events().insert(
                calendarId=self.calendar_id, body=event
            ).execute()
            return {"created": True, "event_link": created_event.get("htmlLink")}
        except Exception as e:
            return {"created": False, "reason": str(e)}
