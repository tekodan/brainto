#!/usr/bin/env python3
"""
Generador STL puro en Python para la caja solar 3D (Prusa MK3S: 250x210x210 mm).
Configuración exacta según fotos reales del montaje:
  - Caja: 196 x 218 x 150 mm
  - Batería Gel 12V acostada: 180 x 165 x 75 mm
  - PWM 20A exterior (160 x 70 mm) solapa 15 mm arriba de la batería
  - Inversor 500W invertido (113 x 152 x 58 mm + 52 mm bornes traseros)
  - Ventana del inversor reducida 15 mm abajo (105 x 43 mm)
  - Conector hembra carro 12V: Ø 24.5 mm (agujero 25.0 mm)
"""

import math
import os
import struct

BOX_W = 196.0
BOX_D = 218.0
BOX_H = 150.2
WALL = 3.2
TOL = 0.4

BAT_W = 180.0
BAT_D = 165.0
BAT_H = 75.0
TRAY_Z = 80.2
PWM_TOP_Z = 96.2

INV_W = 113.0
INV_H = 58.0
INV_D = 152.0
INV_WIN_W = 105.0
INV_WIN_H = 43.0

CAR_HOLE_D = 25.0
CAR_CRADLE_L = 48.0

PWM_DX = 160.0
PWM_DY = 70.0
PWM_SCREW_D = 3.4
PWM_CABLE_W = 64.0
PWM_CABLE_H = 12.0

GLAND_D = 16.0


