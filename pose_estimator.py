from pathlib import Path
import urllib.request
import time

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks.python.core import base_options
from mediapipe.tasks.python.vision import PoseLandmarker, PoseLandmarkerOptions, PoseLandmarksConnections, RunningMode


MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
)
MODEL_DIR = Path.home() / ".cache" / "workout-exercise-counter"
MODEL_PATH = MODEL_DIR / "pose_landmarker_lite.task"
DETECTION_SIZE = 512

class PoseEstimator:
    def __init__(self, static_image_mode=False, model_complexity=1,
                 smooth_landmarks=True, min_detection_confidence=0.5,
                 min_tracking_confidence=0.5):
        """
        Initializes the MediaPipe Pose Solution with configurable detection parameters.
        """
        del static_image_mode, model_complexity, smooth_landmarks

        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        if not MODEL_PATH.exists():
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)

        options = PoseLandmarkerOptions(
            base_options=base_options.BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=RunningMode.VIDEO,
            num_poses=1,
            min_pose_detection_confidence=min_detection_confidence,
            min_pose_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            output_segmentation_masks=False,
        )
        self.pose = PoseLandmarker.create_from_options(options)
        self.results = None
        self._timestamp_ms = int(time.time() * 1000)

    def find_pose(self, img, draw=True, detection_size=DETECTION_SIZE):
        """
        Processes the input image to find pose landmarks and draws the skeleton connections.
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        detection_frame = cv2.resize(img_rgb, (detection_size, detection_size), interpolation=cv2.INTER_AREA)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=detection_frame)
        self._timestamp_ms += 33
        self.results = self.pose.detect_for_video(mp_image, self._timestamp_ms)

        if self.results.pose_landmarks and draw:
            h, w, _ = img.shape
            landmarks = self.results.pose_landmarks[0]
            for connection in PoseLandmarksConnections.POSE_LANDMARKS:
                start = landmarks[connection.start]
                end = landmarks[connection.end]
                if start.visibility > 0.5 and end.visibility > 0.5:
                    cv2.line(
                        img,
                        (int(start.x * w), int(start.y * h)),
                        (int(end.x * w), int(end.y * h)),
                        (245, 117, 66),
                        2,
                    )
            for landmark in landmarks:
                if landmark.visibility > 0.5:
                    cv2.circle(img, (int(landmark.x * w), int(landmark.y * h)), 4, (245, 66, 230), cv2.FILLED)
        return img

    def get_landmarks(self, img):
        """
        Extracts pose landmarks with coordinate mapping in pixels.
        """
        landmarks = []
        if self.results and self.results.pose_landmarks:
            h, w, _ = img.shape
            for lm_id, lm in enumerate(self.results.pose_landmarks[0]):
                cx, cy = int(lm.x * w), int(lm.y * h)
                landmarks.append({
                    "id": lm_id,
                    "x": cx,
                    "y": cy,
                    "z": lm.z,
                    "visibility": lm.visibility
                })
        return landmarks

    def close(self):
        if self.pose:
            self.pose.close()

    def calculate_angle(self, landmarks, p1_idx, p2_idx, p3_idx, img=None, draw=True):
        """
        Calculates the angle at joint p2_idx using vector math based on positions of p1_idx, p2_idx, and p3_idx.
        Returns the calculated angle in degrees.
        """
        # Ensure we have all three landmarks
        max_idx = max(p1_idx, p2_idx, p3_idx)
        if not landmarks or len(landmarks) <= max_idx:
            return 0
        
        # Retrieve coordinate vectors
        p1 = np.array([landmarks[p1_idx]['x'], landmarks[p1_idx]['y']])
        p2 = np.array([landmarks[p2_idx]['x'], landmarks[p2_idx]['y']])  # The vertex of the angle
        p3 = np.array([landmarks[p3_idx]['x'], landmarks[p3_idx]['y']])
        
        # Calculate vectors from p2 to p1 and p2 to p3
        vector_a = p1 - p2
        vector_b = p3 - p2
        
        # Angle formula: cos(theta) = dot(a, b) / (norm(a) * norm(b))
        dot_product = np.dot(vector_a, vector_b)
        norm_product = np.linalg.norm(vector_a) * np.linalg.norm(vector_b)
        
        if norm_product == 0:
            return 0
            
        cosine_angle = dot_product / norm_product
        # Clip to ensure valid values for arccos
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
        
        # Compute the angle in degrees
        angle = np.degrees(np.arccos(cosine_angle))
        
        # Render visual markers and text overlay on the image if requested
        if draw and img is not None:
            # Draw highlighted points for target joints
            cv2.circle(img, (int(p1[0]), int(p1[1])), 6, (0, 255, 0), cv2.FILLED)
            cv2.circle(img, (int(p2[0]), int(p2[1])), 8, (0, 0, 255), cv2.FILLED)
            cv2.circle(img, (int(p3[0]), int(p3[1])), 6, (0, 255, 0), cv2.FILLED)
            
            # Display angle text near the vertex
            cv2.putText(
                img, f"{int(angle)}deg",
                (int(p2[0]) - 40, int(p2[1]) - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2, cv2.LINE_AA
            )
            
        return angle
