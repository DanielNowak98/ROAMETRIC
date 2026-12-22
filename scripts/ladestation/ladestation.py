#!/usr/bin/env python3
"""ROAMETRIC Ladestation für Edge, Uhr und Brustgurt — parametrisches SDF-Modell.

Modelliert über Distanzfelder (Vereinigen, Abziehen, Verrunden), vernetzt mit Marching Cubes
und als binäre STL exportiert. Alle Maße in mm. Koordinaten: x nach rechts, y nach hinten, z nach oben.

Aufruf: python3 scripts/ladestation/ladestation.py out/ladestation.stl [--modell edge540] [--res 0.5] [--geraete out/geraete.npz]
"""
import argparse, math, struct
import numpy as np
from skimage.measure import marching_cubes

# ------------------------------------------------------------------ Parameter
P = dict(
    # Grundplatte
    base_w=220, base_d=110, base_h=14, base_rc=16, base_re=2.5,
    # Edge 1050: 60,2 × 118,5 × 16,3 mm (Herstellerangabe)
    edge_w=60.2, edge_t=16.3, edge_clear=0.8, edge_tilt=15, edge_x=-68, edge_front_y=-14, seat_z=26,
    rail_w=15, rail_t=8, rail_h=80, rail_gap=36,
    usbc_w=15, usbc_t=8.5,
    # Uhrensäule (Umfang ~122 mm, passt für die meisten Armbänder)
    post_x=8, post_y=5, post_hw=23, post_hd=13, post_h=100,
    plug_ch_w=8, plug_ch_d=6, plug_pocket_w=13, plug_pocket_d=9, plug_pocket_z=(70, 94),
    # HRM 600 Modul: 68,0 × 31,6 × 10,0 mm (Herstellerangabe)
    tray_x=73, tray_y=5, tray_hw=34, tray_hd=44, tray_h=22, tray_wall=3,
    hrm_l=68.0, hrm_w=31.6, hrm_t=10.0, hrm_clear=0.75, hrm_block_y=28, hrm_block_h=24,
    # Kabel
    groove_w=6.5, groove_h=6, cable_exit_y=56,
    # Füße
    foot_d=12.5, foot_depth=1.5,
)


# Gerätevarianten (Herstellermaße B × H × T). knob_s: geschätzte Höhe der Halterungsaufnahme auf der Rückseite.
MODELLE = {
    'edge1050': dict(edge_w=60.2, edge_h=118.5, edge_t=16.3, rail_h=80, cross_top=32, knob_s=62, relief_w=42),
    'edge540':  dict(edge_w=57.8, edge_h=85.1, edge_t=19.6, rail_h=60, cross_top=20, knob_s=42, relief_w=40),
}


# ------------------------------------------------------------------ SDF-Bausteine
def rrect2d(x, y, cx, cy, hw, hd, rc):
    qx = np.abs(x - cx) - (hw - rc)
    qy = np.abs(y - cy) - (hd - rc)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rc


def extrude(d2, z, z0, z1, re):
    """2D-Distanz in z extrudieren, Kanten mit Radius re verrunden."""
    zc, h = (z0 + z1) / 2, (z1 - z0) / 2
    wx = d2 + re
    wz = np.abs(z - zc) - h + re
    return np.hypot(np.maximum(wx, 0), np.maximum(wz, 0)) + np.minimum(np.maximum(wx, wz), 0) - re


def box3(u, v, w, c, half, r=0.0):
    qu = np.abs(u - c[0]) - (half[0] - r)
    qv = np.abs(v - c[1]) - (half[1] - r)
    qw = np.abs(w - c[2]) - (half[2] - r)
    o = np.sqrt(np.maximum(qu, 0) ** 2 + np.maximum(qv, 0) ** 2 + np.maximum(qw, 0) ** 2)
    return o + np.minimum(np.maximum(np.maximum(qu, qv), qw), 0) - r


