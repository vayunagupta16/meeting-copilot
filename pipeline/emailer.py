from pathlib import Path
from datetime import date
import ollama

EMAIL_PROMPT = Path("prompts/email.txt").read_text()
MODEL = "llama3.2"


def draft_email(
    meeting_data: dict,
    attendees: str = "",
    meeting_title: str = "Team Meeting",
    meeting_date: str = None
) -> str:
    """
    Draft a follow-up email using local Ollama. Free, no API needed.
    """
    if meeting_date is None:
        meeting_date = date.today().strftime("%B %d, %Y")

    # Format action items into readable text for the prompt
    action_items_text = ""
    for item in meeting_data.get("action_items", []):
        due = item.get("due_date") or "no deadline"
        owner = item.get("owner", "TBD")
        action_items_text += f"- {item['task']} (Owner: {owner}, Due: {due})\n"

    decisions_text = "\n".join(
        f"- {d}" for d in meeting_data.get("decisions", [])
    )

    blockers_text = "\n".join(
        f"- {b}" for b in meeting_data.get("blockers", [])
    )

    meeting_data_str = f"""
Summary: {meeting_data.get('summary', '')}

Decisions made:
{decisions_text if decisions_text else 'No formal decisions recorded'}

Action items:
{action_items_text if action_items_text else 'No action items recorded'}

Blockers raised:
{blockers_text if blockers_text else 'None'}
"""

    prompt = (
        EMAIL_PROMPT
        .replace("{meeting_title}", meeting_title)
        .replace("{attendees}", attendees or "Team")
        .replace("{date}", meeting_date)
        .replace("{meeting_data}", meeting_data_str)
    )

    print(f"Drafting email with local {MODEL}...")

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"].strip()


def generate_subject_line(meeting_title: str, meeting_data: dict) -> str:
    """Generate an email subject line from meeting title and topics."""
    topics = ", ".join(meeting_data.get("key_topics", [])[:2])
    if topics:
        return f"{meeting_title} — notes & next steps ({topics})"
    return f"{meeting_title} — notes & next steps"