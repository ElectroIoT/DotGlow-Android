"""Writes the five story cards (1920x1080, 6 s each) for the DotGlow V1 PCB video.

    python scripts/make_cards.py        writes title.html, mistake1.html, mistake2.html, lesson.html, end.html, index.html
    python scripts/render_all.py        renders every card into renders/

Edit the texts in CARDS below, then run both commands. The numbers in the drawings come from the board files:
V1 holes 22.54 mm apart, the display module 20.0 mm, header column about 1 mm sideways.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
DUR = 6

CSS = """
@font-face { font-family: "Noto Sans Devanagari"; font-style: normal; font-weight: 100 900;
             src: url(assets/fonts/noto-sans-devanagari-1.woff2) format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #07080c; }
#root { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #07080c; color: #fff;
        font-family: Inter, "Noto Sans Devanagari", ui-sans-serif, system-ui, sans-serif; }
#bgdots { position: absolute; inset: 0; background: radial-gradient(rgba(255,59,59,.15) 2px, transparent 2.4px) 0 0/34px 34px; }
#vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,.7) 100%); }
.chip { position: absolute; left: 160px; top: 76px; background: #ff3b3b; color: #fff; font-weight: 900; font-size: 34px;
        letter-spacing: .14em; padding: 10px 34px; border-radius: 999px; box-shadow: 0 8px 30px rgba(255,59,59,.55); }
