import numpy as np

from .grunge import grunge
from .mix import mix
from .noise import noise
from .save_set import save_set
from .shade_relief import shade_relief
from .srgb import srgb
from .step import step


def paint_natural(folder):
    """Gỗ, tre vàng, đá núi và ngà/gạc."""
    shape = (512, 512)
    yy, _ = np.mgrid[: shape[0], : shape[1]] / 512
    dirt = grunge(shape, 171)
    grain = noise(shape, (60, 2.2), 172)
    save_set(folder, "wood", shade_relief(mix(srgb("#2e1d12"), srgb("#75502f"), 0.6 * grain + 0.4 * dirt), grain, 0.6, 0.4, 6), grain, 0.75, 0.0, 3)
    node = np.exp(-(((yy * 4) % 1 - 0.5) ** 2) / 0.0012)
    height = 0.8 * node + 0.2 * grain
    bamboo = mix(mix(srgb("#8a6a1e"), srgb("#dcb74a"), 0.5 * dirt + 0.5 * grain), srgb("#4f5a22"), step(0.7, 1, dirt) * 0.6)
    save_set(folder, "bamboo", shade_relief(bamboo, height, 0.8, 0.5, 8), height, 0.45, 0.0, 4)
    rock = 0.6 * noise(shape, 24, 173) + 0.3 * noise(shape, 7, 174) + 0.2 * noise(shape, 2, 175)
    stone = mix(mix(srgb("#34342f"), srgb("#8b8a7e"), rock), srgb("#4c5d34"), step(0.6, 0.9, dirt) * 0.6)
    save_set(folder, "stone", shade_relief(stone, rock, 0.8, 0.5, 10), rock, 0.85, 0.0, 8)
    bone = 0.5 * noise(shape, (40, 5), 176) + 0.4 * noise(shape, 4, 177)
    save_set(folder, "bone", shade_relief(mix(srgb("#8d7650"), srgb("#e6d9b8"), bone), bone, 0.6, 0.4, 8), bone, 0.55, 0.0, 3)
