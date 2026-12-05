import math
import time
import random
import colorsys
import numpy as np

COLOR_PALETTES = {
    "classic": [(9, 1, 47), (4, 4, 73), (0, 7, 100), (12, 44, 138), (24, 82, 177),
                (57, 125, 209), (134, 181, 229), (211, 236, 248), (241, 233, 191),
                (248, 201, 95), (255, 170, 0), (204, 128, 0), (153, 87, 0), (106, 52, 3)],
    "fire": [(0, 0, 0), (128, 0, 0), (255, 69, 0), (255, 200, 0), (255, 255, 240)],
    "ocean": [(2, 10, 30), (0, 60, 120), (0, 160, 200), (120, 230, 240), (240, 255, 255)],
    "neon": [(10, 0, 25), (140, 0, 255), (255, 0, 140), (0, 255, 220), (255, 255, 255)],
    "grayscale": [(0, 0, 0), (255, 255, 255)],
    "gold": [(15, 10, 5), (120, 75, 15), (230, 175, 45), (255, 240, 180)],
}

def build_palette_lut(palette="classic", size=256):
    if isinstance(palette, str):
        if palette.lower() == "random":
            stops = random.choice(list(COLOR_PALETTES.values()))
        else:
            stops = COLOR_PALETTES.get(palette.lower(), COLOR_PALETTES["classic"])
    elif isinstance(palette, (list, tuple)) and len(palette) >= 2:
        stops = palette
    else:
        stops = COLOR_PALETTES["classic"]

    stops = np.array(stops, dtype=np.float32)
    x_stops = np.linspace(0, 1, len(stops))
    x_lut = np.linspace(0, 1, size)

    lut = np.zeros((size, 3), dtype=np.uint8)
    for ch in range(3):
        lut[:, ch] = np.interp(x_lut, x_stops, stops[:, ch]).astype(np.uint8)
    return lut

def _generate_random_art_palette(rng, style="mondrian"):
    """
    Generates a harmonious random palette using HSV color relationships
    (triadic / split-complementary) so colors stay bold and balanced.
    """
    base_hue = rng.random()
    # Triadic / split-complementary hue offsets
    hues = [
        base_hue,
        (base_hue + rng.uniform(0.28, 0.38)) % 1.0,
        (base_hue + rng.uniform(0.62, 0.72)) % 1.0,
    ]
    if rng.random() < 0.45:
        hues.append((base_hue + 0.5) % 1.0)

    def hsv_rgba(h, s, v, a=255):
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        return (int(r * 255), int(g * 255), int(b * 255), a)

    dark_mode = rng.random() < 0.25  # Occasionally generate a dark-canvas variant

    if style == "mondrian":
        bg = (
            (rng.randint(20, 35), rng.randint(20, 35), rng.randint(25, 40), 255)
            if dark_mode
            else (rng.randint(238, 250), rng.randint(235, 248), rng.randint(228, 245), 255)
        )
        line_col = (
            (235, 235, 230, 255)
            if dark_mode
            else (rng.randint(10, 25), rng.randint(10, 25), rng.randint(12, 28), 255)
        )
        fills = [
            hsv_rgba(h, rng.uniform(0.68, 0.92), rng.uniform(0.75, 0.95), 255)
            for h in hues
        ]
        return {"bg": bg, "lines": [line_col], "fills": fills}

    else:  # kandinsky
        bg = (
            (rng.randint(14, 28), rng.randint(18, 34), rng.randint(28, 48), 255)
            if dark_mode
            else (rng.randint(232, 246), rng.randint(225, 240), rng.randint(208, 226), 255)
        )
        ink = (235, 232, 220, 215) if dark_mode else (20, 20, 25, 245)
        colors = [
            hsv_rgba(h, rng.uniform(0.60, 0.90), rng.uniform(0.72, 0.95), 215)
            for h in hues
        ]
        # Add extra tonal accents (warm/cool variations)
        colors.append(hsv_rgba((base_hue + 0.12) % 1.0, 0.75, 0.90, 210))
        colors.append(ink)
        return {"bg": bg, "ink": ink, "colors": colors}

POLLOCK_PALETTES = {
    "autumn_rhythm": {
        "bg": (214, 198, 170, 255),      # Raw unprimed linen canvas
        "layers": [
            (22, 20, 18, 245),           # Deep enamel black (structural skeleton)
            (92, 62, 38, 235),           # Raw umber / brown
            (188, 148, 86, 230),         # Warm ochre / tan
            (58, 118, 116, 225),         # Muted teal accent
            (244, 240, 230, 245),        # Titanium white top highlights
        ],
    },
    "blue_poles": {
        "bg": (222, 214, 196, 255),      # Warm off-white ground
        "layers": [
            (18, 22, 32, 245),           # Black
            (24, 58, 128, 240),          # Prussian / cobalt blue poles & skeins
            (212, 112, 34, 235),         # Burnt orange
            (238, 196, 48, 230),         # Cadmium yellow
            (178, 184, 190, 225),        # Aluminum silver-gray
            (246, 244, 238, 245),        # White highlights
        ],
    },
    "convergence": {
        "bg": (235, 230, 220, 255),
        "layers": [
            (16, 16, 18, 245),           # Black web
            (205, 38, 34, 240),          # Vermilion red
            (242, 198, 28, 235),         # Bright yellow
            (28, 72, 162, 235),          # Cobalt blue
            (248, 246, 242, 245),        # White splatter
        ],
    },
    "lavender_mist": {
        "bg": (218, 210, 202, 255),
        "layers": [
            (28, 26, 30, 240),           # Charcoal black
            (152, 134, 146, 230),        # Dusty lavender-gray
            (196, 164, 136, 225),        # Warm sand / peach
            (112, 122, 132, 225),        # Slate silver
            (245, 242, 236, 240),        # Soft white mist
        ],
    },
}

