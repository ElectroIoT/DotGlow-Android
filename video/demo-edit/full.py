"""Full narrated DotGlow video. Edit SEG (narration, clips) and run:  python full.py
Voice: Kokoro (local), model files in ../tts-models. Parts are cached; delete renders/full to rebuild everything."""
import hashlib, os, subprocess, sys, wave
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro

RAW = r"D:\My Project\ElectroIoT\DotGlow-ESP32\Videos"
FLASH = r"C:\Users\manor\Videos\2026-12-12 14-02-51.mkv"
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "renders", "full"); OUT = os.path.join(RAW, "final")
os.makedirs(TMP, exist_ok=True)
def R(n): return os.path.join(RAW, n)
INTRO, OUTRO = os.path.join(HERE, "renders", "intro.mp4"), os.path.join(HERE, "renders", "outro.mp4")
DEMO, BOARD, ASM, PARTS = R("demo.mp4"), R("VID20261209230848.mp4"), R("VID20261209231148.mp4"), R("IMG20261209105853.jpg")
SPON = R("EDASpark-Program-sponsor.mp4")
PH1, PH2, PH3, PH4 = [R("az_recorder_%s.mp4" % n) for n in ("20261209_231136", "20261209_231826", "20261210_204557", "20261210_210942")]
CHLOG = os.path.join(HERE, "assets", "changelog.png")

# kind: full = footage fills the screen; phone = phone recording with title and points; web = browser recording;
# sponsor = the promo as it is.  fix = exact length in seconds (else it follows the narration).  snd = keep clip sound.
def S(kind, src, s, e, title="", sub="", say="", fix=None, snd=False, pts=()):
    return dict(kind=kind, src=src, s=s, e=e, title=title, sub=sub, say=say, fix=fix, snd=snd, pts=pts)

