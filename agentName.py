import os
import cv2
import easyocr
import difflib
import numpy as np
from ultralytics import YOLO

from config import MODEL_PATH, VIDEO_PATH, YOUR_NAME, CONF_THRESHOLD, SIMILARITY_THRESHOLD, COOLDOWN_TIME, WEAPON_ICONS_DIR, AGENT_ICONS_DIR

# ================= DEBUG CONFIG =================
DEBUG_MODE = False  # Set to False to run normally without pausing
EXPECTED_ROW_HEIGHT = 35
DEBUG_SLICER = False
# ================================================

reader = easyocr.Reader(['en'], gpu=True) 
model = YOLO(MODEL_PATH)

# --- TEMPLATE LOADING & CLEANING ---
def load_templates(directory, is_weapon=False):
    templates = {}
    if not os.path.exists(directory):
        print(f"⚠️ Warning: Directory {directory} not found!")
        return templates

    for filename in os.listdir(directory):
        if filename.endswith((".png", ".webp")):
            path = os.path.join(directory, filename)
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if img is None: continue
            
            name = filename.split('.')[0]
            if is_weapon:
                name = name.split('_')[0].capitalize()
            else:
                name = name.split('-')[-1].replace('agent', '').capitalize()
                name = name.replace('valorant', '').replace('icon', '').strip('-').capitalize()
                
            templates[name] = img
    return templates

print("Loading templates...")
AGENT_TEMPLATES = load_templates(AGENT_ICONS_DIR, is_weapon=False)
WEAPON_TEMPLATES = load_templates(WEAPON_ICONS_DIR, is_weapon=True)
print(f"Loaded {len(AGENT_TEMPLATES)} Agents and {len(WEAPON_TEMPLATES)} Weapons.")


# --- CORE LOGIC ---
def get_similarity(str1, str2):
    return difflib.SequenceMatcher(None, str1, str2).ratio()

