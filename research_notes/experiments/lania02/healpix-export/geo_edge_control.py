"""Negative control. Give only the initial 16 failures four segments
on all sides, add the matching samples on each shared neighbor edge.
"""
import numpy as np
from astropy_healpix import HEALPix
from geo_hybrid import cap_indices
from geometry import NSIDES, dump, geod_ratio, lonlat, markers, scan


def edge_keys(lons, lats):
    # Work with 3D endpoint directions so aliases at poles or seams coincide.
    a = np.deg2rad(lons[::4])
    b = np.deg2rad(lats[::4])
    p = np.column_stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)])
    v = [tuple(row) for row in np.round(p, 10)]
    return [tuple(sorted([v[i], v[(i+1) % 4]])) for i in range(4)]


def control(n):
    hp = HEALPix(nside=n, order="ring")
    total = hp.npix
    base = scan(hp, 1)
    failed = set(np.flatnonzero(abs(base-1) > 0.01))
    if failed != set(markers(total)):
        raise ArithmeticError("unexpected baseline violations")

    # Include both poles through ring 4 to cover all edge neighbors.
    indices = cap_indices(total, 1, 4)
    lons, lats = lonlat(hp, indices, 4)
    keys = [edge_keys(x, y) for x, y in zip(lons, lats)]
    refined = {key for index, row in zip(indices, keys) if index in failed for key in row}
    seen = dict.fromkeys(refined, 0)
    for index, row, x, y in zip(indices, keys, lons, lats):
        if not any(key in refined for key in row):
            continue
        points = []
        for i, key in enumerate(row):
            points.append((x[4*i], y[4*i]))
            if key in refined:
                seen[key] += 1
                points.extend((x[j], y[j]) for j in range(4*i+1, 4*i+4))
        base[index] = geod_ratio(points + [points[0]], total)

    if not all(k == 2 for k in seen.values()):
        raise ArithmeticError("every refined edge must occur in two polygons")
    delta = base - 1
    hits = set(np.flatnonzero(abs(delta) > 0.01))
    if not np.isfinite(delta).all() or abs(delta.mean()) > 1e-10:
        raise ArithmeticError("nonfinite areas or area closure failure")
    count = [len(hits.intersection(cap_indices(total, r, r))) for r in [2, 4]]
    print(f"N={n} before={len(failed)} after={len(hits)} "
          f"rings2,4={count} worst={abs(delta).max():.8%}")
    return [n, len(failed), len(failed & hits), len(hits), *count, len(refined),
            100*abs(delta).max(), 100*delta.mean()]


if __name__ == "__main__":
    dump("geometry_edge_control.csv",
         ["nside", "initial_failures", "initial_still_failing", "final_failures",
          "final_ring_2", "final_ring_4", "distinct_edges_refined",
          "max_abs_pct", "mean_signed_pct"], [control(n) for n in NSIDES])
