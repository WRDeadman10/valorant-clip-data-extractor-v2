---

📄 EXISTING MODULE: agentName.py (DO NOT MODIFY)

This file is the core detection engine of the system.

It processes a Valorant gameplay video and extracts structured kill events.

---

🧠 PURPOSE

Detect ONLY the player's kills from gameplay footage and return structured metadata.

---

⚙️ INPUT

* VIDEO_PATH (full gameplay video)
* YOLO model (kill feed detection)
* EasyOCR (text extraction)
* Template images (agents and weapons)

---

🔍 PROCESSING PIPELINE

1. Frame Sampling

   * Reads video frame-by-frame
   * Processes every Nth frame (based on FPS)

2. UI Crop

   * Crops top-right region of frame (kill feed area)

3. YOLO Detection

   * Detects kill feed bounding boxes

4. Row Slicing (IMPORTANT)

   * Each detected box may contain multiple kill rows
   * Splits into rows using EXPECTED_ROW_HEIGHT

5. Per Row Processing

   a. LEFT REGION (KILLER)

   * Extracts left portion of row
   * Uses EasyOCR to read player name
   * Checks if it matches YOUR_NAME

   b. MIDDLE REGION (WEAPON / AGENT)

   * Uses template matching (no OCR)
   * Matches weapon and agent icons

   c. RIGHT REGION (VICTIM)

   * Uses EasyOCR to extract victim name

6. Duplicate Filtering

   * Uses similarity matching (difflib)
   * Prevents duplicate detections within cooldown window

---

📦 OUTPUT

Returns a list of kill events:

[
{
"time": float (timestamp in seconds),
"victim": string,
"agent": string,
"weapon": string
}
]

---

⚠️ CONSTRAINTS

* This module is already working and MUST NOT be modified
* It is optimized for:

  * multi-kill detection
  * noisy OCR handling
  * duplicate filtering
* It is the SINGLE SOURCE OF TRUTH for kill timestamps

---

🎯 HOW TO USE THIS MODULE

Call:
process_video()

It returns:
List of kill events with timestamps

These timestamps must be used by the video editing pipeline
to generate short clips.

---

IMPORTANT:

Do NOT reimplement detection logic.
Do NOT duplicate OCR or YOLO logic.
Use this module ONLY as a provider of timestamps and metadata.

---
