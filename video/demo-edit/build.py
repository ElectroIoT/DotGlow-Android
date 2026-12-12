"""Builds the DotGlow demo video from the raw clips. Change the CLIPS list and run:  python build.py
Cards: compositions/intro.html, outro.html (render with: npx hyperframes render -c compositions/intro.html -o renders/intro.mp4)."""
import os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAW = r"D:\My Project\ElectroIoT\DotGlow-ESP32\Videos"
OUT = os.path.join(RAW, "final")
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "renders", "parts")
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
B, A, P = "VID20261209230848.mp4", "VID20261209231148.mp4", "IMG20261209105853.jpg"
D = "demo.mp4"

# (file, start s, end s, speed, title, subtitle, keep the clip's own sound)
CLIPS = [
    ("intro", 0, 5, 1, "", "", False),
    (D, 208, 216, 1, "", "", True),                                   # hook: the alarm ringing
    (B, 19, 41, 2, "My own PCB", "ESP32-S3, USB-C, speaker amplifier", False),
    (P, 0, 5, 1, "The parts", "board, LED matrix, speaker, button, 3D-printed case", False),
    (A, 16, 88, 6, "Install the firmware", "from the phone, over USB  (6x)", False),
    (A, 96, 196, 8, "Assembly", "board and speaker into the case  (8x)", False),
    (A, 202, 226, 2, "First light", "", False),
    (A, 228, 356, 10, "Closing the case", "(10x)", False),
    (D, 3, 17, 1, "Live preview", "brightness follows the slider", True),
    (D, 22, 34, 1, "Your own message", "type it, it scrolls on the clock", True),
    (D, 38, 56, 1.5, "Timer", "countdown with a sound", True),
    (D, 64, 77, 1, "Stopwatch", "start, pause, reset", True),
    (D, 83, 93, 1, "Sounds", "pick your favourite", True),
    (D, 148, 164, 1.5, "Alarms", "set the time, days and sound", True),
    (D, 198, 216, 1, "Alarm time!", "snooze or stop from the clock or the app", True),
    ("outro", 0, 8, 1, "", "", False),
]

def font(n, s): return ImageFont.truetype("C:/Windows/Fonts/" + n, s)

def label(i, title, sub):
    f1, f2 = font("segoeuib.ttf", 58), font("segoeui.ttf", 34)
    w = int(max(f1.getlength(title), f2.getlength(sub))) + 90
    h = 150 if sub else 108
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=(10, 11, 16, 220))
    d.rounded_rectangle((0, 0, 14, h - 1), 7, fill=(255, 59, 59, 255))
    d.text((46, 12), title, font=f1, fill="white")
    if sub: d.text((46, 92), sub, font=f2, fill=(255, 224, 138))
    p = os.path.join(TMP, "l%02d.png" % i); im.save(p); return p

def run(a): subprocess.run(["ffmpeg", "-v", "error", "-y"] + a, check=True)

