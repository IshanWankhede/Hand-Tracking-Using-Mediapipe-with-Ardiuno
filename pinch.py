import cv2
import serial
import time
import math
import mediapipe as mp

# 1. Establish Serial Connection to COM5
try:
    arduino = serial.Serial(port='COM5', baudrate=9600, timeout=1)
    print("Connected to Arduino on COM5.")
    time.sleep(2) # Give Arduino time to reset
except Exception as e:
    print(f"Error connecting to Arduino: {e}")
    exit()

# 2. Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.7, 
    min_tracking_confidence=0.7, 
    max_num_hands=1 # We only need one hand for this
)
mp_draw = mp.solutions.drawing_utils

# 3. Initialize OpenCV
cap = cv2.VideoCapture(0)

current_state = None  

# --- TWEAK THIS NUMBER IF NEEDED ---
# This is the "Pinch Threshold". 
# If it activates before your fingers actually touch, make this number SMALLER (e.g., 0.03).
# If it won't activate even when you press hard, make it LARGER (e.g., 0.08).
PINCH_THRESHOLD = 0.10

# Updated console instruction
print("Pinch your thumb and index finger together to turn LIGHT and BUZZER ON. Press 'q' to Quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    # Flip the frame for a mirror effect
    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape

    # MediaPipe requires RGB images
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            
            # Draw the skeleton on your hand
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get coordinates for Thumb Tip (4) and Index Finger Tip (8)
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]

            # Convert normalized coordinates (0.0 to 1.0) to actual pixel coordinates
            tx, ty = int(thumb_tip.x * width), int(thumb_tip.y * height)
            ix, iy = int(index_tip.x * width), int(index_tip.y * height)

            # Draw circles on the tips
            cv2.circle(frame, (tx, ty), 10, (255, 0, 0), cv2.FILLED)
            cv2.circle(frame, (ix, iy), 10, (255, 0, 0), cv2.FILLED)
            
            # Draw a line between the two points
            cv2.line(frame, (tx, ty), (ix, iy), (255, 0, 0), 3)

            # Calculate the distance between the two points
            distance = math.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)

            # Check if distance is smaller than our threshold (meaning they are touching)
            if distance < PINCH_THRESHOLD: 
                # Fingers Touching -> Light & Buzzer ON
                cv2.circle(frame, (tx, ty), 10, (0, 255, 0), cv2.FILLED) # Turn circles green
                cv2.circle(frame, (ix, iy), 10, (0, 255, 0), cv2.FILLED)
                cv2.line(frame, (tx, ty), (ix, iy), (0, 255, 0), 3)      # Turn line green
                cv2.putText(frame, "PINCH DETECTED!", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

                if current_state != 'H':
                    arduino.write(bytes('H', 'utf-8'))
                    print("Pinch -> Light & Buzzer ON") # Updated print statement
                    current_state = 'H'
                    
            else: 
                # Fingers Apart -> Light & Buzzer OFF
                cv2.putText(frame, "FINGERS APART", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
                
                if current_state != 'L':
                    arduino.write(bytes('L', 'utf-8'))
                    print("Release -> Light & Buzzer OFF") # Updated print statement
                    current_state = 'L'

    # Display the webcam feed (Updated window title)
    cv2.imshow('Pinch to Light & Buzz', frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Closing application...")
        break

# Clean up
cap.release()
cv2.destroyAllWindows()
arduino.close()