// P1 Reader enclosure: a base and a press-fit lid for the soldered SuperMini board.
// The flat P1 cable leaves through a notch in the end wall and is pinched by the lid,
// so the solder joints carry no pull. The flat bottom takes a double-sided foam pad.
//
// Render one part:  openscad -D 'variant="c3"' -D 'part="base"' -o base.stl p1-reader-enclosure.scad
// variant: "c3" (ESP32-C3 SuperMini, header pins kept) or "h2" (ESP32-H2 SuperMini, bare board)
// part:    "base", "lid", or "both" (preview, side by side)

variant = "c3";
part = "both";

/* [Board, measured] */
// Board length, USB-C overhang included (mm)
board_l = 24;
// Board width, wires running past the pins included (mm)
board_w = 20;
// Height of the whole stack: pins, header, board, wires and sleeves (mm)
stack_h = variant == "h2" ? 8 : 14;

/* [P1 cable] */
cable_w = 8.5;     // flat cable width, with play
cable_t = 3.2;     // notch depth: a little under the cable thickness, so the lid pinches it

/* [USB-C opening, on the end wall opposite the cable] */
usb_hole = true;
usb_w = 12.5;      // wide enough for a cable plug overmould
usb_h = variant == "h2" ? 9 : 8;
// Centre height above the floor (mm). H2: the board lies on its resistor (about 3 mm),
// so the USB-C centre sits about 5.6 mm up; the taller opening absorbs the difference.
usb_z = variant == "h2" ? 6 : 7;

/* [Shell] */
// Play around the board, on every side but the floor. H2: 5 mm, room for the wires and the
// resistor sleeve without measuring the soldered board.
clear = variant == "h2" ? 5 : 0.5;
wall = 1.6;
floor_t = 1.2;
lid_t = 1.2;
lip_h = 2;         // lid lip that goes into the base
lip_play = 0.2;
corner_r = 1.5;
$fn = 40;

inner_l = board_l + 2 * clear;
inner_w = board_w + 2 * clear;
inner_h = stack_h + clear;
outer_l = inner_l + 2 * wall;
outer_w = inner_w + 2 * wall;
base_h = floor_t + inner_h;

module rounded_box(l, w, h, r) {
    hull()
        for (x = [r, l - r], y = [r, w - r])
            translate([x, y, 0]) cylinder(r = r, h = h);
}

// The cable notch, cut from the top of the end wall at x = outer_l.
module cable_notch(extra = 0) {
    translate([outer_l - wall - 1, (outer_w - cable_w) / 2 - extra, base_h - cable_t])
        cube([wall + 2, cable_w + 2 * extra, cable_t + 1]);
}

module base() {
    difference() {
        rounded_box(outer_l, outer_w, base_h, corner_r);
        translate([wall, wall, floor_t])
            rounded_box(inner_l, inner_w, inner_h + 1, max(corner_r - wall, 0.5));
        cable_notch();
        if (usb_hole)
            translate([-1, (outer_w - usb_w) / 2, floor_t + usb_z - usb_h / 2])
                cube([wall + 2, usb_w, usb_h]);
    }
}

module lid() {
    lip_l = inner_l - 2 * lip_play;
    lip_w = inner_w - 2 * lip_play;
    rounded_box(outer_l, outer_w, lid_t, corner_r);
    // Lip, open where the cable passes; its end face over the notch pinches the cable.
    difference() {
        translate([wall + lip_play, wall + lip_play, lid_t])
            difference() {
                rounded_box(lip_l, lip_w, lip_h, max(corner_r - wall, 0.5));
                translate([wall, wall, -1]) cube([lip_l - 2 * wall, lip_w - 2 * wall, lip_h + 2]);
            }
        translate([outer_l - wall - lip_play - wall - 1, (outer_w - cable_w) / 2, lid_t - 1])
            cube([2 * wall + 2, cable_w, lip_h + 2]);
    }
}

if (part == "base") base();
else if (part == "lid") lid();
else {
    base();
    translate([0, outer_w + 5, 0]) lid();
}
