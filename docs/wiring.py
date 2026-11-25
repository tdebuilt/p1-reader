#!/usr/bin/env python3
"""Generate the wiring diagrams: docs/wiring-h2.svg and docs/wiring-c3.svg.

Left: the wiring between the P1 cable and the board. Right: the board seen from the front, USB-C
up, with the pads in their real order (silkscreen labels), the used ones in the colour of their
wire. Pad order from the board silkscreen and the espboards.dev pinout of the ESP32-H2 Super Mini.

    python3 docs/wiring.py
"""

from pathlib import Path

FONT = "font-family='Helvetica, Arial, sans-serif'"
RED, BLACK, GREEN, ORANGE, GREY = "#d32f2f", "#212121", "#2e7d32", "#ef6c00", "#9e9e9e"

BOARDS = {
    "h2": {
        "title": "ESP32-H2 SuperMini (Thread)",
        "name": "ESP32-H2 SuperMini",
        "colour": "#1f5fa8",
        "rx": "RX (GPIO23)",
        # Front view, USB-C up, top to bottom
        "left": ["TX", "RX", "0", "1", "2", "3", "4", "5", "8"],
        "right": ["5V", "GND", "3V3", "14", "13", "12", "11", "10", "9"],
        "used": {"RX": GREEN, "5V": RED, "GND": BLACK, "3V3": ORANGE},
    },
    "c3": {
        "title": "ESP32-C3 SuperMini (Wi-Fi)",
        "name": "ESP32-C3 SuperMini",
        "colour": "#262626",
        "rx": "20 (GPIO20, RX)",
        "left": ["5", "6", "7", "8", "9", "10", "20", "21"],
        "right": ["5V", "G", "3.3", "4", "3", "2", "1", "0"],
        "used": {"20": GREEN, "5V": RED, "G": BLACK, "3.3": ORANGE},
    },
}


def schematic(a, b):
    """Logical wiring, P1 cable on the left, board pins on the right."""
    a(f"<rect x='30' y='70' width='250' height='300' rx='10' fill='#f5f5f5' stroke='{BLACK}' stroke-width='2'/>")
    a("<text x='155' y='96' font-size='16' font-weight='bold' text-anchor='middle'>P1 port (RJ12 cable)</text>")
    pins = [(1, "+5 V", RED), (2, "Data request", RED), (3, "Data GND", BLACK),
            (4, "Not connected", GREY), (5, "Data (inverted)", GREEN), (6, "Power GND", BLACK)]
    py = {}
    for i, (n, label, col) in enumerate(pins):
        y = 130 + i * 42
        py[n] = y
        a(f"<circle cx='260' cy='{y}' r='9' fill='{col}' stroke='{BLACK}' stroke-width='1.5'/>")
        a(f"<text x='48' y='{y + 6}' font-size='16' font-weight='bold'>{n}</text>")
        a(f"<text x='72' y='{y + 6}' font-size='15' fill='{'#757575' if n == 4 else BLACK}'>{label}</text>")

    bx = 520
    a(f"<rect x='{bx}' y='70' width='210' height='300' rx='10' fill='#e3f2fd' stroke='{BLACK}' stroke-width='2'/>")
    a(f"<text x='{bx + 105}' y='96' font-size='16' font-weight='bold' text-anchor='middle'>{b['name']}</text>")
    for label, y, col in (("5V", py[1], RED), ("GND", py[3], BLACK), ("3V3", py[4], ORANGE), (b["rx"], py[5], GREEN)):
        a(f"<circle cx='{bx + 20}' cy='{y}' r='9' fill='{col}' stroke='{BLACK}' stroke-width='1.5'/>")
        a(f"<text x='{bx + 38}' y='{y + 6}' font-size='15' font-weight='bold'>{label}</text>")

    # +5 V, with pins 1 and 2 bridged
    a(f"<path d='M269 {py[1]} H{bx + 11}' stroke='{RED}' stroke-width='4' fill='none'/>")
    a(f"<path d='M269 {py[2]} H300 V{py[1]}' stroke='{RED}' stroke-width='4' fill='none'/>")
    a(f"<circle cx='300' cy='{py[1]}' r='5' fill='{RED}'/>")
    a(f"<text x='308' y='{py[2] + 5}' font-size='13' fill='{RED}'>pins 1 and 2 bridged</text>")
    # Both grounds to the single GND pad; pin 6 hops over the data line
    a(f"<path d='M269 {py[3]} H{bx + 11}' stroke='{BLACK}' stroke-width='4' fill='none'/>")
    hop = 9
    a(f"<path d='M269 {py[6]} H340 V{py[5] + hop} A{hop} {hop} 0 0 1 340 {py[5] - hop} V{py[3]}' "
      f"stroke='{BLACK}' stroke-width='4' fill='none'/>")
    a(f"<circle cx='340' cy='{py[3]}' r='5' fill='{BLACK}'/>")
    a(f"<text x='348' y='{py[6] + 5}' font-size='13' fill='{BLACK}'>pins 3 and 6 joined</text>")
    # Data, with the pull-up to 3V3
    a(f"<path d='M269 {py[5]} H{bx + 11}' stroke='{GREEN}' stroke-width='4' fill='none'/>")
    rx_x, top, bottom = 450, py[4], py[5]
    a(f"<circle cx='{rx_x}' cy='{bottom}' r='5' fill='{GREEN}'/>")
    a(f"<path d='M{rx_x} {bottom} V{bottom - 8}' stroke='{ORANGE}' stroke-width='4' fill='none'/>")
    a(f"<rect x='{rx_x - 9}' y='{top + 6}' width='18' height='{bottom - top - 14}' fill='#fff3e0' stroke='{ORANGE}' stroke-width='3'/>")
    a(f"<path d='M{rx_x} {top + 6} V{top} H{bx + 11}' stroke='{ORANGE}' stroke-width='4' fill='none'/>")
    a(f"<text x='{rx_x - 16}' y='{(top + bottom) // 2 + 5}' font-size='14' font-weight='bold' fill='{ORANGE}' text-anchor='end'>1 kΩ</text>")


