#!/usr/bin/env python3
"""Render SHIP IT! promo video frames (pre end-card) + synth audio."""
import math, os, random, struct, wave
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

BG = (7, 8, 18); PANEL = (18, 21, 48); GRID = (27, 32, 71)
GREEN = (124, 252, 154); YELLOW = (255, 209, 102); PINK = (255, 107, 157)
WHITE = (255, 255, 255); MUTED = (170, 176, 210); RED = (255, 90, 90)

def font(size, mono=False):
    name = "DejaVuSansMono-Bold.ttf" if mono else "DejaVuSans-Bold.ttf"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)

def center(d, text, y, f, fill=WHITE, spacing=8):
    d.multiline_text((W // 2, y), text, font=f, fill=fill,
                     anchor="ma", align="center", spacing=spacing)

def wrap(text, f, maxw, d):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return "\n".join(lines)

def base():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=GRID)
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=GRID)
    return img, d

def agent(d, x, y, r=64, blink=False):
    d.line([(x, y - r), (x, y - r - 34)], fill=GREEN, width=9)
    d.ellipse([x - 14, y - r - 58, x + 14, y - r - 30], fill=YELLOW)
    d.ellipse([x - r, y - r, x + r, y + r], fill=GREEN)
    if blink:
        d.line([(x - 34, y - 12), (x - 12, y - 12)], fill=BG, width=8)
        d.line([(x + 12, y - 12), (x + 34, y - 12)], fill=BG, width=8)
    else:
        d.ellipse([x - 34, y - 24, x - 12, y - 2], fill=BG)
        d.ellipse([x + 12, y - 24, x + 34, y - 2], fill=BG)
    d.arc([x - 28, y - 8, x + 28, y + 36], 15, 165, fill=BG, width=8)

def bug(d, x, y, s=1.0):
    r = int(46 * s)
    for dx, dy in [(-r, -18), (-r, 14), (r, -18), (r, 14)]:
        d.line([(x, y), (x + dx, y + dy)], fill=RED, width=8)
    d.ellipse([x - r, y - int(r * .8), x + r, y + int(r * .8)], fill=RED)
    d.line([(x, y - int(r * .8)), (x, y + int(r * .8))], fill=BG, width=6)
    d.ellipse([x - 22, y - 26, x - 6, y - 10], fill=WHITE)
    d.ellipse([x + 6, y - 26, x + 22, y - 10], fill=WHITE)
    d.ellipse([x - 17, y - 21, x - 9, y - 13], fill=BG)
    d.ellipse([x + 9, y - 21, x + 17, y - 13], fill=BG)

def coffee(d, x, y):
    d.rounded_rectangle([x - 38, y - 42, x + 38, y + 46], 12, fill=WHITE)
    d.rectangle([x - 38, y - 42, x + 38, y - 18], fill=YELLOW)
    d.arc([x + 22, y - 22, x + 66, y + 30], -80, 80, fill=WHITE, width=10)
    d.text((x, y + 12), "+", font=font(44), fill=BG, anchor="mm")

def prompt_icon(d, x, y):
    d.rounded_rectangle([x - 52, y - 38, x + 52, y + 30], 18, fill=PINK)
    d.polygon([(x - 18, y + 28), (x + 8, y + 28), (x - 14, y + 56)], fill=PINK)
    for i, dx in enumerate([-26, 0, 26]):
        d.ellipse([x + dx - 8, y - 12, x + dx + 8, y + 4], fill=WHITE)

PROMPT = ("build me a tiny browser game where an AI agent "
          "dodges bugs, grabs coffee, and ships code")

