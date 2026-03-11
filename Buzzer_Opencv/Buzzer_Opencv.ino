// Define the pins
int lightPin = 8; 
int buzzerPin = 8; 

void setup() {
  // Start serial communication at 9600 baud rate
  Serial.begin(9600);
  
  // Set the pins as outputs
  pinMode(lightPin, OUTPUT);
  pinMode(buzzerPin, OUTPUT);
}

void loop() {
  // Check if data is coming in from Python
  if (Serial.available() > 0) {
    // Read the incoming byte
    char incomingByte = Serial.read();
    
    // Act based on the command from Python
    if (incomingByte == 'H') {
      digitalWrite(lightPin, HIGH); // Turn Light ON
      tone(buzzerPin, 1000);        // Play a 1000 Hz tone on the buzzer
    } 
    else if (incomingByte == 'L') {
      digitalWrite(lightPin, LOW);  // Turn Light OFF
      noTone(buzzerPin);            // Stop the buzzer tone completely
    }
  }
}