parts, spans, t = [], [], 0.0
for i, (src, s, e, sp, title, sub, keep) in enumerate(CLIPS):
    dur = (e - s) / sp
    card = src in ("intro", "outro")
    path = os.path.join(HERE, "renders", src + ".mp4") if card else os.path.join(RAW, src)
    out = os.path.join(TMP, "p%02d.mov" % i)
    inp, v = [], ""
    if src.endswith(".jpg"):
        inp = ["-loop", "1", "-t", str(dur), "-i", path]
        v = ("[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
             "zoompan=z='1.0+0.0009*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30")
    else:
        inp = ["-ss", str(s), "-t", str(e - s), "-i", path]
        v = "[0:v]setpts=(PTS-STARTPTS)/%s,fps=30,scale=1920:1080" % sp
        if not card: v += ",eq=contrast=1.07:saturation=1.15,unsharp=5:5:0.4"
    v += ",fade=t=in:d=0.25,fade=t=out:st=%.3f:d=0.25[v0]" % (dur - 0.25)
    n = 1
    if title:
        inp += ["-loop", "1", "-t", str(dur), "-i", label(i, title, sub)]
        v += (";[%d:v]format=rgba,fade=t=out:st=%.2f:d=0.4:alpha=1[l];"
              "[v0][l]overlay=x='min(60,-w+(w+60)*max(t-0.3,0)/0.45)':y=H-h-60[v]") % (n, min(dur - 0.6, 5.0))
        n += 1
    else:
        v += ";[v0]null[v]"
    if keep:
        tempo = ("atempo=%s," % sp) if sp != 1 else ""
        a = ("[0:a]" + tempo + "highpass=f=130,lowpass=f=11000,afftdn=nr=20:nf=-32:tn=1,"
             "aresample=48000,apad,atrim=0:%.3f,afade=t=in:d=0.2,afade=t=out:st=%.3f:d=0.25[a]") % (dur, dur - 0.25)
    else:
        inp += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
        a = "[%d:a]anull[a]" % n
    if not (os.path.exists(out) and "--reuse" in __import__("sys").argv): run(inp + ["-filter_complex", v + ";" + a, "-map", "[v]", "-map", "[a]", "-t", "%.3f" % dur, "-r", "30",
               "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
               "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out])
    parts.append(out); spans.append((t, t + dur, keep)); t += dur
    print(i, title or src, round(dur, 1))

# original background music (generated here, so nothing is copyrighted): soft pad + arpeggio, lower under clip sound
SR, total = 48000, t
beat = 60 / 100
mus = np.zeros(int(total * SR) + SR)
chords = [(110.0, [220, 261.6, 329.6]), (87.3, [174.6, 220, 261.6]), (130.8, [261.6, 329.6, 392]), (98.0, [196, 246.9, 293.7])]
def add(at, f, d, g, att):
    n = int(d * SR); x = np.arange(n) / SR
    e = np.minimum(1, x / att) * np.minimum(1, (d - x) / (d * 0.5))
    i = int(at * SR); m = min(n, len(mus) - i)
    if m > 0: mus[i:i + m] += (g * e * (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x)))[:m]
at, k = 0.0, 0
while at < total:
    bass, ch = chords[k % 4]
    add(at, bass, beat * 4, 0.30, 0.05)
    for f in ch: add(at, f, beat * 4, 0.09, 0.6)
    for j in range(8): add(at + j * beat / 2, ch[j % 3] * 2, beat * 0.45, 0.10, 0.01)
    at += beat * 4; k += 1
mus = mus[:int(total * SR)]
gain = np.full(len(mus), 0.55)
for a0, a1, keep in spans:
    if keep: gain[int(a0 * SR):int(a1 * SR)] = 0.09
ramp = int(0.4 * SR)
c = np.cumsum(np.pad(gain, (ramp // 2 + 1, ramp // 2), mode="edge")); gain = (c[ramp:] - c[:-ramp])[:len(mus)] / ramp   # smooth the ducking
mus *= gain / max(1e-9, np.abs(mus).max()) * 0.6
mus[:SR] *= np.linspace(0, 1, SR); mus[-3 * SR:] *= np.linspace(1, 0, 3 * SR)
mw = os.path.join(TMP, "music.wav")
with wave.open(mw, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mus * 32767).astype("<i2").tobytes())

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join("file '%s'\n" % p.replace("\\", "/") for p in parts))
master = os.path.join(OUT, "DotGlow-demo-YouTube.mp4")
mix = "[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]"
run(["-f", "concat", "-safe", "0", "-i", lst, "-i", mw, "-filter_complex", mix, "-map", "0:v", "-map", "[a]",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", master])
# a copy under 50 MB (H.264, landscape) for the EasyEDA Spark / OSHWLab upload
kbps = int(46 * 8 * 1000 / total) - 128
run(["-i", master, "-c:v", "libx264", "-preset", "medium", "-b:v", "%dk" % kbps, "-maxrate", "%dk" % int(kbps * 1.3),
     "-bufsize", "%dk" % (kbps * 2), "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
     os.path.join(OUT, "DotGlow-demo-Spark-under50MB.mp4")])
print("total", round(total, 1), "s")
