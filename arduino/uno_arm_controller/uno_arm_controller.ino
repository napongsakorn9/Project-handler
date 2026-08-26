#include <Servo.h>

Servo baseServo;
Servo shoulderServo;
Servo elbowServo;
Servo wristYawServo;
Servo wristPitchServo;
Servo gripperServo;

String inputBuffer = "";

void setup() {
  Serial.begin(115200);
  baseServo.attach(3);
  shoulderServo.attach(5);
  elbowServo.attach(6);
  wristYawServo.attach(9);
  wristPitchServo.attach(10);
  gripperServo.attach(11);

  baseServo.write(90);
  shoulderServo.write(90);
  elbowServo.write(90);
  wristYawServo.write(90);
  wristPitchServo.write(90);
  gripperServo.write(30);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      handleCommand(inputBuffer);
      inputBuffer = "";
    } else {
      inputBuffer += c;
    }
  }
}

void handleCommand(String payload) {
  int servoCount = 0;
  int values[6] = {90, 90, 90, 90, 90, 30};

  int startIndex = 0;
  for (int i = 0; i <= payload.length(); i++) {
    if (payload[i] == ',' || i == payload.length()) {
      String segment = payload.substring(startIndex, i);
      int separator = segment.indexOf(':');
      if (separator >= 0) {
        int servoId = segment.substring(0, separator).toInt();
        int angle = segment.substring(separator + 1).toInt();
        if (servoId >= 1 && servoId <= 6) {
          values[servoId - 1] = angle;
        }
      }
      startIndex = i + 1;
    }
  }

  baseServo.write(values[0]);
  shoulderServo.write(values[1]);
  elbowServo.write(values[2]);
  wristYawServo.write(values[3]);
  wristPitchServo.write(values[4]);
  gripperServo.write(values[5]);
}
