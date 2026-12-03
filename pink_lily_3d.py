from math import cos, pi, sin
from random import Random

from vpython import box, canvas, color, cylinder, ellipsoid, rate, sphere, vector


scene = canvas(
    title="",
    width=1600,
    height=900,
    background=color.black,
    center=vector(0, 1.25, 0),
    range=2.8,
    forward=vector(0, -1, 0),
    up=vector(0, 0, -1),
    resizable=True,
    userzoom=False,
    userspin=False,
    userpan=False,
)
scene.autoscale = False

original_event_handler = scene.handle_event


def handle_valid_pointer_event(event):
    for field in ("pos", "ray"):
        value = event.get(field)
        if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) != 3
            or any(component is None for component in value)
        ):
            return

    original_event_handler(event)


scene.handle_event = handle_valid_pointer_event

bloom_center = vector(0, 1.25, 0)
rotating_parts = [] 


def blend(first, second, amount):
    return vector(
        first.x + (second.x - first.x) * amount,
        first.y + (second.y - first.y) * amount,
        first.z + (second.z - first.z) * amount,
    )


def make_surface(
    origin,
    heading,
    length,
    width,
    inner_color,
    edge_color,
    rise,
    edge_curl,
    start_radius=0.0,
    across_steps=16,
    length_steps=34,
    accent_colors=(),
    light_strokes=True,
):
    direction_x = cos(heading)
    direction_z = sin(heading)
    side_x = -direction_z
    side_z = direction_x
    tiles = []
    tile_length = length / length_steps
    size_randomizer = Random(round(heading * 1000) + length_steps)
    light_lanes = {
        across_steps // 2 - 3,
        across_steps // 2,
        across_steps // 2 + 3,
    }

    for row_index in range(length_steps):
        along = (row_index + 0.5) / length_steps
        taper = sin(pi * along) ** 0.78

        for column_index in range(across_steps):
            across = 2 * (column_index + 0.5) / across_steps - 1
            if abs(across) > taper:
                continue

            radius = start_radius + length * along
            offset = width * taper * across
            tile_width = 2 * width * taper / across_steps
            tile_size = min(tile_length, tile_width) * size_randomizer.uniform(0.46, 0.82)
            if tile_size < 0.008:
                continue

            height = origin.y + rise * sin(pi * along) + 0.7 * rise * along**3
            height += edge_curl * abs(across) ** 1.7 * taper
            position = vector(
                origin.x + direction_x * radius + side_x * offset,
                height,
                origin.z + direction_z * radius + side_z * offset,
            )
            shade = min(1.0, 0.12 + along * 0.62 + abs(across) * 0.18)
            tile_color = blend(inner_color, edge_color, shade)
            if accent_colors and size_randomizer.random() < 0.48:
                accent = size_randomizer.choice(accent_colors)
                tile_color = blend(tile_color, accent, size_randomizer.uniform(0.14, 0.34))

            tile_shape = size_randomizer.random()
            if tile_shape < 0.78:
                tile = box(
                    pos=position,
                    size=vector(tile_size, 0.018, tile_size),
                    axis=vector(direction_x, 0, direction_z),
                    color=tile_color,
                    emissive=True,
                )
            else:
                tile = ellipsoid(
                    pos=position,
                    size=vector(tile_size * 0.84, 0.018, tile_size * 0.58),
                    axis=vector(direction_x, 0, direction_z),
                    color=tile_color,
                    emissive=True,
                )
            tiles.append(tile)

            if (
                light_strokes
                and
                column_index in light_lanes
                and length_steps // 4 <= row_index < length_steps - 4
                and row_index % 8 in (2, 3, 4, 5)
            ):
                tiles.append(box(
                    pos=position + vector(0, 0.018, 0),
                    size=vector(tile_length * 0.82, 0.009, 0.009),
                    axis=vector(direction_x, 0, direction_z),
                    color=vector(1, 0.96, 1),
                    opacity=0.76,
                    emissive=True,
                ))

    # rotating_parts.append(compound(tiles))


petal_inner = vector(1.0, 0.60, 0.76)
petal_edge = vector(0.82, 0.20, 0.46)
petal_light = vector(1.0, 0.77, 0.86)
petal_deep = vector(0.75, 0.16, 0.40)
petal_accents = (
    vector(1.0, 0.38, 0.68),
    vector(0.94, 0.48, 0.84),
    vector(0.70, 0.45, 0.95),
    vector(0.54, 0.66, 1.0),
    vector(0.76, 0.84, 1.0),
)

