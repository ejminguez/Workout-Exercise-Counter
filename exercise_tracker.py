import numpy as np

class ExerciseTracker:
    def __init__(self):
        self.reset()

    def reset(self):
        """
        Resets the session variables and state counters.
        """
        self.counter = 0
        self.state = "START"
        self.feedback = "Get in position to start!"
        
        # Tracking states for individual exercises
        self.bicep_curl_left_state = "DOWN"
        self.bicep_curl_right_state = "DOWN"
        self.pushup_state = "UP"
        self.squat_state = "UP"
        self.jumping_jack_state = "DOWN"

    def track(self, exercise_type, landmarks, pose_estimator, img=None):
        """
        Main entry point for tracking. Dispatches the coordinate landmarks to the
        appropriate exercise state machine logic.
        """
        if not landmarks or len(landmarks) < 33:
            self.feedback = "Waiting for full body to be in frame..."
            return self.counter, self.state, self.feedback

        if exercise_type == "Bicep Curls":
            return self._track_bicep_curl(landmarks, pose_estimator, img)
        elif exercise_type == "Push-ups":
            return self._track_pushup(landmarks, pose_estimator, img)
        elif exercise_type == "Squats":
            return self._track_squat(landmarks, pose_estimator, img)
        elif exercise_type == "Jumping Jacks":
            return self._track_jumping_jack(landmarks, pose_estimator, img)
        else:
            self.feedback = f"Unknown exercise: {exercise_type}"
            return self.counter, self.state, self.feedback

    def _track_bicep_curl(self, landmarks, pose_estimator, img):
        """
        Tracks bicep curls using Shoulder-Elbow-Wrist angle.
        Monitors both arms separately and increments when a complete rep is done by either arm.
        """
        # Left arm: Shoulder (11), Elbow (13), Wrist (15)
        left_angle = pose_estimator.calculate_angle(landmarks, 11, 13, 15, img, draw=True)
        # Right arm: Shoulder (12), Elbow (14), Wrist (16)
        right_angle = pose_estimator.calculate_angle(landmarks, 12, 14, 16, img, draw=True)

        left_vis = landmarks[13]['visibility']
        right_vis = landmarks[14]['visibility']
        
        # Check active arms based on visibility
        left_active = left_vis > 0.5
        right_active = right_vis > 0.5

        if not left_active and not right_active:
            self.feedback = "Ensure your elbows and arms are visible."
            return self.counter, self.state, self.feedback

        rep_incremented = False

        # Left Arm State Machine
        if left_active:
            if left_angle > 160:
                self.bicep_curl_left_state = "DOWN"
            elif left_angle < 35 and self.bicep_curl_left_state == "DOWN":
                self.bicep_curl_left_state = "UP"
                self.counter += 1
                rep_incremented = True

        # Right Arm State Machine (only increment if left arm didn't already increment in this frame)
        if right_active:
            if right_angle > 160:
                self.bicep_curl_right_state = "DOWN"
            elif right_angle < 35 and self.bicep_curl_right_state == "DOWN":
                self.bicep_curl_right_state = "UP"
                if not rep_incremented:
                    self.counter += 1
                    rep_incremented = True

        # Construct feedback
        if rep_incremented:
            self.feedback = "Good rep! Control the weight on the way down."
            self.state = "REP DONE"
        else:
            # Check current extension/flexion state to provide guide
            if (left_active and left_angle > 140) or (right_active and right_angle > 140):
                self.feedback = "Squeeze at the top! Curl up."
                self.state = "DOWN"
            elif (left_active and left_angle < 50) or (right_active and right_angle < 50):
                self.feedback = "Slowly lower all the way down."
                self.state = "UP"
            else:
                self.feedback = "Keep curling! Maintain controlled movements."
                self.state = "IN MOTION"

        return self.counter, self.state, self.feedback

    def _track_pushup(self, landmarks, pose_estimator, img):
        """
        Tracks push-ups using Shoulder-Elbow-Wrist angle.
        """
        # Left arm: Shoulder (11), Elbow (13), Wrist (15)
        left_angle = pose_estimator.calculate_angle(landmarks, 11, 13, 15, img, draw=True)
        # Right arm: Shoulder (12), Elbow (14), Wrist (16)
        right_angle = pose_estimator.calculate_angle(landmarks, 12, 14, 16, img, draw=True)

        left_vis = landmarks[13]['visibility']
        right_vis = landmarks[14]['visibility']
        
        # Use average or the most visible elbow angle
        if left_vis > 0.5 and right_vis > 0.5:
            avg_angle = (left_angle + right_angle) / 2.0
        elif left_vis > 0.5:
            avg_angle = left_angle
        elif right_vis > 0.5:
            avg_angle = right_angle
        else:
            self.feedback = "Position your body sideways to the camera for best tracking."
            return self.counter, self.state, self.feedback

        # State machine
        if avg_angle > 160:
            if self.pushup_state == "DOWN":
                self.counter += 1
                self.feedback = "Excellent! Go down for the next repetition."
            self.pushup_state = "UP"
            self.state = "UP"
        elif avg_angle < 90:
            if self.pushup_state == "UP":
                self.feedback = "Push up! Keep your core tight."
            self.pushup_state = "DOWN"
            self.state = "DOWN"
        else:
            # Provide partial feedback
            if self.pushup_state == "UP" and avg_angle > 120:
                self.feedback = "Lower your body until elbows are at 90 degrees."
                self.state = "GOING DOWN"
            elif self.pushup_state == "DOWN" and avg_angle < 130:
                self.feedback = "Push all the way up to full extension."
                self.state = "PUSHING UP"

        return self.counter, self.state, self.feedback

    def _track_squat(self, landmarks, pose_estimator, img):
        """
        Tracks squats using Hip-Knee-Ankle angle.
        """
        # Left leg: Hip (23), Knee (25), Ankle (27)
        left_angle = pose_estimator.calculate_angle(landmarks, 23, 25, 27, img, draw=True)
        # Right leg: Hip (24), Knee (26), Ankle (28)
        right_angle = pose_estimator.calculate_angle(landmarks, 24, 26, 28, img, draw=True)

        left_vis = landmarks[25]['visibility']
        right_vis = landmarks[26]['visibility']
        
        # Use average of visible joints
        if left_vis > 0.5 and right_vis > 0.5:
            avg_angle = (left_angle + right_angle) / 2.0
        elif left_vis > 0.5:
            avg_angle = left_angle
        elif right_vis > 0.5:
            avg_angle = right_angle
        else:
            self.feedback = "Make sure your hips, knees, and ankles are in the frame."
            return self.counter, self.state, self.feedback

        # State machine
        if avg_angle > 160:
            if self.squat_state == "DOWN":
                self.counter += 1
                self.feedback = "Great squat! Go down again."
            self.squat_state = "UP"
            self.state = "UP"
        elif avg_angle < 100:
            if self.squat_state == "UP":
                self.feedback = "Now stand back up, pushing through your heels."
            self.squat_state = "DOWN"
            self.state = "DOWN"
        else:
            # Intermediate state feedback
            if self.squat_state == "UP" and avg_angle > 130:
                self.feedback = "Lower your hips down to parallel."
                self.state = "GOING DOWN"
            elif self.squat_state == "DOWN" and avg_angle < 130:
                self.feedback = "Stand up all the way."
                self.state = "STANDING UP"

        return self.counter, self.state, self.feedback

    def _track_jumping_jack(self, landmarks, pose_estimator, img):
        """
        Tracks jumping jacks using arms angles (Hip-Shoulder-Elbow) and legs spread.
        Uses normalized distance between ankles to confirm lower body movement.
        """
        # Left Arm: Hip (23) - Shoulder (11) - Elbow (13)
        left_arm_angle = pose_estimator.calculate_angle(landmarks, 23, 11, 13, img, draw=True)
        # Right Arm: Hip (24) - Shoulder (12) - Elbow (14)
        right_arm_angle = pose_estimator.calculate_angle(landmarks, 24, 12, 14, img, draw=True)

        # Draw a custom visualization showing the distance between feet if ankle landmarks are visible
        left_ankle = landmarks[27]
        right_ankle = landmarks[28]
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]

        ankle_vis = (left_ankle['visibility'] > 0.5) and (right_ankle['visibility'] > 0.5)
        shoulder_vis = (left_shoulder['visibility'] > 0.5) and (right_shoulder['visibility'] > 0.5)

        legs_spread = False
        ratio = 0.0

        if ankle_vis and shoulder_vis:
            # Euclidean distance in pixels
            ankle_dist = np.sqrt((left_ankle['x'] - right_ankle['x'])**2 + (left_ankle['y'] - right_ankle['y'])**2)
            shoulder_width = np.sqrt((left_shoulder['x'] - right_shoulder['x'])**2 + (left_shoulder['y'] - right_shoulder['y'])**2)
            
            if shoulder_width > 0:
                ratio = ankle_dist / shoulder_width
                # Legs are open when ratio is high
                if ratio > 1.7:
                    legs_spread = True
                
                # Optional: draw ankle connector line on image
                if img is not None:
                    # Draw a feedback bar or line between feet
                    color = (0, 255, 0) if legs_spread else (0, 0, 255)
                    cv2.line(img, (left_ankle['x'], left_ankle['y']), (right_ankle['x'], right_ankle['y']), color, 2)
        else:
            # Fallback to arms-only if legs are not visible
            legs_spread = (left_arm_angle > 120) or (right_arm_angle > 120)

        # Average Arm Angle
        avg_arm_angle = (left_arm_angle + right_arm_angle) / 2.0

        # State Machine for Jumping Jacks
        # UP: Arms up (angle > 130) and legs spread (either ratio > 1.7 or fallback active)
        # DOWN: Arms down (angle < 40) and legs closed (ratio < 1.4)
        if avg_arm_angle < 45 and (not ankle_vis or ratio < 1.4):
            self.jumping_jack_state = "DOWN"
            self.state = "DOWN"
            self.feedback = "Jump! Spread your legs and raise your arms."
        elif avg_arm_angle > 125 and (not ankle_vis or legs_spread):
            if self.jumping_jack_state == "DOWN":
                self.counter += 1
                self.feedback = "Good speed! Return to start position."
            self.jumping_jack_state = "UP"
            self.state = "UP"
        else:
            self.state = "IN MOTION"
            if self.jumping_jack_state == "DOWN":
                self.feedback = "Bring arms all the way up!"
            else:
                self.feedback = "Return arms to your side."

        return self.counter, self.state, self.feedback
