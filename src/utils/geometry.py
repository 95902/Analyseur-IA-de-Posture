"""
Geometric calculation utilities for pose analysis
"""

import numpy as np
from typing import List, Tuple, Dict, Union


def calculate_distance(
    point1: Union[Dict, Tuple, List],
    point2: Union[Dict, Tuple, List]
) -> float:
    """
    Calculate Euclidean distance between two points

    Args:
        point1: First point (dict with x,y,z or tuple/list)
        point2: Second point (dict with x,y,z or tuple/list)

    Returns:
        Distance between points
    """
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y'], point1.get('z', 0)])
    else:
        p1 = np.array(point1)

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y'], point2.get('z', 0)])
    else:
        p2 = np.array(point2)

    return np.linalg.norm(p1 - p2)


def calculate_angle(
    point1: Union[Dict, Tuple, List],
    point2: Union[Dict, Tuple, List],
    point3: Union[Dict, Tuple, List]
) -> float:
    """
    Calculate angle at point2 formed by point1-point2-point3

    Args:
        point1: First point
        point2: Vertex point
        point3: Third point

    Returns:
        Angle in degrees (0-180)
    """
    # Convert to numpy arrays
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y'], point1.get('z', 0)])
    else:
        p1 = np.array(point1)

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y'], point2.get('z', 0)])
    else:
        p2 = np.array(point2)

    if isinstance(point3, dict):
        p3 = np.array([point3['x'], point3['y'], point3.get('z', 0)])
    else:
        p3 = np.array(point3)

    # Calculate vectors
    v1 = p1 - p2
    v2 = p3 - p2

    # Calculate angle using dot product
    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    cos_angle = np.clip(cos_angle, -1.0, 1.0)  # Handle numerical errors

    angle_rad = np.arccos(cos_angle)
    angle_deg = np.degrees(angle_rad)

    return angle_deg


def calculate_angle_from_vertical(
    point1: Union[Dict, Tuple, List],
    point2: Union[Dict, Tuple, List]
) -> float:
    """
    Calculate angle of line from vertical (y-axis)

    Args:
        point1: First point (bottom)
        point2: Second point (top)

    Returns:
        Angle from vertical in degrees
    """
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y']])
    else:
        p1 = np.array(point1[:2])

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y']])
    else:
        p2 = np.array(point2[:2])

    # Vector from point1 to point2
    v = p2 - p1

    # Vertical vector (negative y direction)
    vertical = np.array([0, -1])

    # Calculate angle
    cos_angle = np.dot(v, vertical) / (np.linalg.norm(v) * np.linalg.norm(vertical))
    cos_angle = np.clip(cos_angle, -1.0, 1.0)

    angle_rad = np.arccos(cos_angle)
    angle_deg = np.degrees(angle_rad)

    return angle_deg


def calculate_horizontal_angle(
    point1: Union[Dict, Tuple, List],
    point2: Union[Dict, Tuple, List]
) -> float:
    """
    Calculate angle of line from horizontal (x-axis)

    Args:
        point1: First point (left)
        point2: Second point (right)

    Returns:
        Angle from horizontal in degrees
    """
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y']])
    else:
        p1 = np.array(point1[:2])

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y']])
    else:
        p2 = np.array(point2[:2])

    # Calculate slope angle
    delta_y = p2[1] - p1[1]
    delta_x = p2[0] - p1[0]

    angle_rad = np.arctan2(delta_y, delta_x)
    angle_deg = np.degrees(angle_rad)

    return angle_deg


def calculate_center_point(
    point1: Union[Dict, Tuple, List],
    point2: Union[Dict, Tuple, List]
) -> Dict[str, float]:
    """
    Calculate midpoint between two points

    Args:
        point1: First point
        point2: Second point

    Returns:
        Center point as dict with x, y, z
    """
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y'], point1.get('z', 0)])
    else:
        p1 = np.array(point1)

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y'], point2.get('z', 0)])
    else:
        p2 = np.array(point2)

    center = (p1 + p2) / 2

    return {
        'x': float(center[0]),
        'y': float(center[1]),
        'z': float(center[2]) if len(center) > 2 else 0.0,
        'visibility': 1.0
    }


def fit_plane_3d(points: List[Dict]) -> np.ndarray:
    """
    Fit a plane through 3D points using least squares

    Args:
        points: List of points with x, y, z coordinates

    Returns:
        Plane coefficients [a, b, c, d] for ax + by + cz + d = 0
    """
    # Convert points to numpy array
    point_array = np.array([
        [p['x'], p['y'], p.get('z', 0)] for p in points
    ])

    # Center the points
    centroid = np.mean(point_array, axis=0)
    centered = point_array - centroid

    # Singular value decomposition
    _, _, vh = np.linalg.svd(centered)

    # Normal vector is last row of vh
    normal = vh[-1]

    # Calculate d using centroid
    d = -np.dot(normal, centroid)

    return np.append(normal, d)


