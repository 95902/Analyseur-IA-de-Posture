"""
Video processing utilities
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from src.utils.logger import get_logger

logger = get_logger(__name__)


def get_video_info(video_path: str) -> dict:
    """
    Get video metadata

    Args:
        video_path: Path to video file

    Returns:
        Dictionary with video information
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    info = {
        'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'fps': int(cap.get(cv2.CAP_PROP_FPS)),
        'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / int(cap.get(cv2.CAP_PROP_FPS)),
        'codec': int(cap.get(cv2.CAP_PROP_FOURCC))
    }

    cap.release()

    logger.info(f"Video info: {info}")
    return info


def resize_video(
    input_path: str,
    output_path: str,
    target_width: int = 640,
    target_height: int = 480
):
    """
    Resize video to target dimensions

    Args:
        input_path: Input video path
        output_path: Output video path
        target_width: Target width
        target_height: Target height
    """
    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise ValueError(f"Could not open video: {input_path}")

    fps = int(cap.get(cv2.CAP_PROP_FPS))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')

    out = cv2.VideoWriter(output_path, fourcc, fps, (target_width, target_height))

    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        resized = cv2.resize(frame, (target_width, target_height))
        out.write(resized)
        frame_count += 1

    cap.release()
    out.release()

    logger.info(f"Resized {frame_count} frames to {target_width}x{target_height}")


def extract_frames(
    video_path: str,
    output_dir: str,
    frame_skip: int = 1,
    max_frames: Optional[int] = None
) -> list:
    """
    Extract frames from video

    Args:
        video_path: Path to video file
        output_dir: Directory to save frames
        frame_skip: Extract every Nth frame
        max_frames: Maximum number of frames to extract

    Returns:
        List of saved frame paths
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    frame_paths = []
    frame_count = 0
    saved_count = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % frame_skip == 0:
            frame_filename = output_path / f"frame_{saved_count:06d}.jpg"
            cv2.imwrite(str(frame_filename), frame)
            frame_paths.append(str(frame_filename))
            saved_count += 1

            if max_frames and saved_count >= max_frames:
                break

        frame_count += 1

    cap.release()

    logger.info(f"Extracted {saved_count} frames from {frame_count} total frames")
    return frame_paths


def combine_videos_side_by_side(
    video1_path: str,
    video2_path: str,
    output_path: str,
    label1: str = "Video 1",
    label2: str = "Video 2"
):
    """
    Combine two videos side by side

    Args:
        video1_path: First video path
        video2_path: Second video path
        output_path: Output video path
        label1: Label for first video
        label2: Label for second video
    """
    cap1 = cv2.VideoCapture(video1_path)
    cap2 = cv2.VideoCapture(video2_path)

    if not cap1.isOpened() or not cap2.isOpened():
        raise ValueError("Could not open one or both videos")

    # Get properties
    width = int(cap1.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap1.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap1.get(cv2.CAP_PROP_FPS))

    # Create output video
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width * 2, height))

    frame_count = 0
    while True:
        ret1, frame1 = cap1.read()
        ret2, frame2 = cap2.read()

        if not ret1 or not ret2:
            break

        # Resize frame2 to match frame1
        frame2 = cv2.resize(frame2, (width, height))

        # Add labels
        cv2.putText(
            frame1,
            label1,
            (50, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame2,
            label2,
            (50, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 0, 0),
            2
        )

        # Combine horizontally
        combined = np.hstack((frame1, frame2))
        out.write(combined)
        frame_count += 1

    cap1.release()
    cap2.release()
    out.release()

    logger.info(f"Combined {frame_count} frames side by side")


def add_text_overlay(
    frame: np.ndarray,
    text: str,
    position: Tuple[int, int] = (50, 50),
    font_scale: float = 1.0,
    color: Tuple[int, int, int] = (255, 255, 255),
    thickness: int = 2
) -> np.ndarray:
    """
    Add text overlay to frame

    Args:
        frame: Input frame
        text: Text to add
        position: Text position (x, y)
        font_scale: Font scale
        color: Text color (B, G, R)
        thickness: Text thickness

    Returns:
        Frame with text overlay
    """
    frame_copy = frame.copy()

    # Add background rectangle for better readability
    (text_width, text_height), _ = cv2.getTextSize(
        text,
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        thickness
    )

    cv2.rectangle(
        frame_copy,
        (position[0] - 10, position[1] - text_height - 10),
        (position[0] + text_width + 10, position[1] + 10),
        (0, 0, 0),
        -1
    )

    # Add text
    cv2.putText(
        frame_copy,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        color,
        thickness
    )

    return frame_copy


def create_progress_bar(
    frame: np.ndarray,
    progress: float,
    position: Tuple[int, int] = (50, 400),
    width: int = 300,
    height: int = 20
) -> np.ndarray:
    """
    Add progress bar to frame

    Args:
        frame: Input frame
        progress: Progress value (0.0 to 1.0)
        position: Bar position (x, y)
        width: Bar width
        height: Bar height

    Returns:
        Frame with progress bar
    """
    frame_copy = frame.copy()

    # Draw background
    cv2.rectangle(
        frame_copy,
        position,
        (position[0] + width, position[1] + height),
        (100, 100, 100),
        -1
    )

    # Draw progress
    progress_width = int(width * progress)
    cv2.rectangle(
        frame_copy,
        position,
        (position[0] + progress_width, position[1] + height),
        (0, 255, 0),
        -1
    )

    # Draw border
    cv2.rectangle(
        frame_copy,
        position,
        (position[0] + width, position[1] + height),
        (255, 255, 255),
        2
    )

    return frame_copy


def validate_video_file(
    video_path: str,
    max_size_mb: int = 100,
    max_duration_sec: int = 30,
    supported_formats: list = None
) -> Tuple[bool, str]:
    """
    Validate video file

    Args:
        video_path: Path to video file
        max_size_mb: Maximum file size in MB
        max_duration_sec: Maximum duration in seconds
        supported_formats: List of supported formats

    Returns:
        Tuple of (is_valid, error_message)
    """
    if supported_formats is None:
        supported_formats = ['mp4', 'avi', 'mov', 'mkv']

    path = Path(video_path)

    # Check if file exists
    if not path.exists():
        return False, "File does not exist"

    # Check format
    if path.suffix[1:].lower() not in supported_formats:
        return False, f"Unsupported format. Supported: {', '.join(supported_formats)}"

    # Check file size
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > max_size_mb:
        return False, f"File too large ({size_mb:.1f}MB). Maximum: {max_size_mb}MB"

    # Check duration
    try:
        info = get_video_info(video_path)
        if info['duration'] > max_duration_sec:
            return False, f"Video too long ({info['duration']:.1f}s). Maximum: {max_duration_sec}s"
    except Exception as e:
        return False, f"Could not read video: {str(e)}"

    return True, "Valid"
