#include <Servo.h>

Servo baseServo;
Servo shoulderServo;
Servo elbowServo;
Servo wristYawServo;
Servo wristPitchServo;
Servo gripperServo;

String inputBuffer = "";

int clampAngle(int value) {
  return constrain(value, 0, 180);
}

void applyServoAngles(const int values[6]) {
  baseServo.write(clampAngle(values[0]));
  shoulderServo.write(clampAngle(values[1]));
  elbowServo.write(clampAngle(values[2]));
  wristYawServo.write(clampAngle(values[3]));
  wristPitchServo.write(clampAngle(values[4]));
  gripperServo.write(clampAngle(values[5]));
}

void setHomePosition() {
  int home[6] = {90, 90, 90, 90, 90, 30};
  applyServoAngles(home);
}

void attachServos() {
  baseServo.attach(3);
  shoulderServo.attach(5);
  elbowServo.attach(6);
  wristYawServo.attach(9);
  wristPitchServo.attach(10);
  gripperServo.attach(11);
}

void setup() {
  Serial.begin(115200);
  attachServos();
  setHomePosition();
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
  int values[6] = {90, 90, 90, 90, 90, 30};

  if (payload.length() == 0) {
    setHomePosition();
    return;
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
}
