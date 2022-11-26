"""Dependency-free triangle mesh primitives and a binary STL writer."""
import math
import struct


class MeshError(ValueError):
    pass


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(v):
    length = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** 0.5
    if length < 1e-12:
        return (0.0, 0.0, 0.0)
    return (v[0] / length, v[1] / length, v[2] / length)


class Mesh:
    def __init__(self):
        self.triangles = []

    def add_triangle(self, a, b, c):
        self.triangles.append((tuple(a), tuple(b), tuple(c)))

    def add_quad(self, a, b, c, d):
        self.add_triangle(a, b, c)
        self.add_triangle(a, c, d)

    def add_box(self, x0, y0, z0, x1, y1, z1):
        if x1 <= x0 or y1 <= y0 or z1 <= z0:
            raise MeshError("box dimensions must be positive")
        self.add_quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))
        self.add_quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1))
        self.add_quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))
        self.add_quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))

    def add_cylinder(self, cx, cy, z0, radius, height, segments=24):
        if radius <= 0 or height <= 0 or segments < 3:
            raise MeshError("cylinder needs positive radius, height and at least 3 segments")
        ring = []
        for i in range(segments):
            angle = 2.0 * math.pi * i / segments
            ring.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        bottom = [(x, y, z0) for x, y in ring]
        top = [(x, y, z0 + height) for x, y in ring]
        cb = (cx, cy, z0)
        ct = (cx, cy, z0 + height)
        for i in range(segments):
            j = (i + 1) % segments
            self.add_quad(bottom[i], bottom[j], top[j], top[i])
            self.add_triangle(ct, top[i], top[j])
            self.add_triangle(cb, bottom[j], bottom[i])

    def extend(self, other):
        self.triangles.extend(other.triangles)

    def bounds(self):
        if not self.triangles:
            raise MeshError("mesh has no triangles")
        xs = [p[0] for tri in self.triangles for p in tri]
        ys = [p[1] for tri in self.triangles for p in tri]
        zs = [p[2] for tri in self.triangles for p in tri]
        return ((min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)))

    def signed_volume(self):
        total = 0.0
        for a, b, c in self.triangles:
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6.0
        return total

    def edge_report(self, digits=6):
        directions = {}
        edges = {}
        for triangle in self.triangles:
            keys = [tuple(round(v, digits) for v in point) for point in triangle]
            for a, b in ((keys[0], keys[1]), (keys[1], keys[2]), (keys[2], keys[0])):
                if a == b:
                    continue
                low, high = (a, b) if a < b else (b, a)
                edges[(low, high)] = edges.get((low, high), 0) + 1
                directions[(a, b)] = directions.get((a, b), 0) + 1
        boundary = sum(1 for count in edges.values() if count == 1)
        nonmanifold = sum(1 for count in edges.values() if count > 2)
        conflicts = 0
        for (low, high), count in edges.items():
            if count == 2 and (directions.get((low, high), 0) != 1 or directions.get((high, low), 0) != 1):
                conflicts += 1
        return {
            "edges": len(edges), "boundary_edges": boundary, "nonmanifold_edges": nonmanifold,
            "orientation_conflicts": conflicts,
            "closed": boundary == 0 and nonmanifold == 0 and conflicts == 0,
        }

    def to_binary_stl(self, name="BrailleTile Studio"):
        if not self.triangles:
            raise MeshError("cannot write an empty mesh")
        header = name.encode("ascii", "replace")[:80].ljust(80, b"\0")
        out = bytearray(header + struct.pack("<I", len(self.triangles)))
        for a, b, c in self.triangles:
            n = _unit(_cross(_sub(b, a), _sub(c, a)))
            out += struct.pack("<12fH", *n, *a, *b, *c, 0)
        return bytes(out)

    def save_stl(self, path, name="BrailleTile Studio"):
        if not self.triangles:
            raise MeshError("cannot write an empty mesh")
        with open(path, "wb") as fh:
            fh.write(self.to_binary_stl(name))
