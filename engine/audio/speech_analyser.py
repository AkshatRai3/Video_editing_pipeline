
import json
from pathlib import Path

from faster_whisper import WhisperModel

from engine.audio.audio_analyzer import extract_audio
from engine.audio.romanizer import romanize_hindi


def transcribe_audio(audio_path, model_size="small", language=None):

    print("Loading Faster-Whisper model...")

    model = WhisperModel(
        model_size,
        device="cpu",
        compute_type="int8"
    )

    print("Transcribing audio...")

    segments, info = model.transcribe(
        str(audio_path),
        language=language or "hi",
        beam_size=5,
        word_timestamps=True,
        vad_filter=True,
        condition_on_previous_text=False,
        initial_prompt=None
    )

    transcript_segments = []

    for segment in segments:

        original_text = segment.text.strip()

        words = []

        if segment.words:
            for word in segment.words:
                words.append({
                    "start": round(word.start, 3),
                    "end": round(word.end, 3),
                    "text": word.word
                })

        transcript_segments.append({
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "original_text": original_text,
            "romanized_text": romanize_hindi(original_text),
            "words": words
        })

    return {
        "language": info.language,
        "language_probability": round(
            float(info.language_probability), 4
        ),
        "duration": round(float(info.duration), 2),
        "total_segments": len(transcript_segments),
        "segments": transcript_segments
    }


def analyze_speech(
    video_path,
    output_root="storage/processed",
    model_size="small",
    language=None
):

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(
            f"Video not found: {video_path}"
        )

    output_dir = Path(output_root) / video_path.stem
    audio_dir = output_dir / "audio"

    audio_dir.mkdir(parents=True, exist_ok=True)

    audio_path = audio_dir / "extracted_audio.wav"

    if not audio_path.exists():
        extract_audio(video_path, audio_path)

    report = transcribe_audio(
        audio_path,
        model_size,
        language
    )

    report["video"] = video_path.name

    report_path = output_dir / "transcription_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Transcription saved: {report_path}")

    return report
