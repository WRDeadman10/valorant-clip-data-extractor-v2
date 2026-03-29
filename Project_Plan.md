You are a senior Python + Computer Vision engineer.

I already have a working kill detection system for Valorant.

IMPORTANT CONTEXT:

* There is an existing script called `agentName.py` in the root of the project.
* It detects kills from gameplay videos using:

  * YOLO (kill feed detection)
  * EasyOCR (player name extraction)
  * Template matching (agent + weapon)
* It outputs timestamps of valid kills (only MY kills).

Your task is to EXTEND this system into a FULLY AUTOMATED YOUTUBE SHORTS GENERATOR.

---

🎯 GOAL

For every detected kill event:
Generate a SHORT-FORM VIDEO CLIP (YouTube Shorts format) with:

1. Hook (before kill)
2. Kill moment (with zoom effect)
3. Outro (after kill)
4. Seamless loop

---

📁 REQUIREMENTS

1. Create a new module:
   `video_editor.py`

2. Do NOT modify core detection logic inside `agentName.py`
   Instead:

   * Import its output (timestamps)
   * Build pipeline on top of it

---

🎬 CLIP GENERATION LOGIC

For each kill timestamp:

* Start: timestamp - 3 seconds
* End: timestamp + 3 seconds

Split into:

* Hook: first 1 second
* Main: full clip
* Outro: last 1 second (reversed for looping)

---

✨ EFFECTS TO IMPLEMENT

1. ZOOM EFFECT (critical)

   * Smooth zoom-in centered during kill moment
   * Use OpenCV or MoviePy frame transform

2. LOOP EFFECT

   * Reverse last part of clip
   * Append to end

3. VERTICAL FORMAT (9:16)

   * Crop center
   * Output resolution: 1080x1920

4. OPTIONAL TEXT HOOK
   Add text overlay at start:
   Example:

   * "WAIT FOR IT..."
   * "CLUTCH MOMENT"

---

⚙️ TECH STACK

* Python
* moviepy
* OpenCV

---

📦 OUTPUT

Save clips to:
`output_clips/`

Naming:
`kill_<timestamp>.mp4`

---

🧠 PERFORMANCE

* Avoid reloading video multiple times
* Efficient frame processing
* Handle multiple kills in one video

---

📁 FINAL STRUCTURE

* agentName.py (existing, do not break)
* video_editor.py (new)
* main.py (pipeline runner)

---

🧪 FINAL PIPELINE

main.py should:

1. Run kill detection (agentName.py)
2. Get timestamps
3. Pass timestamps to video_editor
4. Generate clips automatically

---

🎯 EXPECTED RESULT

Input:

* Full gameplay video

Output:

* Multiple short clips
* Each clip:

  * zoomed
  * loopable
  * vertical (Shorts ready)

---

IMPORTANT:
Write clean, modular, production-quality code.
Include comments and clear function structure.
Do not overwrite existing working logic.