class MeshBuilder:
    def __init__(self):
        self.tris = []

    def add_tri(self, p1, p2, p3):
        self.tris.append((p1, p2, p3))

    def add_quad(self, p1, p2, p3, p4):
        self.tris.append((p1, p2, p3))
        self.tris.append((p1, p3, p4))

    def add_box(self, x0, y0, z0, x1, y1, z1):
        if x1 <= x0 or y1 <= y0 or z1 <= z0:
            return
        p000 = (x0, y0, z0)
        p100 = (x1, y0, z0)
        p110 = (x1, y1, z0)
        p010 = (x0, y1, z0)
        p001 = (x0, y0, z1)
        p101 = (x1, y0, z1)
        p111 = (x1, y1, z1)
        p011 = (x0, y1, z1)

        self.add_quad(p000, p010, p110, p100)
        self.add_quad(p001, p101, p111, p011)
        self.add_quad(p000, p100, p101, p001)
        self.add_quad(p010, p011, p111, p110)
        self.add_quad(p000, p001, p011, p010)
        self.add_quad(p100, p110, p111, p101)

    def add_rect_plate_with_holes_z(self, x0, y0, x1, y1, z0, z1, rect_holes=None, circ_holes=None):
        rect_holes = rect_holes or []
        circ_holes = circ_holes or []

        all_cutouts = list(rect_holes)
        circ_boxes = []
        for (cx, cy, r) in circ_holes:
            margin = max(2.0, r * 0.25)
            bx0 = max(x0, cx - r - margin)
            bx1 = min(x1, cx + r + margin)
            by0 = max(y0, cy - r - margin)
            by1 = min(y1, cy + r + margin)
            all_cutouts.append((bx0, by0, bx1, by1))
            circ_boxes.append((bx0, by0, bx1, by1, cx, cy, r))

        xs = sorted(set([x0, x1] + [h[0] for h in all_cutouts] + [h[2] for h in all_cutouts]))
        ys = sorted(set([y0, y1] + [h[1] for h in all_cutouts] + [h[3] for h in all_cutouts]))

        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                cx0, cx1 = xs[i], xs[i + 1]
                cy0, cy1 = ys[j], ys[j + 1]
                mx = 0.5 * (cx0 + cx1)
                my = 0.5 * (cy0 + cy1)
                inside_hole = any(
                    hx0 <= mx <= hx1 and hy0 <= my <= hy1
                    for (hx0, hy0, hx1, hy1) in all_cutouts
                )
                if not inside_hole:
                    self.add_box(cx0, cy0, z0, cx1, cy1, z1)

        for (bx0, by0, bx1, by1, cx, cy, r) in circ_boxes:
            self._add_circ_hole_block_z(bx0, by0, bx1, by1, z0, z1, cx, cy, r)

    def _add_circ_hole_block_z(self, x0, y0, x1, y1, z0, z1, cx, cy, r, segs=32):
        angles = [2.0 * math.pi * k / segs for k in range(segs)]
        inner = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]

        def ray_to_rect(a):
            ca, sa = math.cos(a), math.sin(a)
            tx = ((x1 - cx) / ca if ca > 1e-9 else (x0 - cx) / ca) if abs(ca) > 1e-9 else 1e9
            ty = ((y1 - cy) / sa if sa > 1e-9 else (y0 - cy) / sa) if abs(sa) > 1e-9 else 1e9
            t = min(tx, ty)
            return (cx + t * ca, cy + t * sa)

        outer = [ray_to_rect(a) for a in angles]
        corner_pts = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
        corner_angles = [math.atan2(py - cy, px - cx) % (2 * math.pi) for (px, py) in corner_pts]

        pts = [(a, i_pt, o_pt) for a, i_pt, o_pt in zip(angles, inner, outer)]
        for ca, cp in zip(corner_angles, corner_pts):
            ip = (cx + r * math.cos(ca), cy + r * math.sin(ca))
            pts.append((ca, ip, cp))
        pts.sort(key=lambda item: item[0])

        n = len(pts)
        for k in range(n):
            _, i0, o0 = pts[k]
            _, i1, o1 = pts[(k + 1) % n]
            self.add_quad((i0[0], i0[1], z1), (o0[0], o0[1], z1), (o1[0], o1[1], z1), (i1[0], i1[1], z1))
            self.add_quad((i0[0], i0[1], z0), (i1[0], i1[1], z0), (o1[0], o1[1], z0), (o0[0], o0[1], z0))
            self.add_quad((i0[0], i0[1], z0), (i0[0], i0[1], z1), (i1[0], i1[1], z1), (i1[0], i1[1], z0))
            self.add_quad((o0[0], o0[1], z0), (o1[0], o1[1], z0), (o1[0], o1[1], z1), (o0[0], o0[1], z1))

    def add_plate_xz(self, x0, z0, x1, z1, y0, y1, rect_holes=None, circ_holes=None):
        tmp = MeshBuilder()
        tmp.add_rect_plate_with_holes_z(x0, z0, x1, z1, y0, y1, rect_holes, circ_holes)
        for p1, p2, p3 in tmp.tris:
            self.add_tri((p1[0], p1[2], p1[1]), (p3[0], p3[2], p3[1]), (p2[0], p2[2], p2[1]))

    def add_plate_yz(self, y0, z0, y1, z1, x0, x1, rect_holes=None, circ_holes=None):
        tmp = MeshBuilder()
        tmp.add_rect_plate_with_holes_z(y0, z0, y1, z1, x0, x1, rect_holes, circ_holes)
        for p1, p2, p3 in tmp.tris:
            self.add_tri((p1[2], p1[0], p1[1]), (p2[2], p2[0], p2[1]), (p3[2], p3[0], p3[1]))

    def write_stl(self, path, header_text="SolarPowerBox"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            header = header_text.encode("ascii", "ignore")[:80].ljust(80, b"\x00")
            f.write(header)
            f.write(struct.pack("<I", len(self.tris)))
            for p1, p2, p3 in self.tris:
                ux, uy, uz = p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]
                vx, vy, vz = p3[0] - p1[0], p3[1] - p1[1], p3[2] - p1[2]
                nx = uy * vz - uz * vy
                ny = uz * vx - ux * vz
                nz = ux * vy - uy * vx
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                f.write(struct.pack(
                    "<12fH",
                    nx / ln, ny / ln, nz / ln,
                    p1[0], p1[1], p1[2],
                    p2[0], p2[1], p2[2],
                    p3[0], p3[1], p3[2],
                    0
                ))

    def bounds(self):
        xs = [p[0] for tri in self.tris for p in tri]
        ys = [p[1] for tri in self.tris for p in tri]
        zs = [p[2] for tri in self.tris for p in tri]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def build_base():
    m = MeshBuilder()
    top_z = BOX_H - WALL

    m.add_box(0, 0, 0, BOX_W, BOX_D, WALL)

    # Separadores frontales (10 mm) para que tornillos/tuercas del PWM no toquen la batería
    bat_front_gap = 10.0
    m.add_box(WALL, WALL, WALL, WALL + 18.0, WALL + bat_front_gap, WALL + 72.0)
    m.add_box(BOX_W - WALL - 18.0, WALL, WALL, BOX_W - WALL, WALL + bat_front_gap, WALL + 72.0)

    # Costillas centradoras para batería acostada (180 x 165 x 75 mm)
    m.add_box(WALL, WALL + bat_front_gap + 25.0, WALL, WALL + 4.0, WALL + bat_front_gap + 130.0, WALL + 60.0)
    m.add_box(BOX_W - WALL - 4.0, WALL + bat_front_gap + 25.0, WALL, BOX_W - WALL, WALL + bat_front_gap + 130.0, WALL + 60.0)
    m.add_box(WALL + 20.0, WALL + bat_front_gap + BAT_D + 2.0, WALL, BOX_W - WALL - 20.0, WALL + bat_front_gap + BAT_D + 6.0, WALL + 28.0)

    # Pared frontal inferior hasta PWM_TOP_Z (96 mm)
    pwm_cz = 19.0 + PWM_DY / 2.0
    pwm_circs = [
        (BOX_W / 2.0 + sx * PWM_DX / 2.0, pwm_cz + sz * PWM_DY / 2.0, PWM_SCREW_D / 2.0)
        for sx in (-1, 1) for sz in (-1, 1)
    ]
    pwm_cable_rect = (
        BOX_W / 2.0 - PWM_CABLE_W / 2.0, 4.0,
        BOX_W / 2.0 + PWM_CABLE_W / 2.0, 4.0 + PWM_CABLE_H
    )
    m.add_plate_xz(
        0, WALL, BOX_W, PWM_TOP_Z, 0, WALL,
        rect_holes=[pwm_cable_rect],
        circ_holes=pwm_circs
    )
    m.add_box(0, 0, PWM_TOP_Z, WALL, WALL, top_z)
    m.add_box(BOX_W - WALL, 0, PWM_TOP_Z, BOX_W, WALL, top_z)

    # Pared trasera: ventilación inversor + agujero PG9 solar
    fan_cx = WALL + 6.0 + INV_W / 2.0
    back_vents = [
        (fan_cx + i * 12.0 - 3.0, TRAY_Z + 10.0, fan_cx + i * 12.0 + 3.0, TRAY_Z + 52.0)
        for i in range(-2, 3)
    ]
    gland_circ = [(BOX_W - 26.0, 24.0, GLAND_D / 2.0)]
    m.add_plate_xz(
        0, WALL, BOX_W, top_z, BOX_D - WALL, BOX_D,
        rect_holes=back_vents,
        circ_holes=gland_circ
    )

    # Pared lateral izquierda: ventilación disipador inversor
    left_vents = [
        (24.0 + i * 26.0, TRAY_Z + 12.0, 36.0 + i * 26.0, TRAY_Z + 48.0)
        for i in range(6)
    ]
    m.add_plate_yz(WALL, WALL, BOX_D - WALL, top_z, 0, WALL, rect_holes=left_vents)
    m.add_box(BOX_W - WALL, WALL, WALL, BOX_W, BOX_D - WALL, top_z)

    # Repisas internas para apoyar la bandeja a z = TRAY_Z (80 mm)
    ledge = 8.0
    m.add_box(WALL, WALL + 20.0, TRAY_Z - 6.0, WALL + ledge, BOX_D - WALL - 20.0, TRAY_Z)
    m.add_box(BOX_W - WALL - ledge, WALL + 20.0, TRAY_Z - 6.0, BOX_W - WALL, BOX_D - WALL - 20.0, TRAY_Z)
    m.add_box(WALL, BOX_D - WALL - ledge, TRAY_Z - 6.0, BOX_W - WALL, BOX_D - WALL, TRAY_Z)

    post = 12.0
    for px0 in (WALL, BOX_W - WALL - post):
        for py0 in (WALL, BOX_D - WALL - post):
            m.add_rect_plate_with_holes_z(
                px0, py0, px0 + post, py0 + post,
                top_z - 14.0, top_z,
                circ_holes=[(px0 + post / 2.0, py0 + post / 2.0, 1.7)]
            )

    return m


