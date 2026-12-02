from machine import Pin
import time

# DEL RGB Keyestudio (Common Anode / Active-Low: 0 = ON, 1 = OFF)
# Adjust D8, D9, D10 to match which physical pin drives R, G, and B on your board
pin_r = Pin(Pin.board.D8, Pin.OUT)
pin_g = Pin(Pin.board.D10, Pin.OUT)
pin_b = Pin(Pin.board.D9, Pin.OUT)


def couleur(r, g, b):
    # Convert 1 (on) / 0 (off) to active-low output (0 = on, 1 = off)
    pin_r.value(0 if r else 1)
    pin_g.value(0 if g else 1)
    pin_b.value(0 if b else 1)


try:
    print("Rouge")
    couleur(1, 0, 0)
    time.sleep(1)

    print("Vert")
    couleur(0, 1, 0)
    time.sleep(1)

    print("Bleu")
    couleur(0, 0, 1)
    time.sleep(1)

    print("Blanc (les 3 allumées)")
    couleur(1, 1, 1)
    time.sleep(1)

finally:
    couleur(0, 0, 0)
    print("Éteinte.")