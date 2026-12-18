import math
import os
import struct
import numpy as np


def area_2d(poly):
    s = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return 0.5 * s


def ensure_ccw(poly, ccw=True):
    pts = [tuple(map(float, p)) for p in poly]
    if len(pts) >= 3 and pts[0] == pts[-1]:
        pts.pop()
    area = area_2d(pts)
    if (ccw and area < 0.0) or ((not ccw) and area > 0.0):
        pts.reverse()
    return pts


def dist_sq(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def point_in_tri_2d(p, a, b, c, eps=1e-9):
    px, py = p
    ax, ay = a
    bx, by = b
    cx, cy = c
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < -eps) or (d2 < -eps) or (d3 < -eps)
    has_pos = (d1 > eps) or (d2 > eps) or (d3 > eps)
    return not (has_neg and has_pos)


def bridge_holes(outer_ccw, holes_cw):
    poly = list(outer_ccw)
    holes = [ensure_ccw(h, ccw=False) for h in holes_cw]
    holes.sort(key=lambda h: max(p[0] for p in h), reverse=True)
    for hole in holes:
        h_idx = max(range(len(hole)), key=lambda i: hole[i][0])
        hp = hole[h_idx]
        best_o_idx = min(range(len(poly)), key=lambda i: dist_sq(poly[i], hp))
        hole_rot = hole[h_idx:] + hole[:h_idx]
        bridge = hole_rot + [hole_rot[0], poly[best_o_idx]]
        poly = poly[: best_o_idx + 1] + bridge + poly[best_o_idx + 1 :]
    return poly


def triangulate_polygon_2d(outer, holes=None):
    outer_ccw = ensure_ccw(outer, ccw=True)
    pts = bridge_holes(outer_ccw, holes) if holes else outer_ccw

    cleaned = []
    for p in pts:
        if not cleaned or dist_sq(cleaned[-1], p) > 1e-14:
            cleaned.append(p)
    if len(cleaned) > 1 and dist_sq(cleaned[0], cleaned[-1]) <= 1e-14:
        cleaned.pop()

    idx = list(range(len(cleaned)))
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 20000:
        guard += 1
        ear_found = False
        m = len(idx)
        for k in range(m):
            i_prev = idx[(k - 1) % m]
            i_curr = idx[k]
            i_next = idx[(k + 1) % m]
            a, b, c = cleaned[i_prev], cleaned[i_curr], cleaned[i_next]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-11:
                continue
            if any(point_in_tri_2d(cleaned[j], a, b, c) for j in idx if j not in (i_prev, i_curr, i_next)):
                continue
            tris.append((a, b, c))
            idx.pop(k)
            ear_found = True
            break
        if not ear_found:
            a, b, c = cleaned[idx[0]], cleaned[idx[1]], cleaned[idx[2]]
            tris.append((a, b, c))
            idx.pop(1)
    if len(idx) == 3:
        tris.append((cleaned[idx[0]], cleaned[idx[1]], cleaned[idx[2]]))
    return tris


def rect_loop(x0, y0, x1, y1, ccw=True):
    return ensure_ccw([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ccw=ccw)


def circle_loop(cx, cy, r, segments=24, cw=False):
    pts = [(cx + r * math.cos(2.0 * math.pi * i / segments), cy + r * math.sin(2.0 * math.pi * i / segments)) for i in range(segments)]
    return ensure_ccw(pts, ccw=not cw)


def quad_tris(p0, p1, p2, p3):
    return [(p0, p1, p2), (p0, p2, p3)]


def wall_quads(loop_a, loop_b, z0, z1, inward=False):
    assert len(loop_a) == len(loop_b)
    n = len(loop_a)
    tris = []
    for i in range(n):
        x0, y0 = loop_a[i]
        x1, y1 = loop_a[(i + 1) % n]
        p0, p1, p2, p3 = (x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)
        tris.extend(quad_tris(p0, p3, p2, p1) if inward else quad_tris(p0, p1, p2, p3))
    return tris


def normal(a, b, c):
    u = np.array(b, dtype=np.float64) - np.array(a, dtype=np.float64)
    v = np.array(c, dtype=np.float64) - np.array(a, dtype=np.float64)
    n = np.cross(u, v)
    ln = float(np.linalg.norm(n))
    if ln <= 1e-15:
        return (0.0, 0.0, 0.0)
    n /= ln
    return (float(n[0]), float(n[1]), float(n[2]))


def write_stl_binary(path, triangles, header_text="stufe_flansch_merged"):
    header = header_text.encode("ascii", errors="ignore")[:80].ljust(80, b"\x00")
    out_dir = os.path.dirname(path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(triangles)))
        for p0, p1, p2 in triangles:
            nx, ny, nz = normal(p0, p1, p2)
            f.write(struct.pack("<12fH", nx, ny, nz, *p0, *p1, *p2, 0))


def main():
    seg = 24
    h1_ccw = circle_loop(40.0, 40.0, 8.0, segments=seg, cw=False)
    h2_ccw = circle_loop(85.0, 40.0, 8.0, segments=seg, cw=False)
    h1_cw = list(reversed(h1_ccw))
    h2_cw = list(reversed(h2_ccw))

    base_out = rect_loop(0.0, 0.0, 120.0, 80.0, ccw=True)
    step_out = rect_loop(20.0, 15.0, 100.0, 65.0, ccw=True)

    tris = []

    # Boden z=0 (-Z)
    for a, b, c in triangulate_polygon_2d(base_out, holes=[h1_cw, h2_cw]):
        tris.append(((a[0], a[1], 0.0), (c[0], c[1], 0.0), (b[0], b[1], 0.0)))

    # Deckel z=45 (+Z)
    for a, b, c in triangulate_polygon_2d(step_out, holes=[h1_cw, h2_cw]):
        tris.append(((a[0], a[1], 45.0), (b[0], b[1], 45.0), (c[0], c[1], 45.0)))

    # Schulter z=20 (+Z): 4 Randstreifen ohne innere Trennkanten
    strips = [
        ((0.0, 0.0), (120.0, 0.0), (100.0, 15.0), (20.0, 15.0)),      # vorn
        ((120.0, 0.0), (120.0, 80.0), (100.0, 65.0), (100.0, 15.0)),  # rechts
        ((120.0, 80.0), (0.0, 80.0), (20.0, 65.0), (100.0, 65.0)),    # hinten
        ((0.0, 80.0), (0.0, 0.0), (20.0, 15.0), (20.0, 65.0)),        # links
    ]
    for p0, p1, p2, p3 in strips:
        z = 20.0
        q0, q1, q2, q3 = (p0[0], p0[1], z), (p1[0], p1[1], z), (p2[0], p2[1], z), (p3[0], p3[1], z)
        tris.extend(quad_tris(q0, q1, q2, q3))

    # Aussen- und Bohrungswaende
    tris.extend(wall_quads(base_out, base_out, 0.0, 20.0, inward=False))
    tris.extend(wall_quads(step_out, step_out, 20.0, 45.0, inward=False))
    tris.extend(wall_quads(h1_ccw, h1_ccw, 0.0, 45.0, inward=True))
    tris.extend(wall_quads(h2_ccw, h2_ccw, 0.0, 45.0, inward=True))

    out_path = "/mnt/c/tmp/stufe_flansch_merged.stl"
    write_stl_binary(out_path, tris, "stufe_flansch_merged 120x80x45")
    print(f"WROTE {len(tris)} triangles -> {out_path}")


if __name__ == "__main__":
    main()
