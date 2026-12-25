#!/usr/bin/env python3
"""Render a short, procedural 2.5D city-at-dusk animation preview."""

from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
FRAMES = OUT / "frames"
WIDTH, HEIGHT, FPS, DURATION = 1280, 720, 24, 8
TOTAL = FPS * DURATION


def gradient_background() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    top = (8, 15, 35)
    bottom = (77, 55, 66)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(WIDTH):
            pixels[x, y] = color
    return image


def make_city_layer(seed: int, base_y: int, color: tuple[int, int, int],
                    min_w: int, max_w: int, min_h: int, max_h: int) -> Image.Image:
    rng = random.Random(seed)
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x = -20
    while x < WIDTH + 20:
        w = rng.randint(min_w, max_w)
        h = rng.randint(min_h, max_h)
        draw.rectangle((x, base_y - h, x + w, base_y + 8), fill=color)
        if rng.random() < 0.25:
            draw.rectangle((x + w * 0.35, base_y - h - 14,
                            x + w * 0.65, base_y - h), fill=color)
        for wx in range(x + 7, x + w - 5, 13):
            for wy in range(base_y - h + 12, base_y - 5, 18):
                if rng.random() < 0.18:
                    draw.rectangle((wx, wy, wx + 3, wy + 5),
                                   fill=(207, 164, 112, 105))
        x += w + rng.randint(3, 12)
    return layer


def make_fog(seed: int) -> Image.Image:
    rng = random.Random(seed)
    fog = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(fog)
    for _ in range(18):
        x = rng.randint(-150, WIDTH + 100)
        y = rng.randint(390, 700)
        rx = rng.randint(90, 230)
        ry = rng.randint(12, 45)
        alpha = rng.randint(9, 24)
        draw.ellipse((x - rx, y - ry, x + rx, y + ry),
                     fill=(180, 190, 205, alpha))
    return fog.filter(ImageFilter.GaussianBlur(24))


def build_frame(index: int, background: Image.Image, far: Image.Image,
                mid: Image.Image, near: Image.Image, fog: Image.Image,
                particles: list[tuple[float, float, float, float]]) -> Image.Image:
    t = index / TOTAL
    # Small independent layer offsets create a restrained parallax camera move.
    frame = background.copy().convert("RGBA")
    moon_x = int(1000 - 16 * t)
    moon_y = 170
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((moon_x - 95, moon_y - 95, moon_x + 95, moon_y + 95),
               fill=(191, 205, 222, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    frame = Image.alpha_composite(frame, glow)
    ImageDraw.Draw(frame).ellipse((moon_x - 34, moon_y - 34,
                                   moon_x + 34, moon_y + 34),
                                  fill=(218, 222, 218, 225))

    for layer, shift, scale in ((far, -5 * t, 1.0), (mid, -12 * t, 1.0),
                                (near, -22 * t, 1.0)):
        moved = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        moved.alpha_composite(layer, (int(shift), 0))
        frame = Image.alpha_composite(frame, moved)

    fog_shift = int(18 * math.sin(t * math.pi * 2))
    moved_fog = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    moved_fog.alpha_composite(fog, (fog_shift, 0))
    frame = Image.alpha_composite(frame, moved_fog)

    draw = ImageDraw.Draw(frame)
    for x, y, speed, radius in particles:
        px = (x - t * speed * 16) % WIDTH
        py = (y - t * speed * 5) % HEIGHT
        alpha = int(45 + 25 * (0.5 + 0.5 * math.sin(index * 0.11 + x)))
        draw.ellipse((px, py, px + radius, py + radius),
                     fill=(215, 211, 190, alpha))

    # Gentle vignette reinforces the cinematic composition.
    vignette = Image.new("L", (WIDTH, HEIGHT), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse((-150, -100, WIDTH + 150, HEIGHT + 100), fill=210)
    vignette = vignette.filter(ImageFilter.GaussianBlur(95))
    dark = Image.new("RGBA", (WIDTH, HEIGHT), (2, 5, 15, 0))
    dark.putalpha(Image.eval(vignette, lambda p: 210 - p))
    frame = Image.alpha_composite(frame, dark)
    return frame.convert("RGB")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    FRAMES.mkdir(exist_ok=True)
    background = gradient_background()
    far = make_city_layer(11, 510, (37, 48, 66, 255), 45, 110, 90, 230)
    mid = make_city_layer(22, 610, (22, 31, 48, 255), 35, 95, 130, 300)
    near = make_city_layer(33, 690, (10, 17, 30, 255), 55, 130, 90, 240)
    fog = make_fog(44)
    rng = random.Random(55)
    particles = [(rng.randrange(WIDTH), rng.randrange(HEIGHT),
                  rng.uniform(0.3, 1.2), rng.choice((1, 2, 3)))
                 for _ in range(75)]

    for i in range(TOTAL):
        image = build_frame(i, background, far, mid, near, fog, particles)
        image.save(FRAMES / f"frame_{i:04d}.jpg", quality=88)
        if i % FPS == 0:
            print(f"Rendered {i}/{TOTAL} frames")

    output_file = OUT / "preview_2.5d.mp4"
    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(FPS), "-i", str(FRAMES / "frame_%04d.jpg"),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(output_file),
    ]
    subprocess.run(command, check=True)
    print(f"SUCCESS: {output_file}")


if __name__ == "__main__":
    main()
