// Bracket CR Touch για LuckyBot (Wiiboox) σε Ender-3 V2 Neo
// Δύο κομμάτια:
//   A = σφιγκτήρας στο σταθερό κάτω δαχτυλίδι του LuckyBot (Ø43, ύψος 15)
//   B = ορθοστάτης με κάθετες εγκοπές (ρύθμιση ύψους) + ράφι για τον CR Touch
// Συντεταγμένες: άξονας ακροφυσίου στο x=0,y=0. z=0 στην άκρη της βελόνας.
// +Y = πίσω (ο CR Touch μπαίνει πίσω από τη σύριγγα), +X = δεξιά.
// Υλικό: PETG ή ABS, 4 περιμετρικά, 40% γέμισμα.

/* [Μετρήσεις LuckyBot] */
ring_d        = 43;    // διάμετρος κάτω δαχτυλιδιού (μετρημένο)
ring_h        = 15;    // ύψος κάτω δαχτυλιδιού (μετρημένο)
needle_len    = 15;    // πόσο βγαίνει η βελόνα κάτω από το δαχτυλίδι (μετρημένο)

/* [CR Touch] — ΝΑ ΜΕΤΡΗΘΟΥΝ */
probe_hole_spacing = 18;  // απόσταση τρυπών φλάντζας (στάνταρ CR Touch/BLTouch)
probe_len     = 39.5;  // από την πάνω επιφάνεια της φλάντζας ως την άκρη του pin (μαζεμένο). Μετρημένο 39–40 mm (2026-12-03)
probe_body_w  = 14;    // πλάτος σώματος (X) με περιθώριο
probe_body_d  = 14;    // βάθος σώματος (Y) με περιθώριο
flange_w      = 27;    // πλάτος φλάντζας (X, κατά μήκος των τρυπών), μετρημένο 2026-12-10
flange_d      = 23;    // μήκος φλάντζας (Y), μετρημένο 2026-12-10
flange_clr    = 1;     // ανοχή γύρω από τη φλάντζα
pin_above_nozzle = 2;  // πόσο πάνω από τη βελόνα θα είναι το pin μαζεμένο
conn_w        = 12.5;  // πλάτος (X) άνοιγματος για το βύσμα (παράθυρο ~11 mm από φωτογραφία 2026-12-10)
conn_front    = 5.5;   // πόσο απλώνεται το άνοιγμα μπροστά από το κέντρο (-Y). Προς τα πίσω είναι ανοιχτό.

/* [Σφιγκτήρας] */
fit_clear     = 0.3;   // ανοχή στη διάμετρο
wall          = 4;
clamp_gap     = 2;     // σχισμή σφιξίματος (αριστερά)
ear_w         = 10;
m3            = 3.4;   // τρύπα M3
m3_nut_af     = 5.7;   // M3 παξιμάδι (κλειδί) + ανοχή
m3_nut_h      = 2.6;

/* [Ορθοστάτης / ρύθμιση] */
plate_w       = 30;    // πλάτος πίσω μπλοκ του A (ΤΥΠΩΜΕΝΟ, μην αλλάξει)
shelf_w       = flange_w + flange_clr + 2*3 + 1;  // πλάτος B: οι νευρώσεις (3 mm) μένουν έξω από τη φλάντζα
block_depth   = 9;     // πάχος πίσω μπλοκ του A πίσω από το δαχτυλίδι
b_thick       = 5;     // πάχος ορθοστάτη B
adjust        = 5;     // ± mm ρύθμιση ύψους με τις εγκοπές
shelf_t       = 4;
bolt_dx       = 9;     // θέση βιδών ορθοστάτη ±X

part = "both";  // "A", "B", "both" (για STL), "assembly" (προεπισκόπηση)

$fn = 96;

// ---- παράγωγα ----
ring_z0   = needle_len;                       // κάτω άκρη δαχτυλιδιού
clamp_z0  = ring_z0 + 0.5;
clamp_h   = ring_h - 1;
bore_r    = (ring_d + fit_clear) / 2;
outer_r   = bore_r + wall;
block_y0  = bore_r - 2;                       // το μπλοκ "μπαίνει" στο δαχτυλίδι
block_y1  = outer_r + block_depth - wall;     // πίσω επιφάνεια του A
bolt_z    = clamp_z0 + clamp_h / 2;
shelf_z   = pin_above_nozzle + probe_len;     // κάτω επιφάνεια ραφιού = πάνω φλάντζα
probe_y   = block_y1 + b_thick + (flange_d + flange_clr) / 2;  // η φλάντζα ξεκινά πίσω από τον ορθοστάτη
shelf_y1  = probe_y + flange_d / 2 + 3;

echo(str("Probe offset X = 0, Y = +", probe_y, " mm (πίσω από τη βελόνα)"));
echo(str("Κάτω επιφάνεια ραφιού στο z = ", shelf_z, " mm πάνω από τη βελόνα"));

