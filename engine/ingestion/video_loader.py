
import subprocess
import json
from pathlib import Path


SUPPORTED_FORMATS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def get_video_metadata(video_path):
    """Extract technical metadata using FFprobe."""

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    command = [
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(video_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)

    video_stream = next(
        (
            stream for stream in data["streams"]
            if stream["codec_type"] == "video"
        ),
        None
    )

    if video_stream is None:
        raise ValueError("No video stream found.")

    fps = video_stream.get("avg_frame_rate", "0/1")

    numerator, denominator = map(int, fps.split("/"))
    frame_rate = numerator / denominator if denominator else 0

    return {
        "filename": video_path.name,
        "path": str(video_path),
        "duration": float(data["format"].get("duration", 0)),
        "width": video_stream.get("width"),
        "height": video_stream.get("height"),
        "codec": video_stream.get("codec_name"),
        "fps": round(frame_rate, 2),
        "size_mb": round(
            int(data["format"].get("size", 0)) / (1024 * 1024),
            2
        ),
        "has_audio": any(
            stream["codec_type"] == "audio"
            for stream in data["streams"]
        )
    }


def scan_videos(folder="input/raw_videos"):
    """Discover and analyse all supported video files."""

    folder = Path(folder)

    if not folder.exists():
        raise FileNotFoundError(f"Directory not found: {folder}")

    videos = []

    for video in sorted(folder.iterdir()):

        if video.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        try:
            metadata = get_video_metadata(video)
            videos.append(metadata)

            print(f"[SUCCESS] Analysed: {video.name}")

        except Exception as error:
            print(f"[ERROR] {video.name}: {error}")

    return videos
