
import json
import re
import subprocess
from pathlib import Path

import librosa
import numpy as np


def has_audio_stream(video_path):
    """Check whether the video contains an audio stream."""

    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=codec_name",
        "-of", "json",
        str(video_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    data = json.loads(result.stdout)
    return bool(data.get("streams"))


def extract_audio(video_path, output_path):
    """Extract mono WAV audio from a video."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "22050",
        "-c:a", "pcm_s16le",
        str(output_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Audio extraction failed:\n{result.stderr}"
        )

    return output_path


def detect_silence(audio_path, duration):
    """Detect silent portions using FFmpeg."""

    command = [
        "ffmpeg",
        "-i", str(audio_path),
        "-af", "silencedetect=noise=-35dB:d=0.5",
        "-f", "null",
        "-"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    log = result.stderr

    starts = re.findall(
        r"silence_start:\s*([\d.]+)", log
    )

    ends = re.findall(
        r"silence_end:\s*([\d.]+)", log
    )

    silences = []

    for index, start in enumerate(starts):
        start = float(start)

        if index < len(ends):
            end = float(ends[index])
        else:
            end = duration

        if end >= start:
            silences.append({
                "start": round(start, 3),
                "end": round(end, 3),
                "duration": round(end - start, 3)
            })

    return silences


def analyze_audio_features(audio_path):
    """Analyse BPM, beats and audio energy."""

    y, sr = librosa.load(
        str(audio_path),
        sr=22050,
        mono=True
    )

    duration = librosa.get_duration(y=y, sr=sr)

    if len(y) == 0:
        raise ValueError("Audio file is empty.")

    # Detect musical beats and tempo
    tempo, beat_frames = librosa.beat.beat_track(
        y=y,
        sr=sr
    )

    tempo_values = np.asarray(tempo).reshape(-1)

    bpm = (
        round(float(tempo_values[0]), 2)
        if tempo_values.size > 0
        else 0.0
    )

    beat_times = librosa.frames_to_time(
        beat_frames,
        sr=sr
    )

    # Analyse audio energy
    rms = librosa.feature.rms(y=y)[0]

    average_energy = float(np.mean(rms))
    peak_energy = float(np.max(rms))

    return {
        "duration": round(float(duration), 2),
        "estimated_bpm": bpm,
        "total_beats_detected": len(beat_times),
        "beat_timestamps": [
            round(float(time), 3)
            for time in beat_times
        ],
        "average_energy": round(average_energy, 5),
        "peak_energy": round(peak_energy, 5)
    }


def analyze_audio(video_path, output_root="storage/processed"):
    """Run the complete audio analysis pipeline."""

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(video_path)

    output_dir = Path(output_root) / video_path.stem
    audio_dir = output_dir / "audio"

    audio_dir.mkdir(parents=True, exist_ok=True)

    print(f"Analysing audio: {video_path.name}")

    if not has_audio_stream(video_path):
        raise ValueError(
            f"No audio stream found in {video_path.name}"
        )

    audio_path = audio_dir / "extracted_audio.wav"

    extract_audio(video_path, audio_path)

    features = analyze_audio_features(audio_path)

    silences = detect_silence(
        audio_path,
        features["duration"]
    )

    report = {
        "video": video_path.name,
        "audio_file": str(audio_path),
        "duration": features["duration"],
        "estimated_bpm": features["estimated_bpm"],
        "total_beats_detected": features["total_beats_detected"],
        "beat_timestamps": features["beat_timestamps"],
        "average_energy": features["average_energy"],
        "peak_energy": features["peak_energy"],
        "silence_count": len(silences),
        "silences": silences
    }

    report_path = output_dir / "audio_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Audio report saved: {report_path}")

    return report
