
from pathlib import Path

from engine.analysis.video_analyzer import analyze_video


def main():

    video_folder = Path("input/raw_videos")

    videos = [
        video for video in video_folder.iterdir()
        if video.suffix.lower() in {
            ".mp4", ".mov", ".mkv", ".avi", ".webm"
        }
    ]

    if not videos:
        print("No test videos found.")
        return

    test_video = videos[0]

    print("\nRunning video analysis test...")

    report = analyze_video(test_video)

    print("\n========== ANALYSIS REPORT ==========")

    print("Video:", report["video"])
    print("Total scenes:", report["total_scenes"])

    for scene in report["scenes"]:

        print(
            f"\nScene {scene['scene_id']}: "
            f"{scene['start']}s - {scene['end']}s"
        )

        print("Duration:", scene["duration"], "seconds")
        print("Frame:", scene.get("frame_path", "Not extracted"))

    print("\nTEST COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