SEG = [
 S("full", INTRO, 0, 5, say="This is Dot Glow. An L E D matrix clock that I built myself.", fix=5),
 S("full", DEMO, 209, 216, say="This video is sponsored by the Easy E D A Spark program.", fix=7, snd=True),
 S("sponsor", SPON, 0, 34.69, snd=True),
 S("full", DEMO, 3, 34, "Meet DotGlow", "what this clock does",
   "So what is Dot Glow? It is a smart clock with a bright red L E D matrix display. It takes the exact time from the internet over Wi Fi, "
   "and you control it from an Android app over Bluetooth. No account and no cloud. It has alarms, a timer, a stopwatch, "
   "scrolling messages, animations and night mode. I will show you all of them in this video."),
 S("full", BOARD, 18, 45, "My own PCB", "designed in EasyEDA",
   "I designed my own circuit board for it in Easy E D A. It has an E S P 32 S 3 module with Wi Fi and Bluetooth, a U S B C port, "
   "a speaker amplifier, and sockets for a stopwatch button and a light sensor. It sits behind the display, so there is no mess of wires."),
 S("full", PARTS, 0, 5, "The parts", "board, display, speaker, button, case",
   "These are all the parts. The circuit board, a four in one M A X 7219 L E D display, a small speaker, a push button, some cables, "
   "screws, and a three D printed case with a clear front."),
 S("full", ASM, 94, 196, "Assembly", "board and speaker into the case",
   "Now the assembly. First the display and the board go together. Then the speaker and the button plug into their own sockets, "
   "so you do not have to solder any wires there. Everything goes inside the case, and the front panel holds the display in place.", fix=30),
 S("full", ASM, 228, 356, "Closing the case", "",
   "Then I close the back cover and fix it with screws. The case design is still experimental, so check the sizes against your own parts before you print it.", fix=14),
 S("web", FLASH, 1, 51, "Flash the firmware", "electroiot.github.io/DotGlow-ESP32",
   "Next we put the firmware on the board, and you do not need to install any software. Connect the board to your computer with a U S B data cable. "
   "Open the Dot Glow web flasher in Chrome or Edge. Click install Dot Glow, select the serial port of the board, and click connect. "
   "For a new board you can also erase the device. Then click install. The page erases the chip, writes the firmware, and finishes by itself. "
   "It detects E S P 32 or E S P 32 S 3 automatically, so you cannot pick the wrong file."),
 S("phone", PH1, 33, 70, "Or flash from your phone", "Install firmware",
   "No computer? The app can do the same. Connect the board to your phone with a U S B cable, open install firmware, and tap install.",
   pts=("No computer needed", "USB cable to the phone", "Finds the board for you")),
 S("full", ASM, 202, 226, "First light", "",
   "Power it from a five volt phone charger, one amp or more. A computer U S B port is too weak for the display. The clock wakes up with a welcome message."),
 S("phone", PH2, 19, 31, "Find your clock", "Bluetooth",
   "Now open the Dot Glow app. It finds your clock nearby over Bluetooth. Tap it to connect.",
   pts=("No account", "No cloud", "Just Bluetooth")),
 S("phone", PH3, 137, 152, "Secure pairing", "6-digit PIN",
   "The clock shows a six digit PIN on its own display. Type it into the phone, and only your phone can control the clock. "
   "Then give it your Wi Fi name and password once, and it sets the time by itself.",
   pts=("PIN shown on the clock", "Encrypted link", "Wi-Fi set up from the app")),
 S("full", DEMO, 3, 18, "Live preview", "brightness follows the slider",
   "The home page shows a live preview, a copy of what is on the display right now. Move the brightness slider, and the clock follows."),
 S("phone", PH3, 344, 372, "Clock and time", "your format",
   "In clock and time you choose twelve or twenty four hour format, your time zone, the blinking colon, a seconds bar, the leading zero and the date.",
   pts=("12 or 24 hour", "Time zone and daylight saving", "Colon, seconds bar, date")),
 S("phone", PH3, 423, 452, "Brightness and night", "",
   "Night mode makes the display dim, or turns it off, at the hours you choose. With a small light sensor, the brightness adjusts by itself.",
   pts=("Night mode", "Display off option", "Auto brightness (sensor)")),
 S("phone", PH3, 476, 502, "Animations", "",
   "There are six styles for changing the digits, like roll, flip, slide and drop. And five effects: sparkle, wipe, rain, boxes and Pac Man. "
   "They can play every hour and at power on.",
   pts=("6 digit-change styles", "5 effects", "Hourly and at power-on")),
 S("full", DEMO, 22, 34, "Your own message", "type it, it scrolls",
   "Type any message in the app, and it scrolls across the clock. You can also add special days, like a birthday, with their own animation."),
 S("full", DEMO, 38, 57, "Timer", "countdown with a sound",
   "The timer counts down from one second up to ninety nine hours. The bottom line shows how much time is left, and then it rings.", snd=True),
 S("full", DEMO, 64, 78, "Stopwatch", "start, pause, reset",
   "The stopwatch works from the app or from the button on top of the clock. Tap to start or pause, and hold to reset.", snd=True),
 S("full", DEMO, 82, 96, "Sounds", "10 to choose from",
   "There are ten alarm sounds, and you can listen to each one from the app.", snd=True),
 S("full", DEMO, 148, 166, "Alarms", "six alarms, chosen days",
   "You can set up to six alarms, each with its own days and its own sound.", snd=True),
 S("full", DEMO, 198, 216, "Alarm time!", "snooze or stop",
   "When the alarm rings, snooze it or stop it, from the app or with the button on the clock.", fix=16, snd=True),
 S("phone", PH4, 2, 55, "Updating the clock", "over Wi-Fi",
   "Now the update process. When a new firmware is released on GitHub, the clock finds it. Open updates in the app. You see the installed version "
   "and the latest version. Tap check now, then install update. The clock downloads the new firmware, restarts, and the app connects again by itself. "
   "With automatic updates switched on, it does this at night or after power on, and you do not have to do anything. Your settings stay as they were.",
   pts=("Check now", "Install update", "Restarts by itself", "Automatic option")),
 S("phone", CHLOG, 0, 0, "See what changed", "change log in the app",
   "The newest app also shows what is new before you install, with the full change log. No Wi Fi? The phone can send the update over Bluetooth. "
   "And if an update ever goes wrong, a safe mode keeps the clock able to update again.",
   pts=("What's new", "Update over Bluetooth", "Safe mode")),
 S("full", DEMO, 100, 116, "And more", "",
   "A few more things. You can rotate the display by one hundred and eighty degrees, chain up to sixteen display modules, "
   "and open a settings page in any web browser on your Wi Fi."),
 S("full", OUTRO, 0, 8, say="The firmware, the board files and the case are on GitHub, and the app is on Google Play. "
   "Thanks to Easy E D A Spark for supporting this project. If you liked it, please subscribe. See you in the next one."),
]

