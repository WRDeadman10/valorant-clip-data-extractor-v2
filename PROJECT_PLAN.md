# PROJECT: Valorant Shorts Auto Clip Generator (Core Pipeline)

## 🎯 OBJECTIVE

Build a fully automated Python-based video processing system that:

1. Takes a raw Valorant gameplay video as input
2. Detects kill events using OCR + Computer Vision
3. Extracts highlight clips around those events
4. Applies basic auto-editing (zoom, text overlay, optional music)
5. Outputs ready-to-upload short video clips

The system must be modular, scalable, and easy to extend.

---

## 🧠 ROLE

You are a senior Python engineer specializing in:

* Computer Vision (OpenCV)
* Video Processing (MoviePy / FFmpeg)
* OCR pipelines (Tesseract)
* Clean architecture & modular systems

Write production-quality, readable, and well-structured code.

---

## ⚙️ TECH STACK

* Python 3.10+
* scenedetect (PySceneDetect)
* OpenCV (cv2)
* pytesseract
* moviepy
* numpy

---

## 📁 PROJECT STRUCTURE

Create the following structure:

project/
│
├── input_videos/
├── clips_raw/
├── clips_final/
├── assets/
│   ├── music/
│   ├── fonts/
│
├── modules/
│   ├── scene_detector.py
│   ├── kill_detector.py
│   ├── clip_extractor.py
│   ├── editor.py
│
├── config.py
├── utils.py
└── main.py

---

## 🧩 MODULE REQUIREMENTS

### 1. scene_detector.py

* Use PySceneDetect
* Detect scenes using ContentDetector
* Return list of (start_time, end_time)

---

### 2. kill_detector.py

#### Responsibilities:

* Process video frames
* Crop kill feed region (top-right)
* Apply preprocessing:

  * grayscale
  * thresholding
* Run OCR using pytesseract

#### Implement:

* extract_kill_text(frame)
* is_kill_event(prev_text, current_text)

#### Rules:

* Trigger event when:

  * text changes significantly
  * AND contains keywords like:
    ["killed", "headshot", "vandal", "phantom"]

* Add basic noise filtering

---

### 3. clip_extractor.py

* Use MoviePy
* Function:
  extract_clip(video_path, timestamp, output_path)

#### Behavior:

* Extract:

  * 3 seconds before event
  * 3 seconds after event
* Clamp within video duration

---

### 4. editor.py

#### Apply:

* Slight zoom (1.05–1.15x)
* Add text overlay:
  "CLUTCH 🔥" or "HEADSHOT 🎯"

#### Optional:

* Add background music (low volume)

#### Output:

* Export final edited clip

---

### 5. main.py

#### Responsibilities:

* Load video
* Iterate frames using OpenCV
* Sample every 0.3–0.5 seconds
* Run OCR detection
* Detect kill events
* Trigger clip extraction
* Pass clip to editor

#### Output:

* Save clips in:
  clips_final/

---

## ⚡ PERFORMANCE REQUIREMENTS

* Avoid processing every frame
* Use frame skipping (based on FPS)
* Resize frames before OCR for speed
* Avoid duplicate triggers using cooldown (2–3 sec)

---

## 🧠 LOGIC FLOW

1. Load video
2. Loop frames (interval-based)
3. Extract kill feed region
4. Run OCR
5. Compare with previous frame text
6. If kill detected:

   * Extract clip
   * Edit clip
   * Save output

---

## 🧪 EDGE CASES

* No OCR text → ignore
* Duplicate kills → merge or skip
* Very short videos → handle safely
* OCR noise → filter short/invalid strings

---

## 🧾 OUTPUT EXPECTATION

* Clean, modular Python files
* Each module independent
* Minimal hardcoding
* Use config file for parameters

---

## 🧠 CODING STYLE

* Use functions, not monolithic code
* Add comments where needed
* Use descriptive variable names
* Avoid unnecessary complexity

---

## 🚀 FINAL TASK

Generate:

1. All Python modules (complete code)
2. main.py that runs the full pipeline
3. config.py for tunable parameters

Ensure the system works end-to-end with a sample video path.

Do NOT skip any module.
Do NOT give pseudocode.
Write complete working code.
