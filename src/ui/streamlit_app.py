"""
Streamlit UI for Golf Swing Analyzer

Web interface for analyzing golf posture and swing
"""

import streamlit as st
import cv2
import tempfile
from pathlib import Path
import time

from src.pose_detection.mediapipe_detector import MediaPipePoseDetector
from src.analysis.posture_analyzer import PostureAnalyzer
from src.analysis.swing_analyzer import SwingAnalyzer
from src.visualization.skeleton_drawer import SkeletonDrawer
from src.utils.config import config

# Page configuration
st.set_page_config(
    page_title="Golf Swing Analyzer AI",
    page_icon="🏌️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .score-box {
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        font-size: 2rem;
        font-weight: bold;
    }
    .score-excellent {
        background-color: #4CAF50;
        color: white;
    }
    .score-good {
        background-color: #FFC107;
        color: white;
    }
    .score-needs-work {
        background-color: #FF5722;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application"""

    # Header
    st.markdown('<div class="main-header">🏌️ Golf Swing Analyzer AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Improve your golf technique with AI-powered analysis</div>', unsafe_allow_html=True)

    # Sidebar
    st.sidebar.title("⚙️ Settings")

    analysis_mode = st.sidebar.radio(
        "Analysis Mode",
        ["Posture (Address Position)", "Full Swing Analysis"]
    )

    show_skeleton = st.sidebar.checkbox("Show Skeleton", value=True)
    show_angles = st.sidebar.checkbox("Show Angles", value=True)

    # Main content
    uploaded_file = st.file_uploader(
        "Upload your golf swing video",
        type=['mp4', 'avi', 'mov', 'mkv'],
        help="Upload a video of your golf swing (max 30 seconds)"
    )

    if uploaded_file is not None:
        # Save uploaded file to temp location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
            tmp_file.write(uploaded_file.read())
            video_path = tmp_file.name

        # Display video
        st.video(video_path)

        # Analyze button
        if st.button("🔍 Analyze Video", type="primary"):
            analyze_video(video_path, analysis_mode, show_skeleton, show_angles)


def analyze_video(video_path: str, analysis_mode: str, show_skeleton: bool, show_angles: bool):
    """
    Analyze uploaded video

    Args:
        video_path: Path to video file
        analysis_mode: Type of analysis to perform
        show_skeleton: Whether to draw skeleton
        show_angles: Whether to show angles
    """
    progress_bar = st.progress(0)
    status_text = st.empty()

    try:
        # Initialize components
        status_text.text("Initializing AI models...")
        detector = MediaPipePoseDetector()
        posture_analyzer = PostureAnalyzer()
        swing_analyzer = SwingAnalyzer()
        skeleton_drawer = SkeletonDrawer()

        # Detect poses
        status_text.text("Detecting poses in video...")
        progress_bar.progress(20)

        all_detections = detector.detect_pose_video(
            video_path,
            progress_bar=False
        )

        progress_bar.progress(60)

        # Analyze based on mode
        if analysis_mode == "Posture (Address Position)":
            status_text.text("Analyzing posture...")

            # Use first frame with detected pose
            first_detection = next(
                (d for d in all_detections if d['pose_detected']),
                None
            )

            if first_detection:
                landmarks = first_detection['landmarks']
                results = posture_analyzer.analyze_complete_posture(landmarks)

                progress_bar.progress(100)
                status_text.text("Analysis complete!")

                # Display results
                display_posture_results(results)

            else:
                st.error("❌ Could not detect pose in video. Please ensure the golfer is clearly visible.")

        else:  # Full Swing Analysis
            status_text.text("Analyzing swing...")

            # Get video FPS
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            cap.release()

            results = swing_analyzer.analyze_complete_swing(all_detections, fps)

            progress_bar.progress(100)
            status_text.text("Analysis complete!")

            # Display results
            display_swing_results(results)

        # Create annotated video
        if show_skeleton:
            status_text.text("Creating annotated video...")

            with tempfile.NamedTemporaryFile(delete=False, suffix='_annotated.mp4') as tmp_out:
                output_path = tmp_out.name

            skeleton_drawer.create_annotated_video(
                video_path,
                output_path,
                all_detections,
                results if analysis_mode != "Posture (Address Position)" else None
            )

            st.success("✅ Annotated video created!")
            st.video(output_path)

    except Exception as e:
        st.error(f"❌ Error during analysis: {str(e)}")
        import traceback
        st.code(traceback.format_exc())

    finally:
        progress_bar.empty()
        status_text.empty()


def display_posture_results(results: dict):
    """Display posture analysis results"""
    st.header("📊 Posture Analysis Results")

    # Overall score
    score = results['global_score']
    grade = results['grade']

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        score_class = "score-excellent" if score >= 80 else "score-good" if score >= 60 else "score-needs-work"
        st.markdown(f"""
        <div class="score-box {score_class}">
            Score: {score:.1f}/100<br>
            Grade: {grade}
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Detailed metrics
    st.subheader("📏 Detailed Metrics")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Stance Width",
            f"{results['stance']['stance_ratio']:.2f}",
            delta=results['stance']['quality'],
            delta_color="normal" if results['stance']['quality'] == 'ideal' else "inverse"
        )

        st.metric(
            "Back Angle",
            f"{results['back_angle']['back_angle']:.1f}°",
            delta=results['back_angle']['quality'],
            delta_color="normal" if results['back_angle']['quality'] == 'ideal' else "inverse"
        )

    with col2:
        st.metric(
            "Knee Flexion",
            f"{results['knee_flex']['average_flex']:.1f}°",
            delta=results['knee_flex']['quality'],
            delta_color="normal" if results['knee_flex']['quality'] == 'ideal' else "inverse"
        )

        st.metric(
            "Shoulder Alignment",
            f"{results['shoulder_alignment']['shoulder_tilt']:.1f}°",
            delta=results['shoulder_alignment']['quality'],
            delta_color="normal" if results['shoulder_alignment']['quality'] == 'aligned' else "inverse"
        )

    st.divider()

    # Feedback
    st.subheader("💡 Recommendations")

    for i, feedback in enumerate(results['priority_feedbacks'], 1):
        st.info(f"**{i}.** {feedback}")


def display_swing_results(results: dict):
    """Display swing analysis results"""
    st.header("📊 Swing Analysis Results")

    if 'error' in results:
        st.error(f"❌ {results['error']}")
        return

    # Overall score
    score = results['global_score']
    grade = results['grade']

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        score_class = "score-excellent" if score >= 80 else "score-good" if score >= 60 else "score-needs-work"
        st.markdown(f"""
        <div class="score-box {score_class}">
            Score: {score:.1f}/100<br>
            Grade: {grade}
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Swing phases
    st.subheader("⏱️ Swing Phases")

    phases = results.get('phases', {})
    if phases:
        phase_cols = st.columns(len(phases))
        for i, (phase, frame) in enumerate(phases.items()):
            phase_cols[i].metric(phase.replace('_', ' ').title(), f"Frame {frame}")

    st.divider()

    # Detailed metrics
    st.subheader("📏 Detailed Analysis")

    col1, col2, col3 = st.columns(3)

    # Rotation
    rotation = results.get('rotation', {})
    if 'shoulder_rotation' in rotation:
        with col1:
            st.markdown("**Rotation**")
            st.metric("Shoulder", f"{rotation['shoulder_rotation']:.0f}°")
            st.metric("Hip", f"{rotation['hip_rotation']:.0f}°")
            st.metric("X-Factor", f"{rotation['x_factor']:.0f}°")

    # Weight Transfer
    weight = results.get('weight_transfer', {})
    if 'backswing_shift' in weight:
        with col2:
            st.markdown("**Weight Transfer**")
            st.metric("Backswing Shift", f"{weight['backswing_shift']:.3f}")
            st.metric("Impact Shift", f"{weight['impact_shift']:.3f}")

    # Tempo
    tempo = results.get('tempo', {})
    if 'tempo_ratio' in tempo:
        with col3:
            st.markdown("**Tempo**")
            st.metric("Backswing Time", f"{tempo['backswing_time']:.2f}s")
            st.metric("Downswing Time", f"{tempo['downswing_time']:.2f}s")
            st.metric("Ratio", f"{tempo['tempo_ratio']:.1f}:1")

    st.divider()

    # Feedback
    st.subheader("💡 Recommendations")

    for i, feedback in enumerate(results.get('priority_feedbacks', []), 1):
        st.info(f"**{i}.** {feedback}")


if __name__ == "__main__":
    main()
