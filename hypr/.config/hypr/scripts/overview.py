#!/usr/bin/env python3
"""Workspace overview (Super+o): a rofi grid of all 10 workspaces with snapshots.
Visible workspaces are captured fresh; others show their last snapshot (ws-snap.sh)."""
import json, os, subprocess, time
from PIL import Image, ImageDraw, ImageFont

CACHE = os.path.expanduser("~/.cache/overview")
os.makedirs(CACHE, exist_ok=True)
KANJI = "一二三四五六七八九十"
W, H = 480, 380                          # every card is the same size, whatever the monitor shape
# colours of the active `rice` theme (hypr/rice-colors.lua), Catppuccin Macchiato if missing
PAL = dict(base="24273a", mauve="c6a0f6", blue="8aadf4", overlay0="6e738d", text="cad3f5", surface0="363a4f")
try:
    import re
    PAL.update(re.findall(r'(\w+)\s*=\s*"([0-9a-fA-F]{6})"', open(os.path.expanduser("~/.config/hypr/rice-colors.lua")).read()))
except OSError:
    pass
rgb = lambda n: tuple(int(PAL[n][i:i + 2], 16) for i in (0, 2, 4))
BG, MAUVE, DIM, TEXT, BLUE, EDGE = (rgb(n) for n in ("base", "mauve", "overlay0", "text", "blue", "surface0"))
JP = "/usr/share/fonts/TTF/HanaMinA.ttf"
for p in ("/usr/share/fonts/TTF/HanaMinA.ttf", "/usr/share/fonts/hanazono/HanaMinA.ttf"):
    if os.path.exists(p): JP = p

def hypr(*a): return json.loads(subprocess.run(["hyprctl", *a, "-j"], capture_output=True, text=True).stdout)

subprocess.run([os.path.expanduser("~/.config/hypr/scripts/ws-snap.sh"), "now"])
clients, mons = hypr("clients"), hypr("monitors")
visible = {m["activeWorkspace"]["id"] for m in mons}
active = next(m["activeWorkspace"]["id"] for m in mons if m["focused"])
apps = {i: [] for i in range(1, 11)}
for c in clients:
    ws = c["workspace"].get("id")
    if ws in apps and c["class"] not in apps[ws]: apps[ws].append(c["class"])

def font(path, size):
    try: return ImageFont.truetype(path, size)
    except Exception: return ImageFont.load_default()

rows = []
for ws in range(1, 11):
    card = Image.new("RGB", (W, H), BG)
    snap = f"{CACHE}/{ws}.jpg"
    if apps[ws] and os.path.exists(snap):
        im = Image.open(snap).convert("RGB"); im.thumbnail((W - 16, H - 16))
        card.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
        age = time.time() - os.path.getmtime(snap)
    else:
        d = ImageDraw.Draw(card)
        d.text((W // 2, H // 2), KANJI[ws - 1], font=font(JP, 150), fill=DIM, anchor="mm")
        age = 0
    d = ImageDraw.Draw(card)
    border = MAUVE if ws == active else BLUE if ws in visible else EDGE
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=18, outline=border, width=6 if ws in visible else 3)
    out = f"{CACHE}/card-{ws}.png"; card.save(out)
    label = f"{KANJI[ws-1]}  {ws}"
    if apps[ws]: label += "  ·  " + ", ".join(apps[ws][:3]) + ("…" if len(apps[ws]) > 3 else "")
    else: label += "  ·  empty"
    if apps[ws] and ws not in visible and age > 120: label += f"  ({int(age // 60)}m ago)"
    rows.append(f"{label}\0icon\x1f{out}")

foc = next(m for m in mons if m["focused"])
portrait = foc["transform"] % 2 == 1
cols, lines, icon, width = (2, 5, 250, 760) if portrait else (5, 2, 440, 2600)
theme = f"""
window   {{ width: {width}px; }}
listview {{ columns: {cols}; lines: {lines}; flow: horizontal; spacing: 18px; }}
element  {{ orientation: vertical; padding: 12px; border-radius: 14px; }}
element-icon {{ size: {icon}px; }}
element-text {{ horizontal-align: 0.5; }}
"""
r = subprocess.run(["rofi", "-dmenu", "-i", "-show-icons", "-format", "i", "-selected-row", str(active - 1),
                    "-p", "\U000F0570  overview", "-theme-str", theme],
                   input="\n".join(rows), capture_output=True, text=True)
if r.returncode == 0 and r.stdout.strip():
    ws = int(r.stdout.strip()) + 1
    subprocess.run(["hyprctl", "dispatch", f"hl.dsp.focus({{ workspace = {ws} }})"], capture_output=True)
