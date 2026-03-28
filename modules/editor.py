import os
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, AudioFileClip
from config import ZOOM_FACTOR, DEFAULT_HIGHLIGHT_TEXT, ENABLE_BACKGROUND_MUSIC, MUSIC_VOLUME, MUSIC_DIR
from utils import ensure_directory_exists

def apply_zoom_and_overlay(clip_path: str, output_path: str, label_text: str = "") -> None:
    """
    Apply a slight zoom to the extracted clip and overlay highlight text.
    Optionally mix low-volume background music if configured and available.

    :param clip_path: Path to the extracted video clip.
    :param output_path: Path where the processed video will be saved.
    :param label_text: Optional text to overlay on the video.
    """
    # Ensure the output directory exists
    ensure_directory_exists(os.path.dirname(output_path))

    # Initialize variables
    clip = None
    zoomed_clip = None
    text_clip = None
    audio_clip = None
    final_clip = None

    try:
        # Load the video clip
        clip = VideoFileClip(clip_path)

        # Apply zoom
        original_width, original_height = clip.size
        new_width = int(original_width * ZOOM_FACTOR)
        new_height = int(original_height * ZOOM_FACTOR)
        zoomed_clip = clip.resize(newsize=(new_width, new_height)).crop(x_center=new_width // 2, y_center=new_height // 2, width=original_width, height=original_height)

        # Overlay text
        if not label_text and DEFAULT_HIGHLIGHT_TEXT:
            label_text = DEFAULT_HIGHLIGHT_TEXT
        if label_text:
            text_clip = TextClip(label_text, fontsize=70, color='white', font='Arial-Bold')
            text_clip = text_clip.set_position(('center', 'top')).set_duration(zoomed_clip.duration)
            zoomed_clip = CompositeVideoClip([zoomed_clip, text_clip])

        # Add background music if available
        if ENABLE_BACKGROUND_MUSIC:
            music_path = os.path.join(MUSIC_DIR, "background_music.mp3")
            if os.path.exists(music_path):
                audio_clip = AudioFileClip(music_path).volumex(MUSIC_VOLUME)
                final_clip = zoomed_clip.set_audio(audio_clip)
            else:
                final_clip = zoomed_clip
        else:
            final_clip = zoomed_clip

        # Write the result to file
        final_clip.write_videofile(output_path, codec='libx264')

    finally:
        # Close any clip or audio resources
        if clip:
            clip.close()
        if text_clip:
            text_clip.close()
        if audio_clip:
            audio_clip.close()
        if final_clip:
            final_clip.close()