def build_tray():
    m = MeshBuilder()
    tray_w = BOX_W - 2 * WALL - 2 * TOL
    tray_d = BOX_D - 2 * WALL - 2 * TOL
    face_z0 = PWM_TOP_Z - TRAY_Z
    face_h = BOX_H - WALL - PWM_TOP_Z - TOL

    inv_x0 = 6.0
    inv_cx = inv_x0 + INV_W / 2.0
    car_cx = tray_w - 34.0

    # Piso de la bandeja (deja 46 mm atrás libres para bornes de 52 mm + cables)
    floor_holes = [
        (inv_x0 - 4.0, 38.0, inv_x0, 52.0),
        (inv_x0 - 4.0, 108.0, inv_x0, 122.0),
        (inv_x0 + INV_W + 1.0, 38.0, inv_x0 + INV_W + 5.0, 52.0),
        (inv_x0 + INV_W + 1.0, 108.0, inv_x0 + INV_W + 5.0, 122.0),
        (inv_cx - 26.0, tray_d - 72.0, inv_cx + 26.0, tray_d - 48.0),
        (car_cx - 16.0, tray_d - 72.0, car_cx + 16.0, tray_d - 48.0),
    ]
    m.add_rect_plate_with_holes_z(0, 0, tray_w, tray_d - 46.0, 0, WALL, rect_holes=floor_holes)

    # Panel central frontal completo desde z=0 (sin partes flotantes, imprime sin soportes)
    inv_win = (inv_cx - INV_WIN_W / 2.0, face_z0 + 2.0, inv_cx + INV_WIN_W / 2.0, face_z0 + 2.0 + INV_WIN_H)
    car_circ = [(car_cx, face_z0 + face_h / 2.0, CAR_HOLE_D / 2.0)]
    m.add_plate_xz(0, WALL, tray_w, face_z0 + face_h, 0, WALL, rect_holes=[inv_win], circ_holes=car_circ)

    # Guías laterales y topes traseros del inversor 500W
    m.add_box(inv_x0 - 3.0, WALL, WALL, inv_x0, WALL + INV_D - 16.0, WALL + 18.0)
    m.add_box(inv_x0 + INV_W + TOL, WALL, WALL, inv_x0 + INV_W + TOL + 3.0, WALL + INV_D - 16.0, WALL + 18.0)
    m.add_box(inv_x0, WALL + INV_D, WALL, inv_x0 + 22.0, WALL + INV_D + 4.0, WALL + 18.0)
    m.add_box(inv_x0 + INV_W - 22.0, WALL + INV_D, WALL, inv_x0 + INV_W, WALL + INV_D + 4.0, WALL + 18.0)

    # Cuna de soporte para el conector hembra de carro 12V (Ø 24.5 mm)
    cradle_x0 = car_cx - 18.0
    cradle_x1 = car_cx + 18.0
    cradle_r = CAR_HOLE_D / 2.0 + 0.4
    cradle_cz = face_z0 + face_h / 2.0
    m.add_box(cradle_x0, WALL, WALL, cradle_x1, 22.0, cradle_cz - 4.0)
    m.add_box(cradle_x0, 28.0, WALL, cradle_x1, WALL + CAR_CRADLE_L, cradle_cz - 4.0)
    m.add_box(cradle_x0, WALL, cradle_cz - 4.0, car_cx - cradle_r, WALL + CAR_CRADLE_L, cradle_cz + 8.0)
    m.add_box(car_cx + cradle_r, WALL, cradle_cz - 4.0, cradle_x1, WALL + CAR_CRADLE_L, cradle_cz + 8.0)

    return m


