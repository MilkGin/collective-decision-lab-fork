"""Verify the conforming polar rule on each full RING grid.

Run next to geometry.py. Counts are coordinate occurrences per polygon,
excluding the closing duplicate. CSV output goes to the working directory.
"""
import numpy as np
from astropy_healpix import HEALPix

from geometry import NSIDES, area_ratio, dump, geod_ratio, lonlat, scan


def cap_indices(total, first, last):
    """Inclusive 1-based ring interval in both caps, 0-based pixel indices."""
    north = np.arange(2 * first * (first - 1), 2 * last * (last + 1))
    return np.r_[north, total - 1 - north]


def transition_ratios(hp, indices):
    """Ring 20. Only keep the subdivisions of the poleward edge pair."""
    lon, lat = lonlat(hp, indices, 4)
    # Astropy walks north, west, south, east (corner offsets 0,4,8,12).
    north = [0, 1, 2, 3, 4, 8, 12, 13, 14, 15]
    south = [0, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    ratios = []
    for idx, x, y in zip(indices, lon, lat):
        if not (y[0] > y[4] > y[8] and y[0] > y[12] > y[8]):
            raise ArithmeticError("unexpected corner order")
        keep = north if idx < hp.npix // 2 else south
        points = list(zip(x[keep], y[keep]))
        ratios.append(geod_ratio(points + [points[0]], hp.npix))
    return np.array(ratios)


def check(n):
    if n < 24:
        raise ValueError("the rule requires nside >= 24")
    hp = HEALPix(nside=n, order="ring")
    total = hp.npix
    # First evaluate every unmodified polygon, then replace the two polar bands.
    ratios = scan(hp, 1)
    fine = cap_indices(total, 1, 19)
    mixed = cap_indices(total, 20, 20)
    ratios[fine] = area_ratio(hp, fine, 4)
    ratios[mixed] = transition_ratios(hp, mixed)
    delta = ratios - 1
    worst = abs(delta).max()
    violations = np.count_nonzero(abs(delta) > 0.01)
    extra = 12 * len(fine) + 6 * len(mixed)
    if (extra != 19200 or violations or not np.isfinite(delta).all()
            or abs(delta.mean()) > 1e-10):
        raise ArithmeticError("vertex count, area tolerance or closure failed")
    print(f"N={n} max={worst:.8%} ring20={abs(delta[mixed]).max():.8%} "
          f"hits={violations} extra={extra}")
    return [n, total, len(fine), len(mixed), extra, 12 * total, violations,
            100 * worst, 100 * abs(delta[mixed]).max(), 100 * delta.mean()]


if __name__ == "__main__":
    dump("geometry_hybrid.csv",
         ["nside", "cells", "fully_refined", "transition", "extra_vertices",
          "uniform_four_extra_vertices", "exceeds_one_percent", "max_abs_pct",
          "transition_max_abs_pct", "mean_signed_pct"], [check(n) for n in NSIDES])
