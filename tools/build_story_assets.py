"""Assemble the folder layout story mode expects (../assets/...) from the recovered
files, and generate stand-ins for art that was lost. Run from the repo root:
    python3 tools/build_story_assets.py
Safe to re-run: it only creates things that are missing."""
import os, shutil, random, re
from PIL import Image, ImageEnhance, ImageDraw

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(R, *p)
IMG = J('assets', 'images')
VA = J(IMG, 'video assets')

def cp(src, dst):
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)

# --- recovered files, copied to the paths story mode uses ---
for sub in ('particles', 'weapons', 'test'):
    cp(J('graphics', sub), J(VA, 'graphics', sub))
cp(J('audio', 'attack'), J(VA, 'audio', 'attack'))
cp(J('audio', 'attack'), J(R, 'audio', 'attack'))
for n in (1, 2, 3):
    cp(J(IMG, 'npcs_src', f'npc {n}.png'), J(IMG, 'npcs', f'npc{n}.png'))
katana = J(IMG, 'katana_src')
for w in ('katana', 'spear', 'axe', 'sai'):       # only katana art survived: it stands in for the rest
    cp(katana, J(IMG, 'main character', 'weapons', w))
cp(katana, J(VA, 'graphics', 'weapons', 'axe'))
cp(J(IMG, 'main character', 'idle', 'down.png'), J(IMG, 'main character', 'player.png'))

# --- stand-in enemy art, recoloured from the old monster sprites ---
def tint(img, color, strength=0.45):
    img = img.convert('RGBA'); layer = Image.new('RGBA', img.size, color + (255,))
    out = Image.blend(img, layer, strength); out.putalpha(img.getchannel('A')); return out

def make_enemy(name, src_monster, color, size=128):
    for anim in ('idle', 'move', 'attack'):
        srcdir = J('graphics', 'monsters', src_monster, anim)
        files = sorted(os.listdir(srcdir), key=lambda f: int(re.sub(r'\D', '', f) or 0))
        out = J(IMG, 'enemies', name, anim); os.makedirs(out, exist_ok=True)
        for i, f in enumerate(files):
            if os.path.exists(J(out, f'{i}.png')): continue
            im = Image.open(J(srcdir, f)).convert('RGBA').resize((size, size), Image.NEAREST)
            tint(im, color).save(J(out, f'{i}.png'))
    death = J(IMG, 'enemies', name, 'death'); os.makedirs(death, exist_ok=True)
    smoke = J('graphics', 'particles', 'smoke_orange')
    for i, f in enumerate(sorted(os.listdir(smoke))):
        cp(J(smoke, f), J(death, f'{i}.png'))

make_enemy('tree', 'bamboo', (40, 140, 60))
make_enemy('cherry tree', 'bamboo', (240, 150, 190))
make_enemy('snowy tree', 'bamboo', (220, 235, 255))
make_enemy('spirit', 'spirit', (150, 120, 255))
make_enemy('ninja', 'raccoon', (50, 50, 70), 128)
make_enemy('oni', 'squid', (200, 40, 40), 160)
os.makedirs(os.path.join(os.path.dirname(oni_atk), '1.png'), exist_ok=True) if False else None

# --- UI stand-ins ---
db = J(IMG, 'npcs', 'dialogbox.png')
if not os.path.exists(db):
    im = Image.new('RGBA', (1060, 280), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 1059, 279), 30, fill=(245, 232, 200, 245), outline=(60, 40, 30, 255), width=6)
    im.save(db)
menu = J(IMG, 'map assets', 'menu.png')
if not os.path.exists(menu):
    t = Image.open(J(IMG, 'green ground angle.png')).convert('RGB').crop((128, 128, 256, 256))
    bg = Image.new('RGB', (1280, 720))
    for x in range(0, 1280, 128):
        for y in range(0, 720, 128): bg.paste(t, (x, y))
    ImageEnhance.Brightness(bg).enhance(0.45).save(menu)
print('assets ready')
