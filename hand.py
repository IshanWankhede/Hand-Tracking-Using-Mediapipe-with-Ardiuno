import cv2
import serial
import time
import mediapipe as mp

# 1. Establish Serial Connection to COM5
try:
    # UPDATED: Port is now set to COM5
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
    max_num_hands=1 # We only need to track one hand
)
mp_draw = mp.solutions.drawing_utils

# 3. Initialize OpenCV
cap = cv2.VideoCapture(0)

# Track the current state so we don't spam the Arduino
current_state = None  

print("Move hand UP to turn BUZZER ON, DOWN to turn BUZZER OFF. Press 'q' to Quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame.")
        break

    # Flip the frame horizontally so it acts like a mirror
    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape

    # MediaPipe requires RGB images
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process the frame and find hands
    results = hands.process(rgb_frame)

    # Draw a blue threshold line across the middle of the screen
    threshold_y = int(height * 0.5)
    cv2.line(frame, (0, threshold_y), (width, threshold_y), (255, 0, 0), 2)
    cv2.putText(frame, "ZONE: ON", (10, threshold_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(frame, "ZONE: OFF", (10, threshold_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # If MediaPipe detects a hand...
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            
            # Draw the skeleton on your hand
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Get the Y-coordinate of the WRIST (Landmark 0)
            wrist_y = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].y
            
            # Check position and send command
            if wrist_y < 0.5: # Wrist is above the line
                if current_state != 'H':
                    arduino.write(bytes('H', 'utf-8'))
                    print("Hand is UP -> Buzzer ON")
                    current_state = 'H'
                    
            else:             # Wrist is below the line
                if current_state != 'L':
                    arduino.write(bytes('L', 'utf-8'))
                    print("Hand is DOWN -> Buzzer OFF")
                    current_state = 'L'

    # Display the webcam feed
    cv2.imshow('Hand Tracking Buzzer Control', frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Closing application...")
        break

# Clean up
cap.release()
cv2.destroyAllWindows()
arduino.close()