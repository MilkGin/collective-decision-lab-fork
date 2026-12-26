"""Fast offline checks of the geometry, shipped data and query syntax."""

import csv
from math import comb
from pathlib import Path
import unittest

from astropy_healpix import HEALPix
import numpy as np
import sqlglot

import geometry as geo
from make_query import query


def records(name):
    with open(name, encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


class TestGeometry(unittest.TestCase):
    def test_sampling(self):
        for failures in range(21):
            for sample in range(21):
                exact = comb(20 - failures, sample) / comb(20, sample)
                self.assertAlmostEqual(geo.miss_probability(20, failures, sample), exact)
        self.assertIsNone(geo.minimum_sample(20, 0))
        total = 12 * 256**2
        b = geo.minimum_sample(total, 16)
        self.assertEqual(b, 134282)
        self.assertLessEqual(geo.miss_probability(total, 16, b), .05)
        self.assertGreater(geo.miss_probability(total, 16, b - 1), .05)
        self.assertAlmostEqual(geo.miss_probability(total, 16, 1000), .97984763649415)

    def test_full_grid_at_32(self):
        hp = HEALPix(nside=32, order="ring")
        for steps, expected in zip(geo.STEPS, [16, 8, 8, 0, 0], strict=True):
            e = geo.scan(hp, steps) - 1
            self.assertLess(abs(e.mean()), 1e-10)
            hits = np.flatnonzero(abs(e) > .01)
            self.assertEqual(len(hits), expected)
            if steps == 1:
                np.testing.assert_array_equal(hits, geo.markers(hp.npix))
                self.assertTrue((e[hits] < 0).all())

    def test_reference_table(self):
        rows = records("geometry_results.csv")
        self.assertEqual(len(rows), 20)
        for n in geo.NSIDES:
            subset = [row for row in rows if int(row["nside"]) == n]
            self.assertEqual([int(r["segments_per_edge"]) for r in subset], list(geo.STEPS))
            self.assertEqual([int(r["exceeds_one_percent"]) for r in subset], [16, 8, 8, 0, 0])
            for r in subset:
                self.assertEqual(int(r["cells"]), 12 * n**2)
                self.assertLess(abs(float(r["mean_signed_pct"])), 1e-8)
                if int(r["segments_per_edge"]) == 4:
                    self.assertLess(float(r["max_abs_pct"]), 1)
        self.assertAlmostEqual(float(rows[-5]["max_abs_pct"]), 9.96811978)
        self.assertAlmostEqual(float(rows[-2]["max_abs_pct"]), .73712757)

    def test_fixture_and_controls(self):
        hp = HEALPix(nside=256, order="ring")
        rows = records("geometry_fixture_256.csv")
        controls = records("geometry_controls.csv")
        self.assertEqual(len(rows), 135)
        self.assertEqual(len(controls), 5)
        for step, control in zip(geo.STEPS, controls, strict=True):
            batch = [r for r in rows if int(r["segments_per_edge"]) == step]
            ids = np.array([int(r["ring_id"]) for r in batch])
            np.testing.assert_array_equal(ids, geo.fixture_ids(hp.npix))
            reference = geo.area_ratio(hp, ids, step)
            for row, ratio in zip(batch, reference, strict=True):
                points = geo.vertices(row["wkt_lon_lat_deg"])
                self.assertEqual(len(points), 4 * step + 1)
                observed = geo.geod_ratio(points, hp.npix)
                self.assertAlmostEqual(observed, ratio, delta=1e-8)
                self.assertAlmostEqual(observed, float(row["area_over_true"]), delta=1e-8)
                self.assertEqual(int(row["exceeds_one_percent"]), int(abs(observed - 1) > .01))
            byte_count = sum(len(r["wkt_lon_lat_deg"].encode("ascii")) for r in batch)
            self.assertEqual(int(control["native_wkt_bytes"]), byte_count)
            self.assertEqual(int(control["split_geodesic_exceeds_one_percent"]), 16)
            self.assertLess(float(control["split_geodesic_max_ratio_change"]), 1e-8)

    def test_geodesic_subdivision(self):
        for row in records("geometry_fixture_256.csv"):
            if row["segments_per_edge"] != "1":
                continue
            original = geo.vertices(row["wkt_lon_lat_deg"])
            dense = geo.subdivide_export(original, 4)
            self.assertEqual(len(dense), 17)
            self.assertAlmostEqual(geo.geod_ratio(dense, 12 * 256**2),
                                   float(row["area_over_true"]), delta=1e-8)

    def test_query_syntax(self):
        text = Path("bigquery_example.sql").read_text(encoding="ascii")
        self.assertEqual(text, query())
        statements = sqlglot.parse(text, read="bigquery")
        self.assertEqual(len(statements), 1)
        self.assertIsInstance(statements[0], sqlglot.exp.Select)
        self.assertEqual(len(list(statements[0].find_all(sqlglot.exp.Struct))), 54)


if __name__ == "__main__":
    unittest.main()
