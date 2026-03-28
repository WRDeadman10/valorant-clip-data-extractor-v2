import os
from scenedetect import VideoManager, SceneManager, ContentDetector
from scenedetect.scene_manager import SceneList

def detect_scenes(video_path: str) -> list:
    """Detect scenes in a video and return a list of scene ranges as start/end tuples in seconds."""
    
    # Ensure the video file exists
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"The video file {video_path} does not exist.")
    
    # Initialize video manager with the given video path
    video_manager = VideoManager([video_path])
    scene_manager = SceneManager()
    
    # Add ContentDetector to the scene manager
    scene_manager.add_detector(ContentDetector())
    
    # Process video and detect scenes
    base_timecode = video_manager.get_base_timecode()
    video_manager.set_downscale_factor(2)
    video_manager.start()
    
    scene_manager.detect_scenes(frame_source=video_manager)
    
    # Get the list of detected scenes
    scene_list = scene_manager.get_scene_list(base_timecode)
    
    # Convert SceneList to a list of start/end tuples in seconds
    scene_ranges = [(scene[0].get_seconds(), scene[1].get_seconds()) for scene in scene_list]
    
    return scene_ranges
