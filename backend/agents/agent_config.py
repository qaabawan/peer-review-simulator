# backend/agents/agent_config.py
import os
from dotenv import load_dotenv

load_dotenv()

LLM_CONFIG = {
    "config_list": [
        {
            "model": "gemini-2.5-flash",
            "api_key": os.getenv("GEMINI_API_KEY"),
            "base_url": os.getenv("GEMINI_BASE_URL"),
        }
    ],
    "temperature": 0.4,
    "timeout": 120,
}

# Lower temperature for the Decision agent — we want consistency, not creativity
DECISION_LLM_CONFIG = {
    "config_list": LLM_CONFIG["config_list"],
    "temperature": 0.1,
    "timeout": 120,
}