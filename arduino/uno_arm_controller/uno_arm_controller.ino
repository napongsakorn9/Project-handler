#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

// REQUIRED LIBRARY:
// Install "Adafruit PWM Servo Driver Library" in Arduino IDE before upload.
// This is required for PCA9685 operation.
//
// IMPORTANT: Arduino Uno Q already has dedicated I2C pins:
// SDA = 18, SCL = 19
// Do NOT use A4/A5 as the mapping for Uno Q.
// Wire.begin() already uses the correct dedicated I2C pins.

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

const uint8_t I2C_SDA_PIN = 18;
const uint8_t I2C_SCL_PIN = 19;

const uint8_t PCA_CH_BASE = 0;
const uint8_t PCA_CH_SHOULDER = 1;
const uint8_t PCA_CH_ELBOW = 2;
const uint8_t PCA_CH_WRIST_YAW = 3;
const uint8_t PCA_CH_WRIST_PITCH = 4;
const uint8_t PCA_CH_GRIPPER = 5;

const uint8_t PWM_SERVO_COUNT = 6;
const uint8_t DEBUG_LED = 8;
const uint16_t SERVOMIN = 150;
const uint16_t SERVOMAX = 600;

String inputBuffer = "";
byte rawAngles[6] = {90, 90, 90, 90, 90, 30};
byte previousRawAngles[6] = {90, 90, 90, 90, 90, 30};

void setDebugLed(bool on) {
  digitalWrite(DEBUG_LED, on ? HIGH : LOW);
}

int clampAngle(int value) {
  return constrain(value, 0, 180);
}

uint16_t angleToPwm(int angle) {
  angle = clampAngle(angle);
  return map(angle, 0, 180, SERVOMIN, SERVOMAX);
}

void writePcaServo(uint8_t channel, int angle) {
  uint16_t pulse = angleToPwm(angle);
  Serial.print("CH");
  Serial.print(channel);
  Serial.print(" angle=");
  Serial.print(angle);
  Serial.print(" pulse=");
  Serial.println(pulse);
  pwm.setPWM(channel, 0, pulse);
}

void applyServoAngles(const int values[6]) {
  writePcaServo(PCA_CH_1, values[0]);
  writePcaServo(PCA_CH_2, values[1]);
  writePcaServo(PCA_CH_3, values[2]);
  writePcaServo(PCA_CH_4, values[3]);
  writePcaServo(PCA_CH_5, values[4]);
  writePcaServo(PCA_CH_6, values[5]);
}

void applySixServoAngles(const byte values[6]) {
  writePcaServo(PCA_CH_BASE, values[0]);
  writePcaServo(PCA_CH_SHOULDER, values[1]);
  writePcaServo(PCA_CH_ELBOW, values[2]);
  writePcaServo(PCA_CH_WRIST_YAW, values[3]);
  writePcaServo(PCA_CH_WRIST_PITCH, values[4]);
  writePcaServo(PCA_CH_GRIPPER, values[5]);
}

void setHomePosition() {
  int home[6] = {90, 90, 90, 90, 90, 30};
  applyServoAngles(home);
}

void setDefaultSixServoAngles() {
  byte home[6] = {90, 90, 90, 90, 90, 30};
  applySixServoAngles(home);
  memcpy(previousRawAngles, home, 6);
}

void setup() {
  Serial.begin(9600);
  Serial.print("Uno Q I2C pins: SDA=");
  Serial.print(I2C_SDA_PIN);
  Serial.print(", SCL=");
  Serial.println(I2C_SCL_PIN);

  Wire.begin();

  pinMode(DEBUG_LED, OUTPUT);
  setDebugLed(false);

  pwm.begin();
  pwm.setPWMFreq(50);

  delay(200);
  setHomePosition();
  setDefaultSixServoAngles();
  Serial.println("READY");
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

  if (payload.startsWith("STATUS:")) {
    String gesture = payload.substring(7);
    gesture.trim();
    gesture.toUpperCase();
    Serial.print("AI_DETECTED:");
    Serial.println(gesture);
    Serial.println("DEBUG_LED_ON: AI status received");
    setDebugLed(true);
    delay(100);
    setDebugLed(false);
    Serial.println("DEBUG_LED_OFF: AI status handled");
    Serial.println("NOTE: LED means AI detection is received. It does NOT confirm servo motion.");
    return;
  }

  if (payload.length() == 0) {
    setHomePosition();
    return;
  }

  if (payload.indexOf(':') >= 0) {
    int values[6] = {90, 90, 90, 90, 90, 30};
    int startIndex = 0;
    int commaIndex = payload.indexOf(',');

    while (true) {
      String segment = (commaIndex >= 0)
        ? payload.substring(startIndex, commaIndex)
        : payload.substring(startIndex);

      int separator = segment.indexOf(':');
      if (separator > 0 && separator < segment.length() - 1) {
        int servoId = segment.substring(0, separator).toInt();
        int angle = segment.substring(separator + 1).toInt();

        if (servoId >= 1 && servoId <= 6) {
          values[servoId - 1] = clampAngle(angle);
        }
      }

      if (commaIndex < 0) {
        break;
      }

      startIndex = commaIndex + 1;
      commaIndex = payload.indexOf(',', startIndex);
      if (commaIndex == -1 && startIndex >= payload.length()) {
        break;
      }
    }

    applyServoAngles(values);
    return;
  }

  // Fallback: 6-byte packet from a simplified 6-servo controller
  if (payload.length() >= 6) {
    byte incoming[6] = {0, 0, 0, 0, 0, 0};
    for (uint8_t i = 0; i < 6; i++) {
      incoming[i] = (byte)payload.charAt(i);
    }
    applySixServoAngles(incoming);
    memcpy(previousRawAngles, incoming, 6);
    return;
  }
}
