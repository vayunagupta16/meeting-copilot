import streamlit as st
import tempfile
import os
import json
from datetime import date

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Meeting Copilot",
    page_icon="🎙️",
    layout="wide"
)

# ── Custom CSS for a cleaner look ─────────────────────────────────────────────
st.markdown("""
<style>
    .main { padding-top: 1rem; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { padding: 8px 20px; border-radius: 8px; }
    .action-card {
        background: #f8f9fa;
        border-left: 3px solid #534AB7;
        padding: 12px 16px;
        border-radius: 4px;
        margin-bottom: 8px;
    }
    .decision-card {
        background: #f0f4ff;
        border-left: 3px solid #3B82F6;
        padding: 10px 14px;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .blocker-card {
        background: #fff5f5;
        border-left: 3px solid #EF4444;
        padding: 10px 14px;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .metric-container {
        background: #f8f9fa;
        padding: 16px;
        border-radius: 8px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
if "meeting_data" not in st.session_state:
    st.session_state.meeting_data = None
if "transcript" not in st.session_state:
    st.session_state.transcript = ""
if "email_draft" not in st.session_state:
    st.session_state.email_draft = ""
if "processed" not in st.session_state:
    st.session_state.processed = False


# ── Header ────────────────────────────────────────────────────────────────────
col_title, col_badge = st.columns([5, 1])
with col_title:
    st.title("🎙️ Meeting Copilot")
    st.caption("Turn any meeting into decisions, action items and a follow-up email — locally, for free.")
with col_badge:
    st.markdown("<br>", unsafe_allow_html=True)
    st.success("🔒 100% Local")

st.divider()


# ── Sample transcript for demo ────────────────────────────────────────────────
SAMPLE_TRANSCRIPT = """James: Alright, let's get started. The main thing today is deciding on the Q3 launch date.

Priya: Yeah, I've been looking at the timeline and I think we're not ready. The onboarding flow still has three bugs Sara flagged last week.

Sara: Correct. The session timeout bug is a blocker. Users get logged out mid-signup.

James: Okay so what are we thinking — push to July?

Priya: I'd say July 14th gives us enough buffer for QA.

James: That works. Let's make that the official date. Priya, can you update the roadmap?

Priya: Sure, I'll do that by Wednesday.

Dev: Also I want to flag — we don't have analytics set up for the new flow yet. We'll be flying blind on launch day if we don't get Mixpanel events in.

James: Good catch. Dev, can you handle that?

Dev: Yes, I'll have it done by end of next week.

Sara: I can write up the QA test plan and share it in Notion by Thursday.

James: Perfect. Launch is July 14th. Priya updates the roadmap by Wednesday, Dev gets analytics in by next Friday, Sara has the QA plan by Thursday.

Priya: We should also budget for user research. Around 150,000 rupees for a third-party firm.

James: Approved. Priya, get three quotes by next Thursday.

James: Great. Same time next week everyone."""

# ── Demo mode output ──────────────────────────────────────────────────────────
DEMO_OUTPUT = {
    "summary": "The team reviewed the Q3 product roadmap and decided to push the onboarding launch to July 14th to allow time for QA and bug fixes. A user research budget was approved and four action items were assigned.",
    "decisions": [
        "Onboarding flow launch date set to July 14th to allow for QA testing.",
        "User research budget of ₹1,50,000 approved for third-party usability testing."
    ],
    "action_items": [
        {"task": "Update the product roadmap with new launch date", "owner": "Priya", "due_date": "by Wednesday", "priority": "high"},
        {"task": "Set up Mixpanel analytics events for the onboarding flow", "owner": "Dev", "due_date": "by end of next week", "priority": "high"},
        {"task": "Write QA test plan and share in Notion", "owner": "Sara", "due_date": "by Thursday", "priority": "medium"},
        {"task": "Get three vendor quotes for user research firm", "owner": "Priya", "due_date": "by next Thursday", "priority": "medium"}
    ],
    "key_topics": ["onboarding launch", "QA testing", "analytics", "user research", "budget"],
    "blockers": ["Session timeout bug causes users to be logged out mid-signup"],
    "meeting_sentiment": "positive",
    "follow_up_meeting": "Same time next week"
}

DEMO_EMAIL = """Hi team,

Great session today — here's a quick recap so nothing falls through the cracks.

**Decisions:**
- Launch pushed to July 14th to give us proper QA time
- User research budget approved (₹1.5L cap — Priya will get quotes)

**On everyone's plate:**
- Priya → Roadmap update by Wednesday + vendor quotes by next Thursday
- Dev → Mixpanel events by end of next week
- Sara → QA test plan in Notion by Thursday

Ping me if anything looks off. See you next week!"""


# ── Detect demo mode (works both locally and on Streamlit Cloud) ──────────────
def is_demo_mode():
    try:
        return st.secrets.get("DEMO_MODE", "false").lower() == "true"
    except:
        return os.getenv("DEMO_MODE", "false").lower() == "true"


# ── Layout: sidebar (inputs) + main (outputs) ─────────────────────────────────
with st.sidebar:
    st.header("📋 Meeting Input")

    input_mode = st.radio(
        "Input type",
        ["📝 Paste transcript", "🎵 Upload audio"],
        help="Paste a transcript directly or upload an audio file to transcribe"
    )

    st.divider()

    # ── Transcript input ──────────────────────────────────────────────────────
    if input_mode == "📝 Paste transcript":
        default_text = st.session_state.transcript if st.session_state.transcript else ""
        transcript_input = st.text_area(
            "Paste your transcript here",
            value=default_text,
            height=220,
            placeholder="Speaker 1: Hello everyone...\nSpeaker 2: Thanks for joining...",
        )
        if st.button("🎯 Load sample transcript", use_container_width=True):
            st.session_state.transcript = SAMPLE_TRANSCRIPT
            st.rerun()

    else:
        uploaded_file = st.file_uploader(
            "Upload audio file",
            type=["mp3", "m4a", "wav", "mp4", "webm"],
            help="Supports mp3, m4a, wav, mp4, webm. Transcribed locally using Whisper."
        )
        transcript_input = ""

        if uploaded_file:
            st.info(f"📁 {uploaded_file.name} ({uploaded_file.size / 1024 / 1024:.1f} MB)")
            with st.spinner("Transcribing audio locally with Whisper... (this takes a minute)"):
                try:
                    suffix = os.path.splitext(uploaded_file.name)[1]
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(uploaded_file.read())
                        tmp_path = tmp.name
                    from pipeline.transcriber import transcribe_audio
                    transcript_input = transcribe_audio(tmp_path)
                    os.unlink(tmp_path)
                    st.success("✅ Transcription complete!")
                    st.text_area("Transcript preview", transcript_input[:500] + "...", height=120, disabled=True)
                except Exception as e:
                    st.error(f"Transcription failed: {e}")

    st.divider()

    # ── Meeting metadata ──────────────────────────────────────────────────────
    st.subheader("Meeting details")

    meeting_title = st.text_input(
        "Meeting title",
        placeholder="e.g. Q3 Product Review",
        value="Team Meeting"
    )

    attendees = st.text_input(
        "Attendees",
        placeholder="e.g. James, Priya, Sara, Dev",
        help="Comma-separated names. Helps the model attribute action items correctly."
    )

    meeting_date = st.date_input(
        "Meeting date",
        value=date.today()
    )

    st.divider()

    # ── Process button ────────────────────────────────────────────────────────
    final_transcript = transcript_input or st.session_state.transcript

    process_btn = st.button(
        "⚡ Process meeting",
        use_container_width=True,
        type="primary",
        disabled=not bool(final_transcript)
    )

    if not final_transcript:
        st.caption("⬆️ Paste a transcript or upload audio to get started")

    # Show demo mode badge in sidebar if on cloud
    if is_demo_mode():
        st.caption("🌐 Running in demo mode")


# ── Processing logic ──────────────────────────────────────────────────────────
if process_btn and final_transcript:
    st.session_state.processed = False
    st.session_state.meeting_data = None
    st.session_state.email_draft = ""

    if is_demo_mode():
        # ── Demo mode: instant pre-computed output (used on Streamlit Cloud) ──
        with st.spinner("Processing meeting..."):
            import time
            time.sleep(1.5)  # Small delay so it feels like it's working
        st.session_state.meeting_data = DEMO_OUTPUT
        st.session_state.email_draft = DEMO_EMAIL
        st.session_state.email_subject = f"{meeting_title} — notes & next steps"

    else:
        # ── Local mode: real Ollama pipeline ─────────────────────────────────
        with st.spinner("🤖 Extracting insights with local LLM... (15–30 seconds)"):
            try:
                from pipeline.extractor import extract_meeting_data
                data = extract_meeting_data(final_transcript)
                st.session_state.meeting_data = data
            except Exception as e:
                st.error(f"Extraction failed: {e}")
                st.info("💡 Tip: Make sure Ollama is running. Open http://localhost:11434 to check.")
                st.stop()

        with st.spinner("✉️ Drafting follow-up email..."):
            try:
                from pipeline.emailer import draft_email, generate_subject_line
                email = draft_email(
                    meeting_data=st.session_state.meeting_data,
                    attendees=attendees,
                    meeting_title=meeting_title,
                    meeting_date=meeting_date.strftime("%B %d, %Y")
                )
                subject = generate_subject_line(meeting_title, st.session_state.meeting_data)
                st.session_state.email_draft = email
                st.session_state.email_subject = subject
            except Exception as e:
                st.error(f"Email draft failed: {e}")

    st.session_state.processed = True
    st.rerun()


# ── Output area ───────────────────────────────────────────────────────────────
if st.session_state.processed and st.session_state.meeting_data:
    data = st.session_state.meeting_data

    st.success("✅ Meeting processed successfully!")

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Decisions", len(data.get("decisions", [])))
    with m2:
        st.metric("Action items", len(data.get("action_items", [])))
    with m3:
        st.metric("Key topics", len(data.get("key_topics", [])))
    with m4:
        sentiment = data.get("meeting_sentiment", "neutral").capitalize()
        emoji = {"Positive": "😊", "Neutral": "😐", "Tense": "😬", "Mixed": "🤔"}.get(sentiment, "😐")
        st.metric("Sentiment", f"{emoji} {sentiment}")

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Summary",
        "✅ Action items",
        "✉️ Email draft",
        "📄 Raw transcript",
        "💾 Export JSON"
    ])

    # ── Tab 1: Summary ────────────────────────────────────────────────────────
    with tab1:
        st.subheader("Executive summary")
        st.write(data.get("summary", "No summary available."))

        col_left, col_right = st.columns(2)

        with col_left:
            st.subheader("Key decisions")
            decisions = data.get("decisions", [])
            if decisions:
                for d in decisions:
                    st.markdown(f"""<div class="decision-card">📌 {d}</div>""", unsafe_allow_html=True)
            else:
                st.caption("No formal decisions recorded.")

            if data.get("follow_up_meeting"):
                st.subheader("Follow-up meeting")
                st.info(f"📅 {data['follow_up_meeting']}")

        with col_right:
            st.subheader("Key topics")
            topics = data.get("key_topics", [])
            if topics:
                topic_str = "  ".join([f"`{t}`" for t in topics])
                st.markdown(topic_str)
            else:
                st.caption("No key topics identified.")

            blockers = data.get("blockers", [])
            if blockers:
                st.subheader("⚠️ Blockers raised")
                for b in blockers:
                    st.markdown(f"""<div class="blocker-card">⚠️ {b}</div>""", unsafe_allow_html=True)

    # ── Tab 2: Action items ───────────────────────────────────────────────────
    with tab2:
        action_items = data.get("action_items", [])
        if action_items:
            st.subheader(f"{len(action_items)} action items")

            priorities = list(set(item.get("priority", "medium") for item in action_items))
            selected_priority = st.selectbox(
                "Filter by priority",
                ["All"] + [p.capitalize() for p in priorities]
            )

            for item in action_items:
                priority = item.get("priority", "medium")
                if selected_priority != "All" and priority.lower() != selected_priority.lower():
                    continue

                priority_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(priority, "🟡")
                due = item.get("due_date") or "No deadline set"
                owner = item.get("owner", "Unknown")

                st.markdown(f"""
                <div class="action-card">
                    <strong>{item['task']}</strong><br>
                    {priority_color} {priority.capitalize()} priority &nbsp;|&nbsp;
                    👤 {owner} &nbsp;|&nbsp;
                    📅 {due}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No action items were identified in this meeting.")

    # ── Tab 3: Email draft ────────────────────────────────────────────────────
    with tab3:
        if st.session_state.email_draft:
            subject = st.session_state.get("email_subject", f"{meeting_title} — notes & next steps")
            st.subheader("Follow-up email")
            st.text_input("Subject line", value=subject, disabled=True)
            edited_email = st.text_area(
                "Email body (editable — make any changes before copying)",
                value=st.session_state.email_draft,
                height=320
            )
            st.code(edited_email, language=None)
            st.caption("👆 Click the copy icon in the top-right of the box above to copy")
        else:
            st.info("Email draft will appear here after processing.")

    # ── Tab 4: Raw transcript ─────────────────────────────────────────────────
    with tab4:
        final_transcript_display = final_transcript or st.session_state.transcript
        if final_transcript_display:
            word_count = len(final_transcript_display.split())
            st.caption(f"{word_count} words")
            st.text_area("Transcript", final_transcript_display, height=400, disabled=True)
        else:
            st.info("Transcript will appear here after processing.")

    # ── Tab 5: Export JSON ────────────────────────────────────────────────────
    with tab5:
        st.subheader("Export meeting data as JSON")
        st.caption("Use this to integrate with other tools, store in a database, or pipe into another system.")

        export_data = {
            "meeting_title": meeting_title,
            "attendees": attendees,
            "date": meeting_date.strftime("%Y-%m-%d"),
            "extracted": data,
            "email_draft": st.session_state.email_draft
        }

        json_str = json.dumps(export_data, indent=2)
        st.json(export_data)

        st.download_button(
            label="⬇️ Download as JSON",
            data=json_str,
            file_name=f"meeting_{meeting_date.strftime('%Y%m%d')}_{meeting_title.replace(' ', '_').lower()}.json",
            mime="application/json"
        )

else:
    # ── Empty state ───────────────────────────────────────────────────────────
    st.markdown("### 👈 Get started")
    st.markdown("Paste a transcript or upload an audio file in the sidebar, then click **Process meeting**.")

    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("#### 📌 Decisions")
        st.caption("Automatically identifies what was agreed upon vs just discussed.")
    with col2:
        st.markdown("#### ✅ Action items")
        st.caption("Extracts tasks with owners and deadlines from natural conversation.")
    with col3:
        st.markdown("#### ✉️ Email draft")
        st.caption("Writes a professional follow-up email ready to send in seconds.")
    with col4:
        st.markdown("#### 💾 JSON export")
        st.caption("Download structured data to integrate with Notion, Jira or any tool.")

    st.divider()
    st.markdown("**🎯 Want to see a demo?** Click **Load sample transcript** in the sidebar.")