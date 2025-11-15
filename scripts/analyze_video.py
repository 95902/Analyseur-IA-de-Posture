#!/usr/bin/env python3
"""
Example script to analyze a golf swing video

Usage:
    python scripts/analyze_video.py path/to/video.mp4
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pose_detection.mediapipe_detector import MediaPipePoseDetector
from src.analysis.posture_analyzer import PostureAnalyzer
from src.analysis.swing_analyzer import SwingAnalyzer
from src.visualization.skeleton_drawer import SkeletonDrawer
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Analyze golf swing video')
    parser.add_argument('video_path', help='Path to video file')
    parser.add_argument('--mode', choices=['posture', 'swing'], default='swing',
                        help='Analysis mode: posture or swing (default: swing)')
    parser.add_argument('--output', '-o', help='Output video path')
    parser.add_argument('--no-skeleton', action='store_true',
                        help='Do not draw skeleton')

    args = parser.parse_args()

    video_path = Path(args.video_path)

    if not video_path.exists():
        logger.error(f"Video file not found: {video_path}")
        sys.exit(1)

    # Default output path
    if args.output:
        output_path = args.output
    else:
        output_path = video_path.parent / f"{video_path.stem}_analyzed.mp4"

    logger.info(f"Analyzing video: {video_path}")
    logger.info(f"Mode: {args.mode}")

    # Initialize components
    detector = MediaPipePoseDetector()
    skeleton_drawer = SkeletonDrawer()

    # Detect poses
    logger.info("Detecting poses...")
    all_detections = detector.detect_pose_video(str(video_path))

    logger.info(f"Detected poses in {sum(1 for d in all_detections if d['pose_detected'])} frames")

    # Analyze
    if args.mode == 'posture':
        # Analyze first frame with pose
        first_detection = next(
            (d for d in all_detections if d['pose_detected']),
            None
        )

        if not first_detection:
            logger.error("No pose detected in video")
            sys.exit(1)

        logger.info("Analyzing posture...")
        posture_analyzer = PostureAnalyzer()
        results = posture_analyzer.analyze_complete_posture(first_detection['landmarks'])

        # Print results
        print("\n" + "=" * 60)
        print("POSTURE ANALYSIS RESULTS")
        print("=" * 60)
        print(f"\nOverall Score: {results['global_score']:.1f}/100 (Grade: {results['grade']})")
        print(f"\nStance Width Ratio: {results['stance']['stance_ratio']:.2f} ({results['stance']['quality']})")
        print(f"Back Angle: {results['back_angle']['back_angle']:.1f}° ({results['back_angle']['quality']})")
        print(f"Knee Flexion: {results['knee_flex']['average_flex']:.1f}° ({results['knee_flex']['quality']})")
        print(f"Shoulder Alignment: {results['shoulder_alignment']['shoulder_tilt']:.1f}° ({results['shoulder_alignment']['quality']})")

        print("\n📍 Priority Recommendations:")
        for i, feedback in enumerate(results['priority_feedbacks'], 1):
            print(f"{i}. {feedback}")

        print("=" * 60 + "\n")

    else:  # swing mode
        logger.info("Analyzing swing...")
        swing_analyzer = SwingAnalyzer()

        # Get video FPS
        import cv2
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()

        results = swing_analyzer.analyze_complete_swing(all_detections, fps)

        if 'error' in results:
            logger.error(f"Analysis error: {results['error']}")
            sys.exit(1)

        # Print results
        print("\n" + "=" * 60)
        print("SWING ANALYSIS RESULTS")
        print("=" * 60)
        print(f"\nOverall Score: {results['global_score']:.1f}/100 (Grade: {results['grade']})")

        print("\n⏱️ Swing Phases:")
        for phase, frame in results.get('phases', {}).items():
            print(f"  {phase.replace('_', ' ').title()}: Frame {frame}")

        rotation = results.get('rotation', {})
        if 'shoulder_rotation' in rotation:
            print(f"\n🔄 Rotation:")
            print(f"  Shoulder: {rotation['shoulder_rotation']:.0f}°")
            print(f"  Hip: {rotation['hip_rotation']:.0f}°")
            print(f"  X-Factor: {rotation['x_factor']:.0f}°")

        weight = results.get('weight_transfer', {})
        if 'backswing_shift' in weight:
            print(f"\n⚖️ Weight Transfer:")
            print(f"  Backswing Shift: {weight['backswing_shift']:.3f}")
            print(f"  Impact Shift: {weight['impact_shift']:.3f}")

        tempo = results.get('tempo', {})
        if 'tempo_ratio' in tempo:
            print(f"\n⏲️ Tempo:")
            print(f"  Backswing: {tempo['backswing_time']:.2f}s")
            print(f"  Downswing: {tempo['downswing_time']:.2f}s")
            print(f"  Ratio: {tempo['tempo_ratio']:.1f}:1")

        print("\n📍 Priority Recommendations:")
        for i, feedback in enumerate(results.get('priority_feedbacks', []), 1):
            print(f"{i}. {feedback}")

        print("=" * 60 + "\n")

    # Create annotated video
    if not args.no_skeleton:
        logger.info(f"Creating annotated video: {output_path}")
        skeleton_drawer.create_annotated_video(
            str(video_path),
            str(output_path),
            all_detections,
            results if args.mode == 'swing' else None
        )
        logger.info(f"✅ Annotated video saved: {output_path}")

    logger.info("Analysis complete!")


if __name__ == "__main__":
    main()
