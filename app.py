import os
import tempfile
import time

import cv2
import streamlit as st

from exercise_tracker import ExerciseTracker
from pose_estimator import PoseEstimator


st.set_page_config(
    page_title="Workout Exercise Counter",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at top left, rgba(79, 172, 254, 0.18), transparent 35%),
                radial-gradient(circle at top right, rgba(100, 255, 218, 0.14), transparent 28%),
                linear-gradient(180deg, #08111f 0%, #050b14 100%);
        }

        .block-container {
            padding-top: 0.9rem;
            padding-bottom: 0.9rem;
            padding-left: 1.1rem;
            padding-right: 1.1rem;
            max-width: none;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stImage"] img {
            border-radius: 22px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.28);
        }


        .eyebrow {
            color: #64ffda;
            text-transform: uppercase;
            letter-spacing: 0.18em;
            font-size: 0.74rem;
            font-weight: 700;
            margin-bottom: 0.3rem;
        }

        .title-gradient {
            background: linear-gradient(90deg, #64ffda, #4facfe, #00f2fe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: clamp(2rem, 3vw, 3rem);
            font-weight: 800;
            line-height: 1.05;
            margin-bottom: 0.35rem;
            letter-spacing: -0.04em;
        }

        .subtitle-desc {
            color: #93a4be;
            font-size: 0.98rem;
            margin-bottom: 0.9rem;
            max-width: 46rem;
        }

        .section-title {
            color: #e2e8f0;
            font-size: 0.95rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
        }

        .panel-note {
            color: #8ca0bc;
            font-size: 0.88rem;
            margin-bottom: 0.65rem;
        }

        .video-empty {
            min-height: 62vh;
            border-radius: 24px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            background:
                linear-gradient(145deg, rgba(79, 172, 254, 0.08), rgba(100, 255, 218, 0.05)),
                rgba(255, 255, 255, 0.02);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.2);
        }

        .video-empty-copy {
            text-align: center;
            max-width: 28rem;
        }

        .video-empty-copy h3 {
            color: #f8fafc;
            margin: 0 0 0.45rem 0;
            font-size: 1.4rem;
        }

        .video-empty-copy p {
            color: #93a4be;
            margin: 0;
            line-height: 1.55;
        }

        .kpi-card {
            background: rgba(255, 255, 255, 0.035);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 1rem;
            min-height: 110px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.2);
        }

        .kpi-label {
            font-size: 0.76rem;
            color: #8ca0bc;
            text-transform: uppercase;
            letter-spacing: 0.16em;
            font-weight: 700;
            margin-bottom: 0.55rem;
        }

        .kpi-value {
            font-size: 1.45rem;
            font-weight: 800;
            color: #f8fafc;
            line-height: 1.15;
        }

        .kpi-value-accent {
            background: linear-gradient(135deg, #00f2fe, #4facfe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.1;
        }

        .kpi-state {
            color: #ffb057;
            font-size: 1.2rem;
            font-weight: 800;
            text-transform: uppercase;
            line-height: 1.15;
        }

        .feedback-banner {
            background: rgba(100, 255, 218, 0.08);
            border: 1px solid rgba(100, 255, 218, 0.18);
            border-left: 4px solid #64ffda;
            border-radius: 16px;
            padding: 0.9rem 1rem;
            margin: 0.65rem 0 0.85rem;
        }

        .feedback-label {
            color: #64ffda;
            font-size: 0.72rem;
            letter-spacing: 0.16em;
            text-transform: uppercase;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }

        .feedback-copy {
            color: #ecf3ff;
            font-size: 1rem;
            font-weight: 600;
            line-height: 1.4;
        }

        @media (max-width: 1100px) {
            .video-empty {
                min-height: 42vh;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


if "running" not in st.session_state:
    st.session_state.running = False
if "tracker" not in st.session_state:
    st.session_state.tracker = ExerciseTracker()
if "estimator" not in st.session_state:
    st.session_state.estimator = PoseEstimator()
if "elapsed_time" not in st.session_state:
    st.session_state.elapsed_time = 0.0
if "last_time" not in st.session_state:
    st.session_state.last_time = 0.0


def start_session():
    st.session_state.running = True
    st.session_state.last_time = time.time()


def stop_session():
    st.session_state.running = False


def reset_session():
    st.session_state.tracker.reset()
    st.session_state.elapsed_time = 0.0


def render_video_idle(exercise, input_source):
    source_label = "webcam" if input_source == "Live Webcam" else "video upload"
    video_container.markdown(
        f"""
        <div class="video-empty">
            <div class="video-empty-copy">
                <h3>{exercise} preview</h3>
                <p>
                    Start a {source_label} session to place the live view here.
                    The video stays on-screen while reps, state, and form feedback update beside it.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpis(reps=0, exercise="None", state="START", duration=0.0):
    mins = int(duration // 60)
    secs = int(duration % 60)
    time_str = f"{mins:02d}:{secs:02d}"

    with kpi_container.container():
        top_left, top_right = st.columns(2, gap="small")
        bottom_left, bottom_right = st.columns(2, gap="small")

        with top_left:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Exercise</div>
                    <div class="kpi-value">{exercise}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with top_right:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Reps</div>
                    <div class="kpi-value-accent">{reps}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bottom_left:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">State</div>
                    <div class="kpi-state">{state}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with bottom_right:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">Duration</div>
                    <div class="kpi-value">{time_str}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_feedback_banner(feedback="Get ready to exercise!"):
    feedback_container.markdown(
        f"""
        <div class="feedback-banner">
            <div class="feedback-label">Real-time Form Feedback</div>
            <div class="feedback-copy">{feedback}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown('<div class="eyebrow">Computer Vision Workout Tracker</div>', unsafe_allow_html=True)
st.markdown('<div class="title-gradient">Workout Exercise Counter</div>', unsafe_allow_html=True)

view_col, panel_col = st.columns([1.8, 1], gap="large")

with panel_col:
    st.markdown('<div class="section-title">Session Setup</div>', unsafe_allow_html=True)

    selection_col, source_col = st.columns(2, gap="small")
    with selection_col:
        exercise_selection = st.selectbox(
            "Exercise",
            ["Squats", "Push-ups", "Bicep Curls", "Jumping Jacks"],
            help="Select the workout exercise you want to count.",
        )
    with source_col:
        input_source = st.selectbox(
            "Source",
            ["Live Webcam", "Upload Video File"],
        )

    tuning_col, device_col = st.columns(2, gap="small")
    with tuning_col:
        detection_size = st.slider(
            "Detection Size",
            min_value=256,
            max_value=768,
            value=512,
            step=128,
            help="Lower values run faster. Higher values may improve pose detection accuracy.",
        )

    uploaded_file = None
    webcam_device = 0
    with device_col:
        if input_source == "Live Webcam":
            webcam_device = st.number_input(
                "Camera Index",
                min_value=0,
                max_value=5,
                value=0,
                step=1,
                help="Default is usually 0. Change this if you have multiple cameras connected.",
            )
        else:
            st.markdown('<div style="height: 0.15rem;"></div>', unsafe_allow_html=True)

    if input_source == "Upload Video File":
        uploaded_file = st.file_uploader(
            "Upload Video File",
            type=["mp4", "mov", "avi"],
            help="Upload a video recording of you performing the exercise.",
        )

    action_left, action_mid, action_right = st.columns([1, 1, 1.1], gap="small")
    with action_left:
        st.button(
            "Start",
            on_click=start_session,
            disabled=st.session_state.running or (input_source == "Upload Video File" and uploaded_file is None),
            use_container_width=True,
            type="primary",
        )
    with action_mid:
        st.button(
            "Stop",
            on_click=stop_session,
            disabled=not st.session_state.running,
            use_container_width=True,
        )
    with action_right:
        if st.button("Reset", on_click=reset_session, use_container_width=True):
            st.toast("Session reset completed.")

    feedback_container = st.empty()
    st.markdown('<div class="section-title">Live Stats</div>', unsafe_allow_html=True)
    kpi_container = st.empty()

    with st.expander("Best practices", expanded=False):
        st.markdown(
            """
            - Keep your whole body, or at least the tracked joints, inside the frame.
            - Use bright and even lighting so landmark visibility stays stable.
            - Wear clothes that contrast with the background.
            - For squats and push-ups, a side or diagonal angle usually tracks better.
            """
        )

with view_col:
    st.markdown('<div class="section-title">Live View</div>', unsafe_allow_html=True)
    video_container = st.empty()


render_kpis(
    reps=st.session_state.tracker.counter,
    exercise=exercise_selection,
    state=st.session_state.tracker.state,
    duration=st.session_state.elapsed_time,
)
render_feedback_banner(st.session_state.tracker.feedback)
render_video_idle(exercise_selection, input_source)


if st.session_state.running:
    estimator = st.session_state.estimator
    tracker = st.session_state.tracker
    cap = None

    if input_source == "Live Webcam":
        cap = cv2.VideoCapture(webcam_device)
        if not cap.isOpened():
            st.session_state.running = False
            st.error(
                f"Error: Could not access webcam at device index {webcam_device}. "
                "Please check the connection or try another device index."
            )
    elif uploaded_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False)
        tfile.write(uploaded_file.read())
        tfile.close()
        cap = cv2.VideoCapture(tfile.name)

    if cap is not None and cap.isOpened():
        try:
            st.session_state.last_time = time.time()

            while st.session_state.running:
                ret, frame = cap.read()

                if not ret:
                    if input_source == "Upload Video File":
                        st.session_state.running = False
                        st.toast("Video playback completed successfully.")
                    else:
                        st.error("Lost webcam stream connection.")
                        st.session_state.running = False
                    break

                if input_source == "Live Webcam":
                    frame = cv2.flip(frame, 1)

                frame = estimator.find_pose(frame, draw=True, detection_size=detection_size)
                landmarks = estimator.get_landmarks(frame)

                reps, state, feedback = tracker.track(exercise_selection, landmarks, estimator, frame)

                current_time = time.time()
                st.session_state.elapsed_time += current_time - st.session_state.last_time
                st.session_state.last_time = current_time

                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                video_container.image(frame_rgb, channels="RGB", width="stretch")

                render_kpis(
                    reps=reps,
                    exercise=exercise_selection,
                    state=state,
                    duration=st.session_state.elapsed_time,
                )
                render_feedback_banner(feedback)

                if input_source == "Upload Video File":
                    time.sleep(0.02)

        except Exception as exc:
            st.error(f"An error occurred during video processing: {exc}")
            st.session_state.running = False

        finally:
            cap.release()
            if input_source == "Upload Video File" and "tfile" in locals() and os.path.exists(tfile.name):
                try:
                    os.unlink(tfile.name)
                except Exception:
                    pass

            render_kpis(
                reps=st.session_state.tracker.counter,
                exercise=exercise_selection,
                state=st.session_state.tracker.state,
                duration=st.session_state.elapsed_time,
            )
            render_feedback_banner(st.session_state.tracker.feedback)
            st.session_state.running = False
            st.toast("Session paused.")
            st.rerun()

st.markdown("</div>", unsafe_allow_html=True)
