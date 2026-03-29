import os
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from moviepy import CompositeVideoClip, TextClip, VideoFileClip, concatenate_videoclips, vfx

from config import (
    CLIP_POST_DURATION_SECONDS,
    CLIP_PRE_DURATION_SECONDS,
    ENABLE_HOOK_TEXT,
    HOOK_DURATION_SECONDS,
    HOOK_TEXT_OPTIONS,
    OUTPUT_AUDIO_CODEC,
    OUTPUT_CLIPS_DIR,
    OUTPUT_FPS_FALLBACK,
    OUTPUT_FRAME_HEIGHT,
    OUTPUT_FRAME_WIDTH,
    OUTPUT_VIDEO_CODEC,
    OUTRO_DURATION_SECONDS,
    ZOOM_EFFECT_WINDOW_SECONDS,
    ZOOM_MAX_SCALE,
)
from utils import clamp_numeric_value, ensure_directory_exists, format_timestamp_for_filename, select_cyclic_text

KillEvent = Dict[str, Any]
Size = Tuple[int, int]


def _calculate_zoom_scale(clip_time: float, kill_time: float, max_scale: float, effect_window: float) -> float:
    if effect_window <= 0.0:
        return 1.0

    normalized_distance = min(abs(clip_time - kill_time) / effect_window, 1.0)
    eased_progress = 1.0 - (normalized_distance * normalized_distance * (3.0 - (2.0 * normalized_distance)))
    return 1.0 + ((max_scale - 1.0) * eased_progress)


def _calculate_crop_dimensions(frame_width: int, frame_height: int, target_width: int, target_height: int, zoom_scale: float) -> Tuple[int, int]:
    source_aspect_ratio = float(frame_width) / float(frame_height)
    target_aspect_ratio = float(target_width) / float(target_height)

    if source_aspect_ratio > target_aspect_ratio:
        base_crop_height = frame_height
        base_crop_width = int(round(frame_height * target_aspect_ratio))
    else:
        base_crop_width = frame_width
        base_crop_height = int(round(frame_width / target_aspect_ratio))

    crop_width = max(2, int(round(base_crop_width / zoom_scale)))
    crop_height = max(2, int(round(base_crop_height / zoom_scale)))
    return crop_width, crop_height


