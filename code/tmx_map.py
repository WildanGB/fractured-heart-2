"""Minimal Tiled (.tmx) renderer for story mode.

The story map is 150x150 tiles of 128px (19200px square), far too big to keep as one
image, so this draws only the tiles/objects that are on screen each frame.
Supports CSV tile layers and tile objects, including flip flags."""
import os
import xml.etree.ElementTree as ET
import pygame

FLIP_H, FLIP_V, FLIP_D = 0x80000000, 0x40000000, 0x20000000


class TmxMap:
    def __init__(self, path):
        root = ET.parse(path).getroot()
        base = os.path.dirname(path)
        self.cols, self.rows = int(root.get('width')), int(root.get('height'))
        self.tw, self.th = int(root.get('tilewidth')), int(root.get('tileheight'))
        self.width, self.height = self.cols * self.tw, self.rows * self.th

        # gid -> (tileset surface, source rect)
        self.tiles = {}
        for ts in root.findall('tileset'):
            first, ncols = int(ts.get('firstgid')), int(ts.get('columns'))
            tw, th = int(ts.get('tilewidth')), int(ts.get('tileheight'))
            sheet = pygame.image.load(os.path.join(base, ts.find('image').get('source'))).convert_alpha()
            for i in range(int(ts.get('tilecount'))):
                self.tiles[first + i] = (sheet, pygame.Rect((i % ncols) * tw, (i // ncols) * th, tw, th))
        self._cache = {}

        # drawing order follows the file: tile layers and object groups interleaved
        self.items = []  # ('layer', [gid...]) or ('objects', [(gid, rect)...])
        for el in root:
            if el.tag == 'layer':
                data = el.find('data').text.replace('\n', '').split(',')
                self.items.append(('layer', [int(g) for g in data if g.strip() != '']))
            elif el.tag == 'objectgroup':
                objs = []
                for o in el.findall('object'):
                    if o.get('gid') is None:
                        continue
                    w, h = float(o.get('width')), float(o.get('height'))
                    x, y = float(o.get('x')), float(o.get('y')) - h  # tile objects anchor bottom-left
                    objs.append((int(o.get('gid')), pygame.Rect(round(x), round(y), round(w), round(h))))
                self.items.append(('objects', objs))

    def surface_for(self, raw_gid):
        if raw_gid in self._cache:
            return self._cache[raw_gid]
        gid = raw_gid & 0x0FFFFFFF
        if gid not in self.tiles:
            self._cache[raw_gid] = None
            return None
        sheet, rect = self.tiles[gid]
        surf = sheet.subsurface(rect)
        if raw_gid & FLIP_D:
            surf = pygame.transform.flip(pygame.transform.rotate(surf, 90), True, False)
        if raw_gid & (FLIP_H | FLIP_V):
            surf = pygame.transform.flip(surf, bool(raw_gid & FLIP_H), bool(raw_gid & FLIP_V))
        self._cache[raw_gid] = surf
        return surf

    def draw(self, target, offset):
        view = pygame.Rect(int(offset.x), int(offset.y), target.get_width(), target.get_height())
        c0, c1 = max(view.left // self.tw, 0), min(view.right // self.tw + 1, self.cols)
        r0, r1 = max(view.top // self.th, 0), min(view.bottom // self.th + 1, self.rows)
        for kind, content in self.items:
            if kind == 'layer':
                for r in range(r0, r1):
                    row = r * self.cols
                    for c in range(c0, c1):
                        gid = content[row + c]
                        if gid:
                            surf = self.surface_for(gid)
                            if surf:
                                target.blit(surf, (c * self.tw - view.x, r * self.th - view.y))
            else:
                for gid, rect in content:
                    if rect.colliderect(view):
                        surf = self.surface_for(gid)
                        if surf:
                            target.blit(surf, (rect.x - view.x, rect.y - view.y))
