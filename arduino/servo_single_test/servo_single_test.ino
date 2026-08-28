#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// REQUIRED LIBRARY:
// Install "Adafruit PWM Servo Driver Library" in Arduino IDE

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

const uint8_t PCA_CHANNEL = 0;
const uint16_t SERVOMIN = 150;
const uint16_t SERVOMAX = 600;

String inputBuffer = "";

int clampAngle(int value) {
  return constrain(value, 0, 180);
}

uint16_t angleToPwm(int angle) {
  angle = clampAngle(angle);
  return map(angle, 0, 180, SERVOMIN, SERVOMAX);
}

void setServoAngle(uint8_t channel, int angle) {
  uint16_t pulse = angleToPwm(angle);
  Serial.print("CH");
  Serial.print(channel);
  Serial.print(" angle=");
  Serial.print(angle);
  Serial.print(" pulse=");
  Serial.println(pulse);
  pwm.setPWM(channel, 0, pulse);
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  pwm.begin();
  pwm.setPWMFreq(50);

  delay(200);
  setServoAngle(PCA_CHANNEL, 90);
  Serial.println("READY: send 1:30 or 1:150 or 1:90");
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (inputBuffer.length() > 0) {
        handleCommand(inputBuffer);
        inputBuffer = "";
      }
    } else {
      inputBuffer += c;
    }
  }
}

void handleCommand(String payload) {
  Serial.print("RX:");
  Serial.println(payload);

  int separator = payload.indexOf(':');
  if (separator > 0 && separator < payload.length() - 1) {
    int servoId = payload.substring(0, separator).toInt();
    int angle = payload.substring(separator + 1).toInt();

    if (servoId == 1) {
      setServoAngle(PCA_CHANNEL, angle);
    } else {
      Serial.println("IGNORE: only servo 1 is tested here");
    }
  }
}
