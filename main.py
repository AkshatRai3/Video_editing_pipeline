
from engine.ingestion.video_loader import scan_videos


def main():

    print("\n" + "=" * 45)
    print("          EDITFLOW AI ENGINE")
    print("=" * 45)

    print("\n[INGESTION] Scanning raw video directory...\n")

    videos = scan_videos()

    if not videos:
        print("\nNo videos found.")
        print("Place videos inside input/raw_videos/")
        return

    print("\n" + "=" * 45)
    print("             VIDEO REPORT")
    print("=" * 45)

    for index, video in enumerate(videos, start=1):

        print(f"\nVIDEO {index}")
        print("-" * 35)

        print(f"Filename   : {video['filename']}")
        print(f"Duration   : {video['duration']:.2f} sec")
        print(f"Resolution : {video['width']} x {video['height']}")
        print(f"Frame Rate : {video['fps']} FPS")
        print(f"Codec      : {video['codec']}")
        print(f"File Size  : {video['size_mb']} MB")
        print(f"Audio      : {'Yes' if video['has_audio'] else 'No'}")

    print("\n" + "=" * 45)
    print(f"INGESTION COMPLETE: {len(videos)} VIDEOS")
    print("=" * 45)


if __name__ == "__main__":
    main()
