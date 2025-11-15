"""
Keypoints Tracker Module

Tracks and smooths landmarks across video frames
"""

import numpy as np
from typing import List, Dict, Optional
from collections import deque
from scipy.signal import savgol_filter

from src.utils.logger import get_logger

logger = get_logger(__name__)


class KeypointsTracker:
    """
    Tracks and smooths pose keypoints across frames
    """

    def __init__(
        self,
        smoothing_window: int = 5,
        max_missing_frames: int = 10
    ):
        """
        Initialize keypoints tracker

        Args:
            smoothing_window: Window size for smoothing (odd number)
            max_missing_frames: Maximum frames to interpolate missing data
        """
        self.smoothing_window = smoothing_window if smoothing_window % 2 == 1 else smoothing_window + 1
        self.max_missing_frames = max_missing_frames

        self.landmark_history = deque(maxlen=smoothing_window * 2)
        self.missing_frames_count = 0

        logger.info(f"KeypointsTracker initialized with window={self.smoothing_window}")

    def update(self, landmarks: Optional[List[Dict]]) -> Optional[List[Dict]]:
        """
        Update tracker with new landmarks

        Args:
            landmarks: Detected landmarks or None if not detected

        Returns:
            Smoothed landmarks or interpolated landmarks
        """
        if landmarks is not None:
            self.landmark_history.append(landmarks)
            self.missing_frames_count = 0
            return self._smooth_landmarks()
        else:
            self.missing_frames_count += 1

            if self.missing_frames_count <= self.max_missing_frames and len(self.landmark_history) > 0:
                # Interpolate using previous frames
                return self._interpolate_landmarks()
            else:
                # Too many missing frames, return None
                return None

    def _smooth_landmarks(self) -> List[Dict]:
        """
        Apply smoothing to landmark history

        Returns:
            Smoothed landmarks
        """
        if len(self.landmark_history) < 3:
            # Not enough history, return latest
            return self.landmark_history[-1]

        # Extract coordinates for each landmark
        num_landmarks = len(self.landmark_history[0])
        smoothed_landmarks = []

        for landmark_idx in range(num_landmarks):
            # Collect x, y, z coordinates across frames
            x_coords = [frame[landmark_idx]['x'] for frame in self.landmark_history]
            y_coords = [frame[landmark_idx]['y'] for frame in self.landmark_history]
            z_coords = [frame[landmark_idx]['z'] for frame in self.landmark_history]
            visibilities = [frame[landmark_idx]['visibility'] for frame in self.landmark_history]

            # Apply moving average smoothing
            smoothed_x = np.mean(x_coords[-self.smoothing_window:])
            smoothed_y = np.mean(y_coords[-self.smoothing_window:])
            smoothed_z = np.mean(z_coords[-self.smoothing_window:])
            smoothed_visibility = np.mean(visibilities[-self.smoothing_window:])

            smoothed_landmarks.append({
                'x': float(smoothed_x),
                'y': float(smoothed_y),
                'z': float(smoothed_z),
                'visibility': float(smoothed_visibility)
            })

        return smoothed_landmarks

    def _interpolate_landmarks(self) -> Optional[List[Dict]]:
        """
        Interpolate missing landmarks using previous frames

        Returns:
            Interpolated landmarks or None
        """
        if len(self.landmark_history) < 2:
            return None

        # Linear interpolation using last two frames
        prev_frame = self.landmark_history[-2]
        last_frame = self.landmark_history[-1]

        interpolated = []
        for i in range(len(last_frame)):
            # Simple linear extrapolation
            delta_x = last_frame[i]['x'] - prev_frame[i]['x']
            delta_y = last_frame[i]['y'] - prev_frame[i]['y']
            delta_z = last_frame[i]['z'] - prev_frame[i]['z']

            interpolated.append({
                'x': float(last_frame[i]['x'] + delta_x),
                'y': float(last_frame[i]['y'] + delta_y),
                'z': float(last_frame[i]['z'] + delta_z),
                'visibility': float(last_frame[i]['visibility'] * 0.9)  # Reduce confidence
            })

        return interpolated

    def reset(self):
        """Reset tracker state"""
        self.landmark_history.clear()
        self.missing_frames_count = 0
        logger.debug("Tracker reset")