def cyl_z(x, y, z, cx, cy, r, z0, z1):
    d2 = np.hypot(x - cx, y - cy) - r
    return extrude(d2, z, z0, z1, 0.01)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sub(a, b):
    return np.maximum(a, -b)


def edge_frame(x, y, z):
    """Lokales Gerätesystem: s = entlang der Gerätehöhe (nach oben, geneigt), t = Dickenrichtung (nach hinten)."""
    a = math.radians(P['edge_tilt'])
    up = np.array([0, math.sin(a), math.cos(a)])
    n = np.array([0, math.cos(a), -math.sin(a)])
    ry, rz = y - P['edge_front_y'], z - P['seat_z']
    s = ry * up[1] + rz * up[2]
    t = ry * n[1] + rz * n[2]
    return x - P['edge_x'], s, t


# ------------------------------------------------------------------ Modell
def station(x, y, z):
    p = P
    d = extrude(rrect2d(x, y, 0, 0, p['base_w'] / 2, p['base_d'] / 2, p['base_rc']), z, 0, p['base_h'], p['base_re'])

    # Edge-Sockel mit geneigtem Sitz
    ped = extrude(rrect2d(x, y, p['edge_x'], 4, 40, 30, 10), z, 0, p['seat_z'] + 9, 3)
    d = smin(d, ped, 5)
    u, s, t = edge_frame(x, y, z)
    tw = p['edge_t'] + p['edge_clear']
    hw = p['edge_w'] / 2 + p['edge_clear']
    # Stützschienen hinter dem Gerät (Lücke für die Viertelumdrehungs-Aufnahme)
    for sx in (-1, 1):
        cu = sx * (p['rail_gap'] / 2 + p['rail_w'] / 2)
        rail = box3(u, s, t, (cu, p['rail_h'] / 2 - 4, tw + p['rail_t'] / 2), (p['rail_w'] / 2, p['rail_h'] / 2 + 4, p['rail_t'] / 2), 4)
        d = smin(d, rail, 4)
    # Steg bis s = 32 (die Aufnahme auf der Geräterückseite liegt darüber)
    ct = p['cross_top']
    cross = box3(u, s, t, (0, (ct - 8) / 2, tw + p['rail_t'] / 2), (p['rail_gap'] / 2 + p['rail_w'], (ct + 8) / 2, p['rail_t'] / 2), 4)
    d = smin(d, cross, 6)
    # Geräteaufnahme ausschneiden (Sitzfläche s = 0)
    pocket = box3(u, s, t, (0, 100, tw / 2), (hw, 100, tw / 2), 1.0)
    d = sub(d, pocket)
    # Tasten an der Geräteunterseite freistellen: das Gerät steht nur auf den äußeren Ecken
    relief = box3(u, s, t, (0, -2.5, tw / 2), (p['relief_w'] / 2, 3, tw / 2 - 0.5), 1.5)
    d = sub(d, relief)
    # USB-C-Stecker nach unten durchführen
    usbc = box3(u, s, t, (0, -30, p['edge_t'] / 2), (p['usbc_w'] / 2, 31, p['usbc_t'] / 2), 1.5)
    d = sub(d, usbc)

    # Uhrensäule
    post2 = rrect2d(x, y, p['post_x'], p['post_y'], p['post_hw'], p['post_hd'], p['post_hd'])
    post = extrude(post2, z, 0, p['post_h'], 10)
    d = smin(d, post, 6)
    fy = p['post_y'] - p['post_hd']  # Vorderseite der Säule
    ch = box3(x, y, z, (p['post_x'], fy + p['plug_ch_d'] / 2 - 1, (p['plug_pocket_z'][1] - 2) / 2), (p['plug_ch_w'] / 2, p['plug_ch_d'] / 2 + 1, (p['plug_pocket_z'][1] + 2) / 2), 1.2)
    z0, z1 = p['plug_pocket_z']
    pk = box3(x, y, z, (p['post_x'], fy + p['plug_pocket_d'] / 2 - 1, (z0 + z1) / 2), (p['plug_pocket_w'] / 2, p['plug_pocket_d'] / 2 + 1, (z1 - z0) / 2), 2.0)
    d = sub(sub(d, ch), pk)

    # HRM-Schale
    tray = extrude(rrect2d(x, y, p['tray_x'], p['tray_y'], p['tray_hw'], p['tray_hd'], 12), z, 0, p['tray_h'], 3)
    d = smin(d, tray, 4)
    inner = extrude(rrect2d(x, y, p['tray_x'], p['tray_y'], p['tray_hw'] - p['tray_wall'], p['tray_hd'] - p['tray_wall'], 9), z, p['base_h'], p['tray_h'] + 20, 1.5)
    d = sub(d, inner)
    blk = extrude(rrect2d(x, y, p['tray_x'], p['hrm_block_y'], p['tray_hw'] - 2, 20, 8), z, 0, p['hrm_block_h'], 2.5)
    d = smin(d, blk, 3)
    hl, hw2 = (p['hrm_l'] + 2 * p['hrm_clear']) / 2, (p['hrm_w'] + 2 * p['hrm_clear']) / 2
    mod = extrude(rrect2d(x, y, p['tray_x'], p['hrm_block_y'], hl, hw2, 6), z, p['hrm_block_h'] - 6.5, p['hrm_block_h'] + 10, 0.8)
    d = sub(d, mod)
    # Griffmulde, um das Modul herauszunehmen
    grip = cyl_z(x, y, z, p['tray_x'], p['hrm_block_y'] - hw2, 9, p['hrm_block_h'] - 6.5, p['hrm_block_h'] + 10)
    d = sub(d, grip)

    # Plane Unterseite für das Druckbett (weiche Übergänge können sonst unter z = 0 wölben)
    d = np.maximum(d, -z)

    # Kabelkanäle auf der Unterseite
    g = p['groove_w'] / 2
    gy = p['edge_front_y'] + p['edge_t'] / 2 * math.cos(math.radians(p['edge_tilt']))
    gz = (0, p['groove_h'])
    def groove(x0, y0, x1, y1):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return box3(x, y, z, (cx, cy, (gz[0] + gz[1]) / 2 - 1), (abs(x1 - x0) / 2 + g, abs(y1 - y0) / 2 + g, (gz[1] - gz[0]) / 2 + 1), g * 0.9)
    for gr in (groove(p['edge_x'], gy, p['tray_x'], gy), groove(p['post_x'], gy, p['post_x'], p['cable_exit_y']),
               groove(p['tray_x'], gy, p['tray_x'], p['hrm_block_y'])):
        d = sub(d, gr)
    # Senkrechte Durchführungen zu den Kanälen
    d = sub(d, box3(x, y, z, (p['post_x'], (fy + gy) / 2, 10), (p['plug_ch_w'] / 2, abs(gy - fy) / 2 + 4, 10), 1.2))
    d = sub(d, box3(x, y, z, (p['tray_x'], p['hrm_block_y'] - 6, 12), (3.5, 3.5, 14), 1.2))

    # Vertiefungen für Gummifüße
    for fx in (-1, 1):
        for fyy in (-1, 1):
            d = sub(d, cyl_z(x, y, z, fx * (p['base_w'] / 2 - 18), fyy * (p['base_d'] / 2 - 16), p['foot_d'] / 2, -1, p['foot_depth']))
    return d