def build_lid():
    m = MeshBuilder()
    post = 12.0

    vents = []
    for i in range(7):
        vx0, vx1 = 16.0 + i * 14.0, 22.0 + i * 14.0
        vents.append((vx0, 24.0, vx1, 82.0))
        vents.append((vx0, BOX_D - 82.0, vx1, BOX_D - 24.0))

    screws = [
        (x, y, 2.2)
        for x in (WALL + post / 2.0, BOX_W - WALL - post / 2.0)
        for y in (WALL + post / 2.0, BOX_D - WALL - post / 2.0)
    ]
    for hx in (BOX_W / 2.0 - 52.0, BOX_W / 2.0 + 52.0):
        for hy in (BOX_D / 2.0 - 7.0, BOX_D / 2.0 + 7.0):
            screws.append((hx, hy, 2.7))

    m.add_rect_plate_with_holes_z(0, 0, BOX_W, BOX_D, 0, WALL, rect_holes=vents, circ_holes=screws)

    lx0, lx1 = WALL + TOL, BOX_W - WALL - TOL
    ly0, ly1 = WALL + TOL, BOX_D - WALL - TOL
    lip = 4.0
    m.add_box(lx0, ly0, -3.0, lx1, ly0 + lip, 0.0)
    m.add_box(lx0, ly1 - lip, -3.0, lx1, ly1, 0.0)
    m.add_box(lx0, ly0 + lip, -3.0, lx0 + lip, ly1 - lip, 0.0)
    m.add_box(lx1 - lip, ly0 + lip, -3.0, lx1, ly1 - lip, 0.0)

    return m


