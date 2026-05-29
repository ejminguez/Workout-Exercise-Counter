import streamlit as st
import cv2
import tempfile
import time
import os
from pose_estimator import PoseEstimator
from exercise_tracker import ExerciseTracker

# Page Configuration
st.set_page_config(
    page_title="Workout Exercise Counter",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling
st.markdown("""
    <style>
        /* Import Outfit font */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap');
        
        /* Apply fonts */
        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Premium title styling */
        .title-gradient {
            background: linear-gradient(90deg, #64ffda, #4facfe, #00f2fe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 3.0rem;
            margin-bottom: 5px;
            letter-spacing: -0.5px;
        }
        
        .subtitle-desc {
            color: #8892b0;
            font-size: 1.1rem;
            margin-bottom: 25px;
            font-weight: 300;
        }
        
        /* Modern Glassmorphic KPI Cards */
        .kpi-card {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 22px;
            text-align: center;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.25);
            transition: all 0.3s ease;
        }
        
        .kpi-card:hover {
            border-color: rgba(100, 255, 218, 0.3);
            box-shadow: 0 8px 32px 0 rgba(100, 255, 218, 0.08);
            transform: translateY(-2px);
        }
        
        .kpi-label {
            font-size: 0.85rem;
            color: #8892b0;
            text-transform: uppercase;
            letter-spacing: 2px;
            font-weight: 700;
            margin-bottom: 8px;
        }
        
        .kpi-value {
            font-size: 2.2rem;
            font-weight: 800;
            color: #e2e8f0;
        }
        
        .kpi-value-gradient {
            background: linear-gradient(135deg, #00f2fe, #4facfe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 2.8rem;
            font-weight: 800;
        }
        
        .kpi-state {
            font-size: 1.6rem;
            font-weight: 700;
            color: #ff9f43;
            text-transform: uppercase;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State Variables
if 'running' not in st.session_state:
    st.session_state.running = False
if 'tracker' not in st.session_state:
    st.session_state.tracker = ExerciseTracker()
if 'estimator' not in st.session_state:
    st.session_state.estimator = PoseEstimator()
if 'elapsed_time' not in st.session_state:
    st.session_state.elapsed_time = 0.0
if 'last_time' not in st.session_state:
    st.session_state.last_time = 0.0

# Sidebar Control Callbacks
def start_session():
    st.session_state.running = True
    st.session_state.last_time = time.time()

def stop_session():
    st.session_state.running = False

def reset_session():
    st.session_state.tracker.reset()
    st.session_state.elapsed_time = 0.0

# Layout Structuring: Header
st.markdown("<div class='title-gradient'>Workout Exercise Counter</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle-desc'>Real-time pose estimation and movement analytics using computer vision.</div>", unsafe_allow_html=True)

# Layout Structuring: Sidebar configuration
st.sidebar.markdown("<h2 class='sidebar-title'>⚙️ Workout Settings</h2>", unsafe_allow_html=True)

exercise_selection = st.sidebar.selectbox(
    "Choose Exercise",
    ["Squats", "Push-ups", "Bicep Curls", "Jumping Jacks"],
    help="Select the workout exercise you want to count."
)

input_source = st.sidebar.radio(
    "Input Video Source",
    ["Live Webcam", "Upload Video File"]
)

detection_size = st.sidebar.slider(
    "Detection Size",
    min_value=256,
    max_value=768,
    value=512,
    step=128,
    help="Lower values run faster. Higher values may improve pose detection accuracy."
)

# Render specific parameters based on selection
uploaded_file = None
webcam_device = 0

if input_source == "Live Webcam":
    webcam_device = st.sidebar.number_input(
        "Camera Device Index",
        min_value=0,
        max_value=5,
        value=0,
        step=1,
        help="Default is usually 0. Adjust if you have multiple webcams connected."
    )
else:
    uploaded_file = st.sidebar.file_uploader(
        "Upload Video File",
        type=["mp4", "mov", "avi"],
        help="Upload a video recording of you performing the exercise."
    )

# Sidebar Action buttons
st.sidebar.markdown("---")
st.sidebar.markdown("### Session Controls")
col_start, col_stop = st.sidebar.columns(2)
with col_start:
    st.button(
        "▶ Start",
        on_click=start_session,
        disabled=st.session_state.running or (input_source == "Upload Video File" and uploaded_file is None),
        use_container_width=True,
        type="primary"
    )
with col_stop:
    st.button(
        "⏹ Stop",
        on_click=stop_session,
        disabled=not st.session_state.running,
        use_container_width=True
    )

if st.sidebar.button("🔄 Reset Counter & Timer", on_click=reset_session, use_container_width=True):
    st.sidebar.success("Session reset completed!")

# Informational instructions
st.sidebar.markdown("---")
st.sidebar.markdown("""
### 💡 Best Practices:
1. **Fully in Frame**: Position your camera so that your entire body (or target joints) is visible.
2. **Proper Lighting**: Ensure the workout area is well-lit for accurate tracking.
3. **Contrast**: Try to wear clothes that contrast with the background.
4. **Side View**: Exercises like *squats* and *push-ups* are tracked best from a side/diagonal profile.
""")

# Create Placeholder Container for KPI Cards (to update dynamically)
kpi_container = st.empty()

# Create Placeholder Container for Form Feedback Banner
feedback_container = st.empty()

# Create Placeholder Container for Video Frame
video_container = st.empty()

# Render Initial Static KPIs when not running
def render_kpis(reps=0, exercise="None", state="START", duration=0.0):
    mins = int(duration // 60)
    secs = int(duration % 60)
    time_str = f"{mins:02d}:{secs:02d}"
    
    with kpi_container.container():
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Current Exercise</div>
                    <div class='kpi-value'>{exercise}</div>
                </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Reps Count</div>
                    <div class='kpi-value-gradient'>{reps}</div>
                </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Movement State</div>
                    <div class='kpi-state'>{state}</div>
                </div>
            """, unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Active Duration</div>
                    <div class='kpi-value'>{time_str}</div>
                </div>
            """, unsafe_allow_html=True)

def render_feedback_banner(feedback="Get ready to exercise!"):
    feedback_container.markdown(f"""
        <div style='background-color: rgba(100, 255, 218, 0.08); border-left: 5px solid #64ffda; padding: 16px; border-radius: 12px; margin-bottom: 25px;'>
            <div style='text-transform: uppercase; font-size: 0.8rem; letter-spacing: 1.5px; font-weight: 700; color: #64ffda; margin-bottom: 4px;'>💥 Real-time Form Feedback</div>
            <div style='font-size: 1.25rem; font-weight: 600; color: #e2e8f0;'>{feedback}</div>
        </div>
    """, unsafe_allow_html=True)

# Render initial view before starting
render_kpis(
    reps=st.session_state.tracker.counter,
    exercise=exercise_selection,
    state=st.session_state.tracker.state,
    duration=st.session_state.elapsed_time
)
render_feedback_banner(st.session_state.tracker.feedback)

# ----------------- Core Video Processing Loops -----------------
if st.session_state.running:
    estimator = st.session_state.estimator
    tracker = st.session_state.tracker
    
    cap = None
    
    # Handle Input Source Initialization
    if input_source == "Live Webcam":
        cap = cv2.VideoCapture(webcam_device)
        # Verify webcam opened successfully
        if not cap.isOpened():
            st.session_state.running = False
            st.error(f"Error: Could not access webcam at device index {webcam_device}. Please check connection or try another device index.")
            st.button("Retry Session")
    else:
        if uploaded_file is not None:
            # Create a temporary file to save the uploaded file bytes
            tfile = tempfile.NamedTemporaryFile(delete=False)
            tfile.write(uploaded_file.read())
            tfile.close()
            cap = cv2.VideoCapture(tfile.name)
            
    # Process Loop
    if cap is not None and cap.isOpened():
        try:
            # Re-sync duration timer anchor
            st.session_state.last_time = time.time()
            
            while st.session_state.running:
                ret, frame = cap.read()
                
                # If stream/video completes, break
                if not ret:
                    if input_source == "Upload Video File":
                        st.session_state.running = False
                        st.toast("Video playback completed successfully!")
                    else:
                        st.error("Lost webcam stream connection.")
                        st.session_state.running = False
                    break
                
                # Perform natural mirror inversion for live webcams
                if input_source == "Live Webcam":
                    frame = cv2.flip(frame, 1)
                
                # Run landmarks tracking & skeletal mapping annotations
                frame = estimator.find_pose(frame, draw=True, detection_size=detection_size)
                landmarks = estimator.get_landmarks(frame)
                
                # Track and count current exercise
                reps, state, feedback = tracker.track(exercise_selection, landmarks, estimator, frame)
                
                # Update session timer duration
                current_time = time.time()
                st.session_state.elapsed_time += current_time - st.session_state.last_time
                st.session_state.last_time = current_time
                
                # Render frame in Streamlit
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                video_container.image(frame_rgb, channels="RGB", width="stretch")
                
                # Render dynamic dashboard KPIs & Feedback Banner
                render_kpis(
                    reps=reps,
                    exercise=exercise_selection,
                    state=state,
                    duration=st.session_state.elapsed_time
                )
                render_feedback_banner(feedback)
                
                # Slow down file rendering loop to approximate real-time execution speeds
                if input_source == "Upload Video File":
                    time.sleep(0.02)
                    
        except Exception as e:
            st.error(f"An error occurred during video processing: {e}")
            st.session_state.running = False
            
        finally:
            cap.release()
            # Clean up temporary file if created
            if input_source == "Upload Video File" and 'tfile' in locals() and os.path.exists(tfile.name):
                try:
                    os.unlink(tfile.name)
                except Exception:
                    pass
            
            # Re-render status at final stopping point
            render_kpis(
                reps=st.session_state.tracker.counter,
                exercise=exercise_selection,
                state=st.session_state.tracker.state,
                duration=st.session_state.elapsed_time
            )
            render_feedback_banner(st.session_state.tracker.feedback)
            st.session_state.running = False
            st.toast("Session paused.")
            st.rerun()