class TrajectoryTracker:
    """
    Tracks trajectory of specific landmarks over time
    """

    def __init__(self, landmark_indices: List[int]):
        """
        Initialize trajectory tracker

        Args:
            landmark_indices: Indices of landmarks to track
        """
        self.landmark_indices = landmark_indices
        self.trajectories = {idx: [] for idx in landmark_indices}

    def update(self, landmarks: List[Dict], frame_number: int):
        """
        Update trajectories with new landmarks

        Args:
            landmarks: Current frame landmarks
            frame_number: Current frame number
        """
        for idx in self.landmark_indices:
            if idx < len(landmarks):
                landmark = landmarks[idx]
                self.trajectories[idx].append({
                    'frame': frame_number,
                    'x': landmark['x'],
                    'y': landmark['y'],
                    'z': landmark['z'],
                    'visibility': landmark['visibility']
                })

    def get_trajectory(self, landmark_index: int) -> List[Dict]:
        """
        Get trajectory for specific landmark

        Args:
            landmark_index: Landmark index

        Returns:
            List of trajectory points
        """
        return self.trajectories.get(landmark_index, [])

    def get_smoothed_trajectory(
        self,
        landmark_index: int,
        window_length: int = 11,
        polyorder: int = 3
    ) -> List[Dict]:
        """
        Get smoothed trajectory using Savitzky-Golay filter

        Args:
            landmark_index: Landmark index
            window_length: Length of filter window (odd number)
            polyorder: Order of polynomial

        Returns:
            Smoothed trajectory points
        """
        trajectory = self.get_trajectory(landmark_index)

        if len(trajectory) < window_length:
            return trajectory

        # Extract coordinates
        x_coords = np.array([p['x'] for p in trajectory])
        y_coords = np.array([p['y'] for p in trajectory])
        z_coords = np.array([p['z'] for p in trajectory])

        # Apply Savitzky-Golay filter
        try:
            x_smooth = savgol_filter(x_coords, window_length, polyorder)
            y_smooth = savgol_filter(y_coords, window_length, polyorder)
            z_smooth = savgol_filter(z_coords, window_length, polyorder)

            # Reconstruct smoothed trajectory
            smoothed = []
            for i, point in enumerate(trajectory):
                smoothed.append({
                    'frame': point['frame'],
                    'x': float(x_smooth[i]),
                    'y': float(y_smooth[i]),
                    'z': float(z_smooth[i]),
                    'visibility': point['visibility']
                })

            return smoothed

        except Exception as e:
            logger.warning(f"Could not smooth trajectory: {e}")
            return trajectory

    def get_velocity(
        self,
        landmark_index: int,
        fps: float = 30.0
    ) -> List[float]:
        """
        Calculate velocity of landmark over time

        Args:
            landmark_index: Landmark index
            fps: Frames per second

        Returns:
            List of velocity magnitudes
        """
        trajectory = self.get_trajectory(landmark_index)

        if len(trajectory) < 2:
            return []

        velocities = []
        dt = 1.0 / fps

        for i in range(1, len(trajectory)):
            prev = trajectory[i - 1]
            curr = trajectory[i]

            dx = curr['x'] - prev['x']
            dy = curr['y'] - prev['y']
            dz = curr['z'] - prev['z']

            velocity = np.sqrt(dx**2 + dy**2 + dz**2) / dt
            velocities.append(velocity)

        return velocities

    def get_acceleration(
        self,
        landmark_index: int,
        fps: float = 30.0
    ) -> List[float]:
        """
        Calculate acceleration of landmark over time

        Args:
            landmark_index: Landmark index
            fps: Frames per second

        Returns:
            List of acceleration magnitudes
        """
        velocities = self.get_velocity(landmark_index, fps)

        if len(velocities) < 2:
            return []

        accelerations = []
        dt = 1.0 / fps

        for i in range(1, len(velocities)):
            dv = velocities[i] - velocities[i - 1]
            acceleration = dv / dt
            accelerations.append(acceleration)

        return accelerations

    def reset(self):
        """Reset all trajectories"""
        for idx in self.landmark_indices:
            self.trajectories[idx] = []
        logger.debug("Trajectories reset")


def smooth_landmarks_batch(
    all_detections: List[Dict],
    window_length: int = 11,
    polyorder: int = 3
) -> List[Dict]:
    """
    Smooth landmarks across all frames using Savitzky-Golay filter

    Args:
        all_detections: List of detection results from all frames
        window_length: Length of filter window (odd number)
        polyorder: Order of polynomial

    Returns:
        Smoothed detections
    """
    # Extract frames with detected poses
    valid_frames = [d for d in all_detections if d['pose_detected']]

    if len(valid_frames) < window_length:
        logger.warning(f"Not enough frames ({len(valid_frames)}) for smoothing")
        return all_detections

    num_landmarks = len(valid_frames[0]['landmarks'])

    # Smooth each landmark independently
    for landmark_idx in range(num_landmarks):
        # Extract coordinates across frames
        x_coords = np.array([f['landmarks'][landmark_idx]['x'] for f in valid_frames])
        y_coords = np.array([f['landmarks'][landmark_idx]['y'] for f in valid_frames])
        z_coords = np.array([f['landmarks'][landmark_idx]['z'] for f in valid_frames])

        # Apply smoothing
        try:
            x_smooth = savgol_filter(x_coords, window_length, polyorder)
            y_smooth = savgol_filter(y_coords, window_length, polyorder)
            z_smooth = savgol_filter(z_coords, window_length, polyorder)

            # Update landmarks
            for i, frame in enumerate(valid_frames):
                frame['landmarks'][landmark_idx]['x'] = float(x_smooth[i])
                frame['landmarks'][landmark_idx]['y'] = float(y_smooth[i])
                frame['landmarks'][landmark_idx]['z'] = float(z_smooth[i])

        except Exception as e:
            logger.warning(f"Could not smooth landmark {landmark_idx}: {e}")

    logger.info(f"Smoothed {num_landmarks} landmarks across {len(valid_frames)} frames")

    return all_detections
