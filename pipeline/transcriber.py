import os
from faster_whisper import WhisperModel

MODEL_SIZE = "base"

print(f"Loading Whisper {MODEL_SIZE} model...")
model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
print("Whisper model ready.")

SUPPORTED_FORMATS = [".mp3", ".mp4", ".m4a", ".wav", ".webm"]


def transcribe_audio(file_path: str) -> str:
    """
    Transcribe audio file locally using faster-whisper.
    Completely free, no API key needed.
    First run downloads model weights (~150MB) automatically.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    if ext not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {ext}. "
            f"Supported formats: {', '.join(SUPPORTED_FORMATS)}"
        )

    print(f"Transcribing {os.path.basename(file_path)} locally...")

    segments, info = model.transcribe(file_path, beam_size=5)

    transcript = ""
    for segment in segments:
        transcript += segment.text + " "

    transcript = transcript.strip()

    print(
        f"Transcription complete. "
        f"Detected language: {info.language}. "
        f"Words: {len(transcript.split())}"
    )
    return transcript