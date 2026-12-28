"""Full-grid checks for HEALPix export. All inputs are synthetic.

Write reference CSVs to the current directory. Angles in WKT are longitude,
latitude in degrees. Compute areas on the unit sphere. Use 0-based RING IDs.
"""

import csv
from math import pi, prod

import numpy as np
from astropy_healpix import HEALPix
from pyproj import Geod

NSIDES = (32, 64, 128, 256)
STEPS = (1, 2, 3, 4, 8)
SPHERE = Geod(a=1, b=1)


def miss_probability(total, failures, sample):
    """No hits when sampling distinct cells uniformly without replacement."""
    if not 0 <= failures <= total or not 0 <= sample <= total:
        raise ValueError("invalid population or sample size")
    if sample > total - failures:
        return 0.0
    return prod((total - sample - i) / (total - i) for i in range(failures))


def minimum_sample(total, failures):
    """Fewest draws giving at least 95% probability of detecting one failure."""
    if failures == 0:
        return None
    low, high = 0, total
    while high - low > 1:
        mid = (low + high) // 2
        if miss_probability(total, failures, mid) <= 0.05:
            high = mid
        else:
            low = mid
    return high


def markers(total):
    """Predicted >1% set for four corners in the tested resolutions."""
    north = np.array([0, 1, 2, 3, 13, 16, 19, 22])
    return np.sort(np.r_[north, total - 1 - north])


def fixture_ids(total):
    controls = [4, 5, 12, 14, 15, 17, total // 2, total // 2 + 1,
                total - 5, total - 13, total - 15]
    return np.union1d(markers(total), controls)


def lonlat(hp, index, steps):
    lon, lat = hp.boundaries_lonlat(index, step=steps)
    return (lon.deg + 180) % 360 - 180, lat.deg


def dot(a, b):
    return np.einsum("...k,...k->...", a, b)


def area_ratio(hp, index, steps):
    """Sum signed triangle solid angles and normalize by the full-cell area."""
    lon, lat = lonlat(hp, index, steps)
    u, v = np.deg2rad(lon), np.deg2rad(lat)
    p = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], axis=-1)
    center = p.mean(1, keepdims=True)
    center /= np.linalg.norm(center, axis=2, keepdims=True)
    q = np.roll(p, -1, axis=1)
    # det(c, p-c, q-c) = det(c, p, q), with smaller operands for short arcs.
    top = dot(center, np.cross(p - center, q - center))
    bottom = 1 + dot(p, q) + dot(center, p + q)
    if not (bottom > 0).all():
        raise ArithmeticError("triangle outside the tested regime")
    return abs(2 * np.arctan2(top, bottom).sum(1)) * hp.npix / (4 * pi)


def scan(hp, steps):
    """Bound temporary memory while visiting every cell in RING order."""
    size = 16384 // steps
    return np.concatenate([
        area_ratio(hp, np.arange(start, min(hp.npix, start + size)), steps)
        for start in range(0, hp.npix, size)
    ])


def dump(path, columns, rows):
    with open(path, "w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def vertices(wkt):
    """Read the closed ring of a WKT produced below. No general WKT parsing."""
    if not wkt.startswith("POLYGON ((") or not wkt.endswith("))"):
        raise ValueError("unexpected ring format")
    points = [tuple(map(float, part.split())) for part in wkt[10:-2].split(", ")]
    if points[0] != points[-1]:
        raise ValueError("unclosed polygon")
    return points


def geod_ratio(points, total):
    return abs(SPHERE.polygon_area_perimeter(*zip(*points))[0]) * total / (4 * pi)


def subdivide_export(points, steps):
    """Negative control. Split already-exported geodesic edges in equal arcs."""
    out = []
    for a, b in zip(points, points[1:]):
        out.append(a)
        if steps > 1:
            out.extend(SPHERE.npts(*a, *b, steps - 1))
    return out + [points[-1]]


def fixture(hp, reference):
    total = hp.npix
    indices = fixture_ids(total)
    results, controls = [], []
    four_corners = {}
    for steps in STEPS:
        lons, lats = lonlat(hp, indices, steps)
        export_bytes, deviations, subdivided = 0, [], []
        for index, x, y in zip(indices, lons, lats):
            coords = [f"{a:.15g} {b:.15g}" for a, b in zip(x, y)]
            wkt = "POLYGON ((" + ", ".join(coords + [coords[0]]) + "))"
            export_bytes += len(wkt.encode("ascii"))
            points = vertices(wkt)
            ratio = geod_ratio(points, total)
            if abs(ratio - reference[steps][index]) > 1e-8:
                raise ArithmeticError("WKT round trip disagrees with triangle fan")
            if steps == 1:
                four_corners[index] = points, ratio
            corners, initial = four_corners[index]
            split_ratio = geod_ratio(subdivide_export(corners, steps), total)
            deviations.append(abs(split_ratio - initial))
            subdivided.append(abs(split_ratio - 1))
            if index < 4 or index >= total - 4:
                kind = "polar"
            else:
                kind = "ring3_middle" if index in markers(total) else "control"
            results.append([hp.nside, index, steps, kind, f"{ratio:.12f}",
                            int(abs(ratio - 1) > 0.01), wkt])
        controls.append([hp.nside, steps, len(indices), export_bytes,
                         100 * max(subdivided), sum(e > 0.01 for e in subdivided),
                         max(deviations)])
    dump("geometry_fixture_256.csv",
         ["nside", "ring_id", "segments_per_edge", "kind", "area_over_true",
          "exceeds_one_percent", "wkt_lon_lat_deg"], results)
    dump("geometry_controls.csv",
         ["nside", "segments_per_edge", "cells", "native_wkt_bytes",
          "split_geodesic_max_abs_pct", "split_geodesic_exceeds_one_percent",
          "split_geodesic_max_ratio_change"], controls)


def main():
    rows = []
    for n in NSIDES:
        hp = HEALPix(nside=n, order="ring")
        total = hp.npix
        ratios = {}
        for steps in STEPS:
            r = ratios[steps] = scan(hp, steps)
            e = r - 1
            hits = np.flatnonzero(abs(e) > 0.01)
            if not (r > 0).all() or abs(e.mean()) > 1e-10:
                raise ArithmeticError("area closure or positivity check failed")
            if steps == 1 and (not np.array_equal(hits, markers(total)) or
                               not (e[hits] < 0).all()):
                raise ArithmeticError("four-corner location check failed")
            miss = 100 * miss_probability(total, len(hits), 1000) if len(hits) else None
            rows.append([n, steps, total, len(hits), abs(e).max() * 100,
                         abs(e).mean() * 100, e.mean() * 100, (1 / r.min() - 1) * 100,
                         miss, minimum_sample(total, len(hits))])
            print(f"N={n} segments={steps} max={abs(e).max():.8%} hits={len(hits)}",
                  flush=True)
        if n == 256:
            fixture(hp, ratios)
    dump("geometry_results.csv",
         ["nside", "segments_per_edge", "cells", "exceeds_one_percent",
          "max_abs_pct", "mean_abs_pct", "mean_signed_pct", "max_density_overstatement_pct",
          "miss_all_if_sample_1000_pct", "min_sample_for_95pct_hit"], rows)


if __name__ == "__main__":
    main()
