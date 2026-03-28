import cv2
from utils import normalize_ocr_text, filter_noisy_ocr_strings, is_significant_text_change
from config import OCR_KILLFEED_REGION, KILL_KEYWORDS
import pytesseract

def extract_kill_text(frame):
    """Extract and return the kill text from the top-right kill-feed region of the frame."""
    # Crop the kill feed region using normalized values from config.py
    height, width, _ = frame.shape
    x1 = int(width * OCR_KILLFEED_REGION[0])
    y1 = int(height * OCR_KILLFEED_REGION[1])
    x2 = int(width * OCR_KILLFEED_REGION[2])
    y2 = int(height * OCR_KILLFEED_REGION[3])
    
    kill_feed_region = frame[y1:y2, x1:x2]
    
    # Preprocess the region with grayscale and thresholding
    gray = cv2.cvtColor(kill_feed_region, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
    
    # Perform OCR on the preprocessed image
    ocr_text = pytesseract.image_to_string(thresh, config='--psm 6')
    
    # Normalize and filter the OCR output
    normalized_text = normalize_ocr_text(ocr_text)
    filtered_text = filter_noisy_ocr_strings(normalized_text)
    
    return filtered_text

def is_kill_event(prev_text, current_text):
    """Determine if the change in text indicates a kill event."""
    # Check for significant text change
    if not is_significant_text_change(prev_text, current_text):
        return False
    
    # Check for relevant keywords in the current text
    for keyword in KILL_KEYWORDS:
        if keyword in current_text:
            return True
    
    return False
