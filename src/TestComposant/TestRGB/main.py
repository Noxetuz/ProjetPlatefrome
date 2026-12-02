from machine import Pin
import time

# DEL RGB Keyestudio
rouge = Pin(Pin.board.D8, Pin.OUT)
vert = Pin(Pin.board.D9, Pin.OUT)
bleu = Pin(Pin.board.D10, Pin.OUT)


def couleur(r, g, b):
    rouge.value(r)
    vert.value(g)
    bleu.value(b)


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