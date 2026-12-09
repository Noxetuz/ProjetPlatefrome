# ProjetPlatefrome
Projet d'études pour le cours de plateformes embarquées


## Livrable 1 / semaine 17-20 novembre

### Description du projet: 
Le projet de fin de session consiste à concevoir une balayeuse (sans la fonction aspiration) miniature capable de se déplacer dans une pièce de façon autonome.

### Fonctionnalité:
L'objectif du projet est d'être capable de déplacer la mini balayeuse sans quelle impacte contre un obstacle. 

Les fonctionnalités principales:
- Déplacement autonome 
- Détection d'obstacle
- Changement de direction
- Navigation intelligente
- Trois états de la balayeuse manipulé par un potentiomètre et un bouton :
        - Vitesse 1 : vitesse des moteurs à 50% et indique par une lumière rouge de la LED RGB
        - Vitesse 2 : vitesse des moteurs à 70% et indique par une lumière bleu de la LED RGB
        - Vitesse 3 : vitesse des moteurs à 90% et indique par une lumière vert de la LED RGB
- Régulation des lumières LED en accord avec la luminosité ressenti par le senseur de lumière


### Diagramme fonctionnel

```mermaid
flowchart TD
    A["Acquérir les informations<br/>Détecter les obstacles"]
    B["Traiter les informations<br/>Analyser les distances"]
    C["Contrôler le déplacement<br/>Choisir la direction"]
    D["Se déplacer<br/>Actionner les moteurs"]

    A --> B
    B --> C
    C --> D
    D --> A
```
## Schéma électronique

```mermaid
flowchart LR
    BAT9["Batteries 6×AA<br/>(9 V)"]
    BAT45["Batteries 3×AA<br/>(4,5 V)"]
    ESP["Arduino Nano ESP32"]
    L298["L298N<br/>pont en H"]
    MG["Moteurs gauche ×2"]
    MD["Moteurs droite ×2"]
    US1["HC-SR04 #1<br/>ultrasons gauche"]
    US2["HC-SR04 #2<br/>ultrasons droite"]
    LUM["TEMT6000<br/>luminosité"]
    POT["Potentiomètre"]
    BTN["Bouton poussoir"]
    RGB["DEL RGB"]
    LED1["DEL blanche 1"]
    LED2["DEL blanche 2"]
 
    BAT9 -->|"+9 V → 12V"| L298
    BAT45 -->|"+4,5 V → VCC"| US1
    BAT45 -->|"+4,5 V → VCC"| US2
 
    ESP -->|"D3 → IN1, D4 → IN2"| L298
    ESP -->|"D5 → IN3, D6 → IN4"| L298
    L298 -->|"OUT1 / OUT2"| MG
    L298 -->|"OUT3 / OUT4"| MD
 
    ESP -->|"A3 → Trig"| US1
    US1 -->|"Echo → A4"| ESP
    ESP -->|"A5 → Trig"| US2
    US2 -->|"Echo → A6"| ESP
 
    LUM -->|"SIG → A1"| ESP
    POT -->|"S → A0"| ESP
    BTN -->|"S → D12"| ESP
    ESP -->|"D8 / D9 / D10 → R / B / G"| RGB
    ESP -->|"A7"| LED1
    ESP -->|"D12"| LED2
```



### Liste des composants
- Chassis 2pcs
- Wheel 4pcs
- Velocimetry Code Wheel 4pcs
- DC Gear Motor 4pcs
- Conteneur de batteries pour 6 AA batteries 1pcs
- Conteneur de batteries pour 3 AA batteries 1pcs
- Fastener 8pcs
- HC-SR04 2022 Ultrasound Sensor x 2
- Keyestudio TEMT6000 Ambient Light Sensor Module
- L298N dual H-bridge motor driver module
- Arduino nano ESP32 
- Keyestudio LED Module (led lanche) x 2
- Keyestudio RGB LED (led RGB)
- Keyestudio Digital Push Button Switch Module (Boutton pousoir)
- Keyestudio VR sensor (Potentiometre)

### Broches utilisées
- Broche A0 = Potentiomètre
- Broche A1 = Senseur de luminosité)
- Broche A3 (trig) - A4 (echo) = Senseur ultrasons gauche
- Broche A5 (trig) - A6 (echo) = Senseur ultrasons droit
- Broche A7 = LED blanche
- Broche D2 (ENA) - D3 (IN1) - D4 (IN2) - D5 (IN3) - D6 (IN4) - D7 (ENB) = Moteur
- Broche D8 (R) - D8 (B) - D10 (G) = RGB LED
- Broche D11 = Bouton
- Broche D12 = LED blanches

### Répartition des tâches
- Pour la construction de la machine : L'ensemble de l'équipe
- Pour les fonctionnalités: Dépendront des compétences de l'équipe 







  




