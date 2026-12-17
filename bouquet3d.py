
import math
import os
import random
import shutil
import sys
import time

# ==========================================
# KUROMI HOLDING A BOUQUET
# ==========================================

FPS = 24
SPIN_SPEED = 0.6
TILT = 0.30
CAM_DIST = 4.0
MESSAGE = "i love you, my sweet baby lalaaa"
NUM_HEARTS = 18

# KUROMI COLOR PALETTE
WHITE = [255, 231, 189, 254, 15]
PINK = [198, 199, 205, 211, 213, 218, 225]
RED = [125, 161, 162, 168, 198, 199]
PURPLE = [53, 54, 55, 56, 91, 92, 93, 129, 135, 141]
YELLOW = [183, 189, 219, 225]
ORANGE = [165, 171, 177, 183, 189]
GOLD_CENTER = [129, 135, 141, 147]
DARK_CENTER = [16, 232, 233, 234, 235, 236]
GREENS = [22, 28, 29, 34, 35, 71, 77]
PAPER = [53, 54, 55, 91, 129, 135, 141]
RIBBON = [198, 199, 205, 211, 213, 219]
HEART_COLORS = [198, 199, 205, 211, 213, 129, 135, 141]
MSG_COLORS = [198, 205, 211, 213, 129, 135, 141]

KUROMI_BLACK = [232, 233, 234, 235, 236, 237]
KUROMI_FACE = [255, 231, 254, 255]
KUROMI_PURPLE = [53, 54, 91, 92, 129, 135, 141]
KUROMI_PINK = [198, 199, 205, 211, 213, 218]

SHADE = ".:-=+*%@"
PETAL_SHADE = "+*#%"
RESET = "\033[0m"
PIVOT_Y = -0.25

# LIGHTING
_L = (-0.45, 0.6, 0.66)
_n = math.sqrt(sum(v * v for v in _L))
LX, LY, LZ = (v / _n for v in _L)

DISC_TYPES = [
    (PURPLE, DARK_CENTER, 13),
    (PINK, DARK_CENTER, 8),
    (KUROMI_PURPLE, KUROMI_BLACK, 6),
    (WHITE, KUROMI_PURPLE, 7),
    (KUROMI_PINK, DARK_CENTER, 12),
    (PINK, KUROMI_PURPLE, 9),
]

TULIP_COLORS = [KUROMI_PURPLE, KUROMI_PINK, WHITE]


# ==========================================
# 3D MATHEMATICS
# ==========================================

def norm(v):
    m = math.sqrt(
        v[0] ** 2 + v[1] ** 2 + v[2] ** 2
    ) or 1.0

    return (v[0] / m, v[1] / m, v[2] / m)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def basis(axis):
    helper = (
        (0.0, 1.0, 0.0)
        if abs(axis[1]) < 0.9
        else (1.0, 0.0, 0.0)
    )

    u = norm(cross(helper, axis))
    return u, cross(axis, u)


def add(p, d, k):
    return (
        p[0] + d[0] * k,
        p[1] + d[1] * k,
        p[2] + d[2] * k
    )


# ==========================================
# CHARACTER MODELING FUNCTIONS
# ==========================================

def add_ellipsoid(pts, center, radii, pal):
    cx, cy, cz = center
    rx, ry, rz = radii

    for i in range(1, 19):
        lat = -math.pi / 2 + math.pi * i / 20

        for j in range(40):
            lon = 2 * math.pi * j / 40

            x = rx * math.cos(lat) * math.cos(lon)
            y = ry * math.sin(lat)
            z = rz * math.cos(lat) * math.sin(lon)

            n = norm((
                x / (rx * rx),
                y / (ry * ry),
                z / (rz * rz)
            ))

            pts.append((
                cx + x, cy + y, cz + z,
                n[0], n[1], n[2],
                pal, 0.0, True, None
            ))


