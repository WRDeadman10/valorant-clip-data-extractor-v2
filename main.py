from typing import List

from agentName import process_video
from config import OUTPUT_CLIPS_DIR, VIDEO_PATH
from video_editor import generate_clips


def main() -> int:
    print("Starting kill detection...")
    kill_events = process_video()
    print("Detected {0} kill event(s).".format(len(kill_events)))

    if not kill_events:
        print("No valid kills were found. No clips generated.")
        return 0

    print("Generating Shorts clips in {0}...".format(OUTPUT_CLIPS_DIR))
    created_paths: List[str] = generate_clips(VIDEO_PATH, kill_events)

    print("Created {0} clip(s):".format(len(created_paths)))
    for clip_path in created_paths:
        print(" - {0}".format(clip_path))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