SR = 48000
def ff(a): subprocess.run(["ffmpeg", "-v", "error", "-y"] + a, check=True)
def font(n, s): return ImageFont.truetype("C:/Windows/Fonts/" + n, s)
M = os.path.join(HERE, "..", "tts-models")
tts = Kokoro(os.path.join(M, "kokoro-v1.0.onnx"), os.path.join(M, "voices-v1.0.bin"))

def voice(text):
    if not text: return None, 0.0
    p = os.path.join(TMP, "v_" + hashlib.md5(text.encode()).hexdigest()[:10] + ".wav")
    if not os.path.exists(p):
        a, sr = tts.create(text, voice="am_michael", speed=0.97, lang="en-us"); sf.write(p, a, sr)
    return p, sf.info(p).duration

def label(i, title, sub):
    f1, f2 = font("segoeuib.ttf", 56), font("segoeui.ttf", 34)
    w, h = int(max(f1.getlength(title), f2.getlength(sub))) + 90, 148 if sub else 106
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=(10, 11, 16, 220)); d.rounded_rectangle((0, 0, 14, h - 1), 7, fill=(255, 59, 59))
    d.text((46, 12), title, font=f1, fill="white")
    if sub: d.text((46, 90), sub, font=f2, fill=(255, 224, 138))
    p = os.path.join(TMP, "l%02d.png" % i); im.save(p); return p

def backdrop():
    im = Image.new("RGB", (1920, 1080), (7, 8, 12)); d = ImageDraw.Draw(im)
    for y in range(17, 1080, 34):
        for x in range(17, 1920, 34): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(48, 16, 20))
    d.rounded_rectangle((1286, 26, 1810, 1054), 36, fill=(22, 24, 32), outline=(255, 59, 59), width=3)
    p = os.path.join(TMP, "bg.png"); im.save(p); return p

def panel(i, g):
    im = Image.new("RGBA", (1180, 900)); d = ImageDraw.Draw(im)
    size = 92
    while font("segoeuib.ttf", size).getlength(g["title"]) > 1140: size -= 4
    d.text((0, 0), g["title"], font=font("segoeuib.ttf", size), fill="white")
    d.text((0, 130), g["sub"], font=font("segoeui.ttf", 46), fill=(255, 224, 138))
    d.rounded_rectangle((0, 208, 150, 218), 5, fill=(255, 59, 59))
    for k, t in enumerate(g["pts"]):
        y = 280 + k * 110
        d.ellipse((6, y + 18, 34, y + 46), fill=(255, 59, 59)); d.text((70, y), t, font=font("segoeui.ttf", 52), fill=(232, 234, 240))
    p = os.path.join(TMP, "pan%02d.png" % i); im.save(p); return p

def badge():
    f = font("segoeuib.ttf", 30); t = "SPONSORED  ·  EasyEDA Spark program"; w = int(f.getlength(t)) + 50
    im = Image.new("RGBA", (w, 62)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 61), 31, fill=(0, 0, 0, 205)); d.text((25, 10), t, font=f, fill="white")
    p = os.path.join(TMP, "badge.png"); im.save(p); return p