def add_kuromi_cone(
    pts, center_x, base_y, tip_y, z, radius, pal
):
    for i in range(35):
        t = i / 35
        y = base_y + (tip_y - base_y) * t
        r = radius * (1 - t)

        for j in range(32):
            a = j * 2 * math.pi / 32

            x = center_x + r * math.cos(a)
            zz = z + r * math.sin(a)

            pts.append((
                x, y, zz,
                math.cos(a), 0.2, math.sin(a),
                pal, 0.0, True, None
            ))


def add_kuromi_arm(pts, start, end, pal):
    for i in range(18):
        t = i / 17

        center = (
            start[0] + (end[0] - start[0]) * t,
            start[1] + (end[1] - start[1]) * t,
            start[2] + (end[2] - start[2]) * t
        )

        add_ellipsoid(
            pts,
            center,
            (0.075, 0.075, 0.075),
            pal
        )


# ==========================================
# KUROMI CHARACTER
# ==========================================

def build_kuromi(pts):

    # BODY
    add_ellipsoid(
        pts,
        (0.0, -1.12, 0.05),
        (0.27, 0.36, 0.20),
        KUROMI_BLACK
    )

    # HEAD / HOOD
    add_ellipsoid(
        pts,
        (0.0, -0.62, 0.05),
        (0.39, 0.32, 0.22),
        KUROMI_BLACK
    )

    # LEFT JESTER EAR
    add_kuromi_cone(
        pts,
        -0.29, -0.52, -0.08,
        0.04, 0.14,
        KUROMI_BLACK
    )

    # RIGHT JESTER EAR
    add_kuromi_cone(
        pts,
        0.29, -0.52, -0.08,
        0.04, 0.14,
        KUROMI_BLACK
    )

    # WHITE FACE
    add_ellipsoid(
        pts,
        (0.0, -0.68, 0.235),
        (0.29, 0.235, 0.055),
        KUROMI_FACE
    )

    # EYES
    for ex in (-0.105, 0.105):
        pts.append((
            ex, -0.67, 0.294,
            0, 0, 1,
            KUROMI_BLACK, 0.0, True, "@"
        ))

    # NOSE
    pts.append((
        0.0, -0.735, 0.30,
        0, 0, 1,
        KUROMI_PINK, 0.0, True, "·"
    ))

    # PINK SKULL EMBLEM
    add_ellipsoid(
        pts,
        (0.0, -0.355, 0.245),
        (0.075, 0.055, 0.025),
        KUROMI_PINK
    )

    # SKULL EYES
    for ex in (-0.025, 0.025):
        pts.append((
            ex, -0.35, 0.276,
            0, 0, 1,
            KUROMI_BLACK, 0.0, True, "·"
        ))

    # LEFT ARM
    add_kuromi_arm(
        pts,
        (-0.22, -0.99, 0.18),
        (-0.35, -0.43, 0.30),
        KUROMI_BLACK
    )

    # RIGHT ARM
    add_kuromi_arm(
        pts,
        (0.22, -0.99, 0.18),
        (0.35, -0.43, 0.30),
        KUROMI_BLACK
    )

    # HANDS
    add_ellipsoid(
        pts,
        (-0.35, -0.42, 0.32),
        (0.085, 0.075, 0.065),
        KUROMI_FACE
    )

    add_ellipsoid(
        pts,
        (0.35, -0.42, 0.32),
        (0.085, 0.075, 0.065),
        KUROMI_FACE
    )


# ==========================================
# BOUQUET SCENE
# ==========================================

