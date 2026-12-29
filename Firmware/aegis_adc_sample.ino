/*
 * A.E.G.I.S. Biometric Hardware Firmware
 * Sensor: AD8232 Heart Rate Monitor
 * Baud Rate: 9600
 * Sampling Rate: 200 Hz
 */

void setup() {
  // Initialize the serial communication to the Python software
  // This MUST match the BAUD_RATE in your Python scripts exactly!
  Serial.begin(9600);
  
  // Set the analog pin A0 to read the incoming heart voltage
  pinMode(A0, INPUT);
}

void loop() {
  // 1. Read the analog signal from the AD8232 sensor
  int heartValue = analogRead(A0);

  // 2. Send the raw value to Python over the USB cable
  Serial.println(heartValue);

  // 3. Precision Timing: Delay for exactly 5 milliseconds
  // (1000 milliseconds / 5 ms = 200 reads per second)
  // This perfectly matches the FS = 200 setting in your Python code!
  delay(5);
}