import os
import re
from typing import Sequence

def normalize_ocr_text(text: str) -> str:
    """Normalize OCR text by lowercasing, trimming, collapsing whitespace, and removing obvious non-alphanumeric noise while preserving spaces."""
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^a-z0-9\s]', '', text)
    return text

def filter_noisy_ocr_strings(ocr_string: str, min_length: int = 3, max_length: int = 50) -> str:
    """Filter out noisy OCR strings based on length and return an empty string or normalized string consistently."""
    if min_length <= len(ocr_string) <= max_length:
        return normalize_ocr_text(ocr_string)
    return ""

def clamp_numeric_value(value: float, lower_bound: float, upper_bound: float) -> float:
    """Clamp a numeric value between a lower and upper bound."""
    return max(lower_bound, min(value, upper_bound))

def format_timestamp_for_filename(timestamp: float) -> str:
    """Format a timestamp in seconds for use in filenames with millisecond precision."""
    total_milliseconds = int(round(timestamp * 1000.0))
    hours = total_milliseconds // 3600000
    minutes = (total_milliseconds % 3600000) // 60000
    seconds = (total_milliseconds % 60000) // 1000
    milliseconds = total_milliseconds % 1000
    return f"{hours:02d}h_{minutes:02d}m_{seconds:02d}s_{milliseconds:03d}ms"

def ensure_directory_exists(directory_path: str) -> None:
    """Ensure that the specified directory exists."""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)

def select_cyclic_text(options: Sequence[str], index: int) -> str:
    """Select a stable text item by index without introducing randomness."""
    if not options:
        return ""
    normalized_index = index % len(options)
    return options[normalized_index]

def is_significant_text_change(old_text: str, new_text: str, threshold: float = 0.5) -> bool:
    """Determine if the change in OCR text is significant enough to count as a possible event."""
    old_text = normalize_ocr_text(old_text)
    new_text = normalize_ocr_text(new_text)
    
    # Check for empty or whitespace-only inputs
    if not old_text.strip() and not new_text.strip():
        return False
    
    if not old_text.strip() or not new_text.strip():
        return True
    
    similarity = len(set(old_text) & set(new_text)) / len(set(old_text + new_text))
    return similarity < threshold