def scene_prompt(t):
    img, d = base()
    center(d, "ONE PROMPT.", 210, font(118), GREEN)
    center(d, "zero templates. watch this.", 360, font(46), MUTED)
    d.rounded_rectangle([70, 560, W - 70, 1180], 36, fill=PANEL,
                        outline=(58, 64, 120), width=4)
    d.text((120, 620), "YOU  >_", font=font(42, True), fill=YELLOW)
    chars = int(min(1.0, max(0.0, (t - 0.35) / 1.9)) * len(PROMPT))
    shown = PROMPT[:chars] + ("|" if int(t * 2) % 2 == 0 else "")
    d.multiline_text((120, 720), wrap(shown, font(56), W - 240, d),
                     font=font(56), fill=WHITE, spacing=14)
    if t > 2.45:
        agent(d, W // 2, 1420, 78, blink=int(t * 2) % 4 == 0)
        center(d, "agent: on it.", 1560, font(54), GREEN)
    return img

CODE = [
    ("canvas + game loop", "requestAnimationFrame(frame)"),
    ("agent physics", "player.x += velocity"),
    ("bug spawner", "spawn('bug')  // uh oh"),
    ("coffee = +15 pts", "score += 15 + combo*2"),
    ("prompt = +25 pts", "score += 25 + combo*2"),
    ("lives, timer, combo", "lives=3  timer=45"),
    ("touch + keyboard", "pointermove / arrows"),
    ("ship it screen", "SHIPPED! final score"),
]

def scene_working(t):
    img, d = base()
    center(d, "THE AGENT IS", 150, font(84))
    center(d, "COOKING...", 250, font(84), YELLOW)
    d.rounded_rectangle([60, 430, W - 60, 1560], 32, fill=(10, 12, 30),
                        outline=(58, 64, 120), width=4)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([105 + i * 52, 475, 137 + i * 52, 507], fill=c)
    d.text((W // 2, 492), "game.html", font=font(38, True),
           fill=MUTED, anchor="mm")
    done = int(min(len(CODE), max(0, (t - 3.2) / 0.58)))
    for i, (label, code) in enumerate(CODE):
        y = 580 + i * 118
        if i < done:
            d.text((110, y), "✓", font=font(52), fill=GREEN, anchor="lm")
            d.text((175, y - 22), label, font=font(44), fill=WHITE, anchor="lm")
            d.text((175, y + 30), code, font=font(34, True), fill=MUTED, anchor="lm")
        elif i == done:
            d.text((110, y), ">", font=font(52, True), fill=YELLOW, anchor="lm")
            d.text((175, y), label + " ...", font=font(44), fill=YELLOW, anchor="lm")
    pct = min(1.0, done / len(CODE))
    d.rounded_rectangle([90, 1620, W - 90, 1680], 30, fill=PANEL)
    if pct > 0:
        d.rounded_rectangle([90, 1620, 90 + (W - 180) * pct, 1680], 30, fill=GREEN)
    center(d, f"{int(pct * 100)}%  built", 1720, font(48), GREEN)
    return img

# deterministic gameplay simulation
ITEMS = []
for i in range(34):
    kind = ["bug", "coffee", "prompt", "bug", "coffee"][i % 5]
    ITEMS.append((8.7 + i * 0.42, kind, 110 + (i * 173) % 860,
                  300 + (i % 4) * 55))

def player_x(t):
    return W / 2 + math.sin((t - 8.5) * 1.55) * 330

def scene_game(t, cta=False):
    img, d = base()
    gt = t - 8.5
    score = 0; combo = 0; lives = 3; pops = []
    px = player_x(t); py = 1560
    for (st, kind, x, speed) in ITEMS:
        if t < st: continue
        y = 260 + (t - st) * speed
        # scripted outcome: agent catches goodies near its path, dodges bugs
        caught = kind != "bug" and abs(x - player_x(st + (py - 260) / speed)) < 260
        if y >= py - 70 and caught:
            gain = 15 if kind == "coffee" else 25
            score += gain; combo += 1
            if t - (st + (py - 330) / speed) < 0.7:
                pops.append((x, py - 190, f"+{gain}"))
            continue
        if y > H - 120: continue
        if kind == "bug": bug(d, x, y)
        elif kind == "coffee": coffee(d, x, y)
        else: prompt_icon(d, x, y)
    # trail
    for k in range(1, 7):
        tx = player_x(t - k * 0.05)
        d.ellipse([tx - 10, py + 70 + k * 22, tx + 10, py + 90 + k * 22],
                  fill=(40, 90, 60))
    agent(d, px, py, 72, blink=int(t * 2) % 5 == 0)
    for (x, y, s) in pops:
        d.text((x, y), s, font=font(58), fill=YELLOW, anchor="mm",
               stroke_width=3, stroke_fill=BG)
    d.rounded_rectangle([50, 60, W - 50, 215], 28, fill=PANEL)
    d.text((90, 138), f"SCORE {score}", font=font(58), fill=WHITE, anchor="lm")
    d.text((W - 90, 138), "♥♥♥", font=font(54), fill=PINK, anchor="rm")
    if not cta:
        center(d, "SHIP IT!", 300, font(96), GREEN)
        if gt > 2.2:
            center(d, "it actually plays?!", 1685, font(62), YELLOW)
        if gt > 5.5:
            center(d, "dodge bugs. grab coffee. deploy.", 1775, font(46), WHITE)
    else:
        d.rounded_rectangle([55, 300, W - 55, 900], 36,
                            fill=(7, 8, 18), outline=GREEN, width=5)
        center(d, "YOUR TURN.", 360, font(92), GREEN)
        center(d, wrap("Reply with YOUR one prompt — "
                       "best one gets built next.", font(58), W - 190, d),
               500, font(58))
        center(d, "come build on make.fun", 760, font(52), YELLOW)
    return img

def frame_at(t):
    if t < 3.0: return scene_prompt(t)
    if t < 8.5: return scene_working(t)
    if t < 19.0: return scene_game(t)
    return scene_game(t, cta=True)

DUR = 23.0
n = int(DUR * FPS)
for i in range(n):
    frame_at(i / FPS).save(f"{OUT}/f{i:05d}.png")
print("frames", n)

# --- synth audio: upbeat arpeggio + pops ---
SR = 44100
samples = [0.0] * int(DUR * SR)
notes = [523.25, 659.25, 783.99, 1046.5, 783.99, 659.25]
for beat in range(int(DUR * 2)):
    f = notes[beat % len(notes)]
    start = int(beat * 0.5 * SR)
    for j in range(int(0.42 * SR)):
        if start + j < len(samples):
            env = math.exp(-j / (0.16 * SR))
            samples[start + j] += 0.16 * env * math.sin(2 * math.pi * f * j / SR)
for pop_t in [3.0, 8.5, 10.2, 12.4, 14.6, 16.8, 19.0]:
    start = int(pop_t * SR)
    for j in range(int(0.18 * SR)):
        if start + j < len(samples):
            f = 700 + j / SR * 2400
            samples[start + j] += 0.22 * math.exp(-j / (0.05 * SR)) * \
                math.sin(2 * math.pi * f * j / SR)
wav_path = os.path.join(os.path.dirname(OUT), "audio.wav")
with wave.open(wav_path, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes(b"".join(
        struct.pack("<h", int(max(-1, min(1, s)) * 32767)) for s in samples))
print("audio", wav_path)