def pollock_composition(
    width,
    height,
    state,
    palette="autumn_rhythm",
    num_gestures=38,
    steps_per_gesture=65,
    step_delay=0.06,
    seed=None,
    canvas_filter=True,
    filter_strength=0.18,
):
    """
    Simulates Jackson Pollock's drip/action painting technique in mode='vector'.
    Uses damped harmonic/Lissajous arm kinematics where stroke width and splatter
    droplets respond physically to brush speed and curvature.
    """
    rng = random.Random(seed)
    pal_name = palette.lower()

    if pal_name == "random":
        if rng.random() < 0.65:
            pal = rng.choice(list(POLLOCK_PALETTES.values()))
        else:
            raw = _generate_random_art_palette(rng, style="kandinsky")
            pal = {"bg": raw["bg"], "layers": raw["colors"]}
    else:
        pal = POLLOCK_PALETTES.get(pal_name, POLLOCK_PALETTES["autumn_rhythm"])

    bg_col = pal["bg"]
    layers = pal["layers"]
    min_dim = min(width, height)
    scale = min_dim / 720.0

    # Step 1: Paint raw canvas background
    step = 1
    total_steps = num_gestures + 2 + (CANVAS_FILTER_STEPS if canvas_filter else 0)
    yield [("rect", 0, 0, width, height, bg_col)], {
        "step": step,
        "progress": step / total_steps,
    }
    if step_delay > 0:
        time.sleep(step_delay)

    # Distribute gestures from dark structural bottom layers to bright top highlights
    gesture_colors = []
    for g in range(num_gestures):
        layer_frac = g / max(1, num_gestures - 1)
        base_idx = min(len(layers) - 1, int(layer_frac * len(layers)))
        # Allow slight overlap between adjacent layers for organic interweaving
        jitter_idx = max(0, min(len(layers) - 1, base_idx + rng.choice([-1, 0, 0, 1])))
        gesture_colors.append(layers[jitter_idx])

    # Step 2: Simulate rhythmic sweeping paint skeins + droplets
    for g_idx, col in enumerate(gesture_colors):
        cmds = []

        # Anchor each gesture so paint reaches all-over across the edges too
        cx = rng.uniform(-width * 0.05, width * 1.05)
        cy = rng.uniform(-height * 0.05, height * 1.05)

        # Coupled pendulum / sweeping arm frequencies
        ax = rng.uniform(min_dim * 0.14, min_dim * 0.48)
        ay = rng.uniform(min_dim * 0.14, min_dim * 0.48)
        fx = rng.uniform(1.1, 3.4)
        fy = rng.uniform(1.1, 3.4)
        px = rng.uniform(0, 2 * math.pi)
        py = rng.uniform(0, 2 * math.pi)

        # Drift vector (walking along the canvas while swinging the brush)
        drift_x = rng.uniform(-width * 0.35, width * 0.35)
        drift_y = rng.uniform(-height * 0.35, height * 0.35)
        damping = rng.uniform(0.15, 0.55)

        # Slightly heavier paint flow in early structural layers; finer webs on top
        is_top_layer = g_idx > num_gestures * 0.72
        base_flow = rng.uniform(1.4, 2.8) * scale if is_top_layer else rng.uniform(2.2, 4.4) * scale

        def sample_point(t):
            decay = math.exp(-damping * t)
            x = cx + drift_x * t + ax * decay * math.sin(fx * t * math.pi + px)
            y = cy + drift_y * t + ay * decay * math.cos(fy * t * math.pi + py)
            return x, y

        prev_x, prev_y = sample_point(0.0)
        prev_vx, prev_vy = 0.0, 0.0

        for s in range(1, steps_per_gesture + 1):
            t = s / steps_per_gesture
            x, y = sample_point(t)
            vx = x - prev_x
            vy = y - prev_y
            speed = math.hypot(vx, vy)

            # Inverse-velocity thickness: slow turns pool thick; fast arcs stretch thin
            norm_speed = speed / max(1.0, 14.0 * scale)
            thickness = max(0.8 * scale, min(11.0 * scale, base_flow / (0.35 + norm_speed)))

            # Slight tonal variation along the poured stream
            shade_f = rng.uniform(-0.08, 0.08)
            stroke_col = _shade(col, shade_f, col[3])

            cmds.append(("line", prev_x, prev_y, x, y, thickness, stroke_col))

            # Paint puddle when the brush slows down at a sharp turn
            if norm_speed < 0.28 and rng.random() < 0.32:
                pool_r = thickness * rng.uniform(1.1, 2.1)
                cmds.append(("circle", x, y, pool_r, stroke_col))

            # Centrifugal droplets flung off during rapid changes in velocity
            accel = math.hypot(vx - prev_vx, vy - prev_vy)
            if accel > 1.2 * scale and rng.random() < 0.45:
                n_drops = rng.randint(1, 4)
                for _ in range(n_drops):
                    throw = rng.uniform(1.5, 14.0) * scale
                    ang = math.atan2(vy, vx) + rng.uniform(-0.9, 0.9)
                    dx = x + math.cos(ang) * throw + rng.uniform(-6, 6) * scale
                    dy = y + math.sin(ang) * throw + rng.uniform(-6, 6) * scale
                    drop_r = rng.uniform(0.7, 2.6) * scale
                    cmds.append(("circle", dx, dy, drop_r, stroke_col))

            prev_x, prev_y = x, y
            prev_vx, prev_vy = vx, vy

        # Fine mist splatter cluster around each gesture
        for _ in range(rng.randint(8, 20)):
            mx = prev_x + rng.gauss(0, min_dim * 0.08)
            my = prev_y + rng.gauss(0, min_dim * 0.08)
            mr = rng.uniform(0.6, 2.0) * scale
            cmds.append(("circle", mx, my, mr, col))

        step += 1
        yield cmds, {"step": step, "progress": step / total_steps}
        if step_delay > 0:
            time.sleep(step_delay)

    # Step 3: Subtle canvas weave & fine mist texture
    if canvas_filter:
        regions = [(0, 0, width, height, bg_col, 0.0, 0.35)]
        for c in layers:
            regions.append((0, 0, width, height, c, rng.uniform(0, math.pi), 0.05))
        batches = build_canvas_paint_filter(
            rng, width, height, regions,
            strength=filter_strength, angle_jitter=0.4,
            max_stroke_len=60,
        )
        for batch in batches:
            step += 1
            yield batch, {"step": step, "progress": min(1.0, step / total_steps)}
            if step_delay > 0:
                time.sleep(step_delay * 0.5)

MONDRIAN_PALETTES = {
    "classic": {
        "bg": (245, 245, 240, 255),
        "lines": [(15, 15, 15, 255)],
        "fills": [
            (218, 35, 35, 255),   # Primary Red
            (25, 65, 165, 255),   # Primary Blue
            (242, 200, 25, 255),  # Primary Yellow
        ],
    },
    "rbyk": {
        "bg": (245, 245, 240, 255),
        "lines": [(15, 15, 15, 255)],
        "fills": [
            (218, 35, 35, 255),   # Primary Red
            (25, 65, 165, 255),   # Primary Blue
            (242, 200, 25, 255),  # Primary Yellow
            (14, 18, 25, 255),    # Black
        ],
    },
    "boogie_woogie": {
        "bg": (246, 244, 236, 255),
        "lines": [
            (242, 200, 25, 255),  # Yellow grid streets
            (218, 35, 35, 255),   # Red accents
            (25, 65, 165, 255),   # Blue accents
        ],
        "fills": [
            (218, 35, 35, 255),
            (25, 65, 165, 255),
            (242, 200, 25, 255),
            (235, 235, 230, 255), # Light gray blocks
        ],
    },
    "muted": {
        "bg": (238, 233, 222, 255),
        "lines": [(35, 35, 38, 255)],
        "fills": [
            (175, 65, 55, 255),   # Terracotta
            (60, 95, 130, 255),   # Slate Blue
            (215, 175, 75, 255),  # Ochre
        ],
    },
    "grayscale": {
        "bg": (242, 242, 242, 255),
        "lines": [(15, 15, 15, 255)],
        "fills": [
            (60, 60, 60, 255),
            (130, 130, 130, 255),
            (195, 195, 195, 255),
        ],
    },
}

# ---------------------------------------------------------------------------
# Paint-stroke finishing filter (vector mode)
# ---------------------------------------------------------------------------
CANVAS_FILTER_STEPS = 2   # [strokes_a, strokes_b]

def _shade(col, f, alpha):
    """Mix `col` toward white (f > 0) or black (f < 0) and set the alpha."""
    r, g, b = col[0], col[1], col[2]
    t = 255 if f >= 0 else 0
    k = abs(f)
    return (
        int(r + (t - r) * k),
        int(g + (t - g) * k),
        int(b + (t - b) * k),
        max(0, min(255, int(alpha))),
    )

