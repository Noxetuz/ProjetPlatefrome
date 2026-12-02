import time
from machine import PWM, Pin

# Direction pins (D2=GPIO5, D3=GPIO6, D4=GPIO7, D5=GPIO8)
IN1 = Pin(Pin.board.D3, Pin.OUT) # Orange cable
IN2 = Pin(Pin.board.D4, Pin.OUT) # Yellow cable
IN3 = Pin(Pin.board.D5, Pin.OUT) # White cable
IN4 = Pin(Pin.board.D6, Pin.OUT) # Green cable

# Speed control pins (D6=GPIO9 -> ENA, D7=GPIO10 -> ENB)
ena = PWM(Pin.board.D2, freq=1000) # Gray cable
enb = PWM(Pin.board.D7, freq=1000) # Purple cable

# Speed presets (duty_u16 ranges from 0 to 65535)
MAX_PERCENT = 95
SPEEDS = {
    1: 50,
    2: 70,
    3: 95,
}


def set_speed_percent(percent):
  # Enforce the hard ceiling so power never exceeds 95%
  clamped = max(0, min(percent, MAX_PERCENT))
  duty = int(65535 * (clamped / 100))
  ena.duty_u16(duty)
  enb.duty_u16(duty)
  print(f"Speed set to {clamped}% (duty={duty})")


def set_speed_level(level):
  if level not in SPEEDS:
    raise ValueError("Speed level must be 1, 2, or 3")
  set_speed_percent(SPEEDS[level])


def forward():
  IN1.value(1)
  IN2.value(0)
  IN3.value(1)
  IN4.value(0)


def stop():
  IN1.value(0)
  IN2.value(0)
  IN3.value(0)
  IN4.value(0)
  ena.duty_u16(0)
  enb.duty_u16(0)


try:
  forward()

  for level in (1, 2, 3):
    print(f"Running Speed {level}...")
    set_speed_level(level)
    time.sleep(2)

finally:
  stop()
  print("Motors stopped.")