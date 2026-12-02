from machine import Pin
import time

led_right = Pin(Pin.board.A7, Pin.OUT)
led_left = Pin(Pin.board.D12, Pin.OUT)

def all_off():
  led_right.value(0)
  led_left.value(0)

def run_led_test():
  all_off()

  # 1. Right LED on
  print("Right LED on")
  led_right.value(1)
  time.sleep(1)

  # 2. Right LED off, left LED on
  print("Left LED on")
  led_right.value(0)
  led_left.value(1)
  time.sleep(1)

  # 3. Left LED off
  led_left.value(0)

  # 4. Wait 1 seconds
  time.sleep(1)

  # 5. Both LEDs on
  print("Both LEDs on")
  led_right.value(1)
  led_left.value(1)

  # 6. Wait 1 second, then turn both off
  time.sleep(1)
  all_off()

try:
  run_led_test()
finally:
  all_off()