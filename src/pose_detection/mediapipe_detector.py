"""
MediaPipe Pose Detection Module

Detects 33 body keypoints using Google's MediaPipe Pose model
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from tqdm import tqdm

from src.utils.logger import get_logger
from src.utils.config import config

logger = get_logger(__name__)


class MediaPipePoseDetector:
    """
    MediaPipe Pose detector for golf swing analysis

    Detects 33 keypoints:
    0: nose, 1-2: eyes, 3-4: ears
    11-12: shoulders, 13-14: elbows, 15-16: wrists
    23-24: hips, 25-26: knees, 27-28: ankles
    Plus additional body landmarks
    """

    # MediaPipe landmark indices
    NOSE = 0
    LEFT_EYE_INNER = 1
    LEFT_EYE = 2
    LEFT_EYE_OUTER = 3
    RIGHT_EYE_INNER = 4
    RIGHT_EYE = 5
    RIGHT_EYE_OUTER = 6
    LEFT_EAR = 7
    RIGHT_EAR = 8
    MOUTH_LEFT = 9
    MOUTH_RIGHT = 10
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_PINKY = 17
    RIGHT_PINKY = 18
    LEFT_INDEX = 19
    RIGHT_INDEX = 20
    LEFT_THUMB = 21
    RIGHT_THUMB = 22
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28
    LEFT_HEEL = 29
    RIGHT_HEEL = 30
    LEFT_FOOT_INDEX = 31
    RIGHT_FOOT_INDEX = 32

    def __init__(
        self,
        static_image_mode: bool = None,
        model_complexity: int = None,
        min_detection_confidence: float = None,
        min_tracking_confidence: float = None,
        smooth_landmarks: bool = None
    ):
        """
        Initialize MediaPipe Pose detector

        Args:
            static_image_mode: Process each image independently
            model_complexity: 0=Lite, 1=Full (recommended), 2=Heavy
            min_detection_confidence: Minimum detection confidence [0.0, 1.0]
            min_tracking_confidence: Minimum tracking confidence [0.0, 1.0]
            smooth_landmarks: Enable landmark smoothing
        """
        # Load from config if not provided
        mp_config = config.mediapipe

        self.static_image_mode = static_image_mode if static_image_mode is not None else mp_config.get('static_image_mode', False)
        self.model_complexity = model_complexity if model_complexity is not None else mp_config.get('model_complexity', 1)
        self.min_detection_confidence = min_detection_confidence if min_detection_confidence is not None else mp_config.get('min_detection_confidence', 0.5)
        self.min_tracking_confidence = min_tracking_confidence if min_tracking_confidence is not None else mp_config.get('min_tracking_confidence', 0.5)
        self.smooth_landmarks = smooth_landmarks if smooth_landmarks is not None else mp_config.get('smooth_landmarks', True)

        # Initialize MediaPipe Pose
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

        self.pose = self.mp_pose.Pose(
            static_image_mode=self.static_image_mode,
            model_complexity=self.model_complexity,
            smooth_landmarks=self.smooth_landmarks,
            min_detection_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence
        )

        logger.info(f"MediaPipe Pose initialized with complexity={self.model_complexity}")

    def detect_pose(self, frame: np.ndarray) -> Dict:
        """
        Detect pose in a single frame

        Args:
            frame: Input image (BGR format from OpenCV)

        Returns:
            Dictionary containing:
            - pose_detected: bool
            - landmarks: List of 33 landmarks with x, y, z, visibility
            - world_landmarks: 3D world coordinates
            - timestamp: Processing timestamp
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process frame
        results = self.pose.process(rgb_frame)

        if not results.pose_landmarks:
            return {
                'pose_detected': False,
                'landmarks': None,
                'world_landmarks': None
            }

        # Extract landmarks
        landmarks = []
        for landmark in results.pose_landmarks.landmark:
            landmarks.append({
                'x': float(landmark.x),
                'y': float(landmark.y),
                'z': float(landmark.z),
                'visibility': float(landmark.visibility)
            })

        # Extract world landmarks (3D coordinates in meters)
        world_landmarks = []
        if results.pose_world_landmarks:
            for landmark in results.pose_world_landmarks.landmark:
                world_landmarks.append({
                    'x': float(landmark.x),
                    'y': float(landmark.y),
                    'z': float(landmark.z),
                    'visibility': float(landmark.visibility)
                })

        return {
            'pose_detected': True,
            'landmarks': landmarks,
            'world_landmarks': world_landmarks,
            'raw_landmarks': results.pose_landmarks
        }

    def detect_pose_video(
        self,
        video_path: str,
        output_video_path: Optional[str] = None,
        draw_skeleton: bool = True,
        progress_bar: bool = True
    ) -> List[Dict]:
        """
        Detect pose for all frames in a video

        Args:
            video_path: Path to input video
            output_video_path: Optional path to save annotated video
            draw_skeleton: Draw skeleton on output video
            progress_bar: Show progress bar

        Returns:
            List of detection results for each frame
        """
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")

        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        logger.info(f"Processing video: {width}x{height} @ {fps}fps, {total_frames} frames")

        # Setup output video writer
        out = None
        if output_video_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

        all_detections = []
        frame_count = 0

        # Progress bar
        pbar = tqdm(total=total_frames, desc="Detecting poses") if progress_bar else None

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Detect pose
            detection = self.detect_pose(frame)
            detection['frame_number'] = frame_count
            detection['timestamp'] = frame_count / fps
            all_detections.append(detection)

            # Draw skeleton if output video requested
            if output_video_path and draw_skeleton and detection['pose_detected']:
                frame = self.draw_skeleton_on_frame(
                    frame,
                    detection['raw_landmarks']
                )

            if out:
                out.write(frame)

            frame_count += 1
            if pbar:
                pbar.update(1)

        cap.release()
        if out:
            out.release()
        if pbar:
            pbar.close()

        logger.info(f"Processed {frame_count} frames, detected poses in {sum(1 for d in all_detections if d['pose_detected'])} frames")

        return all_detections

    def draw_skeleton_on_frame(
        self,
        frame: np.ndarray,
        pose_landmarks
    ) -> np.ndarray:
        """
        Draw skeleton on frame using MediaPipe's drawing utilities

        Args:
            frame: Input frame
            pose_landmarks: MediaPipe pose landmarks

        Returns:
            Frame with skeleton drawn
        """
        # Draw landmarks
        self.mp_drawing.draw_landmarks(
            frame,
            pose_landmarks,
            self.mp_pose.POSE_CONNECTIONS,
            landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
        )

        return frame

    def get_landmark(
        self,
        landmarks: List[Dict],
        landmark_index: int
    ) -> Optional[Dict]:
        """
        Get specific landmark by index

        Args:
            landmarks: List of all landmarks
            landmark_index: Index of desired landmark

        Returns:
            Landmark dict or None
        """
        if not landmarks or landmark_index >= len(landmarks):
            return None

        return landmarks[landmark_index]

    def get_landmark_position(
        self,
        landmarks: List[Dict],
        landmark_index: int,
        image_width: int,
        image_height: int
    ) -> Optional[Tuple[int, int]]:
        """
        Get landmark position in pixel coordinates

        Args:
            landmarks: List of all landmarks
            landmark_index: Index of desired landmark
            image_width: Image width in pixels
            image_height: Image height in pixels

        Returns:
            (x, y) pixel coordinates or None
        """
        landmark = self.get_landmark(landmarks, landmark_index)

        if not landmark or landmark['visibility'] < 0.5:
            return None

        x = int(landmark['x'] * image_width)
        y = int(landmark['y'] * image_height)

        return (x, y)

    def is_pose_visible(
        self,
        landmarks: List[Dict],
        min_visibility: float = 0.5,
        key_landmarks: List[int] = None
    ) -> bool:
        """
        Check if pose is sufficiently visible

        Args:
            landmarks: List of landmarks
            min_visibility: Minimum visibility threshold
            key_landmarks: List of key landmark indices to check

        Returns:
            True if pose is visible enough
        """
        if not landmarks:
            return False

        if key_landmarks is None:
            # Check key body landmarks
            key_landmarks = [
                self.LEFT_SHOULDER, self.RIGHT_SHOULDER,
                self.LEFT_HIP, self.RIGHT_HIP,
                self.LEFT_KNEE, self.RIGHT_KNEE
            ]

        visible_count = 0
        for idx in key_landmarks:
            if landmarks[idx]['visibility'] >= min_visibility:
                visible_count += 1

        # At least 80% of key landmarks should be visible
        return visible_count >= len(key_landmarks) * 0.8

    def close(self):
        """Release resources"""
        if self.pose:
            self.pose.close()
        logger.info("MediaPipe Pose detector closed")

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
