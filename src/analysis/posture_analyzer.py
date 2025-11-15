"""
Posture Analyzer Module

Analyzes golf posture at address position
"""

import time
from typing import List, Dict, Tuple

from src.analysis.angle_calculator import AngleCalculator, compare_angles_to_ideal
from src.utils.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class PostureAnalyzer:
    """
    Analyzes golf posture at address position

    Evaluates:
    - Stance width
    - Back angle
    - Knee flexion
    - Shoulder alignment
    - Head position
    """

    def __init__(self):
        """Initialize posture analyzer"""
        self.angle_calc = AngleCalculator()
        self.ideal_angles = config.posture.get('ideal_angles', {})
        self.tolerances = config.posture.get('tolerances', {})

        logger.info("PostureAnalyzer initialized")

    def analyze_stance(self, landmarks: List[Dict]) -> Dict:
        """
        Analyze stance width

        Args:
            landmarks: List of pose landmarks

        Returns:
            Dictionary with stance analysis
        """
        stance_data = self.angle_calc.calculate_stance_width(landmarks)

        ratio = stance_data['ratio']
        ideal_min = stance_data['ideal_ratio_range'][0]
        ideal_max = stance_data['ideal_ratio_range'][1]

        # Classify stance quality
        if ratio < ideal_min:
            quality = 'narrow'
            score = max(0, 100 * (ratio / ideal_min))
            feedback = f"Stance too narrow (ratio: {ratio:.2f}). Widen feet to shoulder width."
        elif ratio > ideal_max:
            quality = 'wide'
            score = max(0, 100 * (ideal_max / ratio))
            feedback = f"Stance too wide (ratio: {ratio:.2f}). Narrow feet slightly."
        else:
            quality = 'ideal'
            score = 100
            feedback = f"Perfect stance width (ratio: {ratio:.2f})!"

        return {
            'stance_width': stance_data['distance'],
            'stance_ratio': ratio,
            'quality': quality,
            'score': score,
            'feedback': feedback,
            'ideal_range': stance_data['ideal_ratio_range']
        }

    def analyze_back_angle(self, landmarks: List[Dict]) -> Dict:
        """
        Analyze back angle (spine tilt)

        Args:
            landmarks: List of pose landmarks

        Returns:
            Dictionary with back angle analysis
        """
        back_data = self.angle_calc.calculate_back_angle(landmarks)

        angle = back_data['angle']
        ideal_min, ideal_max = back_data['ideal_range']

        # Classify back angle quality
        if angle < ideal_min - 5:
            quality = 'too_straight'
            score = max(0, 100 * (angle / ideal_min))
            feedback = f"Back too straight ({angle:.1f}°). Bend forward from hips (target: {ideal_min}-{ideal_max}°)."
        elif angle > ideal_max + 5:
            quality = 'too_bent'
            score = max(0, 100 * (ideal_max / angle))
            feedback = f"Back too bent ({angle:.1f}°). Stand up slightly (target: {ideal_min}-{ideal_max}°)."
        else:
            quality = 'ideal'
            score = 100
            feedback = f"Perfect back angle ({angle:.1f}°)!"

        return {
            'back_angle': angle,
            'quality': quality,
            'score': score,
            'feedback': feedback,
            'ideal_range': (ideal_min, ideal_max)
        }

    def analyze_knee_flex(self, landmarks: List[Dict]) -> Dict:
        """
        Analyze knee flexion

        Args:
            landmarks: List of pose landmarks

        Returns:
            Dictionary with knee flexion analysis
        """
        knee_data = self.angle_calc.calculate_knee_flexion(landmarks)

        avg_flex = knee_data['average']
        ideal_min, ideal_max = knee_data['ideal_range']

        # Classify knee flexion quality
        if avg_flex < ideal_min - 5:
            quality = 'too_straight'
            score = max(0, 100 * (avg_flex / ideal_min))
            feedback = f"Knees too straight ({avg_flex:.1f}°). Bend knees slightly (target: {ideal_min}-{ideal_max}°)."
        elif avg_flex > ideal_max + 5:
            quality = 'too_bent'
            score = max(0, 100 * (ideal_max / avg_flex))
            feedback = f"Knees too bent ({avg_flex:.1f}°). Straighten slightly (target: {ideal_min}-{ideal_max}°)."
        else:
            quality = 'ideal'
            score = 100
            feedback = f"Perfect knee flexion ({avg_flex:.1f}°)!"

        return {
            'left_knee_flex': knee_data['left'],
            'right_knee_flex': knee_data['right'],
            'average_flex': avg_flex,
            'quality': quality,
            'score': score,
            'feedback': feedback,
            'ideal_range': (ideal_min, ideal_max)
        }

    def analyze_shoulder_alignment(self, landmarks: List[Dict]) -> Dict:
        """
        Analyze shoulder alignment

        Args:
            landmarks: List of pose landmarks

        Returns:
            Dictionary with shoulder alignment analysis
        """
        shoulder_data = self.angle_calc.calculate_shoulder_tilt(landmarks)

        tilt = shoulder_data['angle']
        ideal_min, ideal_max = shoulder_data['ideal_range']

        # Classify shoulder alignment
        if abs(tilt) <= abs(ideal_max):
            quality = 'aligned'
            score = 100
            feedback = "Shoulders well aligned!"
        elif tilt > 0:
            quality = 'open'
            score = max(0, 100 - abs(tilt) * 10)
            feedback = f"Right shoulder open ({abs(tilt):.1f}°). Close stance slightly."
        else:
            quality = 'closed'
            score = max(0, 100 - abs(tilt) * 10)
            feedback = f"Left shoulder closed ({abs(tilt):.1f}°). Open stance slightly."

        return {
            'shoulder_tilt': tilt,
            'quality': quality,
            'score': score,
            'feedback': feedback,
            'ideal_range': (ideal_min, ideal_max)
        }

    def analyze_head_position(self, landmarks: List[Dict]) -> Dict:
        """
        Analyze head position

        Args:
            landmarks: List of pose landmarks

        Returns:
            Dictionary with head position analysis
        """
        head_data = self.angle_calc.calculate_head_position(landmarks)

        lateral_dev = head_data['lateral_deviation']

        # Classify head position
        if lateral_dev < 0.05:
            quality = 'centered'
            score = 100
            feedback = "Head position centered!"
        else:
            quality = 'off_center'
            score = max(0, 100 - lateral_dev * 200)
            feedback = f"Head slightly off-center. Align with spine."

        return {
            'lateral_deviation': lateral_dev,
            'forward_position': head_data['forward_position'],
            'quality': quality,
            'score': score,
            'feedback': feedback
        }

    def analyze_complete_posture(self, landmarks: List[Dict]) -> Dict:
        """
        Perform complete posture analysis

        Args:
            landmarks: List of pose landmarks

        Returns:
            Complete posture analysis report
        """
        # Analyze all aspects
        stance = self.analyze_stance(landmarks)
        back = self.analyze_back_angle(landmarks)
        knees = self.analyze_knee_flex(landmarks)
        shoulders = self.analyze_shoulder_alignment(landmarks)
        head = self.analyze_head_position(landmarks)

        # Calculate global score (weighted average)
        weights = config.scoring.get('posture', {
            'stance': 0.25,
            'back_angle': 0.30,
            'knee_flex': 0.25,
            'shoulder_alignment': 0.20
        })

        global_score = (
            stance['score'] * weights['stance'] +
            back['score'] * weights['back_angle'] +
            knees['score'] * weights['knee_flex'] +
            shoulders['score'] * weights['shoulder_alignment']
        )

        # Generate priority feedbacks (worst issues first)
        feedbacks = [
            (stance['score'], stance['feedback']),
            (back['score'], back['feedback']),
            (knees['score'], knees['feedback']),
            (shoulders['score'], shoulders['feedback'])
        ]
        feedbacks.sort(key=lambda x: x[0])

        # Grade
        grade = self._score_to_grade(global_score)

        return {
            'stance': stance,
            'back_angle': back,
            'knee_flex': knees,
            'shoulder_alignment': shoulders,
            'head_position': head,
            'global_score': round(global_score, 1),
            'grade': grade,
            'priority_feedbacks': [f[1] for f in feedbacks[:2]],  # Top 2 issues
            'all_feedbacks': [f[1] for f in feedbacks],
            'timestamp': time.time()
        }

    def _score_to_grade(self, score: float) -> str:
        """
        Convert numeric score to letter grade

        Args:
            score: Numeric score (0-100)

        Returns:
            Letter grade
        """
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

    def compare_postures(
        self,
        landmarks1: List[Dict],
        landmarks2: List[Dict]
    ) -> Dict:
        """
        Compare two postures

        Args:
            landmarks1: First posture landmarks
            landmarks2: Second posture landmarks

        Returns:
            Comparison results
        """
        posture1 = self.analyze_complete_posture(landmarks1)
        posture2 = self.analyze_complete_posture(landmarks2)

        # Calculate differences
        differences = {
            'stance_ratio': abs(posture1['stance']['stance_ratio'] - posture2['stance']['stance_ratio']),
            'back_angle': abs(posture1['back_angle']['back_angle'] - posture2['back_angle']['back_angle']),
            'knee_flex': abs(posture1['knee_flex']['average_flex'] - posture2['knee_flex']['average_flex']),
            'shoulder_tilt': abs(posture1['shoulder_alignment']['shoulder_tilt'] - posture2['shoulder_alignment']['shoulder_tilt'])
        }

        # Calculate similarity score (0-100)
        # Lower differences = higher similarity
        max_diffs = {'stance_ratio': 1.0, 'back_angle': 45, 'knee_flex': 30, 'shoulder_tilt': 20}
        similarity_scores = []

        for key, diff in differences.items():
            max_diff = max_diffs.get(key, 1.0)
            sim = max(0, 100 * (1 - diff / max_diff))
            similarity_scores.append(sim)

        overall_similarity = sum(similarity_scores) / len(similarity_scores)

        return {
            'posture1': posture1,
            'posture2': posture2,
            'differences': differences,
            'similarity_score': round(overall_similarity, 1),
            'recommendation': self._get_comparison_recommendation(differences)
        }

    def _get_comparison_recommendation(self, differences: Dict) -> str:
        """
        Generate recommendation based on posture comparison

        Args:
            differences: Dictionary of differences

        Returns:
            Recommendation text
        """
        major_diffs = []

        if differences['stance_ratio'] > 0.3:
            major_diffs.append("stance width")
        if differences['back_angle'] > 10:
            major_diffs.append("back angle")
        if differences['knee_flex'] > 10:
            major_diffs.append("knee flexion")
        if differences['shoulder_tilt'] > 5:
            major_diffs.append("shoulder alignment")

        if not major_diffs:
            return "Postures are very similar!"
        elif len(major_diffs) == 1:
            return f"Focus on matching the {major_diffs[0]}."
        else:
            return f"Key differences in: {', '.join(major_diffs)}."