def build_canvas_paint_filter(
    rng, width, height, regions, strength=0.6, angle_jitter=0.15,
    max_stroke_len=220,
):
    """
    Builds 'line' draw commands for oil-paint brush strokes.
    Canvas weave texture is handled via a JPEG overlay in DFItemAlgorithm.
    """
    strength = max(0.0, min(1.0, strength))
    scale = min(width, height) / 720.0
    batches = [[] for _ in range(CANVAS_FILTER_STEPS)]
    if strength <= 0:
        return batches

    # --- 1. Paint strokes -------------------------------------------------
    for x0, y0, x1, y1, col, angle, *rest in regions:
        weight = rest[0] if rest else 1.0
        rw, rh = x1 - x0, y1 - y0
        if rw < 4 or rh < 4:
            continue

        n = int(rw * rh / (900.0 * scale * scale) * strength * weight)
        if weight >= 1.0:
            n = max(1, n)

        for _ in range(n):
            a = angle + rng.uniform(-angle_jitter, angle_jitter)
            dx, dy = math.cos(a), math.sin(a)
            nx, ny = -dy, dx

            span = abs(dx) * rw + abs(dy) * rh
            perp = abs(dy) * rw + abs(dx) * rh
            length = min(rng.uniform(0.35, 0.95) * span, max_stroke_len * scale)
            bw = min(rng.uniform(4, 10) * scale, perp * 0.9)

            cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)

            ok = False
            for _try in range(6):
                sx, sy = cx - dx * length / 2, cy - dy * length / 2
                ex, ey = cx + dx * length / 2, cy + dy * length / 2
                if x0 <= sx <= x1 and x0 <= ex <= x1 and y0 <= sy <= y1 and y0 <= ey <= y1:
                    ok = True
                    break
                length *= 0.75
            if not ok or length < 6:
                continue

            nb = rng.randint(3, 6)
            out = batches[0] if rng.random() < 0.5 else batches[1]
            for i in range(nb):
                off = (i / max(1, nb - 1) - 0.5) * bw + rng.uniform(-0.6, 0.6)
                s_shift = rng.uniform(0.0, 0.08) * length
                e_shift = rng.uniform(0.0, 0.08) * length
                bx1 = sx + dx * s_shift + nx * off
                by1 = sy + dy * s_shift + ny * off
                bx2 = ex - dx * e_shift + nx * off
                by2 = ey - dy * e_shift + ny * off
                f = rng.uniform(0.10, 0.35) * (1 if rng.random() < 0.5 else -1)
                alpha = rng.uniform(25, 80) * strength
                thick = rng.uniform(1.0, 2.2) * max(1.0, scale)
                out.append(("line", bx1, by1, bx2, by2, thick, _shade(col, f, alpha)))

    return batches

