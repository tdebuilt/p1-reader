# P1 Reader

[English](README.md)

P1 Reader lit un compteur intelligent du Benelux par son port P1 et envoie les relevés à Home
Assistant avec ESPHome. Il tourne sur une carte ESP32 nue, alimentée par le compteur lui-même : un
seul câble, pas d'alimentation.

Deux variantes :

| | ESP32-H2 SuperMini, Thread | ESP32-C3 SuperMini, Wi-Fi |
|---|---|---|
| Réseau | Thread, par votre border router | Wi-Fi |
| Installation | Compilation dans votre ESPHome | Page d'installation, ou compilation dans votre ESPHome |
| Mises à jour | Depuis votre ESPHome | Depuis les releases GitHub (entité de mise à jour dans Home Assistant), ou votre ESPHome |
| Alimentation | Port P1 | Port P1 |

Thread n'a pas de firmware tout prêt : ESPHome intègre les identifiants du réseau Thread au firmware.

**État** : les deux variantes ont lu un vrai compteur, un Sagemcom Siconia XT211 triphasé (ORES,
Belgique), électricité seule : l'ESP32-C3 du 7 au 30 décembre 2026, puis l'ESP32-H2, alimentée par le
seul port P1, routeur du maillage Thread et mise à jour par Thread depuis un tableau de bord ESPHome.
L'ESP32-C3 a aussi été flashée depuis la page d'installation et mise à jour depuis une release GitHub
(26.12.1 vers 26.12.2) par l'entité de mise à jour de Home Assistant. Le gaz, les Pays-Bas et le Luxembourg suivent le composant `dsmr`
d'ESPHome et la SlimmeLezer, mais personne ne les a encore testés avec ce projet.

## Matériel

- Une **ESP32-H2 SuperMini** (Thread) ou une **ESP32-C3 SuperMini** (Wi-Fi).
- Un **câble RJ12 6P6C** (six fils), coupé à un bout.
- Une **résistance de 1 kΩ**.
- Pour Thread : un border router Thread connu de Home Assistant (module OpenThread Border Router,
  SkyConnect, hub Matter, ...).
- Un port P1 actif. En Belgique, demandez son ouverture à votre gestionnaire de réseau (Fluvius,
  ORES, RESA, ...).

## Câblage

