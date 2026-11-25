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

**État** : pas encore testé sur un vrai compteur. Essais prévus sur un Sagemcom Siconia XT211 (ORES,
Belgique), pour les deux variantes. Le gaz, les Pays-Bas et le Luxembourg suivent le composant
`dsmr` d'ESPHome et la SlimmeLezer, mais personne ne les a encore testés avec ce projet.

## Matériel

- Une **ESP32-H2 SuperMini** (Thread) ou une **ESP32-C3 SuperMini** (Wi-Fi).
- Un **câble RJ12 6P6C** (six fils), coupé à un bout.
- Une **résistance de 1 kΩ**.
- Pour Thread : un border router Thread connu de Home Assistant (module OpenThread Border Router,
  SkyConnect, hub Matter, ...).
- Un port P1 actif. En Belgique, demandez son ouverture à votre gestionnaire de réseau (Fluvius,
  ORES, RESA, ...).

## Câblage

Fiche RJ12 vue de face, languette en bas, broche 1 à gauche.

| Broche P1 | Signal | Vers la carte |
|---|---|---|
| 1 | +5 V (250 mA max) | 5V, et vers la broche 2 du P1 |
| 2 | Demande de données | Broche 1 du P1 : le compteur n'envoie que tant qu'elle est haute |
| 3 | Masse des données | GND |
| 4 | Non connectée | |
| 5 | Données (collecteur ouvert, inversées) | Broche RX, avec la résistance de 1 kΩ vers le **3V3** (jamais le 5V) |
| 6 | Masse de l'alimentation | GND |

Broche RX : **GPIO22** sur l'ESP32-H2, **GPIO20** sur l'ESP32-C3. L'UART inverse le signal : pas
de transistor. Éviter les broches de démarrage et d'USB (H2 : 2, 3, 8, 9, 15-21, 25-27 ; C3 : 2, 8,
9, 18, 19).

Flasher d'abord la carte en USB, câble P1 débranché.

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

Toutes les variantes acceptent les mises à jour poussées depuis un tableau de bord ESPHome. La
façon dont Home Assistant les propose dépend de l'endroit où tourne votre ESPHome :

| | Add-on ESPHome dans Home Assistant | ESPHome hors de Home Assistant (conteneur, autre machine) |
|---|---|---|
| Bouton Installer dans Home Assistant | Oui : l'intégration ESPHome crée une entité de mise à jour Firmware, Installer compile et pousse | Seulement avec `packages/update-from-url.yaml` : votre ESPHome compile, `tools/build.sh` publie sur un serveur web de votre LAN, Installer fait télécharger l'appareil |
| Poussée depuis le tableau de bord | Oui | Oui |
| À ajouter à la configuration | Rien | Le paquet et `update_manifest_url` |

N'utilisez jamais le paquet avec l'add-on : Home Assistant afficherait deux entités Firmware.
Le firmware Wi-Fi tout prêt se met à jour seul depuis les releases GitHub.

### Mises à jour depuis votre serveur web

```yaml
substitutions:
  update_manifest_url: http://192.168.1.10:8080/p1-reader/p1-reader.manifest.json

packages:
  p1_reader: github://tdebuilt/p1-reader/p1-reader-h2-thread.yaml@main
  update: github://tdebuilt/p1-reader/packages/update-from-url.yaml@main
```

Puis, à chaque nouvelle version, depuis le dossier de vos configurations ESPHome :

```sh
tools/build.sh p1-reader.yaml /var/www/p1-reader
```

`build.sh` compile avec l'heure du build comme version, copie l'image OTA et écrit le manifeste
en dernier ; `tools/publish.py` fait la publication seule. Le firmware contient vos identifiants
Thread et votre clé API : servez-le dans votre LAN seulement. Un appareil Thread joint un serveur
IPv4 par le NAT64 de son border router, ou une adresse IPv6 de votre LAN directement.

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

Une entité que votre compteur n'envoie pas reste inconnue : désactivez-la dans Home Assistant.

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

MIT
