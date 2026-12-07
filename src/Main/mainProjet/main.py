from machine import Pin, PWM, ADC, time_pulse_us
import time

# ---------------------------------------------------------------------------
# Réglages (à ajuster pendant les tests)
# ---------------------------------------------------------------------------
DISTANCE_OBSTACLE_CM = 20   # en dessous de cette distance -> obstacle
VITESSE_VIRAGE = 70         # % fixe pendant le virage (garde la calibration du 90°)
RECULER = True              # False = le robot ne recule pas avant de tourner
TEMPS_RECUL_MS = 300        # petit recul avant de tourner
TEMPS_VIRAGE_90_MS = 600    # durée pour faire 90° -> À CALIBRER
MEMOIRE_MS = 20000          # combien de temps un cap reste "bloqué" (20 s)
MAX_PERCENT = 95            # plafond de sécurité
DEBOUNCE_MS = 30            # durée minimale d'un appui (anti-rebond)
ECART_CLICKS_MS = 250       # délai minimum entre deux clicks

SPEED_OF_SOUND_CM_PER_US = 0.0343

# Niveaux du potentiomètre : (pourcentage max du pot, vitesse moteur, couleur RGB, nom)
NIVEAUX = [
    (5,   0,  (0, 0, 0), "Éteint"),
    (50,  50, (1, 0, 0), "Rouge - 50 %"),
    (75,  70, (0, 0, 1), "Bleu - 70 %"),
    (100, 90, (0, 1, 0), "Vert - 90 %"),
]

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
# Potentiomètre (A0)
# ---------------------------------------------------------------------------
pot = ADC(Pin.board.A0)
pot.atten(ADC.ATTN_11DB)

# ---------------------------------------------------------------------------
# DEL RGB - mêmes broches que TestRGB (anode commune : 0 = allumée)
# ---------------------------------------------------------------------------
led_r = Pin(Pin.board.D8, Pin.OUT)
led_g = Pin(Pin.board.D10, Pin.OUT)
led_b = Pin(Pin.board.D9, Pin.OUT)


def couleur(r, g, b):
    led_r.value(0 if r else 1)
    led_g.value(0 if g else 1)
    led_b.value(0 if b else 1)


# ---------------------------------------------------------------------------
# Capteur de lumière (A1) et DEL blanches (D12 et A7) en PWM
# ---------------------------------------------------------------------------
capteur_lumiere = ADC(Pin.board.A1)
capteur_lumiere.atten(ADC.ATTN_11DB)

led_blanche_1 = PWM(Pin.board.D12, freq=1000)
led_blanche_2 = PWM(Pin.board.A7, freq=1000)

INTERVALLE_LUMIERE_MS = 100   # mise à jour des DEL blanches 10 fois par seconde
derniere_maj_lumiere = time.ticks_ms()
dernier_pct_affiche = -100


def lire_lumiere_percent():
    """Moyenne de 8 lectures du TEMT6000, en % (0 = noir, 100 = très lumineux)."""
    total = 0
    for _ in range(8):
        total += capteur_lumiere.read_u16()
    return (total / 8) * 100 / 65535


def set_leds_blanches(percent):
    percent = max(0, min(percent, 100))
    duty = int(65535 * percent / 100)
    led_blanche_1.duty_u16(duty)
    led_blanche_2.duty_u16(duty)


def calcul_pct_leds(pct_lumiere):
    """Retourne le % des DEL blanches selon les paliers de lumière ambiante."""
    if pct_lumiere > 80:
        return 20
    elif pct_lumiere > 60:
        return 40
    elif pct_lumiere > 40:
        return 60
    else:
        return 100


def maj_leds_blanches():
    """Met à jour les DEL blanches par paliers selon la lumière (max 10 fois/s)."""
    global derniere_maj_lumiere, dernier_pct_affiche
    maintenant = time.ticks_ms()
    if time.ticks_diff(maintenant, derniere_maj_lumiere) < INTERVALLE_LUMIERE_MS:
        return
    derniere_maj_lumiere = maintenant

    pct_lumiere = lire_lumiere_percent()
    pct_leds = calcul_pct_leds(pct_lumiere)
    set_leds_blanches(pct_leds)

    # Affiche seulement si la valeur des DEL a changé d'au moins 5 %
    if abs(pct_leds - dernier_pct_affiche) >= 5:
        dernier_pct_affiche = pct_leds
        print(f"Lumière : {pct_lumiere:.0f} % -> DEL blanches à {pct_leds:.0f} %")


