# Chocolate Printer: Ender-3 V2 Neo + LuckyBot

Μετατροπή ενός **Creality Ender-3 V2 Neo** σε εκτυπωτή σοκολάτας με το **LuckyBot Food Extruder** (Wiiboox, σύριγγα Ø21 mm, βελόνα 0,84 mm).

![Συναρμολόγηση bracket](preview_assembly.png)

Αναλυτικά: [BRIEF.md](BRIEF.md) για τους στόχους και τους κανόνες, [PLAN.md](PLAN.md) για την κατάσταση, τις μετρήσεις και το ιστορικό.

## Εξοπλισμός
| | |
|---|---|
| Εκτυπωτής | Ender-3 V2 Neo, μητρική V4.2.2, stock firmware Creality V1.1.6, 220×220×250 |
| Extruder | LuckyBot Food Extruder: **12V με δικό του τροφοδοτικό** (ποτέ στα 24V του εκτυπωτή), μοτέρ στη θύρα E |
| Leveling | CR Touch (ALT04) σε τυπωμένο bracket πίσω από τη σύριγγα |

## Κατάσταση
| Βήμα | |
|---|---|
| Bracket CR Touch | ✅ τυπώθηκε και μονταρίστηκε |
| Offsets / mesh | ✅ `M851 X0 Y50 Z-3.20`, `M206 X10.5 Y-9`, mesh 4×4 (`G29 L20 R195 F50 B200`) |
| Τροφοδοσία 12V | ✅ ξεχωριστό τροφοδοτικό |
| Firmware λεπτομέρειες | ⏳ cold extrusion (`M302 P1`), αποσύνδεση θερμαντήρα hotend |
| Προφίλ Cura | ⛔ δεν ξεκίνησε |
| Δοκιμές 2D → 3D → χριστουγεννιάτικα | ⏳ δίσκοι 40 mm |

## Αρχεία
| Αρχείο | Περιγραφή |
|---|---|
| `crtouch_bracket.scad` | παραμετρικό bracket CR Touch (OpenSCAD): μήκος probe, ύψος, απόσταση από τη σύριγγα |
| `crtouch_bracket_A.stl`, `_B.stl` | τα δύο κομμάτια για εκτύπωση (PETG/ABS). Το `_B_v1_old.stl` είναι η πρώτη έκδοση. |
| `preview_*.png` | προεπισκοπήσεις συναρμολόγησης |
| `disc_40mm*.gcode` | δοκιμαστικοί δίσκοι σοκολάτας 40 mm |
| `test_cube_20mm.stl`, `test_square_30x30x4.stl`, `CE3V2NEO_test_cube_20mm.gcode` | δοκιμαστικά |
| `firmware_backup_2026-12-10.txt` | αντίγραφο ρυθμίσεων (M503) πριν από τις αλλαγές |
| `tools/make_disc.py` | παράγει G-code για σπειροειδή δίσκο |
| `tools/stream_gcode.py` | στέλνει G-code στον εκτυπωτή μέσω USB, με ασφαλή διακοπή |
| `tools/printer_cmd.ps1` | στέλνει μεμονωμένες εντολές Marlin μέσω USB (PowerShell) |

## Χρήση

### Δίσκος σοκολάτας
```bash
python tools/make_disc.py [διάμετρος_mm] [out.gcode] [z_extra_mm] [flow] [prime_mm] [ταχύτητα_mm_s] [flow_end]
# π.χ.
python tools/make_disc.py 40 disc_40mm.gcode 0 1.0 0.3
```
- Το E γράφεται **αρνητικό** (το έμβολο κατεβαίνει) και σχετικό (`M83`). Το αρχείο στέλνεται όπως είναι (Pronterface, SD ή `stream_gcode.py`).
- Το κέντρο του bed είναι X110 Y105 (ωφέλιμο Y 0–211). Πρώτη στρώση 0,5 mm, πλάτος γραμμής 0,84 mm.
- Το `z_extra` σηκώνει τη βελόνα αν ξύνει. Τα `flow`/`flow_end` κάνουν ράμπα ροής προς το κέντρο.

### Αποστολή στον εκτυπωτή (USB)
```bash
pip install pyserial
python tools/stream_gcode.py disc_40mm.gcode          # βρίσκει μόνο του τη θύρα CH340
python tools/stream_gcode.py disc_40mm.gcode COM5
```
Για **ασφαλή διακοπή** φτιάξε ένα αρχείο με όνομα `STOP` δίπλα στο script (ή πάτα `Ctrl+C`). Τελειώνει η τρέχουσα γραμμή, το έμβολο αποφορτίζεται, το Z ανεβαίνει 30 mm και το bed βγαίνει μπροστά.

### Μεμονωμένες εντολές
```powershell
.\tools\printer_cmd.ps1 -Cmds 'M503'
.\tools\printer_cmd.ps1 -Cmds 'G28','G29' -Port COM5
```
Σταματά στο πρώτο `Error`/`Kill`/`Halt`.

## Ασφάλεια
- Το LuckyBot θέλει **12V**. Μην το συνδέσεις στα 24V του εκτυπωτή.
- Αλλαγές firmware και ηλεκτρολογικές συνδέσεις μόνο αφού ελεγχθούν. Πριν από κάθε αλλαγή κράτα αντίγραφο με `M503`.
- Ο θερμαντήρας του παλιού hotend πρέπει να αποσυνδεθεί ή να απενεργοποιηθεί.

## Εργαλεία τρίτων
Το Printrun (Pronterface) δεν περιλαμβάνεται στο repo. Κατέβασέ το από https://github.com/kliment/Printrun/releases και βάλ' το στο `tools/Printrun/`.
