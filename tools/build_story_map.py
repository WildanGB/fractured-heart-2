"""Regenerate the story-mode CSV layers from assets/maps/game map.tmx.
The original FloorBlocks / breakable grass / entities CSVs were lost, so:
  * FloorBlocks  = every cell with no land (water) plus tree trunks
  * entities     = player start from the tmx, NPCs near it, and enemies placed by biome
                   (seeded, so the result is repeatable) -- placeholders until re-authored
  * breakable grass = sparse random grass on green land
Run from the repo root: python3 tools/build_story_map.py"""
import os, random, csv
import xml.etree.ElementTree as ET

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
root = ET.parse(os.path.join(R, 'assets', 'maps', 'game map.tmx')).getroot()
W, H, T = int(root.get('width')), int(root.get('height')), int(root.get('tilewidth'))
layers = {l.get('name'): [int(x) & 0x0FFFFFFF for x in l.find('data').text.replace('\n', '').split(',')]
          for l in root.findall('layer')}
land = [layers['ground'][i] or layers['ground 2'][i] or layers['corner'][i] for i in range(W * H)]

blocked = [[-1] * W for _ in range(H)]
for i in range(W * H):
    if not land[i]:
        blocked[i // W][i % W] = 0
start = None
for g in root.findall('objectgroup'):
    for o in g.findall('object'):
        gid = int(o.get('gid')) & 0x0FFFFFFF
        c, r = int(float(o.get('x')) // T), int((float(o.get('y')) - 1) // T)
        if g.get('name') == 'entities':
            start = (c, r)
        elif gid in (37, 38, 40, 41, 42, 60, 61, 67, 68, 74, 97, 98, 101, 102, 103, 105):  # trunks/rocks
            if 0 <= r < H and 0 <= c < W:
                blocked[r][c] = 0
c0, r0 = start
for dr in range(-1, 2):
    for dc in range(-1, 2):
        blocked[r0 + dr][c0 + dc] = -1        # never wall in the player


def biome(g):  # tileset first-gids: green 1, pink 10, dark green 19, snowy 88
    return 'green' if g < 10 else 'pink' if g < 19 else 'dark' if g < 28 else 'snow' if 88 <= g < 97 else 'green'


rng = random.Random(42)
cells = [(i % W, i // W) for i in range(W * H) if land[i] and blocked[i // W][i % W] == -1]
ent = [[-1] * W for _ in range(H)]
grass = [[-1] * W for _ in range(H)]
ent[r0][c0] = 0
for k, (c, r) in enumerate([(c0 + 3, r0), (c0 - 3, r0), (c0, r0 + 3)]):
    if blocked[r][c] == -1:
        ent[r][c] = 80 + k
pool = {'green': [1, 1, 4], 'pink': [2, 2, 4], 'dark': [6, 5], 'snow': [3, 3, 5]}
rng.shuffle(cells)
placed = []
for c, r in cells:
    if len(placed) >= 70:
        break
    if abs(c - c0) + abs(r - r0) < 14 or any(abs(c - pc) + abs(r - pr) < 12 for pc, pr in placed):
        continue
    ent[r][c] = rng.choice(pool[biome(land[r * W + c])])
    placed.append((c, r))
for c, r in cells:
    if biome(land[r * W + c]) == 'green' and ent[r][c] == -1 and rng.random() < 0.03:
        grass[r][c] = 0

out = os.path.join(R, 'assets', 'csv files')
os.makedirs(out, exist_ok=True)
for name, grid in (('FloorBlocks', blocked), ('breakable grass', grass), ('entities', ent)):
    with open(os.path.join(out, f'game map_{name}.csv'), 'w', newline='') as f:
        csv.writer(f).writerows(grid)
print('player start', start, '| enemies', len(placed), '| blocked cells', sum(row.count(0) for row in blocked))