def build_handle():
    m = MeshBuilder()
    span = 132.0
    foot_l = 28.0
    foot_w = 24.0
    foot_h = 6.0
    arch_h = 46.0
    grip_t = 12.0

    raw = MeshBuilder()
    left_holes = [(span / 2.0 - 52.0, foot_w / 2.0 + sy, 2.7) for sy in (-7.0, 7.0)]
    right_holes = [(span / 2.0 + 52.0, foot_w / 2.0 + sy, 2.7) for sy in (-7.0, 7.0)]
    raw.add_rect_plate_with_holes_z(0.0, 0.0, foot_l, foot_w, 0.0, foot_h, circ_holes=left_holes)
    raw.add_rect_plate_with_holes_z(span - foot_l, 0.0, span, foot_w, 0.0, foot_h, circ_holes=right_holes)

    raw.add_box(foot_l - 14.0, 0.0, foot_h, foot_l, foot_w, arch_h - grip_t)
    raw.add_box(span - foot_l, 0.0, foot_h, span - foot_l + 14.0, foot_w, arch_h - grip_t)
    raw.add_box(foot_l - 14.0, 0.0, arch_h - grip_t, span - foot_l + 14.0, foot_w, arch_h)

    for p1, p2, p3 in raw.tris:
        q1 = (p1[0], p1[2], foot_w - p1[1])
        q2 = (p2[0], p2[2], foot_w - p2[1])
        q3 = (p3[0], p3[2], foot_w - p3[1])
        m.add_tri(q1, q2, q3)

    return m


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    parts = [
        ("01_base_bateria.stl", build_base()),
        ("02_bandeja_central_inversor.stl", build_tray()),
        ("03_tapa_superior.stl", build_lid()),
        ("04_manija_reforzada.stl", build_handle()),
    ]
    for name, mesh in parts:
        path = os.path.join(out_dir, name)
        mesh.write_stl(path, name)
        bmin, bmax = mesh.bounds()
        size = tuple(round(bmax[i] - bmin[i], 2) for i in range(3))
        print(f"Generado {name}: {len(mesh.tris)} triangulos, tamaño={size} mm")


if __name__ == "__main__":
    main()
