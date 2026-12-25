"""The pictures of a vehicle: what each of its sides shows, painted from places in metres, and squares of plain colour for its small things."""

import math

import numpy as np

SIZE = 2048
# The squares of plain colour fill a band at the foot of the picture.
SQUARES, SQUARE = 16, 64
BAND = 4 * SQUARE
GAP = 14
# Each side: the way it looks from, and the two axes of its picture, with their signs.
SIDES = {
    "left": (np.array((0, -1, 0)), (0, 1), (2, 1)),
    "right": (np.array((0, 1, 0)), (0, -1), (2, 1)),
    "top": (np.array((0, 0, 1)), (0, 1), (1, 1)),
    "front": (np.array((-1, 0, 0)), (1, -1), (2, 1)),
    "rear": (np.array((1, 0, 0)), (1, 1), (2, 1)),
}
# A window that leans still belongs to its end, not to the roof.
FAVOUR = {"left": 1.15, "right": 1.15, "top": 1.0, "front": 1.1, "rear": 1.1}


class Atlas:
    """Where each side of each group lies on the picture."""

    def __init__(self, boxes):
        """`boxes` holds the lowest and the highest corner of each group."""
        self.charts = {}
        low, high = 20.0, 2000.0
        for _ in range(40):
            middle = math.sqrt(low * high)
            if self.lay(boxes, middle):
                low = middle
            else:
                high = middle
        self.lay(boxes, low)
        self.scale = low

    def lay(self, boxes, scale):
        sizes = []
        for group, (least, most) in boxes.items():
            for side, (_, (across, _), (up, _)) in SIDES.items():
                sizes.append((math.ceil((most[up] - least[up]) * scale), math.ceil((most[across] - least[across]) * scale), group, side))
        sizes.sort(key=lambda it: (-it[0], -it[1]))
        shelves, foot = [], BAND + GAP
        self.charts = {}
        for high, wide, group, side in sizes:
            shelf = next((it for it in shelves if it[0] + wide + GAP <= SIZE and high <= it[2]), None)
            if shelf is None:
                if foot + high + GAP > SIZE or wide + 2 * GAP > SIZE:
                    return False
                shelf = [GAP, foot, high]
                shelves.append(shelf)
                foot += high + GAP
            self.charts[group, side] = (shelf[0], shelf[1], wide, high, scale, boxes[group])
            shelf[0] += wide + GAP
        return True

    def spot(self, group, side, points):
        """Where these places lie on the picture, in pixels from its lower left corner."""
        x, y, wide, high, scale, (least, most) = self.charts[group, side]
        _, (across, one), (up, two) = SIDES[side]
        u = (points[..., across] - least[across]) if one > 0 else (most[across] - points[..., across])
        v = (points[..., up] - least[up]) if two > 0 else (most[up] - points[..., up])
        return np.stack([x + np.clip(u * scale, 0.5, wide - 0.5), y + np.clip(v * scale, 0.5, high - 0.5)], -1)


def side_of(normal):
    """The side that shows a face best. Nothing shows the underside, so the sides of the vehicle take it."""
    return max(SIDES, key=lambda side: float(SIDES[side][0] @ normal) * FAVOUR[side])


class Canvas:
    """What each pixel of the picture shows: its place in metres, its kind, and which way it looks."""

    def __init__(self, atlas):
        self.atlas = atlas
        self.place = np.zeros((SIZE, SIZE, 3), np.float32)
        self.normal = np.zeros((SIZE, SIZE, 3), np.float32)
        self.kind = np.full((SIZE, SIZE), -1, np.int8)
        self.group = np.full((SIZE, SIZE), "", "U8")

    def draw(self, group, corners, normals, kinds):
        """Draws the triangles of a group on its five sides. The outermost one shows."""
        for side, (way, _, _) in SIDES.items():
            x0, y0, wide, high, _, _ = self.atlas.charts[group, side]
            depth = np.full((high, wide), -np.inf, np.float32)
            spots = self.atlas.spot(group, side, corners) - (x0, y0)
            facing = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]) @ way > 1e-9
            for i in np.flatnonzero(facing):  # One by one: each has a box of its own.
                (ax, ay), (bx, by), (cx, cy) = spots[i]
                area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if abs(area) < 1e-6:
                    continue
                left, right = max(0, int(min(ax, bx, cx) - 1)), min(wide, int(max(ax, bx, cx) + 2))
                foot, head = max(0, int(min(ay, by, cy) - 1)), min(high, int(max(ay, by, cy) + 2))
                if left >= right or foot >= head:
                    continue
                px, py = np.arange(left, right) + 0.5, (np.arange(foot, head) + 0.5)[:, None]
                v = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / area
                w = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / area
                u = 1 - v - w
                inside = (u > -1e-3) & (v > -1e-3) & (w > -1e-3)
                if not inside.any():
                    continue
                share = np.stack([u, v, w], -1).astype(np.float32)
                place = share @ corners[i].astype(np.float32)
                deep = place @ way.astype(np.float32)
                part = depth[foot:head, left:right]
                shows = inside & (deep > part)
                part[shows] = deep[shows]
                box = (slice(y0 + foot, y0 + head), slice(x0 + left, x0 + right))
                self.place[box][shows] = place[shows]
                self.normal[box][shows] = (share @ normals[i].astype(np.float32))[shows]
                self.kind[box][shows] = kinds[i]
            self.group[y0 : y0 + high, x0 : x0 + wide] = group


def spread(colours, known, steps=GAP):
    """Lets the colours run over their edges, so that a smaller picture mixes nothing else in."""
    colours, known = colours.copy(), known.copy()
    for _ in range(steps):
        total, count = np.zeros_like(colours), np.zeros(known.shape, np.float32)
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near = np.roll(known, by, axis)
            total += np.roll(colours, by, axis) * near[..., None]
            count += near
        new = ~known & (count > 0)
        colours[new] = total[new] / count[new][:, None]
        known |= new
    return colours


def noise(points, size, seed=0):
    """Soft spots of about this size, from 0 to 1, at places in metres."""
    at = points / size + seed * 17.31
    cell = np.floor(at)
    part = at - cell
    part = part * part * (3 - 2 * part)
    cell = cell.astype(np.int64)
    total = np.zeros(points.shape[:-1], np.float32)
    for corner in range(8):
        step = np.array([(corner >> axis) & 1 for axis in range(3)])
        it = cell + step
        mixed = (it[..., 0] * 73856093 ^ it[..., 1] * 19349663 ^ it[..., 2] * 83492791 ^ seed * 2654435) & 0xFFFFFF
        mixed = (mixed * 1103515245 + 12345) & 0x7FFFFFFF
        mixed = (mixed ^ (mixed >> 13)) * 1540483477 & 0x7FFFFFFF
        share = np.prod(np.where(step, part, 1 - part), -1)
        total += share * ((mixed & 0xFFFF) / 65535)
    return total


def layers(points, size, seed=0, count=4):
    """Spots with smaller spots in them."""
    total = sum(noise(points, size / 2**i, seed + i) / 2**i for i in range(count))
    return total / sum(1 / 2**i for i in range(count))


def step(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def rgb(colour):
    return np.array([int(colour[at : at + 2], 16) / 255 for at in (1, 3, 5)], np.float32)


def mix(one, two, share):
    share = np.asarray(share, np.float32)[..., None]
    return one * (1 - share) + two * share
