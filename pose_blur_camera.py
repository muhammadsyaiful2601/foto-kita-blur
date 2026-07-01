import cv2
import mediapipe as mp
import numpy as np
import tkinter as tk
from PIL import Image, ImageTk
import threading
import time

class PoseBlurCamera:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Camera Blur")
        self.window.geometry("640x480")
        self.window.configure(bg='black')
        # Resizable window that can be moved
        self.window.resizable(True, True)
        # Floating window (always on top)
        self.window.attributes('-topmost', True)
        
        # Initialize MediaPipe Tasks Vision
        self.base_options = mp.tasks.BaseOptions(
            model_asset_path='hand_landmarker.task'
        )
        self.options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=self.base_options,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.hand_landmarker = mp.tasks.vision.HandLandmarker.create_from_options(self.options)
        
        # Camera capture
        self.cap = cv2.VideoCapture(0)
        # Set camera resolution for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.is_running = True
        self.is_blurred = False
        self.current_image = None
        
        # Create GUI elements
        self.setup_gui()
        
        # Start camera update using after() for smooth Tkinter integration
        self.update_frame()
        
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.window.mainloop()
    
    def setup_gui(self):
        # Video frame with black background to prevent flickering
        self.video_label = tk.Label(self.window, bg='black')
        self.video_label.pack(fill='both', expand=True)
    
    def count_fingers(self, landmarks):
        """
        Count the number of extended fingers using normalized landmarks.
        landmarks: list of 21 normalized (x,y) points
        Note: For the camera preview (mirrored), we check horizontal extent.
        """
        tip_ids = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky tips
        pip_ids = [2, 6, 10, 14, 18]  # PIP joints for comparison (for 4 fingers)

        count = 0

        # Thumb: check horizontal extension relative to its MCP
        # For a right hand (mirrored), extended thumb has tip.x < ip.x
        if landmarks[4].x < landmarks[3].x:
            count += 1

        # Other fingers: tip.y < pip.y means extended (tip above pip)
        for i, tip_id in enumerate(tip_ids[1:], start=1):
            if landmarks[tip_id].y < landmarks[pip_ids[i]].y:
                count += 1

        return count
    
    def apply_blur(self, frame):
        """Apply blur effect to the frame"""
        # Use a moderate blur strength to balance effect and performance
        blur_size = 30
        if blur_size % 2 == 0:
            blur_size += 1  # Must be odd
        blurred = cv2.GaussianBlur(frame, (blur_size, blur_size), 0)
        return blurred
    
    def update_frame(self):
        """Update camera frame continuously using Tkinter's after() method"""
        if not self.is_running:
            return
        
        ret, frame = self.cap.read()
        if ret:
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            
            # Detect hands
            results = self.hand_landmarker.detect(mp_image)
            
            detect_two_fingers = False
            
            if results.hand_landmarks:
                for hand_landmarks in results.hand_landmarks:
                    # Draw hand landmarks
                    h, w, _ = frame.shape
                    for idx, landmark in enumerate(hand_landmarks):
                        x = int(landmark.x * w)
                        y = int(landmark.y * h)
                        cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
                    
                    # Draw connections between landmarks
                    connections = [
                        (0, 1), (1, 2), (2, 3), (3, 4),
                        (0, 5), (5, 6), (6, 7), (7, 8),
                        (5, 9), (9, 10), (10, 11), (11, 12),
                        (9, 13), (13, 14), (14, 15), (15, 16),
                        (13, 17), (17, 18), (18, 19), (19, 20),
                        (0, 17)
                    ]
                    for start, end in connections:
                        x1 = int(hand_landmarks[start].x * w)
                        y1 = int(hand_landmarks[start].y * h)
                        x2 = int(hand_landmarks[end].x * w)
                        y2 = int(hand_landmarks[end].y * h)
                        cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    finger_count = self.count_fingers(hand_landmarks)
                    if finger_count == 2:
                        detect_two_fingers = True
            
            # Apply blur if any hand shows 2 fingers
            if detect_two_fingers:
                frame = self.apply_blur(frame)
            
            # Convert frame to ImageTk - fit to window size
            h, w, _ = frame.shape
            aspect_ratio = w / h
            
            # Get current window size
            window_width = self.window.winfo_width()
            window_height = self.window.winfo_height()
            
            # Calculate size maintaining aspect ratio
            if window_width > 1 and window_height > 1:
                new_width = window_width
                new_height = int(new_width / aspect_ratio)
                if new_height > window_height:
                    new_height = window_height
                    new_width = int(new_height * aspect_ratio)
            else:
                new_width = 640
                new_height = 480
            
            frame_resized = cv2.resize(frame, (new_width, new_height))
            
            img = Image.fromarray(cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB))
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Keep strong reference to prevent garbage collection
            self.current_image = imgtk
            
            # Update video label
            self.video_label.configure(image=imgtk)
        
        # Call update_frame again after 30ms (~33 FPS)
        self.window.after(30, self.update_frame)
    
    def on_closing(self):
        """Clean up resources on window close"""
        self.is_running = False
        if self.cap.isOpened():
            self.cap.release()
        self.hand_landmarker.close()
        self.window.destroy()

if __name__ == "__main__":
    app = PoseBlurCamera()