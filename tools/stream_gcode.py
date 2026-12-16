"""Stream a G-code file to the printer over USB (Marlin, ok-based, no checksums).
Usage: python stream_gcode.py file.gcode [COMx]
Clean stop: create a file named STOP next to this script (or Ctrl+C). The
streamer finishes the current line, relieves the plunger, lifts Z 30 and
presents the bed.  Ctrl+C does the same."""
import sys, time, os, serial
from serial.tools import list_ports

path = sys.argv[1]
port = sys.argv[2] if len(sys.argv) > 2 else next(
    (p.device for p in list_ports.comports() if p.vid == 0x1A86), None)
if not port: sys.exit("NO CH340 PORT FOUND")
s = serial.Serial()
s.port, s.baudrate, s.timeout, s.dtr = port, 115200, 0.2, False
s.open(); time.sleep(2); s.reset_input_buffer()

def send(cmd, timeout=600):
    s.write((cmd + "\n").encode())
    end = time.time() + timeout
    while time.time() < end:
        line = s.readline().decode(errors="ignore").strip()
        if not line or line.startswith("busy"): continue
        if line.lower().startswith(("error", "!!")) or "kill" in line.lower():
            raise RuntimeError(f"{cmd} -> {line}")
        if line.startswith("ok"): return
        print("  <", line)
    raise RuntimeError(f"timeout on {cmd}")

send("M115", 10); print("connected on", port)
lines = [l.split(";")[0].strip() for l in open(path)]
lines = [l for l in lines if l]
STOP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "STOP")
if os.path.exists(STOP): os.remove(STOP)
def clean_stop(why):
    print("STOPPING:", why, flush=True)
    for c in ["M83", "G1 E0.5 F120", "G91", "G1 Z30 F600", "G90",
              "G0 X0 Y211 F3000", "M400", "M114"]:
        send(c)
    print("STOPPED, needle lifted 30 mm", flush=True)
t0 = time.time()
try:
    for i, l in enumerate(lines, 1):
        if os.path.exists(STOP):
            os.remove(STOP); clean_stop("STOP file"); break
        send(l)
        if i % 100 == 0 or not l.startswith("G1 X"):
            print(f"[{i}/{len(lines)}] {l}  ({time.time()-t0:.0f}s)", flush=True)
    else:
        send("M400"); print("DONE", f"{time.time()-t0:.0f}s")
except KeyboardInterrupt:
    clean_stop("Ctrl+C")
finally:
    s.close()
