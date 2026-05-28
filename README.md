# Workout Exercise Counter 💪

A real-time computer vision application that detects human body movements and counts exercise repetitions using pose estimation and joint angle analysis. Built with Python, Streamlit, MediaPipe, and OpenCV.

---

## 🌟 Key Features

1. **Real-Time Exercise Counter**:
   - **Squats**: Tracks the hip-knee-ankle angles to confirm full squats.
   - **Push-ups**: Tracks the shoulder-elbow-wrist angles to count reps.
   - **Bicep Curls**: Monitors bicep contraction (elbow angle) for left/right arm curls.
   - **Jumping Jacks**: Computes arm abduction angles (hip-shoulder-elbow) and monitors feet spread distance to count reps.
2. **Pose Skeleton Visualization**: Renders high-fidelity skeletal joints and connections directly over the video feed.
3. **Joint Angle Readings**: Displays real-time angle labels next to the active joints.
4. **Session Dashboard**: Glassmorphic KPI cards showing:
   - Current Exercise
   - Total Reps counted
   - Current movement stage (e.g. `UP`, `DOWN`, `GOING DOWN`, `REP DONE`)
   - Session duration timer
5. **Form Feedback Alerts**: Prompts users in real-time (e.g., "Squeeze at the top", "Lower your hips down to parallel", "Go down for next rep").
6. **Multiple Video Inputs**: Supports live webcam stream capture as well as local video file uploads (`.mp4`, `.mov`, `.avi`).

---

## 📁 File Structure

- `app.py`: Main Streamlit web application orchestrating the layout, dashboard, session states, and video streaming loops.
- `pose_estimator.py`: Wrapper for MediaPipe Pose solution containing landmark extraction and joint angle calculations using vector geometry.
- `exercise_tracker.py`: Contains the finite state machine algorithms and threshold rules for classifying reps and giving exercise-specific feedback.
- `requirements.txt`: Python package dependencies.

---

## ⚙️ Setup and Installation Instructions

Follow these steps to run the application locally on your macOS system:

### 1. Clone/Navigate to the Project Folder
Make sure you are inside the project root directory:
```bash
cd /Users/errolminguez/Documents/git/workout-exercise-counter
```

### 2. Set Up a Virtual Environment (Recommended)
Create and activate a virtual environment to avoid system package conflicts:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries using pip:
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Application
Start the Streamlit application server:
```bash
streamlit run app.py
```
This will automatically launch the application in your default web browser (typically at `http://localhost:8501`).

---

## 💡 Usage Guide

### Using Webcam:
1. Select **Live Webcam** in the sidebar.
2. Set your camera device index (leave at `0` for default laptop camera).
3. Click the **▶ Start** button.
4. Step back so that your entire body (or target joints) is visible in the frame.
5. Track your exercise and monitor your reps!

### Using Video Upload:
1. Select **Upload Video File** in the sidebar.
2. Click **Browse files** and upload your workout recording (`.mp4`, `.mov`, or `.avi`).
3. Click the **▶ Start** button to begin analyzing the video.
4. The system will process and count reps from the recording.