![Câblage de l'ESP32-H2 SuperMini](docs/wiring-h2.svg)

![Câblage de l'ESP32-C3 SuperMini](docs/wiring-c3.svg)

Avant de souder, repérez la broche 1 au multimètre, câble branché au compteur : +5 V entre la
broche 1 (pointe rouge) et la broche 6 (pointe noire). Les deux fils extérieurs sont les broches 1
et 6.

| Broche P1 | Signal | Vers la carte |
|---|---|---|
| 1 | +5 V (250 mA max) | 5V, et vers la broche 2 du P1 |
| 2 | Demande de données | Broche 1 du P1 : le compteur n'envoie que tant qu'elle est haute |
| 3 | Masse des données | GND |
| 4 | Non connectée | |
| 5 | Données (collecteur ouvert, inversées) | Pastille de données (RX ou 20), avec la résistance de 1 kΩ vers le **3V3** (jamais le 5V) |
| 6 | Masse de l'alimentation | GND |

Les données vont sur la pastille marquée **RX** sur l'ESP32-H2 (GPIO23), et **20** sur l'ESP32-C3
(GPIO20). Chaque carte n'a qu'une pastille GND : les broches 3 et 6 du P1 y vont toutes les deux. L'UART inverse le signal : pas de transistor.

Sur l'ESP32-H2, RX et 3V3 sont sur des bords opposés : posez la résistance en travers du dos de la
carte, une patte dans chaque trou, sous gaine thermo pour ne toucher aucune autre pastille, et soudez
le fil de données sur RX côté composants. Ni fil ni colle sur l'antenne céramique, au bout de la carte.

Flasher d'abord la carte en USB, câble P1 débranché. Ne jamais brancher l'USB et le compteur en même
temps : les deux alimentent la pastille 5V.

## Installation

### ESP32-H2, Thread

1. Ajoutez le jeu de données actif de votre réseau Thread au `secrets.yaml` de votre ESPHome :
   `thread_tlv: "0e08..."`. Home Assistant l'affiche dans Paramètres > Thread ; sur un border
   router OpenThread, `ot-ctl dataset active -x` l'affiche.
2. Créez un appareil avec cette configuration, puis installez-le en USB :

```yaml
substitutions:
  name: p1-reader
  friendly_name: P1 Reader
  tariff_1_label: normal  # Belgique ; Pays-Bas : low
  tariff_2_label: low     # Belgique ; Pays-Bas : normal

packages:
  p1_reader: github://tdebuilt/p1-reader/p1-reader-h2-thread.yaml@main

api:
  encryption:
    key: !secret p1_reader_api_key
```

La carte rejoint le réseau Thread comme routeur, et Home Assistant la découvre.

### ESP32-C3, Wi-Fi

Ouvrez la [page d'installation](https://tdebuilt.github.io/p1-reader/) dans Chrome ou Edge, flashez
la carte, puis donnez-lui votre Wi-Fi par USB ou Bluetooth. Home Assistant la découvre ; adoptez-la
dans ESPHome si vous voulez changer sa configuration.

## Mises à jour

| Votre installation | Comment mettre à jour |
|---|---|
| Add-on ESPHome dans Home Assistant | Bouton Installer de l'entité de mise à jour Firmware dans Home Assistant |
| ESPHome hors de Home Assistant (conteneur, autre machine) | Dans votre tableau de bord ESPHome : Install > Wirelessly, ou Update all |
| Firmware Wi-Fi tout prêt, sans ESPHome | Bouton Installer dans Home Assistant, depuis les releases GitHub |

## Entités

| Groupe | Entités |
|---|---|
| Puissance | Consommée, produite, par phase L1 à L3 |
| Énergie | Consommée et produite par tarif (BE, NL), registre unique (LU) |
| Réseau | Tension et intensité par phase, coupures, coupures longues |
| Belgique | Demande moyenne actuelle, demande maximale du mois (tarif capacitaire), puissance et intensité maximales par phase |
| Gaz | Gaz consommé (NL), gaz consommé (BE) |
| Autres | Tarif actif, horodatage |
| Diagnostic | Uptime, version ESPHome, identification et version DSMR, rôle et canal Thread (H2), signal Wi-Fi (C3) |

Puissances, tensions, intensités et demande moyenne sont moyennées sur 10 secondes
(`publish_interval`). Une valeur moyennée, ou un index d'énergie, n'est ensuite publiée que si elle a
bougé d'au moins un pas depuis la dernière valeur publiée : 20 W pour les puissances et la demande
moyenne (`power_delta`), 0,1 A (`current_delta`), 1 V (`voltage_delta`), 10 Wh pour les index
(`energy_delta`). Home Assistant n'affiche jamais une valeur plus éloignée du compteur que ce pas, les
totaux d'énergie restent exacts, et la base n'est presque pas écrite tant que la charge est stable.
Un pas à `"0"` publie chaque changement.

Désactivées par défaut, car beaucoup de compteurs ne les envoient pas : coupures, coupures longues,
puissance et intensité maximales par phase (le limiteur : inconnues quand le compteur n'annonce pas de
limite), la version DSMR néerlandaise et les registres d'énergie luxembourgeois. Activez-les dans Home Assistant si votre compteur les envoie.
Toute autre entité que votre compteur n'envoie pas reste inconnue : désactivez-la dans Home Assistant.

**Tarif actif** affiche `tariff 1` ou `tariff 2` tant que `tariff_1_label` et `tariff_2_label` ne
sont pas réglés. Le tarif 1 est le tarif de jour en Belgique, et le tarif bas aux Pays-Bas.

## Luxembourg

Les compteurs Smarty chiffrent leurs trames. Mettez la clé de votre gestionnaire de réseau dans
`secrets.yaml` (`dsmr_decryption_key`, 32 caractères hexadécimaux) et ajoutez le paquet à votre
appareil :

```yaml
packages:
  p1_reader: github://tdebuilt/p1-reader/p1-reader-c3-wifi.yaml@main
  luxembourg: github://tdebuilt/p1-reader/packages/luxembourg.yaml@main
```

Activez ensuite les deux entités d'énergie luxembourgeoises dans Home Assistant : elles sont désactivées par défaut.

## Dépannage

- **Aucune lecture** : vérifiez que la broche 2 du P1 est reliée à la broche 1, et que la
  résistance va au 3V3.
- **Trames illisibles** : regardez la trame brute dans les logs de l'appareil. Ajoutez
  `logger: {logs: {dsmr: VERY_VERBOSE}}` à votre configuration le temps du test.
- **Redémarrages** (l'uptime retombe) : la carte tire plus que ce que donne le port P1.
  Alimentez-la en USB et ne reliez plus la broche 1 du P1 à la carte (gardez les broches 1 et 2
  reliées entre elles).

## Remerciements

Construit sur le composant [`dsmr`](https://esphome.io/components/sensor/dsmr/) d'ESPHome, et
nourri des configurations de la [SlimmeLezer](https://github.com/zuidwijk/slimmelezer).

## Licence

MIT ([LICENSE](LICENSE)). Les workflows GitHub, les réglages de release et de lint, la
configuration du firmware tout prêt et la page d'installation dérivent de
[esphome/esphome-project-template](https://github.com/esphome/esphome-project-template) et restent
sous Apache-2.0 ([LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)) ; chacun de ces fichiers le dit
en première ligne.
