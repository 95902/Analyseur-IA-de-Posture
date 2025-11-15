"""
Video Capture Module

Handles video input from files and webcam
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Callable

from src.utils.logger import get_logger
from src.utils.video_utils import get_video_info, validate_video_file

logger = get_logger(__name__)


class VideoCapture:
    """
    Video capture from file or webcam
    """

    def __init__(self, source: str = "0"):
        """
        Initialize video capture

        Args:
            source: Video file path or camera index (e.g., "0" for webcam)
        """
        self.source = source
        self.cap = None
        self.is_camera = source.isdigit()

        self._open_capture()

    def _open_capture(self):
        """Open video capture source"""
        if self.is_camera:
            self.cap = cv2.VideoCapture(int(self.source))
            logger.info(f"Opened camera: {self.source}")
        else:
            # Validate file first
            is_valid, message = validate_video_file(self.source)
            if not is_valid:
                raise ValueError(f"Invalid video file: {message}")

            self.cap = cv2.VideoCapture(self.source)
            logger.info(f"Opened video file: {self.source}")

        if not self.cap.isOpened():
            raise ValueError(f"Could not open video source: {self.source}")

    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read next frame

        Returns:
            Frame as numpy array or None if no more frames
        """
        if not self.cap or not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()

        if not ret:
            return None

        return frame

    def read_all_frames(
        self,
        frame_callback: Optional[Callable] = None,
        max_frames: Optional[int] = None
    ) -> list:
        """
        Read all frames from video

        Args:
            frame_callback: Optional callback function for each frame
            max_frames: Maximum number of frames to read

        Returns:
            List of frames
        """
        frames = []
        frame_count = 0

        while True:
            frame = self.read_frame()

            if frame is None:
                break

            frames.append(frame)

            if frame_callback:
                frame_callback(frame, frame_count)

            frame_count += 1

            if max_frames and frame_count >= max_frames:
                break

        logger.info(f"Read {frame_count} frames from {self.source}")

        return frames

    def get_properties(self) -> dict:
        """
        Get video properties

        Returns:
            Dictionary with video properties
        """
        if not self.cap or not self.cap.isOpened():
            return {}

        return {
            'width': int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': int(self.cap.get(cv2.CAP_PROP_FPS)),
            'frame_count': int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'is_camera': self.is_camera
        }

    def release(self):
        """Release video capture"""
        if self.cap:
            self.cap.release()
            logger.info(f"Released video capture: {self.source}")

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()