.chip.green { background: #1fae63; box-shadow: 0 8px 30px rgba(31,174,99,.5); }
.dom { position: absolute; right: 120px; top: 90px; font-weight: 700; font-size: 28px; letter-spacing: .3em; color: rgba(255,255,255,.65); }
.ttl { position: absolute; left: 160px; font-weight: 900; letter-spacing: -.02em; line-height: 1.02; text-shadow: 0 8px 40px rgba(0,0,0,.7); }
.ttl .r { color: #ff4b4b; }
.sub { position: absolute; left: 160px; font-weight: 600; color: #cfd3dc; }
.hi { position: absolute; left: 160px; font-weight: 700; color: #ffe08a; }
svg text { font-family: Inter, "Noto Sans Devanagari", ui-sans-serif, system-ui, sans-serif; }
"""


def page(name, body, css, js, up=""):
    body = body.replace("assets/", up + "assets/")
    css_ = (CSS + css).replace("url(assets/", "url(" + up + "assets/")
    return f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>{css_}</style>
  </head>
  <body>
    <div id="root" data-composition-id="{name}" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">
      <div id="bgdots"></div>
      <div id="vig"></div>
{body}
      <div class="dom" id="dom">ELECTROIOT.IN</div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#bgdots", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 0);
      tl.fromTo("#dom", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 0.4);
{js}
      window.__timelines["{name}"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


# ------------------------------------------------------------------ 1 title
TITLE = page("title", """
      <div class="chip" id="chip">DOTGLOW V1</div>
      <div class="ttl" id="ttl" style="top:160px;font-size:124px">My First<br><span class="r">Custom PCB</span></div>
      <div class="sub" id="sub" style="top:420px;font-size:44px">ESP32-S3 · USB-C · speaker amplifier</div>
      <div class="hi" id="hi" style="top:492px;font-size:58px">मेरा पहला कस्टम PCB</div>
      <div id="shot" style="position:absolute;left:160px;top:640px;width:1600px;height:402px;border-radius:18px;overflow:hidden;
           box-shadow:0 0 90px rgba(255,59,59,.35), 0 30px 80px rgba(0,0,0,.7);">
        <img src="assets/pcb-top.png" style="width:1600px;height:402px;display:block" />
        <div id="shine" data-layout-allow-overflow style="position:absolute;top:0;left:0;width:260px;height:402px;
             background:linear-gradient(to right,rgba(255,255,255,0),rgba(255,255,255,.45),rgba(255,255,255,0));filter:blur(8px)"></div>
      </div>
""", "", """
      tl.fromTo("#chip", { y: 30, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);
      tl.fromTo("#ttl", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.5);
      tl.fromTo("#sub", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.fromTo("#hi", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 1.2);
      tl.fromTo("#shot", { y: 120, opacity: 0, scale: 0.94 }, { y: 0, opacity: 1, scale: 1, duration: 0.9, ease: "power3.out" }, 0.8);
      tl.fromTo("#shine", { x: -300 }, { x: 1900, duration: 1.3, ease: "power2.inOut" }, 2.2);
      tl.to("#shot", { scale: 1.03, duration: 3.4, ease: "none" }, 2.6);
""")

# ------------------------------------------------------------------ 2 mistake 1 (holes)
# mm drawing: board 128 x 31.1, origin shifted 8 mm right, 12 px per mm
BOARD_W, BOARD_H, OX = 128, 31.1, 8
CY = BOARD_H / 2
V1 = [CY - 11.27, CY + 11.27]
OK = [CY - 10.0, CY + 10.0]
HOLE_X = [3.0, 125.0]


def circles(ys, cls, fill, stroke):
    out = []
    for x in HOLE_X:
        for y in ys:
            out.append(f'<g class="{cls}" style="transform-box:fill-box;transform-origin:center">'
                       f'<circle cx="{OX + x}" cy="{y}" r="2.6" fill="{fill}" stroke="{stroke}" stroke-width="0.35"/>'
                       f'<circle cx="{OX + x}" cy="{y}" r="1.6" fill="#07080c"/></g>')
    return "\n".join(circles_ for circles_ in out)


def dim(x, y1, y2, colour, cls, label, label_y, lx, anchor="end"):
    return f"""<g class="{cls}">
          <line class="{cls}-ln" x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{colour}" stroke-width="0.5"/>
          <line x1="{x - 1.3}" y1="{y1}" x2="{x + 1.3}" y2="{y1}" stroke="{colour}" stroke-width="0.5"/>
          <line x1="{x - 1.3}" y1="{y2}" x2="{x + 1.3}" y2="{y2}" stroke="{colour}" stroke-width="0.5"/>
          <text class="{cls}-tx" x="{lx}" y="{label_y}" text-anchor="{anchor}" font-size="3.4" font-weight="900" fill="{colour}">{label}</text>
        </g>"""


MISTAKE1 = page("mistake1", f"""
      <div class="chip" id="chip">MISTAKE 1</div>
      <div class="ttl" id="ttl" style="top:150px;font-size:104px">Holes too <span class="r">far apart</span></div>
      <div class="hi" id="hi" style="top:292px;font-size:52px">गलती 1: माउंटिंग होल के बीच की दूरी ग़लत</div>
      <svg id="draw" viewBox="0 -6 160 46" width="1800" height="518" style="position:absolute;left:60px;top:410px">
        <rect id="board" x="{OX}" y="0" width="{BOARD_W}" height="{BOARD_H}" rx="1.2" fill="#0d3b24" stroke="#2fbf71" stroke-width="0.4"/>
        {circles(OK, "okh", "#2fbf71", "#9cf0c2")}
        {circles(V1, "badh", "#ff3b3b", "#ffb3b3")}
        {dim(OX + BOARD_W + 6, V1[0], V1[1], "#ff4b4b", "dbad", "V1 board: 22.5 mm", -1.6, OX + BOARD_W + 13)}
        {dim(OX + BOARD_W + 13, OK[0], OK[1], "#35d07f", "dok", "display module: 20 mm", BOARD_H + 5.2, OX + BOARD_W + 13)}
        <text id="note" x="{OX}" y="{BOARD_H + 6}" font-size="3" font-weight="600" fill="#cfd3dc">DotGlow V1 board, seen from the front. Four M3 holes.</text>
      </svg>
""", "#draw { overflow: visible; }", """
      tl.fromTo("#chip", { y: 30, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);
      tl.fromTo("#ttl", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.5);
      tl.fromTo("#hi", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.fromTo("#board", { opacity: 0 }, { opacity: 1, duration: 0.7 }, 0.6);
      tl.fromTo("#note", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 1.0);
      tl.fromTo(".okh", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.4)", stagger: 0.12 }, 1.4);
      tl.fromTo(".badh", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.4)", stagger: 0.12 }, 2.3);
      tl.to(".badh", { scale: 1.35, duration: 0.18, yoyo: true, repeat: 3, ease: "power1.inOut", stagger: 0.05 }, 3.0);
      tl.fromTo(".dbad", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 3.0);
      tl.fromTo(".dok", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 3.8);
      """)

# ------------------------------------------------------------------ 3 mistake 2 (header)
PADS = [i * 2.54 for i in range(5)]
S2 = 62  # px per mm in the zoom


def pads(x_mm, cls, fill, stroke, op):
    out = []
    for i, y in enumerate(PADS):
        out.append(f'<g class="{cls}" style="transform-box:fill-box;transform-origin:center">'
                   f'<circle cx="{x_mm}" cy="{y}" r="0.95" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="0.12"/>'
                   f'<circle cx="{x_mm}" cy="{y}" r="0.5" fill="#07080c"/></g>')
    return "\n".join(out)


MISTAKE2 = page("mistake2", f"""
      <div class="chip" id="chip">MISTAKE 2</div>
      <div class="ttl" id="ttl" style="top:160px;font-size:104px">Display header<br><span class="r">1 mm off</span></div>
      <div class="hi" id="hi" style="top:420px;font-size:52px">गलती 2: हेडर करीब 1 mm खिसका हुआ</div>
      <div class="sub" id="sub" style="top:520px;font-size:40px;width:760px;line-height:1.35">The 5 pins did not sit exactly on the pins of the display module.</div>
      <svg id="draw" viewBox="-3.5 -2.2 8.5 14.6" width="527" height="905" style="position:absolute;left:1020px;top:90px;overflow:visible">
        <g id="mod">{pads(0, "mp", "#2fbf71", "#9cf0c2", 0.55)}</g>
        <g id="v1">{pads(1.0, "vp", "#ff3b3b", "#ffb3b3", 0.5)}</g>
        <g id="dm">
          <line x1="0" y1="11.4" x2="1.0" y2="11.4" stroke="#ffe08a" stroke-width="0.14"/>
          <line x1="0" y1="11.0" x2="0" y2="11.8" stroke="#ffe08a" stroke-width="0.14"/>
          <line x1="1.0" y1="11.0" x2="1.0" y2="11.8" stroke="#ffe08a" stroke-width="0.14"/>
          <text x="0.5" y="12.45" text-anchor="middle" font-size="0.85" font-weight="900" fill="#ffe08a">≈ 1 mm</text>
        </g>
        <text id="l1" x="-0.7" y="-1.2" text-anchor="end" font-size="0.62" font-weight="800" fill="#35d07f">module</text>
        <text id="l2" x="1.7" y="-1.2" text-anchor="start" font-size="0.62" font-weight="800" fill="#ff4b4b">V1</text>
      </svg>
""", "", """
      tl.fromTo("#chip", { y: 30, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);
      tl.fromTo("#ttl", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.5);
      tl.fromTo("#hi", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.fromTo("#sub", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 1.2);
      tl.fromTo(".mp", { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.4)", stagger: 0.1 }, 1.1);
      tl.fromTo("#l1", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.6);
      tl.fromTo(".vp", { x: -0.45, scale: 0, opacity: 0 }, { x: 0, scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2)", stagger: 0.1 }, 2.4);
      tl.fromTo("#l2", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 2.9);
      tl.fromTo("#dm", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 3.5);
      tl.fromTo("#v1", { x: 0 }, { x: 0.12, duration: 0.14, yoyo: true, repeat: 3, ease: "sine.inOut" }, 4.3);
""")

# ------------------------------------------------------------------ 4 lesson
LESSON = page("lesson", """
      <div class="chip green" id="chip">THE LESSON</div>
      <div class="ttl" id="ttl" style="top:150px;font-size:112px">Print it <span class="r" style="color:#35d07f">1:1</span> on paper first</div>
      <div class="hi" id="hi" style="top:300px;font-size:54px">ऑर्डर से पहले कागज़ पर 1:1 प्रिंट करके देखिए</div>
      <div id="rows" style="position:absolute;left:160px;top:440px;width:1500px">
        <div class="row" style="display:flex;align-items:center;gap:36px;margin-bottom:46px">
          <div class="num">1</div><div class="tx">Measure the real parts with a caliper</div></div>
        <div class="row" style="display:flex;align-items:center;gap:36px;margin-bottom:46px">
          <div class="num">2</div><div class="tx">Print the board outline at full size</div></div>
        <div class="row" style="display:flex;align-items:center;gap:36px">
          <div class="num">3</div><div class="tx">Hold the real parts on the paper</div></div>
      </div>
""", """
.num { width: 96px; height: 96px; border-radius: 50%; background: #1fae63; color: #fff; font-weight: 900; font-size: 56px;
       display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 30px rgba(31,174,99,.5); flex: none; }
.tx { font-weight: 800; font-size: 62px; color: #fff; text-shadow: 0 6px 30px rgba(0,0,0,.7); }
""", """
      tl.fromTo("#chip", { y: 30, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);
      tl.fromTo("#ttl", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.5);
      tl.fromTo("#hi", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.fromTo(".row", { x: -80, opacity: 0 }, { x: 0, opacity: 1, duration: 0.55, ease: "power3.out", stagger: 0.7 }, 1.5);
      tl.fromTo(".num", { scale: 0.6 }, { scale: 1, duration: 0.5, ease: "back.out(2.4)", stagger: 0.7 }, 1.5);
""")

# ------------------------------------------------------------------ 5 end
END = page("end", """
      <div class="chip" id="chip">NEXT VIDEO</div>
      <div class="ttl" id="ttl" style="top:150px;font-size:112px">The <span class="r">fixed board</span><br>and the finished clock</div>
      <div class="hi" id="hi" style="top:420px;font-size:56px">अगले वीडियो में: ठीक किया हुआ बोर्ड और केस</div>
      <div class="sub" id="sub" style="top:540px;font-size:46px">Rev2 · case · app · the new order</div>
      <div id="links" style="position:absolute;left:160px;top:700px;font-weight:700;font-size:40px;color:#fff;line-height:1.7">
        <div>Subscribe, and the files are free on GitHub</div>
        <div style="color:#ffe08a">github.com/ElectroIoT/DotGlow-ESP32</div>
        <div style="color:#cfd3dc">mtpcode.com/apps/dotglow.html</div>
      </div>
""", "", """
      tl.fromTo("#chip", { y: 30, opacity: 0, scale: 0.85 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, 0.3);
      tl.fromTo("#ttl", { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.5);
      tl.fromTo("#hi", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 0.9);
      tl.fromTo("#sub", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power2.out" }, 1.2);
      tl.fromTo("#links", { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, ease: "power2.out" }, 1.8);
""")

CARDS = {"title": TITLE, "mistake1": MISTAKE1, "mistake2": MISTAKE2, "lesson": LESSON, "end": END}
UP = {"mistake1", "mistake2", "lesson", "end"}

if __name__ == "__main__":
    # index.html is the title card (the project's one root); the others are rendered with -c compositions/<name>.html
    (HERE / "compositions").mkdir(exist_ok=True)
    (HERE / "index.html").write_text(TITLE, encoding="utf-8")
    for name, html in CARDS.items():
        if name != "title":
            (HERE / "compositions" / f"{name}.html").write_text(html, encoding="utf-8")
    print("wrote index.html (title) and compositions/ mistake1, mistake2, lesson, end")
