from machine import Pin, time_pulse_us
import time

SPEED_OF_SOUND_CM_PER_US = 0.0343

# Capteur Gauche
trig_left = Pin(Pin.board.A3, Pin.OUT)  # A3 : envoie le signal "Blue cable"
echo_left = Pin(Pin.board.A4, Pin.IN)   # A4 : reçoit l'écho "Green cable"

# Capteur Droit
trig_right = Pin(Pin.board.A5, Pin.OUT) # A5 : envoie le signal "Blue cable"
echo_right = Pin(Pin.board.A6, Pin.IN)  # A6 : reçoit l'écho "Green cable"

trig_left.value(0)
trig_right.value(0)


def measure_distance_cm(trig, echo, timeout_us=30000):
    """Envoie une impulsion de 10 µs et retourne la distance en cm, ou None si hors de portée."""
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duration_us = time_pulse_us(echo, 1, timeout_us)
    if duration_us < 0:
        return None

    return (duration_us * SPEED_OF_SOUND_CM_PER_US) / 2


while True:
    dist_left = measure_distance_cm(trig_left, echo_left)
    time.sleep_ms(20)  # Courte pause pour éviter l'interférence entre capteurs
    dist_right = measure_distance_cm(trig_right, echo_right)

    left_str = f"{dist_left:.1f} cm" if dist_left is not None else "Aucun objet"
    right_str = f"{dist_right:.1f} cm" if dist_right is not None else "Aucun objet"

    print(f"Gauche : {left_str} | Droite : {right_str}")
    time.sleep(0.5)