def board(a, b, x0, y0):
    """The board seen from the front, USB-C up, pads in their real order."""
    rows = max(len(b["left"]), len(b["right"]))
    pitch, w = 30, 190
    h = rows * pitch + 50
    a(f"<text x='{x0 + w // 2}' y='{y0 - 14}' font-size='15' font-weight='bold' text-anchor='middle'>Front, USB-C up</text>")
    a(f"<rect x='{x0}' y='{y0}' width='{w}' height='{h}' rx='8' fill='{b['colour']}' stroke='{BLACK}' stroke-width='2'/>")
    a(f"<rect x='{x0 + w // 2 - 34}' y='{y0 - 8}' width='68' height='44' rx='6' fill='#cfd8dc' stroke='#607d8b' stroke-width='2'/>")
    a(f"<text x='{x0 + w // 2}' y='{y0 + 22}' font-size='11' text-anchor='middle' fill='#37474f'>USB-C</text>")
    for side, labels in (("left", b["left"]), ("right", b["right"])):
        for i, label in enumerate(labels):
            y = y0 + 52 + i * pitch
            px = x0 + 16 if side == "left" else x0 + w - 16
            col = b["used"].get(label)
            if col:
                a(f"<circle cx='{px}' cy='{y}' r='11' fill='{col}' stroke='#ffffff' stroke-width='3'/>")
            else:
                a(f"<circle cx='{px}' cy='{y}' r='8' fill='#d7b46a' stroke='#8d6e2f' stroke-width='1.5'/>")
            tx = px + 18 if side == "left" else px - 18
            anchor = "start" if side == "left" else "end"
            weight = "bold" if col else "normal"
            a(f"<text x='{tx}' y='{y + 5}' font-size='14' font-weight='{weight}' fill='#ffffff' text-anchor='{anchor}'>{label}</text>")
    return h


def diagram(b):
    w, h = 1060, 480
    o = []
    a = o.append
    a(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' {FONT}>")
    a(f"<rect width='{w}' height='{h}' fill='#ffffff'/>")
    a(f"<text x='30' y='38' font-size='22' font-weight='bold' fill='{BLACK}'>P1 Reader: {b['title']}</text>")
    schematic(a, b)
    board(a, b, 820, 90)
    notes = [
        "Before soldering, find pin 1 with a multimeter on the cable plugged into the meter: +5 V between pin 1 (+) and pin 6 (−).",
        "The pull-up goes to 3V3, never to 5V. Flash over USB first, with the P1 cable unplugged. Pad colours match the wires.",
    ]
    for i, t in enumerate(notes):
        a(f"<text x='30' y='{420 + i * 24}' font-size='14' fill='{BLACK}'>{t}</text>")
    a("</svg>")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    for key, b in BOARDS.items():
        (here / f"wiring-{key}.svg").write_text(diagram(b))
