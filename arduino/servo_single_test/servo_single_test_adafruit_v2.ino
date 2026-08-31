#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

#define servoMin 150
#define servoMax 600

const uint8_t PCA_CHANNEL = 0;

void setServoAngle(uint8_t channel, int angle) {
  angle = constrain(angle, 0, 180);
  uint16_t pulse = map(angle, 0, 180, servoMin, servoMax);

  pwm.setPWM(channel, 0, pulse);

  Serial.print("CH");
  Serial.print(channel);
  Serial.print(" angle=");
  Serial.print(angle);
  Serial.print(" pulse=");
  Serial.println(pulse);
}

void handleCommand(String payload) {
  payload.trim();
  if (payload.length() == 0) {
    return;
  }

  if (payload.indexOf(',') >= 0) {
    int startIndex = 0;
    int commaIndex = payload.indexOf(',');

    while (true) {
      String segment = (commaIndex >= 0)
        ? payload.substring(startIndex, commaIndex)
        : payload.substring(startIndex);

      int separator = segment.indexOf(':');
      if (separator > 0 && separator < segment.length() - 1) {
        int channel = segment.substring(0, separator).toInt();
        int angle = segment.substring(separator + 1).toInt();

        if (channel >= 0 && channel <= 15) {
          setServoAngle(channel, angle);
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
    return;
  }

  int separator = payload.indexOf(':');
  if (separator > 0 && separator < payload.length() - 1) {
    int channel = payload.substring(0, separator).toInt();
    int angle = payload.substring(separator + 1).toInt();

    if (channel == 0 || channel == 1) {
      setServoAngle(PCA_CHANNEL, angle);
    } else {
      setServoAngle(channel, angle);
    }
  } else {
    Serial.println("FORMAT: <channel>:<angle> or 1:90,2:80,3:100");
  }
}

void setup() {
  Serial.begin(9600);
  Wire.begin();

  pwm.begin();
  pwm.setPWMFreq(50);

  delay(200);
  Serial.println("BOOT: ADAFRUIT_SINGLE_SERVO_TEST_V2");
  setServoAngle(PCA_CHANNEL, 90);

  Serial.println("READY: send 0:30 / 0:90 / 0:150 or 1:90,2:80,3:100");
}

void loop() {
  if (Serial.available() > 0) {
    String payload = Serial.readStringUntil('\n');
    handleCommand(payload);
  }
}
