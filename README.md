# P1 Reader

[Français](README.fr.md)

P1 Reader reads a Benelux smart meter through its P1 port and sends the readings to Home Assistant
with ESPHome. It runs on a bare ESP32 board powered by the meter itself: one cable, no power supply.

Two variants:

| | ESP32-H2 SuperMini, Thread | ESP32-C3 SuperMini, Wi-Fi |
|---|---|---|
| Network | Thread, through your border router | Wi-Fi |
| Install | Compile in your own ESPHome | Install page, or compile in your own ESPHome |
| Updates | From your ESPHome dashboard | From GitHub releases (Home Assistant update entity), or your dashboard |
| Power | P1 port | P1 port |

Thread has no pre-built firmware: ESPHome compiles the Thread network credentials into the firmware.

**Status**: both variants have read a real meter, a three-phase Sagemcom Siconia XT211 (ORES,
Belgium), electricity only: the ESP32-C3 from December 7 to December 30, 2026, then the ESP32-H2,
powered by the P1 port alone, routing for the Thread mesh and updated over Thread from an ESPHome
dashboard. The ESP32-C3 has also been flashed from the install page and updated from a GitHub
release (26.12.1 to 26.12.2) through the Home Assistant update entity. Gas, the Netherlands and Luxembourg follow the ESPHome `dsmr` component and the
SlimmeLezer, but no one has tested them with this project yet.

## What you need

- An **ESP32-H2 SuperMini** (Thread) or an **ESP32-C3 SuperMini** (Wi-Fi).
- An **RJ12 6P6C cable** (all six wires), cut at one end.
- A **1 kΩ resistor**.
- For Thread: a Thread border router known to Home Assistant (OpenThread Border Router add-on,
  SkyConnect, a Matter hub, ...).
- An active P1 port. In Belgium, ask your grid operator to open it (Fluvius, ORES, RESA, ...).

## Wiring

![Wiring of the ESP32-H2 SuperMini](docs/wiring-h2.svg)

![Wiring of the ESP32-C3 SuperMini](docs/wiring-c3.svg)

Before soldering, find pin 1 with a multimeter on the cable plugged into the meter: +5 V between
pin 1 (red probe) and pin 6 (black probe). The two outer wires are pins 1 and 6.

| P1 pin | Signal | To the board |
|---|---|---|
| 1 | +5 V (250 mA max) | 5V, and to P1 pin 2 |
| 2 | Data request | P1 pin 1: the meter only sends while it is high |
| 3 | Data ground | GND |
| 4 | Not connected | |
| 5 | Data (open collector, inverted) | Data pad (RX or 20), with the 1 kΩ resistor to **3V3** (never to 5V) |
| 6 | Power ground | GND |

Data goes to the pad labelled **RX** on the ESP32-H2 (GPIO23), and **20** on the ESP32-C3 (GPIO20).
Each board has a single GND pad: P1 pins 3 and 6 both go to it. The UART inverts the signal: no transistor needed.

On the ESP32-H2, RX and 3V3 sit on opposite edges: lay the resistor across the back of the board, legs
through both holes, in heat-shrink so it touches no other pad, and solder the data wire on RX from the
front. Keep wires and glue off the ceramic antenna at the far end of the board.

Flash the board over USB first, with the P1 cable unplugged. Never connect USB and the meter at the
same time: both feed the 5V pad.

## Install

### ESP32-H2, Thread

1. Add the active dataset of your Thread network to the `secrets.yaml` of your ESPHome:
   `thread_tlv: "0e08..."`. Home Assistant shows it under Settings > Thread; on an OpenThread
   border router, `ot-ctl dataset active -x` prints it.
2. Create a device with this configuration, then install it over USB:

```yaml
substitutions:
  name: p1-reader
  friendly_name: P1 Reader
  tariff_1_label: normal  # Belgium; the Netherlands: low
  tariff_2_label: low     # Belgium; the Netherlands: normal

packages:
  p1_reader: github://tdebuilt/p1-reader/p1-reader-h2-thread.yaml@main

api:
  encryption:
    key: !secret p1_reader_api_key
```

