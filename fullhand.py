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
    max_num_hands=2
)
mp_draw = mp.solutions.drawing_utils

# 3. Initialize OpenCV
cap = cv2.VideoCapture(0)

PINCH_THRESHOLD = 0.08 # Slightly tighter threshold for multi-finger accuracy

# Setup arrays to track the 4 fingers
# Order: [Index, Middle, Ring, Pinky]
tip_ids = [
    mp_hands.HandLandmark.INDEX_FINGER_TIP,   # 8
    mp_hands.HandLandmark.MIDDLE_FINGER_TIP,  # 12
    mp_hands.HandLandmark.RING_FINGER_TIP,    # 16
    mp_hands.HandLandmark.PINKY_TIP           # 20
]

finger_names = ["Index", "Middle", "Ring", "Pinky"]
current_states = [False, False, False, False] # Keeps track of which fingers are currently pinched

# Commands to send to Arduino
cmd_on = ['1', '2', '3', '4']   # Sent when pinched
cmd_off = ['a', 'b', 'c', 'd']  # Sent when released

print("Pinch any finger to your thumb to turn on its specific light. Press 'q' to Quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get Thumb Coordinates
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            tx, ty = int(thumb_tip.x * width), int(thumb_tip.y * height)
            cv2.circle(frame, (tx, ty), 10, (255, 0, 0), cv2.FILLED)

            # Array to hold the pinch state of this current frame
            new_states = [False, False, False, False]

            # Loop through the 4 other fingers
            for i in range(4):
                tip = hand_landmarks.landmark[tip_ids[i]]
                fx, fy = int(tip.x * width), int(tip.y * height)
                
                # Draw circles on finger tips
                cv2.circle(frame, (fx, fy), 10, (255, 0, 0), cv2.FILLED)
                
                # Calculate distance between thumb and current finger
                distance = math.hypot(thumb_tip.x - tip.x, thumb_tip.y - tip.y)

                # Check if touching
                if distance < PINCH_THRESHOLD:
                    new_states[i] = True
                    # Draw visual feedback for the pinch
                    cv2.line(frame, (tx, ty), (fx, fy), (0, 255, 0), 3)
                    cv2.circle(frame, (fx, fy), 10, (0, 255, 0), cv2.FILLED)
                    cv2.putText(frame, f"{finger_names[i]} PINCH!", (50, 50 + (i * 40)), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

            # Check for changes in state to send Serial commands
            for i in range(4):
                if new_states[i] != current_states[i]:
                    if new_states[i] == True:
                        arduino.write(bytes(cmd_on[i], 'utf-8'))
                        print(f"{finger_names[i]} Pinched -> Light {i+1} ON")
                    else:
                        arduino.write(bytes(cmd_off[i], 'utf-8'))
                        print(f"{finger_names[i]} Released -> Light {i+1} OFF")
                    
                    # Update current state
                    current_states[i] = new_states[i]

    cv2.imshow('Multi-Finger Pinch Control', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Closing application...")
        break

# Clean up
cap.release()
cv2.destroyAllWindows()
arduino.close()