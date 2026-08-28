# Robotic Arm Hardware Debug Guide

This file is a fallback checklist for cases where the software and wiring look correct, but the arm still does not move.

## 1. Confirm the chain is working

### Software path
- Python app runs
- AI detects a gesture
- serial command is sent
- Arduino receives a command
- PCA9685 receives a command
- servo moves

### Required proof points
- Serial Monitor shows `AI_DETECTED:...`
- Serial Monitor shows `RX:1:30,2:90,...`
- Serial Monitor shows `CH0 angle=... pulse=...`
- LED debug lights up when `STATUS:` is received

If these are present, the software path is working.

---

## 2. Confirm power

### Required checks
- PCA9685 is powered with 5V
- Servo power is powered with 5V
- GND is common across Arduino, PCA9685, and servo power supply
- Do not power servo from USB-only port alone if multiple servos are used

### Common failure
- Servo power is wired to a weak or noisy power source
- Only Arduino 5V is used, but servo current is too high

---

## 3. Confirm wiring

### Uno Q I2C mapping
- SDA = 18
- SCL = 19

### PCA9685 wiring
- PCA9685 SDA -> Arduino D18
- PCA9685 SCL -> Arduino D19
- PCA9685 VCC -> 5V
- PCA9685 GND -> common GND

### Servo wiring
- Servo signal -> PCA channel output
- Servo VCC -> 5V
- Servo GND -> common GND

### Channel mapping
- CH0 -> Servo 1
- CH1 -> Servo 2
- CH2 -> Servo 3
- CH3 -> Servo 4
- CH4 -> Servo 5
- CH5 -> Servo 6

---

## 4. Test one servo at a time

Use the single-servo test sketch before testing 6 servos together.

### Single servo test
- wire only one servo to PCA channel 0
- use external 5V power
- common GND
- send payload:
  - `1:30`
  - `1:90`
  - `1:150`

### Expected result
- Serial Monitor prints CH0 angle=... pulse=...
- servo moves if wiring and power are correct

If it does not move, the issue is hardware, not software.

---

## 5. Check for servo damage

### Signs of a damaged servo
- no movement at all
- jitter but no travel
- gets hot
- unstable or buzzes without turning

### What to do
- try a known-good servo
- try a different PCA channel
- try a different power supply
- test with another controller board if available

---

## 6. Check the PCA9685 itself

### Possible PCA9685 problems
- wrong I2C address
- bad soldering
- damaged board
- no proper power rail

### Validate
- test I2C bus using a known-good scanner if available
- confirm the board powers on and stays stable
- verify SCL/SDA are connected to the correct pins

---

## 7. Check serial packet format

### Valid Arduino packet format
- `1:30,2:90,3:90,4:90,5:90,6:40`

### Important notes
- Payload must end with a newline `\n`
- The parser expects `servoId:angle`
- Each segment must be comma-separated

If the payload is malformed, Arduino may not move the servos.

---

## 8. If all wiring is correct but still no movement

Use this fallback decision tree:

### Option A: servo motion fails on one servo
- Replace servo
- Replace PCA channel wiring
- Use a different 5V power source
- Check common GND again

### Option B: one servo moves but not all six
- suspect channel wiring or servo failure
- test each channel individually
- inspect PCA board solder joints and connector stability

### Option C: no servo moves at all
- validate PCA9685 power
- validate I2C wiring
- validate Arduino board pin mapping
- validate 5V and GND continuity
- test with a known-good servo and known-good power source

### Option D: everything looks correct but still no motion
- isolate to a minimal testbed
- run only one servo and one PCA channel
- verify power draw and voltage under load
- test another PCA9685 board if available

---

## 9. Final checklist before concluding the hardware is bad

- AI detection is confirmed
- Arduino serial sees the packet
- PCA9685 has 5V
- Servo has 5V
- GND is common
- SDA/SCL correct for Uno Q
- single servo works
- each servo tested one by one
- power source is stable under load

If all pass and still no motion, then the failure is likely in the PCA9685 board, the servo, or the wiring integrity.

---

## 10. Recommended next action

Use the single-servo test sketch first. If that works, then move to 6-servo test. If it does not work even with one servo, the root cause is almost certainly not the Python AI pipeline.
