// Define the pins for your 4 LEDs
const int ledIndex = 2;  
const int ledMiddle = 3; 
const int ledRing = 4;   
const int ledPinky = 5;  

void setup() {
  Serial.begin(9600); // Must match Python baudrate
  
  pinMode(ledIndex, OUTPUT);
  pinMode(ledMiddle, OUTPUT);
  pinMode(ledRing, OUTPUT);
  pinMode(ledPinky, OUTPUT);
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    // Index Finger
    if (command == '1') { digitalWrite(ledIndex, HIGH); }
    else if (command == 'a') { digitalWrite(ledIndex, LOW); }
    
    // Middle Finger
    else if (command == '2') { digitalWrite(ledMiddle, HIGH); }
    else if (command == 'b') { digitalWrite(ledMiddle, LOW); }
    
    // Ring Finger
    else if (command == '3') { digitalWrite(ledRing, HIGH); }
    else if (command == 'c') { digitalWrite(ledRing, LOW); }
    
    // Pinky Finger
    else if (command == '4') { digitalWrite(ledPinky, HIGH); }
    else if (command == 'd') { digitalWrite(ledPinky, LOW); }
  }
}