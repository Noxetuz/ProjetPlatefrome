from machine import Pin
import time

# Bouton poussoir Keyestudio sur D11
# Le module envoie 1 (HIGH) quand il est appuyé, 0 (LOW) quand il est relâché
bouton = Pin(Pin.board.D11, Pin.IN, Pin.PULL_DOWN)

DEBOUNCE_MS = 30  # temps de stabilisation pour ignorer les rebonds du contact


def lire_stable():
    """Retourne l'état du bouton une fois qu'il est stable (anti-rebond)."""
    etat = bouton.value()
    time.sleep_ms(DEBOUNCE_MS)
    while bouton.value() != etat:
        etat = bouton.value()
        time.sleep_ms(DEBOUNCE_MS)
    return etat


def run_button_test():
    print("Test du bouton sur D11 : appuie puis relâche (Ctrl+C pour arrêter)...")
    nb_clicks = 0
    etat_precedent = lire_stable()
    debut_appui = 0

    while True:
        etat = lire_stable()

        if etat != etat_precedent:
            if etat == 1:
                # Front montant : le bouton vient d'être appuyé
                debut_appui = time.ticks_ms()
                print("Appuyé...")
            else:
                # Front descendant : le bouton vient d'être relâché -> click complet
                duree = time.ticks_diff(time.ticks_ms(), debut_appui)
                nb_clicks += 1
                print(f"Relâché -> Click complet #{nb_clicks} (durée : {duree} ms)")
            etat_precedent = etat

        time.sleep_ms(5)


try:
    run_button_test()
except KeyboardInterrupt:
    print("Test arrêté.")