def _crop_and_resize_frame(frame: np.ndarray, output_size: Size, kill_time_in_clip: float, current_time: float) -> np.ndarray:
    output_width, output_height = output_size
    frame_height, frame_width = frame.shape[:2]
    current_zoom = _calculate_zoom_scale(
        clip_time=current_time,
        kill_time=kill_time_in_clip,
        max_scale=ZOOM_MAX_SCALE,
        effect_window=ZOOM_EFFECT_WINDOW_SECONDS,
    )

    crop_width, crop_height = _calculate_crop_dimensions(
        frame_width=frame_width,
        frame_height=frame_height,
        target_width=output_width,
        target_height=output_height,
        zoom_scale=current_zoom,
    )

    center_x = frame_width // 2
    center_y = frame_height // 2

    x1 = max(0, center_x - (crop_width // 2))
    y1 = max(0, center_y - (crop_height // 2))
    x2 = min(frame_width, x1 + crop_width)
    y2 = min(frame_height, y1 + crop_height)

    if x2 - x1 < crop_width:
        x1 = max(0, x2 - crop_width)

    if y2 - y1 < crop_height:
        y1 = max(0, y2 - crop_height)

    cropped_frame = frame[y1:y2, x1:x2]
    resized_frame = cv2.resize(cropped_frame, (output_width, output_height), interpolation=cv2.INTER_LINEAR)
    return resized_frame


def _apply_vertical_zoom_effect(clip: VideoFileClip, output_size: Size, kill_time_in_clip: float) -> VideoFileClip:
    def transform_frame(get_frame: Any, time_value: float) -> np.ndarray:
        current_frame = get_frame(time_value)
        return _crop_and_resize_frame(current_frame, output_size, kill_time_in_clip, time_value)

    return clip.transform(transform_frame, apply_to=["mask"])


def _create_hook_overlay(clip_size: Size, hook_text: str, clip_duration: float) -> Optional[TextClip]:
    if not hook_text:
        return None

    hook_duration = min(HOOK_DURATION_SECONDS, clip_duration)
    if hook_duration <= 0.0:
        return None

    text_clip = TextClip(
        text=hook_text,
        font_size=84,
        color="white",
        stroke_color="black",
        stroke_width=4,
        method="caption",
        size=(clip_size[0] - 120, None),
        text_align="center",
        duration=hook_duration,
    )
    return text_clip.with_position(("center", int(clip_size[1] * 0.12))).with_start(0.0).with_duration(hook_duration)


def _build_output_path(output_directory: str, timestamp_seconds: float, existing_paths: Dict[str, int]) -> str:
    base_name = "kill_{0}".format(format_timestamp_for_filename(timestamp_seconds))
    duplicate_count = existing_paths.get(base_name, 0)
    existing_paths[base_name] = duplicate_count + 1

    if duplicate_count == 0:
        return os.path.join(output_directory, "{0}.mp4".format(base_name))

    return os.path.join(output_directory, "{0}_{1}.mp4".format(base_name, duplicate_count + 1))


def _build_clip_segment(source_clip: VideoFileClip, kill_time_seconds: float) -> Tuple[VideoFileClip, float]:
    clip_start = clamp_numeric_value(
        kill_time_seconds - CLIP_PRE_DURATION_SECONDS,
        0.0,
        source_clip.duration,
    )
    clip_end = clamp_numeric_value(
        kill_time_seconds + CLIP_POST_DURATION_SECONDS,
        0.0,
        source_clip.duration,
    )

    if clip_end <= clip_start:
        clip_end = min(source_clip.duration, clip_start + 0.25)

    clip = source_clip.subclipped(clip_start, clip_end)
    kill_time_in_clip = clamp_numeric_value(kill_time_seconds - clip_start, 0.0, clip.duration)
    return clip, kill_time_in_clip


def _append_loop_outro(clip: VideoFileClip) -> VideoFileClip:
    outro_start = max(0.0, clip.duration - OUTRO_DURATION_SECONDS)
    outro_clip = clip.subclipped(outro_start, clip.duration)
    reversed_outro = outro_clip.with_effects([vfx.TimeMirror()]).without_audio()
    return concatenate_videoclips([clip, reversed_outro], method="compose")


def _compose_clip(clip: VideoFileClip, hook_text: str) -> VideoFileClip:
    clips_to_compose: List[Any] = [clip]
    hook_overlay = _create_hook_overlay(clip.size, hook_text, clip.duration)
    if hook_overlay is not None:
        clips_to_compose.append(hook_overlay)
    return CompositeVideoClip(clips_to_compose, size=clip.size)


def generate_clips(
    video_path: str,
    kill_events: List[KillEvent],
    output_directory: str = OUTPUT_CLIPS_DIR,
    include_hook_text: bool = ENABLE_HOOK_TEXT,
) -> List[str]:
    ensure_directory_exists(output_directory)

    if not kill_events:
        return []

    created_paths: List[str] = []
    used_names: Dict[str, int] = {}

    with VideoFileClip(video_path) as source_clip:
        source_fps = int(round(source_clip.fps)) if source_clip.fps is not None else OUTPUT_FPS_FALLBACK
        output_size = (OUTPUT_FRAME_WIDTH, OUTPUT_FRAME_HEIGHT)

        for index, kill_event in enumerate(kill_events):
            kill_time_seconds = float(kill_event["time"])
            source_segment, kill_time_in_clip = _build_clip_segment(source_clip, kill_time_seconds)
            processed_clip = _apply_vertical_zoom_effect(source_segment, output_size, kill_time_in_clip)
            loopable_clip = _append_loop_outro(processed_clip)

            hook_text = ""
            if include_hook_text:
                hook_text = select_cyclic_text(HOOK_TEXT_OPTIONS, index)

            final_clip = _compose_clip(loopable_clip, hook_text)
            output_path = _build_output_path(output_directory, kill_time_seconds, used_names)

            try:
                final_clip.write_videofile(
                    output_path,
                    codec=OUTPUT_VIDEO_CODEC,
                    fps=source_fps,
                    audio=False,
                    logger=None,
                )
            finally:
                final_clip.close()
                loopable_clip.close()
                processed_clip.close()
                source_segment.close()

            created_paths.append(output_path)

    return created_paths
