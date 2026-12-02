from machine import Pin, PWM, time_pulse_us
import time

# ---------------------------------------------------------------------------
# Réglages (à ajuster pendant les tests)
# ---------------------------------------------------------------------------
DISTANCE_OBSTACLE_CM = 20   # en dessous de cette distance -> obstacle
VITESSE_AVANCE = 60         # % de puissance en ligne droite
VITESSE_VIRAGE = 70         # % de puissance pendant le virage
RECULER = True              # False = le robot ne recule pas avant de tourner
TEMPS_RECUL_MS = 300        # petit recul avant de tourner
TEMPS_VIRAGE_90_MS = 600    # durée pour faire 90° -> À CALIBRER
MEMOIRE_MS = 20000          # combien de temps un cap reste "bloqué" (20 s)
MAX_PERCENT = 95            # plafond de sécurité

SPEED_OF_SOUND_CM_PER_US = 0.0343

# ---------------------------------------------------------------------------
# Moteurs (L298N)
# ---------------------------------------------------------------------------
IN1 = Pin(Pin.board.D3, Pin.OUT)  # Gauche  - Orange cable
IN2 = Pin(Pin.board.D4, Pin.OUT)  # Gauche  - Yellow cable
IN3 = Pin(Pin.board.D5, Pin.OUT)  # Droite  - White cable
IN4 = Pin(Pin.board.D6, Pin.OUT)  # Droite  - Green cable
ena = PWM(Pin.board.D2, freq=1000)  # Vitesse gauche - Gray cable
enb = PWM(Pin.board.D7, freq=1000)  # Vitesse droite - Purple cable

# ---------------------------------------------------------------------------
# Capteurs ultrasons
# ---------------------------------------------------------------------------
trig_left = Pin(Pin.board.A3, Pin.OUT)
echo_left = Pin(Pin.board.A4, Pin.IN)
trig_right = Pin(Pin.board.A5, Pin.OUT)
echo_right = Pin(Pin.board.A6, Pin.IN)
trig_left.value(0)
trig_right.value(0)

# ---------------------------------------------------------------------------
# Mémoire de direction
# ---------------------------------------------------------------------------
cap = 0                # direction actuelle : 0 = départ, 90 = droite, 180, 270
caps_bloques = {}      # { cap : moment où l'obstacle a été vu (ms) }


def marquer_bloque(c):
    caps_bloques[c] = time.ticks_ms()


def est_bloque(c):
    """Vrai si le cap c a eu un obstacle il y a moins de MEMOIRE_MS."""
    if c not in caps_bloques:
        return False
    if time.ticks_diff(time.ticks_ms(), caps_bloques[c]) > MEMOIRE_MS:
        del caps_bloques[c]   # souvenir trop vieux -> on l'oublie
        return False
    return True


# ---------------------------------------------------------------------------
# Fonctions moteurs
# ---------------------------------------------------------------------------
def set_vitesse(percent):
    percent = max(0, min(percent, MAX_PERCENT))
    duty = int(65535 * percent / 100)
    ena.duty_u16(duty)
    enb.duty_u16(duty)


def gauche(sens):   # sens : 1 = avant, -1 = arrière, 0 = arrêt
    IN1.value(1 if sens == 1 else 0)
    IN2.value(1 if sens == -1 else 0)


def droite(sens):
    IN3.value(1 if sens == 1 else 0)
    IN4.value(1 if sens == -1 else 0)


def avancer(vitesse=VITESSE_AVANCE):
    set_vitesse(vitesse)
    gauche(1)
    droite(1)


def reculer(vitesse=VITESSE_AVANCE):
    set_vitesse(vitesse)
    gauche(-1)
    droite(-1)


def stop():
    gauche(0)
    droite(0)
    set_vitesse(0)


def tourner_90(direction):
    """Tourne sur place de ~90° et met à jour le cap."""
    global cap
    set_vitesse(VITESSE_VIRAGE)
    if direction == "gauche":
        gauche(-1)
        droite(1)
        cap = (cap - 90) % 360
    else:
        gauche(1)
        droite(-1)
        cap = (cap + 90) % 360
    time.sleep_ms(TEMPS_VIRAGE_90_MS)
    stop()
    time.sleep_ms(100)


# ---------------------------------------------------------------------------
# Fonctions capteurs
# ---------------------------------------------------------------------------
def mesurer_cm(trig, echo, timeout_us=30000):
    """Retourne la distance en cm, ou None si rien n'est détecté."""
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)
    duree = time_pulse_us(echo, 1, timeout_us)
    if duree < 0:
        return None
    return (duree * SPEED_OF_SOUND_CM_PER_US) / 2


def lire_distances():
    """Retourne (gauche, droite) en cm. 'Rien détecté' = 999 cm (voie libre)."""
    g = mesurer_cm(trig_left, echo_left)
    time.sleep_ms(20)
    d = mesurer_cm(trig_right, echo_right)
    return (g if g is not None else 999), (d if d is not None else 999)


# ---------------------------------------------------------------------------
# Choix de la direction
# ---------------------------------------------------------------------------
def choisir_virage(dist_g, dist_d):
    """Retourne 'gauche', 'droite' ou 'demi-tour' selon la mémoire et les capteurs."""
    gauche_libre = not est_bloque((cap - 90) % 360)
    droite_libre = not est_bloque((cap + 90) % 360)

    if gauche_libre and droite_libre:
        # Aucun souvenir : on tourne du côté où il y a le plus d'espace
        return "gauche" if dist_g > dist_d else "droite"
    if gauche_libre:
        return "gauche"
    if droite_libre:
        return "droite"
    return "demi-tour"   # les deux côtés sont bloqués


# ---------------------------------------------------------------------------
# Boucle principale
# ---------------------------------------------------------------------------
def run():
    print("Évitement d'obstacle avec mémoire démarré (Ctrl+C pour arrêter)")
    avancer()

    while True:
        dist_g, dist_d = lire_distances()

        if dist_g < DISTANCE_OBSTACLE_CM or dist_d < DISTANCE_OBSTACLE_CM:
            print(f"Obstacle au cap {cap}° ! Gauche : {dist_g:.0f} cm | Droite : {dist_d:.0f} cm")
            marquer_bloque(cap)
            stop()
            time.sleep_ms(100)

            if RECULER:
                reculer()
                time.sleep_ms(TEMPS_RECUL_MS)
                stop()
                time.sleep_ms(100)

            choix = choisir_virage(dist_g, dist_d)
            if choix == "demi-tour":
                print("-> Gauche et droite déjà bloquées : demi-tour")
                tourner_90("droite")
                tourner_90("droite")
            else:
                print(f"-> Virage 90° à {choix}")
                tourner_90(choix)

            print(f"   Nouveau cap : {cap}° | Caps bloqués en mémoire : {list(caps_bloques)}")
            avancer()

        time.sleep_ms(30)


try:
    run()
except KeyboardInterrupt:
    print("Arrêt demandé.")
finally:
    stop()
    print("Moteurs arrêtés.")