# ---------------------------------------------------------------------------
# Bouton (D11) par INTERRUPTION - 1 = appuyé, comme TestBouton
# ---------------------------------------------------------------------------
bouton = Pin(Pin.board.D11, Pin.IN, Pin.PULL_DOWN)

clic_en_attente = False
debut_appui_ms = 0
dernier_clic_ms = 0


def irq_bouton(pin):
    """Appelée automatiquement à chaque appui ou relâchement du bouton."""
    global clic_en_attente, debut_appui_ms, dernier_clic_ms
    maintenant = time.ticks_ms()
    if pin.value() == 1:
        # Appui : on note le moment
        debut_appui_ms = maintenant
    else:
        # Relâchement : c'est un vrai click si l'appui a duré assez longtemps
        # (ignore les rebonds) et si le click précédent n'est pas trop récent
        if (time.ticks_diff(maintenant, debut_appui_ms) > DEBOUNCE_MS
                and time.ticks_diff(maintenant, dernier_clic_ms) > ECART_CLICKS_MS):
            dernier_clic_ms = maintenant
            clic_en_attente = True


bouton.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=irq_bouton)


def bouton_clique():
    """Retourne True une seule fois par click."""
    global clic_en_attente
    if clic_en_attente:
        clic_en_attente = False
        return True
    return False


def attendre(ms):
    """Comme time.sleep_ms, mais s'arrête dès qu'un click arrive.
    Retourne True si un click a interrompu l'attente."""
    fin = time.ticks_add(time.ticks_ms(), ms)
    while time.ticks_diff(fin, time.ticks_ms()) > 0:
        if clic_en_attente:
            return True
        maj_leds_blanches()          # <-- AJOUT
        time.sleep_ms(5)
    return False


# ---------------------------------------------------------------------------
# Lecture du potentiomètre
# ---------------------------------------------------------------------------
def lire_pot_percent():
    total = 0
    for _ in range(8):
        total += pot.read_u16()
    return (total / 8) * 100 / 65535


def niveau_du_pot(percent):
    for i, (max_pct, _, _, _) in enumerate(NIVEAUX):
        if percent <= max_pct:
            return i
    return len(NIVEAUX) - 1


# ---------------------------------------------------------------------------
# Mémoire de direction
# ---------------------------------------------------------------------------
cap = 0
caps_bloques = {}


def marquer_bloque(c):
    caps_bloques[c] = time.ticks_ms()


def est_bloque(c):
    if c not in caps_bloques:
        return False
    if time.ticks_diff(time.ticks_ms(), caps_bloques[c]) > MEMOIRE_MS:
        del caps_bloques[c]
        return False
    return True


def reset_memoire():
    global cap
    cap = 0
    caps_bloques.clear()


# ---------------------------------------------------------------------------
# Fonctions moteurs
# ---------------------------------------------------------------------------
def set_vitesse(percent):
    percent = max(0, min(percent, MAX_PERCENT))
    duty = int(65535 * percent / 100)
    ena.duty_u16(duty)
    enb.duty_u16(duty)


def gauche(sens):   # 1 = avant, -1 = arrière, 0 = arrêt
    IN1.value(1 if sens == 1 else 0)
    IN2.value(1 if sens == -1 else 0)


def droite(sens):
    IN3.value(1 if sens == 1 else 0)
    IN4.value(1 if sens == -1 else 0)


def avancer(vitesse):
    set_vitesse(vitesse)
    gauche(1)
    droite(1)


def reculer(vitesse):
    set_vitesse(vitesse)
    gauche(-1)
    droite(-1)


def stop():
    gauche(0)
    droite(0)
    set_vitesse(0)


def tourner_90(direction):
    """Tourne de ~90°. Retourne True si un click l'a interrompu."""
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
    interrompu = attendre(TEMPS_VIRAGE_90_MS)
    stop()
    return interrompu or attendre(100)