leaf_inner = vector(0.12, 0.34, 0.24)
leaf_edge = vector(0.32, 0.62, 0.42)
leaf_accents = (
    vector(0.18, 0.48, 0.38),
    vector(0.30, 0.58, 0.54),
)

for leaf_heading, leaf_length in ((pi / 6, 1.12), (5 * pi / 6, 1.02), (3 * pi / 2, 1.18)):
    make_surface(
        bloom_center - vector(0, 0.43, 0),
        leaf_heading,
        leaf_length,
        0.22,
        inner_color=leaf_inner,
        edge_color=leaf_edge,
        rise=0.055,
        edge_curl=0.035,
        start_radius=0.92,
        across_steps=10,
        length_steps=28,
        accent_colors=leaf_accents,
        light_strokes=False,
    )

for petal_index in range(6):
    make_surface(
        bloom_center,
        petal_index * pi / 3,
        length=1.72 if petal_index % 2 == 0 else 1.58,
        width=0.48 if petal_index % 2 == 0 else 0.43,
        inner_color=petal_inner if petal_index % 2 == 0 else petal_light,
        edge_color=petal_edge if petal_index % 2 == 0 else petal_deep,
        rise=0.35,
        edge_curl=0.22,
        start_radius=0.03,
        accent_colors=petal_accents,
    )

stamen_tiles = []
stalk_base_color = vector(0.72, 0.38, 0.74)
stalk_tip_color = vector(1.0, 0.78, 0.38)
for stamen_index in range(6):
    heading = stamen_index * pi / 3 + pi / 12
    direction = vector(cos(heading), 0, sin(heading))
    base = bloom_center + vector(0, 0.05, 0)
    tip = bloom_center + direction * 0.64 + vector(0, 0.72, 0)
    stalk_axis = (tip - base).norm()
    for segment_index in range(14):
        along = (segment_index + 0.5) / 14
        tile_color = blend(stalk_base_color, stalk_tip_color, along)
        tile_size = 0.030 + 0.006 * ((segment_index + stamen_index) % 3)
        if (segment_index + stamen_index) % 4 == 0:
            tile = ellipsoid(
                pos=base + (tip - base) * along,
                size=vector(tile_size * 1.15, 0.022, tile_size * 0.72),
                axis=stalk_axis,
                color=blend(tile_color, vector(1.0, 0.56, 0.79), 0.28),
                emissive=True,
            )
        else:
            tile = box(
                pos=base + (tip - base) * along,
                size=vector(tile_size, 0.027, tile_size),
                axis=stalk_axis,
                color=tile_color,
                emissive=True,
            )
        stamen_tiles.append(tile)

    for offset_index in range(5):
        sideways = offset_index - 2
        anther_position = tip + vector(-direction.z * sideways * 0.026, 0, direction.x * sideways * 0.026)
        anther_color = blend(vector(1.0, 0.48, 0.36), vector(1.0, 0.86, 0.42), offset_index / 4)
        if offset_index % 2:
            anther = ellipsoid(
                pos=anther_position,
                size=vector(0.048, 0.032, 0.034),
                axis=direction,
                color=anther_color,
                emissive=True,
            )
        else:
            anther = box(
                pos=anther_position,
                size=vector(0.042, 0.032, 0.042),
                color=anther_color,
                emissive=True,
            )
        stamen_tiles.append(anther)

center = bloom_center + vector(0, 0.11, 0)
for grid_x in range(-2, 3):
    for grid_z in range(-2, 3):
        distance_squared = grid_x * grid_x + grid_z * grid_z
        if distance_squared <= 5:
            center_color = blend(
                vector(0.91, 0.28, 0.62),
                vector(1.0, 0.84, 0.34),
                1 - distance_squared / 6,
            )
            center_position = center + vector(grid_x * 0.035, 0, grid_z * 0.035)
            if (grid_x - grid_z) % 2:
                center_tile = ellipsoid(
                    pos=center_position,
                    size=vector(0.040, 0.03, 0.030),
                    color=center_color,
                    emissive=True,
                )
            else:
                center_tile = box(
                    pos=center_position,
                    size=vector(0.038, 0.03, 0.038),
                    color=center_color,
                    emissive=True,
                )
            stamen_tiles.append(center_tile)

spin_period = 48.0
frame_rate = 30
step_angle = 2 * pi / (spin_period * frame_rate)
spin_angle = 0.0

while True:
    rate(frame_rate)
    spin_angle += step_angle
    scene.up = vector(sin(spin_angle), 0, -cos(spin_angle))