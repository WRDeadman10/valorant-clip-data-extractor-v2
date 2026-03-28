import os
from moviepy.editor import VideoFileClip

def extract_clip(video_path: str, timestamp: int, output_path: str) -> None:
    """Extract a 6-second clip from the video, centered around the given timestamp."""
    # Ensure the video file exists
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found at {video_path}")

    # Load the video
    video = VideoFileClip(video_path)
    video_duration = video.duration

    # Calculate start and end times for the clip
    start_time = max(0, timestamp - 3)  # Start 3 seconds before the event
    end_time = min(video_duration, timestamp + 3)  # End 3 seconds after the event

    # Extract the clip
    clip = video.subclip(start_time, end_time)

    # Ensure the output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Write the clip to the output path
    clip.write_videofile(output_path, codec='libx264')

    # Close the video and clip objects
    video.close()
    clip.close()