# ---------------------------------------------------------------------------
# Fonctions capteurs
# ---------------------------------------------------------------------------
def mesurer_cm(trig, echo, timeout_us=30000):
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
    g = mesurer_cm(trig_left, echo_left)
    time.sleep_ms(20)
    d = mesurer_cm(trig_right, echo_right)
    return (g if g is not None else 999), (d if d is not None else 999)


def choisir_virage(dist_g, dist_d):
    gauche_libre = not est_bloque((cap - 90) % 360)
    droite_libre = not est_bloque((cap + 90) % 360)
    if gauche_libre and droite_libre:
        return "gauche" if dist_g > dist_d else "droite"
    if gauche_libre:
        return "gauche"
    if droite_libre:
        return "droite"
    return "demi-tour"


def eviter_obstacle(vitesse, dist_g, dist_d):
    """Fait la manœuvre complète. S'arrête net si un click arrive."""
    print(f"Obstacle au cap {cap}° ! Gauche : {dist_g:.0f} cm | Droite : {dist_d:.0f} cm")
    marquer_bloque(cap)
    stop()
    if attendre(100):
        return

    if RECULER:
        reculer(vitesse)
        interrompu = attendre(TEMPS_RECUL_MS)
        stop()
        if interrompu or attendre(100):
            return

    choix = choisir_virage(dist_g, dist_d)
    if choix == "demi-tour":
        print("-> Gauche et droite déjà bloquées : demi-tour")
        if tourner_90("droite") or tourner_90("droite"):
            return
    else:
        print(f"-> Virage 90° à {choix}")
        if tourner_90(choix):
            return

    print(f"   Nouveau cap : {cap}° | Caps bloqués : {list(caps_bloques)}")
    avancer(vitesse)


# ---------------------------------------------------------------------------
# Boucle principale
# ---------------------------------------------------------------------------
def run():
    print("Prêt : choisis le niveau avec le potentiomètre, puis click sur le bouton pour démarrer.")
    en_marche = False
    niveau_verrouille = None
    niveau_apercu = None

    while True:
        maj_leds_blanches()
        # --- 1. Bouton : démarrer / arrêter --- 
        if bouton_clique():
            if not en_marche:
                niveau = niveau_du_pot(lire_pot_percent())
                if NIVEAUX[niveau][1] == 0:
                    print("Potentiomètre entre 0 et 5 % : impossible de démarrer.")
                else:
                    en_marche = True
                    niveau_verrouille = niveau
                    _, vitesse, rgb, nom = NIVEAUX[niveau_verrouille]
                    couleur(*rgb)
                    reset_memoire()
                    avancer(vitesse)
                    print(f"DÉMARRAGE -> {nom} (potentiomètre verrouillé)")
            else:
                en_marche = False
                niveau_verrouille = None
                niveau_apercu = None   # force la mise à jour de la couleur
                stop()
                print("ARRÊT (potentiomètre déverrouillé)")

        # --- 2. À l'arrêt : la DEL suit le potentiomètre (aperçu) ---
        if not en_marche:
            pct = lire_pot_percent()
            niveau = niveau_du_pot(pct)
            if niveau != niveau_apercu:
                niveau_apercu = niveau
                couleur(*NIVEAUX[niveau][2])
                print(f"Aperçu pot : {pct:.0f} % -> {NIVEAUX[niveau][3]}")
            time.sleep_ms(20)
            continue

        # --- 3. En marche : évitement d'obstacle au niveau verrouillé ---
        vitesse = NIVEAUX[niveau_verrouille][1]
        dist_g, dist_d = lire_distances()

        if dist_g < DISTANCE_OBSTACLE_CM or dist_d < DISTANCE_OBSTACLE_CM:
            eviter_obstacle(vitesse, dist_g, dist_d)

        time.sleep_ms(20)


try:
    run()
except KeyboardInterrupt:
    print("Arrêt demandé.")
finally:
    bouton.irq(handler=None)
    stop()
    couleur(0, 0, 0)
    set_leds_blanches(0)
    print("Moteurs et DEL éteints.")