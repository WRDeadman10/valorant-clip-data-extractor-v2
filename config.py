# config.py

from pathlib import Path

# Get the directory of the current script
SCRIPT_DIR = Path(__file__).resolve().parent

PROJECT_PATH = SCRIPT_DIR
CLIPS_FINAL_DIR = PROJECT_PATH / "clips_final"
ASSETS_DIR = PROJECT_PATH / "assets"
MUSIC_DIR = ASSETS_DIR / "music"
FONTS_DIR = ASSETS_DIR / "fonts"

INPUT_VIDEOS_DIR = PROJECT_PATH / "input_videos"
CLIPS_RAW_DIR = PROJECT_PATH / "clips_raw"

# Ensure directories exist
CLIPS_FINAL_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_DIR.mkdir(parents=True, exist_ok=True)
FONTS_DIR.mkdir(parents=True, exist_ok=True)
INPUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
CLIPS_RAW_DIR.mkdir(parents=True, exist_ok=True)

# OCR and runtime settings
OCR_SETTINGS = {
    'language': 'eng',
    'page_seg_mode': 3,
    'oem': 3
}
FRAME_SAMPLING_INTERVAL = 0.45
COOLDOWN = 2
MIN_OCR_TEXT_LENGTH = 5
SUPPORTED_VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mkv', '.mov'}

# Clip settings
CLIP_PRE_EVENT_SECONDS = 3
CLIP_POST_EVENT_SECONDS = 3

# Kill feed crop bounds
KILL_FEED_CROP_BOUNDS = {
    'top_right': (0.95, 0.01, 1.00, 0.12)
}

# Editor settings
EDITOR_SETTINGS = {
    'zoom_factor': 1.0,
    'font_path': str(FONTS_DIR / "Arial.ttf"),
    'font_size': 24,
    'text_color': (255, 255, 255),
    'overlay_defaults': {
        'top_left': (10, 10),
        'top_right': (900, 10),
        'bottom_left': (10, 720),
        'bottom_right': (900, 720)
    }
}
