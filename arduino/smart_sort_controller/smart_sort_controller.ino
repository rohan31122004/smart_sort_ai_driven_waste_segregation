/*
  SMART SORT Arduino controller
  Serial protocol at 9600 baud:
    a = food waste
    b = paper
    c = metal
    d = plastic cover
    x = home/neutral

  IMPORTANT:
  - Servo angles below are placeholders. Calibrate for your mechanism.
  - Power servos from a suitable external regulated 5V supply.
  - Connect external supply GND to Arduino GND.
  - Never drive multiple servos from the Arduino 5V pin.
*/

#include <Servo.h>

const byte SERVO_1_PIN = 9;
const byte SERVO_2_PIN = 10;
const byte SERVO_3_PIN = 11;

Servo servo1;
Servo servo2;
Servo servo3;

// Calibrate these positions on the unloaded mechanism.
const int HOME_1 = 90;
const int HOME_2 = 90;
const int HOME_3 = 90;

const int FOOD_1 = 45;
const int FOOD_2 = 135;
const int PAPER_1 = 70;
const int PAPER_2 = 120;
const int METAL_1 = 115;
const int METAL_3 = 45;
const int PLASTIC_1 = 135;
const int PLASTIC_3 = 135;

void moveHome() {
  servo1.write(HOME_1);
  servo2.write(HOME_2);
  servo3.write(HOME_3);
}

void actuate(char command) {
  // Shared gate/first servo plus category-specific destination servo.
  moveHome();
  delay(250);

  switch (command) {
    case 'a': // food waste -> biodegradable
      servo1.write(FOOD_1);
      servo2.write(FOOD_2);
      break;
    case 'b': // paper -> recyclable
      servo1.write(PAPER_1);
      servo2.write(PAPER_2);
      break;
    case 'c': // metal -> recyclable
      servo1.write(METAL_1);
      servo3.write(METAL_3);
      break;
    case 'd': // plastic cover -> recyclable
      servo1.write(PLASTIC_1);
      servo3.write(PLASTIC_3);
      break;
    case 'x':
    default:
      moveHome();
      return;
  }

  delay(900); // Allow the mechanism to complete its movement.
  moveHome();
}

void setup() {
  Serial.begin(9600);
  servo1.attach(SERVO_1_PIN);
  servo2.attach(SERVO_2_PIN);
  servo3.attach(SERVO_3_PIN);
  moveHome();
  Serial.println("SMART_SORT_READY");
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    if (command == '\n' || command == '\r' || command == ' ') {
      return;
    }
    actuate(command);
    Serial.print("DONE:");
    Serial.println(command);
  }
}