def find_best_match(crop_bgr, templates_dict, threshold=0.45, debug=False, debug_title="Match"):
    """Multi-Scale Template Matching with Visual Debugger."""
    if crop_bgr.size == 0 or not templates_dict:
        return "Unknown"
        
    if len(crop_bgr.shape) == 3:
        crop_gray = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2GRAY)
    else:
        crop_gray = crop_bgr
        
    ch, cw = crop_gray.shape[:2] 
    
    best_match = "Unknown"
    highest_val = threshold
    
    # Tracking variables for the Debugger
    best_loc = None
    best_template_img = None
    
    scales_to_test = [0.60, 0.70, 0.80, 0.90]
    
    for name, template in templates_dict.items():
        if len(template.shape) == 3:
            if template.shape[2] == 3:   
                template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            elif template.shape[2] == 4: 
                template = cv2.cvtColor(template, cv2.COLOR_BGRA2GRAY)
            elif template.shape[2] == 1: 
                template = template[:, :, 0]
        
        th, tw = template.shape[:2]
        
        for scale in scales_to_test:
            target_h = int(ch * scale)
            if target_h <= 10: continue 
            
            ratio = target_h / th
            target_w = int(tw * ratio)
            if target_w <= 10 or target_w > cw: continue 
            
            resized_template = cv2.resize(template, (target_w, target_h))
            
            res = cv2.matchTemplate(crop_gray, resized_template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(res)
            
            if max_val > highest_val:
                highest_val = max_val
                best_match = name
                best_loc = max_loc
                best_template_img = resized_template

    # ================= DEBUGGER VISUALIZER =================
    if debug:
        debug_disp = crop_bgr.copy()
        
        if best_match != "Unknown" and best_template_img is not None:
            # Draw a green box where the template matched
            th, tw = best_template_img.shape[:2]
            top_left = best_loc
            bottom_right = (top_left[0] + tw, top_left[1] + th)
            cv2.rectangle(debug_disp, top_left, bottom_right, (0, 255, 0), 1)
            
            # Print confidence score on the image
            text = f"{best_match}: {highest_val:.2f}"
            cv2.putText(debug_disp, text, (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)
            
            # Show the winning template in a separate window
            cv2.imshow(f"{debug_title} - Winning Template", best_template_img)
        else:
            cv2.putText(debug_disp, "NO MATCH", (2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)

        # Upscale the search area by 3x so you can actually see it
        debug_disp_large = cv2.resize(debug_disp, (0, 0), fx=3, fy=3)
        cv2.imshow(f"{debug_title} - Search Area", debug_disp_large)
        
        print(f"🛑 [DEBUG] Paused on {debug_title}. Found: {best_match} ({highest_val:.2f}). Press any key to continue...")
        cv2.waitKey(0) # Pauses the script until a key is pressed
        cv2.destroyAllWindows()
    # =======================================================

    return best_match

def process_video():
    cap = cv2.VideoCapture(VIDEO_PATH)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps / 2) 
    
    unique_kills = []
    frame_count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        if frame_count % frame_interval == 0:
            h, w, _ = frame.shape
            ui_crop = frame[0:int(h * 0.25), int(w * 0.65):w]
            results = model(ui_crop, verbose=False)

            # =========================================================
            # SLICER DEBUG VISUALIZER
            # =========================================================
            if DEBUG_SLICER and len(results[0].boxes) > 0:
                debug_canvas = ui_crop.copy()
                
                for box in results[0].boxes:
                    conf = float(box.conf[0])
                    if conf < CONF_THRESHOLD: continue

                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    box_h = y2 - y1
                    
                    # Math for slicing
                    num_rows = max(1, round(box_h / EXPECTED_ROW_HEIGHT))
                    slice_h = box_h // num_rows

                    # Draw the main YOLO Box (Green)
                    cv2.rectangle(debug_canvas, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(debug_canvas, f"Rows: {num_rows}", (x1, max(10, y1 - 5)), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)

                    # Draw the inner slice lines (Red)
                    for i in range(1, num_rows):
                        line_y = y1 + (i * slice_h)
                        cv2.line(debug_canvas, (x1, line_y), (x2, line_y), (0, 0, 255), 1)

                # Upscale by 3x so you can see it easily
                debug_large = cv2.resize(debug_canvas, (0, 0), fx=3, fy=3)
                cv2.imshow("Row Slicer Debugger", debug_large)
                
                print(f"🛑 [DEBUG] Frame {frame_count}. Press ANY KEY to advance (or 'q' to quit)...")
                key = cv2.waitKey(0) & 0xFF
                if key == ord('q'):
                    break
                cv2.destroyWindow("Row Slicer Debugger")
            # =========================================================

            # Now proceed with the actual extraction logic
            for box in results[0].boxes:
                if box.conf < CONF_THRESHOLD: continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                kill_box = ui_crop[max(0, y1-2):y2+2, max(0, x1-2):x2+2]
                bh, bw, _ = kill_box.shape
                
                num_rows = max(1, round(bh / EXPECTED_ROW_HEIGHT))
                slice_h = bh // num_rows

                # Loop through each horizontal slice
                for i in range(num_rows):
                    row_y1 = i * slice_h
                    row_y2 = (i + 1) * slice_h
                    if i == num_rows - 1: row_y2 = bh
                        
                    single_kill_box = kill_box[row_y1:row_y2, :]
                    sbh, sbw, _ = single_kill_box.shape
                    if sbh < 10 or sbw < 10: continue

                    # 1. KILLER CHECK 
                    killer_img = single_kill_box[:, 0:int(sbw * 0.45)]
                    k_results = reader.readtext(killer_img, detail=0)
                    k_text = "".join(e for e in " ".join(k_results).lower() if e.isalnum() or e.isspace())

                    if YOUR_NAME.lower() in k_text:
                        # 2. THE WIDE NET
                        middle_search_area = single_kill_box[:, int(sbw * 0.20):int(sbw * 0.80)]
                        weapon_name = ""
                        agent_name = ""
                        #weapon_name = find_best_match(middle_search_area, WEAPON_TEMPLATES, threshold=0.45)
                        #agent_name = find_best_match(middle_search_area, AGENT_TEMPLATES, threshold=0.40)
                        
                        # 3. VICTIM EXTRACTION
                        victim_img = single_kill_box[:, int(sbw * 0.55):sbw]
                        v_results = reader.readtext(victim_img, detail=0)
                        v_text = "".join(e for e in " ".join(v_results).lower() if e.isalnum() or e.isspace())

                        if v_text:
                            timestamp = frame_count / fps
                            is_duplicate = False

                            for kill in reversed(unique_kills):
                                if timestamp - kill['time'] > COOLDOWN_TIME: break
                                if get_similarity(v_text, kill['victim']) > SIMILARITY_THRESHOLD:
                                    is_duplicate = True
                                    break

                            if not is_duplicate:
                                unique_kills.append({
                                    "time": timestamp, 
                                    "victim": v_text,
                                    "agent": agent_name,
                                    "weapon": weapon_name
                                })
                                print(f"✅ [{timestamp:>5.1f}s] Killed {v_text.upper():<12} | As: {agent_name:<10} | Gun: {weapon_name}")

        frame_count += 1

    cap.release()
    cv2.destroyAllWindows()
    return unique_kills

if __name__ == "__main__":
    final_kills = process_video()
    
    print("\n" + "="*50)
    print(f"{'TIME':<8} | {'VICTIM':<15} | {'AGENT':<12} | {'WEAPON'}")
    print("="*50)
    for k in final_kills:
        print(f"{k['time']:>6.1f}s | {k['victim']:<15} | {k['agent']:<12} | {k['weapon']}")