"""
Skeleton Drawer Module

Visualizes pose skeleton and annotations on video frames
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import mediapipe as mp

from src.utils.config import config
from src.utils.logger import get_logger
from src.pose_detection.mediapipe_detector import MediaPipePoseDetector

logger = get_logger(__name__)


class SkeletonDrawer:
    """
    Draws pose skeleton, angles, and feedback on frames
    """

    def __init__(self):
        """Initialize skeleton drawer"""
        # Load colors from config
        viz_config = config.visualization
        colors = viz_config.get('colors', {})

        self.colors = {
            'skeleton': tuple(colors.get('skeleton', [0, 255, 0])),
            'joints': tuple(colors.get('joints', [0, 0, 255])),
            'angles': tuple(colors.get('angles', [255, 255, 0])),
            'feedback': tuple(colors.get('feedback', [255, 255, 255])),
            'error': tuple(colors.get('error', [0, 0, 255]))
        }

        skeleton_config = viz_config.get('skeleton', {})
        self.line_thickness = skeleton_config.get('line_thickness', 2)
        self.joint_radius = skeleton_config.get('joint_radius', 5)
        self.show_angles = skeleton_config.get('show_angles', True)

        # MediaPipe connections
        self.mp_pose = mp.solutions.pose
        self.connections = self.mp_pose.POSE_CONNECTIONS

        logger.info("SkeletonDrawer initialized")

    def draw_skeleton(
        self,
        frame: np.ndarray,
        landmarks: List[Dict],
        show_angles: bool = None
    ) -> np.ndarray:
        """
        Draw skeleton on frame

        Args:
            frame: Input frame (BGR)
            landmarks: List of landmarks
            show_angles: Whether to show angles

        Returns:
            Frame with skeleton drawn
        """
        if show_angles is None:
            show_angles = self.show_angles

        frame_copy = frame.copy()
        height, width, _ = frame.shape

        # Draw connections
        for connection in self.connections:
            start_idx, end_idx = connection

            start_landmark = landmarks[start_idx]
            end_landmark = landmarks[end_idx]

            if start_landmark['visibility'] > 0.5 and end_landmark['visibility'] > 0.5:
                start_point = (
                    int(start_landmark['x'] * width),
                    int(start_landmark['y'] * height)
                )
                end_point = (
                    int(end_landmark['x'] * width),
                    int(end_landmark['y'] * height)
                )

                cv2.line(
                    frame_copy,
                    start_point,
                    end_point,
                    self.colors['skeleton'],
                    self.line_thickness
                )

        # Draw joints
        for landmark in landmarks:
            if landmark['visibility'] > 0.5:
                center = (
                    int(landmark['x'] * width),
                    int(landmark['y'] * height)
                )

                cv2.circle(
                    frame_copy,
                    center,
                    self.joint_radius,
                    self.colors['joints'],
                    -1
                )

        # Draw angles if requested
        if show_angles:
            frame_copy = self.draw_key_angles(frame_copy, landmarks)

        return frame_copy

    def draw_key_angles(
        self,
        frame: np.ndarray,
        landmarks: List[Dict]
    ) -> np.ndarray:
        """
        Draw key angles on frame

        Args:
            frame: Input frame
            landmarks: List of landmarks

        Returns:
            Frame with angles drawn
        """
        height, width, _ = frame.shape

        # Draw knee angles
        for side, indices in [
            ('L', [MediaPipePoseDetector.LEFT_HIP, MediaPipePoseDetector.LEFT_KNEE, MediaPipePoseDetector.LEFT_ANKLE]),
            ('R', [MediaPipePoseDetector.RIGHT_HIP, MediaPipePoseDetector.RIGHT_KNEE, MediaPipePoseDetector.RIGHT_ANKLE])
        ]:
            hip, knee, ankle = [landmarks[i] for i in indices]

            if all(lm['visibility'] > 0.5 for lm in [hip, knee, ankle]):
                # Calculate angle
                from src.utils.geometry import calculate_angle
                angle = calculate_angle(hip, knee, ankle)
                knee_flex = 180 - angle

                # Draw angle text
                knee_pos = (
                    int(knee['x'] * width) + 10,
                    int(knee['y'] * height)
                )

                cv2.putText(
                    frame,
                    f"{side}: {knee_flex:.0f}°",
                    knee_pos,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    self.colors['angles'],
                    2
                )

        return frame

    def add_feedback_panel(
        self,
        frame: np.ndarray,
        feedbacks: List[str],
        score: float = None,
        position: str = 'top'
    ) -> np.ndarray:
        """
        Add feedback text panel to frame

        Args:
            frame: Input frame
            feedbacks: List of feedback messages
            score: Optional score to display
            position: 'top' or 'bottom'

        Returns:
            Frame with feedback panel
        """
        frame_copy = frame.copy()
        height, width, _ = frame.shape

        # Panel dimensions
        panel_height = 30 + len(feedbacks) * 35
        panel_width = width

        # Create semi-transparent overlay
        overlay = frame_copy.copy()

        if position == 'top':
            y_start = 0
            y_end = panel_height
        else:
            y_start = height - panel_height
            y_end = height

        cv2.rectangle(
            overlay,
            (0, y_start),
            (panel_width, y_end),
            (0, 0, 0),
            -1
        )

        # Blend overlay
        alpha = 0.7
        frame_copy = cv2.addWeighted(overlay, alpha, frame_copy, 1 - alpha, 0)

        # Add score if provided
        y_offset = y_start + 30

        if score is not None:
            score_text = f"Score: {score:.1f}/100"
            cv2.putText(
                frame_copy,
                score_text,
                (20, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                self.colors['feedback'],
                2
            )
            y_offset += 35

        # Add feedbacks
        for feedback in feedbacks:
            cv2.putText(
                frame_copy,
                feedback,
                (20, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                self.colors['feedback'],
                1
            )
            y_offset += 35

        return frame_copy

    def add_score_overlay(
        self,
        frame: np.ndarray,
        score: float,
        grade: str,
        position: Tuple[int, int] = (20, 50)
    ) -> np.ndarray:
        """
        Add score overlay to frame

        Args:
            frame: Input frame
            score: Numeric score
            grade: Letter grade
            position: Position for overlay

        Returns:
            Frame with score overlay
        """
        frame_copy = frame.copy()

        # Determine color based on score
        if score >= 90:
            color = (0, 255, 0)  # Green
        elif score >= 70:
            color = (0, 255, 255)  # Yellow
        else:
            color = (0, 0, 255)  # Red

        # Draw score
        score_text = f"{score:.1f}"
        grade_text = f"Grade: {grade}"

        cv2.putText(
            frame_copy,
            score_text,
            position,
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            color,
            3
        )

        cv2.putText(
            frame_copy,
            grade_text,
            (position[0], position[1] + 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        return frame_copy

    def create_annotated_video(
        self,
        input_path: str,
        output_path: str,
        all_detections: List[Dict],
        analysis_results: Dict = None,
        show_feedback: bool = True
    ):
        """
        Create annotated video with skeleton and feedback

        Args:
            input_path: Input video path
            output_path: Output video path
            all_detections: List of all detections
            analysis_results: Optional analysis results
            show_feedback: Whether to show feedback
        """
        cap = cv2.VideoCapture(input_path)

        if not cap.isOpened():
            raise ValueError(f"Could not open video: {input_path}")

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        frame_count = 0

        logger.info(f"Creating annotated video: {output_path}")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Get detection for this frame
            if frame_count < len(all_detections):
                detection = all_detections[frame_count]

                if detection['pose_detected']:
                    # Draw skeleton
                    frame = self.draw_skeleton(
                        frame,
                        detection['landmarks'],
                        show_angles=True
                    )

                    # Add score overlay if available
                    if analysis_results and 'global_score' in analysis_results:
                        frame = self.add_score_overlay(
                            frame,
                            analysis_results['global_score'],
                            analysis_results.get('grade', 'N/A')
                        )

            out.write(frame)
            frame_count += 1

        cap.release()
        out.release()

        logger.info(f"Annotated video created: {frame_count} frames processed")

    def draw_trajectory(
        self,
        frame: np.ndarray,
        trajectory: List[Dict],
        color: Tuple[int, int, int] = None
    ) -> np.ndarray:
        """
        Draw trajectory path on frame

        Args:
            frame: Input frame
            trajectory: List of trajectory points with x, y
            color: Line color

        Returns:
            Frame with trajectory
        """
        if color is None:
            color = self.colors['skeleton']

        frame_copy = frame.copy()
        height, width, _ = frame.shape

        if len(trajectory) < 2:
            return frame_copy

        # Draw lines connecting trajectory points
        for i in range(1, len(trajectory)):
            prev_point = trajectory[i - 1]
            curr_point = trajectory[i]

            if prev_point.get('visibility', 1.0) > 0.5 and curr_point.get('visibility', 1.0) > 0.5:
                start = (
                    int(prev_point['x'] * width),
                    int(prev_point['y'] * height)
                )
                end = (
                    int(curr_point['x'] * width),
                    int(curr_point['y'] * height)
                )

                cv2.line(
                    frame_copy,
                    start,
                    end,
                    color,
                    2
                )

        return frame_copy
