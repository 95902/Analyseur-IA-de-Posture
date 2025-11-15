"""
Angle Calculator Module

Calculates various angles for golf posture and swing analysis
"""

import numpy as np
from typing import List, Dict, Tuple, Optional

from src.utils.geometry import (
    calculate_angle,
    calculate_angle_from_vertical,
    calculate_horizontal_angle,
    calculate_center_point,
    calculate_distance
)
from src.pose_detection.mediapipe_detector import MediaPipePoseDetector
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AngleCalculator:
    """
    Calculates angles for golf swing analysis
    """

    def __init__(self):
        """Initialize angle calculator"""
        # MediaPipe landmark indices
        self.NOSE = MediaPipePoseDetector.NOSE
        self.LEFT_SHOULDER = MediaPipePoseDetector.LEFT_SHOULDER
        self.RIGHT_SHOULDER = MediaPipePoseDetector.RIGHT_SHOULDER
        self.LEFT_ELBOW = MediaPipePoseDetector.LEFT_ELBOW
        self.RIGHT_ELBOW = MediaPipePoseDetector.RIGHT_ELBOW
        self.LEFT_WRIST = MediaPipePoseDetector.LEFT_WRIST
        self.RIGHT_WRIST = MediaPipePoseDetector.RIGHT_WRIST
        self.LEFT_HIP = MediaPipePoseDetector.LEFT_HIP
        self.RIGHT_HIP = MediaPipePoseDetector.RIGHT_HIP
        self.LEFT_KNEE = MediaPipePoseDetector.LEFT_KNEE
        self.RIGHT_KNEE = MediaPipePoseDetector.RIGHT_KNEE
        self.LEFT_ANKLE = MediaPipePoseDetector.LEFT_ANKLE
        self.RIGHT_ANKLE = MediaPipePoseDetector.RIGHT_ANKLE

    def calculate_joint_angle(
        self,
        landmarks: List[Dict],
        point1_idx: int,
        vertex_idx: int,
        point3_idx: int
    ) -> float:
        """
        Calculate angle at a joint

        Args:
            landmarks: List of landmarks
            point1_idx: Index of first point
            vertex_idx: Index of vertex point (joint)
            point3_idx: Index of third point

        Returns:
            Angle in degrees
        """
        return calculate_angle(
            landmarks[point1_idx],
            landmarks[vertex_idx],
            landmarks[point3_idx]
        )

    def calculate_back_angle(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate back angle (spine tilt from vertical)

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with angle and metadata
        """
        # Get hip and shoulder centers
        hip_center = calculate_center_point(
            landmarks[self.LEFT_HIP],
            landmarks[self.RIGHT_HIP]
        )

        shoulder_center = calculate_center_point(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        # Calculate angle from vertical
        angle = calculate_angle_from_vertical(hip_center, shoulder_center)

        return {
            'angle': angle,
            'type': 'back_angle',
            'description': 'Spine tilt from vertical',
            'ideal_range': (25, 35),
            'unit': 'degrees'
        }

    def calculate_knee_flexion(
        self,
        landmarks: List[Dict],
        side: str = 'both'
    ) -> Dict:
        """
        Calculate knee flexion angle

        Args:
            landmarks: List of landmarks
            side: 'left', 'right', or 'both'

        Returns:
            Dictionary with angles
        """
        results = {}

        if side in ['left', 'both']:
            left_angle = self.calculate_joint_angle(
                landmarks,
                self.LEFT_HIP,
                self.LEFT_KNEE,
                self.LEFT_ANKLE
            )
            results['left'] = 180 - left_angle  # Convert to flexion angle

        if side in ['right', 'both']:
            right_angle = self.calculate_joint_angle(
                landmarks,
                self.RIGHT_HIP,
                self.RIGHT_KNEE,
                self.RIGHT_ANKLE
            )
            results['right'] = 180 - right_angle

        if side == 'both':
            results['average'] = (results['left'] + results['right']) / 2

        results['type'] = 'knee_flexion'
        results['description'] = 'Knee bend angle'
        results['ideal_range'] = (10, 20)
        results['unit'] = 'degrees'

        return results

    def calculate_elbow_angle(
        self,
        landmarks: List[Dict],
        side: str = 'both'
    ) -> Dict:
        """
        Calculate elbow angle

        Args:
            landmarks: List of landmarks
            side: 'left', 'right', or 'both'

        Returns:
            Dictionary with angles
        """
        results = {}

        if side in ['left', 'both']:
            left_angle = self.calculate_joint_angle(
                landmarks,
                self.LEFT_SHOULDER,
                self.LEFT_ELBOW,
                self.LEFT_WRIST
            )
            results['left'] = left_angle

        if side in ['right', 'both']:
            right_angle = self.calculate_joint_angle(
                landmarks,
                self.RIGHT_SHOULDER,
                self.RIGHT_ELBOW,
                self.RIGHT_WRIST
            )
            results['right'] = right_angle

        if side == 'both':
            results['average'] = (results['left'] + results['right']) / 2

        results['type'] = 'elbow_angle'
        results['description'] = 'Elbow bend angle'
        results['unit'] = 'degrees'

        return results

    def calculate_shoulder_rotation(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate shoulder rotation angle

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with rotation angle
        """
        # Calculate angle of shoulder line from horizontal
        angle = calculate_horizontal_angle(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        # Convert to rotation angle (0 = neutral, positive = rotated back)
        rotation = abs(angle)

        return {
            'angle': rotation,
            'raw_angle': angle,
            'type': 'shoulder_rotation',
            'description': 'Shoulder line rotation',
            'ideal_range': (80, 100),
            'unit': 'degrees'
        }

    def calculate_hip_rotation(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate hip rotation angle

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with rotation angle
        """
        # Calculate angle of hip line from horizontal
        angle = calculate_horizontal_angle(
            landmarks[self.LEFT_HIP],
            landmarks[self.RIGHT_HIP]
        )

        # Convert to rotation angle
        rotation = abs(angle)

        return {
            'angle': rotation,
            'raw_angle': angle,
            'type': 'hip_rotation',
            'description': 'Hip line rotation',
            'ideal_range': (40, 50),
            'unit': 'degrees'
        }

    def calculate_x_factor(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate X-Factor (shoulder-hip rotation separation)

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with X-Factor
        """
        shoulder_rotation = self.calculate_shoulder_rotation(landmarks)
        hip_rotation = self.calculate_hip_rotation(landmarks)

        x_factor = abs(shoulder_rotation['angle'] - hip_rotation['angle'])

        return {
            'angle': x_factor,
            'shoulder_rotation': shoulder_rotation['angle'],
            'hip_rotation': hip_rotation['angle'],
            'type': 'x_factor',
            'description': 'Shoulder-hip separation',
            'ideal_range': (30, 50),
            'unit': 'degrees'
        }

    def calculate_stance_width(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate stance width (ankle separation)

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with stance metrics
        """
        # Calculate ankle distance
        ankle_distance = calculate_distance(
            landmarks[self.LEFT_ANKLE],
            landmarks[self.RIGHT_ANKLE]
        )

        # Calculate shoulder width for reference
        shoulder_distance = calculate_distance(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        # Calculate ratio
        stance_ratio = ankle_distance / shoulder_distance if shoulder_distance > 0 else 0

        return {
            'distance': ankle_distance,
            'shoulder_distance': shoulder_distance,
            'ratio': stance_ratio,
            'type': 'stance_width',
            'description': 'Foot separation width',
            'ideal_ratio_range': (1.2, 1.8),
            'unit': 'normalized'
        }

    def calculate_shoulder_tilt(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate shoulder tilt (deviation from level)

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with tilt angle
        """
        angle = calculate_horizontal_angle(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        return {
            'angle': angle,
            'type': 'shoulder_tilt',
            'description': 'Shoulder deviation from level',
            'ideal_range': (-3, 3),
            'unit': 'degrees'
        }

    def calculate_head_position(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate head position relative to spine

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with head position metrics
        """
        # Get spine center (hip to shoulder)
        hip_center = calculate_center_point(
            landmarks[self.LEFT_HIP],
            landmarks[self.RIGHT_HIP]
        )

        shoulder_center = calculate_center_point(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        nose = landmarks[self.NOSE]

        # Calculate horizontal distance from spine line
        # (simplified - just use x-coordinate difference)
        spine_x = shoulder_center['x']
        head_x = nose['x']

        lateral_deviation = abs(head_x - spine_x)

        # Calculate forward/backward tilt
        head_forward = nose['y'] - shoulder_center['y']

        return {
            'lateral_deviation': lateral_deviation,
            'forward_position': head_forward,
            'type': 'head_position',
            'description': 'Head position relative to spine',
            'unit': 'normalized'
        }

    def calculate_arm_extension(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate arm extension (wrist-to-shoulder distance)

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with arm extension metrics
        """
        # Left arm
        left_extension = calculate_distance(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.LEFT_WRIST]
        )

        # Right arm
        right_extension = calculate_distance(
            landmarks[self.RIGHT_SHOULDER],
            landmarks[self.RIGHT_WRIST]
        )

        # Calculate shoulder width for normalization
        shoulder_width = calculate_distance(
            landmarks[self.LEFT_SHOULDER],
            landmarks[self.RIGHT_SHOULDER]
        )

        return {
            'left': left_extension,
            'right': right_extension,
            'average': (left_extension + right_extension) / 2,
            'normalized_left': left_extension / shoulder_width if shoulder_width > 0 else 0,
            'normalized_right': right_extension / shoulder_width if shoulder_width > 0 else 0,
            'type': 'arm_extension',
            'description': 'Arm extension length',
            'unit': 'normalized'
        }

    def calculate_all_angles(self, landmarks: List[Dict]) -> Dict:
        """
        Calculate all relevant angles for golf analysis

        Args:
            landmarks: List of landmarks

        Returns:
            Dictionary with all angles
        """
        return {
            'back_angle': self.calculate_back_angle(landmarks),
            'knee_flexion': self.calculate_knee_flexion(landmarks),
            'elbow_angle': self.calculate_elbow_angle(landmarks),
            'shoulder_rotation': self.calculate_shoulder_rotation(landmarks),
            'hip_rotation': self.calculate_hip_rotation(landmarks),
            'x_factor': self.calculate_x_factor(landmarks),
            'stance_width': self.calculate_stance_width(landmarks),
            'shoulder_tilt': self.calculate_shoulder_tilt(landmarks),
            'head_position': self.calculate_head_position(landmarks),
            'arm_extension': self.calculate_arm_extension(landmarks)
        }


def compare_angles_to_ideal(
    calculated_angles: Dict,
    tolerance: float = 5.0
) -> Dict:
    """
    Compare calculated angles to ideal ranges

    Args:
        calculated_angles: Dictionary of calculated angles
        tolerance: Tolerance in degrees

    Returns:
        Dictionary with comparisons
    """
    comparisons = {}

    for angle_name, angle_data in calculated_angles.items():
        if 'ideal_range' in angle_data:
            ideal_min, ideal_max = angle_data['ideal_range']

            if 'angle' in angle_data:
                current_value = angle_data['angle']
            elif 'average' in angle_data:
                current_value = angle_data['average']
            else:
                continue

            # Check if within ideal range (with tolerance)
            in_range = (ideal_min - tolerance <= current_value <= ideal_max + tolerance)

            deviation = 0
            if current_value < ideal_min:
                deviation = ideal_min - current_value
            elif current_value > ideal_max:
                deviation = current_value - ideal_max

            comparisons[angle_name] = {
                'in_range': in_range,
                'current_value': current_value,
                'ideal_range': (ideal_min, ideal_max),
                'deviation': deviation,
                'status': 'good' if in_range else 'needs_adjustment'
            }

    return comparisons
