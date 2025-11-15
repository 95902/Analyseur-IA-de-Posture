"""
Swing Analyzer Module

Analyzes complete golf swing motion
"""

import numpy as np
from typing import List, Dict, Tuple, Optional

from src.analysis.angle_calculator import AngleCalculator
from src.utils.geometry import calculate_distance, calculate_center_point
from src.utils.logger import get_logger
from src.pose_detection.mediapipe_detector import MediaPipePoseDetector

logger = get_logger(__name__)


class SwingAnalyzer:
    """
    Analyzes golf swing through all phases

    Phases:
    1. Address
    2. Takeaway
    3. Backswing
    4. Top
    5. Downswing
    6. Impact
    7. Follow-through
    8. Finish
    """

    def __init__(self):
        """Initialize swing analyzer"""
        self.angle_calc = AngleCalculator()
        self.swing_phases = [
            'address', 'takeaway', 'backswing', 'top',
            'downswing', 'impact', 'follow_through', 'finish'
        ]

        logger.info("SwingAnalyzer initialized")

    def detect_swing_phases(
        self,
        all_detections: List[Dict],
        fps: float = 30.0
    ) -> Dict[str, int]:
        """
        Automatically detect swing phases from detections

        Args:
            all_detections: List of all frame detections
            fps: Frames per second

        Returns:
            Dictionary mapping phase names to frame numbers
        """
        # Extract wrist positions
        wrist_positions = []
        valid_frames = []

        for i, detection in enumerate(all_detections):
            if detection['pose_detected']:
                landmarks = detection['landmarks']
                wrist_center = calculate_center_point(
                    landmarks[MediaPipePoseDetector.LEFT_WRIST],
                    landmarks[MediaPipePoseDetector.RIGHT_WRIST]
                )
                wrist_positions.append(wrist_center)
                valid_frames.append(i)

        if len(wrist_positions) < 10:
            logger.warning("Not enough valid frames for swing phase detection")
            return {}

        phases = {}

        # Address: First stable frame
        phases['address'] = valid_frames[0]

        # Detect movement start (takeaway)
        for i in range(1, min(len(wrist_positions), 30)):
            movement = calculate_distance(wrist_positions[i], wrist_positions[0])
            if movement > 0.05:  # Threshold
                phases['takeaway'] = valid_frames[i]
                break

        # Top: Highest wrist position (minimum y-coordinate)
        min_y = float('inf')
        top_idx = 0
        for i, pos in enumerate(wrist_positions):
            if pos['y'] < min_y:
                min_y = pos['y']
                top_idx = i
        phases['top'] = valid_frames[top_idx]

        # Impact: Return to original height after top
        address_y = wrist_positions[0]['y']
        for i in range(top_idx, len(wrist_positions)):
            if abs(wrist_positions[i]['y'] - address_y) < 0.05:
                phases['impact'] = valid_frames[i]
                break

        # Finish: Last frame
        if len(valid_frames) > 0:
            phases['finish'] = valid_frames[-1]

        logger.info(f"Detected swing phases: {phases}")
        return phases

    def analyze_rotation(
        self,
        all_detections: List[Dict],
        phases: Dict[str, int]
    ) -> Dict:
        """
        Analyze shoulder and hip rotation

        Args:
            all_detections: All frame detections
            phases: Detected swing phases

        Returns:
            Rotation analysis results
        """
        if 'top' not in phases:
            return {'error': 'Top phase not detected'}

        top_frame_idx = phases['top']
        top_detection = all_detections[top_frame_idx]

        if not top_detection['pose_detected']:
            return {'error': 'Pose not detected at top'}

        landmarks = top_detection['landmarks']

        # Calculate rotations
        shoulder_rotation = self.angle_calc.calculate_shoulder_rotation(landmarks)
        hip_rotation = self.angle_calc.calculate_hip_rotation(landmarks)
        x_factor = self.angle_calc.calculate_x_factor(landmarks)

        # Evaluate
        shoulder_angle = shoulder_rotation['angle']
        hip_angle = hip_rotation['angle']
        x_factor_value = x_factor['angle']

        # Feedback
        if shoulder_angle < 70:
            shoulder_feedback = f"Insufficient shoulder rotation ({shoulder_angle:.0f}°). Rotate more (target: 90°)."
            shoulder_score = min(100, shoulder_angle / 90 * 100)
        elif shoulder_angle > 110:
            shoulder_feedback = f"Excessive shoulder rotation ({shoulder_angle:.0f}°). Risk of over-rotation."
            shoulder_score = max(0, 100 - (shoulder_angle - 110) * 2)
        else:
            shoulder_feedback = f"Excellent shoulder rotation ({shoulder_angle:.0f}°)!"
            shoulder_score = 100

        if x_factor_value < 25:
            xfactor_feedback = "Low X-Factor. Increase hip-shoulder separation."
            xfactor_score = x_factor_value / 25 * 100
        elif x_factor_value > 55:
            xfactor_feedback = "Very high X-Factor. Risk of injury."
            xfactor_score = max(0, 100 - (x_factor_value - 55) * 3)
        else:
            xfactor_feedback = f"Great X-Factor ({x_factor_value:.0f}°)!"
            xfactor_score = 100

        overall_score = (shoulder_score + xfactor_score) / 2

        return {
            'shoulder_rotation': shoulder_angle,
            'hip_rotation': hip_angle,
            'x_factor': x_factor_value,
            'shoulder_feedback': shoulder_feedback,
            'xfactor_feedback': xfactor_feedback,
            'shoulder_score': round(shoulder_score, 1),
            'xfactor_score': round(xfactor_score, 1),
            'overall_score': round(overall_score, 1)
        }

    def analyze_weight_transfer(
        self,
        all_detections: List[Dict],
        phases: Dict[str, int]
    ) -> Dict:
        """
        Analyze weight transfer through swing

        Args:
            all_detections: All frame detections
            phases: Detected swing phases

        Returns:
            Weight transfer analysis
        """
        required_phases = ['address', 'top', 'impact']
        if not all(phase in phases for phase in required_phases):
            return {'error': 'Required phases not detected'}

        # Calculate center of gravity for each phase
        cog_data = {}

        for phase_name in required_phases:
            frame_idx = phases[phase_name]
            detection = all_detections[frame_idx]

            if detection['pose_detected']:
                landmarks = detection['landmarks']
                cog = self._calculate_center_of_gravity(landmarks)
                cog_data[phase_name] = cog

        if len(cog_data) < 3:
            return {'error': 'Could not calculate COG for all phases'}

        # Calculate shifts
        address_cog = cog_data['address']
        backswing_shift = cog_data['top']['x'] - address_cog['x']
        impact_shift = cog_data['impact']['x'] - address_cog['x']

        # Evaluate
        if backswing_shift < 0.02:
            bs_feedback = "Insufficient weight shift to back foot."
            bs_score = backswing_shift / 0.05 * 100
        elif backswing_shift > 0.12:
            bs_feedback = "Excessive weight shift (loss of balance)."
            bs_score = max(0, 100 - (backswing_shift - 0.12) * 500)
        else:
            bs_feedback = "Good weight shift to back foot!"
            bs_score = 100

        if impact_shift > -0.03:
            imp_feedback = "Insufficient weight shift to front foot. Drive forward!"
            imp_score = abs(impact_shift) / 0.08 * 100
        elif impact_shift < -0.15:
            imp_feedback = "Excessive forward shift (loss of control)."
            imp_score = max(0, 100 - (abs(impact_shift) - 0.15) * 500)
        else:
            imp_feedback = "Excellent weight transfer to front!"
            imp_score = 100

        overall_score = (bs_score + imp_score) / 2

        return {
            'backswing_shift': backswing_shift,
            'impact_shift': impact_shift,
            'backswing_feedback': bs_feedback,
            'impact_feedback': imp_feedback,
            'backswing_score': round(bs_score, 1),
            'impact_score': round(imp_score, 1),
            'overall_score': round(overall_score, 1)
        }

    def analyze_tempo(
        self,
        all_detections: List[Dict],
        phases: Dict[str, int],
        fps: float = 30.0
    ) -> Dict:
        """
        Analyze swing tempo and timing

        Args:
            all_detections: All frame detections
            phases: Detected swing phases
            fps: Frames per second

        Returns:
            Tempo analysis
        """
        if 'address' not in phases or 'top' not in phases or 'impact' not in phases:
            return {'error': 'Required phases not detected'}

        # Calculate durations
        backswing_frames = phases['top'] - phases.get('address', 0)
        downswing_frames = phases.get('impact', phases['top']) - phases['top']

        backswing_time = backswing_frames / fps
        downswing_time = downswing_frames / fps

        # Tempo ratio (backswing:downswing should be around 3:1)
        if downswing_time > 0:
            tempo_ratio = backswing_time / downswing_time
        else:
            tempo_ratio = 0

        # Evaluate
        if 2.5 <= tempo_ratio <= 3.5:
            feedback = f"Perfect tempo ratio ({tempo_ratio:.1f}:1)!"
            score = 100
        elif tempo_ratio < 2.5:
            feedback = f"Backswing too fast (ratio: {tempo_ratio:.1f}:1). Slow down backswing."
            score = max(0, tempo_ratio / 2.5 * 100)
        else:
            feedback = f"Backswing too slow (ratio: {tempo_ratio:.1f}:1). Quicken backswing."
            score = max(0, 100 - (tempo_ratio - 3.5) * 20)

        return {
            'backswing_time': round(backswing_time, 2),
            'downswing_time': round(downswing_time, 2),
            'tempo_ratio': round(tempo_ratio, 2),
            'feedback': feedback,
            'score': round(score, 1)
        }

    def analyze_complete_swing(
        self,
        all_detections: List[Dict],
        fps: float = 30.0
    ) -> Dict:
        """
        Complete swing analysis

        Args:
            all_detections: All frame detections
            fps: Frames per second

        Returns:
            Complete swing analysis report
        """
        # Detect phases
        phases = self.detect_swing_phases(all_detections, fps)

        if not phases:
            return {'error': 'Could not detect swing phases'}

        # Analyze aspects
        rotation = self.analyze_rotation(all_detections, phases)
        weight_transfer = self.analyze_weight_transfer(all_detections, phases)
        tempo = self.analyze_tempo(all_detections, phases, fps)

        # Calculate global score
        scores = []
        if 'overall_score' in rotation:
            scores.append(rotation['overall_score'] * 0.35)
        if 'overall_score' in weight_transfer:
            scores.append(weight_transfer['overall_score'] * 0.35)
        if 'score' in tempo:
            scores.append(tempo['score'] * 0.30)

        global_score = sum(scores) if scores else 0

        # Collect feedbacks
        feedbacks = []
        if 'shoulder_feedback' in rotation:
            feedbacks.append((rotation.get('shoulder_score', 0), rotation['shoulder_feedback']))
        if 'backswing_feedback' in weight_transfer:
            feedbacks.append((weight_transfer.get('backswing_score', 0), weight_transfer['backswing_feedback']))
        if 'feedback' in tempo:
            feedbacks.append((tempo.get('score', 0), tempo['feedback']))

        feedbacks.sort(key=lambda x: x[0])

        return {
            'phases': phases,
            'rotation': rotation,
            'weight_transfer': weight_transfer,
            'tempo': tempo,
            'global_score': round(global_score, 1),
            'grade': self._score_to_grade(global_score),
            'priority_feedbacks': [f[1] for f in feedbacks[:2]],
            'all_feedbacks': [f[1] for f in feedbacks]
        }

    def _calculate_center_of_gravity(self, landmarks: List[Dict]) -> Dict:
        """Calculate approximate center of gravity"""
        # Simple COG approximation using hip and torso keypoints
        hip_center = calculate_center_point(
            landmarks[MediaPipePoseDetector.LEFT_HIP],
            landmarks[MediaPipePoseDetector.RIGHT_HIP]
        )

        shoulder_center = calculate_center_point(
            landmarks[MediaPipePoseDetector.LEFT_SHOULDER],
            landmarks[MediaPipePoseDetector.RIGHT_SHOULDER]
        )

        # COG is approximately midway between hips and shoulders, closer to hips
        cog = {
            'x': hip_center['x'] * 0.7 + shoulder_center['x'] * 0.3,
            'y': hip_center['y'] * 0.7 + shoulder_center['y'] * 0.3,
            'z': hip_center.get('z', 0) * 0.7 + shoulder_center.get('z', 0) * 0.3
        }

        return cog

    def _score_to_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