def build_scene():

    rnd = random.Random(21)
    pts = []

    neck = (0.0, -0.12, 0.0)

    C, D = (0.0, 0.12, 0.0), 0.64
    N = 10

    golden = math.pi * (3 - math.sqrt(5))
    heads = []

    for i in range(N):

        el = math.radians(
            88 - 60 * math.sqrt(i / (N - 1))
        )

        az = i * golden

        d = (
            math.cos(el) * math.cos(az),
            math.sin(el),
            math.cos(el) * math.sin(az)
        )

        pos = add(
            C, d,
            D * rnd.uniform(0.92, 1.05)
        )

        heads.append((pos, norm(d)))

    # FLOWER STEMS AND HEADS
    tulip_slots = {3, 8}
    flowers = []
    disc_i = 0

    for idx, (pos, axis) in enumerate(heads):

        base = add(pos, axis, -0.03)

        for j in range(70):

            t = j / 69

            p = (
                base[0] + (neck[0] - base[0]) * t,
                base[1] + (neck[1] - base[1]) * t,
                base[2] + (neck[2] - base[2]) * t
            )

            pts.append((
                p[0], p[1], p[2],
                axis[0], 0.0, axis[2],
                GREENS, -0.15, True, None
            ))

        if idx in tulip_slots:

            n_t = len([
                k for k in tulip_slots if k < idx
            ])

            flowers.append((
                pos, "tulip",
                TULIP_COLORS[n_t % len(TULIP_COLORS)],
                None, 0,
                0.11,
                rnd.uniform(0, 6.28)
            ))

        else:

            petals, center, n_pet = (
                DISC_TYPES[disc_i % len(DISC_TYPES)]
            )

            disc_i += 1

            flowers.append((
                pos, "disc",
                petals, center, n_pet,
                rnd.uniform(0.12, 0.14),
                rnd.uniform(0, 6.28)
            ))

    # LEAVES
    for i in range(8):

        a = (i + 0.4) / 8 * 2 * math.pi

        c, s = math.cos(a), math.sin(a)

        base = (0.26 * c, 0.30, 0.26 * s)

        d = norm((c, 0.15, s))
        side = (-s, 0.0, c)
        n = norm(cross(side, d))

        L, W = 0.30, 0.07

        for ti in range(32):

            t = ti / 31

            for wi in range(-5, 6):

                w = wi / 5
                curl = 0.025 * w * w

                p = (
                    base[0] + d[0] * L * t
                    + side[0] * W * math.sin(math.pi * t) * w
                    + n[0] * curl,

                    base[1] + d[1] * L * t
                    - 0.10 * t * t
                    + n[1] * curl,

                    base[2] + d[2] * L * t
                    + side[2] * W * math.sin(math.pi * t) * w
                    + n[2] * curl
                )

                rib = -0.25 if wi == 0 else 0.0

                pts.append((
                    p[0], p[1], p[2],
                    n[0], n[1], n[2],
                    GREENS, rib, True, None
                ))

    # BOUQUET WRAPPING
    y0, y1, r0, r1 = -0.20, 0.30, 0.06, 0.36

    k = (r1 - r0) / (y1 - y0)
    rings = 50

    for i in range(rings):

        t = i / (rings - 1)
        r = r0 + (r1 - r0) * t
        count = max(8, int(170 * r))

        for j in range(count):

            ph = (j + rnd.random()) / count * 2 * math.pi

            c, s = math.cos(ph), math.sin(ph)

            y = y0 + (y1 - y0) * t

            if t > 0.9:
                y += 0.03 * math.sin(9 * ph)

            fold = 0.3 * (
                abs(math.sin(5 * ph)) - 0.6
            )

            nn = norm((c, -k, s))

            pts.append((
                r * c, y, r * s,
                nn[0], nn[1], nn[2],
                PAPER, fold, False, None
            ))

    # WRAPPING PAPER BOTTOM
    for i in range(7):

        a = i / 7 * 2 * math.pi

        sx = 0.025 * math.cos(a)
        sz = 0.025 * math.sin(a)

        for j in range(40):

            t = j / 39

            pts.append((
                sx * (1 + 1.2 * t),
                -0.20 - 0.30 * t,
                sz * (1 + 1.2 * t),
                math.cos(a), 0.0, math.sin(a),
                GREENS, -0.1, True, None
            ))

    # RIBBON
    by = -0.12
    br = r0 + k * (by - y0) + 0.01

    for j in range(90):

        ph = j / 90 * 2 * math.pi

        for dy in (-0.012, 0.0, 0.012):

            pts.append((
                br * math.cos(ph),
                by + dy,
                br * math.sin(ph),
                math.cos(ph), 0.0, math.sin(ph),
                RIBBON, 0.0, False, None
            ))

    knot = (0.0, by, br + 0.01)

    for side in (-1, 1):

        for j in range(70):

            a = j / 70 * 2 * math.pi

            lx = side * (
                0.07 + 0.07 * math.cos(a)
            )

            ly = (
                0.04 * math.sin(a)
                + 0.02 * (0.07 + 0.07 * math.cos(a)) / 0.14
            )

            for fill in (1.0, 0.7):

                pts.append((
                    knot[0] + lx * fill,
                    knot[1] + ly * fill,
                    knot[2] + 0.01,
                    side * 0.3, 0.2, 0.93,
                    RIBBON, 0.1, True, None
                ))

        for j in range(30):

            t = j / 29

            pts.append((
                knot[0] + side * 0.06 * t,
                knot[1] - 0.15 * t,
                knot[2] + 0.015,
                side * 0.2, 0.0, 0.98,
                RIBBON,
                -0.05 + 0.05 * math.sin(t * 9),
                True, None
            ))

    for dx in (-0.01, 0.0, 0.01):

        pts.append((
            dx, by, knot[2] + 0.02,
            0, 0, 1,
            RIBBON, 0.2, True, "@"
        ))

    # ADD KUROMI
    build_kuromi(pts)

    # FLOATING PARTICLES
    babies = []

    for _ in range(90):

        a = rnd.random() * 2 * math.pi
        el = rnd.uniform(0.3, 1.4)
        rr = rnd.uniform(0.40, 0.58)

        babies.append((
            rr * math.cos(a) * math.cos(el),
            C[1] + rr * math.sin(el),
            rr * math.sin(a) * math.cos(el),
            rnd.uniform(0, 6.28)
        ))

    # SPARKLES
    sparkles = []

    for _ in range(30):

        a = rnd.random() * 2 * math.pi
        rr = rnd.uniform(0.75, 0.95)

        sparkles.append((
            rr * math.cos(a),
            rnd.uniform(-0.3, 1.0),
            rr * math.sin(a),
            rnd.uniform(0, 6.28),
            rnd.uniform(1.5, 4.0)
        ))

    return pts, flowers, babies, sparkles


