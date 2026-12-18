
import json
from pathlib import Path

import cv2
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector


def detect_scenes(video_path, threshold=27.0, min_scene_length=15):
    """Detect scene changes in a video."""

    video = open_video(str(video_path))

    scene_manager = SceneManager()
    scene_manager.add_detector(
        ContentDetector(
            threshold=threshold,
            min_scene_len=min_scene_length
        )
    )

    scene_manager.detect_scenes(video)

    scene_list = scene_manager.get_scene_list()

    scenes = []

    for index, (start, end) in enumerate(scene_list, start=1):
        start_seconds = start.get_seconds()
        end_seconds = end.get_seconds()

        scenes.append({
            "scene_id": index,
            "start": round(start_seconds, 2),
            "end": round(end_seconds, 2),
            "duration": round(end_seconds - start_seconds, 2)
        })

    if not scenes:
        scenes.append({
            "scene_id": 1,
            "start": 0.0,
            "end": round(video.duration.get_seconds(), 2),
            "duration": round(video.duration.get_seconds(), 2)
        })

    return scenes


def extract_scene_frames(video_path, scenes, output_dir):
    """Extract one representative frame from each scene."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    capture = cv2.VideoCapture(str(video_path))

    if not capture.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    for scene in scenes:
        midpoint = (scene["start"] + scene["end"]) / 2

        capture.set(cv2.CAP_PROP_POS_MSEC, midpoint * 1000)
        success, frame = capture.read()

        if success:
            frame_path = output_dir / f"scene_{scene['scene_id']:03d}.jpg"
            cv2.imwrite(str(frame_path), frame)
            scene["frame_path"] = str(frame_path)
        else:
            scene["frame_path"] = None

    capture.release()

    return scenes


def analyze_video(video_path, output_root="storage/processed"):
    """Run complete video analysis and save a JSON report."""

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    output_dir = Path(output_root) / video_path.stem
    frames_dir = output_dir / "frames"

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Analyzing: {video_path.name}")

    scenes = detect_scenes(video_path)

    scenes = extract_scene_frames(
        video_path,
        scenes,
        frames_dir
    )

    report = {
        "video": video_path.name,
        "total_scenes": len(scenes),
        "scenes": scenes
    }

    report_path = output_dir / "scene_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Analysis report saved: {report_path}")

    return report