def devices(x, y, z):
    """Symbolische Geräte für das Anwendungs-Rendering (nicht Teil der STL)."""
    p = P
    u, s, t = edge_frame(x, y, z)
    edge = box3(u, s, t, (0, p['edge_h'] / 2 + 0.2, p['edge_t'] / 2 + 0.4), (p['edge_w'] / 2, p['edge_h'] / 2, p['edge_t'] / 2), 4)
    knob = np.hypot(u, s - p['knob_s']) - 15
    knob = np.maximum(knob, np.abs(t - (p['edge_t'] + 3)) - 3)
    edge = np.minimum(edge, knob)
    # Uhr: Gehäuse vor der Säule, Armband um die Säule
    fy = p['post_y'] - p['post_hd']
    wz = 84
    case = np.maximum(np.hypot(x - p['post_x'], z - wz) - 23, np.abs(y - (fy - 7)) - 7)
    band2 = rrect2d(x, y, p['post_x'], p['post_y'], p['post_hw'] + 2.2, p['post_hd'] + 2.2, p['post_hd'] + 2.2)
    band = np.maximum(np.maximum(band2, -(band2 + 2.8)), np.abs(z - wz) - 11)
    watch = np.minimum(case, band)
    # HRM-Modul in der Mulde
    hrm = extrude(rrect2d(x, y, p['tray_x'], p['hrm_block_y'], p['hrm_l'] / 2, p['hrm_w'] / 2, 8), z, p['hrm_block_h'] - 6, p['hrm_block_h'] - 6 + p['hrm_t'], 3)
    return edge, watch, hrm


