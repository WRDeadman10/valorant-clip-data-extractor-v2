import os
import sys
import cv2
from config import CLIPS_RAW_DIR, CLIPS_FINAL_DIR, FRAME_SAMPLE_SECONDS, EVENT_COOLDOWN_SECONDS, DEFAULT_HIGHLIGHT_TEXT
from utils import ensure_directory_exists, format_timestamp_for_filename
from modules.kill_detector import extract_kill_text, is_kill_event
from modules.clip_extractor import extract_clip
from modules.editor import apply_zoom_and_overlay

def main(video_path):
    # Ensure output directories exist
    ensure_directory_exists(CLIPS_RAW_DIR)
    ensure_directory_exists(CLIPS_FINAL_DIR)

    # Open the source video with OpenCV
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Video file not found at {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        cap.release()
        raise ValueError("Video FPS is not valid or zero.")

    frame_sample_interval = max(1, int(FRAME_SAMPLE_SECONDS * fps))
    prev_text = ""
    last_event_time = -EVENT_COOLDOWN_SECONDS

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        current_frame = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
        timestamp = int(current_frame / fps)

        if current_frame % frame_sample_interval == 0:
            ocr_text = extract_kill_text(frame)
            if is_kill_event(prev_text, ocr_text):
                if timestamp - last_event_time >= EVENT_COOLDOWN_SECONDS:
                    raw_clip_path = os.path.join(CLIPS_RAW_DIR, f"clip_{format_timestamp_for_filename(timestamp)}.mp4")
                    final_clip_path = os.path.join(CLIPS_FINAL_DIR, f"highlight_{format_timestamp_for_filename(timestamp)}.mp4")

                    extract_clip(video_path, timestamp, raw_clip_path)
                    apply_zoom_and_overlay(raw_clip_path, final_clip_path, DEFAULT_HIGHLIGHT_TEXT)

                    last_event_time = timestamp

            prev_text = ocr_text

    cap.release()

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python main.py <video_path>")
        sys.exit(1)

    video_path = sys.argv[1]
    main(video_path)
