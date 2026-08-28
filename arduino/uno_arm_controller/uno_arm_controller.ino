/* Include the HCPCA9685 library */
#include "HCPCA9685.h"

/* I2C slave address for the device/module. For the HCMODU0097 the default I2C address
   is 0x40 */
#define  I2CAdd 0x40

/* Create an instance of the library */
HCPCA9685 HCPCA9685(I2CAdd);

// Arduino Uno Q I2C pins
const uint8_t I2C_SDA_PIN = 18;
const uint8_t I2C_SCL_PIN = 19;

// PCA9685 channel mapping for 6 servos
const uint8_t PCA_CH_BASE = 0;
const uint8_t PCA_CH_SHOULDER = 1;
const uint8_t PCA_CH_ELBOW = 2;
const uint8_t PCA_CH_WRIST_YAW = 3;
const uint8_t PCA_CH_WRIST_PITCH = 4;
const uint8_t PCA_CH_GRIPPER = 5;

const uint8_t DEBUG_LED = 8;
const uint8_t PWM_SERVO_COUNT = 6;

// Servo safe range and parking positions (smartbuilds-inspired)
int servoMin[6] = {10, 10, 10, 10, 10, 0};
int servoMax[6] = {180, 180, 180, 180, 180, 90};
int parking[6] = {90, 90, 90, 90, 90, 30};
int currentAngles[6] = {90, 90, 90, 90, 90, 30};
int previousRawAngles[6] = {90, 90, 90, 90, 90, 30};

String inputBuffer = "";

void setDebugLed(bool on) {
  digitalWrite(DEBUG_LED, on ? HIGH : LOW);
}

int clampAngle(int value) {
  return constrain(value, 0, 180);
}

void writePcaServo(uint8_t channel, int angle) {
  angle = clampAngle(angle);
  Serial.print("CH");
  Serial.print(channel);
  Serial.print(" angle=");
  Serial.print(angle);
  Serial.print(" -> ");
  HCPCA9685.Servo(channel, angle);
  Serial.println(angle);
}

void applyServoAngles(const int values[6]) {
  writePcaServo(PCA_CH_BASE, values[0]);
  writePcaServo(PCA_CH_SHOULDER, values[1]);
  writePcaServo(PCA_CH_ELBOW, values[2]);
  writePcaServo(PCA_CH_WRIST_YAW, values[3]);
  writePcaServo(PCA_CH_WRIST_PITCH, values[4]);
  writePcaServo(PCA_CH_GRIPPER, values[5]);
}

void setHomePosition() {
  memcpy(currentAngles, parking, sizeof(currentAngles));
  memcpy(previousRawAngles, parking, sizeof(previousRawAngles));
  applyServoAngles(currentAngles);
}

void setDefaultSixServoAngles() {
  memcpy(currentAngles, parking, sizeof(currentAngles));
  memcpy(previousRawAngles, parking, sizeof(previousRawAngles));
  applyServoAngles(currentAngles);
}

void setup() {
  Serial.begin(9600);
  Serial.print("Uno Q I2C pins: SDA=");
  Serial.print(I2C_SDA_PIN);
  Serial.print(", SCL=");
  Serial.println(I2C_SCL_PIN);

  pinMode(DEBUG_LED, OUTPUT);
  setDebugLed(false);

  // HCPCA9685 library initialization
  HCPCA9685.Init(SERVO_MODE);
  HCPCA9685.Sleep(false);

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
    int values[6];
    for (uint8_t i = 0; i < 6; i++) {
      values[i] = currentAngles[i];
    }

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
          values[servoId - 1] = constrain(angle, servoMin[servoId - 1], servoMax[servoId - 1]);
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

    memcpy(currentAngles, values, sizeof(currentAngles));
    memcpy(previousRawAngles, currentAngles, sizeof(previousRawAngles));
    applyServoAngles(currentAngles);
    return;
  }

  // Fallback: 6-byte packet from simplified control input
  if (payload.length() >= 6) {
    int incoming[6] = {0, 0, 0, 0, 0, 0};
    for (uint8_t i = 0; i < 6; i++) {
      incoming[i] = constrain((int)payload.charAt(i), servoMin[i], servoMax[i]);
    }
    memcpy(currentAngles, incoming, sizeof(currentAngles));
    memcpy(previousRawAngles, incoming, sizeof(previousRawAngles));
    applyServoAngles(currentAngles);
    return;
  }
}