# ------------------------------------------------------------------ Vernetzung
def mesh(fn, res, bounds):
    (x0, x1), (y0, y1), (z0, z1) = bounds
    xs = np.arange(x0, x1 + res, res, dtype=np.float32)
    ys = np.arange(y0, y1 + res, res, dtype=np.float32)
    zs = np.arange(z0, z1 + res, res, dtype=np.float32)
    vol = np.empty((len(xs), len(ys), len(zs)), np.float32)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    for k, zz in enumerate(zs):
        vol[:, :, k] = fn(X, Y, np.full_like(X, zz))
    vol[0], vol[-1], vol[:, 0], vol[:, -1], vol[:, :, 0], vol[:, :, -1] = 1, 1, 1, 1, 1, 1
    verts, faces, normals, _ = marching_cubes(vol, 0.0, spacing=(res, res, res))
    verts += [x0, y0, z0]
    return verts, faces, normals


def write_stl(path, verts, faces, name=b'ROAMETRIC Ladestation'):
    tri = verts[faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    l = np.linalg.norm(n, axis=1, keepdims=True); l[l == 0] = 1; n /= l
    rec = np.zeros(len(faces), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, tri
    with open(path, 'wb') as f:
        f.write(name.ljust(80, b' ')[:80])
        f.write(struct.pack('<I', len(faces)))
        f.write(rec.tobytes())


def watertight(faces):
    e = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    _, c = np.unique(e, axis=0, return_counts=True)
    return bool(np.all(c == 2)), int((c != 2).sum())


def volume(verts, faces):
    t = verts[faces]
    return float(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--res', type=float, default=0.5)
    ap.add_argument('--geraete', default=None)
    ap.add_argument('--modell', default='edge1050', choices=sorted(MODELLE))
    a = ap.parse_args()
    P.update(MODELLE[a.modell])
    B = ((-113, 113), (-58, 58), (-2, 104))
    v, f, n = mesh(station, a.res, B)
    write_stl(a.out, v, f)
    ok, bad = watertight(f)
    mn, mx = v.min(0), v.max(0)
    print(f'Dreiecke {len(f)}, geschlossen {ok} ({bad} offene Kanten), Maße {mx[0]-mn[0]:.1f} × {mx[1]-mn[1]:.1f} × {mx[2]-mn[2]:.1f} mm, Volumen {abs(volume(v, f))/1000:.1f} cm³')
    if a.geraete:
        out = {}
        for name, idx in (('edge', 0), ('watch', 1), ('hrm', 2)):
            vv, ff, nn = mesh(lambda X, Y, Z, i=idx: devices(X, Y, Z)[i], 0.7, ((-105, 110), (-60, 60), (-2, 160)))
            out[name + '_v'], out[name + '_f'], out[name + '_n'] = vv, ff, nn
        np.savez_compressed(a.geraete, **out)
        print('Geräte gespeichert')
