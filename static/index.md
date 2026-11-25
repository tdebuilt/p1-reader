<!-- Derived from esphome/esphome-project-template, Apache-2.0 (LICENSES/Apache-2.0.txt); modified. -->
# P1 Reader

Read a Benelux smart meter through its P1 port with an ESP32-C3 SuperMini, powered by the meter,
and send the readings to Home Assistant over Wi-Fi.

Wiring, entities and the Thread variant (ESP32-H2): see the
[README](https://github.com/tdebuilt/p1-reader#readme).

# Install

Connect the ESP32-C3 SuperMini over USB, with the P1 cable unplugged, then press the button. After
flashing, give the board your Wi-Fi over USB or Bluetooth.

<esp-web-install-button manifest="firmware/p1-reader.manifest.json"></esp-web-install-button>

<script type="module" src="https://unpkg.com/esp-web-tools@10/dist/web/install-button.js?module"></script>

Updates then come from Home Assistant, through the firmware update entity of the device.