bg, parts, subs, spans, t = backdrop(), [], [], [], 0.0
for i, g in enumerate(SEG):
    src, s, e, kind = g["src"], g["s"], g["e"], g["kind"]
    vp, vlen = voice(g["say"])
    dur = g["fix"] or (e - s if kind == "sponsor" else max(vlen + 1.0, 6.0))
    dur = round(max(dur, vlen + 0.7) * 30) / 30
    still = src.lower().endswith((".jpg", ".png"))
    speed = 1.0 if still or src in (INTRO, OUTRO) else max(1.0, (e - s) / dur)
    if g["snd"] and speed > 1.6: speed = 1.6
    out = os.path.join(TMP, "p%02d_%s.mov" % (i, hashlib.md5((repr(g) + str(dur)).encode()).hexdigest()[:8]))
    parts.append(out); spans.append((t, t + dur, kind, bool(vp), g["snd"]))
    if g["say"]:
        words = g["say"].replace("L E D", "LED").replace("Easy E D A", "EasyEDA").replace("Dot Glow", "DotGlow").replace("E S P 32 S 3", "ESP32-S3").replace("E S P 32", "ESP32").replace("U S B C", "USB-C").replace("U S B", "USB").replace("Wi Fi", "Wi-Fi").replace("M A X 7219", "MAX7219").replace("three D", "3D").split()
        lines = [" ".join(words[k:k + 11]) for k in range(0, len(words), 11)]
        n, at = len(words), t + 0.35
        for ln in lines:
            d = vlen * len(ln.split()) / n; subs.append((at, at + d, ln)); at += d
    t += dur
    print(i, g["title"] or os.path.basename(src), round(dur, 1), "s  speed", round(speed, 1), flush=True)
    if os.path.exists(out): continue
    if os.path.basename(src).startswith("az_recorder"):   # screen recordings save frames only on change: cut a constant-rate copy first
        cut = os.path.join(TMP, "cfr_%s_%d_%d.mp4" % (os.path.basename(src)[12:-4], s, e))
        if not os.path.exists(cut): ff(["-i", src, "-vf", "fps=30,trim=start=%d:end=%d,setpts=PTS-STARTPTS" % (s, e), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", cut])
        src, s, e = cut, 0, e - s
    inp = (["-loop", "1"] if still else ["-ss", str(s), "-t", str(e - s)]) + (["-t", str(dur)] if still else []) + ["-i", src]
    pre = "" if still else "setpts=(PTS-STARTPTS)/%.4f," % speed
    hold = "tpad=stop_mode=clone:stop_duration=%.2f," % dur
    n = 1
    if kind == "phone":
        crop = "crop=iw:ih*0.9:0:ih*0.045,"
        inp += ["-loop", "1", "-t", str(dur), "-i", bg, "-loop", "1", "-t", str(dur), "-i", panel(i, g)]
        v = ("[0:v]" + pre + "fps=30," + hold + crop + "scale=-2:996:flags=lanczos[ph];[1:v][ph]overlay=x=1548-w/2:y=42[b];"
             "[2:v]format=rgba,fade=t=in:st=0.2:d=0.5:alpha=1[pn];[b][pn]overlay=x='110-60*max(0,1-t/0.6)':y=190[v0]")
        n = 3
    elif kind == "web":
        v = "[0:v]" + pre + "fps=30," + hold + "crop=1696:954:70:78,scale=1920:1080:flags=lanczos,unsharp=5:5:0.5[v0]"
    elif kind == "sponsor":
        v = "[0:v]" + pre + "fps=30," + hold + "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:-1:-1[b];"
        inp += ["-i", badge()]; v += "[b][1:v]overlay=W-w-40:36[v0]"; n = 2
    elif still:
        v = ("[0:v]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
             "zoompan=z='1.0+0.0005*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30[v0]")
    else:
        look = "" if src in (INTRO, OUTRO) else ",eq=contrast=1.07:saturation=1.15,unsharp=5:5:0.4"
        v = "[0:v]" + pre + "fps=30," + hold + "scale=1920:1080:flags=lanczos" + look + "[v0]"
    v += ";[v0]fade=t=in:d=0.3,fade=t=out:st=%.3f:d=0.3[v1]" % (dur - 0.3)
    if g["title"] and kind in ("full", "web"):
        inp += ["-loop", "1", "-t", str(dur), "-i", label(i, g["title"], g["sub"])]
        y = "40" if kind == "web" else "H-h-60"
        x = "W-w-40" if kind == "web" else "min(60,-w+(w+60)*max(t-0.3,0)/0.45)"
        v += ";[%d:v]format=rgba,fade=t=out:st=%.2f:d=0.4:alpha=1[l];[v1][l]overlay=x='%s':y=%s:enable='lt(t,%.2f)'[v]" % (n, min(dur - 0.6, 6), x, y, min(dur, 6.5))
        n += 1
    else:
        v += ";[v1]null[v]"
    mixes = []
    if g["snd"]:
        tempo = "atempo=%.4f," % speed if speed > 1 else ""
        clean = "" if kind == "sponsor" else "highpass=f=130,lowpass=f=11000,afftdn=nr=20:nf=-32:tn=1,"
        vol = 1.0 if kind == "sponsor" or not vp else 0.8
        v += ";[0:a]%s%saresample=48000,aformat=channel_layouts=stereo,volume=%s,apad,atrim=0:%.3f[c]" % (tempo, clean, vol, dur)
        mixes.append("[c]")
    if vp:
        inp += ["-i", vp]
        v += ";[%d:a]aresample=48000,aformat=channel_layouts=stereo,adelay=350|350,volume=1.7,apad,atrim=0:%.3f[vo]" % (n, dur); n += 1
    if g["snd"] and vp:   # the clip's sound drops while the voice speaks
        v += ";[vo]asplit[vo1][vo2];[c][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=500[cd];[cd][vo2]amix=inputs=2:normalize=0[am]"
    elif vp: v += ";[vo]anull[am]"
    elif g["snd"]: v += ";[c]anull[am]"
    else: v += ";anullsrc=r=48000:cl=stereo,atrim=0:%.3f[am]" % dur
    v += ";[am]alimiter=limit=0.95,afade=t=in:d=0.15,afade=t=out:st=%.3f:d=0.2[a]" % (dur - 0.2)
    ff(inp + ["-filter_complex", v, "-map", "[v]", "-map", "[a]", "-t", "%.3f" % dur, "-r", "30", "-c:v", "libx264", "-preset", "medium",
              "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out])

# quiet original music under everything except the sponsor promo
total, beat = t, 0.6
mus = np.zeros(int(total * SR) + SR)
def add(at, f, d, g, att):
    n = int(d * SR); x = np.arange(n) / SR
    env = np.minimum(1, x / att) * np.minimum(1, (d - x) / (d * 0.5))
    i = int(at * SR); m = min(n, len(mus) - i)
    if m > 0: mus[i:i + m] += (g * env * (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x)))[:m]
chords = [(110.0, [220, 261.6, 329.6]), (87.3, [174.6, 220, 261.6]), (130.8, [261.6, 329.6, 392]), (98.0, [196, 246.9, 293.7])]
at, k = 0.0, 0
while at < total:
    bass, ch = chords[k % 4]
    add(at, bass, beat * 4, 0.3, 0.05)
    for f in ch: add(at, f, beat * 4, 0.09, 0.6)
    for j in range(8): add(at + j * beat / 2, ch[j % 3] * 2, beat * 0.45, 0.08, 0.01)
    at += beat * 4; k += 1
mus = mus[:int(total * SR)]
gain = np.zeros(len(mus))
for a0, a1, kind, vo, snd in spans:
    gain[int(a0 * SR):int(a1 * SR)] = 0 if kind == "sponsor" else 0.05 if snd else 0.13 if vo else 0.4
ramp = int(0.5 * SR)
c = np.cumsum(np.pad(gain, (ramp // 2 + 1, ramp // 2), mode="edge")); gain = (c[ramp:] - c[:-ramp])[:len(mus)] / ramp
mus *= gain / max(1e-9, np.abs(mus).max()) * 0.6
mus[-3 * SR:] *= np.linspace(1, 0, 3 * SR)
mw = os.path.join(TMP, "music.wav"); sf.write(mw, mus, SR)

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join("file '%s'\n" % p.replace("\\", "/") for p in parts))
def stamp(x): return "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x * 1000) % 1000)
open(os.path.join(OUT, "DotGlow-full.en.srt"), "w", encoding="utf-8").write(
    "".join("%d\n%s --> %s\n%s\n\n" % (k + 1, stamp(a), stamp(b), ln) for k, (a, b, ln) in enumerate(subs)))
master = os.path.join(OUT, "DotGlow-full-YouTube.mp4")
ff(["-f", "concat", "-safe", "0", "-i", lst, "-i", mw, "-filter_complex",
    "[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", master])
starts = [(a0, SEG[i]["title"]) for i, (a0, *_) in enumerate(spans) if SEG[i]["title"]]
open(os.path.join(OUT, "chapters.txt"), "w", encoding="utf-8").write("0:00 Intro\n" + "".join("%d:%02d %s\n" % (a // 60, a % 60, n) for a, n in starts))
print("total %d:%02d" % (total // 60, total % 60), flush=True)
