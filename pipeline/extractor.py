import json
import re
from pathlib import Path
import ollama

EXTRACT_PROMPT = Path("prompts/extract.txt").read_text()
MODEL = "llama3.2"


def extract_meeting_data(transcript: str) -> dict:
    """
    Extract structured meeting data using local Ollama LLM.
    Completely free, runs on your machine.
    """
    if not transcript or not transcript.strip():
        raise ValueError("Transcript is empty. Nothing to extract.")

    prompt = EXTRACT_PROMPT.replace("{transcript}", transcript)

    print(f"Sending transcript to local {MODEL}...")

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response["message"]["content"].strip()

    # Strip markdown fences if model added them (e.g. ```json ... ```)
    if "```" in raw:
        match = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
        if match:
            raw = match.group(1).strip()

    # Find the first { and last } in case model added text before/after JSON
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start != -1 and end > start:
        raw = raw[start:end]

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Raw model response:\n{raw}")
        raise ValueError(
            f"Model returned invalid JSON. Error: {e}\n"
            f"Try running the test again — local models are occasionally inconsistent."
        )

    # Ensure all required keys exist with safe defaults
    defaults = {
        "summary": "Not available",
        "decisions": [],
        "action_items": [],
        "key_topics": [],
        "blockers": [],
        "meeting_sentiment": "neutral",
        "follow_up_meeting": None
    }
    for key, default in defaults.items():
        if key not in data:
            data[key] = default

    print(
        f"Extracted: {len(data['decisions'])} decisions, "
        f"{len(data['action_items'])} action items"
    )
    return data


def pretty_print_extraction(data: dict) -> None:
    """Print extraction results cleanly in the terminal for testing."""
    print("\n" + "="*50)
    print("MEETING SUMMARY")
    print("="*50)
    print(data.get("summary", "No summary"))

    print("\nDECISIONS:")
    decisions = data.get("decisions", [])
    if decisions:
        for i, d in enumerate(decisions, 1):
            print(f"  {i}. {d}")
    else:
        print("  None recorded")

    print("\nACTION ITEMS:")
    items = data.get("action_items", [])
    if items:
        for item in items:
            due = item.get("due_date") or "No deadline"
            priority = item.get("priority", "medium").upper()
            print(f"  [{priority}] {item['task']}")
            print(f"         Owner: {item.get('owner', 'Unknown')} | Due: {due}")
    else:
        print("  None recorded")

    print("\nKEY TOPICS:", ", ".join(data.get("key_topics", [])) or "None")
    print("SENTIMENT:", data.get("meeting_sentiment", "unknown"))

    blockers = data.get("blockers", [])
    if blockers:
        print("\nBLOCKERS:")
        for b in blockers:
            print(f"  ⚠  {b}")

    if data.get("follow_up_meeting"):
        print("\nFOLLOW-UP MEETING:", data["follow_up_meeting"])

    print("="*50 + "\n")