# ==========================================
# FLOATING HEARTS
# ==========================================

def update_hearts(hearts, dt):

    while len(hearts) < NUM_HEARTS:

        hearts.append([
            random.random(),
            1.0 + random.random(),
            random.uniform(0.03, 0.08),
            random.uniform(0, 6.28),
            random.choice(HEART_COLORS)
        ])

    for h in hearts:

        h[1] -= h[2] * dt

        if h[1] < 0:

            h[0] = random.random()
            h[1] = 1.0
            h[4] = random.choice(HEART_COLORS)


# ==========================================
# 3D RENDERING
# ==========================================

def render(scene, t, cols, rows, hearts):

    pts, flowers, babies, sparkles = scene

    chars = [[" "] * cols for _ in range(rows)]
    colors = [[0] * cols for _ in range(rows)]

    zbuf = [
        [-1e9] * cols
        for _ in range(rows)
    ]

    view_rows = rows - 2

    scale = max(
        1.0,
        min(
            (view_rows - 3) / 2.65,
            (cols - 2) / 2.7
        )
    )

    sx_scale = scale * 2.0

    cx = cols / 2
    cy = 1 + 0.45 * scale

    ang = t * SPIN_SPEED

    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(TILT), math.sin(TILT)

    def project(x, y, z):

        xr = x * ca - z * sa
        zr = x * sa + z * ca

        yp = y - PIVOT_Y

        yt = yp * ct - zr * st
        zt = yp * st + zr * ct

        f = CAM_DIST / (CAM_DIST - zt)

        return (
            int(cx + xr * f * sx_scale),
            int(cy - yt * f * scale),
            zt
        )

    def project_f(x, y, z):

        xr = x * ca - z * sa
        zr = x * sa + z * ca

        yp = y - PIVOT_Y

        yt = yp * ct - zr * st
        zt = yp * st + zr * ct

        f = CAM_DIST / (CAM_DIST - zt)

        return (
            cx + xr * f * sx_scale,
            cy - yt * f * scale,
            zt,
            f
        )

    def plot(col, row, z, ch, color):

        if (
            0 <= row < view_rows
            and 0 <= col < cols
            and z > zbuf[row][col]
        ):

            zbuf[row][col] = z
            chars[row][col] = ch
            colors[row][col] = color

    # HEARTS
    for x, y, _, phase, color in hearts:

        col = int(
            (x + 0.015 * math.sin(t * 1.2 + phase))
            * cols
        ) % cols

        plot(
            col,
            int(y * view_rows),
            -50,
            "♥",
            color
        )

    # 3D POINTS
    for (
        x, y, z, nx, ny, nz,
        pal, tone, two_sided, override
    ) in pts:

        col, row, zt = project(x, y, z)

        nxr = nx * ca - nz * sa
        nzr = nx * sa + nz * ca

        nyt = ny * ct - nzr * st
        nzt = ny * st + nzr * ct

        dot = (
            nxr * LX
            + nyt * LY
            + nzt * LZ
        )

        if two_sided and dot < 0:
            dot = -dot * 0.55

        b = 0.25 + 0.75 * max(0.0, dot) + tone

        b = min(0.999, max(0.0, b))

        if override == "P":

            ch = PETAL_SHADE[
                int(b * len(PETAL_SHADE))
            ]

        else:

            ch = override or SHADE[
                int(b * len(SHADE))
            ]

        plot(
            col,
            row,
            zt,
            ch,
            pal[int(b * len(pal))]
        )

    # FLOWERS
    for (
        (x, y, z), kind, pal,
        cpal, n_pet, R, seed
    ) in flowers:

        fx, fy, zt, f = project_f(x, y, z)

        rx = R * f * sx_scale
        ry = R * f * scale

        dim = -0.4 * (
            1 - min(
                1.0,
                max(0.0, (zt + 0.6) / 1.2)
            )
        )

        rot = seed + ang * 0.7

        for row in range(
            int(fy - ry) - 1,
            int(fy + ry) + 2
        ):

            dy = (row + 0.5 - fy) / ry

            for col in range(
                int(fx - rx) - 1,
                int(fx + rx) + 2
            ):

                dx = (col + 0.5 - fx) / rx

                if kind == "disc":

                    s = math.sqrt(dx * dx + dy * dy)

                    if s > 1.0:
                        continue

                    if s < 0.3:

                        b = (
                            0.55 - 0.35 * dx
                            - 0.35 * dy + dim
                        )

                        b = min(0.999, max(0.0, b))

                        plot(
                            col, row, zt + 0.06,
                            "@" if s < 0.17 else "o",
                            cpal[int(b * len(cpal))]
                        )

                        continue

                    ph = math.atan2(dy, dx)

                    reach = (
                        0.32 + 0.68
                        * abs(
                            math.cos(
                                n_pet * (ph + rot) / 2
                            )
                        ) ** 0.7
                    )

                    if s > reach:
                        continue

                    edge = (
                        -0.22
                        if s > reach - 0.14
                        else 0.0
                    )

                    b = (
                        0.62 - 0.22 * dx
                        - 0.28 * dy + 0.12 * s
                        + edge + dim
                    )

                    b = min(0.999, max(0.0, b))

                    plot(
                        col, row,
                        zt + 0.04 * (1 - s),
                        PETAL_SHADE[
                            int(b * len(PETAL_SHADE))
                        ],
                        pal[int(b * len(pal))]
                    )

                else:

                    v = (1 - dy) / 2

                    if v < 0 or v > 1:
                        continue

                    hw = 0.62 * math.sin(
                        math.pi * 0.5
                        * min(1.0, v * 1.5 + 0.05)
                    )

                    if hw <= 0 or abs(dx) > hw:
                        continue

                    xn = dx / hw

                    if (
                        v > 0.72
                        + 0.28 * math.cos(
                            1.5 * math.pi * xn
                        ) ** 2
                    ):
                        continue

                    seam = (
                        -0.25
                        if abs(abs(xn) - 0.33) < 0.12
                        and v > 0.3
                        else 0.0
                    )

                    b = (
                        0.55 - 0.3 * xn
                        + 0.1 * v + seam + dim
                    )

                    b = min(0.999, max(0.0, b))

                    plot(
                        col, row, zt + 0.03,
                        PETAL_SHADE[
                            int(b * len(PETAL_SHADE))
                        ],
                        pal[int(b * len(pal))]
                    )

    # FLOATING PARTICLES
    for x, y, z, phase in babies:

        col, row, zt = project(x, y, z)

        star = math.sin(t * 2 + phase) > 0.6

        plot(
            col, row, zt + 0.02,
            "*" if star else "·",
            231 if star else 255
        )

    # SPARKLES
    for x, y, z, phase, speed in sparkles:

        col, row, zt = project(x, y, z)

        tw = math.sin(t * speed + phase)

        if tw > 0.85:
            plot(col, row, zt, "*", 231)

        elif tw > 0.4:
            plot(col, row, zt, "+", 225)

        elif tw > 0.0:
            plot(col, row, zt, "·", 218)

    # MESSAGE
    mrow = rows - 2

    start = max(
        0,
        (cols - len(MESSAGE)) // 2
    )

    shift = int(t * 6)

    for i, ch in enumerate(MESSAGE):

        if start + i < cols:

            chars[mrow][start + i] = ch

            colors[mrow][start + i] = (
                MSG_COLORS[
                    (i + shift) % len(MSG_COLORS)
                ]
            )

    # NO OWNER WATERMARK

    # BUILD TERMINAL OUTPUT
    lines = []

    for r in range(rows):

        rc = chars[r]
        rcol = colors[r]

        last = -1
        parts = []

        for c in range(cols):

            ch = rc[c]

            if ch != " " and rcol[c] != last:

                last = rcol[c]

                parts.append(
                    f"\033[38;5;{last}m"
                )

            parts.append(ch)

        lines.append("".join(parts))

    return "\033[H" + "\n".join(lines) + RESET


# ==========================================
# MAIN ANIMATION
# ==========================================

def main():

    if os.name == "nt":
        os.system("")

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    scene = build_scene()

    hearts = []

    sys.stdout.write(
        "\033[?25l\033[2J"
    )

    start = last = time.perf_counter()
    last_size = None

    try:

        while True:

            now = time.perf_counter()

            dt = now - last
            last = now

            size = shutil.get_terminal_size(
                (80, 30)
            )

            cols = max(20, size.columns - 1)
            rows = max(12, size.lines - 1)

            if (cols, rows) != last_size:

                sys.stdout.write("\033[2J")
                last_size = (cols, rows)

            update_hearts(hearts, dt)

            sys.stdout.write(
                render(
                    scene,
                    now - start,
                    cols,
                    rows,
                    hearts
                )
            )

            sys.stdout.flush()

            wait = (
                1 / FPS
                - (time.perf_counter() - now)
            )

            if wait > 0:
                time.sleep(wait)

    except KeyboardInterrupt:
        pass

    finally:

        sys.stdout.write(
            RESET + "\033[?25h\033[2J\033[H"
        )

        print(
            "\033[38;5;205m♥\033[0m"
        )


if __name__ == "__main__":
    main()