def mondrian_composition(
    width,
    height,
    state,
    palette="classic",
    max_depth=4,
    split_prob=0.78,
    line_thickness=10,
    color_prob=0.28,
    step_delay=0.35,
    seed=None,
    canvas_filter=True,
    filter_strength=0.3,
    canvas_pitch=12,
    boogie_woogie_squares=None,
    nested_squares=None,
):
    """
    Generates an authentic Piet Mondrian Neoplastic composition using:
    - Borderless canvas edges & golden-ratio/harmonic subdivisions
    - Area-balanced primary colors
    - Optional Boogie Woogie street tiles embedded inside grid lines & junctions
    - Optional nested inner squares inside large colored blocks
    """
    rng = random.Random(seed)
    pal_name = palette.lower()

    if pal_name == "random":
        if rng.random() < 0.5:
            pal = rng.choice(list(MONDRIAN_PALETTES.values()))
        else:
            pal = _generate_random_art_palette(rng, style="mondrian")
    else:
        pal = MONDRIAN_PALETTES.get(pal_name, MONDRIAN_PALETTES["classic"])

    is_boogie = (pal_name == "boogie_woogie")
    if boogie_woogie_squares is None:
        boogie_woogie_squares = is_boogie
    if nested_squares is None:
        nested_squares = is_boogie

    # Thicker grid streets in Boogie Woogie mode so embedded squares read clearly
    if is_boogie and line_thickness < 14:
        line_thickness = max(14, min(width, height) // 48)

    bg_col = pal["bg"]
    line_cols = pal["lines"]
    fill_cols = pal["fills"]

    half_line = max(1, line_thickness // 2)
    min_size = max(line_thickness * 4, min(width, height) // 10)
    harmonic_ratios = [0.236, 0.333, 0.382, 0.5, 0.618, 0.667, 0.764]

    def pick_line_color():
        # Keep streets solid yellow in Boogie Woogie; Step 2.5 stamps the accent tiles
        if is_boogie:
            return line_cols[0]
        return rng.choice(line_cols)

    # Step 1: Borderless off-white canvas
    init_cmds = [("rect", 0, 0, width, height, bg_col)]
    step = 1
    yield init_cmds, {"step": step, "progress": 0.08}
    if step_delay > 0:
        time.sleep(step_delay)

    rects = [(0, 0, width, height, 0)]
    final_rects = []
    bars = []

    # Step 2: Harmonic recursive subdivision
    while rects:
        next_rects = []
        cmds = []

        for x0, y0, x1, y1, depth in rects:
            w = x1 - x0
            h = y1 - y0
            can_split_x = w >= min_size * 2
            can_split_y = h >= min_size * 2

            prob = 1.0 if depth < 2 else split_prob * (0.85 ** (depth - 1))
            should_split = depth < max_depth and (can_split_x or can_split_y) and (rng.random() < prob)

            if not should_split:
                final_rects.append((x0, y0, x1, y1))
                continue

            if can_split_x and can_split_y:
                aspect = w / max(1.0, h)
                if aspect > 1.25:
                    split_vertical = True
                elif aspect < 0.8:
                    split_vertical = False
                else:
                    split_vertical = rng.random() < 0.5
            else:
                split_vertical = can_split_x

            line_col = pick_line_color()
            ratio = rng.choice(harmonic_ratios) + rng.uniform(-0.02, 0.02)

            if split_vertical:
                split_x = int(x0 + w * ratio)
                split_x = max(int(x0 + min_size), min(int(x1 - min_size), split_x))
                cmds.append(("rect", split_x - half_line, y0, line_thickness, h, line_col))
                next_rects.append((x0, y0, split_x - half_line, y1, depth + 1))
                next_rects.append((split_x + half_line, y0, x1, y1, depth + 1))
            else:
                split_y = int(y0 + h * ratio)
                split_y = max(int(y0 + min_size), min(int(y1 - min_size), split_y))
                cmds.append(("rect", x0, split_y - half_line, w, line_thickness, line_col))
                next_rects.append((x0, y0, x1, split_y - half_line, depth + 1))
                next_rects.append((x0, split_y + half_line, x1, y1, depth + 1))

        rects = next_rects
        if cmds:
            bars.extend(cmds)
            step += 1
            progress = min(0.5, 0.08 + 0.42 * (step / (max_depth + 1)))
            yield cmds, {"step": step, "progress": progress}
            if step_delay > 0:
                time.sleep(step_delay)

    # Step 2.5: Tiny colored squares embedded inside grid lines & junctions
    if boogie_woogie_squares and bars:
        street_accents = [c for c in fill_cols if c != line_cols[0]]
        if bg_col not in street_accents:
            street_accents.append(bg_col)

        tile_cmds = []
        horiz_bars = []
        vert_bars = []

        for _, bx, by, bw, bh, bcol in list(bars):
            is_vertical = bh > bw
            if is_vertical:
                vert_bars.append((bx, by, bw, bh))
                size = bw
                pos = by + rng.uniform(0, size * 1.5)
                while pos + size <= by + bh:
                    if rng.random() < 0.42:
                        col = rng.choice(street_accents)
                        tile_cmds.append(("rect", bx, pos, size, size, col))
                        bars.append(("rect", bx, pos, size, size, col))
                    pos += size * rng.choice([1.2, 2.0, 2.5, 3.2])
            else:
                horiz_bars.append((bx, by, bw, bh))
                size = bh
                pos = bx + rng.uniform(0, size * 1.5)
                while pos + size <= bx + bw:
                    if rng.random() < 0.42:
                        col = rng.choice(street_accents)
                        tile_cmds.append(("rect", pos, by, size, size, col))
                        bars.append(("rect", pos, by, size, size, col))
                    pos += size * rng.choice([1.2, 2.0, 2.5, 3.2])

        # Highlight street intersections
        for hx, hy, hw, hh in horiz_bars:
            for vx, vy, vw, vh in vert_bars:
                if hx <= vx <= hx + hw and vy <= hy <= vy + vh:
                    if rng.random() < 0.85:
                        col = rng.choice(street_accents[:3])
                        tile_cmds.append(("rect", vx, hy, vw, hh, col))
                        bars.append(("rect", vx, hy, vw, hh, col))

        if tile_cmds:
            rng.shuffle(tile_cmds)
            chunk_size = max(1, len(tile_cmds) // 3)
            for i in range(0, len(tile_cmds), chunk_size):
                step += 1
                yield tile_cmds[i:i + chunk_size], {"step": step, "progress": 0.58}
                if step_delay > 0:
                    time.sleep(step_delay * 0.65)

    # Step 3: Area-balanced color assignment + Nested inner squares
    sorted_rects = sorted(final_rects, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]), reverse=True)
    total_area = width * height

    def are_adjacent(r1, r2):
        tol = line_thickness + 2
        x_overlap = min(r1[2], r2[2]) - max(r1[0], r2[0]) > 0
        y_overlap = min(r1[3], r2[3]) - max(r1[1], r2[1]) > 0
        horiz_touch = abs(r1[2] - r2[0]) <= tol or abs(r2[2] - r1[0]) <= tol
        vert_touch = abs(r1[3] - r2[1]) <= tol or abs(r2[3] - r1[1]) <= tol
        return (x_overlap and vert_touch) or (y_overlap and horiz_touch)

    selected = []
    colored_area = 0.0
    max_colored_area = total_area * min(0.45, max(0.24, color_prob))

    anchor_idx = 0 if (len(sorted_rects) == 1 or rng.random() < 0.7) else 1
    anchor_rect = sorted_rects[anchor_idx]
    selected.append((anchor_rect, fill_cols[0]))
    colored_area += (anchor_rect[2] - anchor_rect[0]) * (anchor_rect[3] - anchor_rect[1])

    remaining = [r for i, r in enumerate(sorted_rects) if i != anchor_idx]
    rng.shuffle(remaining)

    color_idx = 1
    for r in remaining:
        r_area = (r[2] - r[0]) * (r[3] - r[1])
        must_include = color_idx < len(fill_cols)
        if not must_include and (colored_area + r_area > max_colored_area or rng.random() > color_prob):
            continue

        cand_col = fill_cols[color_idx % len(fill_cols)]
        if any(col == cand_col and are_adjacent(r, prev_r) for prev_r, col in selected):
            alt_cols = [c for c in fill_cols if not any(col == c and are_adjacent(r, prev_r) for prev_r, col in selected)]
            if not alt_cols:
                continue
            cand_col = rng.choice(alt_cols)

        selected.append((r, cand_col))
        colored_area += r_area
        color_idx += 1

    total_fill = max(1, len(selected))
    fill_span = 0.3 if canvas_filter else 0.4
    fill_by_rect = {}
    nested_regions = []  # Track inner boxes for canvas paint filter

    for idx, ((x0, y0, x1, y1), col) in enumerate(selected):
        fill_by_rect[(x0, y0, x1, y1)] = col
        rw, rh = x1 - x0, y1 - y0
        cmds = [("rect", x0, y0, rw, rh, col)]

        # Add 1–2 concentric nested squares inside large colored blocks
        min_side = min(rw, rh)
        if nested_squares and min_side >= line_thickness * 4.5 and rng.random() < 0.75:
            inner_palette = [c for c in (fill_cols + [bg_col]) if c != col]
            if inner_palette:
                # Layer 1: thick architectural frame around a contrasting inner square
                margin_1 = max(line_thickness * 1.1, min_side * rng.uniform(0.20, 0.28))
                ix0, iy0 = x0 + margin_1, y0 + margin_1
                iw, ih = rw - 2 * margin_1, rh - 2 * margin_1
                if iw >= line_thickness * 1.5 and ih >= line_thickness * 1.5:
                    col_1 = rng.choice(inner_palette)
                    cmds.append(("rect", ix0, iy0, iw, ih, col_1))
                    nested_regions.append((ix0, iy0, ix0 + iw, iy0 + ih, col_1))

                    # Layer 2: optional small core square inside very large blocks
                    if min(iw, ih) >= line_thickness * 3.2 and rng.random() < 0.55:
                        core_palette = [c for c in (fill_cols + [bg_col]) if c != col_1]
                        if core_palette:
                            margin_2 = max(line_thickness * 0.85, min(iw, ih) * rng.uniform(0.24, 0.32))
                            cx0, cy0 = ix0 + margin_2, iy0 + margin_2
                            cw, ch = iw - 2 * margin_2, ih - 2 * margin_2
                            if cw >= line_thickness * 0.8 and ch >= line_thickness * 0.8:
                                col_2 = rng.choice(core_palette)
                                cmds.append(("rect", cx0, cy0, cw, ch, col_2))
                                nested_regions.append((cx0, cy0, cx0 + cw, cy0 + ch, col_2))

        step += 1
        progress = 0.6 + fill_span * ((idx + 1) / total_fill)
        yield cmds, {"step": step, "progress": progress}
        if step_delay > 0:
            time.sleep(step_delay)

    # Step 4: Paint-stroke finishing filter (includes outer cells, nested blocks & street tiles)
    if canvas_filter:
        regions = []
        for r in final_rects:
            x0, y0, x1, y1 = r
            col = fill_by_rect.get(r, bg_col)
            regions.append((x0, y0, x1, y1, col, rng.choice([0.0, math.pi / 2])))
        for nx0, ny0, nx1, ny1, ncol in nested_regions:
            regions.append((nx0, ny0, nx1, ny1, ncol, rng.choice([0.0, math.pi / 2])))
        for _, bx, by, bw_, bh_, bcol in bars:
            regions.append((bx, by, bx + bw_, by + bh_, bcol,
                            math.pi / 2 if bh_ > bw_ else 0.0, 0.6))

        batches = build_canvas_paint_filter(
            rng, width, height, regions,
            strength=filter_strength, angle_jitter=0.04,
        )
        for i, batch in enumerate(batches):
            step += 1
            progress = 0.9 + 0.1 * ((i + 1) / len(batches))
            yield batch, {"step": step, "progress": progress}
            if step_delay > 0:
                time.sleep(step_delay * 0.5)

KANDINSKY_PALETTES = {
    "composition_viii": {
        "bg": (238, 231, 214, 255),  # Warm parchment canvas
        "ink": (20, 20, 24, 255),
        "colors": [
            (215, 45, 40, 220),    # Vermilion Red
            (242, 195, 30, 220),   # Cadmium Yellow
            (28, 70, 155, 220),    # Cobalt Blue
            (230, 115, 35, 210),   # Orange
            (45, 135, 95, 210),    # Viridian Green
            (135, 55, 130, 210),   # Violet
            (25, 25, 30, 230),     # Deep Black
        ],
    },
    "several_circles": {
        "bg": (18, 22, 34, 255),     # Deep cosmic indigo/black
        "ink": (235, 230, 215, 200),
        "colors": [
            (225, 50, 45, 210),
            (248, 205, 40, 215),
            (35, 95, 195, 210),
            (55, 175, 145, 200),
            (235, 125, 45, 210),
            (175, 70, 165, 200),
            (245, 245, 240, 210),
        ],
    },
}

def kandinsky_composition(
    width,
    height,
    state,
    palette="composition_viii",
    num_circles=18,
    num_lines=22,
    num_triangles=5,
    step_delay=0.25,
    seed=None,
    canvas_filter=True,
    filter_strength=0.2,
    canvas_pitch=10,
):
    """
    Simulates Wassily Kandinsky's Bauhaus 'Circles and Lines' period
    using concentric circles with halos, intersecting diagonal vectors,
    acute triangles, and ladder/checkerboard accents in mode='vector'.
    """
    rng = random.Random(seed)
    if palette.lower() == "random":
        # 50% chance to pick a preset, 50% chance to synthesize a brand-new palette
        if rng.random() < 0.5:
            pal = rng.choice(list(KANDINSKY_PALETTES.values()))
        else:
            pal = _generate_random_art_palette(rng, style="kandinsky")
    else:
        pal = KANDINSKY_PALETTES.get(palette.lower(), KANDINSKY_PALETTES["composition_viii"])

    bg_col = pal["bg"]
    ink_col = pal["ink"]
    colors = pal["colors"]

    min_dim = min(width, height)
    step = 0
    total_steps = num_triangles + num_lines + num_circles + 2
    if canvas_filter:
        total_steps += CANVAS_FILTER_STEPS

    # 1. Paint background canvas
    step += 1
    yield [("rect", 0, 0, width, height, bg_col)], {
        "step": step,
        "progress": step / total_steps,
    }
    if step_delay > 0:
        time.sleep(step_delay)

    # 2. Translucent geometric planes / acute triangles (drawn via scanlines)
    for _ in range(num_triangles):
        cmds = []
        # Pick 3 vertices leaning toward dynamic diagonals
        cx = rng.uniform(width * 0.2, width * 0.8)
        cy = rng.uniform(height * 0.2, height * 0.8)
        size = rng.uniform(min_dim * 0.12, min_dim * 0.32)
        base_angle = rng.uniform(0, 2 * math.pi)
        pts = [
            (cx + math.cos(base_angle) * size, cy + math.sin(base_angle) * size),
            (
                cx + math.cos(base_angle + 2.3) * size * 0.85,
                cy + math.sin(base_angle + 2.3) * size * 0.85,
            ),
            (
                cx + math.cos(base_angle - 2.1) * size * 0.55,
                cy + math.sin(base_angle - 2.1) * size * 0.55,
            ),
        ]

        # Rasterize filled triangle using horizontal line spans
        pts_sorted = sorted(pts, key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = pts_sorted
        fill_col = (*rng.choice(colors)[:3], 115)  # Semi-transparent wash

        def interp_x(ya, yb, xa, xb, y):
            if abs(yb - ya) < 1e-5:
                return xa
            return xa + (xb - xa) * ((y - ya) / (yb - ya))

        for y in range(int(y1), int(y3) + 1):
            xa = interp_x(y1, y3, x1, x3, y)
            if y < y2:
                xb = interp_x(y1, y2, x1, x2, y)
            else:
                xb = interp_x(y2, y3, x2, x3, y)
            cmds.append(("line", xa, y, xb, y, fill_col))

        # Crisp dark outline around the triangle
        for i in range(3):
            p_a, p_b = pts[i], pts[(i + 1) % 3]
            cmds.append(("line", p_a[0], p_a[1], p_b[0], p_b[1], 2.0, ink_col))

        step += 1
        yield cmds, {"step": step, "progress": step / total_steps}
        if step_delay > 0:
            time.sleep(step_delay)

    # 3. Intersecting diagonal lines, arcs, and "ladder" rhythms
    for i in range(num_lines):
        cmds = []
        x1 = rng.uniform(width * 0.05, width * 0.95)
        y1 = rng.uniform(height * 0.05, height * 0.95)
        # Bias toward strong diagonals (30–60 deg) rather than purely horizontal/vertical
        angle = rng.choice([0.55, 0.85, 2.25, 2.6]) + rng.uniform(-0.25, 0.25)
        length = rng.uniform(min_dim * 0.15, min_dim * 0.65)
        x2 = x1 + math.cos(angle) * length
        y2 = y1 + math.sin(angle) * length

        thickness = rng.choice([1.5, 2.0, 3.5, 5.0])
        col = ink_col if rng.random() < 0.75 else rng.choice(colors)
        cmds.append(("line", x1, y1, x2, y2, thickness, col))

        # Occasionally add Kandinsky's signature perpendicular cross-ticks ("ladder")
        if i % 4 == 0:
            nx, ny = -math.sin(angle), math.cos(angle)
            ticks = rng.randint(4, 8)
            tick_len = rng.uniform(6, 14)
            for t in range(1, ticks):
                frac = t / ticks
                tx = x1 + (x2 - x1) * frac
                ty = y1 + (y2 - y1) * frac
                cmds.append(
                    (
                        "line",
                        tx - nx * tick_len,
                        ty - ny * tick_len,
                        tx + nx * tick_len,
                        ty + ny * tick_len,
                        1.5,
                        ink_col,
                    )
                )

        step += 1
        yield cmds, {"step": step, "progress": step / total_steps}
        if step_delay > 0:
            time.sleep(step_delay * 0.6)

    # 4. Concentric circles with glowing halos (the focal anchor of the composition)
    placed_circles = []
    for idx in range(num_circles):
        cmds = []
        # Make the first 2 circles large focal anchors; subsequent ones smaller satellites
        if idx == 0:
            max_r = rng.uniform(min_dim * 0.13, min_dim * 0.19)
            cx = rng.uniform(width * 0.25, width * 0.75)
            cy = rng.uniform(height * 0.25, height * 0.75)
        elif idx == 1:
            max_r = rng.uniform(min_dim * 0.08, min_dim * 0.12)
            cx = rng.uniform(width * 0.2, width * 0.8)
            cy = rng.uniform(height * 0.2, height * 0.8)
        else:
            max_r = rng.uniform(min_dim * 0.015, min_dim * 0.065)
            # Cluster some smaller circles near existing focal circles
            if placed_circles and rng.random() < 0.6:
                anchor_x, anchor_y, anchor_r = rng.choice(placed_circles)
                ang = rng.uniform(0, 2 * math.pi)
                dist = anchor_r + max_r + rng.uniform(5, min_dim * 0.12)
                cx = max(max_r, min(width - max_r, anchor_x + math.cos(ang) * dist))
                cy = max(max_r, min(height - max_r, anchor_y + math.sin(ang) * dist))
            else:
                cx = rng.uniform(max_r, width - max_r)
                cy = rng.uniform(max_r, height - max_r)

        placed_circles.append((cx, cy, max_r))

        # Soft outer aura / halo
        halo_col = (*rng.choice(colors)[:3], 55)
        cmds.append(("circle", cx, cy, max_r * 1.28, halo_col))

        # Draw 2 to 4 concentric rings from outside in
        rings = rng.randint(2, 4) if max_r > min_dim * 0.04 else rng.randint(1, 2)
        for r_step in range(rings):
            frac = 1.0 - (r_step / rings)
            r = max_r * frac
            # Thin dark outline ring + colored inner disc
            cmds.append(("circle", cx, cy, r + 1.5, ink_col))
            ring_col = rng.choice(colors)
            cmds.append(("circle", cx, cy, max(1.0, r), ring_col))

        step += 1
        yield cmds, {"step": step, "progress": step / total_steps}
        if step_delay > 0:
            time.sleep(step_delay)

    # 5. Small checkerboard accent block
    step += 1
    cb_cmds = []
    cell = max(6, int(min_dim * 0.018))
    rows, cols = rng.randint(3, 5), rng.randint(3, 5)
    bx = rng.uniform(width * 0.15, width * 0.85 - cols * cell)
    by = rng.uniform(height * 0.15, height * 0.85 - rows * cell)
    alt_col = rng.choice(colors)
    for r_i in range(rows):
        for c_i in range(cols):
            sq_col = ink_col if (r_i + c_i) % 2 == 0 else alt_col
            cb_cmds.append(("rect", bx + c_i * cell, by + r_i * cell, cell, cell, sq_col))

    yield cb_cmds, {"step": step, "progress": min(1.0, step / total_steps)}

    # 6. Canvas weave + brush strokes over the whole composition
    if canvas_filter:
        main_angle = rng.choice([0.55, 0.85, 2.25, 2.6])
        regions = [(0, 0, width, height, bg_col, main_angle, 0.8)]
        for c in colors[:4]:  # sparse colored glazes pulled across the picture
            regions.append((0, 0, width, height, c,
                            main_angle + rng.uniform(-0.5, 0.5), 0.07))

        batches = build_canvas_paint_filter(
            rng, width, height, regions,
            strength=filter_strength, angle_jitter=0.12,
            max_stroke_len=140,
        )
        for batch in batches:
            step += 1
            yield batch, {"step": step, "progress": min(1.0, step / total_steps)}
            if step_delay > 0:
                time.sleep(step_delay * 0.5)

def mandelbrot_scanline(
    width, height, state, max_iter=120, rows_per_yield=4, row_delay=0.01
):
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 3] = 255
    x = np.linspace(-2.0, 0.8, width)

    for row in range(height):
        y_val = -1.1 + (2.2 * row / height)
        c = x + 1j * y_val
        z = np.zeros_like(c)
        iters = np.zeros(width, dtype=np.int32)

        for i in range(max_iter):
            mask = np.abs(z) <= 2.0
            if not np.any(mask):
                break
            z[mask] = z[mask] ** 2 + c[mask]
            iters[mask] = i

        inside = np.abs(z) <= 2.0
        rgba[row, :, 0] = (iters * 9) % 256
        rgba[row, :, 1] = (iters * 17) % 256
        rgba[row, :, 2] = (iters * 31) % 256
        rgba[row, inside, :3] = 0

        if row % rows_per_yield == 0 or row == height - 1:
            yield rgba, {"step": row + 1, "progress": (row + 1) / height}
            if row_delay > 0:
                time.sleep(row_delay)

def fractal_tree_growth(
    width,
    height,
    state,
    max_depth=11,
    angle_spread=0.38,
    length_decay=0.76,
    step_delay=0.3,
):
    branches = [(width / 2, height * 0.92, -math.pi / 2, height * 0.22, 1)]
    step = 0

    while branches:
        next_branches = []
        cmds = []
        for x, y, angle, length, depth in branches:
            x2 = x + math.cos(angle) * length
            y2 = y + math.sin(angle) * length
            col = (
                (120, 80, 40, 255)
                if depth < 5
                else (40, min(255, 180 + depth * 6), 90, 255)
            )
            cmds.append(("line", x, y, x2, y2, col))

            if depth < max_depth:
                next_branches.append(
                    (x2, y2, angle - angle_spread, length * length_decay, depth + 1)
                )
                next_branches.append(
                    (x2, y2, angle + angle_spread, length * length_decay, depth + 1)
                )

        branches = next_branches
        step += 1
        yield cmds, {"step": step, "progress": step / max_depth}
        if step_delay > 0:
            time.sleep(step_delay)

def mandelbrot_progressive(
    width,
    height,
    state,
    start_scale=32,
    max_iter=150,
    step_delay=0.6,
    center_x=-0.6,
    center_y=0.0,
    zoom=1.0,
    palette="classic",
    color_cycles=3
):
    lut = build_palette_lut(palette, size=256)
    scales = []
    s = start_scale
    while s >= 1:
        scales.append(s)
        s //= 2
    if scales[-1] != 1:
        scales.append(1)

    span_x = 2.8 / zoom
    span_y = 2.2 / zoom
    x_min, x_max = center_x - span_x / 2, center_x + span_x / 2
    y_min, y_max = center_y - span_y / 2, center_y + span_y / 2

    for idx, scale in enumerate(scales):
        w_low = max(1, width // scale)
        h_low = max(1, height // scale)

        x = np.linspace(x_min, x_max, w_low)
        y = np.linspace(y_min, y_max, h_low)
        c = x[np.newaxis, :] + 1j * y[:, np.newaxis]
        z = np.zeros_like(c)
        iters = np.zeros(c.shape, dtype=np.int32)

        for i in range(max_iter):
            mask = np.abs(z) <= 2.0
            if not np.any(mask):
                break
            z[mask] = z[mask] ** 2 + c[mask]
            iters[mask] = i

        low_rgba = np.zeros((h_low, w_low, 4), dtype=np.uint8)
        low_rgba[:, :, 3] = 255
        inside = np.abs(z) <= 2.0

        color_idx = ((iters * 255 * color_cycles) // max(1, max_iter)) % 256
        low_rgba[:, :, :3] = lut[color_idx]

        low_rgba[inside, :3] = 0

        if scale > 1:
            up = np.repeat(np.repeat(low_rgba, scale, axis=0), scale, axis=1)
            full_rgba = np.zeros((height, width, 4), dtype=np.uint8)
            full_rgba[:, :, 3] = 255
            # full_rgba[: min(height, up.shape), : min(width, up.shape)] = up[
            #    :height, :width
            # ]
            h_copy = min(height, up.shape[0])
            w_copy = min(width, up.shape[1])
            full_rgba[:h_copy, :w_copy] = up[:h_copy, :w_copy]
        else:
            full_rgba = low_rgba

        yield full_rgba, {
            "step": idx + 1,
            "progress": (idx + 1) / len(scales),
        }

        if scale > 1 and step_delay > 0:
            time.sleep(step_delay)

def julia_progressive(
    width,
    height,
    state,
    c_real=-0.7,
    c_imag=0.27015,
    start_scale=32,
    max_iter=150,
    step_delay=0.6,
    zoom=1.0,
    palette="fire",
    color_cycles=3
):
    """
      Julia set with progressive block-based refinement and a configurable constant c = c_real + i*c_imag.
    """
    lut = build_palette_lut(palette, size=256)
    scales = []
    s = start_scale
    while s >= 1:
        scales.append(s)
        s //= 2
    if scales[-1] != 1:
        scales.append(1)

    c = complex(c_real, c_imag)
    span_x = 3.2 / zoom
    span_y = 2.2 / zoom

    for idx, scale in enumerate(scales):
        w_low = max(1, width // scale)
        h_low = max(1, height // scale)

        x = np.linspace(-span_x / 2, span_x / 2, w_low)
        y = np.linspace(-span_y / 2, span_y / 2, h_low)
        z = x[np.newaxis, :] + 1j * y[:, np.newaxis]
        iters = np.zeros(z.shape, dtype=np.int32)

        for i in range(max_iter):
            mask = np.abs(z) <= 2.0
            if not np.any(mask):
                break
            z[mask] = z[mask] ** 2 + c
            iters[mask] = i

        low_rgba = np.zeros((h_low, w_low, 4), dtype=np.uint8)
        low_rgba[:, :, 3] = 255
        inside = np.abs(z) <= 2.0

        # low_rgba[:, :, 0] = (iters * 11) % 256
        # low_rgba[:, :, 1] = (iters * 23) % 256
        # low_rgba[:, :, 2] = (iters * 37) % 256
        color_idx = ((iters * 255 * color_cycles) // max(1, max_iter)) % 256
        low_rgba[:, :, :3] = lut[color_idx]

        low_rgba[inside, :3] = 0

        if scale > 1:
            up = np.repeat(np.repeat(low_rgba, scale, axis=0), scale, axis=1)
            full_rgba = np.zeros((height, width, 4), dtype=np.uint8)
            full_rgba[:, :, 3] = 255
            h_copy = min(height, up.shape[0])
            w_copy = min(width, up.shape[1])
            full_rgba[:h_copy, :w_copy] = up[:h_copy, :w_copy]
        else:
            full_rgba = low_rgba

        yield full_rgba, {"step": idx + 1, "progress": (idx + 1) / len(scales)}
        if scale > 1 and step_delay > 0:
            time.sleep(step_delay)

def barnsley_fern(
    width,
    height,
    state,
    total_points=120000,
    batch_size=2000,
    batch_delay=0.02,
    angle=0.0,
):
    """
    Barnsley fern (IFS - Iterated Function System) drawn with incremental points in mode='vector'.
    - angle: rotation angle in degrees (clockwise).
    """
    x, y = 0.0, 0.0
    drawn = 0

    # Precompute rotation and centering constants
    rad = math.radians(angle)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    # Approximate geometric center of the fern in fractal space (x in [-2.18, 2.66], y in [0, 10])
    fern_cx, fern_cy = 0.24, 5.0

    # Adjust scale slightly when rotated sideways if width != height so it fits cleanly
    if angle % 360 == 0:
        scale = height * 0.092
        screen_cx = width * 0.5
        screen_cy = height * 0.96 - fern_cy * scale
    else:
        # Fit comfortably within the smaller screen dimension when rotated at arbitrary angles
        scale = min(width, height) * 0.090
        screen_cx = width * 0.5
        screen_cy = height * 0.5

    while drawn < total_points:
        cmds = []
        count = min(batch_size, total_points - drawn)
        for _ in range(count):
            r = random.random()
            if r < 0.01:
                nx, ny = 0.0, 0.16 * y
            elif r < 0.86:
                nx = 0.85 * x + 0.04 * y
                ny = -0.04 * x + 0.85 * y + 1.6
            elif r < 0.93:
                nx = 0.20 * x - 0.26 * y
                ny = 0.23 * x + 0.22 * y + 1.6
            else:
                nx = -0.15 * x + 0.28 * y
                ny = 0.26 * x + 0.24 * y + 0.44
            x, y = nx, ny

            # Translate to fern center, apply 2D rotation, and map to screen coordinates
            dx = x - fern_cx
            dy = y - fern_cy
            rx = dx * cos_a + dy * sin_a
            ry = -dx * sin_a + dy * cos_a

            px = int(screen_cx + rx * scale)
            py = int(screen_cy - ry * scale)

            if 0 <= px < width and 0 <= py < height:
                # Green shading based on original frond height (y)
                g = min(255, int(120 + (y / 10.5) * 135))
                cmds.append(("pixel", px, py, (30, g, 60, 255)))

        drawn += count
        yield cmds, {"step": drawn, "progress": drawn / total_points}
        if batch_delay > 0:
            time.sleep(batch_delay)

def lorenz_attractor(
    width,
    height,
    state,
    total_steps=15000,
    batch_size=150,
    dt=0.008,
    sigma=10.0,
    rho=28.0,
    beta=8.0 / 3.0,
    batch_delay=0.02,
):
    """
    Lorenz strange attractor drawn as a continuous trail with mode='vector'.
    """
    x, y, z = 0.1, 0.0, 0.0
    drawn = 0
    scale = min(width, height) / 55.0
    cx, cy = width * 0.5, height * 0.92

    prev_px = int(cx + x * scale)
    prev_py = int(cy - z * scale)

    while drawn < total_steps:
        cmds = []
        count = min(batch_size, total_steps - drawn)
        for i in range(count):
            dx = sigma * (y - x)
            dy = x * (rho - z) - y
            dz = x * y - beta * z
            x += dx * dt
            y += dy * dt
            z += dz * dt

            px = int(cx + x * scale)
            py = int(cy - z * scale)

            # Progressive color along the trajectory
            t = (drawn + i) / total_steps
            col = (
                int(50 + 205 * t),
                int(180 * (1.0 - abs(t - 0.5) * 2)),
                int(255 * (1.0 - t)),
                255,
            )
            cmds.append(("line", prev_px, prev_py, px, py, col))
            prev_px, prev_py = px, py

        drawn += count
        yield cmds, {"step": drawn, "progress": drawn / total_steps}
        if batch_delay > 0:
            time.sleep(batch_delay)

def koch_snowflake(width, height, state, max_iter=5, iter_delay=1.0):
    """
    Koch snowflake, created by progressively subdividing the sides of a triangle (mode='vector').
    Note: The frame must be cleared between iterations to display a clean outline.
    """
    radius = min(width, height) * 0.42
    cx, cy = width * 0.5, height * 0.52

    # Vertices of the initial equilateral triangle
    angles = [-math.pi / 2, -math.pi / 2 + 2 * math.pi / 3, -math.pi / 2 + 4 * math.pi / 3]
    pts = [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a in angles]
    segments = [(pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])]

    cos60 = math.cos(-math.pi / 3)
    sin60 = math.sin(-math.pi / 3)

    for step in range(max_iter + 1):
        # clear the background for every new level
        cmds = [("circle", cx, cy, max(width, height), (0, 0, 0, 255))]
        for (x1, y1), (x2, y2) in segments:
            cmds.append(("line", x1, y1, x2, y2, (120, 210, 255, 255)))

        yield cmds, {"step": step, "progress": (step + 1) / (max_iter + 1)}

        if step < max_iter:
            if iter_delay > 0:
                time.sleep(iter_delay)
            next_segments = []
            for (x1, y1), (x2, y2) in segments:
                dx, dy = (x2 - x1) / 3.0, (y2 - y1) / 3.0
                pA = (x1 + dx, y1 + dy)
                pB = (x1 + 2 * dx, y1 + 2 * dy)
                # External Vertice of the equilateral triangle
                px = pA[0] + dx * cos60 - dy * sin60
                py = pA[1] + dx * sin60 + dy * cos60
                pTip = (px, py)

                next_segments.extend(
                    [((x1, y1), pA), (pA, pTip), (pTip, pB), (pB, (x2, y2))])
            segments = next_segments

def peano_curve(
    width, height, state, order=4, segments_per_batch=15, batch_delay=0.015
):
    """
    Peano curve (space-filling curve) generated via an L-system and plotted
    progressively, segment by segment, in 'vector' mode.
    - order=3 -> 728 segments (27x27 grid)
    - order=4 -> 6,560 segments (81x81 grid, recommended)
    - order=5 -> 59,048 segments (243x243 grid)
    """
    # L-system rewriting rules for the Peano curve
    rules = {
        "X": "XFYFX+F+YFXFY-F-XFYFX",
        "Y": "YFXFY-F-XFYFX+F+YFXFY",
    }

    seq = "X"
    for _ in range(order):
        seq = "".join(rules.get(ch, ch) for ch in seq)

    # Simulate the turtle to calculate all the vertices on the grid
    dx, dy = 0, -1  # Initial direction: upwards
    x, y = 0, 0
    points = [(x, y)]

    for cmd in seq:
        if cmd == "F":
            x += dx
            y += dy
            points.append((x, y))
        elif cmd == "+":  # Rotate 90° toward right
            dx, dy = -dy, dx
        elif cmd == "-":  # Rotate 90° toward left
            dx, dy = dy, -dx

    # Center and fit the curve square to the screen while maintaining the margin
    grid_steps = (3**order) - 1
    margin = min(width, height) * 0.08
    side = min(width, height) - margin * 2
    step_px = side / max(1, grid_steps)

    offset_x = (width - side) / 2.0
    offset_y = (height + side) / 2.0  # Parte dall'angolo in basso a sinistra

    total_segments = len(points) - 1
    drawn = 0

    while drawn < total_segments:
        cmds = []
        end_idx = min(drawn + segments_per_batch, total_segments)

        for i in range(drawn, end_idx):
            px1, py1 = points[i]
            px2, py2 = points[i + 1]

            x1 = offset_x + px1 * step_px
            y1 = offset_y + py1 * step_px
            x2 = offset_x + px2 * step_px
            y2 = offset_y + py2 * step_px

            # Continuous rainbow color along the path of the curve
            t = i / max(1, total_segments)
            r = int(127.5 * (1 + math.sin(2 * math.pi * t)))
            g = int(127.5 * (1 + math.sin(2 * math.pi * t + 2 * math.pi / 3)))
            b = int(127.5 * (1 + math.sin(2 * math.pi * t + 4 * math.pi / 3)))

            cmds.append(("line", x1, y1, x2, y2, (r, g, b, 255)))

        drawn = end_idx
        yield cmds, {"step": drawn, "progress": drawn / total_segments}
        if batch_delay > 0:
            time.sleep(batch_delay)

def hilbert_curve(
    width, height, state, order=6, segments_per_batch=25, batch_delay=0.015
):
    """
    Hilbert curve (space-filling curve) generated progressively via an L-system.
    - order=5 -> 1,023 segments (32x32 grid)
    - order=6 -> 4,095 segments (64x64 grid, recommended)
    - order=7 -> 16,383 segments (128x128 grid)
    """
    rules = {
        "A": "+BF-AFA-FB+",
        "B": "-AF+BFB+FA-",
    }
    seq = "A"
    for _ in range(order):
        seq = "".join(rules.get(ch, ch) for ch in seq)

    dx, dy = 1, 0  # Initial direction: towards the right
    x, y = 0, 0
    points = [(x, y)]

    for cmd in seq:
        if cmd == "F":
            x += dx
            y += dy
            points.append((x, y))
        elif cmd == "+":  # Rotate 90° to the left (upwards on the screen)
            dx, dy = dy, -dx
        elif cmd == "-":  # Rotate 90° a right
            dx, dy = -dy, dx

    grid_steps = (2**order) - 1
    margin = min(width, height) * 0.08
    side = min(width, height) - margin * 2
    step_px = side / max(1, grid_steps)

    offset_x = (width - side) / 2.0
    offset_y = (height + side) / 2.0

    total_segments = len(points) - 1
    drawn = 0

    while drawn < total_segments:
        cmds = []
        end_idx = min(drawn + segments_per_batch, total_segments)

        for i in range(drawn, end_idx):
            px1, py1 = points[i]
            px2, py2 = points[i + 1]

            x1 = offset_x + px1 * step_px
            y1 = offset_y + py1 * step_px
            x2 = offset_x + px2 * step_px
            y2 = offset_y + py2 * step_px

            t = i / max(1, total_segments)
            r = int(127.5 * (1 + math.sin(2 * math.pi * t)))
            g = int(127.5 * (1 + math.sin(2 * math.pi * t + 2 * math.pi / 3)))
            b = int(127.5 * (1 + math.sin(2 * math.pi * t + 4 * math.pi / 3)))
            cmds.append(("line", x1, y1, x2, y2, (r, g, b, 255)))

        drawn = end_idx
        yield cmds, {"step": drawn, "progress": drawn / total_segments}
        if batch_delay > 0:
            time.sleep(batch_delay)

def sierpinski_chaos(
    width, height, state, total_points=80000, batch_size=1500, batch_delay=0.02
):
    """
    Sierpinski triangle constructed using the Chaos Game (choosing a random midpoint toward one of the 3 vertices),
    which causes the structure to emerge from chaos, point by point.
    """
    margin = height * 0.08
    h_tri = height - margin * 2
    side = (2.0 * h_tri) / math.sqrt(3)

    cx = width / 2.0
    v_top = (cx, margin)
    v_left = (cx - side / 2.0, height - margin)
    v_right = (cx + side / 2.0, height - margin)
    vertices = [v_top, v_left, v_right]

    # Color associated with each of the 3 vertices
    v_colors = [
        (255, 90, 110, 255),  # Coral red (high)
        (80, 220, 140, 255),  # Emerald green (left)
        (90, 170, 255, 255),  # Cyan (right)
    ]

    px, py = cx, height / 2.0
    drawn = 0

    while drawn < total_points:
        cmds = []
        count = min(batch_size, total_points - drawn)
        for _ in range(count):
            idx = random.randint(0, 2)
            vx, vy = vertices[idx]
            px = (px + vx) * 0.5
            py = (py + vy) * 0.5
            cmds.append(("pixel", int(px), int(py), v_colors[idx]))

        drawn += count
        yield cmds, {"step": drawn, "progress": drawn / total_points}
        if batch_delay > 0:
            time.sleep(batch_delay)

def dragon_curve(
    width, height, state, order=14, segments_per_batch=60, batch_delay=0.015
):
    """
    Heighway Dragon curve generated via L-system and automatically centered
    within the curve's actual bounding box.
    - order=12 -> 4,096 segments
    - order=14 -> 16,384 segments (recommended)
    - order=15 -> 32,768 segments
    """
    rules = {
        "X": "X+YF+",
        "Y": "-FX-Y",
    }
    seq = "FX"
    for _ in range(order):
        seq = "".join(rules.get(ch, ch) for ch in seq)

    dx, dy = 1, 0
    x, y = 0, 0
    points = [(x, y)]

    for cmd in seq:
        if cmd == "F":
            x += dx
            y += dy
            points.append((x, y))
        elif cmd == "+":
            dx, dy = -dy, dx
        elif cmd == "-":
            dx, dy = dy, -dx

    # Calculate the actual limits of the curve in order to scale and center it perfectly
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    span_x = max(1, max_x - min_x)
    span_y = max(1, max_y - min_y)

    margin = min(width, height) * 0.1
    scale = min((width - margin * 2) / span_x, (height - margin * 2) / span_y)

    offset_x = (width - span_x * scale) / 2.0 - min_x * scale
    offset_y = (height - span_y * scale) / 2.0 - min_y * scale

    total_segments = len(points) - 1
    drawn = 0

    while drawn < total_segments:
        cmds = []
        end_idx = min(drawn + segments_per_batch, total_segments)

        for i in range(drawn, end_idx):
            px1, py1 = points[i]
            px2, py2 = points[i + 1]

            x1 = offset_x + px1 * scale
            y1 = offset_y + py1 * scale
            x2 = offset_x + px2 * scale
            y2 = offset_y + py2 * scale

            t = i / max(1, total_segments)
            r = int(255 * (1.0 - t * 0.6))
            g = int(100 + 155 * math.sin(math.pi * t))
            b = int(60 + 195 * t)
            cmds.append(("line", x1, y1, x2, y2, (r, g, b, 255)))

        drawn = end_idx
        yield cmds, {"step": drawn, "progress": drawn / total_segments}
        if batch_delay > 0:
            time.sleep(batch_delay)

ALGORITHMS_REGISTRY = {
    "mandelbrot_scanline": mandelbrot_scanline,
    "fractal_tree_growth": fractal_tree_growth,
    "mandelbrot_progressive": mandelbrot_progressive,
    "julia_progressive": julia_progressive,
    "barnsley_fern": barnsley_fern,
    "lorenz_attractor": lorenz_attractor,
    "koch_snowflake": koch_snowflake,
    "peano_curve": peano_curve,
    "hilbert_curve": hilbert_curve,
    "sierpinski_chaos": sierpinski_chaos,
    "dragon_curve": dragon_curve,
    "mondrian_composition": mondrian_composition,
    "kandinsky_composition": kandinsky_composition,
    "pollock_composition": pollock_composition,
}