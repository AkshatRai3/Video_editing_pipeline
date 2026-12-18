
from pathlib import Path

from engine.audio.audio_analyzer import analyze_audio


def main():
    video_folder = Path("input/raw_videos")

    supported_formats = {
        ".mp4", ".mov", ".mkv", ".avi", ".webm"
    }

    videos = [
        video for video in video_folder.iterdir()
        if video.suffix.lower() in supported_formats
    ]

    if not videos:
        print("No test videos found.")
        return

    test_video = videos[0]

    print("\nRunning audio analysis test...")

    report = analyze_audio(test_video)

    print("\n========== AUDIO ANALYSIS REPORT ==========")
    print("Video:", report["video"])
    print("Duration:", report["duration"], "seconds")
    print("Estimated BPM:", report["estimated_bpm"])
    print("Beats detected:", report["total_beats_detected"])
    print("Average energy:", report["average_energy"])
    print("Peak energy:", report["peak_energy"])
    print("Silences detected:", report["silence_count"])

    print("\nFirst 10 beat timestamps:")

    for timestamp in report["beat_timestamps"][:10]:
        print(f"{timestamp}s")

    print("\nSilence segments:")

    for silence in report["silences"]:
        print(silence)

    print("\nAUDIO ANALYSIS TEST COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
