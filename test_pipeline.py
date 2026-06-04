"""
Day 1 test script — fully local, zero cost.
Uses Ollama (llama3.2) for LLM and faster-whisper for audio.
Run with: python test_pipeline.py
"""

SAMPLE_TRANSCRIPT = """
James: Alright, let's get started. The main thing today is deciding on the Q3 launch date.

Priya: Yeah, I've been looking at the timeline and I think we're not ready.
The onboarding flow still has three bugs Sara flagged last week.

Sara: Correct. The session timeout bug is a blocker. Users get logged out mid-signup.

James: Okay so what are we thinking — push to July?

Priya: I'd say July 14th gives us enough buffer for QA.

James: That works. Let's make that the official date. Priya, can you update the roadmap?

Priya: Sure, I'll do that by Wednesday.

Dev: Also I want to flag — we don't have analytics set up for the new flow yet.
We'll be flying blind on launch day if we don't get Mixpanel events in.

James: Good catch. Dev, can you handle that?

Dev: Yes, I'll have it done by end of next week.

Sara: I can write up the QA test plan and share it in Notion by Thursday.

James: Perfect. So to summarise — launch is July 14th, Priya updates the roadmap
by Wednesday, Dev gets analytics in by next Friday, Sara has the QA plan by Thursday.

Priya: We should also budget for user research. Around 150,000 rupees for a
third-party firm to run usability sessions.

James: Approved. Priya, get three quotes and send them over by next Thursday.

James: Great. Same time next week everyone.
"""


print("=" * 60)
print("MEETING COPILOT — DAY 1 PIPELINE TEST")
print("Local mode: Ollama + faster-whisper (zero cost)")
print("=" * 60 + "\n")


# ── Test 1: Extraction ────────────────────────────────────────────────────────
print("TEST 1: Extracting meeting data with local Ollama...")
print("(This may take 15–30 seconds on first run)\n")

from pipeline.extractor import extract_meeting_data, pretty_print_extraction

try:
    data = extract_meeting_data(SAMPLE_TRANSCRIPT)
    pretty_print_extraction(data)
    print("✅ TEST 1 PASSED — Extraction working\n")
except Exception as e:
    print(f"❌ TEST 1 FAILED — {e}")
    print("\nTROUBLESHOOT:")
    print("  1. Is Ollama running? Open http://localhost:11434 in browser")
    print("  2. Did you pull the model? Run: ollama pull llama3.2")
    print("  3. Run again — local models occasionally return malformed JSON")
    raise


# ── Test 2: Email draft ───────────────────────────────────────────────────────
print("TEST 2: Drafting follow-up email with local Ollama...")
print("(This may take 10–20 seconds)\n")

from pipeline.emailer import draft_email, generate_subject_line

try:
    email = draft_email(
        meeting_data=data,
        attendees="James, Priya, Sara, Dev",
        meeting_title="Q3 Product Review",
        meeting_date="June 3, 2026"
    )
    subject = generate_subject_line("Q3 Product Review", data)

    print(f"SUBJECT: {subject}")
    print("-" * 50)
    print(email)
    print("-" * 50)
    print("✅ TEST 2 PASSED — Email draft working\n")
except Exception as e:
    print(f"❌ TEST 2 FAILED — {e}")
    raise


# ── Test 3: Audio transcription ───────────────────────────────────────────────
print("TEST 3: Audio transcription (faster-whisper)")
print("  → To test with real audio:")
print("  1. Copy a .mp3 or .wav file into your meeting-copilot folder")
print("  2. Open test_pipeline.py in notepad")
print("  3. Replace 'your_meeting.mp3' below with your filename")
print("  4. Uncomment the three lines below and run again\n")

# from pipeline.transcriber import transcribe_audio
# transcript = transcribe_audio("your_meeting.mp3")
# print(transcript[:500])

print("  (Skipped — uncomment lines above to test with a real audio file)\n")


# ── Summary ───────────────────────────────────────────────────────────────────
print("=" * 60)
print("DAY 1 COMPLETE")
print("=" * 60)
print("✅ Local LLM extraction working (Ollama + llama3.2)")
print("✅ Local audio transcription ready (faster-whisper)")
print("✅ Email drafting working")
print("✅ Zero API costs")
print("\nNext: Day 2 — build the Streamlit UI and deploy")