def calculate_plane_deviation(
    plane1: np.ndarray,
    plane2: np.ndarray
) -> float:
    """
    Calculate angle between two planes

    Args:
        plane1: First plane coefficients [a, b, c, d]
        plane2: Second plane coefficients [a, b, c, d]

    Returns:
        Angle between planes in degrees
    """
    # Extract normal vectors
    n1 = plane1[:3]
    n2 = plane2[:3]

    # Calculate angle between normals
    cos_angle = np.dot(n1, n2) / (np.linalg.norm(n1) * np.linalg.norm(n2))
    cos_angle = np.clip(cos_angle, -1.0, 1.0)

    angle_rad = np.arccos(abs(cos_angle))  # Use abs for acute angle
    angle_deg = np.degrees(angle_rad)

    return angle_deg


def calculate_rotation_angle(
    point1: Union[Dict, Tuple],
    point2: Union[Dict, Tuple],
    reference_angle: float = 0.0
) -> float:
    """
    Calculate rotation angle of line from reference

    Args:
        point1: First point (left)
        point2: Second point (right)
        reference_angle: Reference angle in degrees (default: 0 = horizontal)

    Returns:
        Rotation angle in degrees
    """
    angle = calculate_horizontal_angle(point1, point2)
    return angle - reference_angle


def project_point_to_line(
    point: Union[Dict, Tuple],
    line_point1: Union[Dict, Tuple],
    line_point2: Union[Dict, Tuple]
) -> Dict[str, float]:
    """
    Project a point onto a line

    Args:
        point: Point to project
        line_point1: First point on line
        line_point2: Second point on line

    Returns:
        Projected point
    """
    if isinstance(point, dict):
        p = np.array([point['x'], point['y'], point.get('z', 0)])
    else:
        p = np.array(point)

    if isinstance(line_point1, dict):
        lp1 = np.array([line_point1['x'], line_point1['y'], line_point1.get('z', 0)])
    else:
        lp1 = np.array(line_point1)

    if isinstance(line_point2, dict):
        lp2 = np.array([line_point2['x'], line_point2['y'], line_point2.get('z', 0)])
    else:
        lp2 = np.array(line_point2)

    # Line direction vector
    line_vec = lp2 - lp1
    line_vec_norm = line_vec / np.linalg.norm(line_vec)

    # Vector from line point to target point
    point_vec = p - lp1

    # Project
    projection_length = np.dot(point_vec, line_vec_norm)
    projection = lp1 + projection_length * line_vec_norm

    return {
        'x': float(projection[0]),
        'y': float(projection[1]),
        'z': float(projection[2]) if len(projection) > 2 else 0.0,
        'visibility': 1.0
    }


def calculate_area_triangle(
    point1: Union[Dict, Tuple],
    point2: Union[Dict, Tuple],
    point3: Union[Dict, Tuple]
) -> float:
    """
    Calculate area of triangle formed by three points

    Args:
        point1: First point
        point2: Second point
        point3: Third point

    Returns:
        Area of triangle
    """
    # Use cross product formula
    if isinstance(point1, dict):
        p1 = np.array([point1['x'], point1['y'], point1.get('z', 0)])
    else:
        p1 = np.array(point1)

    if isinstance(point2, dict):
        p2 = np.array([point2['x'], point2['y'], point2.get('z', 0)])
    else:
        p2 = np.array(point2)

    if isinstance(point3, dict):
        p3 = np.array([point3['x'], point3['y'], point3.get('z', 0)])
    else:
        p3 = np.array(point3)

    v1 = p2 - p1
    v2 = p3 - p1

    area = 0.5 * np.linalg.norm(np.cross(v1, v2))

    return area


def normalize_coordinates(
    landmarks: List[Dict],
    reference_distance: float = None
) -> List[Dict]:
    """
    Normalize landmark coordinates to reference scale

    Args:
        landmarks: List of landmarks with x, y, z, visibility
        reference_distance: Reference distance for normalization

    Returns:
        Normalized landmarks
    """
    if reference_distance is None:
        # Use shoulder width as reference
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]
        reference_distance = calculate_distance(left_shoulder, right_shoulder)

    normalized = []
    for landmark in landmarks:
        normalized.append({
            'x': landmark['x'] / reference_distance,
            'y': landmark['y'] / reference_distance,
            'z': landmark.get('z', 0) / reference_distance,
            'visibility': landmark.get('visibility', 1.0)
        })

    return normalized