The board joins the Thread network as a router, and Home Assistant discovers it.

### ESP32-C3, Wi-Fi

Open the [install page](https://tdebuilt.github.io/p1-reader/) in Chrome or Edge, flash the board,
then give it your Wi-Fi over USB or Bluetooth. Home Assistant discovers it; adopt it in ESPHome if
you want to change the configuration.

## Updates

| Your setup | How to update |
|---|---|
| ESPHome add-on in Home Assistant | Install button of the Firmware update entity in Home Assistant |
| ESPHome outside Home Assistant (container, other host) | In your ESPHome dashboard: Install > Wirelessly, or Update all |
| Wi-Fi pre-built firmware, no ESPHome | Install button in Home Assistant, from GitHub releases |

## Entities

| Group | Entities |
|---|---|
| Power | Consumed, produced, per phase L1 to L3 |
| Energy | Consumed and produced per tariff (BE, NL), single register (LU) |
| Grid | Voltage and current per phase, power failures, long power failures |
| Belgium | Current average demand, maximum demand of the month (capacity tariff), maximum power and current per phase |
| Gas | Gas consumed (NL), gas consumed (BE) |
| Other | Active tariff, timestamp |
| Diagnostic | Uptime, ESPHome version, DSMR identification and version, Thread role and channel (H2), Wi-Fi signal (C3) |

Power, voltage, current and average demand are averaged over 10 seconds (`publish_interval`). An
averaged value, or an energy register, is then published only when it moved by at least a set step
since the last value published: 20 W for power and average demand (`power_delta`), 0.1 A
(`current_delta`), 1 V (`voltage_delta`), 10 Wh for energy registers (`energy_delta`). Home
Assistant never shows a value further than that step from the meter, the energy totals stay exact,
and the database is barely written while the load is steady. Set a step to `"0"` to publish every
change.

Disabled by default, because many meters do not send them: power failures, long power failures,
maximum power and current per phase (the limiter: unknown when the meter reports no limit), the
Dutch DSMR version, and the Luxembourg energy registers. Enable them in Home Assistant if your meter sends them. Any other entity your
meter does not send stays unknown: disable it in Home Assistant.

**Active tariff** shows `tariff 1` or `tariff 2` unless you set `tariff_1_label` and
`tariff_2_label`. Tariff 1 is the day tariff in Belgium and the low tariff in the Netherlands.

## Luxembourg

Smarty meters encrypt their telegrams. Put the key from your grid operator in `secrets.yaml`
(`dsmr_decryption_key`, 32 hex characters) and add the package to your device:

```yaml
packages:
  p1_reader: github://tdebuilt/p1-reader/p1-reader-c3-wifi.yaml@main
  luxembourg: github://tdebuilt/p1-reader/packages/luxembourg.yaml@main
```

Then enable the two Luxembourg energy entities in Home Assistant: they are disabled by default.

## Troubleshooting

- **No reading**: check that P1 pin 2 is tied to pin 1, and the pull-up goes to 3V3.
- **Telegrams fail to parse**: look at the raw telegram in the device logs. Add
  `logger: {logs: {dsmr: VERY_VERBOSE}}` to your configuration for a short while.
- **Restarts** (Uptime drops): the board draws more than the P1 port gives. Power it from USB
  and leave P1 pin 1 unconnected to the board (keep pins 1 and 2 bridged).

## Credits

Built on the ESPHome [`dsmr`](https://esphome.io/components/sensor/dsmr/) component, and informed by
the [SlimmeLezer](https://github.com/zuidwijk/slimmelezer) configurations.

## License

MIT ([LICENSE](LICENSE)). The GitHub workflows, the release and lint settings, the factory
configuration and the install page derive from
[esphome/esphome-project-template](https://github.com/esphome/esphome-project-template) and stay
under Apache-2.0 ([LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)); each of these files says so
in its first line.
