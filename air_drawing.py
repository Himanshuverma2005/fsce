import cv2
import mediapipe as mp
import numpy as np
import time

class AirDrawing:
    def __init__(self):
        # Initialize MediaPipe hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        # Drawing variables
        self.drawing_canvas = None
        self.prev_x, self.prev_y = 0, 0
        
        # Colors and settings
        self.colors = [(0, 100, 0), (0, 0, 255), (139, 0, 0), (255, 255, 0)]  # green, red, blue, yellow
        self.color_index = 0
        self.draw_color = self.colors[self.color_index]
        self.line_thickness = 5
        self.eraser_radius = 30

        self.last_color_change_time = 0  # prevent rapid color switching
        
    def get_finger_positions(self, frame_shape, hand_landmarks):
        """Get all finger tips + pip joints"""
        h, w, _ = frame_shape
        tips = {}
        pips = {}
        finger_ids = {
            "thumb": (4, 2),
            "index": (8, 6),
            "middle": (12, 10),
            "ring": (16, 14),
            "pinky": (20, 18),
        }
        for finger, (tip_id, pip_id) in finger_ids.items():
            tip = hand_landmarks.landmark[tip_id]
            pip = hand_landmarks.landmark[pip_id]
            tips[finger] = (int(tip.x * w), int(tip.y * h))
            pips[finger] = (int(pip.x * w), int(pip.y * h))
        return tips, pips
    
    def is_finger_raised(self, tip_y, pip_y):
        return tip_y < pip_y
    
    def detect_gesture(self, hand_landmarks, frame_shape):
        tips, pips = self.get_finger_positions(frame_shape, hand_landmarks)
        
        fingers_up = {}
        for finger in tips:
            fingers_up[finger] = self.is_finger_raised(tips[finger][1], pips[finger][1])
        
        if fingers_up["index"] and fingers_up["middle"]:
            return "erase", tips["index"], fingers_up
        elif fingers_up["index"] and not fingers_up["middle"]:
            return "draw", tips["index"], fingers_up
        else:
            return "none", tips["index"], fingers_up
    
    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not access webcam")
            return
        
        h, w, _ = frame.shape
        self.drawing_canvas = np.zeros((h, w, 3), dtype=np.uint8)
        
        print("Air Drawing Started!")
        print("Instructions:")
        print("- Raise index finger to draw")
        print("- Raise index + middle finger to erase at touch point")
        print("- Raise all 5 fingers to change color")
        print("- Press 'c' to clear canvas")
        print("- Press 's' to save drawing")
        print("- Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)
            
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                    
                    gesture, (x, y), fingers_up = self.detect_gesture(hand_landmarks, frame.shape)
                    
                    # Change color if all 5 fingers raised (with cooldown)
                    if all(fingers_up.values()):
                        if time.time() - self.last_color_change_time > 1.0:
                            self.color_index = (self.color_index + 1) % len(self.colors)
                            self.draw_color = self.colors[self.color_index]
                            self.last_color_change_time = time.time()
                    
                    if gesture == "draw":
                        cv2.circle(frame, (x, y), 10, self.draw_color, -1)
                        if self.prev_x != 0 and self.prev_y != 0:
                            cv2.line(self.drawing_canvas, (self.prev_x, self.prev_y), (x, y), self.draw_color, self.line_thickness)
                        self.prev_x, self.prev_y = x, y
                        cv2.putText(frame, "DRAWING", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, self.draw_color, 2)
                    
                    elif gesture == "erase":
                        cv2.circle(self.drawing_canvas, (x, y), self.eraser_radius, (0, 0, 0), -1)
                        self.prev_x, self.prev_y = 0, 0
                        cv2.circle(frame, (x, y), self.eraser_radius, (0, 0, 255), 3)
                        cv2.putText(frame, "ERASER", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    
                    else:
                        self.prev_x, self.prev_y = 0, 0
            else:
                self.prev_x, self.prev_y = 0, 0
            
            combined_frame = cv2.addWeighted(frame, 0.5, self.drawing_canvas, 0.8, 0)
            cv2.imshow('Air Drawing', combined_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                self.drawing_canvas[:] = 0
            elif key == ord('s'):
                cv2.imwrite("air_drawing.png", self.drawing_canvas)
                print("Drawing saved as air_drawing.png")
        
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    AirDrawing().run()
