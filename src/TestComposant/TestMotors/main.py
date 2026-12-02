import time
from machine import Pin

# Adjust pin numbers if your Nano ESP32 uses direct ESP32-S3 GPIO numbering
in1 = Pin(Pin.board.D3, Pin.OUT)
in2 = Pin(Pin.board.D4, Pin.OUT)
in3 = Pin(Pin.board.D5, Pin.OUT)
in4 = Pin(Pin.board.D6, Pin.OUT)


def stop():
  in1.value(0)
  in2.value(0)
  in3.value(0)
  in4.value(0)


def left_forward():
  in1.value(1)
  in2.value(0)


def left_backward():
  in1.value(0)
  in2.value(1)


def right_forward():
  in3.value(1)
  in4.value(0)


def right_backward():
  in3.value(0)
  in4.value(1)


try:
  stop()
  print("Testing left motors forward...")
  left_forward()
  time.sleep(1.5)
  stop()
  time.sleep(0.5)

  print("Testing right motors forward...")
  right_forward()
  time.sleep(1.5)
  stop()
  time.sleep(0.5)

  print("Testing all forward...")
  left_forward()
  right_forward()
  time.sleep(1.5)

  print("Testing all backward...")
  left_backward()
  right_backward()
  time.sleep(1.5)

finally:
  stop()
  print("Done.")