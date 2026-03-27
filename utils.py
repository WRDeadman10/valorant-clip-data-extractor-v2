from pathlib import Path
import subprocess
from datetime import timedelta

# Assuming config.py is in the same directory and contains SUPPORTED_VIDEO_EXTENSIONS
from config import SUPPORTED_VIDEO_EXTENSIONS

def ensure_directory_exists(directory: str) -> None:
    """Ensure the specified directory exists."""
    Path(directory).mkdir(parents=True, exist_ok=True)

def normalize_text(text: str) -> str:
    """Normalize text by converting it to lowercase and splitting into words."""
    return ' '.join(text.lower().split())

def format_timestamp(seconds: int) -> str:
    """Format the given number of seconds as a timestamp string."""
    return str(timedelta(seconds=seconds)).replace('.', '')

def generate_clip_safe_output_stem(video_path: str, event_timestamp: float) -> str:
    """Generate a safe output stem for video clips based on the video name and timestamp."""
    video_name = Path(video_path).stem
    timestamp_str = format_timestamp(int(event_timestamp))
    return f"{video_name}_{timestamp_str}"

def get_first_supported_video(input_directory: str) -> str:
    """Get the first supported video file in the specified directory."""
    input_dir = Path(input_directory)
    for file in input_dir.iterdir():
        if file.is_file() and file.suffix.lower() in SUPPORTED_VIDEO_EXTENSIONS:
            return str(file)
    raise FileNotFoundError(f"No supported video files found in {input_directory}")

def is_command_available(command: str) -> bool:
    """Check if the specified command is available on the system."""
    try:
        subprocess.run([command, '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def validate_dependencies() -> None:
    """Validate required dependencies (FFmpeg and Tesseract)."""
    if not is_command_available('ffmpeg'):
        raise RuntimeError("FFmpeg is missing. Please install FFmpeg.")
    if not is_command_available('tesseract'):
        raise RuntimeError("Tesseract is missing. Please install Tesseract.")