// ---------------- A: σφιγκτήρας ----------------
module part_A() {
    difference() {
        union() {
            translate([0, 0, clamp_z0]) cylinder(r = outer_r, h = clamp_h);
            // πίσω μπλοκ
            translate([-plate_w/2, block_y0, clamp_z0])
                cube([plate_w, block_y1 - block_y0, clamp_h]);
            // αυτιά σφιξίματος (αριστερά)
            translate([-outer_r - ear_w + 2, -6, clamp_z0])
                cube([ear_w, 12, clamp_h]);
        }
        // οπή δαχτυλιδιού
        translate([0, 0, clamp_z0 - 1]) cylinder(r = bore_r, h = clamp_h + 2);
        // σχισμή
        translate([-outer_r - ear_w - 1, -clamp_gap/2, clamp_z0 - 1])
            cube([ear_w + wall + 2, clamp_gap, clamp_h + 2]);
        // βίδα σφιξίματος (κατά Y μέσα από τα αυτιά)
        translate([-outer_r - ear_w/2 + 2, -10, bolt_z]) rotate([-90, 0, 0])
            cylinder(d = m3, h = 20);
        // παξιμάδι σφιξίματος
        translate([-outer_r - ear_w/2 + 2, -6 - 0.01, bolt_z]) rotate([-90, 0, 0])
            cylinder(d = m3_nut_af / cos(30), h = m3_nut_h, $fn = 6);
        // βίδες ορθοστάτη (κατά Y) + εγκοπές παξιμαδιών από πάνω
        for (sx = [-1, 1]) {
            translate([sx * bolt_dx, block_y0 - 1, bolt_z]) rotate([-90, 0, 0])
                cylinder(d = m3, h = 50);
            translate([sx * bolt_dx - m3_nut_af/2, block_y1 - 4 - m3_nut_h, bolt_z - m3_nut_af/2])
                cube([m3_nut_af, m3_nut_h, clamp_h]);
        }
    }
}

// ---------------- B: ορθοστάτης + ράφι ----------------
module slot(len) {
    hull() for (dz = [-len/2, len/2])
        translate([0, 0, dz]) rotate([-90, 0, 0]) cylinder(d = m3, h = b_thick + 2);
}

module part_B() {
    z0 = bolt_z - adjust - 6;
    difference() {
        union() {
            // ορθοστάτης
            translate([-shelf_w/2, block_y1, z0])
                cube([shelf_w, b_thick, shelf_z + shelf_t - z0]);
            // ράφι
            translate([-shelf_w/2, block_y1, shelf_z])
                cube([shelf_w, shelf_y1 - block_y1, shelf_t]);
            // νευρώσεις ακαμψίας (έξω από τη φλάντζα του CR Touch)
            for (sx = [-1, 1])
                translate([sx * (shelf_w/2 - 1.5) - 1.5, block_y1, shelf_z - 10])
                    hull() {
                        cube([3, b_thick, 10]);
                        translate([0, 0, 10]) cube([3, shelf_y1 - block_y1 - 2, 0.01]);
                    }
        }
        // κάθετες εγκοπές ρύθμισης
        for (sx = [-1, 1])
            translate([sx * bolt_dx, block_y1 - 1, bolt_z]) slot(2 * adjust);
        // τρύπες CR Touch
        for (sx = [-1, 1])
            translate([sx * probe_hole_spacing / 2, probe_y, shelf_z - 1])
                cylinder(d = m3, h = shelf_t + 2);
        // βύσμα/καλώδιο CR Touch: σχισμή U ανοιχτή προς τα πίσω (+Y)
        translate([-conn_w/2, probe_y - conn_front, shelf_z - 1])
            cube([conn_w, shelf_y1 - probe_y + conn_front + 1, shelf_t + 2]);
    }
}

// ---------------- αναφορά (μόνο στην προεπισκόπηση) ----------------
module reference() {
    color("dimgray", 0.6) {
        translate([0, 0, ring_z0]) cylinder(d = ring_d, h = ring_h);
        translate([0, 0, ring_z0 + ring_h]) cylinder(d = ring_d, h = 60);
        cylinder(d1 = 0.8, d2 = 2, h = needle_len);
    }
    color("deepskyblue", 0.8)
        translate([-flange_w/2, probe_y - flange_d/2, shelf_z - 3]) cube([flange_w, flange_d, 3]);
    color("royalblue", 0.7)
        translate([-probe_body_w/2 + 1, probe_y - probe_body_d/2 + 1, pin_above_nozzle])
            cube([probe_body_w - 2, probe_body_d - 2, probe_len]);
    color("red") translate([-60, -40, -0.5]) cube([120, 110, 0.5]);  // επιφάνεια bed
}

if (part == "A") part_A();
else if (part == "B") part_B();
else if (part == "A_print") translate([0, 0, -clamp_z0]) part_A();
else if (part == "B_print") rotate([90, 0, 0]) translate([0, -block_y1, 0]) part_B(); // ορθοστάτης ξαπλωτός στο bed
else if (part == "both") { part_A(); translate([0, 25, 0]) part_B(); }
else { color("orange") part_A(); color("gold") part_B(); reference(); }
