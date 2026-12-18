
from pathlib import Path

from engine.audio.speech_analyser import analyze_speech


def test_speech_analyzer():

    input_folder = Path("input/raw_videos")

    videos = [
        file for file in input_folder.iterdir()
        if file.suffix.lower() in [".mp4", ".mov", ".mkv", ".avi"]
    ]

    if not videos:
        print("No videos found in input/raw_videos!")
        return

    video_path = videos[0]

    print(f"\nAnalyzing speech: {video_path.name}")

    report = analyze_speech(
    video_path,
    model_size="medium",
    language=None
)

    print("\n========== SPEECH ANALYSIS REPORT ==========")

    print("Video:", report["video"])
    print("Detected language:", report["language"])
    print("Language confidence:", report["language_probability"])
    print("Duration:", report["duration"])
    print("Total segments:", report["total_segments"])

    print("\n========== TRANSCRIPTION ==========")

    for segment in report["segments"]:

        print(
            f"\n[{segment['start']} - {segment['end']}]"
        )

        print("Original:", segment["original_text"])
        print("Roman:   ", segment["romanized_text"])

    print("\nSpeech analysis test completed!")


if __name__ == "__main__":
    test_speech_analyzer()
